"""Review every Box 820 filing and distinguish civilian, volunteer and military history."""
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

BOX, DATE, LOC, P = 820, "2026-12-07", "230/86/43/01", "b1557-box820-"
OUT = ROOT / f"research/evidence-box820-closeout_batch-1557_{DATE}.json"
OLD = (
    "evidence-page492-waters-to-watters-review_batch-1002_2026-11-03.json",
    "evidence-page493-watterson-to-weber-review_batch-1003_2026-11-03.json",
)
EMP, Q, BOUNDED = "verified_employer_found", "probable", "strongly_date_bounded"
ERWIN = ("The peer-reviewed study explicitly cites the Erwin Hoy Watts personnel file in RG 226, "
         "Entry 224, Box 820. The American Field Service independently lists the full name as an "
         "ambulance driver in France. The earlier volunteer role is not a paid job or an identified direct handoff to OSS.")
WAUCHOPE = ("The scholarly obituary agrees with the distinctive name and printed Naval Reserve grade, "
            "and explicitly describes the OSS assignment. It places Tulane leave before the Naval Reserve "
            "commission and subsequent OSS assignment. The date and first precise naval billet are not given.")
WEATHERBY = ("Foreign Service records agree on the distinctive name, Osaka posting and early-1943 "
             "departure for the Army; a wartime roster corroborates Osaka and Army service. Ceylon's "
             "February 1943 notice records his official recognition in Colombo, not a travel or start date. "
             "Neither the Army entry day nor the chronology from the Army to OSS is established.")
WATTLES = ("Wayne University's 1939 commencement program names Robert Silas Wattles among Master of Arts "
           "candidates. A 1970 CIA signature uses the corresponding initialized name. Neither document "
           "independently connects the school candidate to Box 820. No degree, employment or enrollment "
           "interval is assigned to the OSS profile.")
RICHARD = ("A 1942 Time article links a Richard Watts Jr. to newspaper criticism and the Office of War "
           "Information in Dublin. Neither the article nor the unlinked Army literal supplies an independent "
           "bridge to the OSS filing. OWI and OSS are not interchangeable.")
EDRIE = ("A postwar USDA Graduate School catalog describes former Arizona teaching and Foreign Service "
         "Institute work for an initialized Edrie Way. The catalog does not date the teaching, name a "
         "school or independently link that history to the OSS filing.")
ROWS = {
    (492,41):row("Richard F Watt","The printed captain grade and two unlinked Army name observations do not identify his branch, billet or earlier work.",
                 "Find signed orders and a dated prior posting; require more than a name match.",status=ID),
    (492,42):row("Edwin E Watte","An Edwin Elmendorf Watte is listed with WWII Army service and a later captain grade. No independent bridge identifies this lieutenant. The printed field is outside the Army enlisted-file comparison.",
                 "Check commissioned orders and the original protected field before accepting the expanded name.",status=ID),
    (492,43):row("Frederick Watteins","Variant spellings have not supplied a dated workplace independently linked to the unnumbered filing.",
                 "Recover signed spelling, earliest appointment and employer from the original."),
    (492,44):row("Joseph A Wattenhofer","The eligible exact Army comparison did not match; the initialized name is not linked to a dated pre-OSS role.",
                 "Verify the original protected field and seek branch and employment records.",status=ID),
    (492,45):row("Katharine Watters","The unnumbered filing is not independently linked to a dated earlier workplace by Katharine or Katherine variants.",
                 "Check signed spelling, first appointment and prior work."),
    (492,46):coded("Lee J Watters","The December 1942 Army reserve observation codes an apprentice to another trade. It does not name the trade or employer or date entry on active duty.",
                   "Find the apprenticeship employer and call to active duty.",prior=F),
    (493,1):coded("Arthur W Watterson","The August 1943 concordant Army observation gives a secondary-school teacher or principal category. A university history places a namesake's university teaching after the war and does not resolve the separate biographical details.",
                 "Use the signed wartime work statement to name the school; do not project the later university career backward.",prior=F),
    (493,2):row("Robert Silas Wattles",WATTLES,"Compare the Wayne commencement candidate to a signature and early service record before attributing study or a degree.",identity=Q,status=ID),
    (493,3):row("Arthur P Watts","The unnumbered filing has no corroborated pre-OSS occupation or unit. Arthur W Watterson and other initialized Watts records do not resolve it.",
                 "Recover the middle name and two identifiers beyond the name.",status=ID),
    (493,4):coded("Dallas H Watts","The May 1943 concordant Army entry codes student status, but does not identify the school or attendance dates.",
                   "Find the signed enrollment and first service assignment.",prior=F),
    (493,5):row("Erwin H Watts",ERWIN,"Read the original jacket and determine any paid work or other assignment between the volunteer dates and OSS.",prior=Q,identity=H),
    (493,6):row("Eve Watts","Same-name references have not independently linked an earlier job or dated wartime appointment to this unnumbered filing.",
                 "Recover the signed name, prior employment and first wartime placement."),
    (493,7):coded("James P Watts Jr.","The protected Army observation confirms September 1940 Army entry and a leather-products manufacturing category without a named factory. The suffix is preserved independently from the literal scan.",
                  "Locate the named manufacturer, earlier unit or signed OSS transfer.",prior=F),
    (493,8):row("Richard Watts Jr.",RICHARD,"Find a signed personnel or OWI cross-reference before adopting the critic's job history.",status=ID),
    (493,9):row("Robert T Watts","The padded Army lead missed. Three literal initialized leads are not linked and cannot supply an earlier job.",
                 "Verify the original protected field and identify two dated corroborators.",status=ID),
    (493,10):coded("Shirley L Watts","The concordant December 1942 Army record gives file clerk without a named office or work interval.",
                   "Find the signed employment record and earlier assignment.",prior=F),
    (493,11):row("Robert Wauchope",WAUCHOPE,"Find the original commission and detail orders for exact dates and billet; keep the Tulane leave separate.",prior=H,old=EMP),
    (493,12):row("Frederick J Waugh Jr.","The printed lieutenant grade does not establish branch or pre-OSS duty. The padded Army comparison missed, and the literal observation is unlinked.",
                 "Compare original protected field, branch and initial orders; do not use a same-name illustrator.",status=ID),
    (493,13):row("Jeanne Wax","The unnumbered filing is not independently linked to a dated workplace or wartime appointment.",
                 "Check signed name variants and original prior-employment statement."),
    (493,14):row("Edrie C Way",EDRIE,"Seek the signed work statement and a dated Arizona appointment before assigning a school or occupation.",status=ID),
    (493,15):row("Helen P Weary","No dated earlier work or wartime appointment is independently attributable to the unnumbered initialized filing.",
                 "Read the signed name, prior occupation and agency appointment."),
    (493,16):row("Meredith Weatherby",WEATHERBY,"Check resignation and Army reporting orders, then the first OSS detail. Do not treat recognition in Ceylon as arrival.",prior=H,old=EMP),
    (493,17):row("Paul Weatherill","The unnumbered filing does not independently link to an earlier workplace under Weatherill or similar spellings.",
                 "Verify signature, early work and dated wartime context."),
    (493,18):coded("Gerald Weathers","The concordant December 1940 Army intake dates earlier Army service and codes actor without naming a troupe, studio or theater.",
                   "Check civilian work and initial assignment; do not use same-name later generations.",prior=F),
    (493,19):row("Anthony J Weaver Jr.","The exact Army comparison missed; no linked unit or earlier workplace follows from the initialized name.",
                  "Check the signed suffix and protected field, then source a separate earlier assignment.",status=ID),
    (493,20):row("Charlotte E Weaver","The unnumbered filing has no independent dated earlier-role linkage; it is not the Charlton A Weaver filing.",
                 "Find signed name, agency appointment and dated earlier work."),
    (493,21):row("Charlton A Weaver","The concordant Army card dates to November 1945, after the OSS ended. It corroborates identity but not an earlier assignment or civilian employment.",
                 "Find a wartime or pre-service record rather than projecting later Army intake backward.",prior=F),
    (493,22):row("Edward L Weaver","Six literal Army name observations are unlinked. They cannot distinguish occupations, rank or assignment for the unnumbered filing.",
                 "Require signed middle name and two dated identity markers.",status=ID),
    (493,23):row("Helen K Weaver","No dated earlier employment corroborates this initialized filing. The similarly named Helen profiles stay separate.",
                 "Recover signed middle name and prior-work statement."),
    (493,25):row("John F Weaver","Eight unlinked literal Army leads do not supply an earlier unit or civilian occupation for this filing.",
                 "Use signed full name, wartime appointment and a second dated corroborator.",status=ID),
    (493,26):row("John O Weaver","The lieutenant colonel grade and two literal observations do not identify his pre-OSS unit or establish an exact identity.",
                 "Check commissioned orders and signed original before attributing prior service.",status=ID),
    (493,27):row("John C Weaver","The printed enlisted rating is not a named earlier civilian job. Thirteen Army name observations do not link the unnumbered filing.",
                 "Check Navy muster rolls, earliest ship or station, and signed prior work.",status=ID),
    (493,32):row("* Weaver and C","The asterisk placeholder and review note do not establish a full given name or which personnel papers this filing covers.",
                 "Read the original review jacket and preserve the printed wording; do not merge adjacent Weaver filings."),
}
PINS = {pos:("name_agrees",date,code,layout) for pos,date,code,layout in (
    ((492,46),"1942-12-09","799",RES),((493,1),"1943-08-14","031",ENTRY),
    ((493,4),"1943-05-03","992",ENTRY),((493,7),"1940-09-16","862",ENTRY),
    ((493,10),"1942-12-18","117",ENTRY),((493,18),"1940-12-23","002",ENTRY),
    ((493,21),"1945-11-03","499",ENTRY),
)}
LITERAL = {
    (492,41):2,(492,46):1,
    **{(493,r):n for r,n in ((1,1),(4,1),(8,1),(9,3),(10,1),(12,1),(16,1),
                            (18,1),(21,1),(22,6),(25,8),(26,2),(27,13))},
}
EXACT = frozenset({(492,44),(493,19)})
PADDED = frozenset({(493,9),(493,12)})
FIELDS = {(492,41):("Capt.",""),(492,42):("1st Lt.",""),(493,1):("","ASN 202"),
          (493,11):("Lt.","USNR"),(493,12):("Lt.",""),(493,26):("Lt. Col.",""),
          (493,27):("PhM 1/c",""),(493,32):("","review")}


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    verify_cohort(db,archive,box=BOX,location=LOC,
        printed={pos:PrintedRow(v[0],v[1],*FIELDS.get(pos,("",""))) for pos,v in ROWS.items()},
        pinned=PINS,literal=LITERAL,exact_misses=EXACT,padded_misses=PADDED)
    old=[load_old(path) for path in OLD]
    idx,army,tech,codes=official()
    docs=[dict(army,key=P+"army",locator="Protected Box 820 comparisons; no service identifiers published."),
          dict(tech,key=P+"tech",locator="Technical descriptions of Army entry and reserve layouts."),
          dict(codes,key=P+"codes",locator="Civilian occupational categories, not named employers.")]
    obit="https://www.cambridge.org/core/services/aop-cambridge-core/content/view/B46488AE02F872074BF0B6A1B6CA5958/S0002731600079476a.pdf/obituary_robert_wauchope_19091979.pdf"
    for k,url,title,creator,publisher,date,locator,quality in (
        ("watts-file","https://pure-oai.bham.ac.uk/ws/files/40535063/Nolte_Shear_and_Yelvington.From_Ethnographic_Knowledge_to_Anthropological_Intelligence.Revised_version_resubmitted_12_April_2017_.pdf#page=22",
         "From ethnographic knowledge to anthropological intelligence","Insa Nolte, Keith Shear and Kevin A. Yelvington",
         "History and Anthropology / University of Birmingham research archive","2018",
         "Author manuscript, PDF image 22, note 55; DOI 10.1080/02757206.2017.1322587; cites RG 226, Entry 224, Box 820, Watts, Erwin Hoy.",C),
        ("afs","https://the-afs-archive.org/grouping/france-1940","France 1940",None,
         "AFS Archives & Museum",None,"Ambulance driver roster, Watts, Erwin Hoy.",B),
        ("georgia",obit+"#page=4","Obituary: Robert Wauchope, 1909–1979","E. Wyllys Andrews V and Margaret A. L. Harrison",
         "American Antiquity","1981-01","Printed p. 116; University of Georgia appointment and archaeological survey.",C),
        ("unc",obit+"#page=5","Obituary: Robert Wauchope, 1909–1979","E. Wyllys Andrews V and Margaret A. L. Harrison",
         "American Antiquity","1981-01","Printed p. 117; University of North Carolina appointment and July 1942 move to Tulane.",C),
        ("naval",obit+"#page=6","Obituary: Robert Wauchope, 1909–1979","E. Wyllys Andrews V and Margaret A. L. Harrison",
         "American Antiquity","1981-01","Printed p. 118; Tulane leave, Naval Reserve commission and assignment to OSS.",C),
        ("tulane","https://liberalarts.tulane.edu/mari/about/history","A Brief History of the Middle American Research Institute",
         None,"Tulane University",None,"Institute history, Robert Wauchope directorship and wartime interruption.",B),
        ("colombo","https://diglib.natlib.lk/bitstream/handle/123456789/28775/031_1943-JANUARY-JUNE_9088_I_E.pdf?isAllowed=y&sequence=1#page=2",
         "Ceylon Government Gazette, no. 9088, Part I","Government of Ceylon","National Library of Sri Lanka",
         "1943-02-19","Printed p. 236, notice 128 dated February 13; recognition as U.S. vice consul at Colombo.",A),
        ("osaka","https://afsa.org/sites/default/files/fsj-1941-07-july_0.pdf#page=38","The Foreign Service Journal, July 1941",
         None,"American Foreign Service Association","1941-07","Printed p. 396; assignment listing for Osaka.",C),
        ("departure","https://afsa.org/sites/default/files/fsj-1946-08-august_0.pdf#page=25","The Foreign Service Journal, August 1946",
         None,"American Foreign Service Association","1946-08","Printed p. 23; early 1943 resignation to enter the Army.",B),
        ("roster","https://upload.wikimedia.org/wikipedia/commons/0/0c/NDL9883734_Background_Doc._No._30-_Friendly_Japanese_1945-08-21_-_Original_Box_No._2_part5.pdf#page=11",
         "Background Document No. 30, Friendly Japanese",None,"National Diet Library, PID 9883734; scan on Wikimedia Commons",
         "1945-08-21","PDF image 11; research staff entry for Pfc. Meredith Weatherby, vice consul Osaka 1941–1942.",A),
        ("wayne","https://reuther.wayne.edu/files/WU_1939_commencement_program.pdf#page=10",
         "Wayne University commencement program","Wayne University","Walter P. Reuther Library","1939",
         "PDF images 9–10; continued list of Master of Arts candidates.",B),
        ("wattles-cia","https://www.archives.gov/files/research/jfk/releases/2025/0318/104-10194-10023.pdf#page=183",
         "CIA correspondence, JFK release 104-10194-10023","Central Intelligence Agency","National Archives and Records Administration",
         "1970","PDF image 183; signature with initialized name, postwar identity context only.",A),
        ("watts-time","https://time.com/archive/6789005/the-press-u-s-propaganda/","The Press: U.S. Propaganda",None,
         "Time","1942-10-12","Contemporary Richard Watts Jr. namesake lead; no OSS linkage.",C),
        ("way-catalog","https://upload.wikimedia.org/wikipedia/commons/6/6a/Catalog_-_Graduate_School_United_States_Department_of_Agriculture_%28IA_CAT31332226003%29.pdf#page=126",
         "Catalog: Graduate School, United States Department of Agriculture","USDA Graduate School",
         "Internet Archive / Wikimedia Commons",None,"PDF image 126; unnamed and undated Arizona public-school teaching, postwar listing.",B),
        ("watte","https://www.interment.net/data/us/ny/suffolk/national/records-wat-weh.htm",
         "Long Island National Cemetery: Wat–Weh",None,"Interment.net",None,
         "Edwin Elmendorf Watte entry, derivative namesake service lead only.",C),
        ("watterson","https://files.core.ac.uk/download/pdf/48838489.pdf#page=178",
         "Illinois State University history",None,"CORE (institutional repository copy)",None,
         "PDF image 178; class of 1937 and postwar teaching lead, not a verified match.",C),
    ):
        docs.append(source(P+k,url,title,creator,publisher,date,locator,quality))
    refs={(492,42):("watte",),(493,1):("watterson",),(493,2):("wayne","wattles-cia"),
          (493,8):("watts-time",),(493,14):("way-catalog",)}
    orgs=[existing_org(db,key,oid) for key,oid in (
        (P+"early-army","28a26f92-78af-5a1a-9c09-a843eb5975b4"),
        (P+"afs","393fb75c-520a-5a51-91d6-0df0f0983f58"),
        (P+"reserve","1b90fcf6-604d-588b-8a30-7bb08c930c6f"),
        (P+"unc","9cc015ac-3491-56a3-aa28-f56963885d3c"),
        (P+"state","4d2fbb5f-218d-5445-b7b3-4c2fd22f0286"),
        ("state-department-b1003","4d2fbb5f-218d-5445-b7b3-4c2fd22f0286"),
        ("tulane-university-b1003","d86985db-16c1-5eb6-9900-1bdf79822a44"),
    )]
    orgs.append(dict(key=P+"georgia",canonical_name="University of Georgia",historical_name="University of Georgia",
        organization_type="university",sector="academia_and_research",city="Athens",
        state_or_region="Georgia",country="United States",
        normalization_notes="University appointment; oversight of WPA projects does not imply separate federal employment."))
    career={
        (493,5):[result("afs","American Field Service","Volunteer ambulance driver","volunteer","high",C,
            "September 1939–November 1941 in the study; roster documents France in 1940.",EARLY,
            "The study dates Watts’s American Field Service stint to September 1939–November 1941. The Service lists him as a France 1940 ambulance driver.",
            "Earlier volunteer stint only. The France roster dates one part of the period, not every posting; no pay or direct OSS handoff is established.",
            ("watts-file","afs"),start="1939-09",end="1941-11")],
        (493,11):[
            result("reserve","U.S. Naval Reserve","Lieutenant (junior grade), commissioned","military_assignment","high",C,
                   "Mid-1943 at year precision; effective date and previous billet not given.",BOUNDED,
                   "Wauchope took leave from Tulane in mid-1943 to accept a Naval Reserve commission and was assigned to the OSS.",
                   "The account describes the commission before the OSS assignment; no narrower prior unit or transfer day is specified.",
                   ("naval",),("index-493","tulane"),start="1943",immediate=True),
            result("unc","University of North Carolina","Associate professor of anthropology and archaeology laboratory director","employment","high",C,
                   "1940 to the July 1942 move to Tulane.",EARLY,
                   "Wauchope joined the University of North Carolina at Chapel Hill in 1940 and moved to Tulane in July 1942.",
                   "Earlier university employment; not the last civilian employer before Naval Reserve service.",
                   ("unc",),start="1940",end="1942-07",field="named",location=("Chapel Hill","North Carolina","United States")),
            result("georgia","University of Georgia","Assistant professor of archaeology","employment","high",C,
                   "1938–1940 at year precision.",EARLY,
                   "The obituary reports a University of Georgia teaching appointment from 1938 before the move to North Carolina in 1940.",
                   "The university's role in the WPA survey does not by itself make the WPA a separate employer.",
                   ("georgia","unc"),start="1938",end="1940",field="named",location=("Athens","Georgia","United States")),
        ],
        (493,16):[
            result("state","Foreign Service","U.S. vice consul, Osaka","government_assignment","high",A,
                   "Osaka 1941–1942 at year precision.",EARLY,
                   "The 1941 Journal lists Weatherby’s assignment to Osaka; a wartime roster reports his vice consul service there in 1941–1942.",
                   "An earlier posting, not his last civilian assignment. No exact travel date is given.",
                   ("osaka","roster"),("colombo",),start="1941",end="1942",location=("Osaka",None,"Japan")),
            result("early-army","United States Army","Army service; wartime roster lists private first class","military_assignment","medium",B,
                   "Reported Foreign Service resignation to enter the Army in early 1943; effective day not given.",OPEN,
                   "The Foreign Service Journal reports that Weatherby resigned to enter the Army; the 1945 roster identifies him as private first class.",
                   "Army service is supported, but its order relative to an exact OSS appointment and any first posting is not established.",
                   ("departure","roster"),("colombo",)),
        ],
    }
    for pos in ((493,7),(493,18)):
        date=PINS[pos][1]
        career[pos]=[result("early-army","U.S. Army","Enlisted Army service","military_assignment","high",A,
            f"Army entry on {date}; unit and end unknown.",EARLY,
            f"The concordant record dates Army entry to {date}, before the OSS existed.",
            "An earlier branch-level entry, not the assignment immediately before the OSS.",
            ("army",),("tech",),start=date,location=(None,None,"United States"))]
    scope=PINS.keys() | LITERAL.keys() | PADDED | EXACT
    aliases={(493,5):["Erwin Hoy Watts"]}
    batch=None
    for page in (492,493):
        idxkey="index" if page==492 else "index-493"
        index=dict(idx,key=P+idxkey,stable_url=idx["stable_url"]+f"#page={page}",
                   locator=f"Printed Box 820 filings on page {page}; protected fields withheld.")
        cases={}
        for pos,v in ROWS.items():
            if pos[0]==page:
                cases[pos[1]]=(v[0],BOX,v[2],1,v[3],v[4],aliases.get(pos),v[5],v[6],
                    (("army","codes","tech") if pos in scope else ())+refs.get(pos,()),career.get(pos,[]))
        part=assemble(db,started,completed,[index,*docs],orgs,cases,prefix=P,page=page,access_date=DATE,
            reviewer="Before OSS: Box 820 volunteer service, academic work, diplomatic posting and Army chronology")
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            if cases[r][5] in {ARCHIVE,ID}:
                u["archival_review_priority"]="high"
            name=cases[r][0]
            a.update(query_variant_type="box820_documentary_review",
                query_text=f'"{name}": p. {page}/{r}; earlier-work, wartime-source and spelling checks.',
                rejection_reasons=cases[r][7],
                candidate_sources_rejected=int(cases[r][5]==ID or (page,r)==(493,1)))
        if batch is None:
            batch=part
        else:
            batch["sources"].append(dict(index,access_date=DATE))
            for key in ("affiliations","claims","person_updates","research_attempts"):
                batch[key].extend(part[key])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,note,timing,main,context=(),**fields):
        links=[dict(source_key=P+k) for k in main]
        links.extend(dict(source_key=P+k,support_type="context_only") for k in context)
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
            identity_match_assessment=note,match_notes=note,temporal_assessment=timing,sources=links,**fields)

    for pos,slug,category in (
        ((492,46),"lee-j-watters","apprentice to another trade"),
        ((493,1),"arthur-w-watterson","secondary-school teacher or principal"),
        ((493,4),"dallas-h-watts","student"),((493,7),"james-p-watts-jr","unskilled leather-products manufacturing worker"),
        ((493,10),"shirley-l-watts","file clerk"),((493,18),"gerald-weathers","actor"),
    ):
        suffix="b1002" if pos[0]==492 else "b1003"
        timing="Army entry or reserve recording date, not a civilian separation date, named workplace, or OSS transfer."
        amend("affiliations",f"{slug}-army-occupation-{suffix}",end_date=None,date_precision=timing,
              pre_oss_temporal_basis=EARLY if pos in career else OPEN,research_notes=ROWS[pos][5])
        revise(f"occupation-{slug}-{suffix}",f"The concordant Army observation dated {PINS[pos][1]} records the category: {category}.",
               ROWS[pos][5],timing,("army","codes"),("tech",))
    revise("lead-erwin-h-watts-b1003","The study cites the Box 820 personnel file of Erwin Hoy Watts; the AFS roster independently gives his complete name.",
           ERWIN,"The documented AFS affiliation predates OSS, but its relationship to subsequent work is unresolved.",
           ("index-493","watts-file"),("afs",),claim_confidence="high",publication_status="published")
    amend("affiliations","robert-wauchope-tulane-b1003",employer_name_status="named",immediate_pre_oss=False,
          pre_oss_temporal_basis=BOUNDED,date_precision="July 1942 start; leave for military service in mid-1943, not final departure.",
          research_notes=WAUCHOPE)
    revise("immediate-robert-wauchope-tulane-b1003","Tulane was his last civilian employer, not the military affiliation from which Wauchope was assigned to OSS.",
           WAUCHOPE,"Superseded: civilian leave, commission and OSS assignment are separate events.",
           ("naval",),("tulane",),publication_status="rejected")
    revise("last-civilian-robert-wauchope-tulane-b1003","Wauchope took leave from Tulane, his last documented civilian employer, to accept a commission in the Naval Reserve.",
           WAUCHOPE,"The 1943 date marks a leave of absence, not the end of his university employment.",("unc","naval"),("tulane",))
    revise("identity-robert-wauchope-b1003","The printed lieutenant and Naval Reserve notation agree with the published career account of OSS service.",
           WAUCHOPE,"The obituary distinguishes civilian leave and the commission from the assignment.",("index-493","naval"),("tulane",))
    amend("affiliations","meredith-weatherby-state-b1003",role_title="U.S. vice consul, Colombo",
          city="Colombo",state_or_region=None,country="Sri Lanka",
          date_precision="Official recognition published in February 1943 (then Ceylon); actual posting start not established. Early 1943 resignation.",
          research_notes=WEATHERBY)
    revise("last-civilian-meredith-weatherby-state-b1003","Colombo was Weatherby's last documented Foreign Service posting before leaving the Foreign Service to enter the Army.",
           WEATHERBY,"The recognition notice is not the reporting date. The resignation does not establish the date of joining OSS.",
           ("colombo","departure"),("osaka","roster"))
    revise("identity-meredith-weatherby-b1003","The Foreign Service and wartime records agree on the distinctive name, Osaka role and transition to the Army.",
           WEATHERBY,"The dates support earlier diplomatic postings, not the exact order of initial Army and OSS assignments.",
           ("index-493","departure","roster"),("osaka","colombo"))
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
