"""Compare a reviewed SQLite checkpoint to its baseline, independent replay and export input."""

import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3

STABLE_TABLES=("source_records","person_source_links","person_entities","organizations",
               "sources","affiliations","claims","claim_sources","research_attempts","research_queue")
PERSON_SCOPE_TABLES=("person_entities","research_queue","research_attempts","affiliations","claims")
SOURCE_ANNOTATIONS=("entity_resolution_status","entity_resolution_evidence")
CLOCK_FIELDS=("created_at","updated_at")


def read_only_uri(path: Path) -> str:
    return path.resolve(strict=True).as_uri()+"?mode=ro"


def columns(db,table,omit=()):
    result=tuple(r[1] for r in db.execute(f"PRAGMA main.table_info({table})") if r[1] not in omit)
    if not result:
        raise ValueError(f"Missing fields for {table}")
    return result


def compare(db,schema,table,fields,*,where="",params=()):
    names=", ".join('"'+name.replace('"','""')+'"' for name in fields)
    for left,right in (("main",schema),(schema,"main")):
        query=f"SELECT {names} FROM {left}.{table}{where} EXCEPT SELECT {names} FROM {right}.{table}{where} LIMIT 1"
        if db.execute(query,params*2).fetchone() is not None:
            scope=" outside the reviewed box" if where else ""
            raise ValueError(f"{table} differs between candidate and {schema}{scope}")


def audit(candidate,baseline,replay,snapshot,box,expected_attempts):
    with closing(sqlite3.connect(read_only_uri(candidate),uri=True)) as db:
        # The bidirectional EXCEPT checks use transient SQLite indices.
        # Keep those off disk so they don't compete with the public export.
        db.execute("PRAGMA temp_store=MEMORY")
        db.execute("ATTACH DATABASE ? AS baseline",(read_only_uri(baseline),))
        comparison=["replay"]
        db.execute("ATTACH DATABASE ? AS replay",(read_only_uri(replay),))
        if snapshot is not None:
            comparison.append("snapshot")
            db.execute("ATTACH DATABASE ? AS snapshot",(read_only_uri(snapshot),))
        db.execute("BEGIN")
        for schema in ("main","baseline",*comparison):
            if db.execute(f"PRAGMA {schema}.integrity_check(1)").fetchall()!=[("ok",)]:
                raise ValueError(f"{schema} failed SQLite integrity_check")
            if db.execute(f"PRAGMA {schema}.foreign_key_check").fetchone() is not None:
                raise ValueError(f"{schema} has foreign-key violations")
        for table in STABLE_TABLES:
            fields=columns(db,table,CLOCK_FIELDS)
            for schema in comparison:
                compare(db,schema,table,fields)
        compare(db,"baseline","source_records",columns(db,"source_records",SOURCE_ANNOTATIONS))
        compare(db,"baseline","person_source_links",("person_id","source_record_id"))
        scoped_people=("SELECT person_id FROM main.person_source_links "
                       "JOIN main.source_records USING(source_record_id) WHERE box_number=?")
        outside=f" WHERE person_id NOT IN ({scoped_people})"
        for table in PERSON_SCOPE_TABLES:
            compare(db,"baseline",table,columns(db,table,CLOCK_FIELDS),where=outside,params=(box,))
        outside_citations=(f" WHERE claim_id NOT IN (SELECT claim_id FROM main.claims "
                           f"WHERE person_id IN ({scoped_people}))")
        compare(db,"baseline","claim_sources",columns(db,"claim_sources",CLOCK_FIELDS),
                where=outside_citations,params=(box,))
        n,=db.execute("SELECT count(*) FROM research_attempts").fetchone()
        before,=db.execute("SELECT count(*) FROM baseline.research_attempts").fetchone()
        if n-before!=expected_attempts:
            raise ValueError(f"Expected {expected_attempts} new attempts; found {n-before}")
        cohort=("WHERE person_id IN (SELECT person_id FROM person_source_links "
                "JOIN source_records USING(source_record_id) WHERE box_number=?)")
        return {
            "stable_tables_verified":len(STABLE_TABLES),
            "independent_copies_compared":comparison,
            "outside_cohort_tables_verified":[*PERSON_SCOPE_TABLES,"claim_sources"],
            "new_research_attempts":n-before,
            "total_research_attempts":n,
            "box":box,
            "research_statuses":dict(db.execute(f"SELECT research_status,count(*) FROM person_entities {cohort} GROUP BY 1",(box,))),
            "identity_statuses":dict(db.execute(f"SELECT identity_status,count(*) FROM person_entities {cohort} GROUP BY 1",(box,))),
            "identity_annotations_changed":{
                name:dict(db.execute(f"SELECT m.box_number,count(*) FROM source_records m "
                                      "JOIN baseline.source_records p USING(source_record_id) "
                                      f"WHERE m.{name} IS NOT p.{name} GROUP BY 1"))
                for name in SOURCE_ANNOTATIONS
            },
        }


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("candidate","baseline","replay"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--snapshot",type=Path,help="Closed copy used to export public data.")
    parser.add_argument("--box",type=int,required=True)
    parser.add_argument("--expected-attempts",type=int,required=True)
    args=parser.parse_args()
    print(json.dumps(audit(**vars(args)),indent=2,sort_keys=True))


if __name__=="__main__":
    main()
