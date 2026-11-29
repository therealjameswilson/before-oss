"""Rebuild four focused first reviews on printed OSS index page 189."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE, MATCH
from scripts.generate_batch1097_page187_opening import C

P = "b1099-p189-open-"
REVIEWER = "Before OSS page 189 focused reviewer"
OUTPUT = ROOT / "research/evidence-page189-halle-halperin-opening_batch-1099_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1099_opening.csv"
KAY = "851ac489-7f13-558e-b2a7-7b4b85aa39bd"
MORRIS = "cf4d8cc0-9f22-57e5-a919-162941b6c4c2"
HALPERIN = "7eb52325-654b-5907-9e1b-7d8b5e31f789"
THOMAS = "862275e4-2c1b-52a6-8a11-5fc73c54fe30"
MORRIS_ARMY = "5e5d7e9c-8c8a-542d-8ae1-34d833076826"
THOMAS_ARMY = "a1bc13c5-b545-57f8-aa91-81ddf4105ebd"
KAY_MATCH = ("The indexed Katherine M. Halle matches the Kennedy Library’s full Katherine Murphy Halle and Kay alias. "
             "The National Archives accession and WGAR’s own station filing independently connect Kay Halle’s radio work to OSS service.")
MORRIS_MATCH = ("The exact distinctive name and nonshared Army comparison field link the index entry to the 1943 record. "
                "The scholarly obituary independently agrees on Army service after engineering study at City College; it does not identify the dates of OSS service.")
HALPERIN_MATCH = ("The doctoral title and name in the index match a 1960 federal career summary that specifies Maurice Hyman Halperin, "
                  "a doctorate and OSS work. A separately released federal profile corroborates the Oklahoma, COI and OSS affiliations.")


def build():
    sources = [dict(item, key=P + slug, access_date=DATE) for item, slug in zip(official(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 306–307", locator="Printed PDF p. 189")
    sources[3].update(locator="Physical p. 304, Code No. 30, 9 92 students")
    def src(slug, url, title, creator, publisher, date, locator, quality, **extra):
        return dict(source(P + slug, url, title, creator, publisher, date, locator, quality), access_date=DATE, **extra)
    sources.extend((
        src("nara-kay", "https://www.archives.gov/research/accessions/2006-quarter-4", "New Accessions and Openings for the 4th Quarter FY 2006",
            "National Archives", "National Archives and Records Administration", "2006",
            "John F. Kennedy Library; accession to Personal Papers of Kay Halle; press, broadcasting and OSS chronology", A),
        src("oral-kay", "https://static.jfklibrary.org/em238q4c2ayj218bvf385d87j03aku6f.pdf",
            "Kay (Katherine Murphy) Halle Oral History Interview, JFK #1", "Kay Halle, interviewed by William M. McHugh",
            "John F. Kennedy Presidential Library and Museum", "1967-02-07", "Transcript cover and catalog name; identity only", A),
        src("wgar", "https://www.worldradiohistory.com/Archive-File-Cabinet/WGAR-1948-License-Renwal-1.pdf",
            "WGAR license renewal: program staff and history exhibit", "WGAR", "World Radio History, station filing scan", None,
            "Kay Halle section: joins staff in 1939, works in OSS, returns to part-time broadcasting after the war", B),
        src("kiparsky", "https://web.stanford.edu/~kiparsky/Papers/halle_obituary.pdf", "Morris Halle (1923–2018)", "Paul Kiparsky",
            "Studia Metrica et Poetica", "2018", "First paragraph: two years of engineering at City College before Army service", C),
        src("senate", "https://www.govinfo.gov/content/pkg/GPO-CRECB-1960-pt13/pdf/GPO-CRECB-1960-pt13-7-1.pdf",
            "Congressional Record, Senate, August 26, 1960; federal career summary of Maurice Hyman Halperin",
            "United States Senate", "U.S. Government Printing Office", "1960-08-26",
            "Attachment A, career summary §§ 1–4: faculty, sabbatical, COI and OSS", A),
        src("cia-profile", "https://www.archives.gov/files/research/jfk/releases/2022/104-10172-10112.pdf",
            "Federal biographical profile of Maurice Halperin", None, "National Archives, JFK Assassination Records Collection",
            None, "104-10172-10112, Maurice Halperin career lines; university appointment and COI analyst role only", A,
            archival_identifier="104-10172-10112"),
        src("chronicles", "https://gateway.okhistory.org/ark:/67531/metadc2017440/", "Maurice Halperin: From Sooner Subversive to Soviet Spy",
            "Landry Brewer", "The Chronicles of Oklahoma; Oklahoma Historical Society digital copy", "2018",
            "Prewar educational and faculty history, for employment chronology only", C),
    ))
    organizations = [
        dict(key=P + key, organization_id=oid, canonical_name=name, historical_name=hist, organization_type=kind,
             sector=sector, city=city, state_or_region=region, country="United States")
        for key, oid, name, hist, kind, sector, city, region in (
            ("wgar", None, "WGAR (Cleveland AM radio station)", "WGAR", "radio station", "journalism_and_media", "Cleveland", "Ohio"),
            ("ccny", "712fb18c-4920-5bec-ba7f-c4736c829bb7", "City College of New York", "City College of New York",
             "university", "academia_and_research", "New York", "New York"),
            ("ou", "d53c51c0-c0e8-564c-92fe-fcfb64c6fe33", "University of Oklahoma", "Oklahoma University",
             "university", "academia_and_research", "Norman", "Oklahoma"),
            ("coi", "7717ee63-f94b-59b6-a06e-5b0f44350338", "Coordinator of Information", "Office of the Coordinator of Information",
             "federal intelligence organization", "federal_government", "Washington", "District of Columbia"),
        )
    ]
    people, affiliations, claims, attempts = [], [], [], []

    def ref(slug, locator=None, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def record(row, box, pid, name, status, match, query, note, count, next_action, **extra):
        people.append(dict(person_id=pid, identity_status="high_confidence", identity_evidence=match, research_status=status,
                           archival_review_priority="high", manual_review_required=status in {"requires_archival_review", "needs_temporal_review"},
                           next_action=next_action, **extra))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 189/{row}, Box {box}: "{name}"; {query}.', query_variant_type="institutional_period_archive_earlier_work_review",
                             attempt_number=1, started_at=DATE + "T11:39:00-05:00", completed_at=DATE + "T11:43:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, research_notes=note, next_action=next_action,
                             research_agent_version="before-oss-b1099-p189-open-v1"))

    def claim(row, box, pid, slug, match, statement, evidence, timing, refs, *, kind="identity", aff=None, quality=A, conf="high", policy="published"):
        claims.append(dict(key=P + slug, affiliation_key=aff, person_id=pid, claim_type=kind, claim_text=statement,
                           evidence_paraphrase=evidence, temporal_assessment=timing, identity_match_assessment=match, match_notes=match,
                           sources=[*refs, ref("index", f"Printed PDF p. 189, row {row}, Box {box}", True)],
                           claim_confidence=conf, publication_status=policy, source_quality=quality))

    def aff(row, box, pid, slug, match, role, relationship, text, evidence, timing, refs, *, org=None, found=None,
            start=None, end=None, precision=None, city=None, basis="documented_prewar", immediate=False, quality=A,
            conf="high", policy="published"):
        key = P + slug
        affiliations.append(dict(key=key, person_id=pid, organization_key=P + org if org else None, organization_name_as_found=found,
                                 relationship_type=relationship, employer_name_status="named" if relationship == "employment" else None,
                                 role_title=role, occupation=role if relationship == "employment" else None, start_date=start, end_date=end,
                                 date_precision=precision, city=city, country="United States" if city else None, immediate_pre_oss=immediate,
                                 pre_oss_temporal_basis=basis, identity_confidence="high_confidence", claim_confidence=conf,
                                 source_quality=quality, publication_status=policy, research_notes=timing))
        claim(row, box, pid, slug, match, text, evidence, timing, refs, kind="immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
              aff=key, quality=quality, conf=conf, policy=policy)

    aff(29, 307, KAY, "kay-wgar", KAY_MATCH, "radio reporter and broadcaster", "employment",
        "Katherine “Kay” Murphy Halle worked on the staff of Cleveland’s WGAR radio station before her OSS service.",
        "The National Archives lists her 1938–1942 WGAR role and OSS work beginning in 1942. The station’s own filing says she joined the staff in 1939 and recalls wartime appearances.",
        "The role is documented by both sources. The disagreement about 1938 versus 1939 and potential overlap prevents an exact start date or an unqualified assertion that WGAR was her last civilian employer.",
        [ref("nara-kay"), ref("wgar"), ref("oral-kay", context=True)], org="wgar", found="WGAR",
        precision="Start year 1938 (accession) or 1939 (station); pre-OSS work documented through 1942 in accession", city="Cleveland")
    record(29, 307, KAY, "Katherine M. Halle", "verified_employer_found", KAY_MATCH,
           "Katherine Murphy and Kay Halle, prior radio and newspaper work, official personal-papers and station records",
           "WGAR staff is verified. Two earlier newspaper names are leads for item-level assignment dates. Conflicting start years and wartime appearances do not establish the exact immediate predecessor.", 4,
           "Check Box 307 and Kennedy Library papers for hiring dates, Cleveland News and Cleveland Press appointment records, and OSS entry chronology.",
           name_variants=["Katherine Murphy Halle", "Kay Halle"])

    aff(30, 307, MORRIS, "morris-student-code", MORRIS_MATCH, "student", "student",
        "The August 1943 Army entry records Morris Halle’s civilian status as student.",
        "The Army codebook identifies civilian category 9 92 as student. It does not name a school, salary or program.",
        "The date identifies the Army observation and not a continuous attendance or date of OSS assignment.",
        [ref("army", "28 August 1943 Army entry; protected field withheld"), ref("code"), ref("tech", context=True)],
        start="1943-08-28", end="1943-08-28", precision="Army-entry observation only", basis="temporal_relation_uncertain",
        conf="medium", policy="publish_qualified")
    aff(30, 307, MORRIS, "morris-ccny", MORRIS_MATCH, "engineering student", "student",
        "Morris Halle studied engineering at City College of New York before going into the Army.",
        "Paul Kiparsky’s biography identifies two years of City College study before the Army draft. The 1943 Army classification independently records student status but does not name the college.",
        "The academic affiliation predates Army service. Exact attendance dates and the subsequent OSS sequence remain to be verified.",
        [ref("kiparsky"), ref("army", "1943 student observation only", context=True)], org="ccny", found="City College, New York",
        precision="Two years before wartime Army entry; exact terms unknown", city="New York", quality=C, conf="medium", policy="publish_qualified")
    record(30, 307, MORRIS, "Morris Halle", "requires_archival_review", MORRIS_MATCH,
           "exact name, 1943 Army entry, City College engineering study, OSS and wartime affiliations",
           "Keeps Army-entry student code and independently documented college affiliation separate. MIT’s role is postwar; no earlier employer is claimed.", 4,
           "Review Box 307 for the specific Army-to-OSS relationship and names of any civilian employers.")

    aff(44, 307, HALPERIN, "halperin-ou", HALPERIN_MATCH, "professor of languages", "employment",
        "Maurice Hyman Halperin taught at the University of Oklahoma before his wartime federal service.",
        "The two federal career summaries identify an Oklahoma professorship from 1931 to 1941. The Senate attachment also records a 1942 reinstatement and continued sabbatical, which do not establish later teaching.",
        "1931–1941 is the documented teaching interval at year precision. The formal end of the appointment and any overlap with federal service are separate questions.",
        [ref("senate"), ref("cia-profile"), ref("chronicles", context=True)], org="ou", found="University of Oklahoma",
        start="1931", end="1941", precision="Years of teaching; 1942 sabbatical reinstatement noted separately", city="Norman")
    aff(44, 307, HALPERIN, "halperin-coi", HALPERIN_MATCH, "social science analyst", "government_assignment",
        "Maurice Hyman Halperin’s immediate institutional predecessor to the OSS was the Office of the Coordinator of Information.",
        "The archived federal profile identifies his 1941 analyst role. The Senate attachment links his service in COI and the OSS through the wartime Latin American research organization.",
        "The records document the COI-to-OSS pathway, not a personal transfer day. The university appointment is a separate earlier employer.",
        [ref("cia-profile"), ref("senate")], org="coi", found="Office of Coordinator of Information",
        start="1941", precision="Federal service year, not dated transfer orders", city="Washington", basis="strongly_date_bounded", immediate=True)
    record(44, 307, HALPERIN, "Maurice (Dr.) Halperin", "verified_employer_found", HALPERIN_MATCH,
           "Maurice and Maurice Hyman Halperin, original federal career summaries, University of Oklahoma and COI",
           "University of Oklahoma teaching and the COI pathway are distinct. Sabbatical reinstatement is not a later teaching job. Later federal or university employment is excluded.", 4,
           "Review Box 307 and published University of Oklahoma records for exact faculty appointment and leave dates, and original COI personnel orders.",
           name_variants=["Maurice Hyman Halperin"])

    th = MATCH + " The July 1942 civilian field is an unclassified code and does not supply a usable occupation."
    claim(20, 306, THOMAS, "thomas-indeterminate", th, "The dated matched Army entry does not establish a civilian occupation.",
          "The candidate agrees on the private comparison field, but the civilian occupation is unclassified. No employer is named.",
          "The July 1942 entry does not establish the earlier workplace or a transfer date.",
          [ref("army", "9 July 1942 Army entry; protected field withheld"), ref("tech", context=True)], conf="medium", policy="publish_qualified")
    record(20, 306, THOMAS, "Thomas F. Hall", "requires_archival_review", th,
           "Thomas F., Thomas Hall with Pfc., 1942 Army comparison and period employment",
           "Accepted identity comparison only. Indeterminate code 999 does not support an occupation; other Hall entries remain separate.", 3,
           "Inspect Box 306 for military chronology and a dated civilian workplace.")

    decisions = [(MORRIS_ARMY, "accepted", MORRIS_MATCH), (THOMAS_ARMY, "accepted", th)]
    return dict(bundle_version="batch-1099-p189-open-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", target, decision, rationale, REVIEWER, 1) for target, decision, rationale in decisions)
