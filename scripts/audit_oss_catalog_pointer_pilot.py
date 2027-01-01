"""Reopen the archived Catalog sample and adjudicate file pointers only."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import unicodedata

from scripts.discover_oss_catalog_bulk import SERIES, digest, fetch, inventory, isolated_strong_candidates, write_json


ADAPTER = "rg226-file-pointer-pilot-v1"
SUFFIXES = {"JR","SR","II","III","IV","V"}
# Official NARA identifies this as an Army dataset, not an OSS jacket.
ARMY_DATASET_NAID = "1263923"


def clean(value):
    text = unicodedata.normalize("NFKD",value or "").upper()
    return tuple(re.findall(r"[A-Z0-9]+","".join(x for x in text if not unicodedata.combining(x))))


def pair(row, record):
    """Compare the stored print fields to a direct file-unit description."""
    if record["levelOfDescription"]!="fileUnit" or not any(
            node["naId"]==SERIES and node["distance"]==1 and node["levelOfDescription"]=="series"
            for node in record.get("ancestors",[])):
        raise ValueError("The candidate does not identify a direct child of the personnel series.")
    # Unpack the description's literal title rather than trusting the
    # normalized key or a status in the discovery output.
    body,*id_suffix = re.split(r"\[serial number\]",record["title"],maxsplit=1,flags=re.IGNORECASE)
    columns = [f.strip() for f in body.rstrip(" -").split(",")]
    if len(columns)<2 or not columns[0] or not columns[1]:
        raise ValueError("Unsupported file-unit title structure.")
    stored = clean(" ".join(row["parts"]))
    suffix = tuple(x for f in columns[2:] if "".join(clean(f)) in SUFFIXES for x in clean(f))
    name = (*clean(columns[0]),*clean(columns[1]),*suffix)
    file_serial = "".join(clean(id_suffix[0])) if id_suffix else ""
    printed_serial = "".join(clean(row["serial"]))
    serial_agrees = bool(printed_serial and file_serial==printed_serial)
    serial_disagrees = bool(printed_serial and file_serial and not serial_agrees)
    boxes = set()
    for copy in record.get("physicalOccurrences") or ():
        for medium in copy.get("mediaOccurrences") or ():
            box = re.fullmatch(r"(?:Box\s+)?0*([1-9][0-9]{0,3})",str(medium.get("containerId") or "").strip(),re.I)
            if box:
                boxes.add(int(box[1]))
    agrees = row["box"] in boxes
    basis = ("name_serial_box" if serial_agrees and agrees else
             "name_serial_box_disagreement" if serial_agrees and boxes else
             "name_serial" if serial_agrees else "name_box" if agrees else "name_only")
    return (name==stored and not serial_disagrees,basis,bool(record.get("digitalObjects")))


def compare(database, directory, path, *, fetch_object=fetch, box=850, all_strict=False):
    info = json.loads((directory/"inventory.json").read_text())
    listing = directory/"official-listing.xml"
    if (digest(database),digest(listing))!=(info["database_sha256"],info["inventory_sha256"]):
        raise ValueError("Pilot requires the immutable discovery checkpoint and inventory.")
    specs = {s.key:s for s in inventory(listing.read_bytes())}
    rows = {}
    with closing(sqlite3.connect(database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        for rid,pid,folder,serial,*parts in db.execute("""
            SELECT s.source_record_id,p.person_id,s.box_number,s.serial_number_normalized,
                   s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,p.nara_catalog_id
            FROM source_records s JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id)
        """):
            if rid in rows:
                raise ValueError("Duplicate source linkage needs explicit review.")
            rows[rid] = {"person_id":pid,"box":folder,"serial":serial,
                         "parts":[s for s in parts[:4] if s],"existing_naid":parts[4]}
        known = defaultdict(set)
        for person,naid in db.execute("SELECT person_id,nara_catalog_id FROM person_entities WHERE nara_catalog_id IS NOT NULL"):
            known[naid].add(person)

    candidates = json.loads((directory/"candidates.json").read_text())
    by_row = Counter(v["source_record_id"] for v in candidates)
    by_naid = Counter(v["naid"] for v in candidates)
    by_person = Counter(v["person_id"] for v in candidates if v["basis"]=="name_serial_box")
    sample = json.loads((directory/"review-sample.json").read_text())
    sample_keys = {(v["source_record_id"],v["naid"]) for v in sample}
    cohort_keys = {(v["source_record_id"],v["naid"]) for v in candidates
                   if rows[v["source_record_id"]]["box"]==box}
    strict_keys = ({(v["source_record_id"],v["naid"]) for v in isolated_strong_candidates(candidates)}
                   if all_strict else set())
    chosen = sample_keys | cohort_keys | strict_keys
    keyed = {(v["source_record_id"],v["naid"]):v for v in candidates}
    if not chosen <= keyed.keys():
        raise ValueError("Pilot selection no longer matches the pinned discovery result.")

    work, seen = {}, set()
    for key,spec in specs.items():
        checkpoint = directory/(Path(key).stem+".json")
        shard = json.loads(checkpoint.read_text())
        if (shard["key"],shard["etag"],shard["bytes"])!=(key,spec.etag,spec.size):
            raise ValueError("Discovery and official object inventory diverged.")
        focus = {(v["source_record_id"],v["naid"]) for v in shard["candidates"]} & chosen
        if focus:
            if focus & seen:
                raise ValueError("Multiple export records for the same row and NAID need review.")
            seen |= focus
            work[key] = (focus,shard["sha256"])
    if seen!=chosen:
        raise ValueError("A selected pointer has no original object provenance.")

    def verify(key):
        focus,old_sha = work[key]
        raw = fetch_object(specs[key])
        if hashlib.sha256(raw).hexdigest()!=old_sha:
            raise ValueError("Official object no longer matches the discovery snapshot.")
        target = {naid for _,naid in focus}
        found = {}
        for line in raw.splitlines():
            record = json.loads(line)["record"]
            naid = record.get("naId")
            if naid in target:
                if naid in found:
                    raise ValueError("Duplicate matched NAID in the original object.")
                found[naid] = record
        result = []
        for rid,naid in sorted(focus):
            v,row = keyed[rid,naid],rows[rid]
            if row["person_id"]!=v["person_id"]:
                raise ValueError("Person linkage changed after discovery.")
            name,basis,digital = pair(row,found[naid])
            agrees = name and (basis,digital)==(v["basis"],v["has_listed_digital_objects"])
            disposition = ("withhold_independent_disagreement" if not agrees else
                           "withhold_box_disagreement" if basis=="name_serial_box_disagreement" else
                           "lead_needs_corroboration" if basis!="name_serial_box" else
                           "withhold_competing_candidates" if by_row[rid]!=1 or by_naid[naid]!=1 or by_person[row["person_id"]]!=1 else
                           "withhold_existing_pointer" if row["existing_naid"] not in (None,str(naid),ARMY_DATASET_NAID) or
                           (known[str(naid)]-{row["person_id"]}) else
                           "verified_file_locator")
            result.append(dict(v,disposition=disposition,box=row["box"],object_key=key,object_sha256=old_sha,
                               independently_compared_basis=basis,independent_agreement=agrees,
                               replaces_army_dataset=row["existing_naid"]==ARMY_DATASET_NAID and
                               disposition=="verified_file_locator",
                               in_sample=(rid,naid) in sample_keys,in_cohort=(rid,naid) in cohort_keys,
                               in_strict_pass=(rid,naid) in strict_keys))
        return result

    results = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        for n,block in enumerate(pool.map(verify,sorted(work)),1):
            results.extend(block)
            if all_strict and (n%50==0 or n==len(work)):
                print(f"Rechecked {n}/{len(work)} official objects.",flush=True)
    summary = {"adapter":ADAPTER,"cohort_box":box,"database_sha256":info["database_sha256"],
               "inventory_sha256":info["inventory_sha256"],"objects_reopened":len(work),
               "sample":dict(Counter(r["disposition"] for r in results if r["in_sample"])),
               "cohort":dict(Counter(r["disposition"] for r in results if r["in_cohort"])),
               "strict_pass":dict(Counter(r["disposition"] for r in results if r["in_strict_pass"])),
               "cohort_records":sum(r["in_cohort"] for r in results)}
    write_json(path,{"summary":summary,"comparisons":results})
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--directory",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--box",type=int,default=850)
    parser.add_argument("--all-strict",action="store_true",
                        help="Recheck the exact isolated three-field tier, without accepting weaker leads.")
    args = parser.parse_args()
    os.umask(0o077)
    if args.output.exists():
        parser.error("Use a new private output path.")
    print(json.dumps(compare(args.database,args.directory,args.output,box=args.box,all_strict=args.all_strict),indent=2))


if __name__=="__main__":
    main()
