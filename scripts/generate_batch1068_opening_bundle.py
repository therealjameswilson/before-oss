"""Page 158: Shuji Fujii's pre-OSS translation, newspaper and union evidence."""
from __future__ import annotations

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT, source

PERSON = "8b57f491-9880-51e0-9b78-32c6cb753e51"
P = "b1068-fujii-"
C = "C_reputable_contemporary_or_scholarly"
OUTPUT = ROOT / "research/evidence-page158-shuji-fujii-opening_batch-1068_2026-11-29.json"


def build_bundle():
    index, *_ = official_sources()
    sources = [dict(index, key=P + "index", archival_identifier="RG 226, Entry A1-224, Box 255",
                    locator="PDF p. 158, row 4", access_date="2026-11-29",
                    rights_notes="Protected identifiers withheld.")]
    metadata = [
        ("order", "https://www.historyofjapaneseinny.org/wp-content/uploads/2024/05/OFFICE-OF-STRATEGIC-SERVICES-1.pdf",
         "Invitational Travel Orders, Shipment IJ-B857-HY (corrected copy)", "Office of Strategic Services Headquarters and Headquarters Detachment",
         "Japanese American Association of New York, JAA History No. 18", "1945-04-30",
         "Corrected 30 April 1945 order, paragraph 1, first named civilian employee", A),
        ("article", "https://discovernikkei.org/en/journal/2021/7/27/shuji-fujii/",
         "Shuji Fujii and the Hidden Lives of Japanese American Communists", "Jonathan van Harmelen",
         "Japanese American National Museum, Discover Nikkei", "2021-07-27",
         "Early Los Angeles newspaper and union work; New York OWI appointment and subsequent OSS work", C),
        ("owi-news", "https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.015_%2309_Jul_30_1942.pdf",
         "Fujii, Ex-Doho Editor, Takes Government Job", None, "Pacific Citizen", "1942-07-30",
         "Vol. 15, no. 9, article under the named heading", C),
        ("doho-news", "https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.017_%2315_Oct_16_1943.pdf",
         "Notice of the resumption of Doho", None, "Pacific Citizen", "1943-10-16",
         "Vol. 17, no. 15, p. 3, note on the August 15 resumption", C),
        ("yoneda", "https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.087_%2310_Sep_15_1978.pdf",
         "Doho", "Karl G. Yoneda", "Pacific Citizen", "1978-09-15",
         "Vol. 87, no. 10, p. 4, former correspondent's letter on the Los Angeles paper", C),
    ]
    sources += [dict(source(P + key, *metadata_row), access_date="2026-11-29")
                for key, *metadata_row in metadata]
    organizations = [
        dict(key="owi", organization_id="c48b74b9-1a67-5480-bb47-8dd73d10abf4",
             canonical_name="Office of War Information", historical_name="American Office of War Information",
             aliases=["OWI"], organization_type="federal agency", sector="federal_government",
             country="United States", active_dates="1942-1945",
             normalization_notes="Existing canonical wartime agency reused; government assignment is not labeled civilian private employment."),
        dict(key="doho", canonical_name="Dōhō", historical_name="Doho", aliases=["Doho", "Zenshin"],
             organization_type="Japanese American newspaper", sector="journalism_and_media",
             city="Los Angeles", state_or_region="California", country="United States",
             normalization_notes="Published in Los Angeles, then revived in New York in 1943. Zenshin was an early title of the Los Angeles paper, not a modern successor."),
        dict(key="union", canonical_name="Wholesale Produce Worker’s Union", historical_name="Wholesale Produce Worker’s Union",
             aliases=[], organization_type="labor union", sector="labor_nonprofit_and_religion", city="Los Angeles",
             state_or_region="California", country="United States",
             normalization_notes="Name as used in the cited history. No local number or equivalence with another produce-market union is asserted."),
    ]
    identity = ("The uncommon exact indexed name occurs in the corrected OSS order under its civilian employee heading. "
                "Van Harmelen's wartime account independently names the same person at OWI and OSS; the 1942 newspaper "
                "identifies him by the same name and distinctive combination of Dōhō and Japanese-section work. "
                "The corrected order separately lists a Masuji Fujii; they are not merged.")
    rows = [
        ("owi", "Office of War Information", "Japanese-section translation work", "translator", "employment", "1942-07", None,
         "July 1942 appointment reported contemporaneously; exact hire or transfer dates not identified", "New York", "New York",
         "explicit_immediate", "high",
         "Shuji Fujii worked in the Office of War Information's Japanese section immediately before joining OSS.",
         "A July 1942 report names Fujii and his new translation work in the New York Japanese section. Van Harmelen explicitly places his move from OWI to OSS after approximately a year.",
         "The civilian federal job is the best documented institutional predecessor to OSS; no exact date or pay grade is inferred. The newspaper revival may have overlapped this transition. No intervening military service is established.",
         ("owi-news", "article")),
        ("doho", "Doho", "editor", "newspaper editor", "professional_affiliation", "1937", "1942",
         "Los Angeles phase, years only; sources differ on the last month", "Los Angeles", "California", "documented_prewar", "high",
         "Fujii edited the Japanese American newspaper Dōhō during its Los Angeles period before joining OWI.",
         "Yoneda, a former correspondent, identifies him as the Los Angeles editor, and the 1942 government-job notice names his former paper. The October 1943 notice also identifies him as editor and publisher of the revived title.",
         "The Los Angeles role preceded the July 1942 federal appointment. The August 1943 New York revival is documented, but its exact sequence relative to OSS entry is unclear. Editorship establishes work, not a salaried appointment.",
         ("yoneda", "owi-news", "doho-news", "article")),
        ("union", "Wholesale Produce Worker's Union", "Japanese secretary", "union officer", "professional_affiliation", "1937", None,
         "Year reported in a later scholarly account; formal title and tenure dates unverified", "Los Angeles", "California", "documented_prewar", "medium",
         "Historian Jonathan van Harmelen identifies Fujii as a Japanese secretary for a wholesale produce workers' union in 1937.",
         "The account identifies this American Federation of Labor affiliate as one of Fujii's early Los Angeles organizations.",
         "The single retrospective account places the affiliation in 1937. The local number, exact sequence with his early newspaper work, and whether it was paid are not established.",
         ("article",)),
    ]
    affiliations, claims = [], []
    for org, raw, role, occupation, rel, start, end, precision, city, region, basis, confidence, claim, evidence, timing, cite in rows:
        key = P + org
        immediate = basis == "explicit_immediate"
        publication = "published" if confidence == "high" else "publish_qualified"
        affiliations.append(dict(key=key, person_id=PERSON, organization_key=org, organization_name_as_found=raw,
                                 role_title=role, occupation=occupation, relationship_type=rel, start_date=start,
                                 end_date=end, date_precision=precision, city=city, state_or_region=region,
                                 country="United States", immediate_pre_oss=immediate, last_civilian_pre_service=False,
                                 pre_oss_temporal_basis=basis, identity_confidence="high_confidence", claim_confidence=confidence,
                                 source_quality=C, publication_status=publication, research_notes=timing))
        claims.append(dict(key=key, person_id=PERSON, affiliation_key=key,
                           claim_type="immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
                           claim_text=claim, evidence_paraphrase=evidence, identity_match_assessment=identity,
                           temporal_assessment=timing, source_quality=C, claim_confidence=confidence,
                           publication_status=publication, match_notes=identity,
                           sources=[dict(source_key=P + s) for s in cite] +
                           [dict(source_key=P + s, support_type="context_only") for s in ("index", "order")]))
    claims.append(dict(key=P + "identity", person_id=PERSON, claim_type="identity",
                       claim_text="A corrected April 1945 OSS order names Shuji Fujii as a civilian employee.",
                       evidence_paraphrase="The order lists Fujii under its civilian-personnel heading. It does not establish that he made the authorized trip.",
                       identity_match_assessment=identity, temporal_assessment="The April 1945 order anchors wartime OSS identity, not the first day of service.",
                       source_quality=A, claim_confidence="confirmed", publication_status="published", match_notes=identity,
                       sources=[dict(source_key=P + "order"), dict(source_key=P + "index", support_type="context_only")]))
    action = ("Check the Box 255 personnel file for OWI separation and the original OSS hire date, and seek a primary union record to verify "
              "the local and the terms of membership or work. Do not transfer these results to the neighboring Masuji entry.")
    return dict(bundle_version="batch-1068-opening-v1", reviewer="Before OSS page 158 evidence review",
                sources=sources, organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=[dict(person_id=PERSON, identity_status="high_confidence", identity_evidence=identity,
                                     personnel_category="civilian_professional_or_administrative_grade", commissioned_officer=False,
                                     research_status="verified_employer_found", archival_review_priority="high", next_action=action)],
                research_attempts=[dict(key=P + "review", person_id=PERSON, source_adapter="manual_primary_source_review",
                                        query_text='"Shuji Fujii" with OSS, pre-OSS employment, Office of War Information, Dōhō and union; checked the exact index entry, corrected OSS order, dated Pacific Citizen and Discover Nikkei',
                                        query_variant_type="exact_name_and_institutional_chronology",
                                        started_at="2026-11-29T00:23:00-05:00", completed_at="2026-11-29T00:31:00-05:00",
                                        outcome="source_reviewed", sources_reviewed=len(sources), next_action=action,
                                        attempt_number=1, research_agent_version="before-oss-b1068-opening-v1")])


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
