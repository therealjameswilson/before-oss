"""Record the corroborated Geoffrey M. Jones military and student pathway."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import DATE

P = "b1145-p235-pathway-"
PID = "58d31540-f40d-5234-a9bd-5c91d9473fd5"
OUT = ROOT / "research/evidence-page235-pathway_batch-1145_2026-11-30.json"
MATCH = (
    "The index names Captain Geoffrey M. Jones. A 1945 Army-transmitted award names Captain Geoffrey "
    "Montgomery Talbot Jones, and a corresponding OSS routing form names Geoffrey M. T. Jones. "
    "The Princeton class memorial independently supplies that full name and his transition into OSS. "
    "The optional shortened-field Army comparison did not provide a link and is not the basis for identification."
)
ACTION = "Review Box 381 for dated 82nd Airborne and OSS transfer orders, exact grade progression, and any civilian employment separate from Princeton enrollment."


def build():
    index = dict(official()[0], key=P+"index", archival_identifier="RG 226, Entry A1-224, Box 381",
                 locator="Printed p. 235, row 39", access_date=DATE)
    award = dict(source(P+"award", "https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=95",
                        "Croix de Guerre award and OSS routing papers for Captain Geoffrey Montgomery Talbot Jones",
                        "U.S. Army and Office of Strategic Services; French Government award",
                        "National Archives, JFK Assassination Records Collection", "1945",
                        "Document 104-10165-10120, PDF leaves 95–97; Decision No. 679, May 1; OSS routing slip of July 7", A),
                 access_date=DATE, archival_identifier="104-10165-10120, leaves 95–97")
    paw = dict(source(P+"princeton", "https://www.princeton.edu/~paw/archive_new/PAW07-08/03-1024/memorials.html",
                      "Geoffrey Montgomery Talbot Jones ’42", "Princeton Class of 1942",
                      "Princeton Alumni Weekly", "2007-10-24",
                      "Memorial; opening paragraph and section on graduation, the 82nd Airborne, and the 1944 OSS transfer", B),
               access_date=DATE)
    affiliations, claims = [], []
    for key, name, role, relationship, start, end, immediate, precision, timing, summary in (
        ("82nd", "82nd Airborne Division", "Army officer (entered as second lieutenant)", "military_assignment",
         "1942", "1944", True, "Transfer and starting appointment stated to year precision",
         "The class memorial explicitly places him with the 82nd Airborne upon graduation and then records a 1944 transfer to OSS. Exact reporting or transfer days and interim promotions are not established.",
         "After Princeton, Jones entered service with the U.S. Army’s 82nd Airborne Division as a second lieutenant and transferred to OSS in 1944."),
        ("princeton-org", "Princeton University", "Student in politics", "student", None, "1942", False,
         "Class and graduation year; start date not established",
         "The 1942 class year and sequence of graduation, Army entry and OSS transfer establish earlier study. Student activity is not civilian employment.",
         "Jones studied politics at Princeton and graduated in the class of 1942 before entering Army service."),
    ):
        ak = P+key+"-affiliation"
        affiliations.append(dict(key=ak, person_id=PID, organization_key=P+key, organization_name_as_found=name,
                                 role_title=role, relationship_type=relationship, start_date=start, end_date=end,
                                 date_precision=precision, country="United States", immediate_pre_oss=immediate,
                                 last_civilian_pre_service=False, pre_oss_temporal_basis="explicit_immediate" if immediate else "documented_prewar",
                                 identity_confidence="high_confidence", claim_confidence="high", source_quality=B,
                                 publication_status="published", research_notes=timing))
        claims.append(dict(key=ak+"-claim", person_id=PID, affiliation_key=ak,
                           claim_type="immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
                           claim_text=summary, evidence_paraphrase=summary, identity_match_assessment=MATCH,
                           temporal_assessment=timing, match_notes=MATCH, claim_confidence="high", source_quality=B,
                           publication_status="published",
                           sources=[dict(source_key=P+"princeton"), dict(source_key=P+"award", support_type="context_only"),
                                    dict(source_key=P+"index", support_type="context_only")]))
    return dict(
        bundle_version=P+"v1", reviewer="Before OSS page 235 military pathway reviewer",
        sources=[index, award, paw],
        organizations=[
            dict(key=P+"82nd", organization_id="f0133687-d4bd-5cf5-ab49-d2b155920f3d",
                 canonical_name="82nd Airborne Division", historical_name="82nd Airborne Division",
                 aliases=["82nd Airborne"], organization_type="Army division", sector="military", country="United States",
                 normalization_notes="Existing canonical organization reused as a military assignment, not a civilian employer."),
            dict(key=P+"princeton-org", organization_id="ad6bb38c-850a-50e4-b092-d33163c93875",
                 canonical_name="Princeton University", historical_name="Princeton University",
                 organization_type="university", sector="academia_and_research", city="Princeton",
                 state_or_region="New Jersey", country="United States"),
        ],
        person_updates=[dict(person_id=PID, identity_status="high_confidence", identity_evidence=MATCH,
                             research_status="needs_temporal_review", next_action=ACTION, manual_review_required=True,
                             archival_review_priority="medium", name_variants=["Geoffrey Montgomery Talbot Jones", "Geoffrey M. T. Jones"])],
        research_attempts=[dict(key=P+"attempt", person_id=PID, source_adapter="manual_primary_source_review",
                                attempt_number=1, started_at=DATE+"T07:33:00-05:00", completed_at=DATE+"T07:47:00-05:00",
                                query_text="Printed p. 235/39: Geoffrey M Jones, Captain Geoffrey Jones and expanded full name; Army comparison, Princeton class memorial and official award and routing images.",
                                query_variant_type="military_transfer_and_student_review", outcome="source_reviewed",
                                sources_reviewed=4, research_notes=MATCH,
                                rejection_reasons="The postwar occupational history is not a pre-OSS employer. The secondary exact transfer day was not adopted in the absence of a transfer order.",
                                next_action=ACTION, research_agent_version=P+"v1")],
        affiliations=affiliations, claims=claims,
    )


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
