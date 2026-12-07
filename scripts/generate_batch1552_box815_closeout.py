"""Review Box 815 and distinguish academic, government and military roles."""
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
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import CON, CON_STATUS, DONE, F, Q, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, DATE, LOCATION, P = 815, "2026-12-07", "230/86/42/07", "b1552-box815-"
OUT = ROOT / f"research/evidence-box815-closeout_batch-1552_{DATE}.json"
OLD = ("evidence-page489-walsh-to-walters-review_batch-998_2026-11-03.json",
       "evidence-page490-walters-to-warburton-review_batch-999_2026-11-03.json")
EARLIER = "documented_prewar_employer_found"

WAPLES = ("The published archival study cites the Box 815 personnel file and dates the 1944 OSS transfer. "
          "Tufts’s faculty yearbook, a federal directory, a dissertation and Chicago records document the academic "
          "sequence. OWI and later stateside Army training assignments are separate from Chicago employment. "
          "The exact last Army unit and transfer order remain unverified.")
WANVIG = ("The Army histories and the Garden City roster agree in the unusual full name and document separate "
          "interwar public roles. These sources do not independently tie the colonel’s signed identity to the OSS filing. "
          "The identity remains probable and an insurance-employer lead is not verified.")
WALUKINAS = ("The same protected index field is printed on materially different Walukinas and Wolverton filings. "
             "The Army observation omits the indexed middle initial. The shared field does not uniquely attribute "
             "any occupation or appointment to either filing.")
WAMPLER = ("The scholarly history agrees in full name and major grade and documents the OSS posting in Kunming. "
           "The shortened comparison missed; the two Army name literals do not establish earlier work or duty.")
WALTZ = ("A nonshared protected field and full indexed name agree with the January 1944 Army observation. "
         "The civilian category is not interpretable as an occupation; the card does not give an earlier named employer.")
WANAMAKER = ("The concordant December 1941 Army observation places the indexed person in enlisted service "
             "before formal OSS establishment, but names neither the unit nor his civilian occupation or employer.")
ROWS = {
    (487,37): row("Robert G Waldman","The incomplete move annotation and one initialized Army observation do not establish a signed identity, origin or earlier employer.",
                 "Check the isolated Box 815 jacket and its archival cross-reference before assigning a name expansion.",status=ID),
    (489,43): coded("Carroll R Walters","The concordant November 1942 Army observation gives a general farm-hand category, not a named farm or job dates.",
                    "Find the original work statement and earliest service orders.",prior=F),
    (489,44): row("George T Walters","Four initialized Army observations and a Canadian fair reference lack a signed connection to this filing.",
                  "Require independently dated identity markers before using any work or travel record.",status=ID),
    (489,45): row("Lawrence T Walters","One literal Army observation and unrelated modern workplace references are not an independently dated identity bridge.",
                  "Recover signed middle name, service record and earlier occupation.",status=ID),
    (489,46): row("Lenore B Walters","Exact-name and punctuation variants have not established an independent earlier employer or signed wartime match.",
                  "Check the original signed name and dated civilian appointment."),
    (490,1): row("Robert E Walters","The protected comparison missed. Twenty-six literal Army observations are not interchangeable.",
                 "Inspect the original protected field and confirm two independent identity markers.",status=ID),
    (490,2): row("Thelma Walters","An uninitialized name and same-name civilian leads do not independently identify pre-OSS work.",
                 "Recover a signed expanded name, dated identity corroborator and job record.",status=ID),
    (490,4): coded("Alan T Walther","The concordant October 1942 Reserve observation gives a draftsman category, not a firm, specialty or work interval.",
                    "Separate Reserve entry, active-duty dates and his signed civilian role.",prior=F),
    (490,5): row("John J Walthers","One literal Army observation and Walters/Walther variants do not independently corroborate this plural-surname filing.",
                 "Check signed spelling, unit and dated workplace.",status=ID),
    (490,6): coded("Daniel W Walton","The concordant September 1942 observation gives a general farming category. It does not establish a farm name, ownership or employer.",
                    "Seek a signed employer or record of independent farming and earliest wartime assignment.",prior=F),
    (490,7): row("Gladys E Walton","Namesake obituary and directory results lack a signed wartime bridge or dated earlier workplace.",
                 "Find a historical signature and dated employment evidence."),
    (490,8): row("Lewis B Walton","Initialized namesakes do not supply two independent identifiers or an earlier job linked to this filing.",
                 "Verify full signed name and dated service or employment markers.",status=ID),
    (490,9): row("Marion C Walton","The unlinked Army literal does not establish age, identity, occupation or employer.",
                 "Find the signed full name and an independently matched wartime posting.",status=ID),
    (490,10): row("Wilson W Waltz",WALTZ,"Seek original records of civilian work and wartime transfer; do not decode an unreported occupation.",prior=F),
    (490,11): row("Joseph A Walukinas",WALUKINAS,"Compare the original signed jackets and index field before reassigning any service or occupation.",
                  prior=CON,old=CON_STATUS),
    (490,12): row("Leonard Walz","A full-field miss and similar names do not substantiate an earlier occupation or signed identity.",
                  "Preserve the spelling Walz and check the original protected field.",status=ID),
    (490,13): row("Robert E Wampler",WAMPLER,"Find the actual earlier unit or civilian employer in the signed personnel record.",prior=H),
    (490,14): row("Kenneth Wanamaker",WANAMAKER,"Check the wartime duty sequence and signed civilian history before assigning a job.",
                  prior=F,status=DONE),
    (490,15): coded("Rafael Wand","The protected August 1943 observation gives a broad textile-products category, not a named factory or work interval.",
                    "Seek the signed workplace, title and assignment.",prior=F),
    (490,16): row("Edward W Wank","A single literal observation and initialized variants do not corroborate a named workplace or wartime appointment.",
                  "Find two independent identity markers and exact earlier appointment.",status=ID),
    (490,17): row("Lucien H Wante","The padded comparison missed. A literal match is not proof of an earlier posting or employer.",
                  "Check the original field and expanded signed name.",status=ID),
    (490,18): row("John C Wantland","A 1941 directory salesman is an unbridged namesake. Newton R Wantland is separately indexed.",
                  "Compare the signed identity and dated work with independent corroboration.",status=ID),
    (490,19): coded("Newton R Wantland","The protected May 1944 observation gives a broad mechanic or repairman category. It does not name a shop or date the job.",
                    "Find the signed shop and earlier duty chronology.",prior=F),
    (490,20): row("James Wanveer","Distinctive full-name and spacing variants lack an independently linked wartime record or earlier workplace.",
                  "Check full signed spelling and employment statement."),
    (490,21): row("Harry F Wanvig",WANVIG,"Find the signed OSS linkage and contemporary insurance and municipal appointment records.",prior=Q),
    (490,22): row("Douglas Waples",WAPLES,"Compare the dated Army orders, 1944 transfer and university leave file before claiming an exact immediate predecessor.",
                  prior=H,old=EARLIER),
    (490,23): coded("John H Warburton","The protected May 1943 Army intake gives an attendant category, not a specific filling station or company.",
                    "Recover named earlier work and the first duty assignment.",prior=F),
}
PINS = {(p,r):(alignment,date,code,layout) for p,r,alignment,date,code,layout in (
    (489,43,"name_agrees","1942-11-18","316",ENTRY), (490,4,"name_agrees","1942-10-08","048",RES),
    (490,6,"name_agrees","1942-09-06","306",ENTRY), (490,10,"name_agrees","1944-01-03","999",ENTRY),
    (490,11,"surname_given_only","1943-06-23","963",ENTRY), (490,14,"name_agrees","1941-12-13","999",ENTRY),
    (490,15,"name_agrees","1943-08-31","627",ENTRY), (490,19,"name_agrees","1944-05-01","583",ENTRY),
    (490,23,"name_agrees","1943-05-14","760",ENTRY),
)}
LITERALS = {(487,37):1,(489,43):1,(489,44):4,(489,45):1,(490,1):26,(490,4):1,(490,5):1,
            (490,6):1,(490,9):1,(490,10):1,(490,13):2,(490,14):1,(490,15):1,
            (490,16):1,(490,17):1,(490,19):1,(490,23):3}
EXACT = frozenset({(490,1),(490,12)})
PADDED = frozenset({(490,13),(490,17)})
SHARED = frozenset({(490,11)})
FIELDS = {(487,37):("","? Move t"),(490,4):("T/5",""),(490,10):("Sgt.",""),
          (490,13):("Major",""),(490,23):("Cpl.","")}


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify_cohort(db,archive,box=BOX,location=LOCATION,
                  printed={pos:PrintedRow(v[0],v[1],*FIELDS.get(pos,("",""))) for pos,v in ROWS.items()},
                  pinned=PINS,literal=LITERALS,exact_misses=EXACT,padded_misses=PADDED,shared_matches=SHARED,
                  spelling_checks={(490,11):("WALUKINAS","JOSEPH")})
    old = [load_old(name) for name in OLD]
    idx,army,tech,codes = official()
    docs = [dict(idx,key=P+f"index-{p}",stable_url=idx["stable_url"]+f"#page={p}",
                 locator=f"Box 815 printed rows on PDF page {p}; protected fields withheld.") for p in (487,489,490)]
    docs += [dict(army,key=P+"army",locator="Box 815 protected enlistment and reserve comparisons and bounded name observations."),
             dict(tech,key=P+"tech",locator="Regular enlistment and Enlisted Reserve Corps layouts; intake dates are not job dates."),
             dict(codes,key=P+"codes",locator="Civilian code tables: broad work categories, blanks and uninterpreted observations are not employers.")]
    for k,v in (("jaworski","jaworski-waples-b999"),("ychicago-vp","uchicago-vp-waples-b999"),
                ("ychicago-library","uchicago-gls-waples-b999"),("order-of-battle","army-order-battle-wanvig-b999"),
                ("wampler","bartholomew-feis-wampler-b999")):
        docs.append(dict(prior_item(old,"sources",v),key=P+k))
    for k,url,title,author,publisher,date,locator,quality in (
        ("tufts","https://dl.tufts.edu/downloads/2r36vb15q?filename=7s75ds533.pdf#page=22",
         "The Jumbo, 1922","Tufts College yearbook staff","Tufts Digital Library","1922",
         "Douglas Waples’s faculty entry: appointment, prior posts, summer work and earned degrees.",B),
        ("directory","https://www.govinfo.gov/content/pkg/GOVPUB-I16-04e12f8a75bd47c055bb41a35b7993f2/pdf/GOVPUB-I16-04e12f8a75bd47c055bb41a35b7993f2.pdf#page=87",
         "Educational Directory, 1922–1923",None,"U.S. Bureau of Education","1922",
         "College departments of education table; Tufts College entry names Douglas Waples.",A),
        ("pittsburgh","https://etd.ohiolink.edu/acprod/odb_etd/ws/send_file/send?accession=osu1487252475683438&disposition=inline#page=164",
         "The Educational Contributions of W. W. Charters","Sheldon A. Rosenstock","The Ohio State University dissertation, OhioLINK","1983",
         "PDF image 164; Waples’s appointments at Tufts, Pittsburgh and Chicago; research and faculty context.",C),
        ("daily-iowan","https://dailyiowan.lib.uiowa.edu/DI/1929/di1929-10-04.pdf#page=1",
         "Waples Talks This Afternoon",None,"The Daily Iowan","1929-10-04",
         "Page 1; contemporary notice names Waples’s Chicago professorship and Graduate Library School administration.",C),
        ("jaworski-full","https://www.academia.edu/49018793/Goffmans_Interest_in_Spies_and_Espionage_The_University_of_Chicago_Context",
         "Goffman’s Interest in Spies and Espionage: The University of Chicago Context", "Gary D. Jaworski",
         "Symbolic Interaction; author’s reading copy","2020-07-09",
         "Waples wartime service section; cites indexed Box 815 file, discusses 1942 OWI, Army training and August 1944 OSS transfer.",C),
        ("trustees","https://gardencityny.net/DocumentCenter/View/363/Trustee-List-2021-PDF#page=2",
         "Village of Garden City: Trustee List",None,"Village of Garden City",None,
         "Second PDF page; Harry F. Wanvig listed for 1925–1927. No pay or specific additional office is established.",A),
    ):
        docs.append(source(P+k,url,title,author,publisher,date,locator,quality))
    orgs = [existing_org(db,P+k,v) for k,v in (
        ("army","28a26f92-78af-5a1a-9c09-a843eb5975b4"),("chicago","f2c878b0-ee44-573d-ab30-7e4282bc85e5"),
        ("tufts","14221e78-d406-5ac2-b1bb-225f6a46bf47"),("pitt","5122f792-21b7-5a1f-9aee-db92c58f1dc7"),
        ("radcliffe","8b718239-988a-55f0-a231-decd01eb0642"),("haverford","d1b84d97-8da1-58a3-acbb-4cc7c80c9c39"),
        ("harvard","2566673f-b5f3-5264-bbcf-482524c1e77e"),("penn","bcdeff1b-eed3-546e-9cb6-3cc58f6e1e4c"),
        ("regiment309","997b6acf-ac06-53d4-b1e1-608357ce42b3"),
    )]
    orgs.extend([
        dict(key=P+"gilman",canonical_name="Gilman School",historical_name="Gilman School",organization_type="school",
             sector="academia_and_research",city="Baltimore",state_or_region="Maryland",country="United States"),
        dict(key=P+"chautauqua",canonical_name="Chautauqua Institute",historical_name="Chautauqua Institute",
             organization_type="summer education institution",sector="academia_and_research",state_or_region="New York",
             country="United States",normalization_notes="Historical wording preserved from the yearbook; no modern relationship assumed."),
        dict(key=P+"owi-public",canonical_name="Office of War Information, Bureau of Public Inquiry",
             historical_name="Bureau of Public Inquiry, Office of War Information",organization_type="federal bureau",
             sector="federal_government",city="Washington",state_or_region="District of Columbia",country="United States",
             parent_organization_id="c48b74b9-1a67-5480-bb47-8dd73d10abf4"),
        dict(key=P+"garden-city",canonical_name="Village of Garden City",historical_name="Village of Garden City",
             organization_type="municipal government",sector="state_or_local_government",city="Garden City",
             state_or_region="New York",country="United States",normalization_notes="Municipal trustee is not necessarily a salaried post."),
    ])
    w = [
        result("gilman","Gilman School","Instructor","employment","high",B,
               "Reported academic appointment 1914–1916; months unknown.",EARLY,
               "Tufts’s 1922 faculty biography identifies Waples as a Gilman School instructor from 1914 to 1916.",
               "Earlier teaching, not the immediate predecessor.",("tufts",),start="1914",end="1916",
               location=("Baltimore","Maryland","United States"),field="named"),
        result("radcliffe","Radcliffe College","Academic affiliation; title not independently verified","professional_affiliation","high",B,
               "Reported academic affiliation in 1916–1917; months unknown.",EARLY,
               "The faculty biography lists Radcliffe College in Waples’s earlier academic history for 1916–1917.",
               "The listing does not repeat a formal title or state pay; do not conflate it with his Harvard degree.",
               ("tufts",),start="1916",end="1917",location=("Cambridge","Massachusetts","United States")),
        result("tufts","Tufts College","Assistant Professor of Education","employment","high",B,
               "Tufts appointment reported from 1920; scholarly chronology places the move to Pittsburgh in 1923.",EARLY,
               "The Tufts faculty yearbook names Waples as an assistant professor of education; the federal directory also lists him under Tufts.",
               "Earlier employment under the historical college name, not the immediate OSS predecessor.",
               ("tufts","directory","pittsburgh"),start="1920",end="1923",
               location=("Medford","Massachusetts","United States"),field="named"),
        result("chautauqua","Chautauqua Institute","Summer School of Education director","professional_affiliation","high",B,
               "Summer 1922; exact dates and compensation unknown.",EARLY,
               "The faculty biography lists Waples as summer education director at Chautauqua in 1922.",
               "A temporary named role is documented; a separate payroll relationship is not.",("tufts",),start="1922",end="1922",
               location=(None,"New York","United States")),
        result("pitt","University of Pittsburgh","Faculty member in secondary education","employment","high",C,
               "Academic employment reported from 1923 until the move to Chicago in 1925.",EARLY,
               "The Charters dissertation documents Waples’s University of Pittsburgh teaching after his Tufts appointment.",
               "Earlier university employment; exact title grade and additional offices not independently confirmed.",
               ("pittsburgh",),("tufts","daily-iowan"),start="1923",end="1925",
               location=("Pittsburgh","Pennsylvania","United States"),field="named"),
        result("owi-public","U.S. Office of War Information, Bureau of Public Inquiry","Bureau of Public Inquiry assignment",
               "government_assignment","high",C,
               "Wartime service began by August 1942; the account then places him at the Bureau in Washington.",EARLY,
               "Jaworski places Waples in the Office of War Information’s Bureau of Public Inquiry in 1942.",
               "Army training duty intervened before the documented OSS transfer; the OWI appointment and departure dates are unknown.",
               ("jaworski","jaworski-full"),start="1942",location=("Washington","District of Columbia","United States")),
        result("army","U.S. Army","Stateside Army training assignments; last unit unverified","military_assignment","high",C,
               "Commissioned in December 1942; stateside assignments precede the August 1944 OSS transfer.",EARLY,
               "The published account places Waples in Army training roles before assignment to OSS in August 1944.",
               "Documented prior Army service; the exact final unit and transfer order remain unverified.",
               ("jaworski","jaworski-full"),location=(None,None,"United States")),
    ]
    for key,n,degree,year,location in (
        ("haverford","Haverford College","Master’s student","1915",("Haverford","Pennsylvania","United States")),
        ("harvard","Harvard University","Master’s student","1917",("Cambridge","Massachusetts","United States")),
        ("penn","University of Pennsylvania","Doctoral student","1920",("Philadelphia","Pennsylvania","United States")),
    ):
        w.append(result(key,n,degree,"student","high",B,f"Reported degree in {year}; enrollment interval unstated.",EARLY,
                        f"Tufts’s faculty entry documents a graduate degree from {n} in {year}.",
                        "Education is not employment.",("tufts",),end=year,location=location))
    new = {
        (490,14):[result("army","U.S. Army","Army enlistment; unit not established","military_assignment","high",A,
                         "Enlistment observation on December 13, 1941; exact unit and end date unverified.",EARLY,
                         "The concordant Army observation places Kenneth Wanamaker in enlisted service by December 13, 1941.",
                         "Before formal OSS establishment; neither exact OSS transition nor prior job is given.",
                         ("army",),("index-490","tech"),start="1941-12-13")],
        (490,21):[result("garden-city","Village of Garden City","Village trustee","government_assignment","medium",A,
                         "Town roster reports 1925–1927; precise months unknown.",EARLY,
                         "The Garden City roster lists Harry F. Wanvig as a village trustee in 1925–1927.",
                         "Documented municipal role for the probable identity; not a paid employer or proof of the OSS linkage.",
                         ("trustees",),("order-of-battle",),start="1925",end="1927",
                         location=("Garden City","New York","United States"))],
        (490,22):w,
    }
    refs = {(490,13):("wampler",),(490,21):("order-of-battle","trustees"),
            (490,22):("jaworski","jaworski-full","ychicago-vp","ychicago-library","tufts","directory","pittsburgh","daily-iowan")}
    attempts_before = {(490,4):5}
    batch = dict(bundle_version=P+"v1",reviewer="Before OSS: Box 815 documented work, service and identity review",
                 sources=[dict(d,access_date=DATE) for d in docs],organizations=orgs,
                 affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for p in (487,489,490):
        cases = {}
        for (page,r),v in ROWS.items():
            if p!=page:
                continue
            name,_,before,identity,status,note,follow = v
            context = ("army","tech","codes") if (p,r) in PINS.keys()|LITERALS.keys()|EXACT|PADDED else ()
            cases[r] = (name,BOX,before,attempts_before.get((p,r),4 if p==490 else 1),identity,status,None,
                        note,follow,context+refs.get((p,r),()),new.get((p,r),[]))
        part = assemble(db,started,completed,[],[],cases,prefix=P,page=p,access_date=DATE)
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            status,note = cases[r][5],cases[r][7]
            if status in {ID,ARCHIVE,CON_STATUS}:
                u["archival_review_priority"] = "high"
            rejected = note
            if (p,r)==(490,21):
                rejected += " A family recollection supplied an insurance lead without an independent employer record or work dates."
            a.update(key=P+f"attempt-{p}-{r}",query_variant_type="box815_documentary_review",
                     query_text=f'"{cases[r][0]}": p. {p}/{r}; exact and variant identity, institutions, Army service and earlier work.',
                     rejection_reasons=rejected,candidate_sources_rejected=int(status in {ID,CON_STATUS} or (p,r)==(490,21)))
        for table in ("affiliations","claims","person_updates","research_attempts"):
            batch[table].extend(part[table])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,note,timing,main,context=(),**fields):
        sources = [dict(source_key=P+k) for k in main] + [dict(source_key=P+k,support_type="context_only") for k in context]
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=note,match_notes=note,temporal_assessment=timing,sources=sources,**fields)

    timing = "Army intake or reserve acceptance dates the observation; it is not a civilian job interval or OSS transfer date."
    for p,r,slug,v,category in (
        (489,43,"carroll-r-walters",998,"farm hands, general farms"),(490,4,"alan-t-walther",999,"draftsman"),
        (490,6,"daniel-w-walton",999,"general farmer"),(490,15,"rafael-wand",999,"textile-products fabrication"),
        (490,19,"newton-r-wantland",999,"mechanic or repairman, not elsewhere classified"),
        (490,23,"john-h-warburton",999,"filling-station or parking-lot attendant"),
    ):
        note = ROWS[p,r][5]
        amend("affiliations",f"{slug}-army-occupation-b{v}",end_date=None,relationship_type="unknown",
              pre_oss_temporal_basis=OPEN,date_precision=timing,research_notes=note)
        revise(f"occupation-{slug}-b{v}",f"The protected Army observation dated {PINS[p,r][1]} gives the category: {category}.",
               note,timing,("army","codes"),("tech",))
    revise("identity-wilson-w-waltz-b999","The nonshared Army comparison agrees with the indexed name.",WALTZ,
           "January 1944 intake does not date earlier civilian work.",("index-490","army"),("tech",))
    revise("identity-kenneth-wanamaker-b999","The nonshared comparison agrees with the indexed name.",WANAMAKER,
           "December 1941 Army intake precedes formal OSS establishment; earlier work remains unverified.",("index-490","army"),("tech",))
    revise("conflict-joseph-walukinas-b999",WALUKINAS,WALUKINAS,"The shared field cannot identify an earlier job or assignment.",
           ("index-490","army"),("tech",))
    revise("identity-robert-e-wampler-b999","The scholarly history identifies Major Robert E. Wampler in wartime OSS duty.",WAMPLER,
           "This supports wartime identity, not earlier employment or an OSS accession date.",("wampler",),("index-490","army"))
    amend("affiliations","harry-wanvig-309-field-artillery-b999",organization_key=P+"regiment309",research_notes=WANVIG)
    revise("identity-harry-f-wanvig-b999","Army and municipal records support a probable match for the unusually named candidate.",WANVIG,
           "Interwar postings do not establish the indexed wartime appointment.",("order-of-battle","trustees"),("index-490",))
    revise("assignment-harry-f-wanvig-b999","The Army history lists Col. Harry F. Wanvig as commander of the 309th Field Artillery Regiment.",WANVIG,
           "Command dated April 1926–October 1940 for the probable candidate.",("order-of-battle",),("trustees",))
    amend("affiliations","douglas-waples-university-chicago-b999",organization_key=P+"chicago",employer_name_status="named",
          start_date="1925",last_civilian_pre_service=True,
          date_precision="Chicago appointment began in 1925; wartime service began by August 1942. Exact leave date unverified.",
          research_notes=WAPLES)
    revise("identity-douglas-waples-b999","The archival study cites the Box 815 personnel file for Douglas Waples.",WAPLES,
           "University work predates wartime government and Army assignments and the August 1944 OSS transfer.",
           ("jaworski","jaworski-full"),("index-490","ychicago-vp"))
    revise("employment-douglas-waples-uchicago-b999",
           "Waples taught at the University of Chicago before beginning wartime service by August 1942.",WAPLES,
           "Last documented civilian employer before wartime assignment. OWI and Army service intervene before OSS.",
           ("jaworski","jaworski-full","pittsburgh","daily-iowan"),("ychicago-vp","ychicago-library"),
           claim_type="last_civilian_pre_service")
    EvidenceBundle.model_validate(batch)
    return batch


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-archive",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    cli.add_argument("--output",type=Path,default=OUT)
    args = cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
