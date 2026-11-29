"""First two reviewed cases on page 157: studies, federal assignment and two civilian jobs."""
from __future__ import annotations

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as prior_official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

OUTPUT = ROOT / "research/evidence-page157-frye-fuchs-opening_batch-1067_2026-11-29.json"
P = "b1067-opening-"
C = "C_reputable_contemporary_or_scholarly"
FRYE = "615b2084-4118-5285-a1f7-aa172f8ada71"
FUCHS = "719da5d4-279f-574f-8a38-6d90e25908d1"


def build_bundle():
    index, *_ = prior_official_sources()
    sources = [dict(index, key=P + "index", archival_identifier="RG 226, Entry A1-224, Box 254",
                    locator="PDF p. 157, rows 28 and 36", access_date="2026-11-29",
                    rights_notes="Protected identifiers withheld.")]
    metadata = [
        ("frye-harvard", "https://officeofthesecretary.fas.harvard.edu/sites/g/files/omnuum2291/files/2024-11/Frye%20Memorial%20Minute.pdf",
         "Richard Nelson Frye: Faculty of Arts and Sciences Memorial Minute", "Harvard Faculty of Arts and Sciences",
         "Harvard University, Office of the Secretary", "2016-02-02", "First page, early education and wartime chronology", B),
        ("frye-shahbazi", "https://richardfrye.org/files/Richard_N._Frye_Bio_by_Prof._Sh._Shahbazi.pdf",
         "Richard Nelson Frye", "A. Shapur Shahbazi", "Richard Frye archive", None,
         "Early Harvard and wartime paragraphs; Harvard-Yenching fellowship, Japanese program, and call to COI", C),
        ("oss-history", "https://www.archives.gov/research/military/ww2/oss", "OSS Records", "National Archives",
         "National Archives", None, "Origins of the OSS; COI and the formal establishment of OSS in June 1942", A),
        ("fuchs-museum", "https://bucksco.michenerartmuseum.org/artists/daniel-fuchs/", "Daniel Fuchs", None,
         "Michener Art Museum, Bucks County Artists Database", None, "Biography and Career; New York public-school teaching, 1930–1937", B),
        ("fuchs-interview", "https://www.theparisreview.org/blog/2014/07/16/the-golden-west-an-interview-with-daniel-fuchs/",
         "The Golden West: An Interview with Daniel Fuchs", "Daniel Fuchs (interviewee)",
         "The Paris Review", "2014-07-16 (posted)", "Questions on time at Warner Bros. and work there with studio writers", C),
        ("fuchs-moma", "https://press.moma.org/wp-content/press-archives/PRESS_RELEASE_ARCHIVE/james_wong.pdf",
         "James Wong Howe: The Cinematographer as Artist", "Museum of Modern Art",
         "Museum of Modern Art", "2001", "Film program, The Hard Way (1942), names studio and screenwriters", B),
        ("fuchs-lat", "https://www.latimes.com/archives/la-xpm-1993-08-10-me-22229-story.html",
         "Daniel Fuchs; Novelist and Oscar-Winning Film Writer", None, "Los Angeles Times", "1993-08-10",
         "Obituary, school teaching, screenwriting career and wartime Navy and OSS service", C),
        ("fuchs-project", "https://nurembergfilm.org/the-films/", "The Films: Daniel Fuchs, Writer", None,
         "Schulberg Productions, Nuremberg: Its Lesson for Today", None,
         "Named Fuchs biography and identification with the wartime OSS film work", B),
    ]
    sources += [dict(source(P + key, *vals), access_date="2026-11-29") for key, *vals in metadata]
    organizations = [
        dict(key="harvard", organization_id="2566673f-b5f3-5264-bbcf-482524c1e77e", canonical_name="Harvard University",
             historical_name="Harvard University", aliases=["Harvard"], organization_type="university",
             sector="academia_and_research", city="Cambridge", state_or_region="Massachusetts", country="United States",
             active_dates="1636-present", normalization_notes="Existing organization reused. Pinkney's graduate study is modeled as student status, not employment."),
        dict(key="hyi", organization_id="14f874df-7a39-5224-bc0c-2a115b33bfb8", canonical_name="Harvard-Yenching Institute",
             historical_name="Harvard-Yenching Institute", aliases=[], organization_type="independent research institute affiliated with Harvard University",
             sector="academia_and_research", city="Cambridge", state_or_region="Massachusetts", country="United States",
             normalization_notes="Kept separate from Harvard University: institutional sources distinguish appointment as Institute director from the Harvard professorship."),
        dict(key="coi", organization_id="7717ee63-f94b-59b6-a06e-5b0f44350338", canonical_name="Coordinator of Information",
             historical_name="Office of the Coordinator of Information", aliases=["COI"],
             organization_type="federal intelligence organization", sector="federal_government", city="Washington", state_or_region="District of Columbia",
             country="United States", active_dates="1941-1942", normalization_notes="Existing canonical predecessor organization reused; participation is not silently converted into formal employment."),
        dict(key="ny-schools", canonical_name="New York City public schools", historical_name="New York public schools",
             aliases=["New York City public school system"], organization_type="municipal public school system",
             sector="state_or_local_government", city="New York", state_or_region="New York", country="United States",
             normalization_notes="The civic school system is documented. No individual school or modern administration is substituted."),
        dict(key="warner", organization_id="d1418ab0-46cc-5833-a40b-caa710f05f98", canonical_name="Warner Bros.",
             historical_name="Warner Bros.", aliases=["Warner Brothers"], organization_type="film studio",
             sector="arts_and_culture", city="Burbank", state_or_region="California", country="United States",
             normalization_notes="Historical studio name retained; no modern corporate parent is substituted."),
    ]
    matches = {
        FRYE: ("The exact uncommon name and middle initial match Box 254. Harvard's memorial connects the same full name to OSS. "
               "Shahbazi's account agrees on the distinctive graduate program and Afghan desk."),
        FUCHS: ("The exact name links Box 254 to the film project's identified wartime writer and the Los Angeles Times obituary "
                "explicitly identifying both Navy and OSS service. His own Warner interview and the museum's biography corroborate the same film and novel career."),
    }
    rows = [
        (FRYE, 28, "harvard", "Harvard", "graduate student in history", "student", "1939", None,
         "Graduate studies began in 1939; no end date for early studies inferred", "documented_prewar",
         "Richard Nelson Frye began graduate studies in history at Harvard University in 1939.",
         "The faculty minute describes his entry into the history department after finishing his undergraduate degree.",
         "Prewar student status and wartime interruption; not Harvard employment.", B, "high", ("frye-harvard", "frye-shahbazi")),
        (FRYE, 28, "hyi", "Harvard-Yenching Institute", "fellow receiving tuition support", "professional_affiliation", None, None,
         "Fellowship during early Harvard years; award date not established", "documented_prewar",
         "Frye held a Harvard-Yenching Institute fellowship during his early graduate studies.",
         "Shahbazi describes the Institute fellowship as tuition support tied to study of China.",
         "The fellowship is not evidence of a faculty or salaried appointment.", C, "high", ("frye-shahbazi",)),
        (FRYE, 28, "coi", "Coordinator of Information", "Afghan desk assignment", "government_assignment", "1941", None,
         "Recalled 1941 sequence, not a dated personnel order", "probable_immediate",
         "Shahbazi places Frye's first Washington wartime assignment at the Coordinator of Information's Afghan desk.",
         "Shahbazi distinguishes the original COI assignment; the faculty minute retrospectively uses OSS for the same early sequence.",
         "Formal OSS began in June 1942. The date of Frye's individual transition and the exact basis of his Navy status are not independently verified.",
         C, "medium", ("frye-shahbazi", "frye-harvard", "oss-history")),
        (FUCHS, 36, "ny-schools", "New York public schools", "elementary teacher", "employment", "1930", "1937",
         "Years in the museum biography; exact school not identified", "documented_prewar",
         "Daniel Fuchs taught in New York City public schools in the 1930s.",
         "The museum career summary dates his elementary-school teaching to 1930–1937. It does not name the school.",
         "This job preceded Hollywood work; it is not the last civilian employer before service.", B, "high", ("fuchs-museum", "fuchs-lat")),
        (FUCHS, 36, "warner", "Warners", "screenwriter", "employment", None, None,
         "Self-reported prewar work; wartime film credits do not establish exact contract dates", "documented_prewar",
         "Fuchs worked as a screenwriter at Warner Bros. before his wartime OSS service.",
         "He recalls his prewar tenure at the studio. The Museum of Modern Art identifies a dated studio film with his screenplay credit.",
         "The interview and film credit support the studio relationship but not an exact exit date or a direct studio-to-OSS transition.",
         C, "high", ("fuchs-interview", "fuchs-moma", "fuchs-lat", "fuchs-project")),
    ]
    affs, claims = [], []
    for pid, row, org, raw, role, rel, start, end, precision, basis, statement, paraphrase, timing, quality, confidence, cited in rows:
        key = f"{P}{row}-{org}"
        publication = "publish_qualified" if confidence == "medium" else "published"
        affs.append(dict(key=key, person_id=pid, organization_key=org, organization_name_as_found=raw, role_title=role,
                         relationship_type=rel, start_date=start, end_date=end, date_precision=precision, country="United States",
                         pre_oss_temporal_basis=basis, identity_confidence="high_confidence", claim_confidence=confidence,
                         source_quality=quality, publication_status=publication, research_notes=timing))
        claims.append(dict(key=key, person_id=pid, affiliation_key=key, claim_type="other_pre_oss_affiliation",
                           claim_text=statement, evidence_paraphrase=paraphrase, identity_match_assessment=matches[pid],
                           temporal_assessment=timing, match_notes=matches[pid], claim_confidence=confidence,
                           source_quality=quality, publication_status=publication,
                           sources=[dict(source_key=P + "index", locator_override=f"PDF p. 157 row {row}, Box 254", support_type="context_only")]
                           + [dict(source_key=P + s) for s in cited]))
    followups = {
        FRYE: ("Review Box 254 for original COI/OSS and naval assignment orders. Do not label Harvard a pre-OSS employer or turn college attendance into Navy rank evidence.",
               '"Richard N Frye" plus Harvard, Harvard-Yenching Institute, 1941, Coordinator of Information and OSS; reviewed faculty minute, biographical study and official chronology',
               "needs_temporal_review", ["Richard Nelson Frye"], 4),
        FUCHS: ("Review Box 254 and studio personnel records for a dated studio exit, Navy posting and OSS appointment. Do not assume that studio work led directly to OSS.",
                '"Daniel Fuchs" plus OSS, Navy, New York public schools, Warner, memoir and The Hard Way; reviewed obituary, firsthand interview and museum sources',
                "documented_prewar_employer_found", None, 6),
    }
    return dict(bundle_version="batch-1067-opening-v1", reviewer="Before OSS page 157 evidence review",
                sources=sources, organizations=organizations, affiliations=affs, claims=claims,
                person_updates=[dict(person_id=pid, identity_status="high_confidence", identity_evidence=matches[pid],
                                     name_variants=aliases, research_status=status, archival_review_priority="high", next_action=action)
                                for pid, (action, _, status, aliases, _) in followups.items()],
                research_attempts=[dict(key=f"{P}{pid}", person_id=pid, source_adapter="manual_primary_source_review",
                                        query_text=query, query_variant_type="exact_name_and_institutional_chronology",
                                        started_at="2026-11-29T00:04:00-05:00", completed_at="2026-11-29T00:08:00-05:00",
                                        outcome="source_reviewed", sources_reviewed=count, next_action=action,
                                        attempt_number=1, research_agent_version="before-oss-b1067-opening-v1")
                                   for pid, (action, query, _, _, count) in followups.items()])


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
