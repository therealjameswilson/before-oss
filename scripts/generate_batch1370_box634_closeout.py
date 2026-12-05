"""Box 634: document prior work and distinguish overlap from direct succession."""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, IDENTITY, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, LOC = "2026-12-05", 634, "230/86/39/02"
P = "b1370-box634-"
OUT = ROOT / f"research/evidence-box634-closeout_batch-1370_{DATE}.json"
REVIEWER = "Before OSS: Box 634 documentary review"
H, U, CF = "high_confidence", "unresolved", "conflicting"
EARLY, OPEN = "documented_prewar", "temporal_relation_uncertain"
CONFLICT, EMP, ROLE = "conflicting_sources", "documented_prewar_employer_found", "occupation_only_found"
RATHBUN, RAVENEL, RAWSKI, RAZRAN, READ = 38442, 38503, 38508, 38523, 38527
READ_MATCH = "Penn's finding aid and the AHA memorial identify the same distinctive-name historian, Penn faculty appointment and wartime intelligence assignment; the official OSS history corroborates the COI service."
PENN = "Penn documents the 1934 faculty appointment and 1941–1942 leave for federal work, not termination of his Penn job. The paid AHA position overlapped. Neither the exact start of leave nor a uniquely last civilian employer is established."
QUEENS = "Queens College documents faculty employment beginning in 1940, and the original 1942 JAMA letter identifies its psychology department. The separate OSS consultancy is not dated precisely. The evidence does not establish a departure, direct transfer or uniquely last civilian employer."
COLUMBIA = "The institutional account describes earlier lecturer and research associate roles. The contemporary 1938 article identifies Razran at Columbia. The reference accounts disagree on the end of the Columbia affiliation, so no end date or exclusive transition to Queens College is assigned."
SKIDMORE = "Rathbun earned her degree in 1943, before joining in November. The Army account records an unsuccessful application to the WAVES after graduation. It does not establish Navy service or her employment or status for the entire intervening period. Skidmore is a school here, not an employer."
RAWSKI_MATCH = "Micgiel explicitly links the distinctive OSS name Tadeusz Rawski to Tadeusz Hahn and cites the wartime project file. The regional history repeats the alias, but is not necessarily independent. Its Polish rank differs from the index label; the original jackets have not been compared."
RAVENEL_MATCH = "The club roster identifies Daniel Ravenel with a USNR designation, consistent with the same-named commander and OSS officer identified in the Navy history. The roster does not date his naval activation."

# Each tuple freezes printed name/rank plus the reviewed disposition and next check.
CASES = {
    38433: ("Alfred M Rasero","Pvt",H,TEMPORAL,("army","code-170"),"Army intake records an accountants-and-auditors category, not a credential or firm.","Find his named accounting employer and first posting."),
    38434: ("Lee Rashall","",U,ARCHIVE,(),"The unusual indexed spelling, without rank or a corroborating identifier, does not establish a prior job.","Verify the full signed name, locality and occupation in the jacket."),
    38435: ("Dale M Raska","Pfc",H,TEMPORAL,("army","code-172"),"The exact Army match has a general farm-hand category, not a named farm or owner.","Find the original civilian employer statement and dates of first duty."),
    38436: ("George P Rasmussen","Cpl",H,TEMPORAL,("army","code-172"),"The Army card gives a guards-and-watchmen category. The printed photogra note does not establish paid photography work.","Check the named guard employer, original note and signed duty dates."),
    38437: ("Wilton M Rasmussen","T/5",U,ARCHIVE,("army",),"The Army comparison has no exact hit; the adjacent Rasmussen is not interchangeable.","Check the original identifier and civilian work declaration."),
    38438: ("Charles Rata","Cpl",H,TEMPORAL,("army","code-174"),"Exact name and protected field match an Army card with a broad mechanical metal-treatment category, not a named workplace.","Find the plant or workshop and the earliest dated wartime assignment."),
    38439: ("Charles B Ratchford","Capt",U,ARCHIVE,("army",),"The optional padded Army check yields no match. Earlier work of similar-name people is unassigned.","Find original commission, branch and signed employer declaration."),
    38440: ("Edward G Ratcliffe","",U,ARCHIVE,(),"The unranked filing lacks a corroborating name variant or independent occupational match.","Find locality, appointment date and exact earlier employer."),
    38441: ("William H Rath","T/Sgt",H,TEMPORAL,("army","code-174","timeline"),"The exact Army match gives June 1941 entry and a boilermaker category; no shop or specific military assignment is named.","Check the referenced record, named boilermaker employer and later OSS orders."),
    RATHBUN: ("Virginia Rathbun","CAF-5","confirmed",ROLE,("skidmore","rathbun-photo","army-rathbun"),
              "The official OSS caption identifies Virginia Rathbun; Skidmore and the Army independently identify the graduate and her November 1943 OSS entry. "+SKIDMORE,
              "Find any documented paid work or other status between college graduation and November 1943."),
    38443: ("Seymour A Rattenberg","T/Sgt",CF,CONFLICT,("army",),"A differently named Army card uses the same protected field, which is also shared in the index. No employment or service details are assigned from it.","Compare the original service papers in both index jackets before using either candidate."),
    38444: ("Eleanor M Rattigan","",U,ARCHIVE,(),"No independent wartime identifier establishes which possible civilian record belongs to this filing.","Check the signed OSS intake and locality before using a namesake's work history."),
    38445: ("Joan L Rattner","CAF-4",U,ARCHIVE,(),"Civilian grade alone identifies neither profession nor employer.","Find the signed application, any documented name variant and prior payroll employer."),
    38446: ("Michael Ratushni","Cpl",H,TEMPORAL,("army","code-174"),"The exact Army card records a general nonprocess manufacturing category. No plant or specialty is established.","Read the earlier employment statement and first Army and OSS orders."),
    38501: ("Clement Rault","2nd Lt",U,ARCHIVE,(),"The printed name and rank do not resolve any proposed French or American military namesake.","Find the commission and branch before assigning nationality, jobs or military roles."),
    38502: ("Pierre Ravarre","S/Lt",H,ARCHIVE,("shd",),"The French archive inventory corroborates the distinctive name and officer-grade context. It does not name an earlier civilian employer or date a predecessor assignment.","Compare GR 28 P 4 175-175 with the original jacket and first posting."),
    RAVENEL: ("Daniel Ravenel","Comdr",H,TEMPORAL,("club","navy"),RAVENEL_MATCH,"Seek the dated Charleston club minutes, civilian work declaration and naval activation order. Do not project later travel work backward."),
    38504: ("Joseph D Ravette","",U,ARCHIVE,(),"The unranked filing has no verified independent military or civilian match.","Read original intake papers for the complete name, locality and previous work."),
    38505: ("David Rawle","Cpl",H,TEMPORAL,("army","code-171","timeline"),"The exact Army card gives a miscellaneous manager/official category. Its June 1942 intake predates formal OSS, not COI; no employer or direct transfer follows.","Find the named organization and dated first unit or COI/OSS paperwork."),
    38506: ("John M Rawlins","Pvt",H,TEMPORAL,("army","code-304"),"The Army card records the amended student code in August 1944, without identifying a school or the date he joined OSS.","Find the school, attendance dates and first assignments."),
    38507: ("Edward Rawlinson","",U,ARCHIVE,(),"No rank or other independent marker connects an earlier employer to this filing.","Find the original signed identity and locally corroborated workplace."),
    RAWSKI: ("Tadeusz Rawski","Sgt","probable",IDENTITY,("micgiel","chojnice","microfilm"),RAWSKI_MATCH,"Compare the indexed OSS folder and RG 226, Entry 210, Box 5, Folder 29. Verify the rank, Polish assignment and dates before calling anything immediate."),
    38509: ("Charles A Rawson","Lt. Col",U,ARCHIVE,(),"Rank and name variants do not establish a particular civilian career from the prior attempts.","Obtain original commission, branch and another corroborating identifier."),
    38510: ("Ann Ray","",U,ARCHIVE,(),"The short unranked name does not distinguish the known pool of similar names.","Obtain the complete signed name and locality before assigning previous work."),
    38511: ("Bridget Ray","",U,ARCHIVE,(),"The index does not establish an appointment, locality or independently matched earlier employer.","Check original application and contemporary name variants."),
    38512: ("David Ray","",U,ARCHIVE,("army",),"The optional padded Army check finds no hit, and name alone does not resolve the filing.","Use the jacket to verify two independent corroborating identifiers."),
    38513: ("Elsie C Ray","CAF-4",U,ARCHIVE,(),"Civilian grade and middle initial do not identify the prewar office or employer.","Find the signed appointment and earlier payroll affiliation."),
    38514: ("Eugene A Ray","Pvt",CF,CONFLICT,("army",),"An exact-field Army card is under a different name; its date and work code are withheld from this filing.","Compare the signed intake and original protected field to distinguish the people."),
    38515: ("George E Ray","T/4",CF,CONFLICT,("army",),"The exact-field Army hit has a different name and falls after OSS. The clipped note is not evidence of photography employment.","Check the original index fields and prior wartime work, not the later Army card."),
    38516: ("Louis W Ray","",U,ARCHIVE,(),"The common unranked name does not secure an earlier workplace or branch.","Check full name, dated appointment and locality against civilian directories."),
    38517: ("Helen J Raynolds","",U,ARCHIVE,(),"The indexed Raynolds spelling is retained; Reynolds profiles do not establish an identity or earlier employer.","Find contemporary signed spellings and the prior civilian office."),
    38518: ("Clara M Raynor","CAF-5",U,ARCHIVE,(),"Neither the record label nor the civilian grade supplies an occupation or independent corroboration.","Identify the record referred to, appointment and previous employment."),
    38519: ("Maud M Raynsford","",U,ARCHIVE,(),"Alternative spellings are discovery leads rather than a resolved prewar identity.","Verify the signed spelling and locality before attributing earlier work."),
    38520: ("C P Rayon","",U,ARCHIVE,(),"The many prior attempts have not substantiated a full name or earlier position for the initials-only entry.","Read the original jacket first; do not expand the initials from a namesake."),
    38521: ("Faris N Razook","Capt",U,ARCHIVE,("billboard",),"A 1947 trade report identifies a similar-name litigant and describes an alleged earlier copyright transaction. It establishes neither a prior employer nor an independent wartime identity match.","Compare the officer's commission and earlier work statement before using the candidate."),
    38522: ("Thomas D Razovich","2nd Lt",U,ARCHIVE,(),"Similar spellings do not independently verify the officer or prior employer.","Check signed name, prior commission and civilian occupation."),
    RAZRAN: ("Gregory S Razran","",H,EMP,("queens","jama","columbia","judaica"),
             "The institutional profile identifies the distinctive-name psychologist's OSS consulting. The 1942 author byline gives the exact middle initial and the same Queens College psychology affiliation. "+QUEENS,
             "Find a dated OSS consulting appointment and Columbia and Queens personnel records before assigning a uniquely last employer."),
    38524: ("Francis R. M. Rea","",U,ARCHIVE,(),"Both printed middle initials are preserved. The record notation does not verify a namesake.","Retrieve the underlying record and seek independent civilian corroboration."),
    38525: ("Leo M Rea","",U,ARCHIVE,(),"The printed filing establishes neither an earlier occupation nor an employer.","Seek signed nonmedical appointment and previous-employment papers only."),
    38526: ("Barbara H Read","P-3",U,ARCHIVE,(),"This federal grade is not a prior job title. No employment is borrowed from the other Read filings.","Verify the exact civilian appointment and independently corroborate the prior employer."),
    READ: ("Conyers Read","P-8",H,"verified_employer_found",("aha","minutes","penn","oss-history","timeline","chicago"),READ_MATCH+" The AHA and Penn roles overlapped before the COI assignment.","Check the exact COI reporting and Penn leave dates and the AHA handover; do not infer the last civilian appointment."),
    38528: ("Mary J Read","P-2",U,ARCHIVE,(),"The civilian grade does not distinguish namesakes or give a prior occupation.","Find the signed original appointment and dated prior employer documentation."),
    38529: ("Norman W Read","Pfc",H,TEMPORAL,("army",),"The exact November 1942 Army match predates the verified amendment defining student code 992. The intake date is retained without that code interpretation.","Find the signed civilian occupation and first military unit."),
    38530: ("Roby C Read","CAF-11",U,ARCHIVE,(),"This administrative grade is not proof of a previous salary, post or employing organization.","Check the original appointment and independent earlier work record."),
}
NOTES = {38436:"photogra",38441:"Record",38502:"French",38515:"photogra",38518:"Record",38524:"Record",38527:"photogra"}
OLD_STATUS = {38443:CONFLICT,38514:CONFLICT,38515:CONFLICT,RATHBUN:ROLE,RAZRAN:"verified_employer_found",READ:"verified_employer_found"}
OLD_N = {38433:5,38509:5,38520:14,READ:4}
ARMY = {
    38433:("1942-08-18","001","Accountants and auditors",170),
    38435:("1943-03-12","316","Farm hands, general farms",172),
    38436:("1943-04-26","261","Guards and watchmen, except crossing watchmen",172),
    38438:("1942-08-13","688","Occupations in mechanical treatment of metals, not elsewhere classified",174),
    38441:("1941-06-09","683","Boilermakers",174),
    38446:("1943-07-14","965","Nonprocess occupations in manufacturing, not elsewhere classified",174),
    38505:("1942-06-04","097","Managers and officials, not elsewhere classified",171),
    38506:("1944-08-09","992","Student",304),
    38529:("1942-11-05","992",None,None),
}
CONFLICT_HITS = {38443:("180641","137"),38514:("260744","583"),38515:("291046","373")}
NO_HITS = {38437,38439,38512}
PAD = {38439,38512}


def verify_inputs(db, archive):
    # Protect the sensitive printed note; verify all other reviewed notes literally.
    rows = db.execute("""SELECT source_page*100+source_row_number,display_name,COALESCE(rank_raw,''),
       CASE WHEN source_page=385 AND source_row_number=25 THEN '' ELSE COALESCE(notes_raw,'') END,archive_location
       FROM source_records WHERE box_number=? ORDER BY source_page,source_row_number""",(BOX,)).fetchall()
    if rows != [(k,v[0],v[1],NOTES.get(k,""),LOC) for k,v in CASES.items()]:
        raise ValueError("Recheck Box 634 printed names, notes and bounds.")
    matches={100*m["page"]+m["row"]:m for m in compare(db,archive,384,385,True,True)["rows"]
             if 100*m["page"]+m["row"] in CASES}
    expected={k:[("name_agrees",datetime.fromisoformat(d).strftime("%d%m%y"),c,"enlistment")] for k,(d,c,*_) in ARMY.items()}
    expected.update({k:[("name_conflict",d,c,"enlistment")] for k,(d,c) in CONFLICT_HITS.items()})
    if set(matches) != set(expected)|NO_HITS:
        raise ValueError("Recheck which Box 634 fields can be compared.")
    for k,m in matches.items():
        actual=[(r["name_alignment"],r["army_entry_date_code"],r["civilian_occupation_code"],
                 r["private_card_context"]["layout"]) for r in m["matches"]]
        kind="seven_digit_zero_padded_lead" if k in PAD else "exact_eight_digit"
        if (m["comparison_basis"],m["shared_identifier"],actual)!=(kind,k==38443,expected.get(k,[])):
            raise ValueError(f"Recheck the Army comparison at {k//100}/{k%100}.")


def roles(k):
    if k==READ:
        return [
            result("aha","American Historical Association","Executive secretary (part-time)","employment","high",B,
                   "1933–1941, by year",EARLY,"The AHA memorial dates Read's part-time executive-secretary service from 1933 to 1941; annual minutes record paid reappointment in 1941.",
                   "The position overlapped with Penn teaching. The projected AHA transition does not establish the exact last day of work or when COI service began.",
                   ("aha","minutes"),("penn",),start="1933",end="1941",field="named"),
            result("chicago","University of Chicago","History instructor and later professor","employment","high",B,
                   "Started in 1910; professor by 1919; leave in 1920",EARLY,
                   "The AHA memorial documents Chicago history teaching from 1910; the university's contemporary staff list names Read in history.",
                   "The 1920 leave does not establish an employment termination date.",("aha","chicago"),
                   start="1910",field="named",location=("Chicago","Illinois","United States")),
            result("princeton","Princeton University","Instructor","employment","medium",B,"Academic year 1909–1910",EARLY,
                   "The AHA memorial identifies one year as an instructor at Princeton before Read went to Chicago.",
                   "No contemporary personnel appointment or exact day was located for Princeton.",("aha",),
                   start="1909",end="1910",field="named",location=("Princeton","New Jersey","United States")),
        ]
    if k==RAVENEL:
        return [result("club","Propeller Club of Charleston","President","professional_affiliation","high",B,
                       "Roster term 1941–1942",EARLY,"The club names Daniel Ravenel as its president in 1941–1942.",
                       "A maritime association presidency is not proof of employment or a paid position. The printed reserve designation does not establish activation or the timing of the OSS transfer.",
                       ("club",),("navy",),start="1941",end="1942",location=("Charleston","South Carolina","United States"))]
    if k==RAWSKI:
        return [result("german-army","German army","Conscripted soldier","military_assignment","medium",C,
                       "Dates reported in a study citing wartime project files",EARLY,
                       "Micgiel reports that Tadeusz Hahn, recorded in wartime sources as Tadeusz Rawski, was conscripted into the German army in March 1942 and surrendered to Allied troops in June 1944.",
                       "This describes compulsory service, not voluntary enlistment or civilian employment. The account predates his documented OSS-associated activity but does not establish the immediate predecessor assignment; original rank and index linkage remain to be checked.",
                       ("micgiel",),("chojnice","microfilm"),start="1942-03-24",end="1944-06-16")]
    if k not in ARMY:
        return []
    day,code,label,image = ARMY[k]
    early=k in (38441,38505)
    limits=("The date predates COI and OSS. Neither transfer orders nor first unit are established." if k==38441
            else "The date predates formal OSS but not COI. Neither transfer orders nor first unit are established." if early
            else "The date is Army intake, not a first OSS appointment or evidence of a direct transfer.")
    values=[result("army","U.S. Army","Army enlistment (unit unknown)","military_assignment","high" if early else "medium",A,
                   "Exact Army intake date",EARLY if early else OPEN,f"The exact protected-field and name match dates Army entry to {day}.",
                   limits,("army","tech"),("timeline",) if early else (),start=day)]
    if label is not None:
        values.append(result(None,None,label+" (Army civilian category)","student" if code=="992" else "unknown","medium",A,
                             "Category recorded at Army intake",EARLY if early else OPEN,
                             f"The matched Army intake records civilian category {code}: {label}.",
                             "The category does not identify an employer, school or job dates.",
                             ("army",f"code-{image}")))
    return values


def documents(p,page):
    idx,army,tech,codes=official()
    first,last = (33,46) if page==384 else (1,30)
    docs = [dict(index_doc(idx,p,page,first,BOX),locator=f"Printed p. {page}, rows {first}–{last}; protected fields withheld"),
            dict(army,key=p+"army",locator=f"Box 634 printed page {page}; protected Army comparison"),
            dict(tech,key=p+"tech",locator="Physical images 44–46; standard enlistment layout")]
    for image in sorted({v[3] for k,v in ARMY.items() if k//100==page and v[3]}):
        docs.append(dict(codes,key=p+f"code-{image}",stable_url=codes["stable_url"]+f"#page={image}",locator=f"Physical codebook image {image}"))
    specs=[("timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
            "COI created July 1941; OSS created June 1942",A)]
    if page==384:
        specs += [
            ("skidmore","https://www.skidmore.edu/news/2019/0307-virginia-stuart.php","Skidmore alumna did espionage work during World War II",None,"Skidmore College","2019-03-07","Graduation and November 1943 OSS entry",B),
            ("rathbun-photo","https://catalog.archives.gov/id/542171","Virginia Rathbun wartime OSS photograph caption",None,"National Archives","1944-07-09","NAID 542171; identity context only",A),
            ("army-rathbun","https://www.dvidshub.net/news/580465/virginia-rathbun-joins-oss-nov-1943","Virginia Rathbun Joins the OSS (NOV 1943)",None,"U.S. Army Intelligence Center of Excellence via DVIDS","2026-12-01",
             "Opening account; Skidmore degree, unsuccessful WAVES application and November OSS entry",B),
        ]
    else:
        specs += [
            ("shd","https://afmd.org/files/images/Glossaire/SHDGR_28P4.pdf","Archives des services spéciaux: GR 28 P 4",None,"Service historique de la Défense; association mirror",None,"GR 28 P 4 175-175, Pierre Ravarre",A),
            ("club","https://www.propellerclubchs.com/past-presidents","Past Presidents",None,"Propeller Club of Charleston",None,"1941–1942 term, Daniel Ravenel and USNR designation",B),
            ("navy","https://ncisahistory.org/wp-content/uploads/2020/10/A-CENTURY-OF-US-NAVAL-INTELLIGENCE-compressed.pdf#page=356","A Century of U.S. Naval Intelligence","Wyman H. Packard","Office of Naval Intelligence; Naval Historical Center","1996","Printed p. 336, OSS and Navy identity context",A),
            ("micgiel","https://www.universitas.com.pl/en/books/1167-project-eagle-polscy-wywiadowcy-w-raportach-i-dokumentach-wojennych-amerykanskiego-biura-sluzb-strategicznych.html","Project Eagle: Polscy wywiadowcy w raportach i dokumentach wojennych amerykańskiego Biura Służb Strategicznych",
             "John S. Micgiel","Universitas","2019","Print pp. 160–161, note 205; cites RG 226, Entry 210, Box 5, Folder 29",C),
            ("chojnice","https://chojniczanin.pl/pdf/Chojniczanin03-2023.pdf#page=19","Projekt Eagle",None,"Chojniczanin","2023-03","History section, pp. 19–20; Rawski/Hahn name and Polish rank",C),
            ("microfilm","https://wwws.loc.gov/rr/microform/guide/o.html","Microform Collections: OSS/London",None,"Library of Congress",None,"LCCN 86-893441; access route only, not a reviewed project card",A),
            ("billboard","https://www.worldradiohistory.com/Archive-All-Music/Billboard/40s/1947/BB-1947-09-06a.pdf#page=17","The Billboard, September 6, 1947",None,"The Billboard","1947-09-06","Printed p. 17; reported copyright dispute, candidate only",C),
            ("queens","https://nameexplorer.urbanarchive.org/pr/nameexplorer/post/9cd5be2d-ec6b-4357-9c0f-74aefbc9bd1b","Gregory Razran Hall",None,"Queens College Name Explorer",None,"Faculty start and separate OSS consulting role",B),
            ("jama","https://doi.org/10.1001/jama.1942.02830380058027","Reprints of Articles for Russian Physicians","Gregory S. Razran","JAMA","1942","120(3):226; author affiliation only",C),
            ("columbia","https://time.com/archive/6758758/music-scientists/","Music: Scientists",None,"TIME","1938","Contemporary identification of Razran at Columbia University",C),
            ("judaica","https://jewishvirtuallibrary.org/razran-gregory","Razran, Gregory",None,"Encyclopaedia Judaica via Jewish Virtual Library",None,"Lecturer/research-associate chronology; inconsistent end date",C),
            ("aha","https://www.historians.org/person/conyers-read/","Conyers Read",None,"American Historical Association",None,"In memoriam; Princeton, Chicago, AHA, Penn and COI chronology",B),
            ("minutes","https://www.historians.org/wp-content/uploads/2024/08/1940-Annual-Report.pdf#page=33","Annual Report of the American Historical Association for the Year 1940","American Historical Association","American Historical Association","1940",
             "PDF image 33, 13 September poll; paid reappointment of the executive secretary from January 1941",B),
            ("penn","https://archives.upenn.edu/collections/finding-aid/upt50r282/","Conyers Read Papers, 1892–1952",None,"University of Pennsylvania Archives",None,"Biographical note: Penn appointment, 1941–1942 leave, COI and OSS sequence",B),
            ("oss-history","https://www.governmentattic.org/58docs/WarRptOSSvolI_1947_1976.pdf#page=5","War Report of the OSS, Vol. I","Kermit Roosevelt (introduction)","Official OSS history; public mirror","1976","PDF image 5; identifies Conyers Read in COI's early formation",A),
            ("chicago","https://campub.lib.uchicago.edu/text/?docId=mvol-0001-0018-0000","Cap and Gown, 1912",None,"University of Chicago","1912","Faculty listing; Conyers Read, assistant professor of history",C),
        ]
    docs.extend(source(p+k,*args) for k,*args in specs)
    return docs


def revise_existing(db,b):
    # Replay the exact stable evidence keys, rather than appending contradictory duplicates.
    specs = (
        (384, "evidence-page384-rapf-ratushni-review_batch-789_2026-10-13.json", (
            ("virginia-rathbun-skidmore-student-b789","8b3d18d8-e1d3-5713-b9b7-354ee717bf6b",SKIDMORE,
             dict(immediate_pre_oss=False,pre_oss_temporal_basis=EARLY,date_precision="Degree year 1943; joined OSS in November"),
             "Virginia Rathbun graduated from Skidmore College before joining OSS in November 1943.",
             ("skidmore","army-rathbun"),("rathbun-photo",)),
        )),
        (385, "evidence-page385-rault-razran-review_batch-790_2026-10-14.json", (
            ("gregory-razran-queens-college-b790","691da409-7d37-5044-8b3d-5e5adc4918fa",QUEENS,
             dict(immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,end_date=None,
                  date_precision="Faculty start reported as 1940; contemporary author affiliation in 1942"),
             "Gregory S. Razran taught psychology at Queens College beginning in 1940.",
             ("queens","jama"),()),
            ("gregory-razran-columbia-b790","87e3d52a-9ace-512a-9677-e966b7fbd5e5",COLUMBIA,
             dict(end_date=None,date_precision="Documented at Columbia in 1938; reported start and end differ in precision"),
             "Gregory S. Razran was a lecturer and research associate at Columbia University in his earlier career.",
             ("queens","columbia"),("judaica",)),
        )),
        (385, "evidence_official-institutional-pathways_batch-016_2026-07-29.json", (
            ("conyers-read-university-pennsylvania","40f6dffe-883f-58ac-8fd0-3f769bfd06fa",PENN,
             dict(end_date=None,last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,
                  date_precision="Started 1934; leave in academic year 1941–1942, not a termination date"),
             "Conyers Read was a professor of English history at the University of Pennsylvania from 1934 and took leave for federal duty in 1941–1942.",
             ("penn","aha"),("minutes",)),
        )),
    )
    for page,path,edits in specs:
        old=json.loads((ROOT/"research"/path).read_text(encoding="utf-8"))
        prefix=P+str(page)+"-"
        for key,oid,notes,fields,statement,support,context in edits:
            a=next(a for a in old["affiliations"] if a["key"]==key)
            b["organizations"].append(existing_org(db,a["organization_key"],oid))
            b["affiliations"].append(dict(a,research_notes=notes,**fields))
            for claim in (c for c in old["claims"] if c.get("affiliation_key")==key):
                superseded=claim["key"]=="last-civilian-gregory-razran-queens-b790"
                message="The available sources do not establish Queens College as Gregory S. Razran's last civilian employer." if superseded else statement
                b["claims"].append(dict(claim,claim_type="other_pre_oss_affiliation",claim_text=message,evidence_excerpt=None,
                    evidence_paraphrase=message,temporal_assessment=notes,match_notes=notes,
                    claim_confidence="unresolved" if superseded else claim["claim_confidence"],
                    publication_status="rejected" if superseded else claim["publication_status"],
                    sources=[dict(source_key=prefix+k) for k in support]+
                            [dict(source_key=prefix+k,support_type="context_only") for k in context]))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    verify_inputs(db,archive)
    b={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    for page in (384,385):
        prefix=P+str(page)+"-"
        orgs=[existing_org(db,prefix+"army",ARMY_ID)]
        if page==385:
            for key,oid in (("chicago","f2c878b0-ee44-573d-ab30-7e4282bc85e5"),("princeton","796106dc-8d9b-508a-a11b-ed5884e89f68")):
                orgs.append(existing_org(db,prefix+key,oid))
            for key,name,typ,sector,city,region,country in (
                ("aha","American Historical Association","professional association","academia_and_research",None,None,"United States"),
                ("club","Propeller Club of Charleston","maritime professional association","labor_nonprofit_and_religion","Charleston","South Carolina","United States"),
                ("german-army","German Army (Wehrmacht)","armed service","military",None,None,"Germany"),
            ):
                existing=db.execute("SELECT organization_id FROM organizations WHERE canonical_name=?",(name,)).fetchall()
                if len(existing)>1:
                    raise ValueError("Review the canonical organization instead of merging automatically.")
                orgs.append(existing_org(db,prefix+key,existing[0][0]) if existing else
                    dict(key=prefix+key,canonical_name=name,historical_name=name,organization_type=typ,sector=sector,
                         city=city,state_or_region=region,country=country))
        cases={k%100:(name,BOX,OLD_STATUS.get(k,ARCHIVE),OLD_N.get(k,3),ident,status,
                      ["Tadeusz Rawski","Tadeusz Hahn"] if k==RAWSKI else None,note,"Box 634: "+follow,refs,roles(k))
               for k,(name,_,ident,status,refs,note,follow) in CASES.items() if k//100==page}
        part=assemble(db,started,completed,documents(prefix,page),orgs,cases,prefix=prefix,reviewer=REVIEWER,page=page)
        for a in part["research_attempts"]:
            k=page*100+int(a["key"].rsplit("-",1)[1])
            name,_,_,_,refs,note,_=CASES[k]
            detail="; ".join(refs) if refs else "printed index and existing candidate assessment"
            a.update(query_text=f'Box 634 documentary review: "{name}"; {detail}',query_variant_type="box634_documentary_review",
                     rejection_reasons=note,candidate_sources_rejected=int(k in set(CONFLICT_HITS)|{38521}))
        for u in part["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        for k in b:
            b[k].extend(part[k])
    revise_existing(db,b)
    for d in b["sources"]:
        d["access_date"]=DATE
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,**b)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
