"""Prove a file-pointer import did not alter a historical research result."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3

AUDIT_TABLE = "archival_catalog_file_locator_reviews"


def audit(before, after):
    with closing(sqlite3.connect(after.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        db.execute("ATTACH DATABASE ? AS older",(before.resolve().as_uri()+"?mode=ro&immutable=1",))

        def tables(schema):
            return {name for name, in db.execute(
                f"SELECT name FROM {schema}.sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            )}

        expected = tables("older")
        if tables("main")!=expected|{AUDIT_TABLE}:
            raise ValueError("Unexpected schema difference during the catalog-only import.")
        untouched = 0
        for name in sorted(expected-{AUDIT_TABLE}):
            if not re.fullmatch(r"[A-Za-z0-9_]+",name):
                raise ValueError("Unrecognized database table name.")
            a,b = tuple(db.execute(f"PRAGMA main.table_info({name})")),tuple(db.execute(f"PRAGMA older.table_info({name})"))
            if a!=b:
                raise ValueError(f"Unexpected table schema change: {name}.")
            cols = [r[1] for r in a if name!="person_entities" or r[1]!="nara_catalog_id"]
            selected = ", ".join('"' + value.replace('"','""') + '"' for value in cols)
            if name=="schema_migrations":
                filter_sql = " WHERE version <> '011_archival_catalog_file_locator_reviews'"
            else:
                filter_sql = ""
            left,right = [f'SELECT {selected} FROM {schema}."{name}"{filter_sql}' for schema in ("main","older")]
            if any(db.execute(f"SELECT 1 FROM ({x} EXCEPT {y}) LIMIT 1").fetchone() for x,y in [(left,right),(right,left)]):
                raise ValueError(f"Catalog import changed unrelated data in {name}.")
            if db.execute(f"SELECT (SELECT COUNT(*) FROM ({left}))=(SELECT COUNT(*) FROM ({right}))").fetchone()!=(1,):
                raise ValueError(f"Unexpected row count difference in {name}.")
            untouched += 1
        changes,without_review = db.execute(f"""
            SELECT count(*),sum(CASE WHEN a.source_record_id IS NULL THEN 1 ELSE 0 END)
            FROM main.person_entities p JOIN older.person_entities b USING(person_id)
            LEFT JOIN {AUDIT_TABLE} a ON a.person_id=p.person_id AND CAST(a.naid AS TEXT)=p.nara_catalog_id
            WHERE p.nara_catalog_id IS NOT b.nara_catalog_id
        """).fetchone()
        if without_review:
            raise ValueError("At least one updated pointer has no matching review provenance.")
        reviews,routed = db.execute(f"""
            SELECT count(*),sum(CASE WHEN CAST(a.naid AS TEXT)=p.nara_catalog_id THEN 1 ELSE 0 END)
            FROM {AUDIT_TABLE} a JOIN person_entities p USING(person_id)
        """).fetchone()
        if reviews!=routed or db.execute("PRAGMA foreign_key_check").fetchone():
            raise ValueError("Invalid file-pointer routing or a foreign-key violation.")
        return {"stable_tables_compared":untouched,"new_or_replaced_file_locators":changes,
                "locators_with_independent_provenance":reviews,"unrelated_data_changes":0}


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before",required=True,type=Path)
    parser.add_argument("--after",required=True,type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.before,args.after),indent=2))
