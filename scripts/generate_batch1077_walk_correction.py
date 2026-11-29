"""Retain a reproducible follow-up for the earlier erroneous 000 interpretation."""
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1077_page167_bundle import DATE, ROOT, sources as page_sources

PERSON = "fab5ef20-f001-5dea-ada9-27184f1b7f86"
OUTPUT = ROOT / "research/evidence-page488-walk-code-correction_batch-1077_2026-11-29.json"
NOTE = ("The accepted Army record carries 000. Visual examination of the numeric and alphabetical portions of "
        "the official Code No. 30 tables (physical pages 170 and 175) shows that architects are code 003. "
        "The date, preserved private match, and qualifying identity determination are unchanged. There is no remaining occupational evidence.")
ACTION = "Review the original Box 812 file or an independently dated workplace record without assuming the prior architecture interpretation."


def build_bundle():
    sources = [dict(s, key=f"b1077-walk-{n}", locator=loc) for n, s, loc in zip(
        ("index", "army", "tech", "codes"), page_sources()[:4], (
            "PDF p. 488, row 1, Box 812; existing Richard D. Walk index comparison",
            "Army entry dated December 11, 1942; occupation field 000; matched identifier withheld",
            "Physical PDF pp. 44–46; fixed-width civilian occupation field",
            "Code No. 30, physical pp. 170 and 175; visually verified numeric and alphabetical architect category 0-03",
        ), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Box 812")
    return dict(bundle_version="batch-1077-walk-correction-v1", reviewer="Before OSS corrections review", sources=sources,
                person_updates=[dict(person_id=PERSON, research_status="requires_archival_review",
                                     archival_review_priority="high", next_action=ACTION)],
                research_attempts=[dict(key="b1077-walk-occupation-correction", person_id=PERSON,
                                        source_adapter="manual_primary_source_review",
                                        query_text="Audit existing Army-entry architecture claims for the misread 000 category. Compare the accepted Army field with the scanned numerical and alphabetical tables.",
                                        query_variant_type="source_correction",
                                        started_at=DATE + "T03:27:15-05:00", completed_at=DATE + "T03:35:24-05:00",
                                        outcome="source_reviewed", sources_reviewed=4, candidate_sources_rejected=1,
                                        rejection_reasons=NOTE, research_notes=NOTE, next_action=ACTION, attempt_number=2,
                                        research_agent_version="before-oss-b1077-code-audit-v1")])


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
