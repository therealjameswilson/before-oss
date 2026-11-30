"""Save the first page 237 case outcomes without merging the Jozsa filings."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1147-p237-opening-"
REV = "Before OSS page 237 opening reviewer"
OUT = ROOT / "research/evidence-page237-opening_batch-1147_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1147_page237_opening.csv"

ROWS = (
    (42,"8fb24f56-2930-5ab5-9488-93df505bab12","819c3acd-bfe8-5dc2-8cbe-053ea10ebb1b",
     "Michael Jozsa, Technical Sergeant M. Jozsa and Mike Jozsa as a candidate only; Army field, earlier occupation and OSS roster",
     "Exact nonshared protected field and the distinctive Michael Jozsa name agree. The OSS historical roster separately names Technical Sergeant M. Jozsa, consistent with this printed grade. The adjacent Mike Jozsa filing gives a different field and is not merged. The Army code concerns civilian structural or ornamental metal work, not his military duties.",
     "Read the named metal-work employer and original OSS orders. Check the separate Mike filing only after verifying both original field labels.",
     "1941-03-05","8-84",174,"Structural or ornamental metal work",("roster",)),
    (43,"142ea202-d95d-58b0-ad56-90ee60c1c1c4",None,
     "Mike Jozsa and Michael Jozsa; separate protected fields, Army comparison and Technical Sergeant M. Jozsa roster lead",
     "The optional seven-digit zero-padded check has no hit. Mike and the adjacent Michael have different printed fields, and only Michael's row prints Technical Sergeant. The initialed OSS roster matches that grade, which does not resolve this other record. No grade, metal-work category, or duplicate merger is assigned.",
     "Compare the original active or cross-reference field and signed name with the adjacent file. Require an independent identity bridge before importing any details.",
     None,None,None,None,("roster",)),
    (44,"073bfbf7-f74e-5579-a40a-e454309c8724","6a1f29dc-e986-560f-baf0-bebc132d67ca",
     "Albert E Judd Jr and Albert Judd Jr; original suffix placement, exact Army field, architecture and period institutional discovery",
     "The index prints Albert, Jr. with middle initial E. The dated Army record agrees on the exact nonshared field, distinctive given name with last name, E. and Junior suffix. Code 0-03 is the civilian architect category. Searches for other Albert Judd names did not independently link an architecture office to this file.",
     "Read the original appointment or work declaration and independently verify the architecture firm, if named. Do not assign the career of an Albert Judd with a different middle initial.",
     "1941-01-27","0-03",170,"Architect",()),
)


def ref(tag, **options):
    return dict(source_key=P+tag, **options)


def build():
    index,army,tech,codes=official()
    evidence = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Box 385",
             locator="Printed p. 237, rows 42–44; distinct source rows, original rank and suffix placement"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; exact and separate comparison-only padded fields"),
        dict(tech,key=P+"tech",access_date=DATE,locator="Physical pp. 44–46; entry date, name and civilian occupational field"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical pp. 170 and 174; civilian categories 0-03 and 8-84"),
        dict(source(P+"roster","https://ossog.info/personnel.html","Office of Strategic Services Operational Groups: personnel roster",
                    None,"Office of Strategic Services Operational Groups historical site",None,
                    "Yugoslavian section, Technical Sergeant M. Jozsa; used only as context for identity and recorded rank",C),access_date=DATE),
    ]
    people, attempts, decisions, affiliations, claims = [], [], [], [], []
    for row,pid,cid,query,note,action,date,code,code_page,role,refs in ROWS:
        action=f"Review Box 385. {action}"
        people.append(dict(person_id=pid,identity_status="high_confidence" if role else "ambiguous",identity_evidence=note,
                           research_status="occupation_only_found" if role else "needs_identity_review",next_action=action,
                           archival_review_priority="medium" if role else "high",manual_review_required=True))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T08:35:00-05:00",completed_at=DATE+"T08:44:00-05:00",
                             query_text=f"Printed p. 237/{row}, Box 385: {query}.",query_variant_type="individual_army_and_identity_review",
                             outcome="source_reviewed",sources_reviewed=(4 if role else 2)+len(refs),research_notes=note,
                             rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
        if not role:
            continue
        decisions.append((cid,note))
        key=P+f"occupation-{row}"
        timing=("This dated Army observation predates the existence of OSS. The civilian category establishes neither the name of "
                "an employer nor employment dates, the final civilian employer, or an immediate OSS predecessor.")
        sentence=f"The Army entry dated {date} records this civilian category: {role}."
        affiliations.append(dict(key=key,person_id=pid,occupation=role,role_title=role,relationship_type="unknown",
                                 start_date=date,date_precision="Army-entry observation, not a job start",
                                 pre_oss_temporal_basis="documented_prewar",identity_confidence="high_confidence",claim_confidence="high",
                                 source_quality=A,publication_status="published",research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_type="occupation",claim_text=sentence,
                           evidence_paraphrase=sentence,identity_match_assessment=note,temporal_assessment=timing,match_notes=note,
                           claim_confidence="high",source_quality=A,publication_status="published",
                           sources=[ref("index",support_type="context_only",locator_override=f"Printed p. 237/{row}, Box 385"),
                                    ref("army",locator_override=f"Army entry dated {date}; protected field omitted"),
                                    ref("tech",support_type="context_only"),ref("codes",locator_override=f"Physical p. {code_page}; code {code}"),
                                    *[ref(tag,support_type="context_only") for tag in refs]]))
    return dict(bundle_version=P+"v1",reviewer=REV,sources=evidence,person_updates=people,research_attempts=attempts,
                affiliations=affiliations,claims=claims),decisions


if __name__ == "__main__":
    bundle,decisions=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        for candidate,note in decisions:
            writer.writerow(("candidate_match",candidate,"accepted",note,REV,P+"v1"))
