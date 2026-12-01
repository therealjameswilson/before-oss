"""Record source limits and individual archival questions for page 285."""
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

P = "b1195-p285-close-"
OUT = ROOT / "research/evidence-page285-closeout_batch-1195_2026-12-01.json"
I, R = "needs_identity_review", "requires_archival_review"

# Each entry records a reviewed outcome, not a negative conclusion about
# employment. Counts refer to literal given name and surname in the Army file.
CASES = {
    1: ("John P Luciani", (4, 0), I, "John P. Luciani / John Peter Luciani; enlisted Army, wartime cemetery and occupation",
        "Four literal Army names do not include the printed P. The exact printed field is also shared with the Michael Luciano row and returns no card. Cemetery and contemporary namesake discovery do not independently identify the original or disambiguate the shared field.",
        "Compare both signed dossiers separately, full middle name and first posting. Find a dated workplace under the corroborated name.", ()),
    2: ("Michael Luciano", (16, 0), I, "Michael Luciano / Lucky Luciano; Office of Strategic Services and Navy intelligence",
        "The printed nickname is explicitly uncertain. The New York Municipal Archives identifies Charles 'Lucky' Luciano, not this Michael Luciano; waterfront naval-intelligence references do not identify this filing. No Army card supports the field shared with John P. Luciani. Do not merge or assign any career from Charles Luciano.",
        "Inspect both signed dossiers and establish whether the nickname and the field were added by the indexer; verify branch and earlier work separately.", ("luciano",)),
    4: ("Frank C Luck", (3, 1), I, "Frank C. Luck; World War II Army lieutenant, obituary and yearbook",
        "One of three literal Army names has C., but the exact comparison is negative. Nearby names in veterans lists and late local publications lack a first commission or independently corroborated early employer.",
        "Confirm the full middle name, commission and initial duty locality before using a directory or discharge record.", ()),
    5: ("Henry W Lucker", (1, 0), I, "Henry W. Lucker / Henry Luecker; wartime naval service, 1940 work and obituaries",
        "The one literal Army name does not give W. and the padded comparison is negative. Earlier census indexes and naval commander results do not bridge the alternative spelling or show pre-service work for this filing.",
        "Recover the complete name and effective service rating; compare Lucker and Luecker only against separate period evidence.", ()),
    7: ("Herold F Luckow", (0, 0), R, "Herold F. Luckow / Herold Luckow / Harold Luckow; wartime military and 1940 work",
        "The original visibly prints Herold, which is not corrected to Harold. Neither literal Army census nor accessible local obituary leads link a full F. and wartime assignment to the OSS line.",
        "Read signed spelling, full middle name and initial locality; then search the relevant employment or directory records.", ()),
    8: ("Sam G Lucy", (0, 0), R, "Sam G. Lucy / Sam Lucy / Samuel G. Lucy; lieutenant colonel, wartime Army and prewar employment",
        "No literal Army name or padded candidate. Other Army and government results do not establish that this lieutenant colonel used Samuel or a similar surname. The rank does not identify a previous unit.",
        "Obtain the signed full name, service branch and first commission; then compare the initial unit orders and any work statement.", ()),
    10: ("Paul H Ludington", (1, 0), I, "Paul H. Ludington / Paul Ludington; wartime Army technician, obituary and college archive",
         "The only literal Army name does not supply H., and the exact protected comparison is negative. Newspaper hits use Ludington as a place; institutional discovery did not produce a readable same-person item. Neither establishes work or enrollment.",
         "Find complete H., unit and signed posting before using period press or a college archive.", ()),
    12: ("Wilma Ludwickowski", (0, 0), R, "Wilma Ludwickowski / Wilma Ludwikowski / Wilma Ludwickowska; early federal work and OSS",
         "No literal Army result or independently corroborated prewar occupation for this civilian-grade filing. Variant surname queries did not establish a dated appointment under an alternative spelling.",
         "Find signed spelling, first civilian appointment office and locality; use them to locate a pre-appointment personnel or directory record.", ()),
    13: ("Franklin M Ludwig", (3, 1), I, "Franklin M. Ludwig / Franklin Ludwig; Navy wartime roster, earlier printing or occupation",
         "One of three literal Army names has M.; the padded check did not match. The inspected congressional result concerns Franklin E., and the naval casualty search did not verify Franklin M. Do not infer earlier civilian printing from a possible interpretation of PRTR2C.",
         "Determine the branch, signed rating and first unit; separate any military printing duties from pre-service employment.", ()),
    14: ("Helen Ludwig", (1, 0), I, "Helen Ludwig; OSS civilian employment, German-resistance and federal variants",
         "The blank middle field is not evidence that the CAF-4 Helen N. Ludwig on the next line is the same person. One literal Army name and German-resistance results do not establish an OSS match; the inspected resistance study discusses another given name.",
         "Check both files independently for full name, grade, office, locality and dated prior work; preserve two unmerged originals.", ()),
    15: ("Helen N Ludwig", (1, 0), I, "Helen N. Ludwig / Helen Naomi Ludwig; wartime CAF-4 and federal civil-service context",
         "The literal Army name does not give N. Matching cemetery and genealogical name leads do not verify that this filing is Helen Naomi, or establish her earlier work. Do not interpret the short index annotation or share evidence with the preceding ungraded Helen Ludwig.",
         "Use the signed full N., original annotation and hiring office to distinguish the two filings and locate pre-OSS work.", ()),
    16: ("William R Ludwig", (43, 3), I, "William R. Ludwig; OSS CAF-7, wartime department and Army namesake",
         "Three of 43 literal Army names agree on R. An institutional result for a same-initialed military captain is not corroboration for the CAF-7 record; its underlying biography was not successfully retrieved. There is no dated employer linked to this original.",
         "Verify full R., office, federal appointment and earlier employer; do not import military or education information from the caption-only lead.", ()),
    17: ("Bert K Ludy", (0, 0), R, "Bert K. Ludy / Bert Ludy / Ben Ludy; WWII civil service and radio industry",
         "The OCR and facsimile retain Bert. The reviewed contemporary radio accounts call the broadcaster Ben Ludy and do not give the indexed K. or P-2. Both a spelling error and two people are possible; do not attach the radio employment or correct the name.",
         "Obtain the signed name, grade and first agency. Confirm initials, wartime locality and name variation against a dated independent source before considering the broadcaster.", ("ludy",)),
    18: ("Otto F Luehr", (0, 0), R, "Otto F. Luehr / Otto Luehr / Otto Lühr; Army wartime and 1940 employment",
         "The exact field and literal Army name did not produce a card. Otto H. and German surname results are not the printed enlisted American-grade filing; they supply no first branch or employer for him.",
         "Confirm signed spelling, F., company and enlistment locality before accepting a locality or similarly named veteran.", ()),
    20: ("Harlan W Lufkin", (0, 0), R, "Harlan W. Lufkin / Harlan Lufkin; Navy, Coast Guard and earlier occupation",
         "The printed specialty is retained verbatim. No literal Army or padded candidate identifies the filing, which does not rule out service outside the Army. Related surname and ship-rating results do not independently establish his assignment or work.",
         "Read the signed rating and establish branch, posting and full W.; compare the correct service roster and earlier federal or commercial employer.", ()),
    21: ("Harvey C Lugar", (0, 0), R, "Harvey C. Lugar / Harvey Lugar / Harvey C. Luger; WWII archives, 1930–1940 occupation",
         "The accessible institutional and cemetery results point to different given letters or names; the literal Army census is negative. The ungraded index row has no corroborating employment or locality.",
         "Recover the signed spelling and C. with first locality, then examine matching prior civil or military records.", ()),
    23: ("John V Lukacs", (8, 0), I, "John V. Lukacs / John Victor Lukacs / Lukács; wartime Army and occupation",
         "None of eight literal Army names has V.; the exact protected comparison was also negative. Later publications or WWII recollections by similarly named historians do not identify this staff sergeant.",
         "Verify signed spelling, complete V., branch and unit plus an independently dated locality before using earlier occupation records.", ()),
    24: ("Edward Luke", (7, 0), I, "Edward Luke; second lieutenant, WWII officer notices and short names",
         "Seven literal Army names occur; no exact field supports one. Search results include an earlier British officer whose names include Edward Luke but whose surname is Bagot. No early employment or commission can be linked to this original.",
         "Read the signed identity, commissioning history and first unit; require a locality or birth year before selecting an earlier job record.", ()),
    25: ("Lintard C Luke", (1, 1), I, "Lintard C. Luke / Lintard Luke / Linthard Luke; wartime Army and locality",
         "One literal Army name agrees on C. and the zero-prefixed comparison returns it, but native lengths differ. No independently corroborated name and first unit has been reviewed to establish that the missing digit is a suppressed zero. No dated Army work category transfers.",
         "Compare the complete field in the signed OSS file with the original Army card and a second dated service or locality source. Preserve the printed length.", ()),
    26: ("Louise E Luke", (0, 0), R, "Louise E. Luke / Louise Elizabeth Luke; OSS, wartime work and institutional publications",
         "An author search uses the same initials but does not show a first appointment or relevant job for the ungraded original. Neither the literal Army name nor alternate forename discovery establishes an identity or earlier affiliation.",
         "Find signed E., first office and location; verify earlier work or authorship with period documentation under the same identity.", ()),
    27: ("Joseph F Lukitsch", (4, 3), I, "Joseph F. Lukitsch / Joseph Lukitsch; World War II captain, Army and oral history",
         "Three of four literal Army names agree on F.; the exact protected comparison is negative. An 80th Division Association interview describes a same-name radio operator, but provides neither the indexed captain grade nor an OSS transfer. The inspected Roanoke roster does not name Lukitsch. The radio role is not assigned.",
         "Compare signed F., first commission, wartime unit and location with the oral history or separate period roster before adding any prior affiliation.", ("lukitsch", "roanoke")),
    32: ("William B Lum", (14, 2), I, "William B. Lum; WWII Army, Hawaii and other local service rosters",
         "Two of 14 literal Army names agree on B.; no exact protected card resolves the PFC. Cemetery and institutional results with other initials or without B. cannot establish a first location or work. No ancestry or nationality is inferred from the name.",
         "Confirm full B., first location and unit; look for two independent identifiers and a dated work record.", ()),
    33: ("William Lumetta", (0, 0), R, "William Lumetta / Bill Lumetta; WWII Army, 1940 Detroit-area directory and employment",
         "No literal Army or exact-field candidate. A December 1940 Michigan newspaper names a different person, Michael Lumetta. Genealogical discovery and that notice do not identify the technician or his employer.",
         "Verify signed name and unit; if Detroit-area locality is corroborated, check the matching year’s city directory or signed registration.", ("lumetta",)),
    34: ("Frank B. M. Lummis", (0, 0), R, "Frank B. M. Lummis / Frank B. Lummis / Frank Lummis; military and government archives",
         "Both initials are visible and retained. The short protected comparison and literal Army census did not identify the filing. The inspected Marshall archival guide does not name Lummis; its search association is not an appointment or a date.",
         "Verify the complete double middle names and grade in the signed document; seek early government or civilian work independently.", ("marshall",)),
    35: ("Arleigh E Lund", (0, 0), R, "Arleigh E. Lund / Arleigh Lund; WWII enlisted Army, Minnesota and regional obituaries",
         "No literal Army or exact protected result. Regional Lund veteran and index notices do not independently establish the Arleigh or E. of this private. Do not use a shared surname to identify prior work.",
         "Verify complete E., enlisted branch and first enlistment place; seek a corresponding period directory and unit record.", ()),
    36: ("Donald E Lund", (10, 0), I, "Donald E. Lund; OSS, WWII Army and occupation in 1944",
         "None of ten literal Army names agrees on E. Regional war and cemetery sources are not sufficient to identify this ungraded filing. The printed annotation is retained and is not interpreted as a branch or transfer.",
         "Read signed complete E., original annotation and first office or unit; use an independent dated place before selecting any namesake record.", ()),
    37: ("Helmar A Lund", (0, 0), R, "Helmar A. Lund / Helmar Lund; Army technician and Minnesota–Wisconsin occupation",
         "The exact comparison and literal Army census were negative. Regional historical newspaper and obituary discovery retrieved Helmar with other surnames, not this technician; no usable employer or locality is established.",
         "Verify forename, complete A. and first post in the signed file, then search a region only if documented.", ()),
    38: ("Hilmer Lundbeck Jr.", (0, 0), I, "Hilmer Lundbeck Jr. / G. Hilmer Lundbeck Jr.; Swedish American Line, archives and prewar work",
         "Hugo Hammar’s 1931 diary identifies a cruise director named Lundbeck Jr. on Kungsholm. The Justice Department’s later index separates G. Hilmer Lundbeck and Junior; the Broneer finding aid gives only later correspondence. The original has no grade or locality and no wartime affiliation has been linked. Keep cruise direction as a promising lead, not an attached employer.",
         "Match the indexed Junior to the shipping executive in a signed wartime appointment or personnel file; then confirm employment dates and payroll using the ship line’s original records.", ("hammar", "fara", "broneer")),
    40: ("Ellen Lundgren", (0, 0), R, "Ellen Lundgren; OSS civilian grade, wartime foreign service and earlier employment",
         "The 1944 Foreign Service Journal hit does not name Lundgren in the available text. Swedish government materials use other given names and the surfaced missionary literature does not link the CAF-5 original to a first appointment or U.S. office.",
         "Confirm the signed name, employing wartime section and first locality before using an institution or country for the earlier-work search.", ()),
    42: ("Mary J Lundholm", (0, 0), R, "Mary J. Lundholm / Mary Lundholm; civilian wartime appointments and secretarial work",
         "The civilian grade does not establish a specific occupation. Army-association discovery names another Lundholm and the surfaced local period entry did not provide a same-person name and approved date. No named job is assigned.",
         "Find signed J., first civilian appointment and city; check the actual employers in a dated directory or appointment record.", ()),
    43: ("Alvin E Lundquist", (1, 1), I, "Alvin E. Lundquist / Alvin Lundquist; first lieutenant, Army Air Forces and UCLA chronology",
         "The 1955–56 UCLA catalog records a same-initialed Air Force major and academic appointment. That is after OSS, and the one literal Army name agreeing on E. does not match the exact protected field. Neither demonstrates first commission or pre-OSS schooling.",
         "Obtain first commission and signed work and education chronology. Use the later UCLA catalog only after an independently dated link to this lieutenant.", ("ucla",)),
    45: ("Marcus A Lungi", (0, 0), R, "Marcus A. Lungi / Marcus Lungi; wartime archival name and dated occupation",
         "No literal Army or independent institutional appointment. International surname matches do not identify the signer's nationality or employer, and the original supplies no grade or corroborating locality.",
         "Obtain signed spelling, full A., nationality if directly documented, and first duty locality before pursuing the appropriate archive.", ()),
}


def build(db, census, comparison, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (census["payload_sha256"], census["army_records_audited"], census["source_page"]) != (*pin, 285):
        raise ValueError("Use the pinned page 285 name census.")
    if (comparison["payload_sha256"], comparison["source_records_scanned"]) != pin:
        raise ValueError("Use the pinned, protected field comparison.")
    cohort = db.execute("""
        SELECT s.source_row_number,p.research_attempt_number
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE s.source_page=285 AND p.research_status='not_started'
    """).fetchall()
    if len(cohort) != len(CASES) or set(cohort) != {(r,0) for r in CASES}:
        raise ValueError("Recheck all remaining first-review profiles.")
    for row, (_, counts, *_) in CASES.items():
        actual = census["counts_by_printed_row"][str(row)]
        if (sum(actual.values()), actual.get("middle_agrees", 0)) != counts:
            raise ValueError(f"Recheck the literal name census at p. 285/{row}.")
    exact, padded = "exact_eight_digit", "seven_digit_zero_padded_lead"
    outcomes = {(r["row"], r["comparison_basis"], len(r["matches"])) for r in comparison["rows"]
                if r["page"] == 285 and r["row"] in CASES}
    if outcomes != ({(x,exact,0) for x in (1,2,4,10,18,23,24,27,32,33,35,37,43)} |
                    {(x,padded,0) for x in (5,8,13,20,34)} | {(25,padded,1)}):
        raise ValueError("Recheck exact and padded comparison results.")
    idx, army, *_ = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=285",
             archival_identifier="RG 226, Entry A1-224, boxes 466–467", locator="PDF image 285; original spellings and boxes"),
        dict(army, key=P+"army", locator="Pinned literal Army name census, exact comparison and nonbinding padded lead"),
        dict(source(P+"luciano", "https://a860-collectionguides.nyc.gov/repositories/2/resources/95",
                    "Charles ‘Lucky’ Luciano closed case files", "New York County District Attorney’s Office",
                    "New York City Municipal Archives", None, "Collection scope: Charles Luciano; not the source of a Michael Luciano identity", B),
             archival_identifier="NYC Municipal Archives REC.0062"),
        source(P+"ludy", "https://www.worldradiohistory.com/Archive-NAB-Publications/NAB-Reports/NAB-Reports-1942-Q2.pdf#page=97",
               "NAB Reports, 1942, second-quarter compilation", "National Association of Broadcasters", "World Radio History", "1942",
               "PDF image 97; Ben Ludy, WIBW in Topeka (not established as the indexed Bert K.)", B),
        source(P+"lukitsch", "https://www.80thdivision.com/oralhistories/Text_Conversions/LukitschJoseph-text.pdf#page=2",
               "Joseph Lukitsch oral history", "Joseph Lukitsch", "80th Division Veterans Association", None,
               "PDF image 2, early Army radio operator account; no direct OSS link or captain grade", B),
        source(P+"roanoke", "https://ossog.info/italy/roanoke.html", "Italian Operational Group: Roanoke Mission",
               None, "Office of Strategic Services Operational Groups historical site", None, "Mission roster; no Lukitsch entry", C),
        source(P+"lumetta", "https://digitize.gp.lib.mi.us/history/newspapers/gpreview/1940-44/40/1940-12-12.pdf#page=1",
               "The Grosse Pointe Review, December 12, 1940", None, "Grosse Pointe Public Library", "1940-12-12",
               "Front page news column, Michael Lumetta, not the indexed William", C),
        source(P+"marshall", "https://www.marshallfoundation.org/wp-content/uploads/2014/03/Marshall_Guide_v1_small.pdf#page=62",
               "Guide to the Collections, George C. Marshall Research Library", None, "George C. Marshall Foundation", None,
               "Wartime Pentagon collections; no literal Lummis result, not a personnel match", B),
        source(P+"hammar", "https://hammar.se/wp-content/uploads/2018/12/Hugo_Hammar_resedagbocker-1.pdf#page=158",
               "Hugo Hammar’s travel diaries", "Hugo Hammar", "Hammar family digital edition", "1931",
               "Diary 6, chapter 2, cruise on Kungsholm, entry describes a cruise director Lundbeck Jr.; no later OSS record", C),
        source(P+"fara", "https://www.justice.gov/nsd-fara/page/file/991961/dl#page=197",
               "Report of the Attorney General to Congress on the Foreign Agents Registration Act", "Department of Justice",
               "Department of Justice", "1950-06", "PDF images 196–197, separate name index entries for G. Hilmer Lundbeck and Junior", A),
        source(P+"broneer", "https://www.ascsa.edu.gr/index.php/archives/oscar-broneer-papers",
               "Oscar Broneer Papers", "American School of Classical Studies at Athens", "American School of Classical Studies at Athens",
               None, "Alphabetical correspondence, G. Hilmer Lundbeck 1959–1963; postwar lead only", B),
        source(P+"ucla", "https://registrar.ucla.edu/file/1cb25fcf-842e-446e-930d-93075a4a57c5#page=123",
               "University of California, Los Angeles, General Catalog 1955–56", "University of California",
               "UCLA Registrar", "1955", "PDF image 123, Alvin E. Lundquist, Air Force major on the Air Science staff", B),
    ]
    people = {}
    for row, (name, _, disposition, _, rationale, action, refs) in CASES.items():
        box = 466 if row <= 23 else 467
        identity = "unresolved" if disposition == R else "probable" if row in (25,38,43) else "ambiguous"
        people[row] = (name, box, "not_started", 0, identity, disposition, None, rationale, f"Box {box}: {action}", ("army", *refs), [])
    bundle = assemble(db, started, completed, docs, [], people, prefix=P, page=285,
                      reviewer="Before OSS: individual printed records, Army comparisons and period-source adjudication")
    for document in bundle["sources"]:
        document["access_date"] = "2026-12-01"
    for attempt in bundle["research_attempts"]:
        row = int(attempt["key"].rsplit("-", 1)[1])
        attempt.update(query_text=f"Printed p. 285/{row}: {CASES[row][3]}",
                       query_variant_type="archival_research_and_disambiguation", rejection_reasons=CASES[row][4])
    return bundle


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for flag in ("database", "comparison", "name-census"):
        p.add_argument("--"+flag, type=Path, required=True)
    p.add_argument("--started", required=True)
    p.add_argument("--completed", required=True)
    a = p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle = build(db, json.loads(a.name_census.read_text()), json.loads(a.comparison.read_text()), a.started, a.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
