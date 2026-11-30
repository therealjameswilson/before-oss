"""Replay case-level page 236 Army, auxiliary, and identity reviews."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import DATE

P = "b1146-p236-doc-"
REV = "Before OSS page 236 documentary reviewer"
OUT = ROOT / "research/evidence-page236-documentary_batch-1146_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1146_page236_documentary.csv"
RUTH = "bd1cd7ef-941d-57e6-9474-1ae61f6c35ac"
ROSS = "28770bae-fc85-5a87-9b3a-9fddf64a1b6e"
H = "high_confidence"
I = "needs_identity_review"
T = "needs_temporal_review"
X = "conflicting_sources"

# Rows are individually compared before any evidence is admitted. An Army
# occupation code cannot name a civilian employer or by itself date OSS entry.
ROWS = (
    (13,381,"9a089470-680a-5617-917e-f9c79528bc4b","1e2fb128-f57a-5885-8a1a-c0b52a1451e3","probable",I,
     "Joseph P Jones and Corporal Joseph Jones; exact nonshared comparison, July 1943 Army record and wartime service and school discovery",
     "The protected field agrees with a July 29, 1943 Joseph P. Jones Army entry. The grade then is Private, not the Corporal printed by OSS; the grades could be sequential. Twelve Army entries share the first name and P. initial. No signed middle name, promotion date, or second independent link was established. The student code does not resolve the case or identify a school.",
     "Read the signed full name and dated Corporal order; separately check the Army record and any original enrollment statement."),
    (14,381,"bfac865b-6603-56e5-a285-5f0ebdba7104","833c1b8a-6c1c-5cc1-a884-4894964034d1","probable",I,
     "Kenneth W Jones and Kenneth Jones; 1944 Army entry and wartime mechanical-engineering or appointment searches",
     "The protected field agrees with an Army entry dated October 16, 1944. Thirty Army entries share the first name and W. initial. That entry names no employer, and the wartime searches did not independently join the filed person to a position. The Army's occupational category is not assigned to the common-name profile.",
     "Verify the signed W. expansion and recruiting locality using a dated employment, appointment, or service document."),
    (16,382,"a2534971-4543-5785-9983-625f4f975df3","033a5ad4-c6d5-5005-87bc-d1e8b8f6ecd6","probable",I,
     "Leonard F Jones, Leonard Jones and comparison with Lieutenant Leonard T Jones; Army entry and office employment discovery",
     "The nonshared field agrees with a Leonard F. Jones Army entry of October 23, 1942; four other entries share the same name and initial. Neither a second independent identifier nor a dated civilian workplace was found. The adjacent Lieutenant Leonard T. Jones has a different initial and is not used to supply a role or a grade.",
     "Verify the signed F. expansion, locality and a separate dated employment or initial service document."),
    (18,382,"c111999e-c275-5abc-99e6-edd5b1192494","a621439f-3fbe-5394-b109-aaca85b285ae","probable",I,
     "Leslie A Jones and Leslie Jones; exact Army comparison and prewar occupation and wartime obituary discovery",
     "The July 18, 1942 Army entry agrees on the protected field. Five rows share the name and A. initial. No signed middle name or separately dated work document joins that candidate to the OSS filing. The civilian code does not establish a named employer or an OSS transfer.",
     "Check the signed A. expansion and dated intake and workplace locality in the file before assigning an occupation."),
    (21,382,"e8172e4e-8a60-5345-8e96-f7b2c6537d2f","d9dc7a7e-6b54-5a45-9de4-1fefbc84999e","conflicting",X,
     "Loyd E Jones, Lloyd E Jones as separate search spelling, and field candidate Curtis H Downs Jr.; Army, wartime and veteran-record checks",
     "The exact protected field identifies Curtis H. Downs Jr. in the May 18, 1943 Army entry rather than the indexed Loyd E. Jones. That discrepancy is substantive. No alias is supported, and the student code is not transferred. The index spelling Loyd is retained.",
     "Read the original field, its label and signed name; check whether a transcription or file-reference error explains the differing Army entry."),
    (23,382,"548d7ec7-8260-5d93-b687-1fcad6e8aa6c","d718c3ec-9b10-54d0-a63f-c3eecab92f79","probable",I,
     "Marshall L Jones and Marshall Jones; exact protected-field comparison, Army names, June 1943 entry and wartime employment discovery",
     "The field agrees with an Army entry of June 8, 1943. Eight results share the printed name and L. initial. A wartime result can match the name without documenting this person's locality or appointment; no second independent marker was established. No occupational code or firm is assigned.",
     "Find the signed L. expansion and a dated location and employment or assignment statement for the same person."),
    (34,382,"8d03ee2e-2776-5e2e-a53f-b58a7f14bce4","cfbee29a-c767-54ba-b3ec-8a4939d3a832","probable",I,
     "Staff Sergeant Robert E Jones, Robert E Jones and Robert Jones; Army field and dates, grade chronology and contemporary military announcements",
     "The field and initialed name agree with a Private dated December 3, 1942. Staff Sergeant as printed may reflect a later grade but no dated promotion corroborates it. The Army comparison includes 237 entries with the same first name, surname and E. initial. Other Jones names on this page do not share this filed field. The military and managerial leads remain unassigned.",
     "Obtain the signed middle name and Staff Sergeant promotion date or original unit order, and require a dated link to the civilian work."),
    (36,382,"8aa32aa2-f545-534e-84c9-96156e6bfa51","ee6bb2ca-a312-5fb3-85e8-002f210905a6","probable",I,
     "Robert K Jones and Robert Jones; exact field comparison, October 1944 Army record and wartime office or service leads",
     "The field agrees with one of 28 Army entries with this first name, surname and K. initial. The October 9, 1944 record identifies no civilian office or date of OSS intake. The unnumbered Robert Jones on the preceding line supplies no independent corroboration.",
     "Find the signed K. expansion, recruiting locality, and employment declaration. Do not merge with the adjacent names."),
    (37,382,ROSS,"02fb9e20-8126-579c-8e09-b61816f572e5",H,"occupation_only_found",
     "Ross A Jones and Ross Jones; exact nonshared field, first-name and initial frequency, Army manual code 783, and period workplace discovery",
     "The distinctive given name and A. initial agree with a uniquely matched nonshared field in the pinned Army record dated March 10, 1942. A second name-only Ross A. entry has a different field. The codebook groups the matched occupation under mechanics and repair work not elsewhere classified, without naming a trade specialty, unit or firm.",
     "Find the named workplace, specialty and dated recruiting or transfer record before assigning a civilian employer or immediate predecessor."),
    (39,382,RUTH,"cbb52f23-be19-5a82-be6b-cf612bdebe59",H,T,
     "Ruth L Jones and Ruth Jones; printed auxiliary prefix and matching nonshared field, date and AUX/WAAC branch codes, civilian 137, separate chronology against the auxiliary statute",
     "The Army auxiliary number corresponds after adjusting only the printed hyphen convention. The nonshared field and the first name, surname and L. initial agree. The May 22, 1943 record independently carries the auxiliary grade and branch codes. The civilian stenography or typing code does not describe her military duties or identify an employer. Her actual OSS intake and final earlier assignment remain undated.",
     "Read the dated intake and auxiliary assignment records and any civilian employment statement. Verify the sequence without inferring WAC service."),
    (41,383,"8e3b0e78-f94e-537b-8919-53cf5c623a0b","df3ebcf4-3017-5441-bfa8-47cd91974a06","probable",I,
     "Vernon L Jones and Vernon Jones; exact field, December 1941 Army record, and farm, roster and veteran searches",
     "The nonshared field agrees with an identified Army entry dated December 21, 1941, but eight Army results share the first name and L. initial. No separate identifying record corroborates the linked Army candidate or names a civilian workplace. A pre-OSS observation date alone cannot resolve the identity.",
     "Confirm the signed full name and one more documented identifier before assigning a civilian occupation or Army posting."),
    (45,383,"477d4a5e-25f0-5c4e-9d00-f6683d75f77c","959f3c3e-4541-52bb-b6fb-8324cb8139d8","conflicting",X,
     "William M Jones Jr., William M Jones, and Army protected-field comparison; suffix variants and 1941 service discovery",
     "The protected field retrieves an October 4, 1941 Army row whose merged-file name string disagrees with the index and does not establish the Junior suffix. The field match alone cannot repair or explain the distinct name text. No code or earlier career is transferred; the original Junior filing remains separate.",
     "Inspect the original index field and signed full name with Junior suffix, then compare the Army image or service card to determine whether the name string was damaged."),
)


def ref(tag, **kwargs):
    return dict(source_key=P+tag, **kwargs)


def build():
    index, army, tech, codes = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 381–383",
             locator="Printed p. 236, rows and boxes specified for each comparison"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; exact and separately labeled printed auxiliary matches"),
        dict(tech,key=P+"tech",access_date=DATE,locator="Physical pp. 44–46; date, grade, branch and civilian code layout"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical pp. 171 and 177; civilian categories 1-37 and 7-83"),
        dict(source(P+"statute","https://www.govinfo.gov/content/pkg/STATUTE-56/pdf/STATUTE-56-Pg278.pdf#page=1",
                    "An Act to establish a Women’s Army Auxiliary Corps for service with the Army of the United States",
                    "United States Congress","U.S. Government Publishing Office, Statutes at Large","1942-05-14",
                    "Public Law 77-554, 56 Stat. 278, section 1; authority for noncombatant service with the Army",A),
             access_date=DATE,archival_identifier="Public Law 77-554; 56 Stat. 278"),
    ]
    people, attempts, decisions, affiliations, claims = [], [], [], [], []
    for row,box,pid,cid,identity,status,query,notes,step in ROWS:
        action = f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=notes,research_status=status,
                           next_action=action,manual_review_required=True,archival_review_priority="medium" if identity==H else "high"))
        attempt_refs = ["index", "army", "tech"] + (["codes", "statute"] if pid==RUTH else ["codes"] if pid==ROSS else [])
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T08:08:00-05:00",completed_at=DATE+"T08:15:00-05:00",
                             query_text=f"Printed p. 236/{row}, Box {box}: {query}.",query_variant_type="army_record_case_adjudication",
                             outcome="source_reviewed",sources_reviewed=len(attempt_refs),
                             research_notes=notes+" Consulted: "+", ".join(P+tag for tag in attempt_refs)+".",
                             rejection_reasons=notes,next_action=action,research_agent_version=P+"v1"))
        decisions.append((cid,"accepted" if identity==H else identity,notes))

    for row,pid,tag,org,role,relationship,date,conf,temporal,summary,time_note,extra in (
        (37,ROSS,"mechanic",None,"Mechanic or repairer, not elsewhere classified","unknown","1942-03-10","high","documented_prewar",
         "Ross A. Jones's March 10, 1942 Army record gives his civilian category as mechanic or repairer, not elsewhere classified.",
         "The observation predates OSS. It does not identify a civilian employer, the start or end of a job, or whether the person went directly from that job to this Army entry.",
         [ref("codes",locator_override="Physical p. 177; 7-83, mechanics and repair workers not elsewhere classified")]),
        (39,RUTH,"auxiliary","Women's Army Auxiliary Corps","Auxiliary (recorded entry grade)","government_assignment","1943-05-22","medium","temporal_relation_uncertain",
         "A May 22, 1943 Army record documents Ruth L. Jones with the Women's Army Auxiliary Corps; how this relates in time to her OSS entry remains unverified.",
         "The record documents auxiliary status on a date when OSS already existed. It does not give an assignment, a transfer to OSS, a posting, or a later WAC entry.",
         [ref("statute",support_type="context_only")]),
        (39,RUTH,"stenography",None,"Stenographer or typist","unknown","1943-05-22","medium","temporal_relation_uncertain",
         "Ruth L. Jones's May 22, 1943 auxiliary entry records her civilian occupation category as stenographer or typist.",
         "The civilian code appears on the auxiliary entry. No employer, job dates or order relative to OSS recruitment is established. It is not evidence of her auxiliary duties.",
         [ref("codes",locator_override="Physical p. 171; 1-37, stenographers and typists")]),
    ):
        key=P+tag
        pub="published" if conf=="high" else "publish_qualified"
        match=next(r[7] for r in ROWS if r[2]==pid)
        affiliations.append(dict(key=key,person_id=pid,organization_key=P+"waac" if org else None,
                                 organization_name_as_found=org,occupation=None if org else role,role_title=role,
                                 relationship_type=relationship,start_date=date,date_precision="Single dated record observation",
                                 pre_oss_temporal_basis=temporal,identity_confidence=H,claim_confidence=conf,publication_status=pub,
                                 source_quality=A,research_notes=time_note))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,
                           claim_type="other_pre_oss_affiliation" if org else "occupation",claim_text=summary,
                           evidence_paraphrase=summary,identity_match_assessment=match,temporal_assessment=time_note,match_notes=match,
                           claim_confidence=conf,source_quality=A,publication_status=pub,
                           sources=[ref("index",support_type="context_only",locator_override=f"Printed p. 236/{row}, Box 382"),
                                    ref("army",locator_override=f"Army record dated {date}; protected field omitted"),
                                    ref("tech",support_type="context_only"), *extra]))

    return dict(bundle_version=P+"v1",reviewer=REV,sources=sources,person_updates=people,research_attempts=attempts,
                organizations=[dict(key=P+"waac",organization_id="13cb93ac-0a5a-5267-8bc3-4a0c36294476",
                                    canonical_name="Women's Army Auxiliary Corps",historical_name="Women's Army Auxiliary Corps",
                                    aliases=["WAAC"],organization_type="military service component",sector="military",
                                    country="United States",normalization_notes="The canonical organization covers the national auxiliary. Fort Oglethorpe, Georgia is retained on the individual affiliation that documents the Third Training Center there; it is not assigned to every member.")],
                affiliations=affiliations,claims=claims), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        for cid, decision, note in decisions:
            writer.writerow(("candidate_match",cid,decision,note,REV,P+"v1"))
