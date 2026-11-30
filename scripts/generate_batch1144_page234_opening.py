"""Replay the opening Army, duplicate-row and conflict reviews for page 234."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT
from scripts.generate_batch1138_page228_army import DATE

P = "b1144-p234-opening-"
OUT = ROOT / "research/evidence-page234-opening_batch-1144_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1144_page234_opening.csv"
REV = "Before OSS page 234 opening reviewer"

ROWS = (
    (2,377,"f3042a24-6176-5590-b6be-6517746e56db","b379442f-885e-51f4-94f8-107c5221efbc",
     "Owen D Johnson; exact protected field, officer and earlier-work queries; compare separately filed Owen Johnson",
     "An exact field hit has the indexed name, but the Army file includes four Owen D. Johnson entries. The printed First Lieutenant grade and an independent commissioning record have not been joined to this Army observation. The civilian field does not identify usable work.",
     "Verify the full middle name, original field and commissioning date. Check a dated earlier job record and do not merge the uninitialed Owen Johnson.",
     "probable","needs_identity_review","probable",None,None,None,None),
    (5,378,"96376e90-71c5-549d-aa7b-ea61672d6641","11e60355-83cd-5da3-a42d-6a7ac49df69d",
     "Quentin C Johnson; exact field and full-name frequency, earlier studies and Iowa locality searches",
     "The exact unshared field and all available name elements agree with the sole Quentin C. Johnson in the Army comparison. The Army code records students; later military or academic namesakes are not used to attach a school or employer.",
     "Verify the dated school or prior work from the signed Box 378 file and determine where OSS intake fits in the chronology.",
     "high_confidence","needs_temporal_review","accepted","1942-11-06","992",304,"Student"),
    (9,378,"78208c94-db6b-5465-9eb2-138473818c10",None,
     "Private Robert H Johnson and Robert H Johnson; compare both printed rows, exact field and period service namesakes",
     "Printed rows 9 and 16 retain the same full indexed name and the same non-empty field; row 9 prints Private while row 16 leaves the grade blank. Both rows are preserved on the same profile. The Army check yielded no exact hit and no external namesake was established.",
     "Compare both original slips and look for dated private grade, military branch and separate prior-work evidence.",
     "high_confidence","requires_archival_review",None,None,None,None,None),
    (14,378,"e0c2304f-63a9-5f7c-a362-2ddc822c3ea1","828827a9-fe0f-5784-98aa-729b6294a456",
     "Pfc Robert D Johnson; exact field and name disagreement; targeted wartime service comparison",
     "The exact Army field is recorded under Raymond S. Cox. No alias, spelling correction or earlier occupation can be supported by this disagreement. Preserve the printed Robert D. Johnson and grade.",
     "Inspect original signatures, field type and independent orders for both names before attributing an Army record or earlier work.",
     "conflicting","conflicting_sources","conflicting",None,None,None,None),
    (33,379,"f6f1a149-b2c1-5de7-8ae5-33ac680b8658","f01070bd-0672-5fea-8af0-f1e37d3041e9",
     "William Johnson; exact field, shared index cross-check and WWII official service discovery",
     "The protected field is shared by Spyridon Doukatas (p. 123/25, Box 196) and Stevens Dukson (p. 126/46, Box 203). The Army match carries the Stevens Dukson name, not William Johnson. None of the three filings is merged on this evidence.",
     "Compare all three signed covers and field labels. Seek an explicit cross-reference and dated independent work or assignment evidence.",
     "conflicting","conflicting_sources","conflicting",None,None,None,None),
    (41,379,"48f8fd45-a38a-5823-bb6c-5abcdd89e878","d4f7f1a7-990e-5bb1-b028-41cd115b75a3",
     "Glen I Johnston and Glenn I Johnston as a search-only variant; exact field, Michigan and earlier office-work searches",
     "The exact unshared field and all available name elements agree with the sole Glen I. Johnston in the Army comparison. The clerk code does not identify the employer, and the double-n spelling is not established.",
     "Check Box 379 and independent records for the named office, dates of employment and any intervening assignment.",
     "high_confidence","occupation_only_found","accepted","1941-12-16","105",171,"General office clerk"),
    (42,379,"ff273e24-d4f3-5f47-aa78-9d432c6a1ec0","e590e498-6dcd-5932-b578-a8f273526bf0",
     "Technical Sergeant Graham Johnston; exact field, namesake comparisons and earlier employment discovery",
     "The field agrees with an Army entry reading Graham T. Johnston Jr., whereas the printed index has no initial or suffix. A different Graham L. Johnston also appears in the Army file. No separate period evidence verifies the added elements and the 1941 civilian category is held.",
     "Read the signed middle name and suffix and corroborate a dated Army posting and earlier employment before accepting a role.",
     "probable","needs_identity_review","probable",None,None,None,None),
)


def ref(tag, **extra):
    return dict(source_key=P+tag, **extra)


def build():
    index, army, tech, codes = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 377–379",
             locator="Printed p. 234; additional shared-field index context on pp. 123 and 126"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; reviewed exact and shared fields"),
        dict(tech,key=P+"tech",access_date=DATE,locator="Physical pp. 44–46; distinguishes the Army-entry date from civilian occupation"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical pp. 171 and 304; general office clerk and student codes"),
    ]
    people,attempts,affiliations,claims,decisions=[],[],[],[],[]
    for row,box,pid,cid,query,note,step,identity,status,decision,day,code,pg,role in ROWS:
        action=f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,research_status=status,
                           next_action=action,archival_review_priority="medium" if role else "high",manual_review_required=True))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T07:04:00-05:00",completed_at=DATE+"T07:09:00-05:00",
                             query_text=f"Printed p. 234/{row}: {query}.",query_variant_type="army_and_original_index_review",
                             outcome="source_reviewed",sources_reviewed=4 if role else 2,
                             research_notes=note,rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
        if cid:
            decisions.append((cid,decision,note))
        if not role:
            continue
        student=code=="992"
        confidence,pub=("medium","publish_qualified") if student else ("high","published")
        timing=("This is an Army entry observation, not a start date for the activity. "+
                ("The relationship to OSS intake is not established." if student else
                 "The observation predates the creation of OSS; it does not establish that this was his immediate prior role."))
        key=P+f"affiliation-{row}"
        affiliations.append(dict(key=key,person_id=pid,role_title=role,relationship_type="student" if student else "unknown",
                                 start_date=day,date_precision="Army-entry observation, not an employment or enrollment start",
                                 pre_oss_temporal_basis="temporal_relation_uncertain" if student else "documented_prewar",
                                 identity_confidence=identity,claim_confidence=confidence,source_quality=A,
                                 publication_status=pub,research_notes=timing,**({} if student else {"occupation":role})))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,
                           claim_type="other_pre_oss_affiliation" if student else "occupation",
                           claim_text=f"The Army entry dated {day} records the civilian category: {role}.",
                           evidence_paraphrase="The wartime code list supplies the category; the digitized entry does not name an institution.",
                           identity_match_assessment=note,temporal_assessment=timing,match_notes=note,
                           claim_confidence=confidence,source_quality=A,publication_status=pub,
                           sources=[ref("index",support_type="context_only",locator_override=f"Printed p. 234/{row}, Box {box}"),
                                    ref("army",locator_override=f"Army entry dated {day}; protected field withheld"),
                                    ref("tech",support_type="context_only"),
                                    ref("codes",locator_override=f"Physical p. {pg}; civilian code {code}")]))
    return dict(bundle_version=P+"v1",reviewer=REV,sources=sources,person_updates=people,research_attempts=attempts,
                affiliations=affiliations,claims=claims),decisions


if __name__=="__main__":
    bundle,decisions=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        for cid,decision,note in decisions:
            writer.writerow(("candidate_match",cid,decision,note,REV,P+"v1"))
