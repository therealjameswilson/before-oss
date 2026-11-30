"""Replay page 230 Army and Marine Corps documentary reviews."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import DATE, MATCH

P = "b1140-p230-review-"
OUTPUT = ROOT / "research/evidence-page230-review_batch-1140_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1140_page230_review.csv"
REVIEWER = "Before OSS page 230 identity and chronology reviewer"
ALBERT = "bce7f65a-8fcb-51b7-bab2-a3435dc256f2"

# Last integer is the count of separate protected fields for the exact Army name.
ROWS = (
    (2,371,"3b1cfa33-bed8-543f-872e-9811ade86e68","1e5a3e30-987b-5043-8cf7-6a0364b41d90","1943-03-15","123",171,"Messenger, errand worker, or office assistant",1,
     "The category does not identify his duties or employer."),
    (7,371,"e5843714-8b39-522c-a3b6-361e089875f0","0f75f17c-b8e6-5202-96b9-be825674d4ff","1942-01-23","999",None,None,24,
     "This occupational field does not furnish an interpretable civilian job. It is not evidence of unemployment."),
    (10,371,"6769bf14-d3c4-5f4b-b563-7c2fc0e25ee5","85ab5734-4b09-5c1b-9259-90f4b66e768e","1943-10-15","878",174,None,10,
     "An unskilled machine-shop category remains a lead; no independent posting or biographical identifier corroborated the match."),
    (15,371,"87208b05-2c9e-52af-a2ce-3d6e584a1a87","3588c2da-80b2-50ec-9e1f-ee480d45aef0","1942-06-22","072",171,None,9,
     "No independent link to a dated service or civilian document. The retail-manager code cannot identify a shop or confirm identity."),
    (18,372,"b3ab86cc-3055-5b66-a854-559a7dda3858","3888f9ff-c50d-5092-b1ce-92704af69a67","1942-07-08","002",170,None,3,
     "The actor category and period theatrical discoveries do not independently link the indexed W. A. Jenks to a named company or production."),
    (28,372,"0c71111e-ea4a-5b85-b3d3-938b5425eb77","39ddb300-f76d-54bb-b301-3e1592d4f978","1943-05-14","636",173,None,8,
     "The furniture-manufacturing code does not disambiguate the exact-name Army entries or identify a factory."),
    (31,372,"b3eede56-9b17-5f56-8ed6-3fddcffb1618","23fd7eea-6b70-506a-a155-e5a5ca19936c","1942-11-19","123",171,None,2,
     "No dated appointment or independently linked biographical identifier resolves the same-name Army rows; the category is withheld."),
    (37,372,"72c7ff48-9216-5ab8-a0a1-b6f42462b33b","2d376035-518f-52c2-8c9d-8766e63596fe","1943-05-13","525",174,None,2,
     "The field also occurs on the Howard E. Johnson row on printed p. 233/19. Both printed records are preserved. No role is transferred to either person."),
    (39,372,"facd4878-4399-5966-8e70-d9e103be61b4","b37f43e1-9dc7-55bc-9b1c-ac40c4a63eb2","1942-12-08","073",171,"Wholesale manager",1,
     "The category gives no named wholesaler, job duties or line of trade."),
    (41,373,"1a2af717-7180-54c8-b8c6-5a59142c5f3b","8b641104-2052-5445-9379-13f3f7bab29f","1942-12-10","583",175,None,2,
     "The broad mechanics-and-repair category does not provide an independent identity bridge or a workshop."),
    (46,373,"d4dc6a61-9f63-5026-99e2-d3eb2c5190fd","d0d164bb-689a-5cc2-bcb6-4d6f7fecda77","1942-11-23","056",171,"Photographer",1,
     "The Army category identifies neither a photography studio nor an employing organization."),
)


def ref(tag, **extra):
    return dict(source_key=P+tag, **extra)


def build():
    index, army, _, codes = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 371–373",
             locator="Printed p. 230; individual row and box in each case"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; exact-field and exact full-name checks"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical pp. 170–175, dated civilian occupational categories"),
        dict(source(P+"parks","https://www.nps.gov/articles/transforming-prince-william-forest-park-into-military-camps.htm",
                    "Transforming Prince William Forest Park into Military Camps","John Whiteclay Chambers II",
                    "U.S. National Park Service",None,"Area C section, Albert H. Jenkins and note 102; Marine recall and June 1942 OSS recruitment",A),access_date=DATE),
        dict(source(P+"nps-summary","https://www.nps.gov/articles/office-of-strategic-services.htm",
                    "Office of Strategic Services",None,"U.S. National Park Service",None,
                    "Area C paragraph repeats Major Albert H. Jenkins's full name and reserve Marine service",A),access_date=DATE),
    ]
    people, attempts, affiliations, claims, decisions = [], [], [], [], []
    for row,box,pid,cid,day,code,page,role,name_count,limit in ROWS:
        shared=row==37
        ident="conflicting" if shared else "probable" if name_count>1 else "high_confidence"
        if shared:
            identity=limit
        elif name_count>1:
            identity=(f"The printed and Army names agree on the protected field, but {name_count} distinct Army fields "
                      "carry the same exact name. No additional independent identifier was established.")
        else:
            identity=MATCH+" The exact full name occurs on only one protected field in the pinned Army file."
        status="conflicting_sources" if shared else "needs_identity_review" if name_count>1 else "occupation_only_found"
        action=(f"Review Box {box} and the page 233 counterpart's folder for original signatures and service fields."
                if shared else f"Review Box {box} for a signed identity corroborator and a dated civilian employer or intake record.")
        people.append(dict(person_id=pid,identity_status=ident,identity_evidence=identity,research_status=status,
                           next_action=action,manual_review_required=True,archival_review_priority="medium" if role else "high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
                             started_at=DATE+"T06:00:00-05:00",completed_at=DATE+"T06:05:00-05:00",
                             query_text=f"Printed p. 230/{row}, Box {box}; exact Army field, independent name-collision counts, earlier occupation.",
                             query_variant_type="protected_field_and_exact_name_collision_review",outcome="source_reviewed",
                             sources_reviewed=3 if page else 2,research_notes=f"The Army row is dated {day} and contains code {code}. {identity}",
                             rejection_reasons=limit,next_action=action,research_agent_version=P+"v1"))
        decisions.append((cid,"conflicting" if shared else "probable" if not role else "accepted",identity+" "+limit))
        if not role:
            continue
        key=P+f"coded-{row}"
        timing=f"The Army entry date records a civilian category, not a job start. The person's exact OSS entry date is unknown. {limit}"
        affiliations.append(dict(key=key,person_id=pid,role_title=role,occupation=role,relationship_type="unknown",
                                 start_date=day,date_precision="Army entry observation; not the role's start",
                                 pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence=ident,
                                 claim_confidence="medium",source_quality=A,publication_status="publish_qualified",research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_type="occupation",
                           claim_text=f"The Army entry dated {day} records the civilian category: {role}.",
                           evidence_paraphrase=f"The dated Army record supplies code {code}; the historical manual defines the occupational group.",
                           identity_match_assessment=identity,temporal_assessment=timing,match_notes=identity,
                           claim_confidence="medium",source_quality=A,publication_status="publish_qualified",
                           sources=[ref("index",support_type="context_only",locator_override=f"Printed p. 230/{row}, Box {box}"),
                                    ref("army",locator_override=f"Army entry dated {day}; protected field omitted"),
                                    ref("codes",locator_override=f"Physical p. {page}, civilian code {code}")]))
    identity=("The NPS history gives the full indexed name and Major grade, and distinguishes active Marine recall as a captain "
              "from his subsequent July 1942 OSS promotion. It traces the exact man through the June 1942 appointment and "
              "December 1942 Detachment C command, independently of this index.")
    timing=("The study places active Marine recall before June 1942 OSS recruitment. This is the best-documented predecessor, "
            "but the exact recall, last duty station and date or terms of transfer are unknown.")
    action="Review Box 371 and Marine Corps Reserve records for the recall order, last duty station, OSS appointment, and separate earlier civilian employer."
    people.append(dict(person_id=ALBERT,identity_status="high_confidence",identity_evidence=identity,
                       personnel_category="commissioned_marine_corps_officer",commissioned_officer=True,
                       research_status="needs_temporal_review",archival_review_priority="medium",
                       manual_review_required=True,next_action=action))
    attempts.append(dict(key=P+"albert-attempt",person_id=ALBERT,source_adapter="manual_primary_source_review",attempt_number=1,
                         started_at=DATE+"T06:00:00-05:00",completed_at=DATE+"T06:05:00-05:00",
                         query_text="Printed p. 230/6, Albert H. Jenkins; NPS training history, Marine reserve recall and wartime appointment; official and period prewar employment follow-up.",
                         query_variant_type="dated_marine_to_oss_chronology",outcome="source_reviewed",sources_reviewed=3,
                         research_notes="The NPS history dates recruitment and identifies the earlier branch and recalled grade.",
                         rejection_reasons="The branch is not a named civilian employer. No prior civilian work or exact pre-OSS posting was independently verified.",
                         next_action=action,research_agent_version=P+"v1"))
    org = P+"usmcr"
    organizations=[dict(key=org,organization_id="75b808e7-13cc-58f6-9671-0c937f729519",
                        canonical_name="United States Marine Corps Reserve",historical_name="United States Marine Corps Reserve",
                        organization_type="military reserve component",sector="military",country="United States",
                        aliases=["USMCR","Marine Corps Reserve"],
                        normalization_notes="Retained separately from civilian employment and from the regular Marine Corps.")]
    key=P+"albert-recall"
    affiliations.append(dict(key=key,person_id=ALBERT,organization_key=org,organization_name_as_found="reserve Marine captain",
                             role_title="Marine reserve captain recalled to active duty",relationship_type="military_assignment",
                             date_precision="Recall before June 1942 OSS recruitment; exact date not stated",
                             immediate_pre_oss=True,last_civilian_pre_service=False,pre_oss_temporal_basis="probable_immediate",
                             identity_confidence="high_confidence",claim_confidence="medium",source_quality=A,
                             publication_status="publish_qualified",research_notes=timing))
    claims.append(dict(key=key+"-claim",person_id=ALBERT,affiliation_key=key,claim_type="immediate_pre_oss_affiliation",
                       claim_text="Jenkins had been recalled to active duty as a Marine reserve captain by the time OSS recruited him in June 1942.",
                       evidence_paraphrase="The park history dates recruitment to June and distinguishes his prior recall from the later promotion and OSS command.",
                       identity_match_assessment=identity,temporal_assessment=timing,match_notes=identity,
                       claim_confidence="medium",source_quality=A,publication_status="publish_qualified",
                       sources=[ref("parks"),ref("nps-summary",support_type="context_only"),ref("index",support_type="context_only",locator_override="Printed p. 230/6, Box 371")]))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=sources,organizations=organizations,affiliations=affiliations,
                claims=claims,person_updates=people,research_attempts=attempts),decisions


if __name__ == "__main__":
    bundle,decisions=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,P+"v1") for cid,decision,note in decisions)
