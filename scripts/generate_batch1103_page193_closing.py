"""Preserve the last fifteen first-pass dispositions on printed page 193."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE
from scripts.generate_batch1097_page187_opening import C

P = "b1103-close-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page193-closing_batch-1103_2026-11-29.json"
BOX = 313
D = "D_correlative_or_secondary"
EDWARD = {26, 27}
WILLIAM = {23, 30}

# Row, ID, indexed name, identity status, performed discovery, evidence result, source keys.
ROWS = """23|e5040de4-bfdd-5684-94ec-f92b574d103d|William B. Hardin|ambiguous|Hardin/Harding, Second Air Division wartime casualties, archive and prewar job searches|The Second Air Division records James R. Hardin in the 93rd Bomb Group in April 1943, not William B. Hardin. The index provides no comparable field, age, or branch. The nearby William B. Harding is a distinct filing and the leads under that spelling cannot be imported.|airdivision
24|c3c39991-08ab-5bba-8621-6f2932a42633|Beatrice L. Harding|unresolved|Exact initial, unsuffixed name, WAC/WAAC, wartime officer and civilian searches|The cropped index grade reads 2nd Lt./. There is no corroborating wartime branch or occupation record, and the protected field is outside the eight-digit enlisted crosswalk. Do not assume Women's Army Corps from the name or expand the rank qualifier without evidence.|
25|61d489ae-eb9d-5ea5-a015-c9c5175be835|Clifford Henry Harding|unresolved|Full middle name and initial, technician fifth grade, wartime rolls and local employment discovery|The rendered row gives T/5, but unnamed and differently named technician entries do not establish this person. The London Gazette's Clifford Henry George Hands is a different surname, not a spelling correction. No earlier civilian occupation is established.|gazette
26|442a21a3-4eed-59de-8da4-34b9343c3315|Edward W. Harding|ambiguous|Exact name, Major variant, military and local veteran indexes, both Box 313 rows compared|Only this filing has a protected comparison field; the identically named adjacent filing alone prints Major. A local veteran index lists the exact name several times but gives no compatible second identifier. Keep both filings separate and do not propagate the rank.|erie
27|0fbb99b4-0383-5c13-89a0-91651d7e9876|Edward W. Harding (Major)|ambiguous|Exact name and rank, military and local veteran indexes, both Box 313 rows compared|Major is present on this row but not on the other Edward W. Harding row. Neither the local veteran index nor the differently initialed Army candidate independently bridges the two persons. Do not assign a pre-OSS role or copy the comparison field.|erie
28|0e67b43d-7a15-5548-b69f-c625980971a9|Francis A. Harding|ambiguous|Exact middle initial, Junior variant, military search and government directory comparison|The exact name in the 1976 federal campaign filing is far too late and has no wartime identifier. Other candidates carry a Junior suffix not on the index. No named prewar workplace is supported.|ford
29|6ea8a92b-c1dd-5915-8793-543c2df662c9|John S. Harding|ambiguous|Exact middle initial, Army/Navy, local veteran sources and exact protected-field official Army comparison|The eight-digit comparison field returned no hit in the official Army bulk index. A 1933 state death index has that name, but lacks a bridge to the wartime filing. A differently dated Canadian account does not supply the matching middle name and protected field.|army,pa
30|ba5599eb-439a-5efc-aabf-fd2062738efb|William B. Harding|ambiguous|Harding/Hardin, Army register, Norton company honor roll, federal payroll and contemporary collegiate directory|The exact name appears on an Army seniority list, a Norton Company Army roll, a 1944 Reconstruction Finance Corporation administrative payroll, and Dartmouth's 1946 class war directory. None provides the filing's protected comparison field or establishes which profile is his. Keep all pathways as competing leads; do not merge with William B. Hardin or adopt any employer.|ordnance,norton,rfc,dartmouth
32|064e7dc4-41fc-544d-a2a3-4bf68fa33714|Gordon J. Hardner|unresolved|Exact initial, Gordon Hardner, Harder/Hardener search aliases, official and directory discovery|The period directory result matches surname fragments and other forenames, not the full indexed name. No source corroborates an alternate surname, wartime role, or dated employer.|
33|292b552c-22f3-5dc2-aa31-8d1f83a2fc6f|Evalyn Hardoin|unresolved|Evalyn, Evelyn, Hardoin and Hardouin variants; military and period occupation sources|The located similar-name entries do not match the index exactly or link to its shorter protected field. Do not import a marital-name relationship, civilian job, or presumed service branch.|
34|32f0b221-fd7c-5f96-b8b9-5bf9704329ae|Alvin H. Hardt|ambiguous|Exact initial, Alvin Henry variant, Sergeant, Maryland archives and protected-field official Army comparison|The official Army bulk scan returned no exact eight-digit hit. A 1964 Maryland docket names an Alvin H. Hardt but does not identify the wartime sergeant or an employer; it is a locality lead only. Similar WWII veterans have different forenames or initials.|army,maryland
35|002268fb-aa65-505f-a9cc-0b51ff851e83|John W. Hardwick|ambiguous|Exact middle initial, Junior variant, 35th Division general orders and military namesake search|The general orders name John W. Hardwick Jr. in Signal Corps. The NARA row gives neither Junior nor a comparable identification field. A distinct colonial-era merchant and other military Hardwicks are not attributed. Preserve the military lead without assigning it.|hardwick
37|a524ea6d-eeb3-5038-9b0e-70d31a93778b|Mae Hardy|unresolved|Mae and May Hardy, exact OSS phrase, period employment and newspaper discovery|No searched material tied the unqualified name to a dated job and an independent wartime identifier. Do not choose an unrelated Mae or May Hardy biography or infer clerical work.|
38|0236230d-9369-5f0a-a9e4-f8d9a3b6ea9e|Ruth Hardy|ambiguous|Ruth Hardy and middle-initial variants, OSS and archived New England newspaper discovery|Andover papers include a Ruth Hardy but establish no matching wartime personal identifier or earlier named employer. A local news notice and its later retrospective do not identify the indexed person. Keep the profile distinct from Mae Hardy.|andover
44|76e9ba42-1b31-590e-837e-3d6891458a11|John H. Haring|ambiguous|John H. Haring, full middle-name variant, Army major, discharge and burial sources|An Army-major burial entry has the same name but does not reproduce the filing's protected identifier or give a dated pre-OSS role. A much earlier discharge for the same initials shows the namesake risk; a WWII John J. Haring is a different middle initial.|haring,discharge,80th"""


def build():
    supplied_index, bulk, *_ = official()
    sources = [
        dict(supplied_index, key=P + "index", access_date=DATE, locator="Original p. 193, Box 313; checked name and rank columns",
             archival_identifier="RG 226, Entry A1-224, Box 313"),
        dict(bulk, key=P + "army", access_date=DATE, locator="Official ASNEF bulk files, bounded page 193 comparison; protected fields withheld"),
    ]

    def src(key, url, title, creator, repository, date, locator, quality):
        sources.append(dict(source(P + key, url, title, creator, repository, date, locator, quality), access_date=DATE))

    src("airdivision", "https://secondairdivision.org/burials.htm", "Second Air Division Overseas Burials & MIA Roll",
        "Second Air Division Memorial Library", "Second Air Division association site", None,
        "Hardin, James R., 93rd Bomb Group; different given name and middle initial", D)
    src("gazette", "https://www.thegazette.co.uk/London/issue/37092/supplement/2660/data.pdf", "Supplement to the London Gazette",
        "The London Gazette", "The Gazette", "1945-05-25", "Printed p. 2660; the Commission entry is for Hands, not Harding", A)
    src("erie", "https://bcgslibrary.org/older/vetsList_ed.php?book=World+War+II+Vol.+4",
        "World War II veteran record index, volume 4", "Buffalo and Erie County genealogy library", "BCGS Library",
        None, "Harding, Edward W.; points to pp. 120, 138 and 184, underlying records not reviewed", D)
    src("ford", "https://www.fordlibrarymuseum.gov/sites/default/files/library/document/0034/324359008.pdf",
        "Filings – Reagan, Ronald: January 1976 (2)", "Citizens for Reagan filing", "Gerald R. Ford Presidential Library",
        "1976-01", "Schedule A; Francis A. Harding item is postwar and unlinked", A)
    src("pa", "https://www.phmc.state.pa.us/bah/dam/rg/di/r11_090_DeathIndexes/Death_1933/D-33%20H-J.pdf",
        "Pennsylvania death indexes, H–J", "Pennsylvania Department of Health", "Pennsylvania Historical and Museum Commission",
        "1933", "John S. Harding entry; predates OSS", A)
    src("ordnance", "https://www.archives.gov/files/foia/pdf/nprc-crg-part8-508.pdf", "Army Register, 1945",
        "U.S. War Department", "National Archives", "1945", "William B. Harding, seniority date 1 February 1940; comparator only", A)
    src("norton", "https://worldwartwoveterans.org/wp-content/uploads/2021/11/UNDER-OUR-FLAG-Norton-Company-Worcester-Massachusetts-1948-PDF-Book-WM.pdf",
        "Under Our Flag: Norton People in World War II", "Norton Company", "Company history, archived scan",
        "1948", "Army section, Harding, William B.; dates of hire and individual identity not established", B)
    src("rfc", "https://www.govinfo.gov/content/pkg/SERIALSET-10879_00_00-056-0666-0000/pdf/SERIALSET-10879_00_00-056-0666-0000.pdf",
        "Report of the Reconstruction Finance Corporation", "Reconstruction Finance Corporation", "Government Publishing Office",
        "1944", "Table 3, printed p. 18, employees as of March 31; William B. Harding, administrative assistant", A)
    src("dartmouth", "https://archive.dartmouthalumnimagazine.com/article/1944/1/1/dartmouth-war-directory", "Dartmouth War Directory",
        "Dartmouth Alumni Magazine", "Dartmouth", "1944-01", "Class of 1946, William B. Harding, AUS", B)
    src("maryland", "https://msa.maryland.gov/megafile/msa/transer/t5100/t5190/000000/000002/pdf/mdsa_t5190_2.pdf",
        "Maryland docket index", "Maryland government", "Maryland State Archives", None, "Printed p. 150, a 1964 docket entry; name only", A)
    src("hardwick", "https://worldwartwoveterans.org/wp-content/uploads/2024/10/36th-INFANTRY-DIVISION-General-Order-Part-1-of-12.pdf",
        "35th Infantry Division General Orders", "U.S. Army", "Digitized general orders, World War Two Veterans",
        "1945-04-21", "Section III, General Orders No. 27, John W. Hardwick Jr.; compare suffix only", A)
    src("andover", "https://mhl.org/sites/default/files/newspapers/ATM-1950-06-22.pdf",
        "Andover Townsman", "Andover Townsman", "Memorial Hall Library", "1950-06-22", "10 Years Ago column; June 1940 Ruth Hardy item", C)
    src("haring", "https://www.interment.net/united-states/virginia/veterans-burials/records.php?page=2291",
        "Veterans buried in Virginia", "Interment.net", "Interment.net transcription", None, "Haring, John H., U.S. Army major; unlinked comparator", D)
    src("discharge", "https://www.lscgg.org/pdfs/19000-plus-Discharges_Part-2.pdf", "Discharge abstract index",
        "Local historical society", "Local historical society transcription", None, "Haring, John H., 1899–1902 service; namesake comparator", D)
    src("80th", "https://www.80thdivision.com/GeneralOrders/80th_Awards-ALL_%2844-45%29_SortedAlpha.pdf",
        "80th Division general orders awards index", "80th Division Veterans Association", "80th Division Veterans Association", None,
        "General Orders no. 92, 1944; Haring, John J. is a different middle initial", D)

    public_match = {
        23: "The nearby William B. Harding is a separate filing; multiple namesakes cannot be matched without another identifier.",
        30: "Several wartime records carry this exact name but lack the independent identifier needed to select a match. Do not merge with the nearby William B. Hardin.",
        34: "The available contemporary and later references do not establish a match on the indexed protected field.",
        35: "The same initials occur in records with different suffixes. The index supplies no separate corroborating identifier.",
        44: "Sources with the same or similar name do not independently corroborate the protected comparison field or date of this filing.",
    }
    people, claims, attempts = [], [], []
    for line in ROWS.splitlines():
        row_s, pid, name, identity, inquiry, finding, keys = line.split("|")
        row = int(row_s)
        task = f"Inspect Entry A1-224, Box {BOX}, for a corroborating identifier and a dated earlier role."
        if row in EDWARD:
            task = "Inspect both Edward W. Harding folders in Box 313 for shared or distinct identifiers and the dated origin of the Major designation."
        if row in WILLIAM:
            task = "Read the Hardin and Harding folders in Box 313 separately; comparison of service branch, dates and protected identifiers must precede attribution of the military or civilian leads."
        if row in {29, 34}:
            task = "Check Box 313 and another official record series. No hit in the eight-digit Army series is not evidence of no service."
        if row == 24:
            task = "Read the folder and compare officer appointment records to establish branch and the full qualifier after the slash."
        refs = [dict(source_key=P + "index", support_type="context_only", locator_override=f"Printed p. 193/{row}, Box {BOX}")]
        refs.extend(dict(source_key=P + s, support_type="context_only") for s in keys.split(",") if s)
        status = "needs_identity_review" if identity == "ambiguous" else "requires_archival_review"
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=public_match.get(row, finding), research_status=status,
                           manual_review_required=True, archival_review_priority="high", next_action=task))
        rejected = row in {23, 25, 29, 44}
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 193/{row}, Box {BOX}: "{name}". {inquiry}.',
                             query_variant_type="page193_box313_person_and_period_discovery", attempt_number=1,
                             started_at=DATE + "T14:08:00-05:00", completed_at=DATE + "T14:16:00-05:00",
                             sources_reviewed=len(refs), outcome="source_reviewed", candidate_sources_rejected=int(rejected),
                             rejection_reasons=finding if rejected else None,
                             research_notes=finding, next_action=task, research_agent_version=VERSION))
        if keys:
            claims.append(dict(key=P + f"review-{row}", person_id=pid, claim_type="identity",
                               claim_text="The consulted record does not justify attributing a pre-OSS role to this filing.",
                               evidence_paraphrase=finding, identity_match_assessment=finding, match_notes=finding,
                               temporal_assessment="Neither an employment sequence nor an immediate pre-OSS relationship is established.",
                               source_quality=D if row in {23, 26, 27, 44} else C if row == 38 else A,
                               claim_confidence="low", publication_status="withheld_low_confidence", sources=refs))
    return dict(bundle_version=VERSION, reviewer="Before OSS page 193 archival reviewer", sources=sources, claims=claims,
                person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
