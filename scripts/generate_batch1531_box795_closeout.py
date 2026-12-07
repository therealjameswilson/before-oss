"""Review Box 795 while preserving two Usher filings and conflicting Army name/date observations."""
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
from scripts.generate_batch1524_box788_closeout import AMB, CON, CON_STATUS, DONE, F, Q, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, PAGE, LOCATION, DATE, P = 795, 478, "230/86/42/04", "2026-12-07", "b1531-box795-"
OUT = ROOT / f"research/evidence-box795-closeout_batch-1531_{DATE}.json"
OLD = "evidence-page478-henry-untermeyer-to-robert-vacasovich-review_batch-975_2026-10-30.json"
VERIFIED, QUAL = "verified_employer_found", dict(claim_confidence="medium",publication_status="publish_qualified")
UPDIKE = ("The padded protected comparison missed. An Army literal, the later Comptroller General decision and Cornell's "
          "record of Furman H Updike are useful leads, but do not independently bridge the protected identifier or establish a "
          "wartime posting or prior employer. Cornell study is a candidate's education, not employment.")
URDAL = ("The protected Army comparison returned Sigfred, not printed Sigfried. The distinctive surname and aligned field offer "
         "a probable candidate; the literal search did not independently bridge the spelling. The card shows a sailor/deckhand "
         "category, not the identity of a shipping employer or dates of work.")
URSIN = ("The 1941 Foreign Service Journal names the initialized Prague visitor. His obituary independently describes "
         "study and work at the U.S. Embassy and then the American consulate, Washington after its 1940 closure, and later "
         "wartime OSS London service. No specific Washington job, last civilian employer or exact date of OSS entry is given.")
USHER = ("Both Army observations disagree with the name on this protected index field. One has an unusable date punch. "
         "Neither provides an employment or duty finding for this filing. The next Richard E Usher entry has a different "
         "printed field and may not be identified from either observation.")
VLAD = ("Columbia groups his Pasadena Junior College and Roosevelt High records in 1940–1942. Rahkonen and Hartsock identify "
        "California teaching before September 1942 induction, earlier Army duties at Camp Roberts, Army-sponsored language "
        "study in Seattle in May 1943–April 1944, and an August 1944 OSS assignment. General liner notes mention Vermont but "
        "do not date a specific pre-induction school; the Putney appointment in the paper is postwar.")
USUDA = ("The corrected 1945 OSS order explicitly names Yoshisada Katoi Usuda as a civilian employee. "
         "The order does not document a prior employer or date his first appointment.")
USUDA_REVIEW = ("The local museum's donor-based account names Yoshisada Karlo Usuda and mentions Japanese Embassy "
                "employment, without a dated appointment or an independent identity bridge. Candidate withheld.")
STELLA = ("The CIA Museum directly identifies the distinctive name as a civilian OSS employee and records successive "
          "Research and Analysis and Secret Intelligence duties. It does not name an employer before OSS or give the initial "
          "appointment date. An exact surname without the matching forename in club notices does not document her earlier work.")

ROWS = {
    2:row("Furman H Updike",UPDIKE,"Ask for signed full name, protected field type, civilian work history and wartime posting; verify the college candidate independently.",prior=H,identity=Q,status=ID),
    3:coded("George A Upperman","The protected April 1945 card agrees with the initialized name and supplies the stenographers/typists category, not a named employer or date of civilian work.","Find the signed prior work and first OSS appointment."),
    4:row("Thomas G Upton","The padded field missed. Two literal Army cards disagree in intake timing and occupation; neither is a dated prior employment record for the filing.","Check original field type and full name and two corroborating identifiers.",status=ID),
    5:row("George S Ura","An initialized directory entry and separately recorded relocation/veteran names do not link to this filing. Do not equate the middle initial S with a name from another Ura record.","Find original full name and wartime discharge or signed employment form.",prior=AMB,status=ID),
    6:row("John W Urban","Two literal Army leads with different dates and categories do not identify this seven-digit-ineligible filing or its employer.","Use original protected field type and two independent identity corroborators.",status=ID),
    7:coded("Louis Urbano","The protected November 1942 card records the shipping and receiving class but does not name a firm or date a civilian job.","Find the signed prior employer and first service assignment."),
    8:row("Louis J Urbanski","The exact January 1946 observation corroborates the initialized name but is too late to date a job before OSS. Do not transfer the nearby Urbano occupation.","Find the earlier signed wartime and civilian work history.",prior=H),
    9:row("Sigfried Urdal",URDAL,"Seek records expressly linking Sigfried and Sigfred and a dated maritime employer.",prior=H,old=OCC,identity=Q,status=ID),
    10:coded("Maurice Urdang","The July 1943 protected entry records a nonspecific managers/officials category, not a firm, named job, or start and end dates.","Find the signed management history and next assignment; reject same-surname later authors."),
    11:row("Paul M Ursin",URSIN,"Find State Department register/appointment records and determine the Washington role and first dated OSS appointment.",prior=H,old=DONE),
    12:row("Joseph Ursiny","The exact comparison missed; Ursiny/Ursini readings do not independently identify the filing or a dated earlier employer.","Verify printed spelling and original field type, then signed earlier work.",status=ID),
    13:row("George H Usher","Namesake career and war roster results do not independently identify this unnumbered filing or a pre-OSS job.","Require two independent identifiers, then seek signed previous work."),
    14:row("Martha E Usher","The one April 1943 literal is not linked to the protected notation or to a dated earlier job. Other Usher biographies are not evidence for Martha.","Determine original field type and verify name, civilian work and posting.",status=ID),
    15:row("Richard E Usher",USHER,"Inspect the original personnel jacket and source conversion; keep the second printed row distinct.",prior=CON,old=CON_STATUS),
    16:row("Richard E Usher","This second filing has different protected field formatting. Do not import the two conflicting card observations for the preceding row. No earlier job is independently established.","Verify original field type and signature; do not merge the two filings.",prior=AMB,status=ID),
    17:row("Vladimir Ussachevsky",VLAD,"Seek dated teaching contracts and April–August 1944 Army orders; do not project postwar jobs backwards.",prior=H,old=VERIFIED),
    18:row("Yoshisada Usuda",USUDA,"Seek a signed earlier employment statement and initial appointment.",prior=H,identity=F),
    19:coded("James C Utrecht","The matched September 1942 reserve card reports student status only. No named school, enrollment interval, or pre-OSS firm was verified.","Find the signed earlier education and first active-duty order."),
    20:row("Anton S Utz","The only June 1944 literal is an unlinked name lead. Alternate Anthony/Otto forms do not corroborate earlier work.","Keep the printed name; find signed full name and work history.",status=ID),
    21:row("Stella T Uzdawinis",STELLA,"Find a signed pre-OSS work history and the first civilian appointment. Do not infer prior clerical work from OSS branch assignment.",prior=H,identity=F),
    22:row("E V Uzes","No expanded name was independently verified. Uzes/Uzès are search variants, not evidence of nationality, employer or rank.","Inspect the signed full name and an independently dated earlier role."),
}
PINS={(PAGE,r):x for r,x in (
    (3,("name_agrees","1945-04-27","137",ENTRY)),(7,("name_agrees","1942-11-30","134",ENTRY)),
    (8,("name_agrees","1946-01-29","177",ENTRY)),(9,("name_conflict","1941-01-27","948",ENTRY)),
    (10,("name_agrees","1943-07-14","097",ENTRY)),(15,("name_conflict","1942-07-18","684",ENTRY)),
    (19,("name_agrees","1942-09-09","992",RES)),
)}
LITERAL={(PAGE,r):n for r,n in ((2,1),(3,1),(4,2),(6,2),(7,1),(8,1),(10,1),(14,1),(19,1),(20,1))}
PAD=frozenset({(PAGE,2),(PAGE,4)})
MISSES=frozenset({(PAGE,12),(PAGE,17)})


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old=[load_old(OLD),load_old("evidence_women-pathways_batch-026_2026-07-29.json")]
    idx,army,tech,codes=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=478",archival_identifier="RG 226, Entry A1-224, Box 795",
               locator="Printed p. 478 rows 2–22; both Richard E Usher records kept distinct."),
          dict(army,key=P+"army",locator="Protected exact/padded and scoped literal comparisons; unusable date remains null."),
          dict(tech,key=P+"tech",locator="Army card date, name and civilian occupation context."),
          dict(codes,key=P+"codes",locator="Army historical category, not a named employer or a date of a civilian job.")]
    for k,key in {"gao":"gao-furman-updike-b975","ursin":"washington-post-paul-ursin-b975",
                  "fsj":"foreign-service-journal-paul-ursin-b975","columbia":"columbia-ussachevsky-finding-aid-b975",
                  "unt":"unt-ussachevsky-paper-b975","order":"jhcny-oss-usuda-travel-order-b975"}.items():
        doc=dict(prior_item(old,"sources",key),key=P+k)
        if k=="order":
            doc.update(stable_url=doc["stable_url"]+"#page=11",locator="Corrected April 1945 order, PDF image 11, paragraph 1; spelling and civilian designation verified visually.")
        if k=="fsj":
            doc.update(stable_url=doc["stable_url"]+"#page=62",locator="January 1941, printed p. 59, Department Visitors column; initialized name and Prague.")
        docs.append(doc)
    for k,url,title,creator,publisher,date,loc,q in (
        ("cornell","https://ecommons.cornell.edu/bitstream/handle/1813/26794/028_22.pdf?isAllowed=y&sequence=1#page=14",
         "Cornell Alumni News, volume 28, number 22",None,"Cornell Alumni News",None,"PDF image 14; Furman H. Updike listed with 1919–20 attendance notation; not an OSS bridge.",B),
        ("liners","https://www.dramonline.org/albums/music-of-vladimir-ussachevsky/notes",
         "Music of Vladimir Ussachevsky: liner notes",None,"New World Records / DRAM",None,"Biographical section; broader early teaching account, not a dated claim for a particular Vermont employer.",C),
        ("museum-candidate","https://afinecollection.wordpress.com/2011/12/07/robe-graduation-present-so-much-more-1938/",
         "Robe / graduation present / so much more, 1938","Joanna Church","A Fine Collection","2011-12-07",
         "Donor recollection of a same-name candidate's Japanese Embassy employment; no payroll dates or independent link to the OSS record.","D_correlative_or_secondary"),
        ("stella","https://www.cia.gov/legacy/museum/artifact/stella-uzdawiniss-office-of-strategic-services-pendant/",
         "Stella Uzdawinis's Office of Strategic Services Pendant","CIA Museum","Central Intelligence Agency",None,
         "Artifact description; civilian OSS assignments in Research and Analysis and Secret Intelligence only.",A),
    ):
        docs.append(source(P+k,url,title,creator,publisher,date,loc,q))
    orgmap={"pasadena":"Pasadena Junior College","roosevelt":"Roosevelt High School (Los Angeles)","eastman":"Eastman School of Music"}
    ids={}
    for k,name in orgmap.items():
        oid,=db.execute("SELECT organization_id FROM organizations WHERE canonical_name=?",(name,)).fetchone()
        ids[k]=oid
    # Recover the original State Department organization from the earlier subject's linked affiliation.
    ids["state"],=db.execute("""SELECT DISTINCT a.organization_id FROM affiliations a
                JOIN person_entities pe USING(person_id) JOIN organizations o USING(organization_id)
                WHERE pe.display_name='Paul M Ursin' AND o.canonical_name='United States Department of State'""").fetchone()
    ids["army"]="28a26f92-78af-5a1a-9c09-a843eb5975b4"
    orgs=[existing_org(db,P+k,o) for k,o in ids.items()]
    orgs.extend([
        dict(key=P+"charles",canonical_name="Charles University",historical_name="Charles University",
             organization_type="university",sector="academia_and_research",city="Prague",
             normalization_notes="Graduate attendance in Prague; do not assign a specific wartime campus or degree date without the academic record."),
        dict(key=P+"uw-astp",canonical_name="Army Specialized Training Program at the University of Washington",
             historical_name="Army Specialized Training Program at the University of Washington",
             organization_type="military training program",sector="military",city="Seattle",state_or_region="Washington",country="United States",
             normalization_notes="Army-sponsored academic instruction, not university employment; program distinguished from the university."),
    ])
    additions={11:[
        result("charles","Charles University","Graduate student in history","student","high",C,
               "Graduate study in Prague during the earlier diplomatic work; exact term and degree date unstated.",EARLY,
               "The obituary identifies graduate study in Prague before or alongside his diplomatic-post work.",
               "The Foreign Service Journal supports the Prague association, not an academic completion date.",("ursin",),("fsj",),location=("Prague",None,None)),
        result("state","U.S. Embassy in Prague","Embassy employee; title unstated","government_assignment","high",C,
               "Before the American consulate role; appointment and transition dates unstated.",EARLY,
               "The obituary separates the U.S. Embassy appointment from subsequent American consulate work.",
               "No Washington appointment or effective OSS transfer is named.",("ursin",),("fsj",),location=("Prague",None,None)),
        ],
        17:[
        result("eastman","Eastman School of Music","Graduate composition student","student","high",B,
               "Graduate work at Eastman, ending with the 1939 composition doctorate reported in the study.",EARLY,
               "The finding aid and academic study identify earlier composition study at Eastman.",
               "Graduate study and the later public school and college employment were different roles.",("columbia","unt"),end="1939",
               location=("Rochester","New York","United States")),
        result("army","U.S. Army, Camp Roberts","Chaplain's assistant and organist","military_assignment","high",C,
               "After September 1942 induction and before the May 1943 Army language training; precise assignment dates unstated.",EARLY,
               "The archival study places Ussachevsky at Camp Roberts before Army-sponsored language study.",
               "The earlier assignment is not the immediate pre-OSS unit.",("unt",),location=(None,"California","United States")),
        result("uw-astp","University of Washington, Army Specialized Training Program","Chinese area and language trainee","military_assignment","high",C,
               "Transferred for training in May 1943; course completion April 1, 1944.",EARLY,
               "The archival study identifies Army-sponsored Seattle training followed by the August 1944 OSS assignment.",
               "The course completion is not an Army separation date; any interim Army assignment remains unknown.",("unt",),("liners",),
               start="1943-05",end="1944-04-01",location=("Seattle","Washington","United States")),
        ],
    }
    refs={2:("gao","cornell"),11:("ursin","fsj"),17:("columbia","unt","liners"),18:("order","museum-candidate"),21:("stella",)}
    names={9:["Sigfred Urdal (Army spelling candidate)"],11:["Paul M. Ursin Jr."],18:["Yoshisada Katoi Usuda"]}
    scope=set(PINS)|set(LITERAL)|PAD|MISSES
    cases={r:(v[0],BOX,v[2],2 if r==21 else 1,v[3],v[4],names.get(r),v[5],f"Box 795: {v[6]}",
              (("army","tech","codes") if (PAGE,r) in scope else ())+refs.get(r,()),additions.get(r,[]))
           for r,v in ROWS.items()}
    batch=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=PAGE,
                   reviewer="Before OSS: Box 795 dated teaching, diplomatic roles and unresolved index conflicts")

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def cite(key,statement,timing,support,context=(),**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=statement,match_notes=statement,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context],**fields)

    for r,slug in ((3,"george-a-upperman"),(7,"louis-urbano"),(9,"sigfried-urdal"),(10,"maurice-urdang"),(19,"james-c-utrecht")):
        note=ROWS[r][5]
        timing="Army or reserve intake is a coded category, not dates of civilian employment or enrollment."
        amend("affiliations",f"{slug}-occupation-b975",identity_confidence=ROWS[r][3],relationship_type="unknown",
              start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,date_precision=timing,research_notes=note)
        cite(f"occupation-{slug}-b975",note,timing,("army","codes"),("tech",),claim_type="occupation")
    cite("identity-sigfried-urdal-army-b975",URDAL,"The January 1941 card is a protected-field variant lead, not a matched dated job.",("index","army"),("tech",),**QUAL)
    cite("identity-furman-h-updike-b975",UPDIKE,"A later Army decision and college notice do not date OSS duty or earlier employment.",("index","gao"),("army","cornell"),**QUAL)
    amend("affiliations","paul-ursin-prague-state-b975",organization_key=P+"state",
          organization_name_as_found="American consulate in Prague",role_title="Consulate employee; title unstated",
          end_date="1940-10",date_precision="Consulate closure in October 1940; exact employment start and any later Washington appointment unstated.",
          research_notes=URSIN)
    cite("other-paul-ursin-prague-b975","The American consulate was Ursin's later Prague posting, after the U.S. Embassy.",
         "The consulate closed in 1940; the journal records Prague context, not an OSS appointment.",("ursin",),("fsj",))
    cite("identity-paul-m-ursin-b975",URSIN,"The documented Prague assignments preceded wartime OSS London work.",("index","ursin","fsj"))
    for key,label in (("pasadena","Pasadena Junior College"),("roosevelt","Roosevelt High (Los Angeles public schools)")):
        affkey="ussachevsky-pasadena-jc-b975" if key=="pasadena" else "ussachevsky-roosevelt-high-b975"
        amend("affiliations",affkey,organization_key=P+key,start_date=None,end_date=None,
              date_precision="Academic employment documented in the 1940–1942 interval; exact simultaneous end dates not established.",
              research_notes=VLAD)
        cite(f"last-civilian-ussachevsky-{key}-b975",f"{label} was one of Ussachevsky's last documented civilian employers before Army induction.",
             "The sources support California teaching before the September 1942 induction, not an exact final pay period.",("columbia","unt"),("liners",))
    amend("affiliations","ussachevsky-us-army-b975",organization_key=P+"army",end_date=None,pre_oss_temporal_basis="explicit_immediate",
          date_precision="Army induction in September 1942; Army assigned him to OSS in August 1944; no unit change inferred after April training.",
          research_notes=VLAD)
    cite("immediate-ussachevsky-army-b975","The Army assigned Ussachevsky to OSS in August 1944.",
         "The assignment date does not imply Army separation or a specific immediate Army unit.",("unt",),("columbia","liners"))
    cite("identity-vladimir-ussachevsky-b975",VLAD,"The immediate military assignment is separate from the earlier civilian employers.",("index","unt","columbia"))
    cite("identity-yoshisada-katoi-usuda-b975",USUDA,"Civilian OSS employment is documented in April 1945; earlier work is not established.",("index","order"),
         source_quality=A,claim_confidence="confirmed",publication_status="published")
    cite("identity-stella-t-uzdawinis",STELLA,"The artifact record describes wartime branch assignments, not the duties of a pre-OSS job.",("index","stella"),
         source_quality=A,claim_confidence="confirmed",publication_status="published")
    for r,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[r]
        if status in {ID,CON_STATUS} or r in {11,17,18,21}:
            u["archival_review_priority"]="high"
        a.update(key=f"{P}attempt-{PAGE}-{r}",query_variant_type="box795_documentary_review",
                 query_text=f'"{name}": Box 795 p. {PAGE}/{r}; exact OSS identity, earlier work, institutions and spelling evidence.',
                 research_notes=note,rejection_reasons=note,candidate_sources_rejected=int(status in {ID,CON_STATUS} or r in {8,13,17,18,21,22}))
        if r==18:
            a.update(research_notes=f"{note} {USUDA_REVIEW}",rejection_reasons=USUDA_REVIEW)
        if r==15:
            batch["claims"].append(dict(key=P+f"identity-{r}",person_id=u["person_id"],claim_type="identity",
                claim_text=note,evidence_paraphrase=note,identity_match_assessment=note,match_notes=note,
                temporal_assessment="Card sequence not used to date civilian work.",
                source_quality=A,claim_confidence="conflicting",publication_status="conflicting",
                sources=[dict(source_key=P+k) for k in ("index","army")]))
    EvidenceBundle.model_validate(batch)
    verify_cohort(db,archive,box=BOX,location=LOCATION,printed={(PAGE,r):PrintedRow(v[0],v[1]) for r,v in ROWS.items()},
                  pinned=PINS,additional_cards={(PAGE,15):(("name_conflict",None,"003",ENTRY),)},
                  literal=LITERAL,padded_misses=PAD,exact_misses=MISSES,spelling_checks={(PAGE,9):("URDAL","SIGFRED")})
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
