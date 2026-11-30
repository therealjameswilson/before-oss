"""Save the final 17 individual first reviews on printed page 242."""
import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE
from scripts.generate_batch1152_page242_katz import REVIEWER

P = "b1152-p242-close-"
OUT = ROOT / "research/evidence-page242-closing_batch-1152_2026-11-30.json"
R, I = "requires_archival_review", "needs_identity_review"
U, M, Q = "unresolved", "ambiguous", "probable"
INV, NAM = "exact_eight_digit", "seven_digit_zero_padded_lead"
KATZSON = "b1367b83-39c7-532a-b7ae-a9c408ca5bec"
SIDNEY = "96857072-b8bf-5b45-a54d-902b09914f66"
# Index row, filed name, length of protected field, Army census
# (compatible initial, different, omitted, total when none printed).
CASES = {
    1: ("Margaret J Kasley",0,(0,0,0,0),U,R,
        "Margaret J. Kasley, Margaret Kasley, Marguerite as a discovery variant; government and wartime occupation",
        "No compatible Army name entry. A West Virginia historical roster has a Margaret with a different middle initial. A surname mention in local papers and the unnumbered index entry do not establish identity, workplace, or a date.",
        "Find the full signed name, any documented alternate surname and recruitment locale in the Box 392 file.",("wvu",)),
    2: ("Stanley F Kasper",6,(2,5,1,0),M,I,
        "Stanley F. Kasper, Stanley Kasper; Army war rosters, local wartime press and 1940s occupation",
        "The printed six-digit field did not qualify for an eight-digit comparison and is not repaired. Two Army entries agree on F. and have different reported birth years; five carry another initial and one has none. Wartime press contains same-name references without the required independent bridge.",
        "Check the original field and signed identification in Box 392 before assigning a service branch or the civilian history of either Army candidate.",()),
    3: ("Edward P Kast",0,(0,2,0,0),U,R,
        "Edward P. Kast and Edward Kast, compared separately with Edward R. and Edward R. Jr.; Army rosters and wartime employer",
        "The Army name census found two Edwards with other initials and none with P. The 1943 Dartmouth directory explicitly names Edward R. Kast Jr.; it does not identify the person with P. in the adjacent index row.",
        "Pull the distinct P. folder and verify the full middle name and any civilian or military assignment before the first OSS date.",("dartmouth",)),
    4: ("Edward R Kast",7,(0,2,0,0),M,I,
        "Edward R. Kast without suffix; Dartmouth cadet as a separate case; Dexter Folder patent, inventor context and wartime records",
        "The seven-digit exploratory comparison has no hit and the two Army names have other initials. Dexter Folder appears as assignee on an earlier same-name patent; the patent does not establish employment or link its inventor to this unsuffixed OSS filing. The Junior filing has separate evidence.",
        "Compare the unsuffixed and Junior folders without merging; verify the original protected field and any civilian work against a signed statement.",("dartmouth","dexter")),
    7: ("Tsutomu Kataoka",0,(0,0,0,0),M,I,
        "Tsutomu Kataoka and Tom Kataoka; Densho wartime newspapers, namesake veteran and court reference",
        "The 1942 Pacemaker and 1943 Outpost print the name in community records; the latter records a PTA office, not paid employment. A later same-name veteran notice does not tie the community records or that veteran to the unnumbered OSS row. An occupation cannot be carried across sources on name alone.",
        "Compare the original signed name, date and locale in Box 393; only then match community or service records to this filer.",("pacemaker","outpost","fresno")),
    13: ("William Kato",0,(0,0,0,3),M,I,
        "William Kato and Kato William as a search form; official records, wartime archives and civilian employment",
        "The Army name census found three same-name entries. No initial, identifier, or locale is printed in the OSS row. A wartime work reference for a same-name individual lacks a usable independent bridge.",
        "Obtain the signed name and original recruiting location, then check a dated work or appointment record without assuming all William Katos are one person.",()),
    14: ("Stephen Katoris",8,(0,0,0,0),U,R,
        "Stephen Katoris; Steven and Stephanos search variants; military, Greek-group, census and occupation discovery",
        "The printed field produced no exact Army result, and the pinned name census found no exact given/surname. Searches under alternate given-name forms did not establish a dated military or civilian identity; the variant spellings are not entered as aliases.",
        "Read Box 393's original name and field. Look for an individual duty record or prior employment declaration, not a group-level association.",()),
    27: ("Julius Katz",8,(0,0,0,16),M,I,
        "Julius Katz and separately Julius Louis Katz; Army field comparison, State Department biography and ADST wartime chronology",
        "The exact field produced no Army result; 16 Army entries share the name. The named diplomat's oral-history introduction documents wartime Army service, not an OSS posting or a match to this field. Neither his later agency nor a namesake's occupation is adopted.",
        "Verify the signed field and a second independent identifier in Box 393; separate the Army, OSS and postwar department histories.",("state","adst")),
    28: ("Kenneth A Katz",0,(0,2,2,0),U,R,
        "Kenneth A. Katz, Kenneth Katz, A. Kenneth Katz as search only; Army, wartime government and employment discovery",
        "The pinned Army comparison by name has two other initials and two absent initials, none with A. Available exact-name discovery did not identify a dated employment record connected to the OSS filing.",
        "Obtain a signed expansion of the first and middle names, branch or location in Box 393 before attributing work.",()),
    29: ("Lester J Katz",0,(1,4,1,0),M,I,
        "Lester J. Katz, Lester Katz; Army candidates, wartime press/draft discovery and archival occupational queries",
        "One Army name has J., four have other initials, and one lacks an initial. Nothing in the unnumbered OSS row ties it to the J. entry. A postwar licensing record bearing the same initialized name does not establish a wartime profession.",
        "Compare the signed middle name and place or branch in Box 393 before adopting a named person or a draft-record occupation.",("nj")),
    34: ("Seymour M Katzson",0,(0,0,0,0),Q,I,
        "Seymour M. Katzson and Seymour Katzson; wartime radio service, Denver trade histories and the firm's historical name",
        "Two trade publications describe the same distinctive initialized name and document a Denver business career interrupted by wartime service. The Box 394 entry has neither a grade nor a corroborating field; no separate appointment record establishes the link. This is a qualified employer lead only.",
        "Check the signed chronology and duty orders in Box 394 against the Denver work dates and reported wartime radio role.",("clothesline","drycleaner","anniversary")),
    35: ("Charles B Kauffman",0,(1,22,0,0),M,I,
        "Charles B. Kauffman; Charles B. Kaufmann and Kaufman as distinct search spellings; Army and period directories",
        "One Army entry agrees on the initial and double-f spelling; 22 first-and-last names have other initials. The second, differently spelled OSS index row has its own unresolved field conflict. A historical candidate found by name does not connect either original filing to an employer.",
        "Check both original folders separately for signed spelling, independent identity evidence and work dates.",()),
    38: ("Theodore A Kauffman",0,(0,3,0,0),M,I,
        "Theodore A. Kauffman, Ted A. Kauffman, and Theodore A. Kaufman as distinct forms; wartime institution and Army comparison",
        "The double-f name census has three differently initialed entries, none with A. The neighboring single-f A. index entry has separate candidate evidence; nothing links it to this filing. An unverified student category is not assigned.",
        "Read the original signatures, recruitment locale, and independent military fields in the two folders before considering any merge.",()),
    39: ("Sidney Kaufman",0,(0,0,0,26),Q,I,
        "Sidney Kaufman and Sid Kaufman; declassified 1943 employment reference, NYU and Abraham Lincoln Brigade archives",
        "A released memorandum names a Sidney Kaufman employed by OSS in 1943. The NYU and brigade archives document a same-name prewar merchant seaman, but the memo gives no independent bridge to that career. With 26 Army same-name entries and an unnumbered index filing, the civilian career is not attached.",
        "Pull Box 394 first; compare the signed name and biographical details against the dated ALBA.058 career records before adopting the merchant-seaman identity.",("weisberg","nyu","alba")),
    41: ("Theodore N Kaufman",8,(1,6,5,0),Q,I,
        "Theodore N. Kaufman and Theodore Kaufman; distinguish A. and variants; wartime publication and Army chronology",
        "The printed field had no exact Army hit. The only Army entry with N. has seven of eight positions in agreement; the name census also finds six different initials and five missing initials. The near-match is a diagnostic, not a corrected service number or proof of the writer's identity.",
        "Check the original signed field in Box 394 and corroborate the private Army lead with duty and occupation forms. Do not transfer a biography or edit the original field.",()),
    44: ("William F Kaufmann",0,(1,12,0,0),M,I,
        "William F. Kaufmann, William F. Kaufmannn and single-n Kaufman as distinct discovery forms; Army and wartime rosters",
        "The Army name census found one F. with this spelling and twelve other initials. The nearby triple-n index entry has its own unresolved short field; neither closeness nor the Army name alone establishes a merge. The inspected unit roster lists a William N., not F.",
        "Inspect the two original folders separately and compare their signed first and middle names with independent identifiers.",("marauders",)),
    45: ("William F Kaufmannn",7,(0,0,0,0),M,I,
        "William F. Kaufmannn as printed, and William F. Kaufmann as a separate search spelling; Army and wartime staffing",
        "Visual review confirms the printed triple-n spelling. Adding a leading zero for an exploratory comparison produced no hit. Neither the exact Army name scan nor a source in the broader searches corroborates identity with the adjacent double-n row.",
        "Verify the handwritten name and unmodified protected field in the original Box 394 file and keep the adjacent two profiles separate.",()),
}
PUBLIC_NOTES = {
    4: "The short field yielded no Army result and the Army names have different initials. No earlier career has been independently tied to this unsuffixed filing.",
    7: "Wartime records contain the same name, but no independent identifier ties one individual to the unnumbered OSS entry.",
    27: "The exact field yielded no Army result. Many same-name Army entries remain distinct and none can yet be linked to this OSS filing.",
    29: "The Army census includes one compatible initialized name, but no independent field ties it to the OSS filing.",
    39: "A released memorandum names a Sidney Kaufman as employed by OSS in 1943, but it lacks the corroboration needed to link an earlier career to this filing.",
    41: "The original indexed field did not give an exact Army match. A similar Army entry is unresolved; neither the indexed field nor the career is changed.",
}
PUBLIC_ACTIONS = {
    39: "Check the original Box 394 file for a signed name and independent biographical details before attaching earlier work.",
}


def validate_scope(db, comparison, census):
    if (comparison["payload_sha256"], comparison["source_records_scanned"], census["payload_sha256"],
        census["army_records_audited"], census["source_page"]) != (
            ARMY_BULK_SHA256, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, ARMY_BULK_RECORDS, 242):
        raise ValueError("Use the pinned Army corpus and page 242 census")
    actual = db.execute("""
        SELECT r.source_row_number,r.box_number,p.person_id,p.display_name,
               LENGTH(COALESCE(r.serial_number_normalized,''))
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE r.source_page=242 AND p.research_status='not_started' AND p.research_attempt_number=0
        ORDER BY r.source_row_number
    """).fetchall()
    if {r for r, *_ in actual} != set(CASES) or len(actual) != len(CASES):
        raise ValueError("Check the complete remainder of the printed page before importing")
    cn = ("middle_agrees","middle_differs","middle_absent","middle_not_required")
    side = {x["row"]: x for x in comparison["rows"] if x["page"]==242}
    for r,box,pid,name,field_len in actual:
        expected,length,cens,*_ = CASES[r]
        if (name,field_len,box,tuple(census["counts_by_printed_row"][str(r)].get(k,0) for k in cn)) != (
            expected,length,392 if r<3 else 393 if r<34 else 394,cens):
            raise ValueError(f"Wrong scope, original spelling, or name census for row {r}")
        if r in {4,14,27,41,45}:
            s=side[r]
            if (s["person_id"],s["matches"],s["comparison_basis"]) != (pid,[],NAM if field_len==7 else INV):
                raise ValueError(f"Comparison for row {r} has changed")
    return {r:(pid,box) for r,box,pid,_,_ in actual}


def catalog():
    index,army,_,_ = official()
    docs = [
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=242",locator="Printed p. 242; per-row locators",
             archival_identifier="RG 226, Entry A1-224, Boxes 392–394",rights_notes="No protected fields reproduced."),
        dict(army,key=P+"army",locator="Pinned merged Army bulk file; exact-field or separate name census, as stated per row"),
    ]
    def add(key,*a,**kw):
        docs.append(dict(source(P+key,*a),**kw))
    add("wvu","https://printedephemera.lib.wvu.edu/pdf/P1030.pdf","Historical printed ephemera P1030",None,
        "West Virginia University Libraries",None,"K surname roster; Margaret with different middle initial",B)
    add("dartmouth","https://archive.dartmouthalumnimagazine.com/article/1943/8/1/dartmouth-war-directory",
        "Dartmouth War Directory","Dartmouth Alumni Magazine","Dartmouth College","1943-08","Class of 1943, Edward R. Kast Jr. entry",B)
    add("dexter","https://patents.google.com/patent/US2201539A/en","Sheet feeding apparatus, US2201539A",
        "Edward R. Kast","United States Patent Office","1940-05-21","Inventor and assignee record; not an OSS identity match or payroll record",A)
    add("pacemaker","https://downloads.densho.org/ddr-densho-146/ddr-densho-146-14-mezzanine-9bbde62de1.pdf",
        "Pacemaker","Pacemaker staff","Densho Digital Repository","1942-06-03","Printed p. 3, District VII, Section 45",C)
    add("outpost","https://downloads.densho.org/ddr-densho-143/ddr-densho-143-55-mezzanine-a53d8d9480.pdf",
        "Outpost","Outpost staff","Densho Digital Repository","1943-04-24","Printed p. 3, elementary PTA notice; not proof of employment or an OSS bridge",C)
    add("fresno","https://www.legacy.com/us/obituaries/fresnobee/name/tsutomu-kataoka-obituary?id=14820814",
        "Tsutomu Kataoka obituary",None,"The Fresno Bee","2003-08","Named veteran; disambiguation only",C)
    add("state","https://history.state.gov/departmenthistory/people/katz-julius-louis",
        "Julius Louis Katz (1925–2000)",None,"U.S. Department of State",None,"Postwar appointment record; not an OSS match",A)
    add("adst","https://www.adst.org/Readers/Canada.pdf","Canada Country Reader","Association for Diplomatic Studies and Training",
        "Association for Diplomatic Studies and Training",None,"Julius L. Katz introduction and 1995 interview; wartime Army context only",B)
    add("nj","https://www.njconsumeraffairs.gov/arch/Agendas/arcage_051216.pdf","Agenda of the New Jersey State Board of Architects",
        "New Jersey State Board of Architects","New Jersey Division of Consumer Affairs","2016-05-12","Roster entry, Lester J. Katz; later name only",A)
    add("clothesline","https://www.nationalclothesline.com/PDFs/1905NCL.pdf","Seymour Katzson: 80 years of service to drycleaners",None,
        "National Clothesline","2019-05","Printed p. 14, founding in 1935, joins firm in 1937 and leaves for wartime service",C)
    add("drycleaner","https://americandrycleaner.com/articles/memoriam-seymour-m-katzson-katzson-brothers",
        "In Memoriam: Seymour M. Katzson, Katzson Brothers",None,"American Drycleaner","2019-04-05",
        "Profile chronology, Denver Tailor Supply and reported wartime service",C)
    add("anniversary","https://americandrycleaner.com/articles/distributor-katzson-brothers-celebrates-80th-anniversary-1",
        "Distributor Katzson Brothers Celebrates 80th Anniversary",None,"American Drycleaner","2015",
        "Opening business history, 1935 founding, Seymour joins in 1937 and leaves for wartime service",C)
    add("weisberg","https://www.archives.gov/files/research/rfk/releases/2025/0612/00440177_security_file_weisberg_h_104-10305-10002.pdf",
        "Weisberg Extracts: January 11, 1968 memorandum","Central Intelligence Agency","National Archives","1968-01-11",
        "January 11, 1968 memorandum; parenthetical 1943 OSS employment reference only",A,
        archival_identifier="JFK record number 104-10305-10002")
    add("nyu","https://findingaids.library.nyu.edu/tamwag/alba_058/","Sidney Kaufman Papers, ALBA.058","Sidney Kaufman",
        "NYU Tamiment Library and Robert F. Wagner Labor Archives",None,"Biographical note and collection scope; namesake career not attributed",B)
    add("alba","https://alba-valb.org/volunteers/sidney-kaufman/","Kaufman, Sidney","Abraham Lincoln Brigade Archives",
        "Abraham Lincoln Brigade Archives",None,"Biographical entry, merchant seaman; not independently linked to the OSS employment memo",B)
    add("marauders","https://merrillsmarauderspd.org/passing.htm","Merrill's Marauders: Pass in Review",None,
        "Merrill's Marauders memorial roster",None,"Kaufmann profile with different middle initial; disambiguation only","D_correlative_or_secondary")
    return [dict(d,access_date=DATE) for d in docs]


def build(links):
    updates,attempts=[],[]
    for row,(name,_,_,identity,status,query,note,action,refs) in CASES.items():
        pid,box=links[row]
        updates.append(dict(person_id=pid,identity_status=identity,identity_evidence=PUBLIC_NOTES.get(row,note),manual_review_required=True,
                            research_status=status,archival_review_priority="high",
                            next_action=PUBLIC_ACTIONS.get(row,f"Box {box}: {action}")))
        inspected=("index","army",*refs)
        attempts.append(dict(key=P+f"review-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T12:12:00-05:00",completed_at=DATE+"T12:16:40-05:00",
                             query_text=f"Printed p. 242/{row}, Box {box}; {query}; public Catalog/Reading Room discovery and pinned Army census.",
                             query_variant_type="individual_archival_or_period_source_review",outcome="source_reviewed",
                             sources_reviewed=len(inspected),research_notes=note+" Reviewed source keys: "+", ".join(P+k for k in inspected)+".",
                             rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
    org=P+"denver-tailor"
    organizations=[dict(key=org,canonical_name="Denver Tailor Supply",historical_name="Denver Tailor Supply",
                        organization_type="trade supply distributor",sector="business_and_industry",
                        city="Denver",state_or_region="Colorado",country="United States",active_dates="Founded 1935",
                        normalization_notes="The trade accounts trace the later Katzson Brothers business to Denver Tailor Supply. Keep the historical name; the exact date of legal renaming is not established.")]
    aff=P+"katzson-earlier"
    time=("The trade history and obituary place Seymour's involvement by 1937 and before wartime departure. "
          "They disagree on the founding description; no ownership or formal payroll terms are inferred. His exact military or OSS entry date is not secured.")
    affiliation=dict(key=aff,person_id=KATZSON,organization_key=org,organization_name_as_found="Denver Tailor Supply",
                     role_title="Worked in the tailoring-supply business",relationship_type="employment",employer_name_status="named",
                     start_date="1937",date_precision="Trade histories put joining in 1937; exact end date unavailable",
                     pre_oss_temporal_basis="documented_prewar",identity_confidence=Q,claim_confidence="medium",
                     publication_status="publish_qualified",source_quality=C,research_notes=time)
    def claim(row,tag,kind,msg,timing,quality,refs,linked=None):
        pid,box=links[row]
        return dict(key=P+tag+"-claim",person_id=pid,affiliation_key=linked,claim_type=kind,claim_text=msg,evidence_paraphrase=msg,
                    identity_match_assessment=PUBLIC_NOTES.get(row,CASES[row][5]),match_notes=PUBLIC_NOTES.get(row,CASES[row][5]),
                    temporal_assessment=timing,source_quality=quality,
                    claim_confidence="medium",publication_status="publish_qualified",
                    sources=[dict(source_key=P+"index",support_type="context_only",locator_override=f"Printed p. 242/{row}, Box {box}"),
                             *[dict(source_key=P+s,support_type="supports") for s in refs]])
    claims=[
        claim(34,"katzson-job","other_pre_oss_affiliation","A probable match for Seymour M. Katzson worked at Denver Tailor Supply before military service.",
              time,C,("clothesline","drycleaner","anniversary"),aff),
        claim(39,"sidney-oss","identity","A declassified memorandum names a Sidney Kaufman as employed by OSS in 1943.",
              "The government retrospective identifies wartime employment only. It does not provide an exact start or establish an earlier affiliation.",
              A,("weisberg",)),
    ]
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=catalog(),organizations=organizations,
                affiliations=[affiliation],claims=claims,person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--comparison",type=Path,required=True)
    parser.add_argument("--name-census",type=Path,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        links=validate_scope(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()))
    bundle=build(links)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
