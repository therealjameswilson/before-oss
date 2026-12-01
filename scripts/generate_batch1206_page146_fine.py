"""Record Sherwood Monroe Fine’s early work and education without inventing a transfer date."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1206-p146-fine-"
OUT = ROOT / "research/evidence-page146-fine_batch-1206_2026-12-01.json"
ORAL = "https://prangecollection.wordpress.com/wp-content/uploads/2016/10/finesherwood.pdf#page=1"


def build(db, started, completed):
    if datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Review end must follow its start.")
    idx, *_ = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=146",
             archival_identifier="RG 226, Entry A1-224, Box 234", locator="Printed p. 146, row 1; Sherwood M Fine"),
        source(P+"oral", ORAL, "Oral History Project on the Allied Occupation of Japan: interview with Dr. Sherwood Fine",
               "Sherwood Fine, interviewed by Marlene Mayo", "University of Maryland, College Park, Prange Collection",
               "1980-03-12", "Opening chronological interview; undergraduate attendance, Treasury work, Harvard fellowship and early OSS recollections", B),
        source(P+"fraser", "https://fraser.stlouisfed.org/files/docs/historical/brookings/17601_03_0001.pdf#page=141",
               "Brookings economics bibliography: Public Finance", None, "Federal Reserve Bank of St. Louis, FRASER",
               None, "PDF image 141; Sherwood M. Fine entries; Columbia economics thesis listed as accepted in 1943", B),
        source(P+"hit-u", "https://hermes-ir.lib.hit-u.ac.jp/hermes/ir/re/30800/az0287000_1.pdf#page=61",
               "Catalogue of Prof. Ichiro Nakayama Library", "Hitotsubashi University Library", "Hitotsubashi University Library",
               "1983", "PDF image 61, entry Bb-19: author access point Fine, Sherwood Monroe, and book title", B),
    ]
    orgs = [
        dict(supplied_organization(db, "treasury", "d2e4efe8-b2f7-557b-b653-d3f32d265c2c", "United States Department of the Treasury"),
             key=P+"treasury"),
        dict(supplied_organization(db, "harvard", "45ddf347-21c6-59f5-a8ae-517418adf941", "Harvard University"), key=P+"harvard"),
        dict(key=P+"nyu-wsc", canonical_name="Washington Square College (New York University)", historical_name="Washington Square College",
             organization_type="undergraduate college", sector="academia_and_research", city="New York", state_or_region="New York",
             country="United States",
             normalization_notes="Historical constituent college named in Fine’s interview; not used as a separate civil employer or silently collapsed into a modern school."),
    ]
    cases = {1: ("Sherwood M Fine", 234, "candidate_found", 1, "high_confidence", "documented_prewar_employer_found", ["Sherwood Monroe Fine"],
                "The personal account directly identifies Fine's OSS service and names his Columbia dissertation. The FRASER card independently links that distinctive dissertation to Sherwood M. Fine, matching the indexed name; the Hitotsubashi catalogue expands the middle name.",
                "Box 234: obtain signed appointment and transfer dates, Treasury payroll or staff records, the Harvard award notice, and any employer concurrent with Columbia or between Harvard and OSS.",
                (), [
        result("treasury", "Treasury Department", "Treasury employee; exact title unstated", "employment", "high", B,
               "After Columbia oral examinations and before the recalled Harvard year; payroll dates not established", "documented_prewar",
               "Fine recalled working for the U.S. Treasury Department after his Columbia oral examinations and before accepting a fellowship and going to Harvard.",
               "The first-person chronology places Treasury before his recalled 1939 Harvard period and early OSS work. It does not name his bureau, a formal job title, or his last civilian position before entry.",
               ("oral",), ("index", "fraser", "hit-u"), field="named"),
        result("harvard", "Harvard", "Economics fellow; dissertation work", "professional_affiliation", "high", B,
               "About a year; interview recalls being at Harvard in 1939", "documented_prewar",
               "Fine recalled accepting a fellowship and spending a year at Harvard while completing much of his economics dissertation.",
               "The transcript gives a year in residence and recalls 1939, but not the award's verified name, exact tenure, pay terms or an immediate transition to OSS. Harvard is not recorded as an employer.",
               ("oral",), ("index", "fraser", "hit-u"), location=("Cambridge", "Massachusetts", "United States")),
        result("nyu-wsc", "New York University, Washington Square College", "Undergraduate economics student", "student", "high", B,
               "Attendance years as recalled in 1980", "documented_prewar",
               "Fine recalled attending New York University's Washington Square College from 1932 to 1936 and majoring in economics.",
               "Student attendance predates his wartime service. He mentions needing work during college but does not identify the employer; do not assign that job to the college.",
               ("oral",), ("index", "fraser", "hit-u"), start="1932", end="1936", location=("New York", "New York", "United States")),
    ])}
    bundle = assemble(db, started, completed, docs, orgs, cases, prefix=P, page=146,
                      reviewer="Before OSS: Fine’s oral history and independently catalogued dissertation")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    attempt, = bundle["research_attempts"]
    attempt["research_notes"] += " The spoken 1943 PhD date has a handwritten 1944 note, while the FRASER card dates thesis acceptance to 1943 and the published book is dated 1944. No degree year or earliest OSS date is published from these details; the interview places dissertation work during OSS."
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    for flag in ("started", "completed"):
        parser.add_argument("--"+flag, required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle = build(db, args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
