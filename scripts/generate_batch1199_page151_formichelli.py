"""Record Formichelli's documented Army-to-OSS sequence without inventing a unit."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1199-p151-formichelli-"
OUT = ROOT / "research/evidence-page151-formichelli_batch-1199_2026-12-01.json"
BOARD = "https://digitalcollections.hoover.org/internal/media/dispatcher/331570/full#page=3"
BELVOIR = "https://home.army.mil/belvoir/3415/5681/8934/Fort_Belvoir_Host_to_History__2010_2nd_Ed.pdf#page=27"


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    index, *_ = official()
    docs = [
        dict(index, key=P+"index", stable_url=index["stable_url"]+"#page=151",
             archival_identifier="RG 226, Entry A1-224, Box 244", locator="Printed p. 151, row 21; protected field withheld"),
        dict(source(P+"board", BOARD, "Minutes of the OSS board examining commissioned personnel at Ile Rousse",
                    "Office of Strategic Services", "Hoover Institution Library & Archives, Millard Preston Goodfellow papers",
                    "1944-05-01", "PDF image 3, printed p. 1 of the 1 May session, paragraph V; protected field not transcribed", A),
             archival_identifier="HIA-GOODFELLOW-4-A-9-6-2"),
        source(P+"belvoir", BELVOIR, "Fort Belvoir: Host to History, second edition", None,
               "United States Army, Fort Belvoir", "2010",
               "PDF image 27, Engineer Officer Candidate School; independently confirms the school's historical name and site", B),
    ]
    orgs = [
        dict(supplied_organization(db, "army", "28a26f92-78af-5a1a-9c09-a843eb5975b4", "United States Army"), key=P+"army"),
        dict(supplied_organization(db, "engineers", "f2367526-082d-5cad-8156-c405c426f2e1",
                                   "United States Army Corps of Engineers"), key=P+"engineers"),
    ]
    match = ("The OSS board minutes give the same full name and first-lieutenant rank as the OSS index. "
             "Their protected number has the same digits after removing a single leading zero from the board transcription. "
             "No protected value is transcribed here; the dated board account is not a padded Army-enlistment search.")
    action = ("Box 244: check the signed career statement for civilian work before April 1942 and transfer orders for "
              "the exact Army duty station or unit behind the April 1943 OSS assignment.")
    cases = {21: ("Michael Formichelli", 244, "not_started", 0, "high_confidence", "requires_archival_review",
                  None, match, action, (), [
        result("army", "Army", "U.S. Army officer before OSS assignment", "military_assignment", "high", A,
               "Army entry in April 1942; OSS assignment in April 1943; effective day and last unit unknown",
               "strongly_date_bounded",
               "The wartime OSS board records Formichelli entering the Army in April 1942, earning a commission in November, and being assigned to OSS in April 1943.",
               "The board supports the broad military path into OSS. It does not name the exact duty station or unit he left or give a date of separation from the Army.",
               ("board",), ("index",), start="1942-04", immediate=True),
        result("engineers", "Engineer OCS at Fort Belvoir", "Engineer officer candidate; commissioned in November 1942",
               "military_assignment", "high", A, "Commissioned November 1942; training start date not given",
               "documented_prewar",
               "The OSS board records Formichelli's commission through the Engineer Officer Candidate School at Fort Belvoir in November 1942, before his April 1943 OSS assignment.",
               "This earlier Army training is not a civilian employer or necessarily his final Army post before OSS.",
               ("board",), ("index", "belvoir"), end="1942-11", location=("Fort Belvoir", "Virginia", "United States")),
    ])}
    bundle = assemble(db, started, completed, docs, orgs, cases, prefix=P, page=151,
                      reviewer="Before OSS: OSS board minutes, protected-field normalization, and official training history")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    bundle["research_attempts"][0].update(
        query_text="Michael Formichelli / Formichelli, Michael; first lieutenant, OSS roster, 1944 Hoover board minutes, Army entry and Fort Belvoir schooling, earlier civilian work.",
        rejection_reasons="The wartime board places Army service before OSS without identifying the immediately preceding unit. The board names no civilian employer for Formichelli; civilian occupations in adjacent paragraphs belong to different people.",
    )
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--started", required=True)
    parser.add_argument("--completed", required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle = build(db, args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
