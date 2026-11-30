"""Replay four page 210 reviews: dated education, or explicitly unresolved clues."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE

P = "b1120-p210-context-"
V = P + "v1"
OUTPUT = ROOT / "research/evidence-page210-student-and-identity_batch-1120_2026-11-29.json"
JANE = "0d912f02-fd91-58a0-84ed-fc5bb2c58469"
GERARD = "7a6dfb25-311a-5a15-badb-927f1ab93ee7"
MYRON_I = "21ae6f66-8ac1-5eaa-a422-2fcf7ce2cc1e"
MYRON_II = "48fbd6bb-b5d3-591f-bc94-845822e67e65"

HOFER = ("The aviators' biography identifies an adult naval officer and investment broker born in 1892. "
         "A different full-name person, born in 1931, is documented by an obituary. "
         "Neither the initials-only Box 339 entry nor the full-name Box 355 entry supplies a date, rank or "
         "protected field. The older man fits the wartime chronology but either filing could name him; "
         "neither a merge nor attribution of a job is supported.")


def build():
    sources = [dict(official()[0], key=P+"index", access_date=DATE,
                    archival_identifier="RG 226, Entry A1-224, Boxes 338–339 and 355",
                    locator="Printed p. 210; protected fields omitted",
                    rights_notes="Original names and separate source rows are preserved; protected identifiers remain private.")]
    for k, url, title, author, repository, day, loc, quality in (
        ("jane-obit", "https://www.legacy.com/us/obituaries/news-press/name/jane-hockwalt-obituary?id=50641106",
         "Jane Alice Hockwalt obituary", None, "The News-Press, via Legacy", "2001-11",
         "Opening biographical paragraph; teaching, degrees and OSS cartography", C),
        ("award", "https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf",
         "OSS personnel awards and recommendations", "Office of Strategic Services", "National Archives", None,
         "104-10165-10120, printed p. 86, Special Funds Section, Capt. Gerard J. Hodkinson", A),
        ("varsity41", "https://libraries.udmercy.edu/digital_collections/varsity_news_vn/1940-1941/vn_1941-03-26.pdf",
         "The Varsity News, March 26, 1941", "The Varsity News", "University of Detroit Mercy Libraries", "1941-03-26",
         "Night School Sodality note; Gerard J. Hodkinson; senior", C),
        ("varsity42", "https://libraries.udmercy.edu/digital_collections/varsity_news_vn/1941-1942/vn_1942-03-25.pdf",
         "The Varsity News, March 25, 1942", "The Varsity News", "University of Detroit Mercy Libraries", "1942-03-25",
         "Night school fundraising paragraph; Gerard Hodkinson; Commerce senior", C),
        ("aviators", "https://www.epnaao.com/BIOS_files/ALL_MEMBERS/Hofer-%20Myron%20A.pdf",
         "Myron A. Hofer, LCDR, USNRF", None, "Early and Pioneer Naval Aviators Association", None,
         "Single-page biography; birth year, naval and brokerage chronology; no OSS assignment", C),
        ("younger-obit", "https://www.legacy.com/legacy/myron-hofer", "Myron Arms Hofer obituary",
         None, "Legacy", "2026-03", "Opening biographical paragraphs; younger namesake born in 1931", C),
    ):
        sources.append(dict(source(P+k, url, title, author, repository, day, loc, quality), access_date=DATE))

    people, attempts, claims = [], [], []

    def ref(key, loc=None, support="context_only"):
        return dict(source_key=P+key, locator_override=loc, support_type=support)

    def outcome(row, pid, name, status, confidence, evidence, note, action, refs, **extra):
        people.append(dict(person_id=pid, identity_status=confidence, identity_evidence=evidence,
                           research_status=status, manual_review_required=True,
                           archival_review_priority="high", next_action=action, **extra))
        labels = ", ".join(r["source_key"].removeprefix(P) for r in refs)
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_variant_type="page210_institutional_and_namesake_sources",
                             query_text=f'Printed p. 210/{row}: "{name}"; consulted {labels}.',
                             started_at=DATE+"T22:56:00-05:00", completed_at=DATE+"T22:58:58-05:00",
                             attempt_number=1, outcome="source_reviewed", sources_reviewed=len(refs),
                             research_notes=note, next_action=action, research_agent_version=V))

    def claim(k, pid, kind, statement, note, evidence, timing, refs, quality, confidence, linked=None, qualified=True):
        claims.append(dict(key=P+k, person_id=pid, affiliation_key=linked, claim_type=kind, claim_text=statement,
                           evidence_paraphrase=note, identity_match_assessment=evidence, temporal_assessment=timing,
                           source_quality=quality, claim_confidence=confidence,
                           publication_status="publish_qualified" if qualified else "published",
                           match_notes=evidence, sources=refs))

    jane_id = ("The obituary expands the distinctive indexed Jane A. Hockwalt to Jane Alice Hockwalt and "
               "explicitly names wartime OSS work in Washington. It is a retrospective source.")
    jane_note = ("The obituary mentions brief teaching and degrees from Kent State and the University of Chicago. "
                 "It gives no school employer, qualifying dates, or explicit teaching-to-OSS sequence.")
    jrefs = [ref("index", "Printed p. 210/25, Box 338"), ref("jane-obit", support="supports")]
    outcome(25, JANE, "Jane A. Hockwalt / Jane Alice Hockwalt", "needs_temporal_review", "high_confidence",
            jane_id, jane_note, "Review Box 338 for first OSS date, dated schooling and teaching employer.",
            jrefs, name_variants=["Jane Alice Hockwalt"])
    claim("jane-timing", JANE, "identity", "Jane Alice Hockwalt's obituary identifies her wartime OSS cartography.",
          jane_note, jane_id, jane_note, jrefs, C, "high")

    gerard_id = ("The National Archives award list matches the indexed name and rank and names an OSS role. "
                 "The unusual exact name in the 1941 campus paper and the surname and repeated commerce context "
                 "in the 1942 issue support the earlier student link.")
    gerard_note = ("The March 1941 issue lists him as a senior in the Night School Sodality and the March 1942 issue "
                   "calls him a Commerce senior. This establishes student status before OSS was created, not an "
                   "employer, a graduation date, or what he was doing just before his own OSS entry.")
    grefs = [ref("index", "Printed p. 210/38, Box 338"), ref("award"),
             ref("varsity41", support="supports"), ref("varsity42", support="supports")]
    outcome(38, GERARD, "Capt. Gerard J. Hodkinson", "requires_archival_review", "high_confidence", gerard_id,
            gerard_note, "Review Box 338 for first OSS assignment and dated Army or civilian employment before it.",
            grefs, personnel_category="commissioned_army_officer", commissioned_officer=True)
    link = P+"student"
    claim("student-claim", GERARD, "other_pre_oss_affiliation",
          "University of Detroit campus reports list Gerard J. Hodkinson as a student in 1941 and 1942.",
          gerard_note, gerard_id, gerard_note, grefs, C, "high", linked=link, qualified=False)
    affiliations = [dict(key=link, person_id=GERARD, organization_key=P+"detroit",
                         organization_name_as_found="University of Detroit", role_title="Night-school commerce student",
                         relationship_type="student", start_date="1941-03-26", end_date="1942-03-25",
                         date_precision="Two dated campus observations, not matriculation and graduation dates",
                         pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                         claim_confidence="high", publication_status="published", source_quality=C,
                         research_notes=gerard_note, city="Detroit", state_or_region="Michigan", country="United States")]
    organizations = [dict(key=P+"detroit", canonical_name="University of Detroit",
                          historical_name="University of Detroit", organization_type="university",
                          sector="academia_and_research", city="Detroit", state_or_region="Michigan",
                          country="United States", normalization_notes="Historical institution name as printed in the campus sources.")]

    for row, pid, name, box in ((45, MYRON_I, "Myron A. Hofer", 339),
                                (46, MYRON_II, "Myron Arms Hofer", 355)):
        refs = [ref("index", "Printed p. 210/45–46; separate Boxes 339 and 355"),
                ref("aviators"), ref("younger-obit")]
        outcome(row, pid, name, "needs_identity_review", "ambiguous", HOFER, HOFER,
                f"Pull Box {box}, compare both jackets for a birth year or direct cross-reference, and inspect Harvard Hofer family papers (hou03732).",
                refs)
        claim(f"hold-{row}", pid, "identity", "Separate Hofer filings remain unresolved as a possible duplicate.",
              HOFER, HOFER, "Neither filing dates a prior affiliation.", refs, C, "medium")

    return dict(bundle_version=V, reviewer="Before OSS page 210 institutional and identity reviewer",
                sources=sources, organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
