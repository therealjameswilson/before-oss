"""Reproducible first-review outcomes for the final 28 filings on page 195."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE

P = "b1105-p195-close-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page195-closing_batch-1105_2026-11-29.json"
D = "D_correlative_or_secondary"

# U: no attributable lead beyond the index. A: comparison requires identity review.
# Names in this manifest are for searching only, not corrections to the printed rows.
ROWS = """2|4f2946b7-310f-59f2-9a09-da725e92fc69|Ann E. Harris|A|Ann E., Ann/Anne variants; official OSS and period civilian-directory and institution discovery|The index supplies the initial but no grade or protected field. Unsuffixed and later similar-name records do not establish an exact identity or dated employer. Do not infer a civilian job.|-
3|b3946406-21aa-51db-9a2d-c93056e1e403|Blanche Parke Harris|U|Full middle name, Blanche P. and Parke variants; official OSS and period newspaper, directory and institutional searches|Other Blanche Parke names do not establish this full indexed name with an independent wartime or earlier identifier. No earlier occupation or employer is attributable; do not treat Parke as a proven former surname.|-
4|fefc623f-8622-5967-9852-83f89f916173|Carl H. Harris|A|Exact middle initial, wartime and period vocational sources, Army Register and short-field comparison|The wartime division article names Carl D. Harris, a different middle initial. Patent discovery under Carl H. Harris supplies no protected comparison field or identifiable OSS sequence. No industrial employer or military assignment is attributed.|acorn
5|14ce6e36-9881-5f8d-8254-19d17cade4ff|Charles D. Harris|A|Exact middle initial and surname-first variants, WWII personnel sources and employment discovery|The available public leads do not match the initial together with an independent wartime identifier. Rank and identifier are blank in the index. No earlier occupation is attributable.|-
7|51573a2a-e149-5212-a483-7054df735043|Claude M. Harris|A|Exact and surname-first initials; Army Register and variant short-field Army-file check, with prior-job discovery|The shorter protected field is not eligible for the exact eight-digit crosswalk. An exploratory padding check returned no hit and does not establish lack of service. No source ties a specific WWII role or dated employer to the filing.|army
8|83a79956-2f49-5e95-9d4b-b2c86cdef24c|Donald Macra Harris|U|Printed Macra, speculative Macrae, MacRae and McRae variants; captain, British and U.S. WWII, Army Register and period occupation searches|The rendered source gives Donald Macra and Capt. The register's Donald Q. Harris does not establish the same initial or comparison field. No official link supports expanding Macra, identifying a branch, or dating an earlier assignment.|register,army
12|c2b8ed7c-a598-57aa-86c8-7e0ca3347632|Eric A. Harris|A|Exact initial and surname-first forms in U.S. and British wartime, library and civilian-source discovery|The similar-name institutional and military hits do not corroborate this exact initial together with another wartime identifier. The index gives neither grade nor branch; no occupation is established.|-
13|7a2a2c77-3173-58c4-b3e5-f379d88645ed|Ernestine G. Harris|A|Exact initial and unsuffixed variants, official OSS and period occupation and obituary searches|A much later same-name lead did not date a role before OSS. Other period records do not independently connect to the indexed initial. An earlier employer remains unverified.|-
15|0505e294-aee5-5d70-a0c0-2015975a17d8|Gladys Zalia Harris|U|Full Zalia, Gladys Z. and surname-first variants; official OSS, period newspapers and archival employment discovery|The full name and middle spelling are clear in the rendered name column. No independent wartime or earlier item tied to this exact name was found. Do not replace the spelling or infer an employer.|-
19|98de3a63-43db-5782-b984-0bc6ccf90611|Helen L. Harris|A|Exact L, unsuffixed Helen Harris, period directory and federal-record discovery|Later administrative and similar-name hits do not independently corroborate the index entry's identity, location, or earlier work. No dated occupation is attributed.|-
22|6f4e4c57-a4e5-58c5-8587-c32f76b57f2a|Jack S. Harris|A|Jack S., surname-first and John as a search alias only; Army Register, official OSS and period newspapers|The indexed initial and shorter given name alone do not connect a namesake in contemporary military or civilian results. No suitable link to an employer or service assignment was located.|-
23|83e9f15e-10c0-5714-8d52-c62dde87fd19|John Harris|A|Exact unsuffixed name, OSS branches, period biographical and wartime discovery; compared adjacent Harris filings|This entry is blank for middle initial, grade, and protected field. It is not evidence that any adjacent John Harris filing or published wartime namesake is the same person. No earlier role is attributed.|-
25|875c1b7f-1f0b-5896-8649-563c44118a13|John P. Harris|A|Exact name, earlier jobs and military appointment; 1945 Army Register and private short-field comparison|The like-named officer on printed p. 404 of the 1945 Army Register has a different protected value after comparing equivalent number formatting. The record is not an identity match by itself and is not used to assign a posting or civilian job.|register,army
27|e79545d0-e311-5fbf-a264-6698528a4ffa|John B. Harris Jr.|A|Exact suffix and B initial, captain and wartime occupation discovery; original 69th Infantry Division orders and private field comparison|General Orders No. 19 names a same-name Army sergeant, with a different protected value from the indexed captain. No commission or assignment record bridges the identifiers or grades. Do not adopt the sergeant's unit or any civilian role.|orders,army
28|9bfcaabb-b3fe-5818-a458-101d7e30bd2b|Luella B. Harris|A|Luella and Luella B., surname-first variants, period directories and official sources|The name variants did not link an independent dated civilian or wartime record to this filing. No earlier organization or job is attributed.|-
29|ba99ba85-1aa4-5255-8170-26ca0889fd98|Marie A. Harris|A|Exact middle initial, surname-first, WWII and earlier directories and county newspaper index|The county's newspaper name index lists a Marie A. Harris obituary well after the war; it supplies no verified link or earlier job for the OSS filing. Directory and occupation discovery do not establish a second identifier.|wyoming
30|228989f0-3e97-51aa-b968-e1a78439fa3f|Martin Henry, Harris|U|Printed forenames with and without comma, Martin H. and Henry Martin as search variants; military and earlier directories|The rendered first-name cell reads Martin Henry followed by a comma. No source justifies transposition, merging, or attribution of employment. The short protected field did not produce an Army hit under exploratory padding, which is not a service determination.|army
31|5e01dbea-852c-57c7-947c-3f2b13ac808f|Marvin Harris|A|Exact name, OSS and Army routes, institutional collections and period work discovery|The Smithsonian finding aid records a same-name anthropologist's Army service beginning in 1945, followed by study and a civilian career. The first affiliation is not shown to precede OSS and the collection does not identify this filing. No roles from the finding aid are attributed.|smithsonian
33|655b3a63-a769-5d32-9cd8-c01505de6a03|Paul T. Harris|A|Exact and reversed T initial, Army and official OSS discovery, civilian and veterans' records|Public wartime Paul Harris references did not establish the middle initial with an independent identifier. The filing gives no rank or protected field. No prior military posting or employer is attributed.|-
35|309a8376-ba6f-5862-be9b-9f50d68db9e7|Ruth Harris|A|Exact uninitialed name, wartime and period civilian discovery, and NYPL finding aid|The NYPL collection identifies a same-name person but does not tie that person to this filing or date a pre-OSS role. No associated person's wartime work is used to infer this individual's affiliation.|nypl
36|78b91ef9-1c8e-54c2-9627-57c37272ab7a|Shirley M. Harris|A|Exact M, surname-first and Shirley Harris, wartime and earlier period records and later discovery|Later census and period directory leads did not corroborate the initial with an independent wartime identifier. No school, work, or branch is attributed to this filer.|-
38|f3c9dd36-ff9a-52b7-9534-5cfdf556bb06|Thomas F. Harris|A|Thomas F., surname-first, Army Register and wartime lists; grade glyph and exploratory protected-field comparison|The printed grade cell looks like 0. It is not independently established as an officer designation or a branch. The shorter field produced no exploratory padded Army hit, which does not rule out service or establish an earlier role.|army,register
39|ea8782a4-dd85-5c2e-bd2f-822d432a3553|Walter W. Harris Jr.|A|Exact initial and Jr., unsuffixed variant; 1945 Army Register and period military and civilian discovery|A Walter W. Harris is printed without Junior in the register; the name alone does not link the indexed suffix or a prior assignment. No earlier employer is attributed.|register
41|96f4f032-dda6-53b7-a1fc-cc6d489e2e85|William B. Harris|A|Exact B, surname-first, official OSS, period military and employment discovery|No same-name document supplied the needed independent corroborator. The filing has no grade or protected field, and results under different initials do not establish this person's earlier work.|-
42|36737a6e-c586-501c-beca-1cb1f6e15779|C. P. Harrison|U|Exact initials, surname-first and unpunctuated variants; U.S. and Allied wartime and institutional records|The printed given name and middle field are initials only. Search results did not substantiate a full name, branch, or date of a prior role. No invented expansion is used.|-
44|d89333b1-5c74-58ca-ac53-1ad1ad27b470|James W. Harrison|A|Exact W and Major; 1945 Army Register, wartime ranks and available short-field comparison|The grade reads Major but the branch is not stated. Same-name military results did not corroborate this protected field or earlier assignment. An exploratory padded Army check did not produce an identifier match and is not evidence of no service.|army,register
45|9faba77b-48a9-5ebb-ac21-e4459a635562|Lucinda W. Harrison|U|Exact W and reversed names, grade-free wartime and period employment searches|The similar-name historical leads did not connect to this wartime filing; one concerns a nineteenth-century apiarist. No authenticated earlier workplace or occupation is assigned.|-
46|ddad2736-3e61-548a-b797-423389fcd516|Margaret Harrison|A|Exact uninitialed name, OSS and period organizations, and institutional archival comparators|Tulane documents a same-name person in a later editorial project. Neither the institutional account nor the other period discovery supplies an independent identity bridge or establishes work before OSS. Do not backdate the later role.|tulane"""


def build():
    index, army, *_ = official()
    sources = [dict(index, key=P + "index", access_date=DATE, locator="Printed p. 195, Boxes 315–316; rendered names and grades reviewed",
                    archival_identifier="RG 226, Entry A1-224, Boxes 315–316",
                    rights_notes="Printed names and grades remain unchanged. Protected comparison fields are withheld."),
               dict(army, key=P + "army", access_date=DATE, locator="Official bulk file; exploratory check of eight shorter digit-only fields by numeric padding returned no hit")]

    def src(k, url, title, creator, repo, date, locator, quality=A, **fields):
        sources.append(dict(source(P + k, url, title, creator, repo, date, locator, quality), access_date=DATE, **fields))

    src("register", "https://archive.org/details/officialarmyregi1945unit", "Official Army Register for 1945", "Adjutant General, U.S. War Department",
        "U.S. Government Printing Office; scanned copy at Internet Archive", "1945-01-01",
        "Named entries; John P. Harris on printed p. 404; private comparison numbers not reproduced")
    src("orders", "https://worldwartwoveterans.org/wp-content/uploads/2024/10/66th-INFANTRY-DIVISION-General-Order-Part-1-of-2.pdf",
        "69th Infantry Division General Orders No. 19", "Headquarters, 69th Infantry Division, U.S. Army",
        "Scanned wartime document, World War Two Veterans", "1945-03-23",
        "Physical PDF p. 177 in a mixed file; original page heading identifies the 69th despite the filename; sergeant record not attributed",
        archival_identifier="HQ, 69th Infantry Division, G.O. 19, March 23, 1945")
    src("acorn", "https://87thinfantry.org/news/1767018665/uploads/GAN-LE_Volume_16_Sample.pdf", "Golden Acorn News, Legacy Edition, volume 16 sample",
        "87th Infantry Division Association", "87th Infantry Division association archive", None,
        "December 1944 chronology; Carl D. Harris is not the same initial as the indexed Carl H.", D)
    src("wyoming", "https://www.campbellcountywy.gov/Archive/ViewFile/Item/242", "1990–1999 Obituaries: Newspaper Index",
        "Campbell County", "Campbell County public archive", None, "May 23, 1995 Marie A. Harris entry; namesake comparison only", D)
    src("smithsonian", "https://sova.si.edu/record/naa.2009-27", "Guide to the Marvin Harris papers, 1945–2001",
        "National Anthropological Archives", "Smithsonian Institution", None,
        "Biographical note; Army Transportation Corps 1945–47 and subsequent academic work; no link to index", B,
        archival_identifier="NAA.2009-27")
    src("nypl", "https://old-digitalcollections.nypl.org/collections/ralph-j-bunche-photograph-collection",
        "Ralph J. Bunche photograph collection", "Schomburg Center for Research in Black Culture", "New York Public Library", None,
        "Scope note and listed names, Ruth Harris; not an identity bridge or dated job record", B)
    src("tulane", "https://liberalarts.tulane.edu/mari/about/history", "History of the Middle American Research Institute",
        "Middle American Research Institute", "Tulane University", None,
        "Robert Wauchope section, Handbook of Middle American Indians, published 1964–1976; later namesake lead", B)

    rejected = {4, 25, 27}
    public_note = {
        4: "The period comparison has a different middle initial. No earlier assignment or employer is attributed.",
        25: "A register entry has the same name but a different protected field. The match is not accepted.",
        27: "A wartime entry has the same name and suffix but differs on both grade and the protected field. No posting is attributed.",
        29: "A later same-name record does not establish an earlier job or identify this filing.",
        31: "The same-name biographical lead does not connect its subject to the index or establish an earlier role.",
        35: "An institutional collection provides a namesake lead only. No earlier work is attributed.",
        46: "Later institutional documents do not independently establish the identity or a pre-OSS role.",
    }
    people, claims, attempts = [], [], []
    for line in ROWS.splitlines():
        row_s, pid, name, identity, inquiry, finding, keys = line.split("|")
        row = int(row_s)
        box = 315 if row <= 32 else 316
        task = f"Examine Entry A1-224, Box {box}, for a corroborating identifier and dated pre-OSS employment or assignment."
        if row in {8, 25, 27, 38, 44}:
            task = f"Compare Box {box} with dated appointment or transfer orders before accepting a branch, grade, or prior assignment."
        if row == 23:
            task = "Compare the nearby Box 315 John Harris filings without transferring initials or protected fields; identify an independent wartime record before attributing any earlier role."
        note = public_note.get(row, finding)
        people.append(dict(person_id=pid, identity_status="ambiguous" if identity == "A" else "unresolved", identity_evidence=note,
                           research_status="needs_identity_review" if identity == "A" else "requires_archival_review",
                           manual_review_required=True, archival_review_priority="high", next_action=task))
        links = [dict(source_key=P + "index", locator_override=f"Printed p. 195/{row}, Box {box}", support_type="context_only")]
        links.extend(dict(source_key=P + k, support_type="contradicts" if row in rejected and k != "army" else "context_only")
                     for k in keys.split(",") if k != "-")
        attempts.append(dict(key=P + "attempt-" + row_s, person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 195/{row}, Box {box}, "{name}": {inquiry}.',
                             query_variant_type="page195_official_and_period_identity_review", attempt_number=1,
                             started_at=DATE + "T15:22:00-05:00", completed_at=DATE + "T15:29:00-05:00", outcome="source_reviewed",
                             sources_reviewed=len(links), candidate_sources_rejected=int(row in rejected),
                             rejection_reasons=finding if row in rejected else None, research_notes=finding, next_action=task,
                             research_agent_version=VERSION))
        if keys != "-":
            claims.append(dict(key=P + "comparison-" + row_s, person_id=pid, claim_type="identity",
                               claim_text="The comparison does not establish an earlier role.", evidence_paraphrase=finding,
                               identity_match_assessment=note, match_notes=finding, temporal_assessment="No earlier role or transfer chronology is established.",
                               source_quality=D if row in {4, 29} else B if row in {31, 35, 46} else A,
                               claim_confidence="low", publication_status="withheld_low_confidence", sources=links))
    return dict(bundle_version=VERSION, reviewer="Before OSS page 195 closing archival reviewer", sources=sources, claims=claims,
                person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
