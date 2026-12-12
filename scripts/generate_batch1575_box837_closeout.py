"""Review Box 837 without converting intake observations into employment intervals."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1166_page256_documentary import assemble, result
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, PAGE, LOC, DATE, P = 837, 504, "230/86/43/03", "2026-12-12", "b1575-box837-"
OLD = "evidence-page504-wiley-to-williams-review_batch-1014_2026-11-04.json"
OUT = ROOT / f"research/evidence-box837-closeout_batch-1575_{DATE}.json"
OCC, DONE, FOUND = "occupation_only_found", "completed", "verified_employer_found"
BOUNDED, EXPLICIT = "strongly_date_bounded", "explicit_immediate"
MYRA_GROUP = "p504-myra-m-wilkens-wilkins-b837"
MYRA = ("Two unnumbered filings share a given name and initial but differ in surname spelling. "
        "No independent wartime identifier or dated prior work connects them.")
WOODROW = ("The wartime OSS Personnel Board and January 1942 Army intake agree with the protected index field. "
           "The board names the depot and March 1944 transfer, and describes civilian driving work; the Army "
           "intake records farm work. Neither identifies an employer or dates the order of the civilian roles.")
HUBERT = ("The index's name and captain grade agree with the institutional wartime account. The Federal "
          "Judicial Center's degrees and earlier federal jobs corroborate Will's own biographical note, "
          "and the university independently dates OSS recruitment to 1943.")
JUSTICE = ("The Federal Judicial Center dates the Justice Department Tax Division post to 1940–1941. "
           "Will's professional author note gives 1940–1942. The starting year and role agree; "
           "the departure year and possible overlap with the price-administration appointment are unknown.")
ALIEN = ("The official biography and Will's own account both place him with the Alien Property Custodian "
         "in 1943; university and judicial biographies place OSS recruitment in that year. This is the "
         "best-supported immediate and last identified civilian post, not a verified day or month of departure.")
ARMY_OCCUPATIONS = {
    14: ("william-d-wilkey", "stenographer or typist"),
    15: ("william-h-wilkie", "accountant or auditor"),
    20: ("woodrow-wilkins", "farm hand on a general farm"),
    25: ("thomas-r-wilkinson", "post office clerk"),
}
ROWS = {
    4: row("Ernest R Wilham", "The exact protected field did not match the Army dataset. An earlier namesake lead lacks a wartime link.",
           "Verify the signed name and protected field; seek the dated work history."),
    5: row("Phyllis Wilhide", "A same-name family compilation lacks independent OSS and pre-OSS employment corroboration.",
           "Recover the signed name and an independent connection to dated civilian work."),
    6: row("Myra M Wilkens", MYRA, "Compare signed forms from p. 504 rows 6 and 18 before considering a linkage; find any documented prior work.", prior="ambiguous"),
    7: row("William C Wilkenson", "Printed Wilkenson differs from Wilkinson in row 26. The similar initialized name and the other row's Army grade do not establish a link.",
           "Check signed spelling and independent service and work identifiers."),
    8: row("Charles A Wilkerson", "The padded field did not match. Five Army name literals and later namesakes do not resolve the indexed filing.",
           "Check the original protected field and distinguish the signed records before assigning earlier work."),
    9: row("Dewitt C Wilkerson Jr.", "The padded field did not match. A single Army name literal and a wartime newspaper lead do not independently link to the filing.",
           "Verify the suffix, exact field, dated wartime assignment and earlier work."),
    10: row("Eugene F Wilkerson", "The similarly initialized Ewell name and an aviation roster do not establish the indexed person's civilian work.",
            "Recover a signed name, service or recruiting link and dated civilian evidence."),
    11: row("James L Wilkerson Sr.", "The exact comparison missed. A literal Army card does not independently establish the suffix or civilian employment.",
            "Check the signed Sr. suffix, protected field, and civilian work statement."),
    12: row("Odean H Wilkerson", "The distinctive printed given name did not yield an independently corroborated service-to-work connection.",
            "Confirm the signed given name and any recorded earlier occupation."),
    13: row("John Wilkeson", "The padded field missed and one unlinked Army literal does not establish identity or earlier work.",
            "Verify the signed surname and protected field; require dated work evidence."),
    14: coded("William D Wilkey", "The concordant September 1942 Army card records stenographer or typist without naming an employer.",
              "Find the original employment statement and any dated office appointment.", prior=F),
    15: coded("William H Wilkie", "The concordant December 1942 reserve card records accountant or auditor. The other Army literals are not linked.",
              "Find the named employer and dates, and distinguish reserve intake from active entry.", prior=F),
    16: row("Julia C Wilkin", "The differently initialized Maryland record does not connect the indexed Julia C. to prior work.",
            "Verify the signed middle name and seek two independent identity corroborators."),
    17: row("Byron S Wilkins", "The padded Army comparison did not match. Further exact and variant searches did not connect dated earlier work to this filing.",
            "Verify the original protected field and service chronology before any further same-name assignment."),
    18: row("Myra M Wilkins", MYRA, "Compare signed forms from p. 504 rows 18 and 6 before considering a linkage; find any documented prior work.", prior="ambiguous"),
    19: row("Samuel D Wilkins", "The exact field did not match; a literal Army name card does not supply a corroborated civilian job.",
            "Check the original field and expand the initial only from a signed record."),
    20: row("Woodrow Wilkins", WOODROW, "Find the transfer order and a dated civilian statement naming any employer and ordering the earlier roles.",
            prior=F, old=OCC, status=DONE),
    21: row("Caroline T Wilkinson", "No independently corroborated link joins the exact initialized name to a dated institution or wartime assignment.",
            "Verify the signed name and recover dated affiliations from the indexed file."),
    22: row("Francis P Wilkinson", "A differently initialized postwar legal namesake cannot supply this person's pre-OSS work.",
            "Recover the signed middle name and independently identify any earlier posting or employer."),
    23: row("Irene M Wilkinson", "A World War I nursing candidate lacks a wartime bridge to the indexed filing or a corroborated immediate predecessor.",
            "Check signed name and wartime entry, and do not assume a connection to the earlier nursing candidate."),
    24: row("Robert J Wilkinson Jr.", "The padded field missed. The literal and differently initialized candidates do not corroborate the signed suffix or an employer.",
            "Verify the signed suffix and protected field and seek a dated civilian job."),
    25: coded("Thomas R Wilkinson", "The concordant March 1941 Army card records a post office clerk category without naming a department or office.",
              "Find a named and dated employer in a signed work history or appointment record.", prior=F),
    26: row("William C Wilkinson", "Four Army name literals are unlinked. A later naval namesake does not explain the printed Major grade or document earlier work.",
            "Identify the signed rank, branch, protected field and wartime sequence."),
    27: row("Hubert L Will", HUBERT, "Check exact OSS orders, the Tax Division departure date and any overlap with the 1942 OPA post.",
            prior=F, old=DONE, status=FOUND),
}
PINS = {(PAGE, n): ("name_agrees", date, category, event) for n, date, category, event in (
    (14,"1942-09-11","137",ENTRY), (15,"1942-12-04","001",RES),
    (20,"1942-01-07","316",ENTRY), (25,"1941-03-04","127",ENTRY),
)}
LITERALS = {(PAGE, n): count for n, count in {8:5,9:1,11:1,13:1,14:1,15:3,19:1,20:5,24:1,25:3,26:4}.items()}
PADDED = frozenset((PAGE,n) for n in (8,9,13,17,24,27))
EXACT = frozenset((PAGE,n) for n in (4,11,19))


def verify_box(db, archive):
    verify_cohort(db, archive, box=BOX, location=LOC,
                  printed={(PAGE,n):PrintedRow(v[0],v[1],{26:"Major",27:"Capt."}.get(n,""))
                           for n,v in ROWS.items()}, pinned=PINS, literal=LITERALS,
                  padded_misses=PADDED, exact_misses=EXACT)
    paired = db.execute("""
        SELECT p.person_id,p.possible_duplicate_group,coalesce(s.serial_number_normalized,'')=''
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE source_page=? AND source_row_number IN (6,18)
        ORDER BY source_row_number
    """,(PAGE,)).fetchall()
    if len({r[0] for r in paired}) != 2 or {r[1:] for r in paired} != {(MYRA_GROUP,1)}:
        raise ValueError("Recheck the two Myra filings and their unresolved comparison group.")


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    verify_box(db, archive)
    old = [load_old(OLD)]
    index,army,tech,codes = official()
    docs = [
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=504",
             archival_identifier="RG 226, Entry A1-224, Box 837",locator="Printed p. 504, rows 4–27."),
        dict(army,key=P+"army",locator="Scoped Box 837 comparisons. Protected fields withheld."),
        dict(tech,key=P+"tech",locator="Army record layout and historical intake-event types."),
        dict(codes,key=P+"codes",locator="Historical Army civilian occupation classifications."),
        dict(source(P+"hoover","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=21",
                    "OSS Personnel Board report","Office of Strategic Services","Hoover Institution Library & Archives",
                    None,"Goodfellow papers; entry XXXVI, PDF images 21–22: Army entry, transfer and earlier civilian work.",A),
             archival_identifier="HIA-GOODFELLOW-4-A-9-9-9"),
        source(P+"fjc","https://www.fjc.gov/history/judges/will-hubert-louis","Will, Hubert Louis",None,
               "Federal Judicial Center",None,"Education and Professional Career sections.",B),
        source(P+"will","https://illinoislawreview.org/wp-content/uploads/2016/10/Will.pdf#page=1",
               "Inter Vivos Transfers: Trusts and Powers of Appointments","Hubert L. Will",
               "University of Illinois Law Review",None,
               "Opening author note; law degree, Tax Division post, and Alien Property Custodian work.",C),
        source(P+"chicago","https://magazine.uchicago.edu/0908/features/legacy.shtml","A Judicial Legacy",None,
               "University of Chicago Magazine","2009","Opening biographical paragraphs; degrees and 1943 OSS recruitment.",B),
    ]
    orgs = [existing_org(db,P+k,oid) for k,oid in (
        ("depot","1d25d1c9-020b-558e-a9bd-14997ac2b0fe"),("sec","5fe6f96d-ff09-5247-b4b1-1e8e1af261ff"),
        ("justice","9e3f0482-04d1-5745-ac04-4ed0d5132090"),("opa","22df26e9-7191-58a7-a228-6a6cc8dfa4f1"),
        ("alien","de71eb32-a419-5bfb-ae90-d939d957e1ec"),("chicago","5c46a62c-625d-5463-b0be-1d5e06f962e0"),
    )]
    orgs += [
        organization(P+"wagner","Office of U.S. Senator Robert F. Wagner","legislative office","federal_government",
                     normalization_notes="Distinguished from the Senate committee; no separate payroll inferred."),
        organization(P+"senate","U.S. Senate Committee on Banking and Currency","legislative committee","federal_government",
                     normalization_notes="Historical Senate committee title, not a House committee or a modern successor."),
    ]
    records = {
        20: [
            result("depot","Replacement Depot in Italy","Army replacement depot assignment","military_assignment","confirmed",A,
                   "Assigned to OSS in March 1944; exact day and depot starting date unknown.",EXPLICIT,
                   "The OSS Personnel Board records Woodrow Wilkins's March 1944 transfer from an Army replacement depot in Italy.",
                   "The board identifies the predecessor and transfer month, not the depot number or exact dates.",
                   ("hoover",),("army",),immediate=True,location=(None,None,"Italy")),
            result(None,None,"Truck driver and chauffeur","unknown","high",A,
                   "Undated civilian work described retrospectively by the wartime board.",EARLY,
                   "The OSS Personnel Board describes Wilkins's civilian work as truck driving and chauffeur work.",
                   "No employer or sequence is stated. The January 1942 Army intake separately records an agricultural occupation.",
                   ("hoover",)),
        ],
        27: [
            result("sec","U.S. Securities and Exchange Commission","Attorney on the general counsel's staff","employment","high",B,
                   "1937–1939, by year.",EARLY,"The Federal Judicial Center lists Will on the SEC general counsel's staff from 1937 to 1939.",
                   "First named federal post in the biography; year resolution only.",("fjc",),start="1937",end="1939",field="named"),
            result("wagner","U.S. Sen. Robert Wagner of New York","Special secretary","employment","high",B,
                   "Recorded for 1939; exact sequence and payroll arrangement not stated.",EARLY,
                   "The Federal Judicial Center records Will as special secretary to Senator Robert Wagner in 1939.",
                   "The special secretary and committee clerk roles are listed separately without exact dates.",
                   ("fjc",),start="1939",field="named"),
            result("senate","U.S. Senate Committee on Banking and Currency","Committee clerk","employment","high",B,
                   "Recorded for 1939; exact sequence and payroll arrangement not stated.",EARLY,
                   "The Federal Judicial Center records Will as clerk to the Senate Committee on Banking and Currency in 1939.",
                   "The committee role is documented independently of an exact sequence within 1939.",
                   ("fjc",),start="1939",field="named"),
            result("chicago","University of Chicago","Undergraduate and law student","student","high",B,
                   "Degrees in 1935 and 1937; original enrollment dates unknown.",EARLY,
                   "Will earned undergraduate and law degrees from the University of Chicago in 1935 and 1937.",
                   "This is documented education, not employment.",("will","fjc","chicago"),end="1937",
                   location=("Chicago","Illinois","United States")),
        ],
    }
    extra = {20:("hoover",),27:("fjc","will","chicago")}
    cases = {n:(v[0],BOX,v[2],3 if n==17 else 1,v[3],v[4],
                ["Hubert Louis Will"] if n==27 else None,v[5],v[6],
                (("army","tech","codes") if (PAGE,n) in {*PINS,*LITERALS,*PADDED,*EXACT} else ()) + extra.get(n,()),
                records.get(n,[])) for n,v in ROWS.items()}
    bundle = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=PAGE,access_date=DATE,
                      reviewer="Before OSS: Box 837 personnel-board transfer, federal work and duplicate review")
    for n,u,a in zip(cases,bundle["person_updates"],bundle["research_attempts"],strict=True):
        if n in (6,18):
            u["possible_duplicate_group"] = MYRA_GROUP
        if n in (6,8,9,11,13,17,18,19,24,26):
            u["archival_review_priority"] = "high"
        a.update(query_variant_type="box837_documentary_review",
                 query_text=f'"{cases[n][0]}": printed p. 504 row {n}; exact and variant names, Army, civilian work, archival and institutional evidence.',
                 rejection_reasons=ROWS[n][5],
                 candidate_sources_rejected=LITERALS.get((PAGE,n),0) if cases[n][5]==ARCHIVE else 0)

    def amend(table,key,**fields):
        bundle[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,note,timing,links,**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              match_notes=note,identity_match_assessment=note,temporal_assessment=timing,
              sources=[dict(source_key=P+k,support_type=t) for k,t in links],**fields)

    S, CTX = "supports", "context_only"
    for n,(slug,category) in ARMY_OCCUPATIONS.items():
        _,date,_,event = PINS[(PAGE,n)]
        label = "reserve intake" if event==RES else "enlistment intake"
        timing = f"The {date} Army {label} dates the category observation, not a civilian employment interval or OSS appointment."
        amend("affiliations",f"{slug}-army-occupation-row{n}-b1014",end_date=None,date_precision=timing,
              pre_oss_temporal_basis=OPEN,research_notes=ROWS[n][5])
        revise(f"occupation-{slug}-row{n}-b1014",f"The {date} Army {label} records the civilian category {category} without naming an employer.",
               ROWS[n][5],timing,(("army",S),("codes",S),("tech",CTX)))
    revise("identity-woodrow-wilkins-row20-b1014",
           "The name and protected field agree between the index, Army intake and wartime OSS Personnel Board report.",
           WOODROW,"January 1942 Army entry and March 1944 assignment to OSS are separately dated.",
           (("index",S),("army",S),("hoover",S)))
    revise("identity-hubert-louis-will-b1014",
           "The indexed Hubert L. Will matches Hubert Louis Will, whose education, federal legal work and wartime OSS service are independently documented.",
           HUBERT,"The judicial and university biographies date OSS entry to 1943, not to a precise day.",
           (("index",S),("fjc",S),("chicago",S),("will",S)),source_quality=B)
    for slug,org,as_found,role,timing,basis in (
        ("justice-tax","justice","Tax Division, Department of Justice","Special assistant to the Attorney General",JUSTICE,EARLY),
        ("opa","opa","Office of Price Administration","Assistant to the general counsel",
         "The Federal Judicial Center places the post in 1942; exact dates or any overlap with the Tax Division are unknown.",EARLY),
        ("alien-property","alien","U.S. Alien Property Custodian","Tax counsel",ALIEN,BOUNDED),
    ):
        amend("affiliations",f"hubert-will-{slug}-b1014",organization_key=P+org,
              organization_name_as_found=as_found,relationship_type="employment",employer_name_status="named",
              role_title=role,end_date=None,date_precision=timing,pre_oss_temporal_basis=basis,
              research_notes=timing,source_quality=B)
    revise("hubert-will-justice-claim-b1014",
           "Will was a special assistant in the Department of Justice Tax Division beginning in 1940.",
           HUBERT,JUSTICE,(("fjc",S),("will",S)),source_quality=B)
    revise("hubert-will-opa-claim-b1014",
           "The Federal Judicial Center records Will as assistant to the Office of Price Administration's general counsel in 1942.",
           HUBERT,"The biography gives the year but not exact dates or whether the post overlapped with Justice.",
           (("fjc",S),("will",CTX)),source_quality=B)
    for key in ("immediate-alien-property","last-civilian-alien-property"):
        revise(f"hubert-will-{key}-b1014",
               "Will was tax counsel to the Alien Property Custodian in 1943, the same year he entered OSS.",
               HUBERT,ALIEN,(("fjc",S),("will",S),("chicago",S)),source_quality=B)
    person_id=next(u["person_id"] for n,u in zip(cases,bundle["person_updates"],strict=True) if n==27)
    bundle["claims"].append(dict(key=P+"will-justice-departure-conflict",person_id=person_id,
        claim_type="other_pre_oss_affiliation",claim_text=JUSTICE,evidence_paraphrase=JUSTICE,
        match_notes=HUBERT,identity_match_assessment=HUBERT,temporal_assessment=JUSTICE,
        source_quality=B,claim_confidence="conflicting",publication_status="conflicting",
        sources=[dict(source_key=P+"fjc"),dict(source_key=P+"will")]))
    return bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
