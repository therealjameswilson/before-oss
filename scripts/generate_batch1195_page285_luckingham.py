"""Cite Ruel M. Luckingham's prewar radio work and separate National Guard service."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1195-p285-luckingham-"
OUT = ROOT / "research/evidence-page285-luckingham_batch-1195_2026-12-01.json"
ALBUM = "https://www.worldradiohistory.com/Archive-Station-Albums/WTIC-Hartford-1931-6th.pdf#page=15"
GUARD = ("https://worldwartwoveterans.org/wp-content/uploads/2020/10/"
         "National-Guard-of-the-State-of-Connecticut-1939-Part-2-PDF-Book.pdf#page=138")
TRADE = "https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1951/BC-1951-02-12.pdf#page=40"
YEARBOOK = "https://www.worldradiohistory.com/Archive-BC-YB/1944/1944-BC-YB.pdf#page=49"


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx, *_ = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=285",
             archival_identifier="RG 226, Entry A1-224, Box 466", locator="PDF image 285; row 6, Ruel M. Luckingham, captain"),
        source(P+"wtic", ALBUM, "WTIC, sixth-anniversary station album", "Station WTIC", "Station WTIC; World Radio History",
               "1931", "PDF image 15, technical staff group caption; standing, Ruel Luckingham", B),
        source(P+"guard", GUARD, "National Guard of the State of Connecticut, 1939", "National Guard of the State of Connecticut",
               "National Guard of the State of Connecticut; scanned by World War Two Veterans",
               "1939", "Printed p. 236 / PDF image 138 of Part 2, right-hand column, 118th Observation Squadron, Privates First Class", A),
        source(P+"1951", TRADE, "Broadcasting–Telecasting: Combat News", None, "Broadcasting Publications; World Radio History",
               "1951-02-12", "PDF image 40, Hartford station photograph caption; middle initial, transmitter staff tenure and later reserve rank", C),
        source(P+"1944", YEARBOOK, "Broadcasting Yearbook, 1944", None, "Broadcasting Publications; World Radio History",
               "1944", "PDF image 49, list of broadcaster personnel in military service; Ruel Luckingham, WTIC, Army lieutenant", C),
    ]
    orgs = [
        dict(key=P+"radio", canonical_name="WTIC (Hartford)", historical_name="Station WTIC", aliases=["WTIC Hartford"],
             organization_type="radio station", sector="journalism_and_media", city="Hartford", state_or_region="Connecticut",
             country="United States", normalization_notes="Historical Hartford station. The 1931 album credits The Travelers as operator; no separate payroll or modern owner is attributed."),
        dict(key=P+"squadron", canonical_name="118th Observation Squadron, Connecticut National Guard",
             historical_name="118th Observation Squadron, 43rd Division Aviation", organization_type="National Guard aviation unit", sector="military",
             state_or_region="Connecticut", country="United States",
             normalization_notes="The unit is named as printed in 1939. Do not merge it with the facing column’s 118th Medical Regiment or the 242d Coast Artillery, or infer a later successor unit."),
    ]
    cases = {
        6: ("Ruel M Luckingham", 466, "not_started", 0, "high_confidence", "documented_prewar_employer_found", None,
            "The distinctive name and M. agree in the OSS index, 1939 Guard roster and 1951 trade report. A 1944 trade roster puts the same WTIC employee in the Army as a lieutenant; the 1951 trade report and the 1939 PFC entry establish an independently documented military career consistent with the indexed captain. The much younger Junior identified separately in 1951 is not assigned the early credits. No complete Army protected-field match is asserted.",
            "Box 466 and Connecticut Guard unit records: identify his first federal posting, commission and OSS transfer date; check whether the broadcaster retained his position during military service and whether another civilian job intervened.",
            ("1944",), [
                result("radio", "WTIC", "Transmitter technical staff member", "employment", "high", B,
                       "Directly documented in 1931; later sources corroborate the station connection", "documented_prewar",
                       "The station’s 1931 album includes Ruel Luckingham on the transmitter technical staff. Broadcasting–Telecasting's 1951 report independently describes 22 years on that staff.",
                       "This establishes prewar employment, not exact start or end dates, uninterrupted wartime employment, or WTIC as the final civilian employer. The staff title is broader than a formal engineering appointment.",
                       ("wtic", "1951"), ("1944", "index"), field="named", location=("Hartford", "Connecticut", "United States")),
                result("squadron", "118th Observation Squadron, 43rd Division Aviation", "Private first class", "military_assignment", "high", A,
                       "Listed in the 1939 state Guard roster", "documented_prewar",
                       "Connecticut’s 1939 National Guard volume lists Ruel M. Luckingham as a private first class in the 118th Observation Squadron, 43rd Division Aviation.",
                       "The right-hand roster is the aviation unit; several other units appear on the page. This is early Guard service, not the first federal or OSS posting, and cannot be counted as civilian employment.",
                       ("guard",), ("index", "1944", "1951"), location=(None, "Connecticut", "United States")),
            ]),
    }
    bundle = assemble(db, started, completed, docs, orgs, cases, prefix=P, page=285,
                      reviewer="Before OSS: prewar transmitter staff, correctly aligned Guard roster and rank chronology")
    for document in bundle["sources"]:
        document["access_date"] = "2026-12-01"
    bundle["research_attempts"][0]["query_text"] = ("Ruel M. Luckingham; exact initialized name and grade; OSS and Army variants; "
        "Connecticut National Guard, WTIC and wartime broadcasting-personnel rosters; senior and junior disambiguation.")
    bundle["research_attempts"][0]["rejection_reasons"] = ("The printed short field produced no padded comparison; the literal Army name census is discovery only. "
        "The 1951 job tenure and 1944 directory do not establish either uninterrupted work or a last pre-OSS employer. "
        "Neither the regiment name in the facing column nor the younger later namesake is transferred to this profile.")
    return bundle


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database", type=Path, required=True)
    p.add_argument("--started", required=True)
    p.add_argument("--completed", required=True)
    a = p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle = build(db, a.started, a.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
