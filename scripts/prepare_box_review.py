"""Emit a bounded, number-free comparison worksheet; never update person records."""
import argparse
from collections import defaultdict
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date_for_review
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan


def worksheet(db: sqlite3.Connection, archive: Path, box: int) -> list[dict]:
    rows = db.execute("""
        SELECT s.source_page,s.source_row_number,s.display_name,p.identity_status,p.research_status,
               p.research_attempt_number,s.source_record_id,p.person_id,s.last_name,s.first_name,
               s.middle_name_or_initial,s.suffix,COALESCE(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE s.box_number=? ORDER BY 1,2
    """,(box,)).fetchall()
    count, = db.execute("SELECT count(*) FROM source_records WHERE box_number=?",(box,)).fetchone()
    if count != len(rows) or not 1 <= count <= 200:
        raise ValueError("Use one nonempty box of up to 200 individually linked source rows.")
    scoped = {tuple(r[6:8]) for r in rows}
    exact_plan, details = defaultdict(list), {}
    for page in sorted({r[0] for r in rows}):
        targets, seen = plan(db,page,page,True)
        details.update({k:v for k,v in seen.items() if k in scoped})
        for field, candidates in targets.items():
            exact_plan[field].extend(c for c in candidates if (c.source_record_id,c.person_id) in scoped)
    selected = {k:v for k,v in exact_plan.items() if v}
    hits = defaultdict(list)
    if selected:
        for c in _verified_scan(archive,selected,ARMY_BULK_SHA256)[0]:
            hits[c.source_record_id,c.person_id].append(
                [c.alignment,historical_entry_date_for_review(c.entry_date_code),c.occupation_code,c.card_layout])

    probes = {}
    for r in rows:
        tokens = tuple(_tokens(" ".join(filter(None,r[8:12]))))
        if len(tokens) >= 2:
            probes[r[:2]] = NameProbe(tokens,r[12],True)
    keys = list(probes)
    leads = {}
    for i in range(0,len(keys),24):
        leads.update(scan_name_leads_bounded(archive,{k:probes[k] for k in keys[i:i+24]}))
    output = []
    for page,row,name,identity,status,n,rid,pid,*_ in rows:
        key = (rid,pid)
        detail = details.get(key)
        literal = leads.get((page,row))
        dated_literals = [[historical_entry_date_for_review(c.entry_code),c.occupation_code,c.card_layout]
                          for c in literal.leads] if literal else []
        output.append(dict(
            page=page,row=row,name=name,identity=identity,status=status,attempts=n,
            exact_type=[detail["comparison_basis"],detail["shared_identifier"]] if detail else None,
            exact=hits[key],literal_eligible=literal is not None,
            saturated=literal.saturated if literal else False,
            literal=dated_literals,
            undated_exact_cards=sum(c[1] is None for c in hits[key]),
            undated_literal_cards=sum(c[0] is None for c in dated_literals),
        ))
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--box",type=int,required=True)
    args = parser.parse_args()
    database = args.database.resolve()
    for suffix in ("-wal","-journal"):
        sidecar = Path(f"{database}{suffix}")
        if sidecar.is_file() and sidecar.stat().st_size:
            parser.error("Use a checkpointed database with no pending journal data.")
    with closing(sqlite3.connect(database.as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        output = worksheet(db,args.army_archive,args.box)
    print(json.dumps(output,ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
