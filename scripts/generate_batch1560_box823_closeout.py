"""Review Box 823 using separately observed enlisted and officer evidence."""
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
from scripts.generate_batch1433_box697_closeout import H, ID, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOC, DATE, P = 823, "230/86/43/01", "2026-12-07", "b1560-box823-"
OUT = ROOT / f"research/evidence-box823-closeout_batch-1560_{DATE}.json"
OLD = "evidence-page495-weichbrodt-to-weisberg-review_batch-1005_2026-11-03.json"
EMP, Q, AMB, CF = "verified_employer_found", "probable", "ambiguous", "conflicting"
WEIL = ("The 1943 company notice dates Bamberger military leave to March 15 and describes a direct "
        "commission into Army OSS; the 1945 follow-up corroborates the sequence. No separate earlier "
        "military billet intervenes in the account. Keep the separate Macy's training and managerial "
        "work, whose exact end is uncertain across retrospectives, and the Bamberger position distinct.")
GUIDO = ("The scholarly biographical dictionary names the consular typing job in Sofia and dates "
         "undergraduate work at Chicago. ASU and Rutgers identify the same academic and OSS career. "
         "Accounts disagree about the timing of undergraduate completion and Army entry, but agree "
         "on earlier study and indicate U.S. Army OSS service. A draft or threatened call-up in Austria "
         "does not establish that he served in the German Army or that Chicago employed him before OSS.")
WEILER = ("A May 1944 OSS personnel-board entry identifies Robert J. Weiler, with the officer identifier "
          "printed in Box 823. It dates Army entry, commissioning and subsequent OSS recruitment "
          "in Cairo, and describes earlier civilian teaching without naming a school. The padded "
          "enlisted-file search missed and was not the relevant officer comparison.")
GEORGE_E = ("The eight-digit filing agrees with the George Weiner November 1940 Army intake and accounting "
            "category. Another card under the same field has a materially different name. The board "
            "reports a November 1940 Army entry for the officer in the adjacent filing, but neither "
            "source gives both identifiers. Retain the enlisted match without copying the officer's employer.")
GEORGE_O = ("The May 1944 OSS personnel-board entry names George Weiner and carries the officer "
            "identifier from this six-digit filing. It reports civilian federal works and some radio "
            "work, November 1940 Army entry and initial OSS assignment as an enlisted man in December "
            "1942. The older enlisted-file mismatch is not an officer-identifier match. The adjacent "
            "entry may record his earlier status, but no record directly joins the two identifiers.")
ROWS = {
    3:coded("Edward R Weickel Jr.","The protected Army record gives student status in May 1943; its name omits the printed middle initial. The numeral-free surname, given name and suffix agree.",
            "Find the named school and original signed name before refining his service chronology."),
    4:row("Frederick P Weidner","Later Piersol Weidner records do not independently identify this unnumbered wartime filing or its employment.",
          "Check full name and generational suffix in the original before accepting the namesake lead."),
    5:row("Ernest G Weidul","The padded Army comparison missed. The 1956 promotion and 1961 Senate record document a distinctive namesake in the later Foreign Service, not an earlier appointment.",
          "Find the signed name and pre-1945 government posting; do not carry the postwar Foreign Service work backward.",status=ID),
    6:row("Guido G Weigend",GUIDO,"Seek the Chicago enrollment record, the Sofia appointment, and the first U.S. Army and OSS orders.",prior=H,old="completed",status=EMP),
    7:row("Mary E Weikel","Civilian and alumni namesakes in different places are not linked by a wartime marker to this unnumbered filing.",
          "Find a signed middle name and dated earlier job or appointment."),
    8:row("Billie A Weil","The short printed field is outside the exact enlisted comparison. Billie/ Billy variants do not independently identify a dated role.",
          "Verify signed name and original branch or agency number before adopting a candidate.",status=ID),
    9:row("Morris Weil","One literal Army lead is shared by the same-name search for the neighboring unnumbered filing. No evidence determines either earlier career.",
          "Compare both signed jackets and require separate markers before a merge.",identity=AMB,status=ID),
    10:row("Morris Weil","The identical name and shared literal search lead do not identify this filing with the neighboring one.",
           "Compare both originals and keep all printed rows; do not attach a civilian job from a namesake.",identity=AMB,status=ID),
    11:row("Richard Weil Jr.",WEIL,"Check the original commission for the exact effective day, and separate the earlier Macy and Bamberger work periods.",prior=F,old=EMP),
    12:coded("Charles H Weilamann Jr.","The February 1945 concordant Army record codes toolmaker or die sinker and setter; no tool shop or prior unit is identified.",
             "Find the signed named employer and distinguish junior from other Charles Weilamann records.",prior=F),
    13:row("Robert J Weiler",WEILER,"Locate the named school and Cairo pre-transfer billet; the report does not supply either.",
           identity=F,status="occupation_only_found"),
    14:row("Otto Weill","The unnumbered filing is not independently tied to a dated earlier role. A press report about an overseas namesake is not an OSS identity match.",
           "Find the signed name, nationality or assignment and another independent identifier."),
    15:row("Ruth Weiller","University committee and staff material from later decades does not date an earlier job or link it to the unnumbered OSS entry.",
           "Find a wartime signature and prior appointment; do not infer an earlier university role."),
    16:row("Robert P Weimann","The concordant June 1946 Army observation may corroborate identity but cannot document pre-OSS student status or earlier duty.",
           "Locate a dated wartime or prewar independent record. Keep later-generation Weimann namesakes separate.",prior=H),
    17:row("Marian E Weimer","No dated earlier role or wartime appointment was independently linked to this unnumbered filing.",
           "Obtain the signed middle name and employment statement."),
    18:row("Albert K Weinberg","The historian Albert Katz Weinberg's 1935 authorship and later Army publications do not independently identify this OSS filing. A publisher is not a staff employer.",
           "Find a wartime contribution or signed archival bridge before attributing the historian's work.",identity=Q,status=ID),
    19:row("Edgar Weinberg","One literal Army observation has no independent connection to the unnumbered indexed person or dated earlier work.",
           "Check signed full name and wartime or workplace corroborator.",status=ID),
    20:row("Irving Weinberg","A dozen unlinked literal Army leads cannot distinguish this filing or date its earlier occupation.",
           "Require two corroborating identifiers beyond the name before assigning a career.",status=ID),
    21:coded("Abraham Weiner","The concordant March 1943 card reports a manufacturing foreman category; eleven literal leads are not interchangeable and no factory is named.",
             "Obtain the signed employer and first service unit.",prior=F),
    22:coded("Daniel J Weiner","The protected August 1944 card agrees on given name and initial but the surname is imperfect in the recovered text. Its student code does not name a school or belong to the unnumbered neighbor.",
             "Compare the original card and both OSS jackets before narrowing identity or education."),
    23:row("Daniel J Weiner","The adjacent numbered filing is not a proven duplicate. No independent record ties this unnumbered filing to earlier student status or employment.",
           "Find signed names and a source that explicitly joins or separates the two jackets.",identity=AMB,status=ID),
    24:coded("George Weiner",GEORGE_E,"Check both jackets for a direct enlisted-to-officer cross-reference. Do not assign the mismatching card's occupation.",prior=F),
    25:row("George Weiner",GEORGE_O,"Find the federal department or payroll record and an original commission record explicitly joining enlisted and officer identifiers.",
           prior=CF,old="conflicting_sources",identity=F,status=EMP),
    26:row("Gerald I Weiner","One literal Army lead is unlinked to this unnumbered filing and supplies no attributable earlier role.",
           "Check full middle name and a dated second corroborator.",status=ID),
    27:row("Irving R Weiner","No independently supported bridge identifies an earlier workplace for the initialized filing.",
           "Recover signed middle name, earlier work and wartime placement. Keep Irving Weinberg separate."),
    28:row("Louis L Weiner","The major grade and one unlinked literal do not establish his earlier branch, unit or civilian job.",
           "Find original commissioned orders and a second dated identifier.",status=ID),
    29:coded("Martin J Weiner","The September 1942 concordant reserve record gives student without a named school or active-duty date.",
             "Find dated enrollment, activation and earlier assignments.",prior=F),
    30:coded("Samuel S Weinfeld","The June 1942 concordant Army intake records shipping and receiving clerk. The name of the firm, work interval and first assignment are not given.",
             "Find a signed work statement and active-duty orders.",prior=F),
    31:coded("Robert F Weingartner","The May 1943 concordant Army card gives lawyer or judge but does not identify a practice, court or firm. Postwar or later-generation references do not identify that workplace.",
             "Find a period bar or court directory with a signed name bridge; do not infer private practice.",prior=F),
    32:coded("Louis Weinman","The concordant March 1941 Army intake predates OSS. Carpenter is an occupation code, not a named employer or dated civilian separation.",
             "Find a named earlier workplace and the first unit or OSS transfer order.",prior=F),
    33:row("Walter E Weinmann","Searches of variant spellings did not independently tie earlier work to this initialized filing.",
           "Obtain signed spelling and verified appointment or work record."),
    34:row("Marcel I Weinrich","No dated civilian work or wartime appointment was confidently linked to the unnumbered filing.",
           "Recover signed given and middle names, former employer and any military cross-reference."),
    35:coded("Leo Weinstein","The concordant July 1943 Army entry gives student status but not a school or study dates. Four literals are not independent identity proof.",
             "Find the named school and OSS chronology rather than using a later academic namesake.",prior=F),
    36:coded("Lionel I Weinstock","The concordant April 1943 Army entry gives student without naming the institution; the printed T/5 grade is not a civilian role.",
             "Find enrollment and service records; keep the adjacent Monroe Weinstock filing separate.",prior=F),
}
PINS={(495,r):(name,date,code,layout) for r,name,date,code,layout in (
    (3,"middle_disagreement","1943-05-25","992",ENTRY),(12,"name_agrees","1945-02-13","476",ENTRY),
    (16,"name_agrees","1946-06-28","992",ENTRY),(21,"name_agrees","1943-03-26","592",ENTRY),
    (22,"name_conflict","1944-08-25","992",ENTRY),(24,"name_agrees","1940-11-27","001",ENTRY),
    (29,"name_agrees","1942-09-14","992",RES),(30,"name_agrees","1942-06-16","134",ENTRY),
    (31,"name_agrees","1943-05-20","022",ENTRY),(32,"name_agrees","1941-03-19","525",ENTRY),
    (35,"name_agrees","1943-07-24","992",ENTRY),(36,"name_agrees","1943-04-29","992",ENTRY),
)}
LITERAL={(495,r):n for r,n in ((5,1),(9,1),(10,1),(12,1),(13,4),(19,1),(20,12),(21,11),
                             (24,7),(25,7),(26,1),(28,1),(29,2),(30,1),(31,1),(32,1),(35,4),(36,1))}
RANKS={11:"Lt. Col.",28:"Major",36:"T/5"}


def verify_separate_rows(db):
    rows=db.execute("""
        SELECT source_row_number,person_id,length(coalesce(serial_number_normalized,''))
        FROM source_records JOIN person_source_links USING(source_record_id)
        WHERE source_page=495 AND source_row_number IN (9,10,13,22,23,24,25)
        ORDER BY source_row_number
    """).fetchall()
    # The board's protected officer fields were checked against rows 13 and 25
    # in memory. Do not pin the full values in a tracked generator or fixture.
    if ([(r,n) for r,_,n in rows]!=[(9,0),(10,0),(13,7),(22,8),(23,0),(24,8),(25,6)]
            or len({p for _,p,_ in rows})!=7):
        raise ValueError("Box 823 repeated filings or officer field scopes changed.")


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    verify_separate_rows(db)
    verify_cohort(db,archive,box=BOX,location=LOC,
        printed={(495,r):PrintedRow(v[0],v[1],RANKS.get(r,"")) for r,v in ROWS.items()},
        pinned=PINS,literal=LITERAL,exact_misses=frozenset({(495,6)}),
        padded_misses=frozenset({(495,5),(495,13)}),
        additional_cards={(495,24):(("name_conflict","1944-12-05","443",ENTRY),)},
        spelling_checks={(495,3):("WEICKEL","EDWARD","JR"),(495,22):("EI","ER","DANIEL","J")})
    old=[load_old(OLD)]
    idx,army,tech,codes=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=495",
               locator="Printed p. 495, Box 823 rows 3–36; protected fields withheld."),
          dict(army,key=P+"army",locator="Protected Box 823 comparisons; dates and code categories only."),
          dict(tech,key=P+"tech",locator="Original Army entry and reserve card layouts."),
          dict(codes,key=P+"codes",locator="Civilian occupational categories, not named employers.")]
    for k,v in (("asu","asu-guido-weigend-b1005"),("summit","summit-herald-richard-weil-b1005")):
        docs.append(dict(prior_item(old,"sources",v),key=P+k))
    hoover="https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full"
    for k,url,title,creator,publisher,date,locator,quality in (
        ("board-weiner",hoover+"#page=53","OSS personnel-board proceedings: Bari, May 1944",
         "Office of Strategic Services","Hoover Institution Library & Archives, Goodfellow papers","1944-05",
         "HIA-GOODFELLOW-4-A-9-9-9, entry XLI, printed pp. 54–55; George Weiner officer field verified privately.",A),
        ("board-weiler",hoover+"#page=54","OSS personnel-board proceedings: Bari, May 1944",
         "Office of Strategic Services","Hoover Institution Library & Archives, Goodfellow papers","1944-05",
         "HIA-GOODFELLOW-4-A-9-9-9, printed p. 55, entry XLIII; Robert J. Weiler officer field verified privately.",A),
        ("works","https://www.govinfo.gov/content/pkg/SERIALSET-10457_00_00-002-0187-0000/pdf/SERIALSET-10457_00_00-002-0187-0000.pdf#page=43",
         "Summary of Major Legislation, 1933–1940","U.S. Congress","U.S. Government Publishing Office",None,
         "Printed p. 35: the formal Federal Works Agency and separate constituent administrations.",A),
        ("dict","https://www.degruyterbrill.com/document/doi/10.1515/9783110968545-063/pdf#page=20",
         "International Biographical Dictionary of Central European Émigrés 1933–1945: Weigend, Guido G.",
         "Herbert A. Strauss and Werner Röder, editors","De Gruyter",None,
         "PDF image 20; Sofia secretarial work, student visa, Chicago dates and wartime Army–OSS.",C),
        ("rutgers","https://geography.rutgers.edu/component/content/article/1255-geography-on-the-banks-of-the-raritan-a-history-1949-2024?Itemid=120&catid=142",
         "Geography on the Banks of the Raritan: A history (1949–2024)",None,"Rutgers University Department of Geography",
         None,"Guido Gustav Weigend section; Austria, Bulgaria, Chicago and OSS identity.",B),
        ("guido-obit","https://www.legacy.com/us/obituaries/azcentral/name/guido-weigend-obituary?id=16988940",
         "Guido Weigend obituary",None,"The Arizona Republic / Legacy","2016",
         "Earlier Chicago study and wartime service; undergraduate completion date differs from ASU.",C),
        ("summit1945","https://www.digifind-it.com/summit/DATA/newspapers/herald/1945/1945-05-24.pdf#page=24",
         "The Summit Herald, May 24, 1945",None,"The Summit Herald","1945-05-24",
         "PDF image 24; acting Bamberger presidency after Weil entered the Army in March 1943.",C),
        ("profile","https://www.newyorker.com/magazine/1952/02/02/white-sales-and-aristotle",
         "White Sales and Aristotle—I",None,"The New Yorker","1952-02-02",
         "Early schooling and training; reports 1936 Newark transfer and Bamberger presidency in 1939.",C),
        ("promotion","https://static1.squarespace.com/static/6818ee2734e8ca552691885f/t/69a602c0736ec7347d51ea30/1772487361011/1948-06-23.pdf#page=9",
         "Richard Weil Jr. named president of Macy's New York",None,"Local newspaper digital copy","1949-06-23",
         "PDF image 9, printed masthead June 23, 1949; reports earlier Bamberger publicity work and presidency in 1939.",C),
        ("weidul","https://afsa.org/sites/default/files/fsj-1956-10-october_0.pdf#page=14",
         "Foreign Service Staff Corps Promotions",None,"The Foreign Service Journal","1956-10",
         "PDF image 14, Ernest G. Weidul; postwar identity context only.",B),
        ("weidul-senate","https://www.govinfo.gov/content/pkg/GPO-CRECB-1961-pt11/pdf/GPO-CRECB-1961-pt11-9-2.pdf#page=99",
         "Congressional Record, Senate, August 10, 1961","United States Senate","U.S. Government Publishing Office","1961-08-10",
         "Printed p. 15492, Ernest G. Weidul nomination; not a pre-OSS posting.",A),
        ("weinberg","https://openlibrary.org/books/OL6320621M/Manifest_destiny",
         "Manifest destiny: a study of nationalist expansionism in American history","Albert Katz Weinberg",
         "The Johns Hopkins Press / Open Library catalogue","1935",
         "Bibliographical record of authorship only; the publisher is not an employer and OSS identity is unverified.",B),
    ):
        docs.append(source(P+k,url,title,creator,publisher,date,locator,quality))
    orgs=[existing_org(db,k,oid) for k,oid in (
        ("university-chicago-b1005","f2c878b0-ee44-573d-ab30-7e4282bc85e5"),
        ("bamberger-company-b1005","9928549e-0ca7-5864-ae91-58c00195bd1c"),
        ("macy-company-b1005","478afb16-55ec-5281-8176-c51953a05355"),
        (P+"army-org","28a26f92-78af-5a1a-9c09-a843eb5975b4"),
        (P+"yale","918dedde-f9d1-5db1-8304-5c218a06b9b5"),
        (P+"hotchkiss","7100314a-8f3e-5dd3-9835-1761817d6832"),
    )]
    orgs.extend([
        dict(key=P+"sofia",canonical_name="Estonian Consulate in Sofia",historical_name="Estonian consul, Sofia",
             organization_type="consular post",sector="federal_government",city="Sofia",country="Bulgaria",
             normalization_notes="Descriptive name from the reference work's Esthonian Consul spelling. No exact office grade or consul name inferred."),
        dict(key=P+"works-org",canonical_name="Federal Works Administration (as reported)",historical_name="Federal Works Administration",
             organization_type="federal public works office; exact agency designation uncertain",sector="federal_government",country="United States",
             normalization_notes="Preserves the OSS interview terminology. The formal Federal Works Agency and its constituent administrations were distinct; no silent normalization to a specific agency."),
    ])
    refs={5:("weidul","weidul-senate"),6:("asu","dict","rutgers","guido-obit"),11:("summit","summit1945","profile","promotion"),
          13:("board-weiler",),18:("weinberg",),24:("board-weiner",),25:("board-weiner","works")}
    career={
        6:[result("sofia","Esthonian Consul, Sofia","Secretary-typist","employment","high",C,
            "After arrival in Sofia in 1938, before emigration to the United States in February 1939.",EARLY,
            "The biographical dictionary identifies Weigend as a secretary-typist to the Estonian consul in Sofia before he left for the United States.",
            "This is earlier named work; the work interval and the identity of the individual consul are not established.",
            ("dict",),("rutgers","asu"),field="named",location=("Sofia",None,"Bulgaria"))],
        11:[
            result("hotchkiss","Hotchkiss","Secondary-school student; graduated","student","high",C,
                "Graduation reported in 1925; enrollment start unspecified.",EARLY,
                "The 1943 personnel notice reports that Weil graduated from Hotchkiss in 1925.",
                "Schooling only, not employment or evidence of a wartime appointment.",
                ("summit",),("profile",),end="1925",location=("Lakeville","Connecticut","United States")),
            result("yale","Yale","Undergraduate student","student","high",C,
                "Attended in the 1920s, before joining Macy's in 1928.",EARLY,
                "The contemporary notice and later profile identify Weil as having attended Yale before his Macy's work.",
                "Neither source supports a Yale degree or employment.",
                ("summit","profile"),location=("New Haven","Connecticut","United States")),
        ],
        13:[
            result("army-org","U.S. Army","Army officer; exact pre-OSS unit not named","military_assignment","high",A,
                "Army entry April 1941; commission May 1942; recruited in Cairo in February 1944.", "strongly_date_bounded",
                "The OSS board records Weiler's 1941 Army entry, subsequent commission and recruitment into OSS in Cairo in February 1944.",
                "The board gives Ordnance as his branch when interviewed. His preceding unit, exact handoff date and employer before service are not given.",
                ("board-weiler",),("index",),start="1941-04-04",end="1944-02",immediate=True),
            result(None,None,"Teacher","employment","high",A,
                "Civilian work reported before Army entry in April 1941.",EARLY,
                "Weiler told the OSS board that he had been a teacher in civilian life.",
                "No school, district, level, subject or exact work dates reported; not a named employer finding.",
                ("board-weiler",),("index",),last=True,field="unnamed"),
        ],
        25:[
            result("army-org","U.S. Army","Enlisted service; sergeant at initial OSS assignment","military_assignment","high",A,
                "November 1940 Army entry; first OSS assignment December 1942.", "strongly_date_bounded",
                "The OSS board records that Weiner entered the Army in November 1940 and first joined OSS as a sergeant in December 1942.",
                "Army Finance recommended him; the board does not state his preceding unit. Later commissioning and reassignment are not the initial OSS entry.",
                ("board-weiner",),("index",),start="1940-11",end="1942-12",immediate=True),
            result("works-org","Federal Works Administration","Civilian federal work; exact title unspecified","employment","high",A,
                "Civilian work before November 1940 Army entry; exact dates not stated.",EARLY,
                "The board reports that Weiner worked for an organization it calls the Federal Works Administration before his Army career.",
                "The report also mentions radio work but does not order the roles, establish payroll details or identify a component of the formal Federal Works Agency.",
                ("board-weiner",),("works",),field="named"),
        ],
    }
    for r in (24,32):
        date=PINS[495,r][1]
        career[r]=[result("army-org","U.S. Army","Enlisted Army service","military_assignment","high",A,
            f"Army entry on {date}; first unit and later handoff unspecified.",EARLY,
            f"The concordant Army card dates entry to {date}, before the OSS existed.",
            "Branch-level entry, not a claim about the later OSS transition.",
            ("army",),("tech",),start=date,location=(None,None,"United States"))]
    scope={r for _,r in PINS}|{r for _,r in LITERAL}|{6}
    cases={r:(v[0],BOX,v[2],1,v[3],v[4],["Guido Gustav Weigend"] if r==6 else None,v[5],v[6],
              (("army","tech","codes") if r in scope else ())+refs.get(r,()),career.get(r,[])) for r,v in ROWS.items()}
    batch=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=495,access_date=DATE,
        reviewer="Before OSS: Box 823 earlier work, Army and officer identifier distinctions")
    for r,u,a in zip(cases,batch["person_updates"],batch["research_attempts"],strict=True):
        if cases[r][5] in {ARCHIVE,ID}:
            u["archival_review_priority"]="high"
        a.update(query_variant_type="box823_documentary_review",
            query_text=f'"{cases[r][0]}": p. 495/{r}; exact and variant name, earlier role, and wartime assignment.',
            rejection_reasons=cases[r][7],candidate_sources_rejected=int(cases[r][5]==ID or r in {13,24,25}))

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,note,timing,primary,context=(),**fields):
        links=[dict(source_key=P+k) for k in primary]+[
            dict(source_key=P+k,support_type="context_only") for k in context]
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
            identity_match_assessment=note,match_notes=note,temporal_assessment=timing,sources=links,**fields)

    for r,slug,category in (
        (3,"edward-r-weickel-jr","student"),(12,"charles-h-weilamann-jr","toolmaker or die sinker and setter"),
        (21,"abraham-weiner","manufacturing foreman"),(22,"daniel-j-weiner","student"),
        (24,"george-weiner","accountant or auditor"),(29,"martin-j-weiner","student"),
        (30,"samuel-s-weinfeld","shipping and receiving clerk"),(31,"robert-f-weingartner","lawyer or judge"),
        (32,"louis-weinman","carpenter"),(35,"leo-weinstein","student"),(36,"lionel-i-weinstock","student"),
    ):
        timing="The card records an occupational category at Army entry, not a civilian separation date or OSS-transfer order."
        amend("affiliations",f"{slug}-army-occupation-b1005",end_date=None,date_precision=timing,
              pre_oss_temporal_basis=EARLY if r in {24,32} else OPEN,research_notes=ROWS[r][5])
        revise(f"occupation-{slug}-row{r}-b1005",f"The Army observation dated {PINS[495,r][1]} gives the category: {category}.",
               ROWS[r][5],timing,("army","codes"),("tech",))
    amend("affiliations","guido-weigend-uchicago-student-b1005",start_date="1939",end_date=None,
          date_precision="Undergraduate study before wartime service; ASU and the dictionary date a degree to 1942, but the family obituary gives a later completion.",
          research_notes=GUIDO)
    revise("preoss-guido-weigend-chicago-b1005","Weigend studied at the University of Chicago before entering wartime service.",
           GUIDO,"Sources agree on prewar study but differ on undergraduate completion. The 1946–47 instructional appointment is later.",
           ("asu","dict","guido-obit"),("rutgers",))
    revise("identity-guido-weigend-b1005","The distinctive name and convergent educational and wartime chronologies identify the indexed Guido G. Weigend.",
           GUIDO,"The institutional March 1943 date does not supply a separate Army-to-OSS transfer order.",("index","asu","dict"),("rutgers","guido-obit"))
    amend("affiliations","richard-weil-bamberger-b1005",employer_name_status="named",start_date="1939",
          date_precision="Presidency reported from 1939; military leave effective March 15, 1943. Not a permanent separation.",
          research_notes=WEIL)
    amend("affiliations","richard-weil-macy-b1005",employer_name_status="named",
          date_precision="Trained at Macy's from 1928; conflicting accounts date the initial Bamberger duties or transfer differently.",
          research_notes=WEIL)
    for key,line in (
        ("immediate-richard-weil-bamberger-b1005","The contemporary announcement links Bamberger president Weil's military leave directly to the commission for OSS service."),
        ("last-civilian-richard-weil-bamberger-b1005","L. Bamberger & Company was Weil's last documented civilian employer before taking military leave for OSS."),
    ):
        revise(key,line,WEIL,"Leave effective March 15, 1943, not a permanent resignation or verified commission day.",
               ("summit","summit1945"),("profile","promotion"))
    revise("earlier-richard-weil-macy-b1005","Weil joined the Macy's Training Squad in 1928 and subsequently held administrative roles.",
           WEIL,"The two retrospectives differ about when earlier Bamberger roles began; no exact end for Macy's work is assigned.",
           ("summit","profile"),("promotion",))
    revise("identity-george-weiner-row24-b1005","The longer protected field and the name agree with the November 1940 Army card.",
           GEORGE_E,"The 1944 differing name card and the officer interview do not independently assign earlier civilian work to this filing.",
           ("index","army"),("board-weiner",))
    revise("conflict-george-weiner-row25-b1005","The prior conflict from an enlisted-file candidate is superseded by a matching officer identifier in the OSS board report.",
           GEORGE_O,"Earlier candidate comparison is retained as audit history, not an alternate assigned identity.",
           ("board-weiner","index"),("army",),publication_status="rejected")
    for r,note,k in ((13,WEILER,"board-weiler"),(25,GEORGE_O,"board-weiner")):
        pid=batch["person_updates"][list(cases).index(r)]["person_id"]
        batch["claims"].append(dict(key=f"{P}officer-identity-{r}",person_id=pid,claim_type="identity",
            claim_text="The wartime OSS personnel-board report agrees with the indexed name and protected officer identifier.",
            evidence_paraphrase=note,identity_match_assessment=note,match_notes=note,
            temporal_assessment="The personnel board dates earlier service independently of the enlisted-file comparison.",
            source_quality=A,claim_confidence="confirmed",publication_status="published",
            sources=[dict(source_key=P+x) for x in (k,"index")]))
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
