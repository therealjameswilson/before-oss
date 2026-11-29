"""Recover Chadbourne Gilpatric's documented institutional pathway."""
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1078_gilboy_bundle import C, DATE

P = "b1079-gilpatric-"
PERSON = "073fa6b3-b446-5a30-82c1-0bd24da660d9"
OUTPUT = ROOT / "research/evidence-page169-gilpatric-opening_batch-1079_2026-11-29.json"
MATCH = ("The rare full name matches the indexed captain, the Army military personnel file identified by the National Archives, "
         "and the Rockefeller Archive Center's description, which explicitly records Army OSS service.")
ACTION = ("Review Box 274 and the St. Louis Army file for dates of federal appointment and Army orders. "
          "Check Board of Economic Warfare personnel and Princeton fellowship records for role, appointment and exact dates.")


def build_bundle():
    sources = [dict(official_sources()[0], key=P + "index", access_date=DATE,
                    archival_identifier="RG 226, Entry A1-224, Box 274", locator="PDF p. 169, row 43; Chadbourne Gilpatric, captain",
                    rights_notes="Protected fields withheld.")]
    sources.extend(dict(source(P + slug, *citation), access_date=DATE) for slug, *citation in (
        ("nara", "https://text-message.blogs.archives.gov/2020/04/16/the-secrets-of-the-office-of-strategic-services-personnel-records/",
         "The Secrets of the Office of Strategic Services Personnel Records: Spotlight on Virginia Hall", None, "National Archives at St. Louis",
         "2020-04-16", "Illustrated archival reference, Chadbourne Gilpatric; Official Military Personnel File, RG 319", A),
        ("rac", "https://dimes.rockarch.org/agents/i353WFsqc6F2fuH3JH8TQq?inheritRedirect=false", "Chadbourne Gilpatric",
         "Rockefeller Archive Center", "Rockefeller Archive Center", None, "Biographical statement; Harvard degree, Rhodes scholarship, Board of Economic Warfare, and Army OSS", B),
        ("leach", "https://www.nordicwittgensteinreview.com/article/download/3568/4211/9099",
         "Chadbourne Gilpatric and Ludwig Wittgenstein: A Fateful Meeting", "Stephen Leach", "Nordic Wittgenstein Review",
         "2020", "Printed p. 210 and notes 1–2; Princeton fellowship and wartime chronology (the latter quotes the Rockefeller Archive Center)", C),
        ("balliol", "https://www.balliol.ox.ac.uk/media/14432/download?inline=",
         "Balliol College History of Scholarships, Exhibitions and the Rhodes Scholarships", "Balliol College",
         "Balliol College, University of Oxford", None, "Printed p. 24, list of Balliol Rhodes Scholars, 1938 USA, Chadbourne Gilpatric", B),
    ))
    organizations = [
        dict(key="bew", organization_id="c560e197-f162-5279-b2f2-b75de9c71872", canonical_name="Board of Economic Warfare",
             historical_name="U.S. Board of Economic Warfare", aliases=["U.S. Board of Economic Warfare"], organization_type="federal agency",
             sector="federal_government", country="United States", normalization_notes="Existing canonical organization reused."),
        dict(key="princeton", organization_id="ad6bb38c-850a-50e4-b092-d33163c93875", canonical_name="Princeton University",
             historical_name="Princeton University", organization_type="university", sector="academia_and_research",
             city="Princeton", state_or_region="New Jersey", country="United States",
             normalization_notes="Existing canonical organization reused; student status is not employment."),
        dict(key="balliol", canonical_name="Balliol College", historical_name="Balliol College", organization_type="constituent college",
             sector="academia_and_research", city="Oxford", country="United Kingdom",
             normalization_notes="Balliol College is retained as the college named by the records; it is not treated as an employer."),
    ]
    items = [
        ("bew", "Board of Economic Warfare", "Wartime federal service; position not established", "government_assignment",
         "Chadbourne Gilpatric served with the Board of Economic Warfare before Army service in OSS.",
         "The Rockefeller Archive Center gives that sequence; Leach cites the same archive account. The NARA archival reference independently anchors his Army identity, not the Board appointment.",
         "The institutional biography names the Board as the preceding documented organization. No appointment dates, intervening-unit orders or proof of formal employment have been inspected.",
         None, None, "Before Army OSS service; exact dates unknown", "explicit_immediate", B, "high", ["rac"]),
        ("princeton", "Princeton", "fellow in philosophy", "professional_affiliation",
         "In autumn 1939 Gilpatric took up a philosophy fellowship at Princeton.",
         "Leach identifies the fellowship, institution and season after the Oxford period.",
         "The article establishes an earlier fellowship, not an employment contract or its end date.",
         "1939", None, "Autumn 1939; end date unknown", "documented_prewar", C, "medium", ["leach"]),
        ("balliol", "Balliol College, Oxford", "Rhodes Scholar", "student",
         "Gilpatric studied at Balliol College as a Rhodes Scholar from 1938.",
         "The college's scholarship register lists him in its 1938 U.S. cohort; the Rockefeller biography describes the 1938–39 Oxford period.",
         "A scholarship and study are not employment. The year interval does not establish precise matriculation or departure dates.",
         "1938", "1939", "Years only", "documented_prewar", B, "high", ["balliol", "rac"]),
    ]
    claims, affiliations = [], []
    for org, original, role, relationship, text, paraphrase, timing, start, end, precision, basis, quality, conf, refs in items:
        key = P + org
        pub = "published" if conf == "high" else "publish_qualified"
        affiliations.append(dict(key=key, person_id=PERSON, organization_key=org, organization_name_as_found=original, role_title=role,
                                 relationship_type=relationship, start_date=start, end_date=end, date_precision=precision,
                                 immediate_pre_oss=org == "bew", last_civilian_pre_service=False, pre_oss_temporal_basis=basis,
                                 identity_confidence="high_confidence", claim_confidence=conf, source_quality=quality,
                                 publication_status=pub, research_notes=timing))
        claims.append(dict(key=key, person_id=PERSON, affiliation_key=key,
                           claim_type="immediate_pre_oss_affiliation" if org == "bew" else "other_pre_oss_affiliation",
                           claim_text=text, evidence_paraphrase=paraphrase, identity_match_assessment=MATCH,
                           temporal_assessment=timing, source_quality=quality, claim_confidence=conf, publication_status=pub,
                           match_notes=MATCH, sources=[dict(source_key=P + i, support_type="context_only") for i in ("index", "nara")]
                           + [dict(source_key=P + i) for i in refs]
                           + ([dict(source_key=P + "leach", support_type="context_only")] if org == "bew" else [])))
    return dict(bundle_version="batch-1079-gilpatric-v1", reviewer="Before OSS page 169 opening review", organizations=organizations,
                sources=sources, affiliations=affiliations, claims=claims,
                person_updates=[dict(person_id=PERSON, identity_status="high_confidence", identity_evidence=MATCH,
                                     research_status="requires_archival_review", manual_review_required=False, archival_review_priority="high",
                                     next_action=ACTION)],
                research_attempts=[dict(key=P + "review", person_id=PERSON, source_adapter="manual_primary_source_review",
                                        query_text='"Chadbourne Gilpatric" with Economic Warfare, Army OSS, Princeton fellowship, Balliol Rhodes Scholars and NARA military personnel file.',
                                        query_variant_type="named_government_predecessor_with_early_institutional_review",
                                        started_at=DATE + "T03:58:55-05:00", completed_at=DATE + "T04:01:55-05:00",
                                        outcome="source_reviewed", sources_reviewed=5, candidate_sources_rejected=1,
                                        rejection_reasons="The Rockefeller Foundation appointment began in 1949; it is not pre-OSS.",
                                        research_notes=MATCH, next_action=ACTION, attempt_number=1,
                                        research_agent_version="before-oss-b1079-gilpatric-v1")])


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
