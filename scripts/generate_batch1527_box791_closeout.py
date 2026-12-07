"""Review Box 791: resolve documentary identities before assigning prior roles."""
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
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import CON, CON_STATUS, DONE, Q, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, PAGE, LOCATION, DATE, P = 791, 476, "230/86/42/03", "2026-12-07", "b1527-box791-"
OUT = ROOT / f"research/evidence-box791-closeout_batch-1527_{DATE}.json"
OLD = "evidence-page476-george-tweed-to-john-tyson-review_batch-972_2026-10-30.json"
D = "D_correlative_or_secondary"
JOHN = (
    "Princeton's memorial names John Bayard Tweedy, documents wartime OSS service and identifies 10th Mountain Division "
    "training at Camp Hale. The Denver roster separately identifies John B. Tweedy in the 86th Infantry. The padded field "
    "did not retrieve a card, and the two literal Army leads are not equivalent: one is compatible with the memorial's age, "
    "while the other is not. This is a documentary match, not a protected identifier match. His oil company career is postwar."
)
LAWRENCE = (
    "The exact protected Army comparison, name and age context support the Mail Tribune's Lawrence L. Tweedy. Its career "
    "account describes ranching in Texas before service; a family history credits him among operators of the historic family "
    "ranch without dating those responsibilities. No payroll employer or exact job title is established."
)
OTTO = (
    "Denver's roster names Otto Twingley in Company D, 99th Infantry, and the Vesterheim narrative and published group roster "
    "identify him with OSS. The Army comparison missed. The July 1943 recruitment account dates the group, not the individual "
    "transfer; separately reported service-number differences are unresolved."
)
FRANCIS = (
    "The 17 November 1944 OSS report identifies Captain Francis Tworzydlo among four personnel awaiting CIC-to-X-2 clearance. "
    "Ursinus names Francis R. Tworzydlo with the 1937 class, and county bar records supply Rodney and a 1946 local admission. "
    "The uncommon name and military report support the match despite the padded comparison miss. The report documents a proposed "
    "transfer, not its effective date, and bar admission is not evidence of prewar practice."
)

ROWS = {
    24:row("George B Tweed","Navy records identify the Guam radioman as George R. Tweed. The initial differs and the exact Army comparison missed; neither proves that the indexed filing belongs to the radioman.",
           "Find signed Navy or OSS cross-references before assigning a service or employment history.",status=ID),
    25:row("John B Tweedy",JOHN,"Find the original posting and transfer dates and independently verify the printed number type.",prior=Q,identity=H,status=DONE),
    26:row("Lawrence L Tweedy",LAWRENCE,"Seek dated ranch payroll, agreement or other contemporary work records and signed first unit.",prior=H,old=OCC,status=DONE),
    27:row("Grant M Tweiten","The exact Army comparison missed. A superficially similar Tveiten entry in the division roster names a different given name; it does not support a match.",
           "Verify the original signature, field type and earlier employment.",status=ID),
    28:row("Wayne Twigg","The printed note is “Charged.” It gives no occupational information and is not evidence of wrongdoing. No independent earlier role links to this filing.",
           "Check the index note in archival context and locate a signed previous-work statement."),
    29:row("Otto Twingley",OTTO,"Find the signed transfer order, exact date and prewar work. Do not assign an unlinked census namesake.",prior=H,status=DONE),
    30:row("Jack W Twist","The exact Army comparison missed. A same-name veteran obituary does not independently bridge the filing and is not evidence of an earlier employer.",
           "Find the signed identity and dated work history; do not assume a full middle name.",status=ID),
    31:row("Thomas S Twohy","The single bounded literal Army result and same-name references do not independently link to the unnumbered filing.",
           "Require independent identifiers for the earlier employer or service assignment.",status=ID),
    32:coded("John J Twork","The concordant 1944 Army record reports student status without an institution or enrollment interval. The older namesake's civilian employment is not assigned.",
            "Find signed school records and any dated prior work or assignment."),
    33:row("Francis R Tworzydlo",FRANCIS,"Locate the signed transfer order and dated Penn enrollment or prior law employment; a law alumni notice alone does not date an appointment.",
           identity=H,status=DONE),
    34:row("John E Tyczkowski","The protected field retrieves the matching surname and middle initial but a given-name field missing its initial letter. Possible truncation does not by itself resolve the discrepancy or identify an earlier job.",
           "Verify the original signed identity against Army and same-name Navy records before using a coded occupation.",prior=CON,old=CON_STATUS),
    35:row("Esther M Tyler","No independent source joins this initialized name to a specific earlier civilian role.",
           "Recover signed full name and earlier work; preserve separately from nearby Tyler cases."),
    36:row("Lucia L Tyler","Variant-name and directory leads did not establish a link between the unnumbered filing and a dated prior employer.",
           "Check signed full name, mission or branch, and dated employment."),
    37:row("Mary G Tyler","Several namesake possibilities lack independent evidence of identity or relevant earlier work.",
           "Compare two corroborating identifiers in signed records; do not assign a same-name career.",status=ID),
    38:coded("Robert W Tyler","The matching February 1943 intake records student status; the other initialized Army cards are not interchangeable and no school or employer is identified.",
            "Check signed enrollment records and prior work or Army posting."),
}
PINS={(PAGE,r):(a,d,c,ENTRY) for r,a,d,c in (
    (26,"name_agrees","1941-12-22","317"),(32,"name_agrees","1944-01-18","992"),
    (34,"name_conflict","1941-06-20","475"),(38,"name_agrees","1943-02-02","992"),
)}
LITERALS={(PAGE,r):n for r,n in ((25,2),(31,1),(32,1),(33,1),(38,8))}
PAD={(PAGE,25),(PAGE,33)}
MISSES={(PAGE,24),(PAGE,27),(PAGE,29),(PAGE,30)}


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    old=[load_old(OLD)]
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=476",archival_identifier="RG 226, Entry A1-224, Box 791",
             locator="Printed p. 476 rows 24–38; Wayne Twigg special note preserved."),
        dict(army,key=P+"army",locator="Scope-limited exact, padded and literal card checks; protected fields withheld."),
        dict(tech,key=P+"tech",locator="Enlistment and name-field conventions; coarsened contextual matching only."),
        dict(codes,key=P+"codes",locator="Civilian occupation or status code meanings; does not identify a named employer or school."),
    ]
    for k,key in {
        "denver":"denver-10th-mountain-roster-b972","vesterheim":"vesterheim-percy-red-b972",
        "lawrence":"mail-tribune-lawrence-tweedy-b972",
    }.items():
        data=dict(prior_item(old,"sources",key),key=P+k)
        if k=="denver":
            data.update(stable_url=data["stable_url"]+"#page=707",locator="PDF image 707; John B. Tweedy, E Company 86th Infantry; Otto Twingley, D Company 99th Infantry.")
        docs.append(data)
    for k,url,title,creator,publisher,date,loc,quality in (
        ("navytweed","https://www.history.navy.mil/content/history/nhhc/about-us/leadership/director/directors-corner/h-grams/h-gram-097/h-097-1.html",
         "H-Gram 097-1: Enterprise vs. Boxer","Samuel J. Cox","Naval History and Heritage Command",None,
         "Section on the subsequent USS McCall; names Guam radioman George R. Tweed, not George B.",A),
        ("princeton","https://paw.princeton.edu/memorial/john-bayard-tweedy-43","John Bayard Tweedy ’43 memorial",
         "Princeton Class of 1943","Princeton Alumni Weekly","2013-12-04",
         "Memorial; Princeton attendance, Camp Hale training, wartime OSS and distinct postwar career.",B),
        ("ranch","https://www.heritageparksanangelo.com/tweedy-family-transcript","Tweedy Family Transcript",None,
         "Heritage Park, San Angelo",None,"Knickerbocker ranch history; lists Lawrence L. Tweedy II among operators with no personal work dates.",D),
        ("norso","https://ossog.info/norway/norso_01.html","OSS Operational Groups: Norway roster",None,
         "Office of Strategic Services Operational Groups historical roster",None,"Personnel entry for T/5 Otto Twingley; supports later wartime group, not transfer date.",D),
        ("elia","https://www.elia.org.gr/userfiles/pdf_archieve/1944%2011-1744%20OSS%20Missions%2C%20SOE%2C%20Georgiades%2C%20Pericles%2C%20Helios%20%5B25%20pgs%5D%20226-210-WN15277%20%28Admin%29.pdf#page=6","17 November 1944 OSS report: administration subsection",None,
         "Hellenic Literary and Historical Archive (ELIA)","1944-11-17",
         "PDF image 6, administration paragraph (b)(1); two officers and two enlisted men awaiting CIC-to-X-2 clearance, including Captain Francis Tworzydlo.",A),
        ("ursinus","https://ursinusathletics.com/honors/ursinus-hall-of-fame?type=class","Ursinus Hall of Fame by class",None,
         "Ursinus College",None,"Class of 1937 listing for Francis R. Tworzydlo; no evidence of employment.",B),
        ("penn","https://www.law.upenn.edu/alumni/journal_archive/PLJ1971fall.pdf#page=21",
         "Penn Law Journal, Fall 1971",None,"University of Pennsylvania Law School","1971",
         "PDF image 21, alumni columns; name visible in archived text, exact class not assigned here.",B),
        ("bar","https://www.chesco.org/DocumentCenter/View/4001/Admission-of-Attorneys-1683-1970---Index-?bidId=#page=40",
         "Attorney Admissions Index 1683–1970",None,"Chester County Archives",None,
         "Image 40, T section; Francis Rodney Tworzydlo, admitted locally 1946, register 2 p. 279.",A),
    ):
        docs.append(source(P+k,url,title,creator,publisher,date,loc,quality))
    orgs=[
        existing_org(db,P+"86th","f8e9ea53-68e2-5383-8740-d36e9631a47c"),
        existing_org(db,P+"99th","a9ed25cf-8cdc-56e7-a6de-0ab28065fb8c"),
        existing_org(db,P+"cic","2ece9212-2389-59a1-9d2a-0e28e44ac283"),
        existing_org(db,P+"princeton-org","ad6bb38c-850a-50e4-b092-d33163c93875"),
        dict(key=P+"ursinus-org",canonical_name="Ursinus College",historical_name="Ursinus College",organization_type="college",
             sector="academia_and_research",city="Collegeville",state_or_region="Pennsylvania",country="United States",
             normalization_notes="Historical institutional record identifies class affiliation, not employment."),
        dict(key=P+"ranch-org",canonical_name="Tweedy family ranch (Knickerbocker)",historical_name="Tweedy family ranch",
             organization_type="family ranch",sector="business_and_industry",city="Knickerbocker",state_or_region="Texas",country="United States",
             normalization_notes="Descriptive historical operation, not a verified registered paymaster or a claim of identical modern ownership."),
    ]
    refs={24:("navytweed",),25:("denver","princeton"),26:("lawrence","ranch"),27:("denver",),
          29:("denver","vesterheim","norso"),33:("elia","ursinus","penn","bar")}
    variants={25:["John Bayard Tweedy","Jack Tweedy"],33:["Francis Rodney Tworzydlo"]}
    new={
        25:[result("princeton-org","Princeton","Undergraduate student","student","medium",B,
            "Identified with the Class of 1943; enrollment and degree dates not given.",OPEN,
            "The Princeton memorial records Tweedy’s on-campus participation with the Class of 1943.",
            "The memorial does not establish exact attendance dates relative to the change in wartime assignment.",
            ("princeton",),("denver",))],
        26:[result("ranch-org","Tweedy family ranch","Ranch work","professional_affiliation","medium",C,
            "Recollected family ranch involvement before U.S. wartime service; employment and management dates unknown.",EARLY,
            "The obituary places his first Texas ranch work before service; a family-local history records involvement at the historical Knickerbocker ranch.",
            "No paymaster, employment contract, job title, or present-day business relationship is asserted.",
            ("lawrence","ranch"),("army",),location=("Knickerbocker","Texas","United States"))],
        33:[result("ursinus-org","Ursinus College","Undergraduate student","student","high",B,
            "Named under the class of 1937; exact enrollment dates are unstated.",EARLY,
            "The college’s class list names Francis R. Tworzydlo in the class of 1937.",
            "The college record is education, not employment or a law-school graduation record.",("ursinus",),("elia","bar")),
            result("cic","CIC","Army officer awaiting transfer","military_assignment","medium",A,
                   "The November 1944 report records a pending transfer; dates of original CIC assignment and final clearance not given.",
                   "probable_immediate","The report names Captain Francis Tworzydlo among personnel awaiting clearance from CIC into X-2.",
                   "This records the best-supported preceding military affiliation and a planned handoff, not an individual effective transfer date.",
                   ("elia",),("index",),immediate=True)],
    }
    reviewed=set(PINS)|set(LITERALS)|PAD|MISSES
    cases={r:(v[0],BOX,v[2],1,v[3],v[4],variants.get(r),v[5],f"Box 791: {v[6]}",
              (("army","tech","codes") if (PAGE,r) in reviewed else ())+refs.get(r,()),new.get(r,[])) for r,v in ROWS.items()}
    batch=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=PAGE,
                   reviewer="Before OSS: Box 791 Army assignments, chronology and documentary identity links")

    def amend(table,key,**kw):
        batch[table].append(dict(prior_item(old,table,key),**kw))

    def cite(key,statement,timing,support,context=(),**kw):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=statement,match_notes=statement,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context],**kw)

    for r in (26,32,38):
        slug=ROWS[r][0].lower().replace(" ","-")
        timing="The date belongs to the intake observation; it does not date the end of work or schooling."
        note=prior_item(old,"claims",f"occupation-{slug}-b972")["evidence_paraphrase"]
        amend("affiliations",f"{slug}-occupation-b972",relationship_type="unknown",
              start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,date_precision=timing,research_notes=ROWS[r][5])
        cite(f"occupation-{slug}-b972",note,timing,("army","codes"),("tech",),claim_type="occupation")

    amend("affiliations","john-b-tweedy-86th-infantry-b972",organization_key=P+"86th",identity_confidence=H,
          role_title="86th Infantry soldier; 10th Mountain Division training",pre_oss_temporal_basis=OPEN,
          date_precision="Wartime unit and training documented; precise dates and relation to OSS posting not established.",
          research_notes=JOHN)
    cite("identity-john-b-tweedy-b972",JOHN,"The wartime training and OSS roles are independent of the later oil-company career.",
         ("index","denver","princeton"),("army",),claim_confidence="high",publication_status="published")
    cite("affiliation-john-b-tweedy-86th-b972","The Denver roster places John B. Tweedy in E Company, 86th Infantry, consistent with the memorial's division training.",
         "Neither source dates an individual transfer from that unit.",("denver","princeton"))
    cite("identity-lawrence-l-tweedy-b972",LAWRENCE,"The ranch account is about earlier experience; it does not name a payroll company.",
         ("index","army","lawrence"),("ranch",))
    cite("context-lawrence-l-tweedy-ranching-b972",LAWRENCE,"Independent intake context does not date a paid appointment.",("lawrence","ranch"),("army","codes"))
    amend("affiliations","otto-twingley-99th-infantry-b972",organization_key=P+"99th",end_date=None,
          immediate_pre_oss=False,pre_oss_temporal_basis=EARLY,
          date_precision="Company D identification and July 1943 group recruitment; date of his own posting and transfer unknown.",research_notes=OTTO)
    cite("identity-otto-twingley-b972",OTTO,"The surviving rosters corroborate the unit sequence, not an exact transfer date.",
         ("index","denver","vesterheim","norso"),("army",))
    cite("immediate-otto-twingley-99th-b972","The Denver roster places Twingley in Company D, 99th Infantry; the museum describes recruitment from that battalion and names him in OSS.",
         "Earlier military unit, not proof of the immediate individual transfer or of civilian employment.",("denver","vesterheim"),("norso",),
         claim_type="other_pre_oss_affiliation")
    cite("identity-conflict-john-e-tyczkowski-b972",ROWS[34][5],
         "A possible missing leading character is a technical issue, not proof of a different individual or of earlier employment.",("index","army"),("tech",))

    for r,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[r]
        before,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if r in {24,25,26,28,29,33,34} else before
        a.update(key=f"{P}attempt-{PAGE}-{r}",query_variant_type="box791_documentary_review",
                 query_text=f'"{name}": Box 791 p. 476/{r}; exact and variant name, earlier work and archival cross-check.',
                 rejection_reasons=note,candidate_sources_rejected=int(status in {ID,CON_STATUS} or r in {25,26,29,33}))
        if r==33:
            batch["claims"].append(dict(key=P+"identity-francis",person_id=u["person_id"],claim_type="identity",
                claim_text=FRANCIS,evidence_paraphrase=FRANCIS,identity_match_assessment=FRANCIS,match_notes=FRANCIS,
                temporal_assessment="1944 OSS report names the wartime person; county admission in 1946 is not a prewar job.",
                source_quality=A,claim_confidence="high",publication_status="published",
                sources=[dict(source_key=P+k) for k in ("index","elia","ursinus","bar")]+[
                    dict(source_key=P+k,support_type="context_only") for k in ("penn","army")]))
    EvidenceBundle.model_validate(batch)
    verify_cohort(db,archive,box=BOX,location=LOCATION,
                  printed={(PAGE,r):PrintedRow(v[0],v[1],notes="Charged" if r==28 else "") for r,v in ROWS.items()},
                  pinned=PINS,literal=LITERALS,padded_misses=frozenset(PAD),exact_misses=frozenset(MISSES),
                  spelling_checks={(PAGE,34):("TYCZKOWSKI","OHN","E")})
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
