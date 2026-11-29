"""Save the remaining individually reviewed first passes for printed page 194."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE

P = "b1104-p194-close-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page194-closing_batch-1104_2026-11-29.json"

# A = independent identity needed, U = no usable earlier role or candidate.
# Generic index-only checks are kept as attempts, not public claims or a no-result protocol completion.
ROWS = """3|7f488639-4fb7-5b22-91ed-644e2bbe9068|Ralph K. Harker|U|Exact middle initial and reversed order; officer, Army, Navy and period civilian discovery|No identifiable exact-name item matched the filing or supplied a dated earlier occupation. The short protected field is not eligible for the eight-digit Army crosswalk.|-|0
4|f15e69a8-07d2-5978-838e-f2e7f0784229|Mary C. Harkins|A|Exact middle initial and Mary Harkins; wartime personnel, library and period record discovery|The name variants did not isolate a candidate with the matching field, branch, and dated occupation. Do not infer a civilian or military role from the form of the name.|-|0
6|8dd29e85-fb55-5b4f-9ac1-34b119be86a1|Edward E. Harlan|A|Exact initial and Edward Harlan, wartime official rolls, employment and institutional discovery|No result established this exact filing's identity and a wartime or earlier role. Rank, branch, and identifying field are blank; other Edwards and other Harlan initials remain separate.|-|0
8|1c698472-29c3-5d7e-b4a2-d79fa257aa26|H. Helen Harland|A|H. Helen, Helen Harland and Harland, Helen; municipal directory and official-source discovery|The 1941 San Diego directory identifies Helen R. Harland, not H. Helen Harland, and does not state an occupation for that entry. Neither a match nor paid work is established.|sandiego|1
9|ff710d7d-94b4-5005-9518-802542a8a221|Geraldine Harley|U|Exact and surname-first variants, wartime roles, Chronicling America discovery and directory leads|The 1940 Western News item reports a Grant Harley, not the indexed given name. No comparable field or earlier role was established for Geraldine Harley.|westernnews|1
10|4612dc6b-6acd-5892-968f-68fe6f13efa8|Harold E. Harley|A|Exact middle initial, Harley surname, Army and Navy service and prior-occupation discovery|The protected field is seven digits, outside the eight-digit Army bulk comparison. No independently linked name and official date were found. Keep military branch and employer unassigned.|-|0
11|2cbeb373-8ac9-5201-8542-942af887db85|Oscar Clinton Harley|U|Distinctive full middle name, Oscar C. and Oscar Harley; exact OSS, military and period records|Outside the OSS index no matched exact full name supplied a dated occupation or independent identifier. Initial-only searches did not justify using a similar name or replacing Clinton.|-|0
12|dee956db-fc95-5079-9f2a-2bc847ae56a3|Thomas J. Harley|A|Thomas J., Thomas Harley and service and directory searches|No record tied the common full name to this filing and an earlier role. The index has neither rank nor comparison field; similarly named service records cannot supply a branch by themselves.|-|0
13|ae48d29e-878f-5873-97a3-a93365a2ae3d|Jane Louis Harlos|U|Jane Louis, Jane Louise as a search variant, and surname-first Harlos; official and period occupation searches|The rendered index reads Jane Louis. Neither spelling variant supplied an independently matched earlier position. Louise is not a correction to the printed name.|-|0
16|a8845d2c-8938-5913-91aa-b9e39221039d|Margaret H. Harlow|A|Exact initial and Margaret Harlow, government service, institutional and wartime directories|No comparable record supplied a second identifier for the filing. Margaret does not inherit either of the adjacent Harold Harlow entries' occupation or protected field.|-|0
18|265c4bff-3545-5d09-a9b6-7438665a0a9b|Alfred L. Harmer|A|Exact initial, Alfred Leon as a lead only, WWII and Missouri directory discovery and official Army comparison|The official Army bulk file yielded no match for the indexed field. The name expansion found during discovery is not linked by an original wartime item. No occupation or service dates are established.|army|0
21|a1e90a54-61fe-516d-8680-615a1298b011|Paul A. Harmon|A|Exact middle initial, unsuffixed name, wartime military, locality and directory discovery|No period source connected an exact name, an independent identifier, and an earlier role. Neither Paul A. Harmon nor Richard P. Harmon can inherit the adjacent Leeland T. Harmon Army observation.|-|0
22|d523e13e-9147-5b9f-9788-22de4475798b|Richard P. Harmon|A|Exact initial and surname-first, Naval and Army variants, wartime and civilian workplace discovery|The shortened protected field cannot be compared with the eight-digit Army bulk file. Roster results did not substantiate the middle initial and an independent corroborator. No naval assignment or employer is attributed.|-|0
23|253bea4c-147b-5daa-80e9-a88962240f9a|Harlin F. Harms|U|Exact name, Harlin Harms and surname-first form; official Army comparator, period directories and occupation searches|The complete Army bulk comparison yielded no hit for the indexed field. It does not exclude service. No dated source with both the distinctive name and a matching independent identifier was found.|army|0
26|e6741af9-2e72-51a0-a16d-83c0adf3eeed|Rudolph A. Harnois|U|Exact middle initial and Rudy as discovery only; official Army comparison, military and earlier job searches|The complete Army bulk comparison yielded no hit for the indexed field. Similar Harnois names do not establish a first name variant or wartime employer. The personnel folder is the next comparison.|army|0
28|1b1a4c46-bbea-55ce-9e5e-569c11d313b8|Douglas P. Harper|A|Exact name and rank, officer and wartime military registers, federal congressional record comparison|A same-name Army nomination in the 1954 Congressional Record prints a different protected field. Treat it as a rejected match and do not use it to date or identify the indexed first lieutenant's earlier assignment.|senate|1
32|b969b77f-3271-50ab-8564-db00b78c9664|Mack P. Harper Jr.|A|Exact suffix, unsuffixed Mack P. and surname-first variant; wartime Army and Navy and civilian workplace searches|Neither a dated earlier job nor an unrelated record with both suffix and an independent match was found. The shortened protected field does not enter the eight-digit Army comparison.|-|0
35|357eab9c-2d55-56dc-9418-8b9fee019101|Roy G. Harrell|A|Exact middle initial, surname-first, military and earlier census or directory discovery|A 1940 census lead surfaced only through a discovery index, not a reviewed image or identifier linkage. The shorter protected field does not support an Army bulk attribution; no job or location is assigned.|-|0
36|2841c773-5767-5985-88b8-529946c86d1c|John H. Harrigan Jr.|A|Exact Jr. form, John H. and reversed name order; official and collegiate wartime comparators|The contemporary Notre Dame alumni issue names John L. Harrigan; the Harvard athletics roll names John E. Harrigan Jr. Both have different middle initials. Neither establishes this filing's school, military branch, or job.|notredame,harvard|2
37|0cc39da3-5c59-57d5-8de5-dbe50f36198d|Ruth M. Harrigan|A|Exact middle initial, Ruth Harrigan and surname-first; public archival, institutional and period newspaper discovery|No independent source with an identity bridge dated an earlier workplace. Similar Harrington names are not spelling corrections, and the index does not identify a grade or branch.|-|0
39|6e27287c-89ea-5aef-9e5e-f5f8cce7c256|Alma B. Harrington|U|Follow-up to saved CIA and Library of Congress checks; exact middle initial, surname-first and period prewar occupation searches|The earlier source checks and this supplemental review did not locate an item connecting the exact indexed name to an earlier role. Move the open case to the archived-file queue for direct evidence.|-|0
40|5f7ba735-a1d3-5b66-977f-71c1a8d58297|Christine V. Harrington|A|Exact middle initial, surname-first, variant and period directory and newspaper discovery|A similarly named burial transcription is discovery only and lacks an independent link. No time-bounded workplace or office can be attributed to this filing, and a death date from that lead is not adopted.|-|0
41|2d215b9d-793e-5509-a4ca-85cb3757c4f7|Douglas L. Harrington|A|Exact middle initial, surname-first, wartime military and occupation records|Exact-name results much later than the war and period records with different initials do not bridge this filing to an earlier role. Do not conflate it with the nearby Douglas P. Harper filing.|-|0
42|2379439a-3135-5dbe-8a09-fb828d714028|Harold D. Harrington|A|Exact name and surname-first order, 1940 National Guard, wartime Army and civilian discovery|The Delaware National Guard unit history lists a private first class of this name in 1940, but supplies no protected field or link to OSS. Preserve it as a comparison, not an attributed assignment or civilian employer.|delaware|0"""


def build():
    index, army, *_ = official()
    sources = [dict(index, key=P + "index", access_date=DATE, locator="Printed p. 194, Boxes 314–315; name column compared with rendered page",
                    archival_identifier="RG 226, Entry A1-224, Boxes 314 and 315"),
               dict(army, key=P + "army", access_date=DATE, locator="Official ASNEF bulk scan, p. 194 comparison; protected fields omitted")]

    def src(key, url, title, creator, publisher, date, locator, quality=A):
        sources.append(dict(source(P + key, url, title, creator, publisher, date, locator, quality), access_date=DATE))

    src("sandiego", "https://www.sandiego.gov/sites/default/files/1941_part_1.pdf", "San Diego City Directory, 1941",
        "San Diego Directory Co.", "City of San Diego, digital collections", "1941", "Printed pp. 318–319; Harland, Helen R., comparison only", B)
    src("westernnews", "https://www.loc.gov/resource/sn82006551/1940-04-11/ed-1/?sp=4", "The Western News, April 11, 1940",
        "The Western News (Libby, Montana)", "Library of Congress, Chronicling America", "1940-04-11",
        "Edition 1, sequence 4; Grant Harley, not Geraldine", "C_reputable_contemporary_or_scholarly")
    src("senate", "https://www.govinfo.gov/content/pkg/GPO-CRECB-1954-pt8/pdf/GPO-CRECB-1954-pt8-9-1.pdf",
        "Congressional Record, Senate, July 17, 1954", "U.S. Senate", "U.S. Government Publishing Office", "1954-07-17",
        "Printed p. 10812, Douglas P. Harper officer nomination; private field compared, not reproduced")
    src("notredame", "https://archives.nd.edu/Alumnus/VOL_0021/VOL_0021_ISSUE_0006.pdf", "The Notre Dame Alumnus, vol. 21 no. 6",
        "University of Notre Dame Alumni Association", "University of Notre Dame Archives", "1943", "Printed p. 47; John L. Harrigan, class of 1944", B)
    src("harvard", "https://s3.us-east-2.amazonaws.com/sidearm.nextgen.sites/gocrimson.com/documents/2020/3/24/MEN_Letterwinners.pdf",
        "Harvard Men's Indoor Track letterwinners", "Harvard Athletics", "Harvard University Athletics", None,
        "Alphabetical letterwinners list, John E. Harrigan Jr., class of 1949", B)
    src("delaware", "https://worldwartwoveterans.org/wp-content/uploads/2022/06/National-Guard-of-the-State-of-Delaware-1940-WM.pdf",
        "National Guard of the State of Delaware, 1940", "Delaware National Guard", "Digitized period military yearbook", "1940",
        "Printed pp. 30–31, Headquarters Battery and Combat Train, Second Battalion, 198th Coast Artillery, PFC roster")

    public_notes = {
        8: "The period directory's similar name has a different initial. It does not establish this filing's identity or prior work.",
        9: "The item located during period newspaper discovery names someone else. No earlier role is attributed.",
        28: "The same name appears in a later official register, but the protected comparison field differs. No assignment is attributed.",
        35: "The census discovery lead does not establish an independently checked match or a dated earlier role.",
        36: "The available collegiate comparisons have different initials. No school, branch, or job is attributed.",
        42: "A period service list has the same name but lacks a corroborating field. The military assignment is not attributed.",
    }
    people, claims, attempts = [], [], []
    for line in ROWS.splitlines():
        row_s, pid, name, identity, inquiry, finding, keys, rejected = line.split("|")
        row, n_rejected = int(row_s), int(rejected)
        box = 314 if row <= 40 else 315
        action = f"Examine Entry A1-224, Box {box}, for an independent identifier and dated pre-OSS employment or assignment."
        if row == 42:
            action = "Compare the Box 315 filing with Delaware National Guard enlistment and federalization rolls before attributing the 1940 listing."
        if row == 28:
            action = "Use Box 314 and a wartime officer appointment record to confirm the branch, earlier assignment and officer identifier independently of the rejected 1954 candidate."
        if keys == "army":
            action = f"Check Box {box} and other service records; an Army bulk-file nonmatch is not a finding of no wartime service."
        people.append(dict(person_id=pid, identity_status="ambiguous" if identity == "A" else "unresolved",
                           identity_evidence=public_notes.get(row, finding), research_status="needs_identity_review" if identity == "A" else "requires_archival_review",
                           manual_review_required=True, archival_review_priority="high", next_action=action))
        refs = [dict(source_key=P + "index", support_type="context_only", locator_override=f"Printed p. 194/{row}, Box {box}")]
        refs += [dict(source_key=P + key, support_type="contradicts" if n_rejected else "context_only") for key in keys.split(",") if key != "-"]
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 194/{row}, Box {box}: "{name}". {inquiry}.',
                             query_variant_type="page194_period_and_identity_search", attempt_number=14 if row == 39 else 1,
                             started_at=DATE + "T14:42:00-05:00", completed_at=DATE + "T14:52:00-05:00",
                             sources_reviewed=len(refs), outcome="source_reviewed", candidate_sources_rejected=n_rejected,
                             rejection_reasons=finding if n_rejected else None, research_notes=finding, next_action=action,
                             research_agent_version=VERSION))
        if keys != "-":
            claims.append(dict(key=P + f"comparison-{row}", person_id=pid, claim_type="identity",
                               claim_text="The comparison does not establish a pre-OSS affiliation for this profile.", evidence_paraphrase=finding,
                               identity_match_assessment=finding, match_notes=finding,
                               temporal_assessment="Neither a pre-OSS job nor the order of affiliations has been established.",
                               source_quality=B if row in {8, 36} else "C_reputable_contemporary_or_scholarly" if row == 9 else A,
                               claim_confidence="low", publication_status="withheld_low_confidence", sources=refs))
    return dict(bundle_version=VERSION, reviewer="Before OSS page 194 archival reviewer", sources=sources, claims=claims,
                person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
