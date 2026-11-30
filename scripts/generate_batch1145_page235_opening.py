"""Replay the first five corroborated Army observations on printed page 235."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1145-p235-opening-"
OUT = ROOT / "research/evidence-page235-opening_batch-1145_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1145_page235_opening.csv"
REV = "Before OSS page 235 opening reviewer"
ROWS = (
    (7,"06c60c3f-17a3-5460-b75a-5d7af3e2b028","82c36f4f-974f-5f3b-bd50-dbe4ce2fb56c",
     "Morton C Joldersma","1943-06-03","992",304,"Student",
     "The exact nonshared field and full unique Army name agree. A historical report with first-person evidence supplies the same unusual name in full and in documented changed name order, consistent with the Army age and California locality. No named pre-OSS school or independent enrollment dates were established.",
     "Check Box 380 and a dated school or training record to establish enrollment dates and the sequence of the OSS intake.",
     ("carlile",),["Morton Carlile Joldersma","Morton Joldersma Carlile"]),
    (9,"f96e9bcc-4d75-5f2f-890f-bedb37ce882d","f7596c7b-a7db-58cd-aaff-1421fd28292c",
     "Albert E Jolis","1943-04-13","097",171,"Manager or official, not elsewhere classified",
     "The exact nonshared field and the sole full Army name agree. The independent history identifies Albert Jolis as an OSS veteran and documents his later diamond-industry career. The broad Army category does not assign him to a business or public office, and it does not date his commission.",
     "Read Box 380 for the earlier occupation statement, employer, commission and actual OSS intake date. Do not backdate Diamond Distributors, Inc., or a relative’s employer.",
     ("epstein",),[]),
    (11,"9ea8c2fe-7674-5e54-96d3-8d6c846082d2","ac980896-bd3c-55b9-8325-04b7799a09b1",
     "George C Jolliffe","1942-05-05","747",174,"Longshoreman or stevedore",
     "The exact nonshared field and sole full Army name agree. The Maryland National Guard index’s George Thomas Jolliffe does not corroborate the C. name; no role is transferred from that lead. The civilian code names no port, company or union.",
     "Read the full signed name and any prior-work form in Box 380 and confirm the port or employer in a dated record.",
     ("mdguard",),[]),
    (14,"a5b59316-21f8-5ec8-8df9-506e98efa0d7","6a05f2ac-caf4-52bb-a0fd-cbbe890dd085",
     "Alfred J Jonas","1942-01-20","175",171,"Salesperson",
     "The exact nonshared field and sole full Army name agree. The nearby Jonas and Jones names remain separate. This civilian code supplies no company, product or military specialty.",
     "Find the original signed prior-work form and dated promotion, then seek the name of the seller or employer.",
     (),[]),
    (35,"40419204-bbd9-5b96-b89f-ae2c444d9801","f051ff58-cac5-5f73-befb-f95cafa583f9",
     "Ellwyn C Jones","1942-11-21","678",174,"Machine-shop and related work, not elsewhere classified",
     "The exact nonshared field and sole full Army name agree. Later institutional and roster discoveries do not establish a named shop. The code is a broad machine-shop category, not a particular shop, employer or engineering position.",
     "Verify dates and the named shop, if recorded, in the original Box 380 employment and appointment papers.",
     (),[]),
)


def ref(tag, **extra):
    return dict(source_key=P+tag, **extra)


def build():
    index, army, tech, codes = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Box 380",
             locator="Printed p. 235, rows 7, 9, 11, 14 and 35"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; independently reviewed name and field matches"),
        dict(tech,key=P+"tech",access_date=DATE,locator="Physical pp. 44–46; Army date and civilian occupation fields"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical pp. 171, 174 and 304; Army civilian categories"),
    ]
    docs = (
        ("carlile","https://sandiego.cfwebtools.com/images/files/REVISED%20Historic%20Nomination%20Report%20-%202354%20Plum%20St%20-%20LOW%20Res%20w%20Cover.pdf",
         "Historical nomination report: The Samuel and Della Campbell Speculation House","Kiley Wallace and Alexandra Wallace",
         "California Department of Parks and Recreation forms, City of San Diego historic resources record","2020-10",
         "Physical pp. 17–18; name history and excerpt of the San Diego Yacht Club oral history, 2007",B),
        ("epstein","https://www.2facetruth.com/diamond-invention/chap19.htm","The Rise and Fall of Diamonds, chapter 19: The War Against Competitors",
         "Edward Jay Epstein","Simon & Schuster; online chapter reproduction as The Diamond Invention","1982",
         "Mid-1970s Diamond Distributors section; identifies Jolis as an OSS veteran without an intake date or earlier workplace",C),
        ("mdguard","https://msa.maryland.gov/msa/stagser/s1400/s1499/html/ssi1499j.html",
         "Military Department service records, Maryland National Guard index","Maryland State Archives",
         "Maryland State Archives",None,"MSA S1499-37561; George Thomas Jolliffe is a different initial, not an identity bridge",A),
    )
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in docs)
    people,attempts,claims,affiliations,decisions=[],[],[],[],[]
    for row,pid,cid,name,day,code,page,role,match,action,refs,variants in ROWS:
        student=code=="992"
        prior=day<"1942-06-13"
        confidence,pub=("high","published") if prior else ("medium","publish_qualified")
        timing=("This is an Army-entry observation date, not the beginning or end of the activity. "+
                ("The record predates the creation of OSS. " if prior else "The timing of OSS intake relative to this observation is not established. ")+
                "The Army category is not a named employer or staffing decision.")
        people.append(dict(person_id=pid,identity_status="high_confidence",identity_evidence=match,
                           research_status="needs_temporal_review" if student else "occupation_only_found",
                           next_action=action,archival_review_priority="medium",manual_review_required=True,
                           **(dict(name_variants=variants) if variants else {})))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T07:21:00-05:00",completed_at=DATE+"T07:29:00-05:00",
                             query_text=f"Printed p. 235/{row}: {name}; exact Army field and full name, special spelling, occupational code and dated biography discovery.",
                             query_variant_type="documentary_army_occupation_review",outcome="source_reviewed",
                             sources_reviewed=4+len(refs),research_notes=match,rejection_reasons=timing,
                             next_action=action,research_agent_version=P+"v1"))
        key=P+f"observation-{row}"
        affiliations.append(dict(key=key,person_id=pid,role_title=role,relationship_type="student" if student else "unknown",
                                 start_date=day,date_precision="Army-entry observation, not a job or enrollment start",
                                 pre_oss_temporal_basis="documented_prewar" if prior else "temporal_relation_uncertain",
                                 identity_confidence="high_confidence",claim_confidence=confidence,source_quality=A,
                                 publication_status=pub,research_notes=timing,**({} if student else {"occupation":role})))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,
                           claim_type="other_pre_oss_affiliation" if student else "occupation",
                           claim_text=f"The Army entry dated {day} records the civilian category: {role}.",
                           evidence_paraphrase="The Army civilian code is translated using the wartime manual; neither an employer nor a school is named.",
                           identity_match_assessment=match,temporal_assessment=timing,match_notes=match,
                           claim_confidence=confidence,source_quality=A,publication_status=pub,
                           sources=[ref("index",support_type="context_only",locator_override=f"Printed p. 235/{row}, Box 380"),
                                    ref("army",locator_override=f"Army entry dated {day}; protected field withheld"),
                                    ref("tech",support_type="context_only"),ref("codes",locator_override=f"Physical p. {page}, code {code}")]
                                   +[ref(tag,support_type="context_only") for tag in refs]))
        decisions.append((cid,match))
    return dict(bundle_version=P+"v1",reviewer=REV,sources=sources,person_updates=people,research_attempts=attempts,
                affiliations=affiliations,claims=claims),decisions


if __name__=="__main__":
    bundle,decisions=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        for cid,note in decisions:
            writer.writerow(("candidate_match",cid,"accepted",note,REV,P+"v1"))
