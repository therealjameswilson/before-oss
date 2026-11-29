"""Replay 32 row-level historical reviews for the remainder of index page 172."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1078_gilboy_bundle import C, DATE

P = "b1082-p172-"
REVIEWER = "Before OSS page 172 reviewer"
OUTPUT = ROOT / "research/evidence-page172-glump-through-gold_batch-1082_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1082.csv"
DATA = """2|2bc9c43f-d564-54d9-b6f6-d727f7a53e8c|Doris D Glump|277|Strict and initial-free searches located unlinked civil and surname indexes rather than a wartime cross-reference. Gump and Glumph are discovery variants, not corrections. The neighboring Elizabeth P. Glump is a separate source row.
3|91310439-9d18-5038-9a14-829d0c9d2a24|Elizabeth P Glump|277|No independent wartime record reviewed connects Elizabeth P. Glump to a named job. Initial-free, Glumph, and Gump variants do not resolve the uncommon indexed spelling. Do not infer a household or a job from the adjacent Doris entry.
5|8cf83ba0-3031-55ff-912d-de970d2a2ff6|Catherine V Glynn|277|Catherine Glynn records in cemetery and local indexes do not corroborate both the V initial and the wartime filing. Other Glynn names, including wartime and religious institutional records, cannot establish her work.
6|74857555-3893-5dba-bc01-5b21a98962ce|John G Glynn|277|Army and Navy-era references for men called John Glynn do not provide two independently corroborating identifiers for the G-initial filing. Keep the G and L entries separate and do not assign another man's military service or employer.
7|c3d14504-268f-5d5a-ae24-1c3b2262e7f0|John L Glynn|277|The Army field has the same protected identifier but renders the name as GLYNNFJOHN L. An extra F may be a transcription artifact, not a confirmed variant. The surname match is common; an original record or separate identity crosswalk is needed before assigning the civilian code.
8|680be4b1-3d63-5d09-84df-c8d3f3717a19|Thomas P Glynn|277|Civil indexes, military discovery and later same-name results do not confirm a wartime link to the P-initial filing. Later office or occupation records are not evidence of his pre-OSS employment.
9|d1518b6b-1558-588f-bd22-58d8aca5944c|Constantine Glyptis|277|The Army candidate and index share a protected field, but the Army name reads Costantinos M. Glyptis and the index Constantine Glyptis. No independent record links these forms for this person. Modern Philadelphia-area results are not prewar evidence; the Army occupation is withheld.
10|c58b827a-6cf4-55fb-8dc3-a42d6e4c906f|Andrew A Gmitter|277|The state and cemetery discovery did not verify the A-initial wartime identity or a specific job. A published notice for Andrew Paul Gmitter is a later namesake with a different middle name. Gmiter is only a search spelling.
12|c2213f00-677c-53fd-b4fc-faf6e6590413|Stanley J Gniewek|277|Veteran and local obituary indexes are useful leads but did not verify a wartime document or prior employment for the indexed J-initial person. Gniewiek and uninitialed results are not attributed to him.
13|5a9a10c5-1bfa-57e9-961c-3da992381dc1|Andrew J Gnoza|277|Pennsylvania census discovery and subsequent same-surname results do not independently link an Andrew J. Gnoza to the file or identify a job. Later namesakes are not used to infer wartime age, residence or employer.
15|fba35a43-aa8b-5111-b8de-3a147a40450f|Frank O Gochenour|278|The Illinois burial-index lead does not independently corroborate the wartime filing or give employment. Check comparable Gochenour and Gochnour spellings in original records rather than attributing the listing to a later namesake.
16|3d21a554-42bf-5928-add8-71d9d4968073|J C Godby|278|The Army record agrees with the protected field and both initials, but its date is November 3, 1945, after OSS closed. The Army civilian code is not retrospective proof of work before OSS. No given names are expanded.
17|3ab80eda-6132-5ff0-8b63-ba44a3e2cd59|Charlotte Godchaux|278|The 2015 Louisiana notices for Charlotte W. Godchaux do not establish a wartime cross-reference for the uninitialed file. New Orleans family histories and the Godchaux business name are not evidence that this person worked there.
18|a5ea6bf9-01f9-5a68-afd8-54e1cf95a24c|DeWitt R Goddard|278|State draft and wartime collection names did not corroborate both the DeWitt given name and the R-initial filing. The Michigan township name is not a personal match. Keep separate from all other Goddard entries.
19|4dc3993f-7efe-5dd6-9340-e39135d2502a|Lewis Goddard|278|The World War I memorial and the record for Richard Henry Lewis Goddard do not identify the uninitialed OSS filing. World War II name searches gave no independent earlier job or posting for this person.
20|70284bdf-2fc1-5ee0-936a-c99991a85c9d|Lillian G Goddard|278|The G-initial and initial-free searches found regional cemetery and biographical indexes but no demonstrable connection to this wartime file. Neither family clues nor roles of other Goddard names establish employment.
21|bb01e0b5-d268-5e57-ba24-6790a8c7ada4|Louis H Goddard|278|World War II camp and casualty indexes did not establish a crosswalk for the H-initial entry. Louis and Lewis appear as separately printed names. Neither is treated as a spelling correction or merged.
23|47bd15c5-225a-5bc9-981d-4921058129f0|Francis V Goden|280|Belmont poll-tax indexing supplied an uncorroborated name lead, not an OSS cross-reference or an employer. Preserve Francis V. Goden and the printed Box 280 locator; Goeden is a search form only.
25|a396dc46-ee53-5d67-8659-2916d66e049b|Chester Gody|278|The source gives master sergeant. Chester Gody and similar surnames in unit and local records did not identify an earlier unit or civilian trade. A printed grade alone does not establish the immediate predecessor.
26|44da251f-32c8-5711-a768-7754c13b3930|Amelia P Godzingsky|278|The exact name, Godzinsky, Godzinski and Godzińska variants did not produce an independent wartime employment record or corroborate the P initial. Maria Amelia Godzińska is a different name lead, not an alias.
28|36461795-41af-5bad-ac6c-fa50485bbce7|Rudolph Goehr|278|The OSS organization chart discussed in Danielle Rae Stein's archival study names composer and arranger Rudolph Goehr, and the French national library and Schoenberg collection distinguish Rudolf/Rudolph from Walter. The early Berlin radio work and the 1938 French film credit are documented. The later Kodak-sponsored program does not prove Kodak employment or an immediate OSS transfer.
29|f7f1e3f0-894f-5509-b17a-948d998c830e|George R Goergens|278|The 1941 U.S. Department of Agriculture directory names George R. Goergens as the Extension Service's laboratory unit senior cinematographer in charge. A National Archives record corroborates the film work. The exact uncommon name is promising, but no independent OSS cross-reference confirms that this is the Box 278 person.
31|31f89c59-7e54-5544-8ed5-eb9b0949664f|Marion J Goetsche|278|Searches for Marion Goetsche and Goetsch returned regional death-index and census leads without the J initial and an independent wartime link. No role or employer is assigned from this surname alone.
32|2fc3e721-e410-54ff-8030-aa172e013fb2|Joseph F Goetten|278|Court and Justice Department records show a same-name Joseph F. Goetten in postwar federal litigation. They describe cases about earlier tax years, not proof that counsel was employed in those years, and do not cross-reference OSS. Do not project the Tax Division back into wartime.
34|5ed83c88-54ea-5692-85dc-c5fb2f7a2973|Edward J Goff|279|Period death, cemetery, and serviceman indexes for similar Edward Goff names do not independently tie the J-initial name to this filing. A later obituary or a common exact name is insufficient to find an earlier employer.
36|7db6f314-f437-59b1-8b7d-ea7806b31e33|Elizabeth M Goffe|279|Vital-record and cemetery finds do not establish a dated employment or wartime record for Elizabeth M. Goffe. Goff and Goffe were checked separately and neither expansion nor related employment was inferred.
37|96053e42-dc05-5d53-aa9a-1baf5b14cab5|Hoover R Goffin|279|The index prints lieutenant but does not identify a branch. The Maine archive's shorter Hoover Goffin name is not a dated service crosswalk, and the older Herman O. Hoover Goffin is not an established match to the R-initial entry. No prior assignment or employer was verified.
38|e2816e00-f5ee-5ed5-8662-8b5611a5f469|James R Gohlke|279|The Korean War-era county record and later veteran and visual-arts names do not show a World War II identity crosswalk for James R. Gohlke or identify his earlier work. No later arts affiliation is assigned.
40|8e2790ad-0d42-5768-a405-d571efed3dbb|William L Goins|279|Other wartime or much later William Goins records do not corroborate the L-initial filing with a second independent identifier. The older Grayson County references are outside the relevant period. No branch or trade is inferred.
42|95bbab88-7b6f-5490-be6d-fef392ec109a|Zbigniew Golab|279|The linguist Zbigniew Gołąb's colleagues describe Polish underground service and participation in fighting in 1944. They do not report a U.S. OSS attachment or identify the indexed sergeant. The Polish name form is a plausible research lead, not a confirmed correspondence; later teaching is not prewar work.
44|c0621eac-4e3a-595d-a51a-9760bd703d99|Norman N Gold|279|The 1941 Agriculture Department directory's Norman L. Gold has a different initial. Modern same-name results and journal OCR do not substantiate a wartime link for the N-initial filing. No USDA or jewelry employment is attributed.
45|9108c4f5-4a13-58c9-be12-70c890ce9e0d|William J Gold|279|No source reviewed ties the J-initial wartime filing to a work record using two corroborating identity fields. Recent company filings and military records of other William Golds are not considered evidence of a pre-OSS employer."""
ROWS = {int(n): (pid, name, int(box), note) for n, pid, name, box, note in
        (line.split("|", 4) for line in DATA.splitlines())}
DECISION = {7: ("827b733f-71c7-57c4-9187-1b269d626155", "plausible"), 9: ("02d7d050-9859-5f91-b60a-7e1c73f6d460", "plausible"),
            16: ("90e63991-e25c-5d47-8e13-27ceff21055d", "accepted")}
FORMS = {2: "Doris Glump; Doris Glumph; Doris Gump; local indexes", 3: "Elizabeth Glump; Elizabeth Glumph; Elizabeth Gump; local indexes",
         5: "Catherine Glynn; 1940 listings and cemetery indexes", 6: "John Glynn; wartime veteran and casualty indexes", 7: "John Glynn; GLYNNFJOHN L; 1944 Army entry and variant records",
         8: "Thomas Glynn; civil and wartime records", 9: "Costantinos M. Glyptis; Constantinos Glyptis; 1943 Army data and naturalization discovery",
         10: "Andrew Gmitter; Andrew Gmiter; Andrew Paul Gmitter; state and cemetery discovery", 12: "Stanley Gniewek; Gniewiek; veterans and local indexing",
         13: "Andrew Gnoza; Pennsylvania 1940 census discovery", 15: "Frank Gochenour; Frank Gochnour; wartime and Illinois burial records",
         16: "J. C. Godby; 1945 Army field comparison and period census leads", 17: "Charlotte W. Godchaux; 1940s Louisiana and occupations",
         18: "DeWitt Goddard; De Witt Goddard; state wartime archives", 19: "Lewis Goddard; military memorial and wartime records",
         20: "Lillian Goddard; period and later local biographical indexing", 21: "Louis Goddard; war casualty and internment indexes",
         23: "Francis Goden; Francis Goeden; 1942 Belmont and WWII", 25: "Chester Gody; Godyz; master sergeant wartime service",
         26: "Amelia Godzinsky; Amelia Godzinski; Amelia Godzińska; wartime occupation", 28: "Rudolf Goehr; Rudolph Goer; Berlin radio; BnF; 1942 Musical Pictures; OSS MUSAC",
         29: "George Goergens; Extension Service; 1941 USDA directory and National Archives film credit", 31: "Marion Goetsche; Marion Goetsch; 1940s directory and civil indexing",
         32: "Joseph Goetten; federal legal briefs and Tax Division; 1940–50", 34: "Edward Goff; wartime ranks, civil and veteran indexes",
         36: "Elizabeth Goffe; Elizabeth Goff; 1940–45 work and institutional discovery", 37: "Hoover Goffin; Herman Hoover Goffin; Maine archive and 1940s lieutenant",
         38: "James Gohlke; 1940s employment and 1950s county military names", 40: "William Goins; 1942 veterans and occupational discovery",
         42: "Zbigniew Gołąb; linguistics memorials; Polish wartime records and OSS", 44: "Norman Gold; Norman L. Gold; 1941 USDA and 1940s wartime discovery",
         45: "William Gold; World War II military and prior employment"}
ACTION = {7: "Compare Box 277 and the original enlistment card to determine whether the F is a name-field artifact.",
          9: "Review Box 277 and the original Army or naturalization document for the recorded name forms and date. Do not publish the code from this comparison alone.",
          16: "Review Box 278 for separately dated work and the service sequence. Do not substitute the November 1945 occupation field.",
          28: "Compare Box 278 with the 1944 MUSAC organization sheet, early German and French programs, and payment or union records for his last named civilian employer.",
          29: "Compare Box 278 with Motion Pictures Section personnel files, agency transfer records and OSS film-unit files to establish identity and sequence.",
          32: "Request Box 278 and the District of Columbia bar or federal personnel records for a wartime link and a dated hire.",
          42: "Compare Box 279 and original Polish wartime rosters to distinguish or connect the indexed sergeant and the linguist. Do not treat the name variant as established."}


def build_bundle():
    sources = [dict(item, key=P + slug, access_date=DATE) for item, slug in zip(official_sources()[:2], ("index", "army"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 277–280", locator="Printed PDF p. 172; separately preserved index rows",
                      rights_notes="Protected fields are compared privately and never included in the published notes.")
    sources[1].update(locator="ASNEF.FIN.DAT; identity and November 1945 entry date compared privately")
    sources += [dict(source(P + slug, *args), access_date=DATE) for slug, *args in (
        ("stein", "https://escholarship.org/content/qt03172259/qt03172259.pdf", "Covert Sonics: Music and Acoustemologies of American Psychological Warfare",
         "Danielle Rae Stein", "University of California, Los Angeles; eScholarship", "2026-11-03", "Physical PDF pp. 79–80 and 112; early work, sources and OSS organization sheet, RG 226, Entry A1 139, container 171", C),
        ("bnf", "https://catalogue.bnf.fr/ark:/12148/cb14182050k", "Goehr, Rudolph (1906–1981)", "Bibliothèque nationale de France",
         "Bibliothèque nationale de France", None, "Authority record cb14182050k; alternate forms, occupations and 1938 Je chante catalog reference", B),
        ("schoenberg", "https://schoenberg.at/de/sammlung/bestaende/sondersammlungen/satellite-collection-g5", "Goehr (Rudolf) collection (G5)",
         "Arnold Schönberg Center", "Arnold Schönberg Center", None, "Collection G5, biographical note; Berlin study and musician identity", B),
        ("usda", "https://upload.wikimedia.org/wikipedia/commons/4/44/Directory_of_organization_and_field_activities_of_the_Department_of_Agriculture%2C_1941_%28IA_directoryoforgan431step%29.pdf",
         "Directory of organization and field activities of the Department of Agriculture, 1941", "United States Department of Agriculture",
         "United States Department of Agriculture; digitized public-domain copy", "1941", "Printed p. 9 (PDF p. 15), Extension Service, Motion Pictures Section, Laboratory Unit", A),
        ("film", "https://www.archives.gov/publications/prologue/1997/spring/markets.html", "Feeding the Cities", None,
         "National Archives and Records Administration", "1997", "Note 38; To Market! To Market, ca. 1924, NNSM(m)-33.79, Records of the Extension Service, RG 33", A),
    )]
    organizations = [
        dict(key="radio", canonical_name="Berlin radio", historical_name="Berlin radio", organization_type="broadcasting work, operator not specified",
             sector="journalism_and_media", city="Berlin", country="Germany",
             normalization_notes="The source describes radio work in Berlin without identifying the broadcaster as the legal employing organization."),
        dict(key="kodak", canonical_name="Musical Pictures (radio program)", historical_name="Musical Pictures", organization_type="radio program",
             sector="journalism_and_media", normalization_notes="The program's Eastman Kodak sponsorship is not an employment relationship with Eastman Kodak."),
        dict(key="usda", organization_id="fe92f024-a09d-5899-b6ad-5f3edc910924", canonical_name="United States Department of Agriculture",
             historical_name="U.S. Department of Agriculture", aliases=["Department of Agriculture", "USDA"], organization_type="federal department",
             sector="federal_government", city="Washington", state_or_region="District of Columbia", country="United States",
             normalization_notes="The historical federal employer is preserved; its Motion Picture Service is retained in the role and evidence notes."),
    ]
    affiliations, claims, updates, attempts = [], [], [], []
    identity = {7: "probable", 9: "probable", 16: "high_confidence", 28: "high_confidence", 29: "probable", 32: "probable", 42: "probable"}
    statuses = {16: "needs_temporal_review", 28: "requires_archival_review"}

    def ref(slug, context=False, locator=None):
        return dict(source_key=P + slug, support_type="context_only" if context else "supports", locator_override=locator)

    def add(row, slug, kind, confidence, quality, text, evidence, timing, refs, **affiliation):
        pid, _, box, match = ROWS[row]
        key = P + slug
        common = dict(key=key, person_id=pid, source_quality=quality, claim_confidence=confidence,
                      publication_status="publish_qualified" if confidence == "medium" else "published")
        if affiliation:
            affiliations.append(dict(common, identity_confidence=identity[row], research_notes=timing, **affiliation))
        claims.append(dict(common, claim_type=kind, affiliation_key=key if affiliation else None, claim_text=text, evidence_paraphrase=evidence,
                           identity_match_assessment=match, match_notes=match, temporal_assessment=timing,
                           sources=[*refs, ref("index", True, f"Printed PDF p. 172 row {row}, Box {box}")]))

    add(28, "goehr-berlin", "other_pre_oss_affiliation", "high", C, "Rudolph Goehr worked in Berlin radio as a musical assistant, pianist and arranger before his OSS years.",
        "Stein's archival study cites a contemporary music critic's later account of Goehr's work preparing a 1930 broadcast; the Schoenberg collection independently corroborates his musical background in Berlin.",
        "The radio work is documented around 1930. Neither a named contractual employer nor the final work before OSS is established.",
        [ref("stein"), ref("schoenberg", True)], organization_key="radio", organization_name_as_found="Berlin radio", relationship_type="professional_affiliation",
        role_title="musical assistant, pianist and arranger", occupation="music arrangement", city="Berlin", country="Germany",
        date_precision="Documented in connection with a 1930 production", pre_oss_temporal_basis="documented_prewar")
    add(28, "goehr-jechante", "other_pre_oss_affiliation", "high", B, "The French national library records a music-direction credit under the form Rudolph Goer for the 1938 film Je chante.",
        "The film citation distinguishes Rudolph Goer's direction credit from Christian Stengel's film direction and links the artist to the Rudolph Goehr authority record.",
        "The cataloged 1938 film credit is prewar and does not establish payroll, studio employment or an immediate predecessor.",
        [ref("bnf"), ref("stein", True)], organization_name_as_found="Je chante (film)", relationship_type="professional_affiliation", role_title="music direction credit",
        occupation="musical direction", start_date="1938", end_date="1938", date_precision="Film copyright year, not a contract interval", pre_oss_temporal_basis="documented_prewar")
    add(28, "goehr-kodak-program", "other_pre_oss_affiliation", "medium", C,
        "By late 1942, Goehr was working on the Eastman Kodak-sponsored radio program Musical Pictures. His OSS entry date is not established here.",
        "Stein identifies the radio program and later documents his role on the OSS MUSAC organization sheet. The sponsor is not established as the employer.",
        "The source places the program before his documented OSS project, not necessarily before any earlier OSS assignment.",
        [ref("stein")], organization_key="kodak", organization_name_as_found="Musical Pictures", relationship_type="professional_affiliation",
        role_title="musician and arranger", date_precision="Documented by late 1942; exact dates and transition unverified", pre_oss_temporal_basis="temporal_relation_uncertain")
    add(29, "goergens-usda", "other_pre_oss_affiliation", "medium", A,
        "A plausible match, cinematographer George R. Goergens, is listed as the Agriculture Department's senior cinematographer in charge of the Laboratory Unit in 1941.",
        "The contemporary personnel directory names the Motion Pictures Section assignment. National Archives holdings independently credit the same initialed name in an earlier Extension Service film.",
        "The civilian work is dated for the cinematographer, but the Box 278 match remains provisional. No immediate transfer or last civilian employer is asserted.",
        [ref("usda"), ref("film", True)], organization_key="usda", organization_name_as_found="Department of Agriculture", relationship_type="employment",
        employer_name_status="named", role_title="senior cinematographer in charge, Motion Pictures Section Laboratory Unit",
        occupation="cinematography", date_precision="Contemporary listing in 1941; appointment dates unknown", pre_oss_temporal_basis="documented_prewar")
    add(16, "godby-army", "identity", "high", A, "A November 1945 Army entry agrees with the J. C. Godby filing on both initials and a protected identifier.",
        "The entry confirms the correspondence privately, but the identifier and occupational field are not reproduced.",
        "The date November 3, 1945 is after OSS ended and cannot demonstrate his pre-OSS occupation.", [ref("army")])

    checked = {7: 2, 9: 2, 16: 2, 17: 2, 19: 2, 28: 4, 29: 3, 32: 2, 37: 2, 42: 3, 44: 2}
    excluded = {2, 3, 5, 6, 7, 9, 10, 13, 15, 16, 17, 18, 19, 21, 23, 26, 28, 29, 31, 32, 36, 37, 38, 40, 42, 44, 45}
    for row, (pid, name, box, note) in ROWS.items():
        confidence = identity.get(row, "ambiguous")
        action = ACTION.get(row, f"Compare Box {box} against an independent period identity and dated earlier work or service record.")
        updates.append(dict(person_id=pid, identity_status=confidence, identity_evidence=note,
                            research_status=statuses.get(row, "needs_identity_review"), archival_review_priority="high", next_action=action,
                            manual_review_required=confidence != "high_confidence", name_variants=["Rudolf Goehr", "Rudolph Goer"] if row == 28 else None))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index PDF p. 172/{row}: "{name}" with OSS, 1940s service and occupation; variant and period searches: {FORMS[row]}.',
                             query_variant_type="exact_name_variant_archival_and_period_employment_review", started_at=DATE + "T05:11:30-05:00",
                             completed_at=DATE + "T05:18:30-05:00", outcome="source_reviewed", sources_reviewed=checked.get(row, 1),
                             candidate_sources_rejected=int(row in excluded), rejection_reasons=note if row in excluded else None,
                             research_notes=note, next_action=action, attempt_number=1, research_agent_version="before-oss-b1082-page172-v1"))
    return dict(bundle_version="batch-1082-page172-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row, (cid, decision) in DECISION.items():
            writer.writerow(("candidate_match", cid, decision, ROWS[row][3], REVIEWER, "army-page172-v1"))
