"""Review Box 806, retaining Allied status, coded occupations and rejected namesakes."""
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
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import AMB, DONE, Q, coded, row
from scripts.generate_batch1536_box800_closeout import existing_from
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, PAGE, DATE, LOCATION, P = 806, 484, "2026-12-07", "230/86/42/06", "b1543-box806-"
OUT = ROOT / f"research/evidence-box806-closeout_batch-1543_{DATE}.json"
OLD = ("evidence-page484-domonic-virdo-to-floyd-tomas-vlasic-review_batch-987_2026-10-30.json",
       "evidence-page484-ovito-vlasic-to-lou-bernard-voigt-review_batch-988_2026-10-30.json")
VIVIAN = ("The U.S. OSS awards record names Col. Valentine P. Vivian, British Army, matching the unusual "
          "given name, rank and British notation on the printed Viviani filing; the U.S. Army award order "
          "and the Gazette give the full name Valentine Patrick Terrel Vivian. The 1918 Gazette records "
          "his earlier Indian Police assignment. Allied cooperation and an OSS award nomination are "
          "not evidence of U.S. employment or an OSS appointment.")
VIT = ("The protected August 1945 Army observation records students. The University of Illinois trustees’ "
       "1950 degree material names Domenick Pete Viterisi, a later exact expanded-name lead. It does not "
       "identify the school behind the wartime card, dates of attendance, or any prior employer.")
VLOSS = ("The protected February 1941 record for John C. Vlossak records actors and actresses. The "
         "Wisconsin Veterans Museum’s artist was inducted in February 1943; the obituary names the "
         "Calcutta veteran John Innocent Vlossak and dates his theater interest to after the war. "
         "Do not attribute John I.’s activities to John C. or turn the category into a named theater or job.")
VODREY = ("There is one February 1941 Army exact-name observation without a protected index match. "
          "An Air Force historical register and a period award notice document an Oliver B. Vodrey "
          "already an Army Air Forces officer in 1942. That gives a credible wartime candidate, "
          "but the indexed filing supplies no rank or number to bridge the earlier record or establish an OSS transfer.")
VOGE = ("The official November 1942 Army card agrees on the protected field and initialized name but "
        "records only a warehousing and handling category. A California public-college newspaper and "
        "Berkeley’s International House directory identify the academic as Noel Adolph Voge; "
        "the faculty notice reports a University of California B.A. in 1937 without naming the campus "
        "for that degree. Later teaching and the 1948 student role are not pre-OSS employers.")

ROWS = {
    9: row("Steve Vitak Jr.","The full protected field missed and the exact suffix-aware name returned no Army literal. Similar Vitak names do not establish a dated job.",
           "Obtain the complete signed name, verify the original Army identifier and seek a contemporary work record.",status=ID),
    10: row("Charles J Vitale","January 1943 and November 1945 name observations are not tied to the unnumbered OSS filing; the later one is after OSS closed. Neither identifies a pre-OSS employer.",
            "Require two corroborating identifiers before using the wartime candidate’s work category.",status=ID),
    11: coded("Samuel Vitale","The protected May 1942 observation records drivers; the same-name December 1942 observation describes a different category and is not attributed to this filing.",
              "Find the actual employer or a documented self-employment statement and first assignment."),
    12: coded("Domenick P Viterisi",VIT,"Find the 1945 enrollment or earlier work statement and service orders."),
    13: row("Philip B Vito","The single May 1942 Army literal lacks an independent bridge. Records for De Vito and Vitale do not establish this person's work.",
            "Compare a signed name, unit, and second identifier before assigning the card or civilian chronology.",status=ID),
    14: row("Angelo Vitti","Same-name biographies include a person born in 1938 whose work is too late. Neither that case nor this box's Aniceto filing identifies Angelo.",
            "Find the signed wartime name and independently dated work evidence."),
    15: coded("Aniceto Vitti","The November 1942 protected record gives general farm hands. A library obituary index records an exact-name entry with an additional given-name variant, but is not a farm or employer record.",
              "Use the original obituary and signed forms to identify the farm or another pre-OSS role."),
    16: row("Emile Vivequin","Exact and accent-variant searches did not bridge this filing to Emile Viviquin or to a dated wartime French candidate.",
            "Inspect both signed jackets and compare an independent French record before linking.",prior=AMB,status=ID),
    17: row("Neal B Vivian","The protected field did not match an Army card. Others with the surname, including the British officer, cannot supply a dated role.",
            "Find the signed original identifier, wartime branch and contemporary work.",status=ID),
    18: row("Valentine P.T. Viviani",VIVIAN,"Check the signed Box 806 record and dated British posting orders for the exact basis for indexing.",prior=Q,identity=H,status=DONE),
    19: row("William F Viviani","The protected comparison used leading-zero padding and missed. The January 1941 literal lacks a signed link to the indexed lieutenant.",
            "Check the original commission or file identifier and the intervening service record.",status=ID),
    20: row("Emile Viviquin","The two nearby name spellings remain plausible variants but French name leads are not a signed cross-reference or an earlier employer.",
            "Compare both signed names and a dated French appointment, keeping profiles separate.",prior=AMB,status=ID),
    21: row("Peter L Vlahakes","An October 1941 Army name observation and an April 1943 service-journal mention give leads. A 1952 directory's real-estate listing is too late to establish prewar work.",
            "Find a signed date and second identifier before linking the wartime notices; locate a dated earlier job.",status=ID),
    22: row("Steve P Vlahovich","Initialized and expanded South Slavic variants did not establish a signed wartime-to-civilian bridge.",
            "Check original name and branch; then look for a dated earlier employer."),
    23: row("Floyd Tomas Vlasic","The padded diagnostic missed, and spelling or transliteration results did not establish a dated role for this filing.",
            "Check the signed spelling and original protected identifier before considering a Vlasić namesake.",status=ID),
    24: row("Ovito T Vlasic","The adjacent Floyd Tomas filing and phonetic name variants do not independently identify this person or establish a dated job.",
            "Obtain signed first name and distinct contemporary or military identifiers."),
    25: row("Charlie Vlkojan Jr.","The protected November 1945 card agrees in name but is after OSS closed. It cannot date a prior job or wartime unit.",
            "Find the wartime and earlier civilian papers, preserving the suffix.",prior=H),
    26: row("Stephen F Vlodek","The veterans’ cemetery transcription provides an initialized Second World War Army candidate; the index gives no number or rank to tie the records or date a prior job.",
            "Find an original military record with corroborators and a dated work statement.",status=ID),
    27: coded("John C Vlossak",VLOSS,"Find signed pre-service work and check whether the occupational category can be narrowed without using John Innocent’s career."),
    28: coded("Sylvester J Vodde","The December 1942 card gives a broad line-service category across telegraph, telephone and power. A local postwar census index does not identify the earlier employer.",
              "Examine the signed work statement and contemporary utilities or trade records."),
    29: row("Josephine G Vodika","The May 1943 initialized-name observation is a lead. A local transcription is derivative and does not identify a named prewar employer.",
            "Seek original service and earlier employment records with independent identifying information.",status=ID),
    30: row("Oliver B Vodrey",VODREY,"Compare a signed commission or accession record to the earlier Army observation and indexed OSS jacket.",identity=Q,status=ID),
    31: row("Vance V Vogal","The adjacent Box 807 Vogel spelling has an April 1941 literal Army lead. It does not establish a signed cross-reference to this Vogal filing.",
            "Obtain both jackets and independently verify the earlier assignment before consolidation.",prior=AMB,status=ID),
    32: row("Emmett Vogan Jr.","The AFI prewar production listing uses the name Emmett Vogan without the suffix; it does not link the junior's filing to the older performer's work.",
            "Seek a signed identity and dated employment record before assigning any film credit."),
    33: coded("Noel A Voge",VOGE,"Confirm the campus and any prewar employment with original dated records and locate the OSS accession."),
    34: coded("Edward F Vogel","The protected July 1943 card reports students. Other exact-name Army results and a Marine namesake cannot name the school or date attendance.",
              "Find signed education and wartime branch information using two corroborating identifiers."),
    35: coded("Frank S Vogel","The protected April 1942 card reports retail managers; a separate March 1944 exact-name record does not identify his business.",
              "Confirm the named retail employer and pre-OSS unit from the signed history."),
    36: coded("Robert F Vogel","The protected August 1940 card reports cooks except private family. The seven other exact-name Army observations are not copied into this profile.",
              "Find original work and wartime appointment chronology; require multiple independent identifiers."),
}

PINNED = {(PAGE,r):("name_agrees",date,code,ENTRY) for r,date,code in (
    (11,"1942-05-20","736"),(12,"1945-08-13","992"),(15,"1942-11-11","316"),
    (25,"1945-11-23","590"),(27,"1941-02-06","002"),(28,"1942-12-29","753"),
    (33,"1942-11-12","588"),(34,"1943-07-15","992"),(35,"1942-04-03","072"),(36,"1940-08-28","226"),
)}
LITERAL = {(PAGE,r):n for r,n in (
    (10,2),(11,2),(12,1),(13,1),(15,1),(19,1),(21,1),(25,1),
    (27,1),(28,1),(29,1),(30,1),(33,1),(34,5),(35,2),(36,8),
)}
EXACT_MISSES = frozenset({(PAGE,9),(PAGE,17)})
PADDED_MISSES = frozenset({(PAGE,19),(PAGE,23)})
FIELDS = {15:("Pvt.",""),18:("Col","British A"),19:("Lt.",""),35:("T/Sgt.","")}


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    old=[load_old(f) for f in OLD]
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=484",
             archival_identifier="RG 226, Entry A1-224, Box 806",
             locator="Printed p. 484, rows 9–36; protected fields withheld."),
        dict(army,key=P+"army",locator="Box 806 protected-field and literal comparisons; no full identifiers retained here."),
        dict(tech,key=P+"tech",locator="Dated events are Army observations, not job or enrollment dates."),
        dict(codes,key=P+"codes",locator="Use the printed civilian category, not a named employer or field of study."),
    ]
    for k,key in (("gaz40","london-gazette-vivian-1940-b987"),("gaz47","london-gazette-vivian-1947-b987")):
        docs.append(dict(prior_item(old,"sources",key),key=P+k))
    for k,url,title,creator,repo,date,locator,q in (
        ("oss-vivian","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=110",
         "Office of Strategic Services Battle Participation Awards: X-2 ETO",None,"National Archives","1945",
         "Record 104-10165-10120, PDF image 110, handwritten p. 54; Col. Valentine P. Vivian (British Army), recognition and liaison context.",A),
        ("go-vivian","https://www.6thinfantry.com/wp-content/uploads/2020/06/medal-of-honor-awards-posthumously-WWII_Part12.pdf#page=12",
         "War Department General Orders: Legion of Merit, British and Allied officers","United States War Department",
         "6th Infantry Regiment Association reproduction",None,
         "PDF image 12, § VIII.2; exact full name, rank, British Army, and the Jan. 1943–June 1945 recognition period, not dates of employment.",A),
        ("gaz18","https://www.thegazette.co.uk/London/issue/30730/supplement/6716/data.pdf","Supplement to The London Gazette",
         "The London Gazette","The London Gazette","1918-06-07",
         "Printed p. 6716, left column: Indian Police, Assistant Director of Central Intelligence. Do not attach the opposite railway column.",A),
        ("jeffery","https://erenow.org/modern/the-secret-history-of-mi6/14.php","The Secret History of MI6: West and East",
         "Keith Jeffery","Penguin Press, electronic reproduction","2010",
         "April 1942 paragraph names Vivian in an SIS administrative decision. No U.S. appointment is reported.",C),
        ("ui","https://www.trustees.uillinois.edu/trustees/minutes/1950/1950-06-22-uibot.pdf#page=45",
         "Minutes of the University of Illinois Board of Trustees","Board of Trustees, University of Illinois","University of Illinois","1950-06-22",
         "PDF image 45: later degree material gives Domenick Pete Viterisi; not the school behind the 1945 Army category.",A),
        ("vitti-index","https://www.norwalklib.org/archive/viewfile/item/70#page=244","1999 local newspaper obituary index",None,
         "Norwalk Public Library","1999","Vitti, Aniceto “Ned”; points to January 29, p. D9; underlying notice not reviewed.",B),
        ("vlahakes","https://www.airandspaceforces.com/app/uploads/2025/11/0443_April1943.pdf#page=20",
         "Air Force: Official Service Journal",None,"U.S. Army Air Forces, reproduced by Air & Space Forces Magazine","1943-04",
         "PDF image 20: Peter L. Vlahakes mention; does not identify earlier workplace.",C),
        ("vlodek","https://www.interment.net/data/us/mo/stlouis/jeffbarr/v/jeffbarr_v03.htm",
         "Jefferson Barracks National Cemetery burial transcription",None,"Interment.net",None,
         "Stephen F. Vlodek entry; derivative wartime service lead, not a signed personnel link.",C),
        ("museum-vlossak","https://wisvetsmuseum.com/wartime-cartoons/","John Vlossak: Wartime Cartoons from Calcutta",
         "Wisconsin Veterans Museum","Wisconsin Veterans Museum","2013",
         "Exhibition description gives the artist’s February 1943 induction, which differs from the protected February 1941 card.",B),
        ("obit-vlossak","https://www.legacy.com/us/obituaries/postcrescent/name/john-vlossak-obituary?id=20831841",
         "John Vlossak obituary",None,"Appleton Post-Crescent, hosted by Legacy","2015",
         "Names John Innocent Vlossak and describes Army service and postwar college/theater; a different middle name.",C),
        ("vodika","https://genealogytrails.com/ohio/belmont/ww2enlistmentspg4.html",
         "World War II enlistments of Belmont County: T–Z",None,"Genealogy Trails",None,
         "Josephine G. Vodika row; derivative of Army enlistment data, no independent corroboration.",C),
        ("aaf-vodrey","https://www.dafhistory.af.mil/Portals/16/documents/Studies/51-100/AFD-090601-121.pdf#page=200",
         "USAF Historical Study 85: USAF Credits for the Destruction of Enemy Aircraft, World War II",None,
         "Air Force Historical Research Agency",None,
         "PDF image 200, Oliver B. Vodrey: exact initialized name and 1942 officer grade in the Army Air Forces.",A),
        ("aaf-journal","https://www.airandspaceforces.com/app/uploads/2025/11/0343_March1943.pdf#page=32",
         "Air Force: Official Service Journal",None,"U.S. Army Air Forces, reproduced by Air & Space Forces Magazine","1943-03",
         "PDF image 32: officer awards listing, Oliver B. Vodrey; no link to the OSS filing.",C),
        ("vogan","https://catalog.afi.com/Film/26695-FEDERAL-FUGITIVES","Federal Fugitives (1941)",
         None,"American Film Institute",None,
         "Production note names Emmett Vogan without suffix and says he did not appear in the released film.",B),
        ("voge-ca","https://digital-collections.csun.edu/digital/api/collection/Sundial/id/249/download#page=2",
         "Valley State Sundial: New faculty",None,"California State University Northridge Digital Collections","1959-10-08",
         "Printed p. 2, appointment notices: Noel A. Voge, B.A., 1937, University of California; postwar graduate degrees and job are separate.",B),
        ("voge-ih","https://ihouse.berkeley.edu/sites/default/files/1948_spring.pdf#page=30",
         "International House Directory",None,"University of California Berkeley International House","1948",
         "Spring 1948, printed pp. 56–57; full name Noel Adolph Voge and Slavic Languages. No address retained.",B),
    ):
        docs.append(source(P+k,url,title,creator,repo,date,locator,q))
    orgs=[existing_from(db,old,"british-army-b987")]
    for k,oid in (
        ("sis","582a0de1-69be-5880-a1a4-5b44035c7d39"),("aaf","75a3a185-5c26-548b-8be6-9bcdf51bc4eb"),
        ("uc","82f6cd17-583f-5b8e-b07f-9ba46642b2f3"),
    ):
        orgs.append(existing_org(db,P+k,oid))
    orgs.append(dict(key=P+"indian-police",canonical_name="Indian Police (British India)",historical_name="Indian Police",
                     organization_type="colonial government police service",sector="federal_government",country="India",
                     normalization_notes="Period organization in the 1918 Gazette, not a modern successor police organization."))

    additions={
        18:[
            result("indian-police","Indian Police","Assistant Director of Central Intelligence","government_assignment","high",A,
                   "Documented in June 1918; full appointment interval not recorded.",EARLY,
                   "The 1918 London Gazette lists Valentine Patrick Terrel Vivian of the Indian Police as Assistant Director of Central Intelligence.",
                   "Earlier government assignment, without dates showing that it immediately preceded British–American cooperation.",
                   ("gaz18",),("oss-vivian","go-vivian"),location=(None,None,"India")),
            result("sis","Secret Intelligence Service","British government intelligence official","government_assignment","high",C,
                   "Documented by April 1942; exact appointment day and continuous tenure not established here.",EARLY,
                   "The published SIS history documents Valentine Vivian in a British SIS role in April 1942.",
                   "A British assignment before the creation of OSS; later U.S. recognition establishes liaison, not American employment.",
                   ("jeffery","oss-vivian"),("go-vivian",),location=(None,None,"United Kingdom")),
        ],
        30:[result("aaf","Army Air Forces","Officer (qualified candidate)","military_assignment","medium",A,
                   "Wartime record names a second lieutenant in 1942; prior commission or transfer date not verified.",OPEN,
                   "The Air Force historical register documents a 1942 Army Air Forces officer named Oliver B. Vodrey.",
                   "Exact initialized name and period, but no independent bridge from the military officer to the unnumbered OSS filing.",
                   ("aaf-vodrey",),("aaf-journal",))],
        33:[result("uc","University of California","College student (B.A. awarded in 1937)","student","high",B,
                   "Degree year reported in the 1959 college newspaper; undergraduate campus and attendance interval not specified.",EARLY,
                   "The faculty notice reports Noel A. Voge earned a B.A. at the University of California in 1937.",
                   "The Berkeley International House record corroborates the full name, not the campus of the 1937 degree. Education is not employment.",
                   ("voge-ca","voge-ih"),("army",),location=(None,"California","United States"))],
    }
    refs={12:("ui",),15:("vitti-index",),18:("oss-vivian","go-vivian","gaz18","gaz40","gaz47","jeffery"),
          21:("vlahakes",),26:("vlodek",),27:("museum-vlossak","obit-vlossak"),29:("vodika",),
          30:("aaf-vodrey","aaf-journal"),32:("vogan",),33:("voge-ca","voge-ih")}
    scope={r for _,r in set(PINNED)|set(LITERAL)|EXACT_MISSES|PADDED_MISSES}
    variants={18:["Valentine Patrick Terrel Vivian","Valentine P. Vivian"],33:["Noel Adolph Voge"]}
    cases={r:(v[0],BOX,v[2],1,v[3],v[4],variants.get(r),v[5],v[6],
             (("army","tech","codes") if r in scope else ())+refs.get(r,()),additions.get(r,[]))
           for r,v in ROWS.items()}
    batch=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=PAGE,
                   reviewer="Before OSS: Box 806 Army entry, education, Allied recognition and namesake review")

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,match,timing,support,context=(),**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=match,match_notes=match,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+
                      [dict(source_key=P+k,support_type="context_only") for k in context],**fields)

    for r,stem,bnum,category,relationship in (
        (11,"samuel-vitale",987,"chauffeurs and drivers","unknown"),
        (12,"domenick-p-viterisi",987,"students","student"),
        (15,"aniceto-vitti",987,"general farm hands","unknown"),
        (27,"john-c-vlossak",988,"actors and actresses","unknown"),
        (28,"sylvester-j-vodde",988,"linemen and servicemen, telegraph, telephone and power","unknown"),
        (33,"noel-a-voge",988,"warehousing, storekeeping and handling occupations","unknown"),
        (34,"edward-f-vogel",988,"students","student"),
        (35,"frank-s-vogel",988,"retail managers","unknown"),
        (36,"robert-f-vogel",988,"cooks except private family","unknown"),
    ):
        _,date,_,_=PINNED[PAGE,r]
        precise="The date is Army intake; no civilian employment or attendance interval or OSS transfer date is established."
        note=ROWS[r][5]
        amend("affiliations",f"{stem}-army-category-b{bnum}-row{r}",start_date=None,end_date=None,
              relationship_type=relationship,employer_name_status=None,pre_oss_temporal_basis=OPEN,
              date_precision=precise,research_notes=note)
        revise(f"occupation-{stem}-b{bnum}-row{r}",
               f"The Army observation dated {date} records the historical civilian category: {category}.",
               note,precise,("army","codes"),("tech",)+refs.get(r,()))
        revise(f"identity-{stem}-army-b{bnum}-row{r}",note,note,precise,("index","army"),("tech",)+refs.get(r,()))

    amend("affiliations","valentine-vivian-british-army-b987",identity_confidence=H,claim_confidence="high",
          publication_status="published",end_date=None,
          date_precision="Commission effective September 3, 1939; the temporary rank and later wartime description are distinct.",
          research_notes=VIVIAN)
    revise("other-pre-oss-valentine-vivian-british-army-b987",
           "The Gazette gives a British Army commission effective September 3, 1939, and distinct later rank information.",
           VIVIAN,"The wartime awards recognize an Allied officer's service, not a transfer from the British Army to OSS.",
           ("gaz40","gaz47","oss-vivian","go-vivian"),claim_confidence="high",publication_status="published")
    revise("identity-valentine-viviani-vivian-b987",VIVIAN,VIVIAN,
           "The official awards records corroborate the British officer, not an OSS employment or accession date.",
           ("index","oss-vivian","go-vivian","gaz40","gaz18"),("gaz47",),claim_confidence="high",publication_status="published")
    for r,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[r]
        if status in {ARCHIVE,ID}:
            u["archival_review_priority"]="high"
        a.update(query_variant_type="box806_documentary_review",
                 query_text=f'"{name}": Box 806 p. 484/{r}; exact and expanded name, earlier work, dated wartime and institutional records.',
                 rejection_reasons=note,candidate_sources_rejected=int(status==ID or r in {11,14,27,32,34,35,36}))
        if r==30:
            u["name_variants"]=None
    for r,s in ((16,20),(31,37)):
        n,=db.execute("""SELECT count(DISTINCT person_id) FROM person_source_links JOIN source_records USING(source_record_id)
                         WHERE source_page=? AND source_row_number IN (?,?)""",(PAGE,r,s)).fetchone()
        if n!=2:
            raise ValueError("Separate variant-name filings must remain distinct.")
    verify_cohort(db,archive,box=BOX,location=LOCATION,
                  printed={(PAGE,r):PrintedRow(v[0],v[1],*FIELDS.get(r,("",""))) for r,v in ROWS.items()},
                  pinned=PINNED,literal=LITERAL,exact_misses=EXACT_MISSES,padded_misses=PADDED_MISSES)
    EvidenceBundle.model_validate(batch)
    return batch


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",required=True,type=Path)
    cli.add_argument("--army-archive",required=True,type=Path)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    cli.add_argument("--output",type=Path,default=OUT)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
