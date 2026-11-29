"""Rebuild the 32 remaining first reviews on printed OSS index page 187."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE, MATCH
from scripts.generate_batch1097_page187_followup import D
from scripts.generate_batch1097_page187_opening import C

P = "b1097-p187-close-"
REVIEWER = "Before OSS page 187 closing reviewer"
OUTPUT = ROOT / "research/evidence-page187-closing_batch-1097_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1097_closing.csv"
ELEANOR = "39fb2bb3-2a92-57c7-b27c-b2e4b96218d4"
EVERETT = "82c8604c-a2fa-538f-8281-cb7918393a6c"
HAFKIN = ("The distinctive first and last names and the nonshared protected field agree; the Army name field omits the indexed middle initial. "
          "A later YIVO entry shows the full name but is not an Army or employment source.")
HADLEY = ("The memoir’s exact name and firsthand account explicitly identify the Far East Research and Analysis recruit. "
          "The University of Maryland identifies the same scholar, course of study and OSS service.")
HAGEN = ("MIT’s archived staff announcement gives the exact indexed name, OSS service and a wartime planning career. "
         "Michigan State’s board minutes, honorary-degree citation and Illinois’s biographical profile corroborate the economist and early academic career.")
HAENSEL = ("The scholarly abstract names an Andrew Haensel in OSS and records a late 1945 Army grade one step above the indexed captain. "
           "This is a credible identity lead, but the article abstract alone does not supply a second independent identifier or explain the grade difference.")
ARMY = (
    (3, "69c5067f-a1c8-5c21-b452-4e53df4e8ec7", "David I. Haberman", 302, "fa34ff08-39f5-56bc-bbf7-1c418e71e67b",
     "1944-08-03", "048", 171, "draftsman", MATCH, "No employer, city or drafting specialty was identified from the matched entry or earlier employment searches."),
    (25, "a3c3eafe-5742-526d-99c3-64ae59bbcdcd", "Konstantin Haensel", 303, "0e23dd53-465f-53b9-95b1-b5547d512690",
     "1942-05-14", "039", 171, "professional occupation, not elsewhere classified", MATCH,
     "The classification does not identify a profession. Andrew Haensel and European Haensel candidates are not treated as variants or the same person."),
    (30, "55e23381-cd08-596a-8297-d7458c21ca98", "Aaron A. Hafkin", 303, "6f451c7c-6bf1-5b98-98b9-f0589b03923b",
     "1941-10-03", "136", 171, "statistical clerk or compiler", HAFKIN, "A later archival donation does not show paid employment or independently date a workplace."),
    (33, "5e24e7ec-7103-5ed2-978f-4f7cb1429d6c", "Robert S. Hageman", 303, "f8e594d5-bb4f-584e-9feb-0af7a2088ddf",
     "1943-06-17", "992", 304, "student", MATCH, "The dated code identifies student status but not a school, coursework, degree or compensation."),
    (38, "f38d56fc-923c-5179-8928-c9440f1fa09e", "Francis W. Haggerty", 304, "fc7800ad-b9ad-5a88-8e4f-4d63ecf143a0",
     "1945-11-21", "590", None, None, MATCH, "The matched entry is dated after the OSS was dissolved. No occupation or earlier affiliation is inferred; the Air Forces namesake does not resolve the chronology."),
    (43, "de267ef7-7602-5bd7-b876-8518d86982fd", "Calvin M. Hagler", 304, "a8b32f21-b077-5de8-b242-a6cea04c62ca",
     "1943-03-24", "170", 171, "sales clerk", MATCH, "The category specifies no shop, department or type of goods; do not infer the company from unrelated Hagler records."),
)
# Last column records why the available evidence cannot establish the preceding role.
# 'archive' and 'identity' are dispositions, not statements that an exhaustive search succeeded.
UNRESOLVED = """1|00ac8921-9b90-569f-9fd9-3bef1709944d|Harold Haber|302|identity|Harold Haber and H. Haber; OSS, WWII and period employer or directory|The uninitialed filing has no corroborating grade or comparison field. Harold Beresford Butler is not a Haber match; no prewar workplace can be assigned by name alone.
5|ba3265eb-c913-57de-b8ec-99969988a5ef|Russell Roy Hackbarth|302|archive|full name, Russell R. Hackbarth and USS/Navy, prewar work or directories|The golf and partial-name listings do not supply a verified OSS or dated work link. The nearby Elroy L. Hackbarth Army comparison is for a different person.
7|60bbdd75-7b82-5cef-8dc1-389931beeb8a|Margaret R. Hackett|302|identity|Margaret R. and Margaret Hackett, wartime service, period newspaper and employment|The partial or different-middle-name hits lack an independent link to this filing. No company established.
8|1519002b-ca3f-5a4a-ba76-74fba815b522|Genevieve Hackney|302|identity|Genevieve Hackney and G. Hackney, wartime agency lists, period papers and employment|Newspaper searches co-occurring on different articles or lacking a full name do not establish this person or work. Do not attribute the Janet O. filing.
9|bf613a7b-7530-5716-8ccc-19d190bcc468|Janet O. Hackney|302|archive|Janet O. and Janet Hackney, OSS, wartime rosters, newspapers and earlier work|Searches did not independently bridge the O-initial filing to a dated job. The other Hackney filing is not a substitute.
12|c929ee7e-d3b8-5f27-821a-d46a029d6de0|John L. Hadden|302|identity|John L. Hadden, John Hadden, World War II Army/Navy and personnel or occupational history|Later intelligence history identifies a John L. Hadden with a postwar career. It does not establish a verified wartime linkage using this index filing’s comparison field or name the prior employer.
13|56186c6e-4bee-5e13-adb8-fbe21fa58095|Rosemary Hadden|302|archive|Rosemary Hadden and surname-only period discovery; wartime agency records, work and newspapers|Co-occurrences of Hadden and Rosemary in later scanned newspapers are not evidence of a single identity. No relationship to John L. Hadden is inferred.
14|8bf52d07-c73e-5a18-aeec-3fe75afc7554|Joseph W. Haden|302|identity|Joseph W. Haden and Haden/Hadden spellings, wartime collections and period occupations|Other middle initials, unrelated Army burials and similar surnames lack the identifiers needed to connect a dated workplace.
15|c6956c7a-3959-5fd9-97ab-aab54a9ad41b|Harold L. Hader|302|identity|Harold L. Hader, Hader and Hader/Hadder variants, wartime grade and civilian work|Similar Harold names in school military lists or Army search results are not matching grade and identity evidence. No cross-assignment from Julius Hader.
17|10860d0b-e00e-5984-921a-d7ea25ddbce7|Robert F. Haderman|303|archive|Robert F. and Robert Haderman, Army and war directories, wartime or earlier jobs|No surviving result established both the F initial and a link to the OSS filing. Avoid normalizing to Haderman lookalikes without evidence.
18|4227df46-93f0-5363-b81b-2f758c62ed60|Carmer Hadley|303|identity|Carmer Hadley with lieutenant, military and early medical work; wartime news and institutional mentions|Later state and institutional records name a physician Carmer Hadley. They do not tie that career to the indexed lieutenant or put a practice before OSS service.
20|3c4c50ee-a535-5523-a32d-683836ea9707|John H. Hadley|303|identity|John H. and John Hadley, civilian OSS and period directories or newspaper occupations|Civilian is an indexed personnel label, not an occupation. Results did not establish two independent matching details or a workplace.
22|83e70516-640d-5447-8d88-53f2c25b5e81|Robert J. Haefner|303|identity|Robert J., Robert/Bob Haefner, wartime rosters and civilian occupation|Air-force association references to Robert or Bob omit the indexed initial or independent OSS corroboration. No branch or employer adopted.
23|aefa00e4-7d87-5294-97be-38074aef7a57|Virginia D. Haemer|303|archive|Virginia D. Haemer, Virginia Haemer and minor spelling variants; WWII occupational and institutional data|A Rutgers oral history by Laurence Haemer is not identity or job evidence for Virginia D. Later or first-name-only results do not supply a bridge.
24|7cb9ca9c-bd6f-5dc8-a20e-7cdacc64f11c|Andrew Haensel|303|identity|Andrew, Andreas and Hänsel variants; captain and major comparisons, published wartime history and earlier business|An article abstract identifies an OSS Major Andrew Haensel in 1945 but does not establish his previous work. The Army candidate for Konstantin and European namesakes are not adopted.
27|25689d9d-9ed5-5814-8b6d-72267606d9aa|Ann C. Haessler|303|identity|Ann C., Ann/Anne and Haessler/Hässler variants; OSS, wartime and period work|Nearby surnames in military rolls do not provide any independent match. No job or institutional relationship inferred from the filing alone.
28|5ea68ef8-0f19-5d6a-b33f-8b594779116b|William Talma Hafer|303|archive|William Talma, William T. and W. T. Hafer, war and period directories or news|Earlier records for various William Hafers are not evidence for this two-given-name filing. No dated earlier job could be established.
29|1c1efe30-4c3e-5f14-9330-2bda907d220b|Samuel T. Haff Jr.|303|identity|Samuel T. Haff, Samuel Haff Jr. and dropped-suffix variants, military and earlier work|The suffix is material. Similar Navy and community names without that or a protected corroborator cannot supply rank, assignment, or employment.
34|c87a5bfb-8b7f-52ca-89d2-49ee9ad2fe6d|Thomas J. Hageman|303|identity|Thomas J. and Thomas Hageman, WWII Army and period occupation searches|The Allen County selectee lead lacks an independent OSS identifier. A recent same-name appeals record is irrelevant to the wartime filing. No role imported from Robert S. Hageman.
36|c33eae97-4dce-516e-8d41-44e8e97e6742|Florence M. Hagen|303|archive|Florence M. and Florence Hagen, wartime personnel, newspapers and employers|Period and later discovery hits do not independently link this filing to any verified early workplace. The other Hagen filings are separate.
39|189bb235-bf40-55e7-b804-17f3232adc80|John J. Haggerty|304|identity|John J. and John Haggerty/Hagerty, wartime Army and Navy rosters and civilian period work|Common-name and single-t surname hits require two corroborating details. The differently initialed or uninitialed wartime rosters do not establish them.
40|bfe17753-2071-5c53-a4bd-7f90d64c93f0|William J. Haggerty|304|identity|William J. and William Haggerty/Hagerty, WWII Army and Navy rosters and earlier occupation|Partial-name naval listings and different initials do not match the indexed protected field and an earlier employer.
42|3658fec8-8c95-5786-b7ce-4236fe530335|Ikunosuke Hagio|304|archive|Ikunosuke Hagio as printed; Ikinosuke OCR alternate and Japanese name order; WWII and period Japanese American archives|The local page image supports Ikunosuke. No archival bridge to an earlier job emerged from either spelling or name order. Do not infer nationality, employer or displacement history.
45|5c79f4fe-c7f4-5faf-b187-ff7dc47d6c48|Andrew Hahalyak Jr.|304|identity|Andrew Hahalyak Jr. and Hahallyak discovery variant, WWII rosters and period civilian work|Local listings and modern same-name results do not link the wartime junior filing to an earlier employer. Do not adopt the double-l variant as fact."""


def build_bundle():
    sources = [dict(item, key=P + slug, access_date=DATE) for item, slug in zip(official(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 302–304", locator="Printed PDF p. 187")
    sources[3].update(locator="Physical PDF pp. 171 and 304; wartime civilian occupation lookup")
    sources.extend(dict(item, access_date=DATE) for item in (
        source(P + "hadley-memoir", "https://uhpress.hawaii.edu/title/memoir-of-a-trustbuster-a-lifelong-adventure-with-japan/",
               "Memoir of a Trustbuster: A Lifelong Adventure with Japan", "Eleanor M. Hadley with Patricia Hagan Kuwayama",
               "University of Hawai‘i Press", "2003", "Chapter 2, printed pp. 42–48: education, head of house and recruitment", C),
        source(P + "hadley-ch2", "https://www.irwincollier.com/radcliffe-harvard-economics-ph-d-alumna-eleanor-martha-hadley-1949/",
               "Eleanor M. Hadley’s Radcliffe and Washington memoir extract", "Eleanor M. Hadley; excerpt assembled by Irwin Collier",
               "Economics in the Rear-View Mirror", None, "Reproduction of chapter 2, pp. 42–48, and degree-conferment notice", C),
        source(P + "umd", "https://archive.mith.umd.edu/gcr/text/text_46513983.html", "Gender, Class, and Race in Occupied Japan: Eleanor M. Hadley",
               "Eleanor M. Hadley; Miriam Silverberg, biographical introduction", "University of Maryland, MITH Digital Archive",
               None, "Biographical introduction on Radcliffe and wartime service; gives a different year for recruitment", B),
        source(P + "prange", "https://prangecollection.wordpress.com/2017/07/17/an-interview-with-eleanor-hadley-from-mayo-oral-histories/",
               "An Interview with Eleanor Hadley: From the Marlene J. Mayo Oral Histories", "Gordon W. Prange Collection",
               "University of Maryland Libraries", "2017-07-17", "Project summary; 1943 graduate study, wartime recruitment and Tokyo fellowship", B),
        source(P + "msu-minutes", "https://onthebanks.lib.msu.edu/recordFiles/157-544-909/SEPTEMBER091937.pdf#page=4",
               "Minutes of the Meeting of the State Board of Agriculture, September 9, 1937", "Michigan State Board of Agriculture",
               "Michigan State University Archives & Historical Collections", "1937-09-09", "Printed p. 1341; physical PDF p. 4, appointment item 17, Everett Hagen", A),
        source(P + "msu-leave", "https://onthebanks.msu.edu/recordFiles/157-544-433/MAY171940.pdf",
               "Minutes of the Meeting of the State Board of Agriculture, May 17, 1940", "Michigan State Board of Agriculture",
               "Michigan State University Archives & Historical Collections", "1940-05-17", "Leave of absence item 7; Fall 1940 unpaid leave to complete doctoral work", A),
        source(P + "msu-honor", "https://onthebanks.msu.edu/recordFiles/162-565-1011/S201_1974F.pdf",
               "Michigan State University Fall Commencement, 1974", "Michigan State University", "Michigan State University Archives & Historical Collections",
               "1974", "Printed p. 8, Everett Hagen honorary-degree citation; faculty through 1942, then federal wartime service", B),
        source(P + "mit", "https://libraries.mit.edu/app/dissemination/DIPonline/AC0069_NewReleases/NewsRelease_1970/AC0069_1970/AC0069_197002_014.pdf",
               "MIT names Everett E. Hagen acting director of the Center for International Studies", "MIT Office of Public Relations",
               "MIT Institute Archives & Special Collections, AC0069", "1970-02-17", "Single-page announcement, academic and wartime service paragraphs", B),
        source(P + "illinois", "https://economics.illinois.edu/spotlight/historic-faculty/hagen-everett-e",
               "Historic faculty: Everett E. Hagen", "University of Illinois Department of Economics", "University of Illinois Urbana-Champaign",
               None, "Biosketch; full name and federal service corroboration", B),
        source(P + "nrpb", "https://www.archives.gov/research/guide-fed-records/groups/187.html",
               "Records of the National Resources Planning Board", "National Archives", "National Archives",
               None, "Record Group 187 administrative history and agency abolition date", A),
        source(P + "ruffner-lead", "https://mu-internal.net/~rclark/wwii_folder/wwiioss_folder/osstopics.html",
               "OSS Topical Material: Post-War Germany", "R. Clark, compiler", "Annotated bibliography", None,
               "Post-War Germany section; summary and abstract of Kevin Conley Ruffner’s 2002 article", D),
        source(P + "oss", "https://www.archives.gov/research/military/ww2/oss/timeline", "OSS Timeline", "National Archives",
               "National Archives", None, "September 1945 dissolution order and effective date", A),
    ))
    organizations = [
        dict(key=P + slug, organization_id=oid, canonical_name=name, historical_name=historical, organization_type=kind,
             sector=sector, city=city, state_or_region=region, country=country)
        for slug, oid, name, historical, kind, sector, city, region, country in (
            ("radcliffe", "8b718239-988a-55f0-a231-decd01eb0642", "Radcliffe College", "Radcliffe College", "college", "academia_and_research", "Cambridge", "Massachusetts", "United States"),
            ("uw", "594f9bda-f97b-5210-9d92-b622487fbf34", "University of Washington", "University of Washington", "university", "academia_and_research", "Seattle", "Washington", "United States"),
            ("msc", "24ac156d-62e6-5107-a412-646391d990a2", "Michigan State College", "Michigan State College of Agriculture and Applied Science", "university", "academia_and_research", "East Lansing", "Michigan", "United States"),
            ("nrpb", None, "National Resources Planning Board", "National Resources Planning Board", "federal planning agency", "federal_government", "Washington", "District of Columbia", "United States"),
        )
    ]
    affiliations, claims, updates, attempts = [], [], [], []
    decisions = []

    def ref(slug, locator=None, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def idx(row, box):
        return ref("index", f"Printed PDF p. 187, row {row}, Box {box}", True)

    def record(row, pid, name, box, status, identity, match, query, note, count, action, *, rejection=None, **fields):
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                            archival_review_priority="high", manual_review_required=identity not in {"confirmed", "high_confidence"}
                            or status in {"requires_archival_review", "needs_temporal_review"}, next_action=action, **fields))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 187/{row}, Box {box}: "{name}"; {query}.',
                             query_variant_type="institutional_period_archive_earlier_work_review", attempt_number=1,
                             started_at=DATE + "T11:08:00-05:00", completed_at=DATE + "T11:15:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count,
                             candidate_sources_rejected=int(bool(rejection)), rejection_reasons=rejection,
                             research_notes=note, next_action=action, research_agent_version="before-oss-b1097-p187-close-v1"))

    def claim(row, box, pid, slug, match, statement, evidence, timing, cites, *, confidence="high", publication="published", quality=B, kind="identity", aff=None):
        claims.append(dict(key=P + slug, affiliation_key=aff, person_id=pid, claim_type=kind, claim_text=statement,
                           evidence_paraphrase=evidence, identity_match_assessment=match, match_notes=match, temporal_assessment=timing,
                           sources=[*cites, idx(row, box)], claim_confidence=confidence, publication_status=publication, source_quality=quality))

    def affiliation(row, box, pid, slug, match, role, relation, statement, evidence, timing, cites, *, basis="documented_prewar",
                    org=None, found=None, start=None, end=None, precision=None, quality=B, conf="high", policy="published",
                    immediate=False, city=None, country=None):
        key = P + slug
        affiliations.append(dict(key=key, person_id=pid, organization_key=P + org if org else None, organization_name_as_found=found,
                                 employer_name_status="named" if relation == "employment" else None,
                                 role_title=role, occupation=role if relation not in {"student", "professional_affiliation"} else None,
                                 relationship_type=relation, start_date=start, end_date=end, date_precision=precision,
                                 city=city, country=country, immediate_pre_oss=immediate, last_civilian_pre_service=False,
                                 pre_oss_temporal_basis=basis, identity_confidence="high_confidence",
                                 claim_confidence=conf, publication_status=policy, source_quality=quality, research_notes=timing))
        kind = "immediate_pre_oss_affiliation" if immediate else "occupation" if relation == "unknown" else "other_pre_oss_affiliation"
        claim(row, box, pid, slug, match, statement, evidence, timing, cites, confidence=conf, publication=policy, quality=quality, kind=kind, aff=key)

    for row, pid, name, box, candidate, date, code, page, role, match, limitations in ARMY:
        decisions.append((candidate, "accepted", match))
        status = "occupation_only_found"
        if page:
            student = code == "992"
            if student:
                status = "requires_archival_review"
            affiliation(row, box, pid, f"army-{row}", match, role, "student" if student else "unknown",
                        f"The {date} Army entry records the civilian category: {role}.",
                        f"Army code {code}. {limitations}", "The date identifies the Army-entry observation, not the full civilian work or education interval.",
                        [ref("army", f"Army entry {date}; protected field withheld"), ref("code", f"Physical PDF p. {page}, civilian category {code}"), ref("tech", context=True)],
                        basis="temporal_relation_uncertain", start=date, end=date, precision="Army-entry observation only",
                        quality=A, conf="medium", policy="publish_qualified")
        else:
            status = "needs_temporal_review"
            claim(row, box, pid, f"army-late-{row}", match, "A November 1945 Army entry is a matched identity comparison only.",
                  limitations, "The entry postdates OSS dissolution and does not establish when the coded role applied.",
                  [ref("army", f"Army entry {date}; protected field withheld"), ref("oss", context=True)], quality=A, confidence="medium", publication="publish_qualified")
        record(row, pid, name, box, status, "high_confidence", match,
               f"Army entry and codebook; exact and available name variants, wartime context, {role or 'earlier work'} and institutional or period sources",
               limitations, 4 if page else 3, f"Review Box {box} for documented earlier work, dates and employer or institution; retain the Army-entry distinction.")

    memoir = [ref("hadley-memoir", "Chapter 2, printed pp. 46–48"), ref("hadley-ch2"), ref("umd", context=True), ref("prange", context=True)]
    affiliation(19, 303, ELEANOR, "hadley-radcliffe", HADLEY, "graduate student in economics", "student",
                "Eleanor M. Hadley was recruited into the OSS while studying economics at Radcliffe College.",
                "Her memoir describes starting graduate study in 1941, taking general examinations in summer 1943 and recruitment by Burton Fahs while she was still in Cambridge.",
                "Her own account puts the Washington move in fall 1943. The Maryland exhibit introduction gives 1944; the exact appointment date has not been confirmed in a personnel file.",
                memoir, basis="explicit_immediate", org="radcliffe", found="Radcliffe College", start="1941", end="1943",
                precision="Pre-recruitment study interval, not the date of degree completion", immediate=True, city="Cambridge", country="United States")
    affiliation(19, 303, ELEANOR, "hadley-dorm", HADLEY, "student head of house", "professional_affiliation",
                "In her second year at Radcliffe, Hadley served as head of a small student residence.",
                "Her memoir says the college used graduate students for that responsibility. It does not state salary, a stipend, or other terms.",
                "The memoir associates the role with her second academic year, 1942–1943. It does not identify this as a civilian employer.",
                memoir[:2], org="radcliffe", found="Radcliffe College", start="1942", end="1943", precision="Academic year",
                city="Cambridge", country="United States", conf="medium", policy="publish_qualified")
    affiliation(19, 303, ELEANOR, "hadley-uw", HADLEY, "student", "student",
                "Eleanor M. Hadley attended the University of Washington in the 1940–1941 academic year.",
                "She identifies the Seattle university and academic year in the memoir. No employment is stated.",
                "Earlier study, before Radcliffe and wartime recruitment, not the last civilian employer.",
                [ref("hadley-memoir", "Chapter 2, opening paragraph, printed p. 42"), ref("hadley-ch2")],
                org="uw", found="University of Washington", start="1940", end="1941", precision="Academic year", city="Seattle", country="United States")
    record(19, ELEANOR, "Eleanor M. Hadley", 303, "requires_archival_review", "high_confidence", HADLEY,
           "Eleanor Martha and Eleanor M., Radcliffe records, first-person sources and wartime employment",
           "A student-to-OSS pathway is documented, not a named civilian employer. The academic residential duty is not classified as payroll. State Department work is after OSS recruitment in the memoir.", 5,
           "Check Box 303 for an exact hiring date, and Radcliffe residence appointment records for any compensation; resolve the 1943/1944 difference.",
           name_variants=["Eleanor Martha Hadley"], personnel_category="civilian_professional_or_administrative_grade", commissioned_officer=False)

    affiliation(35, 303, EVERETT, "hagen-msc", HAGEN, "instructor in economics", "employment",
                "Everett E. Hagen was appointed to teach economics at Michigan State College in 1937.",
                "The college’s governing board approved a salaried appointment effective September 1, 1937. In 1940 it approved unpaid fall leave for doctoral work. Its 1974 citation says he left the faculty in 1942.",
                "The college chronology puts the teaching before his federal wartime career. The dated appointment and later endpoint do not imply uninterrupted teaching or identify the final civilian employer.",
                [ref("msu-minutes"), ref("msu-leave"), ref("msu-honor"), ref("mit", context=True)],
                org="msc", found="Michigan State College", start="1937-09-01", end="1942",
                precision="Initial appointment day and departure year, with documented leave", quality=A, city="East Lansing", country="United States")
    affiliation(35, 303, EVERETT, "hagen-nrpb", HAGEN, "wartime planning service", "government_assignment",
                "Everett E. Hagen served with the National Resources Planning Board during the war.",
                "Michigan State places the board service after his 1942 departure; MIT independently lists it among his wartime federal appointments. The National Archives dates the board’s abolition to August 1943.",
                "The agency’s lifetime bounds the possible assignment but does not establish his start or departure date, overlap, or an immediate transfer to the OSS.",
                [ref("msu-honor"), ref("mit"), ref("illinois", context=True), ref("nrpb", context=True)],
                basis="temporal_relation_uncertain", org="nrpb", found="National Resources Planning Board",
                conf="medium", policy="publish_qualified", country="United States")
    record(35, EVERETT, "Everett E. Hagen", 303, "documented_prewar_employer_found", "high_confidence", HAGEN,
           "Everett Einar and Everett E. variants; Michigan State appointment, federal records, Illinois and MIT career documentation",
           "Michigan State College is a verified earlier employer. The planning board appears separately as a wartime agency with unresolved relationship to initial OSS assignment.", 7,
           "Check Box 303 and RG 187 appointment records for the board–OSS transfer date and last civilian position.",
           name_variants=["Everett Einar Hagen"])

    for entry in UNRESOLVED.splitlines():
        row, pid, name, box, category, query, note = entry.split("|")
        row, box = int(row), int(box)
        action = f"Inspect the original Box {box} personnel papers for corroborating identifiers and a dated employer, assignment or occupation."
        if row == 18:
            action = "Check Box 303 and official branch rolls to match the lieutenant before assigning any medical education or employment."
        elif row == 24:
            action = "Review Box 303 and the board-of-officers case file cited by Ruffner for service chronology, an independent matching field and earlier employment."
            claim(row, box, pid, "andrew-haensel-wartime-lead", HAENSEL, "A published abstract is a wartime identity lead for Andrew Haensel.",
                  HAENSEL, "The abstract concerns September 1945, not an earlier employer or the timing of OSS recruitment.", [ref("ruffner-lead")],
                  confidence="low", publication="withheld_low_confidence", quality=D)
        elif row == 42:
            action = "Check Box 304 for original script or a second matching identifier, then compare Japanese-language sources and community finding aids."
        identity = "probable" if row in {18, 24} else "ambiguous" if category == "identity" else "unresolved"
        match = HAENSEL if row == 24 else note
        record(row, pid, name, box, "needs_identity_review" if category == "identity" else "requires_archival_review",
               identity, match, query, note, 2 if row == 24 else 1, action, rejection=note if category == "identity" else None)

    bundle = dict(bundle_version="batch-1097-p187-close-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                  affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)
    return bundle, decisions


if __name__ == "__main__":
    data, decisions = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", candidate, decision, rationale, REVIEWER, 1) for candidate, decision, rationale in decisions)
