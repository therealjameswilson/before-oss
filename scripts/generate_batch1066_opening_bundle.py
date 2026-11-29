"""Herman Friis's first-person pre-OSS chronology, with separate relationship types."""
from __future__ import annotations

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as prior_official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

PERSON = "efed4dbc-21eb-5eec-a500-e31d1f954ae2"
OUTPUT = ROOT / "research/evidence-page156-herman-friis-opening_batch-1066_2026-11-28.json"
PREFIX = "b1066-friis-"


def build_bundle():
    index, *_ = prior_official_sources()
    src = [
        dict(index, key=PREFIX + "index", archival_identifier="RG 226, Entry A1-224, Box 252",
             locator="PDF p. 156, row 37; indexed Major grade", rights_notes="Protected identifiers withheld."),
        dict(source(PREFIX + "interview", "https://www.archives.gov/files/about/history/friis-herman.pdf",
                    "Oral history interview with Herman R. Friis", "Herman R. Friis; interviewed by Philip C. Brooks",
                    "National Archives and Records Service Oral History Project; National Archives",
                    "First interviewed 1973-07-12", "Opening biographical table and printed pp. 31–32, military commission and transfer to OSS", A),
             archival_identifier="National Archives; Philip C. Brooks Oral Histories, Herman R. Friis"),
        source(PREFIX + "intro", "https://www.archives.gov/about/history/brooks-oral-histories",
               "Philip C. Brooks Oral Histories", "National Archives", "National Archives",
               None, "Herman Friis entry; describes his 1938 appointment in the Division of Maps and Charts", B),
        source(PREFIX + "1941-maps", "https://www.archives.gov/legislative/guide/house/chapter-01.html",
               "Guide to the Records of the United States House of Representatives: Chapter 1", "National Archives",
               "National Archives", None, "Special Records of the House; note 10, 1941 map catalog co-authored by Herman R. Friis", B),
    ]
    organizations = [
        dict(key="archives", organization_id="95c3b124-6cf1-5c62-b2ef-c003ed060d67",
             canonical_name="National Archives of the United States", historical_name="National Archives",
             aliases=["National Archives and Records Administration"], organization_type="federal archives agency",
             sector="federal_government", city="Washington", state_or_region="District of Columbia",
             country="United States", active_dates="1934-present",
             normalization_notes="The 1941-1942 historical name is preserved; the modern agency name appears only as an alias."),
        dict(key="adtic", canonical_name="Arctic, Desert, and Tropic Information Center",
             historical_name="Arctic, Desert, and Tropic Information Center",
             aliases=["Arctic, Desert and Tropic Information Center"], organization_type="military information center",
             sector="military", country="United States",
             normalization_notes="Friis's Cartographic or Map Intelligence Branch was part of this military center. A military posting hosted at a university was not university employment."),
    ]
    identity = ("The exact unusual indexed name and Major grade agree with the named National Archives interview, "
                "whose career chronology reaches Major in the OSS Map Division. Friis's own account gives the military entry and transfer months, "
                "and the Archives' institutional entry confirms his earlier Maps and Charts appointment.")
    rows = [
        ("archives", "National Archives", "geographer-archivist, Division of Maps and Charts", "employment",
         "1938", "1942", "Appointment and departure years; military commission dated December 1942",
         "The National Archives was his last documented civilian employer before commissioning. The interview describes a pre-commission Army loan, not a separate civilian job.",
         "Herman R. Friis worked as a geographer-archivist at the National Archives from 1938 until his wartime military commission in 1942.",
         "The National Archives summary identifies his 1938 appointment. The interview's chronology pairs that appointment with his December 1942 Army Air Corps commission.",
         "strongly_date_bounded", ("intro", "1941-maps")),
        ("adtic", "Arctic, Desert, and Tropic Information Center", "officer in charge, Map Intelligence Branch", "military_assignment",
         "1943", "1944-11", "Named branch leadership from summer 1943; OSS transfer month documented",
         "Friis states that he transferred as a captain in November 1944 after leading the Center's Map Intelligence Branch. The exact day is not stated.",
         "Herman Friis transferred to OSS in November 1944 from the Army air service's Arctic, Desert, and Tropic Information Center.",
         "Friis recalls leading the Center's map branch beginning in summer 1943 and dates his transfer to OSS to the following November, in 1944.",
         "explicit_immediate", ()),
    ]
    affs, claims = [], []
    for org, raw, role, rel, start, end, precision, timing, statement, paraphrase, basis, other in rows:
        key = PREFIX + org
        affs.append(dict(key=key, person_id=PERSON, organization_key=org, organization_name_as_found=raw,
                         role_title=role, relationship_type=rel, start_date=start, end_date=end, date_precision=precision,
                         country="United States", immediate_pre_oss=org == "adtic", last_civilian_pre_service=org == "archives",
                         pre_oss_temporal_basis=basis, identity_confidence="confirmed", claim_confidence="confirmed",
                         source_quality=A, publication_status="published", research_notes=timing))
        refs = [dict(source_key=PREFIX + "interview"),
                dict(source_key=PREFIX + "index", support_type="context_only")]
        refs += [dict(source_key=PREFIX + other_key, support_type="context_only") for other_key in other]
        claims.append(dict(key=key, person_id=PERSON, affiliation_key=key,
                           claim_type="immediate_pre_oss_affiliation" if org == "adtic" else "last_civilian_pre_service",
                           claim_text=statement, evidence_paraphrase=paraphrase, identity_match_assessment=identity,
                           temporal_assessment=timing, match_notes=identity, claim_confidence="confirmed", source_quality=A,
                           publication_status="published", sources=refs))
    action = ("Examine Box 252 for commission and transfer orders and the terms of the Archives-to-Army loan. "
              "Check the 1937–1938 Carbondale faculty records for an earlier teaching role and the institution's precise contemporary name.")
    return dict(bundle_version="batch-1066-opening-v1", reviewer="Before OSS page 156 evidence review",
                sources=src, organizations=organizations, affiliations=affs, claims=claims,
                person_updates=[dict(person_id=PERSON, identity_status="confirmed", identity_evidence=identity,
                                     research_status="verified_employer_found", archival_review_priority="high", next_action=action)],
                research_attempts=[dict(key=PREFIX + "first", person_id=PERSON, source_adapter="manual_primary_source_review",
                                        query_text='"Herman R Friis" and "Herman Ralph Friis" combined with OSS, National Archives, cartographer and 1938; NARA oral history; contemporary map catalog; Carbondale historical name',
                                        query_variant_type="exact_name_and_institutional_chronology", outcome="source_reviewed",
                                        sources_reviewed=len(src), attempt_number=1,
                                        started_at="2026-11-28T23:45:00-05:00", completed_at="2026-11-28T23:48:00-05:00",
                                        research_notes="The published oral history directly names the civilian employer and the transfer from his later military posting. Earlier teaching remains for corroboration.",
                                        next_action=action, research_agent_version="before-oss-b1066-opening-v1")])


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
