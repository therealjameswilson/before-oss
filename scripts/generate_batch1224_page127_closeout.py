"""Record actual inspections and unresolved questions for the last page 127 profiles."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1220_page126_closeout import ARMY_BULK_SHA256, ARMY_BULK_RECORDS
from scripts.list_source_inspection_gaps import select_gaps

P = "b1224-p127-close-"
DATE = "2026-12-01"
OUT = ROOT / "research/evidence-page127-closeout_batch-1224_2026-12-01.json"
REVIEWER = "Before OSS: page 127 Army cross-checks, candidate newspaper and archival source inspection"
I, R = "needs_identity_review", "requires_archival_review"
W, F = "in_progress", "candidate_found"

CENSUS = {18:(38,4,1),20:(9,0,0),21:(6,0,1),22:(1,0,0),23:(23,0,2),
          26:(28,2,3),29:(223,8,12),30:(18,0,0),31:(18,0,0),32:(3,0,0),
          39:(1,0,0),41:(51,1,1),43:(2,0,0),44:(2,0,0),46:(1,0,0)}
PRESS = {22:("sn83045462/1948-12-03/ed-1/?sp=14",),29:(
    "sn82016181/1939-12-08/ed-1/?sp=3","sn83045462/1940-07-10/ed-1/?sp=21",
    "sn83045462/1941-06-04/ed-1/?sp=21","sn83045462/1941-07-06/ed-1/?sp=11",
    "sn83045462/1942-05-23/ed-1/?sp=18"),
    41:("sn88065202/1957-07-25/ed-1/?sp=11",)}

# Name, prior disposition, stored attempt number (including plans),
# target disposition, actual query family, reviewed evidence and next action.
HOLDS = {
    18: ("James H Dunaway Jr.",W,1,I,"James H. Dunaway Jr./James Howard Dunaway; Army names, municipal veteran marker and university degree list.",
        "The Wilkesboro register names James H. Dunaway Jr. as a World War II Army second lieutenant. Four of 38 literal Army names match H.; the OSS original has Jr. but no grade or protected field. The 1931 degree list names an unsuffixed James Howard Dunaway and cannot be assigned to the Wilkesboro candidate, who was born in 1921.",
        "Obtain the signed full H., locality and first appointment. Verify the Wilkesboro veteran's commission and work separately before linking either source.",("wilkesboro","ut-regents")),
    20: ("Harry Dunbar",W,1,I,"Harry Dunbar/Harold Dunbar; Army names, 1944 British honours, and wartime alumni records.",
        "Nine literal Army entries cannot distinguish the indexed person. The London Gazette officer Harry Dunbar Maconochie has a different surname. The American wartime alumni listing names Clarence E. Dunbar, not Harry. No alternate surname, branch, or employer follows from these records.",
        "Seek signed full name and a dated posting or locality. Do not adopt the Gazette officer's role or treat Harold as a documented name variant.",("gazette","dartmouth")),
    21: ("Lloyd A Dunbar",W,1,I,"Lloyd A./Lloyd Dunbar; comparison of Army name and protected field against Lexington business-education directory and wartime sources.",
        "The Lexington membership directory names Lloyd A. Dunbar but no school or employer. Its heading is transcribed as 1939–1940; the bound volume's thesis title page is dated 1935, so verify the directory's date from a separate original. None of six literal Army matches confirms A. and the exact protected field returns no hit.",
        "Verify signed full A., WW II branch and first locality. Revisit the Lexington lead using the original association directory and period faculty registers if a separate service record agrees.",("ky-directory",)),
    22: ("Alice C Duncan",F,1,I,"Alice C./Alice Duncan; Army names, 1948 Evening Star candidate and University of Maine alumni record.",
        "The reachable newspaper OCR passage names Alice A. Duncan, not C.; the page image returned an access error, so no whole-page rejection is recorded. A Maine alumni roster does list an Alice C. Duncan but gives no OSS connection or employer. The only literal Army result has a different middle marker.",
        "Check the signed full C. and wartime locality, then verify a school or employer in a dated independent record. Retain the newspaper pointer as unreviewed at image level.",("alice-loc","maine")),
    23: ("Floyd O Duncan",W,1,I,"Floyd O./Floyd Duncan, protected-field and name checks; Detroit wartime university roster.",
        "No exact identifier hit. None of 23 Army names confirms O.; two omit a middle marker. The Detroit wartime publication includes other Duncan and Floyd entries but does not name Floyd O. Duncan. No locality, employer or military affiliation is established.",
        "Confirm original field type, signed full O., branch and dated posting, then look for the 1940 civilian role in a separately corroborated locality.",("detroit",)),
    26: ("Joe B Duncan",I,2,I,"Unnumbered Joe B./Joseph B. Duncan; compare both initials and the separately numbered original; Texas wartime press.",
        "The two Army entries agreeing on B. cannot be assigned to this unnumbered original from name alone. The 1945 Texas item mentions the name indirectly without establishing his role; do not transfer the other original's Army evidence or merge the records.",
        "Request the second physical filing's signed name, dates and locality, and cross-check them against the first filing before attributing any civilian work.",("coleman",)),
    29: ("Robert D Duncan",F,1,I,"Robert D./Robert Duncan; five saved Washington-area newspaper pointers, Army names, Detroit reporting and CIA site discovery.",
        "Eight of 223 literal Army names match D. and 12 lack a middle marker. The five official newspaper item attempts timed out. The separately readable 1942 university roster gives Robert W. Duncan, not D. No checked source presently corroborates the indexed person.",
        "Obtain signed full D., verified locality or grade, then retry the five newspaper images through the library or at a research terminal. Leave all five pointers unreviewed.",("detroit",)),
    30: ("Russell Duncan",I,1,I,"First Russell Duncan original; literal Army census and Russell as given or middle name in published wartime veteran profiles.",
        "Eighteen literal Army entries do not pick a filing. The Erath County veteran profile names James Russell Duncan, not a uniquely linked Russell. The first original has no distinguishing fields relative to the second.",
        "Obtain the first signed form and separate first-posting or employment evidence. Do not copy the second original's research status or adopt James as a given name.",("erath",)),
    31: ("Russell Duncan",I,2,I,"Second Russell Duncan original; compare the duplicate-looking filing and the literal Army candidate set independently.",
        "The second original has the same name and box but no proof it represents the first person. The same 18 literal Army candidates remain non-dispositive; the Erath profile does not provide an independent link to this original.",
        "Request the second folder's signed identifiers, appointment and earlier work. Compare both original folders before merging or assigning a role.",("erath",)),
    32: ("Vincent A Duncan",W,1,I,"Vincent A./Vincent Duncan; separate name and padded-field comparisons, Army roster discovery.",
        "The comparison-only leading zero points to an Army record with a conflicting name. None of the three unpadded literal names agrees with A. Other nearby military roster surnames are not evidence of where Vincent A. served or worked.",
        "Confirm the printed field's type and signed full A. using the dossier. Obtain a separate dated duty record; do not copy work or service from the padded candidate.",()),
    39: ("Mary E Dunham",W,1,R,"Mary E./Mary Elizabeth Dunham; literal Army name and historical same-name directories or census references.",
        "One Army entry has a different middle marker; the exact initialized public census-index lead dates to 1850. Neither that nineteenth-century record nor unrelated names establishes wartime identity, occupation or employment.",
        "Verify signed full E., a dated locality and first appointment; compare a contemporary professional directory only after independently establishing the locality.",("ontario",)),
    41: ("William G Dunham",F,1,I,"William G./William Dunham; Army names, 1957 Oakland newspaper pointer, State Department roster and CIA site discovery.",
        "One of 51 Army names gives G. and one omits the middle marker. The saved 1957 newspaper item timed out and remains an uninspected discovery pointer. The published State Department list describes William B. Dunham, not G., and is postwar.",
        "Obtain signed full G., first service and locality. Verify the newspaper page and separate period career evidence before assigning any occupation.",("frus",)),
    43: ("William A Dunkelberger",W,1,I,"William A./William Dunkelberger; exact protected-field check, Army names, wartime clergy collection and Congressional Record.",
        "Exact protected-field comparison yields no hit, and neither literal Army name gives A. Gettysburg's archival files identify the 1940s parish-role candidate as Harold A., not William A.; the later Army officer record names William F. No church, role, or employer transfers to this filing.",
        "Confirm the original protected field, signed full A., branch and separate service landmark; verify a dated civilian work record independently.",("gettysburg","senate")),
    44: ("Joseph P Dunkley",I,1,I,"Joseph P. Dunkley and Dunckley, separately indexed under both spellings; compare Army names and Long Island wartime veteran context.",
        "Neither of two literal Dunkley Army entries gives P. The veteran index spells the similarly named Army man Dunckley; the numbered Dunckley original on printed row 33 is in another box. Nothing independently links the unnumbered Dunkley folder to that man.",
        "Request signed identities from both boxes. Check whether field type, locality and branch independently match before adopting a spelling or a role.",("long-island",)),
    46: ("Virginia E Dunlap",I,1,I,"Virginia E./Virginia Dunlap, Army names, wartime public-sector audit and city directory, CIA site discovery.",
        "The single literal Army entry has a different middle marker. The Georgia wartime audit lists differently named or initialized Dunlap employees. Neither those rows nor name-only discovery matches establish Virginia E.'s employer or a military association.",
        "Verify the signed full E., first posting and work locality in the file. Look for an independent period employer or student record only once those identifiers are corroborated.",("georgia","macon")),
}


def build(db, comparison, census, started, completed):
    pinned = (ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pinned or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pinned,127) or datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Use pinned page 127 comparisons and ordered timestamps.")
    pending=select_gaps(db,page=127,limit=50)
    if (pending["people_matching"]!=15 or {p["row_in_page"] for p in pending["people"]}!=CENSUS.keys()
            or CENSUS.keys()!=HOLDS.keys()):
        raise ValueError("Recheck the exact page 127 closeout population.")
    compared={r["row"]:(r["comparison_basis"],tuple(m["name_alignment"] for m in r["matches"]))
              for r in comparison["rows"] if r["page"]==127 and r["row"] in CENSUS}
    exact="exact_eight_digit"
    if compared!={21:(exact,()),23:(exact,()),32:("seven_digit_zero_padded_lead",("name_conflict",)),43:(exact,())}:
        raise ValueError("Recheck all applicable field comparisons.")
    for row,count in CENSUS.items():
        d=census["counts_by_printed_row"].get(str(row),{})
        if (sum(d.values()),d.get("middle_agrees",0),d.get("middle_absent",0))!=count:
            raise ValueError(f"Recheck Army census for page 127/{row}.")
    for row, paths in PRESS.items():
        found=db.execute("""SELECT c.candidate_url,c.match_assessment FROM source_records s
            JOIN person_source_links USING(source_record_id) JOIN candidate_matches c USING(person_id)
            WHERE s.source_page=127 AND s.source_row_number=? AND c.candidate_type='source'""",(row,)).fetchall()
        if sorted(found)!=sorted(("http://www.loc.gov/resource/"+path,"unreviewed") for path in paths):
            raise ValueError(f"Recheck the exact discovery pointers for 127/{row}.")
    idx,army,*_ = official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=127",
             archival_identifier="RG 226, Entry A1-224, boxes 204–205",
             locator="Printed page 127; names and repeated rows visually checked; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned Army literal name census and applicable exact or comparison-only field checks"),
        source(P+"wilkesboro","https://wilkesboronc.org/images/documents/Finance/Cemetery-List-of-Burials_11-05-2025_Sorted-by-Last-Name-Alphabetic.pdf#page=2",
               "Mountain Park Cemetery register","Town of Wilkesboro","Town of Wilkesboro","2025-11-05",
               "Printed p. 2: James H. Dunaway Jr., wartime Army service indicated; no OSS connection or civilian employment",B),
        source(P+"ut-regents","https://www.utsystem.edu/sites/default/files/offices/board-of-regents/board-meetings/board-minutes/1931minutes.pdf#page=33",
               "Board of Regents 1931 minutes","University of Texas Board of Regents","University of Texas System","1931",
               "Image 33, degrees conferred: James Howard Dunaway, no suffix; not the 1921-born Wilkesboro veteran",A),
        source(P+"gazette","https://www.thegazette.co.uk/London/issue/36544/supplement/2574/data.pdf",
               "Supplement to the London Gazette, 8 June 1944",None,"The London Gazette","1944-06-08",
               "Printed p. 2574: Harry Dunbar Maconochie, different surname",A),
        source(P+"dartmouth","https://archive.dartmouthalumnimagazine.com/article/1942/8/1/dartmouth-war-directory",
               "Dartmouth War Directory",None,"Dartmouth Alumni Magazine","1942-08","Clarence E. Dunbar entry, different given name",C),
        source(P+"ky-directory","https://digitalcommons.wku.edu/cgi/viewcontent.cgi?article=2002&context=theses#page=156",
               "Directory of members in Kentucky","National Education Association, Department of Business Education; Southern Business Education Association",
               "Western Kentucky University, TopSCHOLAR",None,
               "Supplement to the Lillian Fitz-Hugh thesis scan, image 156, entry 24: exact name and city; no employer",B),
        source(P+"alice-loc","https://www.loc.gov/resource/sn83045462/1948-12-03/ed-1/?sp=14",
               "Evening Star, December 3, 1948, image 14",None,"Library of Congress, Chronicling America","1948-12-03",
               "Official OCR context for the Duncan notice gives Alice A. The image was inaccessible; no final candidate disposition.",C),
        source(P+"maine","https://files.core.ac.uk/download/pdf/217153647.pdf#page=26",
               "The University of Maine alumni publication",None,"University of Maine / CORE digital copy",None,
               "Image 26, Dirigo Club grouping gives Alice C. Duncan; not a wartime or employment record",B),
        source(P+"detroit","https://libraries.udmercy.edu/digital_collections/varsity_news_vn/1942-1943/vn_1942-11-18.pdf#page=2",
               "1,128 in the Armed Services",None,"The Varsity News / University of Detroit Mercy Libraries","1942-11-18",
               "Printed p. 2; military alumni roster names Robert W. Duncan, not D.; nearby names do not establish Floyd O.",C),
        source(P+"coleman","https://texashistory.unt.edu/ark:/67531/metapth732273/m1/1/",
               "Coleman County Chronicle, May 3, 1945",None,"University of North Texas, Portal to Texas History","1945-05-03",
               "Page 1; indirect Joe B. Duncan reference, no employment or service evidence for either filing",C),
        source(P+"erath","https://worldwartwoveterans.org/wp-content/uploads/2021/06/Erath-County-Texas-WM.pdf#page=43",
               "Erath County World War II veterans",None,"Erath County veteran book, digitized by World War Two Veterans",None,
               "Image 43, James Russell Duncan; no independent link to either index filing",C),
        source(P+"ontario","https://www.ontariocountyny.gov/DocumentCenter/View/643/1850#page=22",
               "1850 census index for Canandaigua","Ontario County","Ontario County, New York","1850",
               "Image 22, Mary E. Dunham; nineteenth-century name index supplies no reliable OSS identity or work chronology",B),
        source(P+"frus","https://history.state.gov/historicaldocuments/frus1955-57v10/persons",
               "Foreign Relations of the United States, 1955–1957, volume X: Persons",None,
               "Office of the Historian, United States Department of State",None,
               "Persons list: William B. Dunham; different middle initial and postwar employment only",A),
        source(P+"gettysburg","https://archives.gettysburg.edu/repositories/4/top_containers/1270",
               "Papers of Harold A. Dunkelberger, box 5",None,"Gettysburg College, Musselman Library",None,
               "MS-152, box 5, folder 9-7, Harold A. Dunkelberger at Trinity Evangelical Lutheran Church",B),
        source(P+"senate","https://www.govinfo.gov/content/pkg/GPO-CRECB-1954-pt8/pdf/GPO-CRECB-1954-pt8-9.pdf#page=82",
               "Congressional Record, Senate, July 17, 1954","United States Congress","Government Printing Office / GovInfo","1954-07-17",
               "Printed p. 10818, nomination list, William F. Dunkelberger; different middle initial",A),
        source(P+"long-island","https://www.interment.net/data/us/ny/suffolk/national/records-duf-dun.htm",
               "Long Island National Cemetery transcription",None,"Interment.net",None,
               "Joseph Patrick Dunckley, Army WWII; spelling differs from the unnumbered Dunkley filing; no earlier role",C),
        source(P+"georgia","https://dlg.usg.edu/record/dlg_ggpd_y-ga-ba800-b-pa1-b1941-bsuppl-p",
               "Report of the State Auditor, year ended June 30, 1941, supplement","Georgia State Auditor","Digital Library of Georgia","1941",
               "Highways Department payroll; differently initialized Dunlap entries",A),
        source(P+"macon","https://dlg.usg.edu/record/gac_mcd_gac-mcd-1941",
               "Polk’s Macon City Directory, 1941","R. L. Polk & Co.","Digital Library of Georgia","1941",
               "Macon alphabetical directory and alternate spelling checks; no independently linked Virginia E. Dunlap",C),
    ]
    cases={}
    for row,(name,old,n,status,query,reason,next_action,context) in HOLDS.items():
        box=204 if row<=39 else 205
        cases[row]=(name,box,old,n,"ambiguous" if status==I else "unresolved",status,None,reason,
                    f"Box {box}: {next_action}",("army",)+context,[])
    bundle=assemble(db,started,completed,docs,[],cases,prefix=P,reviewer=REVIEWER,page=127)
    for d in bundle["sources"]:
        d["access_date"]=DATE
    for a in bundle["research_attempts"]:
        row=int(a["key"].rsplit("-",1)[1])
        name,_,_,_,query,reason,_,_ = HOLDS[row]
        a.update(query_text=f"p. 127/{row}, {name}: {query}",query_variant_type="archival_and_identity_followup",
                 rejection_reasons=reason)
        if row in PRESS:
            a["last_error_redacted"]={22:"Official newspaper image denied access; only the official OCR context was reviewed.",
                29:"Five official Library of Congress item requests timed out; those items were not inspected.",
                41:"One official Library of Congress item request timed out; that item was not inspected."}[row]
    if len(bundle["research_attempts"])!=15 or bundle["claims"] or bundle["affiliations"]:
        raise ValueError("This batch records reviewed holds, not positive work or service claims.")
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
