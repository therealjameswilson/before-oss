"""Three individually sourced results opening research on page 153."""
from __future__ import annotations

import json
from pathlib import Path

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as prior_official_sources

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "research/evidence-page153-fox-frackenpohl-frame-opening_batch-1063_2026-11-28.json"
STUDENT_OUTPUT = ROOT / "research/evidence-page315-meigs-student-code-followup_batch-1063_2026-11-28.json"
FOX = "89801ebe-54bb-56e5-92bb-6405479af20e"
FRACKENPOHL = "640e91ed-937d-53a4-b2fb-acf99fc1da8c"
FRAME = "1fcd2e74-bf55-56f8-bf4c-e52d1717b629"
CONTEMPORARY = "C_reputable_contemporary_or_scholarly"
INSTITUTIONAL = "B_authoritative_institutional"


def src(key, url, title, publisher, date, locator, author=None, quality=CONTEMPORARY):
    return dict(key=f"b1063-{key}", stable_url=url, title=title, repository_publisher=publisher,
                publication_record_date=date, locator=locator, author_creator=author,
                access_date="2026-11-28", source_quality=quality,
                rights_notes="Citation and brief project-authored paraphrase only.")


def build_bundle():
    old_index, old_army, _, old_codes = prior_official_sources()
    transcription = "https://2manitowoc.com/44Flobit.html"
    sources = [
        dict(old_index, key="b1063-index", archival_identifier="RG 226, Entry A1-224, Boxes 246–247",
             locator="PDF page 153, rows 16, 32 and 36", rights_notes="Full protected identifiers withheld."),
        dict(old_army, key="b1063-army", locator="Private comparison for two nonshared page-153 records"),
        dict(old_codes, key="b1063-codes", locator="Physical page 304, printed page 284, Code No. 30, 9 92",
             rights_notes="Used for student status only; no institution or employer is identified by the code."),
        src("fox-1944", transcription, "War Veteran Local Girl Are Wed Today",
            "Manitowoc Herald Times; Manitowoc County genealogy transcription", "1944-10-24",
            "Printed p. 18; paragraphs identifying Staff Sergeant Bruno Q. Fox and his former Herald-Times work"),
        src("fox-1948", transcription, "Bruno Fox New Head of VFW",
            "Manitowoc Herald Times; Manitowoc County genealogy transcription", "1948-03-12",
            "Bruno Fox section; wartime military and OSS service"),
        src("hoffman", "https://getd.libs.uga.edu/pdfs/hoffman_patrick_a_200412_dma.pdf",
            "The Art of Transcribing Music for Brass: A Study of Arthur Frackenpohl and His Published Works for the Canadian Brass",
            "University of Georgia", "2004-12", "Printed pp. 4–5; Eastman schooling and wartime military and OSS service",
            "Patrick Arnold Hoffman"),
        src("rochester", "https://www.lib.rochester.edu/IN/RBSCP/Databases/Attachments/Reviews/1944/23-2/1944_December.pdf",
            "University of Rochester Review, December 1944", "University of Rochester", "1944-12",
            "PDF physical p. 16; Arthur Frackenpohl in the wartime service register", quality=INSTITUTIONAL),
        src("wilder1939", "https://www.weihsien-paintings.org/DonMenzi/ScrapBook/1939-TheStanley-WilderSaga.pdf",
            "The Stanley–Wilder Saga, letter of August 15, 1939", "Stanley–Wilder family papers; Weihsien Paintings",
            "1939-08-15", "Transcription, printed pp. 101–102, from Peitaiho", "Gertrude S. Wilder"),
        src("wilder1940", "https://weihsien-paintings.org/DonMenzi/ScrapBook/1940-LifeInOccupiedPeking.pdf",
            "The Wilders: Life in Occupied Peking, letter of July 5, 1940", "Stanley–Wilder family papers; Weihsien Paintings",
            "1940-07-05", "Printed pp. 54–57; Wilder’s update on Rosamond’s further year of teaching", "Gertrude S. Wilder"),
        src("mcintosh", "https://afsa.org/sites/default/files/fsj-1997-09-september_0.pdf",
            "Sisterhood of Spies: In Southeast Asia in 1940s, Women of OSS Find Their Place in the War",
            "Foreign Service Journal, American Foreign Service Association", "1997-09",
            "Printed pp. 40, 48; names Frame in March 1944 OSS group and in the China theater", "Elizabeth McIntosh"),
        src("mount-holyoke", "https://divinity-adhoc.library.yale.edu/chinacollegesproject/MtHolyoke/biographies/frame.html",
            "Biographies: Alice Browne Frame", "Yale Divinity Library and Mount Holyoke College Archives and Special Collections",
            None, "Biographical text noting Rosamond Frame’s 1938 graduation", quality=INSTITUTIONAL),
    ]
    organizations = [
        dict(key="manitowoc-herald-times", canonical_name="Manitowoc Herald Times", aliases=["Herald-Times"],
             organization_type="newspaper", sector="journalism_and_media", city="Manitowoc", state_or_region="Wisconsin",
             country="United States", normalization_notes="Retain the newspaper title used in the 1944 and 1948 articles."),
        dict(key="eastman-school-of-music", organization_id="75c3cf84-3af1-5fcb-a494-d54192b49ca3",
             canonical_name="Eastman School of Music", historical_name="Eastman School of Music",
             aliases=["Eastman"], organization_type="music conservatory",
             sector="academia_and_research", city="Rochester", state_or_region="New York", country="United States",
             normalization_notes="Avshalomov's and Frackenpohl's relationships were student status, not employment."),
        dict(key="north-china-american-school", canonical_name="North China American School",
             organization_type="school", sector="academia_and_research", country="China",
             normalization_notes="Distinct from the Peking American School, named separately in the 1939 letter. The 1940 abbreviation is preserved in the evidence."),
    ]
    evidence = [
        (FOX, "fox", "manitowoc-herald-times", "Herald-Times", "rural newspaper carrier", "employment",
         None, None, "Before military service; Army entry recorded May 1942. Employment dates unknown.", "strongly_date_bounded", True,
         "Bruno Q. Fox was a rural circulation carrier for the Manitowoc Herald Times before military service.",
         "The wartime article identifies the newspaper's own pre-service employee. A later report names Fox with Ninth Air Force headquarters and OSS wartime service.",
         "Exact distinctive middle initial and name, nonshared Army record and wartime newspaper account, corroborated by the 1948 OSS service reference.",
         "The 1944 account explicitly dates the employment to before military service, not to immediate OSS entry.",
         ["fox-1944"], ["index", "army", "fox-1948"]),
        (FRACKENPOHL, "frackenpohl", "eastman-school-of-music", "Eastman School of Music", "music student", "student",
         "1941", None, "Started after high school in 1941; the exact military activation date is unresolved.", "documented_prewar", False,
         "Arthur R. Frackenpohl attended the Eastman School of Music before his Army and OSS service.",
         "The interview-based dissertation connects attendance at Eastman with wartime interruption and later OSS medical service. The Army record gives a student category; the university’s wartime register confirms Army service.",
         "Exact uncommon name and middle initial and nonshared Army identifier; the interview-based account independently describes OSS service.",
         "The school predates Army and OSS service. The Army record date in December 1942 and the interview-based summer 1943 chronology are not assumed to describe the same military event.",
         ["hoffman", "army", "codes"], ["index", "rochester"]),
        (FRAME, "frame", "north-china-american-school", "North China American School", "teacher", "professional_affiliation",
         "1939", None, "Teaching recorded in 1939; a further year was planned as of July 1940. Exact dates and pay arrangements are unknown.",
         "documented_prewar", False,
         "Rosamond Frame taught at the North China American School before her documented wartime OSS service.",
         "Wilder reports Frame’s return to China to teach at the named school in 1939 and describes another planned year in 1940. McIntosh identifies Frame in the March 1944 OSS contingent and the China theater.",
         "High confidence from the distinctive exact name, matching China context and direct identification by an OSS colleague. College records corroborate the compatible educational chronology.",
         "The letters establish a prewar teaching role but do not establish salary or that this was her last work before OSS.",
         ["wilder1939", "wilder1940"], ["index", "mcintosh", "mount-holyoke"]),
    ]
    actions = {
        FOX: ("verified_employer_found", "Review Box 246 and military orders to establish whether Ninth Air Force headquarters directly preceded the OSS assignment.", "medium"),
        FRACKENPOHL: ("requires_archival_review", "Review Box 247 for Army activation, the last military assignment before OSS, and any named civilian employer; do not turn music study into employment.", "high"),
        FRAME: ("requires_archival_review", "Review Box 247 and school personnel records for the exact end of teaching, employment terms, any intervening work, and recruitment chronology.", "high"),
    }
    affs, claims, updates, attempts = [], [], [], []
    for (person, stem, org, original, role, rel, start, end, precision, basis, last, statement,
         paraphrase, identity, timing, supporting, context) in evidence:
        key = "b1063-" + stem
        affs.append(dict(key=key, person_id=person, organization_key=org,
                         organization_name_as_found=original, role_title=role,
                         relationship_type=rel, start_date=start, end_date=end, date_precision=precision,
                         pre_oss_temporal_basis=basis, last_civilian_pre_service=last,
                         identity_confidence="high_confidence", claim_confidence="high",
                         source_quality=CONTEMPORARY, publication_status="published", research_notes=timing))
        claims.append(dict(key=key, person_id=person, affiliation_key=key,
                           claim_type="last_civilian_pre_service" if last else "other_pre_oss_affiliation",
                           claim_text=statement, evidence_paraphrase=paraphrase,
                           identity_match_assessment=identity, temporal_assessment=timing, match_notes=identity,
                           source_quality=CONTEMPORARY, claim_confidence="high", publication_status="published",
                           sources=[{"source_key": "b1063-" + s} for s in supporting] +
                                   [{"source_key": "b1063-" + s, "support_type": "context_only"} for s in context]))
        status, next_action, priority = actions[person]
        updates.append(dict(person_id=person, identity_status="high_confidence", identity_evidence=identity,
                            research_status=status, archival_review_priority=priority, next_action=next_action))
        attempts.append(dict(key=key, person_id=person, source_adapter="manual_primary_source_review",
                             query_text=f"Page 153 exact-name OSS, wartime service and employment or education search: {stem}",
                             query_variant_type="exact_name_and_wartime_chronology",
                             outcome="source_reviewed", sources_reviewed=len(supporting) + len(context),
                             research_notes=paraphrase + " " + timing, next_action=next_action, attempt_number=1,
                             started_at="2026-11-28T22:42:00-05:00", completed_at="2026-11-28T22:45:00-05:00",
                             research_agent_version="before-oss-b1063-opening-v1"))
    return dict(bundle_version="batch-1063-opening-v1", reviewer="Before OSS page 153 source review",
                sources=sources, organizations=organizations, affiliations=affs, claims=claims,
                person_updates=updates, research_attempts=attempts)


def build_student_followup():
    index, army, _, codes = prior_official_sources()
    sources = [
        dict(index, key="b1063-meigs-index", archival_identifier="RG 226, Entry A1-224, Boxes 515–516",
             locator="PDF page 315, rows 21–22, visually checked during Batch 1060",
             rights_notes="Both printed rows remain separate; protected identifiers withheld."),
        dict(army, key="b1063-meigs-army", locator="Private nonshared identifier comparisons, reviewed in Batches 1060 and 1063"),
        dict(codes, key="b1063-meigs-codes", locator="Physical p. 304, printed p. 284, Code No. 30, 9 92",
             rights_notes="The 1942 wartime amendment decodes code 992 as student; not an institution or employer."),
    ]
    affs, claims, updates, attempts = [], [], [], []
    for row, person, indexed_name, box, date in (
        (21, "203ca089-cf20-53cc-8364-7847b336f171", "Henry H Meigs", 515, "1943-02-22"),
        (22, "be3a7372-3777-543f-ae83-aaa2dee1b0db", "Richard L Meigs", 516, "1943-07-07"),
    ):
        key = f"b1063-meigs-row{row}"
        quality = "A_direct_official"
        identity = "Reviewed agreement of the exact indexed name and nonshared private identifier."
        timing = "Army-entry observation only. The school and the sequence relative to OSS are unknown."
        action = f"Review Box {box} to establish the school or institution, any named civilian employer, and the Army-to-OSS sequence."
        affs.append(dict(key=key, person_id=person, role_title="student", relationship_type="student",
                         start_date=date, end_date=date, date_precision="Army-entry record date only; not a period of attendance.",
                         pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence="high_confidence",
                         claim_confidence="medium", source_quality=quality, publication_status="publish_qualified",
                         research_notes=timing))
        claims.append(dict(key=key, person_id=person, affiliation_key=key, claim_type="other_pre_oss_affiliation",
                           claim_text=f"The Army entry record dated {date} lists {indexed_name} in the student category. It does not identify a school or employer.",
                           evidence_paraphrase="The Army record gives code 992, which the wartime amendment to Code No. 30 defines as students.",
                           identity_match_assessment=identity, temporal_assessment=timing, match_notes=identity,
                           source_quality=quality, claim_confidence="medium", publication_status="publish_qualified",
                           sources=[
                               {"source_key": "b1063-meigs-index", "support_type": "context_only", "locator_override": f"PDF p. 315 row {row}; private identifier withheld"},
                               {"source_key": "b1063-meigs-army", "locator_override": f"Entry dated {date}; private identifier withheld"},
                               {"source_key": "b1063-meigs-codes"},
                           ]))
        updates.append(dict(person_id=person, research_status="requires_archival_review", next_action=action))
        attempts.append(dict(key=key, person_id=person, source_adapter="manual_official_codebook_followup",
                             query_text=f"Page 315 row {row}, exact official record comparison and 1942 Code No. 30 amendment",
                             query_variant_type="followup_for_previously_undecoded_code",
                             outcome="source_reviewed", sources_reviewed=3, attempt_number=7,
                             started_at="2026-11-28T22:47:00-05:00", completed_at="2026-11-28T22:49:00-05:00",
                             research_notes="Earlier audit did not identify the code in the codebook pages then reviewed. The newly read amendment supplies its definition.",
                             next_action=action, research_agent_version="before-oss-b1063-student-followup-v1"))
    return dict(bundle_version="batch-1063-student-followup-v1", reviewer="Before OSS student code follow-up",
                sources=sources, organizations=[], affiliations=affs, claims=claims,
                person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    for path, data in ((OUTPUT, build_bundle()), (STUDENT_OUTPUT, build_student_followup())):
        EvidenceBundle.model_validate(data)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
