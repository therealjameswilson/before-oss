"""Replay a documentary bundle on two disposable copies; reject changes outside its people."""
import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, import_reviewed_evidence

PERSON = {"person_entities", "research_queue", "research_attempts", "affiliations", "claims", "claim_sources"}
IMMUTABLE = {"source_records", "person_source_links"}
ANNOTATIONS = {
    "source_records": {"entity_resolution_status", "entity_resolution_evidence"},
    "person_source_links": {"evidence", "link_status", "manual_review_required"},
}
TABLES = sorted(PERSON | IMMUTABLE | {"sources", "organizations"})


def fingerprint(db, table, outside=None, omit=frozenset()):
    columns = [r[1] for r in db.execute(f'PRAGMA table_info("{table}")') if r[1] not in {"updated_at", "created_at"}|omit]
    projection = ",".join(f't."{c}"' for c in columns)
    ordering = ",".join(str(i) for i in range(1, len(columns)+1))
    sql = f'SELECT {projection} FROM "{table}" t'
    if outside is not None:
        if table == "claim_sources":
            sql += " JOIN claims c USING (claim_id)"
        binds=",".join("?" for _ in outside)
        if table=="source_records":
            sql += " WHERE t.source_record_id NOT IN (SELECT l.source_record_id FROM person_source_links l WHERE l.person_id IN ("+binds+"))"
        else:
            ref = "c.person_id" if table == "claim_sources" else "t.person_id"
            sql += f" WHERE {ref} NOT IN (" + binds + ")"
    h = hashlib.sha256()
    for r in db.execute(sql+" ORDER BY "+ordering, outside or ()):
        h.update((json.dumps(list(r),ensure_ascii=False,separators=(",",":"))+"\n").encode())
    return h.digest()


def snapshot(db):
    return {t:fingerprint(db,t) for t in TABLES}


def cohort_ids(db, box=None, positions=None):
    """Require an external scope instead of trusting the evidence bundle's own IDs."""
    if (box is None)==(positions is None):
        raise ValueError("Choose exactly one box or list of printed positions.")
    base=("SELECT l.person_id FROM source_records s "
          "JOIN person_source_links l USING(source_record_id) ")
    if box is not None:
        return {r[0] for r in db.execute(base+"WHERE s.box_number=?",(box,))}
    if not positions or len(positions)!=len(set(positions)):
        raise ValueError("Printed positions must be nonempty and unique.")
    people=set()
    for page,row in positions:
        result=db.execute(base+"WHERE s.source_page=? AND s.source_row_number=?",(page,row)).fetchall()
        if len(result)!=1:
            raise ValueError(f"Expected one linked person at {page}:{row}.")
        people.add(result[0][0])
    return people


def replay(before, first, independent, bundle_path, box=None, positions=None):
    evidence = EvidenceBundle.model_validate_json(bundle_path.read_text(encoding="utf-8"))
    ids = tuple(sorted({p.person_id for p in evidence.person_updates}))
    if (not ids or len(ids)!=len(evidence.person_updates) or len(ids)!=len(evidence.research_attempts)
            or set(ids)!={a.person_id for a in evidence.research_attempts}):
        raise ValueError("Each affected profile must have one reviewed outcome.")
    with (closing(sqlite3.connect(before.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as original,
          closing(sqlite3.connect(first)) as target,
          closing(sqlite3.connect(independent)) as replayed):
        for db in (original,target,replayed):
            db.row_factory=sqlite3.Row
            db.execute("PRAGMA foreign_keys=ON")
        if cohort_ids(original,box=box,positions=positions)!=set(ids):
            raise ValueError("Bundle does not cover exactly the independently selected cohort.")
        original_total=original.execute("SELECT COUNT(*) FROM research_attempts").fetchone()[0]
        for db in (target,replayed):
            if db.execute("SELECT COUNT(*) FROM research_attempts").fetchone()[0]!=original_total:
                raise ValueError("Replay targets must be fresh copies.")
        counted = import_reviewed_evidence(target,bundle_path)
        stable = snapshot(target)
        import_reviewed_evidence(target,bundle_path)
        if snapshot(target)!=stable:
            raise ValueError("Evidence replay is not idempotent.")
        import_reviewed_evidence(replayed,bundle_path)
        if snapshot(replayed)!=stable:
            raise ValueError("Independent replay differs.")
        for table in IMMUTABLE:
            if fingerprint(original,table,omit=ANNOTATIONS[table])!=fingerprint(target,table,omit=ANNOTATIONS[table]):
                raise ValueError(f"Protected source table changed: {table}")
        for table in PERSON | IMMUTABLE:
            if fingerprint(original,table,ids)!=fingerprint(target,table,ids):
                raise ValueError(f"Non-cohort research changed: {table}")
        total=target.execute("SELECT COUNT(*) FROM research_attempts").fetchone()[0]
        if total-original_total!=len(ids):
            raise ValueError("Unexpected research attempt increment.")
        for db in (target,replayed):
            if db.execute("PRAGMA foreign_key_check").fetchone() or db.execute("PRAGMA integrity_check").fetchone()[0]!="ok":
                raise ValueError("Database integrity/foreign-key check failed.")
            db.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
        statuses={}
        for p in evidence.person_updates:
            statuses[p.research_status]=statuses.get(p.research_status,0)+1
        return dict(box=box,printed_positions=positions,people=len(ids),new_research_attempts=total-original_total,total_research_attempts=total,
                    stable_tables_verified=TABLES,source_tables_verified=sorted(IMMUTABLE),
                    allowed_cohort_annotation_columns={k:sorted(v) for k,v in ANNOTATIONS.items()},
                    outside_cohort_tables_verified=sorted(PERSON|IMMUTABLE),research_statuses=statuses,import_counts=counted)


def parse_position(value):
    try:
        page,row=map(int,value.split(":"))
    except ValueError as e:
        raise argparse.ArgumentTypeError("Use printed positions such as 67:43.") from e
    if page<1 or row<1:
        raise argparse.ArgumentTypeError("Page and row must be positive.")
    return page,row


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("baseline","first-copy","second-copy","bundle"):
        p.add_argument("--"+name,type=Path,required=True)
    scope=p.add_mutually_exclusive_group(required=True)
    scope.add_argument("--box",type=int)
    scope.add_argument("--positions",type=parse_position,nargs="+")
    a=p.parse_args()
    files=(a.baseline,a.first_copy,a.second_copy)
    if not all(f.is_file() for f in files) or any(x.samefile(y) for i,x in enumerate(files) for y in files[i+1:]):
        p.error("Three distinct existing database files are required (baseline and two work copies).")
    print(json.dumps(replay(*files,a.bundle,box=a.box,positions=a.positions),indent=2,sort_keys=True))


if __name__=="__main__":
    main()
