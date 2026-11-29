"""Resolve the clipped Garnons-Willia row without replacing the transcription."""
from __future__ import annotations

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT, source

OUTPUT = ROOT / "research/evidence-page162-garnons-williams-opening_batch-1072_2026-11-29.json"
PID = "dbac4e75-8bb7-512d-8a52-598e39fcdc6b"
P = "b1072-garnons-"
C = "C_reputable_contemporary_or_scholarly"
INDEX_LOCATOR = "PDF p. 162, row 28, Box 262; clipped surname Garnons-Willia; rank Capt"
MATCH = ("The printed G. A. initials and clipped surname agree with the rare full name Gerald Aylmer Garnons-Williams in the official Gazette. "
         "Aldrich identifies G. A. Garnons-Williams as a Royal Navy captain in Allied command, matching the indexed rank. "
         "A cited 1945 memorandum associates that office and surname with this OSS record group.")


def ref(slug, context=False):
    return dict(source_key=P + slug, support_type="context_only" if context else "supports")


def build_bundle():
    sources = [dict(official_sources()[0], key=P + "index", locator=INDEX_LOCATOR,
                    archival_identifier="RG 226, Entry A1-224, Box 262", access_date="2026-11-29",
                    rights_notes="Preserve the original field clipping; protected identifiers withheld.")]
    records = [
        ("gazette", "https://www.thegazette.co.uk/London/issue/33436/page/7205/data.pdf",
         "The London Gazette, 6 November 1928", "The London Gazette", "The London Gazette",
         "1928-11-06", "Issue 33436, printed p. 7205; list of officers granted permission to wear foreign decorations", A),
        ("aldrich", "https://warwick.ac.uk/fac/soc/pais/people/aldrich/publications/mas.sis.pdf",
         "Britain's Secret Intelligence Service in Asia during the Second World War",
         "Richard J. Aldrich", "Modern Asian Studies, Cambridge University Press", "1998-02",
         "Vol. 32, no. 1, printed p. 196; mid-1944 identification of Capt. G. A. Garnons-Williams, Royal Navy", C),
        ("rust", "https://www.cia.gov/resources/csi/static/Transitioning-into-CIA.pdf",
         "Transitioning into CIA: The Strategic Services Unit in Indonesia",
         "William J. Rust", "Studies in Intelligence, Center for the Study of Intelligence", "2016",
         "Endnote 22 cites a Garnons-Williams memorandum dated September 22, 1945, NARA RG 226, Entry A1 110, Box 28", C),
    ]
    sources.extend(dict(source(P + slug, *data), access_date="2026-11-29") for slug, *data in records)
    navy = dict(key=P + "navy", organization_id="352be442-be20-5f8b-9560-29ec23d1a1f3",
                canonical_name="Royal Navy", historical_name="Royal Navy", aliases=["RN", "British Royal Navy"],
                organization_type="armed service", sector="military", country="United Kingdom",
                normalization_notes="Royal Navy service is a military assignment, never a civilian employer.")
    role_timing = "The official notice establishes Royal Navy service by November 1928. It does not give his posting, the beginning of service or the date of a later appointment."
    role = dict(key=P + "commander", person_id=PID, organization_key=P + "navy",
                organization_name_as_found="R.N.", role_title="Royal Navy commander",
                relationship_type="military_assignment", date_precision="Official notice dated November 6, 1928",
                country="United Kingdom", identity_confidence="high_confidence",
                claim_confidence="high", source_quality=A, publication_status="published",
                pre_oss_temporal_basis="documented_prewar", research_notes=role_timing)
    common = dict(person_id=PID, identity_match_assessment=MATCH, match_notes=MATCH,
                  claim_confidence="high", publication_status="published")
    claims = [
        dict(common, key=P + "naval-role", affiliation_key=role["key"], claim_type="other_pre_oss_affiliation",
             claim_text="Gerald Aylmer Garnons-Williams was a commander in the Royal Navy by November 1928.",
             evidence_paraphrase="The Gazette identifies him by full name, Royal Navy rank and service.",
             temporal_assessment=role_timing, source_quality=A, sources=[ref("index", True), ref("gazette"), ref("aldrich", True)]),
        dict(common, key=P + "identity", claim_type="identity",
             claim_text="The clipped name and rank match Captain G. A. Garnons-Williams of the Royal Navy, head of the Allied Priorities Division by mid-1944.",
             evidence_paraphrase="Aldrich gives the initials, rank, service and Allied assignment. Rust's endnote cites a 1945 memorandum in RG 226 by the same surname.",
             temporal_assessment="This is evidence of wartime Allied contact and command, not a pre-OSS appointment or evidence that he joined OSS.",
             source_quality=C, sources=[ref("index", True), ref("gazette", True), ref("aldrich"), ref("rust", True)]),
    ]
    action = ("Compare the Box 262 personnel filing with the 1945 memorandum in Entry A1 110, Box 28. Identify the last Royal Navy or other Allied posting before contact if dated; do not presume an OSS transfer.")
    return dict(bundle_version="batch-1072-opening-v1", reviewer="Before OSS page 162 records review",
                sources=sources, organizations=[navy], affiliations=[role], claims=claims,
                person_updates=[dict(person_id=PID, identity_status="high_confidence", identity_evidence=MATCH,
                                     personnel_category="commissioned_naval_officer", commissioned_officer=True,
                                     allied_or_foreign_personnel=True,
                                     name_variants=["Gerald Aylmer Garnons-Williams", "G. A. Garnons-Williams"],
                                     research_status="requires_archival_review", archival_review_priority="high",
                                     manual_review_required=False, next_action=action)],
                research_attempts=[dict(key=P + "attempt", person_id=PID, source_adapter="manual_primary_source_review",
                                        query_text='"Garnons-Williams" and "Gerald Aylmer Garnons-Williams" with captain, Royal Navy, OSS and Gazette; reviewed official issue and studies citing wartime Allied records.',
                                        query_variant_type="clipped_surname_and_allied_archival_disambiguation",
                                        started_at="2026-11-29T01:35:30-05:00", completed_at="2026-11-29T01:38:50-05:00",
                                        outcome="source_reviewed", sources_reviewed=4, candidate_sources_rejected=0,
                                        research_notes="One narrative uses inconsistent middle initials; the archival study, Gazette and index align. Earlier Royal Navy service established without treating Allied liaison as OSS employment.",
                                        next_action=action, attempt_number=1, research_agent_version="before-oss-b1072-opening-v1")])


if __name__ == "__main__":
    result = build_bundle()
    EvidenceBundle.model_validate(result)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
