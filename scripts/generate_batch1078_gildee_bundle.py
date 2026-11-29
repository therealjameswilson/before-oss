"""Wartime confirmation for Gildee without backdating a postwar commission."""
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1078_gilboy_bundle import C, DATE

P = "b1078-gildee-"
PERSON = "08657dde-477e-5a53-9ef7-f125501dda11"
OUTPUT = ROOT / "research/evidence-page168-gildee-opening_batch-1078_2026-11-29.json"
MATCH = ("The printed name, both initials, Junior suffix and major grade match the September 1945 newspaper caption. "
         "Reynolds's archival history independently identifies Major John J. Gildee with the OSS in August 1945.")
TIMING = ("These sources show wartime OSS service, not an earlier unit, civilian employer, or the date of joining. "
          "The 1946 and 1949 records concern later Army appointments and cannot establish a pre-OSS assignment.")
ACTION = ("Request Box 272 and the original Army appointment and assignment records. Compare the British catalog lead with the American file and look for a dated pre-OSS employer.")


def build_bundle():
    sources = [dict(official_sources()[0], key=P + "index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Box 272",
                    locator="PDF p. 168 row 46, John J. Gildee, Jr., Maj; original name and rank checked",
                    rights_notes="Protected identifier withheld.")]
    sources.extend(dict(source(P + k, *params), access_date=DATE) for k, *params in (
        ("iowan", "https://dailyiowan.lib.uiowa.edu/DI/1945/di1945-09-12.pdf", "The Daily Iowan, September 12, 1945",
         None, "Daily Iowan; University of Iowa Libraries", "1945-09-12",
         "Photograph caption identifying Major John J. Gildee Jr. and wartime OSS service in Thailand", C),
        ("reynolds", "https://assets.cambridge.org/97805218/36012/frontmatter/9780521836012_frontmatter.pdf",
         "Thailand’s Secret War: The Free Thai, OSS, and SOE During World War II", "E. Bruce Reynolds", "Cambridge University Press",
         "2004", "List of illustrations; August 1945 decoration photograph identifying Major John J. Gildee", C),
    ))
    return dict(bundle_version="batch-1078-gildee-v1", reviewer="Before OSS page 168 opening review", sources=sources,
                claims=[dict(key=P + "wartime-identity", person_id=PERSON, claim_type="identity",
                             claim_text="Contemporary reporting and the historical photograph identify Major John J. Gildee Jr. with wartime OSS service.",
                             evidence_paraphrase="The newspaper caption combines exact initials, suffix and wartime rank. Reynolds identifies him in a photograph dated August 1945.",
                             identity_match_assessment=MATCH, match_notes=MATCH, temporal_assessment=TIMING, source_quality=C,
                             claim_confidence="high", publication_status="published",
                             sources=[dict(source_key=P + "index", support_type="context_only"), dict(source_key=P + "iowan"),
                                      dict(source_key=P + "reynolds")])],
                person_updates=[dict(person_id=PERSON, identity_status="high_confidence", identity_evidence=MATCH,
                                     research_status="requires_archival_review", archival_review_priority="high",
                                     manual_review_required=False, next_action=ACTION)],
                research_attempts=[dict(key=P + "review", person_id=PERSON, source_adapter="manual_primary_source_review",
                                        query_text='"John J. Gildee Jr.", "John Joseph Gildee" with OSS, Army commission, 1940–43 work, 1945 newspaper and wartime scholarly archives.',
                                        query_variant_type="wartime_identity_and_predecessor_review",
                                        started_at=DATE + "T03:41:40-05:00", completed_at=DATE + "T03:43:38-05:00",
                                        outcome="source_reviewed", sources_reviewed=5, candidate_sources_rejected=2,
                                        rejection_reasons=TIMING, research_notes=MATCH, next_action=ACTION, attempt_number=1,
                                        research_agent_version="before-oss-b1078-gildee-v1")])


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
