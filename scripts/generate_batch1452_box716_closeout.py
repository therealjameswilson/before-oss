"""Recheck Box 716 across three printed pages, including the interleaved Siaholm filing."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1451_box715_closeout import PREWAR

BOX, DATE, PREFIX = 716, "2026-12-06", "b1452-box716-"
OUT = ROOT / f"research/evidence-box716-closeout_batch-1452_{DATE}.json"
SIAHOLM = (426,32)
SIVAK, SIVY, SKABO, SKARZYNSKI, SKEPPSTEDT, SKERPAN, SKGOLSVIK = ((430,r) for r in (29,31,36,39,43,44,46))
SKIDELSKY, SKILENES, SKINNARLAND, SELBY, SKIRIOTIS, SKJOLSVIK, SKOGSTAD, SKOKOS = ((431,r) for r in (2,5,6,11,14,15,16,17))
CONFLICT = "conflicting_sources"
SHARED = ("The differently named OSS filings share a protected field, but the Army card under it names someone else. "
          "Retain separate entities and do not attach the Army event, civilian code or a shared career to either.")
SKABO_ID = ("The rare exact name and initials align across the OSS index, Indiana's 1922 yearbook and the 1938 "
            "Guard portrait roster. The OSS unit history corroborates the name and rank; neither it nor the "
            "Guard records proves continuous duty, a named civilian workplace or a direct transfer.")
SKARZYNSKI_ID = ("The exact distinctive name appears in the OSS awards memorandum and index. The memorandum "
                 "labels him a civilian at that wartime point. A scholarly account says he escaped intending "
                 "to join the French Army but was recruited by OSS in Paris; this does not confirm French enlistment.")
SKINNARLAND_ID = ("The distinctive name, printed Norwegian note and compatible wartime service identify the person. "
                  "The museum dates enlistment in the British SOE's Norwegian company to March 1942 and puts "
                  "Mårvatn work after his return to Norway. No reviewed record dates the transition to the indexed OSS role.")
SKINNARLAND_WORKSITE = ("The museum locates his pre-invasion engineering at the Møsvatn dam; the radio register "
                         "describes prewar work at Norsk Hydro in Vemork. They could describe separate jobs, "
                         "but do not establish a payroll employer for either dam or a last civilian employer.")
SELBY_ID = ("The distinctive full name in the Tempe faculty catalog matches Caltech's physics record. "
            "Caltech's alumni notice links that career to wartime Army service compatible with the indexed rank. "
            "The first OSS assignment date has not been established.")
SKIDELSKY_ID = ("The unusual exact name and compatible art journalism chronology support a probable match, not a documented "
               "wartime identity bridge. Syracuse's correspondence inventory and its exhibition catalog concern "
               "the writer, but do not establish the date of her OSS employment. A diplomatic list entry shows "
               "no official rank or job title and is not treated as employment.")
SKILENES_ID = ("The nonshared protected field and distinctive surname agree, but the Army card has Nicholas, "
               "not Nicholson. The 1943 card is retained as a qualified date and civilian category; a signed "
               "personnel jacket is still needed to confirm the given name.")
SKOKOS_ID = ("The War Department general order corroborates the exact name, rank and protected field; "
             "the Greek archive's OSS roster independently spells Skokos. The nonshared Army card spells "
             "the surname Skwkos, so retain the index spelling and state the discrepancy.")

ROWS = {
    SIAHOLM:("Victor J Siaholm",4,U,ARCHIVE,ARCHIVE,"The Box 716 filing is interleaved on p. 426. The clipped note does not establish an actual transfer or alternative identity.","Ask the archive to interpret ?move t; obtain signed spelling, work and assignment records.",()),
    (430,28):("Howard R Sites",1,U,ARCHIVE,ID,"One literal Army result does not link this initialized filing through an independent identifier or a dated civilian workplace.","Obtain the signed full name and two identifying details.",()),
    SIVAK:("Paul D Sivak",1,H,ARCHIVE,TEMPORAL,"The exact Army card dates February 1942 and codes an acting occupation. It does not identify a company, theater or named performance. Similar literary names do not establish earlier work.","Find a period cast list and another biographical identifier, and compare first COI or OSS orders.",("chronology",)),
    (430,30):("Morgan M Sivia",1,U,ARCHIVE,ID,"The nonshared protected comparison missed; spelling variants have not linked a dated workplace.","Check the original field and signed surname before connecting a same-name career.",()),
    SIVY:("Michael W Sivy",1,H,ARCHIVE,TEMPORAL,"The exact record is a 1942 reserve event with a beverage-production grouping. Carnegie lists the distinctive initialized name in the class of 1943 and describes later Army orientation work; neither source names a civilian bottler or dates his first OSS assignment.","Check enrollment, active-service and Camp Lee posting records and the first OSS appointment.",("sivy-tartan","sivy-roll","sivy-camp")),
    (430,32):("Robert J Siwecki",1,U,ARCHIVE,ID,"A literal Army lead lacks a second identifier and does not document an earlier workplace for the filing.","Compare the signed full name, Army branch and work record.",()),
    (430,33):("William R Sizemore",1,U,ARCHIVE,ID,"Multiple Army name leads lack a protected or independent link to this initialized filing.","Use two corroborating identifiers and a dated local or service record.",()),
    (430,34):("Earl E Sizer",1,U,ARCHIVE,ARCHIVE,"The exact initialized name did not establish an independently corroborated earlier job.","Retrieve the signed work history and first appointment.",()),
    (430,35):("Elizabeth R Sizer",1,U,ARCHIVE,ARCHIVE,"No corroborated early role was tied to the initialized name. A nearby surname does not establish identity.","Request the signed name, employment statement and first wartime appointment.",()),
    SKABO:("Hans H Skabo",1,H,OCC,OCC,SKABO_ID,"Locate federal activation and OSS appointment orders; check a contemporary employer directory separately.",("guard1922","guard1938","skabo-oss")),
    (430,37):("John W Skadan",1,U,ARCHIVE,ID,"The literal Army lead lacks an eligible protected comparison or equivalent link; no civilian employer was assigned.","Compare a signed full name and earliest assignment with service and local records.",()),
    (430,38):("Victor W Skala",1,U,ARCHIVE,ARCHIVE,"No dated work is linked by more than name similarity to the initialized filing.","Find a signed identity and work or earlier assignment record.",()),
    SKARZYNSKI:("Youri Skarzynski",1,H,OCC,TEMPORAL,SKARZYNSKI_ID,"Inspect the cited original Paris recruitment and French military records before assigning earlier military service or civilian work.",("sk-war","sk-history")),
    (430,40):("Emil M Skasa",1,U,ARCHIVE,ID,"The nonshared exact protected comparison missed. No alternate spelling or occupation was assigned.","Verify the original field and signed surname and locate earlier orders.",()),
    (430,41):("Paul E Skeen",1,H,ARCHIVE,TEMPORAL,"The exact card describes a residual mechanic and repair grouping, not a named plant or precise trade. Another literal record was not attributed.","Find a named workplace and earlier service orders.",()),
    (430,42):("Richard P Skelton",1,U,ARCHIVE,ID,"One literal Army lead and other similar-name records lack the required independent identifiers.","Find two matching details and a dated work or service record.",()),
    SKEPPSTEDT:("Axel B Skeppstedt",1,H,ARCHIVE,TEMPORAL,"The exact Army card records a machinist category. A 1923 patent credits the distinctive name but does not establish an employer or the timing of his last job.","Compare the patent inventor with the signed work statement and first military orders.",("skeppstedt-patent",)),
    SKERPAN:("Alfred A Skerpan",1,H,OCC,OCC,"Harvard's scholarship list, Yale's complete dissertation name and the Air University OSS biography agree. A March 1942 signed historical book review is independent evidence of scholarly work, not employment at the publishing university.","Find the 1942 personnel action and any paid graduate appointment; do not backdate the 1943 Yale dissertation or postwar Kent State job.",("air-university","harvard","yale","journal")),
    (430,45):("Walter Skerpan",1,U,ARCHIVE,ID,"The literal Army lead is not linked by a protected match or another contemporary record. Alfred's academic career is separate.","Verify the signed name and earlier work from this person's own records.",()),
    SKGOLSVIK:("H Skgolsvik",1,"conflicting",CONFLICT,CONFLICT,SHARED,"Retrieve this jacket and the Skjolsvik jacket separately; compare signed names and issuing authority.",()),
    (431,1):("Arthur A Skiathitis",1,H,ARCHIVE,TEMPORAL,"The exact Army card gives the retail-manager grouping, not a named store. The later indexed grade is not the person's intake rank.","Find the employer and separate enlistment, posting and OSS orders.",()),
    SKIDELSKY:("Sibilla Skidelsky",1,"probable",ARCHIVE,ID,SKIDELSKY_ID,"Locate a signed OSS appointment or work statement. Check contracts rather than equating each byline with a staff appointment.",("skid-study","skid-museum","skid-syr","skid-rehn","diplomatic-1936")),
    (431,3):("James W Skidmore",1,U,ARCHIVE,ARCHIVE,"No independent identifier ties an earlier role to this initialized filing. Richard C is separate.","Obtain full signed name and dated employment or earlier assignment.",()),
    (431,4):("Richard C Skidmore",1,U,ARCHIVE,ARCHIVE,"No reliably linked earlier employer was found in the reviewed leads; do not attach James W's filing.","Obtain the original signed identity and work statement.",()),
    SKILENES:("Nicholson Skilenes",1,H,ARCHIVE,TEMPORAL,SKILENES_ID,"Verify the signed given name, identify the textile workplace and date the first service posting.",()),
    SKINNARLAND:("Einar Skinnarland",1,H,OCC,TEMPORAL,SKINNARLAND_ID+" "+SKINNARLAND_WORKSITE,"Seek the personnel agreement establishing OSS status and the original dam payroll or work register; do not use SOE enrolment as OSS recruitment.",("industrial","nia","radio")),
    (431,7):("John P Skinner",1,H,ARCHIVE,TEMPORAL,"One exact Army card records a packing, filling and related grouping. Other literal leads and nearby Skinners do not supply this person's employer.","Find the worksite and the first COI, OSS or Army assignment separately.",("chronology",)),
    (431,8):("Joseph Skinner",1,U,ARCHIVE,ID,"The literal Army lead lacks the identifying details necessary to assign an earlier role.","Locate the signed full name and at least two independent matching details.",()),
    (431,9):("Ralph C Skinner",1,U,ARCHIVE,ID,"Two literal records do not corroborate this unnumbered filing or identify a dated workplace.","Compare signed full name and original appointment, branch and work history.",()),
    (431,10):("Samual F Skinner",1,U,ARCHIVE,ARCHIVE,"The printed given name is Samual. Alternate spellings do not establish an identity or earlier work.","Obtain the original signed given name and prior work or service statement.",()),
    SELBY:("Selby M Skinner",1,H,ARCHIVE,PREWAR,SELBY_ID,"Confirm the dates of the Canton and Caltech appointments, verify the Chicago teaching chronology and obtain Army and OSS orders.",("asu","caltech-thesis","caltech-news","chicago")),
    (431,12):("Thomas E Skinner",1,H,ARCHIVE,TEMPORAL,"The exact Army card's civilian radio-operator code does not establish Army specialty, a broadcaster or a station; other same-name cards are not linked.","Find original station and service records.",()),
    (431,13):("George B Skipper",1,H,ARCHIVE,TEMPORAL,"The nonshared Army match identifies a payroll and timekeeping grouping, not a firm or an exact title.","Obtain an original workplace history and posting sequence.",()),
    SKIRIOTIS:("Christ Skiriotis",1,H,ARCHIVE,TEMPORAL,"The exact Army card dates to April 1946, after formal OSS. A memorial independently names him in wartime service but does not establish an earlier workplace or transfer.","Seek wartime enlistment documents and preceding orders; do not backdate the 1946 record.",("skiriotis-memorial","chronology")),
    SKJOLSVIK:("Hakon A Skjolsvik",1,"conflicting",CONFLICT,CONFLICT,SHARED,"Obtain both jackets and a separately corroborating original identifier before changing the entity.",()),
    SKOGSTAD:("Erling Skogstad",1,H,ARCHIVE,ARCHIVE,"The historical society preserves wartime testimony under this distinctive name, but it does not date earlier employment or the transition into the indexed OSS role. Retain the clipped Norwegian note.","Find the original Norwegian appointment and first OSS agreement and prewar workplace.",("skogstad",)),
    SKOKOS:("Sidney P Skokos",1,"confirmed",ARCHIVE,TEMPORAL,SKOKOS_ID,"Find the exact civilian workplace and first pre-OSS Army orders; keep Skokos separate from Skokoski.",("go5","greek-roster")),
}

CARDS = {
    SIVAK:("090242","002",ENTRY,170,"Acting (actors and actresses)",H),
    SIVY:("200742","403",RES,173,"Beverage production occupations",H),
    (430,41):("120842","583",ENTRY,175,"Mechanics and repair workers, not elsewhere classified",H),
    SKEPPSTEDT:("030543","475",ENTRY,173,"Machinists",H),
    (431,1):("290442","072",ENTRY,171,"Retail managers",H),
    SKILENES:("100743","627",ENTRY,173,"Fabrication of textile products, not elsewhere classified","medium"),
    (431,7):("200242","768",ENTRY,174,"Packing, filling, labeling, marking, bottling and related work",H),
    (431,12):("271143","061",ENTRY,171,"Radio operators",H),
    (431,13):("211242","126",ENTRY,171,"Paymasters, payroll clerks and timekeepers",H),
    SKIRIOTIS:("030446","000",ENTRY,None,None,H),
    SKOKOS:("301142","900",ENTRY,174,"Manufacture of miscellaneous electrical equipment","confirmed"),
}
MISSES = {(430,30),(430,40)}
MISMATCHES = {SKILENES,SKOKOS,SKGOLSVIK,SKJOLSVIK}
LITERALS = {(430,28):1,SIVAK:1,SIVY:1,(430,32):1,(430,33):3,(430,37):1,(430,41):2,(430,42):1,
            SKEPPSTEDT:1,(430,45):1,(431,1):1,(431,7):7,(431,8):1,(431,9):2,(431,12):3,(431,13):1,SKIRIOTIS:1}


def verify(db, archive):
    rows = db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    ranks = {(431,1):"SGT",SKINNARLAND:"1ST LT",SELBY:"LT COL",SKIRIOTIS:"T/5",SKOKOS:"SGT"}
    notes = {SIAHOLM:"?move t",SKINNARLAND:"R. Norw",SKOGSTAD:"Norwegi"}
    shared = {SKGOLSVIK,SKJOLSVIK}
    assert [tuple(row)[:6] for row in rows] == [
        (*pos,d[0],ranks.get(pos,""),notes.get(pos,""),"230/86/40/07") for pos,d in ROWS.items()]
    ids,diag = plan(db,426,431,True)
    selected = {k:(v["page"],v["row"]) for k,v in diag.items() if (v["page"],v["row"]) in ROWS}
    assert len(selected)==15 and set(selected.values())==CARDS.keys() | MISSES | shared
    assert all(diag[k]["comparison_basis"]=="exact_eight_digit" and
               bool(diag[k]["shared_identifier"])==(pos in shared) for k,pos in selected.items())
    actual = {}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        pos = selected.get((card.source_record_id,card.person_id))
        if pos:
            assert pos not in actual
            actual[pos] = (card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
            if pos==SKILENES:
                assert card.army_name=="SKILENES NICHOLAS"
            elif pos==SKOKOS:
                assert card.army_name=="SKWKOS SIDNEY P"
    expected = {pos:("name_conflict" if pos in MISMATCHES else "name_agrees",dt,code,layout)
                for pos,(dt,code,layout,*_) in CARDS.items()}
    expected.update({pos:("name_conflict","140842","245",ENTRY) for pos in shared})
    assert actual==expected
    counts = {}
    for i in range(0,len(rows),12):
        probes = {f"{pg}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                  for pg,r,_,_,_,_,s,f,m,x,v in rows[i:i+12]}
        for key,hits in scan_name_leads_bounded(archive,probes).items():
            assert not hits.saturated
            if hits.leads:
                counts[tuple(map(int,key.split(":")))]=len(hits.leads)
    assert counts==LITERALS


def roles(pos):
    out = []
    if pos in CARDS and pos!=SKIRIOTIS:
        dt,_,layout,page,label,identity = CARDS[pos]
        grade = "medium" if identity=="medium" else "high"
        event = "Enlisted Reserve Corps entry" if layout==RES else "Army intake"
        timing = ("This reserve event does not date federal activation or the first OSS assignment."
                  if layout==RES else "This event predates formal OSS; its relationship to the earlier COI is unknown."
                  if pos in {SIVAK,(431,7)} else "The card dates the Army event, not the first permanent posting or the OSS assignment.")
        more = ("go5","greek-roster") if pos==SKOKOS else ("chronology",) if pos in {SIVAK,(431,7)} else ()
        out.append(result("army","U.S. Army",f"{event}; first posting not established","military_assignment",grade,A,
            "Dated Army-card event only",OPEN,f"The protected-field comparison dates this {event} event to {historical_entry_date(dt)}.",
            timing,("army","tech"),more,start=historical_entry_date(dt)))
        out.append(result(None,None,label,"unknown","medium",A,"Civilian category on dated Army card",OPEN,
            f"The Army's civilian classification indicates {label.lower()}.",
            "This code cannot identify a particular workplace, specific duties or exact tenure.",
            ("army",f"code{page}"),more if pos==SKOKOS else ()))
    if pos==SIVY:
        out.extend([
            result("carnegie","Carnegie Institute of Technology","Student, class of 1943","student","high",B,
                "Class listing in 1943; start and attendance dates not documented",OPEN,
                "Carnegie's contemporary newspaper and alumni roll list Michael William Sivy in the class of 1943.",
                "Student or class affiliation is not a college job. The 1942 reserve date does not establish when his study ended or OSS service began.",
                ("sivy-tartan","sivy-roll"),location=("Pittsburgh","Pennsylvania","United States")),
            result("army","Army Service Forces Training Center, Camp Lee","Orientation Section narrator, actor and writer",
                "military_assignment","medium",B,"Reported in the March 1945 alumni issue; not dated orders",OPEN,
                "The Carnegie alumni magazine reports an Army posting in the Camp Lee headquarters detachment.",
                "Wartime military work, not a civilian theater job; its timing relative to the first OSS appointment is open.",
                ("sivy-camp",),location=(None,"Virginia","United States")),
        ])
    if pos==SKABO:
        out.append(result("guard","113th Engineers, Indiana National Guard","First lieutenant, Company C, 113th Engineers",
            "military_assignment","high",A,"1922 state yearbook snapshot",EARLY,
            "Indiana's 1922 yearbook lists Hans H. Skabo as first lieutenant in Company C, 113th Engineers, at Gary.",
            "This is a rostered 1922 appointment, not evidence of a continuous posting or a civilian job.",
            ("guard1922",),("guard1938",),location=("Gary","Indiana","United States")))
    if pos==SKERPAN:
        out.append(result(None,None,"Published historical book reviewer","professional_affiliation","high",C,
            "March 1942 journal issue; appointment dates not established",EARLY,
            "The Journal of Modern History's March 1942 issue credits Alfred A. Skerpan with a review on Ukrainian history.",
            "The publication precedes the formal OSS organization and does not establish any particular COI affiliation. "
            "A byline is not evidence of a job with the journal, press or Yale; Yale dates the dissertation to 1943.",
            ("journal",),("air-university","yale")))
    if pos==SKINNARLAND:
        out.extend([
            result("porsgrunn","den tekniske fagskolen i Porsgrunn","Technical school student","student","high",B,
                "Training precedes the engineering work in the museum's narrative",EARLY,
                "The museum describes technical schooling at Porsgrunn before his wartime career.",
                "No dates, graduation year or employment at the school are documented.",
                ("industrial",),location=("Porsgrunn","Telemark","Norway")),
            result("linge","Norwegian Independent Company No. 1","Member of Norwegian Independent Company No. 1 (Kompani Linge)",
                "military_assignment","high",B,"March 1942 enrolment, not formal OSS entry",EARLY,
                "The museum places Skinnarland's enlistment in the Norwegian SOE company after arrival in Britain in March 1942.",
                "The British SOE company is distinct from OSS. This posting predates formal OSS, but the date and nature of any later OSS assignment are not established.",
                ("industrial","nia"),start="1942-03",location=(None,None,"United Kingdom")),
        ])
    if pos==SELBY:
        out.extend([
            result("canton","Canton Christian College","Instructor in physical science","employment","high",A,
                "Listed as a previous appointment in July 1932; exact term not given",EARLY,
                "The 1932 Arizona faculty catalog records Skinner's earlier physical science instructorship at Canton Christian College.",
                "The appointment precedes the Tempe faculty listing; no continuous term or last civilian employer is inferred.",
                ("asu",),("caltech-thesis","caltech-news"),location=("Canton",None,"China"),field="named"),
            result("caltech","California Institute of Technology","Graduate assistant","professional_affiliation","high",A,
                "Two years reported in the 1932 faculty listing; dates not specified",EARLY,
                "Arizona's faculty catalog describes two years as a Caltech graduate assistant.",
                "The appointment is distinct from doctoral study. Pay terms are not documented and the records differ on the doctoral year.",
                ("asu",),("caltech-thesis",),location=("Pasadena","California","United States")),
            result("tempe","Arizona State Teachers College","Instructor in physical sciences","employment","high",A,
                "1932 faculty listing and reported appointment year; end date not given",EARLY,
                "The contemporary college catalog lists Selby Millmore Skinner as a physical sciences instructor at Tempe in 1932.",
                "An earlier named employer, not necessarily his final academic employer. No direct Tempe-to-Army or Tempe-to-OSS transition is documented.",
                ("asu",),("caltech-thesis","caltech-news"),start="1932",location=("Tempe","Arizona","United States"),field="named"),
        ])
    return out


def docs(pg,p,old):
    idx,army,tech,code = official()
    ranges={426:"32",430:"28–46",431:"1–17"}
    out=[dict(index_doc(idx,p,pg,{426:32,430:28,431:1}[pg],BOX),
              locator=f"Printed p. {pg}, rows {ranges[pg]}; Box 716, 230/86/40/07; protected fields withheld")]
    if pg==426:
        return out
    out.extend([dict(army,key=p+"army",locator=f"Protected same-field comparison for Box 716, p. {pg}; not used as a named-employer source"),
                dict(tech,key=p+"tech",locator="PDF images 44–46; event layout and civilian group field")])
    for page in ({430:(170,173,175),431:(171,173,174)}[pg]):
        out.append(dict(code,key=p+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",
                        locator=f"PDF image {page}; visually verified Army civilian occupation table"))
    old_sources={v["key"]:v for b in old for v in b["sources"]}
    copy = {430:{"guard1922":"indiana-yearbook-skabo-b881","guard1938":"indiana-guard-skabo-b881",
                "sk-war":"nara-skarzynski-award-b881","sk-history":"ijors-skarzynski-b881",
                "air-university":"air-university-skerpan-b881","harvard":"harvard-crimson-skerpan-b881","yale":"yale-skerpan-b881"},
            431:{"industrial":"nia-skinnarland-b882","skid-study":"columbia-skidelsky-b882","caltech-news":"caltech-selby-skinner-b882",
                 "go5":"war-department-go5-b882","skogstad":"malselv-skogstad-b882"}}[pg]
    for short,key in copy.items():
        d=dict(old_sources[key],key=p+short)
        if short in {"guard1938","sk-war","air-university","skogstad"}:
            d["stable_url"]+=f"#page={ {'guard1938':18,'sk-war':158,'air-university':131,'skogstad':3}[short]}"
        if short=="guard1938":
            d["locator"]="Printed p. 38, top row second portrait, Corps of Engineers and assistant chief of staff G-1"
        if short=="caltech-news":
            d.update(title="Caltech News, vol. 39, no. 3",locator="Alumni memorial notice; identifies Skinner's doctorate and Army service")
        out.append(d)
    rows = {
        430:[
            ("sivy-tartan","https://iiif.library.cmu.edu/file/TAR_1943_37_05_06221943/TAR_1943_37_05_06221943.pdf#page=4",
             "The Carnegie Tartan","Carnegie Institute of Technology","Carnegie Mellon University Libraries","1943-06-22","Printed p. 4, student listings; Michael William Sivy",B),
            ("sivy-roll","https://iiif.library.cmu.edu/file/ALU_1945_030_003_03001945/ALU_1945_030_003_03001945.pdf#page=8",
             "Carnegie Alumnus: Carnegie in Service","Carnegie Institute of Technology","Carnegie Mellon University Libraries","1945-03","PDF image 8; 1943 class roll and Army grade",B),
            ("sivy-camp","https://iiif.library.cmu.edu/file/ALU_1945_030_003_03001945/ALU_1945_030_003_03001945.pdf#page=15",
             "Carnegie Alumnus: Class Notes","Carnegie Institute of Technology","Carnegie Mellon University Libraries","1945-03","PDF image 15; short report of Camp Lee orientation assignment",B),
            ("skabo-oss","https://ossog.info/norway/norso_02.html","Norwegian OSS unit history","Art Frizzell, compiler",
             "OSS Operational Groups history",None,"Source acknowledgments connect Lt. Col. Hans H. Skabo to the wartime unit; no earlier work chronology",C),
            ("journal","https://www.journals.uchicago.edu/toc/jmh/1942/14/1","The Journal of Modern History, vol. 14, no. 1",
             "Alfred A. Skerpan, reviewer","University of Chicago Press","1942-03","Book Reviews, pp. 92–95; DOI 10.1086/236594",C),
            ("skeppstedt-patent","https://patentimages.storage.googleapis.com/29/94/29/2793140995111e/US1458447.pdf#page=5",
             "United States patent 1,458,447","Axel B. Skeppstedt and Eli Haddon","U.S. Patent Office","1923-06-12",
             "PDF image 5, inventor credit, not a statement of payroll employment",A),
        ],
        431:[
            ("nia","https://www.nia.no/menneskene/","Heltene fra Telemark: Einar Skinnarland","Norsk Industriarbeidermuseum",
             "Norwegian Industrial Workers Museum",None,"Skinnarland biography; dam engineering and March 1942 company enrolment",B),
            ("radio","https://www.krigsradioregisteret.no/radiooperatorer/einar-skinnarland/","Einar Skinnarland",
             "Krigsradioregisteret","Krigsradioregisteret",None,"Prewar narrative names Norsk Hydro at Vemork without payroll evidence for either dam",C),
            ("asu","https://d1rbsgppyrdqq4.cloudfront.net/prism/s3fs-public/c138/ASU_General_Catalog_1932-1933_pp_1-194.pdf#page=16",
             "Arizona State Teachers College Bulletin: Catalogue 1932–1933","Arizona State Teachers College","Arizona State University Library","1932-07",
             "General Series no. 6, printed p. 15, PDF image 16; faculty entry and Canton, Caltech and Tempe appointments",A),
            ("caltech-thesis","https://thesis.caltech.edu/16931/","Caltech dissertation record for Selby Millmore Skinner",
             "Selby Millmore Skinner","CaltechTHESIS","1933","Author, degree and year fields; DOI 10.7907/16yh-4903",A),
            ("chicago","https://www.ucls.uchicago.edu/uploaded/Files/Pages/LabLife_spring13.pdf#page=15","Number Cruncher",
             None,"University of Chicago Laboratory Schools","2013","Lab Life, Spring 2013; alumnus remembers a physical science course taught by Skinner",B),
            ("skid-museum","https://museum.syr.edu/wp-content/uploads/2013/02/1966-Zoltan-Sepeshy-Forty-Years-of-his-Work.pdf#page=15",
             "Zoltan Sepeshy: Forty Years of His Work",None,"Syracuse University Art Galleries","1966",
             "PDF image 15; quotes and attributes a Washington Post review to Skidelsky, February 21, 1937",B),
            ("skid-syr","https://library.syracuse.edu/digital/guides/w/weschler_a.htm","Anita Weschler Papers",
             "Syracuse University Libraries","Special Collections Research Center",None,"Correspondence inventory, January 1941 letters; items not inspected",B),
            ("skid-rehn","https://www.aaa.si.edu/collections/frank-k-m-rehn-galleries-records-9193/series-1/reel-5864-frames-672-774",
             "Frank K. M. Rehn Galleries records: Reel 5864, frames 672–774",
             "Archives of American Art, Smithsonian Institution","Archives of American Art",None,
             "Correspondence inventory entry; not an employment record",B),
            ("diplomatic-1936","https://www.scribd.com/document/376267040/EEUU-diplomatic-List-marzo-1936-Lista-de-Representantes-en-Embajadas-major-Ramon-Franco-Air-Attache",
             "Diplomatic List, March 1936","U.S. Department of State","Digitized historical copy","1936-03","Printed p. 42; Portugal entry; no job title for Skidelsky",A),
            ("greek-roster","https://www.elia.org.gr/userfiles/pdf_archieve/1945%201-1845%20OSS%20Base%2C%20OSS%20Agents%2C%20%5B7%20pgs%5D%20226-211%20WN22856%20%28Admin%29.pdf#page=4",
             "OSS Base personnel roster","Office of Strategic Services","Hellenic Literary and Historical Archive","1945",
             "RG 226, Entry 211, WN22856, PDF image 4; name and wartime grade; not first appointment",A),
            ("skiriotis-memorial","https://uswarmemorials.org/html/monument_details.php?MemID=1865&SiteID=1414&file=monument_details.php&page=1",
             "World War II OSS Greek Operational Group memorial","American War Memorials Overseas","American War Memorials Overseas",None,
             "Inscribed Christ Skiriotis; corroborates wartime participation, not 1946 Army entry or earlier employment",C),
        ],
    }[pg]
    rows.append(("chronology","https://www.archives.gov/research/military/ww2/oss","OSS Records","National Archives",
                 "National Archives",None,"History section; COI, formal OSS and dissolution dates",A))
    return out+[source(p+k,url,title,creator,pub,date,loc,quality) for k,url,title,creator,pub,date,loc,quality in rows]


def revise(bundle,old,pg,p):
    def add(kind,key,**edits):
        previous, = (v for b in old for v in b[kind] if v["key"]==key)
        item=dict(previous,**edits)
        bundle[kind].append(item)
        return item

    def links(*keys,context=()):
        return ([dict(source_key=p+k) for k in keys] +
                [dict(source_key=p+k,support_type="context_only") for k in context])

    if pg==430:
        add("affiliations","skabo-indiana-guard-b881",organization_key=p+"guard",
            organization_name_as_found="Indiana National Guard",role_title="Lieutenant colonel, Corps of Engineers; assistant chief of staff G-1",
            start_date=None,end_date=None,date_precision="1938 headquarters portrait caption; assignment start and end not established",
            city=None,research_notes=SKABO_ID)
        add("claims","identity-hans-skabo-b881",identity_match_assessment=SKABO_ID,match_notes=SKABO_ID,
            sources=links("index","guard1922","guard1938",context=("skabo-oss",)))
        add("claims","affiliation-hans-skabo-b881",claim_text="In 1938, Hans H. Skabo was a lieutenant colonel on Indiana National Guard headquarters staff.",
            evidence_paraphrase="The caption identifies him as a Corps of Engineers lieutenant colonel and assistant chief of staff G-1.",
            identity_match_assessment=SKABO_ID,match_notes=SKABO_ID,
            temporal_assessment="1938 roster snapshot; distinct from the 1922 regiment posting, with no intervening continuous service or direct transfer established.",
            sources=links("guard1938",context=("guard1922","skabo-oss")))
        add("affiliations","skarszynski-french-army-b881",organization_key=p+"fr-army",role_title="Intended enlistment; actual service not documented",
            end_date=None,immediate_pre_oss=False,pre_oss_temporal_basis=OPEN,claim_confidence="low",
            publication_status="withheld_low_confidence",date_precision="No original French enlistment, posting or separation date",
            research_notes=SKARZYNSKI_ID)
        add("claims","identity-youri-skarzynski-b881",identity_match_assessment=SKARZYNSKI_ID,match_notes=SKARZYNSKI_ID,
            temporal_assessment="The official memo documents OSS-period identity and civilian status, not the preceding military or civilian affiliation.",
            sources=links("index","sk-war",context=("sk-history",)))
        add("claims","immediate-youri-skarzynski-b881",claim_type="other_pre_oss_affiliation",
            claim_text="French Army enlistment is an unverified lead, not an established immediate pre-OSS assignment.",
            evidence_excerpt=None,evidence_paraphrase=SKARZYNSKI_ID,identity_match_assessment=SKARZYNSKI_ID,
            match_notes="Obtain the underlying archival documents and the French record. Intention is not service.",
            temporal_assessment="The available study does not show that Skarzynski enlisted, or date an Army-to-OSS transfer.",
            claim_confidence="low",publication_status="withheld_low_confidence",sources=links("sk-history",context=("sk-war",)))
    elif pg==431:
        add("claims","identity-sibilla-skidelsky-b882",identity_match_assessment=SKIDELSKY_ID,match_notes=SKIDELSKY_ID,
            sources=links("index","skid-study",context=("skid-museum","skid-syr","skid-rehn")))
        add("affiliations","skidelsky-washington-post-b882",organization_key=p+"post",end_date=None,
            date_precision="A February 21, 1937 review is reproduced in an institutional exhibition catalog; staff dates unverified",
            research_notes=SKIDELSKY_ID)
        add("claims","washington-post-sibilla-skidelsky-b882",identity_match_assessment=SKIDELSKY_ID,match_notes=SKIDELSKY_ID,
            evidence_paraphrase="A Syracuse exhibition catalog documents her Washington Post review of February 21, 1937. A Columbia study identifies the writer as a former Post art critic.",
            temporal_assessment="Contemporary byline and a later researched attribution establish an early role, not tenure or the date of OSS recruitment.",
            sources=links("skid-museum","skid-study"))
        add("affiliations","skidelsky-new-york-sun-b882",organization_key=p+"sun",relationship_type="professional_affiliation",
            role_title="Bylined reporting on the Paris Fair",start_date=None,end_date=None,
            date_precision="Dated byline November 6, 1937; not a staff-employment date",research_notes=SKIDELSKY_ID)
        add("claims","new-york-sun-sibilla-skidelsky-b882",
            claim_text="Sibilla Skidelsky's New York Sun byline is documented; a staff appointment is not.",
            identity_match_assessment=SKIDELSKY_ID,match_notes=SKIDELSKY_ID,
            temporal_assessment="A dated article establishes reporting, not salaried tenure or the immediate pre-OSS employer.",sources=links("skid-study"))
        add("claims","identity-einar-skinnarland-b882",identity_match_assessment=SKINNARLAND_ID,match_notes=SKINNARLAND_ID,
            temporal_assessment="The museum dates the SOE enrolment, not the first OSS association.",sources=links("index","industrial","nia"))
        add("affiliations","skinnarland-marvatn-b882",organization_key=p+"marvatn",
            role_title="Dam construction work after his return to Norway",start_date=None,end_date=None,
            immediate_pre_oss=False,pre_oss_temporal_basis=OPEN,claim_confidence="medium",publication_status="publish_qualified",
            date_precision="After SOE enrolment in March 1942; days of work and OSS transition not documented",
            research_notes=SKINNARLAND_ID+" "+SKINNARLAND_WORKSITE)
        add("claims","immediate-marvatn-einar-skinnarland-b882",claim_type="other_pre_oss_affiliation",
            claim_text="The museum places Skinnarland's Mårvatn work after British SOE enrolment, not as an immediate predecessor to OSS.",
            evidence_excerpt=None,evidence_paraphrase=SKINNARLAND_ID,identity_match_assessment=SKINNARLAND_ID,
            match_notes=SKINNARLAND_WORKSITE,temporal_assessment="Work followed the return from Britain; relation to the indexed OSS assignment remains unknown.",
            claim_confidence="medium",publication_status="publish_qualified",sources=links("industrial",context=("nia","radio")))
        add("claims","identity-nicholson-skilenes-b882",identity_match_assessment=SKILENES_ID,match_notes=SKILENES_ID,
            sources=links("index","army"))
        add("claims","identity-sidney-skokos-b882",identity_match_assessment=SKOKOS_ID,match_notes=SKOKOS_ID,
            sources=links("index","go5","greek-roster",context=("army",)))
        selby = add("claims","identity-selby-skinner-b882",identity_match_assessment=SELBY_ID,match_notes=SELBY_ID,
            sources=links("index","caltech-news","asu","caltech-thesis"))
        discrepancy = ("The July 1932 Arizona faculty catalog gives a 1932 Caltech doctorate. Caltech's own thesis record gives 1933. "
                       "These may reflect different administrative dates; neither source explains the discrepancy.")
        bundle["claims"].append(dict(key=p+"selby-caltech-year",person_id=selby["person_id"],
            claim_type="other_pre_oss_affiliation",claim_text="Two institutional records give different years for Skinner's Caltech doctorate.",
            evidence_paraphrase=discrepancy,temporal_assessment=discrepancy,identity_match_assessment=SELBY_ID,
            match_notes="No single degree year selected here; the dated Tempe appointment is independent of the doctorate discrepancy.",
            source_quality=A,claim_confidence="conflicting",publication_status="conflicting",sources=links("asu","caltech-thesis")))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=[load_old(x) for x in ("evidence-page430-sirotenko-skgolsvik-review_batch-881_2026-10-17.json",
                              "evidence-page431-skiathitis-skupic-review_batch-882_2026-10-17.json")]
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    reviewer="Before OSS: Box 716 documentary review"
    out=dict(bundle_version=PREFIX+"v1",reviewer=reviewer,**{k:[] for k in fields})
    for pg in (426,430,431):
        p=PREFIX+f"p{pg}-"
        existing = {430:(("army",ARMY_ID),("guard","f500e532-8599-537c-8c0b-cf11a8c1ee6b"),
                         ("carnegie","2e6df4f4-0b85-535e-8eca-6ec228be9e52"),
                         ("fr-army","f61aed47-47ad-5e11-82be-3835d1bc4365")),
                    431:(("army",ARMY_ID),("linge","0ad15737-f33c-5d8c-b93d-c9a96833563e"),
                         ("post","458ac7b1-8d47-5049-8ef5-15a79040df5f"),("sun","ca9fcfba-71c7-59ed-812d-f9eb108ccb99"),
                         ("marvatn","e44d15c2-a8e5-5f12-9a4d-a21daf386e13"),("caltech","0d0f9ed1-c7cd-5006-a408-18a520a27607"))}
        orgs=[existing_org(db,p+k,oid) for k,oid in existing.get(pg,())]
        if pg==431:
            orgs.extend([
                dict(organization(p+"porsgrunn","Technical school at Porsgrunn","technical school",
                     city="Porsgrunn",state_or_region="Telemark",normalization_notes="Descriptive English label for the school named by the museum; no successor assumed."),
                     historical_name="den tekniske fagskolen i Porsgrunn",country="Norway"),
                dict(organization(p+"canton","Canton Christian College","college",city="Canton",
                     normalization_notes="Contemporary institutional name used in the Tempe faculty catalog; no successor used to replace it."),country="China"),
                organization(p+"tempe","Arizona State Teachers College (Tempe)","teachers college",city="Tempe",state_or_region="Arizona",
                    normalization_notes="Period 1932 institutional name; the present-day host is Arizona State University."),
            ])
        cases={r:(name,BOX,prior,n,identity,status,None,why,f"Box {BOX}: {follow}",
                  (*refs,"army") if pg!=426 else refs,roles((pg,r)))
               for (g,r),(name,n,identity,prior,status,why,follow,refs) in ROWS.items() if g==pg}
        batch=assemble(db,started,completed,docs(pg,p,old),orgs,cases,prefix=p,reviewer=reviewer,page=pg,access_date=DATE)
        for r,u,a in zip(cases,batch["person_updates"],batch["research_attempts"],strict=True):
            pos=(pg,r)
            name,_,_,_,_,why,_,refs=ROWS[pos]
            a.update(query_variant_type="box716_documentary_review",
                query_text=f'"{name}" ("Office of Strategic Services" OR "OSS" OR "Army") earlier work and affiliation; '
                    "printed index, protected Army comparison, bounded literal-name review."
                    +(" Documentary references: "+", ".join(refs)+"." if refs else ""),
                rejection_reasons=why,candidate_sources_rejected=max(0,LITERALS.get(pos,0)-int(pos in CARDS))
                    +int(pos in {SKGOLSVIK,SKJOLSVIK,SKARZYNSKI,SKIDELSKY,SKINNARLAND}))
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        revise(batch,old,pg,p)
        for key in fields:
            out[key].extend(batch[key])
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+name,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
