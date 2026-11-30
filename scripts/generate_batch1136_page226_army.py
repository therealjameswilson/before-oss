"""Save nine case-level page 226 Army crosswalk decisions without protected identifiers."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT

DATE = "2026-11-30"
P = "b1136-p226-army-"
OUTPUT = ROOT / "research/evidence-page226-army_batch-1136_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1136_page226_army.csv"
REVIEWER = "Before OSS page 226 Army comparison reviewer"
MATCH = "Available name elements and the nonshared protected field agree with the dated official Army entry."
ROWS = (
    (3,365,"d4f0c544-ef12-5c92-a3c0-e0c89621b157","1b65861c-a3fc-5a57-992c-970efd1164e0","1942-11-28","992",304,
     "Student", "The amended field records student status, not a school, exact dates, employer, or direct predecessor. "
     "The Morris Israel entry has a different protected field and different Army date; M. Larry Israel has no corroborating field."),
    (4,365,"e9208a1f-1e6b-5922-bae8-63214b62fe12","8c484f91-1583-55c8-b70b-9dd47a5b49fd","1942-11-25","134",171,
     "Shipping or receiving clerk", "The general code identifies no employer. The separately numbered and separately dated Moe L Israel is not merged; the unnumbered M. Larry Israel remains unlinked."),
    (6,365,"54e57449-ba7e-51a7-b292-80a01c926069","452c15c0-74b8-5b2f-b65e-ed34e20c46e1","1942-09-11","497",174,
     "Electrician", "The recorded civilian group does not name a workplace. The apparent clipping of the second given name is preserved."),
    (9,365,"15d43528-eb2c-5767-bb1c-8046d0f3573d","220c7a1b-318c-5071-8799-90c5aa3178a9","1943-02-20","681",174,
     "Semiskilled molding work", "The code identifies the occupational group, not a foundry or employer. The nearby unnumbered George Ivankovic entry is not linked by this evidence."),
    (30,366,"3a26716b-82b8-5b17-840f-29f5b6945a80","6d70af1b-1e69-5581-b1b6-ab6a96d0655b","1942-02-24","718",174,
     "Semiskilled dyer", "The code specifies a dyeing occupation without a named employer or exact product."),
    (31,366,"356e6a78-2cce-5ff6-a818-d9cacf3a8466","20a62eef-d243-5cd9-8519-cf476398ed28","1943-09-06","525",174,
     "Carpenter", "The group names no employer, and the wartime entry does not itself establish the sequence relative to OSS."),
    (33,366,"43113ce1-801c-5869-95eb-2f94736f65c5","891b1d8d-6e20-53c0-9c96-e39757f69102","1942-01-27","118",171,
     None, "The name elements align, but the index's protected field is shared by another printed entry. "
     "Do not apply this occupation to either row or infer which index assignment is correct without the files."),
    (38,366,"a35b026b-714a-5f3d-bbd7-c7fe7be73365","448da0f4-3e37-588b-80d1-22962111ba37","1942-05-04","457",173,
     "Skilled work in rubber-products production", "The code indicates an industry and skill group, not a specific trade, product, or factory."),
    (39,366,"0ba8bc69-74fd-5e2a-ba75-bd96c3444ebb","c70f4dd1-6336-51b8-ae42-6639a02a5c22","1943-03-02","170",171,
     "Sales clerk", "The general code identifies no retailer or product, and the relation to OSS intake is unconfirmed."),
)


def build():
    index, army, _, codes = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 365–366",
             locator="Printed p. 226; row and box supplied with claim"),
        dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT; pinned page 226 exact field comparisons"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical pp. 171, 173, 174 and 304; period civilian codes"),
    ]
    people, attempts, affiliations, claims, decisions = [], [], [], [], []
    for row,box,pid,cid,day,code,page,role,limit in ROWS:
        student = code == "992"
        identity = "high_confidence" if role else "ambiguous"
        match = MATCH if role else limit
        status = "needs_identity_review" if not role else "needs_temporal_review" if student else "occupation_only_found"
        focus = ("the shared protected field and both indexed names" if not role else
                 "the named school and OSS entry date" if student else "a named workplace and the OSS entry date")
        action = f"Review Box {box} for {focus}."
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=match,research_status=status,
                           next_action=action,manual_review_required=True,archival_review_priority="medium" if role else "high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T04:35:00-05:00",completed_at=DATE+"T04:42:00-05:00",
                             query_text=f"Printed p. 226/{row}, Box {box}; official Army field and period civilian category.",
                             query_variant_type="protected_field_and_dated_civilian_code",outcome="source_reviewed",
                             sources_reviewed=3,research_notes=f"Army observation {day}, civilian code {code}. {limit}",
                             rejection_reasons=limit,next_action=action,research_agent_version=P+"v1"))
        decisions.append((cid,"accepted" if role else "conflicting",limit if not role else match+" "+limit))
        if not role:
            continue
        earlier = day < "1942-06-13"
        confidence = "high" if earlier else "medium"
        pub = "published" if earlier else "publish_qualified"
        date_note = ("This is the student-status field at Army entry, not the beginning of school." if student else
                     "This is the civilian occupation field at Army entry, not an employment interval.")
        timing = date_note+" "+limit+(" The relationship to OSS intake is not established." if not earlier else "")
        key=P+f"coded-{row}"
        affiliation = dict(key=key,person_id=pid,role_title=role,relationship_type="student" if student else "unknown",
                           start_date=day,date_precision="Army entry day only; not the start of the role",
                           pre_oss_temporal_basis="documented_prewar" if earlier else "temporal_relation_uncertain",
                           identity_confidence=identity,claim_confidence=confidence,source_quality=A,
                           publication_status=pub,research_notes=timing)
        if not student:
            affiliation["occupation"] = role
        affiliations.append(affiliation)
        refs = [dict(source_key=P+"index",locator_override=f"Printed p. 226/{row}, Box {box}",support_type="context_only"),
                dict(source_key=P+"army",locator_override=f"Army entry dated {day}; protected field omitted"),
                dict(source_key=P+"codes",locator_override=f"Physical p. {page}, code {code}")]
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,
                           claim_type="other_pre_oss_affiliation" if student else "occupation",
                           claim_text=f"The Army entry dated {day} records the civilian category: {role}.",
                           evidence_paraphrase=f"The dated official Army entry gives code {code}; the period codebook defines the category.",
                           identity_match_assessment=match,temporal_assessment=timing,match_notes=match,claim_confidence=confidence,
                           source_quality=A,publication_status=pub,sources=refs))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=sources,affiliations=affiliations,claims=claims,
                person_updates=people,research_attempts=attempts),decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer = csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,P+"v1") for cid,decision,note in decisions)
