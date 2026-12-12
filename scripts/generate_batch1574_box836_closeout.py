"""Review Box 836, preserving concurrent jobs and separately dated observations."""
import argparse
from contextlib import closing
from datetime import datetime
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1166_page256_documentary import assemble, result
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOC, DATE, P = 836, "230/86/43/03", "2026-12-12", "b1574-box836-"
OUT = ROOT / f"research/evidence-box836-closeout_batch-1574_{DATE}.json"
OLD = ["evidence-page503-wiener-to-wiley-review_batch-1013_2026-11-04.json",
       "evidence_research-and-analysis-predecessor-pathways_batch-023_2026-07-29.json"]
FOUND, PREWAR, CON = "verified_employer_found", "documented_prewar_employer_found", "conflicting"
BOUNDED, EXPLICIT = "strongly_date_bounded", "explicit_immediate"

HEINRICH = ("The Hagen and Frobenius accounts identify earlier research staff work in Frankfurt and teaching at Penn before wartime consulting. "
            "The Penn Museum curatorship and OSS consultancy are both documented, but the sources do not show a resignation, "
            "a firm handoff date, or that the posts were mutually exclusive.")
LOUIS = ("Wiesner's ADST interview explicitly sequences Harvard graduate study, the wartime postwar-planning unit of the "
         "Council on Foreign Relations, and OSS. The Foreign Service Journal independently dates the named posts. "
         "His graduate assistant and teaching fellowship are employment; student status is recorded separately.")
FRED = ("The UC memorial names United States Naval Reserve duty before transfer to OSS after the Normandy landing and "
        "separation from the armed forces in 1945. That does not date the end of Reserve status in 1944, or establish when "
        "his independently supported portrait work stopped. The Virginia degree and Paris art study are not employment.")
ROBERT = ("The exact concordant Army entry dates to October 1946, after the OSS was abolished. Retain the identity evidence "
          "and the rejection of its occupation as a basis for an earlier job. No dated work or recruitment evidence links searched variants.")
WILBERT = ("The exact field returns an Army card under a materially different name. Two literal Army name candidates "
           "are not concordant protected comparisons. No Army occupation, grade or work chronology is transferred.")
MARTIN = ("NARA dates Wilbur's OSS entry to May 1943 and names his previous work at the Field Museum. A February 1943 "
          "museum byline gives his actual title, and Columbia lists the museum appointment across 1936–1947. "
          "A wartime detail or leave is possible but not documented; the OSS entry date is not a curatorial separation date.")
PAYSON = ("The Harvard Crimson explicitly names Payson Sibley Wild Jr. as assistant professor of government in 1937 "
          "and as associate professor by March 1943. The World Peace Foundation archive identifies his trusteeship, not employment. "
          "The original OSS appointment date and whether university duties overlapped wartime service remain unverified.")
WILEY = ("The official OSS War Report gives the exact initialized name, his Baltic diplomatic posting, and the August 1941 "
         "loan to COI. The State Department corroborates the full name and both Baltic appointments; a July 1942 archival citation "
         "identifies him as an OSS assistant director. The four Army name observations lack an OSS bridge. The unnumbered "
         "index row is a high-confidence documentary match, not a signed personnel-file identification.")

ROWS = {
    (503,6):row("Leona E.D. Wierum","Expanded initials and the distinctive spelling produced no independently matched dated work or wartime appointment.",
               "Check the signed full name and a contemporaneous work record without treating expansions as corrections."),
    (503,7):row("Walter Wierzbicki","Four unlinked Army name results do not identify this unnumbered filing or any prewar job.",
               "Require signed identity and two independent corroborators before selecting a namesake."),
    (503,8):row("Heinrich A Wieschhoff",HEINRICH,"Check dated Penn Museum appointment and leave records against the signed OSS assignment.",
               prior=H,old=FOUND,status=PREWAR),
    (503,9):row("Melvin C Wiese","The exact protected comparison missed. The Wiese and Wiesen filings and their given names are distinct.",
               "Verify original identifier and signed name before assigning an earlier occupation."),
    (503,10):coded("Clifford C Wiesen","The concordant July 1943 card lists checker without naming a workplace, goods or specialization.",
                  "Locate a dated employee register or signed work history.",prior=F),
    (503,11):row("Louis A Wiesner",LOUIS,"Locate Harvard appointment records and dated Council personnel correspondence; the transfer month is not established.",
                prior=F,old=FOUND),
    (503,12):row("Donald F Wiggin","One Army literal is unlinked. Later municipal directories contain a same-name entry, not an OSS identity link or a dated earlier job.",
                "Find a signed middle name and wartime evidence rather than backdating the directory."),
    (503,13):row("Charles W Wiggins","Four unlinked Army literals and wartime namesakes do not identify a dated earlier employer.",
                "Require full signed name and at least two independent corroborators."),
    (503,14):row("Robert S Wiggins","Four unlinked Army literals do not establish which wartime person, if any, is listed in the unnumbered filing.",
                "Find a signed middle name and contemporaneous work and wartime records."),
    (503,15):row("Frederick Wight",FRED,"Find a dated Naval Reserve assignment and any departure or reassignment record; do not date civilian separation from his later commission.",
                prior=F,old=FOUND),
    (503,16):row("Louis D Wight","The single Army literal supplies no independent link between this initialized filing and a dated workplace.",
                "Use signed middle name and independent service and work evidence."),
    (503,17):coded("Russell B Wight","The January 1945 Army intake records the education category, not a particular school or job. A same-name military award lead does not identify a teaching appointment.",
                  "Find a period school roster and signed duty chronology.",prior=F),
    (503,18):row("Royce Wightman","Catalog and period-work searches did not identify this unnumbered filing; wartime results for differently named Wightmans and later family references are insufficient.",
                "Recover signed full name and two corroborating wartime details."),
    (503,19):row("John C Wigington","Different-initial Wigington service records do not establish either the identity or earlier work of John C.",
                "Verify expansion of C and an independent wartime source before taking any earlier employer."),
    (503,20):row("Robert J Wigner",ROBERT,"Locate an original wartime appointment and dated earlier employment, not the previously rejected postwar category.",prior=F),
    (503,21):row("Constantine A Wihtol","The exact and variant name searches returned similarly spelled names without independent wartime evidence.",
                "Verify the signed spelling and expanded initialized name before locating earlier work."),
    (503,22):coded("Orvin I Wikoff","The protected match is already high confidence; its August 1942 code is motor-vehicle mechanic or repairman. A newspaper lead about a same-name family member establishes no garage or job interval.",
                  "Verify the middle initial from the signed jacket and find a dated shop or employer.",prior=H),
    (503,23):row("John W Wikstrand","A different middle initial and different named naval casualty do not bridge this unnumbered filing to earlier employment.",
                "Confirm the full signature and independently dated wartime identity."),
    (503,24):row("John A Wilbert",WILBERT,"Compare the signed original identifier and at least two independent records before assigning the Army card or an earlier job.",prior=CON,old="conflicting_sources"),
    (503,25):row("C. Martin Wilbur",MARTIN,"Check the Field Museum's leave or appointment records for actual wartime payroll and any separation date.",prior=H,old=FOUND),
    (503,26):coded("Lawrence L Wilbur Jr.","The concordant March 1943 Army code is actor or actress and names no company or production. A gallery lists similarly named illustrators without a signed suffix or wartime link.",
                  "Check the signed suffix and identify a dated company, production, or documented independent work.",prior=F),
    (503,27):row("Richard H Wilbur","The padded protected comparison missed; one literal Army card is unlinked and cannot identify the lieutenant or earlier employer.",
                "Verify the signed officer commission and the actual form of the printed field."),
    (503,28):row("George E Wilcox","The exact Army comparison missed. Eight unlinked literal candidates do not distinguish earlier employment.",
                "Check the original protected field and require the signed expanded name and two corroborators."),
    (503,29):row("James A Wilcox","Five unlinked Army literals do not establish an earlier job for this initialized filing. The adjacent James W. filing is not interchangeable.",
                "Recover the signed middle name and independent wartime and employment markers."),
    (503,30):row("James W Wilcox","Four literal Army names and a different adjacent middle initial leave the unnumbered identity unresolved.",
                "Find a signed middle name, first assignment and dated prior employment."),
    (503,31):coded("Oliver W Wilcox","The exact Army intake gives a broad machine-shop classification. A July 1942 Billboard fair notice names an Oliver Wilcox without a matching initial or wartime record.",
                  "Find a period machine-shop roster; do not assign the fair newspaper result without a separate bridge.",prior=F),
    (503,32):row("Ray Wilcox","The exact protected comparison missed. A contemporary Wisconsin name lead has no second identifying detail linking it to this case.",
                "Confirm signed full name, original field and dated place or service before assigning earlier work."),
    (503,33):coded("Stanley Wilcox","The exact April 1943 card gives the secondary-school category. A Minnesota diary and a Canadian industrial namesake are not independently linked to the card or this filing.",
                  "Seek a signed school appointment and distinguish the two geographic leads from the accepted card.",prior=F),
    (503,34):row("Isabelle S Wild","One unlinked literal Army comparison does not establish this identity; the printed short field does not form an exact comparison.",
                "Confirm signed expanded name and the original field before adopting civilian or military leads."),
    (503,35):row("Mount G Wild","One literal Army candidate lacks an independent match to the printed first-lieutenant filing. Surname and rank variants do not establish an earlier role.",
                "Locate the dated commission and independently corroborate a workplace."),
    (503,36):row("Norman Wild","An official NSA biography describes a U.S. Army linguist and the London Gazette records a same-name British officer. Neither viewed item ties its person to this unnumbered OSS filing.",
                "Find branch, early work, and the original OSS recruitment record before assigning either biography."),
    (503,37):row("Payson S Wild",PAYSON,"Check the dated OSS appointment and independently verify whether Harvard duties overlapped; the 1937 employer is not marked last.",
                prior=H,old="needs_temporal_review",status=PREWAR),
    (503,38):coded("John H Wilde","The exact September 1942 card records student without naming a school. A second literal and a differently initialized Navy result do not identify enrollment.",
                  "Locate a dated school roster and signed name without assuming paid work.",prior=F),
    (503,39):row("Charles Wilder","Military aviation, wartime bylines and school namesakes lack a corroborating identifier connecting their careers to the unnumbered filing.",
                "Find signed middle name and two independent wartime links."),
    (503,40):coded("Forrest G Wilder Jr.","The exact August 1942 reserve event gives a bakery-production category; no bakery or dates of work are listed. A possible longer given name is not adopted from genealogy.",
                  "Check active-duty orders and a contemporaneous bakery employer and signature.",prior=F),
    (503,41):row("Gordon J Wilder","The initialized name and period searches did not establish an independent wartime link or a dated prior employer.",
                "Verify the signed middle name and locate a recruitment or employment statement."),
    (503,42):row("Edith M Wildrick","The military burial and municipal directory leads do not explicitly identify this wartime filing or an earlier employer.",
                "Find independent signed wartime and employment evidence; do not use kinship as the principal match."),
    (503,43):coded("Charles R Wilds","The exact June 1944 intake reports student, not a named school or civilian job. Wilder and Wilde remain merely search spellings.",
                  "Check period enrollment and the signed active-service chronology.",prior=F),
    (503,44):row("Arthur J Wildt","The exact protected comparison missed and variant searches did not reconcile the signed identity or identify a prior employer.",
                "Review the original field and request an independently dated work statement."),
    (503,45):row("E. David Wiley","Expanded first initials and surname variants did not identify an independent earlier work record for this filing.",
                "Recover the signed expansion and check independent wartime dates; keep separate from John C."),
    (503,46):row("John C Wiley",WILEY,"Check the signed jacket, formal State detail orders and first OSS appointment; do not assign any of the Army literal cards.",
                prior="probable",old=ID,identity=H,status=FOUND),
    (504,1):row("Norman B Wiley","One Army literal lacks independent wartime identifiers. No earlier job can be attached.",
                "Find the signed middle name and two corroborators."),
    (504,2):row("William L Wiley","Two unlinked Army literals and later similarly named professionals do not establish the unnumbered entry.",
                "Check signed name and two independent wartime markers before assigning earlier work."),
    (504,3):row("William R Wiley","Five unlinked Army name results do not distinguish an employer or career for this initialized person.",
                "Verify signed middle name and dated prior employment separately from William L."),
}
PINS={(503,r):("name_agrees",date,code,layout) for r,date,code,layout in (
    (10,"1943-07-26","103",ENTRY),(17,"1945-01-30","031",ENTRY),(20,"1946-10-03","137",ENTRY),
    (22,"1942-08-18","781",ENTRY),(26,"1943-03-03","002",ENTRY),(31,"1942-08-19","878",ENTRY),
    (33,"1943-04-09","031",ENTRY),(38,"1942-09-14","992",ENTRY),(40,"1942-08-11","402",RES),
    (43,"1944-06-28","992",ENTRY),
)}
PINS[503,24]=("name_conflict","1943-02-10","685",ENTRY)
LITERALS={(503,r):n for r,n in {7:4,10:1,12:1,13:4,14:4,16:1,17:1,20:1,24:2,26:1,27:1,28:8,29:5,
                              30:4,31:2,33:3,34:1,35:1,36:1,38:2,40:1,43:1,46:4}.items()}
LITERALS.update({(504,1):1,(504,2):2,(504,3):5})
PADDED=frozenset({(503,27)})
MISSES=frozenset((503,r) for r in (9,28,32,44))
RANKS={(503,27):"Lt.",(503,31):"Sgt.",(503,35):"1st Lt.",(503,38):"T/4"}
PRIOR_ATTEMPTS={(503,20):2,(503,25):2,(503,44):4}


def verify_box(db,archive):
    verify_cohort(db,archive,box=BOX,location=LOC,
        printed={k:PrintedRow(v[0],v[1],RANKS.get(k,"")) for k,v in ROWS.items()},
        pinned=PINS,literal=LITERALS,padded_misses=PADDED,exact_misses=MISSES,
        spelling_checks={(503,24):("INCHIERCHIERE","PAUL")})


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    verify_box(db,archive)
    old=[load_old(k) for k in OLD]
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",archival_identifier="RG 226, Entry A1-224, Box 836",
             locator="Printed p. 503 rows 6–46 and p. 504 rows 1–3. Protected fields withheld."),
        dict(army,key=P+"army",locator="Scoped Box 836 Army comparisons; protected fields withheld."),
        dict(tech,key=P+"tech",locator="Army enlistment and Enlisted Reserve Corps layouts and dates."),
        dict(codes,key=P+"codes",locator="Historical civilian occupation classifications."),
        source(P+"hagen","https://www.fernuni-hagen.de/geschichte/docs/9-geschichtswoche/koloniale-vergangenheiten-der-stadt-hagen.ge%C3%A4nd.sirotin.pdf#page=65",
            "Heinrich Wieschhoff, in Koloniale Vergangenheiten der Stadt Hagen",None,"FernUniversität in Hagen","2019",
            "PDF images 65–66; Frankfurt Afrika-Archiv employment and later university and museum roles.",B),
        source(P+"fern-edition","https://www.fernuni-hagen.de/geschichte/docs/9-geschichtswoche/fernes_hagen._kolonialismus_und_wir_4._auflage.pdf#page=69",
            "Fernes Hagen: Kolonialismus und wir, fourth edition",None,"FernUniversität in Hagen",None,
            "PDF image 69; anthropology teaching in 1937–1941; later museum role.",B),
        source(P+"frobenius","https://www.frobenius-institut.de/images/downloads/Nachlsse_und_Schenkungen.pdf#page=2",
            "Nachlässe und Schenkungen: Bibliothek Wieschhoff","Frobenius-Institut","Frobenius-Institut",None,
            "PDF image 2; institute work, the move to the United States, museum curatorship, and wartime consultancy.",B),
        source(P+"penn","https://anthropology.sas.upenn.edu/sites/www.sas.upenn.edu.anthropology/files/page/A%20Short%20History%20of%20Anthropology%20at%20Penn.pdf#page=5",
            "A Short History of Anthropology at Penn",None,"University of Pennsylvania Museum",None,
            "PDF image 5; separate institutional appointment notation, 1942–1947.",B),
        source(P+"adst","https://adst.org/OH%20TOCs/Wiesner-Louis-A..pdf#page=4","Louis A. Wiesner oral history",
            "Louis A. Wiesner","Association for Diplomatic Studies and Training","1992-09-30",
            "Printed pp. 4–5; Michigan State and Harvard studies, Council work, and sequence into OSS.",B),
        source(P+"columbia","https://www.columbia.edu/cu/libraries/inside/projects/findingaids/scans/pdfs2/48_WIEN-WIT_02.pdf#page=1",
            "C. Martin Wilbur papers","Columbia University Libraries","Rare Book & Manuscript Library, Columbia University",None,
            "PDF image 1; Columbia degrees, 1936–1947 Field Museum span and overlapping government work.",B),
        source(P+"crimson37","https://www.thecrimson.com/article/1937/2/24/payson-wild-to-be-winthrop-master/",
            "Payson Wild to Be Winthrop Master",None,"The Harvard Crimson","1937-02-24",
            "Contemporary announcement; assistant professor of government and acting master of Winthrop House.",C),
        source(P+"wpf","https://archives.tricolib.brynmawr.edu/repositories/8/top_containers/59406",
            "World Peace Foundation Records, Administrative Records",None,"Swarthmore College Peace Collection",None,
            "Payson Wild, trustee correspondence, 1941–1942.",B),
        source(P+"war-report","https://www.governmentattic.org/58docs/WarRptOSSvolI_1947_1976.pdf#page=87",
            "War Report of the OSS, Volume I","United States War Department","Declassified report / Government Attic","1947",
            "Foreign Nationalities Branch, printed pp. 64–66; original diplomatic service and August 1941 loan to COI.",A),
        dict(source(P+"wiley-archives","https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-211.html",
            "Records of the Office of Strategic Services, Entry 211",None,"National Archives and Records Administration",None,
            "WN 20079; records a Wiley memorandum to Donovan dated February 16, 1942.",A),archival_identifier="RG 226, Entry 211, WN 20079"),
        source(P+"wiley-oss","https://www.cambridge.org/core/journals/journal-of-the-royal-musical-association/article/abs/hungarian-patriot-in-american-exile-bela-bartok-and-emigre-politics/CAD80DAF64F6846B1B66DAB7C13160E9",
            "A Hungarian Patriot in American Exile: Béla Bartók and Émigré Politics",None,"Journal of the Royal Musical Association","2019",
            "Note 41 cites a July 11, 1942 NARA memorandum to John C. Wiley as OSS Assistant Director.",C),
        source(P+"nsa-wild","https://www.nsa.gov/History/Cryptologic-History/Historical-Figures/Historical-Figures-View/Article/1643902/norman-wild/",
            "Norman Wild",None,"National Security Agency",None,"Namesake U.S. Army biography; no demonstrated link to this index filing.",A),
        source(P+"gazette-wild","https://www.thegazette.co.uk/London/issue/35005/page/6869/data.pdf#page=1",
            "The London Gazette, 3 December 1940",None,"The London Gazette","1940-12-03",
            "Printed p. 6869; same name in a British Army notice, unlinked to OSS.",A),
        source(P+"diary","https://www.pinecityhistory.com/uploads/2/1/5/2/21527228/carlemeierfiveyeardiary19401944_-_ver_2.pdf#page=154",
            "Carl Emeier Five-Year Diary, 1940–1944","Carl Emeier","Pine County Historical Society",None,
            "PDF image 154, name index. Minnesota namesake not matched to the printed OSS record.",C),
        source(P+"billboard","https://www.worldradiohistory.com/Archive-All-Music/Billboard/40s/1942/Billboard%201942-07-25.pdf#page=57",
            "Billboard, July 25, 1942",None,"Billboard / World Radio History","1942-07-25",
            "PDF image 57; fair listing for an unlinked Oliver Wilcox without middle initial.",C),
    ]
    reused={
        "uc-wight":"uc-wight-b1013","stern-wight":"stern-wight-b1013","afsa":"afsa-wiesner-b1013",
        "crimson43":"crimson-payson-wild-b1013","state":"state-wiley-b1013",
        "hall":"nara-text-message-ardelia-hall-part-i","field":"field-museum-news-february-1943-wilbur",
    }
    docs.extend(dict(prior_item(old,"sources",k),key=P+label) for label,k in reused.items())
    orgs=[existing_org(db,P+k,oid) for k,oid in (
        ("penn-museum","2a302514-388b-51b7-bb53-0a249ac972c5"),("penn","bcdeff1b-eed3-546e-9cb6-3cc58f6e1e4c"),
        ("naval-reserve","1b90fcf6-604d-588b-8a30-7bb08c930c6f"),("self-employed","2d0f4eae-d528-5d59-8b11-6660b1e4fa4a"),
        ("uva","f3baa7be-ba28-5bc2-b57d-0681447132d4"),("michigan","24ac156d-62e6-5107-a412-646391d990a2"),
        ("cfr","9244edb3-b1aa-546a-b280-a12d8ae26f8b"),("harvard","45ddf347-21c6-59f5-a8ae-517418adf941"),
        ("field","34f0b784-e740-56ea-aa08-2bc0f41a722f"),("columbia","87e3d52a-9ace-512a-9677-e966b7fbd5e5"),
        ("coi","70915c6a-2d7e-51e7-b1c5-55de6a714851"),("state","4d2fbb5f-218d-5445-b7b3-4c2fd22f0286"),
    )]
    orgs += [
        dict(key=P+"frankfurt",canonical_name="Afrika-Archiv, University of Frankfurt",historical_name="Afrika-Archiv der Universität Frankfurt",
             organization_type="university research archive",sector="academia_and_research",city="Frankfurt am Main",country="Germany",
             normalization_notes="Historical institutional form as described by FernUniversität Hagen; a later institute name is not substituted."),
        dict(key=P+"julian",canonical_name="Académie Julian",historical_name="Académie Julian",organization_type="art school",
             sector="academia_and_research",city="Paris",country="France"),
        organization(P+"wpf","World Peace Foundation","foundation","labor_nonprofit_and_religion",
                     normalization_notes="Board membership denotes trusteeship, not payroll employment."),
        organization(P+"winthrop","Winthrop House, Harvard University","university residential house",
                     city="Cambridge",state_or_region="Massachusetts",parent_organization_id="45ddf347-21c6-59f5-a8ae-517418adf941",
                     normalization_notes="A Harvard residential appointment, separate from the academic rank and not evidence of separate pay."),
    ]
    records={
        (503,8):[
            result("frankfurt","Afrika-Archiv der Universität Frankfurt","Research staff member","employment","high",B,
                "FernUniversität dates the work 1928–1935; exact contractual dates not verified.",EARLY,
                "Heinrich Wieschhoff worked as a research staff member for the University of Frankfurt's Afrika-Archiv from 1928 to 1935.",
                "Later archival descriptions corroborate the research connection without defining a second distinct employer.",
                ("hagen","frobenius"),start="1928",end="1935",location=("Frankfurt am Main",None,"Germany"),field="named"),
            result("penn","Anthropology Department, University of Pennsylvania","Anthropology instructor","employment","high",B,
                "Teaching reported in 1937–1941 by the Hagen study; Penn's later 1942–1947 listing does not specify the same post.",EARLY,
                "Wieschhoff taught anthropology at the University of Pennsylvania before the later museum curatorship.",
                "The dated earlier teaching is distinct from the museum post. The exact dates of the change and any overlap remain unverified.",
                ("fern-edition","hagen"),("penn","frobenius"),location=("Philadelphia","Pennsylvania","United States"),field="named"),
        ],
        (503,11):[
            result("michigan","Michigan State College","Undergraduate student","student","high",B,
                "Bachelor of Science in 1937; enrollment start not specified.",EARLY,
                "Wiesner earned his undergraduate degree at Michigan State College in 1937.",
                "Self-reported degree before Harvard and wartime employment; not a claim of employment.",
                ("adst","afsa"),end="1937",location=("East Lansing","Michigan","United States")),
            result("harvard","Harvard","Graduate student in European history","student","high",B,
                "Study during 1937–1942, as reported in the interview; no completed doctorate.",EARLY,
                "Wiesner pursued graduate work in European history at Harvard from 1937 to 1942, receiving a master's degree.",
                "The period of enrollment overlaps but is separate from his teaching fellowship.",
                ("adst","afsa"),start="1937",end="1942",location=("Cambridge","Massachusetts","United States")),
        ],
        (503,15):[
            result("uva","University of Virginia","Undergraduate student","student","high",B,
                "Undergraduate degree awarded in 1923.",EARLY,
                "Wight earned an undergraduate degree from the University of Virginia in 1923.",
                "This is an educational record before his Paris training and wartime service, not employment.",
                ("uc-wight","stern-wight"),end="1923",location=("Charlottesville","Virginia","United States")),
            result("julian","Académie Julian","Art student","student","high",C,
                "1923–1925, by year according to the gallery biography.",EARLY,
                "Wight pursued art study at the Académie Julian in Paris before returning to Massachusetts.",
                "The art school is an educational affiliation, not an employer or an immediate OSS predecessor.",
                ("stern-wight","uc-wight"),start="1923",end="1925",location=("Paris",None,"France")),
        ],
        (503,25):[
            result("columbia","Columbia University","Graduate student in Chinese history","student","high",B,
                "MA in 1933 and PhD in 1941; no continuous enrollment interval assumed.",EARLY,
                "Columbia records a master's degree in 1933 and a PhD in 1941 for Clarence Martin Wilbur.",
                "The degrees are separate from his museum employment, including documented overlap; no university job is assigned.",
                ("columbia","hall"),end="1941",location=("New York","New York","United States")),
        ],
        (503,37):[
            result("winthrop","Winthrop House","Acting master","professional_affiliation","high",C,
                "Appointed for the first half of academic year 1937–1938; exact dates not supplied.",EARLY,
                "While on Harvard's government faculty, Wild was appointed acting master of Winthrop House for the first half of 1937–1938.",
                "The 1937 appointment announcement establishes the residential assignment, not a separate employer or pay arrangement.",
                ("crimson37",),location=("Cambridge","Massachusetts","United States")),
            result("wpf","World Peace Foundation","Trustee","professional_affiliation","high",B,
                "Correspondence dated 1941–1942; dates of board membership not established.",OPEN,
                "The World Peace Foundation archive records trustee correspondence from Payson Wild.",
                "Trusteeship is an institutional role, not employment. The archived date range is not his tenure or the date of an OSS appointment.",
                ("wpf",),("crimson43",)),
        ],
        (503,46):[
            result("coi","Coordinator of Information","Member, Board of Analysts; Foreign Nationalities Branch organizer",
                "government_assignment","high",A,"Loan began August 1941; assistant director of successor organization documented by July 1942.",BOUNDED,
                "John Cooper Wiley was loaned to the Coordinator of Information in August 1941 and helped organize its Foreign Nationalities Branch.",
                "The official War Report and February 1942 memorandum establish the predecessor assignment; a July 1942 memorandum identifies him with OSS.",
                ("war-report","wiley-archives","wiley-oss"),("state",),start="1941-08",
                location=("Washington","District of Columbia","United States"),immediate=True),
        ],
    }
    refs={(503,8):("penn",),(503,11):("adst","afsa"),(503,15):("uc-wight","stern-wight"),
          (503,25):("hall","field","columbia"),(503,31):("billboard",),(503,33):("diary",),
          (503,36):("nsa-wild","gazette-wild"),(503,37):("crimson37","crimson43","wpf"),
          (503,46):("state","war-report","wiley-archives","wiley-oss")}
    variants={8:["Heinrich Albert Wieschhoff"],11:["Louis Arnold Wiesner"],15:["Frederick Stallknecht Wight"],
              25:["Clarence Martin Wilbur"],37:["Payson Sibley Wild Jr."],46:["John Cooper Wiley"]}
    batches=[]
    ids={}
    for page in (503,504):
        cases={r:(v[0],BOX,v[2],PRIOR_ATTEMPTS.get((p,r),1),v[3],v[4],
             variants.get(r) if p==503 else None,v[5],v[6],
             (("army","tech","codes") if (p,r) in {*PINS,*LITERALS,*PADDED,*MISSES} else ())
             +refs.get((p,r),()),records.get((p,r),[])) for (p,r),v in ROWS.items() if p==page}
        b=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=page,access_date=DATE,
                   reviewer="Before OSS: Box 836 official and institutional employment and assignment chronology")
        for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
            pos=(page,r)
            ids[pos]=u["person_id"]
            if pos in {(503,r) for r in (9,13,14,20,24,27,28,32,34,36,44,46)}:
                u["archival_review_priority"]="high"
            rejected=LITERALS.get(pos,0) if cases[r][5]==ARCHIVE else 0
            rejected=max(rejected,4) if pos==(503,46) else rejected
            a.update(key=P+f"p{page}-attempt-{r}",query_variant_type="box836_documentary_review",
                query_text=f'"{cases[r][0]}": printed p. {page} row {r}; exact and variant service names, pre-OSS occupation, directories and archival or institutional records.',
                rejection_reasons=ROWS[pos][5],candidate_sources_rejected=rejected+int(pos in {(503,24),(503,31),(503,33),(503,36)}))
        batches.append(b)
    b=batches[0]
    b["person_updates"].extend(batches[1]["person_updates"])
    b["research_attempts"].extend(batches[1]["research_attempts"])
    earlier_dates={P+label:prior_item(old,"sources",k)["access_date"] for label,k in reused.items()}
    for doc in b["sources"]:
        if doc["key"] in earlier_dates:
            doc["access_date"]=earlier_dates[doc["key"]]

    def amend(table,key,**fields):
        b[table].append(dict(prior_item(old,table,key),**fields))

    def links(*support,context=()):
        return [dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context]

    def revise(key,statement,match,timing,sources,**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=match,match_notes=match,temporal_assessment=timing,sources=sources,**fields)

    for r,k,description in (
        (10,"clifford-c-wiesen","checker"),(17,"russell-b-wight","secondary-school teacher or principal"),
        (22,"orvin-i-wikoff","motor-vehicle mechanic or repairman"),(26,"lawrence-l-wilbur-jr","actor or actress"),
        (31,"oliver-w-wilcox","machine-shop or related occupation, not elsewhere classified"),
        (33,"stanley-wilcox","secondary-school teacher or principal"),(38,"john-h-wilde","student"),
        (40,"forrest-g-wilder-jr","skilled bakery-products worker, not elsewhere classified"),(43,"charles-r-wilds","student"),
    ):
        _,date,code,layout=PINS[(503,r)]
        intake="Enlisted Reserve Corps intake" if layout==RES else "Army enlistment"
        timing=f"The {date} {intake} dates the category observation; it does not date a job, school departure, or OSS entry."
        amend("affiliations",k+"-army-occupation-b1013",end_date=None,date_precision=timing,
            pre_oss_temporal_basis=OPEN,research_notes=ROWS[503,r][5])
        revise(k+"-army-occupation-claim-b1013",
            f"The {date} {intake} records the civilian category {description} without naming an employer or school.",
            ROWS[503,r][5],timing,[
                dict(source_key=P+"army",locator_override=f"{date} {intake}; protected field withheld"),
                dict(source_key=P+"codes",locator_override=f"Historical code {code[0]}-{code[1:]}"),
                dict(source_key=P+"tech",support_type="context_only")])
    revise("john-a-wilbert-army-identifier-conflict-b1013","John A. Wilbert's exact protected comparison conflicts with the name on the Army card.",
           WILBERT,"Neither the February 1943 card nor the unlinked literal hits date his own earlier work.",links("index","army"))

    amend("affiliations","heinrich-wieschhoff-penn-museum-b1013",organization_key=P+"penn-museum",employer_name_status="named",
        start_date=None,end_date=None,immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=OPEN,
        date_precision="Curatorship and wartime OSS consultancy documented; appointment and departure dates not established.",research_notes=HEINRICH)
    revise("heinrich-wieschhoff-immediate-b1013","Wieschhoff held a curatorship of the African Section of the University Museum at Penn.",
           HEINRICH,"The evidence documents the post, not a direct transfer into OSS.",links("hagen","frobenius",context=("penn",)),
           claim_type="other_pre_oss_affiliation")
    revise("heinrich-wieschhoff-last-civilian-b1013","The museum's curatorship is not established as a distinct last civilian job ending before OSS.",
           HEINRICH,"The sequence and any overlap between the two jobs are open.",links("hagen","frobenius",context=("penn",)),
           claim_type="last_civilian_pre_service",publication_status="needs_review")

    for k,role,statement,dates in (
        ("immediate","naval-reserve","Frederick S. Wight served in the Naval Reserve before transferring to OSS after the Normandy landing.",
         "The 1942–1945 Reserve service and transfer sequence are documented, not the date of the immediate reassignment."),
        ("last-civilian","self-employed","Before Navy service, Wight supported himself with independent portrait painting and also pursued writing.",
         "The gallery chronology places portrait work before Navy service; its start and end are not exact."),
    ):
        changes=dict(end_date=None,date_precision=dates,research_notes=FRED)
        if role=="naval-reserve":
            changes["occupation"]="naval officer"
        amend("affiliations",f"frederick-wight-{role}-b1013",organization_key=P+role,**changes)
        revise(f"frederick-wight-{k}-b1013",statement,FRED,dates,links("uc-wight","stern-wight"))

    for key,kind in (("louis-wiesner-cfr-b1013","cfr"),("louis-wiesner-harvard-b1013","harvard")):
        amend("affiliations",key,organization_key=P+kind,employer_name_status="named",research_notes=LOUIS)
    for k,statement in (
        ("immediate","Wiesner worked as a research secretary in the Council on Foreign Relations' postwar-planning unit immediately before his OSS work."),
        ("last-civilian","The Council on Foreign Relations was Wiesner's last documented civilian employer before his OSS appointment."),
        ("harvard","Wiesner was a graduate assistant and teaching fellow at Harvard before joining the Council on Foreign Relations."),
    ):
        revise(f"louis-wiesner-{k}-b1013",statement,LOUIS,"AFSA dates the jobs by year; Wiesner's interview confirms the order.",
               links("afsa","adst") if k!="harvard" else links("afsa",context=("adst",)))

    amend("affiliations","c-martin-wilbur-field-museum",organization_key=P+"field",start_date="1936",end_date=None,
        employer_name_status="named",date_precision="Museum appointment starts in 1936 according to Columbia; OSS entry May 1943, curatorial separation not verified.",
        research_notes=MARTIN)
    revise("employment-c-martin-wilbur-field-museum","Wilbur worked as Field Museum curator of Chinese archaeology and ethnology before joining OSS in May 1943.",
           MARTIN,"Columbia's appointment span overlaps OSS service and is not evidence of a May 1943 museum end date.",links("field","hall","columbia"))

    amend("affiliations","payson-wild-harvard-b1013",organization_key=P+"harvard",employer_name_status="named",
        role_title="Government faculty; assistant professor in 1937, associate professor by 1943",
        date_precision="Specific faculty observations in February 1937 and March 1943; individual appointment interval not established.",
        pre_oss_temporal_basis=EARLY,claim_confidence="high",publication_status="published",research_notes=PAYSON)
    revise("payson-wild-harvard-claim-b1013","Payson Sibley Wild Jr. was a Harvard assistant professor of government in 1937 and associate professor by March 1943.",
           PAYSON,"The 1937 observation predates OSS; the 1943 posting does not independently establish when he first joined OSS.",
           links("crimson37","crimson43"),claim_confidence="high",publication_status="published")

    amend("affiliations","john-wiley-state-candidate-b1013",organization_key=P+"state",relationship_type="employment",employer_name_status="named",
           role_title="Career Foreign Service officer; minister to Latvia and Estonia",start_date=None,end_date=None,
           last_civilian_pre_service=True,pre_oss_temporal_basis=BOUNDED,identity_confidence=H,claim_confidence="high",
           date_precision="Left Riga in July 1940; the official OSS history records a COI loan in August 1941. Foreign Service separation is not implied.",
           publication_status="published",research_notes=WILEY)
    revise("john-wiley-state-candidate-identity-b1013","John C. Wiley is a high-confidence match to career diplomat John Cooper Wiley, documented in both COI and OSS.",
           WILEY,"The August 1941 COI loan and July 1942 OSS title bracket the change; no personnel-file number has been found.",
           links("index","war-report","state","wiley-oss"),claim_confidence="high",publication_status="published")
    revise("john-wiley-state-candidate-affiliation-b1013",
           "The U.S. Department of State employed Wiley as a career diplomat before his loan to the Coordinator of Information.",
           WILEY,"The Foreign Service was his prior civilian employer; the COI detail was the intervening assignment and does not establish separation from State.",
           links("state","war-report",context=("wiley-archives",)),claim_type="last_civilian_pre_service",claim_confidence="high",
           publication_status="published")
    b["claims"].append(dict(key=P+"norman-wild-candidates",person_id=ids[(503,36)],claim_type="identity",
        claim_text="Two same-name military biographies were reviewed and not attributed to the index filing.",
        evidence_paraphrase="An NSA profile identifies a U.S. Army entrant in 1944; a 1940 Gazette names a British officer. Neither establishes a link to the OSS entry.",
        identity_match_assessment=ROWS[503,36][5],match_notes=ROWS[503,36][5],
        temporal_assessment="Both are wartime observations but neither establishes a sequence into OSS.",
        source_quality=A,claim_confidence="low",publication_status="withheld_low_confidence",
        sources=links("nsa-wild","gazette-wild")))
    return EvidenceBundle.model_validate(b)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    args.output.write_text(bundle.model_dump_json(exclude_none=True,indent=2)+"\n",encoding="utf-8")
