"""Recheck the two index pages that make up Box 818."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, DATE, LOC, P = 818, "2026-12-07", "230/86/42/07", "b1555-box818-"
OUT = ROOT / f"research/evidence-box818-closeout_batch-1555_{DATE}.json"
OLD = (
    "evidence-page491-wargo-to-waters-review_batch-1001_2026-11-03.json",
    "evidence-page492-waters-to-watters-review_batch-1002_2026-11-03.json",
)
EMP = "verified_employer_found"
ABBOTT = ("The Eisenhower Library finding aid dates General Mills employment from 1937 with a wartime interruption. "
          "A trade profile and presidential statement date Navy service from 1942 to 1945; the obituary connects "
          "the Navy service to OSS Europe without identifying the first posting or date of the OSS detail.")
ARMITAGE = ("The February 1943 Congressional Record identifies Armitage Watkins with Overseas Publications, OWI. "
            "A 1946 letter places him at Ann Watkins literary agency; an earlier copyright correspondence lead "
            "does not identify the capacity or an employer. Neither the family relationship nor later agency work "
            "establishes pre-OSS employment. The order of OWI and OSS appointments is open.")
MARTIN = ("The 1949 confirmation list and later Ithaca directory point to a possible Army officer, but no wartime "
          "order or protected linkage joins those records to the indexed first lieutenant. A same-name "
          "person born in 1940 is too young to be this officer.")
AGNES = ("A retrospective local obituary for Agnes Wathley Kelly describes government employment without "
         "a start date or agency. It does not independently link her to the indexed filing or establish pre-OSS work.")
ROWS = {
    (491,31):row("John William Waser","The printed corporal grade and expanded name do not identify a separate pre-OSS job or unit.",
                 "Obtain the signed original, branch, and an independently dated job or unit."),
    (491,32):row("Abbott Washburn",ABBOTT,"Find the first posting, date of the Navy-to-OSS detail and named Navy unit.",prior=H,old=EMP),
    (491,33):row("Emlen D Washburn","No sourced pre-OSS workplace or military assignment is established for this initialized filing.",
                 "Check the signed middle name and earliest job or assignment. Do not borrow Abbott Washburn’s chronology."),
    (491,34):row("Arthur Washington","Thirteen unlinked literal Army leads do not clear the same-name identity threshold.",
                 "Use a signed full name, birth marker or original unit, and a dated corroborator.",status=ID),
    (491,35):row("Bushrod C Washington","A modern obituary for the initialized name does not give wartime service or an earlier workplace.",
                 "Recover a signed middle name and direct wartime marker before assigning a candidate.",status=ID),
    (491,36):row("Wilbert Washington","Five unlinked literal Army leads cannot establish earlier civilian work for the indexed filing.",
                 "Compare signed identity, wartime unit and a dated work statement.",status=ID),
    (491,37):row("John J Wask","The printed Navy rating denotes radioman second class, not an earlier civilian occupation. The padded Army comparison missed; a name-only Navy muster-roll preview gives no inspectable assignment.",
                 "Read the Navy muster roll and signed orders for first posting and pre-OSS status.",status=ID),
    (491,38):coded("Frank S Watanabe","A concordant Army entry dated October 1941 predates OSS formation. The sales-clerk category does not name a store or date the work.",
                   "Find signed employment and earliest wartime assignment; keep Howard and Kazumi separate.",prior=F),
    (491,39):coded("Howard T Watanabe","The concordant March 1943 Army entry records a general clerk category. Later civic mentions do not date a civilian job.",
                   "Find the signed earlier workplace and determine the order of Army entry and OSS duty.",prior=F),
    (491,40):row("Kazumi Watanabe","One literal Army lead does not establish which Kazumi Watanabe appears in the index or an employer.",
                 "Recover signed name and earlier employment; do not transfer Frank or Howard’s occupation.",status=ID),
    (491,41):row("Lucy E Waterman","The unnumbered initialized filing is not independently connected to a dated pre-OSS role.",
                 "Obtain the signed middle name and a dated work or wartime appointment record."),
    (491,42):coded("Richard E Waterman","The concordant November 1944 Army entry records student status without a school or attendance interval.",
                   "Find the named school and pre-OSS chronology without adopting namesake records.",prior=F),
    (491,43):row("Robert W Waterman","There is no signed linkage to a dated work source. The Robert P Waterman filing has a different initial and grade.",
                 "Check a signed full name and wartime appointment before using a matched occupation.",status=ID),
    (491,44):row("Robert P Waterman","The captain grade and two unlinked literal records do not establish his branch or earlier unit.",
                 "Find commissioned orders with full name and another identifier; keep Robert W Waterman separate.",status=ID),
    (491,45):row("Alexander Waters","Two unlinked literal Army leads do not identify an earlier workplace for this filing.",
                 "Require signed name and a dated counterpart to the indexed role.",status=ID),
    (491,46):row("Arthur R Waters","The padded Army comparison missed; the printed first lieutenant grade and one literal result do not place his prior unit.",
                 "Check the original protected field and then commissioned-officer orders.",status=ID),
    (492,1):coded("Donald O Waters","The concordant March 1943 observation codes elevator operation, not a named building or dated job.",
                  "Find a signed earlier employment statement and first wartime posting.",prior=F),
    (492,2):row("Freeman Waters","No independent dated earlier role is attributable to this unnumbered filing.",
                "Read the signed original for full name, appointment and earlier occupation."),
    (492,3):coded("John R Waters","The concordant June 1943 reserve record gives student status without the school or an active-duty date. Seven other literal leads are not linked.",
                  "Find the school and distinguish reserve entry from entry on active duty.",prior=F),
    (492,4):row("Lee W Waters","One unlinked literal result does not distinguish this filing from a namesake or date an earlier job.",
                "Seek signed middle name, wartime unit and dated earlier employment.",status=ID),
    (492,5):row("Louise V Waters","No inspectable earlier work document independently links this initialized name to the index.",
                "Recover the signed full name, recruiting context and dated civilian work."),
    (492,6):row("Martin J Waters Jr.",MARTIN,"Compare wartime orders and candidate file before using a military chronology.",status=ID),
    (492,7):row("William J Waters","The padded Army comparison missed. Eight unlinked literals are not a basis for a pre-OSS role.",
                "Check the protected field in the original, then branch and full name.",status=ID),
    (492,8):coded("John J Wathey","The concordant August 1943 record groups paymasters, payroll clerks and timekeepers without naming an employer.",
                  "Find the payroll office or other named employer and work dates.",prior=F),
    (492,9):row("Agnes M Wathley",AGNES,"Check signature, earliest government appointment and an independent name bridge.",status=ID),
    (492,10):row("Ann Watkins","A same-name literary agency proprietor is not independently linked to this filing. Adjacency to Armitage Watkins does not identify her.",
                 "Find the signed original and a separate dated corroborator before assigning agency work.",status=ID),
    (492,11):row("Armitage Watkins",ARMITAGE,"Read the original OWI and OSS appointments; inspect letterhead on prewar copyright correspondence.",prior=H),
    (492,12):coded("Arthur W Watkins","The concordant June 1942 Army entry reports a semiskilled bakery-products category, not a bakery, job span or transfer.",
                   "Find the named bakery or manufacturing employer and early service dates.",prior=F),
    (492,13):coded("Caryl J Watkins","The concordant June 1943 observation reports a wholesale manager category but gives no firm or employment dates.",
                   "Locate a signed earlier work statement and the first duty assignment.",prior=F),
    (492,14):row("Charles R Watkins","Nine unlinked literal Army observations and similar names do not establish a wartime or prewar role.",
                 "Obtain the signed middle name and two identity corroborators.",status=ID),
    (492,15):row("Elizabeth L Watkins","No dated earlier role is independently attributable to this initialized filing.",
                 "Check the signed name and dated civilian appointment or recruiting record."),
    (492,16):row("Ervine C Watkins","Ervin and Ervine spellings have not yielded a documented earlier workplace tied to this filing.",
                 "Verify the given-name spelling on the original before attributing earlier work."),
}
PINS = {pos:("name_agrees",date,code,layout) for pos,date,code,layout in (
    ((491,38),"1941-10-23","170",ENTRY),((491,39),"1943-03-24","104",ENTRY),
    ((491,42),"1944-11-03","992",ENTRY),((492,1),"1943-03-29","295",ENTRY),
    ((492,3),"1943-06-24","992",RES),((492,8),"1943-08-12","126",ENTRY),
    ((492,12),"1942-06-24","602",ENTRY),((492,13),"1943-06-18","073",ENTRY),
)}
LITERAL = {
    **{(491,r):n for r,n in ((34,13),(36,5),(38,3),(39,2),(40,1),(42,4),(44,2),(45,2),(46,1))},
    **{(492,r):n for r,n in ((1,1),(3,7),(4,1),(6,1),(7,8),(8,1),(12,2),(13,1),(14,9))},
}
PADDED = frozenset({(491,37),(491,46),(492,7)})
FIELDS = {(491,31):("Cpl.",""),(491,37):("RM2/c","Navy"),(491,44):("Capt.",""),
          (491,46):("1st Lt.",""),(492,6):("1st Lt.","")}


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    verify_cohort(db,archive,box=BOX,location=LOC,
        printed={pos:PrintedRow(v[0],v[1],*FIELDS.get(pos,("",""))) for pos,v in ROWS.items()},
        pinned=PINS,literal=LITERAL,padded_misses=PADDED)
    old=[load_old(path) for path in OLD]
    idx,army,tech,codes=official()
    docs=[dict(army,key=P+"army",locator="Protected Box 818 comparisons; no service identifiers published."),
          dict(tech,key=P+"tech",locator="Technical descriptions of Army entry and reserve layouts."),
          dict(codes,key=P+"codes",locator="Civilian occupational categories, not named employers.")]
    for k,key in (("eisenhower","eisenhower-abbott-washburn-b1001"),("washpost","washpost-abbott-washburn-b1001"),
                  ("cr","congressional-record-armitage-watkins-b1002"),("columbia","columbia-armitage-watkins-b1002")):
        docs.append(dict(prior_item(old,"sources",key),key=P+k))
    for k,url,title,publisher,date,locator,quality in (
        ("broadcast","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1975/1975-08-11-BC.pdf#page=57",
         "Three decades' background for Washburn's FCC post","Broadcasting","1975-08-11","PDF image 57; 1937 employment and 1942–1945 military interruption.",C),
        ("reagan","https://www.reaganlibrary.gov/archives/speech/accordance-personal-rank-ambassador-abbott-washburn-while-serving-region-2",
         "Accordance of the Personal Rank of Ambassador to Abbott Washburn","Ronald Reagan Presidential Library","1983-03-07","Biographical statement dates Navy service 1942–1945.",A),
        ("navy-rates","https://www.history.navy.mil/research/library/online-reading-room/title-list-alphabetically/u/uniforms-usnavy/insignias-us-navy-uniform.html",
         "Insignias U.S. Navy Uniform","Naval History and Heritage Command",None,"Enlisted ratings: radioman, including second class.",A),
        ("wathley","https://lakevillejournal.com/agnes-wathley-kelly","Agnes (Wathley) Kelly","The Lakeville Journal",None,
         "Retrospective obituary names government employment without wartime dates or agency.",C),
        ("martin-cr","https://www.govinfo.gov/content/pkg/GPO-CRECB-1949-pt1/pdf/GPO-CRECB-1949-pt1-10.pdf#page=25",
         "Congressional Record, Senate, 1949","U.S. Government Publishing Office","1949","Printed p. 504, column 3; possible officer candidate only.",A),
        ("martin-ithaca","https://www.tcpl.org/sites/default/files/content/archive/ICD_1968A-E.pdf#page=72",
         "Ithaca Directory, 1968","Tompkins County Public Library","1968","Printed p. 237, Cornell Military Science Department.",C),
        ("agency","https://aynrand.org/archives/letters/letter-221/?dpage=1","To Armitage Watkins, Letter 221",
         "Ayn Rand Archives","1946-05-28","Item 114_14x_004_001; the letter and its annotation document postwar agency work.",C),
    ):
        docs.append(source(P+k,url,title,None,publisher,date,locator,quality))
    docrefs={(491,32):("eisenhower","washpost","broadcast","reagan"),(491,37):("navy-rates",),
             (492,6):("martin-cr","martin-ithaca"),(492,9):("wathley",),(492,11):("cr","columbia","agency")}
    scope=PINS.keys() | LITERAL.keys() | PADDED
    orgs=[existing_org(db,key,oid) for key,oid in (
        (P+"early-army","28a26f92-78af-5a1a-9c09-a843eb5975b4"),
        ("us-navy-b1001","3960fa8e-a551-56cf-8305-b2b9e4961b9d"),
        ("general-mills-b1001","510706df-406b-55b7-bb4f-9766cc297391"),
        ("office-war-information-b1002","d907505c-05ff-502a-810c-e6189e186543"),
    )]
    frank=result("early-army","U.S. Army","Enlisted Army service","military_assignment","high",A,
          "October 1941 Army entry; end date and unit unspecified.",EARLY,
          "The concordant record dates Army entry to October 23, 1941, before the OSS was established.",
          "Earlier branch-level service only; no first unit or exact later assignment follows from the record.",
          ("army",),("tech",),start="1941-10-23",location=(None,None,"United States"))

    batch=None
    for page in (491,492):
        index=dict(idx,key=P+"index",stable_url=idx["stable_url"]+f"#page={page}",
                   locator=f"Printed Box 818 filings on page {page}; protected fields withheld.")
        cases={}
        for pos,v in ROWS.items():
            if pos[0]!=page:
                continue
            r=pos[1]
            cases[r]=(v[0],BOX,v[2],1,v[3],v[4],["Abbott McConnell Washburn"] if pos==(491,32) else None,v[5],v[6],
                (("army","codes","tech") if pos in scope else ())+docrefs.get(pos,()),[frank] if pos==(491,38) else [])
        part=assemble(db,started,completed,[index,*docs],orgs,cases,prefix=P,page=page,access_date=DATE,
                      reviewer="Before OSS: Box 818 entry dates, earlier work and identity limits")
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            if cases[r][5] in {ARCHIVE,ID}:
                u["archival_review_priority"]="high"
            a.update(query_variant_type="box818_documentary_review",
                query_text=f'"{cases[r][0]}": p. {page}/{r}; earlier-work and wartime-source and spelling checks.',
                rejection_reasons=cases[r][7],candidate_sources_rejected=int(cases[r][5]==ID or (page,r)==(492,11)))
        if batch is None:
            batch=part
        else:
            batch["sources"].append(dict(index,key=P+"index-492",access_date=DATE))
            for key in ("affiliations","claims","person_updates","research_attempts"):
                batch[key].extend(part[key])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,note,timing,main,context=()):
        links=[dict(source_key=P+k) for k in main]
        links.extend(dict(source_key=P+k,support_type="context_only") for k in context)
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=note,match_notes=note,temporal_assessment=timing,sources=links)

    for pos,slug,category in (
        ((491,38),"frank-s-watanabe","sales clerk"),((491,39),"howard-t-watanabe","general clerk"),
        ((491,42),"richard-e-waterman","student"),((492,1),"donald-o-waters","elevator operator"),
        ((492,3),"john-r-waters","student"),((492,8),"john-j-wathey","paymaster, payroll clerk or timekeeper"),
        ((492,12),"arthur-w-watkins","semiskilled bakery-products worker"),((492,13),"caryl-j-watkins","wholesale manager"),
    ):
        suffix="b1001" if pos[0]==491 else "b1002"
        timing="An Army entry observation is not a civilian end date, named workplace, or OSS transfer date."
        amend("affiliations",f"{slug}-army-occupation-{suffix}",end_date=None,date_precision=timing,
              pre_oss_temporal_basis=EARLY if pos==(491,38) else OPEN,research_notes=ROWS[pos][5])
        revise(f"occupation-{slug}-{suffix}",f"The concordant Army observation dated {PINS[pos][1]} records the category: {category}.",
               ROWS[pos][5],timing,("army","codes"),("tech",))
    amend("affiliations","abbott-washburn-general-mills-b1001",employer_name_status="named",end_date="1942",
          date_precision="Pre-service employment 1937–1942 at year precision; the 1942 interruption was not a final departure.",
          research_notes=ABBOTT)
    revise("last-civilian-abbott-washburn-general-mills-b1001","Washburn joined the General Mills public services office in 1937 and left active civilian work for wartime Navy service in 1942.",
           ABBOTT,"The finding aid documents the interruption, and the trade profile gives the year, not a day or month.",("eisenhower","broadcast"),("reagan",))
    amend("affiliations","abbott-washburn-navy-b1001",start_date="1942",
          date_precision="Navy service started in 1942; the date and unit of the later OSS detail are unspecified.",research_notes=ABBOTT)
    revise("immediate-abbott-washburn-navy-b1001","The obituary reports that Washburn was assigned to the OSS in Europe while serving in the Navy.",
           ABBOTT,"The Navy branch is documented; the prior posting and exact transition date are not.",("washpost","reagan"),("broadcast",))
    amend("affiliations","armitage-watkins-owi-b1002",research_notes=ARMITAGE)
    revise("affiliation-armitage-watkins-owi-b1002","In February 1943 the Senate record identified Watkins with Overseas Publications, Office of War Information.",
           ARMITAGE,"A dated OWI observation, not the start, end, or sequence with OSS.",("cr",),("columbia","agency"))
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
