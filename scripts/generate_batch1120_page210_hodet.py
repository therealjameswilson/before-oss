"""Replay the dated civilian government work in Thomas Hodet's federal register entry."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import DATE

P = "b1120-p210-hodet-"
V = P + "v1"
OUTPUT = ROOT / "research/evidence-page210-thomas-hodet_batch-1120_2026-11-29.json"
HODET = "98b640ea-f12b-5bc6-a370-012c5583d610"
IDENTITY = ("Two editions of the Department of State register identify Thomas Richard Hodet by full name "
            "and describe his OSS budget-management service. The unusual name, matching middle initial, "
            "and direct OSS evidence resolve the unnumbered Box 338 index entry. The two editions are not independent sources.")
TIMING = ("The State Department retrospectively dates budget work under the OSS heading to 1941–45. "
          "NARA dates formal OSS establishment to June 13, 1942. The registry places Census work before "
          "the intelligence entry, but gives only years; predecessor agency and exact transition are not assigned.")


def build():
    index = dict(official()[0], key=P+"index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Box 338",
                 locator="Printed p. 210/27",
                 rights_notes="Original indexed name and row are retained; protected fields excluded.")
    sources = [index]
    for k, url, title, agency, publisher, day, locator in (
        ("1950", "https://archive.org/download/biographicregist1950unit/biographicregist1950unit.pdf#page=255",
         "Biographic Register of the Department of State, 1950", "U.S. Department of State",
         "U.S. Government Printing Office; Internet Archive digitization", "1950",
         "Printed p. 237, right column; Thomas Richard Hodet (PDF image 255)"),
        ("1957", "https://archive.org/details/biographicregist1957unit",
         "Biographic Register of the Department of State, 1957", "U.S. Department of State",
         "U.S. Government Printing Office; Internet Archive digitization", "1957",
         "Alphabetical staff entry, Thomas Richard Hodet; revised edition of same publication"),
        ("guide", "https://www.archives.gov/research/guide-fed-records/groups/226.html",
         "Records of the Office of Strategic Services (OSS), Record Group 226", "National Archives",
         "National Archives and Records Administration", None,
         "§226.1 and §226.2: creation date and predecessor agency; not an individual appointment source"),
    ):
        sources.append(dict(source(P+k, url, title, agency, publisher, day, locator, A), access_date=DATE))
    refs = [dict(source_key=s["key"], support_type="supports" if i in (1,2) else "context_only")
            for i, s in enumerate(sources)]
    organizations = [
        dict(key=P+"interior", organization_id="8ec0b5d6-26a8-5b9e-82a4-abbe08b1781f",
             canonical_name="United States Department of the Interior", historical_name="U.S. Department of the Interior",
             aliases=["Department of the Interior", "Interior Department"], organization_type="federal executive department",
             sector="federal_government", country="United States",
             normalization_notes="The department is retained as the named 1940 government organization; no unidentified subordinate bureau is inferred."),
        dict(key=P+"census", canonical_name="United States Census Bureau", historical_name="Bureau of the Census",
             aliases=["U.S. Census Bureau"], organization_type="federal bureau",
             sector="federal_government", country="United States",
             normalization_notes="The register calls this organization the Bureau of the Census."),
    ]
    roles = (
        ("base", None, "U.S. submarine base (unnamed in the register)", "Procurement officer", "1934", "1939",
         "Hodet held a procurement role at a U.S. submarine base from 1934 to 1939.",
         "The register gives an unnamed facility, not a specified naval base, city or military grade. It is not counted as a named employer."),
        ("interior", P+"interior", "Department of the Interior", "Procurement officer and property custodian", "1939", "1940",
         "Hodet worked for the Department of the Interior in procurement and property custody in 1939–40.",
         "The federal register dates the Interior position to 1939–40, prior to the Census Bureau and intelligence roles; no subordinate bureau is named."),
        ("census", P+"census", "Bureau of the Census", "Assistant chief of publications", "1940", "1941",
         "Hodet was assistant chief of publications at the Bureau of the Census in 1940–41.",
         TIMING),
    )
    affiliations, claims = [], []
    for key, org, original, role, start, end, text, note in roles:
        link = P+key+"-role"
        affiliations.append(dict(key=link, person_id=HODET, organization_key=org,
                                 organization_name_as_found=original, role_title=role, relationship_type="employment",
                                 employer_name_status="named" if org else "unnamed", start_date=start, end_date=end,
                                 date_precision="Years as reported; no month or day supplied",
                                 pre_oss_temporal_basis="documented_prewar", identity_confidence="confirmed",
                                 claim_confidence="confirmed", publication_status="published", source_quality=A,
                                 country="United States", research_notes=note))
        claims.append(dict(key=P+key+"-claim", person_id=HODET, affiliation_key=link,
                           claim_type="other_pre_oss_affiliation", claim_text=text, evidence_paraphrase=note,
                           identity_match_assessment=IDENTITY, temporal_assessment=note, source_quality=A,
                           claim_confidence="confirmed", publication_status="published", match_notes=IDENTITY, sources=refs))
    action = ("Review Box 338 for the agency that first employed him in intelligence, dated transfer orders, "
              "and the name of the submarine base.")
    return dict(bundle_version=V, reviewer="Before OSS page 210 civilian service reviewer",
                sources=sources, organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=[dict(person_id=HODET, identity_status="confirmed", identity_evidence=IDENTITY,
                                     name_variants=["Thomas Richard Hodet"], research_status="documented_prewar_employer_found",
                                     manual_review_required=True, archival_review_priority="high", next_action=action)],
                research_attempts=[dict(key=P+"attempt", person_id=HODET, source_adapter="manual_primary_source_review",
                                        query_text=('Printed p. 210/27: "Thomas R. Hodet", "Thomas Hodet", "Thomas Richard Hodet"; '
                                                    'Foreign Service Journal, 1950 and 1957 federal registers and NARA RG 226 chronology.'),
                                        query_variant_type="page210_federal_register_earlier_employment", attempt_number=1,
                                        started_at=DATE+"T23:03:00-05:00", completed_at=DATE+"T23:07:12-05:00",
                                        outcome="source_reviewed", sources_reviewed=4,
                                        research_notes=TIMING, next_action=action, research_agent_version=V)])


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
