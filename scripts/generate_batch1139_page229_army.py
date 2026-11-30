"""Replay exact Army crosswalk reviews for printed page 229."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT
from scripts.generate_batch1138_page228_army import DATE, MATCH

P = "b1139-p229-army-"
OUTPUT = ROOT / "research/evidence-page229-army_batch-1139_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1139_page229_army.csv"
REVIEWER = "Before OSS page 229 Army comparison reviewer"

ROWS = (
    (3,370,"bd21510e-9913-5097-9887-e30258e93be6","9510e4e2-db05-5cb8-9ebc-932a1a75e455","1944-04-10","316",172,"General-farm hand",
     "The civilian category gives no farm or tenancy arrangement and does not imply ownership."),
    (4,370,"bee0b6cc-b14e-5133-9650-2f4af38209a9","30f38c71-f3d2-593b-aef2-e632a10e9a36","1942-07-30","803",173,"Beverage production (unskilled category)",
     "The category identifies no particular beverage, factory or employer."),
    (5,370,"56fd586c-2282-5c95-b9fe-4c83a72779b9","8c47892f-70c2-53c5-bedd-c5e2b85b6422","1942-11-17","101",None,None,
     "The Army row gives Andrew C. Janin, not Janik. The protected field and initials overlap, but no independent period evidence joins the two surnames. The occupation is withheld."),
    (7,370,"f5837a2f-9cce-52d8-af41-d927dce668be","d9d8a7c4-cb46-5a33-b928-160d79ae7a5b","1942-05-02","702",174,"Automobile manufacturing, semiskilled, not elsewhere classified",
     "The civilian group does not distinguish an assembly job, plant or employer."),
    (20,370,"f1f28001-c9d8-5ec3-9bad-30696226383d","8d66e127-0b2f-5a79-9089-5807661f0e3b","1943-06-17","149",171,"Clerk or related occupation, not elsewhere classified",
     "The code gives no named office, employer or duties."),
    (23,370,"b9bc9c1e-48aa-56ce-8d38-88f5d06af83e","9cabb740-1ea7-5f2f-b3bc-b8edabb024d1","1945-12-03","992",None,None,
     "The Army observation follows the end of OSS. Its student category is not used to infer earlier schooling."),
    (24,370,"59ff4b04-80b7-5936-9f2b-c6f5902688e3","61209b72-a3b8-55a0-a136-1fd4b63abcfb","1942-07-08","137",171,"Stenographer or typist",
     "The category identifies neither a particular title nor an employer."),
    (26,370,"199b7602-306a-582e-a96b-bfae6b424e8f","41885a64-f073-5ca8-b9e4-7a3131f153e6","1941-07-20","736",174,"Chauffeur or bus, taxi, truck, or tractor driver",
     "The civilian category does not distinguish the kind of vehicle or name an employer."),
    (30,371,"ea11a898-9335-5797-9d42-815822ce6894","abb345a1-c399-5f59-ad9e-d8134c5b128e","1941-09-26","781",175,"Motor-vehicle mechanic or repairer",
     "The code names no garage or military assignment."),
    (31,371,"449747b7-b1c2-5bac-980e-9bd1bf6d17cb","9c1529fa-8596-5c7e-b13c-fcbc46c113ea","1946-06-07","480",None,None,
     "The Army retains K. but not the second H. initial. Its June 1946 observation is after OSS closed; the technical occupation cannot be backdated."),
    (36,371,"de28a720-7718-582a-bea1-eea25ebb4ada","e4da17ce-6f2d-524c-ab8d-6917852487af","1944-05-27","118",171,"General industry clerk",
     "The code gives no employer or particular industry."),
    (45,371,"2bbbb25c-3c10-534e-aea0-e303ca314216","1f0515da-10ea-53c2-b91e-9a95902ed2b4","1943-07-13","126",171,"Paymaster, payroll clerk, or timekeeper",
     "The Army also records the Junior suffix. It does not identify who employed him or which duties in the group he performed."),
)


def ref(tag, **extra):
    return dict(source_key=P+tag, **extra)


def build():
    index, army, _, codes = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 370–371",
             locator="Printed p. 229; individual row and box specified per finding"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; exact protected-field comparison"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical pp. 171–175; civilian categories"),
    ]
    people, attempts, affiliations, claims, decisions = [], [], [], [], []
    for row, box, pid, cid, day, code, page, role, limit in ROWS:
        conflict = row==5
        ident = "probable" if conflict else "high_confidence"
        identity = limit if conflict else MATCH
        status = "needs_identity_review" if conflict else "occupation_only_found" if role else "requires_archival_review"
        action = (f"Inspect Box {box} for an original signature and an independent Janik/Janin bridge."
                  if conflict else
                  f"Review Box {box} for the exact OSS intake and a dated named workplace or earlier civilian-history form.")
        people.append(dict(person_id=pid,identity_status=ident,identity_evidence=identity,research_status=status,
                           next_action=action,manual_review_required=True,archival_review_priority="high" if conflict else "medium"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
                             started_at=DATE+"T05:42:00-05:00",completed_at=DATE+"T05:45:00-05:00",
                             query_text=f"Printed p. 229/{row}, Box {box}; exact protected field, Army name and dated civilian observation.",
                             query_variant_type="exact_field_and_codebook_comparison",outcome="source_reviewed",
                             sources_reviewed=3 if role else 2,research_notes=f"The Army row bears date {day} and civilian code {code}.",
                             rejection_reasons=limit,next_action=action,research_agent_version=P+"v1"))
        decisions.append((cid,"probable" if conflict else "accepted",limit if conflict else identity+" "+limit))
        if not role:
            continue
        key=P+f"coded-{row}"
        prior = day < "1942-06-13"
        timing = ("The date is when the Army recorded the civilian category, not when the job began. "
                  + ("The observation precedes the creation of OSS; his exact intake and immediate predecessor are not known. "
                     if prior else "The observation cannot be dated relative to this person's exact OSS intake. ")+limit)
        confidence, status = ("high","published") if prior else ("medium","publish_qualified")
        affiliations.append(dict(key=key,person_id=pid,role_title=role,occupation=role,relationship_type="unknown",
                                 start_date=day,date_precision="Army entry observation; not the role's start",
                                 pre_oss_temporal_basis="documented_prewar" if prior else "temporal_relation_uncertain",
                                 identity_confidence=ident,claim_confidence=confidence,source_quality=A,
                                 publication_status=status,research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_type="occupation",
                           claim_text=f"The Army entry dated {day} records the civilian category: {role}.",
                           evidence_paraphrase=f"The dated Army record supplies code {code}; the official codebook defines this civilian category.",
                           identity_match_assessment=identity,match_notes=identity,temporal_assessment=timing,
                           claim_confidence=confidence,source_quality=A,publication_status=status,
                           sources=[ref("index",support_type="context_only",locator_override=f"Printed p. 229/{row}, Box {box}"),
                                    ref("army",locator_override=f"Army entry dated {day}; protected field omitted"),
                                    ref("codes",locator_override=f"Physical p. {page}, civilian category {code}")]))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=sources,affiliations=affiliations,
                claims=claims,person_updates=people,research_attempts=attempts), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,P+"v1") for cid,decision,note in decisions)
