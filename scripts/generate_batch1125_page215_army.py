"""Save reviewed Army comparisons on printed page 215."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT
from scripts.generate_batch1115_page205_army import EXACT, OBSERVATION

DATE = "2026-11-30"
P = "b1125-p215-army-"
VERSION = P + "v1"
REVIEWER = "Before OSS page 215 Army comparison reviewer"
OUTPUT = ROOT / "research/evidence-page215-army_batch-1125_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1125_page215_army.csv"
ROWS = """4|346|e436be10-efee-5909-84ef-4de5db08b528|Robert E. Hood|7755e26d-5e6b-5992-8443-75727e8d5c9f|1943-04-16|736|174|Semiskilled chauffeur or driver (bus, taxi, truck, or tractor)
9|346|7ac030f1-7568-5d54-beb4-38d95d9d15c1|John L. Hook|6e9b1e63-8f30-5cdc-be8f-58e4043b25db|1943-02-15|726|174|Semiskilled cement or concrete finisher
10|346|0198fcb1-8aac-54ef-84f9-ee267bdac33e|Lafe H. Hook|7d10c988-f972-5796-a270-2dfc7b952300|1942-05-01|736|174|Semiskilled chauffeur or driver (bus, taxi, truck, or tractor)
16|346|fce9ac3c-b248-5471-9ac4-fb96ff1343b7|Carl V. Hooper|d27824fc-2dee-555e-b49b-beed8be7c79c|1945-02-09|649|173|Semiskilled printing or publishing work, not elsewhere classified
20|346|6437d3e6-cb28-5aa6-b198-8723cc6adfc4|William G. Hooper|12516814-5b06-5107-9bda-0eabf24240b0|1942-10-22|032|171|Teacher or instructor, not elsewhere classified
21|346|3458c766-2fe7-56be-b959-0cf648dd556f|Gordon W. Hoopman|41fb746a-a8fc-50d5-802b-7a0729913967|1943-12-01|992||Student (institution not named)
28|347|f50c22cb-aa26-5d4b-8bbd-d255fa05f64a|John E. Hoover|73f65d67-3d73-5a69-a482-34dc429b4ac4|1942-10-21|688||
39|347|ed5fcd41-093e-5835-83a1-c9f2d7248c07|George C. Hopkins|2a609919-76ff-5dc8-9828-4a844f810eb5|1941-12-31|819||
43|347|9cb7abb8-28f0-5f83-84be-33fca8ed8828|Jay M. Hopper|3f897e6b-c197-5118-9df6-6851f5945ff7|1944-01-20|072|171|Retail manager"""

HOLDS = {
    28: ("The matching protected value is recorded under a completely different surname and given name in the Army file. "
         "No military role, civilian category, or famous namesake is assigned to this John E. Hoover filing."),
    39: ("The protected Army comparator has a different given and family name from George C. Hopkins. "
         "No linkage or occupation can be accepted without a signed record or additional independent identification."),
}
STUDENT = ("The Army entry postdates the May 1943 instruction defining student code 992. "
           "This is one category observation, not an identified school, attendance span, or immediate predecessor.")


def build():
    sources = [dict(s,key=P+k,access_date=DATE) for s,k in zip(official(),("index","army","tech","codes"),strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 346–347",
                      locator="Printed p. 215; protected values omitted")
    sources[1]["locator"] = "ASNEF.FIN.DAT, page 215 protected comparisons"
    sources[3]["locator"] = "Physical pp. 171, 173–174; civilian categories and skill key"
    people, attempts, affiliations, claims, decisions = [], [], [], [], []

    def ref(key, locator, supports=False):
        return dict(source_key=P+key,locator_override=locator,support_type="supports" if supports else "context_only")

    for raw in ROWS.splitlines():
        row,box,pid,name,candidate,day,code,page,role = raw.split("|")
        row = int(row)
        hold = row in HOLDS
        student = row == 21
        identity = "conflicting" if hold else "high_confidence"
        identity_note = HOLDS[row] if hold else EXACT
        timing = STUDENT if student else OBSERVATION
        note = identity_note if hold else timing
        step = ("Confirm the original name and protected field independently; do not transfer the comparator's data." if hold else
                "Confirm the earliest OSS appointment and establish the earlier employer or institution with independent evidence.")
        action = f"Review Box {box}. {step}"
        status = "needs_identity_review" if hold else "needs_temporal_review" if student else "occupation_only_found"
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=identity_note,research_status=status,
                           manual_review_required=True,next_action=action,archival_review_priority="high" if hold else "medium"))
        refs = [ref("index",f"Printed p. 215/{row}, Box {box}"),ref("army",f"Entry dated {day}; protected value omitted",not hold)]
        if student:
            refs.append(ref("tech","Physical p. 65, TM 12-305 §11(b)(3), code 992",True))
        if page:
            refs.append(ref("codes",f"Physical p. {page}; code {code}; skill key pp. 170 and 173",True))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 215/{row}: "{name}"; protected Army comparison and dated category interpretation.',
                             query_variant_type="page215_protected_comparison",attempt_number=1,
                             started_at=DATE+"T00:53:53-05:00",completed_at=DATE+"T00:56:00-05:00",
                             outcome="source_reviewed",sources_reviewed=len(refs),research_notes=note,
                             next_action=action,research_agent_version=VERSION))
        decisions.append((candidate,"conflicting" if hold else "accepted",note))
        if hold:
            continue
        key=P+f"affiliation-{row}"
        affiliations.append(dict(key=key,person_id=pid,relationship_type="student" if student else "unknown",
                                 role_title=role,occupation=None if student else role,start_date=day,end_date=day,
                                 date_precision="One dated Army-entry observation only",
                                 pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence=identity,
                                 publication_status="publish_qualified",claim_confidence="high",source_quality=A,
                                 research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,
                           claim_type="other_pre_oss_affiliation" if student else "occupation",
                           claim_text=f"The Army entry dated {day} records the civilian category: {role}.",
                           evidence_paraphrase=timing,identity_match_assessment=identity_note,temporal_assessment=timing,
                           publication_status="publish_qualified",claim_confidence="high",source_quality=A,
                           match_notes=identity_note,sources=refs))
    return dict(bundle_version=VERSION,reviewer=REVIEWER,sources=sources,person_updates=people,
                research_attempts=attempts,affiliations=affiliations,claims=claims),decisions


if __name__=="__main__":
    bundle,decisions=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,status,note,REVIEWER,VERSION) for key,status,note in decisions)
