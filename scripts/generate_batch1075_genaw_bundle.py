"""The Port Huron directory documents Gerald Genaw's earlier student status."""
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT, source

OUTPUT = ROOT / "research/evidence-page165-genaw_batch-1075_2026-11-29.json"
GENAW = "e5235712-5c26-5707-ac6c-d60246a98260"
C = "C_reputable_contemporary_or_scholarly"
MATCH = ("The rare surname and exact Gerald L. name agree across the OSS index, the contemporary Port Huron directory, and the obituary. "
         "The obituary independently identifies wartime OSS service and the same Port Huron locality.")
TIMING = ("The 1940–41 directory predates OSS and confirms student status in that issue, not the year of graduation or a continuous period of study. "
          "The school is unnamed. Port Huron Paper Company work is explicitly dated from 1946 and is not included.")
ACTION = "Review Box 266 and local school registers for the specific school, any later civilian job, and the immediate OSS predecessor."


def build_bundle():
    sources = [dict(official_sources()[0], key="genaw-index", access_date="2026-11-29",
                    archival_identifier="RG 226, Entry A1-224, Box 266",
                    locator="PDF p. 165, row 5, Gerald L. Genaw, T-4; name and rank visually checked",
                    rights_notes="Protected identifier withheld.")]
    sources.extend(dict(source(*args), access_date="2026-11-29") for args in (
        ("genaw-directory", "https://stclaircountylibrary.org/content/download/3401/41491/version/1/file/PortHuronCityDirectory1940-1941_Part2Compressed.pdf",
         "Port Huron City Directory, 1940–1941", None, "St. Clair County Library digitized city directories", "1940–1941",
         "Printed p. 109, alphabetical listing of Gerald L. Genaw; private address not reproduced", C),
        ("genaw-obit", "https://www.dignitymemorial.com/obituaries/san-antonio-tx/gerald-genaw-sr-12170805",
         "Gerald L. Genaw, Sr.", "Porter Loring Mortuary", "Dignity Memorial", "2012",
         "First four paragraphs; Port Huron upbringing, wartime OSS service and postwar employer", C),
    ))
    common = dict(key="b1075-genaw-student", person_id=GENAW, source_quality=C, claim_confidence="high", publication_status="published")
    return dict(bundle_version="batch-1075-genaw-v1", reviewer="Before OSS page 165 records review", sources=sources,
                affiliations=[dict(common, role_title="student, institution not identified", relationship_type="student",
                                   date_precision="Listed in the 1940–41 directory; school and enrollment dates unknown",
                                   city="Port Huron", state_or_region="Michigan", country="United States", pre_oss_temporal_basis="documented_prewar",
                                   identity_confidence="high_confidence", research_notes=TIMING)],
                claims=[dict(common, affiliation_key=common["key"], claim_type="other_pre_oss_affiliation",
                             claim_text="The 1940–41 Port Huron city directory lists Gerald L. Genaw as a student before his OSS service.",
                             evidence_paraphrase="The alphabetical city directory gives Gerald L. Genaw's status as student, without a school name. The obituary identifies the Michigan hometown and Army OSS service.",
                             identity_match_assessment=MATCH, temporal_assessment=TIMING, match_notes=MATCH,
                             sources=[dict(source_key="genaw-index", support_type="context_only"), dict(source_key="genaw-directory"), dict(source_key="genaw-obit")])],
                person_updates=[dict(person_id=GENAW, identity_status="high_confidence", identity_evidence=MATCH,
                                     name_variants=["Gerald L. Genaw Sr."], research_status="requires_archival_review",
                                     archival_review_priority="high", manual_review_required=False, next_action=ACTION)],
                research_attempts=[dict(key="b1075-genaw-review", person_id=GENAW, source_adapter="manual_primary_source_review",
                                        query_text='"Gerald L. Genaw" and "Gerald Genaw" with OSS, WWII, Port Huron, high school, 1940 city directory, and employment.',
                                        query_variant_type="dated_city_directory_and_identity_research", started_at="2026-11-29T02:37:35-05:00",
                                        completed_at="2026-11-29T02:39:10-05:00", outcome="source_reviewed", sources_reviewed=4,
                                        candidate_sources_rejected=1, rejection_reasons="The obituary states that the known paper-company job began in 1946, after the war.",
                                        research_notes=TIMING, next_action=ACTION, attempt_number=1, research_agent_version="before-oss-b1075-genaw-v1")])


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
