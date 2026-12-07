"""Recheck every printed Box 782 filing, separating jobs, study and service."""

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
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOCATION, DATE, P = 782, "230/86/42/02", "2026-12-07", "b1518-box782-"
OUT = ROOT / f"research/evidence-box782-closeout_batch-1518_{DATE}.json"
OLD = (
    "evidence-page470-471-william-tommaselli-to-andrew-torrielli-review_batch-960_2026-10-29.json",
    "evidence-page471-fulton-torry-to-campbell-townsend-review_batch-961_2026-10-29.json",
)
F, Q, FULL, V, D = "confirmed", "probable", "completed", "verified_employer_found", "documented_prewar_employer_found"
PIN = {
    (470,46):("name_agrees","1943-03-10","016",ENTRY),
    **{(471,r): ("name_agrees",date,code,layout) for r,date,code,layout in (
        (1,"1942-10-26","686",ENTRY),(3,"1942-04-10","138",ENTRY),
        (5,"1943-07-17","999",ENTRY),(9,"1942-02-21","678",ENTRY),
        (10,"1942-07-13","688",ENTRY),(12,"1941-02-26","106",ENTRY),
        (13,"1943-03-24","993",ENTRY),(20,"1942-08-13","602",RES),
        (21,"1943-01-30","031",ENTRY),(22,"1942-12-14","963",ENTRY),
        (25,"1941-01-27","003",ENTRY),
    )},
}
HITS = {(470,46):1, **{(471,r):1 for r in (1,3,7,9,12,13,17,20,21,22,24,25,28,30)},
        (471,5):2,(471,10):9,(471,15):3,(471,26):5}
EXACT_MISSES = frozenset((471,r) for r in (4,6,15,16,26,29))

ALGOT = ("The Swedish legal journal and biographical handbook place Jarl Algot Gustav Törneman's law degree in 1937. "
         "The handbook names Stockholm City Court and STIM on its early chronology. A military history separately names "
         "his Swedish wartime appointment. The unusual name supports a probable candidate, but a signed link to Box 782 "
         "and the date or nature of any OSS relationship remain unknown.")
JACK = ("The protected field is printed for both Jack Torosky and Hagop T Hagopian. The concordant Army card names "
        "Torosky and records an accession on March 10, 1943. This supports the civil-engineer category as a qualified "
        "lead for Torosky only. It does not resolve the shared field or establish an employer.")
ANDREW = ("In the May 1944 OSS board record Andrew J. Torrielli describes a civilian Fordham professorship, earlier "
          "Field Artillery Reserve status, January 1942 Army entry, and recruitment from the G-2 War Department "
          "General Staff. The July 1944 signed OSS correspondence independently corroborates his identity. "
          "Contemporary academic sources distinguish earlier Harvard study and the 1941 book from employment.")
IVAN = ("The Hungarian National Film Institute identifies Iván Törzs as a playwright in Hungary before emigration "
        "in 1939. A television industry directory separately describes Fordham study and prior wartime military "
        "service. The compared Army field did not return an exact card. No named theatre employer or transfer date follows.")
SAMUEL = ("The May 2, 1944 OSS board record names Samuel J. Toscano and says he entered OSS as a civilian in July "
          "1943 before being inducted. The concordant Army card dates accession to July 17 but supplies no earlier work. "
          "The month-level OSS date does not justify reversing that sequence or attributing a pre-OSS employer.")
TOTTORI = ("The exact Army comparison and language-school registry corroborate Calvin A. Tottori's identity. The "
           "veterans' account and museum database place him in the wartime language-school pathway. The Varsity Victory "
           "Volunteers booklet credits him for snapshots, not payroll work or membership by itself; the museum database "
           "lists volunteer service separately. Neither the photo credit nor a later highway job establishes a prior employer.")
TOULMIN = ("The October 1939 Harvard Crimson establishes John E. Toulmin's bank vice presidency. The 1951 Federal "
           "Reserve Bulletin documents later service at that bank. The OSS history puts him in Cairo by summer 1943. "
           "Neither intervening military accession nor continuous civilian employment can be inferred.")
TOVAR = ("Concordia's description of the oral history separates June 1943 ROTC call-up, a Harvard degree awarded in "
         "1944, and Army duty before selection for OSS in 1945. The November 1942 literal reserve lead is unlinked "
         "and does not fix first active duty. Later Sears work is not a pre-OSS affiliation.")
CAMPBELL = ("The protected Army comparison names Campbell Townsend and identifies the architect category. The New "
            "York military museum roster identifies the same unusual name in Troop E, 101st Cavalry at federalization "
            "in September 1940. The dates record different events; neither source gives an architectural employer or "
            "an immediate transfer from that troop to OSS.")

ROWS = {
    (470,44):("Algot Torneman",Q,FULL,Q,D,ALGOT,"Request the original Box 782 papers and dated court and STIM records; confirm whether this is employment or liaison."),
    (470,45):("Norma E Tornquist",U,ARCHIVE,U,ARCHIVE,"Exact and plausible surname variants do not independently identify a wartime person in the sources reviewed.","Find a signed name, wartime location and employment or recruiting form."),
    (470,46):("Jack Torosky",Q,OCC,Q,ID,JACK,"Check both original files and a signed match before resolving the conflicting shared field."),
    (471,1):("Christopher Torper",H,OCC,H,OCC,None,"Find the named shop or industrial employer; check first posting in original orders."),
    (471,2):("Andrew J Torrielli",F,OCC,F,V,ANDREW,"Confirm the exact Fordham faculty term and individual OSS transfer date without inferring either from Army entry."),
    (471,3):("Fulton B Torry",H,OCC,H,OCC,None,"Find the stock-clerk employer; distinguish separate records using more than the identical initialized name."),
    (471,4):("Ivan L Tors",H,FULL,H,FULL,IVAN,"Seek Fordham enrollment and wartime assignment orders; do not infer a studio employer from later credits."),
    (471,5):("Samuel J Toscano",F,ARCHIVE,F,ARCHIVE,SAMUEL,"Request a signed earlier work history and effective interpreter appointment; do not turn service inducted after recruitment into a predecessor."),
    (471,6):("Alvin Toso",F,ARCHIVE,F,ARCHIVE,"The OSS order and Army institutional history independently name Alvin Toso in 1945. The earlier Army field returned no exact card; these sources don't name earlier work or a prior posting.","Find the signed first accession and pre-OSS work history."),
    (471,7):("Louis C Tossy",U,ARCHIVE,U,ID,"One literal card is not linked independently. The neighboring Henri S Tosy filing is separate; no evidence establishes a variant or shared identity.","Compare signed records, branch and earlier work; do not transfer claims from Henri."),
    (471,8):("Henri S Tosy",Q,ARCHIVE,Q,ID,"The French historical reference and archival file pointer document a wartime candidate Henri Tosy. The initialized OSS index and reported alias are not independently joined by a signed record.","Check SHD GR 28 P 4 175/185 and the Box 782 signature for prior work and identity. A candidate alias is not an established variant of the filing."),
    (471,9):("Charles M Toth",H,OCC,H,OCC,None,"Check the exact employer against signed employment and original Army papers; exclude namesakes."),
    (471,10):("Frank S Toth",H,OCC,H,OCC,"Nine literal Army cards share the name. The selected protected-field match dates to July 1942; the other eight cards cannot supply this filing's occupation.",
             "Compare the corroborated July card with two independent signed identifiers before naming a workplace."),
    (471,11):("Gordon K Totten",U,ARCHIVE,U,ARCHIVE,"No independently linked earlier role; do not conflate Totten with neighboring Totton or records lacking the initial.","Find a signed matching file and geographic and work corroboration."),
    (471,12):("Lowell S Totton",H,OCC,H,OCC,None,"Locate the financial institution in a dated directory or signed employment form."),
    (471,13):("Calvin A Tottori",H,ARCHIVE,H,FULL,TOTTORI,"Confirm the OSS effective appointment and check any named civilian employer in the original work history."),
    (471,14):("John E Toulmin",H,V,H,V,TOULMIN,"Find the bank's wartime leave register and signed first Army appointment to establish the last civilian and immediate sequence."),
    (471,15):("Robert J Tousignant",U,ARCHIVE,U,ID,"The exact field missed. Three literal lead records are not independent confirmations of this person, his work or a transfer.","Compare first and middle names and independent geographic or military identifiers in the original file."),
    (471,16):("George H Touslay",U,ARCHIVE,U,ID,"The protected comparison returned no Army entry. Similar surnames do not establish a namesake or a rank.","Verify Touslay against a signed spelling and the original field type."),
    (471,17):("Bernardo H Tovar",H,FULL,H,FULL,TOVAR,"Seek the active-duty orders and Harvard degree conferral; verify the effective OSS transfer."),
    (471,18):("Bernard A Towell",F,ARCHIVE,F,ARCHIVE,"Wartime memoranda corroborate Bernard A. Towell's OSS context. They do not establish a pre-OSS State Department job or the first appointment.","Seek an earlier dated signed employment statement."),
    (471,19):("James A Tower",U,ARCHIVE,U,ARCHIVE,"An initialized common name and uncorroborated matches do not establish a workplace.","Find the signed full name plus two corroborating identifiers."),
    (471,20):("James M Towle",H,OCC,H,OCC,None,"Find the bakery or contractor and the date of effective active duty; reserve accession alone is not activation."),
    (471,21):("Frank M Towne",H,OCC,H,OCC,None,"Find the named school and exact title in district staffing records or the prior-work form."),
    (471,22):("Hazen A Towne",H,OCC,H,OCC,None,"Identify the factory from direct papers rather than assigning an employer based on the factory-work category."),
    (471,24):("Marion Towns",U,ARCHIVE,U,ID,"One literal lead is not matched independently to the filing; a different surname spelling is not corroboration.","Establish the signed name and another identifier before linking any service."),
    (471,25):("Campbell Townsend",H,OCC,H,OCC,CAMPBELL,"Check specific Army orders and architectural practice records; the later or older Townsend namesakes do not identify a firm."),
    (471,26):("James B Townsend",U,ARCHIVE,U,ID,"The exact field missed. Five literal cards require independent identification; none can substitute for the failed comparison.","Require corroboration beyond the complete initialized name and obtain the signed service and work history."),
    (471,27):("Jeannette R Townsend",U,ARCHIVE,U,ARCHIVE,"Variants and common-name civilian hits do not confirm this initialized filing or a pre-OSS job.","Check signed given names and wartime department or hiring file."),
    (471,28):("Leo H Townsend",U,ARCHIVE,U,ID,"A literal card alone does not corroborate the index match or a workplace.","Check signed full name and first posting before attributing a job."),
    (471,29):("Milton E Townsend",U,ARCHIVE,U,ID,"No exact or literal Army record corroborated the printed filing; this does not establish civilian status.","Check the protected field type and signed earlier affiliation."),
    (471,30):("Orlan W Townsend",U,ARCHIVE,U,ID,"One literal lead is not independently joined to the OSS filing; a retrospective namesake listing is not work evidence.","Seek signature or another contemporaneous identifier and dated work or posting."),
}

CATEGORIES = {
    (470,46):("jack-torosky-b960","Civil engineers"),(471,1):("christopher-torper-b960","Blacksmiths, forgemen and hammermen"),
    (471,3):("fulton-b-torry-b961","Stock clerks"),(471,9):("charles-m-toth-b961","Semiskilled machine-shop and related occupations"),
    (471,10):("frank-s-toth-b961","Semiskilled occupations in mechanical treatment of metals"),
    (471,12):("lowell-s-totton-b961","Financial institution clerks"),
    (471,20):("james-m-towle-b961","Semiskilled occupations in production of bakery products"),
    (471,21):("frank-m-towne-b961","Secondary-school teachers and principals"),
    (471,22):("hazen-a-towne-b961","Unskilled nonprocess occupations in manufacturing"),
    (471,25):("campbell-townsend-b961","Architects"),
}


def occupation_note(pos):
    _,date,_,layout=PIN[pos]
    event="reserve accession (not activation)" if layout==RES else "Army accession"
    return (f"The Army card records {event} on {date} and the civilian category {CATEGORIES[pos][1]}. "
            "It does not name an employer, give exact dates of civilian work, or establish when OSS service began.")


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    old=[load_old(f) for f in OLD]
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=470",archival_identifier="RG 226, Entry A1-224, Box 782",
             locator="Printed p. 470, rows 44–46."),
        dict(idx,key=P+"index471",stable_url=idx["stable_url"]+"#page=471",archival_identifier="RG 226, Entry A1-224, Box 782",
             locator="Printed p. 471, rows 1–22 and 24–30. Townlsey in row 23 is printed Box 783."),
        dict(idx,key=P+"index187",stable_url=idx["stable_url"]+"#page=187",archival_identifier="RG 226, Entry A1-224, Box 304",
             locator="Printed p. 187 row 44, distinct Hagop T Hagopian filing. Protected field withheld."),
        dict(army,key=P+"army",locator="Box 782 exact and bounded literal comparisons; protected values withheld."),
        dict(tech,key=P+"tech",locator="Physical pp. 44–46; accession dates, name fields and reserve layout."),
        dict(codes,key=P+"codes",locator="Civilian occupational categories; not employers, dates of work or military duties."),
    ]
    originals={
        "sweden":"fhs-algot-torneman-b960","digital":"digitaltmuseum-algot-torneman-b960","ifz":"ifz-andrew-torrielli-b960",
        "book":"cinii-andrew-torrielli-b960","almanac":"international-tv-almanac-ivan-tors-b961",
        "toscano":"hoover-samuel-toscano-b961","toso":"nara-alvin-toso-b961","tosy":"cnd-castille-henri-tosy-b961",
        "registry":"java-calvin-tottori-b961","crimson":"harvard-crimson-john-toulmin-b961","toulmin-oss":"temple-john-toulmin-b961",
        "tovar-obit":"washington-post-bernardo-tovar-b961","towell":"nara-bernard-towell-b961",
        "campbell":"ny-military-museum-campbell-townsend-b961",
    }
    for k,orig in originals.items():
        doc=dict(prior_item(old,"sources",orig),key=P+k)
        if k=="registry":
            doc.update(stable_url="https://www.javadc.org/MISLS%20Registry%2002-02-03.pdf#page=157",
                       locator="Record row 5919, Savage February 1944 notation. Protected field withheld.")
        if k=="sweden":
            doc.update(locator="Printed p. 90; undated roster names notarie Algot Törneman.")
        if k=="campbell":
            doc.update(locator="Campbell Townsend row, Troop E of 101st Cavalry, federalization dated September 23, 1940; not a full assignment chronology.")
        docs.append(doc)
    for v in (
        ("svjt","https://svjt.se/svjt/1938/182","Juridiska examina höstterminen 1937",None,
         "Svensk Juristtidning","1938","Lund degree listings; Jarl Algot Gustav Törneman in the December 1937 class.",C),
        ("vemd","https://runeberg.org/vemardet/1967/0952.html","Vem är det: Svensk biografisk handbok, 1967",None,
         "P. A. Norstedt & Söners Förlag / Project Runeberg","1967","Printed p. 936; Törneman entry, 1937 Lund and court, STIM 1940.",C),
        ("stim","https://www.stim.se/en/about-us/get-to-know-stim/our-history","Stim’s history: Music and copyright since 1923",None,
         "Stim",None,"Founding paragraphs; historical expanded name, not evidence of Törneman's specific job.",B),
        ("torrielli-board","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=6",
         "OSS board proceedings, 4 May 1944",None,"Office of Strategic Services / Hoover Institution Library & Archives","1944-05-04",
         "HIA-GOODFELLOW-4-A-9-9-9, PDF image 6; Torrielli entry, Fordham professorship and War Department G-2 before OSS.",A),
        ("atlantica","https://italic.org/wp-content/ResearchLibrary/Atlantica/AtlanticaAug1933.pdf#page=30",
         "Atlantica, August 1933",None,"Atlantica / Italic Institute of America digital copy","1933-08",
         "Printed p. 174; Harvard commencement report identifies Andrew J. Torrielli and distinguishes honors from paid work.",C),
        ("woodstock","https://web.bc.edu/jsdc/jsl/wlet_19390601.pdf#page=34",
         "Homer on Park Avenue",None,"Woodstock Letters / Boston College Jesuit Digital Special Collections","1939-06-01",
         "Printed p. 136; names Andrew J. Torrielli as a Harvard doctoral candidate.",C),
        ("hungary","https://cinemap.nfi.hu/en/journey/torzs-ivan","Ivan Tors (Iván Törzs)",None,
         "National Film Institute of Hungary",None,"Life story; playwright in Hungary before the 1939 emigration.",B),
        ("nisei","https://history.army.mil/portals/143/Images/Publications/catalog/70-99-1.pdf#page=422",
         "Nisei Linguists: Japanese Americans in the Military Intelligence Service During World War II","James C. McNaughton",
         "U.S. Army Center of Military History","2006","Printed p. 404; identifies T.Sgt. Alvin Toso in wartime OSS service, not earlier work.",C),
        ("java","https://javadc.org/media/document/java-advocate/JAVA-Advocate-Winter-2015.pdf#page=5",
         "OSS Detachment 101, China, Burma, India Theater","Ralph Yempuku","Japanese American Veterans Association","2015",
         "Printed p. 5; first-person account identifies Tottori in the MIS contingent before departure in August 1944.",C),
        ("nikkei","https://discovernikkei.org/en/resources/military/13694/?page=610&view=print",
         "Japanese American Military Experience Database: Calvin A. Tottori",None,"Japanese American National Museum / Discover Nikkei",
         None,"Service entry identifies Savage February 1944 and distinguishes the Varsity Victory Volunteers.",B),
        ("vvv-book","https://digicoll.lib.berkeley.edu/record/171909/files/cubanc6714_b317w02_0467.pdf#page=40",
         "Varsity Victory Volunteers: commemorative booklet","Yutaka Nakahata, editor","The Bancroft Library, University of California, Berkeley",None,
         "Printed p. 40; acknowledgment credits snapshots, not employment or roster membership.",C),
        ("fed","https://fraser.stlouisfed.org/title/federal-reserve-bulletin-62/may-1951-21197/fulltext",
         "Federal Reserve Bulletin, May 1951",None,"Board of Governors of the Federal Reserve System / FRASER","1951-05",
         "Credit Restraint Committee notice; bank vice presidency at a later date, identity and chronology context only.",A),
        ("oral","https://digitalcommons.csp.edu/hmong-studies_hohp/38/",
         "Interview with B. Hugh Tovar","Paul Hillmer","Concordia University, St. Paul Hmong Oral History Project","2007-08-15",
         "Item 38; repository abstract separates ROTC active duty, degree, wartime Army assignments, and OSS selection.",B),
        ("towell-1944","https://www.archives.gov/files/research/jfk/releases/104-10218-10012.pdf#page=52",
         "Office memorandum to Bernard A. Towell, October 6, 1944","Margaret A. Stewart","National Archives","1944-10-06",
         "PDF image 52; name and dated wartime government context, not an earlier appointment.",A),
        ("tosy-lead","https://www.plan-sussex-1944.net/fr/pdf/infiltrations_en_france-2026.pdf#page=163",
         "Chronological register of wartime records, 2026 revision",None,"Plan Sussex", "2026",
         "PDF image 163; indexed Henri Tosy and French archival reference SHD GR 28 P 4 175/185. Underlying French file not yet reviewed.",C),
    ):
        docs.append(source(P+v[0],*v[1:]))

    ids={
        "cb":"ff767772-f69c-59af-b658-248aca13e509","harvard":"e5f0072c-47a7-55f0-9c05-800e8f04a008",
        "fordham":"ae2222d9-7459-5e70-9693-3347fec179bb","army":"24cec6d5-c3cc-5dc4-b8c9-10ef805535e9",
        "usaaf":"1f99d980-7cae-503a-8dff-1f22944ad578","bank":"518870c1-c117-5f3c-b672-d88273a593d6",
        "war":"68b6bdd1-e6c1-5a60-8752-8c7c6ef8f961","misls":"939e34d7-609e-50bb-b0b4-c967399c81a1",
    }
    orgs=[existing_org(db,P+k,oid) for k,oid in ids.items()]
    for key,name,type_,sector,city,country,note in (
        ("lund","Lund University","university","academia_and_research","Lund","Sweden","Historical university, not a court employer."),
        ("city-court","Stockholms rådhusrätt","municipal court","state_or_local_government","Stockholm","Sweden","Historical court named in the handbook; no exact title or modern successor asserted."),
        ("stim","Svenska Tonsättares Internationella Musikbyrå","music rights association","labor_nonprofit_and_religion","Stockholm","Sweden","STIM is the historical acronym; association history verifies expansion but not his title."),
        ("vvv","Varsity Victory Volunteers","volunteer civic labor unit","labor_nonprofit_and_religion",None,"United States","Civilian volunteer-unit relationship, distinct from Army enlistment, paid work, and publication credits."),
        ("cavalry","101st Cavalry Regiment","Army unit","military",None,"United States","Historically listed as Troop E, 101st Cavalry; unit-level roster does not establish continuity to OSS."),
    ):
        orgs.append(dict(key=P+key,canonical_name=name,historical_name=name,organization_type=type_,sector=sector,
                         city=city,country=country,normalization_notes=note))

    extra={
        (470,44):[
            result("lund","Lunds universitet","Law degree candidate; qualifying examination recorded","student","medium",C,
                   "Law examination listed December 1937",EARLY,"The legal journal lists Jarl Algot Gustav Törneman among the 1937 Lund examinees.",
                   "Education, not payroll; the index match is still probable.",("svjt","vemd"),("digital",),end="1937"),
            result("city-court","Stockholms rådhusrätt","Court service; exact appointment not named","government_assignment","medium",C,
                   "Listed in 1937; exact dates unknown",EARLY,"The biographical handbook reports Törneman working at Stockholm City Court in 1937.",
                   ALGOT,("vemd",),("svjt","sweden"),start="1937"),
            result("stim","STIM","Staff work reported; title unknown","employment","medium",C,
                   "Listed in 1940; exact dates unknown",OPEN,"The biographical handbook lists STIM in 1940 for Jarl Algot Gustav Törneman.",
                   ALGOT,("vemd",),("stim","digital"),start="1940",field="named"),
        ],
        (471,2):[
            result("fordham","Fordham University","Professor of Romance Languages","employment","confirmed",A,
                   "Before Army entry on January 15, 1942; appointment dates not stated",EARLY,
                   "The OSS interview records that Andrew J. Torrielli had been a professor of Romance Languages at Fordham University.",
                   "This is the last named civilian job before military service in the interview. Army entry is not the university resignation date.",
                   ("torrielli-board",),("ifz",),last=True,field="named"),
            result("war","War Department General Staff, G-2","G-2 staff assignment, New York","military_assignment","confirmed",A,
                   "After January 1942 Army entry; exact OSS transfer date unknown","explicit_immediate",
                   "The OSS interview records Torrielli's recruitment from G-2 of the War Department General Staff.",
                   "The source explicitly identifies the preceding assignment; it does not date its start or the effective OSS transfer.",
                   ("torrielli-board",),("ifz",),immediate=True,location=("New York","New York","United States")),
            result("army","Field Artillery Reserve","Field Artillery Reserve; entered active Army service in 1942","military_assignment","high",A,
                   "Reserve service before Army entry on January 15, 1942",EARLY,
                   "The OSS interview dates entry into the Army from the Field Artillery Reserve to January 15, 1942.",
                   "The earlier reserve relationship does not prove a posting or full-time service during his professorship.",
                   ("torrielli-board",),end="1942-01-15"),
            result("harvard","Harvard University","Undergraduate and later doctoral candidate","student","high",C,
                   "Undergraduate honors in 1933; candidate described in a 1939 publication",EARLY,
                   "Atlantica records Harvard graduation honors for Torrielli, and Woodstock Letters calls him a Harvard doctoral candidate.",
                   "These reports support study. The 1941 Harvard-issued book is not evidence of university employment.",
                   ("atlantica","woodstock"),("book",)),
        ],
        (471,13):[
            result("misls","Military Intelligence Service Language School","Military language training at Camp Savage","military_assignment","high",B,
                   "Camp Savage class in February 1944; effective OSS appointment day unknown",EARLY,
                   "The MIS school register and museum database place Calvin A. Tottori at Camp Savage in February 1944.",
                   "Military training precedes the later OSS service described; it is neither a preceding employer nor a proven immediate posting.",
                   ("registry","nikkei"),("java","army"),end="1944-02",location=("Savage","Minnesota","United States")),
            result("vvv","Varsity Victory Volunteers","Volunteer affiliation reported","volunteer","medium",B,
                   "Unit was inactivated January 31, 1943; individual dates unverified",EARLY,
                   "The Japanese American National Museum database lists Calvin A. Tottori with the Varsity Victory Volunteers.",
                   "The booklet credits him for photographs. It is not an individual membership roster or a payroll record.",
                   ("nikkei",),("vvv-book","java")),
        ],
        (471,25):[
            result("cavalry","Troop E, 101st Cavalry","Troop listed at federalization","military_assignment","medium",B,
                   "Roster dates federalization to September 23, 1940; later posting sequence unknown",EARLY,
                   "The New York State Military Museum roster lists Campbell Townsend in Troop E of the 101st Cavalry.",
                   CAMPBELL,("campbell",),("army","tech"),start="1940-09-23"),
        ],
    }
    refs={
        (470,44):("sweden","digital","svjt","vemd","stim"),(470,46):("index187",),
        (471,2):("torrielli-board","atlantica","woodstock","ifz","book"),
        (471,4):("almanac","hungary"),(471,5):("toscano",),(471,6):("toso","nisei"),(471,8):("tosy","tosy-lead"),
        (471,13):("registry","java","nikkei","vvv-book"),(471,14):("fed","crimson","toulmin-oss"),
        (471,17):("oral","tovar-obit"),(471,18):("towell","towell-1944"),(471,25):("campbell",),
    }
    variants={(470,44):[],(471,2):["Andrew Joseph Torrielli"],(471,4):["Iván Törzs","Ivan Tors"],(471,8):[]}
    batch=None
    for page in (470,471):
        cases={}
        for pos,(name,_,prior,identity,status,note,action) in ROWS.items():
            if pos[0]!=page:
                continue
            cases[pos[1]]=(name,BOX,prior,1,identity,status,variants.get(pos),note or occupation_note(pos),
                           f"Box 782: {action}",("army","tech")+refs.get(pos,())+(("index471",) if page==471 else ()),
                           extra.get(pos,[]))
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                      reviewer="Before OSS: Box 782 work, schooling, reserve chronology and identity review")
        if batch is None:
            batch=part
        else:
            for k in ("affiliations","claims","person_updates","research_attempts"):
                batch[k].extend(part[k])

    def amend(table,key,**kw):
        batch[table].append(dict(prior_item(old,table,key),**kw))

    def cite(key,statement,timing,support,context=(),**kw):
        amend("claims",key,claim_text=statement,evidence_excerpt=None,evidence_paraphrase=statement,
              identity_match_assessment=statement,match_notes=statement,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context],**kw)

    for pos,(stem,label) in CATEGORIES.items():
        key,suffix=stem.rsplit("-",1)
        note=occupation_note(pos)
        if pos==(470,46):
            note=JACK+" "+note
        elif pos==(471,10):
            note+=" The other eight literal cards cannot support this filing's occupation."
        amend("affiliations","army-occupation-"+stem,role_title=label,relationship_type="unknown",employer_name_status=None,
              start_date=None,end_date=None,date_precision="Category observed at accession; actual work dates unknown.",
              research_notes=note,pre_oss_temporal_basis=OPEN)
        cite(f"occupation-{key}-army-{suffix}",note,"The card does not date civilian work or an OSS appointment.",
             ("army","codes"),("tech",)+(("index187",) if pos==(470,46) else ()))

    cite("identity-jack-torosky-army-b960",JACK,"The matched 1943 card does not explain why the field is shared.",
         ("index","index187","army"),("tech",))
    cite("identity-andrew-torrielli-b960",ANDREW,"The wartime interview establishes the sequence without an exact OSS transfer date.",
         ("index471","torrielli-board","ifz"),("book","atlantica","woodstock"))
    cite("occupation-andrew-torrielli-author-b960",
         "Andrew J. Torrielli's study of Italian travelers appeared in Harvard Studies in Romance Languages in 1941.",
         "Authorship is an earlier scholarly activity, not employment by Harvard or a contract start date.",
         ("book",),("atlantica","woodstock","torrielli-board"))
    cite("identity-samuel-toscano-b961",SAMUEL,"The chronology in the board document distinguishes civilian recruitment and subsequent induction.",
         ("index471","toscano","army"),("tech",))
    cite("identity-alvin-toso-b961",ROWS[(471,6)][5],"The documents are wartime corroboration, not a date of prior Army accession.",
         ("index471","toso"),("nisei","army"))
    cite("identity-henri-tosy-b961",ROWS[(471,8)][5],"The historical register's underlying dossier is a precise request, not an inspected earlier appointment.",
         ("index471","tosy"),("tosy-lead",))
    cite("identity-calvin-tottori-b961",TOTTORI,"The registry and dated Army entry do not establish an exact OSS appointment date.",
         ("index471","army","registry","nikkei"),("java","vvv-book"))
    cite("identity-bernard-towell-b961",ROWS[(471,18)][5],"The 1944 and 1945 memoranda do not date his earlier work.",
         ("index471","towell","towell-1944"))

    amend("affiliations","algot-torneman-cbyran-b960",organization_key=P+"cb",research_notes=ALGOT,
          date_precision="Wartime roster; individual appointment and departure not stated.")
    cite("wartime-algot-torneman-cbyran-b960",
         "A Swedish military history names the candidate Algot Törneman on a wartime C-byrån roster.",
         ALGOT,("sweden",),("vemd","svjt"))
    amend("affiliations","ivan-tors-fordham-b961",organization_key=P+"fordham",role_title="Fordham student",
          date_precision="Fordham study reported after 1939 emigration; no dated enrollment or employment verified.",research_notes=IVAN)
    cite("prewar-ivan-tors-fordham-b961","The trade directory identifies Fordham study for Ivan Tors.",
         IVAN,("almanac",),("hungary",))
    amend("affiliations","ivan-tors-usaaf-b961",organization_key=P+"usaaf",role_title="Wartime military service, reported",
          immediate_pre_oss=False,pre_oss_temporal_basis=OPEN,research_notes=IVAN)
    cite("immediate-ivan-tors-usaaf-b961","The trade directory reports U.S. Army Air Forces service for Ivan Tors before OSS work.",
         IVAN,("almanac",),("hungary","army"),claim_type="other_pre_oss_affiliation")
    amend("affiliations","ivan-tors-playwright-b961",start_date=None,end_date=None,
          date_precision="Playwright before the reported 1939 emigration; dates of individual work unknown.",research_notes=IVAN)
    cite("occupation-ivan-tors-playwright-b961","The Hungarian National Film Institute identifies Iván Törzs as a playwright in Hungary.",
         IVAN,("hungary","almanac"))

    amend("affiliations","john-toulmin-bank-b961",organization_key=P+"bank",start_date=None,end_date=None,
          last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,role_title="Vice president",
          date_precision="Documented in October 1939; exact hire and separation dates unknown.",research_notes=TOULMIN)
    cite("last-civilian-john-toulmin-bank-b961","The October 10, 1939 Harvard Crimson names John E. Toulmin as a First National Bank of Boston vice president.",
         TOULMIN,("crimson",),("fed","toulmin-oss"),claim_type="other_pre_oss_affiliation")
    amend("affiliations","bernardo-tovar-harvard-b961",organization_key=P+"harvard",end_date="1944",research_notes=TOVAR,
          date_precision="Student/ROTC before June 1943 call-up; degree awarded in 1944.",
          role_title="Student and ROTC cadet; degree awarded while in service")
    cite("prewar-bernardo-tovar-harvard-b961","Tovar studied at Harvard and was called to active duty from ROTC in June 1943; the university degree followed in 1944.",
         TOVAR,("oral",),("tovar-obit","army"))
    amend("affiliations","bernardo-tovar-army-b961",organization_key=P+"army",role_title="Army service; later second lieutenant",
          start_date="1943-06",end_date=None,pre_oss_temporal_basis="explicit_immediate",research_notes=TOVAR,
          date_precision="ROTC group called to active duty June 1943; selected for OSS in 1945.")
    cite("immediate-bernardo-tovar-army-b961","Tovar's interview description places earlier active Army assignments directly before his selection for OSS in 1945.",
         TOVAR,("oral","tovar-obit"),("army",))

    for pos,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        row_notes=a["research_notes"]
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if pos in {(470,44),(470,46),(471,5),(471,8),(471,10),(471,15),(471,26)} else priority
        if pos in variants:
            u["replace_name_variants"]=True
        a.update(key=f"{P}attempt-{pos[0]}-{pos[1]}",query_variant_type="box782_documentary_review",
                 query_text=f'"{ROWS[pos][0]}": Box 782 p. {pos[0]}/{pos[1]}; index, bounded Army comparison, prior citations and applicable institutional evidence.',
                 rejection_reasons=row_notes,candidate_sources_rejected=int(pos in {(470,45),(470,46),(471,4),(471,6),
                   (471,7),(471,8),(471,10),(471,13),(471,14),(471,15),(471,16),(471,17),(471,24),(471,26),(471,27),
                   (471,28),(471,29),(471,30)}))

    EvidenceBundle.model_validate(batch)
    verify_cohort(db,archive,box=BOX,location=LOCATION,
                  printed={pos:PrintedRow(v[0],v[1]) for pos,v in ROWS.items()},pinned=PIN,literal=HITS,
                  exact_misses=EXACT_MISSES,shared_matches=frozenset({(470,46)}))
    return batch


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    a=parser.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,a.army_archive,a.started,a.completed)
    a.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
