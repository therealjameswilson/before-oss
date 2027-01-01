"""Import externally rechecked OSS file links without changing research conclusions."""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import re
import sqlite3

from oss_research.db import migrate
from scripts.audit_oss_catalog_pointer_pilot import ADAPTER, ARMY_DATASET_NAID
from scripts.discover_oss_catalog_bulk import PATTERN, SERIES, digest, inventory


SHA = re.compile(r"[a-f0-9]{64}")


def validate_review(pinned, discovery, audit):
    """Bind purported approvals to the pinned SQLite source and original object digests."""
    data = json.loads(audit.read_text(encoding="utf-8"))
    summary = data["summary"]
    inventory_file = discovery/"official-listing.xml"
    if (summary["adapter"],summary["database_sha256"],summary["inventory_sha256"]) != (
            ADAPTER,digest(pinned),digest(inventory_file)):
        raise ValueError("Review was not made against this base database and Catalog inventory.")
    specs = {s.key:s for s in inventory(inventory_file.read_bytes())}
    cohort = [v for v in data["comparisons"] if v.get("in_strict_pass") is True]
    expected_count = json.loads((discovery/"summary.json").read_text())["one_to_one_name_serial_box_candidates"]
    if (not cohort or len(cohort)!=expected_count or
            dict(Counter(v["disposition"] for v in cohort))!=summary.get("strict_pass")):
        raise ValueError("Incomplete series-wide independent review.")
    approved = [v for v in cohort if v["disposition"]=="verified_file_locator"]
    if not approved:
        raise ValueError("No verified file locators to import.")
    for key in ("source_record_id","person_id","naid"):
        if len({v[key] for v in approved})!=len(approved):
            raise ValueError("Review includes a competing identifier.")
    by_key = defaultdict(list)
    for v in approved:
        if (v["basis"],v["independently_compared_basis"],v["independent_agreement"]) != (
                "name_serial_box","name_serial_box",True) or type(v["naid"]) is not int or v["naid"]<=0:
            raise ValueError("A weaker or unverified candidate entered the approval set.")
        key = v["object_key"]
        if not PATTERN.fullmatch(key) or key not in specs or not SHA.fullmatch(v["object_sha256"]):
            raise ValueError("Approval has no valid archived object pointer.")
        by_key[key].append(v)
    for key, group in by_key.items():
        spec = specs[key]
        shard = json.loads((discovery/(Path(key).stem+".json")).read_text(encoding="utf-8"))
        if (shard["key"],shard["etag"],shard["bytes"])!=(spec.key,spec.etag,spec.size):
            raise ValueError("A local manifest does not match the official inventory.")
        candidate_set = {(v["source_record_id"],v["person_id"],v["naid"]) for v in shard["candidates"]
                         if v["basis"]=="name_serial_box"}
        for v in group:
            if v["object_sha256"]!=shard["sha256"] or (v["source_record_id"],v["person_id"],v["naid"]) not in candidate_set:
                raise ValueError("Approval is not in its exact original shard.")
    return summary, sorted(approved,key=lambda v:v["source_record_id"])


def apply(connection, pinned, summary, candidates, reviewed_at):
    if datetime.fromisoformat(reviewed_at).utcoffset() is None:
        raise ValueError("Review time must include a timezone.")
    connection.execute("ATTACH DATABASE ? AS pinned_index",(pinned.resolve().as_uri()+"?mode=ro&immutable=1",))
    counts = Counter()
    try:
        connection.execute("BEGIN IMMEDIATE")
        known_naids = defaultdict(set)
        for person,naid in connection.execute("SELECT person_id,nara_catalog_id FROM person_entities WHERE nara_catalog_id IS NOT NULL"):
            known_naids[naid].add(person)
        for v in candidates:
            rid, person, naid = v["source_record_id"], v["person_id"], str(v["naid"])
            current = connection.execute("""
                SELECT p.nara_catalog_id,p.personnel_file_indexed,
                       EXISTS(SELECT 1 FROM entity_supersessions r WHERE r.superseded_person_id=p.person_id)
                FROM source_records s
                JOIN person_source_links l USING (source_record_id)
                JOIN person_entities p USING (person_id)
                JOIN pinned_index.source_records b USING (source_record_id)
                JOIN pinned_index.person_source_links z USING (source_record_id)
                WHERE s.source_record_id=? AND p.person_id=? AND z.person_id=p.person_id
                AND s.source_pdf_sha256=b.source_pdf_sha256
                AND s.source_page=b.source_page AND s.source_row_number=b.source_row_number
                AND s.display_name IS b.display_name AND s.box_number IS b.box_number
                AND s.serial_number_normalized IS b.serial_number_normalized
            """,(rid,person)).fetchone()
            if current is None:
                counts["withheld_changed_index_or_link"] += 1
                continue
            old,indexed,superseded = current
            if not indexed or superseded:
                counts["withheld_not_active_indexed"] += 1
                continue
            prior = connection.execute("""
                SELECT source_record_id,person_id,naid
                FROM archival_catalog_file_locator_reviews
                WHERE source_record_id=? OR person_id=? OR naid=?
            """,(rid,person,int(naid))).fetchall()
            if prior:
                counts["already_reviewed" if len(prior)==1 and tuple(prior[0])==(rid,person,int(naid)) and old==naid
                       else "withheld_existing_review"] += 1
                continue
            if old not in (None,naid,ARMY_DATASET_NAID) or known_naids[naid]-{person}:
                counts["withheld_existing_locator"] += 1
                continue
            previous = (ARMY_DATASET_NAID if old==naid and v.get("replaces_army_dataset") else old)
            connection.execute("""
                INSERT INTO archival_catalog_file_locator_reviews
                    (source_record_id,person_id,naid,series_naid,previous_locator,object_key,object_sha256,
                     inventory_sha256,index_snapshot_sha256,adapter_version,reviewed_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?)
            """,(rid,person,int(naid),SERIES,previous,v["object_key"],v["object_sha256"],
                 summary["inventory_sha256"],summary["database_sha256"],ADAPTER,reviewed_at))
            if old!=naid:
                connection.execute("UPDATE person_entities SET nara_catalog_id=? WHERE person_id=?",(naid,person))
                known_naids[naid].add(person)
                counts["updated_file_locator"] += 1
                counts["replaced_generic_army_locator"] += int(old==ARMY_DATASET_NAID)
            else:
                counts["recorded_already_matching_file_locator"] += 1
        connection.commit()
    except BaseException:
        connection.rollback()
        raise
    finally:
        connection.execute("DETACH DATABASE pinned_index")
    return dict(counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True,help="Writable audited checkpoint copy.")
    parser.add_argument("--pinned-index",type=Path,required=True)
    parser.add_argument("--discovery-directory",type=Path,required=True)
    parser.add_argument("--verified-review",type=Path,required=True)
    parser.add_argument("--reviewed-at",required=True)
    args = parser.parse_args()
    if (not args.database.is_file() or not args.pinned_index.is_file()
            or args.database.samefile(args.pinned_index)):
        parser.error("Provide an existing writable checkpoint copy distinct from the pinned index.")
    summary,approved = validate_review(args.pinned_index,args.discovery_directory,args.verified_review)
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=rw",uri=True)) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        connection.execute("PRAGMA journal_mode=WAL")
        migrate(connection)
        result = apply(connection,args.pinned_index,summary,approved,args.reviewed_at)
        connection.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    print(json.dumps({"approved":len(approved),"results":result},indent=2,sort_keys=True))


if __name__=="__main__":
    main()
