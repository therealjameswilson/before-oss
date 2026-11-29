"""Reproduce the identifier-matched OSS board evidence for John Giannaris."""
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

DATE = "2026-11-29"
P = "b1077-giannaris-"
PERSON = "92c99274-c85c-5b0a-aec1-7ad959912b34"
OUTPUT = ROOT / "research/evidence-page167-giannaris_batch-1077_2026-11-29.json"
BOARD = "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full"
NPS = "https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm"
MATCH = ("The original index name and a nonshared protected identifier agree with the May 1944 OSS board entry. "
         "The NPS history corroborates John Giannaris's wartime OSS service and lieutenant grade.")
ACTION = ("Consult Box 270 and contemporary company directories or personnel files for the store, job title and employment dates. "
          "Check original Army orders before naming a particular immediate pre-OSS unit.")


def build_bundle():
    sources = [
        dict(official_sources()[0], key=P + "index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Box 270",
             locator="PDF p. 167 row 25; John Giannaris, Lt", rights_notes="Protected identifier withheld."),
        dict(source(P + "board", BOARD, "OSS board proceedings, May 1944", "Office of Strategic Services",
                    "Hoover Institution Library & Archives Digital Collections", "1944-05",
                    "Physical PDF p. 58 (printed p. 60), item LXV, 2nd Lieutenant John Giannaris; identifier withheld", A),
             access_date=DATE, archival_identifier="Hoover digital media item 331573"),
        dict(source(P + "nps", NPS, "OSS in Action: The Mediterranean and European Theaters", "John Whiteclay Chambers II",
                    "National Park Service", None, "Greece section, Greek operational groups and Lt. John Giannaris", B), access_date=DATE),
    ]
    orgs = [
        dict(key="ward", canonical_name="Montgomery Ward", historical_name="Montgomery Ward", organization_type="retail and mail-order company",
             sector="business_and_industry", country="United States", normalization_notes="The OSS record uses Montgomery Ward; the branch and job title are not supplied."),
        dict(key="army", organization_id="28a26f92-78af-5a1a-9c09-a843eb5975b4", canonical_name="United States Army",
             historical_name="U.S. Army", aliases=["Army", "Army Airborne"], organization_type="military service", sector="military",
             country="United States", normalization_notes="Existing primary Army organization reused; Army Airborne and paratrooper wording remains on the individual affiliations."),
    ]
    affiliations, claims = [], []
    for slug, kind, org, wording, role, start, end, basis, timing, label, description, immediate in (
        ("ward", "employment", "ward", "Montgomery Ward", None, None, None, "documented_prewar",
         "The board describes it as civilian work before his wartime Army and OSS career. It does not give employment dates or explicitly state that this was his final civilian job.",
         "John Giannaris worked for Montgomery Ward in civilian life before OSS.",
         "The officer's May 1944 board entry explicitly names Montgomery Ward. It does not state what he did there or at which location.", False),
        ("army", "military_assignment", "army", "Army", "infantry officer; commissioned through Officer Candidate School",
         "1942-11-24", None, "explicit_immediate",
         "The board gives Army entry on November 24, 1942, commission in July 1943, and OSS assignment in September 1943. The last specific Army unit before assignment is not established by this record.",
         "John Giannaris was assigned to OSS from the U.S. Army in September 1943.",
         "The board puts Army enlistment and commissioning before the September OSS assignment, without naming the last Army unit.", True),
    ):
        common = dict(key=P + slug, person_id=PERSON, claim_confidence="confirmed", source_quality=A, publication_status="published")
        affiliations.append(dict(common, organization_key=org, organization_name_as_found=wording, role_title=role,
                                 relationship_type=kind, start_date=start, end_date=end, date_precision=timing,
                                 employer_name_status="named" if kind == "employment" else None, immediate_pre_oss=immediate,
                                 pre_oss_temporal_basis=basis, identity_confidence="confirmed", research_notes=timing))
        claims.append(dict(common, affiliation_key=P + slug,
                           claim_type="immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
                           claim_text=label, evidence_paraphrase=description, identity_match_assessment=MATCH,
                           temporal_assessment=timing, match_notes=MATCH,
                           sources=[dict(source_key=P + "board"), dict(source_key=P + "index", support_type="context_only"),
                                    dict(source_key=P + "nps", support_type="context_only")]))
    return dict(bundle_version="batch-1077-giannaris-v1", reviewer="Before OSS page 167 opening review", sources=sources,
                organizations=orgs, affiliations=affiliations, claims=claims,
                person_updates=[dict(person_id=PERSON, identity_status="confirmed", identity_evidence=MATCH,
                                     research_status="verified_employer_found", archival_review_priority="high",
                                     manual_review_required=False, next_action=ACTION)],
                research_attempts=[dict(key=P + "review", person_id=PERSON, source_adapter="manual_primary_source_review",
                                        query_text='"John Giannaris" with OSS, 122nd Infantry Battalion, Army, biography, civilian work and Hoover board proceedings; compare indexed identifier privately.',
                                        query_variant_type="oss_board_record_and_wartime_chronology",
                                        started_at=DATE + "T03:12:30-05:00", completed_at=DATE + "T03:16:00-05:00",
                                        outcome="source_reviewed", sources_reviewed=5, candidate_sources_rejected=1,
                                        rejection_reasons="The popular account reports 122nd Infantry service but the board does not name the exact immediately previous unit; the cohort history is not a transfer order.",
                                        research_notes=MATCH, next_action=ACTION, attempt_number=1,
                                        research_agent_version="before-oss-b1077-giannaris-v1")])


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
