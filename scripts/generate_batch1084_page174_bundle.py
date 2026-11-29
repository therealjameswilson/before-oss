"""Replay the remaining 32 page-174 reviews, including the Goodpasture chronology."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1078_gilboy_bundle import DATE

P = "b1084-p174-close-"
REVIEWER = "Before OSS page 174 reviewer"
OUTPUT = ROOT / "research/evidence-page174-goldsworthy-through-goodrich_batch-1084_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1084.csv"
ANN = "9a2c2096-4845-5336-be62-89d233f1a2b5"
FILE = "https://www.archives.gov/files/research/jfk/releases/2025/0318/104-10193-10079.pdf"
RIF = "RIF 104-10193-10079"
MATCH = ("The contemporary Civil Service Commission transfer names Ann L. Goodpasture and identifies the exact destination as OSS. "
         "Her federal employment application and the January 1947 memorandum expand the L to Lorene and corroborate the same wartime service sequence.")

# Lead sources remain in the attempt log unless the actual source establishes
# an attributable claim. Searches and access errors are not reviewed items.
UNRESOLVED = """1|8a459842-0124-55a8-aed5-1f531abc0782|Leroy S. Goldsworthy|281|0|Leroy and Le Roy Goldsworthy; Canadian hockey and Army rosters|The Canadian athlete appears as Leroy Delano Goldsworthy, not the indexed Leroy S. No independent wartime identifier connects the athlete's teams to Box 281.
2|d9bca7b4-6886-50ef-be59-61a8dd686817|Edward H. Golembieski|281|0|Edward Golembieski and Golembeski; Army signal and regional indexes|The variant spellings and regional military and burial leads do not independently establish the H-initial identity or earlier work. Preserve Golembieski as printed.
3|f3785fc2-dc12-5205-b1a4-ae6432c01ad2|Walter M. Golnick|281|0|Walter Golnick and Golnik; Army, region and 1940 work|Civil and regional service discovery did not corroborate the M-initial national filing or a firm, occupation or unit. Golnik is a search spelling, not an identity decision.
4|84145490-e2b7-5006-8f52-5a48f546676a|Benjamin Golovin|281|0|Benjamin Golovin and Golovine; 1940s archives and wartime work|The independent results did not establish a named appointment or identify the uninitialed filing. Nicholas Golovin is a separate row; do not transfer his namesake's physics career.
5|c40cb6f0-a681-5db3-b445-c616d3082503|Nicholas Golovin|281|2|Nicholas E. Golovin; NASA chronology, federal laboratory history and LC papers|NASA's historical register describes a same-name physicist in unspecified government work during World War II. It dates the Naval Research Laboratory to 1946–48, and the federal standards history locates his Bureau career later. Those appointments cannot be projected backward, and the Box 281 match is unverified.
6|b863e7f6-855d-573a-a61d-874049d7b969|John Goltz|281|1|John Goltz; local WWII notices and civilian occupation|The Bethlehem wartime clipping index and other service-name leads do not substantiate a separate wartime identity plus civilian job for the Box 281 filing.
9|5cd64f4b-ceaa-5eec-a956-542e0c153ce7|Rudolf E. Gomez|281|1|Rudolf and Rudolph E. Gomez; Army and period police or personnel records|A protected field agrees with a June 1944 Army record named Rudolph E. Gomez, not exactly the indexed Rudolf E. Gomez. The spelling resemblance is a promising lead, not a sourced variant. No independent crosswalk was found; hold the civilian category.
10|41b45790-527d-5948-afcd-50e8e02a58ee|William L. Gomory|281|1|William L. Gomory and William Gomory; prewar USPTO patents, oil and France|The 1933 patent names William L. Gomory as inventor and Standard Oil Development Company as assignee. An assignment is not a payroll record; no period document independently cross-links the patentee to OSS. Do not add an oil employer on this basis.
11|090c239c-18fe-5bf8-a9cf-8c8bf81223d2|Julius J. Gong|281|0|Julius Gong; wartime rosters, 1940 employment and dated names|Modern exact-name discovery is out of period, and broader service and directory leads lack the J-initial identity and a dated role. Do not expand the name on that evidence.
12|08272537-38ad-5c5f-8d6a-24adcf4eeba8|Emil V. Gongiovanni|281|0|Emil Gongiovanni and Giongiovanni; WWII work and rosters|The original clearly prints Gongiovanni. Index and variant searches did not locate a dated employer and an independent wartime identifier. Retain the uncommon spelling.
13|fd98a4cc-550b-5d96-a4a3-9aa570dc1b30|Ernest P. Gonsalves|281|0|Ernest Gonsalves and Goncalves; maritime and 1940s occupation discovery|Genealogical and maritime leads do not establish the P-initial filing. No vessel, company or earlier occupation is attributed from this name alone.
14|b0b113e2-6efe-5817-86ab-af69ac2c29ba|Diego Gonzales|281|1|Diego Gonzales and Gonzalez; technical sergeant and WWII unit rosters|The original prints technical sergeant. Roster and medal leads for other Gonzales and Gonzalez names do not establish his branch, preceding unit or any civilian employment.
16|36994d5c-6fc6-537a-9cca-c0c692f2f0ef|Gavin G. Gonzalez|281|0|Gavin Gonzalez and Gonzales; 1940s jobs and separately indexed W-initial man|No independent source establishes this G-initial filing's earlier work. The adjacent Gavin W. Gonzalez has a different initial and a protected Army match; neither the match nor the office-clerk category transfers.
17|fd82689b-4486-5a6d-9ec7-dbc8fa19d9f5|Louis J. Gonzalez|281|1|Louis J. Gonzalez and Gonzales; 27th Division roster and period veteran discovery|The New York State Military Museum roster includes Louis M. Gonzales, not the indexed Louis J. Gonzalez. Other similar leads lack a confirming identifier. No unit or civilian job is assigned.
20|174ab27d-699f-525e-b819-5c68af1822c0|Harrison S. Good|281|0|Harrison Good; naval period biographies and dated work|The naval officer Howard Harrison Good does not match the printed first name and S initial. The other naval discovery is later. The index is not evidence of a branch or previous employer.
21|b2da3717-7fcf-519a-ab88-a9fed8bf2796|William F. Good|281|0|William F. Good and Goode; 1940 directories and WWII service|Directory and burial discovery does not independently identify the F-initial filing. William S. Good is a separate row, so his Army occupation does not apply.
24|5d44ad8c-8678-55ca-9843-0c9e39d2d2a6|Helen E. Goodall|281|0|Helen Goodall; wartime directories, later civil and regional records|The shorter name in civil and obituary discovery does not establish an E-initial wartime identity and dated position. No link to other Goodall personnel is inferred.
26|ac7324d7-cb12-5a24-9b08-d59822de00c8|Margaret A. Goodbody|281|0|Margaret Goodbody; Irish and university archives; 1940s directories|Institutional surname hits did not establish employment for the A-initial filing. The appearance of a family firm or similar name is not an employment link.
27|e657ff74-bef0-5adc-908a-19eed114c82c|Allyn W. Goode|282|1|Allyn Goode and Good; WWII Army and civil discovery; competing protected match|The protected-field Army lead has an entirely different name. Do not attach the Army entry or occupation to the indexed person. The conflict does not by itself explain the original field, which is preserved.
28|ccaa1adc-294c-5b01-ad1a-c646577e0d2e|Maurice L. Goodell|282|0|Maurice Goodell and Maurice Lyman Goodell; Army and artillery leads|The indexed captain's grade is not evidence of a branch or a preceding unit. Civil discovery with an expanded middle name and wartime roster leads did not independently establish the match or a civilian employer.
29|00ec9abe-509c-528a-885e-12deadd55457|Morris Goodell|282|0|Morris Goodell and Goodall; captain, branch rosters and WWII notices|No independent record in the reviewed results confirms the filing's branch, earlier posting or civilian work. Do not merge with Maurice L. Goodell merely because both are indexed as captain.
32|77c8418f-2b59-5fc3-8e8d-1b10dc92929d|Ruth Goodhue|282|1|Ruth Goodhue and Chasteney; Architectural Forum mastheads and institutional obituary|The Harvard Crimson identifies Ruth Goodhue Chasteney as a managing editor at a Time publication. Magazine discovery points to Architectural Forum. No independent wartime link connects that editor to Box 282; staff employment is not attributed to the filing.
33|c0d0a708-ee26-580e-a1e3-6d6fbf6780c1|P. V. Goodin|282|0|P V and P. V. Goodin; wartime directories and personnel discovery|The index supplies only initials. Searches did not establish a full name or dated prior work. No given-name expansion is assumed.
35|75755d8d-f911-5131-8235-5d512cc3982a|Earl Goodman|282|0|Earl Goodman; wartime citation, obituaries and occupation discovery|The namesake award and obituary leads do not give both enough independent identity corroboration and a pre-OSS job. Do not treat a citation to military service as employment chronology.
37|4cc9109d-4d41-51da-921b-c157297f3983|Herbert J. Goodman|282|0|Herbert Goodman; wartime newspapers, service records and civil employment|Military, obituary and regional discovery did not establish a crosswalk for this J-initial filing. Do not use the occupation of an uninitialed namesake.
38|cd92496e-c884-5e39-ab97-04812a1ea3ec|Ismar Goodman|282|2|Ismar Goodman, Gutman and Guttmann; competing Army variant results and displacement records|Two Army bulk entries agree on a protected field, date and code but read Ismar Goodman and Ismar Gutman. No independent evidence connects or separates the two forms. The Vatican finding aid's Ismar Werner Guttmann is a different search lead, not a warrant to publish an alias or occupation.
39|14285b2b-9a44-52cc-b57e-f90d8a3fd043|Lester L. Goodman|282|0|Lester Goodman; Newberry dance interview and wartime rosters|The Newberry oral-history lead and other Lester Goodman entries do not corroborate the L-initial filing or name a dated earlier employer for this person.
40|80dc0bdd-08ae-5854-af56-22341acb9fc9|Loren M. Goodman|282|0|Loren Goodman; WWII service indexes and dated occupation searches|Regional name, cemetery and military discovery did not provide a second identifying clue for the M-initial filing and a dated job. No earlier unit is assumed.
41|073f5bc3-ce5e-50f9-9b91-20f3e8074822|Maximillian J. Goodman|282|0|Maximillian and Maximilian Goodman; lieutenant and wartime period directories|The original prints Maximillian and first lieutenant. Searches of both spellings returned no independent record naming an earlier unit or civilian job for this filing. A later same-name hit is not an identity lead.
42|dd817f4b-d7f8-5e6f-9c76-22161771fc5a|Phillip Goodman|282|0|Phillip and Philip Goodman; military press and 1940s employer discovery|Period and later press and veterans results do not identify the uninitialed filing with sufficient corroboration or supply a dated civilian position. Preserve the double L.
46|c18c7788-e1f0-57b0-bf08-27cf90082e61|Constance Z. Goodrich|282|0|Constance Goodrich; local historical and wartime organization discovery|Regional obituary, directory and wartime-name leads do not independently match the unusual Z initial or name a dated earlier role. Do not expand the initial."""

LEADS = {
    5: "NASA biographical appendix, physical PDF p. 674: https://ntrs.nasa.gov/api/citations/19990116994/downloads/19990116994.pdf#page=674 ; "
       "NBS original history, physical PDF pp. 469 and 631: https://www.govinfo.gov/content/pkg/GOVPUB-C13-b6aeb95010fc776237929859844b90cd/pdf/GOVPUB-C13-b6aeb95010fc776237929859844b90cd.pdf",
    6: "Bethlehem Area Public Library wartime clipping index: https://omeka-s.bapl.org/s/wwii/page/Index?begin=G",
    10: "US Patent 1,933,108, cover and assignment: https://patentimages.storage.googleapis.com/fd/68/08/98db435ce2573d/US1933108.pdf",
    17: "New York State Military Museum, 1940 federalized 27th Division, surname G: https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/27th-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-g",
    32: "Harvard Crimson, July 18, 1997: https://www.thecrimson.com/article/1997/7/18/chasteney-class-of-31-dies-at/ ; "
        "January 1936 issue (staff-list discovery): https://www.usmodernist.org/AF/AF-1936-01.pdf",
    38: "Vatican Secretariat of State finding aid, series Ebrei, vol. 55, ff. 113b–115: "
        "https://www.vatican.va/roman_curia/secretariat_state/sezione-rapporti-stati/archivio-storico/serie-ebrei/pdf/ASRS-Inventario-Ebrei-online_1-119.pdf",
}
FOLLOW_UP = {
    5: "Check Box 281 for a wartime posting to match against the Nicholas E. Golovin Papers, Library of Congress collection 4935.",
    9: "Compare Box 281 and the original Army card for the recorded given-name forms before attaching the civilian category.",
    10: "Compare Box 281 with inventor correspondence and Standard Oil Development appointment records. Distinguish patent assignment from employment.",
    16: "Check Box 281 for evidence distinguishing the separately printed Gavin G. and Gavin W. entries.",
    27: "Compare Box 282 and the original Army card to resolve the discrepant name and protected field.",
    32: "Check Box 282 for a direct cross-reference to the editor and the Time Inc. editorial files for a dated transition.",
    38: "Compare Box 282 and the two original Army records to establish whether these spellings refer to the same person or different people.",
}


def build_bundle():
    index = dict(official_sources()[0], key=P + "index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Boxes 281–282",
                 locator="Printed PDF p. 174", rights_notes="Protected fields not reproduced.")
    sources = [index]
    for key, page, title, author, date, locator in (
        ("transfer", 253, "Civil Service Commission transfer authorization: Ann L. Goodpasture", "U.S. Civil Service Commission", "1944-02-21", "Transfer-from and transfer-to fields"),
        ("memorandum", 83, "Request for Designation of Ann Lorene Goodpasture", "Central Intelligence Group, Acting Chief, FBZ", "1947-01-30", "Paragraph 3, service start"),
        ("education", 258, "Ann Lorene Goodpasture: personnel application, education section", "Ann Lorene Goodpasture", None, "Section 27, University of Oklahoma"),
        ("history", 259, "Ann Lorene Goodpasture: personnel application, employment section", "Ann Lorene Goodpasture", None, "Employment dates and short positions: OEM, WRA, Elko"),
        ("sf57", 268, "Ann Lorene Goodpasture: continuation sheet for Application for Federal Employment", "Ann Lorene Goodpasture", None, "Standard Form 57, question 16; OEM, Elko and University of Oklahoma"),
    ):
        sources.append(dict(source(P + key, f"{FILE}#page={page}", title, author, "National Archives and Records Administration", date,
                                   f"{RIF}, physical PDF p. {page}; {locator}", A), access_date=DATE,
                            archival_identifier=RIF, document_number="104-10193-10079",
                            collection_name="President John F. Kennedy Assassination Records Collection",
                            rights_notes="Public archival citation and brief paraphrase. No extraneous personal fields transcribed."))
    orgs = []
    for key, oid, canonical, historical, aliases, kind, sector, city, region, active, note in (
        ("wra", "c967ec9a-5346-5137-bdbd-18695be3517c", "War Relocation Authority", "War Relocation Authority", ["WRA"], "federal agency", "federal_government", None, None, "1942-1946",
         "Existing canonical organization reused with explicit wartime-incarceration context."),
        ("oem", "220ccc61-66c8-5149-b5cc-e4e6e79b2ef8", "Office for Emergency Management", "Office for Emergency Management", ["Office of Emergency Management", "OEM"], "federal wartime coordinating office", "federal_government", "Washington", "District of Columbia", None,
         "The obituary says Office of; the National Archives uses Office for. The War Manpower Commission was established within OEM, not a wholesale replacement."),
        ("opa", "22df26e9-7191-58a7-a228-6a6cc8dfa4f1", "Office of Price Administration", "Office of Price Administration", ["OPA"], "federal wartime agency", "federal_government", "Washington", "District of Columbia", "1941-1947",
         "Existing canonical organization reused. Government service is modeled separately from private employment."),
        ("elko", None, "Elko Photographic Finishing Co.", "Elko Photographic Finishing Co.", ["Elko Photographic Finishing Company"], "commercial photofinishing firm", "business_and_industry", "Oklahoma City", "Oklahoma", None,
         "Transcribed from Standard Form 57. No successor or ownership relationship is assumed."),
        ("ou", "d53c51c0-c0e8-564c-92fe-fcfb64c6fe33", "University of Oklahoma", "Oklahoma University", ["Oklahoma University", "OU"], "university", "academia_and_research", "Norman", "Oklahoma", None,
         "The oral history's historical wording is preserved. Student status is not employment."),
    ):
        orgs.append(dict(key=key, organization_id=oid, canonical_name=canonical, historical_name=historical, aliases=aliases,
                         organization_type=kind, sector=sector, city=city, state_or_region=region, country="United States",
                         active_dates=active, normalization_notes=note))

    affiliations, claims, attempts, updates = [], [], [], []

    def ref(key, context=False, locator=None):
        return dict(source_key=P + key, support_type="context_only" if context else "supports", locator_override=locator)

    def claim(slug, org, as_found, role, relationship, start, end, times, confidence, wording, paraphrase, timing, evidence,
              *, immediate=False, last=False, city="Washington", region="District of Columbia"):
        key = P + "ann-" + slug
        info = dict(key=key, person_id=ANN, claim_confidence=confidence, source_quality=A, publication_status="published")
        affiliations.append(dict(info, identity_confidence="confirmed", relationship_type=relationship, role_title=role,
                                 organization_key=org, organization_name_as_found=as_found,
                                 employer_name_status="named" if relationship == "employment" else None, start_date=start, end_date=end,
                                 city=city, state_or_region=region, country="United States", date_precision=times,
                                 immediate_pre_oss=immediate, last_civilian_pre_service=last,
                                 pre_oss_temporal_basis="explicit_immediate" if immediate else "strongly_date_bounded" if last else "documented_prewar",
                                 research_notes=timing))
        claims.append(dict(info, affiliation_key=key,
                           claim_type="immediate_pre_oss_affiliation" if immediate else "last_civilian_pre_service" if last else "other_pre_oss_affiliation",
                           claim_text=wording, evidence_paraphrase=paraphrase, temporal_assessment=timing, identity_match_assessment=MATCH,
                           match_notes=MATCH, sources=[*evidence, ref("index", True, "Printed PDF p. 174 row 45, Box 282")]))

    claim("wra", "wra", "War Relocation Authority (Office For Emergency Management)", "placement and training clerk", "government_assignment",
          "1943-12", None, "December 1943 reported start; transfer authorization dated February 21, 1944", "confirmed",
          "Ann Goodpasture transferred to OSS from the War Relocation Authority in Washington, D.C.",
          "The Civil Service Commission names the War Relocation Authority as the outgoing agency and OSS as the receiving agency. The receiving position was clerk-stenographer.",
          "Her application gives December 1943–January 1944 for the placement job. The February 21 authorization confirms the immediate transferring agency, not the last day worked; the 1947 memorandum dates the start of OSS employment to February 1944.",
          [ref("transfer"), ref("history"), ref("sf57"), ref("memorandum")], immediate=True)
    claim("elko", "elko", "Elko Photographic Finishing Co.", "part-time secretary and photographic technician", "employment",
          "1941-09", None, "September 1941 start; January or February 1942 end in the two applications", "high",
          "Elko Photographic Finishing Co. was Goodpasture's last documented civilian employer before her federal wartime work.",
          "Both applications name the commercial Oklahoma City firm and describe photographic work while she attended school. The federal application also identifies secretarial duties.",
          "The personnel application ends the part-time work in January 1942, the federal application in February. Both place it before the March 1942 federal appointment; no more precise end date or direct Elko-to-OSS move is claimed.",
          [ref("history"), ref("sf57")], last=True, city="Oklahoma City", region="Oklahoma")
    claim("oem", "oem", "Office for Emergency Management", "clerk-stenographer and junior employee services officer", "government_assignment",
          "1942-03", None, "March 1942 start; October 1943 or January 1944 depending on how the forms group federal work", "high",
          "From March 1942, Goodpasture held clerical and employee-services positions in the Office for Emergency Management.",
          "The federal application begins in central personnel. The other employment summary independently gives stenography and employee-services work.",
          "One form gives March 1942–October 1943 for this employment line; the other groups subsequent Price Administration and WRA work in an OEM entry to January 1944. The end of the central OEM posting is not established.",
          [ref("sf57"), ref("history")])
    claim("opa", "opa", "Price Administration", "employee services work", "government_assignment",
          None, None, "During the wartime federal sequence beginning March 1942; separate dates unknown", "high",
          "Goodpasture's federal employment application reports a transfer to Price Administration to help set up an employee-services program.",
          "The application describes the program in the Employee Relations Division and places it between earlier OEM personnel work and the WRA clerk posting.",
          "The Price Administration wording is struck through in the employer line on the later personnel application, but the federal continuation sheet describes the transfer and work explicitly. The records do not delimit a separate payroll or exact dates.",
          [ref("sf57"), ref("history", True)])
    claim("ou-payroll", "ou", "University of Oklahoma", "part-time secretary-clerk", "employment",
          "1937", "1941-06", "Start year and ending month in federal application", "confirmed",
          "Goodpasture worked part-time on the University of Oklahoma payroll while studying there.",
          "The application separately describes paid secretary-clerk work in faculty offices, the library and the University Press.",
          "The federal employment form dates the paid work from 1937 to June 1941. This is an earlier employer, not the immediate OSS predecessor.",
          [ref("sf57"), ref("education", True)], city="Norman", region="Oklahoma")
    claim("ou-student", "ou", "University of Oklahoma", "undergraduate student", "student",
          "1937", "1941", "Attendance years and degree, as reported", "high",
          "Goodpasture attended the University of Oklahoma from 1937 to 1941 and reported a B.S. degree.",
          "The education section identifies the university and lists a B.S. Attending the university is separate from the documented payroll relationship.",
          "The schooling predates the 1942 federal appointment and the 1944 OSS transfer.",
          [ref("education"), ref("sf57", True)], city="Norman", region="Oklahoma")

    def record(row, pid, name, box, status, identity, note, query, checked, rejected=0, action=None):
        action = action or FOLLOW_UP.get(row) or f"Compare Box {box} with an independent period identifier and a dated pre-OSS job or posting."
        updates.append(dict(person_id=pid, research_status=status, identity_status=identity,
                            identity_evidence=MATCH if pid == ANN else note, name_variants=["Ann Lorene Goodpasture"] if pid == ANN else None,
                            archival_review_priority="low" if pid == ANN else "high", manual_review_required=pid != ANN, next_action=action))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 174/{row}: "{name}" with OSS and 1940s work; {query}.',
                             query_variant_type="exact_name_variant_archival_and_period_employment_review", started_at=DATE + "T05:44:05-05:00",
                             completed_at=DATE + "T05:55:00-05:00", outcome="source_reviewed", sources_reviewed=1 + checked,
                             candidate_sources_rejected=rejected, rejection_reasons=note if rejected else None,
                             research_notes=" ".join(filter(None, (note, LEADS.get(row)))), next_action=action,
                             attempt_number=1, research_agent_version="before-oss-b1084-page174-close-v1"))

    record(45, ANN, "Ann L. Goodpasture", 282, "verified_employer_found", "confirmed",
           "The Civil Service transfer and applications establish immediate federal predecessor and earlier civilian employment separately. Exact end dates in the personnel applications differ.",
           "Ann Lorene Goodpasture, CIA and NARA declassified career chronology, Civil Service transfer, federal employment and education applications", 5,
           action="Compare the eventual effective date and the total federal appointment chronology against the original Box 282 records if they add precision.")
    for line in UNRESOLVED.splitlines():
        row, pid, name, box, checked, query, note = line.split("|")
        row, box = int(row), int(box)
        status = "requires_archival_review" if row in {4, 11, 12, 13, 14, 24, 26, 29, 33, 46} else "needs_identity_review"
        identity = "probable" if row in {9, 10, 32, 38} else "ambiguous"
        rejected = int(row in {1, 2, 5, 10, 11, 14, 17, 20, 21, 27, 28, 35, 37, 39, 41, 42})
        record(row, pid, name, box, status, identity, note, query, int(checked), rejected)
    return dict(bundle_version="batch-1084-page174-close-v1", reviewer=REVIEWER, sources=sources, organizations=orgs,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for cid, decision, why in (
            ("67966cf2-0fc8-5f34-ab35-94511e7d5e53", "plausible", "Rudolf and Rudolph agree on protected field, surname and initial; given-name difference needs original-card or independent corroboration."),
            ("6197159f-d3f8-5008-847a-32f4791266eb", "rejected", "Wholly different Army name. Field agreement does not establish the two filings identify one person."),
            ("afcd9ee6-22ed-5a0f-aa69-88c20f45cea7", "plausible", "Exact name and protected field coexist with a second, differently named Army line of the same date and category; verify original cards."),
            ("2de297f2-f105-58eb-842e-ac87c26bc916", "plausible", "Different surname without a corroborated alias. Verify original cards before assigning service or occupation."),
        ):
            writer.writerow(("candidate_match", cid, decision, why, REVIEWER, "army-page174-close-v1"))
