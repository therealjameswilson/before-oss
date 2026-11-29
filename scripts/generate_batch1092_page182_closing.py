"""Reproduce 37 first page 182 dispositions and one earlier-filing follow-up."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1091_page181_opening import DATE, MATCH

P = "b1092-p182-close-"
REVIEWER = "Before OSS page 182 closing reviewer"
OUTPUT = ROOT / "research/evidence-page182-griffin-through-griswold-closing_batch-1092_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1092_closing.csv"
FRANK = "c078cbaf-f081-5a69-bba4-b0eb6ea6ef8b"
MILTON = "fae94705-43d9-5e0b-8567-70e624282604"
ALBERT = "16391e18-0198-55de-8bba-311f0c7d1533"
ARVIE = "7f6ef1bb-3719-5154-9adb-16614f2d5a16"
GRIMMEL = "c0e4cbc2-da92-52d0-bbfd-bdee542f8907"
GRIMES_CONFLICT = ("The protected field concords but the Army entry reads Albert C. Griles and omits the indexed suffix Jr. "
                   "No independent source resolves both discrepancies. Keep the original Grimes filing and do not attach the Army occupation.")
ARMY = (
    (8, MILTON, "Milton W. Griffith", 294, "1e74a199-ee33-53cd-a809-457d157e7756", "1942-05-11", "543", MATCH),
    (12, "9fda3c67-62d8-5ac5-93ba-540376a0f986", "Thomas E. Griffith", 294, "0c0e80b6-eb2d-58e8-b11b-76847c5b9397", "1943-05-08", "993", MATCH),
    (31, ALBERT, "Albert C. Grimes Jr.", 295, "8fc60e22-e988-5504-9f6a-b36fd3a49940", "1944-01-14", "024", GRIMES_CONFLICT),
    (32, ARVIE, "Arvie Grimes", 295, "7c772f87-04d4-549f-8771-ad56fd8f0f06", "1945-11-28", "014", MATCH),
)

# Individual discovery queries are recorded separately; snippets do not count
# as sources reviewed. These are archive/identity referrals, not findings of absence.
CASES = """1|a2733a1c-a2a0-55f3-b78d-2bae3d1f836e|Smith B. Griffin|294|identity|Smith B. Griffin and Smith Griffin, wartime military registers and period work|No independently corroborated person with the same uncommon given name and B initial was dated to this filing. A surname-order or list hit supplies no job.
2|3942d317-dc10-53c5-98f0-781d27671360|William J. Griffin Jr.|294|identity|William J. Griffin Jr. and initial/suffix versions, wartime service and prior work|The federal memorial is a same-name lead without a linking personnel-file identifier or prewar workplace. Do not assign its branch, service dates or occupations here.
3|413d4148-69c0-55d0-a754-7ec72c31ab00|Hugh Clinton Griffis|294|archive|Hugh Clinton Griffis, Hugh C. Griffis, military appointment and prewar work|A later third-of-the-name discovery is not this un-suffixed wartime person. Do not infer any affiliation from other Griffis records or family links.
5|4ba0362f-3c00-52e0-9f6d-3e2cad74398f|Elmore M. Griffith|294|archive|Elmore M. and Elmore Griffith, wartime registers and period employment|The middle initial and wartime context did not independently link a work record. No profession is carried over from a same-surname directory entry.
6|17da4614-4d37-545a-a434-3776551d0eb9|Faye A. Griffith|294|archive|Faye A. and Faye Griffith, government offices, directories and earlier work|No dated public appointment identifies the indexed A-initial filing. A comparable given name in later directories does not establish her wartime or earlier occupation.
9|aa78d99e-fcec-568b-ae59-005b07d8da2a|Pat Griffith|294|identity|Pat Griffith, discovery-only Patricia spelling, early civilian jobs and wartime OSS|The unexpanded Pat remains an independent printed filing, not a proven alias of Patricia R. or another Griffith. Later media leads lack a date and corroboration for this record.
10|229b8492-17f6-518a-a3aa-3907b8fa686a|Patricia R. Griffith|294|identity|Patricia R. Griffith, Pat and uninitialed discovery, wartime offices and earlier work|The R initial and wartime identity are not corroborated by the checked filing context. Do not merge with Pat Griffith or assign a same-name later role.
11|cef7377a-993c-590f-ab86-0adbeefdbe86|Robin W. Griffith|294|archive|Robin W. and Robin Griffith, wartime military and employment clues|Without an independently matched W initial and dated workplace, neither a profession nor earlier assignment is established. Same-surname matches do not identify this person.
13|2a276272-d784-5dce-8f26-345777bf0e62|Warren R. Griffith|294|identity|Warren R. and Warren Griffith, wartime rosters and prewar employment|Initial-free service and reference matches are not an independent link to this indexed person. A different unit or later role cannot supply a predecessor.
14|9d101067-650a-5a51-874d-4efbedb02619|Frederick J. Griffiths|294|identity|Frederick J. Griffiths and uninitialed versions, military and earlier trade directory|The indexed plural surname and middle initial distinguish plausible namesakes. Overseas directories without an OSS bridge do not establish the correct person or an employer.
15|4adb4882-462f-582b-be65-a7e9b6dfb842|Harry I. Griffiths|294|identity|Harry I. and Harry Griffiths, WWII military and earlier work|Same-name military and directory results do not corroborate the I initial and indexed filing. Do not switch to Griffith or assign rank, unit or occupation.
16|a8484b00-985f-54a2-858b-89ebf14f3a55|Margie L. Griffiths|294|archive|Margie L. and Margie Griffiths, wartime civilian records and employers|No period work or government position was tied to this exact spelling and initial. A nickname expansion or a surname change is not documented.
19|bd960608-d10f-501f-9fcf-e61495d739f4|Norval W. Grigg|294|archive|Norval W. and Norval Grigg, wartime records and earlier civilian work|No matched dated earlier role was located for the exact name. A publication or namesake with a similar given name does not establish an occupation.
20|2af8ba32-d56d-5a73-bfa6-403d81c37f10|Percy C. Grigg|294|identity|Percy C. and Percy Grigg, British and U.S. wartime records and earlier work|The prominent British Grigg has different initials. No cross-reference proves the C-initial filing belongs to him, so no office or employing agency is assigned.
21|a6620a7a-7cb7-51d1-96f2-bbcddb7371a7|Elvira C. Griggs|294|archive|Elvira C. and Elvira Griggs, wartime civilian and earlier employment records|No wartime role or period workplace independently corroborates the C-initial record. Later directories or family entries are not employment evidence.
23|955b2ac5-3e79-5623-be5e-5c5e85e55c42|Margaret Trow Griggs|294|archive|Margaret Trow Griggs, Margaret Trow discovery, wartime agencies and civil work|Trow is part of the indexed given-name field. No dated earlier job has been linked to the complete name; surname results and later professionals do not identify her.
24|359ec6cc-0fb0-5ff7-8241-e44bd987bf96|Ralph V. Griggs|294|identity|Ralph V. and Ralph Griggs, wartime service and earlier work reports|Service and memorial leads need the V initial and a file bridge. No earlier assignments, rank or civilian employers are attributed from a common name.
27|b635ed7b-399c-584f-9639-528f5e620f5f|Elise Trann Grilli|294|temporal|Elise Trann Grilli, Elise Trann, Elise Grilli and Japanese-language publications, wartime work and art history|The opened publications establish a later art-writing career, but not that those roles preceded OSS or that they were paid employment before an OSS assignment. No civilian predecessor is posted.
28|ad236a3e-6e32-5ffb-83c3-8c9f25b735a3|Marcel Grilli|294|temporal|Marcel Grilli and Marcel F. Grilli, wartime work, Japanese and Italian publications|The inspected contemporary citation and professional bibliography concern his later music journalism. Neither establishes the OSS identity or his earlier job; do not infer either from an adjacent Grilli entry.
29|38b693b6-bfa9-5fb6-bdbe-8a361baeb1bc|Anthony Grillo|295|identity|Anthony Grillo, wartime service, early directories and employers|Different same-name memorial and institutional leads do not agree on an independent wartime marker. Do not attach a branch, person or employer to the uninitialed filing by name alone.
30|8002e6de-7660-5159-9a8e-6f19bbc22fd0|Rosina M. Grimaldi|295|archive|Rosina M. and Rosina Grimaldi, period work, wartime civilian records and Italian archival discovery|No period record tied the complete indexed name to a dated job or an OSS transfer. The surname alone does not imply nationality or work.
33|32fa00e6-036b-51dd-a1b8-ea70daa8e5f2|Charles A. Grimes|295|identity|Charles A. and Charles Grimes, wartime Army and earlier employers|Uninitialed military namesakes do not corroborate the A-initial filing and an earlier position. No squadron or employer is assigned.
34|09f6d5b3-ab13-5657-bab4-e67be2a55451|Helen A. Grimes|295|identity|Helen A. and Helen Grimes, wartime civilian offices and earlier work|The initial and wartime dossier are not matched by the accessible results. Do not adopt a namesake's modern work or given-name expansion.
35|7d1fd082-cb2d-5b5f-b7b8-5947670016fb|James Grimes (first filing)|295|duplicate|James Grimes, wartime military service, 1940-era employment and directories|Two separately printed same-name Box 295 lines provide no differentiating middle initial or protected number in the index. Do not attach the discovered service biographies or merge both filings without comparing their papers.
36|c53c188d-78aa-586e-988b-e69712309423|James Grimes (second filing)|295|duplicate|James Grimes, wartime military service, 1940-era employment and directories|This second printed row remains separate from row 35. Wartime military namesakes without a folder-level corroborator do not establish which filing, if either, they support.
37|c9303085-7f1e-513a-8b84-ca061a2c85e6|Charles B. Grimm|295|identity|Charles B. and Charles Grimm, wartime military, occupation and period directories|No earlier assignment or workplace agrees on the B initial and an independent wartime marker. Do not assign same-initial or initial-free directory entries as employers.
38|e4400d88-d9ac-5188-a302-f5f8844ce8f3|Laurence F. Grimm Jr.|295|identity|Laurence and Lawrence F. Grimm Jr., captain, military and prior civilian work|The Dartmouth directory is a discovery lead but does not link the exact indexed name and suffix to a pre-OSS job. Do not infer a service branch from Captain alone.
40|872cb978-20b7-5f72-8340-865af2e18f6f|P. F. Grimmwood|295|archive|P. F. Grimmwood, Grimwood as discovery spelling, major and wartime prior office|Several rows for similar names do not corroborate the exact double-m spelling, initials and grade. Do not expand the initials or assign an Allied branch from the title.
42|8b68a2f7-f886-5fd1-be1f-6641e1ccd90c|George H. Grinnell|295|identity|George H. and George Grinnell, WWII service and institutional work|An uninitialed or different-initial Grinnell in period reference results is not enough to connect this person. No earlier organization was verified.
43|43cc6c52-3cc1-5981-8715-44bb57368840|Adam Grinovich|295|archive|Adam Grinovich and Grinovitch as a search alias, wartime and earlier civil work|The present-day arts namesake is not this wartime filing. No earlier art career, employer or nationality is assigned from the spelling.
44|db3fc417-5fc6-5406-9be9-59593648d959|Philip Grisi|295|archive|Philip Grisi, military and official WW2 searches, earlier employers|Exact and broad discovery did not link a dated earlier job. Similar non-person search results and surname-only rolls are not a match.
45|fc48ebfc-9822-5fd0-96ef-2fc17063db08|Dwight Griswold|295|identity|Dwight Griswold and Dwight Palmer Griswold, state and federal archives, wartime earlier work|Nebraska's archives place the known governor in office in 1941–1947 and describe his later appointments, but do not disclose a wartime OSS appointment. The uninitialed filing has no matching field for that governor; the other veteran namesake is from a later war."""

CONTEXT = {
    2: "Federal memorial namesake: https://www.vlm.cem.va.gov/WILLIAMJGRIFFINJR/71330EF",
    27: "Opened art-history abstract describes Japan work from 1947; no earlier job established: https://www.researchgate.net/publication/400785267_Elise_Grilli_1906-1969_Pioneer_American_Historian_and_Critic_of_Japanese_Art_erisuguriri1906-1969_xianquzhenoribenmeishunoxuezhetopinglunjia",
    28: "Opened 1953/1954 bylines via notes in a scholarly publisher supplement: https://files.press.uillinois.edu/journals/supplemental/am/andersoninjapan/Anderson_1953_Translation.pdf",
    38: "Checked Dartmouth 1943 name search, no corroborating earlier job: https://archive.dartmouthalumnimagazine.com/article/1943/8/1/dartmouth-war-directory",
    43: "Contemporary namesake, not wartime candidate: https://liljevalchs.se/om-oss/aktuellt/konstnar/iakttagelser/adam-grinovich/",
    45: "Opened governor biography: https://history.nebraska.gov/collection_section/dwight-palmer-griswold-1893-1954-rg1596-am/",
}


def build_bundle():
    sources = [dict(item, key=P + key, access_date=DATE) for item, key in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 294–295", locator="Printed PDF p. 182",
                      rights_notes="Original spellings and grades checked; protected fields omitted.")
    sources[3].update(locator="Code No. 30, physical PDF p. 174, code 543")
    sources.extend(dict(item, access_date=DATE) for item in (
        dict(source(P + "board", "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=4",
                    "OSS Personnel Board interview proceedings", "Office of Strategic Services Personnel Board",
                    "Hoover Institution Library & Archives, Stanford University", "1944",
                    "HIA-GOODFELLOW-4-A-9-9-9, physical PDF p. 4, entry X; protected field checked privately", A),
             archival_identifier="HIA-GOODFELLOW-4-A-9-9-9"),
        dict(source(P + "board-index", "https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=8",
                    "Alphabetical roster, OSS Personnel Board interviews", "Office of Strategic Services Personnel Board",
                    "Hoover Institution Library & Archives, Stanford University", "1944", "HIA-GOODFELLOW-4-A-9-10-7, physical PDF p. 8", A),
             archival_identifier="HIA-GOODFELLOW-4-A-9-10-7"),
        source(P + "smithsonian", "https://americanhistory.si.edu/pt/collections/archival-item/sova-nmah-ac-0060-s01-01-clothing-ref871",
               "Wanamaker, John, & Company, Philadelphia, Pennsylvania", "Smithsonian Institution",
               "National Museum of American History", None, "Warshaw Collection of Business Americana; retailer identification only, not a branch attribution", B),
        source(P + "chojnice", "https://chojniczanin.pl/pdf/Chojniczanin03-2023.pdf#page=19", "Chojniczanin, March 2023: Historia Chojnic",
               None, "Chojniczanin", "2023-03", "Physical PDF p. 19; Grimmel and Musioł forms in list based on earlier historical research",
               "C_reputable_contemporary_or_scholarly"),
        source(P + "polandinexile", "https://polandinexile.com/en/article/continental-action/", "Continental Action",
               None, "Poland In Exile", None, "1945 roster entry, alternate transcription Muciot and Grimmel; historical compilation",
               "D_correlative_or_secondary"),
    ))
    organizations = [
        organization("wanamaker", "Wanamaker’s (department stores)", "department store retailer", "business_and_industry",
                     aliases=["Wanamaker's", "John Wanamaker"],
                     normalization_notes="Retailer as named, location and employing legal entity not identified by the interview. No city or branch assigned."),
        dict(key="army", organization_id="28a26f92-78af-5a1a-9c09-a843eb5975b4", canonical_name="United States Army",
             historical_name="U.S. Army", aliases=["Army", "Army Airborne"], organization_type="military service", sector="military",
             country="United States", normalization_notes="Existing primary Army organization reused; Army Airborne and paratrooper wording remains on the individual affiliations."),
    ]
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, *, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def index(row, box):
        return ref("index", f"Printed PDF p. 182 row {row}, Box {box}", context=True)

    def record(row, pid, name, box, status, identity, match, query, note, count, *, action=None, rejection=None, **person_values):
        action = action or f"Compare the Box {box} folder with dated earlier employment, assignment and identity records."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                            manual_review_required=identity not in ("confirmed", "high_confidence") or status == "needs_temporal_review",
                            archival_review_priority="high", next_action=action, **person_values))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 182/{row}, Box {box}: {name}; {query}.', query_variant_type="institutional_period_archive_earlier_work_review",
                             attempt_number=2 if row == 8 else 1, started_at=DATE + "T09:16:00-05:00", completed_at=DATE + "T09:24:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, candidate_sources_rejected=int(bool(rejection)),
                             rejection_reasons=rejection, research_notes=note, next_action=action,
                             research_agent_version="before-oss-b1092-p182-close-v1"))

    def claim(slug, pid, kind, statement, evidence, match, timing, refs, *, confidence, publication, quality=A, affiliation_key=None):
        claims.append(dict(key=P + slug, person_id=pid, affiliation_key=affiliation_key, claim_type=kind, claim_text=statement,
                           evidence_paraphrase=evidence, identity_match_assessment=match, match_notes=match, temporal_assessment=timing,
                           sources=refs, source_quality=quality, claim_confidence=confidence, publication_status=publication))

    griffo_match = ("The exact given name, middle initial and surname match the wartime personnel-board interview and its alphabetical roster. "
                    "The nonshared numeric portion of the protected service field was checked privately against the board entry. "
                    "The source identifies him as a commissioned Army infantry officer; the original printed grade field is unchanged.")
    base = dict(person_id=FRANK, identity_confidence="confirmed", source_quality=A, publication_status="published")
    wear_timing = ("The board dates Army entry to March 1941 and describes the earlier work as civilian. "
                   "It does not say it was his final civilian job or identify the store location.")
    affiliations.append(dict(base, key=P + "wanamaker", organization_key="wanamaker", organization_name_as_found="Wanamaker's",
                             role_title="salesperson", relationship_type="employment", date_precision="Civilian work before March 1941 Army entry; dates unknown",
                             pre_oss_temporal_basis="documented_prewar", claim_confidence="confirmed", research_notes=wear_timing))
    claim("wanamaker", FRANK, "other_pre_oss_affiliation", "Frank P. Griffo worked in sales for Wanamaker’s before Army service.",
          "The OSS Personnel Board names Wanamaker’s and describes civilian sales work. No location or department is given.",
          griffo_match, wear_timing, [ref("board"), ref("board-index", context=True), ref("smithsonian", context=True), index(17, 294)],
          confidence="confirmed", publication="published", affiliation_key=P + "wanamaker")
    army_timing = "The board records Army entry in March 1941, a commission in December 1942 and an OSS assignment in July 1943. The last pre-transfer unit is not stated."
    affiliations.append(dict(base, key=P + "army-griffo", organization_key="army", organization_name_as_found="Army", role_title="commissioned Army officer",
                             relationship_type="military_assignment", start_date="1942-12",
                             date_precision="Commission December 1942; OSS assignment July 1943; separation not stated", immediate_pre_oss=True,
                             pre_oss_temporal_basis="strongly_date_bounded", claim_confidence="high", research_notes=army_timing))
    claim("army-griffo", FRANK, "immediate_pre_oss_affiliation", "Griffo was a commissioned Army officer before his July 1943 OSS assignment.",
          "The board links his Army entry, officer commission through Officer Candidate School and subsequent OSS assignment. No pre-transfer unit is specified.",
          griffo_match, army_timing, [ref("board"), ref("board-index", context=True), index(17, 294)],
          confidence="high", publication="published", affiliation_key=P + "army-griffo")
    record(17, FRANK, "Frank P. Griffo", 294, "documented_prewar_employer_found", "confirmed", griffo_match,
           "Frank P. and Frank Griffo, military and civilian work and the original OSS board interview and roster",
           "Wanamaker’s sales work and preceding Army service are documented separately. No store or last civilian designation asserted.", 4,
           action="Compare Box 294 and original employment/commission documents for the Wanamaker’s branch and dating of the last civilian position.",
           personnel_category="commissioned_army_officer", commissioned_officer=True)

    for row, pid, name, box, _, date, code, match in ARMY:
        query = "exact and variant name, wartime roster and earlier employment; protected Army-entry comparison"
        a_ref = ref("army", f"Army entry {date}; protected field withheld")
        if pid == MILTON:
            role = "motorman on street, subway, or elevated railways"
            timing = "The Army-entry date bounds the observation, not the duration of employment or the start of OSS work."
            affiliations.append(dict(key=P + "motorman", person_id=pid, role_title=role, occupation=role, relationship_type="unknown",
                                     start_date=date, end_date=date, date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain",
                                     identity_confidence="high_confidence", claim_confidence="medium", publication_status="publish_qualified", source_quality=A,
                                     research_notes=timing))
            claim("motorman", pid, "occupation", f"The 1942 Army entry records the civilian category: {role}.",
                  "Code 543 is the urban rail motorman group, not the separate locomotive fireman or engineer codes. No transit company or city is named.",
                  match, timing, [a_ref, ref("code"), ref("tech", context=True), index(row, box)],
                  confidence="medium", publication="publish_qualified", affiliation_key=P + "motorman")
            record(row, pid, name, box, "occupation_only_found", "high_confidence", match, query,
                   "Follow-up to the earlier archival referral. No railroad, transit operator, or city is inferred from code 543.", 4)
        elif pid == ALBERT:
            claim("grimes-conflict", pid, "identity", "The provisional Army entry and the Grimes filing disagree on the surname and suffix.",
                  GRIMES_CONFLICT, match, "The date belongs to a conflicted record and cannot date civilian work for the indexed person.",
                  [a_ref, index(row, box)], confidence="conflicting", publication="conflicting")
            record(row, pid, name, box, "conflicting_sources", "conflicting", match, query + "; Grimes and Griles comparisons",
                   GRIMES_CONFLICT, 3, action="Inspect original Box 295 and Army records before assigning the occupation or adopting a variant spelling.")
        elif pid == ARVIE:
            record(row, pid, name, box, "needs_temporal_review", "high_confidence", match, query,
                   "The matched Army entry dates to November 28, 1945, after OSS was dissolved. It supports identity only; its occupation is not projected backward.", 3,
                   action="Request the pre-October 1945 record and Box 295 correspondence before asserting civilian work or wartime chronology.")
        else:
            record(row, pid, name, box, "requires_archival_review", "high_confidence", match, query,
                   f"The Army identity concords but code {code} does not supply a reliable specific occupation or employer. A Navy namesake result is not used.", 3)

    polish = ("Two later historical compilations connect the filing's uncommon Grimmel name with a Polish wartime participant. "
              "The personal name is transcribed differently, the grades are not aligned, and the original personnel documents were not compared.")
    claim("polish-lead", GRIMMEL, "identity", "A Polish wartime record may correspond to Ernest Grimmel.",
          "The Polish-language article gives Ernest Musioł; the other compilation renders a variant of the same lead. These are not yet adopted as public aliases.",
          polish, "The references describe wartime participation but do not document an earlier employer or a specific preceding assignment for this person.",
          [ref("chojnice"), ref("polandinexile", context=True), index(39, 295)], confidence="low", publication="withheld_low_confidence",
          quality="C_reputable_contemporary_or_scholarly")
    record(39, GRIMMEL, "Ernest Grimmel", 295, "needs_identity_review", "probable", polish,
           "Grimmel, Musioł/Musiol, Polish Army and the original-file search in English and Polish",
           "The printed Sgt. and Polish Ar note are preserved. A general group history does not prove this person's earlier conscription or a particular unit.", 3,
           action="Locate the individual Polish Army or OSS folder and reconcile both name forms and grades before publishing a predecessor or adoption of the alias.")

    for case in CASES.splitlines():
        row, pid, name, box, group, query, note = case.split("|", 6)
        row, box = int(row), int(box)
        status = {"archive": "requires_archival_review", "identity": "needs_identity_review", "temporal": "needs_temporal_review",
                  "duplicate": "needs_identity_review"}[group]
        record(row, pid, name, box, status, "ambiguous" if group == "duplicate" else "unresolved",
               "The accessed evidence does not independently establish a pre-OSS position for this filing.", query,
               " ".join(filter(None, (note, CONTEXT.get(row)))), 2 if row in CONTEXT else 1,
               rejection=note if row in {2, 43, 45} else None,
               action="Compare the row-specific Box 295 papers with the adjacent same-name filing; keep both rows until corroborating evidence is present." if group == "duplicate" else None)

    return dict(bundle_version="batch-1092-p182-close-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", candidate, "conflicting" if pid == ALBERT else "accepted", match, REVIEWER, 1)
                         for _, pid, _, _, candidate, _, _, match in ARMY)
