"""Replay the closing 35 first reviews for personnel index page 175."""
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1078_gilboy_bundle import C, DATE

P = "b1085-p175-close-"
REVIEWER = "Before OSS page 175 reviewer"
OUTPUT = ROOT / "research/evidence-page175-goodrick-through-gorman_batch-1085_2026-11-29.json"
GORE = "830ac827-d67f-5d86-9727-717f780bdf5e"
GORIN = "1931e99f-5365-5e79-b00b-f2b3d117a939"
GORE_MATCH = ("The Princeton memorial gives Philip Larner Gore's full name and explicitly names wartime OSS service and advancement to lieutenant colonel, "
              "the rank in the Phillip L. Gore filing. His prepared Senate statement independently corroborates the surname, middle name, military leave, "
              "and Security Storage career. The index's double-L spelling is preserved.")
GORIN_MATCH = ("The Princeton memorial gives the distinctive full name George Danforth Gorin and his wartime OSS assignment in India and Burma. "
               "The Army historical study independently identifies George Gorin as Detachment 101's finance officer, and the archival dissertation cites OSS reports "
               "signed George D. Gorin. The wartime records corroborate the D initial and assignment; the indexed major grade is not used to date his appointment.")

# No lead is promoted to a biography because of a sound-alike or period hit.
# `checked` counts the materials actually reviewed beyond the index, not search snippets.
UNRESOLVED = """1|48675a38-f891-5c31-a5d3-bb271806bed0|Winifred C. Goodrick|282|0|Winifred Goodrick and Goodrich; period civilian directories and wartime memorials|The C-initial filing is not linked by reviewed discovery to a dated job. Goodrich and the shorter Goodrick names were searched independently and are not printed variants.
2|20142d64-10d2-544d-8ae4-ac62ffdfb32c|Eliizabeth Goodson|282|0|Eliizabeth and Elizabeth Goodson; wartime schools and civil records|The index prints Eliizabeth. The standard spelling yields multiple school, obituary and census leads without an OSS cross-reference. A student or employer relationship is not assigned.
3|150a5f80-fb8f-52bb-a593-64b1e40acc3b|Elinor G. Goodwin|282|0|Elinor Goodwin, Eleanor Goodwin; 1930–45 directories and wartime institutional roles|The alternative first-name spelling and initial-free names do not substantiate the G-initial filing. No period record reviewed connects this person to a named job.
5|c135f490-a026-550d-8a31-ce9f27a628bd|Irma B. Goodwin|282|0|Irma Goodwin; urban directories and civilian federal and wartime roles|The B-initial index filing has no separately corroborated transition or occupation. Do not use later or uninitialed civil and institutional name hits.
6|53b77521-7f99-58a6-8212-e2bd1e829d6a|James M. Goodwin|282|1|James Goodwin; major and wartime U.S. Army rosters; private field comparison|The printed major grade and private field do not corroborate a publicly located earlier unit or workplace. The eligible protected-field comparison produced no link in the Army enlistment bulk file.
7|6ca87372-e187-5b4b-ab85-48eee8e0a0df|John G. Goodwin|282|1|John Goodwin and first lieutenant; military rosters and prior work; private field comparison|Same-name officer and casualty discovery does not match the G initial and a second wartime identifier. A first-lieutenant grade does not establish the earlier branch or assignment.
9|d69f6a5f-7d54-5a05-9e66-a3e9efeae4cb|Warner S. Goodwin Jr.|283|0|Warner S. Goodwin Jr., Warner Goodwin; American Field Service and period names|The interwar association-directory lead and similar family names have no independent cross-reference to the S-initial, Jr. filing. No organization is assigned from those name hits.
10|658ec7c5-f4b6-52b4-97db-7f519e8bd66a|Herbert S. Goold|283|3|Herbert S. Goold; Foreign Service appointments, FRUS and wartime archival discovery|The Foreign Service Journal documents the exact-name consul's assignment to Casablanca in 1937, independently corroborated by a FRUS cable in 1940 and a career notice dating Foreign Service retirement to 1941. No independent wartime source ties that consul to the Box 283 filing or dates OSS entry, so the consular role remains an unassigned lead.
11|cad8ca97-1116-56e4-899f-d90f793f0fee|Louise Goold|283|1|Louise Goold; contemporary Foreign Service journal and separately dated employment|A 1940 Foreign Service Journal item contains an exact-name mention but no position or OSS link for the indexed person. Do not infer employment or identity from another Goold's title or family connection.
12|d356afb8-71ab-5dd1-84e0-ed9e93521daf|Robert E. Goon|283|1|Robert Goon and Robert E. Goon; wartime personnel, period names and bulk-name check|Uninitialed namesakes and a later author's biography do not link to this filing. A targeted name pass in the Army bulk file did not find an exact E-initial result. No institution or occupation is assigned.
13|765bc586-8d14-5b49-b878-247aebfef77f|Marcel H. Goossens|283|1|Marcel Goossens; second lieutenant, U.S. Army bulk and Belgian resistance sources|The Army bulk comparison found neither the indexed protected field nor a name lead beginning Goossens Marcel. Belgian resistance and police namesakes lack corroborating links to the H-initial second lieutenant. Preserve the printed form without inferring nationality or service.
14|f0af11c9-ae99-531b-a375-b82b14b18861|Erling K. Goplin|283|1|Erling Kenneth Goplin, Erling Goplin and Goplen; veteran burial and earlier work|The cemetery discovery names a World War II veteran, but the Box 283 source supplies no corroborating service field and the Army name scan yielded no corresponding entry. No earlier work or school is independently established.
18|6e8dd581-6daa-5ad9-9420-89e00c6f2d1c|Anna Gordon|283|0|Anna and Anne Gordon; wartime civilian rosters and period obituaries|The common names produce incompatible later and earlier affiliations. No second identifier or item-level employment link distinguishes the indexed filing.
20|c084488c-7de5-5999-927c-092ab43b235f|Dave E. Gordon|283|1|Dave and David E. Gordon; wartime records, later Army biography and private comparison|The modern Army biography and unverified David namesakes supply no wartime connection to Dave E. Gordon. No prior posting or employment is assigned and Dave is not expanded to David.
21|48f7f1e1-2956-50f2-9d35-94d94de4f4da|Dora E. Gordon|283|0|Dora Gordon; period occupation, directory and newspaper discovery|The E-initial filing is not independently linked to a dated job. Similar-name cemetery, directory and period newspaper leads do not suffice.
22|d97c4f35-7239-5d99-bc0b-72e1c7f1e9a2|Doris R. Gordon|283|1|Doris R. Gordon and Doris Gordon; period government references and private field check|Other wartime references omit the R initial and do not corroborate this filing's identity or dates. Do not transfer occupations from unrelated wartime names.
24|937b283e-4885-5162-84fd-a61bbcb302ea|James M. Gordon|283|0|James M. Gordon; WWII published rosters and work clues|Civil discovery and wartime service leads do not provide two corroborating identifiers for the M-initial filing. Keep separate from James T. Gordon.
25|c4a48bf6-eb52-59e7-ae4a-07e4a27ca138|James T. Gordon|283|0|James T. Gordon and James Thomas Gordon; WWII service, civilian work and period newspaper leads|The later Vietnam War memorial lead cannot identify the wartime filer. Other period names do not corroborate an earlier role or a link to Box 283.
26|24147a24-63dc-5cb6-922d-1f7463598b7a|John A. Gordon|283|1|John A. Gordon; sergeant, war rosters and private field check|Common-name soldier results do not independently match both the A initial and a second identifying clue. The grade is not evidence of an earlier unit or civilian employer.
29|5db82c87-ebaf-56bb-9c4a-c7ef1be753f7|Lawrence Gordon|283|1|Lawrence Gordon and Lawrence Samuel Gordon; Army-era oral history and veterans|The Rutgers oral history and other wartime veterans with the same name do not identify the uninitialed Box 283 filing. Do not attribute their documented occupations or military service.
30|e99ab7cb-60cb-5059-b682-cdd07c89efed|Max Gordon|283|1|Max Gordon production, theatre and jazz histories with wartime archives|The Village Vanguard proprietor and the Broadway producer are independently documented namesakes. The uninitialed filing lacks corroboration for either; entertainment work and the ownership of a club are not assigned.
31|a33be9ac-23dd-50af-a233-0a008a5244d5|Peter Gordon|283|0|Peter Gordon; wartime unit and Commonwealth military indexes|Several results include Gordon as a middle name or name military personnel of another branch or country. A date and separate identifier are needed to attach prior service or work.
32|59ad592b-2a0f-5f8a-9f32-349b74ed6888|Ruth K. Gordon|283|0|Ruth Gordon and Ruth K. Gordon; period work and Library of Congress collections|The papers and biographies of the uninitialed actress and other Ruth Gordon names do not establish the K-initial identity. No cinematic or other employer is assigned.
33|f85b5264-364d-548b-bd63-1732e9fa5dfa|S. M. Gordon|283|0|S M Gordon, S. M. Gordon; wartime military and professional lists|Initial-only names and search expansions lack sufficient wartime identifiers. Preserve both initials without proposing a full name or workplace.
34|12a69ac6-7c21-5d41-a4ea-433393daf33e|Susanne S. Gordon|283|0|Susanne, Suzanne and Susan Gordon; wartime professional and institutional searches|Wartime and institutional references do not support an independently dated role for the S-initial person. Alternate given names are search forms only.
35|df2954ad-c395-5681-8c1f-4804478bff12|Thoams L. Gordon|283|1|Thoams and Thomas L. Gordon; first lieutenant and service rosters; private field check|The original prints Thoams. Thomas is a search form, not a verified correction. Wartime results and much later military names did not resolve the original officer filing or document earlier work.
37|253056e5-0ff3-5eb7-a97c-c17c86703e34|William S. Gordon Jr.|283|0|William S. Gordon Jr., William Gordon; 1940s rosters and prior occupation|The suffix and S initial remain distinct from William I. Gordon. Later association and common-name roster leads did not substantiate the wartime filing or earlier employer.
38|d21b6794-6fd8-5c66-aa9c-e3dc800ed057|Wilma G. Gordon|283|0|Wilma Gordon; wartime regional newspaper and civil discovery|The same-name civil leads do not establish the G initial and an independently dated wartime identity. No employment or institution is attributed.
39|b1b9368f-60a7-567f-b70b-87864606a37a|Eileen M. Gore|284|0|Eileen Gore and Eileen M. Gore; WWII notices and occupational directories|Later civil and uninitialed name hits do not connect the M-initial filer to a dated earlier job. The neighboring Gore entries are distinct.
40|895f0c16-d0b6-5ce1-9052-a5d6e2037ca7|Frances E. Gore|284|0|Frances Gore and Frances E. Gore; period civil notices and directory leads|Directories and newspaper discovery did not produce a verifiable wartime bridge or a dated job for the E-initial filer. Other Gore biographies are not reused.
43|71108351-dae3-5041-898c-7e58a324106b|Raymond J. Gorgoni|284|1|Raymond Gorgoni; wartime technician grade and Army protected field and name check|The bulk file supplied no matching field or Raymond Gorgoni name lead. A separately initialed burial result does not identify the T-3 filing. The grade does not prove a civilian technical occupation.
44|f58ff116-549e-55f6-a299-0f10f9d888f3|George C. Gorham|284|1|George C. Gorham, George Congdon Gorham; historical and period service records|The nineteenth-century public figure and foreign war memorial namesakes do not establish this filing. Wartime leads did not yield a second identifier or named earlier job.
46|2e958e3c-212c-5278-9c09-24b845748605|Francis Gorman|284|0|Francis Gorman; 1930s labor roles, wartime reports and later professional directories|Labor, military, and later legal namesakes are not independently tied to the uninitialed filing. Do not assign their occupations or the trade union from an unqualified name match."""
LEADS = {
    10: "Foreign Service Journal appointment notice, Aug. 1937, physical PDF p. 58: https://afsa.org/sites/default/files/fsj-1937-08-august_0.pdf#page=58 ; "
        "FRUS 1940, vol. II, doc. 646: https://history.state.gov/historicaldocuments/frus1940v02/d646 ; "
        "Foreign Service Journal career notice, June 1971, physical PDF p. 58: https://afsa.org/sites/default/files/fsj-1971-06-june_0.pdf#page=58",
    11: "Foreign Service Journal, Sept. 1940: https://afsa.org/sites/default/files/fsj-1940-09-september_0.pdf",
    14: "Cemetery discovery only: https://www.interment.net/united-states/illinois/will-county/elwood/abraham-lincoln-national-cemetery/transcription/134.php?page=219",
    29: "Rutgers interview, a different or unconfirmed filing: https://oralhistory.rutgers.edu/explore/alphabetical-index/interviewees/30-interview-html-text/561-gordon-lawrence",
    30: "NEA jazz history: https://www.arts.gov/honors/jazz/lorraine-gordon ; contemporary theatre profile lead: https://www.newyorker.com/magazine/1941/03/29/the-old-max",
}
BULK = "Army bulk locator: NAID 1263923, locally verified ASNEF.FIN archive."
for n in (6, 7, 12, 13, 14, 20, 22, 26, 35, 43):
    LEADS[n] = " ".join(filter(None, (LEADS.get(n), BULK)))


def build_bundle():
    index = dict(official_sources()[0], key=P + "index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Boxes 282–284",
                 locator="Printed index p. 175", rights_notes="Protected fields withheld from public outputs.")
    sources = [index] + [dict(source(P + k, *args), access_date=DATE) for k, *args in (
        ("gore-testimony", "https://www.govinfo.gov/content/pkg/CHRG-92shrg83360O/pdf/CHRG-92shrg83360O.pdf#page=88",
         "Implied Consent, Warehouseman's Lien, and Government Public Utilities Reimbursement: Philip Larner Gore testimony",
         "Philip Larner Gore; U.S. Senate Committee on the District of Columbia", "U.S. Government Printing Office; GovInfo", "1972-08-15",
         "CHRG-92shrg83360O, physical PDF p. 88; prepared statement dated August 14, 1972", A),
        ("gore-princeton", "https://www.princeton.edu/~paw/archive_new/PAW02-03/05-1120/memorials.html",
         "Philip Larner Gore ’31", "The Class of 1931", "Princeton Alumni Weekly", "2002-11-20",
         "Memorials; Security Storage career and OSS lieutenant-colonel grade", B),
        ("gorin-princeton", "https://www.princeton.edu/~paw/archive_old/PAW99-00/04-1103/1103mem.html",
         "George Danforth Gorin ’33", "The Class of 1933", "Princeton Alumni Weekly", "1999-11-03",
         "Memorials; named insurance partnership after graduation and wartime OSS assignment", B),
        ("gorin-army", "https://arsof-history.org/articles/v2n3_det_101_page_1.html",
         "The Failures of Detachment 101 and its Evolution into a Combined Arms Team", "Troy J. Sacquety",
         "U.S. Army Special Operations Command History Office", None, "Veritas, vol. 2 no. 3; wartime financial-officer identification", A),
        ("gorin-thesis", "https://oaktrust.library.tamu.edu/server/api/core/bitstreams/b13e7264-3688-47ef-84eb-6cd0f833fb92/content#page=98",
         "The Organizational Evolution of OSS Detachment 101 in Burma, 1942–1945", "Troy James Sacquety", "Texas A&M University", "2008-05",
         "Physical PDF pp. 98–100; cites George D. Gorin's finance reports, RG 226, Entry 134, and pp. 225–226, Entry 190", C),
    )]
    orgs = [
        dict(key="security", canonical_name="Security Storage Company", historical_name="Security Storage Company",
             organization_type="moving and storage company", sector="business_and_industry", city="Washington",
             state_or_region="District of Columbia", country="United States",
             normalization_notes="Name as reported in Gore's testimony. No merger, parent, or successor inferred."),
        dict(key="dgs", canonical_name="Davis, Gorin and Spickard", historical_name="Davis, Gorin and Spickard",
             organization_type="insurance firm", sector="finance_and_banking", country="United States",
             normalization_notes="Name as printed in the Princeton memorial. Legal form and exact office location are not asserted."),
    ]
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(k, context=False, locator=None):
        return dict(source_key=P + k, locator_override=locator, support_type="context_only" if context else "supports")

    def add(pid, row, key, org, role, start, confidence, quality, basis, match, wording, evidence, timing, precision, citations, *, last=False):
        info = dict(key=P + key, person_id=pid, claim_confidence=confidence, source_quality=quality, publication_status="published")
        affiliations.append(dict(info, identity_confidence="high_confidence", role_title=role, organization_key=key,
                                 organization_name_as_found=org, relationship_type="employment", employer_name_status="named",
                                 start_date=start, last_civilian_pre_service=last, pre_oss_temporal_basis=basis, date_precision=precision, research_notes=timing))
        claims.append(dict(info, affiliation_key=P + key,
                           claim_type="last_civilian_pre_service" if last else "other_pre_oss_affiliation",
                           claim_text=wording, evidence_paraphrase=evidence, temporal_assessment=timing, identity_match_assessment=match,
                           match_notes=match, sources=[*citations, ref("index", True, f"Printed PDF p. 175 row {row}, Box 284")]))

    add(GORE, 41, "security", "Security Storage Company", "staff member; prewar title not specified", "1935", "confirmed", A,
        "strongly_date_bounded", GORE_MATCH,
        "Security Storage Company was Philip Larner Gore's last documented civilian employer before wartime military service.",
        "Gore's Senate statement names the firm, dates his hire to 1935 and specifies wartime military leave from that employment. Princeton independently dates his hire and describes his OSS service.",
        "The employment-to-military sequence is explicit. The exact leave date, first posting and assignment immediately preceding OSS are not established. His later presidency is not projected backward.",
        "Began in 1935; exact military leave date unspecified", [ref("gore-testimony"), ref("gore-princeton")], last=True)
    add(GORIN, 45, "dgs", "Davis, Gorin and Spickard", "partner in an insurance firm", None, "high", B,
        "documented_prewar", GORIN_MATCH,
        "Before his OSS service, George Danforth Gorin was an insurance partner at Davis, Gorin and Spickard.",
        "The Princeton Class of 1933 memorial places the partnership after his graduation and before its account of wartime OSS work. The Army study and cited wartime reports corroborate the OSS identity.",
        "The earlier civilian firm is documented but the appointment dates, last civilian employer before military entry, and immediate predecessor before OSS are not established.",
        "After Princeton graduation in 1933 and before his wartime OSS service; exact dates unknown",
        [ref("gorin-princeton"), ref("gorin-army", True), ref("gorin-thesis", True)])

    def record(row, pid, name, box, identity, status, note, query, count, reject=0, *, action=None, variant=None):
        action = action or f"Check Box {box} and an independent wartime identity record for earlier employment and the OSS entry sequence."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=note, research_status=status,
                            manual_review_required=identity != "high_confidence", archival_review_priority="high",
                            next_action=action, name_variants=variant))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 175/{row}: "{name}" with WWII OSS and earlier work; {query}.',
                             query_variant_type="exact_name_variant_archival_and_period_employment_review",
                             started_at=DATE + "T06:03:48-05:00", completed_at=DATE + "T06:08:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count + 1, candidate_sources_rejected=reject,
                             rejection_reasons=note if reject else None, research_notes=" ".join(filter(None, (note, LEADS.get(row)))),
                             next_action=action, attempt_number=1, research_agent_version="before-oss-b1085-page175-close-v1"))

    record(41, GORE, "Phillip L. Gore", 284, "high_confidence", "verified_employer_found", GORE_MATCH,
           "Philip Larner Gore, Princeton Class of 1931 memorial and Senate testimony with Security Storage military leave", 2,
           action="Check original Box 284 leave or appointment records for the prior posting and the date of OSS entry.", variant=["Philip Larner Gore"])
    record(45, GORIN, "George D. Gorin", 284, "high_confidence", "documented_prewar_employer_found", GORIN_MATCH,
           "George Danforth Gorin, Davis, Gorin and Spickard; Princeton memorial and dated Detachment 101 finance records", 3,
           action="Check Box 284 and the original appointment file for dates, initial military posting, and the link from insurance work to service.",
           variant=["George Danforth Gorin"])

    for line in UNRESOLVED.splitlines():
        row, pid, name, box, count, query, note = line.split("|")
        row, box = int(row), int(box)
        status = "requires_archival_review" if row in {1, 2, 3, 5, 21, 33, 34, 38, 39, 40} else "needs_identity_review"
        identity = "probable" if row in {10, 11, 14} else "ambiguous"
        reject = int(row in {1, 2, 6, 7, 9, 11, 12, 13, 18, 20, 22, 25, 26, 29, 30, 31, 32, 35, 37, 43, 44, 46})
        action = "Compare original Box 283 records with the 1941 Foreign Service retirement and later career evidence; require an OSS cross-reference before attaching the consul's appointments." if row == 10 else None
        record(row, pid, name, box, identity, status, note, query, int(count), reject, action=action)

    return dict(bundle_version="batch-1085-page175-close-v1", reviewer=REVIEWER, sources=sources, organizations=orgs,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
