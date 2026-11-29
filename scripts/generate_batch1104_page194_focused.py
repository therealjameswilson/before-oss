"""Resolve the Harper sequence and record separate evidence limits for page 194."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE

P = "b1104-p194-focused-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page194-focused_batch-1104_2026-11-29.json"
MARINES = "https://www.usmcu.edu/Portals/218/Herringbone%20Cloak%20-%20GI%20Dagger%20Marines%20Of%20The%20OSS.pdf"
HARPER = "5cf081c4-2051-5666-a8ab-31a8eb2bd101"
HARNICKER = "18558246-22c8-5f46-9b29-6ebb9feff011"
HARMER = "34d4ae91-f279-5af8-96ed-3983bf58ebba"
HARMAN = "c1608f92-1c2a-5ee1-aa80-27f53a175091"
HARRING = "7e5a9017-d7a7-5b48-a2f3-cbd19f293ca0"
HARPER_MATCH = ("The exact given name, middle initial and Marine Reserve branch agree with the Marine Corps history. "
                "It places Harry H. Harper directly in OSS, cites his wartime letter, and explains how an enlisted soldier became a Marine officer. "
                "The indexed second lieutenant is consistent with the commission preceding the subsequently documented first lieutenant grade.")
HARNICKER_MATCH = ("The full name including Junior, Marine Corps branch, and platoon grade match the 1945 recommendation. "
                   "The Marine Corps history independently locates the distinctive name in the wartime OSS unit. The research does not rely on a service number.")


def build():
    sources = [dict(official()[0], key=P + "index", access_date=DATE,
                    locator="Printed p. 194, Box 314", archival_identifier="RG 226, Entry A1-224, Box 314")]

    def src(key, url, title, author, publisher, date, locus, quality=B, **fields):
        sources.append(dict(source(P + key, url, title, author, publisher, date, locus, quality), access_date=DATE, **fields))

    src("history", MARINES, "Herringbone Cloak—GI Dagger: Marines of the OSS", "Robert E. Mattingly",
        "History and Museums Division, Headquarters, U.S. Marine Corps", "1989",
        "Printed pp. 84, 89, 91 and 218, Ch. VI notes 28 and 31; Appendix C officer roster")
    src("recommendation", "https://wartimearchive.com/document/oss-notes-from-british-office-of-security-coordination",
        "OSS notes and commendations: Mediterranean Allied Air Forces recommendation", "Headquarters Mediterranean Allied Air Forces",
        "Wartime Archive, transcription of wartime records", "1945-04-25", "1945 recommendation list, platoon sergeant entry with Junior suffix",
        A, archival_identifier="MAAF 201.22, April 25, 1945")
    src("muster-guide", "https://www.archives.gov/research/military/marine-corps/muster-rolls", "Marine Corps Muster Rolls",
        "National Archives and Records Administration", "National Archives", None,
        "RG 127, monthly muster rolls and access guide; bulk collection pointer only", A)
    src("cia", "https://www.cia.gov/resources/csi/static/OSS-Double-Agent-Operations.pdf",
        "A Pioneering Experiment: OSS Double-Agent Operations in World War II", "Robert Cowden",
        "Central Intelligence Agency, Studies in Intelligence 58(2)", "2014-06",
        "Printed p. 38; Major Christopher Harmer, British 104th SCI Unit, July 1944")
    src("hedley", "https://find-and-update.company-information.service.gov.uk/company/00462420/filing-history/MzAzMzI2ODkyOGFkaXF6a2N4/document",
        "Statutory declaration by Christopher Hedley Harmer", "Christopher Hedley Harmer", "Companies House",
        "1948-12-08", "G.K.N. Group Services Limited, Declaration of Compliance; confirms the full name of a British candidate, not prewar employment", A)
    src("baylor", "https://news.web.baylor.edu/news/story/2002/baylor-alumni-association-presents-first-family-awards",
        "Baylor Alumni Association Presents First Family Awards", "Jenifer Fergason", "Baylor University", "2002-09-19",
        "Brooks Harman, class of 1940 and subsequent Manila service; match to this index filing unproved")
    src("court", "https://law.justia.com/cases/federal/appellate-courts/F2/432/1271/17734/",
        "NLRB v. Tri-Service Drilling Company and Brahaney Drilling Company, 432 F.2d 1271", "U.S. Court of Appeals for the Fifth Circuit",
        "Federal Reporter, via Justia", "1970-10-06", "Appearance of counsel; the Odessa practice is postwar evidence only", A,
        archival_identifier="432 F.2d 1271")
    src("landmarks", "https://cms6.revize.com/revize/highlandparkil/government/boards_and_commissions/historic_preservation_commission/docs/Landmarks%20List%20-%20Updated%20October%202017.pdf",
        "City of Highland Park landmarks list, October 2017", "Historic Preservation Commission", "City of Highland Park",
        "2017-10", "Robert R. Harring Jr. House; the commission documents a 1951 building, not its namesake's occupation", A)

    organizations = [
        dict(key=P + "digest", organization_id="83b59a0b-e61a-5237-af68-cb141d2cafd4", canonical_name="Reader's Digest",
             historical_name="Reader's Digest", aliases=["The Reader's Digest"], organization_type="magazine and publishing organization",
             sector="journalism_and_media", country="United States", active_dates="Documented by 1934 in the Marine Corps history",
             normalization_notes="Sources describe the magazine as a workplace. No unverified office location, legal corporate entity, or later successor is supplied."),
        dict(key=P + "army", organization_id="24cec6d5-c3cc-5dc4-b8c9-10ef805535e9", canonical_name="United States Army",
             historical_name="United States Army", aliases=["U.S. Army", "Army of the United States"], organization_type="military branch",
             sector="military", country="United States", normalization_notes="Military assignment remains distinct from civilian employment."),
        dict(key=P + "yale", organization_id="918dedde-f9d1-5db1-8304-5c218a06b9b5", canonical_name="Yale University",
             historical_name="Yale University", organization_type="university", sector="academia_and_research", city="New Haven",
             state_or_region="Connecticut", country="United States", normalization_notes="Student status remains separate from employment."),
    ]
    people, attempts, affiliations, claims = [], [], [], []

    def ref(k, locus=None, relation="context_only"):
        return dict(source_key=P + k, locator_override=locus, support_type=relation)

    def outcome(row, pid, name, match, status, identity, search, locators, task, *, reject=0, priority="high", public_note=None, **fields):
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=public_note or match,
                           research_status=status, archival_review_priority=priority, manual_review_required=priority != "low", next_action=task, **fields))
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 194/{row}, Box 314: "{name}"; {search}.',
                             query_variant_type="page194_branch_employment_and_identity_review", attempt_number=1,
                             started_at=DATE + "T14:40:00-05:00", completed_at=DATE + "T14:49:00-05:00",
                             sources_reviewed=1 + len(locators), outcome="source_reviewed", research_notes=match, next_action=task,
                             candidate_sources_rejected=reject, rejection_reasons=match if reject else None, research_agent_version=VERSION))
        if row != 30:
            claims.append(dict(key=P + f"identity-{row}", person_id=pid, claim_type="identity", claim_text=match,
                               evidence_paraphrase=match, identity_match_assessment=match, match_notes=match,
                               temporal_assessment="This review does not establish the date of a preceding role.",
                               claim_confidence="high" if row == 25 else "low", source_quality=B,
                               publication_status="published" if row == 25 else "withheld_low_confidence",
                               sources=[ref("index", f"Printed p. 194/{row}, Box 314"), *locators]))

    def harper_affiliation(key, org, title, relation, basis, statement, chronology, locator, *, immediate=False, civilian=False, **dates):
        affiliations.append(dict(key=P + key, person_id=HARPER, organization_key=P + org, role_title=title,
                                 organization_name_as_found={"army": "Army", "digest": "Reader's Digest", "yale": "Yale"}[org],
                                 relationship_type=relation, employer_name_status="named" if civilian else None,
                                 pre_oss_temporal_basis=basis, immediate_pre_oss=immediate, last_civilian_pre_service=civilian,
                                 identity_confidence="high_confidence", claim_confidence="high", source_quality=B,
                                 publication_status="published", research_notes=chronology, country="United States", **dates))
        claims.append(dict(key=P + key + "-claim", person_id=HARPER, affiliation_key=P + key,
                           claim_type="immediate_pre_oss_affiliation" if immediate else "last_civilian_pre_service" if civilian else "other_pre_oss_affiliation",
                           claim_text=statement, evidence_paraphrase=statement, identity_match_assessment=HARPER_MATCH,
                           match_notes=HARPER_MATCH, temporal_assessment=chronology, claim_confidence="high", source_quality=B,
                           publication_status="published", sources=[ref("index", "Printed p. 194/30, Box 314"), ref("history", locator, "supports")]))

    harper_affiliation("magazine", "digest", "Editor", "employment", "strongly_date_bounded",
                       "Harper began work as a Reader's Digest editor in 1934; it is his last documented civilian employer before his Army service.",
                       "The Marine Corps chronology introduces the editorial job before Army enlistment and names no intervening civilian role. The exact departure date is not stated.",
                       "Printed p. 89 and Ch. VI note 28 on printed p. 218", civilian=True, start_date="1934", date_precision="Year of hire; departure date not stated")
    harper_affiliation("army-to-oss", "army", "Army service, last documented at Fort Ord", "military_assignment", "explicit_immediate",
                       "Harper entered OSS in August 1943 from the U.S. Army; his last documented posting before that entry was Fort Ord, California.",
                       "He moved to Fort Ord in November 1942. The Marine Corps commission came in January 1944, after his August 1943 OSS entry. OSS entry did not necessarily terminate his Army status that day.",
                       "Printed p. 89, with p. 91 and Ch. VI note 28 for identity", immediate=True, start_date="1942-11",
                       date_precision="Month of last documented posting; leaving date not stated", city="Fort Ord", state_or_region="California")
    harper_affiliation("earlier-army", "army", "Assigned to a Tank Lighter Company", "military_assignment", "documented_prewar",
                       "His earlier Army assignment was with a Tank Lighter Company at Camp Edwards, Massachusetts.",
                       "The assignment preceded his November 1942 transfer to Fort Ord. The history does not name a company number or give a start date.",
                       "Printed p. 89", date_precision="Before November 1942 transfer; start unknown", city="Camp Edwards", state_or_region="Massachusetts")
    harper_affiliation("student", "yale", "Student; graduate", "student", "documented_prewar",
                       "Harper attended and graduated from Yale before the start of his editorial career.",
                       "The history places the graduation before the 1934 job; it does not state the graduation year or any paid university position.",
                       "Printed p. 89", date_precision="Before 1934; year and degree not established", city="New Haven", state_or_region="Connecticut")
    outcome(30, HARPER, "Harry H. Harper Jr.", HARPER_MATCH, "verified_employer_found", "high_confidence",
            "searched official Marine Corps history, exact-name OSS and period editorial records; compared named Army predecessor and cited wartime letter",
            [ref("history")], "Check Box 314 and the wartime letter cited in the Marine Corps history for the exact editorial departure date and Fort Ord unit.",
            priority="low", personnel_category="commissioned_marine_corps_officer", commissioned_officer=True)
    outcome(25, HARNICKER, "John J. Harnicker Jr.", HARNICKER_MATCH, "requires_archival_review", "high_confidence",
            "searched exact and uninitialed names, Army/Navy comparators, official Marine Corps history, commendations and muster roll access",
            [ref("history", "Printed p. 84", "supports"), ref("recommendation", relation="supports"), ref("muster-guide")],
            "Read Box 314 and follow monthly Marine Corps muster rolls backward from his documented wartime assignment. The accessible records do not name his immediate predecessor posting or civilian employer.",
            personnel_category="enlisted_marine_corps_personnel", commissioned_officer=False)
    outcome(19, HARMER, "Christopher B. Harmer", "The CIA history places a British Major Christopher Harmer alongside OSS in 1944. "
            "Christopher Hedley Harmer is a plausible comparison, but the legal record gives a different middle initial from the printed B. Collaboration does not prove transfer or OSS employment.",
            "needs_identity_review", "ambiguous", "searched British variants, contemporary registers, CIA wartime history and Companies House",
            [ref("cia"), ref("hedley", relation="contradicts")],
            "Compare Box 314's full name and posting documentation with British personnel and Security Service records before attributing any assignment.",
            public_note="An Allied wartime record is a lead, but the middle initial differs from the printed index. No prior assignment is attributed.")
    outcome(17, HARMAN, "Brooks L. Harman", "A 1970 federal opinion names Brooks L. Harman as Odessa counsel. A Baylor report identifies a Brooks Harman "
            "as a 1940 alumnus and describes his later Manila judge advocate service. Neither document bridges to the protected field or establishes the indexed person's earlier employer.",
            "needs_identity_review", "ambiguous", "searched the full initials, Baylor class records, wartime Army/Judge Advocate references, and legal directory and reported cases",
            [ref("baylor"), ref("court")], "Use Box 314 to compare the institutional leads with a wartime identifier and a dated earlier role.",
            public_note="The earlier role and the identity match remain unverified. Later records do not establish earlier employment.")
    outcome(38, HARRING, "Robert R. Harring Jr.", "The official landmarks list has the exact name and Junior suffix on a 1951 house. It does not identify the named person's occupation, "
            "connect him to OSS, or establish that the house's architects employed him.", "needs_identity_review", "ambiguous",
            "searched exact suffix, abbreviated names, OSS sources and Chicago-area period sources; compared city historic register",
            [ref("landmarks")], "Review Box 314 for identifiers and a dated earlier role. Use the municipal documentation only as a geographic lead.",
            public_note="A postwar exact-name record does not connect its subject to the indexed filing or establish an earlier occupation.")
    return dict(bundle_version=VERSION, reviewer="Before OSS page 194 occupational chronology reviewer", sources=sources,
                organizations=organizations, affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
