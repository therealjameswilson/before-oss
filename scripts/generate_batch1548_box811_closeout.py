"""Review Box 811: protect conflicts and distinguish school, service and work."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import re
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
from scripts.generate_batch1524_box788_closeout import CON, CON_STATUS, DONE, F, Q, coded, row
from scripts.generate_batch1536_box800_closeout import existing_from
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, DATE, LOCATION, P = 811, "2026-12-07", "230/86/42/06", "b1548-box811-"
OUT = ROOT / f"research/evidence-box811-closeout_batch-1548_{DATE}.json"
OLD = ("evidence-page487-waffle-to-waite-review_batch-993_2026-11-03.json",
       "evidence-page487-waite-to-walk-review_batch-994_2026-11-03.json")
EMP, EARLIER = "verified_employer_found", "documented_prewar_employer_found"
LUDWIG = ("The Graz institutional biography spells out Ludwig Anton Wagner and dates his Das Kleine Blatt "
          "editorship to October 1932–April 1933. Das Rote Wien corroborates the earlier reporting and editorship. "
          "The sources distinguish his other publications and an unnamed affiliated publishing house in Austria "
          "from his later U.S. expatriate activity. None establishes his signed wartime link to OSS.")
RICHARD = ("The protected May 1946 Army observation disagrees with the printed name and postdates OSS. "
           "Seven separate exact-initial name leads do not identify this filing or permit adopting any occupational code.")
HARVEY = ("The protected October 1942 Army observation disagrees with the indexed spelling. A later biography "
          "using Wainright is suggestive but does not independently tie that Army card, the OSS filing and an earlier "
          "school together. The previous student classification has been withdrawn from the public profile.")
STUY = ("The House biography gives January 30, 1942 Army enlistment after law studies and later OSS service. "
        "The same-name Army date is corroborating context only; the padded protected comparison missed. "
        "Do not turn the literal occupation code into a verified civilian job or infer an exact OSS transfer date.")
WAITH = ("Yale gives the full Mersereau name and documents the 1939 English instructorship, interruption for Army "
         "service in 1943 and later OSS duty. Cambridge and earlier Yale study are educational. "
         "The 1946 Army endpoint is not an OSS accession date, and the protected enlisted-file miss does not rebut "
         "the institutional biography.")
WAKE = ("The Australian War Memorial and the UK National Archives support Nancy Wake's Hearst journalism in the "
        "1930s and subsequent SOE service. The sources neither identify a specific Hearst title nor establish a "
        "signed individual OSS appointment. British SOE is not treated as OSS, and the journalism's end and last "
        "civilian role remain unproven.")
WALBRIDGE = ("The Naval Institute’s 1947 contributor note records Royal Canadian Air Force service before the "
             "1942 U.S. Navy commission and Navy squadron postings before the later OSS role. It gives neither a "
             "civilian employer nor an individual OSS transfer date. An older Walbridge’s drug-company work is not assigned to him.")
WALDBERG = ("The Eisenhower Library finding aid identifies Patrick Waldberg with OWI, and the Isabelle Waldberg "
            "chronology places him in London on an OWI assignment. The earlier French Army and writing accounts "
            "do not prove a freelance contract and none fixes the OWI-to-OSS sequence or expands the printed K.C. initials.")
WALDEN = ("The two Walden filings share a printed protected field that has no concordant Army observation. "
          "James’s common-name literals do not establish either person's identity, civilian work or a duplicate filing.")
WALDHORN = ("The professional memorial identifies Columbia College education and a New York University medical "
            "degree in 1942. The unit history documents his military hospital assignment and records a transfer "
            "to OSS headquarters. CIA History Staff corroborates his OSS medical association. Medical education "
            "and a military hospital assignment are not evidence of a civilian medical employer.")
WALDO = ("The New York State military museum roster corroborates Troop E of the 101st Cavalry and lists dates "
         "in March 1938 and March 1941. The concordant Army intake records a broad semiprofessional category. "
         "Neither source establishes a named civilian workplace or an exact transfer to OSS.")

ROWS = {
    5:coded("Albert Wagner","The protected February 1942 observation records general farm hands. Eight other name observations do not identify his farm.","Find the signed civilian workplace and earliest assignment.",prior=F),
    6:row("Allan Wagner","Alan, Allan and Allen results do not independently resolve this unnumbered filing or identify pre-service work.","Compare the original signed spelling and two independent markers before borrowing another Wagner’s chronology.",status=ID),
    7:row("Allen Oscar Wagner","The expanded name and surname variants did not produce a dated wartime-to-civilian bridge. Allan’s separate filing remains separate.","Recover a signed identity and dated work evidence."),
    8:row("Bernard G Wagner","Initialized Army and civilian leads do not provide two independent identifiers for this unnumbered filing.","Verify expanded name or rank and a dated earlier role.",status=ID),
    9:row("Charles B Wagner","The padded matching-name Army observation dates to November 1945, after OSS. Several wartime literals do not bridge the shortened index field.","Check original protected spelling and field and dated wartime appointment; no earlier category follows from the postwar observation.",identity=Q,status=ID),
    10:row("Harry Eugene Wagner","Full and initialized name variants did not establish a wartime appointment and independent dated job.","Find the signed original file and a dated work history."),
    11:row("Herta Gloria Wagner","Herta, Hertha and Gloria variants did not independently identify a prior workplace or match this filing.","Find the signed full name and dated civil or wartime employment."),
    12:coded("Lloyd A Wagner","The protected March 1942 Army observation records machine-shop and related work. Two other same-name observations do not supply a factory or relevant title.","Seek the signed civilian employer and first duty assignment.",prior=F),
    13:row("Ludwig Anton Wagner",LUDWIG,"Verify the signed U.S. wartime identity and the name and dates of the Austrian publishing appointment.",prior=Q,old=EARLIER),
    14:coded("Paul A Wagner","The protected February 1942 card records gardeners and groundskeepers, not a particular park, cemetery or employer. Four other literals are separate observations.","Find the signed workplace and earliest duty assignment.",prior=F),
    15:row("Richard D Wagner",RICHARD,"Compare the original jacket and protected field, plus independent dated identity markers.",prior=F,identity=CON,status=CON_STATUS),
    16:row("Shirley Carol Wagner","A modern exact-name obituary describes someone too young for wartime employment. No independent candidate was tied to this index entry.","Recover the historically eligible full signed identity and a relevant dated appointment."),
    17:row("William E Wagner","A protected November 1945 observation agrees in name but postdates OSS. The many earlier same-name Army candidates remain unlinked.","Establish wartime identity and a dated civilian job; do not project the postwar occupation backward.",prior=F,status=ID),
    18:row("Joseph Wago Jr.","Suffix and spacing searches did not securely identify wartime service or an earlier employer for this unnumbered filing.","Preserve Junior, verify signed spelling and earliest work."),
    19:row("Florence E Wagoner","Variant surnames and initialized name leads lack a signed wartime link and dated workplace.","Find signature and employment dates; do not use Waggoner merely as a spelling correction."),
    20:row("David R Wahl","Common-name results lacked sufficient identifiers and a dated service-to-civilian chronology.","Recover full signed name, unit or dated civilian work and an independent corroborator.",status=ID),
    21:row("Harvey W Wainwright",HARVEY,"Compare original signed spelling and both files before restoring a student or employment claim.",prior=F,old=OCC,identity=CON,status=CON_STATUS),
    22:row("Stuyvesant Wainwright",STUY,"Find the dated Army unit-to-OSS order and confirm the printed protected field.",prior=H,old=DONE),
    23:row("James P Waite","The full-field comparison missed. Initialized Waite and Wait names do not resolve earlier work.","Check the signed protected field and require two matching dated identifiers.",status=ID),
    24:row("Wilma Isabel Waite","Expanded name and variant results did not establish her earlier employer or the indexed wartime link.","Find the original signed full name and dated work history."),
    25:row("Eugene Merse Waith",WAITH,"Check active-duty and first OSS appointment orders, preserving the shorter printed middle name.",prior=H,old=EMP),
    26:row("Henry S Wakabayashi","The November 1944 Army literal is not bridged to the filing. Military and university namesakes do not supply an earlier employer.","Find the signed expanded name and independently dated enlistment or civilian work.",status=ID),
    27:row("Nancy Wake",WAKE,"Compare the signed U.S. file with the British SOE file and seek the exact Hearst work dates or contract.",prior=Q,old=EARLIER),
    28:coded("Richard P Wakefield","The protected March 1943 intake records actors and actresses but no company, theater or production.","Seek the original job and Army appointment, not another Wakefield’s credit.",prior=F),
    29:row("Arthur Francis Walber","The full name and Walber and Walbert variants did not secure a dated identity or earlier job.","Recover signed spelling and a dated work statement; keep Walbert separate."),
    30:row("Charles R Walbert","An abbreviated index field and same-name variants did not supply corroborated individual chronology or workplace.","Obtain the original field and two corroborating identifiers.",status=ID),
    31:row("George O Walbridge",WALBRIDGE,"Seek the RCAF and Navy posting orders and a pre-service employment or education record.",prior=H,old=DONE),
    32:row("Albert R Walcott","The January 1942 Army literal lacks a protected bridge or second identifier and names no employer for the indexed filing.","Obtain full signed name, independent unit or locality, and matched earlier work.",status=ID),
    33:row("Patrick K.C. Waldberg",WALDBERG,"Verify expanded initials and the OWI and OSS chronology in the signed files.",prior=Q,old=DONE),
    34:row("Carl O Walden",WALDEN,"Check both original jackets and the protected field; do not infer a duplicate.",prior=CON,old=CON_STATUS),
    35:row("James E Walden",WALDEN,"Require two independently dated identifiers before selecting any same-name Army candidate.",prior=CON,old=CON_STATUS),
    36:row("Herbert F Waldhorn",WALDHORN,"Find a dated civilian internship or hiring record, and the effective transfer order, before naming a prior civilian employer.",prior=F,old=DONE),
    38:row("Maturin F Waldo",WALDO,"Seek the signed pre-service work and original Guard-to-Army and OSS orders.",prior=F,old=DONE),
    39:row("Phyllis H Waldo","The initialized name remains unanchored; Maturin’s nearby filing does not establish any relationship or supply her work history.","Find the original signed identity and a dated earlier role."),
    40:row("Henry H Waldon","The captain grade and similar Waldon or Walden spellings do not distinguish the person or establish prior work.","Verify branch, commission record and signed earlier work."),
    41:row("Arthur Leonard Waldo-Stefans","Hyphenated and spaced variants produced no signed identity-to-work link. Shortening the two-part surname would introduce namesakes.","Recover signed original spelling, wartime appointment and an earlier dated job."),
}
PINS = {(487,r):(match,day,code,ENTRY) for r,match,day,code in (
    (5,"name_agrees","1942-02-05","316"),(9,"name_agrees","1945-11-20","000"),
    (12,"name_agrees","1942-03-05","678"),(14,"name_agrees","1942-02-13","340"),
    (15,"name_conflict","1946-05-28","992"),(17,"name_agrees","1945-11-16","010"),
    (21,"name_conflict","1942-10-03","992"),(28,"name_agrees","1943-03-11","002"),
    (38,"name_agrees","1941-03-29","068"))}
LITERAL = {(487,r):n for r,n in ((5,9),(9,7),(12,3),(14,5),(15,7),(17,21),(22,1),(26,1),(28,1),(32,1),(35,7),(38,1))}
EXACT=frozenset((487,r) for r in (23,25,34,35))
SHARED=frozenset((487,r) for r in (34,35))
PADDED=frozenset({(487,22)})
FIELDS={35:("Pvt.",""),38:("T/Sgt.",""),40:("Capt.","")}


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    note,=db.execute("SELECT notes_raw FROM source_records WHERE source_page=487 AND source_row_number=25").fetchone()
    if not re.fullmatch(r"ASN [0-9]{3}",note or ""):
        raise ValueError("Recheck the printed Waith annotation.")
    fields=FIELDS|{25:("Lt.",note)}
    verify_cohort(db,archive,box=BOX,location=LOCATION,printed={
        (487,r):PrintedRow(v[0],v[1],*fields.get(r,("",""))) for r,v in ROWS.items()},pinned=PINS,literal=LITERAL,
        exact_misses=EXACT,padded_misses=PADDED,padded_matches=frozenset({(487,9)}),shared_misses=SHARED)
    old=[load_old(n) for n in OLD]
    idx,army,tech,codes=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=487",locator="Printed Box 811 records, p. 487; protected fields withheld."),
          dict(army,key=P+"army",locator="Box 811 protected comparisons and bound name leads."),
          dict(tech,key=P+"tech",locator="Enlistment and Reserve observations are not civilian job dates."),
          dict(codes,key=P+"codes",locator="Civilian category tables are not employer or school records.")]
    for k,old_key in (
        ("graz","graz-ludwig-wagner-b993"),("house","house-stuyvesant-wainwright-b993"),
        ("awm","awm-nancy-wake-b994"),("yale","yale-eugene-waith-b994"),
        ("navy","usni-george-walbridge-b994"),("gagosian","gagosian-patrick-waldberg-b994"),
        ("unit","med-dept-herbert-waldhorn-b994"),("guard","ny-military-maturin-waldo-b994"),
    ):
        docs.append(dict(prior_item(old,"sources",old_key),key=P+k))
    for k,url,title,author,publisher,date,loc,quality in (
        ("vienna","https://www.dasrotewien.at/seite/wagner-ludwig","Wagner, Ludwig",None,"Das Rote Wien",None,
         "Early newspaper work, editorship and unnamed affiliated publishing appointment.",B),
        ("vienna-record","https://agso.uni-graz.at/archive/marienthal/archiv/taschwer_klaus/berichte_der_exekutive_marienthal/4_t.htm",
         "Executive reports on Marienthal: document 4",None,"Archive for the History of Sociology in Austria",None,
         "Contemporary report links Ludwig Wagner (Wielander) to Arbeiter-Zeitung editorial work; its wording is tentative.",A),
        ("tna","https://www.nationalarchives.gov.uk/explore-the-collection/stories/nancy-wake/","Nancy Wake",None,"The National Archives (UK)",None,
         "Biography and selected SOE personnel file images (HS 9/1545); 1930s reporting and British service.",A),
        ("proceedings","https://www.usni.org/magazines/proceedings/1947/january/shadow-dagger","Shadow to Dagger",
         "George O. Walbridge","U.S. Naval Institute Proceedings","1947-01",
         "Contributor biographical note: 1942 Navy commission after RCAF, followed by Navy postings and later OSS service.",C),
        ("eisenhower","https://www.eisenhowerlibrary.gov/sites/default/files/research/finding-aids/pdf/jackson-cd-papers.pdf#page=26",
         "C. D. Jackson Papers finding aid",None,"Dwight D. Eisenhower Presidential Library",None,
         "PDF image 26, Patrick Waldberg file listing marked OWI; not an individual appointment order.",A),
        ("waldberg-chronology","https://www.isabellewaldberg.com/en/biography_2.html","Biographical points of reference: 1942",None,
         "Isabelle Waldberg archive website",None,"1942 chronology records Patrick Waldberg’s OWI assignment.",B),
        ("waldhorn-obit","https://stage.pep-web.org/content/PAQ.050.0411A","Herbert F. Waldhorn—1919–1981",
         "Charles Brenner","The Psychoanalytic Quarterly","1981",
         "Public biographical abstract identifies Columbia College and medical graduation at NYU in 1942.",C),
        ("waldhorn-cia","https://www.cia.gov/static/38233029d79c8b5f44b7ca3f85b5b39d/Fighting-Doctors-of-OSS.pdf#page=15",
         "The Fighting Doctors of the Office of Strategic Services",None,"CIA, Studies in Intelligence",None,
         "PDF image 15: Herbert Waldhorn named in the OSS physician cohort; exact transfer date not specified.",B),
    ):
        docs.append(source(P+k,url,title,author,publisher,date,loc,quality))
    orgs=[]
    for k in ("us-army-canonical-b993","yale-law-school-canonical-b993","assembly-democratic-austrian-republic-b993","das-kleine-blatt-b993",
              "us-army-b994","yale-university-b994","hearst-newspapers-b994","french-resistance-b994","soe-b994",
              "us-navy-b994","rcaf-b994","owi-b994","french-army-b994","74th-general-hospital-b994","101st-cavalry-b994"):
        oid=prior_item(old,"organizations",k).get("organization_id")
        orgs.append(existing_org(db,k,oid) if oid else existing_from(db,old,k))
    orgs.extend(existing_org(db,P+k,oid) for k,oid in (
        ("cambridge","69806d5e-8267-5dfd-b5e2-0d0a4be8ea35"),("columbia","39f5ec64-6690-5937-af9e-b32d0fe96171"),
        ("arbeiter","d8101410-870a-5bf4-a9a5-00119ddebc09")))
    orgs.append(dict(key=P+"nyu-med",canonical_name="New York University Medical School",historical_name="New York University Medical School",
                     organization_type="medical school",sector="academia_and_research",city="New York",state_or_region="New York",
                     country="United States",normalization_notes="School as identified in the memorial, not a hospital or civilian employer."))
    refs={13:("graz","vienna","vienna-record"),22:("house",),25:("yale",),27:("awm","tna"),31:("navy","proceedings"),
          33:("gagosian","eisenhower","waldberg-chronology"),36:("unit","waldhorn-obit","waldhorn-cia"),38:("guard",)}
    additions={
        13:[
            result("arbeiter","Arbeiter-Zeitung","Correspondent","professional_affiliation","medium",B,
                   "Occasional reporting from 1921; special-correspondent role reported from 1927.",EARLY,
                   "Graz and Das Rote Wien credit the candidate Ludwig Wagner with early Arbeiter-Zeitung reporting.",
                   "Named professional affiliation; original payroll and the signed OSS link are not established.",
                   ("graz","vienna"),("vienna-record",),location=("Vienna",None,"Austria")),
            result(None,None,"Publishing worker (title unstated)","employment","medium",B,
                   "Reported after 1934 and before exile in 1938; publisher not named.",EARLY,
                   "Graz and Das Rote Wien report a later Austrian job at a publisher affiliated with the Vaterländische Front.",
                   "The publisher’s name and individual job title are not established; the affiliated political organization is not recorded as the employer.",
                   ("graz","vienna"),field="unnamed",location=(None,None,"Austria")),
        ],
        25:[result("cambridge","Cambridge University","Student","student","high",B,
                   "One year after the 1935 Yale B.A. and before the 1939 Ph.D.",EARLY,
                   "Yale’s memorial records a year at Cambridge before Waith returned to finish his doctorate.",
                   "Study, not employment or proof of a specific Cambridge college.",("yale",),location=("Cambridge",None,"United Kingdom"))],
        36:[
            result("columbia","Columbia College","College student","student","high",C,
                   "Attendance before medical school; dates and degree unverified.",EARLY,
                   "The published memorial reports Herbert F. Waldhorn’s Columbia College attendance.",
                   "Educational institution; no salary, teaching or employer is inferred.",("waldhorn-obit",),("waldhorn-cia",),
                   location=("New York","New York","United States")),
            result("nyu-med","New York University Medical School","Medical student","student","high",C,
                   "Graduation in 1942; matriculation date unstated.",EARLY,
                   "The memorial states Waldhorn graduated from New York University Medical School in 1942.",
                   "A medical qualification, not civilian medical employment.",("waldhorn-obit",),("waldhorn-cia",),end="1942",
                   location=("New York","New York","United States")),
        ],
    }
    scope={r for _,r in PINS.keys()|LITERAL.keys()|EXACT|PADDED}
    cases={r:(v[0],BOX,v[2],1,v[3],v[4],["Eugene Mersereau Waith"] if r==25 else None,v[5],v[6],
              (("army","tech","codes") if r in scope else ())+refs.get(r,()),additions.get(r,[])) for r,v in ROWS.items()}
    batch=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=487,
                   reviewer="Before OSS: Box 811 service, education, named jobs and conflicting protected fields")

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,match,timing,support,context=(),**fields):
        cites=[dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context]
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=match,match_notes=match,temporal_assessment=timing,sources=cites,**fields)

    for r,affkey,claimkey,category in (
        (5,"albert-wagner-army-category-b993","army-category-albert-wagner-b993","farm hands, general farms"),
        (12,"lloyd-a-wagner-army-category-b993","army-category-lloyd-a-wagner-b993","machine shop and related occupations, n.e.c."),
        (14,"paul-a-wagner-army-category-b993","army-category-paul-a-wagner-b993","gardeners and grounds keepers"),
        (28,"richard-p-wakefield-army-occupation-b994","occupation-richard-p-wakefield-b994","actors and actresses"),
        (38,"maturin-f-waldo-army-occupation-b994","occupation-maturin-f-waldo-b994","semiprofessional occupations, n.e.c."),
    ):
        timing="Army intake is the observation date, not a job interval, an employer or an OSS assignment date."
        amend("affiliations",affkey,end_date=None,relationship_type="unknown",pre_oss_temporal_basis=OPEN,
              date_precision=timing,research_notes=ROWS[r][5])
        revise(claimkey,f"The protected Army observation dated {PINS[487,r][1]} records the category: {category}.",
               ROWS[r][5],timing,("army","codes"),("tech",))
    amend("affiliations","harvey-w-wainwright-army-category-b993",occupation=None,end_date=None,relationship_type="unknown",
          pre_oss_temporal_basis=OPEN,identity_confidence=CON,claim_confidence="conflicting",publication_status="withheld_low_confidence",
          date_precision="The protected Army observation does not independently identify this filing.",research_notes=HARVEY)
    revise("army-category-harvey-w-wainwright-b993","The student category is not assigned to the indexed Harvey W Wainwright.",
           HARVEY,"The mismatching Army observation supplies no accepted earlier affiliation.",("index","army"),("tech","codes"),
           claim_type="occupation",claim_confidence="conflicting",publication_status="withheld_low_confidence")
    for key,text in (("identity-harvey-w-wainwright-b993",HARVEY),("identity-richard-d-wagner-b993",RICHARD)):
        revise(key,text,text,"The conflicting observation does not date the indexed person’s earlier work.",
               ("index","army"),("tech",),claim_confidence="conflicting",publication_status="conflicting")
    for key in ("conflict-carl-walden-b994","conflict-james-walden-b994"):
        revise(key,WALDEN,WALDEN,"The shared field and unlinked literals do not supply civilian chronology.",("index","army"),("tech",))

    amend("affiliations","ludwig-wagner-kleine-blatt-b993",employer_name_status="named",research_notes=LUDWIG)
    revise("employment-ludwig-wagner-kleine-blatt-b993","Graz dates Ludwig Anton Wagner’s Das Kleine Blatt editorship to October 1932–April 1933.",
           LUDWIG,"Documented earlier employment for a probable candidate, not a confirmed direct predecessor.",("graz","vienna"))
    amend("affiliations","stuyvesant-wainwright-army-b993",role_title="U.S. Army enlisted soldier before OSS",research_notes=STUY)
    revise("army-stuyvesant-wainwright-b993","The House biography dates Wainwright’s Army enlistment to January 1942 and reports later OSS command.",
           STUY,"Original OSS effective date and the exact preceding assignment are not given.",("house",),("index","army"))
    amend("affiliations","eugene-waith-yale-b994",employer_name_status="named",research_notes=WAITH)
    amend("affiliations","eugene-waith-army-b994",end_date=None,role_title="U.S. Army enlisted soldier before OSS",
          date_precision="Army entry in 1943, later OSS service. The biography’s 1946 Army end is not a transfer date.",research_notes=WAITH)
    revise("army-eugene-waith-b994","Yale documents a 1943 Army entry followed by wartime OSS duty.",
           WAITH,"No exact transfer date or intervening Army unit is given.",("yale",),("index","army"))
    revise("last-civilian-eugene-waith-yale-b994","Yale appointed Waith as Instructor in English in 1939; he interrupted teaching for Army service in 1943.",
           WAITH,"Explicit last documented civilian appointment before Army service, not direct entry to OSS.",("yale",),("index",))
    amend("affiliations","nancy-wake-hearst-b994",end_date=None,last_civilian_pre_service=False,employer_name_status="named",
          date_precision="1930s Paris journalism; exact hiring date, departure and individual publication unknown.",research_notes=WAKE)
    revise("hearst-nancy-wake-b994","The Australian War Memorial and the UK National Archives identify Nancy Wake as a Hearst journalist in the 1930s.",
           WAKE,"Earlier civilian work for the probable identity; final civilian role and OSS dates are unverified.",
           ("awm","tna"),claim_type="other_pre_oss_affiliation")
    for key,affkey,text in (("resistance-nancy-wake-b994","nancy-wake-resistance-b994","Wake volunteered with the French Resistance."),
                            ("soe-nancy-wake-b994","nancy-wake-soe-b994","Wake served with the British Special Operations Executive.")):
        amend("affiliations",affkey,pre_oss_temporal_basis=OPEN,research_notes=WAKE)
        revise(key,text,WAKE,"Wartime dates are documented independently of the unresolved OSS-file relationship.",("awm","tna"))
    amend("affiliations","george-walbridge-navy-b994",end_date=None,
          date_precision="1942 commissioning followed by Navy squadron duty; OSS participation began sometime after D-Day.",research_notes=WALBRIDGE)
    revise("navy-george-walbridge-b994","The Naval Institute identifies Walbridge’s U.S. Navy postings before OSS service.",
           WALBRIDGE,"After D-Day is a lower bound for OSS service, not an exact Navy transfer date.",("proceedings",),("navy",))
    amend("affiliations","patrick-waldberg-owi-b994",research_notes=WALDBERG)
    revise("owi-patrick-waldberg-b994","The Eisenhower Library lists Waldberg under OWI; the biographical chronology describes his London assignment.",
           WALDBERG,"Wartime OWI affiliation for the probable identity; no individual OSS handoff is established.",
           ("eisenhower","waldberg-chronology"),("gagosian",))
    amend("affiliations","patrick-waldberg-writer-b994",relationship_type="unknown",end_date=None,research_notes=WALDBERG,
          date_precision="Identified as an American writer in a 1937 biographical account, without an employment interval.")
    revise("writer-patrick-waldberg-b994","The retrospective identifies Waldberg as a writer in 1937 but does not identify an employer or employment arrangement.",
           WALDBERG,"Earlier occupation only; salaried or independent work cannot be inferred.",("gagosian",),("eisenhower",))
    amend("affiliations","herbert-waldhorn-74gh-b994",start_date=None,end_date=None,
          date_precision="The 1945 hospital history names his assignment and an OSS transfer; exact personal posting dates are unknown.",research_notes=WALDHORN)
    revise("hospital-herbert-waldhorn-b994","The 74th General Hospital history places Waldhorn on its staff and records a transfer to OSS headquarters.",
           WALDHORN,"A military hospital assignment, with no exact transfer date or civilian employer.",
           ("unit","waldhorn-cia"),("waldhorn-obit",))
    amend("affiliations","maturin-waldo-101cav-b994",end_date=None,
          date_precision="Roster lists March 1938 and March 1941 dates; these do not establish the end of unit duty.",
          research_notes=WALDO)
    revise("cavalry-maturin-waldo-b994","The New York State roster identifies Troop E, 101st Cavalry, as Maturin Waldo’s earlier unit.",
           WALDO,"Do not infer the end of this unit assignment or the direct OSS predecessor from the roster dates.",("guard",),("army",))

    for r,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[r]
        if status in {ID,ARCHIVE,CON_STATUS}:
            u["archival_review_priority"]="high"
        a.update(query_variant_type="box811_documentary_review",
                 query_text=f'"{name}": p. 487/{r} Box 811; earlier employer, institution and protected wartime identity review.',
                 rejection_reasons=note,candidate_sources_rejected=int(status in {ID,CON_STATUS} or r in (5,12,14,16,22,27,31,33,39)))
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
