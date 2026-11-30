"""Save the individually reviewed protected comparisons for page 213."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT
from scripts.generate_batch1115_page205_army import EXACT, OBSERVATION

DATE = "2026-11-30"
P = "b1123-p213-army-"
VERSION = P + "v1"
REVIEWER = "Before OSS page 213 Army crosswalk reviewer"
OUTPUT = ROOT / "research/evidence-page213-army_batch-1123_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1123_page213.csv"

# Row and box, durable profile and candidate keys, day of Army entry,
# civilian code, physical codebook page, and carefully bounded role.
ROWS = """1|342|58675ae7-45e4-553f-9dd0-c85533e4995f|Curtis Hollifield|ed0e1720-7fbc-512c-a40e-a72ffb03a6e8|1942-04-16|732|174|Semiskilled construction occupation, not elsewhere classified
8|343|b346e263-430e-5926-a579-f561589c3b70|Julian S. Hollis|fe42ad3d-6ebf-506d-9a04-cae83c4c3ad3|1943-06-16|072|171|Retail manager
16|343|ad54f3f4-1f70-586f-84d8-4da2d083d3d2|Norbert A. Holloran|988d1cb2-b096-55a6-884a-b83b4d7e0290|1942-11-19|992||
17|343|9dc20dfa-389e-583d-8669-fb8459621ff0|Arthur B. Holloway|dcb45912-3620-5aa2-b5d3-4146d13936af|1943-07-20|316||
18|343|a664fca6-d644-5890-ac3e-1c5ab9b1e308|Charley W. Holloway|2fc6a157-d6f4-5112-8f35-5dbdaa77a394|1941-02-07|999||
19|343|fecf582a-f123-5430-a469-b48c63dc55b7|Frederick E. Hollowell|56346b06-4daf-5c15-b489-b03e374d7625|1943-09-20|017|170|Electrical engineer
20|343|8c7c3eb2-5ce0-5166-80ac-7048616e1961|Hans A. Hollstein|1c0efd70-c2cc-54a8-8e0c-25c2512bf490|1944-06-30|031|171|Secondary-school teacher or principal
32|343|29cf49a9-f954-589c-947b-f9f858d60ee7|Richard F. Holmes|82617e33-ee1a-5ead-82e5-256f3c059b0b|1942-02-05|149|171|Clerical or related occupation, not elsewhere classified
41|344|d30340e3-a7e6-5b7a-85d7-fee6f3b7e76c|Walford W. Holmstrom|2931fa3d-567e-5320-aace-63c72a39183a|1943-07-02|031||
42|344|eec2774c-0ea9-5967-ba32-c6d04a061bc5|Christian P. Holmstrup|52e96bbc-1a66-5b66-92e1-c34177ece46c|1942-10-28|475||
43|344|57b8e256-adad-5f6b-b29a-d265714cf5d6|William Holofchak|6fb00f54-3c16-5e40-a8de-23bf880c7924|1943-11-19|072|171|Retail manager"""

HOLDS = {
    16: ("The Army name agrees with Holloran, but the protected field also occurs on the distinct Halloran filing, "
         "printed p. 189/39, Box 307. The similar names and exact protected comparison warrant a candidate, not a merge. "
         "The November 1942 entry also predates the verified May 1943 instruction for code 992."),
    17: ("The indexed first name is Arthur; the private Army comparison reads Author. "
         "An exact match on the protected field does not establish a spelling correction or permit transfer of the civilian code."),
    18: ("The Army name and nonshared protected field agree. Code 999 is not interpretable as an occupation, "
         "student status, unemployment or a specific employer."),
    41: ("The original index spells the first name Walford, and the protected Army comparator reads Walfrid. "
         "Neither independent wartime evidence nor an attested variant connects the different first name. "
         "The Army civilian code is withheld."),
    42: ("The protected Army lookup returns Alfred Picone, a different name and enlisted grade. "
         "Nothing independently identifies the Army record as this captain. The comparison is rejected; "
         "the protected index field and printed rank are not silently changed."),
}
NEXT = {
    16: "Compare Box 307 and Box 343 and a dated original assignment. Do not attach either spelling or student status solely from the Army result.",
    17: "Find an independent dated signature, assignment or draft record linking Author and Arthur before assigning a civilian role.",
    18: "Seek an original assignment or earlier civilian record; do not infer a job from undefined code 999.",
    20: "Find the school or education authority and establish the original first OSS appointment.",
    41: "Locate an original signature or dated service document with an attested first-name spelling.",
    42: "Review the original captain's commission and protected field; rule out misfiling or misreading before identifying military or civilian work.",
}


def build():
    sources = [dict(s,key=P+k,access_date=DATE) for s,k in
               zip(official(), ("index","army","tech","codes"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 342–344",
                      locator="Printed p. 213; compare p. 189/39 for the shared-field case",
                      rights_notes="Original names retained; protected fields withheld.")
    sources[1]["locator"] = "ASNEF.FIN.DAT; reviewed page 213 comparisons"
    sources[3]["locator"] = "Physical pp. 170–174; civilian categories and occupational skill-level legend"
    people, attempts, affiliations, claims, decisions = [], [], [], [], []

    def ref(key, locator=None, supports=False):
        return dict(source_key=P+key, locator_override=locator,
                    support_type="supports" if supports else "context_only")

    for line in ROWS.splitlines():
        row, box, pid, name, candidate, day, code, page, role = line.split("|")
        row = int(row)
        unresolved = row in (16,17,41,42)
        identity = "probable" if unresolved and row != 42 else "ambiguous" if unresolved else "high_confidence"
        record = HOLDS.get(row,OBSERVATION)
        action = f"Review Box {box}. " + NEXT.get(
            row, "Find the named employer, employment dates and first OSS appointment independently of the coded entry.")
        status = ("needs_identity_review" if unresolved else "occupation_only_found" if role
                  else "requires_archival_review")
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=record if unresolved else EXACT,
                           research_status=status,manual_review_required=True,
                           archival_review_priority="high" if not role else "medium",next_action=action))
        refs = [ref("index", f"Printed p. 213/{row}, Box {box}"),
                ref("army", f"Entry dated {day}; protected values omitted", not unresolved),ref("tech")]
        if page:
            refs.append(ref("codes",f"Physical p. {page}, code {code}; p. 173 skill key where applicable",True))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=(f'Printed p. 213/{row}: "{name}"; Army comparison and civilian coding; '
                                         'exact name, variant or dated civilian discovery as applicable.'),
                             query_variant_type="page213_protected_comparison_and_coded_role",attempt_number=1,
                             started_at=DATE+"T00:14:12-05:00",completed_at=DATE+"T00:17:10-05:00",
                             outcome="source_reviewed",sources_reviewed=len(refs),
                             candidate_sources_rejected=int(row==42),rejection_reasons=record if row==42 else None,
                             research_notes=record,next_action=action,research_agent_version=VERSION))
        decision = ("rejected" if row==42 else "conflicting" if row in (17,41)
                    else "probable" if row==16 else "accepted")
        decisions.append((candidate,decision,record))
        if not role:
            continue
        key=P+f"affiliation-{row}"
        affiliations.append(dict(key=key,person_id=pid,relationship_type="unknown",role_title=role,
                                 occupation=role,start_date=day,end_date=day,
                                 date_precision="One dated Army-entry observation only",
                                 pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence=identity,
                                 publication_status="publish_qualified",claim_confidence="high",source_quality=A,
                                 research_notes=record))
        claims.append(dict(key=key+"-claim",affiliation_key=key,person_id=pid,claim_type="occupation",
                           claim_text=f"The Army entry dated {day} records the civilian category: {role}.",
                           evidence_paraphrase=record,identity_match_assessment=EXACT,temporal_assessment=OBSERVATION,
                           publication_status="publish_qualified",claim_confidence="high",source_quality=A,
                           match_notes=EXACT,sources=refs))
    return dict(bundle_version=VERSION,reviewer=REVIEWER,sources=sources,person_updates=people,
                research_attempts=attempts,affiliations=affiliations,claims=claims),decisions


if __name__=="__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,outcome,reason,REVIEWER,VERSION) for key,outcome,reason in decisions)
