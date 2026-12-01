"""Record the remaining individual source reviews for printed index p. 146."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1207-p146-closeout-"
OUT = ROOT / "research/evidence-page146-closeout_batch-1207_2026-12-01.json"
I, R = "needs_identity_review", "requires_archival_review"
DISCOVERY_FOUND = {2, 4, 7, 9, 13, 15, 16, 29, 30, 34, 41, 42, 45}
NAVY = "https://www.history.navy.mil/research/library/online-reading-room/title-list-alphabetically/n/negro-navy-1947-adminhist84.html"

# Printed name, box, literal Army population and agreeing middle count, status,
# search family, actual decision, next archival step, checked contextual sources.
CASES = {
    2: ("William R Fine",234,(19,1),I,"initialized name, Army and contemporary press",
        "One of 19 literal Army entries gives R.; four omit a middle marker. The saved Waterbury, Lewiston and Washington press leads do not independently corroborate the Army identity.",
        "Verify full R., first duty and a second dated locality before attributing a job.",()),
    4: ("William T Finger",235,(13,0),R,"enlisted Navy rating, Army exclusion check and Lincoln Times lead",
        "The index prints MoMM3; a Navy administrative history expands the rating as Motor Machinist’s Mate Third Class. The Army population has no T. and the padded comparison returned no hit. The 1943 Lincoln Times page was not accessible for independent corroboration. No prior posting or civilian job is established.",
        "Find a dated Navy muster, ship or shore assignment and transfer order; check whether the listed rating dates to OSS or earlier.",("navy",)),
    6: ("John G Finke",235,(5,0),I,"literal Finke and initialized wartime and work searches",
        "All five literal Army names carry a different middle initial. The ungraded original does not supply a separate locality or unit to justify attributing a namesake’s work.",
        "Find signed full G. and independently corroborate a prewar locality or wartime assignment.",()),
    7: ("Blanche Finley",235,(0,0),R,"civilian wartime work, federal register and newspaper discovery",
        "No literal Army name; the saved 1940 Dayton Forum page was inaccessible, and the Marion page is postwar. The source index gives no grade to use for disambiguation.",
        "Verify signed full name, initials if any, and first appointment independent of the press leads.",()),
    9: ("Robert M Finley",235,(77,8),I,"initialized service search and two Wilmington press leads",
        "Eight of 77 literal Army names agree on M. and six omit a middle marker. Neither saved 1945 Wilmington press page was accessible for checking a unit or a civilian locality.",
        "Require signed full M., plus two independently corroborating place, unit or service details.",()),
    11: ("Frank M Finn",235,(7,2),I,"Army, wartime personnel and postwar namesake screen",
         "Two of seven literal Army names give M. The padded field comparison did not return a hit, and a cemetery lead does not connect a prior job or wartime assignment to this particular filing.",
         "Check the original field type, signed full M. and a dated assignment; do not borrow history from John D. or John E. Finn.",()),
    13: ("John E Finn",235,(88,6),I,"Army, wartime press and lookalike name screen",
         "Six of 88 literal Army names agree on E. Several saved press pages also appeared for John D. Finn; that overlap does not establish a match. No signed E. and second identifier are independently verified.",
         "Resolve full E. and compare a dated workplace or unit plus an independent locality. Keep E. and D. separate.",()),
    14: ("Edward L Finnegan",235,(15,1),I,"initialized Army, Navy and wartime occupational discovery",
         "One of 15 literal Army names agrees on L., but the ungraded original has no independent matching unit or locality. Results for initials other than L. cannot establish early work.",
         "Verify signed full L. and the first dated military or civilian assignment against a different source.",()),
    15: ("John B Finnegan",235,(66,1),I,"captain, Army, Detroit campus roster and Evening Star wartime leads",
         "Only one of 66 literal Army names gives B., two omit a middle marker, and the padded comparison returned no match. The spelling and abbreviation Capt. do not identify a specific branch or posting. Two wartime press pages and a campus-roster page could not be independently checked for a match.",
         "Verify the complete commission or appointment and a second dated branch, locality or unit identifier.",()),
    16: ("Harry A Finney",235,(6,2),I,"initialized Army, Evening Star and adjacent original name comparison",
         "Two of six literal Army names give A.; the padded comparison has no hit. The adjacent Harry Alvin Finney filing is plausible but gives no independent documentary link. Newspaper date hits alone do not resolve either filing.",
         "Compare signed dossiers, locality and first duty for both Finney filings; do not merge or copy an employer yet.",()),
    17: ("Harry Alvin Finney",235,None,I,"full printed name, adjacent initialized filing and official Army name population",
         "The complete given-name field is outside the literal census. The neighboring Harry A. Finney filing matches in initials, but there are two Army entries in that initialized population and no verified link to this dossier.",
         "Compare both signed dossiers for the complete name, separate locality and earliest duty before proposing a merge.",("army",)),
    20: ("Carl Fioravanti",235,(0,0),R,"literal Army, wartime press and civilian occupation discovery",
         "The exact Army comparison and literal name census both returned no hit. The original has no grade or middle name. Modern surname hits and different given names do not identify a prior employer.",
         "Check whether Carl was the signed name, then find a first appointment and a separately dated prewar locality.",()),
    23: ("Jimmy Fiorelli",235,(1,0),I,"exact literal name, October 1945 padded Army lead and wartime search",
         "The single literal name retrieves an October 12, 1945 Army entry only after left-padding the printed field. That date follows OSS dissolution, and a padded match is not an exact service link. It supplies no pre-OSS affiliation.",
         "Verify signed name (do not expand Jimmy), field type and an independently dated assignment before October 1945.",()),
    24: ("Andre Louis Fiot",235,None,I,"complete French name, Army headstone discovery and federal publications catalogue",
         "A service transcription suggests Andre or Andra Louis Fiot, but spelling, signed unit and chronology are not independently verified. A federal catalogue credits Andre L. Fiot for an earlier edition of a French glossary; the catalogued edition is from 1976, not proof of pre-OSS State Department work.",
         "Check the signed OSS dossier, original Army appointment and accessible draft registration for the correct spelling, dates and civilian employer.",("fiot-gpo",)),
    25: ("Goodword D Firm",235,(0,0),R,"literal original wording, exact Army field and office discovery",
         "Neither the exact comparison nor literal Army name returned a hit. Search results treating the unusual name as generic words do not establish a second archival or workplace record.",
         "Verify the original signature and field type before trying spelling variants; seek a dated appointment and prior role.",()),
    27: ("Arthur S Fischer",236,(36,0),I,"initialized Army and service roster discovery",
         "None of 36 literal Army names gives S.; four leave the middle marker blank. The index is ungraded, and an uninitialed list cannot select the right Arthur Fischer.",
         "Obtain signed full S. and two independent markers, preferably locality and a dated workplace or unit.",()),
    28: ("Clarence H Fischer",236,(18,0),I,"initialized Army and wartime chronology screen",
         "No Army entry in the 18 literal-name population gives H. Two omit middle information. A similarly named prewar death-index lead cannot establish wartime identity or employment.",
         "First verify signed full H. and a wartime posting or application; then check an earlier institutional record.",()),
    29: ("Frederick W Fischer",236,(39,8),I,"initialized Army and separate Newark press discovery",
         "Eight of 39 literal Army names give W. The 1911 Newark page is shared discovery with Frederick N. Fischer and no contemporaneous workplace link is verified. Do not share identity between the two originals.",
         "Verify signed W., dated military or civil status and an independent locality before attempting a directory match.",()),
    30: ("Frederick N Fischer",236,(39,0),I,"initialized Army, service and working-age chronology",
         "None of 39 literal Army names gives N.; four omit the marker. The saved 1911 newspaper page is the same as for Frederick W. Fischer and cannot establish a match for either.",
         "Verify full signed N. and a separate dated prior job or locality. Keep both Frederick dossiers distinct.",()),
    33: ("Lawrence R Fischer",236,(23,3),I,"initialized Army, padded comparison and occupational timing search",
         "Three of 23 literal Army names give R., and one omits the marker. The padded comparison is negative. Present-day profession and business hits cannot establish work during the historical window.",
         "Verify signed full R., original identifier type and a dated early posting or workplace.",()),
    34: ("Mary A Fischer",236,(1,0),I,"civilian wartime records and early press discovery",
         "The one literal Army result gives a middle initial other than A. The saved 1921 New York Tribune item does not independently connect the ungraded index filing to an occupation or unit.",
         "Check full A., possible occupational paperwork, and a historically dated locality before adding civilian employment.",()),
    37: ("Douglas M Fish",236,(3,1),I,"initialized Army, exact OSS and early employment searches",
         "One of three literal Army entries gives M.; there is no exact field comparison. Search results pointing to wartime biographies and obituaries do not establish the match or an earlier job.",
         "Verify the signed M. and a wartime posting, then corroborate an earlier locality or workplace from a separate source.",()),
    38: ("Elizabeth F Fish",236,(0,0),R,"civilian wartime employment and initialized institutional searches",
         "No literal Army name. Later name and directory hits do not identify a wartime assignment or dated employment for this ungraded Elizabeth F. Fish filing.",
         "Seek a signed full F., first agency or assignment and a contemporaneous institutional record.",()),
    41: ("Charles N Fisher",236,(272,3),I,"Army cohort and shared newspaper or trade leads",
         "Three of 272 literal Army names give N. Seventeen lack a middle marker. The candidate trade and press pages also came back for Charles O. Fisher; none establishes this person's identity or occupation.",
         "Require full N. and two corroborating service, time or locality identifiers independent of name; keep the Charles filings apart.",()),
    42: ("Charles O Fisher",236,(272,4),I,"captain, Army cohort and contemporary trade and service leads",
         "Four of 272 literal Army names give O. The print only gives Capt.; none of the shared press and trade leads or differently initialed wartime results supplies a separate link to this officer.",
         "Verify signed full O. and the commissioned branch and dated assignment before attributing an earlier employer.",()),
    45: ("Frances E Fisher",236,(2,1),I,"civilian and wartime institution searches; postwar press check",
         "One of two literal Army entries gives E., but no separate corroborating link joins it to this ungraded original. The saved Evening Star page is from 1951 and did not establish pre-OSS work.",
         "Find a signed first appointment with full E. and a matching dated civilian work or prior service record.",()),
    46: ("Galen M Fisher",236,(0,0),I,"wartime Fair Play committee, contemporary JACL press and literal Army name",
         "The November 1942 Pacific Citizen records Galen Fisher as the Northern California Committee for Fair Play's executive secretary; a separate institutional account identifies the former missionary with that committee. Neither independently connects the ungraded Galen M. Fisher filing to a dated OSS role, and the press postdate does not establish pre-OSS sequence. No literal Army name was found.",
         "Compare Box 236's signed identity, committee chronology and first OSS connection with surviving Galen Merriam Fisher papers. Do not assign the committee job or presume pay.",("fisher-press","fisher-nikkei")),
}


def build(db, comparison, census, started, completed):
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (comparison["payload_sha256"], comparison["source_records_scanned"]) != pin or (
        census["payload_sha256"], census["army_records_audited"], census["source_page"]
    ) != (*pin, 146) or datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Recheck pinned page comparisons and timestamps.")
    pending = select_gaps(db, page=146, limit=50)
    if {x["row_in_page"] for x in pending["people"]} != CASES.keys() or pending["people_matching"] != len(CASES):
        raise ValueError("The remaining first-inspection population on p. 146 changed.")
    compared = {r["row"]: (r["comparison_basis"], len(r["matches"])) for r in comparison["rows"]
                if r["page"] == 146 and r["row"] in CASES}
    padded = "seven_digit_zero_padded_lead"
    if compared != {4:(padded,0),11:(padded,0),15:(padded,0),16:(padded,0),20:("exact_eight_digit",0),
                    23:(padded,1),25:("exact_eight_digit",0),33:(padded,0)}:
        raise ValueError("Recheck the page's applicable exact and padded comparisons.")
    fiorelli, = (r for r in comparison["rows"] if (r["page"], r["row"]) == (146, 23))
    hit, = fiorelli["matches"]
    if (hit["name_alignment"], hit["army_entry_date_code"]) != ("name_agrees", "121045"):
        raise ValueError("The only padded hit needs a separate date check.")
    idx, army, *_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=146",archival_identifier="RG 226, Entry A1-224, Boxes 234–236",
             locator="Printed p. 146, original names and ratings; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned p. 146 literal-name population and applicable Army field comparisons"),
        source(P+"navy",NAVY,"Bureau of Naval Personnel administrative history, no. 84", "Bureau of Naval Personnel",
               "Naval History and Heritage Command", "1947", "Logistics Support Company staffing: formal expansions of MoMM1/c, MoMM2/c and MoMM3/c", A),
        source(P+"fiot-gpo","https://www.govinfo.gov/content/pkg/GOVPUB-GP3-36c00389a6d3dba36f8e0faf8e30cebc/pdf/GOVPUB-GP3-36c00389a6d3dba36f8e0faf8e30cebc.pdf#page=168",
               "Monthly Catalog of United States Government Publications", "Government Printing Office", "GovInfo", "1976-11",
               "PDF image 168, English-French glossary entry credits Andre L. Fiot as original compiler; postwar bibliographic context only", A),
        source(P+"fisher-press","https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.015_%2325_Nov_19_1942.pdf#page=2",
               "Pacific Citizen, Vol. 15, No. 25", None, "Pacific Citizen", "1942-11-19",
               "PDF image 2, JACL conference report identifies Galen Fisher’s Fair Play committee title; not an OSS identity link", C),
        source(P+"fisher-nikkei","https://discovernikkei.org/en/journal/2022/12/1/9350/", "Discover Nikkei: wartime advocacy and links with Japan",
               None, "Japanese American National Museum, Discover Nikkei", "2022-12-01",
               "Paragraphs on the Fair Play committee and Fisher's missionary background; no linkage to this filing", B),
    ]
    outcomes = {}
    for row, (name,box,count,status,query,note,step,refs) in CASES.items():
        actual = census["counts_by_printed_row"].get(str(row))
        summary = None if actual is None else (sum(actual.values()), actual.get("middle_agrees", 0))
        if summary != count:
            raise ValueError(f"Recheck the literal Army population at source row 146/{row}.")
        outcome = "candidate_found" if row in DISCOVERY_FOUND else "no_result"
        prior = db.execute("""SELECT a.source_adapter, a.outcome, a.sources_reviewed
            FROM source_records s JOIN person_source_links USING(source_record_id)
            JOIN research_attempts a USING(person_id)
            WHERE s.source_page=146 AND s.source_row_number=?""", (row,)).fetchall()
        if prior != [("loc",outcome,0)]:
            raise ValueError(f"Recheck recorded LoC discovery at 146/{row}.")
        outcomes[row] = (name,box,"candidate_found" if row in DISCOVERY_FOUND else "in_progress",1,
                         "ambiguous" if status == I else "unresolved",status,None,note,f"Box {box}: {step}",
                         (("army",) if count is not None else ()) + refs,[])
    bundle = assemble(db, started, completed, docs, [], outcomes, prefix=P, page=146,
        reviewer="Before OSS: originals, literal Army comparisons, and documentary follow-up")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    for update, attempt in zip(bundle["person_updates"], bundle["research_attempts"], strict=True):
        row = int(attempt["key"].rsplit("-",1)[1])
        attempt.update(query_text=f"p. 146/{row}, {CASES[row][0]}: {CASES[row][4]}",
                       rejection_reasons=CASES[row][5],query_variant_type="archival_and_identity_followup")
        update["archival_review_priority"] = "high" if CASES[row][3] == I else "medium"
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database", "comparison", "name-census"):
        parser.add_argument("--"+flag, type=Path, required=True)
    for flag in ("started", "completed"):
        parser.add_argument("--"+flag, required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle = build(db, json.loads(args.comparison.read_text()), json.loads(args.name_census.read_text()),
                       args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n", encoding="utf-8")
