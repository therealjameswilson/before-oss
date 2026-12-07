"""Review Box 817: historical institutions, earlier work and documented transfers."""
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
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import DONE, F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, DATE, LOCATION, P = 817, "2026-12-07", "230/86/42/07", "b1554-box817-"
OUT = ROOT / f"research/evidence-box817-closeout_batch-1554_{DATE}.json"
OLD = "evidence-page491-wargo-to-waters-review_batch-1001_2026-11-03.json"
EMP, EARLIER = "verified_employer_found", "documented_prewar_employer_found"

EUGENE = ("The 1944 board transcript names Eugene P. Warner, a civilian who did reporting and writing before "
          "the January 1942 COI appointment. It reports nine months with the American Red Cross after his June "
          "1942 departure, followed by later OSS duty. Neither a named original civilian employer nor an uninterrupted "
          "COI-to-OSS transfer is established.")
JOHN = ("John Stanley Warner’s career chronology records Union Trust work through March 1943 even after his July 1942 "
        "enlistment, followed by active pilot duty and the December 1944 OSS detail. The 390th was his last documented "
        "operational group; the exact administrative assignment after his return to the United States is unverified.")
SAM = ("The Copyright Office identifies Sam Bass Warner’s law-school teaching and War Production Board role. "
       "The Oregon register and 1929 Harvard account document separate faculty appointments. Harvard Law School is his "
       "last documented civilian employer before war work. The exact sequence of WPB and indexed OSS duty is unverified.")
LLOYD = ("The University of Chicago, Notre Dame and Australian institutional accounts agree in the distinctive "
         "W. Lloyd Warner name and academic sequence. Harvard teaching and Chicago employment are documented; "
         "the Australian field site is not an employer and wartime OSS timing is unverified.")
NORTHAM = ("The Princeton memorial identifies the distinct younger Warren and wartime Army service. The industry "
           "history reports his work at Northam Warren Corporation around the 1940 move to Stamford; the start "
           "is qualified pending a contemporary appointment source. Later Chesebrough-Pond’s employment and "
           "his father’s career are not projected backward.")
ROWS = {
    3:coded("Joseph J Warman","The protected May 1943 record gives a jewelry and watchmaking category, not a shop or job interval.",
            "Find a signed earlier employer and posting history.",prior=F),
    4:coded("Adolphe J Warner","The nonshared February 1943 observation gives a sales-agent category without a company or work dates.",
            "Find the signed sales employer and early duty dates.",prior=F),
    5:row("Arthur C Warner","Three literal Army observations and initialized variants do not independently identify this unnumbered filing.",
          "Require two dated identity corroborators and a named earlier workplace.",status=ID),
    6:row("Edwin E Warner","The unlinked Army literal is not enough to distinguish the indexed person or their earlier work.",
          "Seek signed full name, first posting and relevant earlier work.",status=ID),
    7:row("Eugene P Warner",EUGENE,"Find the signed COI/OSS and Red Cross assignment dates and a named prewar reporting employer.",
          prior=H,old=OCC,status=DONE),
    8:row("J C Warner","The printed initials do not distinguish the filing from possible namesakes.",
          "Read the full signed name in the original jacket before assigning work.",status=ID),
    9:row("John S Warner",JOHN,"Compare pilot orders, December detail and any intervening U.S. assignment.",
          prior=H,old=EMP),
    10:row("Margaret Warner","The uninitialized name and namesake leads do not establish a signed affiliation or earlier employer.",
           "Find an expanded name and another identity marker before adopting a work record.",status=ID),
    11:row("Marion A Warner","The initialized name and its variants did not establish dated earlier work independently linked to this filing.",
           "Seek the full signed name and a dated civilian appointment."),
    12:coded("Ralph P Warner","The concordant October 1942 observation gives a blacksmith and related work category without a named forge or employer.",
             "Find a signed company or independent work statement and earliest duty.",prior=F),
    13:row("Sam B Warner",SAM,"Find the original WPB and OSS orders to establish the immediate predecessor and exact dates.",
           prior=H,status=EMP),
    14:row("W. Lloyd Warner",LLOYD,"Recover a dated wartime appointment before marking an immediate OSS predecessor.",
           prior=H,old=EARLIER),
    15:row("Aaron D Warnock","Distinctive expanded names did not yield a supported earlier job or signed wartime link.",
           "Find the signed identity and dated civilian record."),
    16:coded("John C Warnock","The concordant June 1944 observation gives student status but no school or enrollment interval.",
             "Find signed education and, if applicable, a civilian employer; do not apply the four literal Army results.",prior=F),
    17:row("* Warren","The asterisk and truncated missing-name note are printed features, not a given name. No same-surname record identifies this filing.",
           "Read the signed original jacket before attempting a person or occupation match.",status=ID),
    18:row("Charles H Warren","The printed Naval Reserve captain grade is not a match to an Army literal. Eleven same-name results do not establish earlier work.",
           "Find naval orders and two independent identity corroborators.",status=ID),
    19:coded("Charlie J Warren","The nonshared November 1942 Army record gives a general farmer category, not a farm, ownership or employer.",
             "Verify the setting and terms of earlier farming and earliest wartime duty.",prior=F),
    20:coded("Darrell F Warren","The protected March 1943 entry gives an electrician category without a named company or job dates.",
             "Find a signed employer and earlier work interval.",prior=F),
    21:row("Frank Miles Warren","The expanded name did not supply a signed connection between earlier work and the indexed role.",
           "Check full signature, independent wartime identification and documented earlier employment."),
    22:row("George E Warren","The protected comparison missed. The indexed private-first-class grade and twelve literal name observations are not an identity bridge.",
           "Check the protected field in the original jacket and dated corroborating service records.",status=ID),
    23:row("Janet Carolyn Warren","Full-name and initialized queries do not establish a dated workplace linked to this filing.",
           "Find a signed original date and work or recruiting record."),
    24:row("Northam Warren Jr.",NORTHAM,"Confirm the 1940 employer from a dated roster, trade notice or signed work statement and obtain Army/OSS orders.",
           prior=H),
    25:row("Paul L Warren","The protected comparison missed. Paul L Ward in the preceding box is a separate name and person.",
           "Verify surname and field from the original and require dated corroboration.",status=ID),
    26:row("Ralph F Warren","Three literal Army matches do not corroborate the unnumbered filing or a dated civilian role.",
           "Obtain a signed middle name, unit and earlier job.",status=ID),
    27:row("Helga Rose Warrens","The full name and Warrens/Warren variants do not supply a signed chronological link to earlier work.",
           "Retain the given and surname spelling and look for a dated appointment."),
    28:row("Salomon J Warszawski","The protected comparison missed. Expanded spellings and transliterations do not establish a wartime record or an earlier employer.",
           "Check signed name spelling and nationality or service evidence; do not assume any transliteration is a correction.",status=ID),
    29:row("George Wartenbert","Exact and Wartenberg-like variants do not establish earlier work independently tied to the printed filing.",
           "Seek the signed surname before adopting a transcription variant."),
    30:row("Anna M Warters","Initialized searches and alternate spellings do not independently identify an earlier workplace.",
           "Check name, dated work and direct wartime link in the original record."),
}
PINS = {(491,r):("name_agrees",date,code,ENTRY) for r,date,code in (
    (3,"1943-05-05","471"),(4,"1943-02-24","185"),(12,"1942-10-26","686"),
    (16,"1944-06-30","992"),(19,"1942-11-29","306"),(20,"1943-03-16","497"),
)}
LITERALS={(491,r):n for r,n in (
    (3,1),(4,1),(5,3),(6,1),(9,6),(12,1),(13,1),(16,4),(18,11),(19,2),(20,1),(22,12),(26,3),
)}
EXACT=frozenset({(491,22),(491,25),(491,28)})
FIELDS={7:("Civilian",""),17:("","no first n"),18:("Capt.","USNR"),22:("Pfc.","")}


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify_cohort(db,archive,box=BOX,location=LOCATION,
        printed={(491,r):PrintedRow(v[0],v[1],*FIELDS.get(r,("",""))) for r,v in ROWS.items()},
        pinned=PINS,literal=LITERALS,exact_misses=EXACT)
    old=[load_old(OLD)]
    idx,army,tech,codes=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=491",locator="Printed Box 817 filings; protected fields withheld."),
          dict(army,key=P+"army",locator="Protected Box 817 comparisons and separate literal observations."),
          dict(tech,key=P+"tech",locator="Enlistment layout and fields; dates do not establish civilian work intervals."),
          dict(codes,key=P+"codes",locator="Civilian occupational categories do not name workplaces.")]
    for key,prior in (("hoover","hoover-eugene-warner-b1001"),("john-obit","washpost-john-warner-b1001"),
                      ("cia","cia-fifty-years-law-b1001"),("copyright","copyright-sam-warner-b1001"),
                      ("chicago","uchicago-w-lloyd-warner-b1001"),("princeton","princeton-northam-warren-b1001")):
        doc=dict(prior_item(old,"sources",prior),key=P+key)
        if key=="hoover":
            doc["locator"]="May 4, 1944 proceedings, PDF image 5: Eugene P. Warner’s civilian occupation, COI entry and later wartime roles."
        docs.append(doc)
    for k,url,title,author,publisher,date,loc,quality in (
        ("timeline","https://www.archives.gov/research/military/ww2/oss/timeline","Office of Strategic Services: Timeline",
         None,"National Archives and Records Administration",None,"COI creation and OSS establishment on June 13, 1942.",A),
        ("oregon","https://scholarsbank.uoregon.edu/server/api/core/bitstreams/94497124-59ec-4168-b129-ec55e23a84c2/content#page=10",
         "University of Oregon faculty register",None,"University of Oregon Libraries, Scholars’ Bank",None,
         "Printed page 9 (PDF image 10); Sam Bass Warner, professor of law and Oregon faculty since 1919.",A),
        ("crimson","https://www.thecrimson.com/article/1929/9/25/distinguished-jurists-attend-dedication-of-langdell/",
         "Distinguished Jurists Attend Dedication of Langdell Today",None,"The Harvard Crimson","1929-09-25",
         "Institute of Criminal Law paragraph identifies Warner joining Harvard from Syracuse.",C),
        ("broadcasting","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1945/1945-03-19-BC.pdf#page=68",
         "Washington appointments notice",None,"Broadcasting","1945-03-19",
         "PDF image 68; identifies Warner’s former position at the War Production Board before the copyright appointment.",C),
        ("notredame","https://archives.nd.edu/pr/pdf/PR_1958_07.pdf#page=9",
         "W. Lloyd Warner visiting professor announcement",None,"University of Notre Dame Archives","1958-07",
         "PDF image 9, Harvard roles in 1929–1935 and Chicago faculty from 1935.",B),
        ("eoas","https://www.eoas.info/biogs/P002717b.htm","Warner, William Lloyd",None,
         "Encyclopedia of Australian Science and Innovation",None,"Biographical chronology separates field study and university appointments.",B),
        ("cutex","https://www.cosmeticsandskin.com/companies/northam-warren.php","Northam Warren",None,"Cosmetics and Skin",None,
         "Stamford plant and junior Warren sections report a 1940 start, Army service and later return.",C),
        ("mills","https://connecticutmills.org/find/details/northam-warren-corp","Northam Warren Corp.",None,
         "Making Places",None,"Corporate and site history; confirms the Stamford facility context, not the junior employee’s contract.",B),
    ):
        docs.append(source(P+k,url,title,author,publisher,date,loc,quality))
    orgs=[existing_org(db,P+k,v) for k,v in (
        ("coi","ce2d4c13-e4d9-5aed-955e-38b81f3b9c75"),("army","28a26f92-78af-5a1a-9c09-a843eb5975b4"),
        ("group","5e6bd0e9-2679-5487-97c7-bdc44e2e63e1"),("bank","40556adf-51b3-5208-802c-f41f91ba4b1c"),
        ("lawschool","3d1888ab-d78e-5a6c-a6f9-b517448ae986"),("wpb","92be7d87-ebc8-5b56-b469-380867bdafe1"),
        ("harvard","45ddf347-21c6-59f5-a8ae-517418adf941"),("business","1ca6993a-4960-5d85-870f-9b70ccbe93ab"),
        ("uchicago","f2c878b0-ee44-573d-ab30-7e4282bc85e5"),("princeton","035f5bf6-a40a-5856-9bc9-b4259907fda4"),
    )]
    for key,n,kind,sector,city,region in (
        ("oregon-law","University of Oregon School of Law","law school","academia_and_research","Eugene","Oregon"),
        ("syracuse-law","Syracuse University Law School","law school","academia_and_research","Syracuse","New York"),
        ("northam","Northam Warren Corporation","cosmetics manufacturer","business_and_industry","Stamford","Connecticut"),
    ):
        orgs.append(dict(key=P+key,canonical_name=n,historical_name=n,organization_type=kind,sector=sector,
                         city=city,state_or_region=region,country="United States",
                         normalization_notes="Historical employer or school; no later company or institutional successor substituted."))
    new={
        7:[result("coi","COI","Civilian information assignment","government_assignment","high",A,
                  "The 1944 testimony places his first appointment in January 1942.",
                  EARLY,"The board minutes name January 1942 service in COI, the pre-OSS agency.",
                  "His June departure and subsequent Red Cross assignment complicate the sequence; no uninterrupted transfer is asserted.",
                  ("hoover",),("timeline",),start="1942-01")],
        13:[
            result("army","U.S. Army","Army aerial observer","military_assignment","high",A,"First World War; no personal posting dates.",
                   EARLY,"The Copyright Office biography identifies Warner’s First World War service as an Army aerial observer.",
                   "Earlier military service, not the last wartime assignment or a civil job.",("copyright",)),
            result("oregon-law","University of Oregon Law School","Professor of law","employment","high",A,
                   "The Oregon faculty register dates his appointment from 1919; separation date not verified.",EARLY,
                   "The faculty register and Copyright Office identify Warner’s University of Oregon law teaching.",
                   "Earlier named employer, not the last civilian post.",("oregon","copyright"),start="1919",
                   location=("Eugene","Oregon","United States"),field="named"),
            result("syracuse-law","Syracuse Law School","Professor of law","employment","high",A,
                   "Preceded the 1929 move to Harvard; exact start date unstated.",EARLY,
                   "The Copyright Office reports teaching at Syracuse; the 1929 Harvard notice says he came from Syracuse.",
                   "Earlier employer distinct from Oregon and Harvard.",("copyright","crimson"),
                   location=("Syracuse","New York","United States"),field="named"),
        ],
        14:[
            result("harvard","Harvard University","Instructor and later assistant professor of anthropology","employment","high",B,
                   "Harvard faculty career reported from 1929 to 1935.",EARLY,
                   "Notre Dame and the Australian science biography document Warner’s Harvard teaching before Chicago.",
                   "The cited sources describe overlapping academic roles, not a direct OSS predecessor.",
                   ("notredame","eoas"),start="1929",end="1935",location=("Cambridge","Massachusetts","United States"),field="named"),
            result("business","Harvard School of Business","Resident professor","employment","high",B,
                   "Notre Dame faculty notice gives 1930–1935.",EARLY,
                   "Notre Dame lists a resident professorship at the Harvard business school from 1930 to 1935.",
                   "Overlaps the earlier Harvard anthropology appointment; no separate salary or later direct transfer is inferred.",
                   ("notredame",),("eoas",),start="1930",end="1935",location=("Boston","Massachusetts","United States"),field="named"),
        ],
        24:[
            result("princeton","Princeton University","Undergraduate student","student","high",B,
                   "Class of 1937; enrollment start unverified.",EARLY,
                   "Princeton’s memorial identifies Northam Warren Jr. with the Class of 1937.",
                   "Student status, not an employer.",("princeton",),end="1937",location=("Princeton","New Jersey","United States")),
            result("northam","Northam Warren Corporation","Company employee; role unverified","employment","medium",C,
                   "The industry history associates his start with the move to Stamford around 1940.",EARLY,
                   "The industry history reports that Northam Warren Jr. worked for Northam Warren Corporation before Army service.",
                   "Qualified earlier employer; a dated appointment record or precise role has not been located.",
                   ("cutex",),("mills","princeton"),location=("Stamford","Connecticut","United States"),field="named"),
        ],
    }
    refs={7:("hoover","timeline"),9:("john-obit","cia"),13:("copyright","oregon","crimson","broadcasting"),
          14:("chicago","notredame","eoas"),24:("princeton","cutex","mills")}
    variants={9:["John Stanley Warner"],13:["Sam Bass Warner"],14:["William Lloyd Warner"]}
    scope={r for _,r in PINS.keys()|LITERALS.keys()|EXACT}
    cases={r:(v[0],BOX,v[2],1,v[3],v[4],variants.get(r),v[5],v[6],
              (("army","codes","tech") if r in scope else ())+refs.get(r,()),new.get(r,[])) for r,v in ROWS.items()}
    batch=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=491,access_date=DATE,
                   reviewer="Before OSS: Box 817 career chronology, earlier work and identity limits")

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))
    def revise(key,statement,note,timing,main,context=(),**fields):
        sources=[dict(source_key=P+k) for k in main]+[dict(source_key=P+k,support_type="context_only") for k in context]
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=note,match_notes=note,temporal_assessment=timing,sources=sources,**fields)

    timing="Army intake is an observation date, not a work interval, shop, school or OSS transfer date."
    for r,slug,category in (
        (3,"joseph-j-warman","jewelry and watchmaking"),(4,"adolphe-j-warner","sales agents, except to consumers"),
        (12,"ralph-p-warner","blacksmith, forgerman or hammerman"),(16,"john-c-warnock","student"),
        (19,"charlie-j-warren","general farmer"),(20,"darrell-f-warren","electrician"),
    ):
        note=ROWS[r][5]
        amend("affiliations",slug+"-army-occupation-b1001",end_date=None,
              relationship_type="student" if category=="student" else "unknown",date_precision=timing,
              pre_oss_temporal_basis=OPEN,research_notes=note)
        revise("occupation-"+slug+"-b1001",f"The protected Army observation dated {PINS[491,r][1]} records the category: {category}.",
               note,timing,("army","codes"),("tech",))
    amend("affiliations","eugene-warner-reporter-writer-b1001",end_date=None,pre_oss_temporal_basis=EARLY,
          date_precision="Earlier civilian occupation reported in 1944; exact dates and employer not given.",research_notes=EUGENE)
    revise("occupation-eugene-p-warner-b1001","Warner told the board he had been a civilian reporter and writer.",
           EUGENE,"No publisher, employer, contract or exact work period is given.",("hoover",),("timeline",))
    revise("identity-eugene-p-warner-b1001","The board transcript identifies civilian Eugene P. Warner and his wartime agency chronology.",
           EUGENE,"COI in January 1942 and a later interruption are documented; initial and later OSS appointments remain distinct.",
           ("hoover","timeline"),("index",))

    amend("affiliations","john-warner-390-bomb-group-b1001",organization_key=P+"group",end_date=None,
          pre_oss_temporal_basis="strongly_date_bounded",date_precision="Overseas from May 1944; OSS detail on return in December 1944. Exact end of flight-group assignment unknown.",
          research_notes=JOHN)
    revise("immediate-john-warner-390-bomb-group-b1001","The personal chronology names the 390th Bombardment Group as his last documented operational group before the December 1944 OSS detail.",
           JOHN,"The return from overseas and OSS detail are adjacent in the account; the exact interim administrative posting is not given.",
           ("john-obit",),("cia",))
    amend("affiliations","john-warner-union-trust-b1001",organization_key=P+"bank",employer_name_status="named",
          date_precision="Bank employment 1935–March 1943; first enlisted in July 1942 and began active duty in March 1943.",
          research_notes=JOHN)
    revise("last-civilian-john-warner-union-trust-b1001","Warner reported working for Union Trust Company until entering active duty in March 1943.",
           JOHN,"Last civilian employer before active duty, not before reserve enlistment or immediately before OSS.",
           ("john-obit",),("cia",))
    amend("affiliations","sam-warner-harvard-b1001",organization_key=P+"lawschool",organization_name_as_found="Harvard Law School",
          role_title="Professor of law",employer_name_status="named",start_date="1929",end_date=None,
          last_civilian_pre_service=True,claim_confidence="high",publication_status="published",
          date_precision="Joined in 1929; took a leave for war work. Exact leave date is not stated in the Copyright Office biography.",
          research_notes=SAM)
    revise("employment-sam-warner-harvard-b1001","Harvard reported Warner’s 1929 appointment; the Copyright Office documents his later leave for war work.",
           SAM,"Last documented civilian employer before wartime government work; the WPB-to-OSS sequence is not established.",
           ("copyright","crimson"),("broadcasting",),claim_type="last_civilian_pre_service",claim_confidence="high",publication_status="published")
    amend("affiliations","sam-warner-wpb-b1001",organization_key=P+"wpb",start_date=None,end_date=None,
          date_precision="Wartime assignment; reported as a former post in March 1945. Start and end dates unverified.",research_notes=SAM)
    revise("assignment-sam-warner-wpb-b1001","The Copyright Office and contemporary notice identify Warner as head attorney for WPB compliance.",
           SAM,"Neither source dates the WPB post in relation to the indexed OSS service.",("copyright","broadcasting"))
    amend("affiliations","w-lloyd-warner-uchicago-b1001",organization_key=P+"uchicago",employer_name_status="named",
          end_date=None,claim_confidence="high",publication_status="published",
          date_precision="Chicago faculty from 1935. The overall university span does not document any wartime leave or OSS transition.",
          research_notes=LLOYD)
    revise("employment-w-lloyd-warner-uchicago-b1001","The university archives and faculty notice place Warner on the Chicago faculty from 1935.",
           LLOYD,"Confirmed earlier employment; the exact last civilian job before the indexed OSS activity remains open.",
           ("chicago","notredame"),("eoas",),claim_confidence="high",publication_status="published")
    amend("affiliations","northam-warren-army-b1001",organization_key=P+"army",research_notes=NORTHAM)
    revise("assignment-northam-warren-army-b1001","Princeton identifies the younger Warren’s Army service and rank of major.",
           NORTHAM,"Neither the original posting dates nor the OSS relationship is stated.",("princeton",),("cutex",))

    for r,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        status,note=cases[r][5],cases[r][7]
        if status in {ID,ARCHIVE}:
            u["archival_review_priority"]="high"
        a.update(query_variant_type="box817_documentary_review",
                 query_text=f'"{cases[r][0]}": p. 491/{r}; exact and variant identity, earlier work and assignments.',
                 rejection_reasons=note,candidate_sources_rejected=int(status==ID or r in (7,24,29)))
    EvidenceBundle.model_validate(batch)
    return batch


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-archive",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    cli.add_argument("--output",type=Path,default=OUT)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
