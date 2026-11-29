"""Reproduce the remaining 34 saved reviews of personnel-index page 170."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1078_gilboy_bundle import C, DATE


P = "b1080-p170-"
REVIEWER = "Before OSS page 170 reviewer"
OUTPUT = ROOT / "research/evidence-page170-ginke-glander-review_batch-1080_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1080.csv"
DATA = """1|34dfd44a-f317-58b1-9de5-8c5731177219|Howard S Gilstrap|274|The Texas wartime newspaper searches yielded Gilstrap names but not an inspectable cross-reference for Howard S. The later Hanford surname lead does not establish a wartime match or earlier work. Do not use the neighboring Harold E. Gilstrap filing.
2|6f01c04e-6009-5b46-bae4-e18acde45a68|Ralph L Gimera|274|The Army candidate agrees on a protected field but is Ralph J. Gimera, not Ralph L. Its September 1945 entry is also late in OSS's existence. No corroborating record reconciles the initial or places the Army entry before OSS.
3|5a7653b8-c5f2-521e-b9e2-367a5ed295b7|James H Ginegerich|274|The PDF clearly prints Ginegerich. A protected Army match for James H. Gingerich dated June 1945 could reflect a spelling error, but independent identity and sequence are unproved. Do not publish a civilian status based on that Army field.
4|ddad3230-e56c-5295-b731-cb664845265f|Steve J Gineris|274|The Steve/Stephen and Gineris wartime searches yielded surname and burial leads but no item reconciling the J initial with an earlier job or a wartime record for the indexed person.
6|a83f06c4-5d47-52c3-ab67-24e99eb7291c|Haralambos Ginis|274|The overseas memorial register names Haralambos Ginis as a volunteer with the OSS Greek Operational Group in 1944. This dates a wartime association, not a prior occupation, employer, or assignment. Greek-script and alternate transliteration searches did not establish prior work.
7|4cb48dea-aee3-57a6-be09-11cb2db594ee|Robert C Ginke|274|The obituary explicitly links the distinctive name to OSS and gives Dunphy boatbuilding from 1935, Burger Boat work, and then Navy entry in 1944 followed by OSS selection. A later Oshkosh Truck record is not evidence of a wartime job. The two civilian yards and the military pathway are distinct.
8|55a70f14-127b-5aef-979c-8839a9c6ae80|Mary R Ginnaty|274|The Minnesota census surname lead and a much later commercial profile did not link Mary R. Ginnaty to the wartime filing. No pre-OSS employer was established.
9|de953f1b-4705-50c2-b93b-c4fe8c8ccaf4|Albert P Ginouves|274|The World War I 102nd Field Signal Battalion muster result is promising on the name and initial, but the original scan was unavailable through the search interface and no second identifier connects that signalman to this OSS file. No branch or unit is attributed to the index entry.
11|1056f4ef-19f4-56b8-85d6-03192e477973|Joseph F Gioia|274|Joseph F. and Joseph Francis Gioia brought up several unrelated or uncorroborated names. The F initial does not by itself establish Francis. The reviewed Army/OSS discovery and earlier occupation searches still lack an independent identifier; the 15 prior adapter attempts are not an identity finding.
12|77e8acab-c898-553a-8906-d94e0d55cd7f|Peter Giolitto|274|Rockford library index and wartime searches did not link Peter Giolitto to an earlier occupation. Later scholarship under the same name and a record for Anton Giolitto do not identify the indexed person.
14|578b9f66-5333-57cd-86e3-3caf0c165265|Joseph Giordano|274|Multiple wartime or postwar results use this common name. No second and third identifying fields tie one candidate to the uninitialed filing. Keep distinct from the separately indexed Felix M. Giordano.
15|3a242bdc-5ab4-5c8f-a8f6-51b4fc1560df|Mary R Giordano|274|Mary and Mary R. Giordano bring up modern namesakes and records lacking the middle initial. The search did not establish two corroborating identifiers, a contemporaneous work record, or a wartime OSS connection outside this index.
16|703e9f3f-ad11-5533-ad5d-576eac8caf5d|Nicholas P Giovan|274|The indexed Giovan, plus Giovan without initial and Giovanni forms, yielded no contemporary work record tied to the P-initial person. Do not expand the surname or assign work to him based on Giovanni/Giovannetti namesakes.
17|abed6b77-1e50-553e-8943-856cbde37991|Evelyn H Giovanetti|274|A later Maryland same-name lead does not corroborate the wartime identity or show prior work. The original single-n Giovanetti is retained; searches with Giovannetti were exploratory only.
19|7ca24f45-a35c-5df0-a4a7-ad680be648d0|Alfred Giovetti|275|The first-lieutenant grade is printed; the 1940 federalization roster did not verify a Giovetti match. Later namesakes and an image-only NARA release did not establish any pre-OSS Army unit or prior civilian work. Alfred and Alfredo are search variants only.
20|e55798a3-279f-5fb5-97c4-e361aa8c3ed7|Andrich Giovinno|275|The rendered PDF prints Giovinno with two n's. Giovino, Giovinno and given-name experiments did not identify a linked period record. Neither given name nor surname is silently corrected from the indexed spelling.
21|12fc7d58-4aad-5e8b-aa9d-0d76c05cd334|Armand D Girard|275|The wartime Army and cemetery discovery yielded multiple Armand Girard names, but no work record linking the D initial and a second identifier. Do not infer a branch or occupation from another Girard entry.
22|c7b9d3f0-be43-5c4e-826b-2d38f3820d26|Blanche A Girard|275|The A-initial filing could not be distinguished from other Blanche Girard records using the available wartime and occupation searches. A shared surname does not connect her to Armand Girard.
24|d405cf9a-f313-578f-9c95-b0f1ab67072e|Clifford Giroux|275|An obituary under Henry Clifford Giroux and other Giroux records provide no corroborating link to the uninitialed U.S. OSS index entry. No Canadian affiliation or trade is inferred from those records.
25|0034d537-6d27-5a63-81f7-8b07f0e366ee|Sara L Gissen|275|Sara/Sarah and Gissen variants did not yield a linked 1940–45 official or institutional record. Neither the L initial nor the indexed spelling can be expanded on the available evidence.
26|e2a0f45b-be22-5651-a8ea-813c5a4f633b|James Gissendamer|275|The unusual single-m ending is visible in the original. Gissendanner and Gissendarner searches mostly returned unrelated, much later namesakes. Do not treat a modern alias or search variant as an archival identity.
27|ceaf97bd-65b8-5444-bbe2-0b832590ac31|Nathan N Gitleson|275|A private field agrees with Nathan N. Gittleson's 1942 Army entry, but the PDF prints Gitleson. A later directory/name index is not an independent bridge for the protected comparison. The occupation field stays out of public claims until the spelling conflict is corroborated.
28|e11c94c1-0b5b-5c14-9337-abcf584d8a62|Edward H Gittines Sr.|275|The printed Senior marker and H initial are retained. Searching with and without the suffix yielded surname results and an image-only archival lead without a verified match or dated prior work. Do not transfer a Junior's information.
29|8f7dac45-248f-5589-98aa-e73ad86d52bd|Willard A Gittleman|275|The A-initial name and Gittelman variants returned no dated work record with a wartime identity crosswalk. No employer can be assigned on surname alone.
30|ca1c2bd5-ec38-5d8c-82bf-8d608141c390|Anthony E Giudici|275|The 1951 San Rafael newspaper article is an identity lead: its accessible rendering describes an Anthony E. Giudici as a wartime OSS captain and puts his accounting study after discharge. The period page image was not inspectable. No prewar accountant role or last employer is recorded from it.
32|246f17f8-64a1-5700-bd19-8df0e55dfd38|Walker F Givan|275|Name and a nonshared protected field agree privately with the 12 January 1943 Army entry for this row only. That entry does not establish an employer, a specific unit, or the immediate Army-to-OSS sequence. The same-name filing on the next line has no independently established bridge.
33|b656a909-1db9-5916-ad54-8e01e1a7af10|Walker F Givan|275|The second printed Walker F. Givan line is retained separately. No independent cross-reference to the Army record or to the first line was established for this row. Later city-directory name leads do not transfer evidence from the first filing.
34|df76c1aa-675a-5e54-a1ca-9d8b8e020778|C W Givens|275|The index supplies only C and W. Initialed wartime and occupational searches did not establish the given names or an employing organization. Different first names with the same initials are not treated as resolved alternatives.
36|32c7df25-0af1-54ad-95ca-4770c3c46453|Raymond G Gjessing|275|NARA's OSS director's microfilm list gives the exact name at the end of Roll 136(2)'s personnel range 113–174. That is a direct second archival locator, not a description of a prior job. The other Gjessing records are not an employment bridge.
37|cbd9547f-813b-5422-8a26-509ba3ebb39b|Robert E Gladden|275|The E-initial and wartime-name searches turned up general directories, rosters and unrelated results rather than an independent OSS-linked employment record. Keep distinct from other Robert Gladden names and do not infer a college or trade.
40|46c9bce8-b185-54d3-85de-9313f4c44aab|Henry J Glander|270|The Wisconsin Historical Society names Henry J. Glander at the Manitowoc Glander Art Studio from the mid-1920s. The transcribed 1998 obituary gives photography from 1927 and wartime Army service from 1942. Neither directly links him to OSS. The index's Box 270 and different shelf location are retained.
41|2f4ec621-c819-5314-ae7d-7bbe58ae1fa0|Paul J Glantz|275|The Black Mountain College bulletin was a discovery lead, not an inspectable link to Paul J. Glantz or employment. Glantz/Glanz searches and Army-school rosters did not supply an OSS identity crosswalk.
43|0355de70-e55f-5023-b15d-4c6b1051e9f2|Frederick K Glasbrenner|275|An identifier shared with a differently named index person is not a unique link. The Army record names Robert S. Mantho, not Frederick K. Glasbrenner. Reject the Army attribution for Glasbrenner; do not use the occupational field or merge either identity.
46|25ca1e04-bc35-5e5f-80d1-b43c5e32f1a3|Austin O Glass|275|The lieutenant-colonel grade is visible in the index. Period rosters and photo indexes did not provide an independently linked Austin O. Glass appointment or employer. The grade alone does not establish an immediate unit or branch."""
ROWS = {int(n): (pid, name, int(box), note) for n, pid, name, box, note in
        (line.split("|", 4) for line in DATA.splitlines())}
FORMS = {1: "Texas newspapers; Hanford surname lead", 2: "Ralph J. Gimera; Army entry date", 3: "James H. Gingerich; 1945 Army",
         4: "Steve/Stephen Gineris", 6: "Haralambos/Charalambos Ginis; Χαράλαμπος Γκίνης; Greek Operational Group",
         7: "Robert Charles Ginke; Dunphy; Burger Boat; Navy; archive and company histories", 8: "Mary Ginnaty; 1940 Minnesota census",
         9: "Albert Ginouves; 102nd Field Signal Battalion; 1940–43", 11: "Joseph Gioia; Joseph Francis Gioia; wartime Army",
         12: "Peter Giolitto; Rockford library", 16: "Nicholas Giovan; Giovanni", 17: "Evelyn H. Giovannetti; Maryland",
         19: "Alfredo Giovetti; U.S. first lieutenant; mobilization roster", 20: "Andrich Giovino; Andrich Giovinno",
         24: "Henry Clifford Giroux; Clifford Giroux", 25: "Sara/Sarah Gissen", 26: "James Gissendanner/Gissendarner",
         27: "Nathan N. Gittleson; 1942 Army; civilian clerk", 28: "Edward H. Gittines; Edward Gittines Sr.",
         29: "Willard Gittleman/Gittelman", 30: "Anthony Giudici; San Rafael; accounting; Army and CIA discovery",
         32: "Walker F. Givan; 1940–43 occupation and Army entry", 33: "Walker F. Givan; city-directory and duplicate check",
         34: "C. W. Givens; CW Givens", 36: "Raymond Gjessing; NARA director's index; Norway",
         40: "Henry John Glander; Wisconsin Historical Society; photo studio; World War II Army", 41: "Paul Glantz/Glanz; Black Mountain College",
         43: "Frederick Glasbrenner; Robert S. Mantho; shared-field comparison", 46: "Austin O. Glass; Austin Glass; lieutenant colonel"}
ACTION = {
    2: "Reconcile the L and J middle initials in Box 274 and original Army orders; check whether September 1945 preceded the recorded OSS relationship.",
    3: "Ask Box 274 and the original Army entry to resolve the printed Ginegerich/Gingerich difference and late-war chronology.",
    6: "Request Box 274 and Greek Operational Group recruitment/attachment records for a specific dated role before his volunteer service.",
    7: "Compare Box 274, Navy muster rolls and company records for the precise yard-to-Navy and Navy-to-OSS dates and assignment orders.",
    27: "Reconcile Gitleson and Gittleson in Box 275 or original enlistment papers before using the civilian occupation category.",
    30: "Inspect the original 1951 newspaper page and Box 275; search the verified full identity in civilian directories published before service.",
    32: "Request Box 275 and 1943 Army orders for earlier work or the prior unit. Do not merge the same-name row without an archival cross-reference.",
    33: "Request the separately indexed Box 275 filing and compare its folder heading, unit and service dates with row 32.",
    36: "Request Box 275 and director's microfilm Roll 136(2), personnel files 113–174, to locate the earlier work or recruitment record.",
    40: "Request Box 270 at 230/86/31/06 and compare the enlistment papers with the Manitowoc photographer's institutional and newspaper records.",
    43: "Compare the separate Glasbrenner and Mantho personnel folders to determine which original record owns the shared or misindexed field.",
}
ARMY = {
    2: ("8f2369f0-67dc-51f0-aa78-2ebe5ccfab85", "plausible"),
    3: ("237f1216-e16f-5f90-be5f-fe71b9fcb4a6", "plausible"),
    27: ("a550ed96-4b3a-5623-aa45-57664562e003", "plausible"),
    32: ("103db064-9217-5759-80b5-71bb28b079ea", "accepted"),
    43: ("76cca015-02ae-5287-93ce-19ba62a6ccfe", "rejected"),
}


def build_bundle():
    sources = [dict(official_sources()[0], key=P + "index", access_date=DATE,
                    archival_identifier="RG 226, Entry A1-224, Boxes 270, 274 and 275",
                    locator="Printed PDF p. 170; 46 separately preserved entries",
                    rights_notes="Protected fields withheld from all public artifacts.")]
    sources += [dict(source(P + slug, *args), access_date=DATE) for slug, *args in (
        ("ginke", "https://www.konrad-behlman.com/obituaries/robert-charles-ginke", "Robert Charles Ginke",
         None, "Konrad-Behlman Funeral Homes", "2008", "Opening lifetime chronology; Dunphy, Burger Boat, Navy and OSS in that order", C),
        ("dunphy", "https://lolcbc.org/boating-history/outboard/dunphyboatcompany/", "Dunphy Boat Company", None,
         "Land-O-Lakes Classic Boat Club", None, "Company name and move to Oshkosh in the mid-1930s; contextual history, not a personnel record", "D_correlative_or_secondary"),
        ("burger", "https://www.burgerboat.com/about/history/", "Burger History", "Burger Boat Company",
         "Burger Boat Company", None, "Wartime Manitowoc shipyard history; contextual corroboration, not a staff register", B),
        ("glander", "https://www.wisconsinhistory.org/record/image/W012IAK/john-a-glander-photographer",
         "John A. Glander, Photographer", "Henry J. Glander (photograph)", "Wisconsin Historical Society", None,
         "Image W012IAK, Glander Art Studio photographs and miscellaneous records; narrative names Henry J. and the 1925 start", B),
        ("glander-obit", "https://www.2manitowoc.com/44Globit.html", "Henry John Glander obituary transcription",
         None, "Manitowoc County genealogy archive", "1998", "Henry John Glander section; wartime Army service and a photography chronology beginning in 1927", C),
        ("ginis", "https://www.uswarmemorials.org/html/people_details.php?PeopleID=24693", "Ginis Haralambos", None,
         "American War Memorials Overseas", None, "Greek Operational Group (OSS) Soldier Monument; wartime association, not earlier work", "D_correlative_or_secondary"),
        ("director", "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/directors-microfilm-roll-list.pdf",
         "Selected OSS Documents, 1941–1945: Microfilm Roll List and Index", "National Archives and Records Administration",
         "National Archives and Records Administration", None, "RG 226, Entry 180, printed p. 311, Roll 136(2), personnel file numbers 113–174", A),
        ("army", "https://catalog.archives.gov/id/1263923", "Electronic Army Serial Number Merged File, ca. 1938–1946",
         "Adjutant General's Office; National Personnel Records Center; National Archives and Records Administration",
         "National Archives and Records Administration", "1938–1946; merged 2002", "NAID 1263923; match and field assessed privately", A),
    )]
    organizations = [
        dict(key="dunphy", canonical_name="Dunphy Boat Company", historical_name="Dunphy Boat Company",
             organization_type="boatbuilder", sector="business_and_industry", city="Oshkosh", state_or_region="Wisconsin", country="United States",
             aliases=["Dunphy", "Dunphy Boat Manuf. Co."], normalization_notes="The obituary uses Dunphy; spelling expanded in the canonical label only."),
        dict(key="burger", canonical_name="Burger Boat Company", historical_name="Burger Boat Company", aliases=["Burger Boat"],
             organization_type="shipyard", sector="business_and_industry", city="Manitowoc", state_or_region="Wisconsin", country="United States",
             normalization_notes="The obituary's employer wording is retained. A Navy construction contract is not Navy employment."),
        dict(key="navy", organization_id="3960fa8e-a551-56cf-9a81-a468deaa2e2f", canonical_name="United States Navy", historical_name="United States Navy",
             aliases=["U.S. Navy"], organization_type="military service", sector="military", country="United States",
             normalization_notes="Service-level entity; no narrower Navy unit is inferred from the obituary."),
        dict(key="studio", canonical_name="Glander Art Studio", historical_name="Glander Art Studio",
             organization_type="photography studio", sector="arts_and_culture", city="Manitowoc", state_or_region="Wisconsin", country="United States",
             normalization_notes="Historical name of the family photography studio identified by the Wisconsin Historical Society."),
    ]
    affiliations, claims = [], []

    def link(slug, context=False, locator=None):
        return dict(source_key=P + slug, support_type="context_only" if context else "supports", locator_override=locator)

    def claim(row, slug, kind, wording, evidence, timing, quality, confidence, refs, aff=None):
        pid, _, box, note = ROWS[row]
        shared = dict(key=P + slug, person_id=pid, source_quality=quality, claim_confidence=confidence,
                      publication_status="published" if confidence in ("high", "confirmed") else "publish_qualified")
        if aff:
            affiliations.append(dict(shared, identity_confidence="probable" if row == 40 else "high_confidence", research_notes=timing, **aff))
        claims.append(dict(shared, affiliation_key=P + slug if aff else None, claim_type=kind, claim_text=wording,
                           evidence_paraphrase=evidence, temporal_assessment=timing, identity_match_assessment=note, match_notes=note,
                           sources=[*refs, link("index", True, f"Printed PDF p. 170 row {row}, Box {box}")]))

    claim(7, "ginke-dunphy", "other_pre_oss_affiliation", "Robert C. Ginke began building boats for Dunphy in 1935, before his work for Burger Boat and Navy service.",
          "His published obituary gives the starting year and the order of his two civilian shipbuilding jobs and wartime service.",
          "Dunphy is documented from 1935; the obituary gives the onset of World War II as a broad end point, not an exact departure date.", C, "high", [link("ginke"), link("dunphy", True)],
          dict(organization_key="dunphy", organization_name_as_found="Dunphy", role_title="boatbuilder", occupation="boatbuilding", relationship_type="employment",
               employer_name_status="named", start_date="1935", date_precision="Started in 1935; end date unspecified", pre_oss_temporal_basis="documented_prewar",
               city="Oshkosh", state_or_region="Wisconsin", country="United States"))
    claim(7, "ginke-burger", "last_civilian_pre_service", "Burger Boat was Ginke's last documented civilian employer before he joined the Navy in 1944.",
          "The obituary places his minesweeper construction at the Manitowoc shipyard after Dunphy and before Navy entry. The company history corroborates the yard's wartime work, not the personal appointment.",
          "The obituary sequences the yard and Navy, without documenting the exact hire, departure or enlistment dates.", C, "high", [link("ginke"), link("burger", True)],
          dict(organization_key="burger", organization_name_as_found="Burger Boat", role_title="minesweeper construction worker", occupation="boatbuilding",
               relationship_type="employment", employer_name_status="named", date_precision="After Dunphy and before reported Navy entry in 1944",
               last_civilian_pre_service=True, pre_oss_temporal_basis="strongly_date_bounded", city="Manitowoc", state_or_region="Wisconsin", country="United States"))
    claim(7, "ginke-navy", "immediate_pre_oss_affiliation", "Ginke joined the United States Navy in 1944 and was then selected for an OSS shipbuilding project.",
          "The published obituary explicitly connects the Navy entry to his selection for the OSS work.",
          "The sequence is explicit; the Navy unit, exact transfer date and length of any intervening training are not documented here.", C, "high", [link("ginke")],
          dict(organization_key="navy", organization_name_as_found="United States Navy", role_title="Navy serviceman", relationship_type="military_assignment",
               start_date="1944", date_precision="Navy entry in 1944; OSS assignment date unspecified", immediate_pre_oss=True, pre_oss_temporal_basis="explicit_immediate"))
    claim(40, "glander-studio", "other_pre_oss_affiliation", "A plausible match, Henry John Glander of Manitowoc, worked in the Glander Art Studio before wartime Army service.",
          "The state historical society documents his start alongside his father; the obituary places his photography career before entering the Army in 1942.",
          "These dates are for the photographer. His match to this OSS filing remains provisional. The sources date the start to 1925 and 1927 respectively.",
          B, "medium", [link("glander"), link("glander-obit")],
          dict(organization_key="studio", organization_name_as_found="Glander Art Studio", role_title="photographer", relationship_type="employment",
               employer_name_status="named", date_precision="Documented in the 1920s; identity remains provisional", pre_oss_temporal_basis="documented_prewar",
               city="Manitowoc", state_or_region="Wisconsin", country="United States"))
    claim(6, "ginis-context", "identity", "An overseas memorial register identifies Haralambos Ginis with an OSS Greek Operational Group in 1944.",
          "The register's distinctive exact name and wartime OSS connection corroborate the index; it does not identify a civilian employer or earlier military role.",
          "Wartime OSS context only, not evidence about the preceding affiliation.", "D_correlative_or_secondary", "medium", [link("ginis")])
    claim(32, "givan-army-context", "identity", "A U.S. Army entry dated 12 January 1943 agrees with this Walker F. Givan filing.",
          "The full indexed name and a nonshared protected field agree with the Army enlistment record. The comparison is not assigned to the separate same-name filing.",
          "The Army date alone does not establish the next assignment or a civilian employer.", A, "confirmed", [link("army")])
    claim(36, "gjessing-director-context", "identity", "The NARA director's microfilm list independently indexes Raymond G. Gjessing in its OSS personnel section.",
          "The guide gives the same distinctive full initialed name as the terminal name of a personnel file-number range.",
          "This corroborates the archival identity and points to another record to request; it does not document pre-OSS work.", A, "high", [link("director")])

    status_by_row = {6: "requires_archival_review", 7: "verified_employer_found", 30: "needs_temporal_review", 32: "requires_archival_review",
                     36: "requires_archival_review", 43: "conflicting_sources"}
    identity_by_row = {2: "probable", 3: "probable", 6: "high_confidence", 7: "high_confidence", 27: "probable", 30: "probable",
                       32: "confirmed", 36: "high_confidence", 40: "probable", 43: "conflicting"}
    variants = {7: ["Robert Charles Ginke"]}
    # Counts refer to records reviewed, not the number of search hits. Every
    # review includes its primary index row. Unopened discovery leads do not count.
    checked = {2: 2, 3: 2, 6: 2, 7: 4, 19: 2, 27: 2, 32: 2, 36: 2, 40: 3, 43: 2}
    rejected = {2, 3, 7, 11, 12, 14, 15, 24, 26, 27, 43}
    updates, attempts = [], []
    for row, (pid, name, box, note) in ROWS.items():
        identity = identity_by_row.get(row, "ambiguous")
        action = ACTION.get(row, f"Compare Box {box} with dated wartime identity and employment records before attributing an earlier role.")
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=note,
                            research_status=status_by_row.get(row, "needs_identity_review"), next_action=action,
                            manual_review_required=identity not in ("high_confidence", "confirmed"), archival_review_priority="high",
                            name_variants=variants.get(row)))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index PDF p. 170/{row}: "{name}" with OSS, wartime, and prewar occupation; additional forms or source context: {FORMS.get(row, name)}.',
                             query_variant_type="exact_name_wartime_archival_and_occupation_discovery",
                             started_at=DATE + "T04:31:00-05:00", completed_at=DATE + "T04:39:00-05:00",
                             outcome="source_reviewed", sources_reviewed=checked.get(row, 1), candidate_sources_rejected=int(row in rejected),
                             rejection_reasons=note if row in rejected else None, research_notes=note, next_action=action,
                             attempt_number=16 if row == 11 else 1, research_agent_version="before-oss-b1080-page170-v1"))
    return dict(bundle_version="batch-1080-page170-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row, (candidate_id, decision) in ARMY.items():
            writer.writerow(("candidate_match", candidate_id, decision, ROWS[row][3], REVIEWER, "army-page170-v1"))
