"""Review Box 799 against signed orders, Army observations and Allied records."""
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
from scripts.generate_batch1524_box788_closeout import AMB, F, Q, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOCATION, DATE, P = 799, "230/86/42/05", "2026-12-07", "b1535-box799-"
OUT = ROOT / f"research/evidence-box799-closeout_batch-1535_{DATE}.json"
OLD = ("evidence-page479-william-van-cleef-to-samuel-van-hyning-review_batch-978_2026-10-30.json",
       "evidence-page480-elizabeth-van-kuyk-to-robert-vance-review_batch-979_2026-10-30.json",
       "evidence-page480-charles-vanda-to-martha-vandiver-review_batch-980_2026-10-30.json",
       "evidence-page481-e-l-vanduesen-to-thomas-a-varnson-review_batch-981_2026-10-30.json")

DRIEL = ("Kluiters distinguishes two wartime men named Jan Willem van Driel, one associated with British Section D "
         "in 1940 and a different Rotterdam candidate reported in an OSS context in 1945. The Dutch National Archives "
         "independently catalogs the 1945 file and its aliases. The OSS index does not distinguish the two or authorize "
         "transferring the Rozenburg man's reported merchant-seaman occupation to the Rotterdam candidate.")
VANDERWEGE = ("The May 1945 Company B assignment order gives the exact initialized name and matching protected field. "
             "The grade in the line is sergeant, not first lieutenant. The March 1946 padded Army observation is a "
             "post-OSS intake, not an earlier job or evidence of the last unit before OSS.")
HART = ("The protected May 1942 Army entry and the June 1944 OSS travel order agree on the exact initialized name and "
        "protected field. The Army entry supplies a shipping and receiving clerks category, not a company or dates "
        "of civilian work. The OSS order gives his grade at that date, not his first OSS appointment.")
HYNING = ("The CIA historical study identifies the distinctive name as a contributor to a Coordinator of Information "
          "monograph dated 25 March 1942. That date belongs to the report; it does not certify an appointment, "
          "salary or when his participation began or ended. Later economic-administration records do not date earlier work.")
KUYK = ("A scholarly study names Elizabeth Van Kuyk in its OSS account for Spain. It corroborates a plausible wartime "
        "identity but supplies no individualized hiring date or earlier employer. An exact-name postwar trade-association "
        "notice neither establishes the same identity nor documents pre-OSS oil-company employment.")

ROWS = {
    (479,33):row("Jan W Van Driel",DRIEL,"Compare the signed NARA jacket to Dutch inventory 2.13.71, item 2767, and the UK SOE file; require concordant identifiers.",prior=H,identity=AMB,status=ID),
    (479,34):row("John Van Duyne","The Dutch inventory separately attests a similar Van Duyn alias. The missing given-name agreement and absence of a signed cross-reference leave the John Van Duyne filing distinct.","Read both signed OSS jackets and Dutch file 2767 before assigning an alias or earlier unit.",prior=AMB,status=ID),
    (479,35):row("Emile J Van Dyck","The UK SOE catalogue names Emile Jean Elise Van Dyck; the printed Belgian captain notation is compatible. Neither a catalogue title nor an adjacent similar name gives a dateable Belgian unit, a civilian employer, or agency sequence.","Request the British SOE file and the Belgian personnel record for dated prior postings.",prior=H),
    (479,36):row("Margi Van Ende","Exact and expanded-name leads do not securely match the clipped given-name form to wartime and earlier-work records.","Find the original full signature and a dated work reference; do not expand Margi by guesswork."),
    (479,37):row("Marcel Van Essen","The UK SOE catalogue gives the same distinctive name. A zero-padded protected comparison missed and the August 1942 Army literal has no independent bridge to the lieutenant's jacket. No Army occupation is assigned.","Compare the signed SOE file and OSS jacket, including branch and prior appointment.",prior=H),
    (479,38):row("Andrew E Van Esso","A signed postwar Central Intelligence Group record supports a plausible intelligence-context namesake. It does not date a prior wartime job or link a pre-OSS employer.","Obtain a wartime cross-reference and a signed work chronology, not a postwar title.",prior=Q,status=ID),
    (479,39):row("William Van Ewijk","The Dutch Army notation and sergeant grade are printed. The Dutch minesweeper called Willem van Ewijk is a ship, not this person or proof of a naval assignment.","Check Dutch enlisted rolls and the original signed or bilingual name form for a dated posting.",prior=AMB,status=ID),
    (479,40):row("Stephen C Van Fleet","Exact and joined surname variants did not link a dated job and wartime assignment to this initialized filing. Other Van Fleet military biographies do not identify him.","Recover his full middle name and independently dated assignment and work history.",prior=AMB,status=ID),
    (479,41):row("Edwin H Van Gessel","Spacing variants and same-surname civic references do not provide a dated work entry connected to this unnumbered filing.","Find the original signature and corroborating earlier role."),
    (479,42):row("John T Van Hart",HART,"Request the signed pre-service employer statement and first post after May 1942, before assigning an immediate OSS predecessor.",prior=H,old=OCC,identity=F),
    (479,43):row("Alice Van Hoesen","Neither the exact nor joined spelling supplied a reliable wartime bridge to a dated pre-OSS job.","Recover full signed name, employment history and first appointment."),
    (479,44):row("Florence Van Horn","Multiple name variants occur in civil records; no second identifier links a dated organization to this filing.","Verify the signed name, wartime locality and appointment before using directories."),
    (479,45):row("Charles H Van Houten","Two literal Army comparisons do not prove that either card describes the indexed lieutenant colonel. Different roles and dates cannot be combined.","Obtain the commissioning branch and signed officer record before considering the Army literals.",prior=AMB,status=ID),
    (479,46):row("Samuel Van Hyning",HYNING,"Find the original COI report cover and accompanying assignment, payroll or leave records before calling COI the employer.",prior=H),
    (480,1):row("Elizabeth Van Kuyk",KUYK,"Follow the study's cited RG 226 records for original identification and appointment; check a dated earlier employer independently.",prior=AMB,identity=Q,status=ID),
    (480,2):coded("Rene W Van Lacke","The protected August 1942 match gives a paymaster, payroll clerk or timekeeper category. It does not establish work dates, employer or subsequent assignment.","Locate the signed payroll employer and dated posting."),
    (480,3):row("Piet Van Leer","The July 1943 Army literal is unsupported by an independent signed link to the unnumbered filing. Dutch and U.S. leads do not establish a job.","Check whether Piet is the full signed name and obtain a second wartime identifier.",status=ID),
    (480,4):coded("R V Van Liew","The exact April 1942 Army comparison agrees with both printed initials and classifies him in general farm work. It neither supplies his expanded name nor identifies a farm or dates of work.","Recover the signed full name, farm or employer and first military posting."),
    (480,39):row("Rollin N Vandervart","An exact-name cemetery lead is not independently connected to a wartime assignment or pre-service work in this jacket.","Compare signed wartime records and a dated prior-work source before accepting an earlier employer."),
    (480,40):row("Ollie R Vandervender","Vandervender and Vandevender variants did not yield an independently matched dated earlier employer.","Check whether the wartime signature uses the printed or variant spelling."),
    (480,41):row("Benjamin H Vandervoort","Army history documents the exact-initial airborne officer during World War II. His later intelligence work does not identify this unnumbered OSS filing. No employer or assignment is borrowed from his biography.","Seek an individual OSS link and an independent identifier before connecting the documented Army career to this filing.",prior=AMB,status=ID),
    (480,42):row("John R Vandervoort","Only the other same-name filing has the protected Army match. The single literal Army lead here is not independent proof of a duplicate, student status or a named institution.","Compare both jackets and the original Army record; do not attach the other filing's category without a signed bridge.",prior=AMB,status=ID),
    (480,43):coded("John R Vandervoort","This filing has the protected March 1943 Army match and student category. The same-name unnumbered filing remains distinct. No school, degree or paid role follows from the code.","Find the signed name, school and pre-OSS assignment without copying the category to the adjacent file."),
    (480,44):coded("Dale S Vandervort","The protected January 1943 Army match identifies the paymaster, payroll clerk or timekeeper category. The same-initial wartime memorial lead does not identify a pre-service employer.","Find a signed civilian work history and the first military posting."),
    (480,45):row("William H Vanderwege",VANDERWEGE,"Look for the antecedent order and signed pre-service chronology, not the March 1946 observation.",prior=F),
    (480,46):row("Martha V Vandiver","The 1944 Foreign Service Journal list and postwar Kabul clerk reference provide an exact-initial federal-service lead. Neither independently ties a dated earlier appointment to this OSS filing.","Request the original OSS appointment and personnel cross-reference; inspect State records for a dated pre-OSS appointment.",prior=AMB,status=ID),
    (481,1):row("E L Vanduesen","Two initials and spelling variants do not substantiate a full name or a dated earlier organization.","Seek original signature and two independent identifiers before attaching work."),
    (481,2):coded("Delbert E Vangampleare","The protected May 1943 Army record has a spacing variant and the general farm hands category. Box 798's Delbert E Van Camplear has similar spelling and a clipped move note, but neither amounts to a signed cross-reference.","Compare both original jackets and seek a named farm, actual work dates and a signed linkage."),
    (481,3):coded("Vito Vangi","The protected October 1941 Army entry records sailors or deckhands outside the U.S. Navy. A same-name contemporary trade-paper mail list does not establish a ship, an entertainment occupation or a company.","Seek the original seaman or Army work record for the name of a vessel or employer."),
    (481,4):row("Raymond VanHoven","The printed joined spelling is retained. Later professional namesakes and contemporary spacing variants do not link earlier work to this wartime filing.","Find an original signed wartime reference and earlier appointment."),
    (481,5):coded("Nicholas A Vanikiotis","The OSS roster and Army comparison corroborate the identity; the July 1943 Army card identifies student status, not a particular school, admission date, or civilian employer.", "Find the earlier school and military posting; do not infer a degree from the Army status.",prior=F),
    (481,6):row("Harvey T Vann","A September 1945 Army literal and a later same-initial military lead do not independently identify this unnumbered filing or date any pre-OSS employment.","Verify the signed wartime bridge and then check earlier Army and civilian records.",status=ID),
}
PINS={(479,42):("name_agrees","1942-05-18","134",ENTRY),(480,2):("name_agrees","1942-08-31","126",ENTRY),
      (480,4):("name_agrees","1942-04-20","316",ENTRY),(480,43):("name_agrees","1943-03-22","992",ENTRY),
      (480,44):("name_agrees","1943-01-08","126",ENTRY),(480,45):("name_agrees","1946-03-20","499",ENTRY),
      (481,2):("name_conflict","1943-05-14","316",ENTRY),(481,3):("name_agrees","1941-10-08","948",ENTRY),
      (481,5):("name_agrees","1943-07-07","992",ENTRY)}
LITERAL={(479,37):1,(479,42):1,(479,45):2,(480,3):1,(480,4):1,(480,42):1,(480,43):1,(480,44):1,(480,45):1,
         (481,3):1,(481,5):1,(481,6):1}
FIELDS={(479,33):("Sgt","Dutch Ar"),(479,35):("Capt","Belgian"),(479,37):("Lt",""),
        (479,39):("Sgt","Dutch Ar"),(479,45):("Lt Col","")}


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old=[load_old(n) for n in OLD]
    idx,army,tech,codes=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=479",
               archival_identifier="RG 226, Entry A1-224, Box 799",
               locator="Printed pp. 479/33–46, 480/1–4 and 480/39–46, 481/1–6; protected fields withheld."),
          dict(army,key=P+"army",locator="Protected exact/padded and bounded literal observations for Box 799."),
          dict(tech,key=P+"tech",locator="Army entry-card field and date semantics."),
          dict(codes,key=P+"codes",locator="Historical civilian-status categories, not named jobs or work dates.")]
    for k,key in {"driel":"tna-jan-willem-van-driel-b978","dyck":"tna-emile-jean-elise-van-dyck-b978",
                  "essen":"tna-marcel-van-essen-b978","esso":"cia-andrew-van-esso-b978","coi":"cia-samuel-van-hyning-coi-b978",
                  "roster":"elia-nicholas-vanikiotis-b981"}.items():
        d=dict(prior_item(old,"sources",key),key=P+k)
        if k=="coi":
            d.update(stable_url=d["stable_url"]+"#page=14",locator="PDF image 14, note 1; date of COI monograph and named participants.")
        docs.append(d)
    for k,url,title,creator,publisher,date,loc,q in (
        ("kluiters","https://paperzz.com/doc/8705315/dutch-agents-1940-%E2%80%93-1945","Dutch Agents 1940–1945",
         "Frans Kluiters","Author's September 2008 edition (hosted copy)","2008-09","Printed p. 18, two Van Driel entries and notes 212–215.",C),
        ("dutch","https://www.nationaalarchief.nl/sites/default/files/Openbaarheid_2021.ead.pdf#page=2562","Extracten Openbaar 2021: Defence and War Ministries in London",
         "Nationaal Archief","Nationaal Archief","2021","Inventory 2.13.71, item 2767 on p. 2562; 1945 Van Driel alias record.",A),
        ("sectiond","https://www.academia.edu/35641341/Section_D_for_Destruction_Forerunner_of_SOE_Appendix_2_Officers_Agents_and_Contacts_of_Section_D_of_the_Secret_Intelligence_Service",
         "Section D for Destruction, Appendix 2",None,"Author manuscript (hosted copy)",None,"Van Driel profile, Rozenburg candidate only.",C),
        ("hart","https://www.archives.gov/files/research/jfk/releases/2022/104-10165-10140.pdf#page=12","25 June 1944 travel order extract",
         "U.S. Army","National Archives and Records Administration","1944-06-25","Release 104-10165-10140, PDF image 12; grade, exact name and protected match.",A),
        ("wege","https://www.archives.gov/files/research/jfk/releases/2022/104-10165-10121.pdf#page=8","Company B, Special Reconnaissance Battalion assignment orders",
         "U.S. Army","National Archives and Records Administration","1945-05","Release 104-10165-10121, PDF image 8; sergeant entry, exact name and protected match.",A),
        ("spain","https://historiadelpresente.com/wp-content/uploads/2026/11/David-Mota-Zurdo.pdf#page=22","OSS in Spain: archival study and note on personnel",
         "David Mota Zurdo","Historia del Presente","2026","PDF image 22, note 14; named wartime association, not an appointment or earlier employer.",C),
        ("kabul","https://issforum.org/ISSF/PDF/RJISSF-Roundtable-16-23.pdf#page=28","Roundtable review: U.S. representation in Afghanistan",
         None,"H-Diplo",None,"PDF image 28, note 11; cites Martha Vandiver memorandum, 5 May 1948, RG 59, Box 9.",C),
        ("journal","https://afsa.org/sites/default/files/fsj-1944-06-june_0.pdf#page=62","Foreign Service Journal, June 1944",
         None,"American Foreign Service Association","1944-06","PDF image 62, name listing; not an appointment or a chronology.",C),
        ("vandervoort","https://history.army.mil/portals/143/Images/Publications/catalog/6-2.pdf#page=189","Sicily and the Surrender of Italy",
         "Albert N. Garland and Howard McGaw Smyth","U.S. Army Center of Military History",None,
         "PDF image 189; wartime airborne officer of the same initialized name.",B),
        ("vangi","https://www.worldradiohistory.com/Archive-All-Music/Billboard/40s/1941/BB-1941-08-23.pdf#page=56","The Billboard letter list",
         None,"Billboard","1941-08-23","PDF image 56; name-only mail list, no workplace or role.",C),
        ("memorial","https://uswarmemorials.org/html/people_details.php?PeopleID=24836","Nicholas Aristides Vanikiotis: Greek Operational Group monument",
         None,"American War Memorials Overseas",None,"Individual memorial entry; wartime identity corroboration only.",B),
    ):
        docs.append(source(P+k,url,title,creator,publisher,date,loc,q))
    coi_name=prior_item(old,"organizations","coordinator-information-b978")["canonical_name"]
    coi_id,=db.execute("SELECT organization_id FROM organizations WHERE canonical_name=?",(coi_name,)).fetchone()
    orgs=[existing_org(db,"coordinator-information-b978",coi_id),
          existing_org(db,P+"army-org","28a26f92-78af-5a1a-9c09-a843eb5975b4")]
    refs={(479,33):("driel","dutch","kluiters","sectiond"),(479,34):("dutch","kluiters"),(479,35):("dyck",),
          (479,37):("essen",),(479,38):("esso",),(479,42):("hart",),(479,46):("coi",),
          (480,1):("spain",),(480,41):("vandervoort",),(480,45):("wege",),(480,46):("journal","kabul"),
          (481,3):("vangi",),(481,5):("roster","memorial")}
    earlier={(479,42):("1942-05-18",("hart",)),(480,4):("1942-04-20",()),(481,3):("1941-10-08",())}
    additions={}
    for pos,(day,extra) in earlier.items():
        additions[pos]=[result("army-org","United States Army","Army entrant","military_assignment","high",A,
              "Entry date; no specific unit, end date, or transfer is stated.",EARLY,
              f"The matching Army entry records admission to the U.S. Army on {day}, before the creation of OSS.",
              "This is evidence of Army affiliation, not a civilian job or an immediate predecessor unit.",
              ("army",),("tech",)+extra,start=day)]
    scope=set(PINS)|set(LITERAL)|{(479,37)}
    batch=None
    for page in (479,480,481):
        cases={r:(v[0],BOX,v[2],1,v[3],v[4],None,v[5],f"Box 799: {v[6]}",
                  (("army","tech","codes") if (pg,r) in scope else ())+refs.get((pg,r),()),additions.get((pg,r),[]))
               for (pg,r),v in ROWS.items() if pg==page}
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                      reviewer="Before OSS: Box 799 Allied identities, Army orders and distinct student filings")
        if batch is None:
            batch=part
        else:
            for k in ("affiliations","claims","person_updates","research_attempts"):
                batch[k].extend(part[k])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def cite(key,statement,match,timing,support,context=(),**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=match,match_notes=match,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context],**fields)

    cite("identity-jan-willem-van-driel-b978",DRIEL,DRIEL,"The two candidate chronologies cannot be joined by a matching name.",
         ("index","kluiters","dutch"),("sectiond","driel"),claim_confidence="conflicting",publication_status="conflicting")
    for pos,key,ref in (((479,35),"identity-emile-jean-elise-van-dyck-b978","dyck"),
                        ((479,37),"identity-marcel-van-essen-b978","essen"),
                        ((479,38),"identity-andrew-van-esso-b978","esso")):
        note=ROWS[pos][5]
        cite(key,note,note,"The source lacks the dated transition and previous named employer.",("index",ref))
    amend("affiliations","samuel-van-hyning-coi-b978",start_date=None,end_date=None,pre_oss_temporal_basis=EARLY,
          date_precision="Monograph dated 25 March 1942; individual appointment and participation dates unknown.",
          research_notes=HYNING)
    cite("identity-samuel-van-hyning-b978",HYNING,HYNING,"Document date is not an employment interval.",("index","coi"))
    cite("coi-samuel-van-hyning-b978","Samuel Van Hyning is credited as a contributor to the March 1942 COI monograph.",
         HYNING,"Precedes OSS's establishment; participation does not prove paid or immediate preceding employment.",("coi",))
    cite("identity-william-vanderwege-b980","The May 1945 order lists Sergeant William H Vanderwege for Company B, Special Reconnaissance Battalion.",
         VANDERWEGE,"The May 1945 order is a wartime OSS observation. The later Army intake does not date any earlier position.",
         ("index","wege"),("army","tech"))
    occupations={
        (479,42):("john-t-van-hart",978,"","shipping and receiving clerks"),
        (480,2):("rene-w-van-lacke",979,"","paymasters, payroll clerks and timekeepers"),
        (480,4):("r-v-van-liew",979,"","general farm hands"),
        (480,43):("john-r-vandervoort",980,"-row43","students"),
        (480,44):("dale-s-vandervort",980,"-row44","paymasters, payroll clerks and timekeepers"),
        (481,2):("delbert-e-vangampleare",981,"-row2","general farm hands"),
        (481,3):("vito-vangi",981,"-row3","sailors and deckhands outside the U.S. Navy"),
        (481,5):("nicholas-a-vanikiotis",981,"-row5","students"),
    }
    for pos,(stem,n,rs,category) in occupations.items():
        note=ROWS[pos][5]
        day=PINS[pos][1]
        context=("tech",)+(("hart",) if pos==(479,42) else ("roster","memorial") if pos==(481,5) else ())
        timing="Army intake records a broad civilian category; it is not the start or end date of civilian work."
        grade={"claim_confidence":"confirmed"} if pos==(479,42) else {}
        amend("affiliations",f"{stem}-occupation-b{n}",start_date=None,end_date=None,
              pre_oss_temporal_basis=OPEN,date_precision=timing,research_notes=note,identity_confidence=ROWS[pos][3])
        cite(f"occupation-{stem}-b{n}{rs}",f"The Army entry dated {day} records the civilian category {category}.",
             note,timing,("army","codes"),context,claim_type="occupation")
        support=("index","army")+(("hart",) if pos==(479,42) else ())
        cite(f"identity-{stem}-army-b{n}{rs}",note,note,timing,support,
             tuple(k for k in context if k not in support),**grade)

    for pos,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[pos]
        if status in {ID,ARCHIVE}:
            u["archival_review_priority"]="high"
        a.update(key=f"{P}attempt-{pos[0]}-{pos[1]}",query_variant_type="box799_documentary_review",
                 query_text=f'"{name}": Box 799 p. {pos[0]}/{pos[1]}; exact/variant names, wartime chronology and sources for earlier work.',
                 rejection_reasons=note,candidate_sources_rejected=int(status==ID or pos in {(479,37),(480,45),(481,3)}))
        if pos==(480,1):
            batch["claims"].append(dict(key=P+"identity-kuyk",person_id=u["person_id"],claim_type="identity",
                claim_text=KUYK,evidence_paraphrase=KUYK,identity_match_assessment=KUYK,match_notes=KUYK,
                temporal_assessment="The scholarly mention is wartime context and does not establish a pre-OSS work chronology.",
                source_quality=C,claim_confidence="medium",publication_status="publish_qualified",
                sources=[dict(source_key=P+"index"),dict(source_key=P+"spain")]))

    for pair in (((480,42),(480,43)),((479,22),(481,2)),((479,33),(479,34))):
        ids=[db.execute("""SELECT person_id FROM person_source_links JOIN source_records USING(source_record_id)
                        WHERE source_page=? AND source_row_number=?""",pos).fetchone()[0] for pos in pair]
        if ids[0]==ids[1]:
            raise ValueError("A previously distinct Box 799 filing pair was merged.")
    verify_cohort(db,archive,box=BOX,location=LOCATION,
                  printed={pos:PrintedRow(v[0],v[1],*FIELDS.get(pos,("",""))) for pos,v in ROWS.items()},
                  pinned=PINS,literal=LITERAL,padded_matches=frozenset({(480,45)}),padded_misses=frozenset({(479,37)}),
                  spelling_checks={(481,2):("VAN","GAMPLEARE","DELBERT","E")})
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
