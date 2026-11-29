"""Isaiah Frank's reviewed page-154 research checkpoint."""
from __future__ import annotations

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as prior_official_sources
from scripts.generate_batch1063_opening_bundle import ROOT

PERSON = "4259cb1d-d91c-5e0f-a3f8-103d9a9ad119"
OUTPUT = ROOT / "research/evidence-page154-isaiah-frank-opening_batch-1064_2026-11-28.json"
A = "A_direct_official"
B = "B_authoritative_institutional"


def source(key, url, title, creator, publisher, date, locator, quality):
    return dict(key=key, stable_url=url, title=title, author_creator=creator,
                repository_publisher=publisher, publication_record_date=date, locator=locator,
                access_date="2026-11-28", source_quality=quality,
                rights_notes="Citation and brief project paraphrase only.")


def organization(key, canonical_name, kind, sector="academia_and_research", **extra):
    return dict(key=key, canonical_name=canonical_name, historical_name=canonical_name,
                organization_type=kind, sector=sector, country="United States", **extra)


def build_bundle():
    idx, army, tech, _ = prior_official_sources()
    sources = [
        dict(idx, key="b1064-frank-index", archival_identifier="RG 226, Entry A1-224, Box 248",
             locator="PDF p. 154, row 16", rights_notes="Protected identifier withheld."),
        dict(army, key="b1064-frank-army", locator="January 1944 Army entry, identity comparison only; private identifier withheld"),
        dict(tech, key="b1064-frank-tech", locator="PDF physical pp. 44–46; field layout and enlistment versus reserve formats"),
        source("b1064-frank-nber", "https://www.nber.org/system/files/chapters/c9451/c9451.pdf",
               "Production of Industrial Materials in World Wars I and II: front matter", "Geoffrey H. Moore",
               "National Bureau of Economic Research", "1944-03", "Occasional Paper 18, acknowledgments", B),
        source("b1064-frank-congress", "https://www.govinfo.gov/content/pkg/GPO-CRECB-1948-pt2/pdf/GPO-CRECB-1948-pt2-16.pdf",
               "Congressional Record, Senate, March 12, 1948", "United States Congress", "Government Printing Office",
               "1948-03-12", "Printed p. 2668; technical committee on iron and steel, Isaiah Frank staff entry", A),
        dict(source("b1064-frank-aja", "https://collections.americanjewisharchives.org/ms/ms4787/ms4787.074.026.1627.pdf",
                    "United Jewish Appeal Allotment Committee records", "Allotment Committee of the United Jewish Appeal for 1941",
                    "American Jewish Archives", "1941–1942", "MS-4787, reel 74, box 26, folder 1627; 1941 committee report, printed p. 2", B),
             archival_identifier="MS-4787, reel 74, box 26, folder 1627"),
        source("b1064-frank-cb", "https://www.conference-board.org/bio/isaiah-frank", "Isaiah Frank",
               "The Conference Board", "The Conference Board", None, "Biographical entry; wartime OSS and Army chronology", B),
        source("b1064-frank-obit", "https://www.washingtonpost.com/archive/local/2006/05/29/international-economics-professor-isaiah-frank/5269c181-4d01-4756-b97e-aa22d5be74ea/",
               "International Economics Professor Isaiah Frank", None, "The Washington Post", "2006-05-28",
               "Biographical paragraphs identifying full name, birthplace and early career", "C_reputable_contemporary_or_scholarly"),
    ]
    orgs = [
        organization("nber", "National Bureau of Economic Research", "research organization",
                     organization_id="1abbcabe-dcf5-51dd-85d3-82e44b0291e4", aliases=["NBER", "National Bureau"],
                     normalization_notes="Existing canonical organization reused; historical source wording is preserved in the affiliation."),
        organization("amherst", "Amherst College", "college", city="Amherst", state_or_region="Massachusetts"),
        organization("wpb", "War Production Board", "federal wartime production agency", "federal_government",
                     organization_id="92be7d87-ebc8-5b56-b469-380867bdafe1", aliases=["WPB"], active_dates="1942-1945",
                     normalization_notes="Government assignment remains separate from private employment."),
    ]
    identity = ("The indexed exact name and nonshared identifier agree with the Army record. Its birth-year and nativity fields are consistent with the public biography, "
                "and the official career summary and Moore's contemporary publication independently connect the distinctive name to economics research and OSS service. "
                "The indexed second-lieutenant grade is not asserted to be the January 1944 entry grade.")
    rows = [
        ("nber", "National Bureau of Economic Research", "Carnegie fellow and study lead", "professional_affiliation", "1941", "1942",
         "explicit_immediate", True, B,
         "Isaiah Frank led a National Bureau of Economic Research study for several months before joining the OSS staff.",
         "Moore says Frank directed the study before joining OSS. The Senate record documents the NBER fellowship, which the 1941 committee report independently corroborates.",
         "The 1944 acknowledgments explicitly place this work before OSS entry. The exact handover date, pay terms and any overlap with War Production Board consulting are unknown.",
         ("nber", "congress", "aja")),
        ("wpb", "War Production Board", "economic consultant", "government_assignment", "1942", "1942", "documented_prewar", False, A,
         "Isaiah Frank was an economic consultant for the War Production Board in 1942 before his documented OSS economist role.",
         "The career summary sequences the 1942 consultancy before the start of OSS service that year. Moore explains that the Board suggested the NBER study.",
         "The year-only sequence does not establish whether the consultancy and NBER project overlapped, or whether the Board was the payroll employer.",
         ("congress", "nber")),
        ("amherst", "Amherst", "instructor of economics", "employment", "1940", "1941", "documented_prewar", False, A,
         "Isaiah Frank taught economics at Amherst College in 1940–1941.",
         "The Senate entry gives the teaching dates and role. The 1941 committee report independently identifies Frank's Amherst affiliation.",
         "The named employer predates the 1942 OSS appointment; the sources do not establish Amherst as his last civilian employer.",
         ("congress", "aja")),
    ]
    affs, claims = [], []
    for org, title, role, rel, start, end, basis, immediate, quality, statement, evidence, timing, refs in rows:
        key = f"b1064-frank-{org}"
        affs.append(dict(key=key, person_id=PERSON, organization_key=org, organization_name_as_found=title,
                         role_title=role, relationship_type=rel, start_date=start, end_date=end, date_precision="Years only",
                         pre_oss_temporal_basis=basis, immediate_pre_oss=immediate, last_civilian_pre_service=False,
                         identity_confidence="high_confidence", claim_confidence="high",
                         source_quality=quality, publication_status="published", research_notes=timing))
        claims.append(dict(key=key, person_id=PERSON, affiliation_key=key,
                           claim_type="immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
                           claim_text=statement, evidence_paraphrase=evidence, identity_match_assessment=identity,
                           temporal_assessment=timing, match_notes=identity, source_quality=quality,
                           claim_confidence="high", publication_status="published",
                           sources=[dict(source_key=f"b1064-frank-{s}") for s in refs] +
                                   [dict(source_key=f"b1064-frank-{s}", support_type="context_only") for s in ("index", "army", "tech", "cb", "obit")]))
    action = ("Review Box 248 for pay and appointment terms and the sequence of the 1942 fellowship and government consultancy; "
              "check the 1941 Allotment Committee correspondence to separate staff supervision from payroll.")
    return dict(bundle_version="batch-1064-opening-v1", reviewer="Before OSS page 154 primary-source review",
                sources=sources, organizations=orgs, affiliations=affs, claims=claims,
                person_updates=[dict(person_id=PERSON, identity_status="high_confidence", identity_evidence=identity,
                                     research_status="documented_prewar_employer_found", archival_review_priority="high",
                                     next_action=action)],
                research_attempts=[dict(key="b1064-isaiah-frank", person_id=PERSON, source_adapter="manual_primary_source_review",
                                        query_text='"Isaiah Frank" ("Office of Strategic Services" OR "War Production Board" OR Amherst); NBER contemporaneous acknowledgments and congressional career record; exact private Army comparison',
                                        query_variant_type="institutional_career_timeline", attempt_number=1,
                                        started_at="2026-11-28T23:04:00-05:00", completed_at="2026-11-28T23:09:00-05:00",
                                        outcome="source_reviewed", sources_reviewed=len(sources),
                                        research_notes="Separate NBER study leadership, War Production Board consultancy and employment by Amherst. The Senate entry also provides leads to Columbia and the 1941 allotment project.",
                                        next_action=action, research_agent_version="before-oss-b1064-opening-v1")])


if __name__ == "__main__":
    result = build_bundle()
    EvidenceBundle.model_validate(result)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
