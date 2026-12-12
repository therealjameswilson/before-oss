"""Review Box 832 without conflating COI, civilian posts, or two John Whites."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOC, DATE, P = 832, "230/86/43/02", "2026-12-12", "b1569-box832-"
OUT = ROOT / f"research/evidence-box832-closeout_batch-1569_{DATE}.json"
OLD500 = "evidence-page500-wheelock-to-white-review_batch-1010_2026-11-03.json"
OLD501 = "evidence-page501-white-to-whiting-review_batch-1011_2026-11-04.json"
LEGACY = "evidence-instructors-and-fieldcraft-pathways_batch-030_2026-07-29.json"
FOUND, STRONG = "verified_employer_found", "strongly_date_bounded"
GEORGE = (
    "FBI employment history and NPS training chronology identify federal narcotics agent George Hunter White. "
    "His last documented civilian employer was the Bureau of Narcotics before 1942 Army service. He held the Area A chief-instructor "
    "assignment in Donovan's predecessor organization by late May, before OSS was established June 13. "
    "The FBI and archival finding aid give different earlier titles and dates; neither settles a college degree or a precise newspaper-by-newspaper chronology."
)
HOMER = (
    "A scholarly study citing RG 226 places a man named Homer White in OSS work in 1943 and later in Barcelona. "
    "It does not supply a second independent identity marker for the unnumbered index filing or any pre-OSS employment. "
    "The separate E. Homer White papers identify a Maryland namesake, not a positive link."
)
AFTER = (
    "The April 1943 Army card uniquely matches this unranked John A. White and gives boarding- or lodging-house keeper; ownership and employer are unspecified. "
    "The OSS Society notice discusses wartime service and college graduation after the war. It neither names an earlier employer nor applies to the adjacent 1/Sgt. filing."
)
ROWS = {
    (500,39):row("Elizabeth E White","One literal Army result has no protected or independent wartime bridge. Initialized names and period queries do not link an earlier employer.",
        "Find signed middle name and two independent matching records.",status=ID),
    (500,40):row("Frances White","Exact-name archival and period-work queries returned similarly named people, but no dated employment tied to this unnumbered filing.",
        "Recover the signed full name and wartime location; distinguish Frances from Francis."),
    (500,41):row("Frank M White Jr.","The padded comparison missed and one literal is unlinked. Omitting the printed suffix does not resolve this filing.",
        "Check the original number, signature and junior suffix before assigning a job or unit.",status=ID),
    (500,42):row("Frederic L.P. White","Frederic and Frederick spelling variants and one literal card lack corroboration by both printed initials and a dated record.",
        "Seek the expansion of both initials and signed wartime work history.",status=ID),
    (500,43):row("George H White",GEORGE,"Compare original 1934–1935 appointment records, early press bylines and the individual 1942 assignment order.",
        prior=H,old=FOUND),
    (500,44):row("H. Maxine White","The first initial is part of the printed given-name field. Exact and expanded work queries did not establish a signed identity or prior job.",
        "Find the expanded initial from the jacket, not a name-only obituary or directory."),
    (500,45):row("Hamilton S White","A literal Army name and a later same-name alumni reference lack an independent bridge to this short-field filing.",
        "Recover signed full name and a dated service or prior work cross-reference.",status=ID),
    (500,46):coded("Harold B White","The concordant 1942 Army card records loom fixer, not a specific mill, job interval or employer. Other literal records are unlinked.",
        "Seek a period textile personnel record or signed work statement naming his mill.",prior=F),
    (501,1):row("Herbert W White","The padded comparison missed and seven Army literals cannot resolve an initialized name. No employer is assigned.",
        "Check the original protected field and full middle name before comparing prior work.",status=ID),
    (501,2):row("Homer White",HOMER,"Check the cited OSS correspondence and signed appointment for identity and chronology; do not borrow the Maryland namesake's career.",status=ID),
    (501,3):row("Howard W White","Eighteen literal Army leads have no protected or independent link to the unnumbered index entry.",
        "Require the signed middle name and at least two corroborating markers.",status=ID),
    (501,4):row("Jack R White","Eleven Army literals and Jack/John search variants do not prove this name was John or identify an earlier workplace.",
        "Find signed given name and a separate dated wartime or employment record.",status=ID),
    (501,5):coded("James White","The exact September 1942 reserve card records semiskilled masonry or tile setting. The common-name search saturated, and the card names no employing contractor.",
        "Verify dated active-duty orders and seek a named building contractor or signed work history.",prior=F),
    (501,6):coded("John A White","This is the distinct filing with 1/Sgt. in the index. Its own concordant June 1942 Army card records actor, not a theater company or film studio.",
        "Seek a dated cast list or contract and independent identity fields; do not transfer the row 7 biography.",prior=F),
    (501,7):coded("John A White",AFTER,"Seek a signed early workplace statement; retain the unranked filing separately and do not move postwar education before military service.",prior=F),
    (501,8):row("John M White","Thirty-nine literal Army records cannot resolve this common initialized name. The adjacent John A. filings offer no substitute history.",
        "Require the signed middle name and two independent identifiers before assigning an earlier occupation.",status=ID),
    (501,9):row("John J White Jr.","The padded comparison missed and ten unlinked literals are not matches. A same-name Marine service lead does not resolve this filing.",
        "Compare signed suffix, protected field and service branch before attaching a prior job.",status=ID),
    (501,10):row("Joseph P White","The exact March 1943 Army card confirms identity but carries code 999, which supplies no specific occupation. It is not evidence of unemployment.",
        "Seek a signed civilian work history and actual recruiting or assignment date; do not attach the twenty unlinked literals.",prior=F),
    (501,11):row("Leland F White","Two literal leads lack a dated independent association with this unnumbered filing or any named employer.",
        "Recover the signed middle name and an independently dated work or service record.",status=ID),
    (501,12):coded("Leslie W White","The exact July 1943 card gives bookkeeping-machine operator, without a company or end date. Other literal candidates are not this protected match.",
        "Find an independently linked period payroll, office register or named employer in the original work history.",prior=F),
    (501,13):row("Lorraine H White","Exact-name institutional and civilian-work searches did not independently corroborate a prior role for this unnumbered filing.",
        "Use the original full signature and dated earlier work statement."),
    (501,14):row("Martha N White","No indexed identity-to-work link emerged from government, period, and name-variant lead checks.",
        "Find original middle name and dated appointment or civilian work."),
    (501,15):row("Mary R White","Common-name references lack a middle-name expansion and second wartime identity marker; do not use the nearby Mary R. Whitaker filing.",
        "Check signed name and two corroborating details before attaching employment.",status=ID),
    (501,16):row("Max G White","One Army literal is unlinked and a given-name expansion cannot be inferred. No earlier role is assigned.",
        "Find signed expanded name and independently dated previous workplace or service.",status=ID),
    (501,17):row("Michael White","One Army literal and much later public authors of similar name do not link the unnumbered filing to work before OSS.",
        "Obtain the signed full name and two wartime identifiers.",status=ID),
    (501,18):row("Nancy M White","The printed initial and exact-name or period-work searches did not independently establish earlier employment.",
        "Recover the original signed work or student statement and matching wartime record."),
}
RANKS = {(501,6):"1/Sgt."}
PINS = {(p,r):("name_agrees",d,c,kind) for p,r,d,c,kind in (
    (500,46,"1942-10-19","416",ENTRY),(501,5,"1942-09-02","724",RES),
    (501,6,"1942-06-11","002",ENTRY),(501,7,"1943-04-11","223",ENTRY),
    (501,10,"1943-03-09","999",ENTRY),(501,12,"1943-07-27","102",ENTRY),
)}
LITERALS = {(500,r):n for r,n in ((39,1),(41,1),(42,1),(43,38),(45,1),(46,14))}
LITERALS.update({(501,r):n for r,n in ((1,7),(2,7),(3,18),(4,11),(8,39),(9,10),(10,20),(11,2),(12,3),(16,1),(17,1))})
PADDED = frozenset({(500,41),(501,1),(501,9)})
SATURATED = frozenset({(501,5),(501,6),(501,7)})
PRIOR_ATTEMPTS = {pos:3 if pos[0]==501 else 2 if pos==(500,43) else 1 for pos in ROWS}


def verify_box(db,archive):
    verify_cohort(db,archive,box=BOX,location=LOC,
        printed={pos:PrintedRow(v[0],v[1],RANKS.get(pos,""),"") for pos,v in ROWS.items()},
        pinned=PINS,literal=LITERALS,padded_misses=PADDED,saturated=SATURATED)


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    verify_box(db,archive)
    old=[load_old(OLD500),load_old(OLD501),load_old(LEGACY)]
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",archival_identifier="RG 226, Entry A1-224, Box 832",
             locator="Printed p. 500 rows 39–46 and p. 501 rows 1–18; protected fields withheld."),
        dict(army,key=P+"army",locator="Scoped Army and Enlisted Reserve Corps comparisons; protected identifiers withheld."),
        dict(tech,key=P+"tech",locator="Army enlistment and reserve intake layouts and observation dates."),
        dict(codes,key=P+"codes",locator="Historical codes 4-16, 7-24, 0-02, 2-23, 9-99 and 1-02."),
        dict(prior_item(old,"sources","fbi-george-hunter-white-b1010"),key=P+"fbi"),
        dict(prior_item(old,"sources","oss-society-journal-john-white-b1011"),key=P+"society"),
        source(P+"nps-training","https://www.nps.gov/articles/instructing-for-dangerous-missions.htm",
            "Instructing for Dangerous Missions","John Whiteclay Chambers II","National Park Service",None,
            "Cadre and Instructional Staff in Prince William Forest Park, Area A; late May 1942 appointment and November successor.",B),
        source(P+"nps-recruit","https://www.nps.gov/articles/transforming-prince-william-forest-park-into-military-camps.htm",
            "Transforming Prince William Forest Park into Military Camps","John Whiteclay Chambers II","National Park Service",None,
            "White's FBN background, recruitment by Donovan's organization and spring 1942 instructor appointments.",B),
        source(P+"rg226","https://www.archives.gov/research/guide-fed-records/groups/226.html",
            "Records of the Office of Strategic Services [OSS]",None,"National Archives and Records Administration",None,
            "RG 226 administrative history, 226.3.5 and 226.11: the Special Operations Branch existed in OCOI before formation of OSS.",A),
        source(P+"timeline","https://www.archives.gov/research/military/ww2/oss/timeline",
            "OSS Timeline",None,"National Archives and Records Administration",None,
            "June 13, 1942 military order established OSS; legal boundary, not an individual appointment order.",A),
        source(P+"white-papers","https://oac.cdlib.org/findaid/ark:/13030/tf6k40059b",
            "White (George) papers, 1932–1970",None,"Hoover Institution Library & Archives / Online Archive of California",None,
            "Biographical note; alternate reporting titles, college account, and Border Patrol and narcotics dates.",B),
        source(P+"sf-title","https://www.loc.gov/item/sn82015733/","The San Francisco Call Bulletin, 1929–1959",None,
            "Library of Congress",None,"Title and Dates of Publication; historical newspaper name and publication window only.",A),
        source(P+"la-titles","https://tile.loc.gov/storage-services/master/pnp/habshaer/ca/ca4300/ca4382/data/ca4382data.pdf#page=10",
            "Times Mirror Building and Parking Structure: Historical Report",None,"Historic American Buildings Survey / Library of Congress",None,
            "PDF image 10 distinguishes the Los Angeles Express from the Los Angeles Daily News.",A),
        source(P+"basque","https://www.revistaaportes.com/index.php/aportes/article/download/905/485/2509#page=17",
            "El Servicio Vasco de Información y la Office of Strategic Services",None,"Aportes",None,
            "PDF images 17 and 23; same-name OSS worker in 1943 and 1944. No earlier employment or second identifier.",C),
        source(P+"salisbury","https://www.salisbury.edu/libraries/nabb/_files/FindingAidPortal/nabb/research/docs/finding-aids/pdf/2014.012.pdf#page=2",
            "E. Homer White papers",None,"Edward H. Nabb Research Center, Salisbury University",None,
            "PDF image 2; a Maryland namesake, not a confirmed match.",B),
    ]
    orgs=[existing_org(db,P+k,oid) for k,oid in (
        ("fbn","d84eaf5d-9387-50dc-9f2b-29506097711d"),("border","f51aff92-3daa-5906-b891-d3e042e3bb41"),
        ("coi","70915c6a-2d7e-51e7-b1c5-55de6a714851"),
    )]
    press=(
        ("sf","San Francisco Call Bulletin","San Francisco","newspaper",("sf-title",)),
        ("lanews","Los Angeles City News Service","Los Angeles","news service",()),
        ("laexpress","Los Angeles Express","Los Angeles","newspaper",("la-titles","white-papers")),
        ("laradio","Los Angeles Radio News Service","Los Angeles","radio news service",()),
    )
    for key,name,city,kind,_ in press:
        orgs.append(dict(key=P+key,canonical_name=name,historical_name=name,organization_type=kind,
            sector="journalism_and_media",city=city,state_or_region="California",country="United States",
            normalization_notes="Named independently in the FBI career summary; do not collapse distinct historical outlets."))
    career=[
        result("coi","Office of the Coordinator of Information","Chief instructor, Special Operations Area A",
            "military_assignment","high",B,"Chief instructor by late May 1942; OSS was established June 13.",
            STRONG,"George Hunter White became chief instructor at Area A in late May 1942, when Special Operations was still under the Coordinator of Information.",
            "NPS documents the appointment and subsequent service; NARA dates the agency change. The individual transfer order has not been seen.",
            ("nps-training","rg226","timeline"),("nps-recruit",),start="1942-05",immediate=True,
            location=(None,"Virginia","United States"))
    ]
    for key,name,city,_,context in press:
        career.append(result(key,name,"Reporter","employment","medium",A,
            "Named within the aggregate 1927–1933 reporting period in the FBI account; no job-specific dates assigned.",EARLY,
            f"The FBI career summary lists {name} among White's earlier reporting employers.",
            "Reported prior employment; individual dates remain unknown. The archival biography uses partly different titles.",
            ("fbi",),context,location=(city,"California","United States"),field="named"))
    refs={(500,43):("fbi","white-papers","nps-training","nps-recruit","rg226","timeline"),
          (501,2):("basque","salisbury"),(501,7):("society",)}
    army_scope=set(PINS)|set(LITERALS)|PADDED|SATURATED
    batch=dict(bundle_version=P+"v1",reviewer="Before OSS: Box 832 civilian work, institutional succession, and separate Army filings",
        sources=[dict(d,access_date=DATE) for d in docs],organizations=orgs,
        affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for page in (500,501):
        cases={r:(v[0],BOX,v[2],PRIOR_ATTEMPTS[(p,r)],v[3],v[4],["George Hunter White"] if (p,r)==(500,43) else None,v[5],v[6],
                   (("army","tech","codes") if (p,r) in army_scope else ())+refs.get((p,r),()),
                   career if (p,r)==(500,43) else [])
               for (p,r),v in ROWS.items() if p==page}
        part=assemble(db,started,completed,docs,orgs,cases,prefix=f"{P}p{page}-",page=page,access_date=DATE)
        # The shared assembler prefixes claim and organization references together.
        for item in part["affiliations"]:
            if item["organization_key"]:
                item["organization_key"]=P+item["organization_key"].split(f"p{page}-",1)[1]
        for claim in part["claims"]:
            for link in claim["sources"]:
                link["source_key"]=P+link["source_key"].split(f"p{page}-",1)[1]
            if claim["affiliation_key"]==P+"p500-43-1":
                # Replace the existing immediate-affiliation claim, rather than
                # leaving a second, contradictory predecessor on the profile.
                claim["key"]="immediate-george-white-federal-bureau-of-narcotics"
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            pos=(page,r)
            if cases[r][5] in {ARCHIVE,ID}:
                u["archival_review_priority"]="high"
            a.update(query_variant_type="box832_documentary_review",research_agent_version=P+"v1",
                query_text=f'"{cases[r][0]}": printed p. {page}, row {r}; wartime identity, archival chronology, employment and period variants.',
                rejection_reasons=ROWS[pos][5],
                candidate_sources_rejected=LITERALS.get(pos,0) if cases[r][5] in {ARCHIVE,ID} else 0)
        for k in ("affiliations","claims","person_updates","research_attempts"):
            batch[k].extend(part[k])

    def amend(table,key,**fields):
        # Batch 1010's FBN affiliation supersedes the earlier version of the
        # same stable key. The legacy bundle is included for its identity claim.
        batch[table].append(dict(prior_item(old[:2] if table=="affiliations" else old,table,key),**fields))

    S, CTX, NO = "supports","context_only","contradicts"
    def links(values):
        return [dict(source_key=P+k,locator_override=loc,support_type=support) for k,loc,support in values]

    def revise(key,statement,note,timing,refs,**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
            match_notes=note,identity_match_assessment=note,temporal_assessment=timing,sources=links(refs),**fields)

    for page,r,slug,category,num in (
        (500,46,"harold-b-white","loom fixer",1010),(501,5,"james-white","semiskilled brick and stone mason or tile setter",1011),
        (501,6,"john-a-white","actor",1011),(501,7,"john-a-white","boarding-house or lodging-house keeper",1011),
        (501,12,"leslie-w-white","bookkeeping-machine operator",1011),
    ):
        _,date,code,layout=PINS[(page,r)]
        event="Enlisted Reserve Corps intake" if layout==RES else "Army enlistment"
        timing=f"The {date} {event} dates a category observation, not a work interval or the first OSS appointment."
        amend("affiliations",f"{slug}-army-occupation-row{r}-b{num}",end_date=None,date_precision=timing,
            pre_oss_temporal_basis=OPEN,research_notes=ROWS[(page,r)][5])
        revise(f"occupation-{slug}-row{r}-b{num}",f"The {date} {event} record lists the civilian category {category}; it names no employer.",
            ROWS[(page,r)][5],timing,(("army",f"{date}, {event}; protected identifier withheld",S),("codes",code,S),
            ("tech","Enlistment/reserve layout",CTX)))
    amend("affiliations","george-white-federal-bureau-of-narcotics",organization_key=P+"fbn",relationship_type="employment",
        employer_name_status="named",start_date=None,date_precision="FBI gives late 1935 transfer; archival finding aid gives 1934. Army service interrupts the civilian post in 1942.",
        pre_oss_temporal_basis=STRONG,immediate_pre_oss=False,research_notes=GEORGE)
    revise("identity-george-h-white","The indexed George H. White is a high-confidence match to George Hunter White, federal narcotics investigator and 1942 instructor in Donovan's organization.",
        GEORGE,"The NPS chronology places his May 1942 assignment before the June creation of OSS, not necessarily before Army service.",
        (("index","p. 500, row 43",S),("fbi","PDF images 12–13",S),("nps-training","Area A cadre",S),("timeline","June 13, 1942",CTX)))
    revise("last-civilian-george-white-fbn-b1010","White's last documented civilian employer before his 1942 Army service was the Bureau of Narcotics in the U.S. Treasury Department.",
        GEORGE,"1934 versus 1935 is disputed; the agency and civilian role preceding 1942 service are independently corroborated.",
        (("fbi","PDF images 12–13",S),("nps-recruit","Recruitment account",S),("white-papers","Biographical note: alternative dates",CTX)))
    amend("affiliations","george-white-border-patrol-b1010",organization_key=P+"border",start_date=None,end_date=None,
        date_precision="FBI gives August 1934 to late 1935; finding aid places the two transitions in 1933 and 1934.",
        research_notes="Earlier patrol appointment is documented; transition years conflict.")
    revise("earlier-george-white-border-patrol-b1010","White served as a U.S. Immigration Border Patrol inspector before going to the Bureau of Narcotics.",
        GEORGE,"FBI and the finding aid disagree about the two transition years.",
        (("fbi","PDF image 12; 1934–1935",S),("white-papers","Biographical note; alternate 1933–1934 chronology",S)))
    amend("affiliations","george-white-private-investigator-b1010",organization_name_as_found=None,relationship_type="employment",
        employer_name_status="unnamed",date_precision="FBI reports 1933–1934; no named employer, month, or hiring date.",
        research_notes="The FBI memorandum identifies a Los Angeles detective agency, but does not name it or imply self-employment.")
    revise("earlier-george-white-private-investigator-b1010",
        "The FBI file reports that White worked for an unnamed Los Angeles detective agency as a private investigator.",
        GEORGE,"The FBI account dates the role to 1933–1934; the finding aid's earlier patrol start leaves the dates unsettled.",
        (("fbi","PDF images 12 and 30; p. 30 specifies an agency",S),("white-papers","Biographical note: alternate patrol timing",CTX)))
    gp=next(u["person_id"] for u,a in zip(batch["person_updates"],batch["research_attempts"],strict=True)
            if a["key"]==P+"p500-attempt-43")
    conflicts=(
        ("appointments","The FBI gives a 1934 Border Patrol appointment and a 1935 narcotics transfer. The Hoover finding aid gives 1933 and 1934, respectively.",
         (("fbi","PDF images 12–13",S),("white-papers","Biographical note",NO))),
        ("press-college","The FBI lists San Francisco Call Bulletin and Los Angeles Express among multiple outlets and records college attendance. The finding aid names San Francisco Bulletin and Los Angeles Daily News and reports graduation. The title and degree questions remain open.",
         (("fbi","PDF image 12",S),("white-papers","Biographical note",NO),("sf-title","Title begins 1929",CTX),("la-titles","PDF image 10: distinct LA titles",CTX))),
    )
    for key,note,refs in conflicts:
        batch["claims"].append(dict(key=P+"george-conflict-"+key,person_id=gp,claim_type="other_pre_oss_affiliation",
            claim_text=note,evidence_paraphrase=note,identity_match_assessment=GEORGE,match_notes=GEORGE,
            temporal_assessment="The disagreement concerns earlier transitions, not the identity or dated 1942 instructor role.",
            source_quality=A,claim_confidence="conflicting",publication_status="conflicting",sources=links(refs)))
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
