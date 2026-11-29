"""Two reviewed page-159 profiles; academic jobs kept separate from wartime assignments."""
from __future__ import annotations

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

OUTPUT = ROOT / "research/evidence-page159-gale-fussler-opening_batch-1069_2026-11-29.json"
P = "b1069-opening-"
C = "C_reputable_contemporary_or_scholarly"
GALE = "b987ed50-c861-5000-8772-867af91db6e4"
FUSSLER = "3bf0ae81-bed1-50a3-aa4d-55773cd385d1"


def build_bundle():
    idx, *_ = official_sources()
    sources = [dict(idx, key=P + "index", archival_identifier="RG 226, Entry A1-224, Boxes 256 and 258",
                    locator="PDF p. 159, rows 2 and 40", access_date="2026-11-29",
                    rights_notes="Protected identifiers withheld.")]
    entries = [
        ("gale-nara", "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf",
         "Records of the Office of Strategic Services: Entry 210", "National Archives",
         "National Archives", None, "Entry 210 inventory, WN 14549; named Esson Gale records, November 1941–August 1942", A),
        ("gale-korea", "https://db.history.go.kr/modern/level.do?levelId=ij_012_%241exp",
         "대한민국임시정부자료집: 해제 (Provisional Government of the Republic of Korea records, introduction)",
         None, "National Institute of Korean History", None, "Section on COI in 1941 and the early-1942 Gale assignment", B),
        ("gale-yu", "https://www.everand.com/book/362571466/OSS-in-China-Prelude-to-Cold-War/290461000",
         "OSS in China: Prelude to Cold War", "Maochun Yu", "Naval Institute Press edition; Everand public preview", "2011",
         "Chapter on early COI recruitment, paragraph naming Gale as a September 1941 consultant", C),
        ("gale-apsr", "https://www.cambridge.org/core/services/aop-cambridge-core/content/view/8301FBDE1B66653438A44640E145C482/S0003055400043719a.pdf/personal_and_miscellaneous.pdf",
         "News and Notes: Personal and Miscellaneous", None, "American Political Science Review; Cambridge University Press",
         "1944", "Printed p. 371, Gale's 1940–41 acting Murfin professorship distinguished from his later appointment", C),
        ("gale-usni", "https://www.usni.org/people/esson-m-gale",
         "Esson M. Gale", None, "U.S. Naval Institute", None,
         "Author biography, Chinese salt administration and prewar University of California faculty appointment", B),
        ("gale-uzh", "https://www.e-aoi.uzh.ch/apps/china-west/entities/24252", "Gale, Esson M.",
         None, "University of Zurich, China und der Westen", None,
         "Biographical chronology, Chinese Salt Revenue Administration and Berkeley 1928–1932", B),
        ("fussler-papers", "https://www.lib.uchicago.edu/e/scrc/findingaids/view.php?eadid=ICU.SPCL.FUSSLERHH",
         "Guide to the Herman Howe Fussler Papers, 1911–1984", None, "University of Chicago Library, Special Collections Research Center",
         None, "Biographical Note and Box 18 Folder 10, 1936 photographic-reproduction correspondence", B),
        ("fussler-mag", "https://magazine.uchicago.edu/0104/features/bound.html",
         "Bound for the Future", None, "University of Chicago Magazine", "2001-04",
         "University Library history; 1936 hiring to establish photographic reproduction", B),
        ("fussler-foia", "https://www.governmentattic.org/docs/FOIA_Logs_CIA_1999-2004.pdf",
         "FOIA Logs for Central Intelligence Agency, 1999–2004", "Central Intelligence Agency", "Government Attic (release copy)",
         "2000-09-11", "Request F-2000-01891; named request, not the requested record or a service determination", A),
    ]
    sources += [dict(source(P + key, *vals), access_date="2026-11-29") for key, *vals in entries]
    orgs = [
        dict(key="michigan", organization_id="4ee8a858-3cd1-5a2d-94a7-0d3c7a3fdb3a",
             canonical_name="University of Michigan", historical_name="University of Michigan", aliases=["U-M", "Michigan"],
             organization_type="university", sector="academia_and_research", city="Ann Arbor", state_or_region="Michigan",
             country="United States", normalization_notes="Existing heavily linked canonical organization reused."),
        dict(key="berkeley", organization_id="dd5d0a44-0368-5e91-a5d3-074de36840ed",
             canonical_name="University of California, Berkeley", historical_name="University of California, Berkeley", aliases=[],
             organization_type="university", sector="academia_and_research", city="Berkeley", state_or_region="California",
             country="United States", normalization_notes="The Waseda chronology and official CIA history identify the Berkeley teaching role."),
        dict(key="coi", organization_id="7717ee63-f94b-59b6-a06e-5b0f44350338",
             canonical_name="Coordinator of Information", historical_name="Office of the Coordinator of Information",
             aliases=["COI"], organization_type="federal intelligence organization", sector="federal_government",
             city="Washington", state_or_region="District of Columbia", country="United States", active_dates="1941-1942",
             normalization_notes="Existing canonical predecessor organization reused; participation is not silently converted into formal employment."),
        dict(key="salt", canonical_name="Chinese Salt Revenue Administration", historical_name="Chinese Salt Revenue Administration",
             aliases=["Chinese Salt Administration"], organization_type="government revenue administration", sector="federal_government",
             country="China",
             normalization_notes="Historically named revenue service within China's Ministry of Finance; not substituted with a modern agency."),
        dict(key="chicago", organization_id="f2c878b0-ee44-573d-ab30-7e4282bc85e5",
             canonical_name="University of Chicago", historical_name="University of Chicago", aliases=["The University of Chicago"],
             organization_type="university", sector="academia_and_research", city="Chicago", state_or_region="Illinois",
             country="United States", normalization_notes="Reuses the reviewed canonical university; student status is not employment."),
    ]
    matches = {
        GALE: ("The exact uncommon indexed name matches the named Entry 210 file and the contemporary political-science appointment notice. "
               "The National Institute of Korean History expands the same name and ties it to the same China assignment and dates."),
        FUSSLER: ("The uncommon indexed Herman H. Fussler and the librarian's full name are consistent with a CIA request specifically naming OSS records. "
                  "A FOIA request is not a service attestation. The original personnel file is needed to confirm the linkage."),
    }
    rows = [
        (GALE, 40, 258, "michigan", "University of Michigan", "acting James Orrin Murfin professor of political science",
         "employment", "1940", "1941", "Ann Arbor", "Michigan", "United States", "documented_prewar", C, "high",
         "Esson M. Gale held an acting political science professorship at the University of Michigan in 1940–41.",
         "The contemporary appointment notice explicitly distinguishes this earlier acting professorship from his later International Center appointment.",
         "Academic year as reported. No claim that this was his last civilian job; another institutional biography also reports Northwestern activity around this period.",
         ("gale-apsr",)),
        (GALE, 40, 258, "coi", "Coordinator of Information", "consultant assigned to China",
         "government_assignment", "1941-09", None, None, None, None, "probable_immediate", C, "medium",
         "Gale undertook a wartime consultancy for the Coordinator of Information before OSS was formally established.",
         "Yu dates the consultancy to September 1941. The Korean archival introduction corroborates Gale's selection by COI, and the U.S. inventory spans the institutional transition.",
         "Documented predecessor agency affiliation, but the exact individual transfer date, intervening assignments and contract terms are not established.",
         ("gale-korea", "gale-yu")),
        (GALE, 40, 258, "berkeley", "University of California", "lecturer in Oriental Languages",
         "employment", "1928", "1932", "Berkeley", "California", "United States", "documented_prewar", B, "high",
         "Gale taught at the University of California at Berkeley from 1928 to 1932.",
         "The University of Zurich chronology names the lectureship and the Naval Institute biography gives the same faculty service years.",
         "An earlier appointment, not inferred to continue in 1941 from a later historian's association with Berkeley.",
         ("gale-uzh", "gale-usni")),
        (GALE, 40, 258, "salt", "Chinese Salt Revenue Administration", "senior revenue administration official",
         "government_assignment", "1932", "1937", None, None, "China", "documented_prewar", B, "high",
         "Gale held a senior position in China's Salt Revenue Administration during the 1930s.",
         "The University of Zurich chronology names the secretariat role and the Naval Institute biography independently gives the 1932–1937 period.",
         "Recorded period is the shared range supported by both sources; the exact end of all Chinese government service and salary are not asserted.",
         ("gale-uzh", "gale-usni")),
        (FUSSLER, 2, 256, "chicago", "University of Chicago", "head of library photographic reproduction",
         "employment", "1936", None, "Chicago", "Illinois", "United States", "documented_prewar", B, "medium",
         "The likely indexed match, Herman Howe Fussler, joined the University of Chicago Library in 1936 to establish photographic reproduction.",
         "The institutional finding aid and university magazine agree on the department and date. The records request links the full name to an OSS inquiry, not proof of service.",
         "The 1936 appointment clearly predates OSS. No exact appointment to OSS, transfer, or departure from the library is asserted.",
         ("fussler-papers", "fussler-mag")),
    ]
    affiliations, claims = [], []
    for pid, row, box, org, raw, role, rel, start, end, city, region, country, basis, quality, confidence, statement, paraphrase, timing, cited in rows:
        key = P + org
        publication = "published" if confidence == "high" else "publish_qualified"
        affiliations.append(dict(key=key, person_id=pid, organization_key=org, organization_name_as_found=raw,
                                 role_title=role, relationship_type=rel, start_date=start, end_date=end,
                                 date_precision="Year or relative chronology in named sources", city=city, state_or_region=region,
                                 country=country, pre_oss_temporal_basis=basis,
                                 identity_confidence="high_confidence" if pid == GALE else "probable",
                                 claim_confidence=confidence, source_quality=quality, publication_status=publication, research_notes=timing))
        claims.append(dict(key=key, person_id=pid, affiliation_key=key, claim_type="other_pre_oss_affiliation",
                           claim_text=statement, evidence_paraphrase=paraphrase, identity_match_assessment=matches[pid],
                           temporal_assessment=timing, source_quality=quality, claim_confidence=confidence,
                           publication_status=publication, match_notes=matches[pid],
                           sources=[dict(source_key=P + "index", support_type="context_only", locator_override=f"PDF p. 159 row {row}, Box {box}"),
                                    dict(source_key=P + ("gale-nara" if pid == GALE else "fussler-foia"), support_type="context_only")]
                           + [dict(source_key=P + s) for s in cited]))
    actions = {
        GALE: ("Check Box 258 and Entry 210, WN 14549 for original appointment and transfer dates, and verify the report of Northwestern teaching separately.",
               '"Esson M Gale" and "Esson McDowell Gale" plus OSS/COI, named universities and Chinese Salt Revenue Administration; reviewed NARA, institutional and contemporary sources',
               "high_confidence", "documented_prewar_employer_found", ["Esson McDowell Gale"], 7),
        FUSSLER: ("Examine Box 256 for a direct identity and dated assignment bridge. The public records request is not evidence of OSS service by itself.",
                  '"Herman H Fussler" and "Herman Howe Fussler" plus OSS and University of Chicago; reviewed library finding aid, magazine and released CIA request log',
                  "probable", "needs_identity_review", None, 4),
    }
    return dict(bundle_version="batch-1069-opening-v1", reviewer="Before OSS page 159 evidence review",
                sources=sources, organizations=orgs, affiliations=affiliations, claims=claims,
                person_updates=[dict(person_id=pid, identity_status=status, identity_evidence=matches[pid],
                                     name_variants=variants, research_status=outcome, archival_review_priority="high",
                                     manual_review_required=status == "probable", next_action=action)
                                for pid, (action, _, status, outcome, variants, _) in actions.items()],
                research_attempts=[dict(key=P + pid, person_id=pid, source_adapter="manual_primary_source_review",
                                        query_text=query, query_variant_type="exact_name_and_institutional_chronology",
                                        started_at="2026-11-29T00:46:30-05:00", completed_at="2026-11-29T00:52:00-05:00",
                                        outcome="source_reviewed", sources_reviewed=count, next_action=action,
                                        attempt_number=1, research_agent_version="before-oss-b1069-opening-v1")
                                   for pid, (action, query, _, _, _, count) in actions.items()])


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
