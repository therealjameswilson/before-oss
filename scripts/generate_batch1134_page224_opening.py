"""Replay Howard Imbrey's date-checked first review on printed page 224."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source

DATE = "2026-11-30"
P = "b1134-p224-opening-"
PID = "85528f98-d229-51c5-9dcc-8caa853063bb"
CANDIDATE = "6eee66ac-2f2d-5a87-b9da-cdcee59d150b"
OUTPUT = ROOT / "research/evidence-page224-opening_batch-1134_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1134_page224_opening.csv"
REVIEWER = "Before OSS page 224 opening reviewer"
MATCH = (
    "The exact distinctive name and nonshared protected field match the official Army entry. "
    "The first-person interview gives the same September 1942 enlistment month as the Army record and explicitly describes OSS recruitment."
)


def build():
    index, army, _, _ = official()
    sources = [
        dict(index, key=P+"index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Box 362",
             locator="Printed p. 224, row 2"),
        dict(army, key=P+"army", access_date=DATE, locator="ASNEF.FIN.DAT, 4 September 1942 filing; protected field omitted"),
        dict(source(P+"oral", "https://tile.loc.gov/storage-services/service/mss/mfdip/2007/2007imb01/2007imb01.pdf",
                    "Interview with Howard Imbrey", "Howard Imbrey; interviewed by Charles Stuart Kennedy",
                    "Association for Diplomatic Studies and Training / Library of Congress", "2001-06-21",
                    "Physical pp. 8–11; University of North Carolina, Army Signal Corps, language study and OSS recruitment", B),
             access_date=DATE, archival_identifier="Library of Congress mfdipbib001371"),
        dict(source(P+"astp-name", "https://www.archives.gov/research/guide-fed-records/groups/160.html",
                    "Records of Headquarters Army Service Forces [ASF]", "National Archives and Records Administration",
                    "National Archives and Records Administration", None,
                    "Record Group 160, Army Specialized Training Program; validates historical program title only", A),
             access_date=DATE),
    ]
    organizations = [
        organization(P+"unc", "University of North Carolina at Chapel Hill", "university",
                     organization_id="9cc015ac-3491-56a3-aa28-f56963885d3c",
                     city="Chapel Hill", state_or_region="North Carolina",
                     normalization_notes="Existing canonical organization reused; the 1948 staff list establishes affiliation but not the relationship type."),
        dict(organization(P+"signal", "U.S. Army Signal Corps", "military branch", "military",
                          organization_id="c9b8be66-eb31-5474-b91a-69b2e08cabe2",
                          aliases=["United States Army Signal Corps","Army Signal Corps"],
                          normalization_notes="The historical branch name in the scholarly source is preserved. It is modeled as a military assignment, not a civilian employer."),
             historical_name="Army Signal Corps"),
        organization(P+"astp", "Army Specialized Training Program", "military training program", "military",
                     organization_id="fca60c0c-b288-54f2-b3a9-5ab0370f00eb",
                     normalization_notes="An Army training assignment, not a civilian employer or university affiliation unless separately documented."),
    ]
    rows = (
        ("unc", "University of North Carolina at Chapel Hill", "Undergraduate student", "student",
         "1939", "1942", "Attendance years recalled in firsthand interview", False, "Physical pp. 8–9",
         "Howard Imbrey attended the University of North Carolina at Chapel Hill from 1939 to 1942.",
         "Imbrey recalls attending Chapel Hill from 1939 to 1942 and leaving after his junior year to enter the Army.",
         "This was attendance before Army entry, without a degree or university employment inferred."),
        ("signal", "Signal Corps", "Signal Corps radio operator", "military_assignment",
         "1942-09-04", None, "Day Army entry recorded, not exact branch assignment date", False, "Physical p. 10",
         "Imbrey trained and served as a U.S. Army Signal Corps radio operator before his language course and OSS recruitment.",
         "Imbrey describes joining the Army, being sent to the Signal Corps and serving with an infantry organization as a radio operator.",
         "The Army data confirms the September 4 entry date; the exact date of assignment to the Signal Corps is not documented."),
        ("astp", "ASTP", "Army language trainee in Hindustani", "military_assignment",
         None, None, "Sequence explicit in the interview; exact course and recruitment dates unknown", True, "Physical pp. 10–11",
         "Imbrey recalled that OSS recruited him after his Army language course in Hindustani.",
         "He places OSS recruitment after his Army language training. NARA identifies the formal name of the program to which he applied.",
         "The interview identifies the training pathway, not a civilian employer. It does not establish a campus, exact date, or independent Indian Army transfer order."),
    )
    affiliations, claims = [], []
    for key, found, role, kind, start, end, precision, immediate, pages, statement, evidence, timing in rows:
        affiliations.append(dict(
            key=P+key, person_id=PID, organization_key=P+key, organization_name_as_found=found,
            relationship_type=kind, role_title=role, start_date=start, end_date=end, date_precision=precision,
            immediate_pre_oss=immediate, last_civilian_pre_service=False,
            pre_oss_temporal_basis="explicit_immediate" if immediate else "documented_prewar",
            identity_confidence="confirmed", claim_confidence="high", source_quality=B,
            publication_status="published", research_notes=timing,
        ))
        refs = [
            dict(source_key=P+"index", support_type="context_only"),
            dict(source_key=P+"army", support_type="context_only" if key!="signal" else "supports"),
            dict(source_key=P+"oral", locator_override=pages),
        ]
        if immediate:
            refs.append(dict(source_key=P+"astp-name", support_type="context_only"))
        claims.append(dict(
            key=P+key+"-claim", person_id=PID, affiliation_key=P+key, claim_confidence="high", source_quality=B,
            claim_type="immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
            publication_status="published", claim_text=statement, evidence_paraphrase=evidence,
            identity_match_assessment=MATCH, match_notes=MATCH, temporal_assessment=timing, sources=refs,
        ))
    action = "Review Box 362 for the signed OSS recruitment order and date, any documented civilian employment, and the exact school or unit handling the Army language course."
    updates = [dict(person_id=PID, identity_status="confirmed", identity_evidence=MATCH,
                    research_status="needs_temporal_review", archival_review_priority="medium",
                    manual_review_required=True, next_action=action)]
    attempts = [dict(
        key=P+"attempt", person_id=PID, source_adapter="manual_primary_source_review", attempt_number=1,
        started_at=DATE+"T04:00:00-05:00", completed_at=DATE+"T04:05:00-05:00",
        query_text="Printed page 224/2: Howard Imbrey; protected Army comparison, ADST oral history, Chapel Hill and pre-OSS Army training.",
        query_variant_type="firsthand_and_official_entry_chronology", outcome="source_reviewed", sources_reviewed=4,
        research_notes="Documented college attendance and earlier military posts, then recruitment out of Army language study.",
        rejection_reasons="The Cuba import/export work in the interview follows the war. The education and Army course are not employers.",
        next_action=action, research_agent_version=P+"v1",
    )]
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=sources,organizations=organizations,
                affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts)


if __name__ == "__main__":
    data = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer = csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerow(("candidate_match",CANDIDATE,"accepted",MATCH,REVIEWER,P+"v1"))
