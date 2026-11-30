"""Replay the remaining forty individually reviewed entries of printed page 221."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1131-p221-closing-"
OUTPUT = ROOT / "research/evidence-page221-closing_batch-1131_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1131_page221_closing.csv"
I, R = "needs_identity_review", "requires_archival_review"
U, Q, M, H = "unresolved", "probable", "ambiguous", "high_confidence"
IAN = "d683d7ac-1ef9-5508-ace1-804a22056419"
IAN_ID = "The distinctive full indexed form Ian M. Hunter and a nonshared protected comparison field agree with the Army entry. The Army row does not support assigning the similarly named British actor's career."
ARMY_IDS = {
    3: ("1cfdb040-9227-5f3a-afaa-fb039881bdf4","probable"),
    9: ("8335e1a8-c4df-540a-ab4b-ce3f97cb5198","probable"),
    23: ("89b5dfe2-f8a6-5792-8f81-18f8863718d5","probable"),
    32: ("73cc8181-363a-5670-9b1d-6a543a03d1ee","accepted"),
    34: ("ac34c4ed-01ba-5693-bf2d-6e67a3a106ad","probable"),
}

# Case notes are bounded to what was reviewed. Search discoveries are not
# documentary assertions, and no row is labeled as exhausting the protocol.
ROWS = (
    (2,357,"fdb692c4-83c1-5a9c-a7de-275b64386e00",M,I,"Leroy J. Hummel; Army compare and wartime occupation",
     "No exact matching row in the surviving Army file. A shorter-name discovery with a later birth cohort does not bridge the wartime filing.",
     "Identify the original field type, grade and middle name before selecting a military or employment record.",("army",)),
    (3,357,"37217885-5e8b-518d-9d32-f2f867903113",Q,I,"Charles D. Humphreys / Humphries; Army row and prewar occupation",
     "The full indexed form and protected field agree in the March 18, 1942 Army entry. A second personal detail has not been established for this common name; chronological newspaper discoveries are not confirmed matches.",
     "Find the full middle name, dated service unit or location before assigning the farm-hand category or a firm.",("army",)),
    (4,357,"890197e9-4462-5141-9ed1-b74fc45e5202",U,R,"Francis J.M. Humphreys / Francis J. Humphreys; grade and civilian history",
     "The printed T/4 and two initials help separate this name from Francis Humphreys discoveries, but the protected field has no exact match in the surviving Army file.",
     "Check the service card for expanded initials, grade date and earlier occupation.",("army",)),
    (5,357,"b4b38868-6082-5178-980d-2808f88e0330",U,R,"S. J. Humphreys / Humphries; initials and wartime directories",
     "The index gives initials only. Same-surname newspaper results, including later hits, do not establish the expanded name or a wartime role.",
     "Find an original signed name and payroll or unit reference before expanding the initials.",()),
    (7,357,"9757fb50-385b-5508-8c50-5d083deb7360",U,R,"Jean W. Hungerford and Jean Hungerford; wartime employment",
     "The exact initial and the wartime employment search do not produce a documentary link to the filing. Other wartime Hungerford personnel are distinct.",
     "Establish full or earlier surname and wartime office through the original jacket.",()),
    (8,357,"19122bf9-34ad-56b5-99cf-99c51a92bf4f",U,R,"Warren Hunlein, Hünlein and Hunline; earlier work and military service",
     "The printed name is retained. Search returns bearing the rare surname do not establish this given name, an alias or a dated job.",
     "Read the signed name and first wartime appointment before testing expanded or corrected spellings.",()),
    (9,357,"cd02ce27-22c2-57e1-a56d-61cdfb0faea2",Q,I,"James N. Hunnicutt; Army protected comparison and Navy namesake",
     "The August 2, 1943 Army row agrees in the protected field and name. The Navy Cross listing is for James L. Hunnicutt, not N. No second personal clue establishes the sense of the Army filing or employer.",
     "Check original branch, grade and middle name; do not borrow the Navy career or treat a clerical code as a named employer.",("army","navy")),
    (10,357,"e6b8d1d0-45ba-59db-a043-fa1c28ebb368",M,I,"Clara L. Hunt; 1940–45 civilian occupation and OSS directories",
     "The middle initial alone does not link date or institution to the short printed name. Results for another Clara or a different Hunt are not used.",
     "Find a wartime office, earlier surname if documented, and middle name in Box 357.",()),
    (12,357,"0d944a16-571c-5ead-84b8-b824fa46fb94",M,I,"Harold Hunt; seven-digit comparison, wartime rosters and occupation",
     "No exact hit from the targeted seven-digit Army comparison. Newspaper results on the uninitialed name are not tied to the protected field, and there is no basis to associate this filing with E. Howard Hunt.",
     "Check the original field type, signed name and branch; use those to disambiguate period employers.",("army",)),
    (13,357,"0f0b4d2e-2e05-502a-a622-4706f4f2dd77",M,I,"Margaret E. Hunt; wartime work, city directories and newspaper lead",
     "The name-only and earlier newspaper leads provide no office, location or other identifying connection with the OSS filing.",
     "Establish the full middle and earlier surname and a wartime location before making any employment claim.",()),
    (14,358,"ffb383d1-caf5-5687-b493-c531c32ed0f3",U,R,"Phebe C. Hunt, Phebe Hunt and Phoebe Hunt; wartime work",
     "The printed form is Phebe. Older family-history hits and expanded name searches did not establish a documentary identity or employment connection for this entry.",
     "Use the Box 358 signature and departmental or local identifiers before introducing a spelling variant.",()),
    (15,357,"0d483966-7f29-5fae-829a-99758043b9e1",M,I,"Philip M. Hunt; contemporary press, Army and civilian occupation",
     "The ungraded source row cannot be matched to the same-initial press lead on name alone. No pre-OSS appointment attaches to this record.",
     "Find a middle name and wartime office or branch to compare against the period source.",()),
    (16,358,"ba9f20f7-bdac-5dd4-8a90-2b8e90c8a037",M,I,"Richard G. Hunt; WWII and nearby newspaper discoveries",
     "Press hits span prewar, postwar and nineteenth-century results. No record links the same-initial name to this filing or establishes a prior occupation.",
     "Resolve the full middle name and wartime location before adopting a contemporary directory match.",()),
    (17,358,"0adee742-1dff-5240-81c5-6193ad762fd3",M,I,"Ruth B. Hunt; wartime office, WAAC prefix and occupational sources",
     "The short protected field yields no matched WAAC variant with corroborating name. Clerical search results do not supply an independently verified middle name or department.",
     "Check whether the field is a service designation or filing number and verify a dated office or unit before assigning employment.",("army",)),
    (18,358,"acac5027-8645-5be5-9dc5-0df9965eff96",M,I,"Captain Thomas E. Hunt; wartime command and prewar occupation",
     "The grade is printed but no unit or date accompanies it. Postwar and nineteenth-century newspaper leads cannot independently establish a WWII captain or earlier job.",
     "Find commission date, branch and original wartime unit before comparing same-name captains.",()),
    (19,358,"a8b02751-8c1f-5f96-b36b-9ced8a756361",U,R,"Hunter, missing first name, private; index and nearby wartime references",
     "The printed asterisk is not a given name; the index notes the missing first name. No surname-only newspaper reference safely resolves the identity.",
     "Review the original jacket for a signed given name, private comparison field or unit.",()),
    (21,358,"8dc92b81-fb91-5c4c-ba9a-ab9fcbeba690",U,R,"Ashby E. Hunter; 1940s period press and wartime service",
     "There is a postwar discovery, but the available wartime searches did not connect this exact name to a service posting or prior work.",
     "Seek a dated earlier employer or a full middle name and wartime location in the dossier.",()),
    (22,358,"b55fbe2f-978b-5a3e-8bdd-eee243ed8fb4",M,I,"Charles R. Hunter; wartime staff and 1940–45 press",
     "Same-name newspaper discoveries from multiple places cannot distinguish this ungraded entry. None has a sufficiently corroborated link to the personnel folder.",
     "Get full middle name and wartime office or assignment before testing civilian jobs.",()),
    (23,358,"3f7a9fc8-a061-511e-9adc-195f7e0575bc",Q,I,"Daniel D. Hunter, lieutenant; Army entry and adjacent 1st lieutenant",
     "An exact field and name match the July 20, 1943 private entry. The index grades could reflect later promotion, but different private fields and no commission bridge keep the two Daniel D. profiles separate.",
     "Compare the enlistment and commissioning files before attaching the hotel or restaurant manager category or merging.",("army",)),
    (24,358,"d10821ec-45d4-572e-8275-fff2d4241652",M,I,"Daniel D. Hunter, 1st lieutenant; commission entry and nearby filing",
     "The two printed names and box match but the private fields differ in form, and the Army entry only matches the adjacent filing. No cross-reference or commission orders establish that both rows are the same person.",
     "Review both folders and dated officer appointment orders; this row receives no copied claim.",()),
    (25,358,"aeede342-1d0f-5ea3-83d2-cc784bef67bf",M,I,"Lt. Col. David A. Hunter; WWII branch, service and earlier work",
     "Modern military results and the nineteenth-century newspaper discovery cannot identify this wartime lieutenant colonel. No unit or consistent full name linked the period record.",
     "Find the original commission or wartime unit; do not use either David G. filing as a substitute.",()),
    (26,358,"c9d13108-66e0-5e01-bf75-496ff3043dbf",M,I,"David G. Hunter, T/5; Army comparison, variant Hunting and earlier occupation",
     "The exact protected-field screen did not yield a match. The 1886 newspaper discovery is out of period; the similar David G. Hunting name lacks a corroborating identifier.",
     "Recover military posting and civilian work from the technician's jacket and retain the separate Hunting filing.",("army",)),
    (28,358,"81923e8d-362a-5244-9a04-cb2d546e1f95",U,R,"Gertrude Laur Hunter and Gertrude Laura Hunter; wartime personnel and work",
     "Laur is printed in the given-name column; the reviewed discovery does not establish that it expands to Laura or refers to an earlier surname. No dated job is accepted.",
     "Check the signature and any staff roster for the exact given name and work history.",()),
    (29,358,"5f988f7c-4f94-594a-b855-b4e8d7b41b74",M,I,"Gordon R. Hunter; exact Army comparator and dated occupation",
     "There was no exact match in the surviving Army bulk file and no corroborated period affiliation in the name search. A nonhit does not exclude Army service.",
     "Confirm the full middle name, branch and earlier assignment from the original file.",("army",)),
    (30,358,"4f43fd75-36ec-5e09-8057-7f931bc80257",M,I,"Captain Harry H. Hunter; WWII and wartime employer",
     "The 1941 newspaper discovery and shortened variants do not establish the same captain or a dated pre-OSS position. Rank alone does not establish branch.",
     "Find the commission or wartime unit and use a separate identifier for the earlier employment search.",()),
    (31,358,"78cd422b-4c5b-5496-b487-1b6a2ec14444",M,I,"Herbert E. Hunter; 1942–44 wartime rosters and work",
     "The abbreviated surname results included other grades or initials. Nothing securely traces this ungraded filing to a particular pre-OSS employment record.",
     "Verify the full middle name and wartime office or unit before matching institutional records.",()),
    (32,358,IAN,H,"occupation_only_found","Ian M. Hunter; Army date and civilian code authors, editors and reporters",
     IAN_ID,"Identify a named publisher, author contract or service unit with an independent dated record.",("army","codes")),
    (33,358,"d26783ab-5364-5ede-90d8-bebec41da9ae",U,R,"James Thowa Hunter, Thoma, Thomas; exact and variant wartime searching",
     "The printed Thowa is retained. Fuzzy results contain other surnames or given names and do not document a signed spelling or pre-OSS work.",
     "Compare the original folder label with a signed item; do not normalize Thowa to Thomas without evidence.",()),
    (34,358,"16a8b04f-24a5-5a41-8d56-d7e27094d7b1",Q,I,"John C. Hunter Jr.; Army comparator and wartime directories",
     "The December 15, 1942 Army comparator agrees on protected field, initial and suffix. Numerous similar names and the newspaper discovery do not independently identify a unit, locality or civilian firm.",
     "Verify a dated unit and full middle name before interpreting the broad managers-and-officials code for this common name.",("army",)),
    (35,358,"91c3ad4f-287b-5b79-add7-8347fa30ce03",M,I,"Marjorie C. Hunter; WAAC-format comparison and wartime employment",
     "The short field did not produce a corroborating WAAC entry; similarly named genealogy candidates are not employer or identity evidence.",
     "Verify the field type and establish an office and earlier surname if present.",("army",)),
    (36,358,"54427771-87a6-56fa-b572-a7d4bb479612",M,I,"Rebecca Hunter; shorter name, OSS context and wartime occupation",
     "The uninitialed row cannot be assigned to a specific Rebecca Hunter from the reviewed war-era queries. No dated job connects with the indexed filing.",
     "Find a full name, role and wartime locality before using newspaper or directory candidates.",()),
    (37,358,"dfd2cf35-5775-5d25-b8c3-22f1239c5c55",M,I,"Richard C. Hunter; WWII and Washington/Michigan period newspaper leads",
     "Neither discovered locality supplies an additional wartime identifier for this common name. The newspaper names are not assigned as occupations.",
     "Obtain the full middle name and wartime affiliation before cross-checking the two regions.",()),
    (38,358,"7287eee8-59ad-5434-a6be-4d8da06a4015",M,I,"Robert G. Hunter; wartime work and seven-digit Army field",
     "The seven-digit comparison is a nonhit, and discovery returns overlap those recorded for Robert C. Hunter. The G. record is not interchangeable.",
     "Identify the original branch and a second individual fact before adopting any of the press evidence.",("army",)),
    (39,358,"a7f84f59-e986-55bf-bf32-c650b93f5163",M,I,"Robert C. Hunter; WWII rosters, short Army field and civilian work",
     "The seven-digit field did not match the surviving Army file. The overlapping Robert Hunter newspaper hits do not resolve C. versus G.",
     "Look for the dated original service or employment document with the full middle name.",("army",)),
    (40,358,"a1513055-0c63-5516-8a0b-184dccf662a0",Q,I,"Robert A.M. Hunter; same-initial veteran lead and seven-digit comparison",
     "A cemetery transcription records a Robert A. M. Hunter with Army service in WWII and Korea; no protected-field hit or signed wartime identity link was established. No occupation or earlier unit is assigned.",
     "Confirm the lead against an original Army personnel entry and seek his pre-OSS assignment or job.",("army",)),
    (41,358,"501c610a-e368-5e3e-8e93-9fed8594397b",M,I,"Thomas G. Hunter; WWII and older newspaper leads",
     "The short private field was not matched by a relevant named comparison. Widespread Thomas Hunter press results do not support a pre-OSS role tied to the middle initial.",
     "Use dated personnel orders to resolve the field and identify an independently corroborated earlier job.",()),
    (42,358,"e9330b75-8a11-56d9-b2c4-75b2a7c9475b",M,I,"David G. Hunting; WWII name search and Wilmington press lead",
     "Hunting is printed, not Hunter. The period press lead does not establish a signed variant or a service link with David G. Hunter.",
     "Compare a named signature or exact dated assignment from the two dossiers before merging or transferring evidence.",()),
    (44,358,"fd938b91-4f60-53d0-b6fa-3e78223ca9de",U,R,"Georgia E. Huntington; 1940 directories and wartime institution",
     "The initial and printed name do not fit unrelated split-word and same-surname discoveries. Nothing establishes an affiliation with Ellery Huntington or a prior employer.",
     "Look for the full middle name and a wartime location in the personnel file.",()),
    (45,358,"19bdeedd-de87-5ea0-8708-7c5cfdcaa383",M,I,"Louis C. Huot, Louis Charles Huot; wartime occupation and service",
     "The expanded-name search finds unrelated earlier and later people, not a dated comparison to the protected field. The initial C. is not expanded.",
     "Verify full name, service or staff role, and the field type before assigning an earlier workplace.",()),
    (46,358,"e9294dd8-1647-599f-ba6c-62b0b1976958",Q,I,"Kenneth B. Hurd Jr.; Norwich register and Army-era namesakes",
     "The Norwich alumni notice names a Kenneth B. Hurd without the junior suffix. It is a lead, not a match or evidence of employment for the indexed junior.",
     "Find a birth-year, signed full name or commission bridging the junior filing to dated records.",("norwich",)),
)


def build():
    idx, army, _, codes = official()
    sources = [
        dict(idx,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 357–358",
             locator="Printed p. 221, closing reviews"),
        dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT; bounded exact comparison of eligible, WAAC-prefix and seven-digit forms"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical p. 170; code 0-06, authors, editors, and reporters"),
        dict(source(P+"navy","https://valor.defense.gov/Portals/24/Navy%20-%20Navy%20Cross%20List%20-%202021%2002%2002.pdf",
                    "Navy Cross recipients, World War II","U.S. Department of Defense","Military Awards for Valor",None,
                    "Alphabetical listing: Hunnicutt, James L., a distinct initial.",A),access_date=DATE),
        dict(source(P+"norwich","https://archives.norwich.edu/digital/api/collection/p16663coll2/id/10243/download",
                    "Norwich University Record: Alumni notes","Norwich University","Norwich University Archives",None,
                    "New Addresses, Kenneth B. Hurd, ex-'21; no junior suffix.",B),access_date=DATE),
    ]
    updates, attempts, decisions = [], [], []
    for row,box,pid,identity,status,query,note,step,refs in ROWS:
        action = f"Review Box {box}. {step}"
        updates.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,
                            research_status=status,manual_review_required=True,next_action=action,
                            archival_review_priority="medium" if pid==IAN else "high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=2,started_at=DATE+"T03:12:00-05:00",completed_at=DATE+"T03:23:00-05:00",
                             query_text=f"Printed p. 221/{row}: {query}.",query_variant_type="page221_individual_case_review",
                             outcome="source_reviewed" if refs else "no_result",sources_reviewed=1+len(refs),
                             research_notes=note+(" Consulted: "+", ".join(P+s for s in refs)+"." if refs else ""),
                             rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
        if row in ARMY_IDS:
            cid, decision = ARMY_IDS[row]
            decisions.append((cid,decision,note))
    note = ("The October 5, 1943 Army record gives the broad code for authors, editors, and reporters. "
            "It identifies neither a specific job title or publisher nor the date of initial OSS service.")
    a = dict(key=P+"ian-occupation",person_id=IAN,relationship_type="unknown",
             role_title="Author, editor, or reporter (Army-recorded category)",
             occupation="Author, editor, or reporter",start_date="1943-10-05",end_date="1943-10-05",
             date_precision="Single dated Army observation",pre_oss_temporal_basis="temporal_relation_uncertain",
             identity_confidence=H,claim_confidence="high",source_quality=A,publication_status="publish_qualified",
             research_notes=note)
    c = dict(key=P+"ian-claim",affiliation_key=a["key"],person_id=IAN,claim_type="occupation",claim_text=note,
             evidence_paraphrase=note,identity_match_assessment=IAN_ID,temporal_assessment=note,match_notes=IAN_ID,
             claim_confidence="high",source_quality=A,publication_status="publish_qualified",
             sources=[dict(source_key=P+"index",support_type="context_only"),
                      dict(source_key=P+"army",locator_override="Army entry, October 5, 1943; protected fields omitted"),
                      dict(source_key=P+"codes",locator_override="Physical p. 170, civilian code 0-06")])
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 221 closing reviewer",
                sources=sources,person_updates=updates,research_attempts=attempts,affiliations=[a],claims=[c]),decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer = csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,state,note,"Before OSS page 221 closing reviewer",P+"v1")
                         for key,state,note in decisions)
