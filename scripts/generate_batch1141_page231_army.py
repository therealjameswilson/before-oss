"""Replay Army and 99th Infantry Battalion reviews for printed page 231."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE, MATCH

P = "b1141-p231-army-"
OUTPUT = ROOT / "research/evidence-page231-army_batch-1141_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1141_page231_army.csv"
REVIEWER = "Before OSS page 231 Army and unit-roster reviewer"
JOA = "bc3c4747-fe52-5831-8d37-fa4d473c4b49"
KAI = "af14e6f2-69e1-56cc-970c-407725af44cd"
TORLEIF = "f3353c9f-607f-518f-931f-89326037d38d"
NORSO = {
    JOA: ("Knute Joa","Knut Joa","Nute Joa","D 99TH INF",344,
          "The Denver collection lists the exact distinctive Knute Joa name. The Norwegian Operational Group roster calls him Nute Joa, and the Vesterheim museum lists Knut Joa. Both use the same distinctive surname and compatible variant given name in the same OSS subunit. The exact Army field comparison returned no hit, so it was not used as corroboration."),
    KAI: ("Kai O. Johansen","Kai O.C. Johansen",None,"D 99TH INF",345,
          "The uniquely named Army entry has the same nonshared field and adds C. to Kai O. Johansen. The Denver roster and Norwegian Operational Group list both render Kai O. C. Johansen. The group roster and National Park Service account confirm the Corporal grade."),
    TORLEIF: ("Torleif B. Johansen","Torleif Johansen","Torleif B. Johanson","HQ 99TH INF",345,
              "The nonshared Army field matches Torleif Johansen and that full Army name occurs once. The Norwegian Operational Group identifies the same name, and Denver's 99th Infantry roster independently preserves the B. initial under the close spelling Torleif B. Johanson."),
}

# Role is None when the linked occupation is deliberately not promoted.
ROWS = (
    (5,373,"12e8bc7a-ede8-5c14-aee9-6986756e41a1","048b3815-0101-57fd-85fc-499f154a42e6","1943-07-12","992",304,"Student","accepted",
     "The exact nonshared field and full unique Army name agree. The student category supplies no school, field of study or employer."),
    (13,373,"0b10903c-68c9-5805-a3ff-8adee0b86507","45d1736c-2e61-5e3d-93b0-6e37235091d7","1944-05-19","482",174,"Foundry work, skilled category, not elsewhere classified","accepted",
     "The nonshared field links this numbered Gust Jevas entry. The separate unnumbered Gust Jevas entry is preserved and does not inherit this work category. No foundry name is stated."),
    (15,373,"4727a962-aba3-5b88-95fa-9fca748016c9","9dc04218-0d84-5bff-9d56-88d746fc2e9a","1942-12-04","736",174,None,"probable",
     "There are four independently numbered Army entries with this exact full name. The nonshared field agrees, but no other period identity corroborator was established. No driving role is assigned."),
    (21,373,"56749469-b1ff-58c9-8fd2-b53af48083bb","10e71546-7a2a-5fb1-9f5e-5ffc9c4c998f","1942-12-10","066",171,"Technician, except laboratory technician","accepted",
     "The exact nonshared field and unique full Army name agree. The civilian code does not assign a specialty or workplace, or date the Technical Sergeant rank."),
    (22,373,"dffd4a40-42df-514c-8631-3b02c929155c","6ae09733-6eea-549b-9546-f4bba3b325e4","1942-01-22","138",171,None,"probable",
     "The Army name appears in a malformed Jimenez-like form rather than the printed Jiminez. The same given name and protected field do not justify a spelling correction or an occupational match without the original document."),
    (26,373,"30f0c192-10e0-5f22-919e-5d6099437fcb",None,"1939-07-16","459",None,None,"probable",
     "A name-aligned Army entry occurs only after adding a leading zero to the printed short field. The Pampa Daily News names Starley Jinks in a 1975 Skelly Oil service-award article; that postwar notice does not prove the protected-field link or an oil-company job before OSS. No occupation has been assigned."),
    (29,374,"9dba95e9-613a-5f91-a8b6-a3a5ab537f22","d0a6f67f-8c7e-53bf-86d5-e2fd3bb2fb13","1945-02-15","068",None,None,"conflicting",
     "The protected field is shared by Sang P. Surh (printed p. 456/18), whose name the Army entry carries. No role or alias transfers to Charles M. Joe."),
    (32,374,"59f9900f-6b80-568b-af05-1a7eaa84c292","2d4b5776-035e-5ba2-ab3e-591b6ea719f0","1942-11-04","583",None,None,"conflicting",
     "The matching field belongs in the Army data to Elmer Morse, a different name. No corroborating record links the individuals."),
    (34,374,"00e82e12-1c42-51af-bd72-74d8e70fafc8","8717d40c-de32-5771-9401-646fef4fc361","1942-11-02","727",None,None,"conflicting",
     "The Army entry gives Rudolf Falch. The Denver roster instead lists Rudolf Johannesen in 99th Infantry Company D. The roster is a candidate, not proof of an alias or a dated transition, and the Army occupation remains withheld."),
    (40,374,KAI,"23983ed8-c90d-5136-a172-6d585f7f40cb","1942-11-10","948",174,"Sailor or deckhand, except U.S. Navy","accepted",
     "The civilian code names no ship, company, or port. It does not imply military naval service."),
    (41,374,TORLEIF,"34be97af-e7b1-5ec1-9f2c-be1748fb1306","1941-03-21","770",174,"Fireman, other than process fireman","accepted",
     "The historical code supplies its civilian category only. It gives no employer, engine, or city fire department."),
    (42,374,"16f66475-7933-573d-b9e1-6286ac883cbe","df568d91-b77a-5f96-9747-b410af09f4bb","1943-12-14","094",171,"Public official, not elsewhere classified","accepted",
     "The exact nonshared field and unique full Army name agree. The civilian group describes neither an agency, a grade, nor a precise office."),
    (44,374,"66ebb452-e638-5e66-84b4-99875b2e263f","4b4b521e-2ba5-5a75-8fe6-53f4bccf353c","1942-03-06","127",171,None,"probable",
     "The Army row says Erick O. Johanson rather than the printed Eric O. Johanson. No independent period identity confirms the spelling variant or postal occupation."),
    (45,374,"81a994fb-aef6-52e7-9e2f-0e531cd7f94e","4ca82cbc-b7d8-52df-bd42-4bfecb58b146","1943-02-10","138",171,"Stock clerk","accepted",
     "The unique exact Army name and nonshared field bridge this Fred J. Johanson only. The separate Fred J. Johansen entry has no field; neither its printed grade nor the group's roster is transferred."),
)


def ref(tag, **extra):
    return dict(source_key=P+tag, **extra)


def build():
    index, army, _, codes = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 373–374",
             locator="Printed p. 231; case row locator specified"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; exact and separately labeled padded comparisons"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical pp. 171, 174 and 304; Army civilian categories"),
    ]
    material = (
        ("denver","https://history.denverlibrary.org/sites/history/files/10th_mountain_index.pdf",
         "Members of the 10th Mountain Division","Denver Public Library, Western History Collection","Denver Public Library",None,
         "Alphabetical roster; physical pp. 344–345 include named members of the separate 99th Infantry Battalion",B),
        ("norso","https://ossog.info/norway/norso_01.html","Norwegian Operational Group personnel","Art Frizzell",
         "Office of Strategic Services Operational Groups archive",None,"Personnel roster; compiler identifies National Archives reports and firsthand contact",C),
        ("vester","https://vesterheim.org/norwegian-special-operations-group-percy-red/",
         "Norwegian Special Operations Group – Percy Red",None,"Vesterheim Norwegian-American Museum",None,
         "Named dedication roster; corroborates Knut Joa spelling",B),
        ("nps","https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm",
         "OSS in Action: The Mediterranean and European Theaters","John Whiteclay Chambers II","U.S. National Park Service",None,
         "Norway section and notes 285, 290; separate 99th Battalion and later OSS recruitment, named Kai Johansen",A),
        ("skelly","https://newspapers.swco.ttu.edu/server/api/core/bitstreams/69fefa6b-c07b-4284-b9ba-fe1a32a607b6/content",
         "Skelly Honors Employes",None,"Pampa Daily News via Southwest Collection, Texas Tech University","1975-09-19",
         "Printed p. 12; a postwar service-award notice, not evidence of a pre-OSS employer",C),
    )
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in material)
    people, attempts, affiliations, claims, decisions = [], [], [], [], []
    for row,box,pid,cid,day,code,page,role,decision,limit in ROWS:
        ident = {"accepted":"high_confidence","probable":"probable","conflicting":"conflicting"}[decision]
        status = "conflicting_sources" if decision=="conflicting" else "needs_identity_review" if not role else (
            "needs_temporal_review" if code=="992" else "requires_archival_review" if pid in NORSO else "occupation_only_found")
        match = NORSO[pid][-1] if pid in NORSO else (MATCH+" Full-name counts corroborate the match." if role else limit)
        action = (f"Review Box {box} for the dated 99th Infantry release, OSS transfer and named civilian employer."
                  if pid in NORSO else
                  f"Review Box {box} for the original identity field, signed name, exact intake dates and earlier workplace or school.")
        extra = (dict(name_variants=[n for n in NORSO[pid][1:3] if n],personnel_category="enlisted_army_personnel",
                      commissioned_officer=False) if pid in NORSO else {})
        people.append(dict(person_id=pid,identity_status=ident,identity_evidence=match,research_status=status,
                           manual_review_required=True,archival_review_priority="medium" if role else "high",next_action=action,**extra))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=2,
                             started_at=DATE+"T06:17:00-05:00",completed_at=DATE+"T06:22:00-05:00",
                             query_text=f"Printed p. 231/{row}, Box {box}; protected-field and full-name comparison; dated Army occupation and independent unit evidence where available.",
                             query_variant_type="army_name_and_archival_unit_review",outcome="source_reviewed",
                             sources_reviewed=6 if pid in NORSO else 3 if page or row in (26,34) else 2,
                             research_notes=f"Army observation date {day}, category {code}. {match}"+
                             (f" Consulted: {P}skelly." if row==26 else ""),
                             rejection_reasons=limit,next_action=action,research_agent_version=P+"v1"))
        if cid:
            decisions.append((cid,decision,match+" "+limit))
        if not role:
            continue
        key=P+f"occupation-{row}"
        student=code=="992"
        prior=day<"1942-06-13"
        confidence,pub=("high","published") if prior else ("medium","publish_qualified")
        timing=("The date is an Army entry observation, not a job start. "+
                ("The record predates the creation of OSS. " if prior else "The exact relationship to the person's OSS intake remains uncertain. ")+limit)
        affiliations.append(dict(key=key,person_id=pid,role_title=role,relationship_type="student" if student else "unknown",
                                 start_date=day,date_precision="Army entry observation; not job start",
                                 pre_oss_temporal_basis="documented_prewar" if prior else "temporal_relation_uncertain",
                                 identity_confidence=ident,claim_confidence=confidence,source_quality=A,publication_status=pub,
                                 research_notes=timing,**({} if student else {"occupation":role})))
        sources_for_claim=[ref("index",support_type="context_only",locator_override=f"Printed p. 231/{row}, Box {box}"),
                           ref("army",locator_override=f"Army entry dated {day}; protected field withheld"),
                           ref("codes",locator_override=f"Physical p. {page}, civilian code {code}")]
        if pid in NORSO:
            sources_for_claim.extend([ref("denver",support_type="context_only"),ref("norso",support_type="context_only")])
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,
                           claim_type="other_pre_oss_affiliation" if student else "occupation",
                           claim_text=f"The Army entry dated {day} records the civilian category: {role}.",
                           evidence_paraphrase=f"The Army entry's occupational code {code} is decoded using the period manual.",
                           identity_match_assessment=match,temporal_assessment=timing,match_notes=match,
                           claim_confidence=confidence,source_quality=A,publication_status=pub,sources=sources_for_claim))

    action="Review Box 374 and the 99th Infantry orders for the transfer dates and any named earlier civilian employer."
    people.append(dict(person_id=JOA,identity_status="high_confidence",identity_evidence=NORSO[JOA][-1],
                       name_variants=["Knut Joa","Nute Joa"],personnel_category="enlisted_army_personnel",commissioned_officer=False,
                       research_status="requires_archival_review",manual_review_required=True,
                       archival_review_priority="medium",next_action=action))
    attempts.append(dict(key=P+"attempt-27",person_id=JOA,source_adapter="manual_primary_source_review",attempt_number=2,
                         started_at=DATE+"T06:17:00-05:00",completed_at=DATE+"T06:22:00-05:00",
                         query_text="Knute Joa, Knut Joa, Nute Joa; exact Army field, wartime 99th Infantry and OSS rosters, earlier civilian employer.",
                         query_variant_type="pre_oss_battalion_crosswalk",outcome="source_reviewed",sources_reviewed=6,
                         research_notes="Archive and museum rosters identify Company D and later OSS under consistent given-name variants.",
                         rejection_reasons="No exact Army field hit and no independently corroborated civilian workplace. A similarly named business is not assigned.",
                         next_action=action,research_agent_version=P+"v1"))
    unit=P+"99inf"
    organizations=[dict(key=unit,organization_id="a520c0e7-81d8-5aea-90d7-ddb0b2ce5eff",
                        canonical_name="United States Army, 99th Infantry Battalion (Separate)",
                        historical_name="United States Army, 99th Infantry Battalion (Separate)",
                        aliases=["99th Infantry","Viking Battalion"],organization_type="U.S. Army infantry battalion",
                        sector="military",country="United States",active_dates="1942-1945",
                        normalization_notes="Existing canonical organization reused; the roster abbreviation HQ 99TH INF is preserved in evidence.")]
    for row,pid in ((27,JOA),(40,KAI),(41,TORLEIF)):
        full,_,_,unit_as_found,dpl_page,match=NORSO[pid]
        company="Headquarters Company" if unit_as_found.startswith("HQ") else "Company D"
        timing=("The archival roster documents this battalion service, and the NPS history dates the "
                "formation of the later OSS group and recruitment from the battalion. "
                "The individual's dated transfer order and immediate sequence of postings are not established.")
        key=P+f"99th-{row}"
        affiliations.append(dict(key=key,person_id=pid,organization_key=unit,organization_name_as_found=unit_as_found,
                                 role_title=company,relationship_type="military_assignment",
                                 date_precision="Battalion service before documented OSS group service; exact transfer date not stated",
                                 pre_oss_temporal_basis="documented_prewar",immediate_pre_oss=False,last_civilian_pre_service=False,
                                 identity_confidence="high_confidence",claim_confidence="high",source_quality=B,
                                 publication_status="published",research_notes=timing))
        refs=[ref("denver",locator_override=f"PDF physical p. {dpl_page}, {unit_as_found}"),
              ref("norso",locator_override="Norwegian Operational Group personnel roster"),
              ref("nps",support_type="context_only",locator_override="Norway section; group recruitment and chronology"),
              ref("index",support_type="context_only",locator_override=f"Printed p. 231/{row}, Box 374")]
        if pid==JOA:
            refs.append(ref("vester",support_type="context_only"))
        else:
            refs.append(ref("army",support_type="context_only",locator_override="Identity comparison; protected field withheld"))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_type="other_pre_oss_affiliation",
                           claim_text=f"{full} served in {company}, 99th Infantry Battalion (Separate), before his later service with the OSS Norwegian Operational Group.",
                           evidence_paraphrase="The archival roster identifies the company; the group roster and NPS history place the subsequent service and formation.",
                           identity_match_assessment=match,temporal_assessment=timing,match_notes=match,
                           claim_confidence="high",source_quality=B,publication_status="published",sources=refs))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=sources,organizations=organizations,
                affiliations=affiliations,claims=claims,person_updates=people,research_attempts=attempts),decisions


if __name__ == "__main__":
    bundle,decisions=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,P+"v1") for cid,decision,note in decisions)
