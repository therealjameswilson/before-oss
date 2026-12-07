"""Review Box 816 academic, mission and Army evidence with chronological limits."""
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

BOX, DATE, LOCATION, P = 816, "2026-12-07", "230/86/42/07", "b1553-box816-"
OUT = ROOT / f"research/evidence-box816-closeout_batch-1553_{DATE}.json"
OLD = ("evidence-page490-ward-to-warfield-review_batch-1000_2026-11-03.json",
       "evidence-page491-wargo-to-waters-review_batch-1001_2026-11-03.json")
EARLIER = "documented_prewar_employer_found"
EMP = "verified_employer_found"

WARD = ("The 1945 profile, Amherst memorial and American Historical Association career account connect Paul Langdon "
        "Ward to the indexed OSS historian. His academic degrees, Harvard and Radcliffe teaching, and 1941–1942 "
        "Russell Sage College appointment are distinct. Russell Sage is the last documented civilian employer; the "
        "combined OSS and State Department dates do not establish the sequence of his first federal appointments.")
WARFIELD = ("The Virginia United Methodist Conference memorial and denominational archive document Gaither Postley "
            "Warfield’s prewar church and missionary work, including a paid assistant pastor appointment and service "
            "in Poland. The later Board of Missions period is not proof of an exact OSS transfer or a paid role at that Board.")
WARGO = ("The nonshared protected Army field points to Stephan J. Wargo. A separately published obituary uses Stephen J. "
         "Wargo and independently agrees on birth year, state and WWII Army service. The records support the spelling "
         "match without establishing an employer: the named jobs in the obituary are undated.")
JEAN = ("The protected December 1942 Army card names John Ward, materially different from the printed Jean E Ward. "
        "One initialized literal is not an independent bridge. No occupation or duty is transferred.")
WAREHAM = ("The nonshared April 1942 Army match documents enlistment before formal OSS establishment and an electrician "
           "category. Neither observation names a civilian workplace, duty unit or exact OSS predecessor.")
WARDROP = ("The Princeton memorial and honor roll converge on Edmund D. Wardrop. A later FOIA request names the same "
           "candidate but is not an independent statement of OSS service. No signed link to this filing or employer is established.")

ROWS = {
    (490,24): row("Betty Lou Ward","Exact and initialized names do not identify a wartime appointment or a dated earlier job.",
                  "Find a signed name and contemporaneous employment or posting record."),
    (490,25): coded("Charles D Ward","The protected July 1942 Reserve observation gives an automobile-industry category, not a company, role or work interval.",
                    "Find the original factory or employer and active-duty start.",prior=F),
    (490,26): row("Francis R Ward","The padded field comparison missed. Three literal Army observations do not distinguish this filing or its earlier employment.",
                  "Check signed protected field, full name and independently dated work.",status=ID),
    (490,27): coded("Hugh C Ward Jr.","The printed civilian grade is separate from the concordant February 1943 Army occupation category. An actor category does not establish a performer credit or employer.",
                    "Find the original signature, any documented acting engagement, and the Army and OSS dates.",prior=F),
    (490,28): row("James R Ward","The padded match missed. The lieutenant grade, 37 literal Army observations and a same-name author are insufficient to identify the indexed person.",
                  "Require independently matched rank, unit or protected field and earlier work; do not assume the author is the officer.",status=ID),
    (490,29): row("Jean E Ward",JEAN,"Compare the original signed records and field before assigning military identity or civilian work.",
                  prior=CON,old=CON_STATUS),
    (490,30): row("Kathryn Ward","Same-name leads and spelling variants lack independent corroboration of this unnumbered filing or a dated job.",
                  "Find the full signed name, wartime link and earlier employment.",status=ID),
    (490,31): coded("Luther B Ward","The July 1944 record codes student status without a named school, enrollment dates or appointment chronology.",
                    "Locate the signed school history and earlier work, if any.",prior=F),
    (490,32): row("M. Eugene Ward","Expanding the printed initial or treating Eugene as the first given name does not establish an independent wartime identity.",
                  "Inspect the signed name, earliest OSS filing and dated civilian record."),
    (490,33): row("Mabel T Ward","The initialized name did not yield a dated workplace independently connected to this filing.",
                  "Find signed full name and an independently dated job."),
    (490,34): row("Malcolm C Ward","The padded comparison missed. One literal Army observation does not establish the indexed identity or a prior employer.",
                  "Verify the protected field and two independently dated markers.",status=ID),
    (490,35): row("Mary B Ward","The literal Army observation is not a protected match. Common-name leads do not establish identity or prior work.",
                  "Find two independent identity corroborators before adopting a work record.",status=ID),
    (490,36): row("Paul L Ward",WARD,"Seek the 1942 first federal appointment or personnel order; do not assume State Department employment preceded OSS.",
                  prior=H,old=EARLIER,status=EMP),
    (490,37): coded("Philip S Ward","The concordant November 1942 Reserve observation gives student status without a named school, active-duty date or earlier work.",
                    "Check original education and Reserve-to-active records.",prior=F),
    (490,38): coded("Robert L Ward","The protected August 1942 Army observation records a weigher category. The capped common-name scan supplies no extra employer evidence.",
                    "Find the signed workplace and earliest assignment; do not apply other literal cards.",prior=F),
    (490,39): row("Thomas N Ward","Two initialized Army observations do not establish a distinct wartime-to-civilian history for this unnumbered filing.",
                  "Find signed full name and two independent dated identifiers.",status=ID),
    (490,40): row("Edythe C Warden","Edythe and Edith leads lack a signed wartime connection or dated earlier employment for this filing.",
                  "Preserve the printed given name and corroborate actual prior work."),
    (490,41): row("Philip Wardner","Later English-teaching references are not evidence of pre-OSS employment or an independent wartime link.",
                  "Seek a prewar appointment and signed personnel record before adopting the school lead."),
    (490,42): row("Edmund D Wardrop",WARDROP,"Check the original signed commission and personnel jacket; obtain a dated earlier occupation.",
                  prior=Q),
    (490,43): row("Tom Karr Ware Jr.","The distinctive full name and suffix do not independently secure a wartime-to-employment bridge.",
                  "Verify the signed suffix, original work statement and corroborating identity records."),
    (490,44): row("Roscoe H Wareham",WAREHAM,"Find the named electrician employer and actual unit and transfer orders.",
                  prior=F,old=OCC,status=DONE),
    (490,45): coded("Peter P Warenzak","The protected May 1943 Army intake gives a broad manufacturing category without a named shop or work dates.",
                    "Seek the signed employer and earliest duty record.",prior=F),
    (490,46): row("Gaither P Warfield",WARFIELD,"Seek the original individual personnel jacket for earliest OSS date and the disposition of the Board of Missions role.",
                  prior=H,status=EARLIER),
    (491,1): row("Stephen J Wargo",WARGO,"Find a signed name cross-reference and dated employer or earlier job beyond the bare occupational category.",
                 prior=CON,old=CON_STATUS,identity=H,status=DONE),
    (491,2): row("Waldo W Waring","Rank-aware and initialized searches do not reliably link the captain to a dated earlier employer or posting.",
                 "Check branch, commission, signature and earlier work.",status=ID),
}
PINS = {(p,r):(match,date,code,layout) for p,r,match,date,code,layout in (
    (490,25,"name_agrees","1942-07-29","902",RES),(490,27,"name_agrees","1943-02-25","002",ENTRY),
    (490,29,"name_conflict","1942-12-04","685",ENTRY),(490,31,"name_agrees","1944-07-24","992",ENTRY),
    (490,37,"name_agrees","1942-11-07","992",RES),(490,38,"name_agrees","1942-08-07","145",ENTRY),
    (490,44,"name_agrees","1942-04-15","497",ENTRY),(490,45,"name_agrees","1943-05-07","963",ENTRY),
    (491,1,"name_conflict","1941-06-25","134",ENTRY),
)}
LITERALS = {(490,r):n for r,n in (
    (25,5),(26,3),(27,1),(28,37),(29,1),(31,2),(34,1),(35,1),(36,2),
    (37,1),(39,2),(42,1),(44,1),(45,1),
)}|{(491,1):4}
PADDED=frozenset({(490,26),(490,28),(490,34)})
SATURATED=frozenset({(490,38)})
RANKS={(490,27):"Civ.",(490,28):"1st Lt.",(490,42):"1st Lt.",(491,2):"Capt."}


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify_cohort(db,archive,box=BOX,location=LOCATION,
        printed={pos:PrintedRow(v[0],v[1],RANKS.get(pos,""),"") for pos,v in ROWS.items()},
        pinned=PINS,literal=LITERALS,padded_misses=PADDED,saturated=SATURATED,
        spelling_checks={(490,29):("WARD","JOHN"),(491,1):("WARGO","STEPHAN","J")},
        background_checks={(491,1):("14","11")})
    old = [load_old(name) for name in OLD]
    idx,army,tech,codes = official()
    docs = [dict(idx,key=P+f"index-{p}",stable_url=idx["stable_url"]+f"#page={p}",
                 locator=f"Printed Box 816 filings on PDF page {p}; protected fields withheld.") for p in (490,491)]
    docs += [dict(army,key=P+"army",locator="Box 816 nonshared protected comparisons and bounded name probes."),
             dict(tech,key=P+"tech",locator="Enlistment and Reserve observations are not work intervals or transfer orders."),
             dict(codes,key=P+"codes",locator="Code No. 30: occupational categories, including shipping and receiving clerks."),
             dict(codes,key=P+"birth-code",stable_url=codes["stable_url"]+"#page=157",
                  locator="PDF image 157, Code No. 70; state-of-birth field identification.")]
    for key,prior in (("living-church","living-church-paul-ward-b1000"),("warfield-memoir","vaumc-warfield-b1000"),
                      ("wardrop-paw","princeton-wardrop-b1000"),("wardrop-foia","cia-foia-wardrop-b1000"),
                      ("wardrop-roll","edgeworth-wardrop-b1000")):
        docs.append(dict(prior_item(old,"sources",prior),key=P+key))
    for k,url,title,author,publisher,date,loc,quality in (
        ("aha","https://www.historians.org/perspectives-article/paul-langdon-ward-1911-2005-march-2006/",
         "Paul Langdon Ward (1911–2005)",None,"American Historical Association","2006-03",
         "Education, Russell Sage College (1941–1942), and grouped OSS and State Department work (1942–1946).",B),
        ("amherst","https://www.amherst.edu/news/magazine/in_memory/1933/paulward",
         "Paul L. Ward ’33",None,"Amherst College",None,"Education, prewar Russell Sage teaching and OSS service.",B),
        ("album","https://missionalbums.gcah.org/items/show/43938","Mission Photograph Album: Portraits #05 Page 174",
         "Board of Missions of the Methodist Episcopal Church","General Commission on Archives and History",None,
         "Album portrait entry identifies Gaither Warfield; mission archive context, not a transfer order.",A),
        ("methodist-relief","https://catalog.gcah.org/downloads/records-of-the-united-methodist-committee-on-relief.pdf#page=4",
         "Guide to the Records of the United Methodist Committee on Relief",None,"General Commission on Archives and History",None,
         "Scope and content distinguishes Warfield’s mission to Poland from later relief administration.",A),
        ("hartley","https://oxford-institute.org/wp-content/uploads/2013/09/2013-5-hartley.pdf#page=19",
         "For the Relief of Human Suffering: The Methodist Committee for Overseas Relief",
         "Benjamin L. Hartley","Oxford Institute of Methodist Theological Studies","2013",
         "PDF image 19; distinguishes 1946 MCOR start from earlier ministry and mission work.",C),
        ("wargo-obit","https://www.newtownbee.com/04092004/stephen-j-wargo/","Stephen J. Wargo",None,"The Newtown Bee",
         "2004-04-09","Obituary independently corroborates the birth year, birth state and WWII Army service. Jobs are not dated.",C),
    ):
        docs.append(source(P+k,url,title,author,publisher,date,loc,quality))
    orgs = [existing_org(db,P+k,v) for k,v in (
        ("army","28a26f92-78af-5a1a-9c09-a843eb5975b4"),("amherst","4f158144-b353-5193-8278-33ac97a701e2"),
        ("harvard","45ddf347-21c6-59f5-a8ae-517418adf941"),("radcliffe","8b718239-988a-55f0-a231-decd01eb0642"),
        ("sage","3c93591c-b513-54c6-a225-7a1f18a3ca34"),("princeton","ad6bb38c-850a-50e4-b092-d33163c93875"),
        ("poland","fa96a3d4-6d4e-5d55-9647-e4cf78406021"),("board","382bdd89-d4a7-5d52-b31c-6d817a6c4287"),
    )]
    for k,name,kind,sector,city,region in (
        ("dickinson","Dickinson College","college","academia_and_research","Carlisle","Pennsylvania"),
        ("drew","Drew Theological Seminary","seminary","academia_and_research","Madison","New Jersey"),
        ("pauls","St. Paul’s Methodist Episcopal Church","church","labor_nonprofit_and_religion","New York","New York"),
        ("student-volunteer","Student Volunteer Movement","mission society","labor_nonprofit_and_religion",None,None),
        ("ymca","Young Men’s Christian Association","nonprofit association","labor_nonprofit_and_religion",None,None),
    ):
        orgs.append(dict(key=P+k,canonical_name=name,historical_name=name,organization_type=kind,
                         sector=sector,city=city,state_or_region=region,country="United States",
                         normalization_notes="Historical institution named in the conference memorial; no later successor assumed."))

    education = [result(k,name,role,"student","high",B,precision,EARLY,statement,limit,support,end=end,location=loc)
        for k,name,role,precision,statement,limit,support,end,loc in (
            ("amherst","Amherst College","Undergraduate student","B.A. reported in 1933; enrollment start unknown.",
             "The Amherst and AHA memorials report Ward’s Amherst degree in 1933.","Education, not an employer.",
             ("aha","amherst"),"1933",("Amherst","Massachusetts","United States")),
            ("harvard","Harvard University","Master’s student","M.A. reported in 1934; enrollment interval unknown.",
             "The AHA records Ward’s Harvard M.A. in 1934.","Distinct from the teaching role reported in The Living Church.",
             ("aha","living-church"),"1934",("Cambridge","Massachusetts","United States")),
            ("harvard","Harvard University","Doctoral student in history","Ph.D. reported in 1940; exact matriculation unstated.",
             "The AHA dates Ward’s Harvard history doctorate to 1940.","Degree evidence does not establish teaching dates.",
             ("aha","living-church"),"1940",("Cambridge","Massachusetts","United States")),
        )]
    warfield = [
        result("dickinson","Dickinson College","Undergraduate student","student","high",B,
               "Graduated in 1917; start date unstated.",EARLY,"The conference memorial records Warfield’s graduation in 1917.",
               "Education, separate from the honorary degree awarded later.",("warfield-memoir",),end="1917",
               location=("Carlisle","Pennsylvania","United States")),
        result("ymca","Y","Camp Hancock YMCA secretary","professional_affiliation","high",B,
               "After the 1917 graduation and before his First World War Army service; months unknown.",EARLY,
               "The conference memorial reports YMCA training and a YMCA secretary role at Camp Hancock.",
               "The camp is a work location; the text does not establish the exact YMCA hiring entity.",
               ("warfield-memoir",),location=("Augusta","Georgia","United States")),
        result("army","U.S. School of Military Aeronautics","U.S. Army aviation training and junior officer",
               "military_assignment","high",B,"First World War; commission resigned in 1919.",EARLY,
               "The church memorial records military aviation training and his commission before his 1919 resignation.",
               "Earlier military service, not a civilian aviation employer or his last assignment before OSS.",
               ("warfield-memoir",),end="1919",location=(None,None,"United States")),
        result("drew","Drew Theological Seminary","Seminary student","student","high",B,
               "Entered in 1920; graduation date unverified.",EARLY,
               "The church memorial dates Warfield’s entrance to Drew Theological Seminary to 1920.",
               "Student status, separate from the ministerial role held during his studies.",
               ("warfield-memoir",),start="1920",location=("Madison","New Jersey","United States")),
        result("pauls","St. Paul’s Methodist Episcopal Church","Assistant pastor","employment","high",B,
               "Two years during seminary studies, before the Poland appointment in 1924; exact months unknown.",EARLY,
               "The conference memorial identifies a two-year assistant pastor position at St. Paul’s while he financed his studies.",
               "Documented earlier paid ministry, not his final civilian role or an OSS predecessor.",
               ("warfield-memoir",),location=("New York","New York","United States"),field="named"),
        result("student-volunteer","Student Volunteer Movement","Traveling secretary at national headquarters",
               "professional_affiliation","high",B,"After seminary and before the 1924 Poland appointment; exact dates unverified.",EARLY,
               "The memorial records a traveling secretary role for the Student Volunteer Movement’s national headquarters.",
               "A named organizational role without an independently verified payroll relationship.",
               ("warfield-memoir",),location=(None,None,"United States")),
    ]
    earlier = {(490,36):education,(490,46):warfield}
    for p,r in ((490,44),(491,1)):
        _,date,_,_ = PINS[p,r]
        name = ROWS[p,r][0]
        earlier[p,r] = [result("army","U.S. Army","Army enlistment; unit not established","military_assignment","high",A,
            f"Intake observation on {date}; first unit and end date unverified.",EARLY,
            f"The accepted Army comparison places {name} in enlisted service by {date}.",
            "Before formal OSS establishment, but no direct OSS transfer or earlier civilian employer is established.",
            ("army",),("wargo-obit","birth-code","tech") if p==491 else ("index-490","tech"),
            start=date,location=(None,None,"United States"))]
    earlier[491,1].append(result(None,None,"Shipping or receiving clerk category","unknown","medium",A,
            "June 1941 Army observation; exact work dates unverified.",OPEN,
            "The June 1941 Army intake gives a shipping and receiving clerk category.",
            "An occupational code, not a company name, particular job or evidence that the later-reported jobs preceded OSS.",
            ("army","codes"),("wargo-obit","birth-code")))

    refs = {(490,36):("living-church","aha","amherst"),(490,42):("wardrop-paw","wardrop-roll","wardrop-foia"),
            (490,46):("warfield-memoir","album","methodist-relief","hartley"),(491,1):("wargo-obit","birth-code")}
    scope = PINS.keys()|LITERALS.keys()|PADDED|SATURATED
    batch = dict(bundle_version=P+"v1",reviewer="Before OSS: Box 816 teaching, mission work and identity chronology",
                 sources=[dict(d,access_date=DATE) for d in docs],organizations=orgs,
                 affiliations=[],claims=[],person_updates=[],research_attempts=[])
    variants = {(490,36):["Paul Langdon Ward"],(490,46):["Gaither Postley Warfield"],(491,1):["Stephan J. Wargo"]}
    for p in (490,491):
        cases = {}
        for (page,r),v in ROWS.items():
            if p != page:
                continue
            name,_,before,identity,status,note,follow = v
            context = ("army","tech","codes") if (p,r) in scope else ()
            cases[r] = (name,BOX,before,1,identity,status,variants.get((p,r)),note,follow,
                        context+refs.get((p,r),()),earlier.get((p,r),[]))
        part = assemble(db,started,completed,[],[],cases,prefix=P,page=p,access_date=DATE)
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            status,note = cases[r][5],cases[r][7]
            if status in {ID,ARCHIVE,CON_STATUS} or (p,r)==(490,46):
                u["archival_review_priority"] = "high"
            a.update(key=P+f"attempt-{p}-{r}",query_variant_type="box816_documentary_review",
                     query_text=f'"{cases[r][0]}": p. {p}/{r}; exact and expanded identity, institutional work and military comparison.',
                     rejection_reasons=note,candidate_sources_rejected=int(status in {ID,CON_STATUS} or (p,r) in {(490,41),(491,1)}))
        if p==491:
            occupation, = [a for a in part["affiliations"] if a["key"]==P+"1-2"]
            occupation["occupation"] = "shipping or receiving clerk"
            claim, = [c for c in part["claims"] if c["key"]==P+"1-2-claim"]
            claim["claim_type"] = "occupation"
        for table in ("affiliations","claims","person_updates","research_attempts"):
            batch[table].extend(part[table])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,note,timing,main,context=(),**fields):
        sources = [dict(source_key=P+k) for k in main]+[dict(source_key=P+k,support_type="context_only") for k in context]
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=note,match_notes=note,temporal_assessment=timing,sources=sources,**fields)

    timing = "Army enlistment or Reserve acceptance dates the observation; it does not date a job, enrollment or OSS posting."
    for r,slug,category in (
        (25,"charles-d-ward","automobile-manufacturing occupations, not elsewhere classified"),
        (27,"hugh-c-ward-jr","actors and actresses"),(31,"luther-b-ward","student"),(37,"philip-s-ward","student"),
        (38,"robert-l-ward","weigher"),(44,"roscoe-h-wareham","electrician"),
        (45,"peter-p-warenzak","nonprocess manufacturing occupations, not elsewhere classified"),
    ):
        note = ROWS[490,r][5]
        amend("affiliations",slug+"-army-occupation-b1000",end_date=None,
              relationship_type="student" if category=="student" else "unknown",
              date_precision=timing,pre_oss_temporal_basis=OPEN,research_notes=note)
        revise("occupation-"+slug+"-b1000",f"The protected Army observation dated {PINS[490,r][1]} gives the category: {category}.",
               note,timing,("army","codes"),("tech",))
    revise("conflict-jean-e-ward-b1000",JEAN,JEAN,"An incompatible observation does not give a verified employment date.",
           ("index-490","army"),("tech",))
    revise("conflict-stephen-wargo-b1001","Independent birth-year, state and Army-service evidence supports the Stephen/Stephan spelling match.",
           WARGO,"The 1941 Army observation is dated; the obituary’s work chronology is not.",
           ("index-491","army","birth-code","wargo-obit"),("tech",),claim_confidence="high",publication_status="published")

    for key in ("harvard","radcliffe"):
        amend("affiliations","paul-l-ward-"+key+"-b1000",organization_key=P+key,employer_name_status="named",
              date_precision="Earlier teaching reported in the 1945 profile; exact teaching dates and contract terms unstated.",
              research_notes=WARD)
        revise("employment-paul-l-ward-"+key+"-b1000",
               f"The 1945 profile lists Ward as an instructor and tutor in history at {key.title()}.",WARD,
               "The retrospective reports earlier teaching but not appointment dates; degrees are separate.",
               ("living-church",),("aha","amherst"))
    amend("affiliations","paul-l-ward-russell-sage-b1000",organization_key=P+"sage",employer_name_status="named",
          start_date="1941",end_date="1942",last_civilian_pre_service=True,claim_confidence="high",publication_status="published",
          date_precision="AHA dates Russell Sage 1941–1942; months and first federal effective date unstated.",research_notes=WARD)
    revise("employment-paul-l-ward-russell-sage-b1000","The AHA dates Ward’s history appointment at Russell Sage College to 1941–1942.",
           WARD,"Last documented civilian employer; exact OSS or State Department succession needs an appointment order.",
           ("living-church","aha","amherst"),claim_type="last_civilian_pre_service",claim_confidence="high",publication_status="published")
    revise("identity-paul-l-ward-b1000","The wartime profile and later institutional accounts identify Paul Langdon Ward as an OSS historian.",
           WARD,"The later accounts do not supply the exact federal accession chronology.",("living-church","aha","amherst"),("index-490",))

    amend("affiliations","edmund-d-wardrop-princeton-b1000",organization_key=P+"princeton",research_notes=WARDROP)
    revise("student-edmund-d-wardrop-princeton-b1000","The Princeton memorial reports a Class of 1934 affiliation for Edmund D. Wardrop.",
           WARDROP,"Student affiliation for the probable candidate; not employment or an OSS bridge.",
           ("wardrop-paw",),("wardrop-roll","wardrop-foia"))
    amend("affiliations","gaither-warfield-poland-b1000",organization_key=P+"poland",research_notes=WARFIELD,
          date_precision="Appointed to Poland in 1924; repatriated in 1942. Repatriation is not a verified assignment end date.",end_date=None)
    revise("affiliation-gaither-warfield-poland-b1000","The Methodist memorial dates Warfield’s Poland mission appointment to 1924.",
           WARFIELD,"The repatriation in 1942 does not date the last mission duty or OSS accession.",
           ("warfield-memoir","methodist-relief"),("album","hartley"))
    amend("affiliations","gaither-warfield-board-missions-b1000",organization_key=P+"board",research_notes=WARFIELD)
    revise("affiliation-gaither-warfield-board-missions-b1000","After repatriation Warfield served the Board of Missions until the separate 1946 relief appointment.",
           WARFIELD,"Wartime chronology overlaps OSS; the original OSS appointment and Board employment terms are unverified.",
           ("warfield-memoir","hartley"),("methodist-relief",))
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
