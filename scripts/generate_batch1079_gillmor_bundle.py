"""Document Daniel S. Gillmor's magazine role separately from a COI-era letter."""
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1078_gilboy_bundle import C, DATE

P = "b1079-gillmor-"
PERSON = "38dc4c62-0386-5420-992b-5727ff444e80"
OUTPUT = ROOT / "research/evidence-page169-gillmor-opening_batch-1079_2026-11-29.json"
MATCH = ("The rare exact full name and middle initial agree on the original index, the contemporary magazine report, "
         "and a dated piece of intelligence correspondence cited with its NARA locator in Willmetts's archival study.")
ACTION = ("Request Box 273 and the February 1942 letter in RG 226, entry 144, box 49, folder 374. "
          "Look for the letterhead, formal appointment and effective transfer dates before labeling the COI work an employer or immediate predecessor.")


def build_bundle():
    sources = [dict(official_sources()[0], key=P + "index", access_date=DATE, locator="PDF p. 169, row 32; Daniel S. Gillmor",
                    archival_identifier="RG 226, Entry A1-224, Box 273")]
    sources.extend(dict(source(P + slug, *args), access_date=DATE) for slug, *args in (
        ("voice", "https://archive.ilwu.org/wp-content/uploads/2015/04/19401102.pdf",
         "Voice of the Federation, November 2, 1940", None, "Voice of the Federation; International Longshore and Warehouse Union Archive",
         "1940-11-02", "Printed p. 2, lower right column, New Publication from Friday Magazine", C),
        ("willmetts", "https://perspectivia.net/servlets/MCRFileNodeServlet/pnet_derivate_00006751/cultures_of_intelligence.pdf",
         "Ways of Seeing War: Hollywood, the OSS, and the Logistics of Perception", "Simon Willmetts",
         "Oxford University Press; open edition hosted by Perspectivia.net", "2020",
         "Chapter section on the COI Pictorial Records Section, note 38: Daniel S. Gillmor to Atherton Richards, 21 February 1942; RG 226/144/49/374. Original letter not inspected.", C),
    ))
    timing = ("The 1940 report names his publisher role. The 1942 letter predates the formal OSS but does not date his departure from "
              "Friday or establish the terms of his work with COI. The last-civilian and immediate-predecessor classifications are withheld.")
    job = P + "friday"
    return dict(bundle_version="batch-1079-gillmor-v1", reviewer="Before OSS page 169 opening review",
                organizations=[dict(key="friday", canonical_name="Friday Magazine", historical_name="Friday Magazine", aliases=["Friday"],
                                    organization_type="magazine", sector="journalism_and_media", country="United States",
                                    normalization_notes="The publication is named as in the 1940 report. No manuscript evidence establishes a separate corporate payroll entity.")],
                sources=sources,
                affiliations=[dict(key=job, person_id=PERSON, organization_key="friday", organization_name_as_found="Friday Magazine",
                                   relationship_type="employment", employer_name_status="named", role_title="publisher",
                                   date_precision="Attested November 1940; term and mode of appointment not specified",
                                   pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                                   claim_confidence="high", source_quality=C, publication_status="published", research_notes=timing)],
                claims=[
                    dict(key=job, person_id=PERSON, affiliation_key=job, claim_type="other_pre_oss_affiliation",
                         claim_text="Daniel S. Gillmor was identified as publisher of Friday Magazine in November 1940.",
                         evidence_paraphrase="Reporting on a forthcoming publication, the union newspaper explicitly names Gillmor as publisher of Friday Magazine.",
                         identity_match_assessment=MATCH, temporal_assessment=timing, source_quality=C, claim_confidence="high",
                         publication_status="published", match_notes=MATCH,
                         sources=[dict(source_key=P + "index", support_type="context_only"), dict(source_key=P + "voice"),
                                  dict(source_key=P + "willmetts", support_type="context_only")]),
                    dict(key=P + "letter", person_id=PERSON, claim_type="identity",
                         claim_text="An archival study cites a February 1942 letter by Daniel S. Gillmor concerning the wartime pictorial-records effort.",
                         evidence_paraphrase="Willmetts cites the dated Gillmor-to-Richards letter in records of the OSS and its predecessor in his account of the COI section.",
                         identity_match_assessment=MATCH, temporal_assessment=timing, source_quality=C, claim_confidence="medium",
                         publication_status="publish_qualified", match_notes=MATCH,
                         sources=[dict(source_key=P + "index", support_type="context_only"), dict(source_key=P + "willmetts")])],
                person_updates=[dict(person_id=PERSON, identity_status="high_confidence", identity_evidence=MATCH,
                                     research_status="documented_prewar_employer_found", manual_review_required=False,
                                     archival_review_priority="high", next_action=ACTION)],
                research_attempts=[dict(key=P + "review", person_id=PERSON, source_adapter="manual_primary_source_review",
                                        query_text='"Daniel S. Gillmor" and "Dan Gillmor" with OSS, Office of the Coordinator of Information, Atherton Richards, Friday publisher, and 1940–42 publications.',
                                        query_variant_type="archival_correspondence_and_contemporary_employer",
                                        started_at=DATE + "T04:05:55-05:00", completed_at=DATE + "T04:08:17-05:00",
                                        outcome="source_reviewed", sources_reviewed=4, candidate_sources_rejected=1,
                                        rejection_reasons="The Federated Press biographical file is a research pointer only; inclusion does not prove employment there.",
                                        research_notes=MATCH, next_action=ACTION, attempt_number=1, research_agent_version="before-oss-b1079-gillmor-v1")])


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
