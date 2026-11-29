"""Independent contemporary sources for the first reviewed profile on page 155."""
from __future__ import annotations

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as prior_official_sources
from scripts.generate_batch1064_opening_bundle import ROOT, B, source

PERSON = "64035cf5-3916-51e6-8c78-856e6654ac5e"
OUTPUT = ROOT / "research/evidence-page155-louis-frechtling-opening_batch-1065_2026-11-28.json"
C = "C_reputable_contemporary_or_scholarly"


def build_bundle():
    idx, *_ = prior_official_sources()
    rows = [
        ("apsr", "https://www.cambridge.org/core/services/aop-cambridge-core/content/view/9968D0BE3C0417C12BFD82C4471DF4B6/S0003055400052886a.pdf/personal_and_miscellaneous.pdf",
         "Personal and Miscellaneous", "Managing Editor", "American Political Science Review; Cambridge University Press",
         "1940", "Printed p. 996; Miami University personnel notices and Rockefeller Foundation fellowship", C),
        ("lee", "https://www.journals.uchicago.edu/doi/10.1086/236542", "A Turkish Mission to Afghanistan, 1877", "Dwight E. Lee",
         "The Journal of Modern History, University of Chicago Press", "1941-09-01", "Vol. 13, no. 3, printed p. 335, note 1", C),
        ("capper", "https://www.kansashistory.gov/archives/40012", "Arthur Capper papers: finding aid", None,
         "Kansas Historical Society, State Archives", None, "F (General), Louis E. Frechtling, Foreign Policy Association and 1941 Oil & the War report", B),
        ("clogg", "https://link.springer.com/book/10.1057/9780230598683", "Distant Cousins: SOE and OSS at Odds over Greece", "Richard Clogg",
         "Anglo-Greek Attitudes: Studies in History, Macmillan Press", "2000", "Chapter 6 opening and note 3; cites January 14, 1945 Seeley-to-Frechtling OSS correspondence", C),
        ("miami", "https://ulblwebp17.lib.miamioh.edu/repositories/2/archival_objects/5933", "World War II, 1941–1947", None,
         "Miami University and Western College Memorial Archives", None, "Scope and Contents, item p; November 6, 1944 Louis Frechtling letter on official stationery", B),
    ]
    sources = [dict(idx, key="b1065-frechtling-index", archival_identifier="RG 226, Entry A1-224, Box 249",
                    locator="PDF p. 155, row 12, scanned row checked against index", rights_notes="Protected identifiers withheld.")]
    sources += [source("b1065-frechtling-" + key, *args) for key, *args in rows]
    orgs = [
        dict(key="miami-university", organization_id="12732bd1-3c3d-5557-91a2-116741345e66", canonical_name="Miami University",
             historical_name="Miami University", aliases=["Miami University of Ohio"],
             organization_type="university", sector="academia_and_research", city="Oxford", state_or_region="Ohio", country="United States",
             active_dates="Founded 1809; active during the documented 1931 period",
             normalization_notes="Student affiliation is distinct from employment and excluded from employer analytics."),
        dict(key="rf", canonical_name="Rockefeller Foundation", historical_name="Rockefeller Foundation", aliases=["The Rockefeller Foundation"],
             organization_type="philanthropic foundation", sector="labor_nonprofit_and_religion", country="United States",
             normalization_notes="A fellowship is recorded as professional affiliation unless employment is separately documented."),
        dict(key="fpa", organization_id="a454df0d-8adb-50ba-81cf-b4da2bbfae73", canonical_name="Foreign Policy Association",
             historical_name="Foreign Policy Association", aliases=[], organization_type="nonprofit civic organization",
             sector="labor_nonprofit_and_religion", city="New York", state_or_region="New York", country="United States",
             normalization_notes="Existing canonical organization reused. McCoy's presidency is modeled as a professional affiliation because the finding aid does not establish paid employment."),
    ]
    identity = ("The uncommon exact given name and surname match Box 249 and Clogg's citation of dated OSS correspondence. "
                "The same wartime name occurs in the Miami University manuscript collection, and independent contemporary publications link Louis E. Frechtling to Miami and the Foreign Policy Association. The record provides no exact Army branch or service number for this comparison.")
    evidence = [
        ("miami-university", "Miami University", "member of teaching staff", "employment", None, "1940",
         "The 1940 personnel note reports the resignation and the instructor appointed to fill the vacancy. The exact appointment date and rank are not given.",
         "Louis Frechtling taught at Miami University before resigning to take a Rockefeller Foundation fellowship.",
         "The contemporary faculty notice names his resignation and the appointment of an instructor to fill that vacancy.", ("apsr",)),
        ("rf", "Rockefeller Foundation", "fellowship acceptance", "professional_affiliation", "1940", "1940",
         "Acceptance is documented in 1940; stipend, program dates and relation to the later FPA appointment are not established.",
         "A 1940 personnel notice records Louis Frechtling’s acceptance of a Rockefeller Foundation fellowship.",
         "The notice explains that the vacancy at Miami University was caused by Frechtling’s departure to accept the fellowship.", ("apsr",)),
        ("fpa", "Foreign Policy Association", "research associate", "employment", "1941", "1941",
         "A September 1941 notice of the role and the 1941 report establish pre-OSS work but do not date its start, end or relation to later military service.",
         "Louis Frechtling was a research associate at the Foreign Policy Association in 1941.",
         "Lee identifies Frechtling as an Association research associate. The Kansas State Archives finding aid corroborates his Association work on a 1941 oil-policy report.", ("lee", "capper")),
    ]
    affs, claims = [], []
    for org, raw_name, role, rel, start, end, timing, statement, paraphrase, links in evidence:
        key = "b1065-frechtling-" + org
        affs.append(dict(key=key, person_id=PERSON, organization_key=org, organization_name_as_found=raw_name, role_title=role,
                         relationship_type=rel, start_date=start, end_date=end, date_precision="Evidence year only, not a term of service",
                         pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence", claim_confidence="high",
                         source_quality=C, publication_status="published", research_notes=timing))
        claims.append(dict(key=key, person_id=PERSON, affiliation_key=key, claim_type="other_pre_oss_affiliation", claim_text=statement,
                           evidence_paraphrase=paraphrase, identity_match_assessment=identity, temporal_assessment=timing,
                           match_notes=identity, source_quality=C, claim_confidence="high", publication_status="published",
                           sources=[dict(source_key="b1065-frechtling-" + s) for s in links] +
                                   [dict(source_key="b1065-frechtling-" + s, support_type="context_only") for s in ("index", "miami", "clogg")]))
    action = ("Review Box 249, the Miami wartime correspondence, and the 1946 Department of State Register to date the end of research employment, "
              "and ascertain any intervening military or government service before OSS. Do not classify oil-policy research as oil-company employment.")
    return dict(bundle_version="batch-1065-opening-v1", reviewer="Before OSS page 155 evidence review", sources=sources,
                organizations=orgs, affiliations=affs, claims=claims,
                person_updates=[dict(person_id=PERSON, identity_status="high_confidence", identity_evidence=identity,
                                     name_variants=["Louis E. Frechtling"], research_status="documented_prewar_employer_found",
                                     archival_review_priority="high", next_action=action)],
                research_attempts=[dict(key="b1065-frechtling-first", person_id=PERSON, source_adapter="manual_primary_source_review",
                                        query_text='"Louis Frechtling" / "Louis E. Frechtling" combined with OSS, Rockefeller Foundation and Foreign Policy Association; journal notices and archival finding aids',
                                        query_variant_type="exact_name_and_institutional_chronology", outcome="source_reviewed",
                                        sources_reviewed=len(sources), attempt_number=1,
                                        started_at="2026-11-28T23:24:00-05:00", completed_at="2026-11-28T23:29:00-05:00",
                                        research_notes="The named teacher, fellow and research associate roles are distinct; none establishes the immediate predecessor or last civilian employer.",
                                        next_action=action, research_agent_version="before-oss-b1065-opening-v1")])


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
