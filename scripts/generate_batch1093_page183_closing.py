"""Reproduce the remaining 33 page 183 first reviews."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1091_page181_opening import DATE, MATCH

P = "b1093-p183-close-"
REVIEWER = "Before OSS page 183 closing reviewer"
OUTPUT = ROOT / "research/evidence-page183-grobin-through-groves-closing_batch-1093_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1093_closing.csv"
C = "C_reputable_contemporary_or_scholarly"
GROBIN = "281bb444-19ee-5849-a28d-bd09b8f01d1d"
GRODZICKI = "c117033b-3b7d-5097-ae5c-19fd5d3b1488"
GROMNICKI = "1e13467f-9da4-526d-aed2-d3aeab71a6b3"
GRONDIN = "854e9ac3-a349-559b-bb64-94a4e19e7910"
GRONES = "ea5b1d93-ee2b-5322-a7f7-3632a2471b1d"
SERGE = "3cf1c2cb-cb79-5078-9164-6b578d68aabb"
DAVID = "d996b658-203f-5b2d-8de7-38bc41600b88"
IRWIN = "a04954e3-2f70-5e13-9d00-a857c9bd5f85"
GRONDIN_MATCH = ("The exact protected number agrees but the index reads Armaud J. and the Army file reads Armond J. "
                 "An Armand spelling found in discovery is not independently bridged. The spelling and assignment remain unresolved.")
IRWIN_MATCH = ("The Army file has Irvin and the index has Irwin. The surname, W initial, Jr. suffix, and nonshared protected field agree. "
               "The supported match is specific to this record; neither spelling replaces the indexed form.")
ARMY = (
    (6, GRODZICKI, "Stanley Grodzicki", 295, "173b02ac-005e-56b5-9a31-712cc101ce66", "1945-12-14", "345", MATCH),
    (17, GRONDIN, "Armaud J. Grondin", 296, "955eb88f-9955-53c0-bc5f-d6bd565c19ca", "1943-01-11", "736", GRONDIN_MATCH),
    (24, "cf10f780-4b2e-5ecc-9bd0-dfb4a537affb", "Maurice K. Gross", 296, "bfa9fe82-d6c1-5a7c-a361-f58bd9616036", "1943-03-27", "989", MATCH),
    (44, IRWIN, "Irwin W. Grove Jr.", 297, "d488096e-3623-5bcf-9eeb-c6818093bf58", "1943-05-29", "721", IRWIN_MATCH),
)

# The source counts below exclude unopened links, snippets and search pages.
CASES = """4|4b02f9cc-6150-55ee-96c6-9ee8577ab9dd|Emil H. Grodberg|295|archive|Emil H. and Emil Grodberg; wartime work and earlier directories|The checked Notre Dame directory does not corroborate this indexed person. No job, rank or affiliation is assigned from same-surname hits.
7|8ec3a4a6-b63d-5ac9-8b40-44c01946fba3|Elsa E. Groeneveld|295|archive|Elsa E. and Elsa Groeneveld; wartime offices and earlier paid work|The E initial and indexed spelling are not corroborated by an earlier workplace. Do not assume that the adjacent Groenveld filing is a variant of this person.
8|88290647-c3ee-5cb9-a15a-d55ae0283e41|Guenther Han Groeninger|297|archive|Guenther Han Groeninger; Hans, Günther and Gröninger for discovery; wartime and civil work|The original first-name field reads Guenther Han. The searches did not connect an independently corroborated identity with an earlier job. The longer or accented spellings remain search terms only.
9|5756fdee-af70-59da-bb4a-b7980273dacc|Pauline C. Groenveld|295|identity|Pauline C. Groenveld, Pauline Groenveld and Groeneveld query variant; wartime civilian employment|The indexed Groenveld and C initial remain unchanged. There is no evidence that the adjacent different given name or alternate surname refers to this person.
10|4c457634-4285-528c-8bbe-7a323c44bdd8|Loren L. Groepper|295|archive|Loren L. Groepper and Loren Groepper; WWII and earlier occupations|No wartime identifier or dated workplace ties the exact name to an earlier role. Related directory surnames are not affiliations.
12|21a1e07d-7383-554f-bb7e-7f32fff9198f|Smith E. Groff|295|identity|Smith E. and Smith Groff; wartime records and period work|Smith is the indexed given name. A shifted order or same-surname result cannot connect it to a named wartime position or earlier job.
13|f00d40c8-6fb4-50fc-a89e-dd97339de6c2|Felix Michael Grohovsky|295|archive|Felix Michael Grohovsky, Felix Grohovsky and Grochowski variants; WWII and earlier work|The checked Polish historical article does not establish this spelling or an earlier occupational role. Other possible forms remain discovery aliases.
15|721ea87d-d34a-59f8-a03d-17af61c7f121|Francis D. Gromley|296|identity|Francis D. and Francis Gromley; earlier work, WWII military and directory searches|No independent D-initial record establishes an employer or assignment. Later surname matches and spelling alternatives are not promoted.
20|baf7b173-66fd-5c10-8f95-4e40eda7883a|Aaron Jack Gross|296|identity|Aaron Jack Gross, Aaron J. Gross and Aaron Gross; exact OSS, WWII, earlier employment|The common surname and a later abbreviated namesake do not identify the indexed full given name. Do not assign the occupation of a shorter-form match.
22|175cbaa3-dc6a-5b04-b861-6ec183bb6c11|Frank D. Gross|296|identity|Frank D. and Frank Gross; military and civilian directory searches|The regiment and Canadian namesake discoveries are not corroborated by a second wartime identifier. Do not expand the middle initial, assert nationality or infer an employer.
23|e2b52cfa-9daf-5f93-bd18-ab1442e5414a|Louise L. Gross|296|archive|Louise L. Gross and Louise Gross; wartime civilian offices and earlier private work|The printed civilian designation is preserved, but it names no work or employer. Results from unrelated periods do not date an earlier civil appointment.
26|b54282e0-88a1-57a4-82b8-dcd39896b280|Robert E. Gross|296|identity|Robert E. and Robert Gross; wartime records, civilian companies and institutional namesakes|No separate wartime evidence ties the indexed person to the aviation executive, medical namesake, or a theater roster. No employer or expansion of E is assigned from name alone.
29|0e75b6c4-b8fe-5998-9922-c342f87b3003|Harry A. Grossglaus|296|identity|Harry A. Grossglaus and Harry Grossglaus; wartime police and employment records|Both filed men have distinct protected numbers and distinct middle initials. Harry W.'s accepted observation and later case do not identify Harry A. or his work.
30|3da89465-63eb-59ea-92a8-fd5638d017d9|Elizabeth M. Grossglauser|296|archive|Elizabeth M. Grossglauser and Elizabeth Grossglauser; wartime civilian, directories and earlier work|The longer indexed surname remains distinct from Grossglaus. No work or institutional role corroborates the initial and filing.
31|29d2d0a2-ac7b-5540-b3d6-352db13c9adc|Virginia Grosskopf|296|archive|Virginia Grosskopf; wartime offices, education sources and earlier civilian work|Searches did not establish a dated earlier workplace for this indexed person. A later memorial surname association does not establish identity or employment.
33|e6971b4f-f7ea-54e7-be8f-240f6bce7342|Morris J. Grossman|296|identity|Morris J. Grossman and Morris Grossman; exact-name OSS and period work|The J initial and wartime file are not matched by the accessible same-name results. No city, profession or work history is imported from an uninitialed namesake.
34|1ba67c0e-9cf6-5d85-9024-2f43b103a8c8|Sam Grossman|297|identity|Sam Grossman and Samuel as discovery only; WWII and earlier work|An unqualified first/surname match is not an identity crosswalk. The research did not yield two independent identifiers or an earlier workplace for this filing.
36|eaead2fa-b366-527c-861c-ff68212fa529|John B. Grote|297|identity|John B. and John Grote; WWII service, period directories and named employers|No independently matched B-initial person with a dated earlier role was established. Retain the original name rather than borrowing a same-name career.
39|04eef8c5-40cf-5772-a6a0-b94f85f50d27|James W. Ground|297|archive|James W. and James Ground; wartime service and earlier employment|Searches frequently returned place-name terms. No source ties this distinctive spelling and W initial to a job before OSS.
40|a2c46c9b-cbad-5229-99ac-a35b6b2861ff|Arthur M. Grove|297|identity|Arthur M. and Arthur Grove; official wartime and period work searches|No job or earlier unit corroborates the exact index identity. Do not merge the several nearby Grove filings on surname or assign a common-name military record.
41|0ef993c1-66b0-599e-a990-658fc8a6a260|C. Lois P. Grove|297|identity|C. Lois P. Grove, Lois P. Grove and Lois Grove; dated civilian work and wartime filing|Keep the printed compound given-name form. Biographical family context is not proof of this filing's identity or of a job; no expansion or earlier work is assigned.
43|92b86567-ee8f-5190-a925-992b8de75325|Howard H. Grove|297|identity|Howard H. and Howard Grove; wartime records and civilian workplaces|Neither an independently matched wartime marker nor an earlier employer was found. The H initial distinguishes this filing from initial-free military and directory discoveries.
45|9e0dbd3d-9f68-5a6c-9acc-3fb3cd1090f8|Katherine M. Groverman|297|archive|Katherine M. and Katherine Groverman; wartime administration, WAC discovery and earlier work|No dated role links the exact indexed name to an agency, earlier employer or school. The similar student-directory discovery is not a verified match.
46|f32f76e8-9296-5d88-a022-3ab104d9ee28|Leonard E. Groves|297|identity|Leonard E. and Leonard Groves; wartime rosters, periods and earlier jobs|No independently corroborated E-initial identity was connected to an earlier job. Same-surname military and directory results cannot supply an assignment."""

CONTEXT = {
    4: "Institutional directory checked without a corroborated exact name: https://archives.nd.edu/dir/DIR_1931_1932.pdf",
    13: "Checked later IPN historical article without a concordant name: https://polska1918-89.pl/pdf/agenci-soe%2C2030.pdf",
    26: "Uninitialed theater namesake was not linked: https://www.cbihistory.org/gross-robert-g2553-0bg.cfm",
    41: "The published biographical context does not independently identify this person's OSS file or earlier work: https://grovefound.com/education-for-teachers",
}


def build_bundle():
    sources = [dict(item, key=P + key, access_date=DATE) for item, key in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 295–297", locator="Printed PDF p. 183",
                      rights_notes="Visually confirmed original spellings and notes; protected fields withheld.")
    sources[3].update(locator="Code No. 30, physical PDF p. 174; army category 721")
    sources.extend(dict(item, access_date=DATE) for item in (
        dict(source(P + "book-review", "https://academic.oup.com/jah/issue/19/3", "Review of This Democratic Roosevelt",
                    "B. E. J.", "The Mississippi Valley Historical Review, vol. 19 no. 3; Oxford Academic", "1932-12",
                    "Published book review, p. 479; title and author credits verified from the volume's item listing", C),
             archival_identifier="DOI 10.2307/1892827"),
        source(P + "ocs", "https://nationalinfantrymuseum.org/wp-content/uploads/2018/01/OCS-by-Name.pdf#page=24",
               "OCS Hall of Fame roster by name", "Officer Candidate School Hall of Fame", "National Infantry Museum",
               "2017-10-31", "Physical p. 24; Dow S. Grones, class 21-42; induction year is separate", B),
        dict(source(P + "army-history", "https://arsof-history.org/articles/v4n2_wings_over_burma_page_1.html", "Wings Over Burma",
                    "Troy J. Sacquety", "U.S. Army Special Operations History Office, Veritas", None,
                    "Endnote 19; Dow S. Grones's January 30, 1945 report. Original not separately examined.", B),
             archival_identifier="RG 226, Entry 190, Box 34, Folder 20"),
        source(P + "ohio", "https://www.ohio.edu/engineering/sites/ohio.edu.engineering/files/sites/engineering/it-building-on-success-exempt.pdf#page=13",
               "Building on Success: The Past and the Present of Industrial Technology at Ohio University", None,
               "Ohio University", None, "Physical pp. 10 and 13; separate instructor who died before WWII", B),
        source(P + "ipn", "https://archiwum.ipn.gov.pl/download/1/18434/1-34074.pdf#page=105", "‘Agenci’ SOE? Polscy spadochroniarze w okupowanej Europie",
               "Waldemar Grabowski", "Biuletyn Instytutu Pamięci Narodowej, no. 8–9 (129–130)", "2011",
               "Physical p. 105; named wartime Stanley Gromnicki list; not a source of earlier work", B),
        dict(source(P + "shd", "https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_G.pdf#page=709",
                    "Dossiers administratifs de résistantes et résistants: lettre G", "Service historique de la Défense",
                    "Centre historique des archives, Vincennes; Musée de la Résistance en ligne", None,
                    "Physical p. 709; Serge Grouchetzky inventory entry, original folder not reviewed", A), archival_identifier="GR 16 P 272543"),
        source(P + "jhu", "https://sites.krieger.jhu.edu/iae/files/2021/10/The-Currency-Board-Debate-of-the-1940s-1960s.pdf#page=27",
               "The Currency Board Debate of the 1940s–1960s", "Parth Thakkar", "Johns Hopkins Institute for Applied Economics, Global Health, and the Study of Business Enterprise",
               "2021-10", "Studies in Applied Economics no. 192, physical p. 27; David Lawrence Grove chronology", C),
        source(P + "grove", "https://grovefound.com/education-for-teachers", "Who Was David Grove?", "Grove Foundation",
               "Grove Foundation", None, "Biographical paragraphs describing schools, wartime OSS and subsequent economic work", B),
    ))
    organizations = [
        organization("harvard", "Harvard University", "university", organization_id="45ddf347-21c6-59f5-a8ae-517418adf941",
                     city="Cambridge", state_or_region="Massachusetts", normalization_notes="Existing canonical organization reused; student and employment relationships remain separate."),
        organization("boston-latin", "Boston Latin School", "secondary school", city="Boston", state_or_region="Massachusetts",
                     normalization_notes="Attending the school establishes student status, not a job."),
        organization("ocs", "U.S. Army Officer Candidate School (site unspecified)", "military training school", "military",
                     aliases=["Officer Candidate School", "OCS"], normalization_notes="Roster class recorded without inferring a particular campus or later unit."),
    ]
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, *, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def index(row, box):
        return ref("index", f"Printed PDF p. 183 row {row}, Box {box}", context=True)

    def record(row, pid, name, box, status, identity, match, query, note, count, *, action=None, rejection=None, **person_values):
        action = action or f"Compare the Box {box} folder with original earlier workplace and appointment records."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                            manual_review_required=identity != "high_confidence" or status == "needs_temporal_review",
                            archival_review_priority="high", next_action=action, **person_values))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 183/{row}, Box {box}: "{name}"; {query}.', query_variant_type="institutional_period_archive_earlier_work_review",
                             attempt_number=1, started_at=DATE + "T09:38:00-05:00", completed_at=DATE + "T09:47:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, candidate_sources_rejected=int(bool(rejection)),
                             rejection_reasons=rejection, research_notes=note, next_action=action, research_agent_version="before-oss-b1093-p183-close-v1"))

    def claim(slug, pid, kind, statement, evidence, match, timing, refs, *, confidence, publication, quality, affiliation_key=None):
        claims.append(dict(key=P + slug, person_id=pid, affiliation_key=affiliation_key, claim_type=kind, claim_text=statement,
                           evidence_paraphrase=evidence, identity_match_assessment=match, match_notes=match, temporal_assessment=timing,
                           source_quality=quality, claim_confidence=confidence, publication_status=publication, sources=refs))

    def aff(slug, pid, identity, match, statement, evidence, timing, refs, *, confidence="medium", quality=B,
            kind="other_pre_oss_affiliation", **values):
        key = P + slug
        publication = "published" if confidence == "high" else "publish_qualified"
        affiliations.append(dict(key=key, person_id=pid, identity_confidence=identity, claim_confidence=confidence,
                                 publication_status=publication, source_quality=quality, research_notes=timing, **values))
        claim(slug, pid, kind, statement, evidence, match, timing, refs, confidence=confidence, publication=publication,
              quality=quality, affiliation_key=key)

    for row, pid, name, box, _, date, code, match in ARMY:
        query = "exact and variant name, wartime and earlier work; private Army-entry comparison"
        a_ref = ref("army", f"Army entry {date}; protected field withheld")
        if pid == IRWIN:
            role = "mining or mining-machine operation"
            aff("miner", pid, "high_confidence", match, f"The {date} Army entry places him in a civilian mining or mining-machine category.",
                "Code 721 gives no specific material, mining operator, or company. It is not evidence of petroleum work.",
                "The Army entry dates the observation, not the work interval or the OSS appointment.",
                [a_ref, ref("code"), ref("tech", context=True), index(row, box)], kind="occupation", quality=A, role_title=role,
                occupation=role, relationship_type="unknown", start_date=date, end_date=date, date_precision="Army-entry observation only",
                pre_oss_temporal_basis="temporal_relation_uncertain")
            record(row, pid, name, box, "occupation_only_found", "high_confidence", match, query,
                   "The Irvin Army form is a documented variant, not an index correction. No employer or particular extractive industry is inferred.", 4,
                   name_variants=["Irvin W. Grove Jr."])
        elif pid == GRONDIN:
            claim("gronde-conflict", pid, "identity", "The Armaud and Armond records have an unresolved spelling conflict.",
                  GRONDIN_MATCH, match, "The dated Army entry cannot safely establish civilian work for this indexed filing.",
                  [a_ref, index(row, box)], confidence="conflicting", publication="conflicting", quality=A)
            record(row, pid, name, box, "conflicting_sources", "conflicting", match, query + "; Armond and Armand discovery terms",
                   "The code is withheld pending an original-file check; no alternative given name is adopted.", 3)
        elif pid == GRODZICKI:
            record(row, pid, name, box, "needs_temporal_review", "high_confidence", match, query,
                   "The December 14, 1945 Army entry follows dissolution of OSS. It corroborates identity, not a pre-OSS occupation.", 3,
                   action="Find earlier Army and civilian records and the Box 295 appointment evidence before dating an occupation.")
        else:
            record(row, pid, name, box, "requires_archival_review", "high_confidence", match, query,
                   f"The concordant record dates to {date}; group {code} is too unspecific to identify an occupation or employer.", 3)

    grobin = ("The early review has the same distinctive full name and middle initial as the index. "
              "The index gives no further protected or career identifier; the association remains probable.")
    aff("author", GROBIN, "probable", grobin, "A likely match, Allen W. Grobin, co-authored a Roosevelt biography published in 1932.",
        "The contemporary bibliographic review credits Grobin as one of two authors and identifies the book's publisher, not a wage or employment relationship.",
        "The 1932 publication is earlier than OSS; it does not date a job or establish any immediate predecessor.",
        [ref("book-review"), index(2, 295)], kind="occupation", quality=C, role_title="co-author of This Democratic Roosevelt",
        occupation="author", relationship_type="unknown", date_precision="1932 publication only", pre_oss_temporal_basis="documented_prewar")
    record(2, GROBIN, "Allen W. Grobin", 295, "needs_identity_review", "probable", grobin,
           "exact and variant author names, OSS and employment; contemporary book review and bibliographic records",
           "The author credit is not evidence Dutton employed him. The differently suffixed later technical namesake is not merged.", 2)

    gd = ("The distinctive full name matches the Army institutional roster and the Army historian's reference to a wartime OSS report. "
          "Ohio University's instructor died before WWII and is a different person.")
    aff("ocs", GRONES, "high_confidence", gd, "The officer-candidate roster lists Dow S. Grones with class 21-42.",
        "The school records a training class and a later honor-list induction; the Army history separately names him in an OSS document of January 1945.",
        "The training record is earlier than the cited 1945 wartime document; it does not date entry to OSS or identify an immediate assignment.",
        [ref("ocs"), ref("army-history", context=True), ref("ohio", context=True), index(18, 296)], organization_key="ocs",
        organization_name_as_found="Officer Candidate School", role_title="officer candidate, class 21-42", relationship_type="military_assignment",
        date_precision="Class identifier and later report date only", pre_oss_temporal_basis="temporal_relation_uncertain")
    record(18, GRONES, "Dow S. Grones", 296, "needs_temporal_review", "high_confidence", gd,
           "Dow S. and Dow Grones; earlier work, Ohio University local history, Army training roster and wartime archives",
           "Separate military training from the 1945 archival identity. Do not attach the older namesake's teaching job.", 4,
           rejection="Ohio University's history dates the namesake instructor's death before the war.")

    sg = ("The historical publication expressly names Lieutenant Stanley Gromnicki in a wartime OSS roster; the exact uncommon full name "
          "agrees with the national personnel index. The paper does not directly compare the matching protected field.")
    claim("gromnicki", GROMNICKI, "identity", "A Polish institutional publication names Stanley Gromnicki in a 1944 OSS roster.",
          "The historian names a lieutenant of this distinctive exact name. The wartime account does not identify an earlier employer, occupation, or U.S. Army unit.",
          sg, "The event documents wartime identity context, not a prior appointment or date of entry.", [ref("ipn"), index(16, 296)],
          confidence="medium", publication="publish_qualified", quality=B)
    record(16, GROMNICKI, "Stanley Gromnicki", 296, "needs_temporal_review", "high_confidence", sg,
           "exact Stanley and Stanisław variants, OSS and earlier work, Polish institutional historical publication",
           "Wartime evidence only; do not infer earlier unit, occupation, or a different first name.", 2)

    sz = ("The same uncommon name is documented independently in a French resistance dossier inventory and the French-marked OSS index. "
          "No protected field or cross-referenced underlying personnel file corroborates this possible link.")
    claim("serge-lead", SERGE, "identity", "French archival file GR 16 P 272543 is a plausible identity lead for Serge Grouchetzky.",
          "An official inventory names Serge Grouchetzky. It does not reveal his earlier employment or establish a link between the original files.",
          sz, "The inventory does not specify a prior role or an OSS start date.", [ref("shd"), index(38, 297)],
          confidence="low", publication="withheld_low_confidence", quality=A)
    record(38, SERGE, "Serge Grouchetzky", 297, "needs_identity_review", "probable", sz,
           "full name, French and variant spellings, resistance dossier inventory and wartime work",
           "The original French and Sous/Lt. fields are preserved; no earlier unit, country of citizenship or occupation is inferred.", 2,
           action="Compare Box 297 with the individual SHD GR 16 P 272543 file for dates and earlier work or enlistment information.")

    dg = ("Two institutional publications identify David Lawrence Grove by full name and document wartime OSS service. "
          "The rare name agrees with the printed shortened first-name field David Lawrenc; that original form is preserved.")
    dg_refs = [ref("jhu"), ref("grove"), index(42, 297)]
    aff("harvard", DAVID, "high_confidence", dg, "David Lawrence Grove received a Harvard bachelor's degree in 1940.",
        "The Johns Hopkins study dates the B.A. to 1940 and the Harvard doctorate to 1952. The foundation separately documents education and wartime OSS.",
        "Only the earlier B.A. supports this affiliation. No enrollment start, paid job or immediate OSS transition is proved.",
        dg_refs, confidence="high", quality=C, organization_key="harvard", organization_name_as_found="Harvard University",
        relationship_type="student", role_title="undergraduate student", end_date="1940", date_precision="Degree year; attendance start unknown",
        pre_oss_temporal_basis="documented_prewar")
    aff("latin", DAVID, "high_confidence", dg, "Grove attended Boston Latin School before Harvard.",
        "The foundation's account identifies the secondary school and explicitly sequences it before Harvard.",
        "The sequence predates the dated 1940 university degree; the school years and final job before OSS are not given.",
        [ref("grove"), ref("jhu", context=True), index(42, 297)], confidence="high", organization_key="boston-latin",
        organization_name_as_found="Boston Latin School", relationship_type="student", role_title="student", date_precision="Before Harvard; years unknown",
        pre_oss_temporal_basis="documented_prewar")
    record(42, DAVID, "David Lawrenc Grove", 297, "needs_temporal_review", "high_confidence", dg,
           "literal clipped spelling and David Lawrence/L. Grove discovery; undergraduate dates and wartime economic records",
           "Earlier schooling is supported. The 1944 Federal Reserve start cannot establish a pre-OSS employer; the Harvard doctorate was dated 1952.", 3,
           name_variants=["David Lawrence Grove"])

    for case in CASES.splitlines():
        row, pid, name, box, group, query, note = case.split("|", 6)
        row, box = int(row), int(box)
        record(row, pid, name, box, "requires_archival_review" if group == "archive" else "needs_identity_review", "unresolved",
               "The accessible records did not independently establish the indexed person and an earlier position.", query,
               " ".join(filter(None, (note, CONTEXT.get(row)))), 2 if row in CONTEXT else 1,
               rejection=note if row in {26, 41} else None)

    return dict(bundle_version="batch-1093-p183-close-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", candidate, "conflicting" if pid == GRONDIN else "accepted", match, REVIEWER, 1)
                         for _, pid, _, _, candidate, _, _, match in ARMY)
