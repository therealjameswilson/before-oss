"""Find reviewable NARA file pointers from the official RG 226 open-data export.

This is a discovery pass, not an identity merge or employment research attempt.
No raw titles, service numbers, object URLs, or catalog payloads are retained.
The Catalog API and its key are not used.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import dataclass, field
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import time
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
import xml.etree.ElementTree as ET

from oss_research.normalize import name_key, normalize_serial

BASE = "https://nara-national-archives-catalog.s3.amazonaws.com/"
PREFIX = "descriptions/record-groups/rg_226/"
PATTERN = re.compile(re.escape(PREFIX) + r"rg_226-[1-9][0-9]{0,4}\.jsonl")
SERIES = 1593270
VERSION = "rg226-pointer-discovery-v1"
MAX_OBJECT_BYTES = 12_000_000
SUFFIX = re.compile(r"^(?:J[.]?R|S[.]?R|I{2,3}|IV|V)[.]?$", re.IGNORECASE)
SERIAL_MARKER = re.compile(r"\s*-\s*\[Serial Number\]\s*", re.IGNORECASE)
SERIAL_VALUE = re.compile(r"(?:[A-Z]{1,3}[- ]?)?[0-9][A-Z0-9 -]{2,23}", re.IGNORECASE)
BOX_NUMBER = re.compile(r"(?:Box\s*)?([0-9]{1,4})", re.IGNORECASE)


@dataclass(frozen=True)
class ObjectSpec:
    key: str
    size: int
    etag: str


@dataclass(frozen=True)
class Filing:
    source_record_id: str
    person_id: str
    box: int | None
    serial: str | None = field(repr=False)


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def inventory(raw, max_objects=450, max_bytes=230_000_000):
    root = ET.fromstring(raw)
    ns = {"s":"http://s3.amazonaws.com/doc/2006-03-01/"}
    if (root.findtext("s:Name",namespaces=ns) != "nara-national-archives-catalog"
            or root.findtext("s:Prefix",namespaces=ns) != PREFIX
            or root.findtext("s:IsTruncated",namespaces=ns) != "false"):
        raise ValueError("Require an untruncated listing for the official RG 226 prefix.")
    result = []
    for item in root.findall("s:Contents",ns):
        key = item.findtext("s:Key",namespaces=ns) or ""
        size = int(item.findtext("s:Size",namespaces=ns) or "0")
        etag = item.findtext("s:ETag",namespaces=ns) or ""
        if not PATTERN.fullmatch(key) or not 1 <= size <= MAX_OBJECT_BYTES or not re.fullmatch(r'"[a-f0-9]{32}(?:-[0-9]+)?"',etag):
            raise ValueError("Unexpected RG 226 object key, size or checksum tag.")
        result.append(ObjectSpec(key,size,etag))
    if (not 1 <= len(result) <= max_objects or sum(x.size for x in result)>max_bytes
            or len({v.key for v in result})!=len(result)
            or len(result)!=int(root.findtext("s:KeyCount",namespaces=ns) or "0")):
        raise ValueError("The listing exceeds the requested bounds or has inconsistent counts.")
    return tuple(sorted(result,key=lambda x:x.key))


def catalog_name(title):
    parts = SERIAL_MARKER.split(title,maxsplit=1)
    protected = parts[1].strip() if len(parts)==2 else ""
    serial = normalize_serial(protected) if SERIAL_VALUE.fullmatch(protected) else None
    fields = [x.strip() for x in parts[0].split(",")]
    if len(fields)<2 or not fields[0] or not fields[1]:
        return "",serial
    # The first comma separates surname from given names. The following
    # fields can include a suffix and a rank (or a blank rank).
    suffixes = [x for x in fields[2:] if SUFFIX.fullmatch(x)]
    return name_key(" ".join(fields[:2]+suffixes)),serial


def catalog_boxes(record):
    boxes = set()
    for occurrence in record.get("physicalOccurrences") or ():
        for medium in occurrence.get("mediaOccurrences") or ():
            candidate = BOX_NUMBER.fullmatch(str(medium.get("containerId") or "").strip())
            if candidate:
                boxes.add(int(candidate[1]))
    return boxes


def read_candidates(payload, filings):
    counts = Counter()
    views = []
    for line in payload.splitlines():
        if not line.strip():
            continue
        record = json.loads(line)["record"]
        counts["rg226_records"] += 1
        if record.get("levelOfDescription")!="fileUnit" or not any(
            a.get("naId")==SERIES and a.get("distance")==1 and a.get("levelOfDescription")=="series"
            for a in record.get("ancestors") or ()
        ):
            continue
        naid = record.get("naId")
        if type(naid) is not int or naid<=0:
            raise ValueError("Personnel-series record has no valid NAID.")
        counts["personnel_file_descriptions"] += 1
        digital = bool(record.get("digitalObjects"))
        counts["descriptions_with_digital_objects"] += int(digital)
        boxes = catalog_boxes(record)
        name,serial = catalog_name(record.get("title") or "")
        counts["unparsed_names"] += int(not name)
        for f in filings.get(name,()):
            compared = bool(serial and f.serial)
            serial_agrees = compared and serial==f.serial
            box_agrees = bool(f.box in boxes)
            box_conflicts = bool(boxes and f.box is not None and not box_agrees)
            if compared and not serial_agrees:
                if box_agrees:
                    counts["same_name_same_box_serial_disagreements"] += 1
                continue
            # Separate real agreement from a conflict or weaker contextual lead.
            basis = ("name_serial_box" if serial_agrees and box_agrees else
                     "name_serial_box_disagreement" if serial_agrees and box_conflicts else
                     "name_serial" if serial_agrees else "name_box" if box_agrees else "name_only")
            views.append({"source_record_id":f.source_record_id,"person_id":f.person_id,
                          "naid":naid,"basis":basis,
                          "has_listed_digital_objects":digital})
    return counts,views


def indexed_filings(database):
    with closing(sqlite3.connect(database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data = db.execute("""
            SELECT source_record_id,person_id,box_number,serial_number_normalized,
                   last_name,first_name,middle_name_or_initial,suffix
            FROM source_records JOIN person_source_links USING(source_record_id)
        """)
        lookup = defaultdict(list)
        for row,person,box,serial,*parts in data:
            lookup[name_key(" ".join(x for x in parts if x))].append(Filing(row,person,box,serial))
        return lookup


def fetch(spec):
    request = Request(BASE+spec.key,headers={"If-Match":spec.etag,"Accept-Encoding":"identity",
                     "User-Agent":"Before-OSS-Research/1.0 (public NARA open-data discovery)"})
    for attempt in range(3):
        try:
            with build_opener(NoRedirects()).open(request,timeout=25) as response:
                data = response.read(spec.size+1)
                if len(data)!=spec.size or response.headers.get("ETag")!=spec.etag:
                    raise ValueError(f"Size or version changed for {spec.key}. Re-list before continuing.")
                return data
        except HTTPError as exc:
            if exc.code not in {429,500,502,503,504} or attempt==2:
                raise ValueError(f"Official bulk export HTTP {exc.code} for {spec.key}.") from None
            raw = exc.headers.get("Retry-After","")
            if raw and (not raw.isdigit() or int(raw)>25):
                raise ValueError("The source requested a longer retry delay; stop this run.") from None
            if raw:
                time.sleep(int(raw))
        except (URLError,TimeoutError):
            if attempt==2:
                raise ValueError(f"Official bulk export unavailable for {spec.key}.") from None
        time.sleep(2**attempt)
    raise AssertionError("unreachable")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def write_json(path, value):
    temp = path.with_suffix(".tmp")
    with temp.open("w",encoding="utf-8") as f:
        json.dump(value,f,ensure_ascii=False,sort_keys=True,separators=(",",":"))
        f.write("\n")
    temp.replace(path)


def isolated_strong_candidates(entries):
    strong = [v for v in entries if v["basis"]=="name_serial_box"]
    row_counts = Counter(v["source_record_id"] for v in strong)
    naid_counts = Counter(v["naid"] for v in strong)
    return [v for v in strong if row_counts[v["source_record_id"]]==naid_counts[v["naid"]]==1]


def review_sample(entries):
    """Select deterministic candidate comparisons for the first human review."""
    limits = {"name_serial_box":25,"name_box":20,"name_serial_box_disagreement":15,"name_only":15}
    groups = defaultdict(list)
    for v in entries:
        groups[v["basis"]].append(v)
    groups["name_serial_box"] = isolated_strong_candidates(entries)

    def rank(v):
        ref = f'{VERSION}|{v["source_record_id"]}|{v["naid"]}'.encode()
        return (not v["has_listed_digital_objects"],hashlib.sha256(ref).hexdigest())

    return [
        dict(v,catalog_url=f'https://catalog.archives.gov/id/{v["naid"]}',review_status="pending")
        for basis,limit in limits.items()
        for v in sorted(groups[basis],key=rank)[:limit]
    ]


def discover(database, listing, directory, *, fetch_object=fetch, workers=2, max_objects=450, max_bytes=230_000_000):
    specs = inventory(listing.read_bytes(),max_objects,max_bytes)
    registry = {"adapter_version":VERSION,"series_naid":SERIES,
                "database_sha256":digest(database),"inventory_sha256":digest(listing),
                "objects":len(specs),"listed_bytes":sum(s.size for s in specs)}
    directory.mkdir(mode=0o700,parents=False,exist_ok=True)
    if directory.stat().st_mode & 0o077:
        raise ValueError("Output directory must be private (mode 0700).")
    lock = directory/"inventory.json"
    if lock.is_file() and json.loads(lock.read_text(encoding="utf-8"))!=registry:
        raise ValueError("Continue only with the same database and exact official inventory; otherwise use a new directory.")
    if not lock.exists():
        if any(directory.iterdir()):
            raise ValueError("New discovery output directory must be empty.")
        write_json(lock,registry)
    lookup = indexed_filings(database)

    def one(spec):
        stage = directory/(Path(spec.key).stem+".json")
        if stage.exists():
            result = json.loads(stage.read_text(encoding="utf-8"))
            if (result["key"],result["etag"],result["bytes"])!=(spec.key,spec.etag,spec.size):
                raise ValueError("Checkpoint does not match the pinned inventory.")
            return result
        payload = fetch_object(spec)
        try:
            stats,views = read_candidates(payload,lookup)
        except (ValueError,TypeError,KeyError,AttributeError):
            raise ValueError(f"Unexpected description schema in {spec.key}.") from None
        result = {"key":spec.key,"etag":spec.etag,"bytes":spec.size,
                  "sha256":hashlib.sha256(payload).hexdigest(),"counts":stats,"candidates":views}
        write_json(stage,result)
        return result

    counts = Counter()
    pointers = defaultdict(dict)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for n,result in enumerate(pool.map(one,specs),1):
            counts.update(result["counts"])
            for item in result["candidates"]:
                row_pointers = pointers[item["source_record_id"]]
                existing = row_pointers.setdefault(item["naid"],item)
                if existing!=item:
                    raise ValueError("Disagreeing duplicate catalog entries; stop for review.")
            if n==len(specs) or n%25==0:
                print(f"Validated {n}/{len(specs)} official record-group files.",flush=True)
    entries = [v for source in sorted(pointers) for _,v in sorted(pointers[source].items())]
    candidate_bases = Counter(v["basis"] for v in entries)
    unique = isolated_strong_candidates(entries)
    summary = dict(registry,counts=dict(counts),candidate_bases=dict(candidate_bases),
                   indexed_rows=sum(len(v) for v in lookup.values()),
                   source_rows_with_candidates=len(pointers),
                   source_rows_with_multiple_candidates=sum(len(v)>1 for v in pointers.values()),
                   one_to_one_name_serial_box_candidates=len(unique),
                   one_to_one_candidates_with_digital_objects=sum(v["has_listed_digital_objects"] for v in unique))
    write_json(directory/"candidates.json",entries)
    write_json(directory/"review-sample.json",review_sample(entries))
    write_json(directory/"summary.json",summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--inventory",type=Path,required=True)
    parser.add_argument("--directory",type=Path,required=True)
    parser.add_argument("--workers",type=int,choices=(1,2),default=2)
    args = parser.parse_args()
    os.umask(0o077)
    for suffix in ("-journal","-wal"):
        sidecar = Path(f"{args.database}{suffix}")
        if sidecar.is_file() and sidecar.stat().st_size:
            parser.error("Use a closed, checkpointed research database.")
    print(json.dumps(discover(args.database,args.inventory,args.directory,workers=args.workers),indent=2,sort_keys=True))


if __name__=="__main__":
    main()
