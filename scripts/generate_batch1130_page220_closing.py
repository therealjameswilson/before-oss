"""Replay the last page 220 first reviews and the corroborated Gary follow-up."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1130-p220-closing-"
OUTPUT = ROOT / "research/evidence-page220-closing_batch-1130_2026-11-30.json"
I, R, T = "needs_identity_review", "requires_archival_review", "needs_temporal_review"
U, M, H, Q, F = "unresolved", "ambiguous", "high_confidence", "probable", "confirmed"
STUART = "3afb0ff0-6fae-57d7-812e-3a6143a4db19"
PAIR = "p220-henry-stuart-hughes-b1130"
HUGHLING = "fe4a6dfc-956c-5f09-bcf4-0bf787ee5cf3"
GARY = "35c2550c-a316-5771-a943-98eb37c21803"
GARY_MATCH = (
    "The OSS board interview agrees with the indexed full name and private comparison field "
    "for the Hugh S. Gary filing. A different indexed name linked by the private field is "
    "retained separately pending an explicit alias or filing correction."
)
HUGHLING_MATCH = (
    "The aircraft-loss entry has the same full name and exact protected comparison field. "
    "The group crew roster supplies the aircrew job, and the dissertation cites the "
    "wartime report under the exact name Wallace C. Hughling."
)

ROWS = (
    (2,355,"e35c343f-aab6-5a2d-b853-37b7cb377c24",H,R,"William C. Huff; short Army comparison and civilian occupation",
     "The official Army row matches the exact name and seven-digit comparison field after padding. It records corporal on October 2, 1941; civilian code 999 does not identify an occupation or establish unemployment.",
     "Obtain the earlier job and transfer chronology from the OSS jacket or the associated Army file.",("army",)),
    (6,355,"a1556b21-93f4-53a3-aed8-cc4330b28c15",M,I,"James H. Huggins, James Huggins; WWII grade, rosters and civilian occupation",
     "Exact and shortened searches did not establish a second corroborating identifier for the James H. filing. The other Huggins lines are not interchangeable.",
     "Find a full middle name, grade or wartime locality before matching directory or Army records.",()),
    (8,355,"d61cd3ac-485f-5278-bb06-85c9544a3b5d",M,I,"Arthur E. Hughes; short Army comparison, WWII and 1940 occupation",
     "The seven-digit field gave no exact match in the surviving merged Army file after padding. Its absence is not evidence against service, and the names Arthur Sander and Arthur W. are not substitutes.",
     "Identify the private field type and a dated unit or occupation on the original filing.",("army",)),
    (10,355,"154253b2-aa11-5998-9eec-046a6e1210f1",U,R,"Arthur Sander Hughes, Arthur S. Hughes; wartime and 1940–45 occupational sources",
     "The exact three-part name identifies the index, not an independent workplace. Results splitting Sander and Hughes into different people are excluded.",
     "Establish a signed full name and dated institutional connection from the personnel file.",()),
    (11,355,"39d92dec-f4fd-5d6d-a861-a39ee8044744",M,I,"Barbara Hughes; quoted Office of Strategic Services and wartime civilian employment",
     "The short, uninitialed name has no independent personnel linkage in reviewed discovery results. Other wartime women named Hughes do not establish this identity.",
     "Identify an earlier surname if documented, plus a middle name or wartime department.",()),
    (12,356,"eee19872-f2c4-5634-b4b9-e91fb646f4be",U,R,"Bettyjane Hughes, Betty Jane Hughes; exact variants, wartime employment and OSS",
     "The actor Jane Greer is a false-positive result: the source discusses an association with someone named Hughes, not Hughes as her surname or OSS employment.",
     "Use the distinctive printed given name, without correcting its spacing, to locate a wartime staff record.",("greer",)),
    (14,356,"e4ad5fb6-8849-5620-bcd1-00f3a684d375",M,I,"Grace K. Hughes, Grace Hughes; OSS and wartime employer or occupation",
     "The initial K. does not connect the directory and wartime discovery hits to an OSS filing. No name-only employment candidate is accepted.",
     "Find a signed middle or prior surname and a wartime office before comparing contemporary directories.",()),
    (16,356,"bbc85c97-6692-5806-a283-64da2a1f75b0",M,I,"Harry R. Hughes; protected Army comparison and wartime occupational research",
     "No exact protected-field hit in the surviving Army comparison confirms the R. filing. The separately reviewed Harry D. filing does not resolve it.",
     "Confirm service branch and the exact middle name; reassess only on a documented identity bridge.",("army",)),
    (17,356,"8a1a80b4-fa84-58eb-846a-41eecb463c1e",Q,I,"Henry S. Hughes, Henry Stuart Hughes, H. Stuart Hughes; Yale and Amherst records",
     "University records place historian Henry Stuart Hughes in OSS and document the shortened Stuart name. The Henry S. and Stuart H. entries share grade and box, but the latter lacks a matching protected field. The identity remains a possible match, not a merge or a copied employment claim.",
     "Compare both Box 356 folders for a signed name, common identifier or explicit cross-reference.",("yale","amherst")),
    (18,356,"373e2956-3397-537a-aa0f-006333fb7847",M,I,"Jesse L. Hughes; short Army comparison, bomber records and dated work",
     "The surviving seven-digit comparison did not establish a match. A similar name in a 1945 aircrew lead does not tie a second identifier to the filing or show a pre-OSS role.",
     "Check the field type and compare the dated transfer or original unit before choosing a namesake.",("army",)),
    (22,356,"02fc58fb-a860-55a7-ba42-d26484b87828",M,I,"Kenneth D. Hughes; WWII unit and 1943–44 civilian occupation",
     "The exact-initial discovery pass did not tie a period unit or job to the Box 356 entry. Same-name later careers are not earlier affiliations.",
     "Find the full middle name and original assignment or place of employment in the personnel file.",()),
    (23,356,"0daa4eec-963d-5719-a517-8b8031ca047a",M,I,"Leland M. Hughes; protected Army comparison, World War II and employment",
     "The private-field screen did not recover a linked Army row. Other Leland names or rounded initials do not resolve the filing.",
     "Establish full name, field type and a dated military or civilian role before making a claim.",("army",)),
    (26,356,HUGHLING,H,T,"Wallace C. Hughling, Wallie Hughling; dated aircraft-loss record, bomber roster and OSS context",
     "An exact-name and protected-field match anchors the October 5, 1943 aircrew observation. Later dealings with the Allied mission do not prove an OSS transfer or employee relationship.",
     "Review the personnel dossier and RG 226, Entry 154, Box 39, Folder 571. Establish whether or when formal OSS service began and check earlier civilian employment.",("greece","roster","aircraft")),
    (29,356,"4e04bda3-67a5-5497-b22b-e2da686e8d1f",M,I,"George M. Huguet and George Huguet; short Army comparison and wartime service",
     "No exact match to the seven-digit numeric field was established in the surviving bulk Army records. Other Huguet entries do not connect the field to this particular person.",
     "Check whether the field is a commission, service, or personnel control number before applying an outside career.",("army",)),
    (31,356,"b65f8d43-cbf7-548f-be87-5211412d34be",M,I,"Barbara Hulbert; exact wartime name, OSS context and occupational records",
     "No dated identity bridge was recovered. Later people with that name and wartime papers with different Hulbert names are not evidence for this filing.",
     "Establish a wartime office and full or earlier name from the personnel dossier.",()),
    (32,356,"76392fcd-8165-5bdf-be74-910a4fb06ab0",U,R,"A. P. Hulder, AP Hulder; initials, period rosters and 1943–44 institutional references",
     "The initials-only printed line cannot be expanded from the reviewed discoveries. Similar surnames without a dated OSS link were not assigned.",
     "Inspect the signed full name and office in the original file before pursuing variants.",()),
    (33,356,"88abbd50-d7f2-5225-8ef9-1ac79e8f07a8",M,I,"James Edward Hulett, James E. Hulett; wartime military or civilian records",
     "Discovery included a same-name child in the wartime period and military listings with different middle names. No usable linkage to the indexed adult career is established.",
     "Use the original file's date, grade and full name to separate the same-name records.",()),
    (35,356,"f319f274-0d8a-535b-9df2-cce8f12c41e0",U,R,"Isabel S. Hulings, Isabel Hulings and Isabel Huling; 1940–45 occupational sources",
     "The index gives Isabel S., not Salena C. No reviewed contemporary source identifies a dated role for this filing; a similar surname is not an identity link.",
     "Obtain a signed middle name and wartime location without assigning the neighboring filing's evidence.",()),
    (36,357,"80a954dc-b5f6-542e-9558-a40ba25bbf66",U,R,"Salena C. Hulings, Salena Hulings and Selena Hulings; wartime work",
     "A name mention without a dated role does not establish an OSS connection or earlier employment. The distinct Isabel S. record was kept separate.",
     "Find the date and wartime organizational connection in the original file before matching directory entries.",()),
    (37,357,"933c5863-1699-5544-a094-51b0d3e2f6b4",H,R,"John P. Hulka; padded Army comparison and earlier work",
     "The matching private field and name point to an Army entry dated November 6, 1945, after OSS dissolution. That record adds Sr. and has civilian code 000. Neither establishes a pre-OSS affiliation or supplies a correction to the printed name.",
     "Check the original personnel jacket and an earlier service or employment record; retain the original indexed form.",("army",)),
    (40,357,"effa69f3-6c2c-53a6-a34c-2d24c617c722",Q,T,"John C. L. Hulley; OSS history project, prewar and wartime occupational chronology",
     "Kermit Roosevelt's foreword assigns Hulley the Europe–Africa–Middle East section of the history project. It does not name him as one of the former OSS members in its separate lists or show his pre-OSS employment.",
     "Find an original appointment, personnel form or transfer date before assigning the history-project material to an earlier work sequence.",("war-report",)),
    (41,357,"8dd7b068-6b82-5045-9d30-5aac737c51c2",M,I,"Virginia A. Hulley, Virginia Hulley; contemporary directories and wartime work",
     "Exact and variant searches yielded other middle initials. The 1942 school roster for a Virginia Pearl Hulley does not document the indexed Virginia A. or employment.",
     "Find an original signature or department; do not assign a different middle name.",()),
    (42,357,"c33ad0ef-d5c4-58e7-bbae-d74ffd49ea68",U,R,"George L. Hulliberger, George Hulliberger; 1940 Michigan directories and occupation",
     "Newspaper search hits can combine George L. with Hulliberger from an adjacent item. Same-surname local records do not independently link this exact name to a pre-OSS workplace.",
     "Identify a reliable locality or unit and consult original directories and the personnel dossier.",("ingham",)),
    (45,357,"58fc1670-3773-5321-8b43-81e6991993fb",M,I,"Virginia B. Hulvey, Virginia Hulvey; exact and shortened names in wartime employment",
     "The shortened name produced no credible dated occupational result tied to the middle initial. A modern directory association is not evidence.",
     "Verify the fuller or earlier name and wartime office before selecting a directory entry.",()),
    (46,357,"39b56ff6-5c99-5033-b516-c3eab60d6ebc",Q,I,"Margaret Humlong, Margaret Humlong Steele Morris; wartime work and institutional records",
     "An obituary discovery identifies the distinctive Humlong name, but the available discovery does not link its subject to the OSS filing or establish an earlier job.",
     "Use the original personnel file or a wartime school or employment record to confirm or disprove the name link.",()),
)


def build():
    idx, army, _, _ = official()
    sources = [
        dict(idx,key=P+"index",access_date=DATE,locator="Printed p. 220, closing reviews, and p. 163/6"),
        dict(army,key=P+"army",access_date=DATE,
             locator="ASNEF.FIN.DAT; protected exact comparisons, including seven-digit forms after padding"),
    ]
    materials = (
        ("board","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=11",
         "Office of Strategic Services board interviews, Allied Armies in Italy","Office of Strategic Services",
         "Hoover Institution Library & Archives","1944-05","Printed p. 11, interview XXXVII, Hugh S. Gary",A),
        ("greece","https://etd.ohiolink.edu/acprod/odb_etd/ws/send_file/send?accession=kent1271704826&disposition=inline#page=173",
         "Time on the Mountain: The Office of Strategic Services in Axis-Occupied Greece, 1943–1944",
         "Kyriakos Nalmpantis","Kent State University / OhioLINK","2010-05",
         "Printed pp. 160–162; notes 249–251 reference RG 226, Entry 154, Box 39, Folders 571 and 589.",C),
        ("roster","https://www.armyaircorps-376bg.com/pow_internees_evadees.html",
         "376th Bombardment Group: prisoners, internees, and evaders","376th Bombardment Group veterans' site",
         "376th Bombardment Group veterans' site",None,"Petty crew entry identifies Hughling as co-pilot.",C),
        ("aircraft","https://aviationarchaeology.gr/wp-content/uploads/2015/12/B-24-Liberator-losses-in-Greece-1942-1945.pdf",
         "B-24 Liberator losses in Greece, 1942–1945","Aviation Archaeology in Greece",
         "Aviation Archaeology in Greece",None,"October 5, 1943, crew entry for Wallace C. Hughling; protected field not reproduced.",C),
        ("yale","https://as13dev-new.library.yale.edu/4084.pdf","Guide to the H. Stuart Hughes papers",
         "Manuscripts and Archives","Yale University Library",None,"Biographical note, pp. 5–6; names and Army/OSS chronology.",B),
        ("amherst","https://www.amherst.edu/library/archives/sources-on-college-history-/virtual-history-bookshelf/amherst-magazine-index",
         "Amherst Magazine index","Amherst College Archives and Special Collections",
         "Amherst College",None,"Index entry under Henry Stuart Hughes.",B),
        ("war-report","https://www.ossreborn.com/files/War%20Report%20of%20the%20OSS%20Volume%201.pdf",
         "War Report of the OSS, Volume I","History Project; foreword by Kermit Roosevelt",
         "U.S. War Department; facsimile hosted by OSS Reborn","1947",
         "Foreword, printed p. 4; credit for organizing the Europe–Africa–Middle East section.",A),
        ("ingham","https://archive.cadl.org/ICN1969-04-02.pdf","Ingham County News, April 2, 1969",
         "Ingham County News","Capital Area District Libraries","1969-04-02",
         "Page A-2; OCR excerpts with the surname are not an exact printed name or dated work record.",C),
        ("greer","https://www.life.com/arts-entertainment/jane-greer-the-actress-whose-career-howard-hughes-tried-to-quash/",
         "Jane Greer: The Actress Whose Career Howard Hughes Tried to Quash","LIFE",
         "LIFE",None,"The two names in the headline refer to different people.",C),
    )
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in materials)
    sources[2]["document_number"] = "HIA-GOODFELLOW-4-A-9-9-9"
    orgs = [
        dict(key=P+"g2",canonical_name="U.S. Army — G-2, 102nd Infantry Division",
             historical_name="G-2, 102nd Infantry Division",
             organization_type="Army divisional intelligence staff",sector="military",country="United States"),
        dict(key=P+"376th",canonical_name="U.S. Army Air Forces — 376th Bombardment Group",
             historical_name="376th Bombardment Group",organization_type="Army Air Forces group",
             sector="military",country="United States",
             normalization_notes="Account and roster assign different subordinate squadron numbers; group-level identification retained."),
    ]
    people, attempts, affiliations, claims = [], [], [], []
    for row,box,pid,identity,status,query,notes,step,refs in ROWS:
        action = f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=notes,
                           research_status=status,archival_review_priority="medium" if status==T else "high",
                           manual_review_required=True,next_action=action,
                           **({"possible_duplicate_group":PAIR} if row==17 else {}),
                           **({"name_variants":["Wallie Hughling"],"commissioned_officer":True,
                               "personnel_category":"commissioned_army_officer"} if row==26 else {})))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T02:55:00-05:00",completed_at=DATE+"T02:59:00-05:00",
                             query_text=f"Printed p. 220/{row}: {query}.",query_variant_type="page220_individual_search_and_handoff",
                             outcome="source_reviewed" if refs else "no_result",sources_reviewed=1+len(refs),
                             research_notes=notes+(" Consulted: "+", ".join(P+r for r in refs)+"." if refs else ""),
                             rejection_reasons=notes,next_action=action,research_agent_version=P+"v1"))
    people.append(dict(person_id=STUART,manual_review_required=True,possible_duplicate_group=PAIR))
    action = "Review Box 263 for an employer name and dated civilian service; verify whether the separate, differently named filing is a cross-reference."
    people.append(dict(person_id=GARY,identity_status=F,identity_evidence=GARY_MATCH,
                       research_status="completed",manual_review_required=True,
                       archival_review_priority="medium",next_action=action))
    attempts.append(dict(key=P+"gary-followup",person_id=GARY,source_adapter="manual_primary_source_review",
                         attempt_number=2,started_at=DATE+"T02:55:00-05:00",completed_at=DATE+"T02:59:00-05:00",
                         query_text="Printed p. 163/6: Hugh S. Gary; original OSS interview XXXVII and private identity comparison.",
                         query_variant_type="direct_personnel_linkage",outcome="source_reviewed",sources_reviewed=2,
                         research_notes="Confirmed the April 1943 transfer from the 102nd Infantry Division and the earlier floor-manager role.",
                         rejection_reasons="The report does not name the store and does not connect the different indexed name to Gary.",
                         next_action=action,research_agent_version=P+"v1"))

    def add(k,pid,org,found,role,kind,confidence,quality,temporal,claim_type,statement,evidence,timing,refs,
            *,end=None,precision=None):
        publication = "publish_qualified" if confidence=="medium" else "published"
        affiliations.append(dict(key=P+k,person_id=pid,organization_key=P+org if org else None,
                                 organization_name_as_found=found,role_title=role,relationship_type=kind,
                                 employer_name_status="unnamed" if kind=="employment" else None,
                                 end_date=end,date_precision=precision,immediate_pre_oss=temporal=="explicit_immediate",
                                 pre_oss_temporal_basis=temporal,identity_confidence=F if pid==GARY else H,
                                 claim_confidence=confidence,source_quality=quality,publication_status=publication,
                                 research_notes=timing))
        match = GARY_MATCH if pid==GARY else HUGHLING_MATCH
        claims.append(dict(key=P+k+"-claim",person_id=pid,affiliation_key=P+k,claim_type=claim_type,
                           claim_text=statement,evidence_paraphrase=evidence,identity_match_assessment=match,
                           temporal_assessment=timing,match_notes=match,claim_confidence=confidence,source_quality=quality,
                           publication_status=publication,sources=[dict(source_key=P+"index",support_type="context_only"),
                                                            *(dict(source_key=P+s) for s in refs)]))

    add("gary-g2",GARY,"g2","G-2, 102nd Infantry Division","Army staff sergeant","military_assignment","confirmed",A,
        "explicit_immediate","immediate_pre_oss_affiliation",
        "Hugh S. Gary transferred into OSS from the G-2 staff of the U.S. Army’s 102nd Infantry Division on April 16, 1943.",
        "The wartime interview records the date and directly names the division’s G-2 staff as the unit from which he transferred.",
        "The board report dates the transfer; the start of the division posting is not established.",
        ("board",),end="1943-04-16",precision="Exact OSS transfer date; division appointment start unknown")
    add("gary-floor",GARY,None,None,"Department-store floor manager","employment","confirmed",A,"documented_prewar",
        "occupation","Gary had worked as a floor manager at an unnamed department store before joining the Army.",
        "The interview identifies the store type and role, not the employing firm.",
        "The report explicitly places the role in civilian life before Army entry in November 1942. It does not explicitly confirm that this was the last civilian job.",
        ("board",),precision="Before Army entry in November 1942; tenure dates unknown")
    add("hughling-crew",HUGHLING,"376th","376th Bombardment Group","Co-pilot","military_assignment","medium",C,
        "temporal_relation_uncertain","other_pre_oss_affiliation",
        "Wartime loss and crew records identify Wallace C. Hughling as a 376th Bombardment Group co-pilot in October 1943. No formal transfer to OSS has been established.",
        "The group roster gives the crew role; the aircraft-loss compilation and dissertation agree on the date.",
        "The documented aircrew role precedes reported contact with the Allied mission. The exact sequence relative to any formal OSS appointment is unknown. Sources disagree on the squadron, so only the group is shown.",
        ("roster","aircraft","greece"),precision="Single documented aircrew observation, October 5, 1943")
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 220 closing reviewer",sources=sources,organizations=orgs,
                person_updates=people,research_attempts=attempts,affiliations=affiliations,claims=claims)


if __name__ == "__main__":
    data = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
