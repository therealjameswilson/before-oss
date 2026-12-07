"""Recheck Box 808 with separate job, military, identity and chronology evidence."""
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
from scripts.generate_batch1276_box527_recheck import ARCHIVE
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import AMB, CON, CON_STATUS, DONE, F, Q, coded, row
from scripts.generate_batch1536_box800_closeout import existing_from
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, DATE, LOCATION, P = 808, "2026-12-07", "230/86/42/06", "b1545-box808-"
OUT = ROOT / f"research/evidence-box808-closeout_batch-1545_{DATE}.json"
OLD = ("evidence-page485-voiles-to-von-meyerfeld-review_batch-989_2026-10-30.json",
       "evidence-page485-von-moltke-to-vournas-review_batch-990_2026-10-30.json",
       "evidence-page486-voyer-to-vydra-review_batch-991_2026-10-30.json")
EMP, EARLIER, TIME = "verified_employer_found", "documented_prewar_employer_found", "needs_temporal_review"

FRITSCH = ("The Ludwig Boltzmann Institute biography cites an October 1940 draft card naming the Interior Department. "
           "The Pacific Northwest archival exhibit documents his direction of a Bonneville Power film, which does not by itself "
           "establish a second appointment. The December 1943 Army name observation has no protected bridge to the OSS filing.")
HOFF = ("The protected December 1943 comparison has a different given name and surname spelling, not simply a missing "
        "initial. Do not adopt that Army identity or the architect’s biography merely because the given names are shared "
        "with the separately filed Von Moltke.")
MOLTKE = ("Two architectural histories identify Wilhelm Viggo von Moltke. The Philadelphia profile places him with Howe, "
          "Stonorov & Kahn in 1942, before U.S. Army service in 1943. Neither connects the exact initialized OSS filing to "
          "the architect, supplies an employment end date, or proves that no job intervened.")
RIPPER = ("The Georgia Museum of Art identifies Rudolf von Ripper as an artist and records a 1939 World's Fair project. "
          "It does not name his employer or document a contract. The official Army biographies place his Army "
          "and War Art Unit service before OSS recruitment. The padded field did not provide a match.")
BANK = ("Nicholas Vonneuman’s first-person curriculum vitae lists the Comptrollers Department of National City Bank of "
        "New York in 1937–42, then infantry and Army language training, then detached OSS service in 1943. The protected "
        "November 1942 Army record agrees. Keep the bank's historical name and the Army assignment in separate fields.")
STAD = ("The May 1942 Harvard Crimson reports Francis Skiddy von Stade Jr.'s resignation as assistant dean to enter "
        "wartime service. Its obituary specifies Naval Intelligence and reports earlier teaching at his former school and "
        "graduate study. The 1972 interview identifies St. Paul’s School as his prep school. No dated Naval Intelligence-to-OSS order was found.")
VOOR = ("The February 1942 protected-field observation does not agree with the printed Voorhees spelling. Two "
        "initialized-name literals carry different dates and occupational codes, and neither is independently tied "
        "to this filing. Retain the spelling discrepancy without adopting any of those civilian categories.")
VOSKUIL = ("The Illinois trustees appointed Robert J. Voskuil Assistant in Geography for ten months beginning September "
           "1940. CIA history places him in COI cartography after Pearl Harbor and traces the section into OSS. The university "
           "appointment is documented earlier employment; no source rules out another civilian appointment in the gap.")
VOT = ("The obituary expands the unusual printed name to Taras Alexander Votichenko, and Princeton corroborates "
       "the 1940 degree and wartime Navy service. Both retrospectives describe OSS work as after the war, without "
       "dated orders to reconcile that wording with the agency’s 1945 dissolution. Do not assert the French "
       "military-government posting as the immediate OSS predecessor.")
VOUG = ("The Confracourt history dates Claude Vougnon’s participation in founding Maquis C-134 to April 1944 and "
        "independently corroborates his Resistance role. A published account identifies Lt. Claude Vougnon with an OSS "
        "mission photograph. Keep the possible Allied identity visibly qualified; cooperation does not prove an individual "
        "OSS transfer or American enlistment.")
VOUR = ("Federal litigation names George C. Vournas as counsel; his obituary describes a long private practice of "
        "international law and explicitly states the Army assigned him to OSS. AHEPA's history corroborates his Army role and "
        "civic leadership. The practice is not a named firm, and the exact cessation date and initial unit are unstated.")
VOYER = ("The Ordre de la Libération dates Voyer’s Free French enlistment to July 1940 and his entry into its "
         "intelligence services to August 1941. It identifies a BCRA radio role from October 1942 and records later "
         "participation in the joint program, which the U.S. Army history independently corroborates. This is "
         "an Allied-affiliation pathway, not a U.S. civilian employer or proof that he transferred out of French service.")

ROWS = {
    (485,19):row("Gunther Von Fritsch",FRITSCH,"Find the signed OSS recruitment record and the original Interior or BPA appointment before upgrading either link.",prior=Q),
    (485,20):row("Gerhard E Von Glahn","The protected comparison missed. The similar Gerhard von Glahn international-law career does not supply a matching initial, wartime identity link or dated work for the indexed filing.","Recover the signed full name and verify the original protected field.",status=ID),
    (485,21):row("Gert Hans Von Gontard","Contemporary reports support a name and alias lead and report an Army induction in 1944. Family affiliation does not establish an employer; no independent bridge to the OSS filing was verified.","Compare the signed full name and alias with original induction and work history."),
    (485,22):row("Wilhelm-Viggo E.F. Von Hoffmanst",HOFF,"Compare the two original jackets and the original Army field; the published index clipping is not a name correction.",prior=CON,old=CON_STATUS),
    (485,23):row("Herman W Von Meyerfeld","Herman and Hermann spelling leads did not establish a signed wartime identity or a dated workplace for this unnumbered filing.","Obtain a signed full name and second contemporary identifier."),
    (485,24):row("Wilhelm-Viggo E.F. Von Moltke",MOLTKE,"Compare the signed jacket to the Philadelphia firm and Army records; do not adopt the adjacent conflicting field.",prior=Q,old=EARLIER),
    (485,25):row("Robert A Von Neuman","Same-surname and variant leads do not independently identify this filing. There is no basis to inherit either Nicholas A Vonneuman’s bank history or John von Neumann’s academic career.","Recover the signed identity and independently dated work record."),
    (485,26):row("Rudolph C Von Ripper",RIPPER,"Seek a signed 1939 art commission or dated employer and the exact transfer order.",prior=H,old=DONE),
    (485,27):row("Walter Von Schuschn","The clipped surname leads to several longer spellings. No expanded surname or related work was shown to belong to this filing.","Check the signed original spelling, wartime unit and dated work.",prior=AMB,status=ID),
    (485,28):row("Franz Von Seidler","Exact and alternative spellings did not link the unnumbered filing to a reliable dated earlier appointment; later Seidler biographies do not resolve it.","Locate the original signed spelling and a wartime-to-civilian bridge."),
    (485,31):row("John G Vonetes","The padded comparison missed; the February 1942 exact-name lead does not match the protected field or provide an independently supported occupational identity.","Review the original field and corroborate rank, earlier job or service dates.",status=ID),
    (485,32):row("Nicholas A Vonneuman",BANK,"Keep the historical bank name and separate Army pathway; use the jacket to refine the service transition date.",prior=F,old=EMP),
    (485,33):row("Francis S Vonstade",STAD,"Seek the Naval Intelligence orders and signed OSS entry; verify the former school’s faculty roll and exact teaching dates.",prior=H,old=EMP),
    (485,34):row("James A Voorhees",VOOR,"Compare the signed index jacket, original Army spelling, and two corroborating identifiers before adopting any card’s occupation.",prior=H,identity=CON,status=CON_STATUS),
    (485,35):row("John S Voorhees","The John S and John Voorhees leads did not identify this filing with two corroborating identifiers. James A’s conflicting material does not apply.","Find signed middle name, unit or original field and date the earlier role.",status=ID),
    (485,37):row("Henri G.W. Vorbroker","The unusual initials and seaman rating do not establish a nationality, branch assignment or named prior employer. Dutch and German spelling leads remain unlinked.","Verify original surname, expanded initials, navy and dated civilian work."),
    (485,38):coded("Donald W Vose","The protected July 1942 card records actors and actresses, not a named producer, venue or contract.","Confirm the named employer or production and first wartime assignment."),
    (485,39):row("Robert J Voskuil",VOSKUIL,"Find a staff roster, payroll or dated appointment covering the gap before COI.",prior=F,old=EMP),
    (485,40):row("Raymond G Vosper","The concordant October 1945 Army intake follows OSS dissolution; its recorded civilian category does not establish earlier work.","Locate genuine wartime orders and the earlier signed work chronology.",prior=H),
    (485,41):row("T.Alexander Votichenko",VOT,"Find Navy posting dates and a contemporary personnel or successor-agency order separating OSS from postwar intelligence service.",prior=H,status=TIME),
    (485,42):coded("Mario J Votinelli","The protected August 1942 card records a semiskilled furniture-manufacturing category, not a named furniture maker.","Seek the signed job statement and unit assignment before OSS."),
    (485,43):row("Claude Vougnon",VOUG,"Link the signed French and OSS records and verify the dated liaison appointment.",prior=Q),
    (485,44):coded("Steve Voulgarakis","The protected March 1942 card records sales clerks; the wartime roster and memorial substantiate service, not a named retail employer.","Seek employer or directory evidence; keep the separately indexed Adam Voulgaris distinct."),
    (485,45):row("Adam Voulgaris","The February 1943 literal records a student category for a name candidate. Without an independent identity bridge it identifies neither this filing's school nor an employer.","Find the signed full name and match two independently dated identifiers.",status=ID),
    (485,46):row("George C Vournas",VOUR,"Seek firm or sole-practice documentation and the Army appointment or signed work history.",prior=H,old=EMP),
    (486,1):row("Jacques Voyer",VOYER,"Seek earlier schooling or employment and the individual joint assignment order.",prior=H,old=DONE),
    (486,2):row("Sylvia F Voyles","Initialized and spelling-variant searches did not establish a wartime-to-civilian identity bridge. Alice Voiles and other Sylvia Voyles results cannot supply a job for this filing.","Recover the full signed name and a dated hiring or work record."),
}

PINS = {(485,r):(match,day,code,ENTRY) for r,match,day,code in (
    (22,"name_conflict","1943-12-15","116"),(32,"name_agrees","1942-11-12","001"),
    (34,"name_conflict","1942-02-23","999"),(38,"name_agrees","1942-07-01","002"),
    (40,"name_agrees","1945-10-16","125"),(42,"name_agrees","1942-08-27","636"),
    (44,"name_agrees","1942-03-26","170"))}
LITERAL = {(485,r):2 if r==34 else 1 for r in (19,31,32,34,38,40,42,44,45)}
EXACT, PADDED = frozenset({(485,20)}), frozenset({(485,26),(485,31)})
FIELDS = {(485,37):("SX2/c",""),(485,39):("Lt. (jg)","USNR"),(485,43):("1st Lt.",""),
          (485,46):("Major",""),(486,1):("Sous-Lt.","French")}


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify_cohort(db,archive,box=BOX,location=LOCATION,
                  printed={pos:PrintedRow(v[0],v[1],*FIELDS.get(pos,("",""))) for pos,v in ROWS.items()},
                  pinned=PINS,literal=LITERAL,exact_misses=EXACT,padded_misses=PADDED,
                  spelling_checks={(485,34):("VOORHES","JAMES","A")})
    old=[load_old(n) for n in OLD]
    idx,army,tech,codes=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=485",locator="Box 808, printed pp. 485–486; protected fields withheld."),
          dict(army,key=P+"army",locator="Pinned Box 808 protected fields and independently keyed literal-name leads."),
          dict(tech,key=P+"tech",locator="Layout and entry-date fields; intake is not a civilian employment interval."),
          dict(codes,key=P+"codes",locator="Historical Army occupational categories, not workplaces.")]
    inherited=(("fritsch","lbg-gunther-von-fritsch-b989"),("moltke","pab-wilhelm-viggo-von-moltke-b990"),
               ("ripper","dvids-rudolf-von-ripper-b990"),("army-ripper","army-rudolf-von-ripper-b990"),
               ("bank","nicholas-vonneuman-cv-b990"),("dean","harvard-crimson-von-stade-1942-b990"),
               ("harvard-obit","harvard-crimson-von-stade-1995-b990"),("coi","cia-mapmakers-voskuil-b990"),
               ("illinois","uiuc-voskuil-1940-b990"),("princeton","princeton-votichenko-b990"),
               ("vournas","washington-post-vournas-b990"),("ahepa","ahepa-vournas-b990"),
               ("court","court-vournas-1940-b990"),("arsof","arsof-voyer-b991"),("leves","leves-voyer-b991"),
               ("sales-service","oss-operational-groups-voulgarakis-b990"))
    for k,prior in inherited:
        docs.append(dict(prior_item(old,"sources",prior),key=P+k))
    for k,url,title,author,publisher,date,locator,q in (
        ("film","https://woodyguthrieinthepacificnw.omeka.net/the-story","Roll On, Columbia: The History",None,
         "Woody Guthrie in the Pacific Northwest Archives",None,"Project history; documentary director credit, not a hiring record.",B),
        ("architect","https://www.transatlanticperspectives.org/entries/wilhelm-viggo-von-moltke/","Wilhelm Viggo von Moltke",None,
         "Transatlantic Perspectives",None,"Professional biography and wartime chronology; no direct OSS linkage.",C),
        ("museum","https://georgiamuseum.org/online-exhibitions/recognizing-artist-soldiers-in-the-permanent-collection/",
         "Recognizing Artist Soldiers in the Permanent Collection",None,"Georgia Museum of Art",None,
         "Rudolf von Ripper biographical entry; 1939 mural work, separate from wartime Army art.",B),
        ("school","https://www.thecrimson.com/article/1972/9/1/f-skiddy-von-stade-pbybou-might/","F. Skiddy von Stade",None,
         "The Harvard Crimson","1972-09-01","Interview identifies St. Paul’s School in Concord before Harvard graduation.",C),
        ("navy-obit","https://www.legacy.com/us/obituaries/azcentral/name/taras-votichenko-obituary?id=21875655",
         "Taras Alexander Votichenko obituary",None,"The Arizona Republic", "2011-01",
         "Obituary text gives full name, Princeton graduation and Navy service; the OSS dating is uncorroborated.",C),
        ("confracourt","https://mairie-confracourt.fr/wp-content/uploads/sites/679/2018/02/Les-fr%C3%A8res-Doillon.pdf#page=2",
         "Les frères Doillon",None,"Commune de Confracourt",None,"PDF image 2; April 1944 founding of the Resistance group that became C-134.",B),
        ("vougnon-photo","https://jblilleywriting.com/chapter-7-the-liberation-of-confracourt/","The Liberation of Confracourt",
         "Jeffrey Lilley","Jeffrey Lilley Writing",None,"Historical account; caption identifies Lieutenant Claude Vougnon and OSS mission personnel.",C),
        ("ordre","https://www.ordredelaliberation.fr/fr/compagnons/jacques-voyer","Jacques Voyer",None,
         "Ordre de la Libération",None,"Biographie: Force française libre, August 1941 intelligence entry, October 1942 BCRA role and Sussex participation.",A),
        ("gontard","https://content.time.com/time/subscriber/article/0%2C33009%2C885612%2C00.html","People, Aug. 28, 1944",None,
         "Time","1944-08-28","Induction notice for Gert Hans von Gontard, without a bridge to the OSS filing.",C),
    ):
        docs.append(source(P+k,url,title,author,publisher,date,locator,q))
    orgs=[existing_from(db,old,k) for k in (
        "us-department-interior-b989","howe-stonorov-kahn-b990","us-army-b990","national-city-bank-new-york-b990",
        "office-naval-intelligence-b990","harvard-college-b990","coi-cartography-section-b990","university-illinois-b990",
        "us-navy-b990","princeton-university-b990","maquis-c134-b990","free-french-b991","bcra-b991")]
    refs={(485,19):("fritsch","film"),(485,21):("gontard",),(485,24):("moltke","architect"),
          (485,26):("ripper","army-ripper","museum"),(485,32):("bank",),(485,33):("dean","harvard-obit","school"),
          (485,39):("coi","illinois"),(485,41):("princeton","navy-obit"),(485,43):("confracourt","vougnon-photo"),
          (485,44):("sales-service",),(485,46):("vournas","ahepa","court"),(486,1):("ordre","arsof","leves")}
    scope=set(PINS)|EXACT|PADDED|LITERAL.keys()
    additions={
        (485,26):[result(None,"New York World's Fair","Mural artist","professional_affiliation","high",B,
                        "Museum documents a 1939 fair project.",EARLY,
                        "The Georgia Museum of Art records Rudolf von Ripper's mural work for the 1939 New York World's Fair.",
                        "The source gives a project credit, not an employer, paid contract, or final civilian assignment.",
                        ("museum",),("ripper",),location=("New York","New York","United States"))],
        (485,33):[result(None,"St. Paul’s School (Concord, New Hampshire)","Teacher","employment","medium",C,
                        "One year after the 1938 Harvard graduation according to the obituary; precise school dates unverified.",EARLY,
                        "The obituary reports a year of teaching at his former high school. The earlier interview identifies the school as St. Paul's in Concord.",
                        "School name corroborated across two accounts; an original faculty roster or contract was not reviewed.",
                        ("harvard-obit","school"),field="named",location=("Concord","New Hampshire","United States"))],
    }
    batch=None
    for page in (485,486):
        cases={r:(v[0],BOX,v[2],2 if (pg,r) in {(485,20),(485,22),(486,1),(486,2)} else 1,v[3],v[4],
                  ["Taras Alexander Votichenko","Taras A. Votichenko"] if (pg,r)==(485,41) else None,v[5],v[6],
                  (("army","tech","codes") if (pg,r) in scope else ())+refs.get((pg,r),()),additions.get((pg,r),[]))
               for (pg,r),v in ROWS.items() if pg==page}
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                      reviewer="Before OSS: Box 808 historical employers, Navy and Allied service, and temporal conflicts")
        if batch is None:
            batch=part
        else:
            for field in ("affiliations","claims","person_updates","research_attempts"):
                batch[field].extend(part[field])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,match,timing,support,context=(),**fields):
        citations=[dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context]
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=match,match_notes=match,temporal_assessment=timing,sources=citations,**fields)

    amend("affiliations","gunther-von-fritsch-interior-b989",start_date=None,research_notes=FRITSCH)
    revise("earlier-gunther-von-fritsch-interior-b989","The institutional biography reports an October 1940 Interior Department work record for the filmmaker.",
           FRITSCH,"The October 1940 evidence does not establish the employment interval or OSS handoff.",("fritsch",),("film",))
    revise("identity-conflict-wilhelm-viggo-von-hoffmanst-b989",HOFF,HOFF,
           "The protected Army observation does not date the indexed person's work.",("index","army"),("tech","moltke"))
    amend("affiliations","moltke-howe-stonorov-kahn-b990",end_date=None,last_civilian_pre_service=False,
          pre_oss_temporal_basis=EARLY,research_notes=MOLTKE,
          date_precision="The Philadelphia biography places the architect at this firm in 1942; exact start and end are unstated.")
    revise("claim-moltke-howe-stonorov-kahn-b990","The Philadelphia architecture profile places the architect with Howe, Stonorov & Kahn in 1942.",
           MOLTKE,"Earlier work for the candidate; the end date and final civilian workplace are not established.",("moltke",),
           ("architect",),claim_type="other_pre_oss_affiliation")
    amend("affiliations","ripper-us-army-b990",role_title="U.S. Army soldier and War Art Unit artist",research_notes=RIPPER)
    revise("claim-ripper-us-army-b990","Official sources describe Rudolf von Ripper's wartime Army service, including the War Art Unit, before OSS recruitment.",
           RIPPER,"Army service began in 1942; exact effective transfer date unknown.",("ripper","army-ripper"),("museum",))
    amend("affiliations","vonneuman-national-city-b990",employer_name_status="named",research_notes=BANK)
    amend("affiliations","vonneuman-us-army-b990",research_notes=BANK)
    revise("claim-vonneuman-national-city-b990","Vonneuman's curriculum vitae gives his 1937–42 bank auditor role before Army service.",
           BANK,"The author gives years, not the exact last day of employment.",("bank",),("army",))
    revise("claim-vonneuman-us-army-b990","Vonneuman describes Army infantry and language training before detached OSS service in 1943.",
           BANK,"Army entry is corroborated; the exact transfer date is unknown.",("bank","army"),("tech",))
    amend("affiliations","von-stade-harvard-b990",employer_name_status="named",pre_oss_temporal_basis=EARLY,
          date_precision="Assistant dean from 1940; departure for service reported May 1, 1942.",research_notes=STAD)
    revise("claim-von-stade-harvard-b990","The Crimson reported that Francis Skiddy von Stade Jr. resigned as Harvard College assistant dean to enter service.",
           STAD,"Harvard immediately precedes military service, not a demonstrated direct OSS move.",("dean","harvard-obit"))
    revise("identity-james-a-voorhees-b990",VOOR,VOOR,
           "None of the three Army observations can establish the indexed person's civilian chronology.",("index","army"),
           ("tech",),claim_confidence="conflicting",publication_status="conflicting")
    amend("affiliations","voskuil-uiuc-b990",employer_name_status="named",last_civilian_pre_service=False,
          pre_oss_temporal_basis=EARLY,research_notes=VOSKUIL)
    revise("claim-voskuil-uiuc-b990","The University of Illinois trustees appointed Robert J. Voskuil as Assistant in Geography for ten months from September 1940.",
           VOSKUIL,"Earlier documented employment; the sources do not exclude a later civilian position before COI.",
           ("illinois",),("coi",),claim_type="other_pre_oss_affiliation")
    amend("affiliations","votichenko-us-navy-b990",start_date=None,end_date=None,immediate_pre_oss=False,
          pre_oss_temporal_basis=OPEN,date_precision="U.S. Navy service during World War II; individual accession and release dates unknown.",
          role_title="U.S. Navy lieutenant commander; military-government service",research_notes=VOT)
    revise("claim-votichenko-us-navy-b990","Princeton and the obituary describe Votichenko's wartime Navy service and military-government work in France.",
           VOT,"No reliable date fixes the sequence against the indexed OSS record.",("princeton","navy-obit"),
           claim_type="other_pre_oss_affiliation")
    revise("identity-raymond-g-vosper-b990",ROWS[(485,40)][5],ROWS[(485,40)][5],
           "October 1945 Army intake is not pre-OSS evidence.",("index","army"),("tech",))
    amend("affiliations","vougnon-maquis-c134-b990",immediate_pre_oss=False,pre_oss_temporal_basis=OPEN,
          date_precision="Formation reported in April 1944; no documented personal OSS transfer date.",research_notes=VOUG)
    revise("claim-vougnon-maquis-c134-b990","The Confracourt history names Claude Vougnon in the April 1944 founding of the group that became Maquis C-134.",
           VOUG,"Documented contemporary Resistance affiliation for the candidate, not an established predecessor assignment.",
           ("confracourt",),("vougnon-photo",),claim_type="other_pre_oss_affiliation")
    amend("affiliations","vournas-private-practice-b990",end_date=None,research_notes=VOUR,
          date_precision="Private practice spans pre-service years; 1940 counsel appearance is documented, but end date is unknown.")
    revise("claim-vournas-private-practice-b990","Federal litigation names Vournas as counsel; his obituary recounts his private international-law practice.",
           VOUR,"No firm, final day in practice or employment contract is independently documented.",("court","vournas"),("ahepa",))
    amend("affiliations","voyer-bcra-b991",start_date=None,end_date=None,research_notes=VOYER,
          role_title="Free French intelligence officer",date_precision="BCRA radio role by October 1942, preceding joint Allied program.")
    revise("bcra-jacques-voyer-b991","The Ordre de la Libération identifies Voyer with BCRA before the joint Allied program; Army history corroborates participation.",
           VOYER,"Prior French assignment is supported; a transfer out of French service is not documented.",("ordre","arsof"),("leves",))
    amend("affiliations","voyer-free-french-b991",research_notes=VOYER)
    revise("free-french-jacques-voyer-b991","The Ordre de la Libération and the Lèves history give Voyer's Free French enlistment on July 27, 1940.",
           VOYER,"Dated Allied military service; not civilian work.",("ordre","leves"))

    for r,stem,category in ((38,"donald-w-vose","actors and actresses"),
                           (42,"mario-j-votinelli","semiskilled occupations in manufacture of furniture, n.e.c."),
                           (44,"steve-voulgarakis","sales clerks")):
        note=ROWS[(485,r)][5]
        day=PINS[(485,r)][1]
        timing="The date is Army intake, not a civilian work interval, employer or OSS transfer date."
        amend("affiliations",f"{stem}-army-category-b990",start_date=None,end_date=None,relationship_type="unknown",
              employer_name_status=None,pre_oss_temporal_basis=OPEN,date_precision=timing,research_notes=note)
        revise(f"claim-{stem}-army-category-b990",f"The reviewed Army observation dated {day} records the category: {category}.",
               note,timing,("army","codes"),("tech",)+refs.get((485,r),()))

    for pos,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[pos]
        if status in {ARCHIVE,CON_STATUS,ID,TIME}:
            u["archival_review_priority"]="high"
        a.update(key=f"{P}attempt-{pos[0]}-{pos[1]}",query_variant_type="box808_documentary_review",
                 query_text=f'"{name}": Box 808 p. {pos[0]}/{pos[1]}; initialized variants, earlier work and wartime chronology.',
                 rejection_reasons=note,candidate_sources_rejected=int(status in {ID,CON_STATUS,TIME} or pos in {(485,21),(485,25),(485,40),(485,45)}))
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
