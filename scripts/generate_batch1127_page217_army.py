"""Save reviewed, protected Army comparisons for thirteen page 217 entries."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import C
from scripts.generate_batch1115_page205_army import EXACT, OBSERVATION

DATE = "2026-11-30"
P = "b1127-p217-army-"
VERSION = P+"v1"
REVIEWER = "Before OSS page 217 Army comparison reviewer"
OUTPUT = ROOT/"research/evidence-page217-army_batch-1127_2026-11-30.json"
DECISIONS = ROOT/"research/army_review_decisions_2026-11-30_batch1127_page217_army.csv"
ROWS = """5|350|6e9b98fe-d65b-5c39-8537-e7ecd125f348|Wilbert Hosey|773578e4-9ee3-5f6b-85e6-292015aea01f|1942-04-24|999||
18|351|663c7535-1d54-577f-8c83-7ef7186fd087|Henry E. Houck|91e99802-18db-5313-9778-ec70b94e1246|1945-03-08|001|170|Accountant or auditor
19|351|cf3c2654-a09f-5dc2-b914-38aed582805f|Johnathan W. Houck|224aabf7-c340-5114-9b91-2bbc178c4514|1943-03-04|992||
21|351|ec7c0a1f-39cb-5c12-aa0e-ac01b35c76d3|Edward G. Houdek|c457297d-e7c9-5302-bda6-7b84c2a38f2b|1942-11-17|678||
23|351|3628bf0f-be06-54e8-ae6f-a708ae35d9c4|James L. Houghteling Jr.|5de94f97-ce7f-5b47-bca3-906a7643410a|1942-12-31|032|171|Teacher or instructor, not elsewhere classified
27|351|f6313da4-2ba0-5378-b687-b2b6a0b4fcca|John S. Houghton|a5d8b6ae-d3e1-5e4e-979a-e2d4e9ab3f6b|1943-07-20|138|171|Stock clerk
30|351|b44dc004-0e41-5db1-b575-a7801f1fa74a|Richard A. Houle|7cf2d1d0-042f-53c1-abc3-3264ee00814e|1945-11-16|499||
31|351|dfa48d6a-079a-5ac0-b0c0-7d205e0797fa|Roger Houle|ba2b00e5-b1c6-5b88-b745-423c8a5291a2|1943-03-11|170||
33|351|f9d1f934-22d6-5153-bd0b-d879af7ffe3e|Dimofanos P. Hounos|bb09bf6e-b6b0-501b-93b8-63efd6cbb85f|1943-03-26|226|172|Cook, except in a private household
34|351|e8a18ee5-7435-5039-b4cc-58dca9eba725|Robert F. Housand|01237913-ebb1-5dd7-a9e2-5f185f6ac7a0|1941-11-14|893|174|Unskilled fabrication of metal products, not elsewhere classified
36|351|6a95e718-dbd7-5087-8070-d4670b1dab0a|Lucius G. House|201320de-0c98-5d14-979e-36b472cff277|1942-07-08|137|171|Stenographer or typist
39|351|d867cec0-ecb9-5b0d-9479-4e5b7afa6cda|Burton E. Houseman|b6375a51-2f28-508b-9c68-3594475b4797|1943-06-26|736||
44|351|91d4b9a0-f70f-5d70-9c7d-6431bbe5862c|William M. Houston|e09c0e63-fee7-5565-8b01-a9980fe7b517|1945-12-07|992||"""

HOLDS = {
    19: "The index prints Johnathan; the Army record reads Jonathan. The private identifier agrees but a second name-bearing document is needed before resolving the spelling. The student-code instruction used here also postdates the entry.",
    21: "The Army rendering has a missing surname letter and a different middle initial. The private identifier agrees but neither the normalized identity nor the occupation is assigned.",
    31: "Two Army rows carry the private identifier. One matches Roger Houle, the other bears a different surname and given name. Require an independent service document to identify the correct card before publishing an occupation.",
    39: "The Army file has middle initial F., not the E. visible on the rendered index. No Army category is carried into public claims until the discrepancy is resolved.",
}

IDENTITY_ONLY = {
    5: "Code 999 does not identify a specific civilian occupation and does not document unemployment.",
    30: "The matching Army entry is dated November 1945, after OSS was dissolved; its civilian category is not treated as a pre-OSS observation.",
    44: "The matching Army entry is dated December 1945, after OSS was dissolved. No school, student affiliation, or earlier employer is assigned.",
}

HOLD_ROGER = "4a4ebd15-1cf4-52c3-993e-b9fc72edfa79"


def build():
    idx, army, tech, codes = official()
    sources = [
        dict(idx,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 350–351",
             locator="Printed p. 217; protected identifiers omitted"),
        dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT; protected comparisons for p. 217"),
        dict(tech,key=P+"tech",access_date=DATE,locator="Physical pp. 44–46 and 65: enlistment layout, birth-year field and student coding instruction"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical pp. 170–174; civilian categories and skill levels"),
        dict(source(P+"chicago","https://libsysdigi.library.uiuc.edu/OCA/Books2009-06/herringshawscity1919herr/herringshawscity1919herr.pdf",
                    "Herringshaw’s City Blue Book of Biography: Chicagoans of 1919","American Publishers’ Association",
                    "University of Illinois Library","1919","Alphabetical entry for the older James Lawrence Houghteling, Jr.; name collision only",C),access_date=DATE),
    ]
    people, attempts, affiliations, claims, decisions = [], [], [], [], []

    def ref(k,l=None,yes=False):
        return dict(source_key=P+k,locator_override=l,support_type="supports" if yes else "context_only")

    for line in ROWS.splitlines():
        row,box,pid,name,candidate,day,code,page,role = line.split("|")
        row = int(row)
        hold = HOLDS.get(row)
        identity = "probable" if hold else "high_confidence"
        ident_note = hold or EXACT
        if row == 23:
            ident_note += (" The older namesake in the 1919 city biography used the Junior suffix, but the Army file's "
                           "birth-year code is from a different generation. The older man's banking and government roles are not attributed here.")
        if row == 33:
            ident_note += " The Army row corroborates the distinctive given and family names; it omits the index's middle initial."
        note = ident_note if hold else (IDENTITY_ONLY.get(row) or OBSERVATION)
        status = "needs_identity_review" if hold else "occupation_only_found" if role else "requires_archival_review"
        step = ("Corroborate the correct identity and chronology before assigning an Army category." if hold else
                "Find a civilian employer and the date of first OSS assignment; do not infer a workplace from the code.")
        action = f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=ident_note,research_status=status,
                           manual_review_required=True,next_action=action,archival_review_priority="high" if hold else "medium"))
        refs = [ref("index",f"Printed p. 217/{row}, Box {box}"),ref("army",f"Army entry dated {day}; protected values omitted",not hold)]
        if page:
            refs.append(ref("codes",f"Physical p. {page}; civilian category {code}",True))
        if row in (19,23,30,44):
            refs.append(ref("tech"))
        if row == 23:
            refs.append(ref("chicago"))
        if row == 34:
            refs.append(ref("tech","Layout of the civilian field; skill key on codebook p. 170"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 217/{row}: "{name}"; compare protected Army card, name fields, dates and code list.',
                             query_variant_type="page217_protected_comparison",attempt_number=1,
                             started_at=DATE+"T01:40:00-05:00",completed_at=DATE+"T01:47:00-05:00",
                             outcome="source_reviewed",sources_reviewed=len({ref["source_key"] for ref in refs}),
                             research_notes=note if row!=23 else ident_note+" "+note,next_action=action,research_agent_version=VERSION))
        decisions.append((candidate,"probable" if hold else "accepted",ident_note))
        if row==31:
            decisions.append((HOLD_ROGER,"rejected","This comparator has an incompatible name. Retain the separate same-name Army row as provisional pending a second source."))
        if not role:
            continue
        key=P+f"affiliation-{row}"
        affiliations.append(dict(key=key,person_id=pid,relationship_type="unknown",role_title=role,occupation=role,
                                 start_date=day,end_date=day,date_precision="One dated Army-entry observation only",
                                 pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence=identity,
                                 publication_status="publish_qualified",claim_confidence="high",source_quality=A,research_notes=OBSERVATION))
        claims.append(dict(key=key+"-claim",affiliation_key=key,person_id=pid,claim_type="occupation",
                           claim_text=f"The Army entry dated {day} records the civilian category: {role}.",
                           evidence_paraphrase=OBSERVATION,identity_match_assessment=ident_note,temporal_assessment=OBSERVATION,
                           publication_status="publish_qualified",claim_confidence="high",source_quality=A,
                           match_notes=ident_note,sources=refs))
    return dict(bundle_version=VERSION,reviewer=REVIEWER,sources=sources,person_updates=people,
                research_attempts=attempts,affiliations=affiliations,claims=claims),decisions


if __name__=="__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,status,note,REVIEWER,VERSION) for key,status,note in decisions)
