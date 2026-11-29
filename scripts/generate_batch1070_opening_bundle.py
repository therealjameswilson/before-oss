"""Humberto Galleani's documented occupations and a separately preserved variant."""
from __future__ import annotations

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

OUTPUT = ROOT / "research/evidence-page160-galleani-and-gilleani-opening_batch-1070_2026-11-29.json"
P = "b1070-galleani-"
C = "C_reputable_contemporary_or_scholarly"
GALLE = "c48cb789-4c4e-5c6b-94dc-8ad425ea9621"
GILLE = "0a33cd56-6f84-5584-8be2-81d3796e1d5e"


def build_bundle():
    index, army, *_ = official_sources()
    sources = [
        dict(index, key=P + "index", archival_identifier="RG 226, Entry A1-224, Boxes 259 and 273",
             locator="PDF p. 160, row 28, and p. 169, row 18; names verified from both source images",
             access_date="2026-11-29", rights_notes="Protected identifiers withheld."),
        dict(army, key=P + "army", locator="August 16, 1943 Army entry; dated comparison only, protected fields withheld",
             access_date="2026-11-29"),
    ]
    extras = [
        ("board", "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full",
         "OSS Personnel Board minutes, Mediterranean theater, April-May 1944", "Office of Strategic Services Personnel Board",
         "Hoover Institution Library & Archives Digital Collections", "1944-05",
         "PDF physical p. 67, Humberto Galleani entry; legal work in Italy and newspaper work before Army induction", A),
        ("summary", "https://digitalcollections.hoover.org/internal/media/dispatcher/331577/full",
         "OSS memorandum summarizing Italian Section personnel statements", "Office of Strategic Services",
         "Hoover Institution Library & Archives Digital Collections", "1944",
         "Named Galleani entry; induction at OSS request and occupation immediately before Army service", A),
        ("rosenstone", "https://api.pageplace.de/preview/DT0400.9781351524803_A35051593/preview-9781351524803_A35051593.pdf",
         "Crusade of the Left: The Lincoln Battalion in the Spanish Civil War", "Robert A. Rosenstone",
         "Transaction Publishers; publisher preview", "2009 (originally 1969)",
         "Chapter Madrid Is the Heart, PDF physical p. 42; October 1936 description of Galleani's editorship", C),
        ("microform", "https://digital.library.unt.edu/ark:/67531/metadc9465/m1/778/",
         "Library of Congress Catalogs: Newspapers in Microform, United States, 1948-1983, Volume 1 A-O",
         "Library of Congress", "University of North Texas Digital Library", "1984",
         "p. 748, La Stampa libera, New York, publication dates and uncertainty of final year", A),
        ("barcelona", "https://sidbrint.ub.edu/brigadista/galleani-umberto", "GALLEANI, Umberto",
         "SIDBRINT", "University of Barcelona", None,
         "Personal record: Humberto and Annibale Umberto aliases; law and journalism professions", B),
    ]
    sources += [dict(source(P + key, *vals), access_date="2026-11-29") for key, *vals in extras]
    organization = dict(key="stampa-libera", canonical_name="La Stampa Libera",
                        historical_name="La Stampa Libera", aliases=["Free Press (New York)"],
                        organization_type="Italian-language newspaper", sector="journalism_and_media",
                        city="New York", state_or_region="New York", country="United States",
                        active_dates="1931–1938? (catalogued)",
                        normalization_notes="The historically named New York paper is not the Turin La Stampa. The Library of Congress catalog qualifies the final date.")
    match = ("The exact unusual indexed name agrees with the named OSS Board report and with the Army entry's August 16, 1943 date. "
             "The university archive lists Humberto as an alias for Annibale Umberto Galleani. "
             "The similarly spelled Box 273 record shares a protected identifier but has not been merged.")
    variant_match = ("The original Gilleani spelling is separately printed in Box 273; it resembles the Box 259 Galleani entry "
                     "and shares a protected identifier. The wartime personnel report uses only Galleani. "
                     "The original folders have not been compared and the Galleani employment evidence was not transferred.")
    rows = [
        ("stampa", "stampa-libera", "La Stampa Libera", "newspaper editor", "journalism", "employment",
         "New York", "New York", "United States", None, False, C, "high",
         "Rosenstone identifies Humberto Galleani as an editor of La Stampa Libera in New York by October 1936.",
         "The study names the newspaper and his editorial role while dating his arrival in Spain. The Library of Congress catalog identifies the historical New York publication.",
         "The October 1936 account dates an earlier role; no exact tenure or editor-in-chief title is asserted. "
         "The available catalog suggests publication ended around 1938, and the paper cannot be assumed to be his employer in 1943.",
         ("rosenstone",), ("microform",)),
        ("press", None, "Unnamed New York anti-Fascist newspaper", "newspaper worker", "journalism", "employment",
         "New York", "New York", "United States", None, True, A, "confirmed",
         "Galleani told the OSS board that he worked for an unnamed New York newspaper immediately before his Army induction on August 16, 1943.",
         "The board identifies the kind of work and its position immediately before Army service; the wartime summary adds that the induction was at the request of OSS.",
         "Explicit last civilian work before Army service, but the paper is not named and an exact first day at OSS is not established.",
         ("board", "summary"), ("army",)),
        ("law", None, None, "lawyer", "law", "unknown",
         None, None, "Italy", "1924", False, A, "high",
         "Galleani reported having worked as a lawyer in Italy before moving to New York in 1924.",
         "The Board records his earlier profession and migration year, and the University of Barcelona identifies law among his occupations.",
         "The 1924 move bounds the reported earlier role. Neither a firm nor self-employment or exact practice dates are established.",
         ("board", "barcelona"), ()),
    ]
    affiliations, claims = [], []
    for slug, org, raw, role, occ, rel, city, region, country, end, last, quality, confidence, text, para, timing, direct, context in rows:
        key = P + slug
        affiliations.append(dict(key=key, person_id=GALLE, organization_key=org, organization_name_as_found=raw,
                                 role_title=role, occupation=occ, relationship_type=rel, end_date=end,
                                 date_precision=("October 1936 evidence, tenure unknown" if slug == "stampa" else
                                                 "Before documented Army induction" if last else "Year of reported departure"),
                                 city=city, state_or_region=region, country=country, immediate_pre_oss=False,
                                 last_civilian_pre_service=last, pre_oss_temporal_basis="documented_prewar",
                                 identity_confidence="confirmed", claim_confidence=confidence,
                                 source_quality=quality, publication_status="published", research_notes=timing))
        claims.append(dict(key=key, person_id=GALLE, affiliation_key=key,
                           claim_type="last_civilian_pre_service" if last else "other_pre_oss_affiliation",
                           claim_text=text, evidence_paraphrase=para, identity_match_assessment=match,
                           temporal_assessment=timing, source_quality=quality, claim_confidence=confidence,
                           publication_status="published", match_notes=match,
                           sources=[dict(source_key=P + "index", support_type="context_only")] +
                           [dict(source_key=P + k) for k in direct] +
                           [dict(source_key=P + k, support_type="context_only") for k in context]))
    claims.append(dict(key=P + "variant", person_id=GILLE, claim_type="identity",
                       claim_text="The Gilleani spelling remains a possible duplicate, not an adopted identity.",
                       evidence_paraphrase=variant_match, identity_match_assessment=variant_match,
                       temporal_assessment="No earlier role has been assigned to this row.",
                       source_quality=A, claim_confidence="low", publication_status="withheld_low_confidence",
                       match_notes="Compare both originals before reassigning claims.",
                       sources=[dict(source_key=P + "index"), dict(source_key=P + "board", support_type="context_only")]))
    steps = {
        GALLE: ("Compare Box 259 with Box 273 to resolve the filing variant. Check dated 1940–43 mastheads or employer files for the last New York paper before Army service.",
                '"Humberto Galleani" / "Umberto Galleani" plus OSS, previous newspaper employment, La Stampa Libera and law; checked the OSS minutes, archives, dated research and catalog',
                "documented_prewar_employer_found", "confirmed", match, 7, None),
        GILLE: ("Compare the original Box 273 folder to Box 259 and its wartime Army and OSS records. Do not copy the earlier newspaper or law claims across the two indexed spellings.",
                '"Humberto Gilleani" plus OSS, prewar newspaper and official site domains; separately compared the Galleani spelling, boxes and dated board file',
                "needs_identity_review", "probable", variant_match, 3, "No independent source yet resolves the Box 273 spelling."),
    }
    return dict(bundle_version="batch-1070-opening-v1", reviewer="Before OSS page 160 and variant records review",
                sources=sources, organizations=[organization], affiliations=affiliations, claims=claims,
                person_updates=[dict(person_id=pid, identity_status=identity, identity_evidence=evidence,
                                     research_status=status, manual_review_required=True, archival_review_priority="critical",
                                     next_action=action, **(dict(personnel_category="enlisted_army_personnel",
                                                                 commissioned_officer=False,
                                                                 name_variants=["Umberto Galleani", "Annibale Umberto Galleani"])
                                                        if pid == GALLE else {}))
                                for pid, (action, _, status, identity, evidence, _, _) in steps.items()],
                research_attempts=[dict(key=P + pid, person_id=pid, source_adapter="manual_primary_source_review",
                                        query_text=query, query_variant_type="exact_name_and_institutional_chronology",
                                        started_at="2026-11-29T01:03:00-05:00", completed_at="2026-11-29T01:10:00-05:00",
                                        outcome="source_reviewed", sources_reviewed=count,
                                        candidate_sources_rejected=int(reject is not None), rejection_reasons=reject,
                                        next_action=action, attempt_number=1, research_agent_version="before-oss-b1070-opening-v1")
                                   for pid, (action, query, _, _, _, count, reject) in steps.items()])


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
