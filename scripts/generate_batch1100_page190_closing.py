"""Rebuild the 25 remaining first dispositions from printed page 190."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE
from scripts.generate_batch1097_page187_opening import C

P = "b1100-p190-close-"
VERSION = "before-oss-b1100-p190-close-v1"
OUTPUT = ROOT / "research/evidence-page190-closing_batch-1100_2026-11-29.json"

# R = refer to the indexed file; I = document a candidate or a name collision for identity review;
# P = probable candidate, still withheld. These are first dispositions, not exhausted searches.
ROWS = """1|33d3fbb1-93c9-5b0b-b8d3-7a215c8b2f8a|Clifford W. Halsey|307|R|Clifford W., Clifford William and C. W. Halsey, wartime rosters, early occupation|The New York federalization roster and military or census discovery do not offer a person with the name and matching protected field; other Halsey entries have different given names or initials.|ny-roster
2|2d0dd88a-f275-5e2e-9eae-372a46c3931b|Irving W. Halstead|307|R|Irving W., I. W. Halstead and Halsted; period municipal directories and wartime employment|Historical directory and family-name hits split the name or contain different given names. The spelling Halsted is only a search variant; no year or employer can be assigned.|
3|aafafa06-15f6-5981-ba06-d1ce48c71425|Winifred Halsted|307|I|Winifred Halsted and Halstead; author, wartime government work, copyright entries and contemporary periodicals|The 1943 Copyright Office volume and 1944 newspaper serial identify a novelist with the exact name. There is no independent bridge from the novelist to Box 307. The syndication credit is distribution, not staff employment.|halsted-copyright,halsted-bend,halsted-critic
6|05bc7691-1850-5577-918b-8e683a805c2b|Aline D. Haltigan|307|R|Aline D., Aline and Alyne Haltigan; federal sources, Washington-area history and earlier work|Variant and federal-collection discovery brought up other Haltigan given names, not a period Aline D. with an institutional connection. Do not transfer another family member's work.|
7|52296a9c-cbe0-530e-9114-5cf1885452cf|Howard T. Halversen|307|R|Howard T. Halversen, Halverson and Halvorson, wartime unit or prewar workplace|Other Halverson and Halvorson military cases lack the indexed given name and initial together. No matching candidate exists in the project Army crosswalk. The separately indexed John and Hans are not substitutes.|whitehall
10|31822a53-2358-5e63-9916-2405e38e7dcd|Robert D. Halverson|307|I|Robert D., R. D. Halverson, Halvorson and Halversen, military and civilian work in 1940–44|No name-and-field match exists in the project Army crosswalk. The short secondary notation is not an independently usable identifier; naval and regional wartime Halverson entries do not establish this Robert D.|whitehall
12|a02b5944-8306-5a8a-9521-011db2b0ec82|Annie Lou Ham|308|R|Annie Lou and Annie L. Ham, prewar census and period press, OSS and federal employment|Regional 1940 census discovery and surname collections did not yield a matched full-name person and dated work. No geography or family-based employment inference is made.|
13|5adcbe67-6b91-57e7-9772-c8e0e5a2e576|Oren O. Ham|308|R|Oren O., O. O. Ham and Oren Ham, wartime service and earlier civilian employment|No project Army crosswalk candidate is available. Period name and military searches yield other people or split names; neither a middle-name expansion nor a service branch is adopted.|
14|60a751e1-ed98-527a-b681-3fdbdc2be43d|Rufus P. Ham|308|R|Rufus P., R. P. Ham and Rufus Ham, wartime and earlier employment|No linked record exists in the project Army crosswalk. Wartime names and period census discovery lack a match of P and the protected field. Paul is a search possibility only, not a documented expansion.|
23|8c094ea4-f894-5951-a329-a88ff12a69bf|Ernest Joseph Hamburger|308|P|Ernest Joseph, Ernest J., Ernest and Ernst Hamburger; NYPL aid records, New School faculty files and wartime journal|NYPL has an exact full-name file for 1940 and 1943–44. The New School indexes Ernest J., and a November 1944 federal journal credits Ernest Hamburger to that school. These are a strong research lead but do not date an OSS transition. The aid folder is in the non-grantee series, so it does not establish employment or receipt of funding.|hamburger-nypl,hamburger-faculty,hamburger-bls,hamburger-ajr
28|19350f7d-c778-5732-9285-59e7c4671ede|Arthur L. Hamilton|308|I|Arthur L., A. L. Hamilton, Army, Navy and Marines, 1940–44 or earlier occupation|Military and period roster returns do not provide two independent links to this filing. The short protected index field cannot establish the branch on its own.|
29|b2d4605d-b6a5-5c4a-8385-027d0d4088a0|Douglas L. Hamilton|308|R|Douglas L., D. L. Hamilton and Douglas Hamilton, Army and period employment|The project Army comparison did not yield a candidate for the indexed field. Similarly named service records do not supply an independent match; neither the state nor earlier employment can be selected.|
31|214570d4-75a5-55b0-8577-01e3bbd9ee02|Edwin Everett Hamilton|308|I|Edwin Everett, Edwin E., E. E. Hamilton and junior variant, wartime archival and occupational lookup|A historical namesake family has multiple generations using this given and middle name, including one who died before the OSS period. The index has no suffix or independent identity clue; no biography transfers.|
32|ab6421ed-260c-5a1e-9755-819db51ed0fd|Elizabeth Hamilton|308|I|Elizabeth, E. and Elisabeth Hamilton, wartime civilian record, OSS, Reading Room and print occupation sources|Search results place a book author and a different Elizabeth Hamilton near unrelated OSS mentions. Neither supplies an OSS assignment, middle name, or another identifier that can bridge this filing.|
33|434e5fd6-8eed-57d4-bf76-005eae259fd9|Emily B. Hamilton|308|R|Emily B., E. B. and Emily Hamilton; official collections, 1940–42 press and directory searches|Period directory finds did not corroborate the named person and employment; later exact-looking name mentions or differently initialed people do not link to this filing.|
34|e94fc402-4367-54b9-9645-342134a0e0bc|Florence Ruth Hamilton|308|R|Florence Ruth, Florence R. and F. R. Hamilton, wartime personnel, newspapers and university sources|Short forms produce distinct period people with no corroborated middle name, and postwar names alone do not identify the OSS filing. No school or prior job is assigned.|
35|c5c2d8f3-5ecb-5a7b-99d7-292f59802172|Hanse H. Hamilton|308|I|Hanse H., Hanes H. and Hanse Hamilton, wartime rosters and civilian work|The WWII memorial candidate uses Hanse Mason Hamilton Jr. and a different protected field. The eighteenth-century Hanse or Hance is unrelated chronologically. Neither yields a branch or occupation for the indexed person.|hanse-marines
36|bfefb1cb-2064-547f-828a-7e407ac624ac|Henry H. Hamilton|308|I|Henry H., H. H. Hamilton and uninitialed variants, wartime rosters, OSS and occupation|Henry Hamilton results contain multiple service and civilian names without the protected match or enough additional identifiers. Do not attribute a position from any one name collision.|
38|994fa4f7-a7bd-52ff-b408-8c0c82927e45|James A. Hamilton|308|I|James A., J. A. and James Hamilton, wartime rosters, OSS and earlier occupation|One frequently returned exact-name author is from the nineteenth century; period military and civilian names are not independently distinguished. Neither a branch nor an employer is established.|
41|08ca5b49-98ff-5570-8c09-a444faa0f87c|Jonnie C. Hamilton|308|I|Jonnie C., Johnnie C., J. C. Hamilton, Library of Congress and period press|An oral history returned by the federal archive search describes another middle name and a career that began too late. The negative match supplies no details about the indexed person.|
42|240c18be-b762-5191-a138-e623b6c77d17|Kennan Glady Hamilton|308|R|Kennan Glady, Kennan Gladys and Keenan Hamilton, LoC and wartime employment|The index visibly reads Kennan Glady. Other results split Kennan and Hamilton across people or give an unrelated given name. No correction, nationality, or prior institution is inferred.|
43|f92fe2ee-5643-5a09-9ba0-534c567b5fa8|Lester Hamilton|308|I|Lester Hamilton and L. Hamilton, WWII or WWI Army, railroad or other earlier employment|The WWI engineer-company history has an uninitialed Lester Hamilton without a link to the OSS file. A 1940 railroad-document name also has no second identifier; neither occupation is transferred.|lester-wwi
44|00724fa1-aa3b-5a35-a0dd-ce5d708ac346|Robert W. Hamilton|309|I|Robert W., R. W. and Robert Hamilton, wartime service records and earlier work|An Eighth Air Force namesake has a specific bombardment-group connection, but the museum and crew-report description do not bridge the indexed protected field. Do not infer that this filer was a prisoner or assign an employer.|robert-eighth,robert-crew
45|40f4b777-ec80-5ee8-a1f4-ff56063daf72|Roger Hamilton|309|I|Roger, R. Hamilton, uninitialed OSS, contemporary military and employment search|Wartime names and modern intelligence-industry results lack a second identity clue. No title is borrowed from the separate Roger W. Hall, Roger Davis Halliwell, or the Hayden alias filing.|
46|1e114b4e-92b4-58da-8e4a-8d3625d1b347|Warren M. Hamilton|309|I|Warren M., W. M. and Warren Hamilton, WWII, period directories and earlier employer|Short-name military, postwar and memorial results do not corroborate M and a second wartime identifier. No branch or civilian job is attributed.|"""


def build():
    index = dict(official()[0], key=P + "index", access_date=DATE, locator="Printed PDF p. 190, name and box columns",
                 archival_identifier="RG 226, Entry A1-224, Boxes 307–309")

    def src(slug, url, title, author, holder, date, location, quality=B, **extra):
        return dict(source(P + slug, url, title, author, holder, date, location, quality), access_date=DATE, **extra)

    sources = [
        index,
        src("ny-roster", "https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-h",
            "27th Infantry Division men federalized in 1940, surnames H", "New York State Military Museum",
            "New York State Military Museum and Veterans Research Center", None, "H-section, earlier service and namesake check", A),
        src("halsted-copyright", "https://upload.wikimedia.org/wikipedia/commons/6/6d/Catalog_of_Copyright_Entries_1943_Books_New_Series_Vol_40_Pt_1_%28IA_catalogofcopyrig40libr%29.pdf#page=16",
            "Catalog of Copyright Entries, New Series, volume 40, part 1", "U.S. Copyright Office",
            "Library of Congress; digitized copy", "1943", "Printed p. 8, entry 292; Tomorrow Fair", A,
            archival_identifier="Registration A 170168"),
        src("halsted-bend", "https://oregonnews.uoregon.edu/lccn/sn90051770/1944-02-26/ed-1/seq-4/",
            "Tomorrow Fair", "Winifred Halsted", "The Bend Bulletin; Historic Oregon Newspapers", "1944-02-26",
            "Edition 1, printed p. 4, serial byline and NEA distribution credit", C),
        src("halsted-critic", "https://www.newyorker.com/magazine/1941/04/05/briefly-noted",
            "Briefly Noted", None, "The New Yorker", "1941-04-05", "Review of It’s Not That Easy, by Winifred Halsted", C),
        src("whitehall", "https://www.whitehallhistorical.org/ww-ii-service-histories-news-accounts.html",
            "WW II service histories and news accounts", "Whitehall Historical Foundation",
            "Whitehall Historical Foundation", None, "Period press transcriptions on the separately identified Halverson/Halvorson service members", C),
        src("hamburger-nypl", "https://nyplorg-data-archives.s3.amazonaws.com/uploads/collection/generated_finding_aids/mss922.pdf#page=58",
            "Emergency Committee in Aid of Displaced Foreign Scholars records", "Emergency Committee in Aid of Displaced Foreign Scholars",
            "New York Public Library, Manuscripts and Archives Division", None,
            "Physical PDF p. 58; Non-Grantee Files, Box 68, Folder 1, Hamburger, Ernest Joseph, 1940, 1943–44",
            archival_identifier="MssCol 922, b. 68 f. 1"),
        src("hamburger-faculty", "https://findingaids.archives.newschool.edu/repositories/3/resources/328",
            "New School faculty vertical files collection", "New School for Social Research (compiler)",
            "The New School Archives and Special Collections", None, "Indexed faculty files: Hamburger, Ernest J.",
            archival_identifier="NS-08-02-02"),
        src("hamburger-bls", "https://www.jstor.org/stable/41817570",
            "The German Labor Front", "Ernest Hamburger", "Monthly Labor Review, U.S. Bureau of Labor Statistics",
            "1944-11", "Volume 59 no. 5, p. 932 byline and note 1", A),
        src("hamburger-ajr", "https://ajr.org.uk/wp-content/uploads/2024/11/1980_june.pdf",
            "Dr. Ernest Hamburger", "W. R.", "AJR Information, Association of Jewish Refugees",
            "1980-06", "Printed p. 11; earlier Prussian administrative work and New School teaching", C),
        src("hanse-marines", "https://www.sonsoflibertymuseum.org/usmc-casualty-cards/usmc-casualty-hanse-hamilton-h340930.cfm",
            "Hanse Mason Hamilton Jr., U.S. Marine Corps record transcription", "Sons of Liberty Museum",
            "Sons of Liberty Museum", None, "Full name and separate protected-field comparison; no personal number reproduced", "D_correlative_or_secondary"),
        src("lester-wwi", "https://cgsc.contentdm.oclc.org/digital/api/collection/p15040coll5/id/1137/download",
            "Company C, Eleventh Engineers: A History", "Company C, Eleventh Engineers",
            "Combined Arms Research Library Digital Library", None, "Company list, Lester Hamilton; World War I context only", C),
        src("robert-eighth", "https://www.8af.org/hamilton-robert-h4294-95bg.cfm",
            "Robert Hamilton, 95th Bombardment Group", "Army Air Corps Library and Museum",
            "Eighth Air Force Library and Museum", None, "95th Group, 336th Squadron; possible namesake only", "D_correlative_or_secondary"),
        src("robert-crew", "https://www.armyaircorpsmuseum.org/missing-aircrew-reports/macr-07700-44-6098.cfm",
            "Missing Air Crew Report 07700", "United States Army Air Forces; museum record description",
            "Army Air Corps Library and Museum", "1944-08-04", "Crew records entry for 4 August 1944; identity comparison only", A,
            archival_identifier="MACR 07700"),
    ]
    people, attempts, claims = [], [], []
    quality_by_key = {item["key"]: item["source_quality"] for item in sources}
    for line in ROWS.splitlines():
        row, pid, name, box, tier, search, note, refs = line.split("|")
        keys = [P + slug for slug in refs.split(",") if slug]
        index_ref = dict(source_key=P + "index", locator_override=f"Printed PDF p. 190, row {row}, Box {box}", support_type="context_only")
        action = f"Review RG 226 Entry A1-224 Box {box} for an identity corroborator, start date and documented earlier work."
        if row == "3":
            action += " Compare the file with the novelist’s period byline and copyright registration; no employer attribution yet."
        if row == "23":
            action += " Consult NYPL MssCol 922 Box 68 Folder 1 and the New School NS-08-02-02 faculty file for corroborators and dates."
        if row == "10":
            action += " Check the original field and wartime orders rather than expanding the partial note by guesswork."
        match = ("The name, corresponding middle initial, era and academic context support a probable match; an independently dated OSS document remains needed."
                 if tier == "P" else "The checked records do not bridge this index filing to an earlier role.")
        people.append(dict(person_id=pid, research_status="requires_archival_review" if tier == "R" else "needs_identity_review",
                           identity_status=dict(R="unresolved", I="ambiguous", P="probable")[tier],
                           identity_evidence=match, archival_review_priority="high", manual_review_required=True, next_action=action))
        rejected = row in {"1", "3", "7", "10", "31", "32", "35", "38", "41", "43", "44"}
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'PDF index p. 190/{row}, Box {box}: "{name}"; {search}.',
                             query_variant_type="wartime_index_and_period_work_disambiguation", attempt_number=1,
                             started_at=DATE + "T12:38:00-05:00", completed_at=DATE + "T12:44:00-05:00",
                             outcome="source_reviewed", sources_reviewed=1 + len(keys), research_notes=note,
                             candidate_sources_rejected=int(rejected), rejection_reasons=note if rejected else None,
                             next_action=action, research_agent_version=VERSION))
        if keys:
            claims.append(dict(key=P + f"document-review-{row}", person_id=pid, claim_type="identity",
                               claim_text="Document comparison retained for identity review; no affiliation is assigned.",
                               evidence_paraphrase=note, identity_match_assessment=match, match_notes=match,
                               temporal_assessment="The candidate evidence does not document a pre-OSS sequence for this filing.",
                               claim_confidence="low", publication_status="withheld_low_confidence",
                               source_quality=quality_by_key[keys[0]],
                               sources=[index_ref, *[dict(source_key=key, support_type="context_only") for key in keys]]))
    return dict(bundle_version=VERSION, reviewer="Before OSS page 190 closing evidence reviewer",
                sources=sources, organizations=[], affiliations=[], claims=claims, person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    payload = build()
    EvidenceBundle.model_validate(payload)
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
