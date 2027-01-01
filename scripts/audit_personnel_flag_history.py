"""Find still-unrestored losses of personnel flags across ordered SQLite checkpoints.

Changes are review candidates, not corrections: an explicit null can be a
legitimate adjudication. Only project entity IDs and classification fields are
reported, never names, service identifiers or research notes.
"""
from __future__ import annotations

import argparse
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import sqlite3

FLAGS = ("commissioned_officer", "allied_or_foreign_personnel")


def read(path):
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        people = dict((row[0],row[1:]) for row in db.execute("""
            SELECT p.person_id,p.personnel_category,p.commissioned_officer,p.allied_or_foreign_personnel
            FROM person_entities p WHERE NOT EXISTS
              (SELECT 1 FROM entity_supersessions s WHERE s.superseded_person_id=p.person_id)
        """))
        return people,db.execute("SELECT COUNT(*) FROM research_attempts").fetchone()[0]


def audit(snapshots):
    prior_path, prior, prior_total = None, {}, -1
    losses, events = {}, Counter()
    for path, people, total in snapshots:
        if total < prior_total:
            raise ValueError(f"Research attempt count decreases at {path}; supply an ordered lineage.")
        for pid,current in people.items():
            previous=prior.get(pid)
            if previous is None:
                continue
            for i,field in enumerate(FLAGS,start=1):
                k=(pid,field)
                if current[i] is not None:
                    losses.pop(k,None)
                elif previous[i] is not None:
                    events[field]+=1
                    losses[k]=dict(person_id=pid,field=field,previous_value=previous[i],
                                   prior_checkpoint=prior_path,first_blank_checkpoint=path,
                                   prior_category=previous[0],blank_category=current[0])
        prior_path,prior,prior_total=path,people,total
    active=[row for (pid,_),row in sorted(losses.items()) if pid in prior]
    return dict(latest_checkpoint=prior_path,active_people=len(prior),blanking_events=dict(events),
                still_blank_counts=dict(Counter(row["field"] for row in active)),
                review_candidates=active,
                warning="Transitions are review leads; some nulls may be justified. No database was changed.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoints",nargs="+",type=Path)
    args=parser.parse_args()
    if len(args.checkpoints)<2:
        parser.error("Provide at least two checkpoints in verified lineage order.")
    if any(not p.is_file() for p in args.checkpoints):
        parser.error("Each input must be an existing, closed SQLite checkpoint.")
    print(json.dumps(audit((p.name,*read(p)) for p in args.checkpoints),indent=2,sort_keys=True))


if __name__=="__main__":
    main()
