"""Replay the Box 664 documentary review without emitting protected fields."""

import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, B, EARLY, ENTRY, OPEN
from scripts.generate_batch1399_box663_closeout import revise

DATE, PAGE, BOX, P = "2026-12-05", 402, 664, "b1400-box664-"
OUT = ROOT / f"research/evidence-box664-closeout_batch-1400_{DATE}.json"
REVIEWER = "Before OSS: Box 664 documentary and predecessor-agency review"
U, H, F, PROB, CONFLICT = "unresolved", "high_confidence", "confirmed", "probable", "conflicting"
X, ID, DOC, OCC = "conflicting_sources", "needs_identity_review", "documented_prewar_employer_found", "occupation_only_found"
ALVIN, DAVID, HERBERT, MORTON, JOSEPH, SIDNEY, JOSIP = (20,21,33,35,37,40,45)
CARDS = {
    17:("250741","118","14","23",171,"General industry clerk category"),
    ALVIN:("210942","097","04","33",171,"Managers and officials, not elsewhere classified"),
    22:("170141","105","16","51",171,"General office clerk category"),
    29:("171142","316","22","73",172,"Farm hands on general farms"),
    38:("301241","137","20","23",171,"Stenographer or typist category"),
    42:("180144","992","25","23",304,"Student category; institution unknown"),
}
MISMATCHES = {19:("061142","665","24","32"),32:("220243","101","15","63"),
              36:("231142","097","08","92"),44:("090243","097","21","N3")}
MISSES = {27,33,34}
ALVIN_MATCH = ("The index and 1942 Army record agree on the exact protected field and the initialized name. "
               "The Army record’s 1904 Virginia birth cohort agrees with the Department of State register for Alvin Thomson Rowe Jr. "
               "of Fredericksburg. Contemporary Foreign Service notices give the same place and junior name. "
               "The earlier adult namesake in 1913 city minutes is not the 1904-born inductee.")
DAVID_MATCH = ("The initialized name and professional grade match David Nelson Rowe; his Hoover archive "
               "identifies the Princeton Far Eastern affairs lecturer and wartime intelligence official. A contemporary contributor note "
               "corroborates the name, fellowship history, dates and research assignments, and names COI for the China posting.")
ROYE_MATCH = ("The Congressional Record independently matches the indexed officer field, including its officer prefix, "
              "and expands the name to Herbert Francis Roye. The contemporary Guard yearbook names him by both initials in Richmond; "
              "the 1964 Congressional Record corroborates the city and Army career, while a February 1941 Army name lead matches region and generation.")
ROYSE_MATCH = ("The surname and both initials agree with the original wartime report signed by M. W. Royse. "
               "Federal Writers’ Project historians independently name Morton W. Royse as a national social-ethnic studies editor. "
               "April 1942 is the report’s date of joining the Foreign Nationalities Branch, not a formal OSS entry date.")

# name, grade; old status/attempts; new identity and disposition; evidence; next action; inspected source keys
ROWS = {
  17:("Wesley J Rowan","SGT",ARCHIVE,3,F,OCC,"One exact unshared Army match dates 1941 intake and records general industry clerical work, with no employer named.","Find the dated workplace and earliest Army orders.",()),
  18:("Charles A Rowan Jr.","CAF-6",ARCHIVE,3,U,ARCHIVE,"Neither the initialized junior-name check nor the inspected wartime leads document work before the CAF-6 filing.","Request the signed CAF appointment and prior employer statement.",()),
  19:("John W Roward Jr.","SGT",ARCHIVE,3,U,X,"The exact Army field gives a different name. One literal initialized junior-name card differs by one digit; the index and the card cannot be silently substituted for each other.","Compare the signed jacket and original Army orders before assigning the alternate card or its occupation.",()),
  ALVIN:("Alvin T Rowe","PVT",ARCHIVE,5,F,"verified_employer_found",ALVIN_MATCH,"Check Army and OSS personnel orders for the assignment between Army entry and OSS; look for the name of his 1925–1927 school employer.",("nativity","register36","register42","council","fs30","fs31","fs35","fs36","senate31")),
  DAVID:("David N Rowe","P-6",DOC,3,H,DOC,DAVID_MATCH,"Find Princeton leave and payroll dates, the two 1941 appointment orders, and the dated COI-to-OSS personnel transfer.",("hoover","volume","agency")),
  22:("Harrison A Rowe","PVT",ARCHIVE,3,F,OCC,"Exact unshared field and initialized name support Army entry in January 1941 and a general office-clerk category; no particular office or employer is shown.","Request Army orders and a signed civilian employment history.",()),
  23:("Thora H Rowe","",ARCHIVE,3,U,ARCHIVE,"No initialized-name Army card or civilian workplace could be linked securely to the ungraded filing.","Find the signed original appointment and exact full name.",()),
  24:("Earl G Rowell","SGT",ARCHIVE,3,U,ARCHIVE,"No exact initialized-name Army record; the grade alone does not connect any same-name roster or earlier work to the file.","Request service identity and earliest unit information.",()),
  25:("Betty S Rower","",ARCHIVE,3,U,ARCHIVE,"No initialized-name Army card or actual dated earlier occupation links the filing to similar spellings.","Check the signed surname and the initial work history.",()),
  26:("Diana Rowland","",ARCHIVE,3,U,ARCHIVE,"The literal Army check and wartime name search do not identify this filing; similarly spelled names do not identify Diana Rowland.","Use the original signed jacket to substantiate any alternate surname or employer.",()),
  27:("Edward J Roy","CSP",ARCHIVE,3,U,ID,"No match to the shorter printed field. Two literal-name Army records cannot be linked to a filing of this grade, and the bulk file does not cover the Navy adequately.","Locate branch-specific muster or signed appointment with the original field; do not borrow an Army occupation.",()),
  28:("Elaine G Roy","",ARCHIVE,3,U,ARCHIVE,"No initialized-name Army hit or independent dated civilian history identifies this ungraded entry.","Request the full given and middle names and prior civilian employer from the jacket.",()),
  29:("Emile G Roy","T-5",ARCHIVE,3,F,TEMPORAL,"The exact unshared match supports November 1942 intake and the farm-hand category, not a named farm or a dated OSS transition.","Find signed transfer orders and earlier farm or payroll records.",()),
  30:("Jean E Roy","",ARCHIVE,3,U,ARCHIVE,"No literal initialized-name Army card or corroborated workplace was found; the ungraded filing cannot identify namesakes.","Check the signature, appointment and earlier work statement.",()),
  31:("Robert F Roy","1ST LT",ARCHIVE,3,U,ID,"One initialized-name Army entry lacks a comparable field in the index; no commission or independent identifier links it to the lieutenant filing.","Find a commission and corroborating identity fields before using the Army card.",()),
  32:("Wilmo R Roy","SGT",X,3,CONFLICT,X,"An unrelated name appears on the exact Army field, and a literal initialized-name comparison found no corroborating card.","Resolve the protected field with the signed jacket and original Army documentation.",()),
  HERBERT:("Herbert F Roye","CAPT",ARCHIVE,3,F,TEMPORAL,ROYE_MATCH,"Find 246th-to-Army and later OSS appointment orders; neither a civilian business nor last unit is yet established.",("guard","senate58","house64","locroye")),
  34:("Howard E Roylance","T-5",ARCHIVE,3,U,ARCHIVE,"The exact field and initialized-name Army comparisons miss. No inspected wartime record establishes a former employer.","Find original orders and corroborate the printed grade and field.",()),
  MORTON:("Morton W Royse","",DOC,3,H,DOC,ROYSE_MATCH,"Find the signed COI appointment and the exact end of his Federal Writers’ Project appointment.",("report","agency","fwpauburn","fwpoup")),
  36:("Alexander M Rozanoff","SGT",X,5,CONFLICT,X,"A different name appears on the exact unshared Army field. A similarly named veteran in a later source does not bridge the middle initial or exact Army discrepancy.","Use signed Army and OSS jackets to resolve variant surnames, not the other veteran’s file.",()),
  JOSEPH:("Joseph Rozman","PVT",ARCHIVE,3,U,ID,"Three literal-name Army entries lack a comparable printed field. A compiled regiment roster names a same-name soldier but does not identify which man is this filer.","Find service records that bridge the indexed person and any unit roster; keep candidates separate.",("regiment",)),
  38:("Anthony P Rua","SGT",ARCHIVE,3,F,OCC,"Exact name and unshared Army field support December 1941 entry and a broad stenographer/typist category, not a named employer.","Find the dated civilian workplace and the unit before OSS.",()),
  39:("Ernest Ruben","PFC",ARCHIVE,3,U,ID,"One exact-name Army card cannot be independently linked to this filing without a printed number or matching unit/start date.","Obtain the original service field and corroborating signed record.",()),
  SIDNEY:("Sidney S Rubenstein","LT COL",ARCHIVE,3,U,ID,"A Truman Library 1950 photograph of a same-name colonel provides a plausible identity lead, not the WWII workplace or a direct connection to the printed field. The Army nominal result is also unbridged.","Find wartime commission or orders and compare the original private fields.",("truman",)),
  41:("Hannah Rubin","",ARCHIVE,3,U,ARCHIVE,"No literal-name Army card or corroborated prewar employment is attributable to this filing; the common name requires more identifiers.","Find the signed appointment, age cohort and earlier employer or organization.",()),
  42:("Herbert Rubin","PFC",ARCHIVE,3,F,TEMPORAL,"One exact unshared field distinguishes this January 1944 Army record from ten literal namesakes; only a broad student category is recorded.","Identify the institution and verify Army and OSS appointment sequence.",()),
  43:("Robert H Rubin","1ST LT",ARCHIVE,3,U,ARCHIVE,"No literal initialized-name Army card or corroborating commission establishes which earlier organization belongs to this officer.","Compare signed commission papers and employer or college records.",()),
  44:("Stanley Rubini","PFC",X,3,CONFLICT,X,"The exact Army field has a near but different surname. It is not a documented variant and the literal name has no corroborating card.","Check the signature and original Army record before treating the final-letter difference as a typo.",()),
  JOSIP:("Josip Rubinic","",ARCHIVE,3,PROB,ID,"A wartime Yugoslav name and mission reference is a tentative identity lead. Modern namesakes are out of period and no examined record establishes earlier work for this person.","Seek a wartime liaison roster and signed original with a documented South Slavic spelling and prior affiliation.",("yugo",)),
}


def verify(db, path):
    sql = """SELECT source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),archive_location
             FROM source_records WHERE source_page=? AND box_number=? ORDER BY 1"""
    assert db.execute(sql,(PAGE,BOX)).fetchall()==[(r,*v[:2],"","230/86/39/06") for r,v in ROWS.items()]
    index, views = plan(db,PAGE,PAGE,True)
    relevant={k:v for k,v in views.items() if v["row"] in ROWS}
    assert {v["row"] for v in relevant.values()}==set(CARDS)|set(MISMATCHES)|MISSES
    assert not any(v["shared_identifier"] for v in relevant.values())
    assert {v["row"] for v in relevant.values() if v["comparison_basis"]=="seven_digit_zero_padded_lead"}=={27,33}
    found={}
    for c in _verified_scan(path,index,ARMY_BULK_SHA256)[0]:
        if v:=relevant.get((c.source_record_id,c.person_id)):
            assert v["row"] not in found and c.card_layout==ENTRY
            found[v["row"]]=(c.alignment,c.entry_date_code,c.occupation_code,c.birth_year_code,c.nativity_code)
    assert found==({r:("name_agrees",*v[:4]) for r,v in CARDS.items()}
                  | {r:("name_conflict",*v) for r,v in MISMATCHES.items()})
    qty=(1,0,1,1,0,1,0,0,0,0,2,0,1,0,1,0,1,0,0,0,3,1,1,1,0,11,0,0,0)
    probes=[]
    for row,last,first,mi,suffix,field in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,suffix,
               serial_number_normalized FROM source_records WHERE source_page=? AND box_number=? ORDER BY 1""",(PAGE,BOX)):
        probes.append((str(row),NameProbe(tuple(_tokens(" ".join(filter(None,(last,first,mi,suffix))))),field or "",True)))
    for chunk in (probes[:15],probes[15:]):
        hits=scan_name_leads(path,dict(chunk))
        assert all(len(values)==qty[int(k)-17] for k,values in hits.items())
        if "19" in hits:
            assert [(x.entry_code,x.digit_differences) for x in hits["19"]]==[("310742",1)]
        else:
            r,=hits[str(HERBERT)]
            assert (r.entry_code,r.nativity_code,r.birth_year_code)==("280241","33","18")


def documents():
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,PAGE,17,BOX),locator="Printed p. 402, rows 17–45; Box 664"),
          dict(army,key=P+"army",locator="Exact protected fields and bounded name comparison; no private field reproduced"),
          dict(tech,key=P+"tech",locator="Physical images 45–46: entry, nativity and civilian occupation fields")]
    docs[0]["key"]=P+"index"
    for k,p,loc in (("nativity",157,"State and country birthplace code list, Virginia is code 33"),
                    ("code171",171,"Civilian occupational categories: management and clerical"),
                    ("code172",172,"Civilian category 3-16, farm hands on general farms"),
                    ("code304",304,"Civilian category 9-92, students")):
        docs.append(dict(code,key=P+k,stable_url=code["stable_url"]+f"#page={p}",locator=f"Physical image {p}: {loc}"))
    royse_file=next(d for d in json.loads((ROOT/"research/evidence-page402-rowell-rubio-review_batch-825_2026-10-15.json").read_text())["sources"]
                   if d["key"]=="oss-royse-crete-b825")
    docs.append(dict(royse_file,key=P+"report",stable_url=royse_file["stable_url"]+"#page=4",
        locator="PDF image 4: career note by M. W. Royse; dates entering Foreign Nationalities Branch to April 1942"))
    afsa="https://afsa.org/sites/default/files/fsj-"
    for k,url,title,by,repo,date,loc,quality in (
        ("fs30",afsa+"1930-11-november_0.pdf#page=21","The American Foreign Service Journal, November 1930",None,"American Foreign Service Association","1930-11","Foreign Service Changes: vice consul at Bluefields and pay grade promotion",C),
        ("fs31",afsa+"1931-09-september_0.pdf#page=28","The American Foreign Service Journal, September 1931",None,"American Foreign Service Association","1931-09","Foreign Service Changes released July 18: Bluefields and appointment as Third Secretary at Bogotá",C),
        ("fs35",afsa+"1935-01-january_0.pdf#page=34","The American Foreign Service Journal, January 1935",None,"American Foreign Service Association","1935-01","Foreign Service Changes: Bogotá and new assignment as vice consul at Kobe",C),
        ("fs36",afsa+"1936-11-november-photo-supplement_0.pdf#page=167","The American Foreign Service Journal, November 1936 photographic supplement",None,"American Foreign Service Association","1936-11","Index pointing to printed p. 56: Alvin T. Rowe Jr., vice consul, Kobe",C),
        ("senate31","https://www.govinfo.gov/content/pkg/GPO-CRECB-1932-pt1-v75/pdf/GPO-CRECB-1932-pt1-v75-9.pdf#page=52","Congressional Record: Senate confirmations", "U.S. Senate","Government Publishing Office","1931-12","Printed p. 713: diplomatic and consular appointments, Alvin T. Rowe Jr.",A),
        ("register36","https://archive.org/stream/registercontaini1936unit/registercontaini1936unit_djvu.txt","Register of the Department of State, 1936","United States Department of State","Government Printing Office / Internet Archive","1936","Printed p. 253: Alvin Thomson Rowe Jr.; education and initial appointments",A),
        ("register42","https://archive.org/stream/registercontaini1942unit/registercontaini1942unit_djvu.txt","Register of the Department of State, 1942","United States Department of State","Government Printing Office / Internet Archive","1942","Biographies: Alvin Thomson Rowe Jr., officers who resigned, retired or died since 1941; dates and postings",A),
        ("council","https://resources.umwhisp.org/Fredericksburg/councilminutes/councilminutes1913.pdf#page=10","Fredericksburg Council Minutes 1913","City of Fredericksburg","University of Mary Washington", "1913-01-22","Printed p. 10; adult namesake, not the 1904-born future officer",A),
        ("hoover","https://cdn.calisphere.org/data/13030/kd/kt3p3034kd/files/kt3p3034kd.pdf#page=3","Preliminary Inventory of the David Nelson Rowe Papers","Samira Bozorgi","Hoover Institution Archives","2011","Collection 78064, biographical chronology, PDF image 3",B),
        ("volume","https://d-nb.info/981104053/04#page=14","China, contributor biographies","Harley Farnsworth MacNair, editor","University of California Press / Deutsche Nationalbibliothek digital copy","1946","Roman p. xxvi, David Nelson Rowe; fellowships, Princeton, 1941 research and COI overseas assignment",C),
        ("agency","https://www.archives.gov/research/guide-fed-records/groups/226.html","Guide to Federal Records: Records of the Office of Strategic Services", "National Archives and Records Administration","National Archives and Records Administration",None,"RG 226 §§226.1, 226.2, 226.6, 226.8: COI research and foreign nationalities functions preceding OSS",A),
        ("guard","https://worldwartwoveterans.org/wp-content/uploads/2020/06/1940-Virginia-National-Guard-part-2-WM.pdf#page=49","Historical and Pictorial Review, National Guard of the State of Virginia", "Virginia National Guard","World War Two Veterans digital copy","1940","Printed p. 144, 246th Coast Artillery Headquarters Battery; rank list includes Sergeant Herbert F. Roye",A),
        ("senate58","https://www.govinfo.gov/content/pkg/GPO-CRECB-1958-pt1/pdf/GPO-CRECB-1958-pt1-7.pdf#page=106","Congressional Record: Army nominations", "U.S. Senate","Government Publishing Office","1958-01-16","Printed p. 620: Herbert Francis Roye and protected officer-field match",A),
        ("house64","https://www.govinfo.gov/content/pkg/GPO-CRECB-1964-pt17/pdf/GPO-CRECB-1964-pt17-7.pdf#page=42","Congressional Record: House proceedings", "U.S. House of Representatives","Government Publishing Office","1964-09-17","Printed p. 22335: Herbert F. Roye, Army colonel from Richmond",A),
        ("locroye","https://tile.loc.gov/storage-services/service/gdc/gdcfindingaidpdfs/pp021034/pp021034.pdf#page=1943","New York World-Telegram and the Sun Newspaper Photograph Collection: Biographical File, M to Z",None,"Library of Congress",None,"Biographical file entry for Major Herbert F. Roye; corroborating rank context only",B),
        ("fwpauburn","https://etd.auburn.edu/bitstream/handle/10415/3834/montford_hesper_ma_thesis_auetd_20130820.pdf?isAllowed=y&sequence=2#page=34","A New Deal for Writers: The Alabama Writers’ Project and Its Contributions to American History","Hesper Eileen Montford","Auburn University","2013","Printed p. 31: Morton W. Royse managed social-ethnic studies for the national office",C),
        ("fwpoup","https://blog.oup.com/2017/08/federal-writers-project-oral-history/","That someone else: finding a new oral history ancestor",None,"Oxford University Press","2017-08","Federal Writers’ Project editorial roster names Morton Royse as social-ethnic studies editor",C),
        ("truman","https://www.trumanlibrary.gov/photograph-records/97-1770","Paul H. Griffith presents Legion of Merit to Col. Sidney S. Rubenstein","U.S. Air Force","Harry S. Truman Library & Museum","1950-10-20","Photograph 97-1770, NAID 350899712: same-name officer, not an earlier work record",A),
        ("regiment","https://www.usairborne.be/Roster/ROSTER-501stPIR.pdf#page=83","501st Parachute Infantry Regiment roster",None,"US Airborne historical compilation","2010","PDF image 83: a same-name soldier, not linked to the indexed OSS filing","D_correlative_or_secondary"),
        ("yugo","https://media.defense.gov/2021/Jul/21/2002807855/-1/-1/0/DOC-41.PDF#page=48","Declassified reference index, DOCID 4129999",None,"U.S. Department of Defense",None,"PDF image 48: tentative name identification only; no civilian employer or documented prior role",A),
    ):
        docs.append(source(P+k,url,title,by,repo,date,loc,quality))
    return docs


def roles(row):
    r=[]
    if row in CARDS:
        raw,occ,_,_,image,label=CARDS[row]
        d=historical_entry_date(raw)
        early=d<"1942-06-13"
        r += [result("army","U.S. Army","Army entry; first unit unknown","military_assignment","high",A,
                     "Army record gives an exact intake date",EARLY if early else OPEN,
                     f"The Army card with a matching exact unshared field dates intake to {d}.",
                     "The first unit and individual date of OSS assignment are not established.",("army","tech"),start=d),
              result(None,None,label,"student" if occ=="992" else "unknown","medium",A,"Civilian category at Army intake",OPEN,
                     f"The civilian category recorded on the corresponding card is {occ}: {label}.",
                     "The category does not name an employer, farm, school or last civilian position.",("army",f"code{image}"))]
    if row==ALVIN:
        r.append(result("state","United States Department of State","Career Foreign Service officer","employment","confirmed",A,
                  "Appointed March 26, 1929; resigned August 11, 1942",EARLY,
                  "The State Department’s register traces the paid civilian Foreign Service appointment from March 1929 until resignation on August 11, 1942.",
                  "This is the last documented civilian employer before Army intake on September 21, 1942. The earlier diplomatic postings are listed separately; OSS entry remains undated.",
                  ("register42","fs30"),("register36","army","nativity"),start="1929-03-26",end="1942-08-11",last=True))
        for title,place,country,start,qual,extra in (
             ("American vice consul","Bluefields","Nicaragua","1929-09-14","Appointment date",("fs30","fs31")),
             ("Third Secretary of Legation; subsequently also vice consul","Bogotá","Colombia","1931-07-08","Third Secretary July 8; additionally vice consul July 16, 1931",("fs31","fs35","senate31")),
             ("American vice consul","Kobe","Japan","1934-12-01","Appointment date; temporary assignments are listed separately",("fs35","fs36")),
             ("Vice consul, temporary duty","Yokohama","Japan","1935-06-11","Temporary appointment date; end unknown",()),
             ("Vice consul, temporary duty","Tokyo","Japan","1935-11-20","Temporary appointment date; end unknown",()),
             ("Vice consul","Taihoku","Taiwan","1936-12-22","Appointment date; Taiwan was then under Japanese administration",()),
             ("Vice consul","Shanghai","China","1937-10-25","First dated Shanghai assignment; later return listed separately",()),
             ("Vice consul, temporary duty","Manila","Philippines","1938-10-11","Temporary appointment date; end unknown",()),
             ("Vice consul, temporary duty","Foochow (Fuzhou)","China","1938-10-29","Temporary appointment date; end unknown",()),
             ("Vice consul, return assignment","Shanghai","China","1939-04-11","Return to Shanghai after temporary duty",()),
             ("Third Secretary and vice consul","Managua","Nicaragua","1941-11-12","Last documented diplomatic posting before resignation",()),
        ):
            r.append(result("state","United States Department of State",title,"government_assignment","high",A,
                     qual,EARLY,f"The Foreign Service register dates Rowe’s {place} appointment to {start}.",
                     "The underlying federal employer is recorded separately. No direct transfer from this posting into OSS is established.",
                     ("register42",*extra),("register36","army"),start=start,location=(place,None,country)))
        r.append(result(None,None,"High-school teacher","employment","high",A,"1925–1927; school not named",EARLY,
                 "The Foreign Service register lists early high-school teaching in 1925–1927.",
                 "The school where he taught is unnamed; his own high-school attendance cannot identify his employer.",
                 ("register36","register42"),start="1925",end="1927",field="unnamed"))
    if row==DAVID:
        for org,name,role,end in (("princeton","Princeton University","Political science student (A.B.)","1927"),
             ("usc","University of Southern California","History graduate student (A.M.)","1930"),
             ("chicago","University of Chicago","History doctoral student (Ph.D.)","1935"),
             ("harvard","Harvard University","Postdoctoral study in East Asian languages and history","1937"),
             ("chinese","College of Chinese Studies","Student of Chinese language and history","1938")):
            r.append(result(org,name,role,"student","high",B,"Fellowship or degree chronology; no payroll inferred",EARLY,
                     f"The Hoover chronology identifies Rowe’s earlier study at {name}.",
                     "Study or fellowship participation is not evidence of employment by the institution.",("hoover",),("volume",),end=end))
        r.append(result("rockefeller","Rockefeller Foundation","Research fellow in Chinese language and history","professional_affiliation","high",B,
                    "Fellowship in Peking, 1937–1938",EARLY,
                    "Hoover and the contributor biography identify Rowe’s Rockefeller Foundation fellowship for study in Peking.",
                    "The foundation is the documented fellow’s sponsor; the source does not describe foundation employment.",
                    ("hoover","volume"),start="1937",end="1938",location=("Beijing",None,"China")))
        r.append(result("coi","Office of the Coordinator of Information","Special research technician in China; special assistant to the U.S. ambassador", "government_assignment","medium",C,
                    "China, 1941–1942; exact transition into formal OSS unresolved", "probable_immediate",
                    "A contemporary contributor biography attributes the China assignment to the Coordinator of Information. Hoover dates the early intelligence work to 1941–1942, describing it retrospectively under OSS.",
                    "COI was the predecessor agency until June 13, 1942. No dated individual transfer order has been reviewed.",
                    ("volume","agency"),("hoover",),immediate=True,location=("Chongqing",None,"China")))
    if row==HERBERT:
        r.append(result("guard","246th Coast Artillery, Virginia National Guard","Sergeant, Headquarters Battery","military_assignment","high",A,
                    "Recorded on the 1940 Guard roster; end date unknown",EARLY,
                    "The contemporary yearbook identifies Herbert F. Roye as a sergeant in Headquarters Battery, 246th Coast Artillery, Richmond.",
                    "This is an earlier documented military assignment. The final unit before OSS and a civilian employer are not established.",
                    ("guard",),("senate58","house64"),location=("Richmond","Virginia","United States")))
    if row==MORTON:
        r.append(result("coi","Foreign Nationalities Branch, Office of the Coordinator of Information","Foreign Nationalities Branch staff","government_assignment","high",A,
                    "Joined branch in April 1942; it passed to OSS June 13, 1942", "strongly_date_bounded",
                    "Royse’s wartime first-person report says he joined the Foreign Nationalities Branch in April 1942, then within COI. The branch moved to OSS in June and the report places his next change later that year.",
                    "This is the predecessor-agency assignment immediately before formal OSS, not a claim that OSS employed him in April or an exact individual transfer order.",
                    ("report","agency"),start="1942-04",immediate=True))
    return r


def build(db,path,started,completed):
    verify(db,path)
    org_ids={"army":ARMY_ID,"coi":"0b83aa42-d805-5c8a-bf39-fdf29c36b719",
             "state":"613feed5-c272-5dde-b6a4-c31ba002c6af","usc":"3a1936cb-bf94-5240-a045-2377eae7ed4d",
             "chicago":"f2c878b0-ee44-573d-ab30-7e4282bc85e5","harvard":"45ddf347-21c6-59f5-a8ae-517418adf941",
             "rockefeller":"b2c36be0-194c-5445-8faa-eed79a13e6eb"}
    for k,stable in (("princeton","david-rowe-princeton-b824"),("fwp","morton-royse-fwp-b825")):
        org_ids[k],=db.execute("SELECT organization_id FROM affiliations WHERE affiliation_id=?",(_stable_id("affiliation",stable),)).fetchone()
    orgs=[existing_org(db,P+k,v) for k,v in org_ids.items()]+[
         dict(key=P+"chinese",canonical_name="College of Chinese Studies",historical_name="College of Chinese Studies",
              organization_type="language and area studies institution",sector="academia_and_research",city="Beijing",country="China",
              normalization_notes="Peking institution named by Hoover for 1937–1938; not conflated with a modern successor."),
         dict(key=P+"guard",canonical_name="246th Coast Artillery, Virginia National Guard",historical_name="246th Coast Artillery",
              organization_type="state National Guard regiment",sector="military",city="Richmond",state_or_region="Virginia",country="United States",
              normalization_notes="1940 roster lists a Headquarters Battery; military assignment, not a civilian employer.")]
    variants={ALVIN:["Alvin T. Rowe Jr.","Alvin Thomson Rowe Jr."],DAVID:["David Nelson Rowe"],HERBERT:["Herbert Francis Roye"]}
    cases={row:(name,BOX,old,n,identity,status,variants.get(row),match,f"Box 664: {next_}",("army",*refs),roles(row))
           for row,(name,_,old,n,identity,status,match,next_,refs) in ROWS.items()}
    b=assemble(db,started,completed,documents(),orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE,access_date=DATE)
    for attempt in b["research_attempts"]:
        row=int(attempt["key"].rsplit("-",1)[1]); refs=cases[row][9]
        attempt.update(query_variant_type="box664_documentary_review",
                       query_text=f"{ROWS[row][0]}: literal and documented variant names; Army corpus and earlier affiliations; "+"; ".join(refs),
                       candidate_sources_rejected=int(row in (set(MISMATCHES)|{ALVIN,27,31,JOSEPH,39,SIDNEY,JOSIP})),
                       rejection_reasons=ROWS[row][6])
    revise(db,b,"david-rowe-princeton-b824","last-civilian-david-rowe-princeton-b824","princeton",DAVID_MATCH,
           "David Nelson Rowe held a Princeton lectureship in Far Eastern affairs from 1938 through 1943.",
           "This is the documented academic employer before government assignments. The appointment spans his wartime work and its 1943 end does not date his OSS entry.",
           ("hoover","volume"),prefix=P,pre_oss_temporal_basis=EARLY,date_precision="1938–1943 appointment; overlaps wartime government assignments")
    revise(db,b,"morton-royse-fwp-b825","affiliation-morton-royse-fwp-b825","fwp",ROYSE_MATCH,
           "Morton W. Royse edited social-ethnic studies at the national Federal Writers’ Project before joining COI.",
           "The earlier federal appointment is distinct from his April 1942 Foreign Nationalities Branch role; no exact FWP payroll end date was verified.",
           ("fwpauburn","fwpoup"),("report","agency"),prefix=P,start_date=None,date_precision="Earlier New Deal editorial work; exact appointment dates unverified")
    by_row={int(a["key"].rsplit("-",1)[1]):a["person_id"] for a in b["research_attempts"]}
    for row in sorted(set(MISMATCHES)|{27,31,JOSEPH,39,SIDNEY,JOSIP,HERBERT,MORTON}):
        match,follow=ROWS[row][6:8]
        confidence,public=("conflicting","conflicting") if row in MISMATCHES else ("low","withheld_low_confidence")
        refs=("army",*ROWS[row][-1]); key=f"{P}identity-{row}"
        if row in (32,36,44):
            key={32:"conflict-wilmo-roy-b825",36:"conflict-alexander-rozanoff-b825",44:"conflict-stanley-rubini-b825"}[row]
        if row==HERBERT:
            key,confidence,public="identity-herbert-roye-b825","confirmed","published"
            refs=("senate58","guard","house64")
        elif row==MORTON:
            key,confidence,public="identity-morton-royse-b825","high","published"
            refs=("report","agency","fwpauburn")
        b["claims"].append(dict(key=key,person_id=by_row[row],claim_type="identity",claim_text=match,
            evidence_paraphrase=match,identity_match_assessment=match,match_notes=follow,
            temporal_assessment="No unsupported dates or distinct civilian workplaces are inferred from this identification.",
            source_quality=A,claim_confidence=confidence,publication_status=public,
            sources=[dict(source_key=P+"index",locator_override=f"Printed p. 402, row {row}")]+[dict(source_key=P+k) for k in refs]))
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
