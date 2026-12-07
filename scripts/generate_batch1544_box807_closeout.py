"""Review Box 807 without treating administrative dates, repeats or literal hits as proof."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import re
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import AMB, CON, CON_STATUS, Q, coded, row
from scripts.generate_batch1536_box800_closeout import existing_from
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, DATE, LOCATION, P = 807, "2026-12-07", "230/86/42/06", "b1544-box807-"
OUT = ROOT / f"research/evidence-box807-closeout_batch-1544_{DATE}.json"
OLD = ("evidence-page484-ovito-vlasic-to-lou-bernard-voigt-review_batch-988_2026-10-30.json",
       "evidence-page485-voiles-to-von-meyerfeld-review_batch-989_2026-10-30.json",
       "evidence-page485-von-moltke-to-vournas-review_batch-990_2026-10-30.json")
EMP, EARLIER = "verified_employer_found", "documented_prewar_employer_found"
VOIGT = ("The historic-district nomination and Black Mountain College history independently identify Lou Bernard "
         "Voigt as the designer and educator. The nomination identifies Skidmore, Owings & Merrill's wartime engagement "
         "and dates the move to Washington and OSS design work to 1944. The sources do not state his employment end "
         "date, effective OSS start or whether any other job intervened. SOM remains a documented named employer, "
         "not a verified immediate predecessor or last civilian employer.")
BRETZEL = ("The USDA Graduate School bulletins identify Nathalie Von Bretzel as an OSS research assistant and report "
           "that she taught at National Park Junior College. A historic survey dates the school's closure to 1942, "
           "but not her departure. Without a dated OSS appointment in the same period, the teaching is a documented "
           "former job, not a verified pre-OSS sequence. The summer course listing falls alongside her OSS role and "
           "does not establish an earlier federal appointment or a separate salary.")
BREVERN = ("The University of Washington’s 1937–38 catalog names Maxim von Brevern on its political science faculty. "
           "The American Political Science Review reports his autumn-quarter leave from that university to work at "
           "the Institute for Advanced Study, consistent with its September–December 1941 member record. "
           "The Carnegie index corroborates the middle initial C. None directly links the academic to the OSS jacket.")
VOGT = ("The printed protected field is shared by Bert D Vogt and Bert D Voot. The December 1942 Army Reserve card "
        "agrees with the Vogt spelling only. It does not independently establish common identity, active-duty dates or a job.")
VOLOSEN = ("The shortened printed field is shared with a separate Walter M Kuznecoff filing. The padded probe "
           "produced no Army observation. A same-name career could not establish an identity bridge for either filing.")
LIETH = ("A published 1980 letter places a John Von der Lieth as U.S. vice consul in Gothenburg on January 1, 1944. "
         "That supports a plausible consular assignment, not an independently matched OSS identity or sequence. "
         "Earlier and later exact-name results were not used as occupational evidence.")

ROWS = {
    (484,37):row("Vance V Vogel","The padded comparison missed. The April 1941 Army name observation does not independently connect this filing to Vance V Vogal in Box 806 or provide a named job.",
                 "Compare the signed Vogel and Vogal jackets and a second service or civil record.",prior=AMB,status=ID),
    (484,38):coded("Edgar Voges","The protected April 1942 card supplies a chauffeurs and drivers category. It is not attributed to the separately filed unnumbered Edgar Voges or a later academic namesake.",
                   "Seek a signed civilian employer and the first Army assignment."),
    (484,39):row("Edgar Voges","The unnumbered filing shares a printed name and an Army literal with the first Edgar filing, but the literal alone cannot bridge this separate record.",
                 "Compare both signed files before adopting the preceding filing’s dates or occupation.",prior=AMB,status=ID),
    (484,40):row("Bert D Vogt",VOGT,"Compare both signed jackets and the Reserve enlistment or active-duty order.",prior=CON,old=CON_STATUS),
    (484,41):row("George R Vogt","Two 1942 Army literals specify different civilian categories and different card types. Neither is independently linked to the unnumbered filing.",
                 "Find the signed middle name and service data; require two independent identity corroborators.",status=ID),
    (484,42):coded("Lawrence R Vogt","The March 1942 protected Army entry records decorators and window dressers. The May 1945 literal is not independently matched, and no named store or firm is documented.",
                   "Find a dated store directory, signed appointment and pre-OSS assignment."),
    (484,43):coded("Robert J Vogt","The September 1942 protected record records elevator operators. Four other dated same-name Army observations do not identify this person’s site or employer.",
                   "Seek the actual employer and corroborating identifiers; do not adopt another literal card."),
    (484,44):row("Edgar H Voight","The protected field missed. The differently printed Edgar Voges filings and later Voight references do not bridge this individual.",
                 "Verify the signed name, original identifier and a second dated record.",status=ID),
    (484,45):row("John P Voight","Variant spelling and multiple namesake results did not establish a dated workplace and wartime identity for the unnumbered filing.",
                 "Recover the signed full name and an independently dated role."),
    (484,46):row("Lou Bernard Voigt",VOIGT,"Find SOM payroll or project dates and a dated OSS appointment before asserting the immediate or final position.",prior=H,old=EMP),
    (485,1):row("Alice Voiles","The unnumbered filing and same-surname or surname-variant leads did not identify a signed work history or independently dated appointment.",
                "Obtain the full signed identity and look for a contemporaneous work record."),
    (485,2):row("John F Vokestaitis","The full-field comparison missed and literal or surname variants yielded no independently linked dated work.",
                "Verify the signed spelling and original written field, then corroborate the earlier job.",status=ID),
    (485,3):coded("Joseph C Vokoun Jr.","The protected August 1942 card records general office clerks. The postwar directory’s namesake and separately initialized federal employee are not assigned to his prewar career.",
                  "Find the original employment statement and distinguish the junior from other Vokoun records."),
    (485,4):row("Arthur W Volck","An October 1942 name observation is not tied to the shorter printed field. The postwar Ohio deed-index result supplies neither a service bridge nor a prewar employer.",
                "Seek the original commission or signed Army record before adopting any occupation.",status=ID),
    (485,5):row("Harold F Volk","A September 1941 same-name Army observation lacks a protected or signed bridge. Other Volk military records cannot be distinguished by name alone.",
                "Compare branch and two independently supported identifiers before assigning a dated role.",status=ID),
    (485,6):row("William J Volk","The July 1946 protected match dates to after OSS. The same-name June 1942 observation is unconfirmed for this record and is not used to infer earlier work.",
                "Find signed wartime service and original employer information before using the earlier observation.",prior=H),
    (485,7):row("Ernest W Volkmar","Exact and variant searches produced no independent match linking this unnumbered record to a dated earlier role.",
                "Check full signed name, wartime branch and earlier work."),
    (485,8):row("Daniel E Volm","The padded comparison missed. A March 1941 Army name candidate lacks a corroborating signed identity and earlier work chronology.",
                "Verify the printed field and independent civilian and wartime identifiers before using the candidate.",status=ID),
    (485,9):row("Gerald Volm","The short unnumbered filing remains unresolved; another Volm’s Army lead does not supply an identity or employer for Gerald.",
                "Seek a signed full name and independently dated employment."),
    (485,10):row("James Volosen",VOLOSEN,"Review both signed jackets and confirm which protected field, if either, belongs to the earlier records.",prior=CON,old=CON_STATUS),
    (485,11):coded("Mario H Volpe","The protected September 1942 Army card records lawyers and judges. A later New Jersey legal proceeding identifies a same-name attorney, but it neither supplies the pre-service firm nor establishes self-employment.",
                   "Identify the signed pre-service workplace or practice and the commission or first wartime assignment."),
    (485,12):row("William Volpe","The protected March 1943 Army observation agrees in name, but the entry does not provide a usable civilian category. Other William Volpe biographies do not fill that gap.",
                 "Seek original employer history and dated initial and OSS assignments.",prior=H),
    (485,13):row("Elmer Volton","Variants produced no signed wartime-to-civilian link; sound-alike names do not identify the person.",
                 "Verify the printed spelling and obtain an independently dated prior job."),
    (485,14):row("Frederick G Voltz","Initialized name and phonetic variants did not corroborate an earlier employer or distinguish wartime namesakes.",
                 "Recover full name, wartime unit and a dated earlier appointment."),
    (485,15):row("Joseph Voltz","The title Capt. does not distinguish among similarly named wartime people; no supported earlier employer was found.",
                 "Find the signed commission, branch and work chronology; keep Frederick separate."),
    (485,16):row("Nathalie A Von Bretzel",BRETZEL,"Locate a dated National Park Junior College staff roster and the original OSS employment record.",prior=H,old=EARLIER,status="needs_temporal_review"),
    (485,17):row("Maxim C Von Brevern",BREVERN,"Compare the signed OSS file with the University of Washington and Carnegie papers before upgrading the match.",prior=Q,status=ID),
    (485,18):row("John Von Der Lieth",LIETH,"Find a contemporary State Department posting and the signed OSS record to establish identity and timing.",prior=Q,status=ID),
    (485,29):row("Joseph Vona","The padded comparison missed; the three dated Army literals represent competing name observations. None is adopted as the earlier job.",
                 "Find two independent corroborators and the original protected field before assigning work.",status=ID),
    (485,30):coded("Roy P Vonel","The protected December 1942 Army entry records an athletics and sports-officials category. The cemetery listing corroborates a wartime Army lead but identifies no club, league or employer.",
                   "Seek the occupation affidavit and a dated sports directory or appointment."),
    (485,36):row("Bert D Voot",VOGT,"Check the original spelling and compare the two signed records without adopting Vogt’s reserve observation for Voot.",prior=CON,old=CON_STATUS),
}
ATTEMPTS = {(485,r):n for r,n in ((1,2),(2,2),(3,2),(4,3),(6,2),(8,2),(10,2),(11,2),(12,2),(36,3))}
PINS = {(p,r):(match,day,code,layout) for p,r,match,day,code,layout in (
    (484,38,"name_agrees","1942-04-24","736",ENTRY),(484,40,"name_agrees","1942-12-04","475",RES),
    (484,42,"name_agrees","1942-03-06","043",ENTRY),(484,43,"name_agrees","1942-09-19","295",ENTRY),
    (485,3,"name_agrees","1942-08-31","105",ENTRY),(485,6,"name_agrees","1946-07-16","480",ENTRY),
    (485,11,"name_agrees","1942-09-14","022",ENTRY),(485,12,"name_agrees","1943-03-03","999",ENTRY),
    (485,30,"name_agrees","1942-12-03","057",ENTRY),(485,36,"name_conflict","1942-12-04","475",RES),
)}
LITERAL = {(p,r):n for p,r,n in (
    (484,37,1),(484,38,1),(484,39,1),(484,40,1),(484,41,2),(484,42,2),(484,43,5),
    (485,3,1),(485,4,1),(485,5,1),(485,6,2),(485,8,1),(485,11,1),(485,12,1),(485,29,3),(485,30,1),
)}
EXACT = frozenset({(484,44),(485,2)})
PADDED = frozenset({(484,37),(485,8),(485,10),(485,29)})
SHARED = frozenset({(484,40),(485,36)})
FIELDS = {(484,42):("S/Sgt",""),(485,4):("1st Lt.",""),(485,15):("Capt.","")}


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    old=[load_old(f) for f in OLD]
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=485",
             archival_identifier="RG 226, Entry A1-224, Box 807",
             locator="Printed p. 484 rows 37–46; p. 485 rows 1–18, 29–30 and 36; protected fields withheld."),
        dict(army,key=P+"army",locator="Box 807 protected-field comparisons and independently bounded Army name observations."),
        dict(tech,key=P+"tech",locator="Army records distinguish intake, Reserve enrollment and civilian category; dates are not job dates."),
        dict(codes,key=P+"codes",locator="Historical civilian categories, not employers or work intervals."),
    ]
    for k,key in (
        ("historic-voigt","nps-hollin-hills-voigt-b988"),("usda","usda-graduate-school-bulletin-1945-b989"),
        ("ias","ias-maxim-von-brevern-b989"),("lieth","air-force-magazine-john-von-der-lieth-b989"),
    ):
        docs.append(dict(prior_item(old,"sources",key),key=P+k))
    for k,url,title,creator,repo,date,locator,q in (
        ("bmc-bio","https://bmcyearbook.org/bio/lou-voigt","BMC Yearbook Biographies: Lou Bernard Voigt",None,
         "BMC Yearbook","", "Biographical note: Illinois degree, Harvard design education, Black Mountain faculty and wartime work.",B),
        ("bmc43","https://collection.ashevilleart.org/objects-1/info/6589?page=1&sort=9","Black Mountain College Announcements 1943–4",
         "Black Mountain College","Asheville Art Museum","1943",
         "Faculty listing: Lou Bernard Voigt, botany and landscape architecture; Harvard M.L.A.",A),
        ("tclf","https://www.tclf.org/pioneer/lou-bernard-voigt","Lou Bernard Voigt",
         "The Cultural Landscape Foundation","The Cultural Landscape Foundation",None,
         "Pioneer biography: 1939 University of Illinois degree, Harvard study, 1942–43 teaching and wartime design.",B),
        ("summer","https://upload.wikimedia.org/wikipedia/commons/0/0a/Summer_program_%28IA_CAT31333598003%29.pdf#page=11",
         "Graduate School, U.S. Department of Agriculture: Summer program","Graduate School, U.S. Department of Agriculture",
         "U.S. Department of Agriculture; Internet Archive copy",None,
         "Faculty biography and course listing: Nathalie Von Bretzel, earlier National Park Junior College teaching, prior diploma and then-current OSS position.",A),
        ("national-park-campus","https://tile.loc.gov/storage-services/master/pnp/habshaer/md/md1500/md1503/data/md1503data.pdf#page=92",
         "National Park Seminary: Historic American Buildings Survey","Historic American Buildings Survey","Library of Congress",None,
         "HABS MD-1503, campus acquisition and the 1942 end of school operation; no individual staff dates.",B),
        ("uw","https://www.washington.edu/students/gencat/archive/GenCat1937-38v1.pdf#page=183",
         "University of Washington General Catalog, 1937–1938","University of Washington","University of Washington","1937",
         "General Studies lists Maxim von Brevern teaching political science; the faculty roster also lists his appointment.",A),
        ("apsr","https://www.cambridge.org/core/services/aop-cambridge-core/content/view/5A64452CDACCE6EB16F35C0CFACC4A26/S0003055400041691a.pdf/personal_and_miscellaneous.pdf#page=3",
         "Personal and Miscellaneous","American Political Science Review","American Political Science Association / Cambridge University Press","1941",
         "University of Washington leave notice for Dr. Maxim von Brevern to undertake work at the Institute for Advanced Study.",C),
        ("carnegie","https://library.columbia.edu/content/dam/libraryweb/locations/rbml/carnegie/CEIP%20Indices%20PDF.pdf#page=1489",
         "Indices of the Carnegie Endowment for International Peace Records",None,"Columbia University Libraries",None,
         "PDF image 1489, Maxim C. von Brevern entry: name and filing pointer, not proof of an employer.",B),
        ("volpe-court","https://dspace.njstatelib.org/server/api/core/bitstreams/0fb7290c-1f0b-4076-9323-01beda470713/content#page=7",
         "New Jersey state proceeding: appearance of Mario H. Volpe",None,"New Jersey State Library",None,
         "PDF image 7 names an attorney with the same initialized name; context only, not a pre-service employment source.",A),
        ("vonel-cemetery","https://www.interment.net/data/us/tx/bexar/ftsamnat/v/ft_sam_v04.htm",
         "Fort Sam Houston National Cemetery: Surnames V",None,"Interment.net, cemetery data transcription",None,
         "Roy P. Vonel entry; corroborative military context, no civilian employer.",C),
    ):
        docs.append(source(P+k,url,title,creator,repo,date or None,locator,q))
    orgs=[existing_from(db,old,k) for k in ("skidmore-owings-merrill-b988","black-mountain-college-b988",
                                            "national-park-junior-college-b989","institute-for-advanced-study-b989")]
    for k,oid in (
        ("illinois","43e2ed32-130f-5604-9973-b99d09d4c8be"),("harvard","45ddf347-21c6-59f5-a8ae-517418adf941"),
        ("uw","594f9bda-f97b-5210-9d92-b622487fbf34"),("state","613feed5-c272-5dde-b6a4-c31ba002c6af"),
    ):
        orgs.append(existing_org(db,P+k,oid))
    additions={
        (484,46):[
            result("illinois","University of Illinois","Undergraduate student (B.S. 1939)","student","high",B,
                   "Degree year 1939; dates of attendance not specified.",EARLY,
                   "The historic-district nomination and college biography give a University of Illinois B.S. in 1939.",
                   "Education, not paid employment or an OSS predecessor.",("historic-voigt","bmc-bio"),("tclf",),end="1939"),
            result("harvard","Harvard University Graduate School of Design","Graduate student (Master of Landscape Architecture)","student","high",B,
                   "Graduate qualification documented before wartime teaching; exact attendance dates not established.",EARLY,
                   "The historic-district nomination records Voigt’s Harvard Master of Landscape Architecture.",
                   "The 1943–44 faculty notice corroborates the graduate degree. This is education, not employment.",
                   ("historic-voigt","bmc43"),("bmc-bio",)),
        ],
        (485,16):[
            result(None,None,"Junior-college diploma (institution not named)","student","high",A,
                   "Retrospectively listed in the USDA program; date and institution not supplied.",OPEN,
                   "The USDA faculty biography lists a junior-college diploma in St. Petersburg without specifying an institution.",
                   "A credential, not teaching at that school. The exact city jurisdiction and individual dates are unstated.",
                   ("summer",),("usda",),location=("St. Petersburg",None,None)),
        ],
        (485,17):[
            result("uw","University of Washington","Political science faculty member (qualified identity)","employment","medium",A,
                   "Named in the 1937–38 catalog and on leave during the autumn 1941 quarter; appointment end date unknown.",EARLY,
                   "The University of Washington catalog records Maxim von Brevern teaching political science; the journal reports his leave for academic work at IAS.",
                   "Documented earlier faculty work for the scholar. Neither its exact end nor the scholar’s wartime link to the OSS filing is established.",
                   ("uw","apsr"),("ias","carnegie"),location=("Seattle","Washington","United States"),field="named"),
        ],
        (485,18):[
            result("state","U.S. consulate, Gothenburg","U.S. vice consul (qualified identity)","government_assignment","medium",C,
                   "Reported in Gothenburg in January 1944; posting start and end dates unverified.",OPEN,
                   "The 1980 Air Force Magazine letter names John Von der Lieth as U.S. vice consul in Gothenburg on January 1, 1944.",
                   "A retrospective report of diplomatic service, not proof of this filing’s prior post or OSS accession.",
                   ("lieth",),location=("Gothenburg",None,"Sweden")),
        ],
    }
    refs={(484,46):("historic-voigt","bmc-bio","bmc43","tclf"),(485,11):("volpe-court",),
          (485,16):("usda","summer","national-park-campus"),(485,17):("ias","uw","apsr","carnegie"),(485,18):("lieth",),(485,30):("vonel-cemetery",)}
    scope=set(PINS)|set(LITERAL)|EXACT|PADDED
    batch=None
    for page in (484,485):
        cases={r:(v[0],BOX,v[2],ATTEMPTS.get((pg,r),1),v[3],v[4],None,v[5],v[6],
                  (("army","tech","codes") if (pg,r) in scope else ())+refs.get((pg,r),()),additions.get((pg,r),[]))
               for (pg,r),v in ROWS.items() if pg==page}
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                      reviewer="Before OSS: Box 807 earlier employment, school, and separate conflicting filings")
        if batch is None:
            batch=part
        else:
            for k in ("affiliations","claims","person_updates","research_attempts"):
                batch[k].extend(part[k])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def citations(*support,context=()):
        return [dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context]

    def revise(key,statement,match,timing,support,context=(),**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=match,match_notes=match,temporal_assessment=timing,
              sources=citations(*support,context=context),**fields)

    for page,r,stem,aff_key,claim_key,id_key,category in (
        (484,38,"edgar-voges","edgar-voges-army-category-b988-row38","occupation-edgar-voges-b988-row38","identity-edgar-voges-army-b988-row38","chauffeurs and drivers"),
        (484,42,"lawrence-r-vogt","lawrence-r-vogt-army-category-b988-row42","occupation-lawrence-r-vogt-b988-row42","identity-lawrence-r-vogt-army-b988-row42","decorators and window dressers"),
        (484,43,"robert-j-vogt","robert-j-vogt-army-category-b988-row43","occupation-robert-j-vogt-b988-row43","identity-robert-j-vogt-army-b988-row43","elevator operators"),
        (485,3,"joseph-c-vokoun-jr","joseph-c-vokoun-jr-army-category-b989-row3","occupation-joseph-c-vokoun-jr-b989-row3","identity-joseph-c-vokoun-jr-army-b989-row3","general office clerks"),
        (485,11,"mario-h-volpe","mario-h-volpe-army-category-b989-row11","occupation-mario-h-volpe-b989-row11","identity-mario-h-volpe-army-b989-row11","lawyers and judges"),
        (485,30,"roy-p-vonel","roy-p-vonel-army-category-b990","claim-roy-p-vonel-army-category-b990","identity-roy-p-vonel-b990","athletes, sports instructors and sports officials"),
    ):
        note=ROWS[(page,r)][5]
        _,day,_,_=PINS[(page,r)]
        timing="The reported date is Army intake, not a verified civilian work interval, named workplace, or OSS transfer."
        amend("affiliations",aff_key,start_date=None,end_date=None,relationship_type="unknown",employer_name_status=None,
              pre_oss_temporal_basis=OPEN,date_precision=timing,research_notes=note)
        revise(claim_key,f"The reviewed Army observation dated {day} records the civilian category: {category}.",
               note,timing,("army","codes"),("tech",)+refs.get((page,r),()))
        revise(id_key,note,note,timing,("index","army"),("tech",)+refs.get((page,r),()))
    for r,stem in ((6,"william-j-volk"),(12,"william-volpe")):
        note=ROWS[(485,r)][5]
        revise(f"identity-{stem}-army-b989-row{r}",note,note,"The matched Army card does not establish an earlier employer.",
               ("index","army"),("tech",))

    amend("affiliations","lou-bernard-voigt-som-b988",start_date=None,end_date=None,immediate_pre_oss=False,last_civilian_pre_service=False,
          pre_oss_temporal_basis=EARLY,date_precision="Wartime design work; government design work is reported in 1944, but studio dates are not stated.",
          employer_name_status="named",research_notes=VOIGT)
    revise("immediate-lou-bernard-voigt-som-b988",
           "The nomination documents Voigt’s named wartime design engagement with Skidmore, Owings & Merrill and later OSS work.",
           VOIGT,"No exact handoff or last civilian employer is specified.",("historic-voigt","tclf"),("bmc-bio",),
           claim_type="other_pre_oss_affiliation")
    revise("last-civilian-lou-bernard-voigt-som-b988",
           "Voigt’s design work at Skidmore, Owings & Merrill is supported; the employer’s end date and any intervening position remain unverified.",
           VOIGT,"Earlier wartime work; do not treat it as immediately before OSS or as his proven last civilian position.",
           ("historic-voigt","bmc-bio"),("bmc43",),claim_type="other_pre_oss_affiliation")
    amend("affiliations","lou-bernard-voigt-black-mountain-b988",
          date_precision="The nomination dates teaching to September 1942–September 1943; the 1943–44 announcement lists his faculty role.",
          research_notes=VOIGT)
    revise("earlier-lou-bernard-voigt-black-mountain-b988",
           "The nomination dates Voigt’s Black Mountain College teaching to 1942–43. The college announces him as faculty in botany and landscape architecture.",
           VOIGT,"Earlier teaching, separate from his education and studio work.",("historic-voigt","bmc43"),("tclf",))
    revise("identity-lou-bernard-voigt-nps-b988",VOIGT,VOIGT,"Both the teaching and the named studio precede his documented OSS design career.",
           ("index","historic-voigt","bmc43","bmc-bio"))
    amend("affiliations","nathalie-von-bretzel-national-park-b989",employer_name_status="named",research_notes=BRETZEL,
          pre_oss_temporal_basis=OPEN,
          date_precision="Named as former teaching in USDA biographies; the campus closed in 1942, but her individual dates are unstated.")
    revise("earlier-nathalie-von-bretzel-national-park-b989",
           "Two USDA Graduate School publications identify National Park Junior College as an earlier teaching appointment.",
           BRETZEL,"Named employment is documented; its timing relative to the specific OSS accession is not established.",
           ("usda","summer"),("national-park-campus",))
    revise("identity-nathalie-von-bretzel-usda-b989",BRETZEL,BRETZEL,"The contemporary program gives her then-current position and earlier teaching, not an effective transfer date.",
           ("index","usda","summer"),("national-park-campus",))
    amend("affiliations","maxim-von-brevern-ias-b989",research_notes=BREVERN)
    revise("earlier-maxim-von-brevern-ias-b989",
           "IAS records Maxim von Brevern as a member in fall 1941, and the journal reports leave from the University of Washington for that work.",
           BREVERN,"The Princeton membership does not establish an employer or direct OSS transfer.",("ias","apsr"),("uw","carnegie"))
    revise("identity-maxim-von-brevern-ias-b989",BREVERN,BREVERN,
           "The exact expanded scholarly timeline is plausible, but the wartime file still needs an independent signed linkage.",("index","ias","apsr","uw","carnegie"))
    revise("identity-context-john-von-der-lieth-b989",LIETH,LIETH,"The exact reported diplomatic post is dated, but the handoff and OSS record are unconfirmed.",
           ("index","lieth"))
    revise("identity-conflict-james-volosen-b989",VOLOSEN,VOLOSEN,"Neither the padded miss nor names alone assigns a civilian chronology.",
           ("index","army"),("tech",))
    revise("identity-bert-d-voot-b990",VOGT,VOGT,"The Reserve observation does not identify an earlier job or active-duty date.",
           ("index","army"),("tech",))

    for pos,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[pos]
        if status in {ARCHIVE,ID,CON_STATUS}:
            u["archival_review_priority"]="high"
        a.update(key=f"{P}attempt-{pos[0]}-{pos[1]}",query_variant_type="box807_documentary_review",
                 query_text=f'"{name}": Box 807 p. {pos[0]}/{pos[1]}; initialized variants, earlier appointments and dated wartime links.',
                 rejection_reasons=note,candidate_sources_rejected=int(status in {ID,CON_STATUS} or pos in {(484,38),(484,43),(485,3),(485,6),(485,11)}))
        if pos==(484,40):
            batch["claims"].append(dict(key=P+"vogt-voot-conflict",person_id=u["person_id"],claim_type="identity",
                    claim_text=VOGT,evidence_paraphrase=VOGT,identity_match_assessment=VOGT,match_notes=VOGT,
                    temporal_assessment="A Reserve observation does not date employment or an active-duty assignment.",
                    source_quality=A,claim_confidence="conflicting",publication_status="conflicting",
                    sources=citations("index","army",context=("tech",))))

    def distinct_positions(*positions):
        ids=[]
        for pg,r in positions:
            (pid,)=db.execute("""SELECT person_id FROM person_source_links JOIN source_records USING(source_record_id)
                                 WHERE source_page=? AND source_row_number=?""",(pg,r)).fetchone()
            ids.append(pid)
        if len(set(ids))!=len(ids):
            raise ValueError("Reviewed separate filings are already linked; require direct review before replay.")

    distinct_positions((484,31),(484,37))
    distinct_positions((484,38),(484,39),(484,44))
    distinct_positions((484,40),(485,36))
    printed=dict(FIELDS)
    for r,rank in ((3,""),(11,"1st Lt.")):
        (note,)=db.execute("SELECT notes_raw FROM source_records WHERE source_page=485 AND source_row_number=?",(r,)).fetchone()
        if not re.fullmatch(r"ASN [0-9]{3}",note or ""):
            raise ValueError("Previously inspected abbreviated note no longer matches the expected format.")
        printed[485,r]=(rank,note)
    verify_cohort(db,archive,box=BOX,location=LOCATION,
                  printed={pos:PrintedRow(v[0],v[1],*printed.get(pos,("",""))) for pos,v in ROWS.items()},
                  pinned=PINS,literal=LITERAL,exact_misses=EXACT,padded_misses=PADDED,
                  shared_misses=frozenset({(485,10)}),shared_matches=SHARED,
                  spelling_checks={(484,40):("VOGT","BERT","D"),(485,36):("VOGT","BERT","D")})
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
