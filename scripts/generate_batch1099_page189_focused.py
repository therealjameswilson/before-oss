"""Rebuild the seven focused employment, identity and conflict reviews on PDF page 189."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE
from scripts.generate_batch1097_page187_opening import C

P = "b1099-p189-focus-"
VERSION = "before-oss-b1099-p189-focus-v1"
REVIEWER = "Before OSS page 189 focused evidence reviewer"
OUTPUT = ROOT / "research/evidence-page189-wesleyan-sec-and-identity_batch-1099_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1099_focused.csv"

COHORT = {
    8: ("ba7c6584-eed5-5e50-8e30-4969fc9f5295", "Joseph C. Hall", 306),
    12: ("974c189c-8b46-5920-b654-f0f91d3b72cb", "Norris M. Hall", 306),
    35: ("b68cc7a8-7587-51c7-9365-e626e54be727", "R. Davis Halliwell", 307),
    40: ("aa9874e7-2893-5507-9bd2-c12a28a32e83", "Burton C. Hallowell", 307),
    43: ("bdc7b809-184e-53fa-a484-2c6a0d95c096", "Priscilla A. Hall-Warneke", 307),
    45: ("34586742-925d-5608-8b73-331132524656", "Nathan Halpern", 307),
    46: ("62c510fd-c5ac-593d-b542-10cc04e892a4", "Samuel Halpern", 307),
}
ARMY_CANDIDATES = {
    8: ("cbf52d86-c91c-5aaa-9f46-0c16089a5be4", "7bcd9881-637f-529e-b26b-c74e4373e76c"),
    12: ("465864b3-8b4d-5990-8e4c-67c5b13932a8", "cc1ab429-c08c-5f64-8f09-4d03ebcfd4d6", "6981c84e-cb9e-544f-8253-ce0c8bc6ca9c"),
}


def build():
    parts = [dict(item, key=P + slug, access_date=DATE)
             for item, slug in zip(official()[:3], ("index", "army", "tech"), strict=True)]
    parts[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 306–307",
                    locator="Printed PDF p. 189; reviewed name columns",
                    rights_notes="Original index spellings and filings are preserved. Full protected identifiers remain private.")

    def src(key, url, title, creator, publisher, date, locator, quality, **extra):
        return dict(source(P + key, url, title, creator, publisher, date, locator, quality), access_date=DATE, **extra)

    parts += [
        src("wes-finding-aid", "https://archives.wesleyan.edu/repositories/ua/resources/burton_c_hallowell_papers",
            "Burton C. Hallowell papers", "Wesleyan University Special Collections & Archives",
            "Wesleyan University", None, "Collection 1000-384, Biographical / Historical; prewar faculty dates", B,
            archival_identifier="Wesleyan University Archives, collection 1000-384"),
        src("tufts", "https://tuftsjournal.tufts.edu/archive/2007/january/features/hallowell_tribute.shtml",
            "Hallowell tribute: Tufts’ 9th president guided institution through tumultuous times",
            "Tufts Journal", "Tufts University", "2007-01",
            "Opening paragraphs; full name, Wesleyan degrees and wartime sequence", B),
        src("naval-command", "https://www.cia.gov/readingroom/docs/CIA-RDP13X00001R000100190005-9.pdf",
            "HAL–HAO: Office of Strategic Services Naval Command correspondence",
            "OSS Naval Command", "CIA Freedom of Information Act Electronic Reading Room", "1945-07-27",
            "OSS/3235, L. D. Flinton for the commanding officer to the acting director; subject line and paragraph 1 only", A,
            archival_identifier="CIA-RDP13X00001R000100190005-9", document_number="OSS/3235"),
        src("halliwell-nps", "https://home.nps.gov/articles/a-wartime-organization-for-unconventional-warfare.htm",
            "A Wartime Organization for Unconventional Warfare", "National Park Service",
            "National Park Service", None,
            "Note 39: 22 June 1943 memorandum from Ellery C. Huntington Jr. to Lt. Cmdr. R. Davis Halliwell; RG 226, Entry 136, Box 140, Folder 1460", A),
        src("warneke-finding", "https://sirismm.si.edu/EADpdfs/AAA.warnhein.pdf", "Heinz Warneke papers",
            "Archives of American Art", "Smithsonian Institution", None,
            "Acquisition Information and Biographical / Historical; checked as a lead only", B,
            archival_identifier="Smithsonian Archives of American Art, AAA.warnhein"),
        src("kripke", "https://www.sechistorical.org/collection/papers/1980/1984_0411_kripke_goelzer.pdf",
            "Letter from Homer Kripke to Daniel Goelzer on the General Counsel’s Office reunion",
            "Homer Kripke", "SEC Historical Society Virtual Museum and Archive", "1984-04-11",
            "Opening letter and later list of Robert O’Brien’s groups; contemporary colleague’s retrospective recollection", B,
            archival_identifier="SEC Historical Society, Papers, Paul Gonson copy, 1984_0411_kripke_goelzer"),
        src("nathan-memorial", "https://www.legacy.com/us/obituaries/nytimes/name/nathan-halpern-obituary?id=29738624",
            "Nathan Halpern Obituary", None, "The New York Times memorial notice; Legacy archive", "2004-04-08",
            "Nathan L. Halpern, career paragraph covering law, wartime government and OSS; no personal information used",
            "D_correlative_or_secondary"),
        src("wpb-history", "https://www.archives.gov/research/guide-fed-records/groups/179.html",
            "Records of the War Production Board", "National Archives",
            "National Archives and Records Administration", None,
            "179.1, administrative history and establishment by Executive Order 9024; organization date only", A,
            archival_identifier="Record Group 179; Executive Order 9024"),
        src("sam-obit", "https://www.washingtonpost.com/archive/local/2005/03/12/obituaries/b4d062ee-c5e9-4df2-8bbe-d4adaeb0e532/",
            "Obituaries: Samuel Halpern, CIA Officer", None, "The Washington Post", "2005-03-12",
            "Samuel Halpern section, education and early service paragraphs only", C),
        src("sam-papers", "https://findingaids.library.georgetown.edu/repositories/15/archival_objects/1491690",
            "Series 5: Interviews, Samuel Halpern Papers", "Booth Family Center for Special Collections",
            "Georgetown University Manuscripts", None,
            "Collection scope note, OSS service starting in 1943", B,
            archival_identifier="GTM-20231010, Series 5"),
        src("sam-report", "https://www.cia.gov/readingroom/docs/WAR%20REPORT%2C%20OFFICE%20OF%20STR%5B15825608%5D.pdf",
            "War Report of the Office of Strategic Services", "OSS History Project",
            "CIA Freedom of Information Act Electronic Reading Room", None,
            "Kermit Roosevelt’s prefatory acknowledgment, Samuel Halpern’s Far East contribution and OSS connection", A,
            archival_identifier="C00168776"),
    ]

    organizations = [
        dict(key=P + key, organization_id=oid, canonical_name=name, historical_name=hist, organization_type=kind,
             sector=sector, city=city, state_or_region=region, country="United States", aliases=aliases,
             active_dates=dates, normalization_notes=notes)
        for key, oid, name, hist, kind, sector, city, region, aliases, dates, notes in (
            ("wes", "5c5be7ce-b123-5389-9904-e6eb76c98cfe", "Wesleyan University", "Wesleyan University",
             "university", "academia_and_research", "Middletown", "Connecticut", [], None,
             "Student and employment relationships are modeled separately; McConaughy's presidency is employment, while United China Relief remains a distinct professional affiliation."),
            ("sec", "5fe6f96d-ff09-5247-b4b1-1e8e1af261ff", "U.S. Securities and Exchange Commission",
             "Securities and Exchange Commission", "federal government agency", "federal_government", "Washington",
             "District of Columbia", ["Securities and Exchange Commission", "SEC"], None,
             "The historical agency name in both official sources is preserved. No successor organization is substituted."),
            ("wpb", "92be7d87-ebc8-5b56-b469-380867bdafe1", "War Production Board", "War Production Board",
             "federal wartime production agency", "federal_government", None, None, ["WPB"], "1942-1945",
             "Government assignment remains separate from private employment."),
            ("ccny", "712fb18c-4920-5bec-ba7f-c4736c829bb7", "City College of New York", "City College of New York",
             "university", "academia_and_research", "New York", "New York", [], None, None),
        )
    ]
    affiliations, people, claims, attempts, decisions = [], [], [], [], []

    def ref(key, locator=None, kind="supports"):
        return dict(source_key=P + key, locator_override=locator, support_type=kind)

    def record(row, identity, status, match, search, count, note, action, *, rejected=None, reject_count=0, **updates):
        pid, name, box = COHORT[row]
        people.append(dict(person_id=pid, identity_status=identity, research_status=status, identity_evidence=match,
                           next_action=action, archival_review_priority="high",
                           manual_review_required=status != "verified_employer_found", **updates))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 189/{row}, Box {box}: "{name}"; {search}.',
                             query_variant_type="institutional_archive_and_identity_review", attempt_number=1,
                             started_at=DATE + "T11:54:00-05:00", completed_at=DATE + "T11:59:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, research_notes=note, next_action=action,
                             candidate_sources_rejected=reject_count, rejection_reasons=rejected,
                             research_agent_version=VERSION))

    def claim(row, key, match, statement, evidence, temporal, refs, *, quality=A, conf="high",
              policy="published", kind="identity", aff=None):
        pid, _, box = COHORT[row]
        claims.append(dict(key=P + key, person_id=pid, affiliation_key=aff, claim_type=kind, claim_text=statement,
                           evidence_paraphrase=evidence, identity_match_assessment=match, temporal_assessment=temporal,
                           match_notes=match, source_quality=quality, claim_confidence=conf, publication_status=policy,
                           sources=[*refs, ref("index", f"Printed PDF p. 189, row {row}, Box {box}", "context_only")]))

    def aff(row, key, match, relationship, role, statement, evidence, temporal, refs, *, org=None, found=None,
            start=None, end=None, precision=None, basis="documented_prewar", quality=B, conf="high", policy="published"):
        pid, _, _ = COHORT[row]
        key_full = P + key
        affiliations.append(dict(key=key_full, person_id=pid, organization_key=P + org if org else None,
                                 organization_name_as_found=found, relationship_type=relationship, role_title=role,
                                 occupation=role if relationship == "employment" else None,
                                 employer_name_status="named" if relationship == "employment" else None,
                                 start_date=start, end_date=end, date_precision=precision,
                                 immediate_pre_oss=False, last_civilian_pre_service=False, pre_oss_temporal_basis=basis,
                                 identity_confidence="high_confidence", claim_confidence=conf, source_quality=quality,
                                 publication_status=policy, research_notes=temporal))
        claim(row, key, match, statement, evidence, temporal, refs, quality=quality, conf=conf, policy=policy,
              kind="other_pre_oss_affiliation", aff=key_full)

    for row, stem, detail in (
        (8, "joseph", "Two 1942 rows from October and December link to the protected field but disagree on name and civilian category."),
        (12, "norris", "Three rows from the same April 1943 date link to the protected field, but only one matches the name and all three codes differ."),
    ):
        match = detail + " No independent service or personnel document was found to resolve the competing Army candidates."
        claim(row, stem + "-army-conflict", match, "Competing Army records do not establish a civilian occupation.",
              "The Army crosswalk has differently named results linked to the same private comparison field. Options differ on the coded occupation.",
              "The Army entry date is not an OSS transfer date. None of the competing codes is assigned.",
              [ref("army", "Competing 1942 rows" if row == 8 else "Competing April 1943 rows"), ref("tech", kind="context_only")],
              conf="conflicting", policy="conflicting")
        record(row, "conflicting", "conflicting_sources", match,
               "exact name, initials, wartime service and civilian work, official Army crosswalk", 2,
               "Preserved all alternate Army rows without adopting the name or occupation code from any of them.",
               "Check Box 306 for the enlistment paperwork or OSS personnel summary before reviewing candidate occupations again.",
               rejected="Variant dated or same-dated rows disagree on identity and occupation; not eligible for attribution.")
        decisions.extend((cid, "conflicting", match) for cid in ARMY_CANDIDATES[row])

    halliwell = ("The 27 July 1945 OSS Naval Command memo gives Roger Davis Halliwell, commander, USNR: three independent "
                 "details match the shortened indexed name, rank, and reserve branch. The 1943 archival reference uses Davis Halliwell.")
    claim(35, "halliwell-identity", halliwell, "The indexed R. Davis Halliwell is Roger Davis Halliwell, a U.S. Naval Reserve commander in OSS.",
          "The original OSS promotion correspondence carries the officer’s full name and USNR status. A cited June 1943 OSS memo corroborates the earlier service name.",
          "June 1943 and July 1945 documents place him in OSS; neither establishes when he joined the Naval Reserve or what preceded the OSS.",
          [ref("naval-command"), ref("halliwell-nps", kind="context_only")], conf="confirmed")
    record(35, "confirmed", "requires_archival_review", halliwell,
           "R. Davis and Roger Davis Halliwell, Navy Reserve, 1943 and 1945 OSS files, prior civilian employment", 3,
           "Pre-OSS work remains unknown. Naval Reserve rank recorded while already in OSS was not turned into a prior assignment.",
           "Request Box 307 and Navy orders for the original reserve appointment, assignment and any documented civilian employer.",
           name_variants=["Roger Davis Halliwell", "Davis Halliwell"])

    hallowell = ("Wesleyan’s archival entry uses the same middle initial and records both degrees. Tufts gives the full "
                 "Burton Crosby Hallowell name, the same Wesleyan education, and civilian OSS work.")
    aff(40, "hallowell-wes", hallowell, "employment", "faculty member",
        "Burton Crosby Hallowell served on the Wesleyan University faculty in 1941–42 before his civilian OSS service.",
        "Wesleyan’s own archival note distinguishes 1941–42 faculty service from his postwar return. Tufts identifies his civilian economist work in OSS before discussing 1942 Army entry.",
        "Faculty service is documented at academic-year precision. A concurrent or intervening civilian role is not ruled out; no exact move or last civilian employer is asserted.",
        [ref("wes-finding-aid"), ref("tufts")], org="wes", found="Wesleyan University", start="1941", end="1942",
        precision="Academic years; exact dates and intervening assignment not established")
    record(40, "high_confidence", "verified_employer_found", hallowell,
           "Burton C. and Burton Crosby Hallowell; faculty lists, Wesleyan finding aid, Tufts, civilian economist and dated wartime employer", 3,
           "Documented faculty employment, not merely alumni status. The Army service is not labeled immediate pre-OSS. Banking, fellowship and wartime-price-agency leads remain uncorroborated.",
           "Check the 1941–42 faculty catalog, Box 307, and item-level records for any concurrent or intervening civilian employer or agency role.",
           name_variants=["Burton Crosby Hallowell"])

    priscilla = "No reviewed item independently ties the hyphenated name and middle initial to a dated role or to a supported name variant."
    record(43, "unresolved", "requires_archival_review", priscilla,
           "Priscilla A. Hall-Warneke, Hall Warneke and Hall/Warneke order; period travel-index discovery and Smithsonian archival finding aid", 2,
           "A related-name archival lead and an old passenger list were checked for context only. Neither proves wartime identity or names an employer.",
           "Request Box 307 to identify the person and obtain a wartime or prewar employment description.",
           rejected="The finding aid concerns another person's career; the old passenger-list name differs and does not corroborate OSS.", reject_count=2)
    claim(43, "priscilla-unresolved", priscilla, "The institution found in a related-name collection is not an employer claim.",
          "The finding aid is for another person. It supplies no dated workplace for the indexed person.",
          "No pre-OSS occupational sequence established.", [ref("warneke-finding", kind="context_only")],
          quality=B, conf="unresolved", policy="needs_review")

    nathan = ("The exact indexed name is linked by the memorial explicitly reporting Nathan L. Halpern’s OSS and "
              "SEC service. Kripke independently identifies Nathan Halpern at the SEC and the same distinctive later theatre-television work.")
    aff(45, "nathan-sec", nathan, "employment", "legal staff member",
        "Nathan L. Halpern worked on the staff of the U.S. Securities and Exchange Commission before his wartime OSS service.",
        "A colleague recalled Halpern in the General Counsel’s office during the colleague’s 1939–44 tenure. The memorial independently names SEC service after law school and before Navy and OSS service.",
        "The sources establish the agency. The memorial reports a title in the chairman’s office, which the recollection does not corroborate; an exact title, date or last-civilian designation is not asserted.",
        [ref("kripke"), ref("nathan-memorial")], org="sec", found="Securities and Exchange Commission",
        precision="After law school and before wartime Navy and OSS service; appointment dates unknown")
    aff(45, "nathan-wpb", nathan, "government_assignment", "reported executive assistant",
        "A memorial notice reports a wartime War Production Board role for Nathan L. Halpern, but the dates need verification.",
        "The memorial links Halpern to the board before naval service. National Archives administrative history dates the board to January 1942, later than the memorial’s reported start.",
        "Do not assign a 1941 start or silently substitute a predecessor agency. The role and sequence still need personnel or board records.",
        [ref("nathan-memorial"), ref("wpb-history", kind="context_only")], org="wpb", found="War Production Board",
        precision="Reported wartime assignment; actual 1942 or later start unverified", basis="temporal_relation_uncertain",
        quality="D_correlative_or_secondary", conf="medium", policy="publish_qualified")
    aff(45, "nathan-navy", nathan, "military_assignment", "reported executive assistant",
        "A memorial notice describes Nathan L. Halpern serving as a Navy officer and assistant to James Forrestal before joining OSS.",
        "The memorial puts the Navy role before OSS and distinguishes both from later CBS employment.",
        "A retrospective account gives the ordering, but no official transfer orders or records establishing the immediate predecessor were reviewed.",
        [ref("nathan-memorial")], found="U.S. Navy", basis="probable_immediate",
        precision="Wartime sequence reported; no transfer date", quality="D_correlative_or_secondary",
        conf="medium", policy="publish_qualified")
    record(45, "high_confidence", "verified_employer_found", nathan,
           "Nathan and Nathan L. Halpern, wartime legal and government work, SEC archive, War Production Board history, Navy and OSS", 4,
           "SEC affiliation is corroborated. WPB start conflicts with its establishment, and the Navy role remains singly sourced. Postwar CBS work is excluded.",
           "Ask for Box 307 and SEC appointment or General Counsel rosters; check WPB predecessor and Navy transfer documents.",
           name_variants=["Nathan L. Halpern"])

    samuel = ("Georgetown’s papers and the period OSS history independently identify Samuel Halpern and wartime OSS service. "
              "The obituary corroborates service starting in 1943 and supplies the earlier schooling date.")
    aff(46, "samuel-ccny", samuel, "student", "undergraduate student",
        "Samuel Halpern completed undergraduate studies at City College of New York in 1942, before OSS service beginning in 1943.",
        "The obituary dates the City College degree to 1942 and reports the 1943 OSS start; Georgetown’s finding aid corroborates the service chronology.",
        "1942 is degree year only. The sources do not say he entered OSS directly from college or identify a job between graduation and OSS.",
        [ref("sam-obit"), ref("sam-papers", kind="context_only"), ref("sam-report", kind="context_only")],
        org="ccny", found="City College of New York", end="1942", precision="Degree year only",
        quality=C, conf="medium", policy="publish_qualified")
    record(46, "high_confidence", "requires_archival_review", samuel,
           "Samuel and Sam Halpern, exact OSS and 1943 service, Georgetown papers, CIA history and institutional and occupation leads", 4,
           "Degree and wartime service separated. An entry for a differently initialed Army serviceman is not linked and later graduate work is not classified as pre-OSS.",
           "Check Box 307, City College’s 1942 commencement and the Halpern papers for work in the 1942–43 gap.")

    return dict(bundle_version=VERSION, reviewer=REVIEWER, sources=parts, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts), decisions


if __name__ == "__main__":
    payload, reviews = build()
    EvidenceBundle.model_validate(payload)
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, decision, rationale, REVIEWER, 1) for cid, decision, rationale in reviews)
