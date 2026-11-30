"""Save fourteen date-specific Army comparisons from the printed page 219."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT

DATE = "2026-11-30"
P = "b1129-p219-army-"
VERSION = P + "v1"
REVIEWER = "Before OSS page 219 Army comparison reviewer"
OUTPUT = ROOT / "research/evidence-page219-army_batch-1129_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1129_page219_army.csv"
ROWS = """3|354|7262eb82-7ac2-530c-bebb-cbe2ead6dbac|Paul Hrin|d92dd5e4-eb90-5e22-ae53-5c6d7b41b0ec|1942-05-19|475|173|Machinist
4|354|b62e7989-f499-506f-840a-22e05f456379|Peter K. Hristov|6d9a5923-3e40-5967-852a-614e6949506e|1943-06-29|097||
5|354|9bd710cd-e9f6-5102-abb1-53e7ccf82f95|Frank J. Hrosky|d6bb5699-a9c5-5410-b919-23aaaca8d0ef|1943-05-03|999||
11|354|16ae6721-1110-5f10-a5c8-fde653ef7f7e|William E. Hubbard|c35d3168-43e4-51bf-bda5-fe65ebbaacac|1942-04-21|316||
20|354|2a3d7ff6-8cfa-54ec-8b07-b2c0aa8838bf|Harry J. Huc|3ff97d48-80ae-5f0f-b348-93743e595eaf|1946-02-27|480||
21|354|3ec235b6-af67-5471-9586-e1fe7a0c8bc3|Raymond A. Huck|de461756-a238-5995-a144-645f1e9336d6|1941-03-27|101|171|Bookkeeper or cashier, excluding bank cashiers
23|354|e740e448-8419-5ebf-b18f-0d3b14d300f1|Robert N. Hudberg|5e904af2-f9ac-503f-9d23-97d5d585c43a|1942-10-14|992|304|Student (recorded category; institution not named)
25|355|31c098d9-a8f4-5c7b-a137-40a31b84d298|Robert L. Hudgens|5ac0be87-62a0-5cce-a514-e17568ce9047|1943-05-20|098|171|Managerial or official work, not elsewhere classified
33|355|ebfe6324-8026-5ec8-96e6-2104b6cde9d5|Claud D. Hudson|acb5f560-6fe4-5c2e-bc66-8f962113200a|1942-04-30|347|172|Cotton ginner
35|355|e1c541b3-789b-52a0-b762-7a81a485ab18|Gerald K. Hudson|eca5524f-c7c1-5705-8120-ab146442f0b8|1943-02-17|678|174|Semiskilled machine-shop or related work, not elsewhere classified
37|355|85118bca-d3a7-5d77-b27e-c9506ec5a2bf|Louis W. Hudson|0984dea8-b1d4-5ccf-a798-90c4249c376d|1943-05-07|736||
39|355|6e8cef18-c65f-5f3f-ad3d-7e6468034742|Sam H. Hudson Jr.|f859824d-7652-5d9b-9850-a32f9ec1812f|1941-11-05|175||
41|355|4ca836a7-0477-5d0e-a936-a47bfe0668b9|Bernard C. Huebner|012fc643-a376-5a73-8714-a3aaa162eb30|1942-05-21|105|171|General office clerk
43|355|207f0a9b-463a-5b5a-ae55-3469fc49e211|John A. Huestis|6515b021-37e3-51a8-8de7-57ac993d12b4|1945-02-12|583|175|Skilled mechanic or repairman, not elsewhere classified"""

EXACT = "The official Army entry agrees with the indexed name and nonshared protected comparison field."
OBS = "The lookup explains the dated Army civilian category. It does not establish a named employer, tenure or the beginning of OSS service."
NOTES = {
    4: ("conflicting", "probable", "conflicting_sources",
        "The Army row names Peter K. Christoff. The same protected field appears on Peter K. Hristov here and on Peter A. Christoff on p. 80/39. Possible surname variation does not resolve the middle-initial and filing conflict. No claim or merge follows.",
        "Compare both personnel folders and seek a contemporaneous full signature or explicit alias cross-reference."),
    5: ("high_confidence", "accepted", "requires_archival_review",
        EXACT + " Code 999 does not name a trade or show unemployment. An Akron directory occupation is recorded in 1952–53 and does not establish pre-OSS work.",
        "Seek the earlier employer in the folder and in contemporary Akron directories if identity is corroborated."),
    11: ("probable", "probable", "needs_identity_review",
         "The protected field and the common William E. Hubbard name agree, but no independent grade, full middle name or wartime assignment surfaced to connect the filing to the civil occupation entry.",
         "Find a second independent identity clue before using the Army occupation."),
    20: ("high_confidence", "accepted", "requires_archival_review",
         EXACT + " The Army and OSS index both record sergeant, but the only matched Army entry is from February 1946, after OSS closed. No pre-OSS trade or service sequence is inferred.",
         "Look for an original entry record or appointment history predating OSS."),
    37: ("probable", "probable", "needs_identity_review",
         "The Army candidate matches Louis W. Hudson and the protected field. The index provides no grade or assignment, and the first review did not find an external match to the war service path. The driving category is withheld.",
         "Find the full middle name, unit or another independent clue before assigning the Army occupation."),
    39: ("probable", "probable", "needs_identity_review",
         "The Army surname field contains a gap and the grade field is degraded. The given name, suffix and protected comparison agree, but date and surname need corroboration. No occupation is assigned.",
         "Check the original Army card and the OSS folder for a fully spelled surname, suffix and service path."),
}
DETAIL = {
    3: "The 1942 machinist category does not identify a shop or plant.",
    21: "The 1941 category leaves both the exact job and employer undifferentiated.",
    23: "The August 28, 1942 amendment explicitly lists 992 as Students. The October 1942 coded observation does not name a school or independently verify enrollment or its dates.",
    25: "The category does not identify a precise job or distinguish a business from a public office. The differently spelled Robert L. Hudgins filing remains separate. An Army private at entry and a later T/3 grade are compatible, but do not establish a commission or a date of grade change.",
    33: "No cotton gin or employer is named, and the indexed spelling Claud is preserved.",
    35: "The semiskilled code describes a broad type of work, not a named shop or a specific trade credential.",
    41: "The 1942 general-office-clerk code does not distinguish any firm or government agency.",
    43: "The February 1945 entry could overlap wartime OSS service. The broad civilian code does not identify a workshop or exact repair trade; an earlier same-name directory entry cannot yet be linked.",
}


def build():
    index, army, _, codes = official()
    sources = [dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 354–355",
                    locator="Printed p. 219; page 80/39 consulted for one unresolved identity comparison"),
               dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT, dated comparisons for page 219; protected fields withheld"),
               dict(codes,key=P+"codes",access_date=DATE,
                    locator="Physical pp. 171–175, civilian categories and skill groups; p. 304, August 28, 1942 amendment")]
    people, attempts, affiliations, claims, decisions = [], [], [], [], []

    for line in ROWS.splitlines():
        row, box, pid, name, cid, date, code, page, role = line.split("|")
        row = int(row)
        student = code == "992"
        person_status, candidate_status, result, ident, action = NOTES.get(row, (
            "high_confidence", "accepted", "needs_temporal_review" if student else "occupation_only_found",
            EXACT, "Find the named institution or employer and date the OSS entry separately.",
        ))
        detail = DETAIL.get(row, ident)
        note = (OBS + " " if role else "") + detail
        action = f"Review Box {box}. " + action
        people.append(dict(person_id=pid, identity_status=person_status, identity_evidence=ident,
                           research_status=result, manual_review_required=True, next_action=action,
                           archival_review_priority="high" if person_status in {"conflicting","probable"} else "medium"))
        refs = [dict(source_key=P+"index",locator_override=f"Printed p. 219/{row}, Box {box}",support_type="context_only"),
                dict(source_key=P+"army",locator_override=f"Army entry {date}; protected fields omitted",
                     support_type="supports" if role else "context_only")]
        if role:
            locator = ("Physical p. 304 (printed p. 284), TM 12-310 Change 11, Aug. 28, 1942; code 9 92"
                       if student else f"Physical p. {page}, civilian category {code}; skill key p. 173 as applicable")
            refs.append(dict(source_key=P+"codes",locator_override=locator,support_type="supports"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f"Printed p. 219/{row}: {name}; protected Army comparison and dated occupational review.",
                             query_variant_type="page219_protected_comparison",attempt_number=1,started_at=DATE+"T02:32:00-05:00",
                             completed_at=DATE+"T02:35:45-05:00",outcome="source_reviewed",sources_reviewed=len(refs),
                             research_notes=note,next_action=action,research_agent_version=VERSION))
        decisions.append((cid,candidate_status,ident))
        if not role:
            continue
        key = P+f"observation-{row}"
        confidence = "medium" if student else "high"
        affiliations.append(dict(key=key,person_id=pid,relationship_type="student" if student else "unknown",role_title=role,
                                 occupation=None if student else role,start_date=date,end_date=date,date_precision="Single dated Army observation",
                                 pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence=person_status,
                                 publication_status="publish_qualified",claim_confidence=confidence,source_quality=A,research_notes=note))
        claims.append(dict(key=key+"-claim",affiliation_key=key,person_id=pid,
                           claim_type="other_pre_oss_affiliation" if student else "occupation",
                           claim_text=f"The Army entry dated {date} records the civilian category: {role}.",
                           evidence_paraphrase=note,identity_match_assessment=ident,temporal_assessment=note,
                           publication_status="publish_qualified",claim_confidence=confidence,source_quality=A,match_notes=ident,sources=refs))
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
