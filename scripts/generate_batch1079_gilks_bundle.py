"""Separate Alfred L. Gilks's prewar cinematography and Naval Reserve role."""
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1078_gilboy_bundle import C, DATE

P = "b1079-gilks-"
PERSON = "140c336b-3df1-5159-b80b-492ec4a0be99"
OUTPUT = ROOT / "research/evidence-page169-gilks-opening_batch-1079_2026-11-29.json"
MATCH = ("The unusual full name and L initial match the November 1942 trade journal's Naval Reserve officer. "
         "The February 1945 issue independently corroborates the commander rank printed on the index and identifies the same cinematographer.")
ACTION = ("Compare Box 272 and Naval Reserve appointment and detachment orders for the actual OSS entry date and any intervening Navy posting. "
          "Compare studio personnel records before classifying a film credit as a documented employer.")


def build_bundle():
    sources = [dict(official_sources()[0], key=P + "index", access_date=DATE, locator="PDF p. 169 row 7, Alfred L. Gilks, Cmdr",
                    archival_identifier="RG 226, Entry A1-224, Box 272")]
    sources.extend(dict(source(P + slug, *args), access_date=DATE) for slug, *args in (
        ("asc1942", "https://theasc.com/article/the-first-real-combat-camera/", "The First Real Combat Camera", None,
         "American Cinematographer; American Society of Cinematographers", "1942-11", "Historical republication; caption names Lt. Alfred L. Gilks, ASC, USNR", C),
        ("asc1945", "https://www.scribd.com/document/548956309/American-Cinematographer-1945",
         "American Cinematographer, February 1945", None, "American Society of Cinematographers; digitized volume hosted by Scribd",
         "1945-02", "Vol. 26, no. 2, printed p. 54; editorial item reporting Gilks's call to active duty and promotions", C),
        ("afi", "https://catalog.afi.com/Film/6808-DANCING-CO-ED", "Dancing Co-Ed (1939) — AFI Catalog of Feature Films", None,
         "American Film Institute", None, "Credits, cinematographer Alfred Gilks; production company Metro-Goldwyn-Mayer Corp.", B),
    ))
    organizations = [
        dict(key="usnr", organization_id="1b90fcf6-604d-588b-8a30-7bb08c930c6f", canonical_name="United States Naval Reserve",
             historical_name="United States Naval Reserve", aliases=["U.S. Naval Reserve", "USNR"], organization_type="naval reserve component",
             sector="military", country="United States", normalization_notes="Existing canonical military organization reused."),
        dict(key="mgm", canonical_name="Metro-Goldwyn-Mayer Corp.", historical_name="Metro-Goldwyn-Mayer Corp.",
             organization_type="motion picture production company", sector="arts_and_culture", country="United States",
             normalization_notes="The producer is identified by the film's historical credits; no employment contract or modern successor is inferred."),
    ]
    data = [
        ("navy", "usnr", "USNR", "USNR officer on active duty", "military_assignment", "1941-09", "Month of activation; no date of OSS attachment",
         "Alfred L. Gilks was called to active duty with the U.S. Naval Reserve in September 1941.",
         "The February 1945 trade journal reports the activation and later promotion to commander. The November 1942 article independently shows him as a Naval Reserve lieutenant.",
         "The activation predates OSS's creation. No document specifies his last Navy assignment or date of attachment to OSS.", C, ["asc1945", "asc1942"]),
        ("film", "mgm", "Metro-Goldwyn-Mayer Corp.", "cinematographer on Dancing Co-Ed", "professional_affiliation", "1939",
         "Film release year only; contract or duration not established",
         "Gilks was credited as cinematographer on the 1939 Metro-Goldwyn-Mayer film Dancing Co-Ed.",
         "The AFI catalog distinguishes his cinematography credit from the production company and release date.",
         "The project clearly predates Navy activation. The credits alone establish neither staff employment nor his final civilian work.", B, ["afi", "asc1942"]),
    ]
    claims, affiliations = [], []
    for slug, org, original, role, relationship, date, precision, text, paraphrase, timing, quality, refs in data:
        key = P + slug
        affiliations.append(dict(key=key, person_id=PERSON, organization_key=org, organization_name_as_found=original,
                                 role_title=role, relationship_type=relationship, start_date=date, date_precision=precision,
                                 pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                                 claim_confidence="high", source_quality=quality, publication_status="published", research_notes=timing))
        claims.append(dict(key=key, person_id=PERSON, affiliation_key=key, claim_type="other_pre_oss_affiliation", claim_text=text,
                           evidence_paraphrase=paraphrase, identity_match_assessment=MATCH, temporal_assessment=timing, match_notes=MATCH,
                           source_quality=quality, claim_confidence="high", publication_status="published",
                           sources=[dict(source_key=P + "index", support_type="context_only")]
                           + [dict(source_key=P + item, support_type="context_only" if slug == "film" and item == "asc1942" else "supports")
                              for item in refs]))
    return dict(bundle_version="batch-1079-gilks-v1", reviewer="Before OSS page 169 opening review", organizations=organizations,
                sources=sources, affiliations=affiliations, claims=claims,
                person_updates=[dict(person_id=PERSON, identity_status="high_confidence", identity_evidence=MATCH,
                                     research_status="requires_archival_review", manual_review_required=False,
                                     archival_review_priority="high", next_action=ACTION)],
                research_attempts=[dict(key=P + "review", person_id=PERSON, source_adapter="manual_primary_source_review",
                                        query_text='"Alfred L. Gilks" and "Alfred Gilks" with commander, USNR, prewar cinematographer, studio names, OSS and Navy records.',
                                        query_variant_type="independent_rank_match_wartime_trade_journal_and_film_credit",
                                        started_at=DATE + "T03:59:10-05:00", completed_at=DATE + "T04:03:55-05:00",
                                        outcome="source_reviewed", sources_reviewed=5, candidate_sources_rejected=1,
                                        rejection_reasons="Later film awards do not identify prior employment; a separate early Paramount production credit is not proof of staff employment.",
                                        research_notes=MATCH, next_action=ACTION, attempt_number=1, research_agent_version="before-oss-b1079-gilks-v1")])


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
