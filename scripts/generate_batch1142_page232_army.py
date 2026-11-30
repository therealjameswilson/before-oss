"""Record individual adjudications of printed page 232 Army comparisons."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1142-p232-army-"
OUTPUT = ROOT / "research/evidence-page232-army_batch-1142_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1142_page232_army.csv"
REVIEWER = "Before OSS page 232 Army identity reviewer"
ELLSWORTH_CANDIDATE = "66f2b5b4-df4b-5064-986f-3650e06a29a8"

# All dates and codes are private research observations unless explicitly
# promoted with a linked, checked code-list entry in the last two columns.
ROWS = (
    (4,374,"c17d6725-59af-5dd8-aaab-d826748aa3a0",None,"1940-02-26","999",
     "The name agrees only when a leading zero is added to the printed field. The Wisconsin educator's obituary identifies a 1902 birth and school employment, whereas the padded Army lead ends its birth-year field in 99. These do not corroborate each other. The Army code is not evidence of unemployment.",
     "Read the signed name, original field and birth year from Box 374 before assigning any school or employment.",None,None),
    (7,374,"7d3cb153-3ccb-5b82-9272-3ca3ed0ee15e","3280df68-824b-5a01-90a0-f8dc6355a6dd","1942-07-24","105",
     "Ten Army rows use James E. Johns exactly. The protected field matches one, but the name's directory and casualty leads do not independently corroborate the matched individual. No clerical work is attached.",
     "Find the original full middle name or recruiting locality and a dated independent record for the matching person.",None,None),
    (8,374,"8e210b24-f397-5fa5-8a7d-7a23c8922923","4d7d476e-1a6b-5b19-a410-6fafd8a0f8b3","1942-08-29","693",
     "Three Army rows use James M. Johns exactly. The protected field agrees with one; the dated James Matthew Johns namesake and period locality searches did not independently corroborate the match. No extractive-industry role or oil employer is assigned.",
     "Use the signed middle name and a period employer record or independent posting before assigning a civilian category.",None,None),
    (12,375,"422aa593-e7da-5230-b16c-a795466ac26f","5ba35b36-6307-5b62-80ef-3d7e7b458f9e","1942-11-02","185",
     "Seven exact Army names occur. The nonshared field agrees with one. Published records for similarly named Albert and Peter Albert Johnson do not establish the same person or prove a sales assignment.",
     "Verify full middle name, locality or citizenship and a dated workplace before accepting a civilian role.",None,None),
    (14,375,"4bac6921-1341-5498-af56-c8390452ebff","022d232f-20cd-5169-be83-1d08540184b0","1943-10-27","736",
     "Twelve exact Army names occur. The protected field agrees with one; the New York and contemporary employer leads do not establish a second independent discriminator. No driving job is assigned.",
     "Verify full middle name and recruiting locality; seek a dated roster or civilian work statement.",None,None),
    (21,375,"d6ec6167-740c-56fd-970d-0192bcbce5d3","1a526fe2-fd85-51e5-8f6b-a3ce45e8f9ea","1944-01-04","992",
     "Forty-five Army rows use Carl L. Johnson exactly. The protected field agrees with one; period and namesake leads did not link a school or a separate identifying event. The student code is held.",
     "Compare the signed middle name and documented education or date and locality of Army entry.",None,None),
    (22,375,"f7e6ddfd-78c1-5628-a058-5783b7845863","ddb58125-30c2-5839-b0ff-00bd8bb79828","1942-12-01","992",
     "The Army spelling is unique in the comparison, but its two-digit birth field is implausible for the recorded WWII entry date. The record image is needed to determine why. A genealogy namesake does not resolve this anomaly or identify a school.",
     "Check the original enlistment card, signed birth year and named school in the personnel file.",None,None),
    (24,375,"8039107d-628a-59dd-ba40-dc9df87d2498","c3f73bee-84a2-58da-bffe-b988b13eb852","1941-10-22","002",
     "Seven exact Army names include the Junior suffix. The protected field agrees with one; wartime paperwork and entertainment searches did not independently link an actor to the indexed file. No stage role, company or studio is attached.",
     "Find the full signed name and check a contemporary cast list or dated Army document against two period identifiers.",None,None),
    (29,375,"91de86c0-6055-5858-87a2-a636182f1a55","c11565a8-5de5-5ae5-89b8-e1fb404b424b","1943-06-24","992",
     "Eighteen exact Army names occur. The nonshared field agrees with one, but the period military and school leads do not separate that person from namesakes. No enrollment is attached.",
     "Crosscheck the signed middle name and school or wartime posting against the original identity field.",None,None),
    (35,375,"7e2ef09b-6194-5fed-b268-9f701ec90192",None,"1942-04-28","999",
     "The name agrees only after adding a leading zero to the printed field. Several namesakes appear in service and directory records. The padding and incomplete Army occupation field support no employer or claim of unemployment.",
     "Verify field length and full middle name in Box 375 before comparing dated prior employment.",None,None),
    (40,376,"3daa2870-76d7-506a-b19a-258262c2b2df","5170e6da-f645-5d8c-b30c-21c979778942","1942-11-13","553",
     "Twenty-one Army rows use Elmer W. Johnson exactly. The printed field agrees with one Army record, but its civilian code cannot be attributed without independent corroboration. The nearby lieutenant Elmer G. Johnson is not the same filing.",
     "Confirm the W. middle name, locality and earliest dated assignment or prior civilian statement.",None,None),
    (43,376,"2ec73179-0345-5d6a-8821-4ebc058afd0b","92073428-902d-5e43-9064-d653ccdf920d","1944-01-03","992",
     "The exact unshared field and distinctive full name agree with the only Army spelling Erwin K. Johnson. Period record discovery did not name a school. No school, employer or field of study is inferred.",
     "Review Box 376 for a school, dated enrollment and the relationship of Army entry to OSS intake.",304,"Student"),
    (45,376,"4ebac569-31f4-5ee1-ab10-434d9394f28c","6e7ece1c-c9dd-5e82-89bf-384e5909d909","1941-01-31","339",
     "The exact unshared field and distinctive full name agree with the only Army spelling Eules M. Johnson. This is labor in the nursery or landscaping category, not nursery ownership. The separate Box 375 Eules Johnson entry lacks the corroborating field.",
     "Review Box 376 for a named nursery or landscape employer, exact dates and a possible cross-reference to Box 375.",172,"Nursery or landscaping laborer"),
    (46,376,"fe1a8698-582b-5c08-b252-0a7fe820ae0a","f294a464-747f-59b2-968b-458bfef8b413","1942-11-28","118",
     "Seven exact Army names occur. The protected field agrees with one, but later and local-directory namesakes do not independently corroborate it. No industry, clerical role or place of work is assigned.",
     "Verify the full middle name and original field alongside a dated industry or service record.",None,None),
)


def ref(tag, **extra):
    return dict(source_key=P+tag, **extra)


def build():
    index, army, tech, codes = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 374–376",
             locator="Printed p. 232, row and box identified in each case"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; exact comparisons and two separately labeled optional padded leads"),
        dict(tech,key=P+"tech",access_date=DATE,locator="Physical pp. 44–46; Army entry record layout and field boundaries"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical pp. 172 and 304; codes 3-39 and 9-92"),
        dict(source(P+"johns","https://www.wiclarkcountyhistory.org/2data/58/58044.htm",
                    "Johns, Edward G. (1902–1984)",None,"Clark County, Wisconsin History & Genealogy",None,
                    "Transcribed obituary; candidate school employment and birth year, not linked to the index",C),access_date=DATE),
    ]
    people,attempts,affiliations,claims = [],[],[],[]
    decisions = [(ELLSWORTH_CANDIDATE,"accepted",
                  "Reviewed in page 232 opening: exact distinct field, official OSS service, Michigan and birth-year corroboration.")]
    for row,box,pid,cid,day,code,assessment,action,page,role in ROWS:
        identity = "high_confidence" if role else "probable"
        research_status = "needs_temporal_review" if code=="992" and role else "occupation_only_found" if role else "needs_identity_review"
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=assessment,research_status=research_status,
                           next_action=action,manual_review_required=True,archival_review_priority="medium" if role else "high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T06:37:45-05:00",completed_at=DATE+"T06:41:00-05:00",
                             query_text=f"Printed p. 232/{row}, Box {box}: name variants, exact versus padded Army field, Army namesake count, and individual wartime and occupational queries.",
                             query_variant_type="army_occupation_adjudication",outcome="source_reviewed",
                             sources_reviewed=4 if role else 3 if row in (4,22) else 2,
                             research_notes=f"Army record dated {day}; civilian field {code}. {assessment}",
                             rejection_reasons=assessment,next_action=action,research_agent_version=P+"v1"))
        if cid:
            decisions.append((cid,"accepted" if role else "probable",assessment))
        if not role:
            continue
        student=code=="992"
        key=P+f"work-{row}"
        prior=day<"1942-06-13"
        confidence,pub=("high","published") if prior else ("medium","publish_qualified")
        timing=("The date is the Army observation, not the beginning or end of the earlier activity. "+
                ("This observation predates the creation of OSS. " if prior else "The timing of OSS entry relative to this observation is not established. ")+assessment)
        affiliations.append(dict(key=key,person_id=pid,role_title=role,relationship_type="student" if student else "unknown",
                                 start_date=day,date_precision="Army-entry observation; not a job or enrollment start",
                                 pre_oss_temporal_basis="documented_prewar" if prior else "temporal_relation_uncertain",
                                 identity_confidence=identity,claim_confidence=confidence,source_quality=A,publication_status=pub,
                                 research_notes=timing,**({} if student else {"occupation":role})))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,
                           claim_type="other_pre_oss_affiliation" if student else "occupation",
                           claim_text=f"The Army entry dated {day} records the civilian category: {role}.",
                           evidence_paraphrase="The Army record supplies a broad civilian category but does not name an institution.",
                           identity_match_assessment=assessment,temporal_assessment=timing,match_notes=assessment,
                           claim_confidence=confidence,source_quality=A,publication_status=pub,
                           sources=[ref("index",support_type="context_only",locator_override=f"Printed p. 232/{row}, Box {box}"),
                                    ref("army",locator_override=f"Army entry dated {day}; protected identity field withheld"),
                                    ref("tech",support_type="context_only"),
                                    ref("codes",locator_override=f"Physical p. {page}, civilian code {code}")]))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=sources,person_updates=people,research_attempts=attempts,
                affiliations=affiliations,claims=claims),decisions


if __name__ == "__main__":
    bundle,decisions=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        for cid,decision,assessment in decisions:
            writer.writerow(("candidate_match",cid,decision,assessment,REVIEWER,P+"v1"))
