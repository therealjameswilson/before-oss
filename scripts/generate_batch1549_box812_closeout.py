"""Review the 29 Box 812 filings without assigning work from same-name leads."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import CON, CON_STATUS, DONE, F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, DATE, LOCATION, P = 812, "2026-12-07", "230/86/42/06", "b1549-box812-"
OUT = ROOT / f"research/evidence-box812-closeout_batch-1549_{DATE}.json"
OLD = ("evidence-page487-waite-to-walk-review_batch-994_2026-11-03.json",
       "evidence-page488-walk-to-walker-review_batch-995_2026-11-03.json")
WALK = ("The Princeton memorial gives Richard David Walk's expanded name, Shattuck preparation, "
        "1942 Princeton class and wartime OSS service in Europe. The protected Army observation "
        "agrees apart from a given-name transcription difference, and carries code 000, not "
        "003 (architects). The two schools are education, not employers. Neither source establishes "
        "the effective date or assignment immediately preceding OSS duty.")
GORDON = ("The January 1943 protected Army observation carries a different name. Neither of the "
          "two literal name observations independently bridges the indexed filing to a civilian role. "
          "Do not assign the incompatible card's occupation to Gordon A Walker.")
HERMAN = ("The concordant March 1943 Army observation supplies a broad professional category only. "
          "A USDA report credits a Herman Walker Jr. to the Bureau of Agricultural Economics, "
          "and a State Department memorial places a same-name Foreign Service officer at State from "
          "1946. No signed cross-reference corroborates that the USDA author is the indexed OSS person.")

ROWS = {
    (487,42): row("Howard T Waldron", "Exact and initialized leads do not establish an earlier employer or a second identifier.",
                  "Find the signed full name and dated work statement."),
    (487,43): coded("James Waldron", "The concordant March 1945 Army intake records a public police and detectives category. It does not identify a department, municipality or job interval.",
                    "Seek the original employment statement and dated Army-to-OSS orders.", prior=F),
    (487,44): row("John Waldron", "A same-name Army observation is not a protected match; no two identifiers establish the earlier work.",
                  "Recover expanded name and an independently matched posting or dated workplace.", status=ID),
    (487,45): row("Thomas H Waldron", "The protected comparison missed. The initialized Army literal supplies no independent bridge to this filing.",
                  "Check the signed protected field and named civilian workplace.", status=ID),
    (487,46): row("Everett G Walk", "The initialized name and Walk and Walker variants yielded no earlier job securely linked to this filing.",
                  "Retain Walk as printed and obtain a signed name and dated earlier role."),
    (488,1): row("Richard D Walk", WALK, "Check original personnel orders for the exact pre-OSS assignment and any civilian work after graduation.",
                 prior=H, status=DONE),
    (488,2): row("Albert Walker", "Twenty-three literal Army observations and multiple civilian namesakes make a name-only allocation unsafe.",
                 "Require two independent identity markers before assigning work.", status=ID),
    (488,3): row("Alvin Walker", "The protected comparison missed; twelve literal Army observations are not interchangeable.",
                 "Compare the original protected field, signed identity and dated work.", status=ID),
    (488,4): row("Ann C Walker", "Neither expanded initials nor the nearby Ann and Anna filings establish an earlier workplace for this filing.",
                 "Find a signed expansion of C and a dated job; keep adjacent filings distinct."),
    (488,5): row("Ann Walker", "The uninitialized common name lacks corroboration. No occupation from Ann C Walker or Anna G Walker is carried over.",
                 "Find two independently corroborating identifiers and dated work.", status=ID),
    (488,6): row("Anna G Walker", "Anna and Ann variants do not establish a signed wartime identity or civilian appointment.",
                 "Compare the signed first and middle names and earlier work."),
    (488,7): row("Bette B Walker", "Bette, Betty and initialized versions did not secure a dated work-to-OSS link.",
                 "Verify the first name and middle name before adopting any variant."),
    (488,8): row("Burdeau Walker", "Neither the printed given name nor spacing variants supplied an independently linked earlier job.",
                 "Check the signed spelling as an identifier, not merely a presumed printing error."),
    (488,9): row("Charles S Walker Jr.", "The padded comparison missed. The same-name Army literal does not support applying its category to the indexed first lieutenant.",
                 "Check suffix and branch on the original commission or personnel order.", status=ID),
    (488,10): row("Charlotte F Walker", "The initialized name gives no corroborated wartime and dated civilian chronology.",
                  "Seek an original signed name and a dated civilian appointment."),
    (488,11): coded("Doyle E Walker", "The concordant November 1942 Army observation supplies a survey-assistant category, without a named organization or interval.",
                    "Find the signed survey employer and any first duty posting.", prior=F),
    (488,12): row("Earl E Walker", "The padded comparison missed; eleven literals do not corroborate the indexed first lieutenant.",
                  "Verify the protected field, branch, commission and named earlier work.", status=ID),
    (488,13): row("Eleanor Louise Walker", "The expanded and initialized names lack a corroborated dated work-to-OSS link.",
                  "Find the original full signature and recruitment or employer record."),
    (488,14): coded("Fred W Walker", "The concordant May 1943 Army observation supplies a general farm hand category, not a farm, owner or period. The other Fred Walker filing remains distinct.",
                    "Seek the signed farm employer or documented independent work.", prior=F),
    (488,15): row("Fred L Walker Jr.", "Two literals do not establish the indexed captain's branch and earlier workplace. Fred W and Fred L Jr. are not interchangeable.",
                  "Verify the suffix, branch and dated civilian history.", status=ID),
    (488,16): row("Gordon A Walker", GORDON, "Check the original protected field or correction, then require corroborated wartime identity and prior work.",
                  prior=CON, old=CON_STATUS),
    (488,17): coded("Herman Walker Jr.", HERMAN, "Compare the original personnel jacket with contemporary USDA staff records before assigning the Bureau affiliation.",
                    prior=F),
    (488,18): row("James Edward Walker", "One full-name Army observation lacks a protected match or a second corroborator for this filing.",
                  "Check signed identity, independently dated service and earlier work.", status=ID),
    (488,19): row("John C Walker", "The padded comparison missed. Forty literal observations do not establish which, if any, belongs to this filing.",
                  "Compare the original protected field and require a second independent match.", status=ID),
    (488,20): row("John W Walker", "The bounded Army scan reached its common-name cap; it did not establish either identity or the earlier workplace.",
                  "Recover expanded middle name and two distinct identity markers.", status=ID),
    (488,21): row("Joseph W Walker", "The protected comparison missed; the thirteen initialized Army observations do not supply independent corroboration.",
                  "Inspect the signed field and earlier occupation without transferring work from a namesake.", status=ID),
    (488,22): row("Lucy B Walker", "The initialized name did not yield an independently corroborated earlier role.",
                  "Check the signed name and recruiting or civilian appointment statement."),
    (488,23): row("Marjorie K Walker", "Variant spellings and initialized name leads do not tie a dated employer to this filing.",
                  "Seek the original signature, earliest OSS appointment and pre-service work."),
    (489,22): row("Ingrid Walot", "The page 489 filing says Walot and belongs to Box 812. Variant searches did not establish a wartime link, employer or a duplicate.",
                  "Check the original jacket for signed spelling and a dated earlier role; do not move the printed filing to the adjacent box."),
}
PINS = {(p,r):(alignment,date,code,ENTRY) for p,r,alignment,date,code in (
    (487,43,"name_agrees","1945-03-07","266"), (488,1,"name_conflict","1942-12-11","000"),
    (488,11,"name_agrees","1942-11-07","787"), (488,14,"name_agrees","1943-05-08","316"),
    (488,16,"name_conflict","1943-01-11","703"), (488,17,"name_agrees","1943-03-31","039"),
)}
LITERALS = {(487,44):1,(487,45):1,(488,2):23,(488,3):12,(488,9):1,(488,11):3,(488,12):11,
            (488,14):5,(488,15):2,(488,16):2,(488,17):1,(488,18):1,(488,19):40,(488,21):13}
EXACT = frozenset({(487,45),(488,3),(488,21)})
PADDED = frozenset({(488,9),(488,12),(488,19)})
SATURATED = frozenset({(488,20)})
RANK = {(488,9):"1st Lt.",(488,12):"1st Lt.",(488,15):"Capt."}


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify_cohort(
        db,archive,box=BOX,location=LOCATION,
        printed={pos:PrintedRow(v[0],v[1],RANK.get(pos,""),"") for pos,v in ROWS.items()},
        pinned=PINS,literal=LITERALS,exact_misses=EXACT,padded_misses=PADDED,saturated=SATURATED,
        spelling_checks={(488,1):("WALK","RRCHARD","D"),(488,16):("KRAUSS","WILLIAM","N")})
    old = [load_old(name) for name in OLD]
    idx,army,tech,codes = official()
    docs = [dict(idx,key=P+f"index-{p}",stable_url=idx["stable_url"]+f"#page={p}",
                 locator=f"Box 812 printed filings on PDF page {p}; protected fields withheld.")
            for p in (487,488,489)]
    docs += [dict(army,key=P+"army",locator="Box 812 protected comparisons and bounded literal probes."),
             dict(tech,key=P+"tech",locator="Army entry dates are observations, not civilian work dates."),
             dict(codes,key=P+"codes",locator="Code No. 30: historical civilian occupation; images 170 and 175 distinguish code 003 from 000."),
             source(P+"princeton","https://www.princeton.edu/~paw/archive_old/PAW98-99/15-0519/0519mem.html",
                    "Memorials: Richard David Walk ’42","The Class of 1942","Princeton Alumni Weekly",
                    "1999-05-19","Richard David Walk memorial; school preparation, Princeton education and wartime OSS service.",B),
             source(P+"usda","https://ageconsearch.umn.edu/nanna/record/329559/files/LandUseStateLegislation1941.pdf?registerDownload=1&version=1&withMetadata=0&withWatermark=0#page=99",
                    "State legislation for better land use: a special report",None,"U.S. Department of Agriculture",
                    None,"PDF image 99; candidate Herman Walker Jr. credited to the Bureau of Agricultural Economics. Not a signed OSS identity bridge.",A),
             source(P+"state","https://upload.wikimedia.org/wikipedia/commons/b/b0/State_1994-08-_Iss_380_%28IA_sim_state-magazine_1994-08_380%29.pdf#page=64",
                    "State Magazine: Herman Walker Jr.",None,"U.S. Department of State","1994-08",
                    "Printed p. 62, PDF image 64. The memorial dates entry to State to 1946; it does not establish a pre-OSS employer.",A)]
    orgs = [existing_org(db,P+k,v) for k,v in (
        ("princeton","035f5bf6-a40a-5856-9bc9-b4259907fda4"),("shattuck","310fdfb5-988c-5a49-a11b-e968ab6fd8d9"))]
    earlier = [
        result("shattuck","Shattuck School","Preparatory student","student","high",B,
               "Preceded his time at Princeton; enrollment interval not given.",EARLY,
               "The Princeton class memorial identifies Shattuck School as Walk's preparatory school.",
               "Educational affiliation, not employment; no precise attendance dates.",("princeton",),
               location=("Faribault","Minnesota","United States")),
        result("princeton","Princeton University","Undergraduate in public and international affairs","student","high",B,
               "Class of 1942; the memorial does not date matriculation or military transfer.",EARLY,
               "The Class of 1942 memorial documents Walk's Princeton studies and graduation before his wartime OSS service.",
               "Education, not a civilian job or proof of a direct transition to OSS.",("princeton",),end="1942",
               location=("Princeton","New Jersey","United States")),
    ]
    scope = PINS.keys() | LITERALS.keys() | EXACT | PADDED | SATURATED
    batch = dict(bundle_version=P+"v1",reviewer="Before OSS: Box 812 signed identity and earlier affiliations",
                 sources=[dict(d,access_date=DATE) for d in docs],organizations=orgs,
                 affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for p in (487,488,489):
        cases = {}
        for (page,r),v in ROWS.items():
            if page != p:
                continue
            name,_,before,identity,status,note,follow = v
            is_walk = (page,r)==(488,1)
            context = (("army","tech","codes") if (page,r) in scope else ())
            context += ("princeton",) if is_walk else ()
            context += ("usda","state") if (page,r)==(488,17) else ()
            cases[r] = (name,BOX,before,2 if is_walk else 1,identity,status,
                        ["Richard David Walk"] if is_walk else None,note,follow,context,earlier if is_walk else [])
        sub = assemble(db,started,completed,[],[],cases,prefix=P,page=p,access_date=DATE)
        for r,u,a in zip(cases,sub["person_updates"],sub["research_attempts"],strict=True):
            status,note = cases[r][5],cases[r][7]
            if status in {ID,ARCHIVE,CON_STATUS}:
                u["archival_review_priority"] = "high"
            a.update(key=P+f"attempt-{p}-{r}",query_variant_type="box812_documentary_review",
                     query_text=f'"{cases[r][0]}": printed p. {p}/{r}; exact and variant identity and earlier work review.',
                     rejection_reasons=note,candidate_sources_rejected=int(status in {ID,CON_STATUS} or (p,r) in {(488,1),(488,17)}))
        for table in ("affiliations","claims","person_updates","research_attempts"):
            batch[table].extend(sub[table])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,note,timing,main,context=(),**fields):
        cite = [dict(source_key=P+k) for k in main]
        cite += [dict(source_key=P+k,support_type="context_only") for k in context]
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=note,match_notes=note,temporal_assessment=timing,sources=cite,**fields)

    timing = "Army intake is the observation date; it is not a civilian employment interval or an OSS assignment date."
    for (p,r),affkey,claimkey,category in (
        ((487,43),"james-waldron-army-occupation-b994","occupation-james-waldron-b994","policemen and detectives, public service"),
        ((488,11),"doyle-e-walker-army-occupation-b995","occupation-doyle-e-walker-b995","chainmen, rodmen and axmen, surveying"),
        ((488,14),"fred-w-walker-army-occupation-b995","occupation-fred-w-walker-b995","farm hands, general farms"),
        ((488,17),"herman-walker-jr-army-occupation-b995","occupation-herman-walker-jr-b995","professional occupations, not elsewhere classified"),
    ):
        note = ROWS[p,r][5]
        amend("affiliations",affkey,end_date=None,relationship_type="unknown",pre_oss_temporal_basis=OPEN,
              date_precision=timing,research_notes=note)
        revise(claimkey,f"The protected Army observation dated {PINS[p,r][1]} records {category}.",
               note,timing,("army","codes"),("tech",))
    amend("affiliations","richard-d-walk-army-occupation-b995",occupation=None,end_date=None,relationship_type="unknown",
          pre_oss_temporal_basis=OPEN,claim_confidence="unresolved",publication_status="rejected",date_precision=timing,
          research_notes="The superseded architect decoding remains rejected; code 000 gives no supported civilian occupation.")
    revise("occupation-richard-d-walk-b995",
           "Code 000 does not support a civilian occupation; the superseded architect attribution remains rejected.",
           WALK,timing,("army","codes"),("tech","princeton"),claim_confidence="unresolved",publication_status="rejected")
    revise("conflict-gordon-walker-b995",GORDON,GORDON,"No work or unit chronology follows from an incompatible card.",
           ("index-488","army"),("tech",))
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
