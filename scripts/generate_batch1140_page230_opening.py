"""Record two exact Army observations and a held Danish identity lead."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import DATE, MATCH

P = "b1140-p230-opening-"
OUTPUT = ROOT / "research/evidence-page230-opening_batch-1140_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1140_page230_opening.csv"
REVIEWER = "Before OSS page 230 opening reviewer"
STIG = "4d008854-39f0-590b-9aee-f803b8289395"
CASES = (
    (16,371,"fd19c53b-fe6f-576f-9885-17a482c9377c","7063492d-19e1-55be-aa81-8eff4559c2fc","1940-09-16","309",172,
     "Truck farmer","unknown","high","occupation_only_found","The code lists truck farming, a historical market-gardening category, not truck driving. It does not identify a farm, employer, or ownership.",
     "Review Box 371 for a named farm or employer and an exact date for any transition from farming to wartime service."),
    (35,372,"c664d82b-0efc-5558-848b-b3caeddae726","0ba29370-6957-5700-8286-6c70f6639b15","1942-09-03","992",304,
     "Student","student","medium","needs_temporal_review","The amended code supplies no named school, dates of study, or employer. Later publications by Peter S. Jennison are not used to backdate an occupation.",
     "Review Box 372 for the school, dates of study and exact OSS intake; do not treat later publishing as pre-OSS."),
)


def ref(tag, **extra):
    return dict(source_key=P+tag, **extra)


def build():
    index, army, _, codes = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 371–373",
             locator="Printed p. 230; names and ranks visually checked; row and box given per finding"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; exact protected-field comparison"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical pp. 172 and 304; civilian categories 3-09 and 9-92"),
        dict(source(P+"lex","https://biografiskleksikon.lex.dk/Stig_Jensen","Stig Jensen","Jørgen Hæstrup",
                    "Dansk Biografisk Leksikon / Lex",None,"Early career and wartime resistance sections; candidate only",B),access_date=DATE),
        dict(source(P+"museum","https://samlinger.natmus.dk/fhm/asset/241000",
                    "Frihedsmuseets fotoarkiv: Stig Jensen with Danish Section SOE personnel",None,
                    "National Museum of Denmark","1945-05","Item caption, liberation parade in Næstved; candidate only",B),access_date=DATE),
    ]
    people, attempts, affiliations, claims, decisions = [], [], [], [], []
    for row,box,pid,cid,day,code,page,role,relation,confidence,status,limit,action in CASES:
        people.append(dict(person_id=pid,identity_status="high_confidence",identity_evidence=MATCH,
                           research_status=status,next_action=action,manual_review_required=True,archival_review_priority="medium"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
                             started_at=DATE+"T05:52:00-05:00",completed_at=DATE+"T05:56:00-05:00",
                             query_text=f"Printed p. 230/{row}; name, exact protected field, Army civilian code and date, prior affiliation search.",
                             query_variant_type="case_level_army_entry_observation",outcome="source_reviewed",
                             sources_reviewed=3,research_notes=f"The Army entry of {day} records code {code}.",
                             rejection_reasons=limit,next_action=action,research_agent_version=P+"v1"))
        decisions.append((cid,MATCH+" "+limit))
        student=relation=="student"
        pub="publish_qualified" if student else "published"
        timing=("The date records the civilian category at Army entry, not the start of a role. "
                + ("The particular OSS intake date is not established. " if student else "The observation precedes the creation of OSS. ")+limit)
        key=P+f"coded-{row}"
        affiliations.append(dict(key=key,person_id=pid,relationship_type=relation,role_title=role,
                                 start_date=day,date_precision="Army entry observation; not the role's start",
                                 pre_oss_temporal_basis="temporal_relation_uncertain" if student else "documented_prewar",
                                 identity_confidence="high_confidence",claim_confidence=confidence,source_quality=A,
                                 publication_status=pub,research_notes=timing,**({} if student else {"occupation":role})))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,
                           claim_type="other_pre_oss_affiliation" if student else "occupation",
                           claim_text=f"The Army entry dated {day} records the civilian category: {role}.",
                           evidence_paraphrase=f"The Army date and civilian code {code} are decoded using the government's contemporary manual.",
                           identity_match_assessment=MATCH,match_notes=MATCH,temporal_assessment=timing,
                           claim_confidence=confidence,source_quality=A,publication_status=pub,
                           sources=[ref("index",support_type="context_only",locator_override=f"Printed p. 230/{row}, Box {box}"),
                                    ref("army",locator_override=f"Army entry dated {day}; protected field omitted"),
                                    ref("codes",locator_override=f"Physical p. {page}, civilian code {code}")]))
    note = ("The Danish national biography documents Stig Erik Jensen's prewar newspaper work and wartime resistance. "
            "The national museum identifies Stig Jensen with Danish-section SOE personnel in May 1945. "
            "Neither verifies an OSS affiliation or identifies this unnumbered Box 373 filing.")
    action = ("Review Box 373 for the signed full name, country, dates and agency linkage before assigning any Danish newspaper, "
              "military, or resistance role to this entry.")
    people.append(dict(person_id=STIG,identity_status="probable",identity_evidence=note,research_status="needs_identity_review",
                       next_action=action,manual_review_required=True,archival_review_priority="high"))
    attempts.append(dict(key=P+"attempt-45",person_id=STIG,source_adapter="manual_primary_source_review",attempt_number=1,
                         started_at=DATE+"T05:52:00-05:00",completed_at=DATE+"T05:56:00-05:00",
                         query_text="Printed p. 230/45; Stig Jensen and Stig Erik Jensen; Danish biography, national museum photograph, OSS and SOE named-source checks.",
                         query_variant_type="alias_and_parallel_allied_service",outcome="source_reviewed",sources_reviewed=3,
                         research_notes=note,rejection_reasons="The wartime and prewar roles are withheld pending a direct corroborator to distinguish the indexed person.",
                         next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=sources,person_updates=people,
                affiliations=affiliations,claims=claims,research_attempts=attempts),decisions


if __name__ == "__main__":
    bundle,decisions=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,"accepted",note,REVIEWER,P+"v1") for cid,note in decisions)
