"""Page 163 checkpoint: James Gaul and Rouben Gavoor."""
from __future__ import annotations

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

OUTPUT = ROOT / "research/evidence-page163-gaul-gavoor-opening_batch-1073_2026-11-29.json"
P = "b1073-opening-"
GAUL = "b478934d-1e4e-5eff-9d5a-3b64b6043046"
GAVOOR = "b4985266-934c-514d-8cf4-6b793bc73c99"
C = "C_reputable_contemporary_or_scholarly"

GAUL_MATCH = ("The index gives James Gaul, lieutenant. NPS identifies the OSS lieutenant by the same given name and surname "
              "and records his Harvard archaeological studies. Harvard supplies the Harvey spelling and dated research; NPS prints Harwey.")
GAVOOR_MATCH = ("The original index and the obituary use the same rare full name, Rouben Gavoor, and the obituary directly identifies "
                "OSS volunteer service. In his own reminiscence Gavoor dates his Washington arrival to 1941; the later periodical "
                "profile identifies his early byline variant and federal work.")


def ref(key, context=False):
    return dict(source_key=P + key, support_type="context_only" if context else "supports")


def build_bundle():
    items = [dict(official_sources()[0], key=P + "index", access_date="2026-11-29",
                  archival_identifier="RG 226, Entry A1-224, Box 265",
                  locator="PDF p. 163, row 37 James Gaul and row 46 Rouben Gavoor; original name cells verified",
                  rights_notes="Protected identifiers withheld.")]
    extras = [
        ("aspr", "https://sites.harvard.edu/aspr/directory/james-harvey-gaul/?cp-dir-id=431", "James Harvey Gaul",
         "American School of Prehistoric Research", "Harvard University", None,
         "Directory biography; ASPR fellow in Bulgaria 1938–39 and Harvard PhD in 1940", B),
        ("excavation", "https://sites.harvard.edu/aspr/2025/10/02/excavations-at-bacho-kiro-cave-bulgaria/",
         "Excavations at Bacho Kiro Cave, Bulgaria", "American School of Prehistoric Research",
         "Harvard University", "2025-10-02", "Historical account: explicitly names Gaul on the 1938 project", B),
        ("nps", "https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm",
         "OSS in Action: The Mediterranean and European Theaters", "National Park Service",
         "National Park Service", None, "Slovakia section; Lieutenant James Harwey Gaul and earlier Harvard graduate study", A),
        ("obit", "https://tert.nla.am/archive/NLA%20TERT/Armenian%20weekly/1993/4_ocr.pdf",
         "Rouben Gavoor passes away", "The Armenian Weekly", "The Armenian Weekly; National Library of Armenia digital archive",
         "1993-01-23", "Front page; Washington federal employment in 1941 and OSS volunteer service", C),
        ("anniversary", "https://armenianweekly.com/wp-content/uploads/2024/11/Armenian-Weekly-at-90-Oct.-2024.pdf",
         "The Armenian Weekly at 90", "Mark Gavoor", "The Armenian Weekly", "2024-10",
         "Mentors who brought me to the Armenian Weekly, pp. 51–53; 1941 agency work and March 15, 1934 byline", C),
        ("reminiscence", "https://tert.nla.am/archive/NLA%20TERT/Armenian%20weekly/1992/36_ocr.pdf",
         "The Armenian Weekly, September 5, 1992", "Rouben Gavoor", "The Armenian Weekly; National Library of Armenia digital archive",
         "1992-09-05", "Rouben Gavoor's bylined reminiscence; his own date for arrival in Washington in 1941", C),
        ("nara-oem", "https://www.archives.gov/research/guide-fed-records/groups/214.html",
         "Records of the Office for Emergency Management [OEM]", "National Archives and Records Administration",
         "National Archives and Records Administration", None, "RG 214, administrative history, historical agency name and establishment", A),
        ("nara-wmc", "https://www.archives.gov/research/guide-fed-records/groups/211.html",
         "Records of the War Manpower Commission [WMC]", "National Archives and Records Administration",
         "National Archives and Records Administration", None, "RG 211, administrative history; WMC established within OEM in April 1942", A),
    ]
    items.extend(dict(source(P + key, *params), access_date="2026-11-29") for key, *params in extras)
    organizations = [
        dict(key="harvard", organization_id="45ddf347-21c6-59f5-a8ae-517418adf941",
             canonical_name="Harvard University", historical_name="Harvard University", aliases=[],
             organization_type="university", sector="academia_and_research", city="Cambridge", state_or_region="Massachusetts",
             country="United States",
             normalization_notes="Existing canonical organization reused; student and employment relationships remain separate."),
        dict(key=P + "aspr", canonical_name="American School of Prehistoric Research",
             historical_name="American School of Prehistoric Research", aliases=["ASPR"],
             organization_type="archaeological research institution", sector="academia_and_research",
             normalization_notes="The historically named fellowship is recorded separately from Harvard degree study. No later administrative arrangement is projected backwards."),
        dict(key=P + "oem", canonical_name="Office for Emergency Management",
             historical_name="Office for Emergency Management", aliases=["Office of Emergency Management", "OEM"],
             organization_type="federal wartime coordinating office", sector="federal_government",
             city="Washington", state_or_region="District of Columbia", country="United States",
             normalization_notes="The obituary says Office of; the National Archives uses Office for. The War Manpower Commission was established within OEM, not a wholesale replacement."),
        dict(key=P + "weekly", canonical_name="Hairenik Weekly", historical_name="Hairenik Weekly",
             aliases=["The Armenian Weekly (later title)"], organization_type="newspaper", sector="journalism_and_media",
             country="United States", normalization_notes="The 1934 title remains distinct from its later title in the historical record; an article byline does not identify paid employment."),
    ]
    roles = [
        (GAUL, "aspr", P + "aspr", "American School of Prehistoric Research", "archaeological research fellow",
         "professional_affiliation", "1938", "1939", "Fellowship research years, not exact tenure", None, None, "Bulgaria",
         GAUL_MATCH, B, "high", "published",
         "Gaul undertook archaeological research in Bulgaria as an American School of Prehistoric Research fellow in 1938–39.",
         "Harvard's directory dates the fellowship work, and its excavation history names Gaul as a member of the 1938 project.",
         "The dates apply to the documented research. No evidence here establishes employment, a salary, or a direct transition from the fellowship into OSS.",
         [ref("aspr"), ref("excavation"), ref("nps", True)]),
        (GAUL, "phd", "harvard", "Harvard University", "graduate student in archaeology",
         "student", None, "1940", "1940 doctoral degree; exact terms unknown", "Cambridge", "Massachusetts", "United States",
         GAUL_MATCH, B, "high", "published",
         "Gaul earned a Harvard PhD in 1940 after carrying out graduate research in archaeology.",
         "The ASPR directory dates his Harvard doctorate; NPS independently names Harvard graduate study before wartime OSS service.",
         "A degree date establishes student affiliation before OSS, not continuous attendance or Harvard employment.",
         [ref("aspr"), ref("nps")]),
        (GAVOOR, "oem", P + "oem", "Office of Emergency Management", "wrote job-classification material",
         "employment", "1941", None, "Reported start year; end and OSS volunteer dates unknown", "Washington", "District of Columbia", "United States",
         GAVOOR_MATCH, C, "medium", "publish_qualified",
         "The Armenian Weekly reports that Gavoor joined the federal Office for Emergency Management in Washington in 1941 and helped write job-classification material.",
         "The obituary identifies the work and employer; a later account repeats the 1941 role. Gavoor's own recollection independently corroborates his 1941 move, not the employer.",
         "The reported 1941 start predates OSS. The accounts do not date his departure or the beginning of his OSS volunteer work. No transfer or final employer is asserted.",
         [ref("obit"), ref("anniversary"), ref("reminiscence", True), ref("nara-oem", True), ref("nara-wmc", True)]),
        (GAVOOR, "weekly", P + "weekly", "Hairenik Weekly", "bylined contributor",
         "professional_affiliation", None, None, "March 15, 1934 byline reported by periodical; tenure not established", None, None, "United States",
         GAVOOR_MATCH, C, "medium", "publish_qualified",
         "The Weekly's anniversary issue identifies an article by Reuben Gavoor in the March 15, 1934 Hairenik Weekly.",
         "The anniversary account specifies the earlier issue and byline and records spelling variation.",
         "Dated evidence of contributing before OSS; the original issue and any contractual or payroll records remain to be checked.",
         [ref("anniversary"), ref("obit", True)]),
    ]
    affiliations, claims = [], []
    for pid, slug, org, historical, title, rel, start, end, precision, city, region, country, match, quality, confidence, publication, assertion, para, timing, refs in roles:
        key = P + slug
        common = dict(person_id=pid, source_quality=quality, claim_confidence=confidence, publication_status=publication)
        affiliations.append(dict(common, key=key, organization_key=org, organization_name_as_found=historical,
                                 employer_name_status="named" if rel == "employment" else None,
                                 role_title=title, relationship_type=rel, start_date=start, end_date=end,
                                 date_precision=precision, city=city, state_or_region=region, country=country,
                                 pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                                 research_notes=timing))
        claims.append(dict(common, key=key, affiliation_key=key, claim_type="other_pre_oss_affiliation",
                           claim_text=assertion, evidence_paraphrase=para, identity_match_assessment=match,
                           temporal_assessment=timing, match_notes=match, sources=[ref("index", True)] + refs))
    reviewers = {
        GAUL: (GAUL_MATCH, ["James Harvey Gaul", "James Harwey Gaul"], "requires_archival_review", 4,
               '"James Gaul", "James Harwey Gaul" and "James Harvey Gaul" with OSS, Harvard doctoral research, ASPR, 1938–39 fieldwork and dated archives.',
               "Check Box 265 and Harvard collections for a dated 1940–43 occupation or assignment. Do not label fellowship or degree work as employment.",
               "Earlier ASPR fellowship and Harvard doctoral education verified. No salary, employer or immediate transfer was established."),
        GAVOOR: (GAVOOR_MATCH, ["Reuben Gavoor"], "documented_prewar_employer_found", 6,
                 '"Rouben Gavoor" and "Reuben Gavoor" with OSS, Office for Emergency Management, 1941 job classification and the historical Hairenik Weekly byline.',
                 "Check Box 265, NARA RG 214 and RG 211 for personnel or job-manual records, a possible WMC appointment, and the start of OSS volunteer work.",
                 "Periodical sources name his earlier federal employer. The obituary's administrative chronology for WMC is inconsistent with NARA's record, and neither establishes his last employment or volunteer start."),
    }
    return dict(bundle_version="batch-1073-opening-v1", reviewer="Before OSS page 163 records review",
                sources=items, organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=[dict(person_id=pid, identity_status="high_confidence", identity_evidence=match,
                                     name_variants=variants, research_status=status, archival_review_priority="high",
                                     manual_review_required=False, next_action=action)
                                for pid, (match, variants, status, _, _, action, _) in reviewers.items()],
                research_attempts=[dict(key=P + pid, person_id=pid, source_adapter="manual_primary_source_review",
                                        query_text=queries, query_variant_type="dated_institutional_and_employer_research",
                                        started_at="2026-11-29T01:51:45-05:00", completed_at="2026-11-29T01:57:05-05:00",
                                        outcome="source_reviewed", sources_reviewed=count, candidate_sources_rejected=0,
                                        research_notes=note, next_action=action, attempt_number=1,
                                        research_agent_version="before-oss-b1073-opening-v1")
                                   for pid, (_, _, _, count, queries, action, note) in reviewers.items()])


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
