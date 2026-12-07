"""Audit Box 800's paid research, academic work, Army cards and variant filings."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import historical_entry_date_for_review as entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import AMB, DONE, F, Q, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOCATION, DATE, P = 800, "230/86/42/05", "2026-12-07", "b1536-box800-"
OUT = ROOT / f"research/evidence-box800-closeout_batch-1536_{DATE}.json"
EMPLOYER = "verified_employer_found"
OLD = ("evidence-page480-elizabeth-van-kuyk-to-robert-vance-review_batch-979_2026-10-30.json",
       "evidence-page481-e-l-vanduesen-to-thomas-a-varnson-review_batch-981_2026-10-30.json")

NICE = ("Dumbarton Oaks reproduces Van Nice's April 1937 acceptance telegram and identifies William Emerson as his "
        "personal employer on the Hagia Sophia survey. The Smithsonian interview corroborates Emerson's private "
        "funding. Van Nice later worked on drawings in Cambridge before documented OSS work in 1944, but those sources "
        "give no precise 1944 leave or transfer date. MIT and the later archive repository are not the employer.")
VALKEN = ("The Clark sources and contemporary 1932 account distinguish work for the Netherlands Indies government, "
          "a Clark visiting appointment, teaching at the College of the City of Detroit, and permanent Clark teaching "
          "from 1932. Clark separately confirms wartime OSS work. Its May 1945 notes document return to teaching and "
          "other wartime duties but do not establish a 1942 resignation or place those duties before OSS.")
MARY = ("The Wellesley yearbook names Mary Vardoulakis on the Wellesley Review literary staff in 1942, class of 1944. "
        "The 1945 profile corroborates graduation and identifies her first novel. Karpozilos independently identifies "
        "the same novelist and Wellesley alumna as an OSS worker. The dates bound student activity but do not establish "
        "a paid post, an OSS accession date, or whether the 1944 graduation preceded it.")
VANON = ("An institutional study links the distinctive name to OSS and reports California birth in 1917. "
         "Two exact initialized Army name observations both agree on that birthplace and birth year and "
         "the actor category. Their different recorded Army entry dates do not identify a named theater employer, "
         "prove a commissioning date, or establish which assignment directly preceded OSS.")
VANZ = ("The CIA history identifies Vanzetti in the March 1944 OSS context and reports earlier Air Force service. "
        "Italy's Navy historical bulletin independently identifies him as an officer of the Genio Aeronautico and a "
        "lieutenant; the state archival guide corroborates the wartime alias. His exact commission dates and last "
        "posting before OSS are not established; no civilian aircraft employer is inferred.")

ROWS = {
    (479,27):row("John Van Costen","The clipped move note names no destination. Costen and Kosten variants did not yield a signed wartime link to dated earlier work.","Check the original move reference, signed name and prior work.",prior=AMB,status=ID),
    (480,5):row("Robert L Van Nice",NICE,"Seek the actual remuneration/leave records and first OSS orders to date the transition.",prior=F,old=EMPLOYER),
    (480,6):row("Leonard M Van Noppen","The exact-initial postwar finance executive is a lead, but a 1954 trade notice neither links the wartime lieutenant nor dates earlier work.","Request signed officer orders and the original employment history before assigning the finance affiliation.",prior=AMB,status=ID),
    (480,7):row("Winifred M Van Patter","Exact, joined and Van Patten searches did not independently connect a dated workplace to the initialized filing.","Recover the signed spelling, full middle name and a dated employment or appointment record."),
    (480,8):row("Alex Van Praag","The padded Army comparison missed. Alex and Alexander leads from different countries do not establish the person's full signed name or earlier affiliation.","Check the index field type and signed personnel record; do not assign a namesake's work.",prior=AMB,status=ID),
    (480,9):row("Dollis E Van Roden","An exact initialized search and surname spacing variants did not identify a dated earlier role connected to the unnumbered filing.","Recover the full signed name and documented first appointment."),
    (480,10):row("Peter H Van Scherpe","The Ann Arbor yearbooks document a same-name student in 1936 and 1938 and school stage activity. A Michigan-born Army reserve candidate of compatible age has the actor category, but the missing signed OSS bridge leaves the school match qualified. School stage activity is not paid acting.","Check the personnel jacket and dates, full initial and prior school or employment.",identity=Q,status=ID),
    (480,11):row("* Van Scyloren","The given-name asterisk and clipped no-first-name note are printed. Uncorroborated spelling variants cannot identify a person or employer.","Retrieve the jacket and original spelling; no given name or gender inferred.",prior=AMB,status=ID),
    (480,12):row("Chester F Van Sickle","The padded comparison missed. Different initialized Van Sickle references do not corroborate this person's earlier work.","Compare the protected field type and find a signed work statement."),
    (480,13):row("Max W Van Sickle","No exact/spacing variant led to independent identification and dated earlier work. Chester's separate filing is not a family or career bridge.","Obtain the signed middle name and contemporaneous work and service records.",prior=AMB,status=ID),
    (480,14):coded("Francis E Van Timmeren","The protected June 1941 card records a residual metal-products fabrication category. The joined spelling at p. 481/9 and a same-name Michigan school lead are not independently linked. The Army date is not a job date.","Find the signed employer and first Army assignment; compare both jackets without merging."),
    (480,15):row("Hubert Van Tol","The indexed name is compatible with unrelated later people. No contemporary military or work document corroborates an earlier employer.","Recover the full signature and two independent wartime identifiers.",prior=AMB,status=ID),
    (480,16):coded("Donald W Van Treese","The July 1942 Army Reserve record records a mechanic/repair category. Reserve enrollment is not active duty or a work interval, and later same-surname directories do not name this man's firm.","Find the first active-duty order and a signed prior-work statement."),
    (480,17):row("Samuel Van Valkenber",VALKEN,"Check Clark leave minutes and original OSS and Quartermaster personnel records for exact order and dates.",prior=H,old=EMPLOYER),
    (480,18):row("Claude W Van Vleet","A January 1942 enlisted literal does not independently identify the indexed first lieutenant. Other Van Vleet officer biographies cannot establish his workplace.","Find the signed commission and full name before adopting the literal card.",status=ID),
    (480,19):row("Howard E Van Winkle Jr.","The July 1943 Army literal supplies a lead only, not a signed connection to the indexed junior or a dateable school or former employer.","Look for a signed cross-reference and independent second identifier.",status=ID),
    (480,20):row("Helen Van Zonnevel","A historian cites a wartime memoir by Helen Van Zonneveld in the Hoover archives. This is a plausible source lead, not a verified identity or evidence of an employer under the printed spelling.","Request the memoir's title pages and prior-career sections, then compare the OSS jacket and signature.",status=ID),
    (480,21):row("Johan Adria Van Zuylen","The clipped middle field and several Dutch name variants do not establish a full expansion or wartime linkage to earlier work.","Obtain signed Dutch or U.S. records and verify the exact spelling and period."),
    (481,7):row("Leslie J Vanoncini",VANON,"Seek original enlistment and commissioning records plus a named employer before using the two coded observations as a continuous career.",prior=H,status=OCC),
    (481,8):row("Ida W Van't Hooft","Exact, spaced and apostrophe-free variants do not establish that civil namesakes refer to the indexed person or date an earlier workplace.","Find full signature and an independently dated appointment or work record."),
    (481,9):row("Francis E Vantimmeren","The joined spelling is separately printed and has no protected match of its own. A school or cemetery mention does not link both jackets or assign the other filing's Army occupation.","Compare both jackets and original signed field records; no merge.",status=ID),
    (481,10):row("Riccardo Vanzetti",VANZ,"Find signed Italian commission and transfer papers and any earlier documented engineering employer.",prior=H,old=DONE),
    (481,11):row("Anne M Varacalli","Neither the exact name nor contemporary surname variants independently links a dated pre-service workplace. The adjacent Francis is a separate person.","Find signed name, earlier work and first attachment; do not borrow Francis's occupation."),
    (481,12):coded("Francis R Varacalli","The protected January 1942 Army entry records the engravers category. It names no engraving firm and does not date civilian employment.","Seek the signed employer statement and pre-OSS assignment."),
    (481,13):row("Theodore S Varalyay","Accented and unaccented alternatives produce no verified link between earlier work and the literal initialized OSS filing.","Recover original spelling, identifying wartime record and dated job."),
    (481,14):coded("Ernest J Vardales","The protected Army match has the Vardalas spelling and records the shoe-shiner category in December 1942. The card gives neither a firm nor work dates. The Nicholas Vardalas memorial is not evidence about Ernest.","Check signed name and earlier employer; preserve the two separate Vardales filings."),
    (481,15):row("Nicholas J Vardales","The November 1942 protected Army result spells Vardalas. The wartime Greek Operational Group memorial independently corroborates that form and military context, not a named civilian role or school.","Request the signed pre-service work or education history and first wartime orders.",prior=H),
    (481,16):row("Mary Vardoulakis",MARY,"Seek first OSS appointment and any signed student work, newspaper payroll or other earlier employment records.",prior=Q,identity=H),
    (481,17):row("George S Varga","The protected February 1942 card has a damaged surname form and no usable civilian category. A separate literal card in November cannot supply this person's occupation.","Compare the original protected card and signed work history. Do not assign the other card's code.",prior=H),
    (481,18):row("Michael S Vargo","Three exact initialized Army literals give differing birth and intake contexts. The unnumbered index and Walter's separate paper do not select among them.","Obtain two independently matching identifiers and a dated employment record.",status=ID),
    (481,19):coded("Walter P Vargo","The protected January 1943 card records a metal filing, grinding, buffing or polishing category. It does not identify a plant, employer or work interval.","Find a signed employment statement and first military posting."),
    (481,20):row("Peter G Varlan","The comparison-only padded field missed. The August 1941 Army literal is a candidate, not an identity, branch or earlier job match.","Find original signed field type, branch and prior employment before using the literal.",status=ID),
    (481,21):coded("Dimitry V Varley","The protected June 1943 entry supplies a residual professional category; it neither names a profession or employer nor establishes civilian work dates.","Check actual earlier appointment and the full signed name."),
    (481,38):row("James K Vaughn","The shared-field padded observation misses, and two exact literals differ in birth and intake context. No position has been inferred from another Vaughn filing.","Compare signed jackets for the shared-field cluster; require two identifiers before attaching a literal's job.",status=ID),
}
PINS={(480,14):("name_agrees","1941-06-17","893",ENTRY),(480,16):("name_agrees","1942-07-30","583",RES),
      (481,12):("name_agrees","1942-01-14","473",ENTRY),(481,14):("name_conflict","1942-12-17","234",ENTRY),
      (481,15):("name_conflict","1942-11-10","993",ENTRY),(481,17):("name_conflict","1942-02-20","999",ENTRY),
      (481,19):("name_agrees","1943-01-04","667",ENTRY),(481,21):("name_agrees","1943-06-02","039",ENTRY)}
LITERAL={(480,10):1,(480,14):1,(480,16):1,(480,18):1,(480,19):1,(481,7):2,(481,12):1,(481,17):1,
         (481,18):3,(481,19):1,(481,20):1,(481,21):1,(481,38):2}
MISSES=frozenset({(480,8),(480,12),(481,7),(481,20),(481,38)})
FIELDS={(479,27):("","? Move t"),(480,6):("1st Lt",""),(480,11):("","no first n"),
        (480,18):("1st Lt",""),(481,7):("Capt","")}


def existing_from(db,old,key):
    name=prior_item(old,"organizations",key)["canonical_name"]
    oid,=db.execute("SELECT organization_id FROM organizations WHERE canonical_name=?",(name,)).fetchone()
    return existing_org(db,key,oid)


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old=[load_old(n) for n in OLD]
    idx,army,tech,codes=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=480",archival_identifier="RG 226, Entry A1-224, Box 800",
               locator="Printed pp. 479/27, 480/5–21, 481/7–21 and 481/38; protected fields withheld."),
          dict(army,key=P+"army",locator="Box 800 protected comparison and bounded initialized-name probes."),
          dict(tech,key=P+"tech",locator="Date of Army enlistment or Reserve enrollment, not work dates."),
          dict(codes,key=P+"codes",locator="Civilian occupation categories, not named jobs."),
          dict(codes,key=P+"nativity",stable_url=codes["stable_url"]+"#page=157",locator="PDF image 157: California and Michigan nativity codes.")]
    inherited={"hollis":"hollis-robert-van-nice-b979","homecoming":"doaks-robert-van-nice-homecoming-b979",
               "clark":"clark-samuel-van-valkenburg-oss-b979","retrospect":"clark-samuel-van-valkenburg-career-b979",
               "faculty41":"clark-samuel-van-valkenburg-1941-b979","italy":"cia-riccardo-vanzetti-b981",
               "liguria":"ilsrec-leslie-vanoncini-b981","ahepa":"ahepa-mary-vardoulakis-b981"}
    for k,key in inherited.items():
        d=dict(prior_item(old,"sources",key),key=P+k)
        if k=="ahepa":
            d.update(stable_url=d["stable_url"]+"#page=185")
        if k=="retrospect":
            d.update(stable_url=d["stable_url"]+"#page=3")
        docs.append(d)
    for k,url,title,creator,publisher,date,loc,q in (
        ("salary","https://icfadumbartonoaks.wordpress.com/2014/03/10/the-influential-friendship-of-william-emerson/",
         "The Influential Friendship of William Emerson","Beth Bayley","Dumbarton Oaks ICFA","2014-03-10",
         "April 1937 acceptance telegram and paragraph documenting personal salary payments.",B),
        ("anderson","https://www.aaa.si.edu/collections/interviews/oral-history-interview-lawrence-anderson-12388",
         "Oral history interview with Lawrence Anderson, 1992 January 30–March 30",None,"Archives of American Art","1992",
         "Exchange between interviewer Brown and Anderson on Emerson's own funding.",B),
        ("smithsonian","https://www.si.edu/object/archives/components/sova-fsa-a-04-ref7111",
         "Robert and Elizabeth Van Nice, documents, correspondence and notes","Myron Bement Smith",
         "Smithsonian National Museum of Asian Art Archives",None,"FSA A.04, Box 52, Folder 13: Iran research, 1936–37.",A),
        ("detroit","https://www.episcopalarchives.org/files/som/Spirit_of_Missions_19320501.pdf#page=60",
         "The Spirit of Missions, May 1932",None,"The Archives of the Episcopal Church","1932-05",
         "PDF image 60, printed p. 327: announcement names professor and College of the City of Detroit.",C),
        ("wayne","https://archives.wayne.edu/repositories/2/resources/401","Wayne State University Commencement Programs",
         None,"Walter P. Reuther Library",None,"Container headings for 1930–32 College of the City of Detroit and later Wayne University.",B),
        ("faculty45","https://s45055.pcdn.co/departments/geography/www-content/blogs.dir/5/files/sites/44/2018/10/Monadnock.1945.Vol19.No2_.May_.pdf#page=3",
         "The Monadnock, May 1945: Faculty Notes",None,"Clark University","1945-05",
         "PDF image 3: resumption of teaching and separately noted wartime assignments.",C),
        ("yearbook","https://archive.org/details/wellesleylegenda1942bost/page/n141/mode/1up","The Wellesley Legenda, 1942",
         "Wellesley College","Wellesley College Library / Internet Archive","1942",
         "Printed p. 135, The Wellesley Review literary staff and class year.",C),
        ("karpozilos","https://www.berghahnbooks.com/title/9781836953715","Red America: Greek Communists in the United States, 1920–1950",
         "Kostis Karpozilos","Berghahn Books","2023","Chapter 5, passage on the novelist Mary Vardoulakis and note 75; corroborates OSS and Wellesley identity.",C),
        ("annarbor36","https://pulp.aadl.org/sites/default/files/docfiles/yearbook-ann_arbor_high_school-1936.pdf#page=60",
         "Ann Arbor High School yearbook, 1936",None,"Ann Arbor District Library","1936","PDF image 60, sophomore class and stage activity; identity lead.",C),
        ("annarbor38","https://aadl.org/sites/default/files/docfiles/yearbook-ann_arbor_high_school-1938.pdf#page=43",
         "Ann Arbor High School yearbook, 1938",None,"Ann Arbor District Library","1938","PDF image 43, Peter Van Scherpe entry; identity lead.",C),
        ("navy","https://www.marina.difesa.it/media-cultura/editoria/bollettino/Documents/2015/70_anniversario.pdf#page=200",
         "Bollettino d'Archivio dell'Ufficio Storico della Marina Militare, March 2015",None,
         "Ufficio Storico della Marina Militare","2015-03","PDF image 200, Air Force lieutenant; note 123 identifies Genio Aeronautico.",B),
        ("resistenza","https://dgagaeta.cultura.gov.it/public/uploads/documents/Strumenti/6582acef23452.pdf#page=78",
         "Guida agli archivi della Resistenza",None,"Direzione generale Archivi","1983",
         "PDF image 78, original wartime report listed with Vanzetti's alternative name.",A),
        ("memorial","https://uswarmemorials.org/html/monument_details.php?MemID=1865&SiteID=1414&file=monument_details.php&page=5",
         "Greek Operational Group Soldier Monument: names register",None,"American War Memorials Overseas",None,
         "Register p. 5: Nicholas J. Vardalas, distinct from Ernest.",B),
        ("zonneveld","https://erenow.org/ww/gunsoflastlight/49.php","The Guns at Last Light: Notes",
         "Rick Atkinson","Henry Holt and Company","2013","Note pointing to Helen Van Zonneveld, A Time to Every Purpose, pp. 382–83, Hoover Institution Archives.",C),
        ("noppen","https://www.kewaskumhistoricalsociety.org/assets/newspapers/1954/kts-1954-09-17.pdf#page=7",
         "The Kewaskum Statesman, 17 September 1954",None,"Kewaskum Historical Society","1954-09-17",
         "PDF image 7, exact-initial postwar finance executive; not an earlier appointment.",C),
    ):
        docs.append(source(P+k,url,title,creator,publisher,date,loc,q))

    orgs=[existing_from(db,old,k) for k in ("myron-bement-smith-iran-survey-b979","wellesley-college-b981")]
    orgs.extend([dict(existing_from(db,old,"clark-university-b979"),key=P+"clark-org"),
                 existing_org(db,P+"army-org","28a26f92-78af-5a1a-9c09-a843eb5975b4")])
    for key,name,historical,kind,sector,city,region,country,note in (
        ("employer","William Emerson (architect)","William Emerson","individual employer","academia_and_research",
         None,None,"United States","Private employer and architectural project sponsor, not MIT or the project papers' later repository."),
        ("detroit-org","College of the City of Detroit","College of the City of Detroit","public college","academia_and_research",
         "Detroit","Michigan","United States","Contemporary college name. Later known as Wayne University and Wayne State University; preserve the original institution name."),
        ("indies","Government of the Netherlands Indies","Netherlands Indies government","colonial administration","federal_government",
         None,None,"Netherlands Indies","The source does not identify the bureau; no modern successor substituted."),
        ("review","The Wellesley Review","The Wellesley Review","student literary publication","arts_and_culture",
         "Wellesley","Massachusetts","United States","Student literary organization, not an employing university or later publisher."),
        ("annarbor","Ann Arbor High School","Ann Arbor High School","public secondary school","academia_and_research",
         "Ann Arbor","Michigan","United States","Name used in period yearbooks; no later school name substituted."),
        ("genio","Corpo del Genio Aeronautico, Regia Aeronautica","Genio Aeronautico","military engineering corps","military",
         None,None,"Italy","Period aeronautical corps, distinct from an aircraft manufacturer and the modern air service."),
    ):
        orgs.append(dict(key=P+key,canonical_name=name,historical_name=historical,organization_type=kind,sector=sector,
                         city=city,state_or_region=region,country=country,normalization_notes=note))

    additions={
        (480,10):[
            result("annarbor","Ann Arbor High School","High-school student (candidate)","student","medium",C,
                   "Listed in 1936 and 1938 yearbooks; enrollment endpoints unknown.",EARLY,
                   "The 1936 and 1938 Ann Arbor yearbooks identify a student of the same given name and surname.",
                   "This is a dated candidate school affiliation. A compatible Michigan Army literal is not a signed identity bridge.",("annarbor36","annarbor38"),("army","nativity"),
                   location=("Ann Arbor","Michigan","United States")),
        ],
        (480,17):[
            result("indies","Government of the Netherlands Indies","Government geographer","government_assignment","high",B,
                   "1921–1926 as reported by the Clark faculty history; department unspecified.",EARLY,
                   "Clark's faculty history records his earlier work as a government geographer in the Netherlands Indies.",
                   "The year range is retrospective and the government bureau is not identified.",("retrospect",),start="1921",end="1926"),
            result("clark-org","Clark University","Visiting professor","employment","high",B,
                   "Appointment reported in 1927; exact endpoint unstated.",EARLY,
                   "Clark's account distinguishes his first visiting appointment from the permanent post beginning in 1932.",
                   "The visiting post precedes his College of the City of Detroit career; the first appointment's end is not stated.",
                   ("retrospect",),("detroit",),start="1927",location=("Worcester","Massachusetts","United States")),
            result("detroit-org","College of the City of Detroit","Professor","employment","high",C,
                   "1929–1932 in the faculty history; listed in a May 1932 contemporary notice.",EARLY,
                   "A May 1932 notice identifies him as a professor at the College of the City of Detroit, corroborating Clark's history.",
                   "The college name is as it was during the appointment, not its later successor name.",
                   ("detroit","retrospect"),("wayne",),start="1929",end="1932",location=("Detroit","Michigan","United States")),
        ],
        (481,7):[
            result("army-org","United States Army","Army entry recorded","military_assignment","high",A,
                   "Dated observations: 30 September 1941 and 21 February 1942; no continuous posting established.",EARLY,
                   "Two Army card observations match the distinctive initialized name, California nativity and 1917 birth year.",
                   "Both Army observations predate the establishment of OSS. They do not establish a specific immediate predecessor unit.",
                   ("army","liguria"),("tech","nativity")),
            result(None,None,"Actors and actresses (Army intake category)","unknown","medium",A,
                   "Civilian category recorded on Army intake cards, not the start or end of employment.",OPEN,
                   "Both reviewed cards carry the historical actors and actresses category.",
                   "The category does not name an employer, theater, period of work or acting contract.",
                   ("army","codes"),("liguria","tech")),
        ],
        (481,16):[
            result("review","The Wellesley Review","Student literary staff member","professional_affiliation","high",C,
                   "Listed in the 1942 yearbook; first and last service dates unstated.",OPEN,
                   "The 1942 Legenda lists Mary Vardoulakis on the Wellesley Review literary staff and identifies her class.",
                   "The student affiliation is dated by the yearbook; pay and exact relation to the initial OSS appointment are unproven.",
                   ("yearbook",),("ahepa","karpozilos"),location=("Wellesley","Massachusetts","United States")),
        ],
    }
    refs={(480,5):("hollis","salary","homecoming","anderson","smithsonian"),(480,6):("noppen",),
          (480,10):("annarbor36","annarbor38","nativity"),(480,17):("clark","retrospect","faculty41","faculty45","detroit","wayne"),
          (480,20):("zonneveld",),(481,7):("liguria","nativity"),(481,10):("italy","navy","resistenza"),
          (481,15):("memorial",),(481,16):("ahepa","yearbook","karpozilos")}
    aliases={(481,10):["Renato Valenti"],(481,14):["Ernest J Vardalas"],(481,15):["Nicholas J Vardalas"]}
    scope=set(PINS)|set(LITERAL)|MISSES
    batch=None
    for page in (479,480,481):
        cases={r:(v[0],BOX,v[2],1,v[3],v[4],aliases.get((pg,r)),v[5],f"Box 800: {v[6]}",
                  (("army","tech","codes") if (pg,r) in scope else ())+refs.get((pg,r),()),additions.get((pg,r),[]))
               for (pg,r),v in ROWS.items() if pg==page}
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                      reviewer="Before OSS: Box 800 independent employers, student activities and archival identity bridges")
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

    amend("affiliations","robert-van-nice-hagia-sophia-b979",organization_key=P+"employer",organization_name_as_found="William Emerson",
          start_date="1937-07",end_date=None,pre_oss_temporal_basis="probable_immediate",
          date_precision="Accepted April 1937, fieldwork underway July 1937; Cambridge drawings and later OSS work, exact leave date unknown.",
          research_notes=NICE)
    cite("identity-robert-van-nice-b979",NICE,NICE,"The application and survey precede the reported 1944 OSS duties.",
         ("index","hollis","salary","homecoming"))
    cite("immediate-robert-van-nice-hagia-sophia-b979",
         "Dumbarton Oaks describes Cambridge drawing work on the survey followed by OSS work; no exact last paid day or gap is established.",
         NICE,"Probable immediate predecessor based on the reported sequence; not an exact appointment or payroll date.",
         ("homecoming","salary"),("hollis","anderson"))
    cite("last-civilian-robert-van-nice-hagia-sophia-b979","William Emerson personally employed Van Nice for the independent Hagia Sophia survey.",
         NICE,"The appointment and salary are documented; the precise transition date is not.",("salary",),("anderson","homecoming","hollis"))
    amend("affiliations","robert-van-nice-iran-survey-b979",research_notes="Harvard records the earlier survey; the 1936–37 Smithsonian file corroborates the research context.")
    cite("earlier-robert-van-nice-smith-b979","Van Nice assisted Myron Bement Smith's Iranian architectural survey.",
         NICE,"Earlier 1936–37 research; separate from his 1937 work for Emerson.",("hollis",),("smithsonian",))

    amend("affiliations","samuel-van-valkenburg-clark-b979",organization_key=P+"clark-org",end_date=None,pre_oss_temporal_basis=EARLY,
          date_precision="Permanent Clark position from 1932; teaching documented in 1941, resumed in March 1945.",research_notes=VALKEN)
    cite("identity-samuel-van-valkenburg-b979",VALKEN,VALKEN,"Faculty dates do not establish the exact transfer or continuous teaching through wartime.",
         ("index","clark","retrospect"),("faculty41","faculty45","detroit"))
    cite("last-civilian-samuel-van-valkenburg-clark-b979",
         "Van Valkenburg held a permanent geography appointment at Clark University before his documented wartime OSS work.",
         VALKEN,"A last documented civilian employer; first OSS appointment and wartime leave dates remain unknown.",
         ("retrospect","faculty41","clark"),("faculty45",))

    amend("affiliations","riccardo-vanzetti-italian-air-force-b981",organization_key=P+"genio",organization_name_as_found="Genio Aeronautico",
          role_title="Air Force engineering officer",end_date=None,pre_oss_temporal_basis=EARLY,
          date_precision="Prior Air Force service; exact commission and last posting dates unstated.",research_notes=VANZ)
    cite("identity-riccardo-vanzetti-oss-b981",VANZ,VANZ,"Wartime sources distinguish the prior engineering corps and the documented 1944 OSS context.",
         ("index","italy","navy"),("resistenza",))
    cite("pre-oss-military-riccardo-vanzetti-b981",
         "Italian Navy history names Vanzetti as an officer of the Genio Aeronautico; the CIA history identifies earlier Air Force service.",
         VANZ,"Chronology places Air Force service earlier, without proving the immediately preceding posting.",("navy","italy"),("resistenza",))

    amend("affiliations","mary-vardoulakis-wellesley-b981",identity_confidence=H,claim_confidence="high",
          publication_status="published",role_title="College student",date_precision="Class of 1944, documented in 1942; graduation in 1944 does not fix the OSS transition.",
          research_notes=MARY)
    cite("student-mary-vardoulakis-wellesley-b981","The 1942 Wellesley yearbook records Vardoulakis's class membership, and the 1945 profile confirms her 1944 graduation.",
         MARY,"This is education, not employment. The date of her first OSS appointment is not established.",
         ("yearbook","ahepa"),("karpozilos",),claim_confidence="high",publication_status="published")
    cite("identity-mary-vardoulakis-author-b981",MARY,MARY,"No exact OSS start or paid civilian role is identified.",
         ("index","karpozilos","yearbook","ahepa"),claim_confidence="high",publication_status="published")

    occupation={
        (480,14):("francis-e-van-timmeren",979,"","metal-products fabrication work not elsewhere classified"),
        (480,16):("donald-w-van-treese",979,"","mechanic or repair work not elsewhere classified"),
        (481,12):("francis-r-varacalli",981,"-row12","engravers"),
        (481,14):("ernest-j-vardales",981,"-row14","shoe shiners"),
        (481,19):("walter-p-vargo",981,"-row19","metal filers, grinders, buffers and polishers"),
        (481,21):("dimitry-v-varley",981,"-row21","professional occupations not elsewhere classified"),
    }
    for pos,(stem,n,suffix,category) in occupation.items():
        note=ROWS[pos][5]
        day=PINS[pos][1]
        timing="Army intake or Reserve enrollment dates a card observation, not the start or end of a civilian job."
        amend("affiliations",f"{stem}-occupation-b{n}",start_date=None,end_date=None,
              pre_oss_temporal_basis=OPEN,date_precision=timing,research_notes=note)
        cite(f"occupation-{stem}-b{n}{suffix}",f"The Army card dated {day} records the civilian category {category}.",
             note,timing,("army","codes"),("tech",),claim_type="occupation")
        cite(f"identity-{stem}-army-b{n}{suffix}",note,note,timing,("index","army"),("tech",))
    for pos,key,support,context in (
        ((481,7),"identity-leslie-vanoncini-peedee-b981",("index","liguria","army"),("nativity","tech")),
        ((481,15),"identity-nicholas-j-vardales-army-b981-row15",("index","army","memorial"),("tech",)),
        ((481,17),"identity-george-s-varga-army-b981-row17",("index","army"),("tech",)),
    ):
        note=ROWS[pos][5]
        cite(key,note,note,"Wartime records corroborate identity without a signed job term or transition date.",support,context)
    for pos,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[pos]
        if status in {ID,ARCHIVE}:
            u["archival_review_priority"]="high"
        a.update(key=f"{P}attempt-{pos[0]}-{pos[1]}",query_variant_type="box800_documentary_review",
                 query_text=f'"{name}": Box 800 p. {pos[0]}/{pos[1]}; variant names, wartime identity and earlier documented work.',
                 rejection_reasons=note,candidate_sources_rejected=int(status==ID or pos in MISSES or pos==(481,17)))
        if pos==(480,20):
            batch["claims"].append(dict(key=P+"memoir-lead",person_id=u["person_id"],claim_type="identity",
                claim_text=note,evidence_paraphrase=note,identity_match_assessment=note,match_notes=note,
                temporal_assessment="A cited wartime recollection does not establish an earlier job or accession date.",
                source_quality=C,claim_confidence="medium",publication_status="publish_qualified",
                sources=[dict(source_key=P+"index"),dict(source_key=P+"zonneveld")]))
    for c in batch["claims"]:
        if c.get("affiliation_key")==P+"7-2":
            c["claim_type"]="occupation"

    for pair in (((480,14),(481,9)),((481,14),(481,15)),((481,18),(481,19))):
        ids=[db.execute("""SELECT person_id FROM person_source_links JOIN source_records USING(source_record_id)
                        WHERE source_page=? AND source_row_number=?""",pos).fetchone()[0] for pos in pair]
        if ids[0]==ids[1]:
            raise ValueError("A previously distinct Box 800 filing pair was merged.")
    verify_cohort(db,archive,box=BOX,location=LOCATION,
                  printed={pos:PrintedRow(v[0],v[1],*FIELDS.get(pos,("",""))) for pos,v in ROWS.items()},
                  pinned=PINS,literal=LITERAL,padded_misses=MISSES,shared_misses=frozenset({(481,38)}),
                  spelling_checks={(481,14):("VARDALAS","ERNEST","J"),(481,15):("VARDALAS","NICHOLAS","J"),
                                   (481,17):("VAR","A","GEORGE","S")})
    literal_context=scan_name_leads_bounded(archive,{"leslie":NameProbe(("VANONCINI","LESLIE","J")),
                                                     "peter":NameProbe(("VAN","SCHERPE","PETER","H"))})
    contexts={k:tuple((entry_date(c.entry_code),c.birth_year_code,c.nativity_code,c.occupation_code,c.card_layout)
                      for c in v.leads) for k,v in literal_context.items()}
    if any(v.saturated for v in literal_context.values()) or contexts!={
        "leslie":(("1941-09-30","17","91","002",ENTRY),("1942-02-21","17","91","002",ENTRY)),
        "peter":(("1942-07-14","21","62","002",RES),),
    }:
        raise ValueError("Corroborating Army birth context changed for a Box 800 namesake probe.")
    EvidenceBundle.model_validate(batch)
    return batch


if __name__ == "__main__":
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
