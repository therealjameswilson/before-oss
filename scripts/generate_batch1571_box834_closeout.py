"""Review Box 834, distinguishing successive assignments from prior work."""
import argparse
from contextlib import closing
from datetime import datetime
from pathlib import Path
import re
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1166_page256_documentary import assemble, result
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, PAGE, LOC, DATE, P = 834, 502, "230/86/43/03", "2026-12-12", "b1571-box834-"
OUT = ROOT / f"research/evidence-box834-closeout_batch-1571_{DATE}.json"
OLD = "evidence-page502-whitley-to-wiener-review_batch-1012_2026-11-04.json"
CON, FOUND, PREWAR = "conflicting", "verified_employer_found", "documented_prewar_employer_found"
BOUNDED = "strongly_date_bounded"
DUP = "possible-filing:p502-r13-r14-stephen-whitney"
STEPHEN = ("The protected Army record agrees with the unranked filing and dates the secondary-school category to "
           "September 1943. The Phillips Academy service register gives the same month of enlistment, a 1936 school "
           "appointment and the sequence from an Army assignment to OSS in December 1943. A 1939 newspaper independently "
           "places Stephen Whitney on the faculty. The ranked filing is separately indexed and is not merged.")
RANKED = ("The service register for the Phillips Academy teacher records promotion to first lieutenant in November 1945, "
          "after OSS was dissolved. That later rank is consistent with a second filing under the same name, but the "
          "ranked row lacks a protected identifier and there is no direct cross-reference. It receives no duplicate career claims.")
THOMAS = ("The 1942 bulletin identifies Thomas Whitney's subjects and campus and places him with the Coordinator of "
          "Information by that April. Amherst independently identifies Thomas Porter Whitney, class of 1937, as a wartime "
          "OSS analyst. The later directory's 1941 shorthand for OSS is not an OSS start date; the agency was established in 1942.")
CHARLES = ("The August 1943 Army card agrees with Charles W. Whitaker in Box 831, p. 500 row 18, not the "
           "double-T spelling here. The two separate filings share a protected field. No work category, identification "
           "or merger is assigned to either filing from that overlap.")
GEORGE = ("The Foreign Service notices identify the Milan clerk and Lyon appointment; Mexico's official gazette "
          "subsequently documents the Monterrey commission. A March 30, 1944 decision shows it had already ended. "
          "The December 1944 Army listing gives neither induction nor a first OSS date; last civilian employment remains open.")
ROBERT = ("The personnel-board report identifies the military post from which he entered OSS and separately lists "
          "two civilian jobs before Army entry. The evidence does not date the end or establish the order of the civilian jobs.")
DERWENT = ("The distinctive name and university records establish a move from Chicago geography instruction to "
           "Harvard's geography faculty. His later federal consultancy does not establish a direct civilian-to-OSS transition.")

ROWS = {
    5:row("Elda Whitman","No independent dated work or wartime identifier ties searched earlier records to this unnumbered filing.","Check signed full name and prior work in the personnel jacket."),
    6:coded("James L Whitman","The January 1942 card gives a broad textile-manufacturing occupation with no named firm. The second literal result is not linked.","Seek a signed work history identifying the mill, dates and location.",prior=F),
    7:row("James R Whitman","Two Army name literals do not establish an identity link. The James L. entry has a different printed initial.","Recover the signed expansion of R and two independent corroborators."),
    8:coded("Joe Whitman","The June 1942 card records sales agent or salesman, except direct to consumer. It does not name a firm; Joseph is a search variant only.","Verify the signed name and find a contemporaneous sales employer.",prior=F),
    9:row("Marvin L Whitmer","One Army literal does not independently identify the unnumbered OSS filing or date a civilian workplace.","Match signed middle name, wartime details and dated prior work."),
    10:row("Hamie L Whitmore","A burial or genealogical name lead supplies neither independent wartime corroboration nor prior employment. No alternative spelling is adopted.","Confirm the signed given name and middle initial and examine dated work history."),
    11:row("Alice Whitney","Same-name records do not distinguish this unnumbered filing or establish dated earlier work.","Recover the expanded signed name and two corroborating identifiers."),
    12:row("Burke E Whitney","The tested padded field did not match. An NPS wartime account names Burke E. Whitney, but does not reconcile that field or state a dated pre-OSS employer.","Check the original protected field, first assignment orders and civilian work statement."),
    13:row("Stephen Whitney",RANKED,"Compare the original jackets for a signed cross-reference between the ranked and unranked filings.",identity="probable"),
    14:row("Stephen Whitney",STEPHEN,"Confirm the Army detachment date and check the separate ranked jacket without duplicating employment.",prior=F,old="occupation_only_found",status=FOUND),
    15:row("Thomas P Whitney",THOMAS,"Check the original COI appointment and first OSS action to refine the exact transition date.",prior=H,old=FOUND),
    16:row("William D Whitney","Four unlinked Army literals and similarly initialized candidates do not identify a previous employer.","Require a signed middle name and at least two independent corroborators."),
    17:row("Charles W Whittaker",CHARLES,"Compare both signed jackets and dated service records before interpreting the shared field.",prior=CON,old="conflicting_sources"),
    18:coded("Lee Whittaker","The April 1943 Army card gives airplane mechanic or repairman. No airline, military shop or manufacturer is identified.","Find a dated maintenance employer and distinguish Lee from spelling variants.",prior=F),
    19:coded("Frank H Whittemore","The nonshared protected field and given name agree; the Army card drops the initial W from the surname. Its category is lawyer or judge, not a specific court or firm.","Verify the original signed name and date a civilian legal appointment or practice.",prior=H),
    20:coded("Henry L Whittemore Jr.","The August 1942 card gives a secondary-school category without a specific school or role within that category. Do not attach differently initialized records.","Verify the suffix and locate a dated school appointment.",prior=F),
    21:row("Robert F Whitten","Two Army literals are unlinked; near-initials and similar spellings do not establish a dated earlier job.","Find the signed middle name and independent wartime links."),
    22:row("Charles A Whittier","The padded field did not match and two literal cards do not link earlier employment.","Check the original field, full signature and dated work history."),
    23:row("George D Whittinghill",GEORGE,"Find Army induction and first OSS dates and establish whether the Monterrey assignment was his last civilian role.",prior=H,old=PREWAR),
    24:row("Robert B Whittinghill",ROBERT,"Check Time staff records and the signed work history to identify the school and order the two civilian jobs.",prior=F,old=FOUND),
    25:row("Derwent Whittlesey",DERWENT,"Check signed appointment dates and consultancies without assigning any as the immediate predecessor.",prior=H,old=PREWAR),
    26:row("Ivan D Whitver","One Army literal and searched prior-work records did not independently identify the unnumbered filing.","Verify the signed initial and recover a dated prior job or appointment."),
}
PINS = {(PAGE,r):(match,date,category,ENTRY) for r,match,date,category in (
    (6,"name_agrees","1942-01-12","819"),(8,"name_agrees","1942-06-23","185"),
    (14,"name_agrees","1943-09-14","031"),(17,"name_conflict","1943-08-18","097"),
    (18,"name_agrees","1943-04-05","580"),(19,"name_conflict","1942-12-17","022"),
    (20,"name_agrees","1942-08-14","031"),
)}
LITERALS = {(PAGE,r):n for r,n in {6:2,7:2,8:2,9:1,10:1,12:1,13:1,14:1,16:4,
                                   17:2,18:1,19:1,20:2,21:2,22:2,24:1,26:1}.items()}
PADDED = frozenset((PAGE,r) for r in (12,22,24))


def verify_box(db,archive):
    note,=db.execute("SELECT notes_raw FROM source_records WHERE source_page=502 AND source_row_number=19").fetchone()
    if not re.fullmatch(r"ASN \d{3}",note or ""):
        raise ValueError("Recheck the original Box 834 notation.")
    pair=db.execute("""
        SELECT b.source_page,b.source_row_number,la.person_id=lb.person_id
        FROM source_records a JOIN source_records b USING(serial_number_normalized)
        JOIN person_source_links la ON la.source_record_id=a.source_record_id
        JOIN person_source_links lb ON lb.source_record_id=b.source_record_id
        WHERE a.source_page=502 AND a.source_row_number=17 AND a.source_record_id<>b.source_record_id
    """).fetchall()
    if pair!=[(500,18,0)]:
        raise ValueError("Recheck the separate Whitaker and Whittaker filings.")
    verify_cohort(db,archive,box=BOX,location=LOC,
        printed={(PAGE,r):PrintedRow(v[0],v[1],{13:"1st Lt.",20:"Sgt."}.get(r,""),note if r==19 else "")
                 for r,v in ROWS.items()},pinned=PINS,literal=LITERALS,padded_misses=PADDED,
        shared_matches=frozenset({(PAGE,17)}),
        spelling_checks={(PAGE,17):("WHITAKER","CHARLES","W"),(PAGE,19):("HITTEMORE","FRANK","H")})


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    verify_box(db,archive)
    old=[load_old(OLD)]
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",archival_identifier="RG 226, Entry A1-224, Box 834",
             locator="Printed p. 502, rows 5–26; Box 831 comparison at p. 500 row 18. Protected fields withheld."),
        dict(army,key=P+"army",locator="Scoped Box 834 comparisons, protected fields withheld."),
        dict(tech,key=P+"tech",locator="Army enlistment layout and event dating."),
        dict(codes,key=P+"codes",locator="Historical Army civilian occupation classifications."),
        source(P+"andover","http://www.pa59ers.com/library/James/ww2b.html",
            "Phillips Academy, Andover in World War II","Leonard F. James","Phillips Academy / Class of 1959 library","1948",
            "Section B, School Staff, Stephen Whitney; appointment, Army and OSS chronology.",B),
        source(P+"townsman","https://mhl.org/sites/default/files/newspapers/ATM-1939-11-23.pdf#page=17",
            "New York Play Gets Premier at Town Hall",None,"Andover Townsman / Memorial Hall Library","1939-11-23",
            "PDF image 17; identifies Whitney as a Phillips Academy faculty member. His part is fictional.",C),
        source(P+"grenfell","https://dai.mun.ca/pdfs/hs_fisher/ADSF4001.pdf#page=26",
            "Among the Deep Sea Fishers, Volume 40, Number 1","Grenfell Association of America",
            "Memorial University Libraries Digital Archives Initiative","1942-04",
            "PDF image 26; Thomas Whitney news from Washington and the prior Bennett Junior College teaching post.",C),
        source(P+"amherst","https://www.amherst.edu/academiclife/departments/russian/acrc/acrc-student-blog/posts/node/890751/",
            "Thomas P. Whitney and his memoir",None,"Amherst Center for Russian Culture",None,
            "Thomas P. Whitney, class of 1937, and his OSS service.",B),
        source(P+"timeline","https://www.archives.gov/research/military/ww2/oss/timeline",
            "OSS Timeline",None,"National Archives and Records Administration",None,
            "June 13, 1942: establishment of the Office of Strategic Services.",A),
        source(P+"mexico43","https://diariooficial.gob.mx/index_100.php?day=12&month=03&year=1943",
            "Diario Oficial: autorización provisional a George D. Whittinghill","Secretaría de Relaciones Exteriores",
            "Diario Oficial de la Federación","1943-03-12","Notice for the United States vice consul at Monterrey.",A),
        source(P+"mexico44","https://dof.gob.mx/abrirPDF.php?anio=1944&archivo=12051944-MAT.pdf&repo=repositorio%2F#page=17",
            "Diario Oficial: cancelación del exequátur de George D. Whittinghill","Secretaría de Relaciones Exteriores",
            "Diario Oficial de la Federación","1944-05-12","PDF image 17; cancellation dated March 30, 1944.",A),
        source(P+"fsj84","https://afsa.org/sites/default/files/fsj-1984-03-march_0.pdf#page=46",
            "In Memory: Robert B. Whittinghill",None,"Foreign Service Journal","1984-03",
            "PDF image 46; corroborates Army and OSS service, not civilian job order.",B),
        source(P+"uchicago","https://campub.lib.uchicago.edu/text/?docId=mvol-0001-0025-0000",
            "University of Chicago Annual Register","University of Chicago","University of Chicago Library",None,
            "Officers of Instruction and Administration; Derwent Stainthorpe Whittlesey, geography instructor.",B),
        source(P+"uchicago29","https://campub.lib.uchicago.edu/pdf/?docId=mvol-0002-0021-0005#page=56",
            "University of Chicago Magazine",None,"University of Chicago Library","1929",
            "PDF image 56; notes his transfer from Chicago to Harvard the preceding year.",B),
        source(P+"nps","https://www.nps.gov/articles/oss-in-action-the-pacific-and-the-far-east.htm",
            "OSS in Action: The Pacific and the Far East",None,"National Park Service",None,
            "Wartime Burke E. Whitney reference; no prior civilian work or reconciliation of the index field.",B),
    ]
    carried={
        "directory":"whos-who-thomas-whitney-b1012","fsj40":"fsj-george-whittinghill-1940-b1012",
        "fsj44":"fsj-george-whittinghill-1944-b1012","hoover":"hoover-oss-personnel-board-whittinghill-b1012",
        "crimson":"harvard-crimson-whittlesey-b1012","academy":"american-academy-whittlesey-b1012",
    }
    docs.extend(dict(prior_item(old,"sources",k),key=P+label) for label,k in carried.items())
    orgs=[existing_org(db,P+k,oid) for k,oid in (
        ("coi","70915c6a-2d7e-51e7-b1c5-55de6a714851"),("andover","10e3d23c-79af-5b41-b2e9-d3b47e1a69d7"),
        ("state","4d2fbb5f-218d-5445-b7b3-4c2fd22f0286"),("g2","2fe0d3ef-b394-5121-8bc8-ec2a480f3adc"),
        ("time","a33daa04-06e0-5837-86e2-daf4909b1e45"),("harvard","45ddf347-21c6-59f5-a8ae-517418adf941"),
        ("uchicago","5c46a62c-625d-5463-b0be-1d5e06f962e0"),("amherst","4f158144-b353-5193-8278-33ac97a701e2"),
    )]
    orgs += [
        organization(P+"signal","156th Armored Signal Company","military unit","military",
                     state_or_region="Arkansas",normalization_notes="Historical unit named by the Phillips Academy service register; Camp Chaffee was its recorded duty station."),
        organization(P+"bennett","Bennett Junior College","junior college",city="Millbrook",state_or_region="New York",
                     normalization_notes="The April 1942 Grenfell bulletin specifies Millbrook, not the similarly named college in Greensboro."),
    ]
    records={
        14:[
            result("signal","156th Armored Signal Company","Private","military_assignment","high",B,
                "Between September and December 1943; exact order dates unknown.",BOUNDED,
                "After entering the Army as a private, Whitney served with the 156th Armored Signal Company at Camp Chaffee before OSS headquarters duty in December 1943.",
                "The school register dates entry and OSS duty by month and gives the intervening unit, not its exact appointment dates.",
                ("andover",),("army",),end="1943-12",immediate=True,location=(None,"Arkansas","United States")),
            result("andover","Phillips Academy","Faculty member and secondary-school teacher","employment","high",B,
                "School appointment in 1936, faculty by November 1939; exact departure not recorded.",BOUNDED,
                "Stephen Whitney taught at Phillips Academy, Andover, before his September 1943 Army entry.",
                "The school service register gives a 1936 appointment and enlistment in 1943; the period newspaper and Army teacher category corroborate the earlier job.",
                ("andover","townsman","army"),start="1936",last=True,field="named",location=("Andover","Massachusetts","United States")),
        ],
        15:[
            result("coi","Coordinator of Information","Staff role not specified in contemporary notice","government_assignment","high",C,
                "In Washington with COI by April 1942; exact appointment and transition dates unverified.",BOUNDED,
                "Thomas Porter Whitney was working for the Coordinator of Information in Washington by April 1942, before documented wartime work with its successor, the OSS.",
                "The April 1942 notice predates the establishment of OSS on June 13. The individual transfer order has not been located.",
                ("grenfell","amherst","timeline"),("directory",),immediate=True,location=("Washington","District of Columbia","United States")),
            result("amherst","Amherst College","Undergraduate student","student","high",B,
                "Class of 1937; enrollment start not established.",EARLY,
                "Amherst College identifies Thomas Porter Whitney as a member of the class of 1937.",
                "Student status before wartime service; not an employment claim.",("amherst",),
                end="1937",location=("Amherst","Massachusetts","United States")),
        ],
        23:[
            result("state","United States consulate at Monterrey","U.S. vice consul","employment","high",A,
                "Definitive authorization dated March 1, 1943; commission had ended by March 30, 1944. Actual dates unknown.",OPEN,
                "George D. Whittinghill served as U.S. vice consul in Monterrey, Mexico, after the reported 1940 Lyon appointment.",
                "The gazette indicates that his commission was already over when authorization was canceled. It does not date his Army or OSS appointments.",
                ("mexico43","mexico44"),("fsj40","fsj44"),field="named",location=("Monterrey","Nuevo León","Mexico")),
        ],
        25:[
            result("uchicago","University of Chicago","Instructor in geography","employment","high",B,
                "Listed on the geography staff before transfer to Harvard in 1928; no exact appointment date.",EARLY,
                "Derwent Stainthorpe Whittlesey taught geography at the University of Chicago before joining Harvard in 1928.",
                "The university register documents the instructor position; the university magazine and Harvard account corroborate the move.",
                ("uchicago","uchicago29","crimson"),end="1928",field="named",location=("Chicago","Illinois","United States")),
        ],
    }
    refs={12:("nps",),13:("andover","timeline"),15:("directory",),23:("fsj40","fsj44"),
          24:("hoover","fsj84"),25:("academy",)}
    variants={15:["Thomas Porter Whitney"],25:["Derwent Stainthorpe Whittlesey"]}
    cases={r:(v[0],BOX,v[2],3 if r==12 else 1,v[3],v[4],variants.get(r),v[5],v[6],
              (("army","tech","codes") if (PAGE,r) in {*PINS,*LITERALS,*PADDED} else ())
              +refs.get(r,()),records.get(r,[])) for r,v in ROWS.items()}
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=PAGE,access_date=DATE,
               reviewer="Before OSS: Box 834 numbered comparisons, institutional work and assignment chronology")
    dates={d["key"]:d["access_date"] for d in docs if d["key"] in {P+k for k in carried}}
    for doc in b["sources"]:
        if doc["key"] in dates:
            doc["access_date"]=dates[doc["key"]]
    for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
        if r in (13,14):
            u["possible_duplicate_group"]=DUP
        if r in (7,11,12,13,16,17,21,22):
            u["archival_review_priority"]="high"
        a.update(query_variant_type="box834_documentary_review",
                 query_text=f'"{cases[r][0]}": printed p. 502 row {r}; exact and variant names, Army, civilian work, archival and institutional evidence.',
                 rejection_reasons=ROWS[r][5],
                 candidate_sources_rejected=LITERALS.get((PAGE,r),0) if cases[r][5]==ARCHIVE else int(r in (17,19)))

    def amend(table,key,**fields):
        b[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,note,timing,links,**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              match_notes=note,identity_match_assessment=note,temporal_assessment=timing,
              sources=[dict(source_key=P+k, support_type=t) for k,t in links],**fields)

    S, CTX="supports","context_only"
    for r,key,category in (
        (6,"james-l-whitman","unskilled textile-manufacturing worker, not elsewhere classified"),
        (8,"joe-whitman","salesman or sales agent, except direct to consumer"),
        (14,"stephen-whitney","secondary-school teacher or principal"),
        (18,"lee-whittaker","airplane mechanic or repairman"),(19,"frank-h-whittemore","lawyer or judge"),
        (20,"henry-l-whittemore-jr","secondary-school teacher or principal"),
    ):
        _,date,_,_=PINS[(PAGE,r)]
        timing=f"The {date} Army intake dates the category observation, not an employment interval or OSS appointment."
        amend("affiliations",f"{key}-army-occupation-row{r}-b1012",end_date=None,date_precision=timing,
              pre_oss_temporal_basis=OPEN,research_notes=ROWS[r][5])
        revise(f"occupation-{key}-row{r}-b1012",f"The {date} Army enlistment card gives the civilian category {category}; the card names no employer.",
               ROWS[r][5],timing,(("army",S),("codes",S),("tech",CTX)))
    revise("identity-charles-whittaker-conflict-b1012",
           "The Whitaker and Whittaker entries are separate printed filings. The shared protected field and Army card do not resolve them.",
           CHARLES,"The August 1943 card alone does not date previous work or OSS service.",(("index",S),("army",S)))
    revise("identity-thomas-porter-whitney-b1012",
           "Thomas P. Whitney is a high-confidence match to Thomas Porter Whitney, the Bennett Junior College teacher and wartime OSS analyst.",
           THOMAS,"COI documented by April 1942; OSS established June 13, 1942, exact individual transition unknown.",
           (("index",S),("grenfell",S),("amherst",S),("timeline",CTX),("directory",CTX)))
    amend("affiliations","thomas-whitney-bennett-b1012",organization_key=P+"bennett",
          organization_name_as_found="Bennett Junior College",employer_name_status="named",
          role_title="Instructor in history, government and economics",city="Millbrook",state_or_region="New York",
          immediate_pre_oss=False,date_precision="The biographical directory gives 1940–1941 by year; the 1942 bulletin establishes earlier work and the specific campus.",
          research_notes=THOMAS)
    for cl in b["claims"]:
        if cl["key"]==P+"15-1-claim":
            # Supersede the legacy assertion, retaining its key for review history.
            cl["key"]="immediate-thomas-whitney-bennett-b1012"
    revise("last-civilian-thomas-whitney-bennett-b1012",
           "Thomas P. Whitney taught history, government and economics at Bennett Junior College in Millbrook, New York, before his COI assignment.",
           THOMAS,"Last documented civilian employer before his wartime government assignment, not the immediate predecessor to OSS.",
           (("grenfell",S),("directory",S),("timeline",CTX)))
    amend("affiliations","george-whittinghill-state-b1012",organization_key=P+"state",end_date=None,
          relationship_type="employment",employer_name_status="named",country=None,
          last_civilian_pre_service=False,claim_confidence="high",publication_status="published",
          date_precision="November 1940 notice reports Milan clerkship and Lyon appointment; exact duty dates not recorded.",research_notes=GEORGE)
    revise("last-civilian-george-whittinghill-state-b1012",
           "A November 1940 Foreign Service notice names George D. Whittinghill as an American clerk in Milan appointed vice consul in Lyon.",
           GEORGE,"Documented civilian work in 1940; later Monterrey commission precludes calling the 1940 notice his last civilian role.",
           (("fsj40",S),("mexico44",CTX),("fsj44",CTX)),claim_type="other_pre_oss_affiliation",
           claim_confidence="high",publication_status="published")
    amend("affiliations","robert-whittinghill-g2-pow-b1012",organization_key=P+"g2",
          role_title="Prisoner of War Section staff",country=None,research_notes=ROBERT)
    revise("immediate-robert-whittinghill-g2-pow-b1012",
           "The OSS Personnel Board states that Robert B. Whittinghill entered OSS from the Prisoner of War Section of G-2, Allied Force Headquarters.",
           ROBERT,"Directly documented transition in November 1943. It is a military assignment, not a civilian employer.",
           (("hoover",S),("fsj84",CTX)))
    for k,fields,statement in (
        ("time",dict(organization_key=P+"time",employer_name_status="named",country=None),
         "Before Army entry Robert B. Whittinghill worked for Time magazine in Italy and France."),
        ("private-school",dict(organization_name_as_found=None,employer_name_status="unnamed"),
         "Before Army entry Robert B. Whittinghill taught French and Italian at an unnamed private school near Cornell."),
    ):
        timing="Before Army entry in July 1941; the actual end date and sequence of the two civilian jobs are unknown."
        amend("affiliations",f"robert-whittinghill-{k}-b1012",end_date=None,date_precision=timing,research_notes=ROBERT,**fields)
        revise(f"employment-robert-whittinghill-{k}-b1012",statement,ROBERT,timing,(("hoover",S),("fsj84",CTX)))
    amend("affiliations","derwent-whittlesey-harvard-b1012",organization_key=P+"harvard",
          role_title="Geography faculty; full professor by 1943",employer_name_status="named",research_notes=DERWENT)
    revise("employment-derwent-whittlesey-harvard-b1012",
           "Harvard appointed Derwent Whittlesey to its geography faculty in 1928; he had attained full professor rank by 1943.",
           DERWENT,"The 1928 appointment documents earlier employment; no immediate OSS predecessor is established.",
           (("crimson",S),("academy",S),("uchicago29",CTX)))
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
