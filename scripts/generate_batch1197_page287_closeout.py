"""Save the remaining page 287 reviews without treating failed linkage as no employment."""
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
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1197-p287-close-"
OUT = ROOT / "research/evidence-page287-closeout_batch-1197_2026-12-01.json"
I, R, T = "needs_identity_review", "requires_archival_review", "needs_temporal_review"
CASES = {
    3: ("Charles J Lynn", (43, 2), I, "Charles J. Lynn / Charles Lynn; sergeant, early Army, OSS, and civilian occupation",
        "The protected field as printed is short. Padding it yields one candidate, not an exact eight-digit match. Two of 43 literal Army names have J.; neither a separately verified locality nor the preceding unit ties the candidate's early professional category to this filing.",
        "Obtain the complete signed Army field and exact first unit and compare earlier work before accepting the padded lead.", ()),
    4: ("Robert B Lynn", (66, 4), I, "Robert B. Lynn / Robert Lynn; captain in OSS or Army, 1940 employment and contemporary wartime records",
        "Four of 66 literal names have B.; the padded comparison is negative. The published Bureau of Medicine history records a same-name hospital apprentice in the Navy at Iwo Jima, not a linked OSS captain.",
        "Verify full B., signed captain appointment, service branch and dated civilian work. Do not assign the Navy hospital apprentice's duties to this captain.", ("navymed",)),
    5: ("Alton C Lyon", (0, 0), R, "Alton C. Lyon / Alton Lyon; military and city-directory variants and early employment",
        "The ungraded source supplies a shortened field but the padded comparison is negative, and the literal Army census finds no Alton Lyon. Obituary and municipal-index results surfaced other Alton C. names, not a matching signed filing.",
        "Read the full C. and surname on the original application and confirm a branch or hiring office and first locality before a directory match.", ()),
    6: ("Charles H R Lyon", (33, 1), I, "Charles H. R. Lyon / Charles H Lyon / Charles Lyon; wartime captain and documented prior occupation",
        "One of 33 literal Army names agrees with the recorded middle information, but the padded comparison is negative. Neither a captain search nor a broader Charles Lyon hit supplies a corroborating posting or both initials in a dated work source.",
        "Verify the two middle identifiers on the commission and obtain assignment and prior-locality evidence before accepting a Charles Lyon name.", ()),
    8: ("Howard C Lyon", (5, 0), I, "Howard C. Lyon / Howard Lyon; wartime PFC and civilian employment",
        "None of five literal Army names agrees on C. and the exact protected-field comparison is negative. Cemetery and regional records have insufficient corroborating context to connect a particular Howard Lyon to this filing.",
        "Verify full C., first unit and an independent dated locality before identifying a work record.", ()),
    9: ("John E Lyon", (51, 4), I, "John E. Lyon / John Lyon; wartime first lieutenant and employer search",
        "Four of 51 literal Army names agree on E., but the exact field finds no match in the comparison corpus. A regional association directory entry and a merchant-navy result do not document a wartime OSS lieutenant.",
        "Check the original commission and first unit and require dated locality or civilian-work corroboration from a separate source.", ()),
    10: ("Louise A. L. Lyon", (0, 0), T, "Louise A. L. Lyon / Louise A. Lyon / Louise Anne Lyon; OSS, Puyallup, housing appointments and National Housing Agency chronology",
         "The obituary explicitly associates Louise Anne Lyon with OSS in 1944 and with earlier secretarial work. The index adds an unexplained L. A later official record is consistent with the intelligence career but does not resolve the initials or the earlier hiring office. The National Housing Agency named in the obituary did not exist on the reported hiring date.",
         "Obtain the signed full name and first OSS posting; seek the dated housing-agency appointment and any predecessor reassignment before naming an employer or direct transfer.", ("louise-obit", "later", "eo", "housing")),
    13: ("Sumner J Lyon", (1, 0), I, "Sumner J. Lyon / Sumner Lyon; prewar directory and employment, exact-name wartime context",
         "The one literal Army name does not agree on J. and there is no protected field. Scattered Sumner or Lyon hits in directories and newspapers do not independently identify this ungraded original.",
         "Verify complete J., dates and first locality; compare a dated city directory or federal appointment only after the signed identity is known.", ()),
    14: ("Elizabeth A Lyons", (0, 0), I, "Elizabeth A. Lyons / Elizabeth Lyons; wartime CAF-3 appointment, clerk and occupation searches",
         "A 1922 Waltham municipal listing identifies an exact-initialed housekeeper, but it gives no shared age, locality or continuity with the wartime CAF-3 filing. A local name index adds no linking evidence.",
         "Verify complete A., civilian hiring office and prior locality; do not assign the Waltham occupation based on a name match.", ("waltham",)),
    15: ("James Lyons", (192, 0), I, "James Lyons; civilian CU-5, wartime OSS and federal employment",
         "The original supplies no middle initial or protected field. There are 192 literal Army names, while the CU-5 notation does not identify a hiring office, branch, occupation or earlier employer.",
         "Obtain signed middle name, hiring jurisdiction or first station, and corroborate against a dated civilian application.", ()),
    18: ("John J Lyons", (283, 56), I, "John J. Lyons; P-2 civilian filing, earlier institutional or legal work and wartime OSS",
         "Fifty-six of 283 literal Army names have J. and the civilian P-2 line has no protected field. Neither wartime institutional searches nor the adjacent enlisted Junior-suffix filing identifies this person's employer.",
         "Compare appointment type, full J., signed suffix and dated locality against both John J. files without merging them.", ()),
    21: ("Romaine J Lyons", (0, 0), R, "Romaine J. Lyons / Romaine Lyons; CAF-3, state and newspaper archives, obituary and earlier work",
         "The Army census is uninformative for this civilian grade. A similarly named obituary lead was inaccessible at its direct item, and the lead does not corroborate J., a wartime hiring office or earlier work. No inference is made from a memorial listing.",
         "Request the original CAF-3 appointment, complete J., and dated civilian locality. Seek a library copy of a contemporary directory or newspaper only after disambiguation.", ()),
    26: ("Bowman M MacArthur", (0, 0), R, "Bowman M. MacArthur / Bowman McArthur / Bowman Mac Arthur; early war and work history",
         "No literal Army name or exact protected-field result. General MacArthur material and surname-first results for people with Bowman as the family name do not corroborate this original's first name or pre-OSS role.",
         "Read full M. and verify forename order, branch and pre-appointment locality in the signed file.", ()),
    27: ("John P Macaulay", (5, 0), I, "John P. Macaulay / Macauley / MacAuley; signed spelling and earlier naval or Army affiliation",
         "The Macaulay and ungraded Macauley originals share a protected field, but the distinct warrant-grade entry does not. None of five literal Macaulay Army names has P., and the exact comparison is negative. The short printed note is kept as written.",
         "Compare the two possibly duplicate signed packets and the literal note; seek an independent first posting and preserve the differently numbered warrant grade as separate.", ()),
    28: ("Edward Macauley", (1, 0), I, "Edward Macauley / Edward MacAuley; official War Shipping Administration registers, OSS and earlier occupations",
         "The federal handbook documents a retired Navy captain with this name in the War Shipping Administration. This ungraded OSS filing does not supply a rank, protected field or dated locality linking that administrator. The literal Army name does not settle a Navy or civilian identity.",
         "Verify a signed grade, Navy background and first OSS appointment or liaison context before attaching the federal administrator's career.", ("shipping",)),
    29: ("Hugh O Macauley", (0, 0), I, "Hugh O. Macauley / MacAuley / Macaulay; wartime PFC and 1940 occupation",
         "No literal Army name or exact protected-field hit. A much later Maryland court index supports a name variant as a possible lead, not a wartime appointment or employer.",
         "Confirm full O., branch, wartime posting and a separate dated locality before using a state-directory or occupational record.", ("maryland",)),
    30: ("John P Macauley", (7, 0), I, "John P. Macauley / Macaulay; printed warrant officer junior grade and earlier work",
         "None of seven literal Macauley Army names agrees on P. The protected field and grade differ from the two ungraded originals. The contemporary Comptroller General decision supports the warrant-grade reading, not this individual's earlier work or Army posting.",
         "Compare signed warrant appointment, complete P. and first unit; do not absorb this filing into the ungraded surname-variant pair.", ("warrant",)),
    31: ("John P Macauley", (7, 0), I, "John P. Macauley / Macaulay / MacAuley; ungraded file and surname variant",
         "This ungraded field is shared with Macaulay in the same box. The exact comparison is negative, and none of seven literal Macauley Army names has P. This is a possible duplicate, not a verified merger or evidence for the separately numbered warrant officer.",
         "Compare both signed versions and the dated first posting; retain separate histories until the archival overlap is documented.", ()),
    37: ("Oswald MacCarthy", (0, 0), I, "Oswald MacCarthy / Oswald McCarthy; major, wartime Allied and U.S. records",
         "No literal Army name or padded hit. An Australian memorial discovery uses a different spelling and adds a middle name, but the direct item was unavailable. No documented rank or dated posting ties it to this original.",
         "Verify full name, national service and first posting in the signed file. Do not normalize nationality or branch from a name variation.", ()),
    38: ("Lee M MacCormack", (0, 0), R, "Lee M. MacCormack / Lee McCormack; naval motor-machinist notation and pre-service occupation",
         "No literal Army name or padded hit. The abbreviated rating is a naval research clue, not a preceding civilian trade. The retrieved Navy and Coast Guard surname records do not confirm this person's ship or earlier work.",
         "Verify the full M., branch and rating on a signed muster, then identify a prior civilian occupation independently.", ()),
    39: ("Charles MacDaniels", (0, 0), I, "Charles MacDaniels / Charles Mac Daniels / Charles McDaniels; technician, early occupation and local archives",
         "No literal Army name or protected comparison. A Cornell-area period directory instead records Laurence H. MacDaniels; that is not grounds to attach an academic job or a relationship to Charles.",
         "Confirm signed surname spelling, full forename and technician's first unit; use an independent dated locality to identify earlier work.", ("ithaca",)),
    42: ("Everett W MacDonald", (0, 0), R, "Everett W. MacDonald / Everett McDonald; naval motor machinist, wartime muster and earlier occupation",
         "The short printed field is outside the exact and seven-digit comparison scope. A naval-style rating and unrelated maritime surname hits do not identify a matching ship, date or earlier employer.",
         "Check complete service field, full W., branch, ship and dates in the original and a separate muster; do not infer civilian mechanical work from the rating.", ()),
    43: ("John W MacDonald", (18, 0), I, "John W. MacDonald / John McDonald; wartime major, official archives and early occupation",
         "None of 18 literal Army names agrees on W. and padding produces no hit. Other majors and later legal-name results lack a shared dated locality or full wartime identity.",
         "Verify full W., branch and major appointment, then independently corroborate a dated assignment or before-service workplace.", ()),
    44: ("Olga C MacDonald", (0, 0), I, "Olga C. MacDonald / Olga McDonald; CAF-3, 1940–41 directories and earlier work",
         "The Chelmsford area directory supplies a close-name lead associated with a local coal business; the digitized text varies on the given-name spelling. No signed wartime appointment, second locality or independent marker ties that lead to the CAF-3 original.",
         "Verify complete C., civilian office and documented pre-appointment locality. Do not assign a coal-company affiliation or list this filing in an industry category without corroboration.", ("chelmsford",)),
    45: ("Robert H MacDonald", (12, 3), I, "Robert H. MacDonald / Robert McDonald; wartime agency and civilian occupations",
         "Three of 12 literal Army names agree on H.; the five-character field has no eligible exact or padded comparison. Nearby Robert W. and later same-name material do not confirm an earlier job for this ungraded original.",
         "Verify full H., original identifier type and appointed office or first unit; do not reuse an adjacent Robert W. candidate.", ()),
}


def build(db, census, comparison, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (census["payload_sha256"], census["army_records_audited"], census["source_page"]) != (*pin, 287):
        raise ValueError("Use the pinned page 287 census.")
    if (comparison["payload_sha256"], comparison["source_records_scanned"]) != pin:
        raise ValueError("Use the pinned protected-field comparison.")
    cohort = db.execute("""SELECT s.source_row_number,p.research_attempt_number FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.source_page=287 AND p.research_status='not_started'""").fetchall()
    if len(cohort) != len(CASES) or set(cohort) != {(r, 0) for r in CASES}:
        raise ValueError("Recheck the page 287 first-review scope.")
    for row, (_, counts, *_) in CASES.items():
        actual = census["counts_by_printed_row"][str(row)]
        if (sum(actual.values()), actual.get("middle_agrees", 0)) != counts:
            raise ValueError(f"Recheck the literal name census at 287/{row}.")
    exact, padded = "exact_eight_digit", "seven_digit_zero_padded_lead"
    outcomes = {(a["row"], a["comparison_basis"], a["shared_identifier"], len(a["matches"])) for a in comparison["rows"]
                if a["page"] == 287 and a["row"] in CASES}
    if outcomes != (
        {(r, exact, False, 0) for r in (8, 9, 26, 29)}
        | {(r, exact, True, 0) for r in (27, 31)}
        | {(r, padded, False, 0) for r in (4, 5, 6, 37, 38, 43)}
        | {(3, padded, False, 1)}
    ):
        raise ValueError("Recheck the exact, padded and shared comparisons.")
    paired = db.execute("""SELECT a.source_row_number,b.source_row_number,a.serial_number_normalized=b.serial_number_normalized
        FROM source_records a JOIN source_records b ON a.source_page=b.source_page AND a.source_row_number<b.source_row_number
        WHERE a.source_page=287 AND a.source_row_number IN (27,30,31) AND b.source_row_number IN (27,30,31)
        ORDER BY 1,2""").fetchall()
    if paired != [(27, 30, 0), (27, 31, 1), (30, 31, 0)]:
        raise ValueError("Recheck the three distinct printed filings before continuing.")
    index, army, *_ = official()
    docs = [
        dict(index, key=P+"index", stable_url=index["stable_url"]+"#page=287", archival_identifier="RG 226, Entry A1-224, boxes 469–470",
             locator="PDF image 287; original spellings, suffixes and grades"),
        dict(army, key=P+"army", locator="Pinned literal Army census and protected-field comparisons; absence is not proof of nonservice"),
        source(P+"navymed", "https://www.marines.mil/portals/1/Publications/FMFRP%2012-12-II%20History%20of%20Medical%20Dept%20of%20U.S.%20Navy%20in%20WW%20II-Vol%20II.pdf#page=113",
               "History of the Medical Department of the United States Navy in World War II, volume II",
               "Bureau of Medicine and Surgery", "U.S. Navy; U.S. Marine Corps digital reprint", None,
               "PDF image 113; Robert B. Lynn, HA2c, USN, not a prior OSS employment source", A),
        source(P+"louise-obit", "https://www.legacy.com/us/obituaries/washingtonpost/name/louise-lyon-obituary?id=5979206",
               "Louise A. Lyon obituary", None, "The Washington Post / Legacy.com", "2011-10-30",
               "Career paragraph: earlier clerical work, reported August 1940 employment offer and 1944 OSS entry", C),
        dict(source(P+"later", "https://www.archives.gov/files/research/jfk/releases/2018/104-10427-10090.pdf#page=10",
                    "Declassified intelligence personnel reference to Louise Lyon", "Central Intelligence Agency", "National Archives", None,
                    "PDF image 10, later personnel reference only; not an OSS or hiring record", A),
             archival_identifier="104-10427-10090"),
        source(P+"eo", "https://www.govinfo.gov/content/pkg/FR-1942-02-26/pdf/FR-1942-02-26.pdf#page=1",
               "Executive Order 9070: Consolidating the Housing Agencies and Functions of the Government Into the National Housing Agency",
               "Franklin D. Roosevelt", "Federal Register / Government Publishing Office",
               "1942-02-24", "7 FR 1529, February 26, 1942; Executive Order 9070; creation of the National Housing Agency", A),
        source(P+"housing", "https://www.archives.gov/research/guide-fed-records/groups/207.html",
               "General Records of the Department of Housing and Urban Development, RG 207", "National Archives", "National Archives",
               None, "Section 207.5, history of the National Housing Agency and predecessor organizations", A),
        source(P+"waltham", "https://upload.wikimedia.org/wikipedia/commons/c/cd/Waltham_annual_listing_%28IA_walthamannuallis1922walt%29.pdf#page=194",
               "Waltham annual listing, 1922", "City of Waltham", "Waltham; digitized volume", "1922",
               "PDF image 194; exact-initial candidate in municipal occupations table, not linked to the OSS filer", A),
        source(P+"shipping", "https://www.govinfo.gov/content/pkg/GOVPUB-PR32_5000-47d7523761143ec5bc07fd1f5918ae2e/html/GOVPUB-PR32_5000-47d7523761143ec5bc07fd1f5918ae2e.htm",
               "Handbook of Emergency War Agencies", "United States Government", "Government Printing Office / GovInfo", None,
               "War Shipping Administration, Deputy Administrator for Labor Relations, Manning, Training, and Recruitment", A),
        source(P+"maryland", "https://msa.maryland.gov/megafile/msa/transer/t5100/t5190/000000/000002/pdf/mdsa_t5190_2.pdf#page=42",
               "Equity and tax sales index", None, "Maryland State Archives", None,
               "PDF image 42, 1966 Hugh O. MacAuley entry; name context only", A),
        source(P+"warrant", "https://www.gao.gov/products/b-22937",
               "B-22937, 21 Comp. Gen. 826", "Comptroller General of the United States", "Government Accountability Office", "1942-02-28",
               "Discussion of the Act of August 21, 1941; distinguishes warrant officer junior grade from commissioned second lieutenant", A),
        source(P+"ithaca", "https://www.tcpl.org/sites/default/files/content/archive/ICD_1930L-R.pdf#page=18",
               "Ithaca city directory, 1930", None, "Tompkins County Public Library", "1930",
               "PDF image 18, Laurence H. MacDaniels entry, exclusion only", B),
        source(P+"chelmsford", "https://chelmhist.org/DirectoryFiles/1940-41_Polk_Directory.pdf#page=25",
               "Polk's 1940–41 directory: Chelmsford", "R. L. Polk & Co.", "Chelmsford Historical Society (digital copy)",
               "1940", "Printed p. 140, PDF image 25, Chelmsford business listing; identity context only", C),
    ]
    descriptions = {}
    for row, (name, _, status, _, note, action, refs) in CASES.items():
        box = 469 if row <= 21 else 470
        identity = {I: "ambiguous", R: "unresolved", T: "probable"}[status]
        context = ("army", *refs)
        records = []
        if row == 10:
            records = [result(None, None, "Secretarial and administrative work", "employment", "medium", C,
                 "Reported for 1930–1940; no individual appointments dated", "documented_prewar",
                 "An obituary for the likely OSS match reports earlier secretarial and administrative jobs in Seattle and Tacoma, without identifying the employers.",
                 "The obituary places this work before reported OSS entry in 1944. The individual job dates and employer names are unknown, and the printed L. remains unexplained.",
                 ("louise-obit",), ("index", "later"), start="1930", end="1940", field="unnamed",
                 location=(None, "Washington", "United States"))]
        descriptions[row] = (name, box, "not_started", 0, identity, status, None,
                             note, f"Box {box}: {action}", context, records)
    bundle = assemble(db, started, completed, docs, [], descriptions, prefix=P, page=287,
                      reviewer="Before OSS: original page 287, Army comparisons, and bounded case-specific archival review")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    for attempt in bundle["research_attempts"]:
        row = int(attempt["key"].rsplit("-", 1)[1])
        attempt.update(query_text=f"Printed p. 287/{row}: {CASES[row][3]}; public NARA/CIA discovery and Army comparison.",
                       query_variant_type="archival_research_and_disambiguation", rejection_reasons=CASES[row][4])
    update, = [u for u in bundle["person_updates"] if u["research_status"] == T]
    bundle["claims"].append(dict(
        key=P+"10-housing-chronology", person_id=update["person_id"], claim_type="other_pre_oss_affiliation",
        claim_text="The obituary's August 1940 date and National Housing Agency name conflict with the agency’s creation in February 1942.",
        evidence_paraphrase="The obituary reports a federal housing job offer in 1940. Executive Order 9070 created the agency it names in 1942; the original hiring office and acceptance of the offer are not established.",
        identity_match_assessment=update["identity_evidence"], match_notes="Probable identification; the indexed L. remains unexplained.",
        temporal_assessment="The official date contradicts the combination of stated hiring date and agency name, not the possibility of federal housing work for a predecessor. Do not backdate or choose a predecessor.",
        source_quality=A, claim_confidence="conflicting", publication_status="conflicting",
        sources=[dict(source_key=P+"louise-obit"), dict(source_key=P+"eo", support_type="contradicts"),
                 dict(source_key=P+"housing", support_type="context_only"), dict(source_key=P+"index", support_type="context_only")]))
    warrant = next(a for a in bundle["research_attempts"] if a["key"] == P+"attempt-30")
    next(u for u in bundle["person_updates"] if u["person_id"] == warrant["person_id"]).update(
        personnel_category="warrant_officer", commissioned_officer=False)
    return bundle


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for flag in ("database", "comparison", "name-census"):
        p.add_argument("--"+flag, type=Path, required=True)
    for flag in ("started", "completed"):
        p.add_argument("--"+flag, required=True)
    args = p.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle = build(db, json.loads(args.name_census.read_text()), json.loads(args.comparison.read_text()),
                       args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
