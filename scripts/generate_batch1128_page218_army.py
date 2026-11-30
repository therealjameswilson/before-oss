"""Review twelve page-218 Army comparisons without assigning employers."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT
from scripts.generate_batch1115_page205_army import EXACT, OBSERVATION

DATE = "2026-11-30"
P = "b1128-p218-army-"
VERSION = P + "v1"
REVIEWER = "Before OSS page 218 Army comparison reviewer"
OUTPUT = ROOT / "research/evidence-page218-army_batch-1128_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1128_page218_army.csv"
ROWS = """4|352|8026d7b0-29d7-5584-a9f8-37cf62deede0|Anthony Howard|885e4a21-0233-5d22-977f-ca32f7e5099f|1941-06-13|902||
6|352|93d99dfa-dca7-568b-8d27-464741d7918d|Bushrod R. Howard Jr.|cdf44be5-d852-55a2-bcc5-6defd4a31346|1943-02-10|517||
8|352|4e79bc65-1d82-5aad-bec2-87425c8c2938|Charles W. Howard|c2a73192-a973-5721-a876-140662f8fdca|1944-03-24|001||
9|352|30d39055-4da3-561d-b838-04d57030321d|Fred Howard|7e02527d-4b5b-58dd-8a56-37589896202d|1943-02-10|432||
10|352|e7436a42-8223-5bb4-a5a4-89d09130d176|Gordon A. Howard|348b60fe-5931-5347-9f40-5f5d69179dc4|1944-03-12|992|65|Student (recorded category; institution not named)
13|352|b18cf2d6-d943-5064-8339-d64cb0c347da|James R. Howard|79ce2b98-c6a2-5d7b-a4fb-6e70cfbedd12|1942-02-21|316||
28|353|7b8b9c1e-6d79-58da-8c8b-29a99e6dc2af|Charles A. Howell|9472ca00-102e-52f7-9516-70942289ab38|1941-01-20|525||
31|353|8e53fe72-a16b-5304-8603-18e73fe7a3d9|John I. Howell|bc95b69e-e5d3-58d3-9067-dfcbc3bbddbd|1944-10-25|266|172|Police or detective work in public service
34|353|5d3a5f9d-a9eb-5625-8ae4-959bc9ea93fd|Robert C. Howes|ad61f9b4-d971-5d2f-b53e-8db53224065e|1943-06-29|992|65|Student (recorded category; institution not named)
35|353|12ded372-015d-5781-9b5d-ca22d8437b53|Orbra P. Howeth|0ad35c98-fdba-5141-a749-4cd62681ab82|1942-10-02|030|171|Primary school or kindergarten teacher
43|353|2b17c491-7fad-55eb-b374-8c9ec2c66abf|Robert J. Hoy|65e04473-9860-522d-9d8b-336d52ba6628|1943-01-04|723|174|Semiskilled construction machinery operator, not elsewhere classified
45|353|69d3db92-1698-57e0-8d72-3b87144261fb|William Henry, Hoyt|7b913c9b-edf1-52e2-a05c-30ef4a77e37a|1942-09-24|295||"""

HOLDS = {
    4: "The Army file agrees on the private field and two-part name, but no index grade, age or second independent clue identifies the common-name filing. The vehicle-manufacturing category remains a private lead, not a named employer.",
    6: "The rendered OSS index has R. and the Army comparator has B. even though the first name, Junior suffix and protected field match. An older Bushrod B. in naval registers does not resolve the younger man's middle initial.",
    8: "The exact name and protected field match, but the index does not independently identify rank, hometown or an assignment for this common name. The Army accounting category is not assigned to the public profile.",
    9: "The protected field and common two-part name agree. The first-pass review found no independent grade, full name or wartime assignment to link the cabinetmaker category to the index with sufficient confidence.",
    13: "The exact-name Army candidate has the matching protected field. Box 352 independently indexes James Howard without a middle initial and with a differently formatted field; the records remain distinct pending a signed name and grade.",
    28: "The same protected field appears on two Army entries, one named Charles A. Howell and the other under a different surname and given name. The indexed corporal grade does not adjudicate the pool; no carpenter claim is published.",
    45: "The rendered index ends the given-name cell with a comma and the Army forename is visibly degraded. Although the protected field agrees, neither a suffix nor the Army occupation is assigned.",
}
STUDENT = ("The August 28, 1942 War Department amendment lists code 992 as students. The dated Army entry supports a "
           "qualified coded observation, not an independently verified enrollment, named school, employer, or pre-OSS chronology.")
HOWELL_OTHER = "62df8ac0-28e8-5167-838d-97688144d5be"


def build():
    index, army, tech, codes = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 352–353",
             locator="Printed p. 218; names visually checked and protected fields withheld"),
        dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT, protected identity checks for page 218"),
        dict(tech,key=P+"tech",access_date=DATE,locator="Physical pp. 44–46, 63 and 65; enlistment layout and Nov. 1, 1945 appearance of code 992"),
        dict(codes,key=P+"codes",access_date=DATE,
             locator="Physical pp. 170–175, civilian categories; p. 304, August 28, 1942 amendment, code 992"),
    ]
    people, attempts, affiliations, claims, decisions = [], [], [], [], []

    def ref(key, locator, directs=False):
        return dict(source_key=P+key,locator_override=locator,support_type="supports" if directs else "context_only")

    for line in ROWS.splitlines():
        row,box,pid,name,candidate,day,code,page,role = line.split("|")
        row = int(row)
        hold = HOLDS.get(row)
        student = code == "992"
        ident = "probable" if hold else "high_confidence"
        identity_note = hold or EXACT
        if row == 31:
            identity_note += " The Army entry and index have different dated grade contexts: Private in the entry and second lieutenant in the index. No commission date is inferred."
        evidence_note = hold or (STUDENT if student else OBSERVATION)
        status = "needs_identity_review" if hold else "needs_temporal_review" if student else "occupation_only_found"
        action = f"Review Box {box}. " + ("Find a second identity clue or the original service assignment before using the Army lead." if hold else
                 "Find the named institution or employer and the actual beginning of OSS service.")
        refs = [ref("index",f"Printed p. 218/{row}, Box {box}"),ref("army",f"Army entry {day}; protected fields omitted",not hold)]
        if student:
            refs.append(ref("codes","Physical p. 304 (printed p. 284); TM 12-310 Change 11, Aug. 28, 1942, code 9 92",True))
            refs.append(ref("tech","Physical pp. 63 and 65; 1 Nov. 1945 TM 12-305 corroborates the definition"))
        elif page:
            refs.append(ref("codes",f"Physical p. {page}, civilian category {code}; skill key p. 173 where applicable",True))
        people.append(dict(person_id=pid,identity_status=ident,identity_evidence=identity_note,research_status=status,
                           manual_review_required=True,next_action=action,archival_review_priority="high" if hold else "medium"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 218/{row}: "{name}"; exact protected comparison and date-specific category review.',
                             query_variant_type="page218_protected_comparison",attempt_number=1,
                             started_at=DATE+"T02:04:30-05:00",completed_at=DATE+"T02:08:00-05:00",
                             outcome="source_reviewed",sources_reviewed=len(refs),research_notes=evidence_note,
                             next_action=action,research_agent_version=VERSION))
        decisions.append((candidate,"probable" if hold else "accepted",identity_note))
        if row == 28:
            decisions.append((HOWELL_OTHER,"rejected","Conflicting given name and surname. The same-name comparator remains provisional, not established solely by excluding this row."))
        if not role:
            continue
        key = P+f"observation-{row}"
        confidence = "medium" if student else "high"
        affiliations.append(dict(key=key,person_id=pid,relationship_type="student" if student else "unknown",role_title=role,
                                 occupation=None if student else role,start_date=day,end_date=day,date_precision="One dated Army-entry observation only",
                                 pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence=ident,
                                 publication_status="publish_qualified",claim_confidence=confidence,source_quality=A,research_notes=evidence_note))
        claims.append(dict(key=key+"-claim",affiliation_key=key,person_id=pid,claim_type="other_pre_oss_affiliation" if student else "occupation",
                           claim_text=(f"The Army entry dated {day} contains code 992, identified by the 1942 Army amendment as a student category." if student else
                                       f"The Army entry dated {day} records the civilian category: {role}."),
                           evidence_paraphrase=evidence_note,identity_match_assessment=identity_note,temporal_assessment=evidence_note,
                           publication_status="publish_qualified",claim_confidence=confidence,source_quality=A,match_notes=identity_note,sources=refs))
    return dict(bundle_version=VERSION,reviewer=REVIEWER,sources=sources,person_updates=people,
                research_attempts=attempts,affiliations=affiliations,claims=claims),decisions


if __name__ == "__main__":
    data, decisions = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer = csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,state,note,REVIEWER,VERSION) for key,state,note in decisions)
