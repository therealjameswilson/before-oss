"""Distinguish a documented consular job from later OSS context and unlinked leads."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1197-p287-foreign-service-"
OUT = ROOT / "research/evidence-page287-foreign-service_batch-1197_2026-12-01.json"
JUNE = "https://afsa.org/sites/default/files/fsj-1944-06-june_0.pdf#page=13"
DECEMBER = "https://afsa.org/sites/default/files/fsj-1944-12-december_0.pdf#page=40"
AWARD = "https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=72"
NPS = "https://www.nps.gov/parkhistory/online_books/oss/chap5.pdf#page=9"
PARK_ARCHIVE = "RG 226, Entry 136, Box 153, Folder 1658"


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    index, *_ = official()
    docs = [
        dict(index, key=P+"index", stable_url=index["stable_url"]+"#page=287",
             archival_identifier="RG 226, Entry A1-224, Boxes 469–470", locator="Printed p. 287, rows 22, 25 and 33"),
        source(P+"june", JUNE,
               "Report of the Internment and Repatriation of the Official American Group in France, 1942, 1943, 1944, Part II",
               "Woodruff Wallner", "The American Foreign Service Journal / American Foreign Service Association",
               "1944-06", "Printed p. 291, PDF image 13, caption to the photograph of the Marseilles consular staff", B),
        source(P+"december", DECEMBER,
               "Foreign Service Officers and Employees Known to Be in the Military Service as of November 7, 1944",
               None, "The American Foreign Service Journal / American Foreign Service Association",
               "1944-12", "Printed p. 682, PDF image 40, Donald R. Macafee entry in the right column", B),
        dict(source(P+"award", AWARD, "Award of Bronze Star Medal: Donald R. MacAfee",
                    "Headquarters, Third Infantry Division, Office of the Commanding General", "National Archives",
                    "1944-11-16", "PDF image 72; name, rank, unit and dates only; personal fields withheld", A),
             archival_identifier="104-10165-10120"),
        dict(source(P+"parks", NPS, "OSS Training in the National Parks and Service Abroad in World War II",
                    "John Whiteclay Chambers II", "National Park Service", "2008",
                    "Chapter 5, p. 143 n. 30 (PDF image 9); citation of Capt. Stanley H. Lyson’s wartime report", B),
             archival_identifier=PARK_ARCHIVE),
        source(P+"nostanley", "https://ndlegis.gov/print/pdf/node/196#page=1",
               "Biography – Stanley W. Lyson", "North Dakota Legislative Assembly", "North Dakota Legislative Assembly",
               None, "Legislative biography for a different middle initial; exclusion-only", A),
        source(P+"crew", "https://exhibits.archives.marist.edu/files/original/50fa4b2d031d2b28f19e204494c2a36a11dd6bdf.pdf#page=27",
               "Columbia University crew team stats by year", None, "Marist University Archives and Special Collections",
               None, "PDF image 27, Gavin K. MacBain at position 7", B),
        source(P+"historic", "https://www.rothschilddesign.com/hp/documents/Macbain_Farm_Nomination_report.pdf#page=8",
               "MacBain Farm nomination report", None, "Historic preservation nomination report", None,
               "PDF image 8, distinct accounts of Gavin’s Columbia crew participation and Alastair’s wartime service", B),
        source(P+"akc", "https://images.akc.org/pdf/about/depts/archive/1944.pdf#page=84",
               "American Kennel Club delegates meeting minutes, September 12, 1944", "American Kennel Club",
               "American Kennel Club", "1944-09-12", "PDF image 84; entry for Gavin K. MacBain, Fort Worth Kennel Club delegate", B),
    ]
    employer = "American Consulate General at Marseilles"
    orgs = [dict(key=P+"consulate", canonical_name="United States Consulate General, Marseille",
        historical_name=employer, aliases=["American Consulate General from Marseilles"], organization_type="consular post",
        sector="federal_government", city="Marseille", country="France",
        normalization_notes="The wartime source identifies the Marseille post by the English spelling Marseilles. This is the consular office, not the detained group’s location or another U.S. post.")]
    cases = {
        22: ("Stanley H Lyson", 469, "not_started", 0, "high_confidence", "requires_archival_review", None,
             "The National Park Service identifies an archival report by Captain Stanley H. Lyson in OSS Schools and Training. That concordant name, grade and agency support this match. Stanley W. Lyson is a different record; do not adopt the legislator’s career.",
             f"Box 469: verify first assignment and previous work in the personnel file; use {PARK_ARCHIVE} as a wartime cross-reference, not as pre-OSS evidence.",
             ("parks", "nostanley"), []),
        25: ("Donald R Macafee", 470, "not_started", 0, "high_confidence", "documented_prewar_employer_found",
             ["Donald R. MacAfee", "Donald MacAfee"],
             "The wartime Army award agrees on the distinctive initialized name, links him to a Strategic Services section and fits the shorter protected field as an ending, not as an exact full identifier. The December Foreign Service roster independently joins the same initialized name with Army service. Wallner names Donald MacAfee among his consular colleagues; the roster supports that link. The rank recorded in the award is not the rank printed in the later index.",
             "Box 470 and Foreign Service appointment records: find consular appointment and end dates, repatriation return, Army entry and his first OSS task. Do not assume a direct transfer from the consulate.",
             (), [result("consulate", "American Consulate General from Marseilles", "Consular clerk", "employment",
                   "high", B, "Wartime consular staff identified in contemporary reporting on 1942–1944; exact tenure unknown",
                   "documented_prewar",
                   "Woodruff Wallner identifies Donald MacAfee as one of the clerks of the American Consulate General at Marseilles in his contemporary account of the detained diplomatic staff.",
                   "The civilian post is documented before the separately dated September 1944 Strategic Services duties. The sources reviewed do not document the consular job’s termination, exclude intervening civilian work, or give his OSS entry date.",
                   ("june",), ("december", "award", "index"), location=("Marseille", None, "France"), field="named")]),
        33: ("Gavin K Macbain", 470, "not_started", 0, "probable", "needs_identity_review", None,
             "The historic nomination and university rowing record identify Gavin’s Columbia participation; the 1944 kennel club minutes document another exact-name affiliation. No inspected source independently identifies this candidate as the OSS filing. His brother Alastair's explicit OSS evidence does not resolve Gavin’s identity.",
             "Box 470 and Columbia alumni or military personnel records: confirm full middle name, date or signed posting, and dated work before OSS; avoid treating club delegation or attendance as a job.",
             ("crew", "historic", "akc"), []),
    }
    evidence = assemble(db, started, completed, docs, orgs, cases, prefix=P, page=287,
                        reviewer="Before OSS: contemporaneous Foreign Service and Army records; independent institutional identity checks")
    searches = (
        '"Stanley H. Lyson"; NPS wartime notes; CIA and LoC name variants; earlier occupation, Army and city directories; Stanley W. exclusion.',
        '"Donald R. MacAfee" / Donald Macafee; OSS index; Army Division award in NARA; AFSA rosters and official wartime diplomatic staff; dated consular work.',
        '"Gavin K. MacBain" / Gavin Macbain; OSS, Army, Navy, Columbia, historical nomination, prewar occupations and 1944 kennel-club minutes.',
    )
    rejections = (
        "The NPS evidence concerns duties with the OSS, not before it. Stanley W. is a different initial and does not supply this career.",
        "Only the consular job is established by the sources. The award proves a later wartime assignment rather than the initial transfer. Retain the shorter index field as printed.",
        "Do not treat Alastair’s OSS service as Gavin’s, or call rowing, attendance or kennel club delegation employment.",
    )
    for doc in evidence["sources"]:
        doc["access_date"] = "2026-12-01"
    for attempt, query, reason in zip(evidence["research_attempts"], searches, rejections, strict=True):
        attempt.update(query_text=query, rejection_reasons=reason)
    return evidence


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database", type=Path, required=True)
    p.add_argument("--started", required=True)
    p.add_argument("--completed", required=True)
    args = p.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        b = build(db, args.started, args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
