"""Document August Heckscher's Yale employment and pre-OSS government work."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1108_page198_opening import DATE

P = "b1111-p201-opening-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page201-opening_batch-1111_2026-11-29.json"
PERSON = "5e1acbd8-20b2-52e9-b5f5-90de16cde2e9"
B = "B_authoritative_institutional"
C = "C_reputable_contemporary_or_scholarly"
IDENTITY = ("The exact name on the Box 324 filing agrees with the Library of Congress papers, which identify "
            "the political scientist as a civilian in OSS in 1942–1945. The historical-society account "
            "specifies the younger August Heckscher and his same Yale and OSS career; the elder namesake is a separate person.")
YALE_TIMING = ("The Library of Congress biographical note and historical-society account put the instructor "
               "role at Yale in 1939–1941. This is documented employment, distinct from his earlier Yale "
               "degree. The exact date he left Yale and whether any other civilian work intervened are unknown.")
COI_TIMING = ("The historical-society study places Heckscher in the Coordinator of Information office before "
              "his later OSS work. Simon Loidl identifies him on the Austria desk of the Foreign Nationalities "
              "Branch and quotes an office memorandum placing him there in March 1942. An individual transfer "
              "order or exact personnel start and end dates were not inspected.")


def build():
    rows = (
        ("index", "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf",
         "OSS Personnel Files from Excel", "National Archives and Records Administration",
         "National Archives and Records Administration", "2010-12-23", "Printed p. 201/10, Box 324", A),
        ("loc", "https://tile.loc.gov/storage-services/service/gdc/gdcfindingaidpdfs/ms003061/ms003061.pdf",
         "August Heckscher Papers", None, "Library of Congress, Manuscript Division", None,
         "Finding aid ms003061, printed p. 3, 1939–1941 teaching and 1942–1945 civilian OSS service", B),
        ("historical", "https://spinzialongislandestates.com/MICHAEL.STRAIGHT.pdf",
         "Michael Straight and the Cambridge Spy Ring", "Raymond E. Spinzia", "Oyster Bay Historical Society, The Freeholder (reprint)",
         "Winter 2001; web revision July 2010",
         "Vol. 5, pp. 3–5 (physical p. 1 of reprint), Heckscher's Yale, COI and OSS chronology", C),
        ("loidl", "https://klahrgesellschaft.at/Mitteilungen/Loidl_1_06.html",
         "Österreichische KommunistInnen im Exil in den USA", "Simon Loidl",
         "Mitteilungen der Alfred Klahr Gesellschaft, no. 1/2006", "2006",
         "Notes 21–23: Heckscher and Poole; memorandum OSS-FNB INT-4AU-40 dated 1942-03-11, cited and excerpted by Loidl", C),
    )
    sources = [dict(source(P+k, url, title, creator, publisher, date, locator, q), access_date=DATE)
               for k, url, title, creator, publisher, date, locator, q in rows]
    sources[0]["archival_identifier"] = "RG 226, Entry A1-224, Box 324"

    def ref(k, support="context_only"):
        return dict(source_key=P+k, support_type=support)

    def claim(key, text, timing, quality, refs):
        return dict(key=P+key+"-claim", person_id=PERSON, affiliation_key=P+key, claim_type="other_pre_oss_affiliation",
                    claim_text=text, evidence_paraphrase=timing, identity_match_assessment=IDENTITY,
                    temporal_assessment=timing, source_quality=quality, claim_confidence="high", publication_status="published",
                    match_notes=IDENTITY, sources=refs)

    review = "Review Box 324 for an individual COI-to-OSS appointment and documentary evidence of the end of his Yale role."
    base = dict(person_id=PERSON, pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                claim_confidence="high", publication_status="published", country="United States")
    return dict(bundle_version=VERSION, reviewer="Before OSS page 201 institutional reviewer", sources=sources,
        organizations=[
            dict(key=P+"yale-org", organization_id="918dedde-f9d1-5db1-8304-5c218a06b9b5",
                 canonical_name="Yale University", historical_name="Yale University", organization_type="university",
                 sector="academia_and_research", city="New Haven", state_or_region="Connecticut", country="United States",
                 normalization_notes="Student status remains separate from employment."),
            dict(key=P+"coi-org", organization_id="ce2d4c13-e4d9-5aed-955e-38b81f3b9c75",
                 canonical_name="Office of the Coordinator of Information", historical_name="Office of the Coordinator of Information",
                 aliases=["COI"], organization_type="federal intelligence office", sector="federal_government",
                 city="Washington", state_or_region="District of Columbia", country="United States", active_dates="1941-1942",
                 normalization_notes="Predecessor of the Office of Strategic Services; government assignment, not a civilian employer."),
        ],
        affiliations=[
            dict(base, key=P+"yale", organization_key=P+"yale-org", organization_name_as_found="Yale University",
                 relationship_type="employment", employer_name_status="named", role_title="Instructor in government",
                 occupation="Political science instructor", start_date="1939", end_date="1941",
                 date_precision="Years from the Library of Congress biographical chronology; months unstated",
                 city="New Haven", state_or_region="Connecticut", source_quality=B, research_notes=YALE_TIMING),
            dict(base, key=P+"coi", organization_key=P+"coi-org",
                 organization_name_as_found="Office of the Coordinator of Information",
                 relationship_type="government_assignment", role_title="Foreign Nationalities Branch; Austria specialist",
                 date_precision="Documented by March 11, 1942 through a cited memorandum; appointment interval unstated",
                 city="Washington", state_or_region="District of Columbia", source_quality=C, research_notes=COI_TIMING),
        ],
        claims=[
            claim("yale", "August Heckscher taught government at Yale University from 1939 to 1941.", YALE_TIMING,
                  B, [ref("index"), ref("loc", "supports"), ref("historical", "supports")]),
            claim("coi", "August Heckscher served in the Coordinator of Information's Foreign Nationalities Branch before OSS.",
                  COI_TIMING, C, [ref("index"), ref("loc"), ref("historical", "supports"), ref("loidl", "supports")]),
        ],
        person_updates=[dict(person_id=PERSON, name_variants=["August Heckscher II"], identity_status="high_confidence",
                             identity_evidence=IDENTITY, research_status="documented_prewar_employer_found",
                             personnel_category="civilian_professional_or_administrative_grade", commissioned_officer=False,
                             manual_review_required=True, archival_review_priority="medium", next_action=review)],
        research_attempts=[dict(key=P+"august-attempt", person_id=PERSON, source_adapter="manual_primary_source_review",
                                query_text='Printed p. 201/10: "August Heckscher" and "August Heckscher II"; exact-name OSS, congressional archives, Yale occupation and COI chronology.',
                                query_variant_type="page201_institutional_chronology", attempt_number=1,
                                started_at=DATE+"T18:00:00-05:00", completed_at=DATE+"T18:07:00-05:00",
                                outcome="source_reviewed", sources_reviewed=4, candidate_sources_rejected=1,
                                rejection_reasons="The elder August Heckscher died in 1941; the indexed civilian later served in OSS.",
                                research_notes=YALE_TIMING+" "+COI_TIMING, next_action=review, research_agent_version=VERSION)])


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
