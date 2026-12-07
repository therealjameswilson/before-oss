"""Audit Box 804: distinct Vetlesen and Viertel filings, studio evidence and civilian roles."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import historical_entry_date_for_review
from oss_research.sources.army_name_leads import NameProbe,scan_name_leads_bounded
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import CON, CON_STATUS, DONE, F, Q, coded, row
from scripts.generate_batch1536_box800_closeout import existing_from
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, DATE, LOCATION, P = 804, "2026-12-07", "230/86/42/05", "b1540-box804-"
OUT = ROOT / f"research/evidence-box804-closeout_batch-1540_{DATE}.json"
OLD = ["evidence-page482-william-verback-to-frederick-vetlesen-review_batch-984_2026-10-31.json",
       "evidence-page483-george-vetlesen-to-peter-viezbicke-jr-review_batch-985_2026-10-30.json"]
EMPLOYER = "verified_employer_found"
FRED = ("The OSS award record identifies Cmdr. Frederick W. G. U. Vetlesen, USNR. Ian Herrington’s archival "
        "history names Lt. Commander F. W. G. Unger Vetlesen, and Norwegian and Columbia sources identify "
        "the same naval and Norwegian service context under Georg Unger Vetlesen. This connects Frederick's "
        "filing to the engineer while leaving the nearby George filing unresolved as a possible alternate. "
        "Columbia reports work in Britain, Canada and the United States without naming an early employer; "
        "its named shipping executive post is postwar.")
GEORGE = ("The first-name variant is plausible, but the George entry supplies no matching rank or protected "
          "field. The commander’s expanded initials are independently linked to the engineering biography "
          "under the separately printed Frederick entry. The George attribution remains qualified; no merge or "
          "additional verified employer is justified.")
ELIOT = ("The Bronxville account dates the senior Vestner's World War II Army entry to shortly after Pearl "
         "Harbor; NPS cites his June 1943 OSS correspondence. A First World War roster lists an exact "
         "initialized corporal, but a cross-era personnel record is needed before treating the postings "
         "as the same career. Later banking employment belongs to the son, not the indexed officer.")
RENE = ("Official CIA accounts identify Rene Veuve as Rene Joyeuse and distinguish Free French and Resistance "
        "service before joining OSS. The Mayo alumni notice reports a 1940 philosophy degree at Montpellier. "
        "The degree is education, not work there. The sources do not establish a paid civilian role or exact "
        "military accession and OSS transfer dates.")
VIC = ("A 1940 contemporary caption names Francis J. Vicovari in the American Volunteer Ambulance Corps. "
       "Separate 1941 contemporary coverage identifies him as a British American Ambulance Corps leader. "
       "Both precede OSS, but the signed connection to the indexed filing and a named architecture employer "
       "have not been established.")
BERTHOLD = ("Institutional film history and a study citing the June 1927 Fox contract identify Berthold "
            "Viertel’s Fox Film Corporation work. AFI credits him as director on separate Fox and "
            "Gaumont-British productions. The film director’s connection to the OSS filing remains probable, "
            "not confirmed by the career sources. A wartime radio reference is not a dated OSS handoff.")
PETER = ("The Austrian institutional biography documents Warner Bros. work and Marine service before OSS. "
         "Dartmouth's 1940 contemporary review identifies him as a one-semester student and author; AFI "
         "credits his 1942 screenplay. The credit does not prove Universal payroll employment. The studio "
         "and program dates do not demonstrate that Warner Bros. was his last civilian employer.")
VIECELI = ("The exact distinctive name and Technical Sergeant context in an official wartime "
           "record corroborate the indexed Livio Vieceli. The unique dated Army name observation records "
           "draftsmen, not a named employer or dates for the work.")

ROWS = {
    (482,41):row("Erik J Vesely","Exact, accented and East European spelling searches yielded no signed wartime bridge to a dated earlier role.","Recover signed spelling, complete name and dated work records."),
    (482,42):coded("John W Vest","The protected August 1942 card records textile manufacturing. A January 1942 same-name literal reports a different occupation and is not merged. Neither names this person's employer.","Find signed pre-service work and confirm textile plant and first posting."),
    (482,43):coded("James O Vestal","The protected February 1942 Army card records cooks except private family; it does not identify an establishment or period of work.","Seek original work history and dated transfer to OSS."),
    (482,44):row("Carolyn B Vester","Later Carolyn Vester legal and obituary references do not identify this wartime filing or a dated earlier position.","Find the full signed name and corroborate a contemporaneous appointment."),
    (482,45):row("Eliot N Vestner",ELIOT,"Compare signed First World War and 1941–43 orders and any dated civilian work statement; keep the two generations distinct.",prior=H,old=DONE),
    (482,46):row("Frederick Vetlesen",FRED,"Check original naval commission and earlier employment contracts; compare the George jacket without merging.",prior=F,status=DONE),
    (483,1):row("George Vetlesen",GEORGE,"Obtain signed Box 804 jackets to decide whether George is a separate person or a duplicate filing.",prior=Q,old=OCC,status=ID),
    (483,2):row("Lucienne Vetois","A French civil-record namesake and an earlier contemporary mention do not independently identify this OSS filing or a workplace.","Check signed spelling and begin with French and Allied personnel records, not a civil namesake."),
    (483,3):coded("Earl F Vetter","The protected October 1942 card records dyers; the occupation does not identify a mill, product, employer or employment interval.","Request original pre-service work and wartime appointment records."),
    (483,4):row("Ethel M Vetter","Initialized and variant surname searches did not establish an independently identified name and wartime or prewar employment connection.","Seek signed identity and previous work statement."),
    (483,5):row("Rene Veuve",RENE,"Seek matriculation and signed service records to determine attendance and assignment dates independently.",prior=H,old=DONE),
    (483,6):row("Joseph L Vezina","The comparison-only padded card agrees in name but dates to March 1946, after OSS ended. It cannot establish a pre-OSS workplace or a signed identity bridge.","Check original protected field and earlier records; do not adopt the postwar candidate's occupation.",status=ID),
    (483,7):row("Normand H Vezina","Accented and English-language name searches do not independently connect this filing to one of the Canadian or U.S. namesakes or date earlier work.","Find the full signed name and independently dated prior assignment."),
    (483,8):row("Pauline P Vezzani","A wartime marriage lead gives a possible earlier surname, not an employer. It does not independently identify this OSS filing.","Compare original signature and a contemporaneous employment record; do not infer an appointment from a wedding location.",status=ID),
    (483,9):row("Joseph L Vicilante","Vigilante spelling variants and the exact initialized name supplied no signed identity or usable earlier-work link.","Check the indexed spelling against original wartime paperwork."),
    (483,10):row("Harold M Vick","The padded field missed; a November 1942 exact initialized Army literal lacks a protected or signed connection. It is not a civilian job match.","Compare original source field type and individual work history.",status=ID),
    (483,11):row("Billy D Vickers","A November 1940 Army literal lacks a signed bridge; expanded given-name and initial queries did not identify an earlier workplace.","Find signed military identifiers and dated earlier work before adopting the literal.",status=ID),
    (483,12):row("Francis J Vicovari",VIC,"Confirm the original OSS accession and recover a contemporaneous architecture directory or employment record.",prior=Q,old=DONE),
    (483,13):row("Mary M Victory","The initialized name has no corroborating wartime or earlier employment record in the accessible sources reviewed.","Obtain the signed full name and a dated appointment."),
    (483,14):row("Felix G Vidal","The printed S/Lt and French note narrow the original archival target. Accented and compound name queries did not identify an independently linked earlier unit or job.","Compare signed French orders; do not borrow the separate Trinidad Vidal filing."),
    (483,15):coded("Trinidad B Vidal","The protected May 1943 card records miners and mining-machine operators, not a particular mine, owner or employment date.","Find a signed work statement and first assignment."),
    (483,16):coded("Livio Vieceli",VIECELI,"Find a signed employer statement and first Army assignment."),
    (483,17):row("Edward C Viegel","The field is shared with Edward C Veigel in Box 802, and the Army card agrees only with Veigel. The student category does not identify this filing, prove a merge or supply a school.","Compare both signed jackets, original fields and education records without transferring the other row's claim.",prior=CON,old=CON_STATUS),
    (483,18):row("Berthold Viertel",BERTHOLD,"Obtain the signed OSS jacket and Fox contract, and check the original wartime radio appointment; do not assume it was OSS.",prior=Q,old=OCC,status="documented_prewar_employer_found"),
    (483,19):row("Peter Viertel",PETER,"Seek studio contract dates and original Marine-to-OSS orders before naming the last civilian employer.",prior=H,old=EMPLOYER),
}
PINS = {(p,r):(match,date,code,ENTRY) for p,r,match,date,code in (
    (482,42,"name_agrees","1942-08-11","419"),(482,43,"name_agrees","1942-02-03","226"),
    (483,3,"name_agrees","1942-10-07","718"),(483,6,"name_agrees","1946-03-18","324"),
    (483,15,"name_agrees","1943-05-17","721"),(483,17,"name_conflict","1943-02-11","992"),
)}
LITERALS={(482,42):2,(482,43):1,**{(483,r):1 for r in (3,6,10,11,15,16)}}
FIELDS={(482,46):("Cmdr",""),(483,5):("S/Lt","French"),(483,14):("S/Lt","French"),
        (483,16):("T/Sgt",""),(483,19):("2nd Lt","")}


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    old=[load_old(f) for f in OLD]
    idx,army,tech,codes=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=483",archival_identifier="RG 226, Entry A1-224, Box 804",
               locator="Printed p. 482 rows 41–46 and p. 483 rows 1–19; protected fields withheld."),
          dict(army,key=P+"army",locator="Box 804 protected-field comparison and bounded name observations."),
          dict(tech,key=P+"tech",locator="Recorded Army entries are not dates of civilian jobs."),
          dict(codes,key=P+"codes",locator="Civilian occupation categories, not named employers.")]
    for k,key in (
        ("columbia","columbia-vetlesen-b984"),("snl","snl-georg-vetlesen-b985"),("award","nara-vetlesen-award-b984"),
        ("nps-vesting","nps-eliot-vestner-b984"),("vic-newyorker","new-yorker-vicovari-b985"),("vic-oregon","oregon-statesman-vicovari-b985"),
        ("vieceli","loc-vieceli-dostler-b985"),("onb","onb-berthold-viertel-b985"),
        ("peter-nps","nps-peter-viertel-b985"),("military-peter","austrian-soldiers-peter-viertel-b985"),
    ):
        docs.append(dict(prior_item(old,"sources",key),key=P+k))
    for k,url,title,creator,repo,dated,loc,q in (
        ("herrington","https://www.bloomsbury.com/us/special-operations-in-norway-9781786735645/",
         "Special Operations in Norway: SOE and Resistance in World War II","Ian Herrington","Bloomsbury Academic","2019",
         "Chapter 5, pp. 112–113 and note 133: expanded F. W. G. Unger Vetlesen name and military context.",C),
        ("bronx","https://villageofbronxville.gov/DocumentCenter/View/238/Bronxvilles-World-War-II-PDF#page=38",
         "Bronxville’s World War II: Eliot N. Vestner, Sr. and Eliot N. Vestner, Jr.",None,"Village of Bronxville",None,
         "PDF image 38: relative 1941 Army entry date for the senior Vestner, no civilian employer.",B),
        ("roster1917","https://museum.dmna.ny.gov/application/files/9715/5579/8068/165thInf_Roster.pdf#page=46",
         "Roster of the Rainbow Division (Forty-Second)",None,"New York State Military Museum",None,
         "PDF image 46: Eliot N. Vestner, corporal, 165th Regiment; qualified cross-era lead.",A),
        ("amherst","https://www.amherst.edu/news/magazine/in_memory/1957/eliotvestner","Eliot N. Vestner Jr. ’57",None,
         "Amherst College",None,"Memorial distinguishes the later banker from his father.",B),
        ("cia-veuve","https://www.cia.gov/stories/story/remembering-an-oss-hero-laid-to-rest-at-arlington-national-cemetery/",
         "Remembering an OSS Hero Laid to Rest at Arlington National Cemetery","Central Intelligence Agency","Central Intelligence Agency",None,
         "Biographical section names Rene Veuve and the later Joyeuse name and confirms Free French Forces and OSS affiliation.",A),
        ("mayo","https://alumniassociation.mayo.edu/obituaries/rene-joyeuse-m-d-s-1961/","Rene Joyeuse, M.D. alumni notice",None,
         "Mayo Clinic Alumni Association",None,"Education paragraph records a 1940 University of Montpellier philosophy degree.",B),
        ("vic-daily","https://dai.mun.ca/PDFs/dailynews/DailyNews19400403.pdf#page=11","Off to Drive Ambulances For France",
         None,"The Daily News (St. John’s), Memorial University of Newfoundland digital archives","1940-04-03",
         "Printed p. 11: photograph caption names Francis J. Vicovari and the American Volunteer Ambulance Corps.",C),
        ("fox-study","https://doi.org/10.2979/fih.2023.a911559","Frozen Justice: Murnau in Alaska","Janet Bergstrom",
         "Film History: An International Journal","2023","Vol. 35 no. 1, pp. 128–144; note 23 cites the original June 18, 1927 Fox legal file.",C),
        ("fox-film","https://catalog.afi.com/Film/11154-THE-ONE-WOMAN-IDEA","The One Woman Idea (1929)",None,"AFI Catalog",None,
         "Director and production entries: Berthold Viertel and Fox Film Corp.",B),
        ("vienna","https://services.phaidra.univie.ac.at/api/object/o%3A1617814/get#page=6",
         "Sundays at Salka’s: Salka Viertel’s Los Angeles Salon as a Space of (Music-)Cultural Translation",None,
         "University of Vienna PHAIDRA repository",None,"PDF image 6: Fox offered Berthold work as screenwriter and film director.",C),
        ("little-friend","https://catalog.afi.com/Film/8673-LITTLE-FRIEND","Little Friend (1934)",None,"AFI Catalog",None,
         "Director and production entries; Gaumont-British Picture Corp. credit does not establish payroll.",B),
        ("prager","https://austria-forum.org/web-books/bertholdviertel00de2018isds",
         "Berthold Viertel: Eine Biografie der Wiener Moderne","Katharina Prager","Böhlau / Austria-Forum open edition","2018",
         "Chronology and discussion of wartime broadcasting. Agency and effective dates need comparison with original records.",C),
        ("dartmouth","https://archive.dartmouthalumnimagazine.com/article/1940/11/1/the-canyon","The Canyon",
         None,"Dartmouth Alumni Magazine","1940-11","Contemporary review states one semester of Dartmouth attendance and names the publisher.",C),
        ("afi-peter","https://catalog.afi.com/Film/27445-SABOTEUR?cxt=filmography","Saboteur (1942)",None,"AFI Catalog",None,
         "Film writing credits and production history; screenplay acquisition does not establish Universal payroll for Viertel.",B),
        ("ransom","https://research.hrc.utexas.edu/fasearch/findingaid.cfm?eadid=00671&showrequest=0",
         "David O. Selznick: An Inventory of His Papers at the Harry Ransom Center",None,"Harry Ransom Center",None,
         "Viertel, Peter, name reference for original correspondence; not an inspected hiring contract.",A),
    ):
        docs.append(source(P+k,url,title,creator,repo,dated,loc,q))
    orgs=[existing_from(db,old,k) for k in ("us-army-b984","british-american-ambulance-corps-b985","warner-bros-b985","us-marine-corps-b985")]
    orgs.extend(existing_org(db,P+k,oid) for k,oid in (
        ("avac","1c73d991-fff1-5478-87a8-80e56e16addf"),("montpellier","c5596378-0f0e-5db2-8f0a-14ad63c194df"),
        ("navy","3960fa8e-a551-56cf-8305-b2b9e4961b9d"),("dartmouth-org","876621b2-b018-55a7-800e-242fe98b2deb"),
        ("gaumont","b168fff5-cbfb-549c-aa68-15d7a47314ef")))
    for k,name,kind,sector,city,region,country,note in (
        ("fox","Fox Film Corporation","motion picture studio","journalism_and_media",None,None,"United States",
         "Period contracting company; 20th Century-Fox is not substituted for this earlier entity."),
        ("imperial","Imperial Institute of London","educational institution","academia_and_research","London",None,"United Kingdom",
         "Institution as named in the Columbia biography; exact historical corporate identity and successor not inferred."),
    ):
        orgs.append(dict(key=P+k,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
                         city=city,state_or_region=region,country=country,normalization_notes=note))
    # The older key references the canonical Army organization; additions need their own bundle-local alias.
    orgs.append(dict(existing_from(db,old,"us-army-b984"),key=P+"army-org"))
    adds={
        (482,45):[result("army-org","165th Regiment, 42nd Division","Corporal (qualified First World War match)","military_assignment","medium",A,
                         "Named in First World War roster; no exact enlistment or separation date.",EARLY,
                         "The Rainbow Division roster names Eliot N. Vestner as a corporal of the 165th Regiment.",
                         "Uncommon exact name; additional signs linking the First and Second World War records are still needed.",("roster1917",),("bronx","nps-vesting"))],
        (482,46):[
            result("imperial","Imperial Institute of London","Naval architecture and mechanical engineering student","student","high",B,
                   "Before moving to Canada in 1913; attendance years unstated.",EARLY,
                   "Columbia records Vetlesen’s study of naval architecture and mechanical engineering in London.",
                   "Education, not a teaching or other paid appointment; exact institution historically as named in the source.",
                   ("columbia",),("herrington","award"),location=("London",None,"United Kingdom")),
            result(None,None,"Shipbuilding work (British firm unreported)","employment","high",B,
                   "Before moving to Canada in 1913; specific dates not stated.",EARLY,
                   "Columbia records work with a British shipbuilding firm but does not name it.",
                   "No specific shipyard, formal job title or last employment date established.",("columbia",),("herrington",),
                   location=(None,None,"United Kingdom"),field="unnamed"),
            result(None,None,"Miner (Canadian employer unreported)","employment","high",B,
                   "After relocation in 1913 and before U.S. arrival in 1916; exact work interval unknown.",EARLY,
                   "Columbia identifies Vetlesen’s work as a miner during his stay in Canada.",
                   "No identified mine, firm or payroll date; not a named employer.",("columbia",),("herrington",),
                   location=(None,None,"Canada"),field="unnamed"),
            result(None,None,"U.S. shipbuilding work (employer unreported)","employment","high",B,
                   "After U.S. arrival in 1916 and before Navy service; individual employment dates unknown.",EARLY,
                   "Columbia reports a U.S. shipbuilding career before the wartime Navy commission.",
                   "The earlier U.S. shipbuilding employer is not named. Later shipping management is not substituted.",("columbia","snl"),("award",),
                   location=(None,None,"United States"),field="unnamed"),
            result("navy","United States Navy","Naval officer","military_assignment","high",B,
                   "Columbia reports Navy entry in 1943. The OSS-related appointment is documented by April 1944.",EARLY,
                   "Columbia reports a 1943 Navy commission; the wartime award record and archival history corroborate his naval and OSS service.",
                   "Exact commission date, previous individual station and transfer order are not known.",("columbia","award","herrington"),start="1943"),
        ],
        (483,5):[result("montpellier","University of Montpellier","Philosophy student (degree in 1940)","student","high",B,
                         "The alumni notice reports graduation in 1940; first attendance date unknown.",EARLY,
                         "The Mayo alumni notice records Rene Joyeuse’s philosophy degree from the University of Montpellier in 1940.",
                         "The CIA identifies this person's birth name as Rene Veuve and distinguishes subsequent wartime service.",
                         ("mayo","cia-veuve"),end="1940",location=("Montpellier",None,"France"))],
        (483,12):[result("avac","American Volunteer Ambulance Corps","Ambulance volunteer (qualified match)","volunteer","medium",C,
                          "Named in April 1940; the duration of the earlier placement is unstated.",EARLY,
                          "An April 1940 newspaper caption identifies Francis J. Vicovari as an American Volunteer Ambulance Corps member.",
                          "The dated organization is distinct from the British American Ambulance Corps leader role documented in 1941.",
                          ("vic-daily",),("vic-newyorker",))],
        (483,18):[result("gaumont","Gaumont-British Picture Corp.","Film director (production credit; qualified match)","professional_affiliation","medium",B,
                          "Credited on Little Friend, released in 1934; contract dates not verified.",EARLY,
                          "AFI credits Berthold Viertel as director of the 1934 Gaumont-British production Little Friend.",
                          "A production credit is not proof of payroll status or the identity of the indexed OSS filing.",
                          ("little-friend",),("onb",),location=(None,None,"United Kingdom"))],
        (483,19):[
            result("dartmouth-org","Dartmouth","College student","student","high",C,
                   "One semester, documented retrospectively in a November 1940 contemporary review.",EARLY,
                   "The Dartmouth Alumni Magazine reports that Viertel had attended Dartmouth for one semester.",
                   "Education, not a degree or employment; the review supplies no exact attendance dates.",
                   ("dartmouth","military-peter"),location=("Hanover","New Hampshire","United States")),
            result(None,None,"Screenplay co-writer — Saboteur (film credit)","professional_affiliation","high",B,
                   "Script sold in late 1941 and film released in 1942; writing and contract dates not fixed.",EARLY,
                   "AFI credits Peter Viertel as a screenplay co-writer on the 1942 film Saboteur.",
                   "The studio and contract history do not establish that Universal directly employed Viertel.",
                   ("afi-peter","peter-nps"),("ransom",)),
        ],
    }
    refs={(482,45):("bronx","roster1917","nps-vesting","amherst"),(482,46):("award","columbia","herrington","snl"),
          (483,1):("award","columbia","herrington","snl"),(483,5):("cia-veuve","mayo"),
          (483,12):("vic-daily","vic-newyorker","vic-oregon"),(483,16):("vieceli",),
          (483,18):("onb","fox-study","fox-film","vienna","little-friend","prager"),
          (483,19):("military-peter","peter-nps","afi-peter","dartmouth","ransom")}
    aliases={(482,46):["F. W. G. Unger Vetlesen","Georg Unger Vetlesen"],(483,5):["René Veuve","René Joyeuse"]}
    scope=set(PINS)|set(LITERALS)|{(483,10)}
    batch=None
    for page in (482,483):
        cases={r:(v[0],BOX,v[2],2 if (pg,r)==(483,5) else 1,v[3],v[4],aliases.get((pg,r)),v[5],v[6],
                  (("army","tech","codes") if (pg,r) in scope else ())+refs.get((pg,r),()),adds.get((pg,r),[]))
               for (pg,r),v in ROWS.items() if pg==page}
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                      reviewer="Before OSS: Box 804 documentary review, production credits and identity bridges")
        if batch is None:
            batch=part
        else:
            for k in ("affiliations","claims","person_updates","research_attempts"):
                batch[k].extend(part[k])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def cite(key,statement,match,timing,support,context=(),**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=match,match_notes=match,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context],**fields)

    for (pg,r),stem,suffix,date,category in (
        ((482,42),"john-w-vest",984,"1942-08-11","occupations in textile manufacture"),
        ((482,43),"james-o-vestal",984,"1942-02-03","cooks, except private family"),
        ((483,3),"earl-f-vetter",985,"1942-10-07","dyers"),
        ((483,15),"trinidad-b-vidal",985,"1943-05-17","miners and mining-machine operators"),
        ((483,16),"livio-vieceli",985,"1941-04-29","draftsmen"),
    ):
        timing="The dated Army card records a civilian category, not an employer, work interval, or OSS transfer."
        note=ROWS[(pg,r)][5]
        amend("affiliations",f"{stem}-occupation-b{suffix}-row{r}",start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
              relationship_type="unknown",employer_name_status=None,date_precision=timing,research_notes=note)
        cite(f"occupation-{stem}-b{suffix}-row{r}",f"The Army observation dated {date} records the civilian category: {category}.",
             note,timing,("army","codes"),("tech",))
        cite(f"identity-{stem}-army-b{suffix}-row{r}",note,note,timing,("index","army","vieceli") if r==16 else ("index","army"),("tech",))

    amend("affiliations","eliot-vestner-us-army-b984",start_date=None,end_date=None,
          date_precision="World War II entry reported in late December 1941; documented in OSS by June 1943.",research_notes=ELIOT)
    cite("immediate-eliot-vestner-army-b984","The town history reports Vestner's Army entry shortly after Pearl Harbor; NPS cites his June 1943 OSS correspondence.",
         ELIOT,"A probable branch-to-OSS sequence, not a precise effective date or identified immediate unit.",("bronx","nps-vesting"))
    cite("identity-eliot-n-vestner-b984",ELIOT,ELIOT,"The wartime record and town history identify the senior Vestner, not his son.",
         ("index","bronx","nps-vesting"),("amherst","roster1917"))
    cite("identity-frederick-vetlesen-b984",FRED,FRED,"The earlier jobs precede his 1943 Navy accession; no unobserved role is assumed.",
         ("index","award","herrington","snl","columbia"))
    cite("occupation-frederick-vetlesen-shipbuilder-b984","Columbia documents a long U.S. shipbuilding career before Vetlesen joined the Navy.",
         FRED,"The firm and dates are unreported; the named shipping executive position is postwar.",
         ("columbia","herrington","snl"),("award",),claim_confidence="high",publication_status="published")
    amend("affiliations","george-vetlesen-shipbuilding-b985",end_date=None,employer_name_status="unnamed",
          date_precision="A candidate earlier career, not independently identified for this filing.",research_notes=GEORGE)
    cite("occupation-george-vetlesen-shipbuilding-b985","Columbia's Georg Unger Vetlesen biography documents shipbuilding; this George filing is not independently identified.",
         GEORGE,"No pre-OSS job or chronology is established for this separate filing.",("columbia",),("snl","herrington","award"))
    cite("identity-george-georg-vetlesen-b985",GEORGE,GEORGE,"The candidate biography cannot supply dates for this specific filing.",
         ("index","columbia","herrington","award"))
    amend("affiliations","francis-vicovari-baac-b985",start_date="1941",end_date=None,date_precision="Documented in 1941; start and end days not stated.",research_notes=VIC)
    cite("other-pre-oss-francis-vicovari-baac-b985","Contemporary articles identify Francis J. Vicovari as a leader of a British American Ambulance Corps unit in 1941.",
         VIC,"The 1940 American Volunteer Ambulance Corps role is distinguished from 1941 leadership.",("vic-newyorker","vic-oregon"),("vic-daily",))
    cite("identity-francis-vicovari-b985",VIC,VIC,"Neither ambulance record is a direct OSS document.",("index","vic-daily","vic-newyorker","vic-oregon"))
    amend("affiliations","berthold-viertel-film-b985",organization_key=P+"fox",organization_name_as_found="Fox Film Corporation",
          role_title="Screenwriter and director (qualified identity)",start_date=None,end_date=None,employer_name_status="named",
          date_precision="Contract dated June 18, 1927 in the film history and credited as director by 1929; last contract day unverified.",
          research_notes=BERTHOLD)
    cite("occupation-berthold-viertel-film-b985","Film historian Janet Bergstrom cites a 1927 contract with Fox Film Corporation; AFI identifies Viertel as director of a 1929 Fox production.",
         BERTHOLD,"The early employment is documented for the director; the OSS-file match remains probable.",
         ("fox-study","fox-film","vienna"),("onb","prager"),claim_type="other_pre_oss_affiliation")
    cite("identity-berthold-viertel-b985",BERTHOLD,BERTHOLD,"A later wartime radio reference does not establish an OSS accession or preceding appointment.",
         ("index","fox-study","onb","prager"))
    amend("affiliations","peter-viertel-warner-b985",last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,end_date=None,
          date_precision="Institutional biography reports Warner work before Marine service; studio contract dates are unstated.",research_notes=PETER)
    cite("last-civilian-peter-viertel-warner-b985","The Ludwig Boltzmann Institute biography reports Warner Bros. work before Viertel entered the Marine Corps.",
         PETER,"Warner is documented earlier employment, but the exact last employer before service is not established.",
         ("military-peter",),("afi-peter","ransom"),claim_type="other_pre_oss_affiliation")
    amend("affiliations","peter-viertel-marines-b985",research_notes=PETER)
    cite("immediate-peter-viertel-marines-b985","Institutional and NPS histories describe Viertel serving in the Marine Corps before his OSS transfer.",
         PETER,"The documented sequence is Marine Corps to OSS; the exact handoff date is not asserted.",
         ("military-peter","peter-nps"))
    cite("identity-peter-viertel-b985",PETER,PETER,"Independent contemporary and institutional records document the earlier work and wartime career.",
         ("index","dartmouth","military-peter","peter-nps"))

    for pos,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[pos]
        if status in {ARCHIVE,ID,CON_STATUS}:
            u["archival_review_priority"]="high"
        a.update(key=f"{P}attempt-{pos[0]}-{pos[1]}",query_variant_type="box804_documentary_review",
                 query_text=f'"{name}": Box 804 p. {pos[0]}/{pos[1]}; independent name, dated work and wartime sequence checks.',
                 rejection_reasons=note,candidate_sources_rejected=int(status in {ID,CON_STATUS} or pos==(482,44)))
        if pos in {(483,5),(483,17)}:
            grade,visibility,support=("high","published",("index","cia-veuve","mayo")) if pos==(483,5) else (
                "conflicting","conflicting",("index","army","tech"))
            batch["claims"].append(dict(key=P+f"identity-{pos[0]}-{pos[1]}",person_id=u["person_id"],claim_type="identity",
                claim_text=note,evidence_paraphrase=note,identity_match_assessment=note,match_notes=note,
                temporal_assessment="The evidence does not provide precise dates for employment or an OSS transfer.",
                source_quality=A,claim_confidence=grade,publication_status=visibility,
                sources=[dict(source_key=P+k) for k in support]))
    for a,b in (((482,46),(483,1)),((483,18),(483,19)),((482,1),(483,17))):
        ids=db.execute("""SELECT DISTINCT l.person_id FROM source_records s JOIN person_source_links l USING(source_record_id)
                          WHERE (s.source_page=? AND s.source_row_number=?) OR (s.source_page=? AND s.source_row_number=?)""",(*a,*b)).fetchall()
        if len(ids)!=2:
            raise ValueError("A previously distinct Box 804 filing was merged.")
    verify_cohort(db,archive,box=BOX,location=LOCATION,
                  printed={pos:PrintedRow(v[0],v[1],*FIELDS.get(pos,("",""))) for pos,v in ROWS.items()},
                  pinned=PINS,literal=LITERALS,padded_misses=frozenset({(483,10)}),padded_matches=frozenset({(483,6)}),
                  shared_matches=frozenset({(483,17)}),spelling_checks={(483,17):("VEIGEL","EDWARD","C")})
    vieceli=scan_name_leads_bounded(archive,{"livio":NameProbe(("VIECELI","LIVIO"))})["livio"]
    if vieceli.saturated or [(historical_entry_date_for_review(x.entry_code),x.occupation_code,x.card_layout)
                             for x in vieceli.leads]!=[("1941-04-29","048",ENTRY)]:
        raise ValueError("Vieceli's independent Army literal changed.")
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
