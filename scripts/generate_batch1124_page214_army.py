"""Review page 214 Army comparators without conflating codes with jobs."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT
from scripts.generate_batch1115_page205_army import EXACT, OBSERVATION

DATE = "2026-11-30"
P = "b1124-p214-army-"
VERSION = P+"v1"
REVIEWER = "Before OSS page 214 Army comparison reviewer"
OUTPUT = ROOT/"research/evidence-page214-army_batch-1124_2026-11-30.json"
DECISIONS = ROOT/"research/army_review_decisions_2026-11-30_batch1124_page214_army.csv"

# Printed row, box, person, indexed name, candidate, date, civilian
# category, physical codebook page, and bounded historical label.
ROWS = """1|344|788559bc-e774-5557-b49e-32bca492a671|William Holstein|9a990d2e-5848-55e1-ad88-0e3df775c8d1|1943-05-15|789||
2|344|82eb0eae-75bd-588a-ae98-1a1b7119658a|Swatzs J. Holster|9bf17d34-2427-5374-802f-ab1c6e222fc7|1942-04-20|497|174|Skilled electrician
7|345|e51f60a2-c6da-5238-815b-99261d0f98aa|Hillery E. Holt|ed325c9e-df2d-5a7a-b747-0c9492ac8e3f|1942-11-30|170|171|Sales clerk
14|345|099f1ef0-f6d1-5d7c-b3ae-d20732e8d926|Paul J. Holthaus|e397eb1b-67e2-564c-90ea-0dfaca665b00|1942-04-20|781|175|Semiskilled motor-vehicle mechanic or repairer
15|345|fcdb47d9-115d-5b75-8ae6-d51bbb409e72|Francis H. Holtman|c2406663-1db9-56c7-9824-33ffd448f96a|1942-06-04|072|171|Retail manager
21|345|0fd9043b-a03b-5468-b422-9981450d331f|Raymond Holtz|43b3ba2c-8734-5cdc-9ed5-f9ba7009b3f0|1943-05-21|992||Student (institution not named)
25|345|890c810d-5e42-5090-955d-6b5a90092b2d|Charles J. Holzmann|f12ffebc-6cb7-5d31-88d9-5314447f8546|1943-02-11|639|173|Semiskilled work making miscellaneous finished lumber products
28|345|26cc0a46-4929-5ae5-81e4-58a397b9b685|George Homa|e7987314-f85a-544e-bd31-052a5344681a|1943-01-01|735||
33|345|74e95ff4-c800-518d-a3ad-c3e969fe0471|John Homyak|05871f1a-73b5-5a25-ac40-81a05e60c7d6|1942-05-07|999||
37|357|2b0e7e3f-b5ee-58fc-8327-7e50a3958162|Joe B. Honeycutt|f3130dc3-b0ca-5268-9e8c-963449d48ec5|1942-05-04|306||
39|345|907f0e9c-a169-5b0c-bec8-d54d4f98ab0c|Harry A. Honeywell|8a064c22-388b-5825-88bb-295a72850135|1942-03-23|525|174|Skilled carpenter
40|345|50c95105-0275-571c-92bc-bec7eed2ab19|Chan Hong|5258f9f8-fe65-5a7e-bebe-ff2d2893c8f7|1942-04-14|227|172|Waiter or waitress, except private-family work
42|345|7d386e1f-2d36-519c-af3a-28fa28c92324|Robert B. Hong|6f9604d0-f831-5e90-8c51-9ac4637b02fc|1943-01-18|799|175|Apprentice in another trade, not specified
43|345|be87a318-8ada-53f4-94b4-b41f9a3c05df|Walter C. Hong|8145f786-2c7e-58f8-b76e-f95b8ea63b10|1945-07-30|992||Student (institution not named)"""

HOLDS = {
    1: ("The protected Army comparator includes Junior. The printed line does not. "
        "Keep the uncorroborated suffix provisional and assign no civilian category from the candidate."),
    28: ("The protected Army comparator reads George Homa Jr.; the index does not give Junior. "
         "Several similar Army names and this suffix difference require independent corroboration before transferring a code."),
    33: ("The protected match supports identity, but civilian code 999 is not a supported occupation, student status or employer."),
    37: ("The protected Army comparator is Joe B. Huneycutt, whereas the index prints Honeycutt. "
         "The spellings may be related, but another contemporary source must tie them to this specific person before assigning a code."),
}
NEXT = {
    1: "Verify the suffix and earliest assignment using the original jacket or a contemporary signature.",
    7: "Check the earlier employer and compare the separate unnumbered Hillery Holt filing before linking it.",
    21: "Identify a school and the first OSS appointment before treating the student observation as a predecessor.",
    28: "Compare the original jacket and independent Junior documentation before transferring the Army occupation.",
    37: "Check the signed surname, dated locality and original appointment in the separately listed box.",
    43: "Identify any school and the actual OSS chronology; the late 1945 Army row is not proof of earlier student status.",
}
STUDENT = ("The Army entry is later than the May 1943 instruction defining student code 992. It gives one "
           "dated category observation, not an institution, tenure, employer or immediate OSS predecessor.")


def build():
    sources = [dict(s,key=P+k,access_date=DATE) for s,k in
               zip(official(),("index","army","tech","codes"),strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 344–345 and 357",
                      locator="Printed p. 214 including separately boxed Honeycutt line",
                      rights_notes="Original names retained; protected fields withheld.")
    sources[1]["locator"]="ASNEF.FIN.DAT; page 214 protected comparisons"
    sources[3]["locator"]="Physical pp. 171–175; civilian categories and skill-level key"
    people, attempts, affiliations, claims, decisions = [], [], [], [], []

    def ref(key,locator=None,support=False):
        return dict(source_key=P+key,locator_override=locator,support_type="supports" if support else "context_only")

    for line in ROWS.splitlines():
        row,box,pid,name,candidate,day,code,page,role=line.split("|")
        row=int(row)
        held=row in (1,28,37)
        student=row in (21,43)
        ident="probable" if held else "high_confidence"
        identity=HOLDS[row] if held else EXACT
        if row==2:
            identity += " The uncommon full name and initial agree; the Army entry adds a second initial C."
        note=HOLDS.get(row,STUDENT if student else OBSERVATION)
        if row==7:
            note += " The separate unnumbered Hillery Holt line is not assigned this occupation."
        status=("needs_identity_review" if held else "needs_temporal_review" if student else
                "occupation_only_found" if role else "requires_archival_review")
        action=f"Review Box {box}. "+NEXT.get(row,"Confirm first OSS appointment and identify an employer independently of the code.")
        people.append(dict(person_id=pid,identity_status=ident,identity_evidence=identity,
                           research_status=status,manual_review_required=True,next_action=action,
                           archival_review_priority="high" if not role else "medium",
                           **({"name_variants":["Swatzs J. C. Holster"]} if row==2 else {})))
        refs=[ref("index",f"Printed p. 214/{row}, Box {box}"),ref("army",f"Entry dated {day}; protected values omitted",not held),
              ref("tech","Physical p. 65, TM 12-305 §11(b)(3)" if student else None,student)]
        if page:
            refs.append(ref("codes",f"Physical p. {page}, category {code}; skill key p. 173 where relevant",True))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 214/{row}: "{name}"; protected Army and historical code comparison.',
                             query_variant_type="page214_protected_comparison_and_coded_role",attempt_number=1,
                             started_at=DATE+"T00:33:27-05:00",completed_at=DATE+"T00:39:00-05:00",
                             outcome="source_reviewed",sources_reviewed=len(refs),research_notes=note,
                             next_action=action,research_agent_version=VERSION))
        decisions.append((candidate,"probable" if held else "accepted",note))
        if not role:
            continue
        key=P+f"affiliation-{row}"
        affiliations.append(dict(key=key,person_id=pid,relationship_type="student" if student else "unknown",
                                 role_title=role,occupation=None if student else role,start_date=day,end_date=day,
                                 date_precision="One dated Army-entry observation only",
                                 pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence=ident,
                                 publication_status="publish_qualified",claim_confidence="high",source_quality=A,
                                 research_notes=note))
        claims.append(dict(key=key+"-claim",affiliation_key=key,person_id=pid,
                           claim_type="other_pre_oss_affiliation" if student else "occupation",
                           claim_text=f"The Army entry dated {day} records the civilian category: {role}.",
                           evidence_paraphrase=note,identity_match_assessment=identity,
                           temporal_assessment=STUDENT if student else OBSERVATION,publication_status="publish_qualified",
                           claim_confidence="high",source_quality=A,match_notes=identity,sources=refs))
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
