"""Box 640: dated career evidence, guarded crosswalks, and source-row review."""
import argparse
from contextlib import closing
from datetime import date, datetime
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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

P, DATE, BOX = "b1376-box640-", "2026-12-05", 640
OUT = ROOT / f"research/evidence-box640-closeout_batch-1376_{DATE}.json"
REVIEWER = "Before OSS: Box 640 documentary review"
H, U, CF = "high_confidence", "unresolved", "conflicting"
EMP, EARLIER, CONFLICT = "verified_employer_found", "documented_prewar_employer_found", "conflicting_sources"
EARLY, OPEN, IMMEDIATE = "documented_prewar", "temporal_relation_uncertain", "explicit_immediate"
ENTRY, RESERVE, MATCH = "enlistment", "enlisted_reserve_corps", "name_agrees"
RENTSE, RENTZ, REPP, RESIO, ALFRED, REXFORD, REXROAD = 38845,38846,38903,38905,38915,38919,38920
N = {38839:"Record",38902:"photogra",REPP:"photogra",38906:"Extract fr",38914:"Record",
     38916:"Extract fr",38917:"French",38923:"fingerpri",38925:"Record",38926:"British A",38927:"Record",38928:"photogra"}
REPP_ID = "The unusual given and family names and protected field agree. The April 1943 date agrees with Reppenhagen's state oral history, which names his own OSS recruitment and Buffalo jobs; the Army card omits the indexed T."
RENTZ_ID = "Facey's account names the distinctive Cairene OSS representative. Aramco's corporate history independently names George Rentz as an OSS predecessor-career holder in Cairo, and Berkeley identifies that Arabist as George S. Rentz Jr. The post-OSS oil job is not backdated."
RENTSE_TIME = "The 1950 Danish geographical society account and Auckland Museum date the Irrigation Officer appointment to 1933 and its end to the 1941 invasion. Earlier dates concern travel, residence or plantation work; they are not an appointment date. British Army service was later."

# Name, exact printed rank cell, reviewed identity, disposition, source keys, result, archival next action.
ROWS = {
    38835:("William S Renehan","S/Sgt",H,TEMPORAL,(),"The October 1942 card is Reserve enrollment, not activation or a direct OSS transfer. The civilian code was not assigned a title without an unambiguous codebook match.","Check active duty, earlier work and first OSS order."),
    38836:("Melton S Renfrew","Caf-7",U,ARCHIVE,(),"The grade does not identify a pre-OSS employer or connect a similar name to the filing.","Find a signed work history and agency appointment."),
    38837:("Fred Renganeschi","",U,ARCHIVE,(),"No independent career document links this unranked person to a named employer. The adjacent similar surname is not identity evidence.","Find full signed name and dated earlier work."),
    38838:("Lory Renganeschi","",U,ARCHIVE,(),"The unranked filing does not establish a relationship with Fred Renganeschi or a shared job.","Look for a full name or signed earlier appointment."),
    38839:("Melvin H Rennie","Pvt",U,ARCHIVE,("army",),"The exact-field Army comparison found no card. Record is not evidence of a dated assignment.","Use the original referenced record and earlier occupation."),
    38840:("Norbert F Rennie","T-5",U,ARCHIVE,("army",),"No exact-field Army match; a similar name or adjacent surname is not matched independently.","Check enlisted branch and declared former employer."),
    38841:("William D Rennie","Pvt",H,TEMPORAL,(),"The exact Army card records a radio operator category without a station, firm or transfer order.","Identify civilian broadcaster or workplace and first Army and OSS orders."),
    38842:("John H Reno","T-4",U,ARCHIVE,("army",),"No exact-field Army hit verifies any proposed namesake's employment.","Seek signed identity, branch and prior employment."),
    38843:("Virginia R Renshaw","Caf-6",U,ARCHIVE,(),"The professional grade supplies no exact prior office or independent identifier.","Retrieve dated personnel appointment and earlier employer."),
    38844:("James D Rentfro","T/Sgt",U,ARCHIVE,("army",),"The exact protected field has no Army bulk match and does not validate alternative surnames.","Verify spelling, branch and earlier job directly."),
    RENTSE:("Anker Rentse","Capt",H,EMP,("danes","auckland","museum1932","eac","archipel"),"A contemporary museum report identifies plantation management; a Danish professional memorial names earlier work for ØK and Denmark's Ministry of Agriculture. The Irrigation Officer appointment begins in 1933, not 1924.","Find the exact plantation, Copenhagen staff title, Kelantan appointment and first U.S. attachment orders."),
    RENTZ:("George S Rentz","",H,EARLIER,("facey","aramco","stoltz","berkeley","kapl"),RENTZ_ID,"Retrieve COI transfer orders and the Aleppo school's dated staff/payroll registers; distinguish teaching duration from years resident."),
    38901:("John V Rentzeperis","Pvt",CF,CONFLICT,("army",),"The exact protected field yields a materially different Army name. No date, identity or occupation from that candidate is assigned.","Inspect the original protected field and first appointment; resolve the contradiction."),
    38902:("Lawrence E Renzi","",H,TEMPORAL,(),"The exact July 1944 Army card gives student status, not a school. The blank rank and photogra do not identify photography as an occupation.","Find the school, full note and earlier duties."),
    REPP:("Robert T Reppenhagen","T-4",H,EMP,("repp1","repp8","curtiss","army"),REPP_ID+" Curtiss Aircraft preceded Marine service; Drew Field preceded OSS. The interview places his school teaching after the war, not before.","Verify exact payroll dates, plant and the Drew Field transfer orders."),
    38904:("Robert R Reque","T/Sgt",H,TEMPORAL,(),"The May 1942 Army intake precedes formal OSS, not COI. The stenography and typing category does not give a firm or precise function.","Find the named civilian workplace and first service assignment."),
    RESIO:("Carlo Resio","",H,ARCHIVE,("resio",),"The PDF prints Capt in the middle-initial column. The earlier Italian Naval Intelligence finding is retained as military service; the misplaced print cell is not a U.S. commission.","Verify the first Navy commission, wartime chronology and any earlier nonmilitary job."),
    38906:("Joseph V Ress","SP-8",U,ARCHIVE,(),"The grade and Extract fr do not identify a former job or agency.","Locate the original extract and career statement."),
    38907:("Joseph L Ressani","Sgt",H,TEMPORAL,(),"The card gives the broad firemen, other than process firemen category. It does not establish municipal firefighting.","Find the named employer and nature of civilian work."),
    38908:("Howard C Ressler","S/Sgt",H,TEMPORAL,(),"The exact May 1942 Army record gives a machinist category, not a shop. Intake precedes formal OSS, not COI.","Find the named shop, dates and first posting."),
    38909:("Jean Retheret","Lt.Col",U,ARCHIVE,(),"The exact printed spelling and grade do not establish the branch, nationality or earlier employer.","Seek a signed full name, variant accent and earlier appointment."),
    38910:("Maurice H Rettersmann","Pvt",CF,CONFLICT,("army",),"The field is shared by unlike profiles and has no matching Army bulk record. It cannot resolve the conflicting identities.","Compare both original jackets and identifiers."),
    38911:("Robe R Reubell","2nd Lt",U,ARCHIVE,("army",),"The padded comparison found no card. The typed Robe given name is not silently changed to Robert.","Find the signed name, original identifier and preceding assignment."),
    38912:("William Reuff","1st Lt",CF,CONFLICT,("army","timeline"),"The exact protected field yields a different name and a January 1946 date after dissolution. No career or correction is inherited from that card.","Verify the original protected field, name and wartime service."),
    38913:("Frederick Reuss","T-4",U,ARCHIVE,("army",),"The exact-field search found no Army card; no civilian institution can be tied to the filing.","Check the original grade, service field and earlier work."),
    38914:("Henry Reuter","T-4",H,TEMPORAL,(),"February 1941 Army intake predates both agencies; the carpenter category does not identify a contractor or worksite.","Verify the named contractor or self-employment and transfer."),
    ALFRED:("Alfred D Reutershan","Col",H,ARCHIVE,("guard25","guard33","guard39","division"),"State records name him in 27th Division inspection work, as a military-police commander on a 1933 date, and in a 1939 staff course, separate from his documented 1940 assignment. None names a civilian employer.","Find his civilian pre-mobilization profession and original appointment orders."),
    38916:("Alix Reuther","",U,ARCHIVE,(),"The unranked filing and clipped Extract fr do not independently identify an earlier institution.","Request the complete extract and prior career statement."),
    38917:("Rene Reverett","S/Lt",H,ARCHIVE,("reveret",),"The French archive's closely matched record spelling is identity context, not proof of earlier civilian work or first military appointment.","Obtain the dossier and seek dated earlier work."),
    38918:("John Rew","",U,ARCHIVE,(),"The unranked common name is not tied to a specific earlier workplace.","Find two signed identity markers and a dated work record."),
    REXFORD:("John Rexford","T-5",H,TEMPORAL,("dartmouth",),"The dated August 1942 card is Reserve enrollment. Its automobile-manufacture category does not name a factory or negate the independently documented Dartmouth attendance.","Find reserve activation, the name of any factory and the first orders after Fordham."),
    REXROAD:("Vorley M Rexroad","1st Lt",H,EARLIER,("glenville","mercury37","glenhistory","pioneer"),"The alumni profile documents summer timber work and Cowen teaching. A signed 1937 byline independently verifies student journalism at the institution under its historical name. Paid Mercury work is not shown.","Find the timber firm and Cowen payroll or board minutes; leave the earlier civilian teaching qualified."),
    38921:("Jean R Rey","",U,ARCHIVE,(),"The unranked name lacks an authenticated link to any earlier employer.","Verify nationality, signed identity and prior work in the file."),
    38922:("Anne M Reybaud","",U,ARCHIVE,(),"The name alone does not safely link an employer or establish a French civilian or military appointment.","Find a second identifier and signed prior work."),
    38923:("Evelyn Reyer","Caf-3",U,ARCHIVE,(),"The civilian grade and clipped fingerpri do not identify a job, personal detail or employer.","Check the original civilian appointment and prior work section."),
    38924:("Benjamin P Reyes","Caf-2",U,ARCHIVE,(),"The common name and civilian grade do not establish a branch or a preceding employer.","Obtain two independently agreeing identity markers."),
    38925:("Allen E Reynold","Cpl",U,ARCHIVE,("army",),"No exact-field Army hit; the original singular spelling is retained and no Reynolds career adopted.","Compare the referenced Record and original work history."),
    38926:("Bette L Reynolds","Caf-3",U,ARCHIVE,(),"No independently corroborated employer; British A is not expanded to a branch, citizenship or assignment.","Request the complete note and date the original appointment."),
    38927:("Dana Reynolds Jr.","1st Lt",U,ARCHIVE,(),"The suffix and rank are preserved; no separate historical identity or prior role is established.","Find original commission, full Record reference and earlier work."),
    38928:("Emmett A Reynolds","",U,ARCHIVE,(),"The clipped photogra annotation does not establish an occupation and no other identity marker securely joins a namesake.","Find the complete original annotation and signed prior work."),
    38929:("Foster N Reynolds","",U,ARCHIVE,(),"The unranked common-name filing lacks independent occupational corroboration.","Find signed full name and a second independent identifier."),
    38930:("Frank R Reynolds","SP 1/C",U,ARCHIVE,("army",),"The shortened field has no padded Army hit; that diagnostic cannot identify a naval assignment or explain the printed specialty.","Verify branch, full rating and dated first duty on the original file."),
}

ARMY = {
    38835:("261042","536",None,None,RESERVE),
    38841:("020343","061","Radio operators",171,ENTRY),
    38902:("200744","992","Students",304,ENTRY),
    REPP:("150443","031",None,None,ENTRY),  # category is not evidence of a prewar teaching job
    38904:("110542","137","Stenographers and typists",171,ENTRY),
    38907:("200143","770","Firemen other than process firemen",174,ENTRY),
    38908:("160542","475","Machinists",173,ENTRY),
    38914:("050241","525","Carpenters",174,ENTRY),
    REXFORD:("200842","902","Unskilled automobile manufacturing, not elsewhere classified",174,RESERVE),
}
NO_HIT = {38839,38840,38842,38844,38910,38911,38913,38925,38930}
OTHER = {38901:("name_conflict","110942","475",ENTRY),38912:("name_conflict","180146","499",ENTRY)}
OLD = {RENTSE:EMP,38910:CONFLICT,38912:CONFLICT,REXROAD:EARLIER}


def verify(db,file):
    raw=db.execute("""SELECT source_page*100+source_row_number,display_name,coalesce(rank_raw,''),
                      coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1""",(BOX,)).fetchall()
    assert raw==[(k,v[0],v[1],N.get(k,""),"230/86/39/03") for k,v in ROWS.items()]
    assert db.execute("SELECT middle_initial_raw FROM source_records WHERE source_page=389 AND source_row_number=5").fetchone()==("Capt",)
    reviewed={100*r["page"]+r["row"]:r for r in compare(db,file,388,389,True,True)["rows"]
              if 100*r["page"]+r["row"] in ROWS}
    expected={k:("surname_given_only" if k==REPP else MATCH,d,c,lay) for k,(d,c,_,_,lay) in ARMY.items()}|OTHER
    assert set(reviewed)==set(expected)|NO_HIT
    for k,x in reviewed.items():
        matches=[(r["name_alignment"],r["army_entry_date_code"],r["civilian_occupation_code"],r["private_card_context"]["layout"])
                 for r in x["matches"]]
        assert (x["comparison_basis"],x["shared_identifier"],matches)==(
            "seven_digit_zero_padded_lead" if k in (38911,38930) else "exact_eight_digit",
            k==38910,[expected[k]] if k in expected else []), k


def roles(k):
    if k==RENTSE:
        return [
            result("eac","ØK","Plantation assistant","employment","medium",C,
                   "Early Malaya years; exact years disputed",EARLY,
                   "The Danish geographical society says Rentse worked as an assistant on a plantation belonging to ØK, the East Asiatic Company.",
                   "The exact estate and payroll entity are not named. The 1950 account places some Malaya work before 1922; the Archipel introduction dates arrival to 1924. The dates are not silently reconciled.",
                   ("danes",),("eac","archipel"),field="named",location=(None,None,"British Malaya")),
            result("agri","Landbrugsministeriet","Ministry employee (title unknown)","employment","high",C,
                   "1922–1927 according to the 1950 memorial",EARLY,
                   "The 1950 Danish society memorial names the Ministry of Agriculture in Copenhagen as his employer from 1922 to 1927.",
                   "No civil-service grade or precise role is given. The competing 1924 arrival account makes the full chronology worth checking.",
                   ("danes",),("archipel",),start="1922",end="1927",field="named",location=("Copenhagen",None,"Denmark")),
            result(None,None,"Plantation manager","employment","high",C,
                   "Described as a plantation manager in the museum's 1932 report",EARLY,
                   "The Danish National Museum's 1932 ethnographic report describes Rentse as a plantation manager.",
                   "The report does not identify a named estate or tie this particular appointment to ØK.",
                   ("museum1932",),field="unnamed",location=(None,"Kelantan","British Malaya")),
            result("british","British Army Intelligence Corps","Captain","military_assignment","medium",B,
                   "Wartime India; exact appointment/transfer dates unknown",OPEN,
                   "Auckland Museum places Rentse in the British Army Intelligence Corps in wartime India; the Danish memorial places British military service before American service.",
                   "The dated first OSS appointment or attachment order has not been located.",
                   ("auckland","danes"),location=("Calcutta",None,"India")),
        ]
    if k==RENTZ:
        return [
            result("aleppo","North Syria School for Boys","Teacher and tutor (school attribution qualified)","employment","medium",C,
                   "One teaching year recalled; residence reported 1932–1935",EARLY,
                   "Stoltzfus recalls Rentz tutoring and teaching for a year at the school his father led in Aleppo. Facey identifies an English teaching job and three years spent in Aleppo.",
                   "The one-year recollection does not establish three years of employment. No contract, payroll or precise dates are cited.",
                   ("stoltz","facey"),("kapl",),field="named",location=("Aleppo",None,"Syria")),
            result("berkeley","University of California at Berkeley","Undergraduate and graduate student","student","high",B,
                   "Enrolled in 1935; undergraduate degree 1937 and master's 1938",EARLY,
                   "Berkeley identifies George S. Rentz Jr. as a master's graduate in 1938. Facey's introduction describes enrollment, earlier undergraduate work and doctoral research interrupted by war.",
                   "Academic enrollment and fellowship history are not classified as employment.",
                   ("berkeley","facey","kapl"),start="1935",location=("Berkeley","California","United States")),
            result("coi","Co-ordinator of Information","Representative in Cairo","government_assignment","medium",C,
                   "Reported 1942 predecessor assignment; exact effective days unknown",IMMEDIATE,
                   "Facey places COI representation in Cairo directly before Rentz's OSS work in 1942.",
                   "Aramco corroborates OSS work in Cairo but telescopes the later chronology. It does not document the COI order. The subsequent oil-company employment is not pre-OSS.",
                   ("facey",),("aramco","timeline"),start="1942",end="1942",immediate=True,location=("Cairo",None,"Egypt")),
        ]
    if k==REPP:
        return [
            result("curtiss","Curtiss Aircraft","Inspector, then riveter","employment","high",B,
                   "About a year before August 1942 Marine enlistment; exact payroll dates unknown",IMMEDIATE,
                   "Reppenhagen describes about a year at Curtiss, first inspecting and then riveting, before he enlisted in the Marines.",
                   "The Army's 1942 contract corroborates the Buffalo division's historical name. The interview does not establish a specific plant number; the Army teaching category is not a prewar job.",
                   ("repp1","repp8"),("curtiss","army"),field="named",last=True,end="1942",location=("Buffalo","New York","United States")),
            result("buffalo","University of Buffalo","Student in history teaching","student","high",B,
                   "Degree dated 1940 in the interview",EARLY,
                   "Reppenhagen recalls receiving a history teaching degree from the University of Buffalo in 1940.",
                   "The degree is education. The oral history places his school teaching after the war.",
                   ("repp1",),end="1940",location=("Buffalo","New York","United States")),
            result("marines","Marines","Officer-program trainee (not a commission)","military_assignment","high",B,
                   "Enlisted August 1942; active duty October; returned home after December course",EARLY,
                   "Reppenhagen recalls Marine officer training before reporting to the Army in April 1943.",
                   "The course is not evidence that he earned a Marine commission or moved directly from the Marines to OSS.",
                   ("repp1",),("army",),start="1942-08",end="1942-12",location=("Quantico","Virginia","United States")),
            result("drew","Drew Field","Army aircraft-warning assignment","military_assignment","high",B,
                   "Short assignment in 1943 before OSS recruitment; exact orders unavailable",IMMEDIATE,
                   "Reppenhagen places his volunteer recruitment immediately after assignment to Drew Field and describes reporting to OSS shortly afterward.",
                   "The oral history gives the sequence and station but no exact OSS reporting day or unit designation.",
                   ("repp1","repp8"),("army",),start="1943",immediate=True,location=("Tampa","Florida","United States")),
        ]
    if k==ALFRED:
        return [
            result("division","Hqrs. 27th Division","Assistant inspector and mustering detail","military_assignment","high",A,
                   "Scheduled for February 1926; completion is not independently attested",EARLY,
                   "The December 1925 state publication lists Captain Reutershan as an assistant for scheduled February 1926 inspection and mustering.",
                   "This is a scheduled military detail, not proof of permanent posting or civilian employment.",
                   ("guard25",),start="1926-02",end="1926-02"),
            result("guard","New York National Guard","Military Police commander, Camp Smith review","military_assignment","high",A,
                   "Reported during the August 1933 review",EARLY,
                   "The October 1933 Guard journal identifies Major Reutershan as commanding military police for the August Camp Smith review.",
                   "The temporary duty does not date the beginning or end of a permanent command.",
                   ("guard33",),start="1933-08",end="1933-08"),
            result("staff","Second Corps Area Command and General Staff School","National Guard officer attending staff course","military_assignment","high",A,
                   "First subcourse, November 26–December 9, 1939",EARLY,
                   "The state adjutant general lists Lt. Col. Alfred D. Reutershan among Guard officers attending the 1939 staff course.",
                   "This documents a short military course, not his unnamed civilian workplace.",
                   ("guard39",),("division",),start="1939-11-26",end="1939-12-09",location=("Camp Dix","New Jersey","United States")),
        ]
    if k==REXROAD:
        return [
            result("glenville","Glenville State College","Undergraduate student","student","high",B,
                   "Graduated 1938; institution then called Glenville State Teachers College",EARLY,
                   "Two Glenville publications identify Rexroad as a 1938 graduate. The college's archive gives the period name.",
                   "The retrospective alumni name is preserved as printed; the historical name is normalized separately.",
                   ("glenville","pioneer"),("glenhistory",),end="1938",location=("Glenville","West Virginia","United States")),
            result(None,None,"Seasonal timber-industry worker","employment","medium",C,
                   "Summers during college, before 1938 graduation",EARLY,
                   "Glenville's alumni profile reports that Rexroad supported his studies with summer timber work.",
                   "No timber company, job title, location or individual summer dates are given.",
                   ("glenville",),field="unnamed"),
            result("mercury","The Glenville Mercury","Student reporter","professional_affiliation","high",C,
                   "Byline dated January 12, 1937",EARLY,
                   "The student newspaper carries Rexroad's signed reporting, corroborating the alumni account.",
                   "A byline shows a publication affiliation; it does not establish wages or employment.",
                   ("mercury37","glenville"),start="1937-01-12",location=("Glenville","West Virginia","United States")),
        ]
    if k not in ARMY:
        return []
    raw,code,label,pg,layout=ARMY[k]
    day=date(1900+int(raw[4:]),int(raw[2:4]),int(raw[:2])).isoformat()
    early=day<"1942-06-13"
    reserve=layout==RESERVE
    strong=early or reserve
    assessment=("The Army record dates Reserve enrollment, not activation, posting or OSS transfer." if reserve else
                "The date precedes formal OSS, but does not establish a direct transfer." if early else
                "The Army record dates intake, not the first OSS assignment.")
    roles_=[result("army","U.S. Army","Enlisted Reserve Corps enrollment (activation unknown)" if reserve else "Army intake (unit unknown)",
                   "military_assignment","high" if strong else "medium",A,"Exact recorded date",EARLY if early else OPEN,
                   f"The exact-name Army comparison dates {'Reserve enrollment' if reserve else 'intake'} to {day}.",
                   assessment,("army","tech"),("timeline",) if early else (),start=day)]
    if label:
        roles_.append(result(None,None,label+" (Army civilian category)","student" if code=="992" else "unknown","medium",A,
                             "Army entry classification; civilian dates unknown",EARLY if early else OPEN,
                             f"The Army card records civilian category {code}: {label}.",
                             "The classification does not identify a named employer, school, work location or job dates.",
                             ("army",f"code-{pg}")))
    return roles_


def documents(prefix,page):
    idx,army,tech,codes=official()
    extent="35–46" if page==388 else "1–30"
    docs=[dict(index_doc(idx,prefix,page,35 if page==388 else 1,BOX),locator=f"Printed page {page}, rows {extent}; Box 640"),
          dict(army,key=prefix+"army",locator=f"Printed page {page} protected-field comparison; identifiers withheld"),
          dict(tech,key=prefix+"tech",locator="Physical images 44–46; Army entry, Reserve and occupation layouts"),
          source(prefix+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
                 "1941 COI; 1942 OSS; 1945 dissolution",A)]
    for pg in sorted({r[3] for k,r in ARMY.items() if k//100==page and r[3]}):
        docs.append(dict(codes,key=prefix+f"code-{pg}",stable_url=codes["stable_url"]+f"#page={pg}",
                         locator=f"Physical Army civilian-codebook image {pg}"))
    if page==389:
        docs.append(dict(codes,key=prefix+"code-031",stable_url=codes["stable_url"]+"#page=171",
                         locator="Physical image 171, category 0-31; comparison only for Reppenhagen's schooling and work chronology"))
    if page==388:
        specs=(
            ("danes","https://tidsskrift.dk/geografisktidsskrift/article/download/48467/61387/107155#page=1",
             "Anker Rentse (memorial)","Editors of Geografisk Tidsskrift","Royal Danish Geographical Society","1950",
             "Volume 50, p. 1; ØK, 1922–1927 ministry, 1933 irrigation appointment and wartime sequence",C),
            ("auckland","https://www.aucklandmuseum.com/collection/object/1160285",
             "Vocabulary of English-Malay, Javanese, Sundanese and Dutch",None,"Auckland War Memorial Museum Tāmaki Paenga Hira",None,
             "Item 1160285, subject notes; irrigation and British service",B),
            ("archipel","https://revue-archipel.fr/pdfnumeros/HORS_SERIE_2%282022%29.pdf#page=27",
             "Patani Through Foreign Eyes: introduction",None,"Archipel","2022",
             "Physical image 27, footnote 60; different earliest date and no 1924 appointment",C),
            ("museum1932","https://tidsskrift.dk/geografisktidsskrift/article/download/47956/60364?inline=1",
             "Nationalmuseets etnografiske Samling 1932",None,"Danish National Museum; Geografisk Tidsskrift",None,
             "Annual report for 1932, printed pp. 76–77; identifies Rentse as plantation manager",C),
            ("eac","https://trap5.lex.dk/kapitel/storkoebenhavns-erhvervsliv-i-befolkning-erhverv-og-trafik/",
             "Storkøbenhavns erhvervsliv",None,"Trap Danmark",None,
             "Entry for A/S Det Østasiatiske Kompagni (The East Asiatic Company, Limited); name normalization only",C),
            ("facey","https://www.academia.edu/42015471/George_Rentz_and_the_Birth_of_Wahhabism_in_Saudi_Arabia",
             "George Rentz and the Birth of Wahhabism in Saudi Arabia","William Facey","Arabian Publishing; author's copy", "2004",
             "Introduction, printed pp. 7–9; Aleppo, Berkeley, COI before OSS and 1946 Aramco start",C),
            ("aramco","https://www.aramcolife.com/-/media/aramco-life/publications/history-books/history-book-english-v-1.pdf#page=159",
             "Aramco company history, volume 1, Expansion",None,"Saudi Aramco",None,
             "Printed p. 149, physical p. 159; Cairo OSS association and later employment, not the COI date",B),
            ("stoltz","https://tile.loc.gov/storage-services/service/mss/mfdip/2004/2004sto05/2004sto05.pdf#page=2",
             "Interview with William A. Stoltzfus Jr.","William A. Stoltzfus Jr.","Library of Congress / Association for Diplomatic Studies and Training",None,
             "mfdipbib001137, transcript p. 2; principal's school and Rentz as teacher/tutor for one recalled year",C),
            ("berkeley","https://melc.berkeley.edu/about/history-melc","History of Middle Eastern Languages and Cultures",None,
             "University of California, Berkeley",None,"1920s–1930s section, 1938 named M.A. entry",B),
            ("kapl","https://kapl.org.sa/en/media-center/megazine-and-services/ahwal-al-marefah/view/3d00018c-f237-48d9-ad8b-07bbfcaae37b?tab=articles",
             "George Rentz biographical account",None,"King Abdulaziz Public Library",None,
             "Syria teaching and Berkeley degrees; scope does not establish exact dates at the named school",B),
        )
    else:
        repp="https://museum.dmna.ny.gov/application/files/1915/9464/6045/Reppenhagen_Robert.pdf"
        specs=(
            ("repp1",repp+"#page=1","Robert Reppenhagen interview","Robert Reppenhagen; interviewer Robert von Hasseln",
             "New York State Military Museum","2001-02-20","Transcript p. 1, university, Curtiss, Marine course, Army dates and Drew Field assignment",B),
            ("repp8",repp+"#page=7","Robert Reppenhagen interview","Robert Reppenhagen; interviewer Robert von Hasseln",
             "New York State Military Museum","2001-02-20","Transcript pp. 7–8, Curtiss inspection and riveting; p. 6, later teaching",B),
            ("curtiss","https://www.gao.gov/products/b-58371","Decision B-58371",None,"U.S. General Accounting Office","1946-08-14",
             "Description of Curtiss-Wright Corporation, Airplane Division, Buffalo Plants, under the June 1942 contract; not a staff roll",A),
            ("guard25","https://museum.dmna.ny.gov/application/files/5415/7971/0489/NYNG1925_12.pdf#page=8",
             "The New York National Guardsman: inspections and musters",None,"New York National Guard","1925-12",
             "Physical image 8, 71st Infantry schedule, Reutershan listed as assistant",A),
            ("guard33","https://museum.dmna.ny.gov/application/files/9115/7971/7277/NYNG1933_10.pdf#page=5",
             "President Roosevelt Reviews 87th Brigade at Camp Smith",None,"The New York National Guardsman","1933-10",
             "Physical image 5, identifies Reutershan in military police command at the review",A),
            ("guard39","https://museum.dmna.ny.gov/application/files/4916/1141/3419/AG_Report_1939.pdf#page=62",
             "Annual Report of the Adjutant General for 1939",None,"New York State","1940",
             "Physical image 62, staff course dates and named Army National Guard participants",A),
            ("division","https://museum.dmna.ny.gov/application/files/1616/2342/9204/Pictorial_History_27th_Division_1940-41.pdf#page=27",
             "Pictorial History, Twenty-Seventh Division, United States Army, 1940–1941",None,"New York State Military Museum",None,
             "Printed p. 19, physical image 27, special staff / Reutershan caption",A),
            ("glenville","https://www.glenville.edu/sites/default/files/assets/mercury_19930407.pdf#page=5",
             "Rexroad Named Alumnus of the Year",None,"The Glenville Mercury","1993-04-07",
             "p. 5, 1938 graduation, summer timber work, student reporting and Cowen teaching",C),
            ("mercury37","https://www.glenville.edu/sites/default/files/assets/mercury_19370112.pdf#page=1",
             "Learn to Do by Doing","Vorley Rexroad","The Glenville Mercury","1937-01-12",
             "Page 1, signed byline and Glenville State Teachers College masthead",C),
            ("glenhistory","https://www.glenville.edu/library/archives/history","A Brief History of Glenville State University",None,
             "Glenville State University Archives",None,"1931 name change to Glenville State Teachers College",B),
            ("pioneer","https://www.glenville.edu/sites/default/files/2021-01/todays_pioneer_spring_2003.pdf#page=25",
             "Today's Pioneer: Vorley Michael Rexroad '38",None,"Glenville State College","2003",
             "Physical image 25, class year and wartime service context",B),
            ("dartmouth","https://archive.dartmouthalumnimagazine.com/article/1943/8/1/dartmouth-war-directory",
             "Dartmouth War Directory",None,"Dartmouth Alumni Magazine","1943-08",
             "Rexford entry; student/service context, not a civilian employer",B),
            ("resio","https://www.dni.gov/files/NCSC/documents/ci/CI_Reader_Vol2.pdf",
             "Counterintelligence Reader, Volume 2: Counterintelligence in World War II",None,"Office of the Director of National Intelligence",None,
             "Resio entry in Italian wartime service discussion; earlier evidence not amended here",A),
            ("reveret","https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf",
             "Dossiers individuels d'agents des réseaux de résistance",None,"Service historique de la Défense",None,
             "GR 28 P 4, Réveret filing context, not a prior job",A),
        )
    docs.extend(source(prefix+key,*spec) for key,*spec in specs)
    return docs


def organizations(db,prefix,page):
    rows=[("army",ARMY_ID)]
    new=[]
    if page==388:
        rows.extend([("agri","09cbe70b-fd4b-5c6c-b59c-141ecb8f4bdf"),
                     ("british","470644fd-e3dc-5a3c-b930-314c43f92b42"),
                     ("berkeley","dd5d0a44-0368-5e91-a5d3-074de36840ed"),
                     ("coi","7717ee63-f94b-59b6-a06e-5b0f44350338")])
        new.extend([
            ("eac","East Asiatic Company","Det Østasiatiske Kompagni","trading and plantation company","business_and_industry",
             "Copenhagen","Denmark","Historical Danish name; Rentse's exact Malaya plantation and employing subsidiary are unknown."),
            ("aleppo","North Syria School for Boys","North Syria School for Boys","school","academia_and_research",
             "Aleppo","Syria","Stoltzfus identifies it as the predecessor of Aleppo College; the period name is retained."),
        ])
    else:
        rows.extend([("buffalo","aad9fad6-1e64-5b0a-8340-412e515d3a03"),
                     ("marines","48217a0d-8af9-5502-b0ed-f24d49f634f9"),
                     ("division","79b51239-5ef4-5e4a-9c84-edee99206ea2"),
                     ("guard","3cc32a4b-bb5c-5047-a2d9-fa3b46632938")])
        new.extend([
            ("curtiss","Curtiss-Wright Corporation, Airplane Division (Buffalo)","Curtiss-Wright Corporation, Airplane Division, Buffalo Plants",
             "aircraft manufacturer","business_and_industry","Buffalo","United States","Historical name from the June 1942 contract as cited by GAO. No specific plant number assigned."),
            ("drew","Drew Field","Drew Field","military airfield","military","Tampa","United States","Retains period post name; not a civilian employer."),
            ("staff","Second Corps Area Command and General Staff School","Second Corps Area Command and General Staff School",
             "military school","military",None,"United States","1939 Camp Dix subcourse; not merged with the Fort Leavenworth school."),
            ("glenville","Glenville State Teachers College","Glenville State Teachers College","teacher training college",
             "academia_and_research","Glenville","United States","Period name from June 1931; later Glenville State College and Glenville State University."),
            ("mercury","The Glenville Mercury","The Glenville Mercury","student newspaper","journalism_and_media","Glenville",
             "United States","Contemporary college publication; byline not evidence of paid employment."),
        ])
    orgs=[existing_org(db,prefix+k,oid) for k,oid in rows]
    for k,name,hist,typ,sector,city,country,note in new:
        orgs.append(dict(key=prefix+k,canonical_name=name,historical_name=hist,organization_type=typ,sector=sector,
                         city=city,country=country,normalization_notes=note))
    return orgs


def amend_rentse(db,bundle):
    old=json.loads((ROOT/"research/evidence-page388-remenih-rentz-review_batch-797_2026-10-14.json").read_text())
    aff=next(a for a in old["affiliations"] if a["key"]=="anker-rentse-kelantan-government-b797")
    claim=next(c for c in old["claims"] if c.get("affiliation_key")==aff["key"])
    bundle["organizations"].append(existing_org(db,aff["organization_key"],"6aa91820-766c-598c-91bd-39d923c847d7"))
    bundle["affiliations"].append(dict(aff,role_title="Irrigation Officer",occupation="Irrigation Officer",
          start_date="1933",date_precision="Irrigation appointment in 1933; served until the 1941 invasion",
          research_notes=RENTSE_TIME))
    phrase="The Danish memorial and Auckland Museum identify Anker Rentse as Kelantan's Irrigation Officer from 1933 until the wartime invasion."
    bundle["claims"].append(dict(claim,claim_text=phrase,evidence_excerpt=None,evidence_paraphrase=phrase,
          temporal_assessment=RENTSE_TIME,match_notes=RENTSE_TIME,
          sources=[dict(source_key=P+"388-"+key) for key in ("danes","auckland")]+
                  [dict(source_key=P+"388-archipel",support_type="context_only")]))


def build(db,file,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion predates start.")
    verify(db,file)
    bundle={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    for page in (388,389):
        pref=P+f"{page}-"
        case={}
        for k,(name,_,ident,status,refs,note,step) in ROWS.items():
            if k//100!=page:
                continue
            n=1 if page==388 else {38908:7,ALFRED:7,38925:7,38926:19}.get(k,6)
            context=(*refs,"code-031") if k==REPP else refs
            case[k%100]=(name,BOX,OLD.get(k,ARCHIVE),n,ident,status,
                         ["George S. Rentz Jr."] if k==RENTZ else None,
                         note,"Box 640: "+step,context,roles(k))
        part=assemble(db,started,completed,documents(pref,page),organizations(db,pref,page),case,
                      prefix=pref,reviewer=REVIEWER,page=page)
        for a in part["research_attempts"]:
            k=100*page+int(a["key"].rsplit("-",1)[1])
            name,_,_,_,refs,note,_=ROWS[k]
            base=tuple(dict.fromkeys((*refs,*(("army",) if k in ARMY else ()))))
            a.update(query_text=f'Box 640 documentary review: "{name}"; '+("; ".join(base) if base else
                        "printed index and prior candidate assessment"), query_variant_type="box640_documentary_review",
                     rejection_reasons=note,candidate_sources_rejected=int(k in OTHER or k==38910))
        for u in part["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        for k in bundle:
            bundle[k].extend(part[k])
    amend_rentse(db,bundle)
    for s in bundle["sources"]:
        s["access_date"]=DATE
    return dict(bundle,bundle_version=P+"v1",reviewer=REVIEWER)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    a=parser.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        out=build(db,a.army_zip,a.started,a.completed)
    EvidenceBundle.model_validate(out)
    OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
