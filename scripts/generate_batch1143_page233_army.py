"""Review the remaining exact Army field candidates on printed page 233."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import DATE

P = "b1143-p233-army-"
OUTPUT = ROOT / "research/evidence-page233-army_batch-1143_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1143_page233_army.csv"
REVIEWER = "Before OSS page 233 exact-field review"

# The Army entries agree on the printed field, but the full names are common.
# Do not project any of these observations as a work history.
ROWS = (
    (3,376,"57a4e8ba-45a0-5ee0-84a1-3441b272b8e3","e298d93a-b941-54a9-b1a8-b9f8761a5880",
     "Frank H Johnson","1942-12-05","992",27,
     "Michigan records, Army Air Forces roster discovery and same-name biographical results do not independently corroborate the indexed filing. No dated enrollment or school is established.",
     "Recover the signed middle name and recruiting locality, then check independently dated school and Army entry documents.",()),
    (5,376,"79846975-ae0d-5907-8d37-fc4b3c916500","7d9552dd-8407-5141-8ec1-6586ee16946b",
     "George A Johnson","1942-09-22","488",85,
     "The wartime correspondence discovery was not available to inspect. The directory leads do not connect this specific Army entry to the OSS record. No civilian metalworking category, employer or education is assigned.",
     "Compare a full signed A. name, Army entry place and dated workplace or assignment with the original cover.",()),
    (8,376,"576bd018-a5af-5e3d-95c7-a6ebbc556b93","9f3cc39d-085e-58df-b6c2-d66a8fb6379e",
     "George W Johnson","1944-04-18","446",168,
     "The Massachusetts occupation search and VA memorial namesake do not connect the W. expansion, protected field and this filing. No printing or lithography work is assigned.",
     "Check the signed middle name and an original Army entry image; use a period print directory only after corroboration.",("va-george",)),
    (13,376,"30a18f3c-610b-5f6e-8503-23481acf04b2","753c2953-6194-5a2c-9933-1d26c1b09479",
     "Harold L Johnson","1944-03-20","031",87,
     "The California locality and school-directory leads do not identify a verified teacher or principal for this filing. No school affiliation is transferred from a namesake.",
     "Verify the signed L. expansion and a dated employer, school roster or Army event tied to the same person.",()),
    (15,376,"88495805-962a-57fc-bf42-b95efea65814","07160929-f67e-5209-8025-30582ae7cf5b",
     "Harry L Johnson","1945-06-04","992",46,
     "The Nebraska Army comparison and late-war age context do not independently confirm an enrollment or school. An obituary under the same shortened name does not link the signed filing.",
     "Find the full middle name, wartime locality and dated entry or school record. Keep Harry F. and Harry W. separate.",()),
    (18,376,"02fc8b00-b7da-5da1-88c5-a532ba51fea2","b8447971-d4a0-59ec-b631-c9c7a8d89fa4",
     "Henry J Johnson","1942-11-11","186",34,
     "New Jersey sources and alternate namesake leads do not join the J. expansion and original field to a documented 1942 civilian role. No sales work or employer is assigned.",
     "Read the original field and signed name and then compare an independently linked period workplace or assignment.",()),
    (27,377,"b4f62230-9327-5837-9125-b389d01ec686","6e54bbcd-ab76-512c-916d-862f7d6e17be",
     "John R Johnson","1942-06-10","306",109,
     "North Carolina sources and shorter-name military rosters do not resolve this common name, and the field alone does not meet the additional corroboration rule. No farming role or land ownership is assigned.",
     "Compare the signed middle name, period recruiting locality and wartime entry, then seek a dated civilian record.",()),
    (30,377,"8d3f98f3-d73e-5d59-95a1-4f5e7e9b0363","1c5890e8-f84e-5ae3-b051-02ecf445c69f",
     "John Johnson Jr","1942-04-22","306",24,
     "The suffix alone does not distinguish service or locality namesakes. The index and Army field agree but the wartime roster and Kentucky occupation discovery do not independently bridge the filing; no farming role is assigned.",
     "Check the signed suffix, full given or middle name and period locality against the original entry image.",()),
    (35,377,"dbf94a1f-fd89-5104-81a4-d9a2e74de110","19a353d5-6296-5f65-95a1-6203f258559f",
     "Leroy A Johnson","1943-01-06","101",8,
     "The Montana search and namesake obituaries do not verify the filed A. name and entry locality, and some later namesakes were not old enough for the dated Army entry. No bookkeeping role or employer transfers.",
     "Use the signed full name and independently documented recruiting details to compare a period employer or unit.",()),
    (37,377,"1f6567d0-1b62-5329-9e92-e610ad8cfeb8","1b83f9ec-e46e-56a2-9c93-831ad184f544",
     "Lewis M Johnson","1943-05-05","536",12,
     "Service lists and Texas namesake discoveries do not independently confirm that the compared field belongs to this filing. No trade, union affiliation or employer is assigned.",
     "Compare the signed M. name, locality and a dated membership, trade or military document.",()),
    (43,377,"42bf0618-3342-56e8-add4-9974d994fe04","f6a037bb-0aca-5157-934d-59149b9a16f3",
     "Melvin S Johnson","1943-05-24","137",4,
     "The Wyoming records search did not independently tie a full S. name and dated work to this indexed person. Same-name discovery with a different middle initial is not corroboration. No clerical role is assigned.",
     "Check the signed middle name and a dated period roster or civilian work statement from the original folder.",()),
)


def build():
    index, army, tech, _ = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 376–377",
             locator="Printed p. 233, individual row and box recorded in each review"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; exact field and number-free full-name counts"),
        dict(tech,key=P+"tech",access_date=DATE,locator="Physical pp. 44–46; separates the Army-entry date and civilian fields"),
        dict(source(P+"va-george","https://www.vlm.cem.va.gov/GEORGEWJOHNSON/167545E",
                    "George W Johnson's memorial page",None,"Department of Veterans Affairs, Veterans Legacy Memorial",None,
                    "Namesake service memorial, not linked to the OSS filing",A),access_date=DATE),
    ]
    people, attempts, decisions = [], [], []
    for row,box,pid,cid,name,day,code,count,context,step,refs in ROWS:
        match = f"The exact indexed field and available name agree with one Army entry. The same full name appears {count} times in the Army data."
        assessment = f"{match} {context}"
        action = f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status="probable",identity_evidence=assessment,
                           research_status="needs_identity_review",next_action=action,manual_review_required=True,
                           archival_review_priority="high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T06:54:45-05:00",completed_at=DATE+"T06:59:00-05:00",
                             query_text=f"Printed p. 233/{row}: {name}, name variants, exact Army field, full-name census of Army data, wartime service and locality/work searches.",
                             query_variant_type="army_occupation_adjudication",outcome="source_reviewed",
                             sources_reviewed=2+len(refs),research_notes=f"{match} Army entry {day}; civilian category {code} held."
                             +(" Consulted: "+", ".join(P+r for r in refs)+"." if refs else ""),
                             rejection_reasons=context,next_action=action,research_agent_version=P+"v1"))
        decisions.append((cid,assessment))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=sources,person_updates=people,research_attempts=attempts), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        for cid,reason in decisions:
            writer.writerow(("candidate_match",cid,"probable",reason,REVIEWER,P+"v1"))
