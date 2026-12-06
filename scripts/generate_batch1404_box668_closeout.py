"""Review Box 668, preserving the scope and limits of wartime interview evidence."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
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

DATE, BOX, PAGE, P = "2026-12-05", 668, 404, "b1404-box668-"
OUT = ROOT / f"research/evidence-box668-closeout_batch-1404_{DATE}.json"
REVIEWER = "Before OSS: Box 668 Army and Navy pathways, War Department and newspaper employment"
U,F,H,X = "unresolved","confirmed","high_confidence","conflicting"
ID,CONFLICT,EMP,DOC = "needs_identity_review","conflicting_sources","verified_employer_found","documented_prewar_employer_found"
ROBERT,THEODORE,WH,WJ,WIMA,CHARLES,ALEX,CHLORINDA,FRED,JOHN,JOSEPH,OLGO,PIRTO = (28,29,31,32,33,34,35,36,37,40,41,43,44)

CHARLES_ID=("The institutional biography links Charles J. Russhon’s distinctive name, Army air service and early lieutenant grade. "
            "The same account names both prewar workplaces and Peekskill schooling; a separate firsthand reminiscence corroborates the school.")
ALEX_ID=("The Navy history has the exact initialized name, Naval Reserve branch and specialist rating. The index prints second class "
          "while the Navy account describes first class. The sources establish a strongly supported identity, not the date of promotion or OSS transfer.")
CHLORINDA_ID=("The May 1944 OSS board report and its wartime interview index name Chlorinda V. Russo as a civilian, agreeing with the "
              "distinctive initialized name in the ungraded index filing. The CAF-6 rating belongs to OSS service, not to her earlier War Department employment.")
JOSEPH_ID=("The May 22, 1944 wartime interview and its separate summary name Joseph P. Russo as a civilian reporter, document two "
           "newspapers in sequence and give his March 1943 OSS entry. The contemporary board index links the same name and civilian designation.")
THEODORE_ID=("The board report agrees on the exact name, grade and protected officer field and describes the Army-to-OSS recruitment. "
             "The single literal enlisted-name lead lacks that field and does not establish his earlier civilian work.")

ROWS={
 23:("John P Russell","2D LT","",ARCHIVE,3,U,ID,"The short-field comparison misses. Thirteen literal Army leads do not bind the initialized name to this commission.",
     "Request the signed full name, branch, dated posting and earlier work.",()),
 24:("John S Russell","1ST LT","Marine",ARCHIVE,3,U,ID,"The original Marine note applies only to this row. Twelve literal Army candidates are not evidence of this Marine’s earlier career.",
     "Locate distinct Marine officer muster and accession papers; do not borrow Army namesakes’ roles.",()),
 26:("Joseph A Russell","SGT","",ARCHIVE,3,U,ID,"The exact printed field misses; seventeen literal Army leads lack a comparable identifier or other firm link.",
     "Request dated papers and two independent identifiers before using a nominal card.",()),
 27:("Phyllis A Russell","CAF-7","",ARCHIVE,3,U,ARCHIVE,"No literal Army candidate or corroborated previous workplace matched this civilian filing.",
     "Request the signed CAF appointment and work-history section.",()),
 ROBERT:("Robert W Russell","SGT","",ARCHIVE,3,F,TEMPORAL,"The unique agreeing full field dates Army entry to March 1941 and records a salesperson category. Thirty-one literal cards are not equal candidates.",
     "Find earlier firm and the posting or transfer order that links Army intake to OSS.",("code171",)),
 THEODORE:("Theodore W Russell","1ST LT","",ARCHIVE,3,F,ARCHIVE,THEODORE_ID,
     "Find his last regular Army posting and dated pre-service work before attributing a coded occupation.",("naples","board-index")),
 30:("Wayne A Russell","CAF-3","",ARCHIVE,3,U,ID,"Two literal Army candidates cannot establish an identity transition for an unnumbered CAF-3 filing.",
     "Inspect the signed civilian application for independent identifiers and a named employer.",()),
 WH:("William H Russell","T SGT","",ARCHIVE,3,F,TEMPORAL,"The exact unshared field dates Army intake to September 1940. The separate literal search exceeded forty results and is marked saturated, not a miss.",
     "Identify a named civilian office and exact postings; the civilian code identifies only an office-machine category.",("code171",)),
 WJ:("William J Russell","PFC","",ARCHIVE,3,F,TEMPORAL,"The exact field selects the January 1943 Army card; twenty-nine literal hits do not override it. The card classifies him as a student without naming a school.",
     "Identify the school, any documented paid work and first Army or OSS posting.",("code304",)),
 WIMA:("Wima Russell","","",ARCHIVE,3,U,ARCHIVE,"The printed given name reads Wima. Neither the printed spelling nor tested Wilma search alias supplies a matching Army lead or earlier workplace.",
     "Retain the printed spelling until the signed jacket establishes a variant.",()),
 CHARLES:("Charles J Russhon","1ST LT","",DOC,5,H,DOC,CHARLES_ID,
     "Find dated employer and military orders and a distinct OSS accession. Do not use Pearl Harbor as a payroll end date.",("air","peekskill")),
 ALEX:("Alexander P Russo","SP2C","",ARCHIVE,3,H,TEMPORAL,ALEX_ID,
     "Request muster and posting records and an independently dated OSS entry; do not equate recruiting duty with the last pre-OSS assignment.",("navy-art","navy-artist")),
 CHLORINDA:("Chlorinda V Russo","","",ARCHIVE,3,H,EMP,CHLORINDA_ID,
     "Compare the signed application and original employment record for exact dates and duties; do not backdate the OSS secretarial title.",("naples","board-index","corps")),
 FRED:("Fred B Russo","S SGT","",ARCHIVE,3,F,TEMPORAL,"The exact agreeing field dates Army entry to December 1940. The broad driver category cannot identify employer, vehicle type or later duty.",
     "Find a named civilian business and earliest verified Army assignments.",("code174",)),
 38:("Harold J Russo","MAJ","",ARCHIVE,3,U,ARCHIVE,"The printed shorter officer field is outside this enlisted comparison, and the initialized Army search found no corroboration.",
     "Find a commission and independent birth cohort or unit and documented civilian work.",()),
 39:("James J Russo","MAJ","",ARCHIVE,3,U,ID,"The shorter comparison misses. Eight literal leads do not independently fit the major’s dated commission and branch.",
     "Use the original commission and a second independent marker; keep enlisted namesakes separate.",()),
 JOHN:("John M Russo","PFC","",CONFLICT,3,X,CONFLICT,"The exact Army field belongs to a different name. Two literal leads do not establish which intake, if any, belongs to this filing.",
     "Compare signed records and dates; retain the index and do not attach the other person’s work history.",()),
 JOSEPH:("Joseph P Russo","","",ARCHIVE,3,H,EMP,JOSEPH_ID,
     "Check bylines or payroll to establish exact newspaper dates. Do not convert the OSS entry date into a departure date from PM.",("bari","board-summary","board-index","pm-loc","bridgeport")),
 42:("Maria J Russo","MUS 3C","",ARCHIVE,3,U,ARCHIVE,"No corroborated literal Army hit or dated music appointment was found. The grade does not establish a civilian band, employer or branch by itself.",
     "Request muster and civilian employment evidence; do not infer orchestra, instrument or job from the index.",()),
 OLGO:("Olgo A Russo","1ST LT","",ARCHIVE,3,U,ID,"The short-field comparison misses. A literal 1941 card and later produce-business history are promising but unbridged; a later corporation is not prewar employment.",
     "Find a prewar directory, dated job and original commission. Keep other generations and the later business separate.",("russo-company","russo1947","watertown")),
 PIRTO:("Pirto Russo","T SGT","",CONFLICT,3,X,CONFLICT,"The exact field disagrees on the name. Neither Pirto nor the tested Pietro search form returned a literal-name lead in this payload.",
     "Obtain signed paperwork to resolve the name and field. Do not silently change the first name or assign the alternative occupation.",()),
 45:("Umberto Russo","","",ARCHIVE,3,U,ARCHIVE,"No literal Army result or independent date marker distinguishes the ungraded filer from other Umberto Russos.",
     "Find an original signed affiliation, geography and wartime dates.",()),
 46:("Vincent J Russo","2D LT","",ARCHIVE,3,U,ID,"The shorter comparison misses and seventeen literal Army leads do not independently match the commission.",
     "Obtain complete name, branch and independent identifying evidence before using a namesake’s record.",()),
}
CARDS={
 ROBERT:("name_agrees","050341","175",ENTRY,"12","97"),
 WH:("name_agrees","160940","125",ENTRY,"13","97"),
 WJ:("name_agrees","110143","992",ENTRY,"23","91"),
 FRED:("name_agrees","051240","736",ENTRY,"12","23"),
 JOHN:("name_conflict","160940","677",ENTRY,"21","P0"),
 PIRTO:("name_conflict","101242","736",ENTRY,"22","32"),
}
SHORT={23,THEODORE,39,OLGO,46}
MISSES=SHORT|{26}
LITERALS={23:13,24:12,26:17,ROBERT:31,THEODORE:1,30:2,WJ:29,FRED:1,39:8,JOHN:2,JOSEPH:8,OLGO:1,46:17}


def verify(db,archive):
    printed=db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),archive_location
        FROM source_records WHERE box_number=? AND source_page=? ORDER BY 1""",(BOX,PAGE)).fetchall()
    assert printed==[(r,*v[:3],"230/86/39/07") for r,v in ROWS.items()]
    assert db.execute("SELECT box_number FROM source_records WHERE source_page=? AND source_row_number=25",(PAGE,)).fetchone()==(667,)
    index,reviews=plan(db,PAGE,PAGE,True)
    selected={k:v for k,v in reviews.items() if v["row"] in ROWS}
    assert {v["row"] for v in selected.values()}==set(CARDS)|MISSES
    assert {v["row"] for v in selected.values() if v["comparison_basis"]!="exact_eight_digit"}==SHORT
    assert not any(v["shared_identifier"] for v in selected.values())
    seen={}
    for card in _verified_scan(archive,index,ARMY_BULK_SHA256)[0]:
        if v:=selected.get((card.source_record_id,card.person_id)):
            r=v["row"]
            assert r not in seen
            seen[r]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout,card.birth_year_code,card.nativity_code)
    assert seen==CARDS
    probes={str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(last,first,mi,suffix))))),field or "",True)
        for r,last,first,mi,suffix,field in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,
            suffix,serial_number_normalized FROM source_records WHERE source_page=? AND box_number=? ORDER BY 1""",(PAGE,BOX))}
    hits=scan_name_leads_bounded(archive,probes)
    assert {int(k):len(v.leads) for k,v in hits.items() if v.leads}==LITERALS
    assert {int(k) for k,v in hits.items() if v.saturated}=={WH}
    assert not hits[str(WH)].leads
    for r,info in ((THEODORE,("280341","14","525")),(OLGO,("180341","13","091"))):
        lead,=hits[str(r)].leads
        assert (lead.entry_code,lead.birth_year_code,lead.occupation_code)==info and lead.digit_differences is None
    variants=scan_name_leads_bounded(archive,{"wilma":NameProbe(("RUSSELL","WILMA")),
                                            "pietro":NameProbe(("RUSSO","PIETRO"),probes[str(PIRTO)].protected_field)})
    assert all(not (v.leads or v.saturated) for v in variants.values())


def documents():
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,PAGE,23,BOX),locator="Printed p. 404, rows 23–24 and 26–46; Box 668"),
          dict(army,key=P+"army",locator="Exact, shorter comparison and bounded name probes; protected fields withheld"),
          dict(tech,key=P+"tech",locator="Physical images 45–46: Army entry and civilian occupation fields")]
    for pg,label in ((171,"office machine operators and salespersons"),(174,"drivers"),(304,"students")):
        docs.append(dict(code,key=P+f"code{pg}",stable_url=code["stable_url"]+f"#page={pg}",locator=f"Physical image {pg}: {label}"))
    for k,url,title,by,repo,date,locator,q in (
      ("naples","https://digitalcollections.hoover.org/objects/73269/oss-board-of-officers-report-on-arrival-at-naples",
       "OSS board of officers report on arrival at Naples","Office of Strategic Services","Hoover Institution Library & Archives","1944-05",
       "Hoover 69085.145: printed p. 13, XLV (Chlorinda); printed p. 55, XLIV (Theodore, PDF image 54). Chlorinda's paragraph was checked in the indexed text; the current catalogue restricts direct scan access.",A),
      ("board-index","https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=17",
       "OSS board of officers interview index","Office of Strategic Services","Hoover Institution Library & Archives","1944",
       "HIA-GOODFELLOW-4-A-9-10-7, printed p. 16, entries 477–479; checked in indexed text; directs to distinct individual interviews",A),
      ("bari","https://digitalcollections.hoover.org/objects/73265/goodfellow-supplementary-interim-report-of-oss-board-of-offi",
       "Goodfellow supplementary interim report of OSS board of officers","Office of Strategic Services","Hoover Institution Library & Archives","1944-05-22",
       "Hoover 69085.141, printed p. 1, entry I; HIA-GOODFELLOW-4-A-9-4-4. Employment and entry date in indexed text; original scan access not verified.",A),
      ("board-summary","https://digitalcollections.hoover.org/internal/media/dispatcher/331577/full#page=26",
       "Goodfellow office personnel report summary","Office of Strategic Services","Hoover Institution Library & Archives","1944",
       "HIA-GOODFELLOW-4-A-9-13-4, PDF image 26; summarizes Joseph Russo's two newspaper jobs; same wartime inquiry, not independent for payroll dates.",A),
      ("pm-loc","https://www.loc.gov/item/sn83030639/","PM (New York, N.Y.) 1940–1948","Library of Congress","Library of Congress",None,
       "Newspaper title and historical publisher; organizational context, not independent evidence of Russo’s employment",B),
      ("bridgeport","https://tile.loc.gov/storage-services/public/gdcmassbookdig/standardshistory00wald/standardshistory00wald.pdf#page=81",
       "The Standard’s History of Bridgeport","George Curtis Waldo","Library of Congress digital copy",None,
       "PDF image 81; identifies the historical Bridgeport Sunday Herald, not Russo’s job",C),
      ("corps","https://www.archives.gov/research/guide-fed-records/groups/077.html","Records of the Office of the Chief of Engineers",
       "National Archives and Records Administration","National Archives and Records Administration",None,
       "Record Group 77; context on the historical War Department office, not a personal employment record",A),
      ("air","https://www.afsoc.af.mil/News/Features/Display/Article/163717/007-the-spy-who-loved-spec-ops/",
       "007: The spy who loved spec ops","Rachel Arroyo","Air Force Special Operations Command","2013-01-14",
       "Early chronology: NBC, Republic Pictures, Peekskill and Army Air Corps entry after Pearl Harbor",B),
      ("peekskill","https://www.cnac.org/jing_bao_journal_1998_october_november01.pdf#page=19",
       "Seek and Ye Shall Find: Virginia Conroy Catton letter","Virginia Conroy Catton","Jing Bao journal / China National Aviation Corporation Association",
       "1998-10","PDF image 19; firsthand reference to visits to Russhon at Peekskill, without enrollment dates",C),
      ("navy-art","https://www.history.navy.mil/our-collections/art/exhibits/conflicts-and-operations/wwii/a-vision-of-history/world-war-ii-navy-art-by-russo.html",
       "World War II Navy Art by Alexander P. Russo","Naval History and Heritage Command","Naval History and Heritage Command",None,
       "Institutional biography: Pratt studies, 1942 USNR enlistment, recruiting bureau graphic art; specialist first-class designation",B),
      ("navy-artist","https://www.history.navy.mil/our-collections/art/artists/alexander-russo-.html",
       "Alexander Russo","Naval History and Heritage Command","Naval History and Heritage Command",None,
       "Navy art catalogue context; later work is not attributed to the pre-OSS period",B),
      ("russo-company","https://russos.com/our-story","Our Story",None,"Russo’s",None,
       "Company history and photograph; no individual dated prewar job linked to the wartime filing",B),
      ("russo1947","https://watertownmanews.com/2021/08/20/russos-property-sold-for-north-of-30-million-will-be-closing-in-october/",
       "Russo’s Property Sold for North of $30 Million, Will be Closing in October","Charlie Breitrose","Watertown News","2021-08-20",
       "Historical context reports 1947 formation of A. Russo & Sons; not a prewar appointment",C),
      ("watertown","https://www.watertownlib.org/town-directories-1869-to-1942","Town Directories, 1869 to 1942",None,
       "Watertown Free Public Library",None,"Directory collection pointer for future dated confirmation, not a personal listing",B),
    ):
        docs.append(source(P+k,url,title,by,repo,date,locator,q))
    for doc,aid in (("naples","69085.145"),("bari","69085.141"),("board-index","HIA-GOODFELLOW-4-A-9-10-7"),
                    ("board-summary","HIA-GOODFELLOW-4-A-9-13-4"),("pm-loc","sn83030639"),("corps","RG 77")):
        next(d for d in docs if d["key"]==P+doc)["archival_identifier"]=aid
    return docs


def roles(r):
    if r in {ROBERT,WH,WJ,FRED}:
        date=historical_entry_date(CARDS[r][1]); basis=OPEN if r==WJ else EARLY
        code,ref,title=(( "175","code171","Salesperson category") if r==ROBERT else
            ("125","code171","Office-machine operator category") if r==WH else
            ("992","code304","Student category") if r==WJ else
            ("736","code174","Chauffeurs and bus, taxi, truck or tractor drivers category"))
        return [
          result("army","U.S. Army","Army entry; first unit unknown","military_assignment","high",A,"Exact-match Army entry date",basis,
            f"The exact unshared field and agreeing name date Army entry to {date}.",
            "The intake record does not establish the first posting or OSS transfer date.",("army","tech"),start=date),
          result(None,None,title,"student" if r==WJ else "unknown","medium",A,"Civilian category recorded at Army intake",basis,
            f"The Army card lists civilian category {code}: {title}.",
            "The classification names no employer or institution and does not establish OSS sequence.",("army",ref)),
        ]
    if r==CHARLES:
        return [
          result("peekskill","Peekskill Military Academy","Pupil","student","high",B,"Before wartime service; attendance dates and degree unknown",EARLY,
            "The Air Force biography identifies Peekskill Military Academy as Russhon’s earlier school; a firsthand letter recalls visiting him there.",
            "Attendance is not employment, an Army commission or a documented graduation.",("air","peekskill"),location=("Peekskill","New York","United States")),
          result("air-corps","United States Army Air Corps","Army air service; first posting not established","military_assignment","high",B,
            "Reported after Pearl Harbor; exact entry and relation to OSS unknown",OPEN,
            "The Air Force biography describes Army air service after Pearl Harbor and uses the name Army Air Corps.",
            "The article gives no first posting date or OSS transfer; do not infer an immediate predecessor.",("air",)),
        ]
    if r==ALEX:
        return [
          result("naval-reserve","United States Naval Reserve","Naval Reserve enlistment","military_assignment","high",B,
            "Enlistment year 1942; order and transfer dates not established",OPEN,
            "The Navy’s institutional biography records Naval Reserve enlistment in 1942.",
            "This does not date a promotion between the specialist ratings or establish a transfer into OSS.",("navy-art",),start="1942"),
          result("naval-reserve","Navy recruiting bureau","Graphic artist in Navy recruiting","military_assignment","high",B,
            "First Navy assignment; exact start and end dates unknown",OPEN,
            "The Navy biography identifies recruiting graphic art as Russo’s first duty.",
            "The bureau is a wartime assignment, not a civilian employer. No immediate relation to OSS is established.",("navy-art",),("navy-artist",)),
        ]
    if r==CHLORINDA:
        return [result("chief-engineers","War Department, Office of the Chief of Engineers","Civilian employee; title not stated","employment","high",A,
            "Reported before the September 1943 OSS appointment; employment dates unknown","probable_immediate",
            "The wartime board report places Russo at the War Department’s Office of the Chief of Engineers before her OSS work in Washington.",
            "The report does not name her War Department job title. The secretary title describes her OSS assignment, not the earlier employment.",
            ("naples",),("board-index","corps"),immediate=True,field="named")]
    if r==JOSEPH:
        return [
          result("herald","Bridgeport Sunday Herald","Reporter","employment","high",A,"Before the later PM role; exact dates unknown",EARLY,
            "The wartime board interview identifies Russo as a reporter on the Bridgeport Sunday Herald before his later work at PM.",
            "No newspaper contract, byline date or payroll end date was established.",("bari",),("board-summary","bridgeport"),field="named",
            location=("Bridgeport","Connecticut","United States")),
          result("pm","PM","Reporter","employment","high",A,"After the Bridgeport Sunday Herald and before March 1, 1943; departure date unknown","explicit_immediate",
            "Russo told the wartime board he worked at the Bridgeport Sunday Herald and later at PM before coming to OSS.",
            "PM is the latest documented earlier role. March 1, 1943 is the reported OSS start, not a known PM departure date.",
            ("bari",),("board-summary","pm-loc","board-index"),immediate=True,field="named",location=("New York","New York","United States")),
        ]
    return []


def identity_claim(key,r,pid,refs,grade,status):
    return dict(key=key,person_id=pid,claim_type="identity",claim_text=ROWS[r][7],evidence_paraphrase=ROWS[r][7],
          identity_match_assessment=ROWS[r][7],match_notes=ROWS[r][8],
          temporal_assessment="The matching evidence does not assign an unstated employer or an unsupported service date.",
          source_quality=A,claim_confidence=grade,publication_status=status,
          sources=[dict(source_key=P+"index",locator_override=f"Printed p. 404, row {r}")]+[dict(source_key=P+k) for k in refs])


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    known={"army":ARMY_ID,"air-corps":"27378252-f855-504f-b916-d3fb6fb40fd0","naval-reserve":"1b90fcf6-604d-588b-8a30-7bb08c930c6f"}
    for k,akey in (("nbc","charles-russhon-nbc-b829"),("republic","charles-russhon-republic-b829"),("pratt","alexander-russo-pratt-b829"),
                   ("theodore-army","theodore-russell-army-b829")):
        known[k],=db.execute("SELECT organization_id FROM affiliations WHERE affiliation_id=?",(_stable_id("affiliation",akey),)).fetchone()
    orgs=[existing_org(db,P+k,v) for k,v in known.items()]
    for k,name,sector,kind,city,region,note in (
        ("peekskill","Peekskill Military Academy","academia_and_research","school","Peekskill","New York","Historical school, not an Army posting."),
        ("chief-engineers","United States War Department, Office of the Chief of Engineers","federal_government","federal office",None,None,"Historical office named by the board report; do not substitute the modern agency or infer engineer duties."),
        ("herald","Bridgeport Sunday Herald","journalism_and_media","newspaper","Bridgeport","Connecticut","Title as given in the wartime report."),
        ("pm","PM (New York newspaper)","journalism_and_media","newspaper","New York","New York","Library of Congress title sn83030639; published by Newspaper PM, Inc.; not the later New York Star."),
    ):
        org=dict(key=P+k,canonical_name=name,historical_name="PM" if k=="pm" else name,sector=sector,organization_type=kind,
                 city=city,state_or_region=region,country="United States",normalization_notes=note)
        if k=="chief-engineers":
            org["parent_organization_id"]="68b6bdd1-e6c1-5a60-8752-8c7c6ef8f961"
        orgs.append(org)
    cases={r:(name,BOX,old,n,identity,status,None,match,"Box 668: "+follow,("army",*refs),roles(r))
           for r,(name,_,_,old,n,identity,status,match,follow,refs) in ROWS.items()}
    b=assemble(db,started,completed,documents(),orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE,access_date=DATE)
    ids={}
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1]); ids[r]=a["person_id"]
        a.update(query_variant_type="box668_documentary_review",query_text=f"{cases[r][0]}: exact or comparison-only Army field, bounded name check and earlier work; "+"; ".join(cases[r][9]),
                 candidate_sources_rejected=int(r in {23,24,26,THEODORE,30,39,JOHN,JOSEPH,OLGO,PIRTO,46}),
                 rejection_reasons=("Eight literal Army cards do not match this civilian filing; the board independently identifies the person."
                                    if r==JOSEPH else ROWS[r][7]))
    for k,label in (("nbc","NBC"),("republic","Republic Pictures")):
        revise(db,b,f"charles-russhon-{k}-b829",f"charles-russhon-{k}-claim-b829",k,CHARLES_ID,
            f"The Air Force history describes earlier sound-engineering work for {label}.",
            "Pre-Pearl Harbor employment is reported; no hiring or departure date or ordering between the two employers is established.",
            ("air",),prefix=P,end_date=None,date_precision="Before Pearl Harbor; exact dates and order versus other employer unknown")
    revise(db,b,"alexander-russo-pratt-b829","alexander-russo-pratt-claim-b829","pratt",ALEX_ID,
        "The Navy biography identifies Russo’s art studies at Pratt Institute before his reported Naval Reserve career.",
        "The biography dates Navy enlistment to 1942 but gives no dates for completing or leaving Pratt. No Pratt employment is asserted.",
        ("navy-art",),prefix=P,end_date=None,date_precision="Before Navy service; attendance and departure dates not stated")
    revise(db,b,"theodore-russell-army-b829","theodore-russell-army-claim-b829","theodore-army",THEODORE_ID,
        "The wartime board report records Army service and explicitly describes Theodore Russell’s recruitment to OSS.",
        "His Army entry is dated; the exact OSS recruitment date and his pre-Army occupation remain unverified.",
        ("naples",),("board-index",),prefix=P)
    for r,refs in ((CHLORINDA,("naples","board-index")),(JOSEPH,("bari","board-summary","board-index"))):
        b["claims"].append(identity_claim(P+f"identity-{r}",r,ids[r],refs,"high","published"))
    for r,k in ((JOHN,"identity-conflict-john-m-russo-b829"),(PIRTO,"identity-conflict-pirto-russo-b829")):
        b["claims"].append(identity_claim(k,r,ids[r],("army",),"conflicting","conflicting"))
    for r in (23,24,26,THEODORE,30,39,OLGO,46):
        b["claims"].append(identity_claim(P+f"unaccepted-lead-{r}",r,ids[r],("army",),"low","withheld_low_confidence"))
    for u in b["person_updates"]:
        if u["person_id"] in {ids[JOHN],ids[PIRTO]}:
            u.update(archival_review_priority="critical")
        if u["person_id"] in {ids[CHLORINDA],ids[JOSEPH]}:
            # The interviews identify both as civilians. This classification
            # updates the person only; the printed grade cells remain blank.
            u.update(personnel_category="civilian_professional_or_administrative_grade",commissioned_officer=False)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",required=True,type=Path)
    parser.add_argument("--army-zip",required=True,type=Path)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
