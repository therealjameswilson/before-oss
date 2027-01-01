"""Restore exact personnel flag values inadvertently blanked by Batches 1619–1620."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import _stable_id
from scripts.audit_personnel_flag_history import FLAGS, audit, read
from scripts.replay_documentary_cohort import open_ro
from scripts.replay_scoped_evidence import fingerprint

VERSION = "batch1622-personnel-flag-restore-v1"
BASELINES = (
    "batch1618-appointments-and-before-service-audited.sqlite",
    "batch1619-enlistment-and-chronology-audited.sqlite",
    "batch1620-separation-and-personnel-files-audited.sqlite",
    "batch1621-london-roster-and-campus-records-audited.sqlite",
)
EVIDENCE = (
    "evidence-enlistment-and-chronology_batch-1619_2026-12-13.json",
    "evidence-separation-and-staff-appointments_batch-1620_2026-12-13.json",
)
EXPECTED = {
    BASELINES[1]: {"commissioned_officer":15,"allied_or_foreign_personnel":4},
    BASELINES[2]: {"commissioned_officer":4,"allied_or_foreign_personnel":3},
}


def plan(archive, evidence):
    result=audit((filename,*read(archive/filename)) for filename in BASELINES)
    edits=defaultdict(list)
    batches={filename:Counter() for filename in BASELINES[1:3]}
    packages={}
    for checkpoint,package in zip(BASELINES[1:3],EVIDENCE,strict=True):
        fields=json.loads((evidence/package).read_text(encoding="utf-8"))["person_updates"]
        packages[checkpoint]={p["person_id"]:p for p in fields}
    for row in result["review_candidates"]:
        pid,key,stage=row["person_id"],row["field"],row["first_blank_checkpoint"]
        if stage not in batches or key not in FLAGS or row["previous_value"] not in (0,1):
            raise ValueError("The observed flag losses no longer match the two reviewed imports.")
        affected=packages[stage].get(pid)
        if (not affected or key not in affected or affected[key] is not None
            or affected.get("personnel_category") is not None
            or row["prior_category"]!=row["blank_category"]):
            raise ValueError("A flag loss is not attributable to the serialized default.")
        batches[stage][key]+=1
        edits[pid].append(row)
    if dict(batches)!=EXPECTED or len(edits)!=19:
        raise ValueError("Unexpected restoration cohort; analyze the new differences explicitly.")
    return dict(edits)


def repair(db, edits, timestamp):
    changed=0
    with db:
        for pid,rows in sorted(edits.items()):
            for row in sorted(rows,key=lambda x:x["field"]):
                key,prior=row["field"],row["previous_value"]
                if key not in FLAGS:
                    raise ValueError("Not a restorable field.")
                person=db.execute(f"SELECT personnel_category,{key} FROM person_entities WHERE person_id=?",(pid,)).fetchone()
                if person is None or person[0]!=row["prior_category"] or person[1] not in (None,prior):
                    raise ValueError("Later adjudication or missing entity; do not overwrite.")
                decision=_stable_id("review_decision",VERSION+":"+pid+":"+key)
                if person[1] is None:
                    rationale=(f"Restored {key}={prior} from {row['prior_checkpoint']}. "
                               f"{row['first_blank_checkpoint']} imported a serialized null "
                               "during an employment review without a classification decision. "
                               "No rank or original source field was reinterpreted.")
                    db.execute(f"UPDATE person_entities SET {key}=?,updated_at=? WHERE person_id=?",(prior,timestamp,pid))
                    db.execute("""INSERT INTO review_decisions
                         (review_decision_id,target_type,target_id,decision,rationale,reviewer,decision_version,created_at)
                         VALUES (?,'person_entity',?,'restore_prior_classification_flag',?,
                                 'Before OSS metadata integrity review',?,?)""",
                         (decision,pid,rationale,VERSION,timestamp))
                    changed+=1
                elif not db.execute("SELECT 1 FROM review_decisions WHERE review_decision_id=?",(decision,)).fetchone():
                    raise ValueError("A non-null value has no matching repair decision.")
    return changed


def run(archive, evidence, first, second, timestamp):
    edits=plan(archive,evidence)
    with (closing(open_ro(archive/BASELINES[-1])) as original,
          closing(sqlite3.connect(first)) as a, closing(sqlite3.connect(second)) as b):
        for db in (a,b):
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA temp_store=MEMORY")
        tables=[r[0] for r in original.execute("""SELECT name FROM sqlite_master
                    WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name""")]
        untouched=[t for t in tables if t not in ("person_entities","review_decisions")]
        protected={t:fingerprint(original,t) for t in untouched}
        other_person_fields=fingerprint(original,"person_entities",omit=frozenset(FLAGS))
        original_review={tuple(r) for r in original.execute("SELECT * FROM review_decisions")}
        for db in (a,b):
            if (repair(db,edits,timestamp)!=26 or repair(db,edits,timestamp)!=0
                or db.execute("PRAGMA integrity_check").fetchone()[0]!="ok"
                or db.execute("PRAGMA foreign_key_check").fetchone()):
                raise ValueError("Repair is incomplete, not idempotent, or violates SQLite integrity.")
            if any(fingerprint(db,t)!=protected[t] for t in untouched):
                raise ValueError("A protected table changed during classification repair.")
            if (fingerprint(db,"person_entities",omit=frozenset(FLAGS))!=other_person_fields or
                fingerprint(db,"person_entities",outside=tuple(edits))!=
                fingerprint(original,"person_entities",outside=tuple(edits))):
                raise ValueError("The repair exceeded its reviewed fields or cohort.")
            reviews={tuple(r) for r in db.execute("SELECT * FROM review_decisions")}
            if not original_review<=reviews or len(reviews-original_review)!=26:
                raise ValueError("The repair did not append exactly one decision per restored flag.")
            db.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
        for table in ("person_entities","review_decisions"):
            if fingerprint(a,table)!=fingerprint(b,table):
                raise ValueError("The two independent repairs differ.")
    return dict(version=VERSION,people=len(edits),restored_fields=26,
                fields=dict(Counter(row["field"] for rows in edits.values() for row in rows)),
                protected_tables=untouched,checked_inputs=list(BASELINES),review_decisions=26,
                classification_source="Exact pre-import values, not a new reading of ranks")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("archive","evidence","first-copy","second-copy"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--timestamp",required=True)
    args=parser.parse_args()
    rows=(args.archive/BASELINES[-1],args.first_copy,args.second_copy)
    if not all(p.is_file() for p in rows) or any(p.samefile(q) for i,p in enumerate(rows) for q in rows[i+1:]):
        parser.error("Provide the baseline and two fresh working copies.")
    print(json.dumps(run(args.archive,args.evidence,args.first_copy,args.second_copy,args.timestamp),
                     indent=2,sort_keys=True))


if __name__=="__main__":
    main()
