"""Review Box 787: NBC employment, wartime testimony and uncertain identity leads."""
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
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, PAGE, LOCATION, DATE, P = 787, 474, "230/86/42/03", "2026-12-07", "b1523-box787-"
OUT = ROOT / f"research/evidence-box787-closeout_batch-1523_{DATE}.json"
OLD = ("evidence-page474-robert-true-to-ernest-tsikerdanos-review_batch-967_2026-10-30.json",
       "evidence-page474-michalis-tsirmulas-to-margaret-tugas-review_batch-968_2026-10-30.json")
F,Q,V,FULL,CON="confirmed","probable","verified_employer_found","completed","conflicting_sources"
STRONG="strongly_date_bounded"
JERRY=("Two contemporary broadcast publications name Jerry Truhlar as an NBC studio apprentice before his Army draft. "
       "A New York engineer's obituary independently corroborates NBC employment and Army intelligence service in India. "
       "The exact Army bulk comparison missed, and the obituary's agency wording and the separate Jerry Truhler filing remain unresolved. "
       "A Wisconsin veteran of the same name lacks the New York NBC and India service evidence.")
TRUTZA=("The wartime OSS interview prints John F. Trutza with the same protected field, dates Army entry to December 1942, "
        "and records three years at Antioch College. Infantry basic training precedes the assignment to OSS in June 1943. "
        "The Army intake name discrepancy does not displace the direct interview or identify a millwright employer.")
TRYFOROS=("The released 1944 order matches the protected field and full initials. The separate Artillery Officer Candidate School "
          "roster lists the same initialized name in class 27-42. The 1942 training does not establish the posting directly before OSS; "
          "a same-name veteran with a Pacific service record is not assigned to this Mediterranean filing.")
TSURUTANI=("The wartime Manzanar newspaper and National Park Service history independently name Henry J Tsurutani's Legal Aid role. "
          "The recorded oral history recalls later agricultural furlough work and an Ohio factory job before the OSS hiring. "
          "The factory is unnamed; the order is retrospective, and neither a payroll firm nor dates of entry or departure are stated.")
SVEND=("The Danish biography and a 1942 legal bibliography document service with Landbrugsrådet, alongside Danish military work. "
       "The wartime Board record corroborates an Allied liaison role attached to British headquarters; it does not document a formal transfer into OSS.")
ROBERT=("Berkeley's memorial dates Tryon's faculty appointment from 1931 and identifies the interruption for OSS service. "
        "The Park Service independently identifies the same psychologist coming from the University of California. "
        "No exact leave or resignation date follows.")

def row(name,note,follow,*,prior=U,old=ARCHIVE,identity=None,status=None):
    return name,prior,old,identity or prior,status or old,note,follow

def coded(name,note,follow,*,prior=H,identity=None,status=None):
    return row(name,note,follow,prior=prior,old=OCC,identity=identity,status=status)

ROWS={
    2:row("Svend Truelsen",SVEND,"Locate the original British attachment and any OSS administrative cross-reference.",prior=H,old=V),
    3:coded("Ralph J Truex","The January 1943 West Point graduation and later Army commission precede wartime OSS service. The 1945 promotion document corroborates identity, not an earlier civilian employer.","Find first posted Army unit and dated OSS transfer order.",status=FULL),
    4:row("Jerry Truhlar",JERRY,"Seek a direct Army service document linking the NBC engineer to this index field; preserve the Truhler filing.",identity=H,status=V),
    5:row("Jerry Truhler","The printed Truhler surname is separate. NBC, Army and obituary records name Truhlar, not Truhler.","Require a signed alias or cross-reference before any consolidation.",status=ID),
    6:coded("William D Truland","The literal January 1943 Army card records radio operators. Its connection to the index remains probable; the cemetery listing gives later service context, not a work arrangement.","Check the signed work statement and field type.",prior=Q),
    7:row("Robert Truman","One April 1942 Army literal is unlinked. The common name requires corroboration beyond the printed entry.","Check original signature and at least two independent identifiers.",status=ID),
    8:coded("Carl J Trumm","A September 1941 literal Army card and its county transcription point to an actors category. A transcription is not an independent match or an employer.","Find signed occupational and identity records.",prior=Q),
    9:coded("Shirly R Trumps","The obituary and Army institutional history corroborate the commissioned Army pathway; the padded comparison missed and one literal card is post-OSS. The Louisiana Guard precedes active service, not an employer.","Find orders for the 1942 commission and transfer date.",status=FULL),
    10:row("Margaret M Trun","The unnumbered filing does not establish an earlier role; similar names are leads only.","Check the signed full name and dated employer or transfer."),
    11:coded("Joseph Trunecek","The concordant December 1944 Army intake records secretaries. Neither a named workplace nor work dates follow.","Check whether the accession postdates the first OSS role and locate the signed employer."),
    12:row("Charles V Trupia","The exact field selects a different spelling. One same-name literal does not resolve it or support an occupation.","Check the signed file, field assignment and corroborating service data.",prior="conflicting",old=CON),
    13:coded("John F Trutza",TRUTZA,"Seek the named civilian work or Antioch placement record; verify any intervening Army assignment.",identity=F,status=FULL),
    14:row("Nicholas Tryforos",TRYFOROS,"Seek first active-duty unit and civilian work records, distinct from the Pacific namesake.",prior=F,status=FULL),
    15:coded("Bernard H Trygstad","The North Dakota Navy compilation has the same distinctive name, but no independently matched OSS posting. Its Navy period covers the war.","Compare the original service and signed index files before naming an immediate predecessor.",prior=Q),
    16:coded("Frieda B Tryon","The 1948 staff list names Frieda with the University of North Carolina, but gives no title, employment status, or date of affiliation. Robert's academic career is not evidence for this filing.","Seek a contemporary UNC unit or payroll record and a dated OSS appointment."),
    17:row("Robert C Tryon",ROBERT,"Locate faculty leave record and exact individual OSS start.",prior=F,old=V),
    18:coded("Yueh C Tsai","The concordant April 1943 Army card records private-family domestic service. It names no individual employer or duration.","Find signed occupation and earlier work; preserve indexed spelling."),
    19:coded("Ioannis Tsankaris","The concordant February 1943 Army card records the construction or maintenance painter category. It names no shop or project.","Find the actual employer and first assignment from signed records."),
    20:coded("Eleftherius Tsantes","The wartime roster supplies a strong identity link in spite of a spelling difference on the protected Army card. The May 1943 card records a primary or kindergarten teacher category, not a named school.","Check a signed dated school appointment and any intervening assignments.",prior=F),
    21:row("Ernest C Tschonis","No independent source identifies the unnumbered filing or earlier workplace.","Check the signed name spelling, branch and earlier work."),
    22:row("Cheng K Tseng","The same-name marine biologist is a plausible candidate, but the academic history does not independently link to this filing. No affiliation is assigned.","Seek a signed wartime institutional or personnel link before assigning academic work.",status=ID),
    23:coded("Ernest Tsikerdanos","Official wartime context and the obituary corroborate the 82nd Airborne-to-OSS sequence. The concordant February 1946 accession cannot prove earlier work.","Find a signed 1942 first posting and earlier civilian work statement.",prior=F,status=FULL),
    24:coded("Michalis Tsirmulas","The DPAA wartime record corroborates his exact OSS identity despite the Army card spelling difference. The May 1943 employment category indicates waiters outside private households, not a named restaurant.","Find the signed earlier employer and any pre-OSS posting.",prior=F),
    25:row("Tsun O Tso","The initialized name alone does not identify an employer or military service; romanization variants remain search leads.","Recover signature and a second dated identifier."),
    26:coded("George T Tsohonis","The concordant April 1942 Army card records sales agents or salesmen. There is no named company or dated civilian term.","Find the named firm and signed work statement."),
    27:coded("James Tsolas","The protected January 1943 Army card differs in spelling. A separately documented James A. Tsolas served with OSS, but the card's waiter code does not name a workplace; the spelling discrepancy is not silently resolved.","Check signed correspondence and earliest job before assigning this code to a named employer."),
    28:coded("John E Tsouderos","An independent roster and published wartime biography support earlier work as a busboy or waiter and a field artillery assignment. The Army bulk comparison missed; no restaurant is named.","Locate signed posting and a named pre-draft workplace.",status=FULL),
    29:coded("Henry J Tsurutani",TSURUTANI,"Seek the Ohio factory personnel records and original Manzanar and OSS work papers; verify signed transition.",status=FULL),
}
PIN={(PAGE,r):(a,d,c,ENTRY) for r,a,d,c in (
    (11,"name_agrees","1944-12-28","133"),(12,"name_conflict","1943-03-02","134"),
    (13,"name_conflict","1942-12-04","578"),(18,"name_agrees","1943-04-19","209"),
    (19,"name_agrees","1943-02-15","727"),(20,"name_conflict","1943-05-19","030"),
    (23,"name_agrees","1946-02-01","480"),(24,"name_conflict","1943-05-13","227"),
    (26,"name_agrees","1942-04-23","185"),(27,"name_conflict","1943-01-12","227"),
)}
PAD={(PAGE,9),(PAGE,14)}
MISS={(PAGE,4),(PAGE,28)}
HITS={(PAGE,r):1 for r in (6,7,8,11,12,18,23,26)}|{(PAGE,9):2}

def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    old=[load_old(n) for n in OLD]
    idx,army,tech,codes=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=474",
               archival_identifier="RG 226, Entry A1-224, Box 787",locator="Printed p. 474, rows 2–29; both Truhlar/Truhler spellings preserved."),
          dict(army,key=P+"army",locator="Scoped exact, padded and literal comparisons; protected fields withheld."),
          dict(tech,key=P+"tech",locator="Physical pp. 44–46, Army data and field conventions."),
          dict(codes,key=P+"codes",locator="Army civilian classifications; no named employer or work dates.")]
    originals={
        "lex":"lex-truelsen-b967","truex":"javadc-truex-oss-b967","academy":"cnumc-truex-b967",
        "truland":"interment-truland-b967","trumm":"jodaviess-trumm-b967","trumps":"wapo-trumps-b967",
        "army-trumps":"army-trumps-b967","tryforos":"cia-tryforos-b967","trygstad":"nd-trygstad-b967",
        "frieda":"assessment-men-b967","berkeley":"berkeley-tryon-b967","nps-tryon":"nps-tryon-b967",
        "tsantes":"elia-tsantes-oss-b967","tsik":"wapo-tsikerdanos-b967","tsik-army":"arsof-tsikerdanos-b967",
        "dpaa":"dpaa-tsirmulas-b968","tsolas":"uswm-tsolas-b968","greek":"ossog-personnel-b968",
        "tsouderos":"ossog-tsouderos-b968","tsoud-bio":"after-battle-tsouderos-b968",
        "manzanar":"densho-tsurutani-b968","pacific":"pacific-citizen-tsurutani-b968",
    }
    for key,orig in originals.items():
        d=prior_item(old,"sources",orig)
        docs.append(dict(d,key=P+key))
    for fields in (
        ("svend-board","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=170",
         "Survey of Board Recommendations: Denmark","Office of Strategic Services","National Archives and Records Administration",
         "1945","PDF image 170; Svend A. Truelsen and Allied staff affiliation.",A),
        ("svend-bib","https://jura.ku.dk/jurabog/pdf/juridiske-monografier/lund_juridiske_litteraturhenvisninger_1950.pdf#page=23",
         "Juridiske litteraturhenvisninger","Torben Lund","University of Copenhagen, Faculty of Law","1950",
         "PDF image 23, Hurwitz entry; Svend Truelsen and a 1942 Landbrugsrådet publication.",B),
        ("nbc42","https://www.worldradiohistory.com/Archive-Broadcast-Engineers-Journal/BEJ-1942-12.pdf#page=89",
         "Broadcast Engineers' Journal: New York News",None,"National Association of Broadcast Engineers and Technicians","1942-12",
         "PDF image 89; NABET Newcomers, New York studio apprentice and earlier engineering clerk.",C),
        ("nbc43","https://www.worldradiohistory.com/Archive-Broadcast-Engineers-Journal/BEJ-1943-03.pdf#page=12",
         "Broadcast Engineers' Journal: New York",None,"National Association of Broadcast Engineers and Technicians","1943-03",
         "PDF image 12, Other NABET Nomads; Army draft and training reported.",C),
        ("nbc44","https://www.worldradiohistory.com/Archive-BC-YB/1944/1944-BC-YB.pdf#page=64",
         "Broadcasting Yearbook, 1944",None,"Broadcasting Publications","1944","PDF image 64; Truhlar entry gives NBC and Army.",C),
        ("jerry-obit","https://www.hendersonvillelightning.com/obituaries/489-jerry-truhlar-95.html",
         "Jerry Truhlar, 95",None,"Hendersonville Lightning","2013","Career paragraph; NBC and Army intelligence service in India, with imprecise agency name.",C),
        ("jerry-other","https://www.legacy.com/us/obituaries/wisconsinrapidstribune/name/jerry-truhlar-obituary?id=23522740",
         "Jerry L. Truhlar obituary",None,"Wisconsin Rapids Daily Tribune","2012",
         "Military and career paragraphs describe a separate veteran; candidate comparison only.",C),
        ("trutza","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=69",
         "Report of the OSS Board, North African and Italian Theater","Office of Strategic Services","Hoover Institution Library & Archives",
         "1944","PDF image 69, printed p. 70, item X; exact identity, Antioch attendance and Army-to-OSS chronology.",A),
        ("ocs","https://artilleryocshistory.org/uploads/1/4/5/9/145902858/ocs_class_rosters_1940s__updated_7-21-2025_.pdf#page=29",
         "Artillery Officer Candidate School class rosters, 1940s",None,"Artillery OCS History","1942; compiled roster updated 2025",
         "PDF images 28–29, class 27-42; Tryforos full initials and 1942 training.",B),
        ("tryforos-other","https://www.loc.gov/item/afc2001001.128927/","Nicholas J. Tryforos Collection",None,
         "Library of Congress, Veterans History Project",None,"Service summary for the separately documented Pacific veteran.",A),
        ("tseng","https://www.cpp.edu/faculty/zywang/documents/tseng.pdf#page=3",
         "Between the Devil and the Deep Sea: C. K. Tseng, Mariculture, and the Politics of Science","Peter Neushul and Zuoyue Wang",
         "Isis","2000","Biographical and institutional chronology; no link to Box 787.",C),
        ("nps-manz","https://www.npshistory.com/publications/manz/hrs/chap15.htm",
         "Manzanar National Historic Site: Historic Resource Study, chapter 15",None,"National Park Service",None,
         "Quotes 1942 Manzanar Free Press about Tsurutani as head of Legal Aid.",A),
        ("aya9","https://ddr.densho.org/interviews/ddr-manz-1-89-9/","Ayako Tsurutani interview, segment 9",
         "Ayako Tsurutani; interviewed by Richard Potashin","Manzanar National Historic Site Collection on Densho",
         "2010-02-05","Transcript segment 9; wartime work chronology and an unnamed factory in Ohio.",B),
        ("aya14","https://ddr.densho.org/interviews/ddr-manz-1-89-14/?tableft=segments","Ayako Tsurutani interview, segment 14",
         "Ayako Tsurutani; interviewed by Richard Potashin","Manzanar National Historic Site Collection on Densho",
         "2010-02-05","Transcript segment 14; recollection of OSS hiring after earlier wartime work.",B),
    ):
        docs.append(source(P+fields[0],*fields[1:]))
    ids={"ag":"b5030a29-9ddf-583b-8b23-67f3b17b7f32","dk":"f032e58a-673b-5604-b341-5728de8ac7ff",
         "min":"09cbe70b-fd4b-5c6c-b59c-141ecb8f4bdf","army-org":"28a26f92-78af-5a1a-9c09-a843eb5975b4",
         "westpoint":"a6458663-2447-50ce-aa34-4a72ffa79348","la-guard":"416d494c-5fbb-5835-9d89-ca8fca3c9409",
         "nbc":"76241b09-1007-5357-b385-d2f6c7f2adaa","ocs-org":"abf62f5a-8150-5a46-9a96-8ab082e1d1b9",
         "unc":"9cc015ac-3491-56a3-aa28-f56963885d3c","uc":"dd5d0a44-0368-5e91-a5d3-074de36840ed",
         "navy":"3960fa8e-a551-56cf-8305-b2b9e4961b9d","airborne":"f0133687-d4bd-5cf5-ab49-d2b155920f3d",
         "field":"04d90237-ae57-55c9-91fc-00744f8d6170","legal":"a111b355-4021-537c-9ffa-e69525ab1dac"}
    orgs=[existing_org(db,P+k,oid) for k,oid in ids.items()]
    orgs.append(dict(key=P+"antioch",canonical_name="Antioch College",historical_name="Antioch College",
         organization_type="college",sector="academia_and_research",city="Yellow Springs",state_or_region="Ohio",country="United States",
         normalization_notes="Historical college; attendance does not prove a paid co-op placement or faculty job."))
    extra={
        4:[result("nbc","NBC","Studio Group apprentice; previously engineering clerk","employment","high",C,
                  "Studio apprenticeship documented in December 1942; drafted by March 1943; no exact employment end or hire date.",
                  STRONG,"The December 1942 union journal records Truhlar as a Studio Group apprentice; the yearbook identifies him with NBC and Army service.",
                  "The contemporary trade records document the civilian role before the Army draft; they do not establish a direct NBC-to-OSS transfer.",
                  ("nbc42","nbc44"),("nbc43","jerry-obit"),last=True,field="named",location=("New York","New York","United States"))],
        13:[
            result("army-org","U.S. Army","Infantry basic training","military_assignment","high",A,
                   "Army entry in December 1942; assigned to OSS in June 1943. Training dates and unit are not given.",STRONG,
                   "The 1944 interview records Army entry and infantry basic training before the June 1943 OSS assignment.",
                   "This is the latest documented prior Army duty; the interview does not identify an intervening posting or exact handoff date.",
                   ("trutza",),start="1942-12",immediate=True),
            result("antioch","Antioch College","Student; three years of attendance","student","high",A,
                   "Three years before the war; no enrollment dates or degree claimed.",EARLY,
                   "The wartime interview states that Trutza had completed three years at Antioch College.",
                   "Attendance does not establish paid employment, including a cooperative placement.",("trutza",)),
        ],
        14:[result("ocs-org","Artillery Officer Candidate School","Officer candidate; class 27-42","student","high",B,
                   "Class began June 4 and graduated August 25, 1942.",EARLY,
                   "The class roster lists Nicholas J. P. Tryforos in 27-42 under the same initials used in the later OSS order.",
                   "This documents earlier military training, not an immediate pre-OSS assignment or civilian employer.",
                   ("ocs",),("tryforos",),start="1942-06-04",end="1942-08-25")],
        29:[
            result(None,None,"Factory worker; employer unnamed","employment","medium",B,
                   "Recalled as after the agricultural furlough and before hiring by OSS; dates not given.",
                   "probable_immediate","The oral history recalls an unnamed Ohio factory job before Tsurutani was referred to OSS.",
                   "The account recalls the sequence but does not establish the plant, exact occupation, dates, or an official hire record.",
                   ("aya9","aya14"),("pacific",),immediate=True,field="unnamed",
                   location=(None,"Ohio","United States")),
            result(None,None,"Agricultural work on furlough; employer unnamed","employment","medium",B,
                   "Earlier wartime furlough; exact dates and employer not known.",EARLY,
                   "The oral history recalls earlier agricultural furlough work in Idaho.",
                   "The recollection precedes the Ohio factory job and OSS; it names no employer.",
                   ("aya9",),field="unnamed",location=(None,"Idaho","United States")),
        ],
    }
    refs={2:("lex","svend-board","svend-bib"),3:("truex","academy"),
          4:("nbc42","nbc43","nbc44","jerry-obit","jerry-other"),5:("nbc42","jerry-obit"),
          6:("truland",),8:("trumm",),9:("trumps","army-trumps"),13:("trutza",),
          14:("tryforos","tryforos-other","ocs"),15:("trygstad",),16:("frieda",),
          17:("berkeley","nps-tryon"),20:("tsantes",),22:("tseng",),23:("tsik","tsik-army"),
          24:("dpaa","greek"),27:("tsolas","greek"),28:("tsouderos","tsoud-bio"),
          29:("manzanar","pacific","nps-manz","aya9","aya14")}
    variants={2:["Svend Aage Poulsgaard Truelsen"],13:[],14:["Nicholas J. P. Tryforos"]}
    cases={r:(v[0],BOX,v[2],1,v[3],v[4],variants.get(r),v[5],f"Box 787: {v[6]}",
              ("army","tech","codes")+refs.get(r,()),extra.get(r,[])) for r,v in ROWS.items()}
    batch=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=PAGE,
                   reviewer="Before OSS: Box 787 broadcasting, field testimony and documented earlier roles")

    def amend(table,key,**kw):
        batch[table].append(dict(prior_item(old,table,key),**kw))

    def cite(key,statement,timing,support,context=(),**kw):
        amend("claims",key,claim_text=statement,evidence_excerpt=None,evidence_paraphrase=statement,
              identity_match_assessment=statement,match_notes=statement,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context],**kw)

    for r in (6,8,11,13,18,19,20,24,26,27):
        name,_,_,identity,_,note,_=ROWS[r]
        slug=name.casefold().replace(" ","-")
        b=968 if r>=24 else 967
        precision="Civilian category recorded at Army intake; employer and work or enrollment dates unknown."
        amend("affiliations",f"{slug}-occupation-b{b}",identity_confidence=Q if r==27 else identity,
              relationship_type="unknown",employer_name_status=None,start_date=None,end_date=None,
              pre_oss_temporal_basis=OPEN,date_precision=precision,research_notes=note)
        cite(f"occupation-{slug}{'-army' if b==967 else ''}-b{b}",note,precision,("army","codes"),("tech",)+refs.get(r,()))
        id_key=f"identity-{slug}{'-army' if b==967 else ''}-b{b}"
        cite(id_key,note,"An intake comparison is not a civilian work history.",("index","army")+refs.get(r,()),("tech",),
             **(dict(claim_confidence="confirmed",publication_status="published") if r==13 else {}))
    cite("identity-svend-truelsen-b967",SVEND,"Danish employment and military liaison are separately documented.",
         ("index","lex","svend-board"),("svend-bib",))
    amend("affiliations","svend-truelsen-landbrugsraadet-b967",organization_key=P+"ag",end_date=None,
          date_precision="Secretary from 1936; wartime service overlapped; end date not assigned here.",research_notes=SVEND)
    cite("last-civilian-svend-truelsen-b967",SVEND,
         "The civilian and wartime roles overlapped. The evidence does not establish a payroll termination or OSS transfer.",("lex","svend-bib"),("svend-board",))
    amend("affiliations","svend-truelsen-intelligence-b967",organization_key=P+"dk",immediate_pre_oss=False,
          pre_oss_temporal_basis=EARLY,end_date=None,research_notes=SVEND)
    cite("immediate-svend-truelsen-intelligence-b967","The sources document Danish military intelligence work and later Allied liaison.",
         "This is an earlier documented role, not proof of an immediate transfer to OSS.",("lex","svend-board"),claim_type="other_pre_oss_affiliation")
    amend("affiliations","svend-truelsen-agriculture-ministry-b967",organization_key=P+"min",end_date=None,
          research_notes="Committee responsibility was distinct from the Council payroll and military liaison.")
    for key,org,kw in (
        ("ralph-truex-us-army","army-org",dict(end_date=None)),
        ("ralph-truex-usma","westpoint",dict()),
        ("shirly-trumps-us-army","army-org",dict(end_date=None)),
        ("shirly-trumps-louisiana-guard","la-guard",dict()),
        ("bernard-trygstad-navy","navy",dict(immediate_pre_oss=False,pre_oss_temporal_basis=OPEN)),
        ("frieda-tryon-unc","unc",dict(start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
            role_title="Named institutional affiliation; appointment type unknown",
            date_precision="Named in the 1948 assessment report; date and type of earlier affiliation are not established.",
            research_notes=ROWS[16][5])),
        ("robert-tryon-berkeley","uc",dict(end_date=None,research_notes=ROBERT)),
        ("ernest-tsikerdanos-82nd","airborne",dict(end_date=None)),
    ):
        amend("affiliations",key+"-b967",organization_key=P+org,**kw)
    cite("identity-nicholas-tryforos-b967",TRYFOROS,"The wartime order and earlier class roster are distinct from a same-name Pacific chronology.",
         ("index","tryforos","ocs"),("tryforos-other",))
    cite("affiliation-frieda-tryon-unc-b967",ROWS[16][5],"1948 staff book affiliation is not a dated payroll record.",("frieda",))
    cite("immediate-robert-tryon-berkeley-b967",ROBERT,"A documented wartime leave sequence, not a faculty termination date.",
         ("berkeley","nps-tryon"),("index",))
    cite("last-civilian-robert-tryon-berkeley-b967",ROBERT,"Berkeley faculty work precedes the wartime interruption.",
         ("berkeley","nps-tryon"))
    amend("affiliations","john-tsouderos-field-artillery-b968",organization_key=P+"field",end_date=None,research_notes=ROWS[28][5])
    amend("affiliations","john-tsouderos-waiter-b968",end_date=None,date_precision="Earlier work recalled; exact employer and end date unknown.")
    amend("affiliations","henry-tsurutani-manzanar-b968",organization_key=P+"legal",end_date=None,
          start_date=None,claim_confidence="high",publication_status="published",pre_oss_temporal_basis=EARLY,
          date_precision="Named in contemporary reports in 1942 and 1943; exact appointment and departure dates unknown.",
          research_notes=TSURUTANI)
    cite("identity-henry-tsurutani-b968",TSURUTANI,"The occupational sequence is separately supported; exact transfer date is not known.",
         ("index","manzanar","nps-manz"),("aya9","aya14","pacific"))
    cite("prewar-henry-tsurutani-manzanar-b968","Contemporary coverage names Henry J. Tsurutani as Director of Legal Aid at Manzanar.",
         "The documented assignment is earlier; the oral account describes later work before OSS.",
         ("manzanar","nps-manz"),("aya9","aya14"),claim_confidence="high",publication_status="published")
    amend("affiliations","henry-tsurutani-attorney-b968",end_date=None,date_precision="Earlier Los Angeles law practice; no named firm or dates established.")
    cite("prewar-henry-tsurutani-attorney-b968","The Pacific Citizen identifies Tsurutani's earlier Los Angeles law practice.",
         "The newspaper does not name a firm or verify self-employment.",("pacific",),("manzanar",))
    for r,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        _,_,_,_,status,note,_=ROWS[r]
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if r in {4,5,7,12,13,14,16,22,27,28,29} else priority
        if r in variants:
            u["replace_name_variants"]=True
        a.update(key=f"{P}attempt-{PAGE}-{r}",query_variant_type="box787_documentary_review",
                 query_text=f'"{ROWS[r][0]}": Box 787 p. 474/{r}; earlier work, old findings and scoped Army or archival comparisons.',
                 rejection_reasons=note,candidate_sources_rejected=int(status in {ID,CON} or r in {4,9,14,16,22,23,27,28}))
        if r==4:
            batch["claims"].append(dict(key=P+"identity-jerry-truhlar",person_id=u["person_id"],claim_type="identity",
                claim_text=JERRY,evidence_paraphrase=JERRY,identity_match_assessment=JERRY,match_notes=JERRY,
                temporal_assessment="NBC studio apprenticeship before the Army draft; the precise OSS transfer is not dated.",
                source_quality=C,claim_confidence="high",publication_status="published",
                sources=[dict(source_key=P+k) for k in ("index","jerry-obit","nbc42","nbc43","nbc44")]+[
                    dict(source_key=P+"jerry-other",support_type="context_only")]))
    EvidenceBundle.model_validate(batch)
    verify_cohort(db,archive,box=BOX,location=LOCATION,printed={(PAGE,r):PrintedRow(v[0],v[1]) for r,v in ROWS.items()},
                  pinned=PIN,literal=HITS,padded_misses=frozenset(PAD),exact_misses=frozenset(MISS))
    return batch


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
