"""Save the eighteen protected Army comparisons on index page 220."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT

DATE = "2026-11-30"
P = "b1130-p220-army-"
VERSION = P + "v1"
REVIEWER = "Before OSS page 220 Army comparison reviewer"
OUTPUT = ROOT / "research/evidence-page220-army_batch-1130_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1130_page220_army.csv"
ROWS = """1|355|c855fb2f-aeac-547d-bf39-e40fa833f1af|Robert W. Huff|c363b2e3-48a1-560b-bfae-a10e24a71798|1943-02-16|000||
3|355|1c8bb8c4-589a-5a0d-93a8-7c355dfdac7b|James A. Huffman|3d3711f7-a430-5eaf-af4b-19485c0486bb|1944-01-05|097||
4|355|34ba9f92-86e4-593d-99bb-9e3aed760093|James E. Huffman|2fc31d80-f51e-55ef-b01d-67abb6c3e950|1943-02-02|992||
5|355|24e6aa05-42d2-5772-8f5a-2190d7be6a37|William F. Huffman|bebf7752-c6ce-56f9-af5c-af6c2783c9fb|1943-03-10|992||
7|355|789cb0ba-9820-5658-bfff-aae139f1253c|William F. Huggins|271c65dd-d96a-5ac4-9d1a-4a04f2af51b3|1945-10-31|590||
9|355|e33fea12-9e61-503e-a85c-2d62ae27ef97|Arthur W. Hughes|08f18f1f-a309-5290-b24e-28ec3088c5ea|1944-10-20|137||
13|356|a46b6820-d5f9-5af7-9a53-f8c4e797fbe3|Dudley H. Hughes|874d37a6-f479-532d-b9cc-3e387b852e12|1942-03-02|185|172|Salesperson or sales agent, except direct-to-consumer sales
15|356|dffe74f4-37ea-5c44-bb3f-3ea67f05e3fe|Harry D. Hughes|c7d830cb-5b1e-5f3b-8418-6445204f8e61|1943-01-15|736||
19|356|4f235aaa-7c9a-5785-a70e-52d6459c4acc|John E. Hughes|1e2fb0e7-acc7-584f-8cc2-049e04368841|1942-04-29|721||
20|356|0a289b4e-742e-5e31-b777-d9cb63e7e649|John W. Hughes|a8a6c551-a4f5-5309-adad-e7a19e44c587|1942-08-17|097||
21|356|df547db8-626c-5a27-b354-ed94ae653de3|Kenneth E. Hughes|13da5bcb-3993-5dd4-bc84-cc62ed7c8661|1943-01-27|316||
24|356|5ddd8bb8-1132-5602-aebb-ee545202ea39|Royal C. Hughes|729632e5-ff7a-5710-be50-b740095fb70d|1943-07-06|736|174|Semiskilled chauffeur or bus, taxi, truck, or tractor driver
28|356|98c8ce77-78b8-53dd-8e98-aa617cf06585|Gary Hugo|43f7bb10-eacd-5839-951c-3677fee0de88|1942-11-17|175||
30|356|5f3cd34b-88cb-5a50-8c43-6c3cbabc63dc|Adrian J. Huisjen|54027a9f-3a92-51fd-98f8-3829001f4467|1942-09-08|105|171|General office clerk
34|356|d2ff8c42-43fc-551f-b8f4-1acd39fc931f|Glen E. Huling|9329f4da-3e3d-5fcd-92ab-67e2ab40e29d|1942-11-09|703||
38|357|6ff0ab5e-8aea-5467-9e38-e67234de727c|Fred Hull|a6964b30-1986-5ac0-a1b5-d616a3101384|1942-12-12|992||
39|357|0d621063-efca-541d-bc15-e3aa295eb929|Glenn F. Hull|9c7b8285-5eb1-59b6-aad4-ea61610cde66|1943-09-03|992|304|Student (recorded category; institution not named)
44|357|a7a768e6-fd21-5436-bafa-00bbedbc9f5a|Emerick J. Hultin|d37c75d3-4f1d-57c4-81ad-dba06271b99d|1942-12-01|992|304|Student (recorded category; institution not named)"""

EXACT = "The dated Army entry agrees with the distinctive indexed name and nonshared protected comparison field."
OBSERVATION = "A civilian category is a dated observation, not evidence of employer, tenure, or the start of OSS service."
STUDENT = "The August 28, 1942 Army amendment lists code 992 as Students. It does not name a school or establish enrollment dates."
HOLDS = {
    1: ("probable","probable","needs_identity_review",
        "The protected field agrees with Robert W. Huff but no independent unit or full middle name resolves the common-name index filing. The three-zero occupation field is not proof of unemployment."),
    3: ("probable","probable","needs_identity_review",
        "James A. Huffman agrees on the private field but lacks a second identity cue. The adjacent James E. filing is separate, and the Army's broad management category is not assigned."),
    4: ("probable","probable","needs_identity_review",
        "The common name and nonshared field agree; no separate full name, unit or institution corroborates the student observation. The adjacent James A. remains distinct."),
    5: ("probable","probable","needs_identity_review",
        "William F. Huffman agrees on the private field, but a later radio ownership lead does not link the earlier student code to this index filing. No school or employer is inferred."),
    7: ("high_confidence","accepted","requires_archival_review",
        "The exact name and protected field agree. The surviving matched entry is October 31, 1945, after OSS closed, and does not establish an occupation or assignment before OSS."),
    9: ("probable","probable","needs_identity_review",
        "The Army comparison uses Jr.; the indexed name has no suffix. The private field matches, but a surname and initials alone do not resolve the distinction or support the stenography category."),
    15: ("probable","probable","needs_identity_review",
         "The full initials and protected field agree. No unit or second independent clue establishes the identity for this common name. The driving category is withheld."),
    19: ("probable","probable","needs_identity_review",
         "A same-name exact protected match exists, but no independent wartime grade, unit or full middle name distinguishes this filing. The mining code does not identify an employer or work in oil."),
    20: ("probable","probable","needs_identity_review",
         "The Army private grade and index staff sergeant grade are compatible at different times, but do not prove this common name's precise service path. The broad civilian category is withheld."),
    21: ("probable","probable","needs_identity_review",
         "The matching Army entry gives private and the OSS index prints sergeant. A dated posting or full middle name is needed to support this common-name identity; Kenneth D. remains separate."),
    28: ("conflicting","probable","conflicting_sources",
         "The protected field also occurs on the distinct Hugh S. Gary filing on p. 163. The Army entry and a wartime OSS interview support Hugh S. Gary, not a signed Hugo alias. The printed Gary Hugo row stays distinct and receives no borrowed prehistory."),
    34: ("probable","probable","needs_identity_review",
         "The index prints Glen and the Army comparator Glenn. Their protected field agrees, but no independent day-specific record establishes the spelling or attaches the civilian code to this filing."),
    38: ("probable","probable","needs_identity_review",
         "Fred Hull and the private field agree, but the two-part name needs an independent age, grade, school or unit. Neither enrollment nor employment is copied from namesakes."),
}
DETAIL = {
    13: "The letter before VT is degraded. No rank is reconstructed; the occupational field is legible and does not identify a product or employing firm.",
    24: "The skill group and broad driver category do not identify an employer or a particular vehicle.",
    30: "The 1942 clerical code does not name an office or establish commercial versus governmental work.",
    39: "No school is named, and the separate Fred Hull filing receives no claim from this comparison.",
    44: "The indexed Pfc. grade and private entry are compatible in sequence; no promotion date, school or OSS transfer is established.",
}


def build():
    index, army, _, codes = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 355–357",
             locator="Printed p. 220; p. 163/6 checked for the shared protected field"),
        dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT; page 220 protected comparisons"),
        dict(codes,key=P+"codes",access_date=DATE,
             locator="Physical pp. 171–174 for civilian occupations and p. 304 for the August 28, 1942 student-code amendment"),
    ]
    people, attempts, affiliations, claims, decisions = [], [], [], [], []
    for line in ROWS.splitlines():
        row, box, pid, name, cid, date, code, page, role = line.split("|")
        row = int(row)
        student = code == "992" and bool(role)
        identity, decision, status, ident = HOLDS.get(row,(
            "high_confidence","accepted","needs_temporal_review" if student else "occupation_only_found",EXACT,
        ))
        note = ident if not role else OBSERVATION + (" " + STUDENT if student else "") + " " + DETAIL[row]
        action = f"Review Box {box}. " + (
            "Compare Box 263 and look for explicit name reconciliation before linking any evidence."
            if row==28 else "Find the original assignment and a second identity clue before promoting this lead."
            if not role else "Identify the named firm or institution separately and establish the timing of OSS entry."
        )
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=ident,research_status=status,
                           manual_review_required=True,archival_review_priority="high" if not role else "medium",next_action=action))
        refs = [dict(source_key=P+"index",locator_override=f"Printed p. 220/{row}, Box {box}",support_type="context_only"),
                dict(source_key=P+"army",locator_override=f"Army entry {date}; protected fields omitted",
                     support_type="supports" if role else "context_only")]
        if role:
            refs.append(dict(source_key=P+"codes",locator_override=(
                "Physical p. 304 (printed p. 284), TM 12-310 Change 11, Aug. 28, 1942; code 9 92"
                if student else f"Physical p. {page}; three-digit code {code}; p. 173 for the skill rule where applicable"
            ),support_type="supports"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
                             query_text=f"Printed p. 220/{row}: {name}; protected Army comparison and dated civilian category.",
                             query_variant_type="page220_protected_comparison",started_at=DATE+"T02:51:10-05:00",
                             completed_at=DATE+"T02:55:00-05:00",outcome="source_reviewed",sources_reviewed=len(refs),
                             research_notes=note,next_action=action,research_agent_version=VERSION))
        decisions.append((cid,decision,ident))
        if not role:
            continue
        key = P+f"observation-{row}"
        confidence = "medium" if student else "high"
        affiliations.append(dict(key=key,person_id=pid,relationship_type="student" if student else "unknown",role_title=role,
                                 occupation=None if student else role,start_date=date,end_date=date,date_precision="Single dated Army observation",
                                 pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence=identity,
                                 publication_status="publish_qualified",claim_confidence=confidence,source_quality=A,research_notes=note))
        claims.append(dict(key=key+"-claim",affiliation_key=key,person_id=pid,
                           claim_type="other_pre_oss_affiliation" if student else "occupation",
                           claim_text=f"The Army entry dated {date} records the civilian category: {role}.",
                           evidence_paraphrase=note,identity_match_assessment=ident,temporal_assessment=note,match_notes=ident,
                           publication_status="publish_qualified",claim_confidence=confidence,source_quality=A,sources=refs))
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
