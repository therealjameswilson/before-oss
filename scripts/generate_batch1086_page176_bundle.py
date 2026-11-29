"""Replay page 176 closing reviews, with the Gould chronology and Army decisions."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1078_gilboy_bundle import C, DATE

P = "b1086-p176-close-"
REVIEWER = "Before OSS page 176 reviewer"
OUTPUT = ROOT / "research/evidence-page176-gorman-through-gould_batch-1086_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1086.csv"
JOSEPH = "5e83d28c-98e0-5412-af19-f634538a1d4e"
NICHOLAS = "273b8ac8-8202-5c37-b688-9ea674363d00"
GOTSCHALL = "eeda773b-c5d5-5ab9-a90b-85fc75da1e76"
GOULD_MATCH = ("The published account identifies Joseph Gould by name, Army lieutenant rank and his wartime OSS London assignment. "
               "The OSS Society notice reports the Army Decorations Board's personnel-file review and identifies the same named officer, grade and assignment. "
               "The indexed protected field is not reproduced or treated as corroborated by those public articles.")
NICK_MATCH = ("The uncommon surname, middle initial, Jr. suffix and nonshared protected field agree. The Army uses Nick where the index uses Nicholas. "
              "Keep both documentary renderings; the protected field is withheld.")
CHARLES_MATCH = ("The uncommon surname, middle initial H and nonshared protected field agree. The printed given name is Charlese; the Army gives Charles. "
                 "The identity link does not establish a separate match to the SIFCO executive or prove a civilian job.")

# A checked count covers actual documents or a private comparison, not search snippets.
OPEN = """2|39167ed8-b464-5947-95d6-a7332d58f736|James J. Gorman|284|0|James Gorman; wartime employment and federal records|Common-name civil and uniformed personnel results did not establish the J-initial identity with a second wartime identifier. No earlier employment is assigned.
3|d1739903-439c-55ef-ad6a-2decf355769f|John M. Gorman|284|0|John Gorman and John M. Gorman; wartime service records and prior work|The wartime roster and later service leads are not independently matched to this M-initial filing. Do not infer a military branch or civilian career.
4|243bf546-cec7-53fb-b6af-87f0e6ed2d70|Katherine Gorman|284|0|Katherine Gorman; wartime civil employment and university directories|The filed spelling is Katherine. No dated position or separate wartime identifier corroborates it. Do not merge this entry with adjacent Kathryn Gorman.
5|82384965-a951-534b-9c9f-47673b0b0175|Kathryn Gorman|284|0|Kathryn Gorman; wartime civilian directories and prior work|No independent dated role identifies the indexed Kathryn. Later civil leads are unverified; the separately printed Katherine is not treated as a correction.
6|2b99002a-c680-5199-930b-0d8305544c6e|Ramon Gorman|283|0|Ramon and Ramón Gorman; government, Second World War and period work|Wartime and Spanish-language discovery did not establish a source-specific job or unit. Ramón is a search form; Raymond and other given names are not assigned. Retain the less common Box 283 locator as printed.
8|8ef3e59f-3f46-5825-a10b-ba508cea90dc|William E. Gorman|284|0|William E. Gorman and William Gorman; Army awards and earlier civilian work|The Army-award and burial leads do not independently corroborate this E-initial filing. An award for a shorter name cannot identify an earlier unit or employer.
9|a182443d-14e0-52f9-8be8-7547c6890fc5|Francis D. Gormley|284|1|Francis Gormley, wartime rosters and Louisiana institutional namesake|The Louisiana Historical Association's athletic trainer was Francis Thomas Gormley, not the D-initial filing. The military leads do not independently establish this person's job or service identity.
10|db539823-fbd0-5478-9270-7f30abe9f60e|Gerald L. Gormley|284|1|Gerald Gormley and Gerald L. Gormley; wartime directories and exact obituary|A Nebraska same-name memorial did not establish a Box 284 cross-reference or a position before OSS. Later records are not projected into the war.
11|c85ed280-8b76-5d89-ae55-4b0cdc3b9da4|Michael Gormley|284|0|Michael Gormley; armed service, 1940 employment and obituary leads|The common name alone does not connect the wartime and civilian records. No named position is assigned without independent corroboration.
12|7d93777f-3a92-52e1-95c7-5a8649478280|Louis Gorombey Jr.|284|1|Louis Gorombey and Gorombey Jr.; New Jersey contemporary newspaper and business discovery|A 1943 newspaper name lead does not state prior employment or make a service cross-reference to this filing. A later business listing is not evidence of earlier work. Preserve Jr.
13|0e34956f-823f-5aee-af8d-7141123f48fc|iLeon Gorski|284|0|iLeon Gorski and Leon Gorski; sergeant, Polish wartime records and Project Eagle|The printed given name includes a leading lower-case i. Sergeants and similar wartime surname leads do not establish an earlier military assignment or employer. Leon remains a search spelling, not a correction.
15|d44000fb-6118-5bb3-b938-7b46d7495461|Norman G. Gort|284|0|Norman Gort and Norman G. Gort; lieutenant, broadcasting and Foreign Service leads|The source prints lieutenant. Later press and trade-index results and unrelated references to Lord Gort do not verify an earlier service posting or job for the G-initial filing.
17|a9c34b8e-9c46-5742-9c0a-d5724ae3a656|James D. Gortney|284|0|James D. Gortney and James Gortney; WWII and occupation records|Common earlier and later service discovery does not establish both the D initial and an independent tie to this filing. No unit or civilian employer is inferred.
20|69ee03af-8df1-58d6-8a85-301b56a6773b|Mary J. Goshorn|285|0|Mary Goshorn and Mary J. Goshorn; 1940 census, local papers and prior roles|The records surfaced by the surname and initial-free searches are not an independent wartime match. No prior position is attributed.
21|94ef748c-8c94-5714-b452-8e499836f759|Charles R. Goss|285|0|Charles R. Goss and Charles Goss; military and period work records|The R-initial entry is distinct from other Goss filers. Generic civil and military leads do not supply a sequence to OSS or an earlier employer.
23|0ec42032-bc51-5471-b961-9d2b9d716971|Leonard W. Goss|285|1|Leonard Goss; Cornell veterinary discovery and Commonwealth military records|The Commonwealth memorial describes an Australian soldier with a similar name. Civilian university and other military leads do not establish the W-initial Box 285 identity or an earlier job.
24|c223bcdc-7073-5f5d-b434-ee93433f0095|Henry W. Gossard|285|0|Henry Gossard; captain, military appointment and garment-company names|Neither the title of captain nor the appearance of Gossard in the garment trade proves the index identity, branch or employment. Other Gossard military names do not substantiate the W-initial filing.
26|7657ecba-8422-5211-a07a-3145481e763d|J. W. Gosselin|285|0|J W Gosselin; initials, newspaper and military directories|Two initials do not support a name expansion. Do not associate the file with the occupations of Hector or Maurice Gosselin or with other unverified names.
28|790e62a5-dd8a-58f2-a7a8-6a11a2e56ff1|William E. Gossett|285|0|William E. Gossett and William Gossett; veteran and professional leads|Several civil and military results supply different initials or insufficient corroborators. Later namesakes and William T. Gossett do not establish this person's earlier work.
31|781023b7-efdb-506e-81f4-0c1de89ab554|Gustave Gottemann|285|0|Gustave and Gustav Gottemann; German and French archival and occupation discovery|Other names and spelling variants did not independently confirm the wartime identity or dated work. Do not infer country, nationality or employment from the surname.
32|4cc6b86e-9d6f-52cc-8dc8-3d31fbd6234c|Albert J. Gotthard|285|1|Albert Gotthard and Gotthardt; regional wartime discovery, RG 319 and earlier source checks|Earlier CIA and LoC runs returned no attributable source. The RG 319 name list did not identify this J-initial filer; similarly named civil leads are not a wartime bridge. No employer is inferred.
33|6309b2cc-4390-5c96-9479-709757746bf9|Sanford Gottler|285|0|Sanford Gottler and Goettler; personnel and municipal period records|The original spelling is Gottler. Neither spelling has an independently corroborated wartime record and prior job. Keep alternate spelling only as a search aid.
35|0521e9e9-220b-5689-9aaa-19a1badce906|Alfred Goudsmit|285|2|Alfred Goudsmit; De Bijenkorf wartime account, U.S. business and Dutch escape-line sources|The company archive documents a same-name Dutch retailer who fled through England in 1940 and worked in America. The account and related escape-line discovery do not directly link the Box 285 filer to that career. Do not transfer Samuel Goudsmit's records or infer a U.S. employer.
36|3b7f0a44-409d-5f38-a67c-ab7b37010bd4|Paul P. Gougeard|285|1|Paul Gougeard and Paul Pierre Gustave Gougeard; French resistance and military files|The French defense inventory lists Paul Pierre Gustave Gougeard at GR 16 P 264588. Its name and nationality make it a lead for the indexed French lieutenant, but the inventory does not independently verify the rank, OSS sequence or an earlier position.
37|00dfc33c-58aa-54e2-a8a7-4827037c82e6|Edwin D. Gough|285|0|Edwin D. Gough and Edwin Gough; WWII unit and local employment discovery|Period service and surname leads do not establish a separate link to the D-initial person and a dated civilian role. Later military postings are not used.
38|1468e242-6241-5bbc-ba0a-fdd51ac5b15c|Gretchen Gough|285|0|Gretchen Gough; wartime press, related archival surname and earlier occupation|The name and surname-level finding aids do not establish the exact wartime filer or a pre-OSS position. No employment relationship is assigned on this evidence.
39|ce418aa8-c354-5b88-b8e3-6bd114410431|Vern Gough|285|0|Vern, Vern L. and Vernon Gough; 1944 award and earlier work searches|A namesake award result adds an L initial and does not cross-link the uninitialed filed name. Do not expand Vern or infer a prior unit from the citation.
40|5c1b4218-c198-5dac-a652-3ee330f8040a|Verna F. Gough|285|0|Verna Gough and Verna F. Gough; civil and period work records|The uninitialed and similarly named results do not establish earlier work for this F-initial filing. Vern is a separate entry and is not converted into Verna.
41|23b95336-f758-5769-be65-24b1a43bcca7|Albert Gouin|285|1|Albert Gouin and Gouine; wartime U.S. and French lists and civilian work|The French wartime listing checked did not substantiate this exact person. Other similar surnames or foreign service leads do not establish a dated employer or assignment.
43|96711929-f82d-566f-994b-5aefbd499163|Dorothy A. Gould|285|0|Dorothy A. Gould and Dorothy Gould; wartime civilian and employment records|No independent wartime result connects the A-initial filing to a dated earlier position. Surname and uninitialed social or institutional leads are not attribution evidence.
44|c2ced3b7-37d8-5dd0-8ec8-65427ce73caa|Glen V. Gould|285|1|Glen and Glenn Gould; Army protected-field conflict and wartime occupation|The protected Army field matches an entirely different name. This discrepancy blocks attribution of the Army code; it does not erase or explain the original entry. A later performer namesake is not an identity match.
46|bfae400a-2c4d-529b-8649-215f708797be|Walter I. Gould|285|0|Walter I. Gould and Walter Gould; 1940s directories and military search|Other Walter Goulds lack corroborating links to this I-initial filing. No employer is attached and the initial is not expanded."""

LEADS = {
    9: "Louisiana Historical Association, Francis Thomas Gormley: https://www.lahistory.org/resources/dictionary-louisiana-biography/dictionary-louisiana-biography-g/",
    10: "Gerald L. Gormley memorial: https://www.dignitymemorial.com/obituaries/lincoln-ne/gerald-gormley-6209139",
    12: "Citizen and Chronicle, January 28, 1943, physical PDF p. 6: https://www.digifind-it.com/cranford/data/newspapers/citizen-and-chronicle/1943/1943-01-28.pdf#page=6",
    23: "Possible different person, Virtual War Memorial Australia: https://vwma.org.au/explore/people/629839",
    32: "NARA RG 319 personal name files: https://www.archives.gov/iwg/declassified-records/rg-319-army-staff/personal-name-files.html",
    35: "De Bijenkorf wartime program: https://www.cultureelerfgoeddebijenkorf.nl/woii-verhaal/dramatische-ontwikkelingen ; "
        "Bussums Historisch Tijdschrift, 38(1), pp. 40–42: https://www.historischekringbussum.nl/bussums-historisch-tijdschrift/2955-bht-38-1-pag-40-42",
    36: "Service historique de la Défense resistance inventory, GR 16 P 264588, physical PDF p. 550: "
        "https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_G.pdf#page=550",
    41: "WWII infiltrations inventory discovery check: https://www.cnd-castille.org/wp-content/uploads/2021/10/infiltrations_into_france.pdf",
}
NEXT = {
    13: "Compare Box 284 and the original name-bearing transfer papers before expanding or changing the printed given name.",
    32: "Review Box 285 to establish identity and earlier work; current CIA, LoC, RG 319 and manual searches are not a physical file review.",
    35: "Compare Box 285 against the De Bijenkorf diary and American business records. Verify an OSS cross-reference before assigning the Dutch retailer's career.",
    36: "Compare Box 285 and original SHD GR 16 P 264588 first. Confirm rank, previous posting and identity; do not treat a series inventory as a posting order.",
    44: "Compare the original Box 285 record and Army card to resolve the protected-field discrepancy without attributing another person's work.",
}


def build_bundle():
    sources = [dict(item, key=P + slug, access_date=DATE) for item, slug in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 283–285", locator="Printed PDF p. 176")
    sources[1].update(locator="ASNEF.FIN.DAT; paired fields checked privately")
    sources[3].update(locator="Physical PDF p. 304; amended student category")
    sources += [dict(source(P + k, *args), access_date=DATE) for k, *args in (
        ("study", "https://www.cia.gov/resources/csi/static/OSS-and-London-Germans.pdf#page=5",
         "The OSS and the London “Free Germans”: Strange Bedfellows", "Jonathan S. Gould",
         "Studies in Intelligence, Center for the Study of Intelligence", "2002",
         "Vol. 46 No. 1, physical PDF pp. 1, 5–6; Army and earlier film publicity chronology", C),
        ("book", "https://api.pageplace.de/preview/DT0400.9780429879197_A36424273/preview-9780429879197_A36424273.pdf#page=17",
         "German Anti-Nazi Espionage in the Second World War", "Jonathan S. Gould", "Routledge", "2019",
         "Historical background, pp. xvi–xvii (physical PDF pp. 17–18); film work, guild tenure, and 1942 military transition", C),
        ("society", "https://www.ossreborn.com/files/OSS_Sum10_Final.pdf#page=16",
         "Lieutenant Joseph Gould Receives Bronze Star Posthumously", None, "The OSS Society Journal", "2010",
         "Summer issue, printed p. 14 (physical p. 16); Army Decorations Board review, Camp Croft, 1943 OSS recruitment", B),
    )]
    orgs = [
        dict(key="ua", canonical_name="United Artists", historical_name="United Artists", organization_type="motion picture company",
             sector="arts_and_culture", country="United States", normalization_notes="Historical firm named in the studies; the role was in its Manhattan office. No present-day successor assumed."),
        dict(key="guild", canonical_name="Screen Publicists Guild", historical_name="Screen Publicists Guild", organization_type="labor union",
             sector="labor_nonprofit_and_religion", city="New York", state_or_region="New York", country="United States",
             normalization_notes="A separate elected leadership role; articles do not establish a pay or payroll relationship."),
        dict(key="army", organization_id="0c4e35ec-7297-5e38-a871-3742b6eac546", canonical_name="United States Army", historical_name="United States Army",
             aliases=["U.S. Army"], organization_type="military service", sector="military", country="United States",
             normalization_notes="Army service is modeled as a military assignment, never as civilian employment."),
        dict(key="columbia", organization_id="87e3d52a-9ace-512a-9677-e966b7fbd5e5", canonical_name="Columbia University", historical_name="Columbia University",
             organization_type="university", sector="academia_and_research", city="New York", state_or_region="New York", country="United States",
             normalization_notes="Existing historical institution reused."),
    ]
    affs, claims, updates, attempts = [], [], [], []

    def ref(k, context=False, locator=None):
        return dict(source_key=P + k, locator_override=locator, support_type="context_only" if context else "supports")

    def record(row, pid, name, box, identity, status, note, query, checked, reject=0, *, action=None, variants=None, manual=None):
        action = action or NEXT.get(row) or f"Compare Box {box} with independent period identity evidence and earlier appointment or job records."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=note, research_status=status,
                            manual_review_required=identity != "high_confidence" if manual is None else manual,
                            archival_review_priority="high", next_action=action, name_variants=variants))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 176/{row}: "{name}" with OSS and earlier work; {query}.',
                             query_variant_type="exact_name_variant_archival_and_period_employment_review",
                             started_at=DATE + "T06:23:33-05:00", completed_at=DATE + "T06:27:30-05:00",
                             outcome="source_reviewed", sources_reviewed=1 + checked, candidate_sources_rejected=reject,
                             rejection_reasons=note if reject else None, research_notes=" ".join(filter(None, (note, LEADS.get(row)))),
                             next_action=action, attempt_number=14 if row == 32 else 1, research_agent_version="before-oss-b1086-page176-close-v1"))

    def add_joseph(key, org, as_found, role, relation, start, end, precision, wording, evidence, timing, refs, *, immediate=False):
        common = dict(key=P + key, person_id=JOSEPH, claim_confidence="high", source_quality=C, publication_status="published")
        affs.append(dict(common, identity_confidence="high_confidence", organization_key=org, organization_name_as_found=as_found,
                         role_title=role, relationship_type=relation, start_date=start, end_date=end, date_precision=precision,
                         employer_name_status="named" if relation == "employment" else None, immediate_pre_oss=immediate,
                         pre_oss_temporal_basis="explicit_immediate" if immediate else "documented_prewar", research_notes=timing))
        claims.append(dict(common, affiliation_key=common["key"],
                           claim_type="immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
                           claim_text=wording, evidence_paraphrase=evidence, temporal_assessment=timing, identity_match_assessment=GOULD_MATCH,
                           match_notes=GOULD_MATCH, sources=[*refs, ref("index", True, "Printed PDF p. 176 row 45, Box 285")]))

    add_joseph("joseph-army", "army", "US Army", "soldier; basic training at Camp Croft", "military_assignment",
               "1942", None, "Army entry in 1942; OSS recruitment reported in 1943 and London posting in 1944",
               "The U.S. Army was Gould's immediate institutional predecessor before OSS assignment.",
               "The memoir-based study explicitly sequences Army enlistment, basic training and OSS assignment. The OSS Society associates his early Army training with Camp Croft.",
               "The Army-to-OSS pathway is explicit at branch level. The exact transfer date and last Army company are not given. The June 1944 London posting does not date his initial OSS recruitment.",
               [ref("study"), ref("society"), ref("book", True)], immediate=True)
    add_joseph("joseph-ua", "ua", "United Artists", "motion picture publicist", "employment",
               None, None, "Hired after his 1936 graduation; end date not reported",
               "Gould worked as a motion picture publicist in United Artists' Manhattan office before wartime service.",
               "The study names the company, occupation and Manhattan office after graduation. The later book corroborates the role, but is by the same author and is not independent corroboration.",
               "The hire predates the Army and OSS, but the end of his employment and any overlap with union leadership are unknown. Do not assume it was his last civilian employer.",
               [ref("study"), ref("book")])
    add_joseph("joseph-guild", "guild", "Screen Publicists Guild", "elected president", "professional_affiliation",
               "1938", "1942", "Elected in 1938; tenure ended on entry to wartime military service in 1942",
               "Gould was the first elected president of the Screen Publicists Guild and held that role until his 1942 military call-up.",
               "The study records the 1938 election and union work; the book reports three terms and a 1942 end. The OSS Society corroborates his New York union background.",
               "It is a documented civilian leadership role before Army service. The sources do not establish that the guild paid him or that the office ended his work for United Artists.",
               [ref("study"), ref("book"), ref("society", True)])
    add_joseph("joseph-columbia", "columbia", "Columbia University’s School of Journalism", "journalism student", "student",
               None, "1936", "Graduation year reported; attendance start and exact degree not assigned",
               "Gould graduated from Columbia University's School of Journalism in 1936.",
               "The study places graduation before his first documented publicity position. No employment at Columbia is asserted.",
               "The education is prior background distinct from the employer and military chronology.",
               [ref("study"), ref("book")])
    record(45, JOSEPH, "Joseph Gould", 285, "high_confidence", "documented_prewar_employer_found", GOULD_MATCH,
           "Army rank, OSS London, United Artists, first guild presidency, Columbia and Army training", 3,
           action="Compare Box 285 with original separation and appointment records for the 1943 transfer date, last Army unit and civilian payroll endpoint.")

    timing = "The January 17, 1944 Army entry gives an observation, not a school or attendance interval and not proof of what immediately preceded OSS."
    common = dict(key=P+"goschi-student", person_id=NICHOLAS, claim_confidence="medium", source_quality=A, publication_status="publish_qualified")
    affs.append(dict(common, identity_confidence="high_confidence", relationship_type="student", role_title="student", occupation="student",
                     start_date="1944-01-17", end_date="1944-01-17", date_precision="Army-entry observation only",
                     pre_oss_temporal_basis="temporal_relation_uncertain", research_notes=timing))
    claims.append(dict(common, affiliation_key=common["key"], claim_type="other_pre_oss_affiliation",
                       claim_text="The January 17, 1944 Army entry for Nick P. Goschi Jr. records the civilian category student.",
                       evidence_paraphrase="The official Army record uses category 992 and names no school.",
                       identity_match_assessment=NICK_MATCH, match_notes=NICK_MATCH, temporal_assessment=timing,
                       sources=[ref("army", locator="January 17, 1944 entry; protected field withheld"), ref("code", locator="Physical PDF p. 304, amended category 992"),
                                ref("tech", True), ref("index", True, "Printed PDF p. 176 row 18, Box 285")]))
    record(18, NICHOLAS, "Nicholas P. Goschi Jr.", 285, "high_confidence", "occupation_only_found", NICK_MATCH,
           "Nicholas and Nick P. Goschi Jr.; protected Army name-form comparison and codebook", 2,
           action="Check Box 285 and school records for a named institution and relevant attendance dates.", variants=["Nick P. Goschi Jr."])

    claims.append(dict(key=P+"gotschall-identity", person_id=GOTSCHALL, claim_type="identity", claim_confidence="high",
                       source_quality=A, publication_status="published",
                       claim_text="An August 1942 Army entry corroborates the Charlese H. Gotschall filing and records the name as Charles H. Gotschall.",
                       evidence_paraphrase="The middle initial, surname and protected identifier agree. The Army's undifferentiated occupation field does not prove a role.",
                       identity_match_assessment=CHARLES_MATCH, match_notes=CHARLES_MATCH,
                       temporal_assessment="The Army date does not identify the OSS entry date or support a prior civilian job.",
                       sources=[ref("army", locator="August 12, 1942 Army entry"), ref("index", True, "Printed PDF p. 176 row 30, Box 285")]))
    record(30, GOTSCHALL, "Charlese H. Gotschall", 285, "high_confidence", "requires_archival_review", CHARLES_MATCH,
           "Charlese and Charles H. Gotschall; Army protected-field comparison and SIFCO discovery", 1,
           action="Check Box 285 and dated payroll or appointment evidence. Do not attach later industrial titles from the name alone.",
           variants=["Charles H. Gotschall"])

    archival = {4, 5, 6, 20, 26, 31, 32, 33, 37, 38, 40, 43, 46}
    reviewed_leads = {9, 10, 12, 23, 35, 36, 41}
    for line in OPEN.splitlines():
        n, pid, name, box, checked, query, note = line.split("|")
        row, box = int(n), int(box)
        identity = "probable" if row in {35, 36} else "ambiguous"
        status = "requires_archival_review" if row in archival else "needs_identity_review"
        reject = int(row in reviewed_leads - {35, 36} or row in {8, 13, 15, 24, 28, 39, 44})
        record(row, pid, name, box, identity, status, note, query, int(checked), reject)

    return dict(bundle_version="batch-1086-page176-close-v1", reviewer=REVIEWER, sources=sources, organizations=orgs,
                affiliations=affs, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for cid, status, note in (
            ("bd8ee8b0-4450-529c-bb42-59e5efd3e11a", "accepted", NICK_MATCH),
            ("7d9a7875-6dac-508e-bd5b-2de75b426c6a", "accepted", CHARLES_MATCH),
            ("b3545a4b-e19f-515c-abe9-39266484204a", "rejected", "Different given name, surname and initial; protected field alone does not establish a match."),
        ):
            writer.writerow(("candidate_match", cid, status, note, REVIEWER, "army-page176-close-v1"))
