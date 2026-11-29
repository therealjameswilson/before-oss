"""Anthony N. Garvan's earlier Yale student affiliation, not employment."""
from __future__ import annotations

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

OUTPUT = ROOT / "research/evidence-page162-anthony-garvan-opening_batch-1072_2026-11-29.json"
PID = "7698da94-eaea-5d7e-b74c-2e7224fd264d"
P = "b1072-garvan-"
MATCH = ("The exact uncommon indexed surname, given name and N initial agree with Anthony Nicholas Brady Garvan's papers, "
         "which name his wartime OSS service and include a separately identified OSS file. The Smithsonian independently attests his Yale education.")
TIMING = ("The finding aid dates the Yale bachelor's degree to 1939 and master's to 1942 and places OSS service in 1943. "
          "These are degree dates, not exact dates of enrollment or of an immediate transfer. It describes his wartime presence at Yale as part of his OSS assignment.")


def build_bundle():
    index = dict(official_sources()[0], key=P + "index", access_date="2026-11-29",
                 locator="PDF p. 162 row 44, Box 263, Anthony N. Garvan",
                 archival_identifier="RG 226, Entry A1-224, Box 263", rights_notes="Protected identifiers withheld.")
    penn = source(P + "penn", "https://archives.upenn.edu/collections/finding-aid/upt50g244/",
                  "Anthony Nicholas Brady Garvan Papers", "University Archives and Records Center",
                  "University of Pennsylvania", None,
                  "UPT 50 G244, Biography; Yale 1939 and 1942 degrees and 1943 OSS service; Box 54 folder 12 and Box 45 folder 251", B)
    smithsonian = source(P + "smithsonian", "https://siarchives.si.edu/sites/default/files/pdfs/torch/Torch%201957/SIA_000371_1957_11.pdf",
                         "The Torch, November 1957", "Smithsonian Institution", "Smithsonian Institution Archives",
                         "1957-11", "Physical PDF p. 4, Curator of Civil History, Yale graduate", A)
    org = dict(key=P + "yale", organization_id="918dedde-f9d1-5db1-8304-5c218a06b9b5",
               canonical_name="Yale University", historical_name="Yale University", aliases=[],
               organization_type="university", sector="academia_and_research", city="New Haven",
               state_or_region="Connecticut", country="United States",
               normalization_notes="Student status remains separate from employment.")
    common = dict(person_id=PID, claim_confidence="high", source_quality=B, publication_status="published")
    aff = dict(common, key=P + "student", organization_key=org["key"], organization_name_as_found="Yale University",
               role_title="undergraduate and graduate student", relationship_type="student",
               date_precision="Bachelor's degree in 1939 and master's degree in 1942; terms unknown",
               city="New Haven", state_or_region="Connecticut", country="United States",
               pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
               research_notes=TIMING)
    claim = dict(common, key=P + "degrees", affiliation_key=aff["key"], claim_type="other_pre_oss_affiliation",
                 claim_text="Garvan earned his bachelor's degree in 1939 and master's degree in 1942 at Yale University, before his documented OSS service.",
                 evidence_paraphrase="Penn's finding aid dates both degrees to before the 1943 OSS enlistment and distinguishes a later wartime assignment at Yale.",
                 identity_match_assessment=MATCH, match_notes=MATCH, temporal_assessment=TIMING,
                 sources=[dict(source_key=P + "index", support_type="context_only"),
                          dict(source_key=P + "penn"), dict(source_key=P + "smithsonian", support_type="context_only")])
    action = "Compare NARA Box 263 with Penn's Military Service and OSS folders for a dated 1942–43 predecessor. Do not infer that student status or an OSS assignment on campus was Yale employment."
    return dict(bundle_version="batch-1072-garvan-opening-v1", reviewer="Before OSS page 162 records review",
                sources=[index, dict(penn, access_date="2026-11-29"), dict(smithsonian, access_date="2026-11-29")],
                organizations=[org], affiliations=[aff], claims=[claim],
                person_updates=[dict(person_id=PID, identity_status="high_confidence", identity_evidence=MATCH,
                                     name_variants=["Anthony Nicholas Brady Garvan", "Anthony N. B. Garvan"],
                                     research_status="requires_archival_review", manual_review_required=False,
                                     archival_review_priority="high", next_action=action)],
                research_attempts=[dict(key=P + "attempt", person_id=PID, source_adapter="manual_primary_source_review",
                                        query_text='"Anthony N Garvan" and "Anthony Nicholas Brady Garvan" with wartime OSS service and Yale, 1939–1943; checked university archives and Smithsonian publication.',
                                        query_variant_type="institutional_finding_aid_and_dated_education",
                                        started_at="2026-11-29T01:35:30-05:00", completed_at="2026-11-29T01:40:15-05:00",
                                        outcome="source_reviewed", sources_reviewed=3, candidate_sources_rejected=0,
                                        research_notes="Yale is a documented earlier affiliation, not employment. Later Bard teaching and Navy service are not assigned before OSS.",
                                        next_action=action, attempt_number=1, research_agent_version="before-oss-b1072-garvan-opening-v1")])


if __name__ == "__main__":
    result = build_bundle()
    EvidenceBundle.model_validate(result)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
