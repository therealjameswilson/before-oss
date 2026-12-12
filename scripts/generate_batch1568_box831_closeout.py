"""Reconcile the 22 Box 831 filings, keeping observations and employment distinct."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, PAGE, LOC, DATE, P = 831, 500, "230/86/43/02", "2026-12-12", "b1568-box831-"
OUT = ROOT / f"research/evidence-box831-closeout_batch-1568_{DATE}.json"
OLD = "evidence-page500-wheelock-to-white-review_batch-1010_2026-11-03.json"
CON, FOUND, PREWAR = "conflicting", "verified_employer_found", "documented_prewar_employer_found"

JOHN = (
    "The lieutenant colonel and wartime OSS footage, contemporary interview and Soley's history corroborate journalist John Thompson Whitaker. "
    "His employment at the Chattanooga News, New York Herald Tribune and Chicago Daily News is documented. The 1941 interview is an "
    "observation of Chicago employment, not a departure date. Later accounts of dispatches for the New York Post do not establish "
    "a separate staff appointment, and the final civilian role and first OSS appointment dates remain open."
)
CHARLES = (
    "The August 1943 Army card agrees with Whitaker's printed name, but the protected field is shared with Charles W. Whittaker, "
    "Box 834, p. 502 row 17. The comparison suggests a possible variant filing, not a resolved identity. No card category is assigned."
)
DOROTHY = (
    "A released OSS citation describes a civilian Dorothy White's wartime contribution. The 1940 Gazette independently identifies a "
    "typist with the same name moving from the Ministry of Aircraft Production to Inland Revenue, but it does not connect her to "
    "the awardee or to this file. Neither government employer is attributed to this OSS profile."
)
DAVID = (
    "The 1945 federal register names David White as a War Refugee Board administrative officer and the board's correspondence guide "
    "lists that name. Neither document ties him to the unnumbered OSS filing or dates a predecessor job. Thirty-nine unlinked Army "
    "literal observations are not identifying evidence."
)
BENNETT = (
    "The 1941 article identifies an affiliation with the University of Kentucky, not whether the author was employed or enrolled. "
    "The archives guide points to catalogs and trustee minutes; the search did not establish a dated appointment or a second wartime identifier."
)

ROWS = {
    17:coded("Carl C Whitaker","The concordant February 1943 intake gives carpenter, without a named shop, contractor or work interval. A same-name Chetek postmaster nomination lacks the middle initial and an independent bridge.",
        "Find a signed prior-work history and corroborating carpenter employer; leave the postmaster record unassigned.",prior=F),
    18:row("Charles W Whitaker",CHARLES,"Compare both signed jackets and contemporaneous records before assigning either the card's occupation or a merger.",
        prior=CON,old="conflicting_sources"),
    19:row("John T Whitaker",JOHN,"Check editorial payroll and dated commission and attachment orders; distinguish a secondary outlet from a separate employer.",
        prior=H,old=FOUND,status=PREWAR),
    20:row("Marioneth M Whitaker","The uncommon printed given name has not been independently linked to wartime employment. Geographic and surname-only matches are uninformative.",
        "Verify the signed given-name spelling without modernizing it, then check for an earlier work statement."),
    21:row("Mary R Whitaker","Middle-initial, name-order and employment searches did not supply an identity bridge to this unnumbered filing. Transposed White names and differently-initialed Whitaker records are not substitutes.",
        "Recover signed middle name and two independent corroborators before attributing any earlier post."),
    22:coded("Nelson B Whitaker","The December 1942 Reserve Corps card gives student with no named institution. The second literal card and industrial-family namesakes are unlinked.",
        "Locate period enrollment and actual active-duty orders; reserve intake is not proof of first active service.",prior=F),
    23:row("Raymond Whitaker","The zero-padded comparison missed, and one literal Army name does not identify the filing or a prior job.",
        "Check original protected field and expanded signed name, then use independently dated work or service evidence.",status=ID),
    24:row("Roland I Whitcomb","The exact comparison missed. Ronald and differently-initialed Whitcomb references do not supply an independent match or a dated prior employer.",
        "Check the original spelling, middle initial and protected field before accepting a service record.",status=ID),
    25:row("Alan L White","The initial does not agree with the neighboring Alan Perine White filing. No independent dated earlier job was found for this name.",
        "Recover a signed expansion of L and confirm a separate recruitment or work record.",status=ID),
    26:row("Alan Perine White","Princeton documents Class of 1939 and 81st Infantry Division service. A contemporary alumni notice corroborates the class and identifies a later diplomatic post, not an earlier employer or a military-to-OSS transfer.",
        "Locate wartime orders and first assignment dates; check pre-service work separately from student status.",prior=H,old="completed"),
    27:row("Ann H White","Name-variant and early government employment searches did not tie the initialized name to this unnumbered OSS filing.",
        "Check signed name and dated civilian appointment or work history before assigning an employer."),
    28:row("Barbara A White","One unlinked Army literal and near-name records lack the independent identity evidence needed to attach any earlier occupation.",
        "Check the printed short field against the original jacket and use signed identity information.",status=ID),
    29:row("Bennett S White Jr.",BENNETT,"Check original University of Kentucky course catalogs and appointment minutes, then compare signed suffix and wartime chronology.",
        prior="probable",old="completed",status=ID),
    30:row("Bernard H White","The single Army literal is unlinked. No recruiting record or independently dated employer was found for this initialized name.",
        "Find signed expanded middle name and two corroborating identifiers.",status=ID),
    31:row("Beverly C White","One Army literal and much later same-name mentions do not establish this person's wartime identity or a prior job.",
        "Find signed middle name and independent wartime chronology; do not attach contemporary namesakes.",status=ID),
    32:coded("Carl C White","The concordant May 1942 intake gives the broad public-official category. It neither names an office nor establishes a jurisdiction; seven literal results are not interchangeable.",
        "Locate a dated appointment and government office with independent matching details.",prior=F),
    33:coded("Cecil T White","The concordant August 1943 intake gives a general professional category without specifying a trade or employer. A second literal is unlinked.",
        "Find dated employment or licensing history before assigning a professional specialty.",prior=F),
    34:row("Constance White","A wartime educator discovery lead lacks an original signed or independently matching OSS identity. Profession, place and earlier work are not assigned from the name.",
        "Obtain the signed name and dated original work history before using the educator lead.",status=ID),
    35:row("David White",DAVID,"Seek signed full name and two corroborators; compare War Refugee Board dates only if a signed bridge is established.",status=ID),
    36:row("Dorothy White",DOROTHY,"Find the original award order and OSS appointment; compare signed identifiers in the two British civil-service posts rather than adopting a same-name job.",status=ID),
    37:row("Edith L White","The unnumbered entry yielded no independent identity bridge to a dated work or institutional record. The initialized name alone does not distinguish plausible alternatives.",
        "Recover the signed middle name and a contemporaneous work or appointment record."),
    38:row("Edwin A White","The exact protected comparison missed and two Army literals are unlinked. No named employer can be assigned from those results.",
        "Check the original protected field, signed full name and dated earlier work.",status=ID),
}
RANKS = {19:"Lt. Col.",36:"Civilian"}
PINS = {(PAGE,r):("name_agrees",d,c,kind) for r,d,c,kind in (
    (17,"1943-02-13","525",ENTRY),(18,"1943-08-18","097",ENTRY),(22,"1942-12-08","992",RES),
    (32,"1942-05-22","094",ENTRY),(33,"1943-08-10","039",ENTRY),
)}
LITERALS = {(PAGE,r):n for r,n in ((17,1),(18,8),(19,6),(22,2),(23,1),(28,1),(30,1),(31,1),(32,7),(33,2),(35,39),(38,2))}
PADDED = frozenset({(PAGE,19),(PAGE,23)})
MISSES = frozenset({(PAGE,24),(PAGE,38)})


def verify_box(db,archive):
    matches=db.execute("""
        SELECT b.source_page,b.source_row_number,b.box_number,b.archive_location,b.display_name,lb.person_id=la.person_id
        FROM source_records a JOIN source_records b USING(serial_number_normalized)
        JOIN person_source_links la ON la.source_record_id=a.source_record_id
        JOIN person_source_links lb ON lb.source_record_id=b.source_record_id
        WHERE a.source_page=500 AND a.source_row_number=18 AND a.source_record_id<>b.source_record_id
    """).fetchall()
    if matches!=[(502,17,834,"230/86/43/03","Charles W Whittaker",0)]:
        raise ValueError("Recheck the separate Whitaker and Whittaker filings.")
    verify_cohort(db,archive,box=BOX,location=LOC,
        printed={(PAGE,r):PrintedRow(v[0],v[1],RANKS.get(r,""),"") for r,v in ROWS.items()},
        pinned=PINS,literal=LITERALS,padded_misses=PADDED,exact_misses=MISSES,shared_matches=frozenset({(PAGE,18)}))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    verify_box(db,archive)
    old=[load_old(OLD)]
    idx,army,tech,codes=official()
    documents=[
        dict(idx,key=P+"index",archival_identifier="RG 226, Entry A1-224, Box 831",
            locator="Printed p. 500, rows 17–38; Box 834 comparison at p. 502 row 17. Protected fields withheld."),
        dict(army,key=P+"army",locator="Scoped Box 831 Army comparisons; source identifiers withheld."),
        dict(tech,key=P+"tech",locator="Army enlistment and Enlisted Reserve Corps layouts and event dates."),
        dict(codes,key=P+"codes",locator="Historical categories 5-25, 9-92, 0-94 and 0-39."),
        source(P+"hamilton","https://img.slate.com/media/26/Hamilton_Roving.pdf#page=30",
            "Journalism's Roving Eye: The Highest Realm","John Maxwell Hamilton","Louisiana State University Press","2009",
            "PDF image 30; move from Herald Tribune to the Chicago Daily News's overseas staff.",C),
        source(P+"newberry","https://collections.newberry.org/API/Download/v1_0/GetOriginalLimited?Identifier=NL1S7NO&SourceAction=API_VIEW_DETAILS_TRX&UsePreviewPdf=False#page=2",
            "Leland Stowe and the Chicago Daily News Foreign Service","Jack Schnedler","Chicago Daily News alumni newsletter / Newberry Library","2014-06",
            "PDF image 2; Chicago Daily News foreign-service roster at the outbreak of war.",C),
        source(P+"soley","https://www.worldradiohistory.com/BOOKSHELF-ARH/History/Radio-Warfare-L-Soley-1989.pdf#page=115",
            "Radio Warfare: OSS and CIA Subversive Propaganda","Lawrence C. Soley","Praeger","1989",
            "Printed p. 97; identifies both newspaper posts and subsequent wartime OSS command; no first appointment date.",C),
        source(P+"unirioja","https://dialnet.unirioja.es/descarga/articulo/4482207.pdf#page=25",
            "El papel del oficial de prensa en el Bando Nacional",None,"Investigaciones Históricas / Universidad de Valladolid","2013",
            "PDF image 25, note 54; Chattanooga News and New York Herald Tribune reporting.",C),
        source(P+"gazette","https://www.thegazette.co.uk/London/issue/35024/page/7256",
            "Civil Service Commission: Transfer of Typists","Civil Service Commission","The London Gazette","1940-12-27",
            "Printed p. 7256; another or possibly the same Dorothy White, unlinked to OSS.",A),
        dict(source(P+"dorothy-award","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=84",
            "OSS awards and citations: civilian Dorothy White","Office of Strategic Services","National Archives and Records Administration",None,
            "PDF image 84, civilian award citation. Wartime identity lead only; no earlier employer.",A),
            archival_identifier="JFK record 104-10165-10120",document_number="104-10165-10120",
            collection_name="JFK Assassination Records Collection"),
        source(P+"refugee-guide","https://www.lexisnexis.com/documents/academic/upa_cis/101132papwarrefugeebdpt2.pdf#page=51",
            "Papers of the War Refugee Board, Part 2: Project and Document Files",None,"University Publications of America / LexisNexis",None,
            "Reel 12, frame 0664; Post Office Department correspondence lists David White, unlinked to this filing.",B),
        source(P+"register","https://commons.wikimedia.org/wiki/File:Official_register_of_the_United_States_..._(1945)_(IA_officialregiste1945unit_0).pdf",
            "Official Register of the United States, 1945",None,"U.S. Government Printing Office / Wikimedia Commons","1945",
            "PDF image 34; War Refugee Board roster gives David White as administrative officer. Unlinked candidate.",A),
        source(P+"dartmouth","https://archive.dartmouthalumnimagazine.com/article/1948/2/1/1913",
            "Class Notes: 1913",None,"Dartmouth Alumni Magazine","1948-02",
            "Opening class notes identify Alan Perine White, Princeton class of 1939. Later career is context only.",B),
        source(P+"kentucky-guide","https://libraries.uky.edu/find-borrow/find-library-materials/find-materials-subject/kentucky-collections/university-archives",
            "University Archives",None,"University of Kentucky Libraries",None,
            "Catalog and trustee minute collection guide; access to the linked catalog host is limited.",B),
        source(P+"chetek","https://www.govinfo.gov/content/pkg/GPO-CRECB-1939-pt8-v84/pdf/GPO-CRECB-1939-pt8-v84-6.pdf#page=56",
            "Congressional Record: Postmaster nominations",None,"United States Senate","1939",
            "Printed p. 8695; Chetek nomination has no middle initial or independent link to this filing.",A),
    ]
    for k,old_key in (
        ("carolinian","carolinian-john-whitaker-b1010"),("film","criticalpast-john-whitaker-b1010"),
        ("princeton","princeton-alan-perine-white-b1010"),("bennett","oxford-bennett-white-b1010"),
    ):
        original=prior_item(old,"sources",old_key)
        documents.append(dict(original,key=P+k))
    orgs=[existing_org(db,P+k,oid) for k,oid in (
        ("chicago","ef8f9192-943e-5396-a904-62ba002b9beb"),("nyht","1b5694e8-821f-51b0-9aa8-18fe66fa4411"),
        ("chattanooga","d1060a84-a36d-567e-a84c-587452dded72"),("kentucky","a37eb02e-3814-5d7a-be8f-0667f2ce311d"),
    )]
    refs={17:("chetek",),19:("carolinian","hamilton","newberry","soley","unirioja","film"),
          26:("princeton","dartmouth"),29:("bennett","kentucky-guide"),
          35:("refugee-guide","register"),36:("dorothy-award","gazette")}
    army_scope={pos[1] for pos in set(PINS)|set(LITERALS)|PADDED|MISSES}
    cases={r:(v[0],BOX,v[2],1,v[3],v[4],["John Thompson Whitaker"] if r==19 else None,v[5],v[6],
               (("army","tech","codes") if r in army_scope else ()) + refs.get(r,()),[]) for r,v in ROWS.items()}
    batch=assemble(db,started,completed,documents,orgs,cases,prefix=P,page=PAGE,access_date=DATE,
        reviewer="Before OSS: Box 831 source chronology, shared filing, and unassigned civil-service candidates")
    # Preserve original inspection dates for the carry-forward source documents.
    by_key={d["key"]:d for d in documents}
    for doc in batch["sources"]:
        if doc["key"] in {P+"carolinian",P+"film",P+"princeton",P+"bennett"}:
            doc["access_date"]=by_key[doc["key"]]["access_date"]
    for r,u,a in zip(cases,batch["person_updates"],batch["research_attempts"],strict=True):
        if cases[r][5] in {ARCHIVE,ID,"conflicting_sources"}:
            u["archival_review_priority"]="high"
        count=LITERALS.get((PAGE,r),0) if cases[r][5] in {ARCHIVE,ID,"conflicting_sources"} else 0
        a.update(query_variant_type="box831_documentary_review",
            query_text=f'"{cases[r][0]}": printed p. 500 row {r}; military or civilian index, period work, archival and institutional evidence.',
            rejection_reasons=ROWS[r][5],candidate_sources_rejected=count+int(r in {17,34,35,36}))

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,note,timing,links,**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
            match_notes=note,identity_match_assessment=note,temporal_assessment=timing,
            sources=[dict(source_key=P+k,locator_override=locator,support_type=kind) for k,locator,kind in links],**fields)

    S, CTX = "supports", "context_only"
    for r,key,category,locator in (
        (17,"carl-c-whitaker","carpenter","5-25"),(22,"nelson-b-whitaker","student","9-92"),
        (32,"carl-c-white","public official, not elsewhere classified","0-94"),
        (33,"cecil-t-white","professional occupation, not elsewhere classified","0-39"),
    ):
        _,date,_,layout=PINS[(PAGE,r)]
        intake="Enlisted Reserve Corps intake" if layout==RES else "Army enlistment"
        timing=f"The {date} {intake} dates the category observation, not a work interval or first OSS appointment."
        amend("affiliations",f"{key}-army-occupation-row{r}-b1010",end_date=None,date_precision=timing,
              pre_oss_temporal_basis=OPEN,research_notes=ROWS[r][5])
        revise(f"occupation-{key}-row{r}-b1010",f"The {date} {intake} record gives the civilian category {category}; no named workplace or institution is supplied.",
               ROWS[r][5],timing,(("army",f"{date} {intake}, protected field withheld",S),("codes",locator,S),
               ("tech","Enlistment and reserve layouts",CTX)))
    revise("identity-charles-whitaker-conflict-b1010",
        "Whitaker and Whittaker are separate printed filings with a shared identifier. The Army card agrees with Whitaker but does not resolve the duplication.",
        CHARLES,"Army enlistment is dated August 1943; no individual work or OSS chronology is assigned.",
        (("index","p. 500 row 18 and p. 502 row 17; protected field withheld",S),("army","August 1943 card, protected field withheld",S)))
    revise("identity-john-thompson-whitaker-b1010",
        "The indexed Lieutenant Colonel John T. Whitaker is a high-confidence match to correspondent John Thompson Whitaker.",
        JOHN,"Wartime corroboration identifies the journalist, not the date of his first OSS duty.",
        (("index","p. 500 row 19",S),("film","1944 clip 65675045521",S),("soley","Printed p. 97",S),
         ("carolinian","Issue pp. 1 and 3",S)))
    amend("affiliations","john-whitaker-chicago-daily-news-b1010",organization_key=P+"chicago",end_date=None,
          date_precision="The 1941 profile reports work from 1938 and identifies Whitaker as a Chicago Daily News correspondent in November 1941, but gives no separation date.",
          last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,research_notes=JOHN)
    revise("last-civilian-john-whitaker-chicago-daily-b1010",
        "John Thompson Whitaker was a Chicago Daily News Foreign Service correspondent. A 1939 staff roster and a 1941 contemporary profile corroborate the role.",
        JOHN,"Earlier civilian work; neither the precise end date nor immediate succession to wartime service is documented.",
        (("carolinian","Issue pp. 1 and 3",S),("newberry","PDF image 2, 1939 roster",S),("hamilton","PDF image 30",S),("soley","Printed p. 97, wartime identity bridge",CTX)),
        claim_type="other_pre_oss_affiliation")
    for acol,ckey,org,statement,links in (
        ("new-york-herald-tribune","nyht","nyht","Whitaker worked as a reporter and foreign correspondent for the New York Herald Tribune before joining the Chicago Daily News.",
         (("unirioja","PDF image 25, note 54",S),("hamilton","PDF image 30",S))),
        ("chattanooga-news","chattanooga","chattanooga","The Chattanooga News employed Whitaker as a reporter earlier in his journalism career.",
         (("unirioja","PDF image 25, note 54",S),)),
    ):
        amend("affiliations",f"john-whitaker-{acol}-b1010",organization_key=P+org,research_notes=JOHN)
        revise(f"earlier-john-whitaker-{ckey}-b1010",statement,JOHN,"Earlier employment, not a direct predecessor to OSS.",
            (("carolinian","Issue pp. 1 and 3",S),)+links)
    amend("affiliations","bennett-white-kentucky-affiliation-b1010",organization_key=P+"kentucky",start_date=None,end_date=None,
          date_precision="Affiliation as printed with the February 1941 publication; no start or end date is documented.",research_notes=BENNETT)
    revise("affiliation-bennett-white-kentucky-b1010",
        "The February 1941 article gives University of Kentucky as Bennett S. White Jr.'s author affiliation, without specifying employment or enrollment.",
        BENNETT,"Documented prewar publication, not a dated work or study interval and not a direct predecessor to OSS.",
        (("bennett","Volume 23, issue 1, pp. 131–137, author affiliation",S),("kentucky-guide","Appointment and catalog follow-up",CTX)))
    return EvidenceBundle.model_validate(batch)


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
    args.output.write_text(json.dumps(bundle.model_dump(exclude_unset=True,mode="json"),
                                     ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
