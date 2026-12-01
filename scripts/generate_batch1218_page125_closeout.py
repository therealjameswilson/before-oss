"""Record the remaining individual source reviews on page 125."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1218-p125-closeout-"
DATE = "2026-12-01"
OUT = ROOT / "research/evidence-page125-closeout_batch-1218_2026-12-01.json"
I, R = "needs_identity_review", "requires_archival_review"
PRESS = {1,13,23,27,43}
CENSUS = {
    1:(0,0,0),2:(0,0,0),4:(0,0,0),5:(0,0,0),6:(3,0,0),8:(0,0,0),9:(1,0,0),11:(0,0,0),12:(1,0,0),
    13:(2,1,0),14:(0,0,0),15:(0,0,0),16:(1,0,0),17:(0,0,0),18:(0,0,0),19:(0,0,0),20:(0,0,0),
    22:(1,0,0),23:(3,0,2),24:(5,0,0),25:(0,0,0),26:(1,1,0),27:(36,2,4),28:(0,0,0),30:(0,0,0),
    31:(0,0,0),32:(0,0,0),34:(0,0,0),36:(1,1,0),38:(11,1,1),40:(0,0,0),41:(0,0,0),
    43:(27,0,0),44:(0,0,0),46:(2,0,0),
}

# Printed name, disposition, actual documentary comparison, and the next distinguishing evidence.
HOLDS = {
    1:("Donald W Dresden",I,"Army name census and saved 1942 Washington press lead",
       "No literal Army name. The December 1942 press lead does not yet establish a separate match for W. and a dated prior workplace.",
       "Verify the signed W., a separately established locality, and first wartime appointment; revisit the underlying press page with that evidence."),
    2:("Frances M Dresser",R,"Army and initialized civilian discovery",
       "No literal Army name. A later memorial discovery with the initialized name and a second surname does not establish this filing's identity or earlier work.",
       "Confirm the signed full M., documented earlier name forms and independently dated civilian or wartime work."),
    4:("Larry A Drew",R,"Army census and lieutenant-grade wartime roster discovery",
       "No literal Army name. The second-lieutenant grade alone does not establish service branch or a dated independent match.",
       "Request the signed A., first commission, branch and an independent prior workplace or locality."),
    5:("Martin V Drew",I,"Army literal and protected-field comparison",
       "No literal Army name and no exact protected-field hit. An earlier Martin V. Drew namesake in genealogical discovery is not independently tied to this sergeant.",
       "Check signed full V., actual field type and a separately corroborated unit or earlier job."),
    6:("Philip L Drew",I,"Army name census, optional padding and historical discovery",
       "All three literal Army entries have a different middle marker, and the shorter field gave no padded match. A much earlier town record does not independently identify this person.",
       "Verify the signed full L., field type and dated unit, posting or employer."),
    8:("Jean Dricot",R,"Army census and French-language captain and resistance archive discovery",
       "No literal Army name. French and Belgian results use Dricot as a surname or publisher, but no inspected source establishes the indexed captain's branch and first assignment.",
       "Request the signed full name, branch and nationality, then compare a separately dated service or occupation record."),
    9:("Orville T Driggs",I,"Army census, wartime memorial search and university staff directory",
       "The one literal Army name does not give T. An exact initialized university-history staff lead in a later directory is not an earlier appointment; the military memorial gives a different initial.",
       "Verify signed T., wartime locality and a separate earlier teaching, student or personnel record."),
    11:("Carolyn E Driscoll",R,"Army literal and Carolyn/Caroline discovery variants",
        "No literal Army name. Variants and Driscoll service names do not establish the printed E., a signed variant, or a dated earlier occupation.",
        "Confirm the original signed name and first assignment, and look independently for an earlier employer or school."),
    12:("Louis Driss",I,"Army name census, printed grade and comparison-only padded lead",
        "One Army name gives Louis Driss without an independent match, and the shortened field gives no padded hit. A draft index alone does not corroborate the indexed grade and locality.",
        "Verify the signed full name and field type, then independently match a commissioned branch and earlier locality or workplace."),
    13:("Louis F Driver",I,"Army census, captain grade, January 1941 press lead and directory discovery",
        "One of two Army names gives F. Directory results can use driver as a job title rather than this surname; neither those nor the unconfirmed January 1941 page establish an independently matched work history.",
        "Verify signed F., branch and dated commission plus a separately supported earlier employer or locality."),
    14:("Mary S Driver",R,"Army census and earlier civilian and government discovery",
        "No literal Army name. Results using Driver as an occupation or another person's surname do not independently establish the printed S. and earlier work.",
        "Check signed full S., first dates in OSS or earlier government, and a separate prewar directory or employment source."),
    15:("Jacqueline J Droney",I,"Army census and exact-name wartime legal index discovery",
        "No literal Army name. A legal index uses the same initialized name, but it is not a personnel record and does not establish earlier employment. The neighboring Droney filing does not supply identity or an employer.",
        "Verify signed full J., initial appointment and dated work independently; keep both index originals separate."),
    16:("Lawrence E Droney",I,"Army literal and padded checks and dated Signal Corps course roster",
        "The literal Army entry gives a different middle marker and the padded comparison gives no hit. The Signal Corps roster has a Lawrence E. Droney in a November 1942 graduating class, but the separately signed match and first OSS date remain unverified.",
        "Verify the signed full E., field type, first Signal Corps commission and the date of first OSS duty; do not attribute a prior unit from the roster alone."),
    19:("Stanley Drozdrowsky",R,"Army literal and nonshared exact comparisons; alternate spellings reviewed",
        "Neither the literal name nor the exact field returns a pinned Army hit. Similar Polish surname spellings do not verify a documented variant or an earlier role.",
        "Check signed spelling and field type and identify a separately dated posting or workplace."),
    20:("Margaret E Druckenmiller",I,"Army census and earlier Pennsylvania census discovery",
        "No literal Army name. The 1940 name-only census lead lacks a confirmed E. and a second identifying record; the nearby Druckenmiller filings do not establish a family relationship or an earlier job.",
        "Verify full signed E., earlier locality and duty, then inspect the original census or directory against those identifiers."),
    22:("Richard Druckenmiller",I,"Army census and prewar name and local-archive discovery",
        "One literal Army name does not establish this initial-less filing's identity. The adjacent Martin and Margaret entries are separate and do not identify Richard's locality or prior work.",
        "Find signed full name, prior locality and a separate unit or civilian appointment record."),
    23:("Eugene P Drucker",I,"Army names, nonshared exact-field comparison, and August 1944 press lead",
        "None of three literal Army names gives P.; two omit middle information. The exact field returns no hit. The saved August 1944 newspaper candidate does not independently confirm identity or earlier work.",
        "Confirm the full signed P., field type, a separately corroborated locality and a dated first wartime appointment."),
    24:("Harry Drucker",I,"Army census and wartime work and institutional discovery",
        "Five Army entries give the literal name. The blank middle field and absence of independently dated locality or duty do not distinguish this filing's earlier job.",
        "Confirm the signed full name and two details independent of surname, such as a locality and first posting."),
    25:("Melvin B Drucker",R,"Army literal and nonshared exact comparisons and civilian work discovery",
        "No literal name or exact Army field match. Other Drucker authors and same-surname institutional histories do not corroborate the printed B. or earlier work.",
        "Verify signed full B., field type, first posting and a separately dated workplace."),
    26:("Mary J Drummond",I,"Army census and initialized civilian or wartime work discovery",
        "The sole literal Army name agrees on J., but no separately matching locality, branch or role links it to this original or supplies a verified earlier occupation.",
        "Check the signed full J., dated assignment and earlier employment or schooling in a corroborated location."),
    27:("William M Drummond",I,"Army census, captain grade and October 1936 press discovery",
        "Two of 36 literal Army names give M.; four omit it. The captain grade, namesake military records and unconfirmed 1936 newspaper lead do not establish the required independent identifiers.",
        "Verify signed M., branch and initial commission, then independently match locality and dated work to the correct candidate."),
    28:("David D Druskin",R,"Army census and earlier work and service discovery",
        "No literal Army name. Other Druskin and Drusick wartime results do not establish a signed D. or earlier work for this filing.",
        "Find signed full D., first appointment and a separately corroborated earlier locality or institution."),
    30:("Michael Drzik",R,"literal Army, nonshared exact comparison, and sergeant-grade discovery",
        "Neither the literal name nor exact field returns a pinned Army match. Modern namesakes and differently initialized wartime Drzik records do not independently establish this sergeant's earlier employer.",
        "Confirm the field type, full name, branch, first dated unit and a separate earlier job or school."),
    31:("Lawrence E Dubak",I,"Army census, initialized archival discovery and separate Dubak originals",
        "No literal Army name. A later initialized identification lead does not establish wartime appointment or earlier employment; the adjacent Mary G. profile is not proof of relationship.",
        "Verify signed full E., dated duty and an independently matched earlier workplace or locality."),
    32:("Mary G Dubak",R,"Army census and initialized civilian and wartime name discovery",
        "No literal Army name. Similar Dubak results and the adjacent Lawrence E. filing do not establish the printed G., family relationship or an earlier workplace.",
        "Check signed full G., first appointment and an independently dated local employment or enrollment record."),
    34:("Madame Dubash",R,"visual honorific review, Army census and period-context surname discovery",
        "The given field prints Madame, an apparent honorific, and gives no verified personal forename. The surname, honorific and index alone do not establish nationality, an assigned role or earlier work.",
        "Request the original reference and signed or fully named correspondence; identify the full personal name, posting and a separately dated affiliation."),
    36:("Russell F Dubes",I,"initialized Army, second-lieutenant grade, and Ohio State alumni publication",
        "One literal Army name agrees on F. The Ohio State technical alumni bulletin names Russell F. Dubes, but the donor-list entry does not establish a class year, earlier employment or a separately matched OSS appointment.",
        "Verify signed full F., commission, first posting and a dated student or civilian record independently."),
    38:("Arthur W DuBois",I,"Army literal names and Cornell alumni namesake",
        "One of eleven literal Army names gives W.; one omits the marker. The Cornell lead specifies Junior while the original does not. It does not independently corroborate a pre-OSS school or prior employer.",
        "Compare signed middle name and suffix with separate locality and wartime appointment evidence; do not add Junior from an alumni item."),
    40:("Gaston Dubois",R,"Army census and French-language wartime official and military discovery",
        "No literal Army name. Surname-only French and Allied service mentions do not verify this Gaston Dubois's first assignment or earlier employer.",
        "Find signed full name, country and dated assignment, then compare with an independent prewar military or workplace record."),
    41:("Helen C Dubois",R,"Army census and initialized civilian and wartime discovery",
        "No literal Army name. Uninitialized or differently initialized Dubois civilian results are insufficient to identify C. and a dated pre-OSS role.",
        "Verify signed full C. and earliest appointment and corroborate an earlier job or school from another source."),
    43:("Joseph Dubois",I,"Army name census and July 1944 dual press-page discovery",
        "Twenty-seven literal Army names lack a corroborated link to this blank-middle filing. Neither July 1944 press lead establishes independently matched service and locality or earlier work.",
        "Find the signed full name and branch, plus two separate identifiers; then revisit both newspaper pages without conflating namesakes."),
    44:("Nancy G DuBois",R,"Army census and initialized wartime work discovery",
        "No literal Army name. The other DuBois filings and uninitialized civilian leads do not establish the printed G., a relationship, or an earlier role.",
        "Confirm signed full G., first posting and independent locality and earlier workplace or school."),
    46:("Leo J Dubuc",I,"Army names, nonshared exact comparison and municipal veterans list",
        "The two literal Army entries have other middle markers and the exact field gives no hit. A Canadian municipal list has an initial-less Leo Dubuc but supplies no signed link for J. or an earlier employer.",
        "Verify signed J., field type, nationality and branch before attributing municipal or military records; separately document earlier work."),
}


def build(db,comparison,census,started,completed):
    pin=ARMY_BULK_SHA256,ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,125) or datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Use the pinned page 125 inputs and ordered timestamps.")
    pending=select_gaps(db,page=125,limit=50)
    if pending["people_matching"]!=len(CENSUS) or {r["row_in_page"] for r in pending["people"]}!=CENSUS.keys() or HOLDS.keys()|{17,18}!=CENSUS.keys():
        raise ValueError("Account for every outstanding page 125 original.")
    exact,short="exact_eight_digit","seven_digit_zero_padded_lead"
    compared={r["row"]:(r["comparison_basis"],len(r["matches"])) for r in comparison["rows"]
              if r["page"]==125 and r["row"] in CENSUS}
    if compared!={5:(exact,0),6:(short,0),12:(short,0),16:(short,0),19:(exact,0),23:(exact,0),
                  25:(exact,0),30:(exact,0),46:(exact,0)}:
        raise ValueError("Recheck all applicable field comparisons.")
    for r,count in CENSUS.items():
        d=census["counts_by_printed_row"][str(r)]
        if (sum(d.values()),d.get("middle_agrees",0),d.get("middle_absent",0))!=count:
            raise ValueError(f"Recheck Army name count at 125/{r}.")
        prior=db.execute("""SELECT a.source_adapter,a.outcome,a.sources_reviewed FROM source_records s
          JOIN person_source_links USING(source_record_id) JOIN research_attempts a USING(person_id)
          WHERE s.source_page=125 AND s.source_row_number=?""",(r,)).fetchall()
        if prior!=[("loc","candidate_found" if r in PRESS else "no_result",0)]:
            raise ValueError(f"Recheck prior discovery at 125/{r}.")
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=125",
             archival_identifier="RG 226, Entry A1-224, Boxes 199–201",locator="Printed p. 125, compared with original; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned literal Army populations and applicable negative field comparisons"),
        source(P+"directory","https://apps.cincinnatilibrary.org/citydirectory/WilliamsCincinnatiDirectory_1930-31_Pt01.pdf#page=527",
               "Williams Cincinnati Directory, 1930–31",None,"Williams Directory Company / Cincinnati & Hamilton County Public Library",
               "1930","PDF image 527, Dropsey entry records Hazel M. and retail sales; addresses deliberately not reproduced",C),
        source(P+"senate","https://www.govinfo.gov/content/pkg/CPRT-82SPRT26991O/pdf/CPRT-82SPRT26991O.pdf#page=7",
               "Activities of United States Citizens Employed by the United Nations: employment summary",
               "U.S. Senate Judiciary subcommittee","U.S. Government Printing Office / GovInfo","1953-01-02",
               "Printed p. 5, Leo M. Drozdoff entry names WPA and OSS, citing hearing p. 167, but summary gives no employment dates",B),
        source(P+"object","https://ngabiographies.org/slideshows/iadfurniture",
               "Furniture from the Index of American Design","Index of American Design collection catalog",
               "National Gallery of Art collection data presented by NGA Biographies",None,
               "Object 1943.8.5822; Wainscot Armchair, credited to Leo Drozdoff, circa 1939",B),
        source(P+"project","https://www.nga.gov/stories/articles/creating-index-american-design",
               "Creating an Index of American Design",None,"National Gallery of Art",None,
               "Institutional history states the organizational relationship between the Index, Federal Art Project and WPA",B),
        source(P+"droney","https://www.armysignalocs.com/classes/ww2/42_10.html",
               "Signal Corps OCS: Class 10-42, Fort Monmouth",None,"Army Signal Corps OCS Association",None,
               "Course header gives November 16, 1942; roster names Lawrence E. Droney; contextual only",C),
        source(P+"dubes","https://cbe.osu.edu/sites/default/files/uploads/1999_news.pdf#page=17",
               "Chemical Engineering Alumni News, Issue No. 4",None,"The Ohio State University","1999-07",
               "PDF image 17; name Russell F. Dubes appears on a contributor list without class date; contextual only",B),
        source(P+"driggs","https://conservancy.umn.edu/server/api/core/bitstreams/c8fe3e09-4d17-4653-92ef-138aa84385ad/content#page=58",
               "University of Minnesota student-staff directory",None,"University of Minnesota Digital Conservancy",None,
               "PDF image 58 gives Orville T. Driggs (History) in a later university context only",B),
        source(P+"dubois","https://ecommons.cornell.edu/bitstream/1813/27920/1/078_08.pdf#page=49",
               "Cornell Alumni News: Class Notes",None,"Cornell University Library eCommons",None,
               "PDF image 49, Arthur W. DuBois Jr.; later and unverified against the OSS filing",B),
    ]
    orgs=[
        dict(supplied_organization(db,"iad","b5eb6aaa-9423-5287-8b7d-3b5b49a4030b","Works Progress Administration, Index of American Design"),key=P+"iad"),
    ]
    cases={}
    more_context={9:("driggs",),16:("droney",),36:("dubes",),38:("dubois",)}
    for r,(name,status,query,reason,action) in HOLDS.items():
        box=199 if r<=12 else 200 if r<=30 else 201
        cases[r]=(name,box,"candidate_found" if r in PRESS else "in_progress",1,
                  "ambiguous" if status==I else "unresolved",status,None,reason,f"Box {box}: {action}",
                  ("army",)+more_context.get(r,()),[])
    cases[17]=("Hazel Dropsey",200,"in_progress",1,"probable",I,None,
        "The 1930–31 Cincinnati directory gives the distinctive first and family names with middle initial M.; the OSS listing gives no middle initial or locality. The identified work belongs to the directory subject and is shown only as a probable identity match.",
        "Box 200: confirm full signed name and a separate connection to Cincinnati. Check an employer payroll or occupational register before assigning any store.",
        ("army",),[
         result(None,None,"Retail sales worker (probable identity match)","unknown","medium",C,
                "1930–31 directory observation only; no employment dates established","documented_prewar",
                "The Cincinnati directory lists Hazel M. Dropsey in retail sales.",
                "The dated directory precedes OSS. The line gives no employer name, and the identity link has not been independently verified.",
                ("directory",),("index",),location=("Cincinnati","Ohio","United States")),
        ])
    cases[18]=("Leon M Drozdoff",200,"in_progress",1,"probable",I,None,
        "The index gives Leon M. Drozdoff. The federal employment summary gives Leo M. Drozdoff and separately specifies both WPA and OSS. The distinctive surname and middle initial align, but the original signed given name and identity linkage remain unverified.",
        "Box 200: compare the signed Leo/Leon spelling and WPA Index project personnel records, payroll and dated transfer. Do not publish the alternate first name as established.",
        ("army",),[
         result("iad","Index of American Design, Works Progress Administration","Index of American Design artist (probable identity match)","employment","medium",B,
                "Gallery catalog dates one Index work to approximately 1939; exact employment or payroll dates unknown","documented_prewar",
                "The federal summary lists Leo M. Drozdoff with the WPA and OSS. Gallery collection data credit Leo Drozdoff with a circa-1939 drawing for a WPA Federal Art Project program.",
                "The surviving work predates OSS and dates activity in the Index, not tenure or recruitment. The given-name difference limits identity confidence; no immediate or final status is asserted.",
                ("senate","object","project"),("index",),field="named"),
        ])
    bundle=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=125,
                    reviewer="Before OSS: page 125 originals, Army checks and dated institutional comparisons")
    for doc in bundle["sources"]:
        doc["access_date"]=DATE
    for update,attempt in zip(bundle["person_updates"],bundle["research_attempts"],strict=True):
        row=int(attempt["key"].rsplit("-",1)[1])
        if row in HOLDS:
            name,status,query,reason,_=HOLDS[row]
            attempt.update(query_text=f"p. 125/{row}, {name}: {query}",query_variant_type="archival_and_identity_followup",
                           rejection_reasons=reason)
            update["archival_review_priority"]="high" if status==I else "medium"
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
