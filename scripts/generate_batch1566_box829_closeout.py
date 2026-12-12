"""Verify Box 829, separating civilian work, military posts and dated Army observations."""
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
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOC, DATE, P = 829, "230/86/43/02", "2026-12-12", "b1566-box829-"
OUT = ROOT / f"research/evidence-box829-closeout_batch-1566_{DATE}.json"
OLD = "evidence-page499-westphal-to-wheeler-review_batch-1009_2026-11-03.json"
DONE, EMP, AMB, CON = "completed", "verified_employer_found", "ambiguous", "conflicting"
ELKINS = ("Penn Law's alumni notice and the equestrian association describe Penn study interrupted for military service. "
          "The association dates First Troop active duty to 1941 and names the Signal Corps and OSS elsewhere in his wartime service. "
          "The single Army literal and padded miss cannot replace those sources. Neither study nor a postwar law partnership is a pre-OSS employer.")
GOSTA = ("The 1940 official register names Gösta Carl Fredrik Wetterhall as a cadet officer at Krigsskolan, "
         "corroborating the biographical entry's earlier training-school duty. It is an officer assignment, not enrollment. "
         "The Swedish regimental account dates later Ranger School command and Allied wartime activity; it does not supply an OSS appointment date.")
WEYL = ("The Hoover archive's chronology names Weyl as civilian economist at three federal agencies before Army service in 1943. "
        "These specifically named civilian staff posts are employment, not a generic military or interagency assignment. "
        "The Board of Economic Warfare is the last named civilian employer in that chronology, not proof of an immediate OSS posting.")
JOHN = ("The same exact name and official protected field appear on a June 1942 reserve intake and a February 1943 enlistment record. "
        "The two observations agree on year-of-birth and nativity codes. Their different civilian categories at different dates do not establish "
        "two identities or contradictory accounts of one contemporaneous job. The cards establish category observations only: no employer or job dates.")
DONALD = ("Reed's dedicated alumni notice identifies Donald Niven Wheeler, Rhodes study at Oxford, brief Yale teaching, and later Washington work "
          "including OSS. Teaching is an earlier employment lead with no verified dates, department or exact title. Neither the Yale work "
          "nor the Reed and Oxford studies establish the immediate predecessor to OSS. The separate uninitialized Donald Wheeler is unlinked.")

ROWS = {
    (495,42):row("Siegfried H Weir","This nonsequential filing belongs to Box 829. Neither variants nor similar names provide a dated wartime identity and earlier workplace.",
        "Confirm signed names and the first OSS placement; retain this filing separately from the Box 824 rows around it."),
    (499,2):row("Elkins Wetherill",ELKINS,"Check First Troop mobilization and individual Signal Corps and OSS orders; seek any documented job before active duty.",prior=H,old=DONE),
    (499,3):coded("Curtis J Wethington","The concordant August 1943 intake supplies nursery and landscaping laborer without a named nursery or job dates.",
        "Locate a dated nursery, gardening employer or signed prior-work statement.",prior=F),
    (499,4):coded("Melvin H Wetmore","The concordant December 1942 card supplies steam fitter, gas fitter, or plumber. No contractor or occupation interval is given.",
        "Find a period trade or employer record with independently matching identity.",prior=F),
    (499,5):coded("James E Wetrich","The concordant August 1943 card gives a general mechanic or repairman category. It does not name a shop or place the job immediately before OSS.",
        "Find a signed work history and named earlier workplace.",prior=F),
    (499,6):row("Gosta C.F. Wetterhall",GOSTA,"Seek the original Swedish orders and dated Allied attachment; distinguish Per Carl-Olof Wetterhall.",prior=H,old=DONE),
    (499,7):row("Kenneth L Wettstein","The exact Army comparison missed. Same-surname veterans and later career leads do not establish this person's earlier workplace.",
        "Check the original field and signed middle name against dated work or wartime records.",status=ID),
    (499,8):row("Albert L Wetzel","The short captain field is not an enlisted exact comparison. One literal observation does not establish an officer identity.",
        "Find the commission and signed officer number before attributing an earlier appointment.",status=ID),
    (499,9):row("Richard C Wetzel","Three unlinked literal Army records cannot distinguish this unnumbered indexed name or establish earlier employment.",
        "Require independent signed identity and dated wartime corroboration.",status=ID),
    (499,10):row("Victor A Wetzler","The initialized unnumbered filing has no independently linked dated employer or prior assignment.",
        "Recover signed full name and pre-service work; retain Wetzler as printed."),
    (499,11):row("Peter Weyer","The exact protected comparison missed and no literal resulted. Early similarly named people do not establish this filing's branch or earlier work.",
        "Check original protected field, signature and branch before accepting an occupation.",status=ID),
    (499,12):row("Nathaniel Weyl",WEYL,"Locate the particular Army-to-OSS placement and month of his 1943 departure from BEW; do not infer immediate transition.",prior=H,old=DONE,status=EMP),
    (499,13):row("Walter Weyl","The previously deceased Walter Edward Weyl and other transatlantic namesakes do not establish the person in this undated, unnumbered filing.",
        "Find a wartime identity bridge and signed earlier appointment without borrowing Nathaniel Weyl's career."),
    (499,14):coded("Stephen C Weyland","A concordant October 1942 intake records an industrial engineer category, not a named engineering firm or a dated work interval.",
        "Find a named pre-service workplace and an original service chronology.",prior=F),
    (499,15):row("Thomas H Whalen","Three unlinked literal observations do not identify an earlier job for this unnumbered filing.",
        "Require the full middle name and two independent corroborators before attaching a military or civilian career.",status=ID),
    (499,16):row("Faith S Whaley","Civilian searches and surname variants did not independently match the unnumbered entry to dated earlier work.",
        "Recover signed full name and earlier work or student status from the original file."),
    (499,17):row("Joseph S Whallen","The padded comparison missed. Whalen, Whallen and Whalon are search variants, not interchangeable people.",
        "Verify signed spelling and original service field before assigning a prior role.",status=ID),
    (499,18):row("Daniel O Whallon","One literal Army result lacks an independent link to this OSS entry; no prior employer was established.",
        "Find the full signed name and independently dated pre-OSS work.",status=ID),
    (499,19):row("Joseph F Whalon","One literal Army result and a Bryant wartime collection lead do not independently connect studies, service or earlier work to this unnumbered entry.",
        "Inspect the Bryant item and original signed OSS jacket; do not infer that attendance was employment.",status=ID),
    (499,20):row("Le Roy Whan","The exact protected comparison missed. Spacing variants and later namesakes do not support a preceding employer or unit.",
        "Check the protected field and signed spelling before accepting a work history.",status=ID),
    (499,21):row("Donald L Wharton","The padded match agrees on name but dates to November 1945, after OSS. It cannot establish his earlier work or assignment; another literal is unlinked.",
        "Check original orders and whose field was printed before assigning wartime work.",status=ID),
    (499,22):row("Jack R Wheat","A literal reserve lead shared by the neighboring named filing does not independently identify this unnumbered jacket.",
        "Compare both originals; do not transfer the numbered filing's student category to this profile.",identity=AMB,status=ID),
    (499,23):coded("Jack R Wheat","Only the numbered filing has a concordant November 1943 Army reserve card. It records student without naming the school.",
        "Find enrollment, actual active service, and an explicit bridge if the two jackets concern one person.",prior=F),
    (499,24):row("John P Wheat",JOHN,"Find signed work history and active-duty orders to interpret both Army observations; do not infer job durations.",
        prior=CON,old="conflicting_sources",identity=F,status=OCC),
    (499,25):row("Robert I Wheat","The printed Captain grade and initialized name do not corroborate a pre-OSS unit, employer or relationship to the adjacent Wheats.",
        "Seek original appointment orders and signed full name.",status=ID),
    (499,26):row("Alice G Wheaton","No independently matched earlier work or OSS appointment was found for this unnumbered filing.",
        "Find the signed middle name and a dated earlier work or enrollment record."),
    (499,27):row("Jesse D Wheaton","One Army literal and other Wheaton records lack a signed or independent link to the OSS filing.",
        "Compare name variants and signed military or civilian records before attributing earlier work.",status=ID),
    (499,28):row("Barbara B Wheeler","Several later similarly named people do not supply two wartime corroborators or a dated earlier job.",
        "Find signed full name and two identifiers before assigning a work history."),
    (499,29):row("Donald N Wheeler",DONALD,"Check Yale directories or appointment registers for the teaching term and department; date his first Washington appointment.",prior=H,old=DONE),
    (499,30):row("Donald Wheeler","Three literals and the adjacent initialized name do not identify this unnumbered filing as Donald Niven Wheeler.",
        "Keep both profiles and check signed names before assigning Yale, Oxford or government work.",identity=AMB,status=ID),
    (499,31):row("Elmore Wheeler","No independently tied wartime position or dated earlier job was found for this name.",
        "Find the signed full name and a dated work or Army assignment record."),
    (499,32):row("George R Wheeler","Nine literal hits are unlinked and do not identify a prior workplace for this common name.",
        "Require two corroborators and independently dated employment.",status=ID),
    (499,33):row("Howard D Wheeler","Two literal hits do not establish his OSS linkage or dated work, and the adjacent F-middle-initial filing is separate.",
        "Find signed middle name and an independent wartime marker.",status=ID),
    (499,34):row("Howard F Wheeler","Three literal hits are unlinked. The adjacent Howard D Wheeler filing does not supply a substitute past career.",
        "Find signed full name and dated service or work records.",status=ID),
    (499,35):row("John L Wheeler","Eleven Army literals do not distinguish this unnumbered common-name filing.",
        "Require a signed expanded name, two identifiers and dated earlier employment.",status=ID),
    (499,36):row("John W Wheeler","The padded Army comparison missed and twenty-four literal hits remain unlinked. The printed field is not corrected by selecting a same-name card.",
        "Check the full original identifier and signed middle name before linking any work or service.",status=ID),
}

RANKS={(499,2):"Capt.",(499,6):"Major",(499,8):"Capt.",(499,25):"Capt."}
PINS={(499,r):("name_agrees",d,c,layout) for r,d,c,layout in (
    (3,"1943-08-13","339",ENTRY),(4,"1942-12-28","530",ENTRY),(5,"1943-08-26","583",ENTRY),
    (14,"1942-10-14","018",ENTRY),(21,"1945-11-21","301",ENTRY),(23,"1943-11-04","992",RES),
    (24,"1943-02-25","002",ENTRY),
)}
LITERALS={(499,r):n for r,n in (
    (2,1),(3,1),(4,1),(5,1),(8,1),(9,3),(12,1),(14,1),(15,3),(18,1),(19,1),(21,2),
    (22,1),(23,1),(24,3),(27,1),(29,1),(30,3),(32,9),(33,2),(34,3),(35,11),(36,24),
)}


def verify_box(db,archive):
    notes={(p,r):n for p,r,n in db.execute(
        "SELECT source_page,source_row_number,notes_raw FROM source_records WHERE box_number=? AND coalesce(notes_raw,'')<>''",
        (BOX,))}
    if set(notes)!={(499,6),(499,14)} or notes[(499,6)]!="Swedish" or not re.fullmatch(r"ASN \d{3}",notes[(499,14)]):
        raise ValueError("Box 829 notes differ from the reviewed layout.")
    pairs=db.execute("""
        SELECT s.source_row_number,p.person_id,length(coalesce(s.serial_number_normalized,''))
        FROM source_records s JOIN person_source_links p USING(source_record_id)
        WHERE source_page=499 AND source_row_number IN (22,23,29,30) ORDER BY s.source_row_number
    """).fetchall()
    if [(r,n) for r,_,n in pairs]!=[(22,0),(23,8),(29,0),(30,0)] or len({p for _,p,_ in pairs})!=4:
        raise ValueError("Box 829 repeated names do not have the reviewed distinct filing arrangement.")
    verify_cohort(db,archive,box=BOX,location=LOC,
        printed={pos:PrintedRow(v[0],v[1],RANKS.get(pos,""),notes.get(pos,"")) for pos,v in ROWS.items()},
        pinned=PINS,literal=LITERALS,exact_misses=frozenset({(499,7),(499,11),(499,20)}),
        padded_misses=frozenset({(499,2),(499,17),(499,36)}),padded_matches=frozenset({(499,21)}),
        additional_cards={(499,24):(("name_agrees","1942-06-12","402",RES),)},
        agreeing_background_rows=frozenset({(499,24)}))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    verify_box(db,archive)
    old=[load_old(OLD)]
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",archival_identifier="RG 226, Entry A1-224, Box 829",
            locator="Printed p. 495 row 42 and p. 499 rows 2–36; protected fields withheld."),
        dict(army,key=P+"army",locator="Scoped Box 829 intake and reserve comparisons; exact identifiers withheld."),
        dict(tech,key=P+"tech",locator="Army intake and reserve layouts; one number may appear at different service events."),
        dict(codes,key=P+"codes",locator="Civilian occupation code labels, not named places of work; John P. Wheat includes categories 4-02 and 0-02."),
        dict(prior_item(old,"sources","usea-elkins-wetherill-b1009"),key=P+"wetherill-usea"),
        dict(prior_item(old,"sources","oac-nathaniel-weyl-b1009"),key=P+"weyl-oac"),
        dict(prior_item(old,"sources","runeberg-gosta-wetterhall-b1009"),key=P+"wetterhall-biography"),
        dict(prior_item(old,"sources","dalregementet-wetterhall-b1009"),key=P+"sepals"),
        source(P+"penn-law","https://www.law.upenn.edu/alumni/journal_archive/PLJ2012summer.pdf#page=69",
            "Penn Law Journal: Elkins Wetherill obituary",None,"University of Pennsylvania Law School","2012",
            "PDF image 69; earlier Penn study interrupted by military service; postwar law and civic work separate.",B),
        source(P+"first-troop-history","https://armyhistory.org/first-troop-philadelphia-city-cavalry/",
            "First Troop Philadelphia City Cavalry",None,"The Army Historical Foundation",None,
            "Unit history and historical name; not independent proof of the individual assignment.",B),
        source(P+"swedish-register","https://runeberg.org/statskal/1940/0312.html",
            "Sveriges statskalender 1940",None,"Swedish official state calendar / Projekt Runeberg","1940",
            "Printed p. 312; full name Gösta Carl Fredrik Wetterhall and the cadet-officer post at Krigsskolan.",A),
        source(P+"reed-wheeler","https://www.reed.edu/reed-magazine/in-memoriam/obituaries/may2003/donald-n-wheeler-1935.html",
            "Donald N. Wheeler ’35",None,"Reed College / Reed Magazine","2003-05",
            "Career paragraphs: Reed, Oxford as a Rhodes scholar, then brief Yale teaching and later Washington work.",B),
        source(P+"whalon-bryant","https://digitalcommons.bryant.edu/whalon_war/",
            "Whalon, Joseph F. — Bryant College Goes to War",None,"Bryant University Digital Repository",None,
            "Repository discovery lead. Item not independently tied to the unnumbered OSS filing; no earlier role assigned.",B),
    ]
    orgs=[existing_org(db,P+k,oid) for k,oid in (
        ("penn","40f6dffe-883f-58ac-8fd0-3f769bfd06fa"),("first-troop","63cb6d23-929f-52d1-874c-f07291700abe"),
        ("signal","37fe0e48-9745-5a0a-8e04-6be9bc7c5c91"),("krigsskolan","46d275dd-f2f3-5732-83cc-3876d0cd79c2"),
        ("ranger","2391659f-eb8c-55ce-9e5f-eeef8627196e"),("bew","c560e197-f162-5279-b2f2-b75de9c71872"),
        ("fed","931db319-c199-51a4-8874-cba16bd3ecb5"),("aaa","9de1ef34-20a4-53d2-bdcb-361cce95e68d"),
        ("columbia","87e3d52a-9ace-512a-9677-e966b7fbd5e5"),("lse","ea227c05-abaf-5521-8a6e-1e6cbceeabf6"),
        ("reed","cb901fdd-d088-56f6-b7f2-98fa534e61ef"),("oxford","2541747c-7e73-57f7-9369-83da5b0abfac"),
        ("yale","918dedde-f9d1-5db1-8304-5c218a06b9b5"),
    )]
    career={
        (499,12):[
            result("columbia","Columbia University","Undergraduate student","student","high",B,
                "Bachelor's degree recorded in 1931.",EARLY,"The Hoover finding aid records Weyl's 1931 Columbia undergraduate degree.",
                "The source identifies education, not an employing relationship.",("weyl-oac",),end="1931"),
            result("lse","London School of Economics","Postgraduate student","student","high",B,
                "Postgraduate study, 1931–1933.",EARLY,"The Hoover finding aid dates Weyl's postgraduate study at the London School of Economics to 1931–1933.",
                "No degree award or paid work at LSE is inferred.",("weyl-oac",),start="1931",end="1933"),
        ],
        (499,24):[
            result(None,None,"Bakery-products production category","unknown","medium",A,
                "Civilian category observed on the June 12, 1942 reserve card.",OPEN,
                "The June 1942 reserve card gives the historical skilled bakery-products production category.",
                "The record identifies an occupation code, not an employer, employment interval, or active-duty start.",("army","codes"),("tech",)),
            result(None,None,"Actor or actress category","unknown","medium",A,
                "Civilian category observed on the February 25, 1943 enlistment card.",OPEN,
                "The February 1943 enlistment card gives the historical actor or actress category.",
                "The different category comes from a separate intake event. It does not identify an employer or prove when he held either occupation.",("army","codes"),("tech",)),
        ],
        (499,29):[
            result("reed","Reed College","Undergraduate student","student","high",B,
                "Reed class of 1935; matriculation date not stated.",EARLY,
                "Reed identifies Wheeler with its class of 1935 and reports his subsequent Rhodes study at Oxford.",
                "This is earlier education, not paid university work.",("reed-wheeler",),end="1935"),
            result("oxford","Oxford","Rhodes scholar","student","high",B,
                "After Reed and before Yale teaching; exact dates not assigned.",EARLY,
                "Reed's alumni notice records Oxford study on a Rhodes Scholarship before Wheeler's Yale teaching and Washington career.",
                "The notice does not document Oxford employment or specify an award date for an Oxford degree.",("reed-wheeler",)),
        ],
    }
    refs={(499,2):("wetherill-usea","penn-law","first-troop-history"),(499,6):("swedish-register","wetterhall-biography","sepals"),
          (499,12):("weyl-oac",),(499,19):("whalon-bryant",),(499,29):("reed-wheeler",)}
    scope=set(PINS)|set(LITERALS)|{(499,7),(499,11),(499,17),(499,20)}
    batch=dict(bundle_version=P+"v1",reviewer="Before OSS: Box 829 military registers and separate civilian and Army evidence",
        sources=[dict(d,access_date=DATE) for d in docs],organizations=orgs,
        affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for page in (495,499):
        cases={r:(v[0],BOX,v[2],1,v[3],v[4],
                  {6:["Gösta Carl Fredrik Wetterhall"],29:["Donald Niven Wheeler"]}.get(r) if p==499 else None,
                  v[5],v[6],(("army","tech","codes") if (p,r) in scope else ())+refs.get((p,r),()),career.get((p,r),[]))
                  for (p,r),v in ROWS.items() if p==page}
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=page,access_date=DATE)
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            if cases[r][5] in {ARCHIVE,ID,"conflicting_sources"}:
                u["archival_review_priority"]="high"
            a.update(query_variant_type="box829_documentary_review",
                query_text=f'"{cases[r][0]}": printed p. {page}, row {r}; wartime identity, dated prior work and service across archive, period, and institutional sources.',
                rejection_reasons=ROWS[(page,r)][5],
                candidate_sources_rejected=int((page,r) in LITERALS and cases[r][5] in {ARCHIVE,ID} or (page,r)==(499,2)))
        for k in ("affiliations","claims","person_updates","research_attempts"):
            batch[k].extend(part[k])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,note,timing,primary,context=(),**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=note,match_notes=note,temporal_assessment=timing,**fields,
              sources=[dict(source_key=P+k) for k in primary]+
                      [dict(source_key=P+k,support_type="context_only") for k in context])

    for r,slug,category in (
        (3,"curtis-j-wethington","nursery and landscaping laborer"),(4,"melvin-h-wetmore","steam fitter, gas fitter, or plumber"),
        (5,"james-e-wetrich","mechanic or repairman, not elsewhere classified"),(14,"stephen-c-weyland","industrial engineer"),
        (23,"jack-r-wheat","student"),
    ):
        note=ROWS[(499,r)][5]
        timing="The intake date establishes a category observation, not the end of paid work or the first OSS appointment."
        amend("affiliations",f"{slug}-army-occupation-row{r}-b1009",end_date=None,date_precision=timing,
              pre_oss_temporal_basis=OPEN,research_notes=note)
        revise(f"occupation-{slug}-row{r}-b1009",f"The Army observation dated {PINS[(499,r)][1]} gives the civilian category {category}.",
               note,timing,("army","codes"),("tech",))
    amend("affiliations","elkins-penn-student-b1009",organization_key=P+"penn",end_date=None,
          date_precision="Penn undergraduate studies interrupted for active military service in 1941.",pre_oss_temporal_basis=EARLY,research_notes=ELKINS)
    amend("affiliations","elkins-first-troop-b1009",organization_key=P+"first-troop",
          date_precision="First Troop entered active service in 1941; no personal end or OSS transfer date.",pre_oss_temporal_basis=EARLY,research_notes=ELKINS)
    revise("student-elkins-penn-b1009","Wetherill's Penn undergraduate study was interrupted for wartime Army service, not employment by the university.",
           ELKINS,"The interruption is dated to 1941, not his individual OSS start or the date of any completed degree.",("penn-law","wetherill-usea"))
    revise("military-elkins-first-troop-b1009","Wetherill served with the First Troop Philadelphia City Cavalry; its call to active duty interrupted his Penn education in 1941.",
           ELKINS,"Individual earlier and follow-on posting dates are not stated.",("penn-law","wetherill-usea"),("first-troop-history",))
    amend("affiliations","wetterhall-krigsskolan-b1009",organization_key=P+"krigsskolan",role_title="Cadet officer and instructor",
          claim_confidence="high",source_quality=A,publication_status="published",
          date_precision="Cadet officer listed in the 1940 Swedish register; the biographical reference gives earlier training-school duty.",
          research_notes=GOSTA)
    revise("military-wetterhall-krigsskolan-b1009","The 1940 state calendar lists Wetterhall as a cadet officer at Krigsskolan, an earlier military posting.",
           GOSTA,"The register dates the 1940 observation; no OSS entry or teaching end date is inferred from that listing.",
           ("swedish-register","wetterhall-biography"),source_quality=A,claim_confidence="high",publication_status="published")
    for sub,role,claim,interval in (
        ("bew","U.S. Board of Economic Warfare","last-civilian-weyl-bew-b1009","1942–1943"),
        ("fed","U.S. Federal Reserve Board","earlier-weyl-fed-b1009","1941–1942"),
        ("aaa","U.S. Agricultural Adjustment Administration","earlier-weyl-aaa-b1009","1933–1934"),
    ):
        amend("affiliations",f"weyl-{sub}-b1009",organization_key=P+sub,relationship_type="employment",
              employer_name_status="named",source_quality=B,date_precision=f"Year precision: {interval} in the archival chronology.",
              research_notes=WEYL)
        revise(claim,f"The Hoover finding aid names Weyl as a civilian staff economist at the {role} in {interval}." +
               (" It is the last documented civilian employer before Army service." if sub=="bew" else ""),
               WEYL,"The archive gives years, not an exact separation date or an OSS transfer.",("weyl-oac",),source_quality=B)
    amend("affiliations","donald-wheeler-yale-b1009",organization_key=P+"yale",role_title="Taught briefly; exact position unspecified",
          end_date=None,date_precision="Before the Washington career; no exact teaching dates in the alumni account.",research_notes=DONALD)
    revise("earlier-donald-wheeler-yale-b1009","Reed's alumni notice reports brief Yale teaching before Wheeler's subsequent Washington work.",
           DONALD,"Earlier employment; the account does not establish a direct transfer, a department, or a teaching year.",("reed-wheeler",))
    revise("identity-john-wheat-conflict-b1009",
           "The matching reserve and enlistment records give different occupational observations at two distinct service events.",
           JOHN,"June 1942 reserve and February 1943 enlistment are not the same intake event; neither dates employment.",
           ("index","army"),("tech","codes"),claim_confidence="high",publication_status="published")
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
