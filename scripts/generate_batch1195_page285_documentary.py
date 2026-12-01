"""Preserve Lunning's civilian chronology without backdating a federal agency."""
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

P = "b1195-p285-doc-"
OUT = ROOT / "research/evidence-page285-documentary_batch-1195_2026-12-01.json"
LOC = "https://tile.loc.gov/storage-services/service/mss/mfdip/2011/2011hop01/2011hop01.pdf#page=76"
HISTORY = "https://slaegtsbibliotek.dk/931148.pdf#page=116"
FEA = "https://www.archives.gov/research/guide-fed-records/groups/169.html"


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx, *_ = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=285",
             archival_identifier="RG 226, Entry A1-224, Box 467", locator="PDF image 285; Just Lunning, row 46"),
        dict(source(P+"school", HISTORY, "Meddelelser om dimitterede fra Herlufsholm, vol. 6, 1893–1993",
                    "N. E. A. Møller", "Herlovianersamfundet and Thaning & Appel; Danskernes Historie Online",
                    "1996", "Entry 1658, Just Lunning, printed p. 117 (PDF image 116); Harvard degrees, New York jobs, wartime and later appointments", B),
             archival_identifier="ISBN 87-413-6344-2; entry 1658"),
        dict(source(P+"hopkins", LOC, "Memoir of Mr. Frank Hopkins", "Frank Snowden Hopkins", "Library of Congress",
                    "2011", "PDF image 76, chapter on the 1946 State Department reorganization; meeting with Navy lieutenant Just Lunning after OSS transfer", B),
             archival_identifier="mfdipbib001706"),
        dict(source(P+"career-summary", None, "Just Lunning biographical memorandum in the Silvermaster file",
                    "Federal Bureau of Investigation, Washington Field Office", "Federal Bureau of Investigation",
                    "1946-08", "Part 65, report’s printed pp. 9–10; career-summary fields only; consulted in a public OCR transcription, scan not yet checked",
                    "D_correlative_or_secondary"),
             archival_identifier="FBI Silvermaster file, Part 65, Washington Field Office 100-17493, pp. 9–10",
             rights_notes="Employment chronology only. Public OCR is not a verified facsimile; unrelated personal data are not reproduced."),
        source(P+"fea", FEA, "Records of the Foreign Economic Administration (Record Group 169)",
               "National Archives and Records Administration", "National Archives and Records Administration", None,
               "Section 169.1, administrative history; Foreign Economic Administration established 25 September 1943", A),
    ]
    orgs = [dict(supplied_organization(db, key, oid, name), key=P+key) for key, oid, name in (
        ("college", "4b0261ed-1fe7-58cf-bbf3-c521c0b84164", "Harvard College"),
        ("law", "3d1888ab-d78e-5a6c-a6f9-b517448ae986", "Harvard Law School"),
    )]
    for key, name, org_type, sector, city, note in (
        ("labor", "New York State Department of Labor", "state government department", "state_or_local_government", None,
         "Period state agency, not the federal Department of Labor. The state is known; the office location is not established."),
        ("jensen", "Georg Jensen, Inc. (New York)", "silversmith and retail corporation", "business_and_industry", "New York",
         "New York corporation named in the directory; not merged with the Danish manufacturer or a modern successor. The later return to the firm is not pre-OSS evidence."),
    ):
        orgs.append(dict(key=P+key, canonical_name=name, historical_name=name.split(" (New York)")[0],
                         organization_type=org_type, sector=sector, city=city, state_or_region="New York",
                         country="United States", normalization_notes=note))

    cases = {
        46: ("Just Lunning", 467, "not_started", 0, "high_confidence", "verified_employer_found", None,
             "The unusual exact name and lieutenant grade in Box 467 agree with Hopkins's first-person account of Lunning in Navy uniform after OSS. The Herlufsholm entry independently places the same name in the Navy in 1944 and in State in 1946. The career summary separately corroborates Navy and OSS service; the printed index note is not interpreted as an alternate name.",
             "Box 467 and RG 169: establish the first OSS assignment, confirm the military and federal payroll intervals, and identify the federal predecessor agency. The first reported federal date is in 1942, but the Foreign Economic Administration itself was created in September 1943. Do not infer either the original agency or the immediate pre-OSS affiliation.",
             ("fea",), [
                 result("labor", "New York State Labor Dept.", "Employee; title not established", "employment", "high", B,
                        "Started in 1937", "documented_prewar",
                        "The Herlufsholm alumni directory records Lunning's employment at the New York State Department of Labor in 1937.",
                        "The two accounts agree on the state employer. The exact job title and end date remain leads until the original career memorandum is checked.",
                        ("school",), ("career-summary", "hopkins", "index"), start="1937", field="named",
                        location=(None, "New York", "United States")),
                 result("jensen", "Georg Jensen Inc., New York", "Employee; title not established", "employment", "high", B,
                        "From 1939, before wartime government work", "documented_prewar",
                        "The Herlufsholm directory records Lunning joining Georg Jensen Inc. in New York in 1939, before his wartime government work.",
                        "This was his last identifiable civilian employer before the intervening federal work, not immediately before OSS. The sources disagree with the federal agency's founding date, so his original federal office remains unassigned. The firm's postwar employment is a separate period.",
                        ("school",), ("career-summary", "fea", "hopkins", "index"), start="1939", last=True, field="named",
                        location=("New York", "New York", "United States")),
                 result("college", "Harvard College", "Undergraduate student, BA awarded 1932", "student", "high", B,
                        "Degree awarded in 1932", "documented_prewar",
                        "The Herlufsholm directory records his bachelor's degree from Harvard College in 1932.",
                        "This is schooling, not employment by Harvard College.", ("school",), ("career-summary",), end="1932",
                        location=("Cambridge", "Massachusetts", "United States")),
                 result("law", "Harvard Law School", "Law student, LLB awarded 1937", "student", "high", B,
                        "Degree awarded in 1937", "documented_prewar",
                        "The Herlufsholm directory records a Harvard Law School degree in 1937.",
                        "This is schooling, not employment by Harvard Law School; the start year is not taken from the unverified OCR.",
                        ("school",), ("career-summary",), end="1937", location=("Cambridge", "Massachusetts", "United States")),
             ]),
    }
    bundle = assemble(db, started, completed, docs, orgs, cases, prefix=P, page=285,
                      reviewer="Before OSS: New York civilian employment, OSS identity and federal agency chronology")
    for document in bundle["sources"]:
        document["access_date"] = "2026-12-01"
    bundle["research_attempts"][0]["rejection_reasons"] = (
        "The Foreign Economic Administration attribution at the start of the 1942 federal work is anachronistic. "
        "The first naval unit and date of OSS entry are not proved; the witnessed State Department transfer was out of OSS. "
        "The later tenure at Georg Jensen and any unsubstantiated interpretation of the index note are excluded."
    )
    bundle["research_attempts"][0]["research_notes"] += (
        " The OCR transcription suggests the roles of research investigator and assistant to the president, respectively. "
        "Check the original memorandum before treating exact titles or end dates as established."
    )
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
