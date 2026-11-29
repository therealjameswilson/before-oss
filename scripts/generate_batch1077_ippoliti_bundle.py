"""Reuse the OSS board as direct evidence for a separate Box 363 filing."""
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1077_giannaris_bundle import BOARD, DATE, build_bundle as giannaris_bundle

PERSON = "2c424f8c-4801-50fa-ba72-890cdf7f2609"
P = "b1077-ippoliti-"
OUTPUT = ROOT / "research/evidence-page224-ippoliti-board_batch-1077_2026-11-29.json"
MATCH = ("The index and OSS board record agree on Andrew C. Ippoliti's name including the middle initial and a "
         "nonshared protected field. The board identifies his wartime grade as captain; the source index does not print a rank.")
TIMING = ("He entered the Army as an officer on August 18, 1942, and the board gives August 15, 1943 as the date he was assigned to OSS. "
          "The entry does not identify a preceding Army unit or a civilian employer.")
ACTION = "Check Box 363 and dated professional directories for a prior civilian employer and the original Army orders for a preceding unit."


def build_bundle():
    sources = [
        dict(official_sources()[0], key=P + "index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Box 363",
             locator="PDF p. 224 row 46, Andrew C. Ippoliti; no rank printed", rights_notes="Protected identifier withheld."),
        dict(source(P + "board", BOARD, "OSS board proceedings, May 1944", "Office of Strategic Services",
                    "Hoover Institution Library & Archives Digital Collections", "1944-05",
                    "Physical PDF p. 55, item L, Andrew C. Ippoliti; personnel entry only", A), access_date=DATE,
             archival_identifier="Hoover digital media item 331573"),
    ]
    common = dict(key=P + "army-posting", person_id=PERSON, claim_confidence="confirmed", source_quality=A,
                  publication_status="published")
    return dict(bundle_version="batch-1077-ippoliti-v1", reviewer="Before OSS board follow-through",
                sources=sources, organizations=[giannaris_bundle()["organizations"][1]],
                affiliations=[dict(common, organization_key="army", organization_name_as_found="Army",
                                   role_title="Army officer", relationship_type="military_assignment", start_date="1942-08-18",
                                   date_precision=TIMING, immediate_pre_oss=True, pre_oss_temporal_basis="explicit_immediate",
                                   identity_confidence="confirmed", research_notes=TIMING)],
                claims=[dict(common, affiliation_key=common["key"], claim_type="immediate_pre_oss_affiliation",
                             claim_text="Andrew C. Ippoliti was assigned to OSS from the U.S. Army on August 15, 1943.",
                             evidence_paraphrase="The OSS board records his entry into the U.S. Army as an officer in 1942 followed by his OSS assignment in 1943.",
                             temporal_assessment=TIMING, identity_match_assessment=MATCH, match_notes=MATCH,
                             sources=[dict(source_key=P + "board"), dict(source_key=P + "index", support_type="context_only")])],
                person_updates=[dict(person_id=PERSON, identity_status="confirmed", identity_evidence=MATCH,
                                     research_status="requires_archival_review", archival_review_priority="high",
                                     manual_review_required=False, next_action=ACTION)],
                research_attempts=[dict(key=P + "review", person_id=PERSON, source_adapter="manual_primary_source_review",
                                        query_text='"Andrew C. Ippoliti" with OSS, wartime Army officer, prewar occupation, and public compiled histories; check the boarding proceeding and index fields privately.',
                                        query_variant_type="oss_board_record_and_civilian_employer_discovery",
                                        started_at=DATE + "T03:18:15-05:00", completed_at=DATE + "T03:20:00-05:00",
                                        outcome="source_reviewed", sources_reviewed=3, candidate_sources_rejected=1,
                                        rejection_reasons="Wartime professional assignments establish no civilian employer, and unnamed occupational leads are not jobs.",
                                        research_notes=MATCH, next_action=ACTION, attempt_number=1,
                                        research_agent_version="before-oss-b1077-ippoliti-v1")])


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
