"""Review Box 813: dated study and service, distinct filings, and Army-code limits."""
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
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import CON, CON_STATUS, DONE, F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, DATE, LOCATION, P = 813, "2026-12-07", "230/86/42/07", "b1550-box813-"
OUT = ROOT / f"research/evidence-box813-closeout_batch-1550_{DATE}.json"
OLD = ("evidence-page488-walker-to-wallace-review_batch-996_2026-11-03.json",
       "evidence-page489-wallace-to-walsh-review_batch-997_2026-11-03.json",
       "evidence-access-resolutions_batch-1270_2026-12-01.json")
EMP = "verified_employer_found"
TEMPORAL = "needs_temporal_review"

NEWTON = ("The December 1951 career statement and an earlier signed letter link the expanded name "
          "Robert Newton Walker to the nonshared indexed officer reference. His account specifies "
          "education, Wilson College teaching through 1941 and Army Military Intelligence Division "
          "service from 1941. It does not name an OSS accession date, issuing authority or individual transfer.")
RAYMOND = ("The protected March 1946 Army observation carries a different full name and postdates "
           "OSS. Eighteen literal name observations neither resolve the original conflict nor identify earlier work.")
SINCLAIR = ("The nonshared protected field, distinctive given name and surname match. The November 1940 "
            "Army record omits the middle initial. It documents enlisted Army service before OSS existed, "
            "but no unit, exact OSS transfer or named civilian employer.")
CURT = ("The protected Army card has the same given name, surname and private grade, but explicitly "
        "gives a different middle initial. Matching a common rank does not resolve that disagreement. "
        "The card's photography category is withheld pending a signed identity bridge.")
INOVAR = ("The nonshared protected field, surname and middle initial support the Inovar/Ingvar spelling "
          "link, but the Army entry is dated November 1945, after OSS dissolved. It cannot document "
          "pre-OSS employment, and the index spelling remains authoritative for this filing.")
MARCEL = ("A single literal Army observation is not a protected match. The distinct radio-inventor and "
          "other exact-name leads lack independent evidence of the indexed middle initial, wartime role or signed identity.")

ROWS = {
    (488,24): row("Mary Virginia Walker","A later nursing-faculty lead does not provide a dated earlier appointment or independently link the index filing.",
                  "Find the signed full name and earlier work before assigning any nursing role."),
    (488,25): coded("Morley Walker","The concordant November 1942 reserve observation records a student category. It does not identify a school, attendance dates or active-duty start.",
                    "Seek the signed school history, reserve-to-active assignment and first OSS posting.",prior=F),
    (488,26): row("Nora Walker","Common-name civilian and wartime leads do not supply two independent corroborators or an earlier workplace.",
                  "Check signed identity, independent locality or unit and a dated job.",status=ID),
    (488,27): row("Philip G Walker","The indexed captain is not independently connected to the British military namesake or any civilian record.",
                  "Verify branch, commission and original identity before following named employment leads.",status=ID),
    (488,28): row("Raymond E Walker",RAYMOND,"Compare the original protected field and independently corroborate the correct wartime unit and earlier work.",
                  prior=CON,old=CON_STATUS),
    (488,29): row("Reinhold Walker","The full-field comparison missed. Exact and variant name checks lack a signed wartime-to-civilian bridge.",
                  "Check the original protected field, signed spelling and dated earlier work."),
    (488,30): row("Richard J Walker","Twelve initialized Army observations do not establish which identity, if any, belongs to this filing.",
                  "Find the signed expansion and two matching service or civilian identifiers.",status=ID),
    (488,31): row("Robert N Walker",NEWTON,"Compare signed Army and OSS orders and Wilson College faculty records. Do not infer an immediate Army-to-OSS transfer.",
                  prior=H,old=EMP),
    (488,32): row("Robert M Walker","Two adjacent printed Robert M Walker filings remain distinct. This first filing has no concordant protected Army observation.",
                  "Compare both original jackets; the neighboring Army category is not transferable.",status=ID),
    (488,33): coded("Robert M Walker","The concordant November 1943 Army observation gives a secondary-school teaching category, not a school or work dates. It applies to this filing alone.",
                    "Find the signed school and actual work interval and compare the adjacent filing separately.",prior=F),
    (488,34): coded("Roy L Walker","The protected April 1942 Army record gives a general farm hands category, not a farm, owner or date of hire.",
                    "Locate the signed employer statement and any intervening duty.",prior=F),
    (488,35): row("Sinclair C Walker",SINCLAIR,"Find the full signed name, an actual acting engagement and the Army and OSS posting orders.",
                  prior=H,old=OCC,status=DONE),
    (488,36): row("T.E. Walker","The padded comparison missed; spaced initials do not establish a full identity or earlier work.",
                  "Read the signed expansion and original protected field, then find a corroborated job.",status=ID),
    (488,37): row("Vincent Walker","Literal and similar name leads do not give independently corroborated wartime identity and dated work.",
                  "Recover the signed full name and corroborating dated identifiers.",status=ID),
    (488,38): row("Wesley E Walker","The padded match missed. Two initialized Army leads do not link independently to this filing.",
                  "Verify the original protected spelling, unit and a dated employer.",status=ID),
    (488,39): row("William E Walker","The literal Army probe reached its common-name cap. The lieutenant-colonel grade does not by itself resolve namesakes.",
                  "Verify branch and commission, then seek independent dated civilian evidence.",status=ID),
    (488,40): row("Philip Walkley","A modern exact-name figure is chronologically incompatible. Earlier variants lack an independently signed link.",
                  "Obtain the eligible full signed identity and dated earlier role."),
    (488,41): row("Fred Wall Jr.","One literal Army observation does not establish the suffix and a protected or two-part identity bridge.",
                  "Find corroborating service identifiers and earlier work; check the original suffix.",status=ID),
    (488,42): coded("Robert B Wall","The concordant January 1944 Army observation records student status, not a school or enrollment dates.",
                    "Identify the school and dated education or work; do not infer a particular university.",prior=F),
    (488,43): row("Temple A Wall Jr.","Suffix-aware and expanded-name leads do not independently connect an earlier job or unit to this filing.",
                  "Check signed suffix, full name and two dated identifiers."),
    (488,44): row("Curt M Wallace",CURT,"Inspect the two signed spellings, protected field and earlier work before restoring the occupation claim.",
                  prior=H,old=OCC,identity=CON,status=CON_STATUS),
    (488,45): row("Dudley R Wallace","Exact and initialized names do not provide an independently linked earlier workplace.",
                  "Find an original signature, posting or appointment and a dated civilian source."),
    (488,46): row("Elery P Wallace","The protected comparison missed, and Elery/Ellery variants do not establish the indexed person or work.",
                  "Verify the original protected field and given name; keep printed Elery.",status=ID),
    (489,1): row("Inovar A Wallace",INOVAR,"Recover a signed wartime spelling and evidence of pre-OSS work or earlier service.",
                 prior=H,old=TEMPORAL,status=ARCHIVE),
    (489,2): row("Jean Browne Wallace","No signed wartime record independently ties the expanded name to an earlier employer. Family references supply neither identity proof nor work.",
                 "Seek the signed index counterpart and dated personal work, not evidence about relatives."),
    (489,3): row("John G Wallace","Four literal Army observations supply no independently corroborated name-to-filing bridge.",
                 "Require two separate identifiers before assigning any occupation or employer.",status=ID),
    (489,4): row("Lynn de G Wallace","Spacing, capitalization and expanded-initial variants did not establish a dated earlier employer.",
                 "Inspect original spacing and signed middle name before adopting any variant spelling."),
    (489,5): row("Marcel H Wallace",MARCEL,"Confirm the signed middle name and wartime linkage, then compare dated engineering and military records.",status=ID),
    (489,6): coded("Neville M Wallace","The protected October 1943 observation gives a sales-clerk category without a store, appointment or work interval.",
                   "Find the signed earlier workplace and service chronology.",prior=F),
    (489,7): coded("Owen M Wallace","The protected July 1943 observation gives a manufacturing foreman category without an identified works or employment dates.",
                   "Find the signed factory name, role dates and earliest military assignment.",prior=F),
}
PINS = {(p,r):(alignment,date,code,layout) for p,r,alignment,date,code,layout in (
    (488,25,"name_agrees","1942-11-10","992",RES), (488,28,"name_conflict","1946-03-28","010",ENTRY),
    (488,33,"name_agrees","1943-11-15","031",ENTRY), (488,34,"name_agrees","1942-04-28","316",ENTRY),
    (488,35,"surname_given_only","1940-11-25","002",ENTRY), (488,42,"name_agrees","1944-01-18","992",ENTRY),
    (488,44,"middle_disagreement","1943-07-27","056",ENTRY), (489,1,"name_conflict","1945-11-01","065",ENTRY),
    (489,6,"name_agrees","1943-10-05","170",ENTRY), (489,7,"name_agrees","1943-07-12","591",ENTRY),
)}
LITERALS = {(488,25):1,(488,28):18,(488,30):12,(488,31):6,(488,32):36,(488,33):36,(488,34):15,
            (488,38):2,(488,41):1,(488,42):5,(489,3):4,(489,5):1,(489,6):1,(489,7):2}
EXACT = frozenset({(488,29),(488,46)})
PADDED = frozenset({(488,36),(488,38)})
SATURATED = frozenset({(488,39)})
RANK = {(488,27):"Capt.",(488,39):"Lt. Col.",(488,44):"Pvt."}


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify_cohort(db,archive,box=BOX,location=LOCATION,
                  printed={pos:PrintedRow(v[0],v[1],RANK.get(pos,""),"") for pos,v in ROWS.items()},
                  pinned=PINS,literal=LITERALS,exact_misses=EXACT,padded_misses=PADDED,saturated=SATURATED,
                  spelling_checks={(488,28):("LONGO","GEORGE"),(488,35):("WALKER","SINCLAIR"),
                                   (488,44):("WALLACE","CURT","W"),(489,1):("WALLACE","INGVAR","A")})
    old = [load_old(name) for name in OLD]
    idx,army,tech,codes = official()
    docs = [dict(idx,key=P+f"index-{p}",stable_url=idx["stable_url"]+f"#page={p}",
                 locator=f"Box 813 printed filings on PDF page {p}; protected fields withheld.") for p in (488,489)]
    docs += [dict(army,key=P+"army",locator="Box 813 protected comparisons and bounded name probes."),
             dict(tech,key=P+"tech",locator="Distinguish enlistment and reserve layouts from work and OSS assignment dates."),
             dict(codes,key=P+"codes",locator="Code No. 30: civilian occupation categories do not name workplaces."),
             source(P+"school-history","https://home.army.mil/leavenworth/about/visitor-information/fort-leavenworth-history",
                    "History of Fort Leavenworth",None,"U.S. Army Fort Leavenworth",None,
                    "World War II Leaders and Mobilization: identifies Command and General Staff School as the wartime name.",A),
             source(P+"calendar","https://www.wilson.edu/yearbook-conococheague","Yearbook (Conococheague)",None,
                    "Wilson College",None,"Collection-level context only; it does not confirm an individual 1939 faculty appointment.",C),
             source(P+"patent","https://patents.google.com/patent/US2279151A/en","U.S. Patent 2,279,151",
                    "Marcel Wallace","United States Patent Office","1942-04-07",
                    "Candidate discovery only: names an inventor and an assignee, not the indexed middle initial or OSS relationship.",A)]
    for k in ("cv","letter","wilson-archive"):
        docs.append(dict(prior_item(old,"sources","b1270-p488-access-"+k),key=P+k))
    orgs = [existing_org(db,P+k,v) for k,v in (
        ("army","28a26f92-78af-5a1a-9c09-a843eb5975b4"),("johnstown","6722a734-c214-5c6c-afdc-9fc58e1bf4be"),
        ("uva","f3baa7be-ba28-5bc2-b57d-0681447132d4"),("pitt","5122f792-21b7-5a1f-9aee-db92c58f1dc7"),
        ("wilson","2d8a6d60-cae6-5ad5-a2be-11313fed9bad"),("mid","99e612f8-78db-54ca-a372-5be5e89e18f9"))]
    orgs.append(dict(key=P+"staff-school",canonical_name="Command and General Staff School",
                     historical_name="Command and General Staff School",aliases=["Command and General Staff College"],
                     organization_type="Army staff school",sector="military",city="Fort Leavenworth",state_or_region="Kansas",
                     country="United States",normalization_notes="Wartime title from U.S. Army history; Walker’s 1951 statement uses the later College name."))
    education = [
        result(org,as_found,role,"student","high",A,period,EARLY,statement,limit,("cv",),
               ("letter","school-history") if org=="staff-school" else ("letter",),end=end,location=loc)
        for org,as_found,role,period,statement,limit,end,loc in (
            ("johnstown","Johnstown High School","High school student","Reported schooling through 1929; entry date unstated.",
             "Walker’s career statement lists Johnstown public schooling through high school in 1929.",
             "Student status is distinct from his later teaching position at the same school.","1929",("Johnstown","Pennsylvania","United States")),
            ("uva","University of Virginia","Undergraduate student","B.S. reported in 1933; entry date unstated.",
             "Walker listed a University of Virginia B.S. in 1933.",
             "Degree is educational evidence, not university employment.","1933",("Charlottesville","Virginia","United States")),
            ("pitt","University of Pittsburgh","Graduate student","M.Ed. reported in 1937; entry date unstated.",
             "Walker listed a University of Pittsburgh M.Ed. in 1937.",
             "The degree does not imply employment or fix an interval separate from his teaching.","1937",("Pittsburgh","Pennsylvania","United States")),
            ("uva","University of Virginia","Doctoral student","Ph.D. reported in 1939; entry date unstated.",
             "Walker listed a University of Virginia Ph.D. in 1939.",
             "The doctorate is distinct from the separately reported research fellowship.","1939",("Charlottesville","Virginia","United States")),
            ("staff-school","Command and General Staff College","G-2 course participant","Three months in 1941; exact course dates unavailable.",
             "Walker listed three months of G-2 training at Fort Leavenworth in 1941.",
             "Training precedes OSS’s establishment, not necessarily Walker’s active-duty start or first intelligence assignment.",
             "1941",("Fort Leavenworth","Kansas","United States")),
        )]
    service = [result("army","U.S. Army","Army enlistment; unit not established","military_assignment","high",A,
                      "Entry observation on November 25, 1940; earlier service, initial unit and end date unstated.",EARLY,
                      "The matched Army observation places Sinclair Walker in enlisted service by November 25, 1940.",
                      "The observation predates OSS; it does not supply his assignment immediately before OSS.",
                      ("army",),("index-488","tech"),start="1940-11-25")]
    scope = PINS.keys() | LITERALS.keys() | EXACT | PADDED | SATURATED
    batch = dict(bundle_version=P+"v1",reviewer="Before OSS: Box 813 earlier study, service, civil work and identity",
                 sources=[dict(d,access_date=DATE) for d in docs],organizations=orgs,
                 affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for p in (488,489):
        cases = {}
        for (page,r),v in ROWS.items():
            if page != p:
                continue
            name,_,before,identity,status,note,follow = v
            pos = (page,r)
            context = ("army","tech","codes") if pos in scope else ()
            extra,variants = [],None
            if pos==(488,31):
                context += ("cv","letter","calendar","wilson-archive","school-history")
                extra,variants = education,["Robert Newton Walker"]
            if pos==(488,35):
                extra = service
            if pos==(489,5):
                context += ("patent",)
            cases[r] = (name,BOX,before,2 if pos==(488,31) else 1,identity,status,variants,note,follow,context,extra)
        sub = assemble(db,started,completed,[],[],cases,prefix=P,page=p,access_date=DATE)
        for r,u,a in zip(cases,sub["person_updates"],sub["research_attempts"],strict=True):
            status,note = cases[r][5],cases[r][7]
            if status in {ID,ARCHIVE,CON_STATUS}:
                u["archival_review_priority"] = "high"
            rejection = note
            if (p,r)==(489,5):
                rejection += " Patent US 2,279,151 establishes inventorship and assignment, not employment or the indexed identity."
            a.update(key=P+f"attempt-{p}-{r}",query_variant_type="box813_documentary_review",
                     query_text=f'"{cases[r][0]}": printed p. {p}/{r}; exact and variant identity and earlier work review.',
                     rejection_reasons=rejection,candidate_sources_rejected=int(status in {ID,CON_STATUS} or (p,r) in {(488,24),(488,40),(489,2)}))
        for table in ("affiliations","claims","person_updates","research_attempts"):
            batch[table].extend(sub[table])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,note,timing,main,context=(),**fields):
        cite = [dict(source_key=P+k) for k in main]
        cite += [dict(source_key=P+k,support_type="context_only") for k in context]
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=note,match_notes=note,temporal_assessment=timing,sources=cite,**fields)

    timing = "Army intake is the observation date; it is not a civilian work or school interval or an OSS assignment date."
    for p,r,slug,ver,category in (
        (488,25,"morley-walker",996,"student"),(488,33,"robert-m-walker",996,"secondary-school teacher or principal"),
        (488,34,"roy-l-walker",996,"farm hands, general farms"),(488,35,"sinclair-c-walker",996,"actors and actresses"),
        (488,42,"robert-b-wall",996,"student"),(489,6,"neville-m-wallace",997,"sales clerk"),
        (489,7,"owen-m-wallace",997,"manufacturing foreman"),
    ):
        note = ROWS[p,r][5]
        amend("affiliations",f"{slug}-army-occupation-b{ver}",end_date=None,
              relationship_type="student" if category=="student" else "unknown",pre_oss_temporal_basis=OPEN,
              date_precision=timing,research_notes=note)
        revise(f"occupation-{slug}-b{ver}",f"The protected Army observation dated {PINS[p,r][1]} records the category: {category}.",
               note,timing,("army","codes"),("tech",))
    amend("affiliations","curt-m-wallace-army-occupation-b996",occupation=None,end_date=None,relationship_type="unknown",
          pre_oss_temporal_basis=OPEN,identity_confidence=CON,claim_confidence="conflicting",
          publication_status="withheld_low_confidence",date_precision=timing,research_notes=CURT)
    revise("occupation-curt-m-wallace-b996","The disputed Army card cannot presently support an occupation for this filing.",
           CURT,timing,("army","index-488"),("codes","tech"),claim_confidence="conflicting",publication_status="withheld_low_confidence")
    revise("identity-curt-m-wallace-b996","The Army and index middle initials disagree.",CURT,
           "No validated earlier employment is derived from the disputed match.",("army","index-488"),("tech",),
           claim_confidence="conflicting",publication_status="conflicting")
    revise("conflict-raymond-walker-b996",RAYMOND,RAYMOND,"An incompatible post-OSS observation does not date earlier work.",
           ("index-488","army"),("tech",))
    revise("identity-inovar-wallace-b997","The protected comparison supports a probable transcription difference, not a verified earlier occupation.",
           INOVAR,"The Army observation postdates OSS’s dissolution.",("index-489","army"),("tech",))

    # Keep the verified employer and the broader military service account distinct.
    # Preserve the evidence statement's reported span, not an implied OSS transfer.
    for j,org,statement,limit in (
        (2,"uva","Walker reported a University of Virginia research fellowship from 1937 to 1939.",
         "The fellowship is separate from his degree; no employment contract or salary is reported."),
        (3,"wilson","Walker reported a Wilson College assistant professorship from 1939 to 1941, before the Army staff period.",
         "Last civilian employer documented before the reported Army staff period. The exact separation and active-duty dates are not stated."),
        (4,"mid","Walker reported Army Military Intelligence Division staff service beginning in 1941.",
         "The stated 1941–1945 span overlaps OSS. It does not establish uninterrupted duty, an effective OSS transfer date or the immediate predecessor."),
    ):
        key=f"b1270-p488-access-31-{j}"
        amend("affiliations",key,organization_key=P+org,research_notes=limit)
        revise(key+"-claim",statement,NEWTON,limit,("cv",),("letter",))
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
