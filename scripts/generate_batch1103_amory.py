"""Page 193 transposed-name review; keep two generations separate."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE
from scripts.generate_batch1097_page187_opening import C

P = "b1103-amory-"
VERSION = P + "v1"
PERSON = "0a6f4254-2420-5b9f-87db-409be37bad58"
OUTPUT = ROOT / "research/evidence-amory_batch-1103_2026-11-29.json"
MATCH = (
    "The index prints Harcourt in the surname column and Amory, Jr. in the given-name column. The May 1945 "
    "OSS China Theater roster uses Harcourt Amory, Jr. for a Research and Analysis team member. A 2006 notice "
    "reports the younger Amory's OSS service in China. The Junior suffix is not unique across generations: "
    "a 1914 college record uses it for an older namesake and the AFS profile gives the older dates. No personal "
    "identifier in the index or in the wartime roster conclusively links the filing, roster and younger biography."
)
TIMING = (
    "Two 2006 death notices describe American Field Service, British Eighth Army and OSS wartime service; "
    "they may share family information. The AFS archive's personal entry gives the older namesake's life dates "
    "alongside WWII service. AFS's own 2006 list assigns the same unit to a deceased Harcourt Amory, Jr. "
    "This may be a conflation. The notices do not establish formal British enlistment rather than operational "
    "attachment, the date of entry into OSS, or a direct transition from any specific organization."
)
NEXT = (
    "Read the Box 312 personnel file and the original AFS CM 41 enrollment and release papers; "
    "distinguish the two generations before attributing the wartime volunteer or military assignment."
)


def build():
    def src(key, url, title, creator, repository, date, locator, quality):
        return dict(source(P + key, url, title, creator, repository, date, locator, quality), access_date=DATE)

    sources = [
        dict(official()[0], key=P + "index", access_date=DATE,
             locator="Printed p. 193, row 13", archival_identifier="RG 226, Entry A1-224, Box 312"),
        src("roster", "https://digitalcollections.hoover.org/internal/media/dispatcher/270979/full#page=8",
            "Report on Third War Area Activities", "OSS China Theater, SI Branch", "Hoover Institution Library & Archives",
            "1945-05-12", "PDF pp. 1 and 8; Roster of American Personnel, Research and Analysis team; digital object 270979", A),
        src("palm", "https://www.legacy.com/us/obituaries/tcpalm/name/harcourt-amory-obituary?id=26172559",
            "Harcourt Amory obituary (TC Palm)", None, "TC Palm, via Legacy", "2006-03-09",
            "Biographical paragraph; identifies the 1924 birth year and OSS service in China", C),
        src("nyt", "https://www.legacy.com/us/obituaries/nytimes/name/harcourt-amory-obituary?id=29647746",
            "Harcourt Amory death notice (The New York Times)", None, "The New York Times, via Legacy", "2006-03-08",
            "Wartime service and education sentence; may be based on the same family information as the TC Palm notice", C),
        src("afs", "https://the-afs-archive.org/people-in-afs/article/amory-harcourt-jr-2-0032",
            "Amory, Harcourt, Jr. — People in AFS", "Archives of the American Field Service", "The AFS Archive",
            None, "Life dates, education and WWII File fields; dates and unit must not be treated as a resolved match", B),
        src("janus", "https://embed-rech-01.dialog.cm/afsvm/docs/janus_2006",
            "The Janus, September 2006", "AFS International Archives and Communications", "AFS International",
            "2006-09", "WWII Last Post 2005–2006, entry under Amory (CM 41); digital periodical mirror", B),
        src("crimson", "https://www.thecrimson.com/article/1914/12/5/junior-dance-committee-appointed-pthe-following/",
            "Junior Dance Committee Appointed", "The Harvard Crimson", "The Harvard Crimson",
            "1914-12-05", "Opening paragraph; older Harcourt Amory, Jr. documented before the younger candidate's birth", C),
        src("brooks", "https://www.brooksschool.org/about/mission-history", "Mission & History", "Brooks School",
            "Brooks School", None, "The School's History; North Andover school opened in 1927", B),
    ]

    def ref(key, relation="supports"):
        return dict(source_key=P + key, support_type=relation)

    org = dict(key=P + "afs-org", organization_id="393fb75c-520a-5a51-91d6-0df0f0983f58",
               canonical_name="American Field Service", historical_name="American Field Service",
               organization_type="volunteer ambulance service", sector="labor_nonprofit_and_religion",
               country="United States", aliases=["AFS", "American Field Service ambulance corps"],
               active_dates="1914-present; wartime ambulance service before later educational mission",
               normalization_notes="Paul Ullman's relationship is recorded as volunteering, not employment.")
    common = dict(person_id=PERSON, claim_confidence="medium", source_quality=B, publication_status="needs_review")
    aff = dict(common, key=P + "afs-lead", organization_key=org["key"],
               organization_name_as_found="American Field Service", relationship_type="volunteer",
               identity_confidence="probable", date_precision="Wartime, exact dates not established",
               pre_oss_temporal_basis="temporal_relation_uncertain", research_notes=TIMING)
    claims = [
        dict(common, key=P + "identity", claim_type="identity", source_quality=A,
             publication_status="publish_qualified",
             claim_text="The two name fields may be reversed. A wartime OSS roster in China lists Harcourt Amory, Jr.; the generational match needs review.",
             evidence_paraphrase="The roster puts the name in ordinary order on the Research and Analysis team. The index puts the two name elements in opposite columns.",
             identity_match_assessment=MATCH, match_notes=MATCH,
             temporal_assessment="The wartime report is dated May 12, 1945; it does not give the date he entered OSS.",
             sources=[ref("index"), ref("roster"), ref("palm"), ref("afs", "context_only"), ref("crimson", "context_only")]),
        dict(common, key=P + "afs-claim", affiliation_key=aff["key"], claim_type="other_pre_oss_affiliation",
             claim_text="The younger candidate reportedly served in the American Field Service before OSS; unit and transfer are not verified.",
             evidence_paraphrase="The 2006 notices list the AFS and British Eighth Army. The AFS directory and memorial material require reconciliation before accepting the unit or the service sequence.",
             identity_match_assessment=MATCH, match_notes=MATCH, temporal_assessment=TIMING,
             sources=[ref("palm"), ref("nyt"), ref("janus"), ref("afs", "contradicts"), ref("brooks", "context_only"), ref("roster", "context_only")]),
    ]
    updates = [dict(person_id=PERSON, identity_status="probable", identity_evidence=MATCH,
                    name_variants=["Harcourt Amory, Jr."], manual_review_required=True,
                    archival_review_priority="high", research_status="needs_identity_review", next_action=NEXT)]
    attempts = [dict(key=P + "attempt-13", person_id=PERSON, source_adapter="manual_primary_source_review",
                     query_text='Page 193/13, Box 312: "Amory Harcourt Jr." and "Harcourt Amory Jr." OSS, China, AFS, Eighth Army, Harvard; NARA, CIA and LoC site queries.',
                     query_variant_type="transposed_name_and_namesake_review", attempt_number=1,
                     started_at=DATE + "T14:03:00-05:00", completed_at=DATE + "T14:05:00-05:00",
                     outcome="source_reviewed", sources_reviewed=8, candidate_sources_rejected=2,
                     rejection_reasons="Do not import the older namesake's banking or the younger candidate's postwar executive-search job. Neither is verified as the indexed person's pre-OSS employer.",
                     research_notes=TIMING, next_action=NEXT, research_agent_version=VERSION)]
    return dict(bundle_version=VERSION, reviewer="Before OSS page 193 archival reviewer", sources=sources,
                organizations=[org], affiliations=[aff], claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
