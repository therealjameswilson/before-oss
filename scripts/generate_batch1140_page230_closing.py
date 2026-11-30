"""Close the remaining page 230 first reviews with case-specific next actions."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1140-p230-closing-"
OUTPUT = ROOT / "research/evidence-page230-closing_batch-1140_2026-11-30.json"
U, M, Q = "unresolved", "ambiguous", "probable"
I, R = "needs_identity_review", "requires_archival_review"

ROWS = (
    (1,371,"59bd2766-1a0a-570e-b2e2-e9ded3cbab2b",U,R,
     "Edward O Jelles, Edward Jelles, and Eduard Jelles; U.S. and Dutch wartime and civilian records",
     "No signed O. expansion or earlier workplace ties any variant to this index entry. Dutch nationality or wartime affiliation cannot be inferred from a surname.",
     "Verify the signed name, country or recruitment office, and a dated employment or military record.",()),
    (3,371,"f07612f1-e5ec-546d-a1c1-c801416fc9b7",M,I,
     "John J Jendrzejczak and John Jendrzejczak; exact Army comparison, U.S. service and Polish records",
     "No exact Army field hit. Memorial and community-history namesakes lack a verified link to the printed J. initial and protected field.",
     "Read the signed middle name and protected field before comparing dated service or a workplace.",("army",)),
    (4,371,"e7481761-f771-5cce-b7e4-ce0720254b69",U,R,
     "Leo F Jenifer, Leo Jenifer and possible given-name expansion; period employment and WWII records",
     "Historical periodical and surname discovery did not provide an independently linked Leo F. Jenifer or a dated previous role.",
     "Read the signed name and recruiting locality, then use those details in a period directory search.",()),
    (5,372,"7d97bfce-7a4c-572e-9886-0f9128af32b9",M,I,
     "Doris D Jenings and Doris D Jennings; wartime Federal work, institutional and newspaper records",
     "The original prints one N. The double-N variant is a search lead only; available same-name results do not identify a dated workplace or this filing.",
     "Inspect the signed spelling, middle name and recruiting office before assigning any work history.",()),
    (8,371,"e76a3038-adc9-54c6-b25c-d6414663a706",M,I,
     "Edward Earl, J Jenkins, Edward Earl Jenkins and Edward Earl Jenkins Jr.; exact Army crosscheck and period employment",
     "No exact Army field hit. The printed terminal J is retained; the Junior suffix and any service or employment are unconfirmed.",
     "Check the signed suffix and protected field and compare a dated assignment or civilian statement.",("army",)),
    (9,371,"18dc042a-331a-5e67-8a8e-0a7062a9791e",M,I,
     "Elwyn V Jenkins and Elwyn Jenkins; optional padded comparison, military and occupational biography discovery",
     "No optional padded Army hit. Later biographies and cemetery discoveries do not corroborate the V. initial and original field as a wartime match.",
     "Identify the field type and full middle name before choosing a service record or period employer.",("army",)),
    (11,371,"449c3e9e-7f65-57f2-b780-f044be30f70b",M,I,
     "Captain John C Jenkins and John Jenkins; period general orders, OSS source checks and occupational discovery",
     "Wartime general-order and roster leads do not independently join the full name, captain grade and an OSS assignment. No branch is inferred.",
     "Obtain a signed full name, branch and dated captain's order, then trace the previous assignment separately.",()),
    (12,371,"d8fcfa84-87dc-573a-90e7-fa775b1456fb",M,I,
     "John M Jenkins and John Jenkins; wartime intelligence histories, military records and prewar jobs",
     "Common or abbreviated names in broader intelligence histories do not corroborate this file or a dated role.",
     "Get the signed middle name and at least two independent wartime identity details, such as locality and appointing office.",()),
    (13,371,"b6225b84-c7c6-5146-ba0f-0eaf5f6ce4dc",M,I,
     "Lewis A Jenkins and Lewis Jenkins; historical service and earlier work, wartime Navy-related discovery",
     "The shorter wartime names and later professional namesakes do not establish this filing or a prior employer.",
     "Verify the full signed middle name, wartime locality or service branch before attributing an occupation.",()),
    (14,371,"5d2abbba-eed1-521c-a6bf-4f477a2e074d",M,I,
     "Marion C Jenkins and Marion Jenkins; wartime occupation, local records, and institutional discovery",
     "Directory and archival namesake results do not join the exact initial and a documented 1940s appointment. No identity inference is made from the given name.",
     "Find the signed full name and a dated period office, school, or locality to disambiguate.",()),
    (17,372,"5d6ad241-a2eb-5779-acb7-33a71fe76224",M,I,
     "Frances P Jenks and Frances Jenks; prewar directories, civilian archives and period newspaper searches",
     "No accessible period result securely joins the P. initial and this entry to a dated workplace. Later directory and memorial results do not establish it.",
     "Obtain full signed name and a contemporaneous recruiting-office or residence locality, then verify a dated prior institution.",()),
    (19,372,"8d3dbb5d-075f-528f-84c5-0ad67f3759a6",M,I,
     "Frank A Jenne and Frank Jenne; WWII employer, later radio references, municipal and institutional namesakes",
     "Postwar radio and obituary discoveries do not date employment or verify the exact-person wartime filing. Radio activity is not automatically an occupation.",
     "Confirm the full middle name, wartime dates and recruiting locality before linking a period radio or employer record.",()),
    (20,372,"d97fbbae-2b79-579a-a228-2081d7461833",M,I,
     "John J Jenne and John Jenne; wartime service, optional padded Army comparison and earlier work",
     "No optional padded Army hit. Public service namesakes do not verify the J. initial plus the protected field on this filing.",
     "Confirm the field type and signed middle name, then find a dated posting or civilian work form.",("army",)),
    (21,372,"20ff2bdd-cac1-57a5-83a7-bca32365bba1",U,R,
     "J. S. Jenner and Jenner with first and middle initials, WWII publications and official discovery",
     "Initials-only leads and broader wartime histories cannot establish an expanded name. No known relation to Myron S. Jenner.",
     "Read the full signature and recruiting details rather than supplying a given name from a namesake.",()),
    (22,372,"87e6716a-d764-57bd-ac2a-8d89049c3dd6",M,I,
     "Technician Fifth Grade Myron S Jenner, Myron Jenner; exact Army comparison and historical employer checks",
     "No exact Army field hit. Reviewed shorter names do not verify this grade, middle initial and field simultaneously.",
     "Read the original protected field and dated Army roster or intake, then check the earlier civilian-history form.",("army",)),
    (23,372,"b73134be-501a-5420-b859-085033f5a07d",M,I,
     "Charles B Jennings and Charles Jennings; WWII employment, optional padded comparison, and independent officer or civil sources",
     "No optional padded Army hit from the index field; the other printed context is not assumed to identify a service. Exact namesake discoveries do not bridge the filing.",
     "Inspect the original field and note labels in Box 372 and obtain a separate dated assignment or workplace.",("army",)),
    (24,372,"ca66091d-846c-5cd8-9680-c0cc30091ca5",M,I,
     "Clara Jennings; wartime civilian employment, exact-name archives and publications",
     "General wartime publications and same-name hits do not identify the individual. No printed middle initial, rank or field narrows them.",
     "Find a full signed middle name, date and recruiting office or locality before comparing employers.",()),
    (25,372,"b776b8af-3f39-5a3e-b892-531bc7c95920",Q,I,
     "First Lieutenant Clyde Jennings and Clyde Jennings Jr.; Army comparison, wartime intelligence biography, rank and prewar work",
     "No optional padded Army hit. The obituary of Clyde Jennings Jr. identifies a WWII intelligence officer but does not state OSS service, his wartime grade, or when the later named employment began.",
     "Compare the original officer field and signature, Junior suffix, and dated commission before transferring either intelligence or employment history.",("army","clyde",)),
    (26,372,"d743e5c1-1803-5a19-a1d5-386ef1233695",M,I,
     "Dorothyy Jennings and Dorothy Jennings; exact printed spelling, WWII civilian work and Federal/institutional records",
     "The original PDF retains Dorothyy. The shortened form gives namesakes, not a verified correction or documented earlier job.",
     "Read the signature and original typist's form; seek a linked recruiting office, full name and prior occupation.",()),
    (27,372,"15e71bf8-1c8f-5153-b947-14d6288be1e8",U,R,
     "Emmett K Jennings and Emmett Jennings; period directories, civilian employment, service and archives",
     "Later obituary and archive indexes do not join the K. initial and a wartime role to this filing.",
     "Verify signed full name and a geographic or organizational corroborator before assigning a workplace.",()),
    (29,372,"505de2fb-3bfa-56fd-b3d1-4f1ac423e947",M,I,
     "Lieutenant commander Robert Jennings; naval rosters, same-name officer papers and prior work",
     "Several occupational and naval namesakes lack a direct OSS bridge. The printed grade does not establish a particular ship, branch record, or employer.",
     "Obtain full middle name and an independent naval posting or commission with the name and date.",()),
    (30,372,"358b7e77-4a4f-5546-affd-f19fc1c4cc79",U,R,
     "Rosalie S Jennings and Rosalie Jennings; wartime office work, historical newspapers and obituary checks",
     "The earlier regional and shorter-name results do not verify the S. initial on a case-linked institutional or work record.",
     "Recover the signed middle name and recruiting locality or surviving prior-work statement.",()),
    (32,372,"2b7e0fba-dbad-5284-9e2b-55986cbfe1d0",M,I,
     "Thomas J Jennings and Thomas Jennings; OSS name, wartime service, optional padded comparison and 1940s work",
     "No optional padded Army hit. Related service and work leads do not verify the middle initial and official field together.",
     "Check original field type and signed full name; require a dated period service or work record.",("army",)),
    (33,372,"f0792247-2d77-50c2-a954-11c501032bdf",M,I,
     "William Jennings; uninitialed WWII OSS and civilian work; compare adjacent William R Jennings",
     "The neighboring William R. Jennings has a middle initial and a field absent here. Neither the proximity nor general same-name biographies establishes duplication.",
     "Compare both signed Box 372 covers. Obtain two corroborating period details before assigning either a prior role.",()),
    (34,372,"5e9f40ec-d324-5ab8-aecd-1dea806d7fe6",M,I,
     "William R Jennings; exact Army field, wartime OSS and earlier occupational documents; compare separate William Jennings",
     "No exact Army field hit. The adjacent uninitialed entry is not used to fill this one's employment history, and later engineering references lack an identity bridge.",
     "Confirm the signed R. expansion, service field and dated origin or employer; preserve both entries.",("army",)),
    (36,372,"ee7184fc-6ca2-5420-88bf-350385250e5c",M,I,
     "Lieutenant Anton Jensen, Lt Anton Jensen and Danish løjtnant; Danish resistance and Allied files",
     "The original says Danish. The national biography's Anton Toldstrup is not identified by the indexed Jensen surname. Other wartime candidate names do not establish rank and affiliation together.",
     "Check the signed Danish name and any alias, unit and dated Allied assignment in Box 372 or Danish official files.",("toldstrup",)),
    (38,372,"a2e888bd-fcad-50c0-b404-1421b5f4cb53",M,I,
     "Finn B Jensen and Finn Jensen; wartime Allied and Danish archives, prewar employer and academic-name leads",
     "The academic authorship and later directories identify namesakes or undated leads; none verifies the B. middle name and a dated link to OSS.",
     "Identify the signed full name, recruiting office and dates before attempting an employer or school match.",()),
    (40,373,"22078bc1-548c-530f-b630-6ab3f58fa1f6",M,I,
     "Jean L Jensen and Jean Jensen; wartime civilian work, military rosters and regional directories",
     "The contemporary record was not identified by the name and initial alone. An older or later name match does not establish a role or branch.",
     "Obtain a signed middle name and dated recruiting or workplace context as independent discriminators.",()),
    (42,373,"1aed0ee5-0275-5528-9d83-b33bd40323d6",M,I,
     "Karl E Jensen and Karl Jensen; wartime archives, Danish-language reference searches and prewar work",
     "Civic and later directory names do not corroborate the initial and a dated appointment. Nationality and organization remain unresolved.",
     "Verify the full signed middle name, original language or recruiting locality and a dated assignment.",()),
    (43,373,"580be865-3ebf-5e73-b0da-57031db04aab",M,I,
     "Robert L Jensen and Robert Jensen; wartime service archives and historical occupational searches",
     "The candidate results do not independently verify this person or a dated earlier role. No link to other nearby Jensen entries is assumed.",
     "Find a full signed name and two additional period identifiers, then compare a service posting or civilian work record.",()),
    (44,373,"8f643b31-b09c-5090-a5b2-1af445b8cdbc",M,I,
     "Soren B Jensen and Søren B Jensen; wartime roles, earlier employers and Danish archival variants",
     "Later company and directory hits do not identify the wartime Soren B. Jensen. The historical name and use of the diacritic remain unverified beyond the printed spelling.",
     "Check the signature and period language or locality before reusing a historical or commercial name.",()),
)


def build():
    index, army, _, _ = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 371–373",
             locator="Printed p. 230, individual row and box"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; exact comparisons and separately labeled optional padded no hits"),
        dict(source(P+"clyde","https://www.legacy.com/us/obituaries/timesunion/name/clyde-jennings-obituary?id=26012381",
                    "Clyde Jennings Jr. obituary",None,"Florida Times-Union via Legacy.com","2006-05",
                    "Biographical paragraph states WWII intelligence service but does not name OSS; candidate context only",C),access_date=DATE),
        dict(source(P+"toldstrup","https://biografiskleksikon.lex.dk/Anton_Toldstrup","Anton Toldstrup",None,
                    "Dansk Biografisk Leksikon / Lex",None,
                    "Name and wartime narrative; different surname, not a verified alternative for Lt. Anton Jensen",B),access_date=DATE),
    ]
    people, attempts = [], []
    for row,box,pid,identity,status,query,note,step,refs in ROWS:
        action = f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,research_status=status,
                           next_action=action,manual_review_required=True,archival_review_priority="high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T06:00:00-05:00",completed_at=DATE+"T06:07:00-05:00",
                             query_text=f"Printed p. 230/{row}: {query}.",query_variant_type="page230_individual_case_review",
                             outcome="source_reviewed" if refs else "no_result",sources_reviewed=1+len(refs),
                             research_notes=note+(" Consulted: "+", ".join(P+s for s in refs)+"." if refs else ""),
                             rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 230 closing reviewer",sources=sources,
                person_updates=people,research_attempts=attempts)


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
