"""Rebuild the 19 reviewed page 190 filings and the Hayden alias decision."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE
from scripts.generate_batch1097_page187_opening import C

P = "b1100-p190-focus-"
VERSION = "before-oss-b1100-p190-focus-v1"
REVIEWER = "Before OSS page 190 focused evidence reviewer"
OUTPUT = ROOT / "research/evidence-page190-alias-army-and-hamblet_batch-1100_2026-11-29.json"
DECISIONS = ROOT / "research/army_and_identity_review_decisions_2026-11-29_batch1100_focused.csv"
HALTERMAN = "ee8ab3e1-0275-5d53-a1fa-7f7af7626ab2"
HAMAGUCHI = "e41f17a7-ee6e-550d-9e05-64f4c0cec71a"
HAMAGUCHI_ARMY = "8315c212-0338-5a28-8567-157e336b57a6"
DOCTOR_ID = "c7b2f044-9e84-5e2e-8eaa-cba01581d249"
HAMILTON_ALIAS = "f070df1c-6d1d-552e-8272-257acc64d78c"
HAYDEN = "f02c5c3b-b8ff-5cb8-990d-3735dbbe0e19"
INDEX_FILE = "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf"
MATCH = ("A dated official Army record agrees on the indexed name and nonshared protected comparison field. "
         "The civilian code does not identify an employer or OSS transfer.")
HAMAGUCHI_MATCH = ("The Army and language-school registry both use Herbert H. Hamaguchi and agree with the index on the nonshared "
                   "protected comparison field. The original OSS index reads Herbert L.; H is retained as a corroborated variant, not a replacement.")
HAYDEN_MATCH = ("NARA’s NAID 2175283 explicitly identifies Sterling Hayden as Captain John Hamilton and names Boxes 308 and 320. "
                "The printed Box 308 entry gives Captain and USMCR; the Box 320 entry gives Sterling W Hayden. "
                "The Marine Corps Museum independently corroborates both names and the Marine Corps Reserve connection.")

ARMY = (
    (5, "bae8f5b6-fa49-51f6-841c-eea3c7320380", "Thomas D. Halterman", 307, "81ad60ad-357b-5177-b162-fa99c7c6c56b", "1943-03-26", "992", 304, "student",
     "No school or employment is named. Same-surname service entries and undated genealogy could not corroborate a particular institution."),
    (9, "8c2aee87-c245-5baa-8d6c-a35bfbd46d87", "Hans A. Halverson", 307, "adb2dc8b-2dc4-5947-bcb9-ea1e2908d9e1", "1943-02-17", "000", None, None,
     "No reliable label for the three-zero value was established; this is not evidence of unemployment. Earlier uninitialed or differently spelled entries are unlinked."),
    (20, "b696a687-0319-52e8-a70e-e134a102debb", "Ray Hambrick", 308, "f85f3003-615a-5820-850a-4bc62964594f", "1942-05-04", "999", None, None,
     "The unclassified code does not establish a trade. A younger Korean War namesake and service entries with different names were not attributed."),
    (25, "87b39cb3-5e1e-53da-957d-ad4ceb8afa1f", "Joseph G. Hamel", 308, "0c3be937-74e5-5763-b450-17b5634387ca", "1946-04-16", "590", None, None,
     "The matched entry is dated April 1946, after OSS dissolution. The coded occupation is not assigned to his earlier career without independent dating."),
    (26, "ecde11d2-d9e5-565d-b9e3-747834f74c10", "Robert Hamel", 308, "9360257d-effa-5624-afcd-80c5b546cd65", "1944-01-17", "992", 304, "student",
     "The student field does not identify a school or employment. Other Robert Hamel references do not independently verify his schooling."),
    (27, "2952f4f0-6de3-5965-b8fb-f00e3b8979ba", "George P. Hamer", 308, "77a01d29-b056-5975-a507-381f1b26d595", "1940-09-16", "432", 173, "cabinetmaker",
     "The full given name, surname and nonshared protected field agree; the Army entry omits rather than contradicts P. The occupation is qualified; no shop is named."),
    (30, "371fda29-05e5-5030-8e57-e2abd3a347fa", "Edward M. Hamilton", 308, "ea864582-3813-5e5b-8c85-b05f6a8bbe77", "1942-04-17", "677", 174,
     "metal filing, grinding, buffing or polishing", "The printed 4, 6–77 category is broad and does not establish a machine shop, a company, or an exact task."),
    (37, "aa38fdaf-9c60-504f-ae55-8230e549f062", "Ira Curtis Hamilton Jr.", 308, "016ea407-2573-5b8e-9bdd-5fafb0871828", "1942-11-04", "992", 304, "student",
     "No institution or payroll employment is named. Different Ira Hamilton biographies do not supply a school for this indexed person."),
    (40, "d0e4b3a4-ae65-587d-9075-8294274b2117", "John F. Hamilton", 308, "d23c0cc0-0d22-5dc7-8f91-e929c4734fb4", "1942-03-23", "002", 170, "actor",
     "Neither the actor code nor the short name supports a production, company, or match to the Marine captain in the preceding row. Same-name theatrical biographies remain leads."),
)
OPEN = (
    (8, "211e97fa-08db-58d7-a168-1bbb4918b3cb", "John I. Halversen", 307, "Halversen/Halvorsen, John I., Army and prewar work",
     "The official Army candidate uses Halvorsen and matches the protected field. No independent wartime source resolves the surname vowel, and no occupational code is transferred.",
     "probable", "d6cf83b2-2780-5b2c-9fa2-b7330c81c770", "probable"),
    (11, "c55b9fec-30ab-5a79-bcb4-12746ba4e7dc", "Kostas Halzedos", 305, "Kostas/Costas Halzedos and Haldezos, sergeant, wartime and prewar employment",
     "The nonshared protected field is consistent with the Army candidate, but the names have a consonant transposition. Genealogical discovery did not independently corroborate the spelling or earlier work.",
     "probable", "1229953b-e246-5341-a335-e1df2545c17c", "probable"),
    (17, "d413b99e-79dc-5b2e-a862-b8da37fc4fc5", "Ernestine Hambeurg", 308, "Ernestine Hambeurg or Hamburg with and without A, civilian archives and employment",
     "The two printed spellings share Box 308; neither has a protected comparison field. Searches also treat Hamburg as a place and do not provide a second personal corroborator.",
     "ambiguous", None, None),
    (19, "29c7da2e-247a-5b36-b377-22fb73422646", "John P. Hamblet", 308, "John P. and J. P. Hamblet, Major, wartime roster and earlier employer",
     "The wartime roster identifies John B. Hamblet, not P. Neither the same rank and box nor an uninitialed interview connects P to the physician. No occupation or duplicate resolution is assigned.",
     "ambiguous", None, None),
    (22, "c9fa2d39-b221-59d7-9368-baa71ff850dc", "Ernestine A. Hamburg", 308, "Ernestine A., Hamburg, Hambeurg and Hambourg variants, period employment",
     "The index supplies an A here but not in the nearby Hambeurg filing. Contemporary place-name and foreign newspaper matches do not establish identity, nationality, or employer.",
     "ambiguous", None, None),
    (24, "036aa50d-9ef9-58c2-b68f-7c93d145c2f1", "Rockford W. Hamed", 308, "Rockford W., R. W. Hamed, Army candidates and period employer",
     "The Army crosswalk yields a wholly different given and family name despite the protected-field agreement. Reject occupational attribution; this may be a transcription or linking error.",
     "conflicting", "e175f781-7e01-5b13-b671-b7de38ad7422", "rejected"),
)


def build():
    parts = [dict(item, key=P + slug, access_date=DATE)
             for item, slug in zip(official(), ("index", "army", "tech", "code"), strict=True)]
    parts[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 305, 307–308",
                    locator="Printed PDF p. 190, compared against name and box columns",
                    rights_notes="Original spellings and separate source rows preserved; protected identifiers withheld.")
    parts[3].update(locator="Physical PDF pp. 170, 173, 174 and 304, civilian occupation classifications")

    def src(key, url, title, creator, holder, date, locator, quality, **attrs):
        return dict(source(P + key, url, title, creator, holder, date, locator, quality), access_date=DATE, **attrs)

    parts += [
        src("hayden-index", INDEX_FILE, "OSS Personnel Files from Excel", "National Archives", "National Archives", "2010-12-23",
            "Printed p. 199 row 12: Sterling W Hayden, Box 320", A, archival_identifier="RG 226, Entry A1-224, Box 320"),
        src("hayden-file", "https://catalog.archives.gov/id/2175283", "Sterling Hayden, also Captain John Hamilton",
            "Office of Strategic Services; archival introduction by National Archives", "National Archives", None,
            "Digitized personnel selection, PDF p. 1: alternate name, grade and Boxes 308 and 320", A, archival_identifier="NAID 2175283"),
        src("hayden-museum", "https://www.usmcmuseum.com/uploads/6/0/3/6/60364049/john_hamilton.pdf",
            "John Hamilton (Sterling Hayden) – OSS", "National Museum of the Marine Corps", "National Museum of the Marine Corps", None,
            "Opening career summary and pre-enlistment paragraphs: Paramount Pictures contract, two films, and later shipping arrangement", B),
        src("afi-virginia", "https://catalog.afi.com/Film/26977-VIRGINIA", "Virginia", "American Film Institute", "AFI Catalog", None,
            "Production and cast credits and historical note on first role and studio name variant", B),
        src("afi-bahama", "https://catalog.afi.com/Film/26608-BAHAMA-PASSAGE", "Bahama Passage", "American Film Institute", "AFI Catalog", None,
            "Production company, dates and cast credit", B),
        src("hamblet-roster", "https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full",
            "OSS personnel roster in the Millard Preston Goodfellow papers", "Office of Strategic Services",
            "Hoover Institution Library & Archives", None, "Roster item 242, Captain John B. Hamblet, Algiers; identity context", A,
            archival_identifier="HIA-GOODFELLOW-4-A-9-10-7"),
        src("hamblet-oral", "https://cdm16998.contentdm.oclc.org/digital/api/collection/p16998coll27/id/5896/download",
            "Interview with John Hamblet, November 9, 2006", "John Hamblet, interviewed by Donald Crews",
            "CONTENTdm digital collection p16998coll27", "2006-11-09",
            "Opening interview: Reserve duty, McGill study, internship and residency, October 1942 activation and 1943 move to OSS", B,
            archival_identifier="CONTENTdm collection p16998coll27, transcript item 5896"),
        src("hamblet-cia", "https://www.cia.gov/resources/csi/static/Fighting-Doctors-of-OSS.pdf",
            "The Fighting Doctors of the Office of Strategic Services", "Lester E. Bush; edited by Randy P. Burkett",
            "Studies in Intelligence, vol. 62, no. 3", "2018-09",
            "Endnote on interviews with John Hamblet, surgeon with the French and China groups; identity context only", C),
        src("halterman-1938", "https://www.govinfo.gov/content/pkg/GPO-CRECB-1938-pt6-v83/pdf/GPO-CRECB-1938-pt6-v83-10.pdf",
            "Congressional Record, Senate, 1938", "United States Senate", "U.S. Government Printing Office", "1938",
            "Official nomination list; First Lieutenant Harry Warren Halterman, Infantry", A),
        src("halterman-1945", "https://www.congress.gov/79/crecb/1945/05/24/GPO-CRECB-1945-pt4-14.pdf",
            "Congressional Record, Senate, May 24, 1945", "United States Senate", "Library of Congress", "1945-05-24",
            "Harry Warren Halterman’s line in the Infantry officer appointments; identity corroboration only", A),
        src("halterman-press", "https://newspaperarchive.com/bath-independent-mar-13-1941-p-4/",
            "Major Halterman Promoted and Appointed Regimental XO", None, "The Bath Independent; digitized newspaper index", "1941-03-13",
            "Printed p. 4, service lead consulted for an earlier grade; original orders not reviewed", C),
        src("hamaguchi-mis", "https://www.javadc.org/MISLS%20Registry%2002-02-03.pdf",
            "Military Intelligence Service Language School Registry 1941–46",
            "Seiki Oshiro, Paul Tani and Grant Ichikawa", "Japanese American Veterans Association", None,
            "Printed p. 24, entry 902; registry does not establish an OSS transfer; protected field withheld", B),
    ]

    def org(key, formal, historic, typ, sector, country, **details):
        return dict(key=P + key, canonical_name=formal, historical_name=historic, organization_type=typ,
                    sector=sector, country=country, **details)

    organizations = [
        org("paramount", "Paramount Pictures", "Paramount", "motion picture studio", "arts_and_culture", "United States",
            organization_id="95fa3b54-ac96-548a-95a4-f85449c459f4", aliases=["Paramount Studios"],
            normalization_notes="The historical studio name as found is preserved; no modern successor substitution is made."),
        org("army", "United States Army", "U.S. Army", "military service", "military", "United States",
            organization_id="28a26f92-78af-5a1a-9c09-a843eb5975b4"),
        org("amc", "United States Army Medical Corps", "U.S. Army Medical Corps", "United States Army medical corps", "military", "United States",
            organization_id="684d8dc3-57fe-51f0-88a2-084514015c8f", aliases=["Army Medical Corps", "Medical Corps, United States Army"],
            active_dates="1818-present; historical Second World War name preserved",
            normalization_notes="Modeled as a military organization, not a civilian medical employer."),
        org("mcgill", "McGill University", "McGill Medical School", "university", "academia_and_research", "Canada",
            aliases=["McGill Medical School"], city="Montreal", state_or_region="Quebec",
            normalization_notes="Source refers to medical school; this is a student affiliation, not employment."),
    ]
    claims, affiliations, people, attempts, decisions = [], [], [], [], []
    decisions.append(("person_entity", HAMILTON_ALIAS, "merge_into:" + HAYDEN, HAYDEN_MATCH))

    def ref(slug, locator=None, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def claim(row, pid, box, key, match, text, paraphrase, timing, links, *, conf="high", pub="published", quality=A, kind="identity", aff_key=None):
        claims.append(dict(key=P + key, person_id=pid, claim_type=kind, affiliation_key=aff_key, claim_text=text,
                           evidence_paraphrase=paraphrase, identity_match_assessment=match, match_notes=match, temporal_assessment=timing,
                           claim_confidence=conf, publication_status=pub, source_quality=quality,
                           sources=[*links, ref("index", f"Printed PDF p. 190, row {row}, Box {box}", True)]))

    def aff(row, pid, box, key, match, work, typ, text, paraphrase, timing, links, *, organization=None, original=None,
            start=None, end=None, precision=None, basis="documented_prewar", immediate=False, conf="high", pub="published",
            quality=A, identity="high_confidence", city=None, region=None, country=None):
        aid = P + key
        affiliations.append(dict(key=aid, person_id=pid, organization_key=P + organization if organization else None,
                                 organization_name_as_found=original, role_title=work, relationship_type=typ,
                                 employer_name_status="named" if typ == "employment" else None,
                                 occupation=work if typ in {"employment", "unknown"} else None,
                                 start_date=start, end_date=end, date_precision=precision,
                                 city=city, state_or_region=region, country=country, immediate_pre_oss=immediate, last_civilian_pre_service=False,
                                 pre_oss_temporal_basis=basis, identity_confidence=identity, claim_confidence=conf,
                                 publication_status=pub, source_quality=quality, research_notes=timing))
        kind = "immediate_pre_oss_affiliation" if immediate else "occupation" if typ == "unknown" else "other_pre_oss_affiliation"
        claim(row, pid, box, key, match, text, paraphrase, timing, links, conf=conf, pub=pub, quality=quality, kind=kind, aff_key=aid)

    def record(row, pid, name, box, status, identity, match, query, notes, count, action, *, attempt=1, reject=None, **attrs):
        people.append(dict(person_id=pid, identity_status=identity, research_status=status, identity_evidence=match,
                           archival_review_priority="high" if status != "verified_employer_found" else "medium",
                           next_action=action, manual_review_required=status not in {"verified_employer_found", "occupation_only_found"}, **attrs))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 190/{row}, Box {box}: "{name}"; {query}.',
                             query_variant_type="source_linkage_pre_oss_chronology_and_occupation", attempt_number=attempt,
                             started_at=DATE + "T12:24:00-05:00", completed_at=DATE + "T12:31:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, research_notes=notes, candidate_sources_rejected=int(bool(reject)),
                             rejection_reasons=reject, next_action=action, research_agent_version=VERSION))

    for row, pid, name, box, cid, stamp, code, page, job, note in ARMY:
        match = MATCH if row != 27 else (
            "Army given name, surname, and the nonshared protected comparison field agree. The entry omits the middle initial rather than contradicting it.")
        decisions.append(("candidate_match", cid, "accepted", match))
        timing = "The date records an Army entry, not a civilian employment interval or assignment into OSS."
        link = [ref("army", f"Army entry dated {stamp}; protected field withheld"), ref("tech", context=True)]
        if page:
            is_student = job == "student"
            aff(row, pid, box, f"army-{row}", match, job, "student" if is_student else "unknown",
                f"The {stamp} Army entry records the civilian category {job}.", f"Code {code} in the official Army record. {note}",
                timing, [*link, ref("code", f"Physical p. {page}; civilian category {code}")],
                start=stamp, end=stamp, precision="Army-entry observation only", conf="medium", pub="publish_qualified", basis="temporal_relation_uncertain")
        else:
            claim(row, pid, box, f"army-unassigned-{row}", match, "The matched Army entry does not establish earlier employment.",
                  note, timing, link, conf="medium", pub="publish_qualified")
        record(row, pid, name, box, "occupation_only_found" if page and job != "student" else "requires_archival_review",
               "high_confidence", match, f"exact and available name variants; official Army record {stamp}, printed codebook and earlier work or school",
               note, 4, f"Review Box {box} for a dated workplace or educational institution and the actual OSS assignment sequence.")

    for row, pid, name, box, query, note, ident, cid, assessment in OPEN:
        status = "conflicting_sources" if ident == "conflicting" else "needs_identity_review"
        if cid:
            decisions.append(("candidate_match", cid, assessment, note))
        if row in {8, 11, 24}:
            claim(row, pid, box, f"id-gap-{row}", note, "A matching comparison field alone does not resolve the spelling or identity.",
                  note, "No earlier occupation or named employer attributed.",
                  [ref("army", "Candidate record; protected field withheld")],
                  conf="conflicting" if ident == "conflicting" else "low", pub="conflicting" if ident == "conflicting" else "withheld_low_confidence")
        elif row in {17, 19, 22}:
            other = {17: "p. 190 row 22, Hamburg", 19: "p. 190 row 18, John B. Hamblet", 22: "p. 190 row 17, Hambeurg"}[row]
            claim(row, pid, box, f"separate-{row}", note, "The neighboring filing is not treated as an identified duplicate.",
                  f"The comparison is with {other}; original entries remain separate.",
                  "Same box without independent corroboration establishes neither identity nor employment.",
                  [ref("hamblet-roster", context=True)] if row == 19 else [], conf="medium", pub="publish_qualified")
        record(row, pid, name, box, status, ident, note, query, note, 2 if cid or row == 19 else 1,
               f"Inspect the printed entry and Box {box} file for independently matching identity and earlier civilian work.",
               reject=note if row in {19, 24} else None)

    hm = ("The indexed Harry W. Halterman has the same initials and officer designation as wartime records. The 1938 and "
          "1945 Senate records name Harry Warren Halterman in the Infantry, and the 1941 press item matches his advance to major.")
    aff(4, HALTERMAN, 307, "halterman-infantry", hm, "Infantry officer", "military_assignment",
        "Harry Warren Halterman was serving as a U.S. Army Infantry officer before wartime OSS service.",
        "The 1938 Congressional Record lists him as a first lieutenant, Infantry; a later Senate listing corroborates the branch and officer identity.",
        "The 1938 listing is a prewar observation. No regiment, exact OSS transfer, or final civilian employer is established.",
        [ref("halterman-1938"), ref("halterman-1945", context=True), ref("halterman-press", context=True)], organization="army", original="U.S. Army",
        start="1938", precision="1938 officer observation, not appointment start date", country="United States")
    record(4, HALTERMAN, "Harry W. Halterman", 307, "requires_archival_review", "high_confidence", hm,
           "Harry W. and Harry Warren Halterman, US Army register, 1938 and 1945 Senate officer records and 1941 press",
           "Military service is established but not an immediate transfer. A separate younger namesake is not the officer.",
           4, "Review Box 307 and prewar Infantry assignment orders for specific unit and OSS transition.", name_variants=["Harry Warren Halterman"])

    decisions.append(("candidate_match", HAMAGUCHI_ARMY, "accepted", HAMAGUCHI_MATCH))
    aff(16, HAMAGUCHI, 308, "hamaguchi-student", HAMAGUCHI_MATCH, "student", "student",
        "The March 1943 Army record classified Hamaguchi as a student on entry.",
        "The matched Army field is code 9–92. The registry independently agrees on Herbert H. and the comparison field, apart from the index’s L.",
        "Army entry is a single observation. The later military student registry is not the name of his civilian school or the immediate OSS predecessor.",
        [ref("army", "25 March 1943 Army entry; protected field withheld"), ref("code", "Physical PDF p. 304; 9–92 students"),
         ref("hamaguchi-mis", context=True), ref("tech", context=True)], start="1943-03-25", end="1943-03-25",
        precision="Army-entry observation only", basis="temporal_relation_uncertain", conf="medium", pub="publish_qualified")
    record(16, HAMAGUCHI, "Herbert L. Hamaguchi", 308, "requires_archival_review", "high_confidence", HAMAGUCHI_MATCH,
           "Herbert L. and Herbert H. Hamaguchi, Army entry, July 1943 military language school registry and earlier civilian employment",
           "Registry names the Savage class and a wartime unit, but not an OSS transfer. Army student code does not establish a civilian school or named job.",
           4, "Check Box 308 for the printed initial, civilian school and dated personnel or liaison records.", name_variants=["Herbert H. Hamaguchi"])

    hb = ("The wartime OSS roster identifies Captain John B. Hamblet at Algiers. The oral-history narrator recounts service as a physician with "
          "the French group; the later CIA history independently identifies John Hamblet as that surgeon. John P.’s separate filing is not linked.")
    aff(18, DOCTOR_ID, 308, "hamblet-mcgill", hb, "medical student", "student",
        "John B. Hamblet later recalled attending medical school at McGill before wartime active duty.",
        "The interview describes McGill followed by internship and residency, and then a move to active duty in October 1942.",
        "The sequence places study before military recruitment. Exact study dates, award date and institution of residency are not documented here.",
        [ref("hamblet-oral"), ref("hamblet-roster", context=True)], organization="mcgill", original="McGill Medical School",
        precision="Before October 1942; attendance dates unknown", city="Montreal", region="Quebec", country="Canada",
        conf="medium", pub="publish_qualified", quality=B)
    aff(18, DOCTOR_ID, 308, "hamblet-training", hb, "internship and residency training", "unknown",
        "Hamblet recalled completing internship and residency training before going on active duty.",
        "The opening interview names the training but not the hospital, start dates, or compensation.",
        "Training preceded full-time activation; a hospital employer is not inferred.",
        [ref("hamblet-oral")], precision="Before October 1942; employer and dates unspecified", conf="medium", pub="publish_qualified", quality=B)
    aff(18, DOCTOR_ID, 308, "hamblet-army", hb, "active-duty Army medical officer", "military_assignment",
        "Hamblet joined OSS from active-duty Army medical service in 1943.",
        "He reported activation in October 1942 and receiving orders after a recruitment interview at Camp Edwards. The roster and history corroborate wartime OSS service.",
        "This is a first-person account of the military pathway, not of a specific hospital unit or transfer day.",
        [ref("hamblet-oral"), ref("hamblet-roster", context=True), ref("hamblet-cia", context=True)], organization="amc", original="Medical Corps",
        start="1942-10", precision="Activation month reported; OSS transfer year 1943", basis="explicit_immediate", immediate=True,
        city="Camp Edwards", region="Massachusetts", country="United States", quality=B)
    record(18, DOCTOR_ID, "John B. Hamblet", 308, "requires_archival_review", "high_confidence", hb,
           "B and P Hamblet spellings, official roster, 2006 first-person account, prewar McGill education and civilian training",
           "Keeps student, internship/residency and Army predecessor distinct. The retrospective oral history does not identify the prewar hospital employer.",
           4, "Inspect Box 308 and McGill alumni records for exact years and the hospital that employed him, if any.")

    aff(39, HAYDEN, 308, "hayden-paramount", HAYDEN_MATCH, "motion-picture actor", "employment",
        "Sterling Hayden, indexed as Captain John Hamilton under a service name, worked under contract for Paramount Pictures before his wartime service.",
        "The Marine Corps Museum describes the studio contract and two films. AFI identifies rehearsal and production in 1940–41 and credits him in both Paramount productions.",
        "The early Paramount contract predates the Marine Corps and OSS. Later studio work is excluded; the intervening shipping arrangement makes a last civilian employer assertion unwarranted.",
        [ref("hayden-museum"), ref("afi-virginia"), ref("afi-bahama"), ref("hayden-file", context=True), ref("hayden-index", context=True)],
        organization="paramount", original="Paramount Pictures", start="1940", end="1941",
        precision="Years of documented production; not contract execution or termination dates",
        identity="confirmed", quality=B, city="Hollywood", region="California", country="United States")
    record(39, HAYDEN, "Captain John Hamilton / Sterling W Hayden", 308, "verified_employer_found", "confirmed", HAYDEN_MATCH,
           "NAID 2175283 and both indexed boxes; Marine Corps Museum biography and AFI prewar production records",
           "Alias parent and both filings linked with a review decision, not inferred from an uninitialed name. Keeps previously documented Marine Corps Reserve affiliation and other roles.",
           6, "Review the shipping arrangement for a defensible last civilian affiliation; do not infer completion of work from a historical contract.",
           attempt=2, name_variants=["John Hamilton", "Sterling Hayden", "Sterling W Hayden", "Stirling Hayden"],
           personnel_category="commissioned_marine_corps_officer", commissioned_officer=True)

    return dict(bundle_version=VERSION, reviewer=REVIEWER, sources=parts, organizations=organizations, claims=claims,
                person_updates=people, affiliations=affiliations, research_attempts=attempts), decisions


if __name__ == "__main__":
    payload, reviews = build()
    EvidenceBundle.model_validate(payload)
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows((typ, cid, status, note, REVIEWER, 1) for typ, cid, status, note in reviews)
