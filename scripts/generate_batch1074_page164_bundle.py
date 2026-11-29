"""Reviewed first attempts for the remaining printed entries on page 164."""
from __future__ import annotations

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

OUTPUT = ROOT / "research/evidence-page164-gavreledes-gelman-review_batch-1074_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1074.csv"
P = "b1074p164-"
C = "C_reputable_contemporary_or_scholarly"

# Original printed names, public stable profile IDs, and individualized outcomes.
# Codes are A=archival review, I=identity review, O=occupation only, C=conflict.
REVIEW = """1|5ed3f3cf-faff-542d-b87e-bbec2c3b0b40|Peter G Gavreledes|I|The adjacent row matches the casualty record through a protected identifier; this row lacks that field. It may repeat the person, but remains separate and inherits no findings.
2|9bab4a3d-0f63-58a9-968b-104bbbb40e5a|Peter G Gavreledes|A|Name and protected identifier link this filing to the Army casualty record. This links the wartime identity but does not sequence the infantry posting against OSS or identify earlier civilian work.
3|010be27c-090f-52b2-b510-7148ebc33a87|Virginia M Gawen|I|Neither the alternative surname leads nor the later Virginia Lumsden notice establish a wartime identity and earlier employer. Retain M.
4|d390bc69-087c-5bca-91b0-a25e9672e675|Josef Gawor|I|The printed sergeant grade is not a branch. Search Josef/Jozef/Józef variants and check the folder before attaching a Polish or Allied posting.
5|d8822792-8fc3-5589-9c91-27e9870196d6|Joseph Gay|I|The name is common, and the indexed field returned no corroborating Army record in the bounded file. Do not transfer an earlier workplace from an unlinked namesake.
6|dfa27263-9120-55bd-9c62-82cc14ffc484|Joseph Gaynor Jr.|O|The Army name adds an F initial and retains Jr. The 1942 entry supports a sales category. A separate 1946 entry is not evidence of pre-OSS work. No sales employer is named.
7|c4cfc6f9-0011-5692-82e1-72915ed2cb23|Stanko Gazetic|I|The exact-name genealogy entry is a lead only. The Gazetić spelling and other regional variants did not verify a dated earlier job or nationality.
8|7fc8105f-1505-5e00-9b5b-63d3e755344b|Michael Gazy|O|The Army entry records a broad foundry category. It does not identify the foundry, location or specific trade.
9|3a7af5fb-357d-5458-b227-f5844edfe3fc|John J Geaney|I|The prewar-roll Jeremiah J. Geaney and a postwar John J. Geaney appointment do not establish a predecessor for the indexed first lieutenant.
10|4719dc89-b2e5-5f29-b522-1368955d9380|Elliott W Gear|A|The Army name agrees but its September 1945 date is too late to establish pre-OSS work without an earlier chronology. Withhold the occupation; no transfer assigned.
11|73b2dc26-b0ee-58f9-bec4-c7a31a40019a|James E Gearhart|O|The Army category is general farm hand, not farm ownership or a known employer. Keep Gearhart separate from Gearheart.
12|a0815a2f-e7c3-5d29-926c-25993059fce7|Ernest T Gearheart|O|The original image reads Gearheart. A 1941 court opinion directly documents legal practice before Army entry; a later law-firm name is not projected backward.
13|c83527d9-8702-5762-b55f-9be4d8dc4e3e|Thomas A Gearin|O|The Army entry identifies a route-work category. It does not identify a delivery firm, service, ownership or precise position.
14|9cf7d779-177f-5efd-9da8-b85a00335c1f|James I Gearing|A|The Army name and linked field agree; no legible matching code definition or earlier workplace was established for the occupation value.
15|01a8172e-f02d-5f34-974d-20733ce664e8|Rita V Geasa|A|No period institutional, civil-service or employers' record independently ties a dated job to this filing. Preserve V and the exact surname.
16|3acf1273-fe78-50de-8176-2f512f9204f1|George M Gebetsberger|A|A 1945 school graduation precedes Army entry. The obituary expressly identifies OSS service. Sun Oil Company is postwar, so it is not eligible for the oil-employer category.
17|48111c4a-f0e4-5962-b325-01e03ce4e1e8|Louis G Gebhard|I|The second-lieutenant rank and G initial are necessary disambiguators. Neither the Army-file comparison nor namesake sources establish a preceding posting.
18|a3688855-8f72-522b-8cd2-35b43cbfb86d|Maja J Geck|I|A much later byline expands J to Joanna for a possible namesake; it cannot verify either the wartime linkage or employment.
19|aecba3a5-fd93-5d19-b48f-098b7dfe10e8|William J Gedney|O|A scholarly obituary and the 1942 Army category document secondary teaching before enlistment. Whitman was his college, not his employer. A wartime society roster names his Army unit but does not establish dates relative to OSS.
20|31b0797e-25b9-51dd-8468-c64408ac8259|Clarence Gedrose|A|Distinctive spelling is preserved. A dated earlier employer or assignment has not been independently connected to this filing.
21|adf1fad4-3927-503e-8bd9-b6d5cc1a3bd6|John Geelan|I|The missing middle initial and absence of a linked Army identifier prevent accepting a same-name military or directory entry.
22|51af7ea9-72ca-526e-acf0-7c7d434c6bcc|Douglas H Geer|I|H is the indexed initial. The bounded Army scan did not furnish a linking record and no dated workplace was corroborated.
23|e1e11a23-c934-54a4-b394-fc8e2340488d|Hubert E Geer|A|The name and protected field agree with a wartime Army entry. The ambiguous code 993 is not used to infer employment, unemployment, or school.
24|69096837-b2c4-5958-81bc-0d525c6f1ce5|Owen B Geer|I|No independent wartime corroboration for an earlier role under the full B initial. Do not combine this row with other Geer filings.
25|7859ae41-49e0-58be-bc1c-896ca6a3a746|Michael A Geffert|I|The printed surname is Geffert; the otherwise matching Army name has an internal gap in the surname. Keep the record as a plausible lead and withhold its occupational category until a second source reconciles it.
26|495c711c-86d9-52a0-bc9a-da2d3be9a367|Eldred D Gegenheimer|I|The printed D initial differs from E in the adjacent row. Do not merge or transfer the E namesake's later job.
27|7616e6b7-069a-51ff-9a66-7e1406e5938d|Eldred E Gegenheimer|I|The E initial and T-5 grade distinguish the two printed rows. The 1960 General Motors patent is too late to verify a pre-OSS employer and does not reconcile the D variant.
28|820a3190-7462-51cb-8f46-c44a902fcdfd|Hans G Gehlar|I|Preserve Gehlar and G despite near-surname variants. No evidence corroborates a specific training, role or country.
29|0f2b9803-33ba-525b-a7c9-93484fc6fbbd|Frank T Gehrecke|O|The Army entry classifies him as a student. No institution, earned qualification or employer is identified by that category.
30|ccaaaac0-b011-5b55-b9f1-0361cb463f0f|Willis T Gehrke|O|The Army category covers compositors and typesetters. No newspaper, printing house or individual job title is named.
31|f2742e73-d94c-52d1-9ee8-53b2795f39ab|Joseph L Gehrs|I|Other Gehrs military records and a cemetery entry for Joseph L. lack corroboration to this filing. Do not substitute the occupation of Ferdinand Joseph Gehrs.
32|c466f81c-4bfb-52aa-9385-40ce857cf308|Jay R Geib Jr.|I|Keep R and the printed junior suffix. The short indexed field does not resolve service branch, namesake, or previous assignment.
33|5c0539b0-efca-5386-8d0a-7dd5a73138dc|Peggy A Geiber|I|No independent source links an expanded first name or named employer to the A initial and indexed surname.
35|05a44be9-1df0-5a35-97d1-55b7d1e644e8|Rachel Geise|I|No independently corroborated earlier job. Neither a similar historian name nor the adjacent Irving Geis row is a match.
36|8df7e537-7aad-5aed-987a-508a5b1ed56c|Paul A Gekker|O|The Army entry records the shipping and receiving clerks category. A retrospective family account corroborates wartime Army service, not a civilian employer.
37|a1316961-a504-56bb-b23a-53b13bd42114|Albert J Gelardin|A|The Army name and field agree; the ambiguous 993 category does not establish an earlier affiliation. No role is transferred to or from Jacques.
38|c7f28b10-d845-5545-a973-1647c39131b9|Jacques Gelardin|I|A later finance profile and unrelated wartime similar-surname records do not corroborate the indexed person or a dated earlier occupation.
39|166705d2-96c6-5162-aa05-5641bbaf19df|Ignace J Gelb|I|University records document the assyriologist, and a historical dictionary reports wartime Army intelligence. Neither links the university career to this protected OSS index identifier; keep the candidate without assigning the institution.
41|0b9b2137-06b0-5602-8f46-2bfd3679dec3|Walter Gelb|O|The Army entry gives author, editor or reporter as a broad category. Do not assign a specific title or publication without further proof.
42|052f0cf8-a7c8-5200-b7e1-34f05f2569cc|Gerard B Gelissen|A|The index prints Sgt and Dutch Ar. A Dutch wartime roster compilation matches Gerard Bernard Henri Gelissen to OSS. The Dutch Army indication is undated and no specific prior unit is established.
44|b1430d51-20e5-5c5b-8aab-d4b5ee0593da|Marvin Gellis|C|The matching index field points to a completely different Army name, Lawrence W. Crosby. Do not assume duplication or transfer this occupation or military chronology.
45|f8f48c6c-8ce7-55cf-a80c-3cdf7234f6a4|David H Gellman|I|No earlier position is corroborated under the H initial. Do not combine with Bernard Gelman or with a same-name modern record.
46|b0fbbc37-a08f-5ae5-b2ef-39eb085c0f80|Bernard Gelman|I|The bounded Army scan and targeted period searches did not independently identify this filing. Preserve Gelman and distinguish Gellman namesakes."""
ROWS = {int(n): (pid, name, disposition, note) for n, pid, name, disposition, note in
        (line.split("|", 4) for line in REVIEW.splitlines())}
STATUSES = {"A": "requires_archival_review", "I": "needs_identity_review", "O": "occupation_only_found", "C": "conflicting_sources"}
SEARCH_ALIASES = {4: "Józef Gawor", 6: "Joseph F Gaynor Jr", 7: "Stanko Gazetić", 12: "Ernest T Gearheart Jr",
                  18: "Maja Joanna Geck", 19: "William John Gedney", 25: "Michael A Geffert", 32: "Jay R Geib Jr",
                  39: "Ignace Jay Gelb", 42: "Gerard Bernard Henri Gelissen"}

ARMY = {
    6: ("1942-08-29", "175", "salesperson", 171),
    8: ("1942-12-14", "882", "foundry occupation (not elsewhere classified)", 174),
    11: ("1942-11-06", "316", "general farm hand", 172),
    12: ("1942-06-26", "022", "lawyer or judge", 171),
    13: ("1943-05-15", "735", "route worker", 174),
    16: ("1945-07-31", "992", "student", 304),
    19: ("1942-08-11", "031", "secondary-school teacher or principal", 171),
    29: ("1943-07-26", "992", "student", 304),
    30: ("1942-09-18", "644", "compositor or typesetter", 173),
    36: ("1941-09-11", "134", "shipping and receiving clerk", 171),
    41: ("1942-10-30", "006", "author, editor, or reporter", 170),
}
# Separate identity acceptance from whether any employment can be projected.
ARMY_DECISIONS = (
    (6, "c79441ba-7be6-5ea3-8aef-b420e947b0d1", "accepted", "1946 reentry category withheld; accepted identity only."),
    (6, "3e361b1b-7c23-56f4-bab1-ca98f96bc0f1", "accepted", "1942 entry is the observation cited."),
    (8, "81c1817a-4290-5192-af63-5a230be2b9a8", "accepted", "Distinct name and nonshared protected field agree."),
    (10, "6026eab6-33ab-5920-b251-49d301cd60de", "accepted", "The wartime chronology is not established by a September 1945 entry."),
    (11, "b93bdb6a-c10b-505e-8a9e-4fe05a6024df", "accepted", "Use the source row's original surname and E initial."),
    (12, "0d124d7f-6b1b-5476-ae7f-34f02b1290ce", "accepted", "The PDF image agrees with Gearheart, including the extra e."),
    (13, "0b483336-2da2-523d-bf12-c01dc96ef45e", "accepted", "No employer inferred from the route-worker code."),
    (14, "605265a2-831b-5146-8ae4-cc37d1bafb29", "accepted", "No a priori interpretation of 098."),
    (16, "5a1c1292-f513-572a-8c00-8e9208e91be6", "accepted", "Independent obituary dates schooling and identifies the Army and OSS linkage."),
    (19, "c748e746-061c-5b19-b275-639acf424231", "accepted", "Army category corroborates the contemporary chronology described in a scholarly obituary."),
    (23, "a39d467c-195d-58a5-87cc-c82b917e3455", "accepted", "No occupation assigned from 993."),
    (25, "1dbad1e1-00e2-5e39-9e51-070799f589b2", "plausible", "Army spelling contains internal gap; no occupation transferred."),
    (29, "8c7f36ab-ab13-5d0c-93fe-855b2cefcb18", "accepted", "Student category only; no school identified."),
    (30, "fe82686a-bbf3-5fb2-9cfc-762577fbdbbd", "accepted", "Full printing-trade category, not a named print shop."),
    (36, "c38528f7-3a55-54d9-b31d-34c781911f3b", "accepted", "Name agrees and a 1941 category is documented."),
    (37, "b9e0c989-ee7a-5eb4-9fbb-777613571b20", "accepted", "No occupation assigned from 993."),
    (41, "aad8c72e-333a-5ae9-a520-f027a2c5ff32", "accepted", "Occupation category does not identify a publication."),
    (44, "4193fd26-a2b9-5074-b12d-4f715e44557e", "conflicting", "The matching field is associated with an entirely different name in the Army file."),
)
AGREES = {n for n, _, decision, _ in ARMY_DECISIONS if decision == "accepted"}


def ref(slug, locator=None, context=False):
    return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")


def sources():
    items = [dict(base, key=P + slug, locator=locator, access_date="2026-11-29")
             for base, slug, locator in zip(official_sources(), ("index", "army", "tech", "codes"), (
                 "PDF p. 164; printed name, initials and rank columns visually compared",
                 "ASNEF.FIN.DAT; bounded privacy-preserving comparison for Box 265 and 266 entries",
                 "PDF pp. 44–46; date and civilian occupation fields",
                 "Code No. 30, PDF pp. 170–174 and 304; selected occupational and student categories",
             ), strict=True)]
    items[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 265–266",
                    rights_notes="The source field used for corroboration is not reproduced publicly.")
    evidence = (
        ("honor", "https://museum.dmna.ny.gov/soldiers-and-sailors/service-records/world-war-ii-honor-list-dead-and-missing-state-new-york-adjutant-generals-office-washington-war-department-1946/G",
         "World War II Honor List of Dead and Missing: State of New York", "War Department, Adjutant General’s Office",
         "New York State Military Museum and Veterans Research Center", "1946", "Alphabetical G index: Gavreledes, Peter G.", A),
        ("burial", "https://www.interment.net/data/italy/toscana/florence-american-cemetery/records-e-g.htm",
         "Florence American Cemetery: Burial Records, Surnames E–G", "Interment.net, transcribing American Battle Monuments Commission records",
         "Interment.net", None, "Gavreledes, Peter G.; named Army regiment and protected identifier checked", C),
        ("va-court", "https://syfert.com/virginia/cases/177-va-36/wallace-v-brumback",
         "Wallace v. Brumback, 177 Va. 36", "Supreme Court of Appeals of Virginia", "Virginia Reports; opinion reproduced by Syfert",
         "1941-01-13", "177 Va. 36, counsel list, Record No. 2299", A),
        ("gearheart-obit", "https://www.washingtonpost.com/archive/local/2000/07/25/obituaries/a8619b54-87ac-4585-a3b6-17db77331c1a/",
         "Ernest T. Gearheart Jr., Arlington Lawyer", "The Washington Post", "The Washington Post", "2000-07-25",
         "Opening obituary; legal practice from 1938 and wartime Army counterintelligence", C),
        ("gebetsberger-obit", "https://www.fitzgeraldfuneralservice.com/obituaries/george-gebetsberger",
         "George M. Gebetsberger", "Fitzgerald Funeral Service", "Fitzgerald Funeral Service", None,
         "Obituary, first paragraph; 1945 school graduation, OSS service and postwar job", C),
        ("gedney-obit", "https://doi.org/10.1017/S0021911800016703",
         "William J. Gedney (1915–1999)", "Thomas John Hudak", "The Journal of Asian Studies", "2000-02",
         "Vol. 59, no. 1, p. 223; Whitman degree, earlier school teaching and wartime Army language service", C),
        ("gedney-roster", "https://languagelog.ldc.upenn.edu/myl/JoosImprovisingReconverting.pdf",
         "Improvising and Reconverting, reproducing the Linguistic Society of America membership list for 1942", "Martin Joos",
         "Linguistic Society of America; copy hosted by University of Pennsylvania Language Log", None,
         "Printed p. 127, excerpt from LSA Bulletin No. 16 (1943): Gedney, Linguistic Service Unit, Special Service Division", C),
        ("gelissen", "https://www.englandspiel.eu/verslagen/KluitersDAGversie2.pdf",
         "Dutch Agents 1940–1945", "Frans Kluiters", "Englandspiel historical research archive", "2008",
         "Printed p. 17, alphabetical entry GELISSEN, Gerard Bernard Henri", C),
        ("gekkers", "https://www.washingtonpost.com/dc-md-va/2024/05/27/memorial-day-taps-world-war-i/",
         "On Memorial Day, a moving rendition of taps in D.C.", "The Washington Post", "The Washington Post", "2024-05-27",
         "Account of the musician's father, Paul Gekker, in the wartime U.S. Army", C),
    )
    items.extend(dict(source(P + key, *meta), access_date="2026-11-29") for key, *meta in evidence)
    return items


def index_ref(row):
    return ref("index", f"PDF p. 164, row {row}, Box {265 if row <= 27 else 266}; protected field withheld", True)


def match(row):
    if row == 6:
        return "The nonshared protected field, surname, given name and junior suffix agree; the Army supplies an F initial missing from the printed row."
    return "The nonshared protected field and the Army name agree with the original index row."


def fact(row, key, text, para, identity, timing, quality, confidence, refs, affiliation_key=None, kind="other_pre_oss_affiliation"):
    return dict(key=key, person_id=ROWS[row][0], affiliation_key=affiliation_key, claim_type=kind, claim_text=text,
                evidence_paraphrase=para, identity_match_assessment=identity, match_notes=identity, temporal_assessment=timing,
                source_quality=quality, claim_confidence=confidence,
                publication_status={"medium": "publish_qualified", "conflicting": "conflicting"}.get(confidence, "published"),
                sources=[index_ref(row), *refs])


def army_observation(row):
    when, code, label, page = ARMY[row]
    timing = "This dates the Army-entry observation, not the tenure, employer or OSS start. The occupational code does not name an organization."
    key = f"{P}{row}-army"
    aff = dict(key=key, person_id=ROWS[row][0], role_title=label, occupation=label,
               relationship_type="student" if code == "992" else "unknown", start_date=when, end_date=when,
               date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain",
               identity_confidence="high_confidence", claim_confidence="medium", source_quality=A,
               publication_status="publish_qualified", research_notes=timing)
    refs = [ref("army", f"Dated entry {when}; protected field withheld"), ref("tech", context=True),
            ref("codes", f"Code No. 30, physical PDF p. {page}, code {code}")]
    if row == 36:
        refs.append(ref("gekkers", context=True))
    return aff, fact(row, key, f"The Army entry dated {when} records the civilian category {label}.",
                     f"The linked Army field gives occupational code {code}. The codebook defines the category, not a workplace.",
                     match(row), timing, A, "medium", refs, key, "occupation")


def build_bundle():
    affiliations, claims = map(list, zip(*(army_observation(row) for row in ARMY), strict=True))
    organizations = [
        dict(key="saint-anthony", canonical_name="Saint Anthony High School", historical_name="Saint Anthony High School",
             organization_type="secondary school", sector="academia_and_research", country="United States",
             normalization_notes="School as named by the obituary; city and identity of the institution not independently verified. Do not merge this record with similarly named schools."),
        dict(key="whitman", organization_id="de7c8973-ab64-5a77-8e91-491a0ab9d804",
             canonical_name="Whitman College", historical_name="Whitman College", city="Walla Walla",
             state_or_region="Washington", country="United States", organization_type="college", sector="academia_and_research",
             normalization_notes="Modeled as an employer only for Penrose's documented teaching stint, not from his alumni status."),
        dict(key="linguistic-unit", canonical_name="U.S. Army Linguistic Service Unit", historical_name="Linguistic Service Unit, Special Service Division",
             aliases=["Army Language Unit"], city="New York", state_or_region="New York", country="United States", organization_type="military unit",
             sector="military", normalization_notes="Named as a unit in the 1942 membership list; not equated with any subsequent War Department organization."),
    ]

    def role(row, slug, org, org_as_found, title, relation, confidence, quality, timing_basis, start, end, precision,
             text, para, identity, timing, refs, city=None, region=None, kind="other_pre_oss_affiliation"):
        key = P + slug
        affiliations.append(dict(key=key, person_id=ROWS[row][0], organization_key=org, organization_name_as_found=org_as_found,
                                 role_title=title, occupation=title if kind == "occupation" else None, relationship_type=relation,
                                 employer_name_status="unnamed" if relation == "employment" else None,
                                 start_date=start, end_date=end, date_precision=precision, city=city, state_or_region=region,
                                 country="United States", pre_oss_temporal_basis=timing_basis, identity_confidence="high_confidence",
                                 claim_confidence=confidence, source_quality=quality, research_notes=timing,
                                 publication_status="published" if confidence == "high" else "publish_qualified"))
        claims.append(fact(row, key, text, para, identity, timing, quality, confidence, refs, key, kind))

    gearheart_identity = ("The original spelling Gearheart and T initial match the Army entry through a nonshared field. The court opinion and obituary use Jr.; the obituary corroborates Virginia legal practice and WWII Army counterintelligence.")
    gebetsberger_identity = ("The original distinctive name and M initial agree with the private Army linkage. The obituary uses the same name and explicitly identifies Army service with OSS; the Army entry independently records student status.")
    gedney_identity = ("The original name and J initial agree through the nonshared Army field. The coded secondary education occupation and dated 1942 Army record agree with the scholar's biography and the wartime LSA roster.")
    role(12, "gearheart-law", None, None, "lawyer in Arlington, Virginia", "employment", "high", A,
         "documented_prewar", "1938", None, "Practice began by 1938 per obituary; directly attested in January 1941",
         "Ernest T. Gearheart Jr. practiced law in Arlington before wartime service.",
         "Virginia Reports names Gearheart Jr. as counsel in 1941, and The Washington Post dates the beginning of his Arlington practice to 1938.",
         gearheart_identity, "The court record precedes the June 1942 Army entry. It lists counsel but does not prove Gearheart's employer or that he was self-employed. The obituary identifies a later partnership, not his employer in 1941.",
         [ref("va-court"), ref("gearheart-obit"), ref("army", "June 1942 Army entry; protected field withheld", True)],
         "Arlington", "Virginia", "occupation")
    role(16, "gebetsberger-school", "saint-anthony", "Saint Anthony High School", "high school student", "student", "medium", C,
         "documented_prewar", None, "1945", "Graduation year reported; school locality and exact date not established",
         "George M. Gebetsberger's obituary reports that he graduated from Saint Anthony High School in 1945 before his Army and OSS service.",
         "The obituary gives the school and graduation year. The late July 1945 Army record independently carries the student classification, but does not name a school.",
         gebetsberger_identity, "The obituary places education before Army service. It places his Sun Oil Company career after wartime service, so that employer is not included in pre-OSS data.",
         [ref("gebetsberger-obit"), ref("army", context=True), ref("codes", "Physical PDF p. 304, students", True)])
    role(19, "gedney-whitman", "whitman", "Whitman College", "undergraduate student", "student", "high", C,
         "documented_prewar", None, "1935", "Bachelor's degree year; exact enrollment dates unknown",
         "William J. Gedney graduated from Whitman College in 1935 before his teaching career and Army service.",
         "The Journal of Asian Studies dates the Whitman degree to 1935 and describes the subsequent high-school teaching.",
         gedney_identity, "The degree and Army entry dates firmly place the student affiliation before wartime service; there is no evidence of Whitman employment.",
         [ref("gedney-obit"), ref("gedney-roster", context=True)], "Walla Walla", "Washington")
    role(19, "gedney-teaching", None, None, "high school English teacher", "employment", "high", C,
         "documented_prewar", None, None, "Between the 1935 degree and 1942 Army entry; exact school appointments unknown",
         "Gedney taught English in high schools in Oregon and Washington before Army service.",
         "Hudak's obituary identifies the subject, occupation and states; the 1942 Army entry corroborates the secondary education category.",
         gedney_identity, "Teaching followed the Whitman degree and preceded his 1942 Army entry. The cited records do not name the employing district or dates of individual appointments.",
         [ref("gedney-obit"), ref("army"), ref("codes", "Physical PDF p. 171, code 031")], kind="occupation")
    role(19, "gedney-army-unit", "linguistic-unit", "Linguistic Service Unit, Special Service Div., U.S. Army", "Army language work", "military_assignment", "medium", C,
         "temporal_relation_uncertain", None, None, "1942 membership listing reproduced in a later history; reporting date is not a transfer date",
         "A wartime Linguistic Society of America listing places Gedney in the U.S. Army Linguistic Service Unit.",
         "Joos reproduces a wartime entry naming Gedney and the Linguistic Service Unit. Hudak describes Thai work in the Army's language unit in New York.",
         gedney_identity, "The early wartime assignment is documented, but the relationship of its start or end to OSS service is not established.",
         [ref("gedney-roster"), ref("gedney-obit")], "New York", "New York")

    gavreledes = "The linked casualty transcription has the same unusual full name and protected field as row 2, and the state museum indexes the wartime casualty list under the same name. Row 1 cannot independently be linked and is not merged."
    gelissen = "The unusual name and B initial align with the full name in Kluiters's OSS roster entry, and the index explicitly records a Dutch service clue next to the sergeant grade."
    claims.extend([
        fact(2, P + "gavreledes-identity", "The identifier-bearing index entry links to the wartime U.S. Army casualty record for Peter G. Gavreledes.",
             "The state museum indexes the War Department casualty list. A separately transcribed cemetery record supplies a protected crosswalk and the 351st Infantry Regiment.",
             gavreledes, "Casualty-era evidence only. The checked records do not establish whether that infantry posting preceded OSS or name a civilian employer.",
             C, "high", [ref("honor"), ref("burial")], kind="identity"),
        fact(42, P + "gelissen-identity", "The Dutch wartime roster compilation identifies the indexed Gerard B. Gelissen as Gerard Bernard Henri Gelissen.",
             "Kluiters names the Dutch individual and identifies his OSS service. The printed NARA index independently records a sergeant grade and the note Dutch Ar.",
             gelissen, "A wartime identity and printed Allied service clue, not a sourced date of accession or pre-OSS posting.",
             C, "high", [ref("gelissen")], kind="identity"),
        fact(44, P + "gellis-conflict", "The identifier printed for Marvin Gellis matches a wartime Army entry under a different name.",
             "The Army entry at the nonshared protected field is not named Marvin Gellis. The earlier job in it cannot be attributed to this OSS profile.",
             "The two given names and surnames conflict. There is no basis to accept an alias or merge now.",
             "No earlier occupation or Army service date assigned from the conflicting entry.", A, "conflicting",
             [ref("army", "Conflicting candidate; protected field withheld")], kind="identity"),
    ])

    rich_matches = {2: gavreledes, 12: gearheart_identity, 16: gebetsberger_identity, 19: gedney_identity, 42: gelissen}
    checked_historical = {2: 3, 9: 3, 12: 7, 16: 5, 19: 6, 26: 2, 27: 2, 36: 5, 39: 3, 42: 3}
    rejected_plausible = {1, 3, 4, 5, 7, 9, 10, 14, 17, 18, 21, 22, 23, 25, 26, 27, 28, 31, 32, 33, 35, 37, 38, 39, 44, 45, 46}
    updates, attempts = [], []
    for row, (pid, name, disposition, note) in ROWS.items():
        box = 265 if row <= 27 else 266
        identity = ("high_confidence" if row in AGREES or row in rich_matches else
                    "conflicting" if disposition == "C" else "ambiguous" if disposition == "I" else None)
        details = rich_matches.get(row, match(row) if row in AGREES else note if row in {1, 25, 26, 27, 39, 44} else None)
        variants = {6: ["Joseph F. Gaynor Jr."], 12: ["Ernest T. Gearheart Jr."], 19: ["William John Gedney"],
                    42: ["Gerard Bernard Henri Gelissen", "Bernard Gerritsen"]}.get(row)
        next_action = {
            1: "Compare both Box 265 Gavreledes folders with the original casualty roster before deciding whether the lines describe the same person.",
            2: "Review Box 265 and dated 351st Infantry and OSS personnel records for assignment sequence and last civilian role.",
            12: "Review Box 265 and Arlington prewar bar directories for the actual law practice arrangement and any intervening Army unit.",
            16: "Review Box 265 and 1945 school records for the institution's identity, graduation date, and Army-to-OSS timing; exclude postwar Sun Oil.",
            19: "Review Box 265 and local school registers in Oregon and Washington for the named school, and Army orders for the OSS transition.",
            39: "Compare Box 266 and wartime record-group files with Oriental Institute appointment records before assigning the dated teaching employment.",
            42: "Compare Box 266 and Dutch National Archives fonds 2.13.184 for dated Dutch enlistment, unit, or civilian predecessor.",
        }.get(row, f"Check Box {box} and period rosters, directories or personnel records for a dated earlier role or contrary identity evidence.")
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=details, name_variants=variants,
                            research_status=STATUSES[disposition], archival_review_priority="critical" if disposition in "IC" else "high",
                            manual_review_required=identity != "high_confidence", next_action=next_action))
        # Counts cover the original index and specifically reviewed sources, not search-result hits.
        reviewed = checked_historical.get(row, 4 if row in ARMY else 2 if row in AGREES or row in {25, 44} else 1)
        queries = f'PDF p. 164 row {row}, Box {box}: "{name}" with OSS, wartime, occupation, employment and biography; "{SEARCH_ALIASES.get(row, name)}" with NARA, CIA Reading Room and Library of Congress discovery.'
        attempts.append(dict(key=f"{P}row{row}", person_id=pid, source_adapter="manual_primary_source_review", query_text=queries,
                             query_variant_type="page_cohort_exact_official_and_occupation_discovery", started_at="2026-11-29T02:18:32-05:00",
                             completed_at="2026-11-29T02:22:00-05:00", outcome="source_reviewed", sources_reviewed=reviewed,
                             candidate_sources_rejected=int(row in rejected_plausible),
                             rejection_reasons=note if row in rejected_plausible else None,
                             research_notes=note, next_action=next_action, attempt_number=1, research_agent_version="before-oss-b1074-page164-v1"))
    return dict(bundle_version="batch-1074-page164-v1", reviewer="Before OSS page 164 records review",
                sources=sources(), organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=updates, research_attempts=attempts)


def write_decisions():
    with DECISIONS.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row, candidate, decision, note in ARMY_DECISIONS:
            writer.writerow(("candidate_match", candidate, decision, f"PDF p. 164 row {row}: {note}",
                             "Before OSS page 164 reviewer", "army-page164-v1"))


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_decisions()
