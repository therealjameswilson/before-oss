"""Record evidence-led first reviews for 21 rows on printed page 248."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256, historical_entry_date
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1158-p248-first-"
OUT = ROOT / "research/evidence-page248-first_batch-1158_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1158_page248.csv"
REVIEWER = "Before OSS evidence review: page 248 institutional and Army evidence"
I, R, O = "needs_identity_review", "requires_archival_review", "occupation_only_found"
ARMY_ID = "28a26f92-78af-5a1a-9c09-a843eb5975b4"
GU_ID = "b9d4129e-c34a-5bf9-b43c-2452b39b0d53"
FIT = "https://ais.lib.fit.edu/repositories/2/resources/80"
EKU = "https://www.eku.edu/about/eku-history/"
MEMORIAL = "https://www.uswarmemorials.org/html/people_details.php?PeopleID=34825"
FSJ = "https://afsa.org/sites/default/files/fsj-1982-01-january_0.pdf#page=37"
ADST = "https://adst.org/OH%20TOCs/Kidd-Mary.pdf#page=10"
NISEI = "https://www.govinfo.gov/content/pkg/GOVPUB-D101-PURL-gpo73831/pdf/GOVPUB-D101-PURL-gpo73831.pdf#page=417"
ROUNDUP = "https://cbi-theater.com/roundup/roundup091345.html"
THAI = "https://assets.cambridge.org/97805218/36012/index/9780521836012_index.pdf"
KIL = "https://archives.newberry.org/repositories/2/archival_objects/35437"

# Name, Army given/surname counts (agreeing middle and total), query
# families, case-specific assessment, original-file action, status, identity.
CASES = {
    1: ("Tibor K Keszthelyi",1,1,"Tibor Karl Keszthelyi / Keszthelyi Tibor; Hungarian and American press and military records",
        "The unique initialized name and full nonshared field agree with the Army entry. The memorial biography independently gives the name, rank and OSS connection and reports an earlier unnamed newspaper affiliation.",
        "Request Box 402 for first OSS orders and the signed civilian history to identify the newspaper and the employer behind the office-clerk code.",O,"high_confidence"),
    4: ("Jerome P Keuper",1,1,"Jerome Penn Keuper / Jerome P. Keuper; Florida Tech archive, Eastern Kentucky institutional chronology, yearbook discovery",
        "Florida Tech’s repository holds the Jerome Penn Keuper Papers. Its biographical note explicitly connects the distinctive initialized name to Army and OSS service. The single Army name result is not needed to reconcile a short index field.",
        "Use Box 402 and the Keuper Papers (UA-JK014) for the exact transfer day, final Army unit and any employer between school and service.",R,"high_confidence"),
    6: ("James Kevetos",0,1,"James Kevetos / Kevetos; contemporary work and enlistment discovery",
        "The distinctive bare given name and surname and exact nonshared field agree; there is one given/surname Army entry. No source identified a plant or product.",
        "Read the civilian-work statement in Box 402 before attributing a trade, employer or manufacturing product.",O,"high_confidence"),
    9: ("Karim K Key",0,0,"Karim K. Key / Karim Key; historical name variants, Army and workplace discovery",
        "The exact nonshared field points to a substantively different Army name, and no Army entry matches the printed given and surname. Do not attach the Army occupation or expand the given name.",
        "Compare the signed name, field and any documented alternate spelling in Box 402 before attributing a career.",I,"conflicting"),
    12: ("Edward S Keyser",0,6,"Edward S. Keyser / Edward Keyser; major, Army registers and archive work discovery",
        "Five Army names disagree with S. and one omits the initial. The unnumbered major filing does not identify the branch, prior assignment or a namesake’s work.",
        "Check the commission branch, full S. and immediately previous assignment in Box 402.",I,"ambiguous"),
    13: ("Lynn G Keyser",1,1,"Lynn G. Keyser / Lynn Keyser; education, Arnold school alumni and World War II records",
        "The unique initialized name and full nonshared field agree. The historical Reserve layout supplies the date and civilian student category. Alumni references were not verified as the person's school on that date.",
        "Find the signed pre-enlistment educational statement and first OSS assignment in Box 402; no school is recorded by code.",O,"high_confidence"),
    14: ("Ian Khambanonda",0,0,"Ian Khambanonda / Ie-an and Khambanond as unverified search variants; Thai wartime history and education",
        "No literal Army given/surname entry. Different-initial authors and generalized wartime Thai references do not identify the indexed Ian or earlier work.",
        "Obtain the original Thai spelling and pre-OSS institution or office from Box 402 before connecting publication or education leads.",R,"unresolved"),
    15: ("Pow Kham-Ourai",0,0,"Pow Kham-Ourai / Kham Ourai / Khamurai search variants; Thai wartime history and institutional discovery",
        "The printed lieutenant and short Free Tra note are preserved as written. No Army name hit, and the note alone does not identify a previous unit, employer or a particular alternate spelling.",
        "Read the original national service and relationship to OSS in Box 402. Seek the signed Thai spelling and any previous assignment.",R,"unresolved"),
    17: ("Soontorn Khantalaksana",0,0,"Soontorn or Suntorn and Khantalaksana / Khantalakshana query aliases, Thai history and enrollment",
        "No literal Army name hit or attributable institutional record. Phonetic similarities and broad wartime bibliographies do not establish identity or work.",
        "Check original Thai spellings, home jurisdiction and a dated previous affiliation in Box 402.",R,"unresolved"),
    18: ("Charles R Khirallah",1,1,"Charles R. Khirallah / Charles Khirallah; New England historical newspapers, wartime employment and Army records",
        "The only given/surname Army entry agrees on R. and exact nonshared field. Later municipal records do not identify a wartime workplace or job.",
        "Find any employer name or department behind the broad nonprocess-manufacturing category and first OSS date in Box 402.",O,"high_confidence"),
    25: ("Coburn B Kidd",0,0,"Coburn B. Kidd; professional obituary, Georgetown and Archives employment discovery, ADST oral history",
        "The Foreign Service Journal obituary specifically identifies Coburn B. Kidd as an Army first lieutenant associated with OSS and verifies his Georgetown law degree. No exact Army field hit; the oral history is not used as the primary identity evidence.",
        "Read Box 403 and an original federal personnel register to date the Archives job. Check first Army and OSS orders before naming an exact immediate unit or employer.",R,"high_confidence"),
    27: ("William A Kidd",6,67,"William A. Kidd; WWII Army, official and contemporary employment discovery",
        "The full field agrees with one Army candidate, but six names agree on A. and four omit an initial. No independent archival context establishes the specific identity or civilian occupation.",
        "Get the full A., branch, first OSS assignment and civilian statement in Box 403 before assigning a coded occupation.",I,"probable"),
    29: ("J B Kiddie",0,0,"J. B. Kiddie, lieutenant; wartime period rosters; compare Jack B. without merging",
        "The lieutenant row has initials only. Nearby Jack B. may be related, but no original record expands J. or shows these are the same service filing.",
        "Compare the two original signed names, rank and cross-references in Box 403; preserve both print rows.",I,"ambiguous"),
    30: ("Jack B Kiddie",0,0,"Jack B. Kiddie / Jack Kiddie; wartime rosters and period press; separately compare J. B.",
        "No seven-digit padded hit and no Army given/surname record. The adjacent J. B. filing is a possible variant, not an independent identifier.",
        "Compare the original field, signatures and any cross-reference in Box 403 without expanding J. to Jack on current evidence.",I,"ambiguous"),
    32: ("Fumio Kido",0,1,"Fumio Kido; contemporary service newspaper, Center of Military History and early school/work discovery",
        "A wartime Army newspaper and the Army's official history name Fumio Kido in the same 1945 service context. The official volume identifies his OSS team, corroborating the distinctive index name. The files checked did not name a prior civilian employer or date his first OSS service.",
        "Check his Box 403 entry orders or the Military Intelligence Service Club of Northern California biographical file for a dated pre-OSS unit, school or civilian work.",R,"high_confidence"),
    35: ("Yoshihiro Kido",0,1,"Yoshihiro Kido; historical Japanese American press, work and Army discovery",
        "The sole exact given/surname result agrees on the nonshared protected field. It does not establish that other Kido names, initials or profiles are related.",
        "Seek the actual clerical role, workplace and first OSS date in Box 403. Do not select stenography rather than typing or assume a relationship to other Kido rows.",O,"high_confidence"),
    38: ("Joseph J Kielbowicz",1,2,"Joseph J. Kielbowicz / Joseph Kielbowicz; Army, period work and press",
        "The tagged seven-digit comparison gives no match. One of two literal Army names has J.; the other initial differs. Later same-surname material is not a workplace match.",
        "Check the full J., original field type and a dated unit or civilian statement in Box 403.",I,"ambiguous"),
    40: ("Albert M Kier",0,0,"Albert M. Kier / Albert Kier; indexed sergeant, military rosters and work discovery",
        "The eight-digit field does not match the pinned Army data and no same given/surname entry is present. This does not rule out service under another record or spelling.",
        "Verify the signed field, sergeant grade, branch and previous employer in Box 403.",I,"ambiguous"),
    42: ("John B Kiernan",2,42,"John B. Kiernan / John Kiernan; wartime archives and dated work discovery",
        "The seven-digit padded test has no result. Two of 42 Army names agree on B.; three lack an initial. The name cannot select a career.",
        "Compare a dated earlier unit and full B. from Box 403 before linking to a work or service record.",I,"ambiguous"),
    44: ("Alexander M Kiewlen",1,1,"Alexander M. Kiewlen / Alexander Kiewlen; historical trade, press and Army discovery",
        "The unique initialized Army name and exact nonshared field agree. No separately named worksite was found.",
        "Read the prior employment and first OSS orders in Box 403; the category does not identify a factory or a particular machine-shop trade.",O,"high_confidence"),
    46: ("Jonathan Kilbourn",0,1,"Jonathan Kilbourn; wartime archive and journalism discovery; later Field Enterprises finding-aid pointer",
        "The unnumbered index has one bare Army name candidate. A Newberry folder pointer is from 1955–1957, not an inspected or pre-OSS employment record.",
        "Check the full name and former occupation in Box 403 before trying a historical masthead or making any publishing affiliation.",I,"ambiguous"),
}

ROLES = {
    1: ("111142","105",171,"General office clerk","unknown"),
    6: ("050343","513",174,"Manufacture of miscellaneous products","unknown"),
    13: ("050942","992",304,"Student","student"),
    18: ("080343","965",174,"Nonprocess manufacturing work, not elsewhere classified","unknown"),
    35: ("170844","137",171,"Stenographer or typist","unknown"),
    44: ("180143","678",177,"Machine shop or related work, not elsewhere classified","unknown"),
}
NO_HIT = {25:"exact_eight_digit",30:"seven_digit_zero_padded_lead",32:"seven_digit_zero_padded_lead",
          38:"seven_digit_zero_padded_lead",40:"exact_eight_digit",42:"seven_digit_zero_padded_lead"}
OTHER_CONTEXT = {1:["memorial"],4:["fit","eku"],14:["thai"],15:["thai"],17:["thai"],25:["fsj","adst"],32:["nisei","roundup"]}


def build(db, comparison, census, started, completed):
    expected = (ARMY_BULK_SHA256, ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"], comparison["source_records_scanned"]) != expected or (
        census["payload_sha256"], census["army_records_audited"]) != expected or census["source_page"] != 248:
        raise ValueError("Use the pinned page 248 comparisons and corrected name census.")
    rows = {r["row"]:r for r in comparison["rows"] if r["page"] == 248}
    if set(rows) != set(ROLES)|set(NO_HIT)|{9,27}:
        raise ValueError("The protected comparison cohort changed.")
    index, army, tech, codes = official()
    docs = [
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=248",locator="Printed p. 248, Boxes 402–403"),
        dict(army,key=P+"army",locator="Pinned official civilian occupation and Army entry fields; no protected fields reproduced"),
        dict(tech,key=P+"tech",locator="PDF images 44–46, date, Reserve layout, civilian occupation positions"),
        dict(codes,key=P+"codebook",locator="PDF images 171, 174, 177 and 304, period Army occupational codes"),
        source(P+"fit",FIT,"Jerome P. Keuper Papers",None,"Harry P. Weber University Archives, Florida Institute of Technology",None,
               "UA-JK014, biographical note, Army transfer and prior education",B),
        source(P+"eku",EKU,"History of EKU & Its Leadership",None,"Eastern Kentucky University",None,"Chronology, 1930 and 1948 historical names",B),
        source(P+"memorial",MEMORIAL,"Tibor Karl Keszthelyi",None,"American War Memorials Overseas",None,
               "Biographical paragraphs before the separate award transcription; protected information not republished",C),
        source(P+"fsj",FSJ,"Obituary: Coburn B. Kidd",None,"Foreign Service Journal","1982-01",
               "PDF image 37, Obituaries, education, bar admission and WWII Army/OSS identity",C),
        source(P+"adst",ADST,"Foreign Affairs Oral History Project: Mary Horak Kidd",None,"Association for Diplomatic Studies and Training",None,
               "PDF image 10, discussion of Coburn Kidd’s earlier work and uncertain sequence",B),
        source(P+"nisei",NISEI,"Nisei Linguists: Japanese Americans in the Military Intelligence Service During World War II",
               "James C. McNaughton","U.S. Army Center of Military History","2006","Printed pp. 399–400; confirms indexed person’s wartime service, not a prior job",A),
        source(P+"roundup",ROUNDUP,"IBT Roundup, September 13, 1945",None,"India-Burma Theater service newspaper","1945-09-13",
               "Article naming Fumio Kido, corroborates wartime identity only",C),
        source(P+"thai",THAI,"Thailand’s Secret War: Index","E. Bruce Reynolds","Cambridge University Press",None,
               "Inspected as a variant-name finding tool; not employment evidence",C),
    ]
    orgs = [dict(key=P+"ekuorg",canonical_name="Eastern Kentucky State Teachers College",historical_name="Eastern Kentucky State Teachers College",
                 organization_type="teachers college",sector="academia_and_research",city="Richmond",state_or_region="Kentucky",country="United States",
                 active_dates="1930–1948 under this name",
                 normalization_notes="Eastern Kentucky University's official history dates the Teachers College name to 1930–1948. The Keuper finding aid shortens it.")]
    fields = ("organization_id","canonical_name","historical_name","aliases_json","organization_type",
              "sector","city","state_or_region","country","active_dates","normalization_notes")
    for tag, org_id in (("usarmy",ARMY_ID),("georgetown",GU_ID)):
        values, = db.execute(f"SELECT {','.join(fields)} FROM organizations WHERE organization_id=?",(org_id,)).fetchall()
        org = dict(zip(fields,values))
        org["aliases"] = json.loads(org.pop("aliases_json"))
        orgs.append(dict(key=P+tag,**org))
    affiliations, claims, updates, attempts, decisions = [], [], [], [], []
    links = {d["key"]:d["stable_url"] for d in docs}
    for number, (name, initial, total, query, identity, action, status, confidence) in CASES.items():
        src,pid,display,box,prior,dup = db.execute("""
            SELECT r.source_record_id,p.person_id,p.display_name,r.box_number,p.research_status,p.possible_duplicate_group
            FROM source_records r JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
            WHERE r.source_page=248 AND r.source_row_number=?
        """,(number,)).fetchone()
        name_counts = census["counts_by_printed_row"][str(number)]
        if (display,box,prior,dup,name_counts.get("middle_agrees",0),sum(name_counts.values())) != (
            name,402 if number<=18 else 403,"not_started",
            "p248-j-jack-b-kiddie-b617" if number in (29,30) else None,initial,total
        ):
            raise ValueError(f"Indexed name, group or census changed on page 248 row {number}.")
        item = rows.get(number)
        if item and (item["person_id"],item["source_record_id"],item["shared_identifier"]) != (pid,src,False):
            raise ValueError(f"Protected comparison changed on row {number}.")
        if number in NO_HIT and (item["comparison_basis"]!=NO_HIT[number] or item["matches"]):
            raise ValueError(f"Expected no exact or bounded padded lead on row {number}.")
        if number in ROLES or number in (9,27):
            hit,=item["matches"]
            if (item["comparison_basis"],hit["name_alignment"],hit["name_conflict_class"],hit["private_card_context"]["layout"]) != (
                "exact_eight_digit","name_conflict" if number==9 else "name_agrees",
                "substantive_name_difference" if number==9 else "not_a_name_conflict",
                "enlisted_reserve_corps" if number==13 else "enlistment"
            ):
                raise ValueError(f"Expected a matching layout and an adjudicated name on row {number}.")
            cid,=db.execute("""
                SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
                AND json_extract(evidence_json,'$.source_record_id')=?
                AND json_extract(evidence_json,'$.bulk_record_ordinal')=?
                AND match_assessment='unreviewed'
            """,(pid,src,hit["record_ordinal"])).fetchone()
            decisions.append((cid,"conflicting" if number==9 else "probable" if number==27 else "accepted",identity))

        def add(tag, title, relation, precision, timing_category, grade, quality, text, timing, supporting,
                *, org=None, as_found=None, start=None, end=None, immediate=False, claim_type="other_pre_oss_affiliation"):
            key = P+f"{number}-"+tag
            publication = "published" if grade=="high" else "publish_qualified"
            affiliations.append(dict(key=key,person_id=pid,organization_key=P+org if org else None,
                organization_name_as_found=as_found,role_title=title,occupation=title,relationship_type=relation,
                start_date=start,end_date=end,date_precision=precision,pre_oss_temporal_basis=timing_category,
                immediate_pre_oss=immediate, identity_confidence=confidence,claim_confidence=grade,source_quality=quality,
                publication_status=publication,research_notes=timing))
            claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_type=claim_type,
                claim_text=text,evidence_paraphrase=text,identity_match_assessment=identity,match_notes=identity,
                temporal_assessment=timing,claim_confidence=grade,source_quality=quality,publication_status=publication,
                sources=[dict(source_key=P+"index",support_type="context_only",locator_override=f"Printed p. 248, row {number}, Box {box}")] +
                    [dict(source_key=P+t,**extra) for t,extra in supporting]))

        if number in ROLES:
            raw,code,image,title,relation = ROLES[number]
            if (hit["army_entry_date_code"],hit["civilian_occupation_code"])!=(raw,code):
                raise ValueError(f"Date or occupational code changed for row {number}.")
            day=historical_entry_date(raw)
            layout="Army Reserve entry" if number==13 else "Army entry"
            historical = "The record postdates OSS formation; the first individual OSS date is not established. The code gives no workplace or duration."
            add("category",title,relation,f"Recorded {day}; duration unknown","temporal_relation_uncertain","medium",A,
                f"The {layout} dated {day} records the civilian category: {title.lower()}.",historical,
                [("army",dict(locator_override=f"Dated {layout}, {day}")),("tech",dict(support_type="context_only")),
                 ("codebook",dict(locator_override=f"PDF image {image}, category {code[0]}-{code[1:]}"))],claim_type="occupation")
        if number==1:
            add("correspondent","Newspaper correspondent","employment","After 1939 arrival and before November 1942 enlistment, per biography",
                "documented_prewar","medium",C,"The memorial biography describes work as a correspondent for an unnamed Hungarian newspaper.",
                "The biography places correspondence work before Army enlistment. The newspaper title and exact employment dates are not supplied; the Army office-clerk code is a separate observation.",
                [("memorial",{})])
        if number==4:
            add("army","U.S. Army service","military_assignment","Joined in 1941; transfer date not given",
                "explicit_immediate","high",B,"Florida Tech’s finding aid places Army service immediately before transfer to OSS.",
                "The archival biography gives the direct transfer and describes earlier work in field artillery, motor transport and communications. It does not identify the final unit or its dates.",
                [("fit",{})],org="usarmy",as_found="Army",start="1941",immediate=True,claim_type="immediate_pre_oss_affiliation")
            add("school","Student","student","Attended through 1941; first year not specified","documented_prewar","high",B,
                "Keuper attended Eastern Kentucky State Teachers College before joining the Army in 1941.",
                "The archive says he attended until joining the Army. EKU’s official history supplies ‘Teachers’ in the institution’s 1941 name; this is education, not employment.",
                [("fit",{}),("eku",dict(support_type="context_only"))],org="ekuorg",as_found="Eastern Kentucky State College",end="1941")
        if number==25:
            add("school","Law student","student","Law degree before 1939 Washington, D.C., bar admission","documented_prewar","high",C,
                "Coburn B. Kidd earned a law degree at Georgetown University before admission to the Washington, D.C., bar in 1939.",
                "The obituary places his Georgetown degree before the 1939 bar admission. The date bounds education; it does not establish a law firm or an appointment.",
                [("fsj",{}),("adst",{})],org="georgetown",as_found="Georgetown University")
            add("army","United States Army service","military_assignment","Wartime prior service recalled; exact transfer date unknown",
                "probable_immediate","medium",C,"The oral history recalls an Army call-up before Kidd’s wartime OSS service; the obituary confirms Army and OSS service.",
                "The Army-to-OSS sequence is supported, but neither source establishes Kidd’s last non-OSS Army unit or the exact transfer date. The reported Archives employment is not securely dated.",
                [("adst",{}),("fsj",{})],org="usarmy",as_found="Army")
        context = OTHER_CONTEXT.get(number,[])
        note = identity
        if number==25:
            note += " The interview mentions work at the Archives and on Wall Street, but explicitly cautions about sequence. No institutional employer claim was admitted."
        if context:
            note += " Inspected context: "+"; ".join(links[P+k] for k in context)+"."
        if number==46:
            note += f" Finding-aid pointer only, item not inspected: {KIL}."
        updates.append(dict(person_id=pid,identity_status=confidence,identity_evidence=identity,research_status=status,
                            manual_review_required=True,archival_review_priority="medium" if confidence=="high_confidence" else "high",next_action=action))
        attempts.append(dict(key=P+f"attempt-{number}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=started,completed_at=completed,query_text=f"Printed p. 248/{number}, Box {box}: {query}; pinned Army comparison as applicable.",
            query_variant_type="rank_field_institution_and_dated_research",outcome="source_reviewed",
            sources_reviewed=(4 if number in ROLES else 2)+len(context),research_notes=note,
            rejection_reasons="No reliable named pre-OSS employer added; dated occupation, education and prior military assignment are separate.",
            next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(d,access_date=DATE) for d in docs],
                organizations=orgs,affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts),decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census"):
        parser.add_argument("--"+option,required=True,type=Path)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,reason,REVIEWER,bundle["bundle_version"]) for cid,decision,reason in decisions)
