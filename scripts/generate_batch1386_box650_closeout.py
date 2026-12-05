"""Reconcile Box 650 across two pages and distinguish education, intake and work."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import historical_entry_date
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, P = "2026-12-05", 650, "b1386-box650-"
OUT = ROOT / f"research/evidence-box650-closeout_batch-1386_{DATE}.json"
REVIEWER = "Before OSS: Box 650 documentary review"
CONFIRMED, UNRESOLVED, PROBABLE = "confirmed", "unresolved", "probable"
CONFLICT, IDENTITY, OCCUPATION = "conflicting_sources", "needs_identity_review", "occupation_only_found"
EARLY, OPEN = "documented_prewar", "temporal_relation_uncertain"
ENTRY, RESERVE = "enlistment", "enlisted_reserve_corps"
HENRY_L, WALTER, WILLIAM_ARMY, WILLIAM_NAVY, ARTHUR_C = 2, 17, 18, 19, 21
BOUNDARY, MARCUS = 46, 9
SHORT, NEGATIVE = {19, 27}, {19, 22, 27}
HENRY_ID = (
    "Dartmouth identifies Henry Lithgow Roberts as a Yale-trained historian who served "
    "in the Navy and OSS. Haimson's memorial uses Henry L. Roberts and independently links "
    "Yale and OSS duty in Romania. Marine officer Morgan Cary's recollection corroborates "
    "the Romania assignment. The July 1944 reserve register has two Henry L. Roberts ensigns; "
    "one has a compatible birth-year entry, but neither corroborates the indexed identifier "
    "in the OCR comparison. The entry for the indexed lieutenant cannot yet be established "
    "from the Box 650 jacket or signed naval orders; retain a probable match."
)

# Frozen as read in the 650 crops; 46 is on printed page 394.
ROWS = {
    46: ("H B Roberts", "Caf-5", UNRESOLVED, ARCHIVE, (),
         "The same-grade H. B. Robert ends differently in Box 649, and the next Henry B. Roberts has a distinct military grade. No original jacket establishes a name expansion or duplicate.",
         "Compare both civilian jackets and the separately filed Henry B. service papers before linking any names."),
    1: ("Henry B Roberts", "T-5", CONFIRMED, TEMPORAL, (),
        "The exact Army record dates Enlisted Reserve Corps entry and records the automobile manufacturing category 902. It is not an active-duty order, an aircraft category, or the name of a carmaker.",
        "Find active-duty and OSS orders and an independently named automotive workplace."),
    2: ("Henry L Roberts", "Lt", PROBABLE, TEMPORAL, ("dartmouth", "haimson", "cary", "thesis", "navy1944"),
        HENRY_ID, "Verify the commission and first duty date, and obtain any dated civilian employment before service."),
    3: ("Irving Roberts", "CPC-3", UNRESOLVED, ARCHIVE, (),
        "The distinctly printed CPC-3 grade is not a job title or a link to a same-name professional.",
        "Find the civilian appointment, dated specialty and a second identifier."),
    4: ("Joe B Roberts", "Pvt", CONFIRMED, TEMPORAL, (),
        "The Army card dates June 1943 intake and records a combined chauffeurs/drivers category. Joe B. is not expanded to Joseph or linked to the separate lieutenant.",
        "Verify driver employment and first unit through a dated application or order."),
    5: ("John R Roberts", "2nd Lt", UNRESOLVED, ARCHIVE, (),
        "A frequent name and indexed grade do not establish the branch, commissioning history, or a civilian employer.",
        "Compare protected number with commissioning papers and find independent biographical anchors."),
    6: ("Joseph B Roberts", "Lt", UNRESOLVED, ARCHIVE, (),
        "The lieutenant cannot inherit evidence from the nearby Joe B. Roberts private filing with a different protected field.",
        "Read the lieutenant's commission and signed chronological statement."),
    7: ("Kenneth A Roberts", "", UNRESOLVED, ARCHIVE, (),
        "The unranked name has no independently documented employment bridge.",
        "Obtain signed full name, locality and dated work history."),
    8: ("Lucille T Roberts", "T-2", UNRESOLVED, ARCHIVE, (),
        "The grade is preserved without expansion into a specific occupation. The name has no secure pre-OSS employer match.",
        "Read appointment and earlier employment entry in the personnel jacket."),
    9: ("Marcus Roberts", "S/Sgt", CONFIRMED, OCCUPATION, (),
        "The exact February 1941 card predates formal OSS and records a general-farm-hands category. It does not name a farm or identify the immediately preceding posting.",
        "Find a census or dated employment statement naming the farm and trace Army assignments to OSS."),
    10: ("Martha L Roberts", "SP-7", UNRESOLVED, ARCHIVE, (),
         "The exact grade cannot assign a civilian specialty, employer, or same-name federal job.",
         "Check the civilian application, original grade explanation and dated work history."),
    11: ("Martin M Roberts", "Capt", UNRESOLVED, ARCHIVE, (),
         "Matching or near-matching officer names do not establish a verified rank and protected-field match.",
         "Verify branch, commissioning order and last earlier posting."),
    12: ("Mary E Roberts", "Caf-4", UNRESOLVED, ARCHIVE, (),
         "The many same-name filings cannot be resolved by CAF grade alone.",
         "Seek full names, locality and signed employer history."),
    13: ("Odie G Roberts Jr.", "T-4", CONFIRMED, TEMPORAL, (),
         "The exact suffix-bearing Army card dates October 1942 intake and records animal and livestock farm hands. It does not name a ranch or indicate self-employment.",
         "Find an independently dated ranch or farm record and initial OSS duty date."),
    14: ("Paul Roberts", "Lt Col", UNRESOLVED, ARCHIVE, (),
         "Name and index rank alone do not attach a wartime officer chronology or earlier profession.",
         "Cross-check original protected field and commissioning papers before attributing an earlier role."),
    15: ("Ralph G Roberts Jr.", "T/Sgt", CONFIRMED, TEMPORAL, (),
         "The July 1943 Army card records a category that includes both secondary-school teachers and principals. Neither a specific position nor a school is identified.",
         "Find a school directory or contract tied to the suffix-bearing person and verify first assignment."),
    16: ("Roberta J Roberts", "Caf-5", UNRESOLVED, ARCHIVE, (),
         "No public employer record independently links the common surname, middle initial and civilian grade.",
         "Check signed name and pre-OSS work history in the jacket."),
    17: ("Walter Roberts", "", UNRESOLVED, IDENTITY, ("walter-memoir",),
         "Walter R. Roberts recounts a Harvard Law School research post and transition to the Coordinator of Information's foreign-information work. The account does not establish that he is this index filing or that the work was followed by OSS.",
         "Find an OSS name, appointment or box check independent of the COI and OWI chronology before attaching either role."),
    18: ("William A Roberts", "Pvt", CONFIRMED, TEMPORAL, (),
         "Exact February 1943 Army intake records a file-clerks category. The literal clipped note docume gives no employer; the separately indexed CBM has a different protected field.",
         "Read document noted in the Army jacket and find the named office and dated first OSS assignment."),
    19: ("William A Roberts", "CBM", UNRESOLVED, ARCHIVE, (),
         "Different grade and protected field distinguish this filing from the Army private. A negative Army padding comparison is not evidence about Naval service.",
         "Find the original naval rating and assignment in muster and personnel records."),
    20: ("William B Roberts", "", UNRESOLVED, ARCHIVE, (),
         "The ungraded B. filing cannot inherit an Army record from either nearby William A. filing.",
         "Obtain full signed name and an independent civilian or wartime anchor."),
    21: ("Arthur C Robertson", "1st Lt", "conflicting", CONFLICT, (),
         "Exact-field Army comparison repeats the substantive name conflict with the already reviewed separate Army identity. Its intake and occupation belong to the other Army record, not this filing.",
         "Compare the original Box 650 jacket and signed identifiers; do not auto-correct or merge."),
    22: ("Arthur R Robertson", "Pvt", UNRESOLVED, ARCHIVE, (),
         "The exact Army comparison finds no corresponding card. Neither C. Robertson's conflict nor a near-name file establishes this private's identity or occupation.",
         "Inspect original Army and OSS documents and corroborate the middle initial."),
    23: ("Charles W Robertson Jr.", "T-5", CONFIRMED, TEMPORAL, (),
         "The exact suffix-bearing Army card records November 1942 intake and a general-industry clerks category. It does not name the industry or workplace.",
         "Locate employer statement or directory and original start-of-duty order."),
    24: ("Elizabeth A Robertson", "P-2", UNRESOLVED, ARCHIVE, (),
         "Civilian grade and exact-name searches do not establish a recognized profession or an independently matched employer.",
         "Verify signed full name, earlier jurisdiction and employment from the civilian application."),
    25: ("Henry T Robertson", "", UNRESOLVED, ARCHIVE, (),
         "The many Henry Robertson variants lack matching personal or professional anchors.",
         "Check signed full name, locality and work dates before adopting a candidate."),
    26: ("Nancy J Robertson", "", UNRESOLVED, ARCHIVE, (),
         "The rankless filing and printed identifier do not substantiate the branches or professions appearing in namesake records.",
         "Verify the archival field's meaning and signed employment history."),
    27: ("Sterling C Robertson", "1st Lt", UNRESOLVED, ARCHIVE, ("salado",),
         "The comparison-only shortened Army field is negative. The 1941 Texas article discusses an earlier namesake and later residents; it does not establish a lieutenant's commission.",
         "Check original service number and orders; do not use the better-known earlier namesake's occupations."),
}

ARMY = {
    1: ("200742", "902", RESERVE, 174, "Manufacture of automobiles, not elsewhere classified"),
    4: ("230643", "736", ENTRY, 174, "Chauffeurs and drivers, bus, taxi, truck, and tractor"),
    9: ("030241", "316", ENTRY, 172, "Farm hands, general farms"),
    13: ("241042", "317", ENTRY, 172, "Farm hands, animal and livestock"),
    15: ("170743", "031", ENTRY, 171, "Teachers (secondary school) and principals"),
    18: ("200243", "117", ENTRY, 171, "File clerks"),
    23: ("041142", "118", ENTRY, 171, "General industry clerks"),
}


def verify(db, army_zip):
    indexed = db.execute("""
       SELECT s.source_page,s.source_row_number,s.display_name,coalesce(s.rank_raw,''),
              coalesce(s.notes_raw,''),s.archive_location,l.person_id,p.research_status,p.research_attempt_number
       FROM source_records s JOIN person_source_links l USING(source_record_id)
       JOIN person_entities p USING(person_id) WHERE s.box_number=? ORDER BY 1,2
    """, (BOX,)).fetchall()
    assert len(indexed) == len({i[6] for i in indexed}) == 28
    for page, r, name, rank, note, location, _, old, attempt in indexed:
        assert (page, name, rank, note, location, old, attempt) == (
            394 if r == BOUNDARY else 395, *ROWS[r][:2], "docume" if r == WILLIAM_ARMY else "",
            "230/86/39/04", CONFLICT if r == ARTHUR_C else ARCHIVE, 4 if r == ARTHUR_C else 2)
    assert {i[1] for i in indexed} == set(ROWS)
    boundary = db.execute("""SELECT l.person_id FROM source_records s JOIN person_source_links l USING(source_record_id)
                             WHERE s.source_page=394 AND s.source_row_number=29 AND s.box_number=649""").fetchone()
    assert boundary and boundary[0] not in {i[6] for i in indexed}
    # Distinct private fields are compared inside SQLite, not copied into the evidence bundle.
    assert db.execute("""SELECT count(DISTINCT serial_number_normalized) FROM source_records
                         WHERE source_page=395 AND source_row_number IN (18,19)""").fetchone() == (2,)
    compared = {i["row"]: i for i in compare(db, army_zip, 395, 395, True, True)["rows"] if i["row"] in ROWS}
    assert set(compared) == set(ARMY) | NEGATIVE | {ARTHUR_C}
    for r,c in compared.items():
        observed = [(m["name_alignment"], m["army_entry_date_code"], m["civilian_occupation_code"],
                     m["private_card_context"]["layout"]) for m in c["matches"]]
        expected = [("name_agrees", *ARMY[r][:3])] if r in ARMY else (
            [("name_conflict", "300142", "525", ENTRY)] if r == ARTHUR_C else [])
        assert (c["comparison_basis"], c["shared_identifier"], observed) == (
            "seven_digit_zero_padded_lead" if r in SHORT else "exact_eight_digit", False, expected), r


def roles(r):
    if r == HENRY_L:
        return [result("yale", "Yale", "History student", "student", "medium", B,
                       "Degrees dated 1938 and 1942; doctoral work in progress in December 1941", EARLY,
                       "Dartmouth's memorial records Henry Lithgow Roberts's undergraduate degree (1938) and doctorate (1942) at Yale. A December 1941 dissertation bibliography names his Yale history project.",
                       "Earlier Yale study is documented, but the individual's final academic term, Navy appointment and first OSS duty dates have not been ordered precisely. A degree is not employment.",
                       ("dartmouth", "thesis", "haimson"), ("cary", "navy1944"),
                       location=("New Haven", "Connecticut", "United States"))]
    if r not in ARMY:
        return []
    raw, code, layout, img, label = ARMY[r]
    date = historical_entry_date(raw)
    title = "Army Enlisted Reserve Corps entry" if layout == RESERVE else "Army enlistment (unit unknown)"
    timing = ("The reserve entry does not establish active-duty report date, a named unit or first OSS duty."
              if layout == RESERVE else "The card does not identify a unit or establish when OSS duty began.")
    grade, basis = ("high", EARLY) if r == MARCUS else ("medium", OPEN)
    return [
        result("army", "U.S. Army", title, "military_assignment", grade, A,
               "Recorded Army date", basis, f"The name- and protected-field-matching Army record dates {title.lower()} to {date}.",
               timing, ("army", "tech"), start=date),
        result(None, None, label + " (Army civilian category)", "unknown", grade, A,
               "Civilian category recorded at Army entry", basis,
               f"The Army card records civilian category {code}: {label}.", "The category does not identify a specific job, workplace or named employer.",
               ("army", f"code{img}")),
    ]


def documents():
    idx, army, tech, codebook = official()
    docs = [dict(index_doc(idx, P, 395, 1, BOX), locator="Printed p. 395, rows 1–27; Box 650; protected fields withheld"),
            dict(index_doc(idx, P, 394, 46, BOX), key=P+"index394"),
            dict(army, key=P+"army", locator="Private exact and comparison-only Box 650 field checks; protected fields withheld"),
            dict(tech, key=P+"tech", locator="Physical images 45–46; enlistment fields and Enlisted Reserve Corps cards")]
    for img in sorted({v[3] for v in ARMY.values()}):
        docs.append(dict(codebook, key=P+f"code{img}", stable_url=codebook["stable_url"]+f"#page={img}",
                         locator=f"Physical image {img}; original dated civilian occupation table"))
    return docs + [
        source(P+"dartmouth", "https://archive.dartmouthalumnimagazine.com/article/1972/12/1/deaths",
               "Deaths: Faculty, Henry Lithgow Roberts", None, "Dartmouth Alumni Magazine", "1972-12",
               "Faculty section; Yale degrees, wartime Navy and OSS service", B),
        source(P+"haimson", "https://doi.org/10.1017/S0037677900156773",
               "Henry L. Roberts, 1916–1972", "Leopold H. Haimson", "Slavic Review, Cambridge University Press", "1973-03",
               "Vol. 32, no. 1, pp. 225–227; Yale study and OSS service in Romania", C),
        source(P+"cary", "https://www.usmcu.edu/Portals/218/Herringbone%20Cloak%20-%20GI%20Dagger%20Marines%20Of%20The%20OSS.pdf#page=115",
               "Herringbone Cloak—GI Dagger: Marines of the OSS", "Major Robert E. Mattingly",
               "Marine Corps Command and Staff College; Marine Corps University", "1989",
               "Printed p. 93 and note 36; Morgan Cary's firsthand recollection corroborates identity context only", B),
        source(P+"thesis", "https://www.govinfo.gov/content/pkg/SERIALSET-10750_00_00/pdf/SERIALSET-10750_00_00.pdf#page=21",
               "List of Doctoral Dissertations in History Now in Progress, December 1941", "American Historical Association",
               "U.S. Government Printing Office; GovInfo digitization", "1943",
               "House Document 512, vol. 3, printed p. 11, entry 201; Henry Lithgow Roberts's Yale dissertation in progress in December 1941", A),
        source(P+"navy1944", "https://archive.org/details/registerofcommis144unit/page/n1105/mode/1up",
               "Register of Commissioned and Warrant Officers of the United States Naval Reserve",
               "Bureau of Naval Personnel", "U.S. Government Printing Office; Internet Archive facsimile", "1944-07-31",
               "Image n1105; two Henry L. Roberts ensigns; protected values withheld; comparison does not establish which, if either, is indexed", A),
        source(P+"walter-memoir", "https://law-journals-books.vlex.com/vid/voice-america-origins-recollections-69719005",
               "The Voice of America: Origins and Recollections", "Walter R. Roberts", "American Diplomacy; vLex copy", "2009-10-26",
               "Section I; Harvard research and COI foreign-information recruitment; no Box 650 link", C),
        source(P+"salado", "https://newspapers.swco.ttu.edu/server/api/core/bitstreams/4c416ca6-6b6f-47d0-97da-35ac29a4d557/content#page=4",
               "Big Spring Daily Herald: Salado article", None, "Big Spring Daily Herald; Texas Tech Southwest Collection",
               "1941-02-14", "Physical image 4; incompatible earlier Texas figure and surname context, not military identification", C),
    ]


def build(db, army_zip, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Completion precedes start.")
    verify(db, army_zip)
    cases = {}
    for r, (name, _, identity, status, refs, match, followup) in ROWS.items():
        checked = (*refs, "army") if r in set(ARMY) | NEGATIVE | {ARTHUR_C} else refs
        cases[r] = (name, BOX, CONFLICT if r == ARTHUR_C else ARCHIVE, 4 if r == ARTHUR_C else 2,
                    identity, status, None, match, "Box 650: " + followup, checked, roles(r))
    orgs = [existing_org(db, P+"army", ARMY_ID),
            existing_org(db, P+"yale", "918dedde-f9d1-5db1-8304-5c218a06b9b5")]
    bundle = assemble(db, started, completed, documents(), orgs, {r:d for r,d in cases.items() if r!=BOUNDARY},
                      prefix=P, reviewer=REVIEWER, page=395)
    boundary = assemble(db, started, completed, [], [], {BOUNDARY: cases[BOUNDARY]},
                        prefix=P, reviewer=REVIEWER, page=394)
    for field in ("affiliations", "claims", "person_updates", "research_attempts"):
        bundle[field] = boundary[field] + bundle[field]
    for a in bundle["research_attempts"]:
        r = int(a["key"].rsplit("-", 1)[1])
        name, _, _, _, _, notes, _ = ROWS[r]
        a.update(query_text=f'Box 650 documentary review: "{name}"; '+("; ".join(cases[r][8]) or "printed index and prior candidate assessment"),
                 query_variant_type="box650_documentary_review", rejection_reasons=notes,
                 candidate_sources_rejected=int(r in {BOUNDARY, 5, 6, WALTER, WILLIAM_NAVY, 20, ARTHUR_C, 22, 27}))
    for u in bundle["person_updates"]:
        priority, manual = db.execute("SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
                                      (u["person_id"],)).fetchone()
        u["archival_review_priority"], u["manual_review_required"] = priority, manual
    for doc in bundle["sources"]:
        doc["access_date"] = DATE
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--army-zip", type=Path, required=True)
    parser.add_argument("--started", required=True)
    parser.add_argument("--completed", required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle = build(db, args.army_zip, args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
