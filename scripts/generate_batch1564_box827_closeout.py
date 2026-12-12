"""Recheck both pages of Box 827, preserving evidence boundaries and printed filings."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import re
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import _tokens, historical_entry_date_for_review
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOC, DATE, P = 827, "230/86/43/02", "2026-12-12", "b1564-box827-"
OUT = ROOT / f"research/evidence-box827-closeout_batch-1564_{DATE}.json"
OLD = (
    "evidence-page497-wells-to-werner-review_batch-1007_2026-11-03.json",
    "evidence-page498-werner-to-weston-review_batch-1008_2026-11-03.json",
)
EMP, DONE, PROB, CON = "verified_employer_found", "completed", "probable", "conflicting"
WERBLE = ("The December 1943 concordant Army intake codes publishing or news work. "
          "The FDA interviews identify this distinctive senior publisher, the launch of the news "
          "operation in 1939, and Janssen's takeover of its production when Werble went into the "
          "Army. The son's obituary independently puts the 1939 launch in the father's career. "
          "Do not infer a sale when he delegated day-to-day production, or treat the recollected "
          "Joint Chiefs work as a dated OSS transfer.")
WERNTZ = ("The 1941 Barberton directory lists exact-name Doris M. Werntz as an accountant at "
          "Firestone. The short indexed WAC field cannot verify an enlisted exact match. One "
          "literal June 1943 Army candidate has a general office clerk code, not a named employer. "
          "No independent WAC appointment bridges the directory to the OSS filing.")
WERTIME = ("The exact protected Army field dates the intake. The scholarly biography and "
           "obituary connect the later scholar to wartime OSS in China and distinguish the "
           "State Department career as later. The scholarly biography dates Haverford graduation "
           "to 1939 but gives no precise dates for the later graduate study or the OSS appointment.")
WESCHLER = ("The protected field is shared with a differently named index filing. The exact "
            "Army comparison did not recover a card, and there is no independently linked literal "
            "candidate. The miss does not negate the conflict printed in the index.")
ROWS = {
    (497,41): row("Wallace Werble Sr.",WERBLE,
        "Locate the signed employer and transfer chronology, including the date and relation of the Joint Chiefs appointment to OSS.",
        prior=F,old=OCC,status=EMP),
    (497,42): coded("Thomas F Werkich","The concordant April 1943 intake reports a finished-lumber-products category. It gives no mill, employer or actual work dates.",
        "Find the named mill or employer and first Army posting in the signed work history.",prior=F),
    (497,43): coded("Frank W Werley","The concordant October 1943 Army intake supplies a chauffeur or driver category, with no carrier or employer. Postwar references do not date a preceding job.",
        "Check period driver records with a signed name and identify the actual earlier employer.",prior=F),
    (497,44): row("Daniel S Werner","The captain's short protected field is outside the enlisted check. War rosters bearing Werner do not match the given name and initial with independent identifiers.",
        "Compare the protected officer field with original commission or assignment orders, then seek the civilian work statement.",status=ID),
    (497,45): row("Louis B Werner","The unnumbered initialized filing has no independent wartime work bridge. Do not share the adjacent captain's grade or a later Louis Werner career.",
        "Find the full middle name and an independent wartime marker; compare the two originals without name-only consolidation."),
    (497,46): row("Louis Werner Jr.","The captain's short field is not an enlisted match. Same-name directory or veteran leads do not independently connect to this officer and specific wartime position.",
        "Check the original commission, signed generational suffix and preceding posting; do not borrow evidence from Louis B Werner.",status=ID),
    (498,1): row("Marjorie J Werner","Same-name archival and directory leads do not establish a signed middle name, dated earlier role or wartime OSS link.",
        "Recover full name and a dated government or civilian work record."),
    (498,2): row("Naomi R Werner","The unnumbered filing lacks a linked wartime appointment or earlier employment. Similar surnames and initials are not corroborators.",
        "Find the signed middle name and a second contemporary identifier."),
    (498,3): coded("Neale L Werner","The concordant September 1943 intake gives student. No pre-service school, attendance period or paying job is established.",
        "Find enrollment, the actual school, and assignment orders.",prior=F),
    (498,4): coded("Joseph Wernersbach","The concordant February 1943 intake supplies shipping and receiving clerk without a company. Recent public-agency references to a later namesake are not this job.",
        "Find a period employer directory or signed work statement; require an independent bridge before using a namesake.",prior=F),
    (498,5): row("Doris M Werntz",WERNTZ,
        "Verify the signed WAC appointment and the original work history before promoting the Firestone claim or inferring the last civilian job.",
        prior=PROB,old="documented_prewar_employer_found",status=ID),
    (498,6): row("Harold J Wersinger","The exact Army probe missed and no literal candidate agreed. Later similar spellings do not establish this person's earlier job.",
        "Check the original serial field, signed spelling and branch before adopting a work record.",status=ID),
    (498,7): row("Jean B Wertheimer","One unlinked Army literal and same-name biographies do not identify the unnumbered filing or establish its timing.",
        "Require signed full name and a second service or occupational identifier.",status=ID),
    (498,8): coded("Sidney S Wertheimer","The concordant February 1943 Army intake supplies a routeman category, not a named carrier, customer or job interval.",
        "Find the earlier employer and first unit, and do not infer a specific transport trade from the code.",prior=F),
    (498,9): row("Theodore A Wertime",WERTIME,
        "Check Haverford class records, dated American University and Johns Hopkins records, and original Army-to-OSS orders; do not treat study or postwar State work as a civilian employer.",
        prior=F,old=OCC,status=DONE),
    (498,10): row("Louis M Wertley","No independent contemporary record tied the initialized name to a dated workplace; later namesakes do not establish branch or assignment.",
        "Verify signed full name and first assignment with dated work evidence."),
    (498,11): row("Roland E Weschler",WESCHLER,
        "Compare both original files and seek a signed cross-reference before accepting a different surname spelling or a name-only match.",
        prior=CON,old="conflicting_sources"),
    (498,12): row("Frank A Wesley Jr.","No dated earlier workplace was independently linked to this unnumbered junior filing.",
        "Find the signed middle name and generation marker; require a second wartime identifier before using a candidate."),
    (498,13): coded("Harry N Wessel Jr.","The concordant February 1943 intake gives student, not a named school. The indexed T/5 grade is military and does not corroborate a civilian institution.",
        "Find pre-service school and dates, and compare any same-name senior or junior records.",prior=F),
    (498,14): row("Arthur H West","The exact Army check missed. Three literal candidates and the clipped index note do not identify a profession or confirm a different field.",
        "Find the complete original field, full middle name and at least two corroborating markers.",status=ID),
    (498,15): coded("Carlin J West","The concordant April 1943 intake gives a machine-shop occupational category without a shop, firm or precise earlier job.",
        "Find a period employer record and a signed service chronology.",prior=F),
    (498,16): coded("David E West","The concordant March 1943 Army intake gives student without identifying a school. Six literal leads are not interchangeable.",
        "Require an enrollment record and an independent bridge before selecting a named school.",prior=F),
    (498,17): row("Edythe M West","No earlier work or dated wartime service was independently linked to this spelling and middle initial.",
        "Check the signed given and middle names and any recruitment questionnaire."),
    (498,18): row("Eleanor West","Same-name notices do not distinguish the unnumbered filing or supply two corroborators for earlier employment.",
        "Find signed full name, wartime placement and the prior work statement."),
    (498,19): row("Jane V West","No contemporary earlier workplace was independently linked. Historical civil namesakes with the same initialized name do not establish this person's career.",
        "Find signed full name and employer, with a placement marker from the OSS file."),
    (498,20): row("Joe R West","The padded field missed and two unlinked literal candidates do not establish earlier work. Joe/Joseph substitutions are search variants, not preferred names.",
        "Verify the signed name and full branch number before accepting a dated role.",status=ID),
    (498,21): row("Lee E West","The short field is outside the enlisted comparison. One literal lead provides no independent wartime linkage.",
        "Recover the signed name, branch and original duty chronology.",status=ID),
    (498,22): row("Marjorie West","One unlinked Army literal and later biographies cannot identify the unnumbered wartime filing. Do not project wartime work backward from a postwar role.",
        "Investigate the signed middle name, recruitment date and earlier work with independent corroboration.",status=ID),
    (498,23): row("Mary E West","One unlinked literal is outweighed by common-name ambiguity. No earlier job can be assigned without an independent identity bridge.",
        "Require two corroborators beyond the name and a dated prior-work statement.",status=ID),
    (498,24): coded("Max E West","The exact May 1942 Army card establishes earlier Army entry and records a police officer or public detective category. It does not name an agency. The similar baseball biography does not link to the matched card.",
        "Identify the police agency and signed service chronology before accepting a namesake or an immediate assignment.",prior=F),
    (498,25): row("Owen A West","No contemporary record tied the name and initial to an earlier employer or identified branch. Later-generation Owen West material is not evidence about this filing.",
        "Seek signed full name, prior work and dated first service in the original."),
}
RANKS = {(497,44):"Capt.",(497,46):"Capt.",(498,5):"WAC",(498,13):"T/5"}
PINS = {pos:("name_agrees",date,code,ENTRY) for pos,date,code in (
    ((497,41),"1943-12-14","006"),((497,42),"1943-04-19","839"),((497,43),"1943-10-09","736"),
    ((498,3),"1943-09-06","992"),((498,4),"1943-02-06","134"),((498,8),"1943-02-27","935"),
    ((498,9),"1944-10-23","039"),((498,13),"1943-02-23","992"),((498,15),"1943-04-03","878"),
    ((498,16),"1943-03-19","992"),((498,24),"1942-05-13","266"),
)}
LITERALS = {(497,r):1 for r in (41,42,43)} | {
    (498,r):n for r,n in ((3,1),(4,1),(5,1),(7,1),(8,1),(9,1),(13,1),(14,3),(15,1),
                         (16,6),(20,2),(21,1),(22,1),(23,1),(24,3))
}
NOTED = {(497,41),(498,14)}


def verify_private_fields(db, archive):
    rows = db.execute("""
        SELECT source_page,source_row_number,coalesce(notes_raw,''),last_name,first_name,middle_name_or_initial,
               suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? ORDER BY source_page,source_row_number
    """, (BOX,)).fetchall()
    notes = {(p,r):n for p,r,n,*_ in rows if n}
    if notes.keys() != NOTED or not all(re.fullmatch(r"ASN \d{3}",v) for v in notes.values()):
        raise ValueError("The shape or placement of the protected Box 827 notes changed.")
    verify_cohort(db,archive,box=BOX,location=LOC,
        printed={pos:PrintedRow(v[0],v[1],RANKS.get(pos,""),notes.get(pos,"")) for pos,v in ROWS.items()},
        pinned=PINS,literal=LITERALS,exact_misses=frozenset({(498,6),(498,11),(498,14)}),
        shared_misses=frozenset({(498,11)}),padded_misses=frozenset({(498,20)}),
        background_checks={(497,41):("33","12")})
    pos = 498,5
    _,_,_,*name,field = next(r for r in rows if r[:2]==pos)
    lead = scan_name_leads_bounded(archive,{pos:NameProbe(tuple(_tokens(" ".join(filter(None,name)))),field)})[pos]
    if len(lead.leads)!=1 or lead.saturated:
        raise ValueError("The Werntz name lead changed.")
    obs, = lead.leads
    if (historical_entry_date_for_review(obs.entry_code),obs.occupation_code,obs.card_layout)!=("1943-06-11","105",ENTRY):
        raise ValueError("The date or category on the unlinked Werntz card changed.")


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    verify_private_fields(db,archive)
    old = [load_old(n) for n in OLD]
    idx,army,tech,codes = official()
    docs = [
        dict(idx,key=P+"index",archival_identifier="RG 226, Entry A1-224, Box 827",
             locator="Printed p. 497 rows 41–46 and p. 498 rows 1–25; protected fields withheld."),
        dict(army,key=P+"army",locator="Scoped Box 827 Army comparisons; literal Werntz lead remains unlinked."),
        dict(tech,key=P+"tech",locator="Army card layout and limits of historical entry information."),
        dict(codes,key=P+"codes",locator="Historical occupational categories, not named employers or job end dates."),
        dict(source(P+"werble-fda","https://www.fda.gov/media/94859/download#page=8",
                    "FDA oral history interview with Wallace Werble","James Harvey Young",
                    "U.S. Food and Drug Administration / National Library of Medicine","1969-07-28",
                    "PDF images 8–11: 1939 correspondence and launch of the Washington trade newsletter.",A),
             archival_identifier="NLM OH 81, Box 10, Folder 12"),
        source(P+"janssen","https://www.fda.gov/media/81390/download#page=32",
               "FDA oral history interview with Wallace F. Janssen","James Harvey Young",
               "U.S. Food and Drug Administration","1984-01",
               "PDF images 32–36: International News Service, F-D-C Reports, production handoff and the recalled wartime Joint Chiefs assignment.",A),
        source(P+"werble-jr","https://www.washingtonpost.com/archive/local/2003/12/24/obituaries/5afb1ed8-0be4-49b5-a191-c83e9e743136/",
               "Obituaries: Wallace Werble Jr.",None,"The Washington Post","2003-12-24",
               "Werble Jr. entry distinguishes the 1939 founder from the subsequent generation.",C),
        source(P+"iranica","https://www.iranicaonline.org/articles/wertime-theodore/",
               "Wertime, Theodore","Roya Arab","Encyclopædia Iranica","2008-12-15",
               "Opening biographical paragraphs: 1939 Haverford graduation, undated later study, wartime OSS and later State Department work.",C),
        source(P+"price","https://tile.loc.gov/storage-services/master/gdc/gdcebookspublic/20/19/66/79/18/2019667918/2019667918.pdf#page=111",
               "Cold War Anthropology","David H. Price","Duke University Press / Library of Congress","2016",
               "PDF image 111; the full name Theodore Allen Wertime and wartime OSS service in China.",C),
        dict(prior_item(old,"sources","washington-post-wertime-b1008"),key=P+"wertime-obit"),
        source(P+"werntz-directory","https://www.akronlibrary.org/images/SpecCol/akroncitydir1941-2.pdf#page=417",
               "Akron city directory: Barberton section",None,"Akron-Summit County Public Library","1941",
               "PDF image 417; Doris M. Werntz entry, occupational title and Firestone. No address reproduced.",C),
        source(P+"max-ball","https://www.baseballinwartime.com/player_biographies/west_max.htm",
               "Baseball in Wartime: Max West","Gary Bedingfield","Baseball in Wartime",None,
               "Candidate context only; the player's career and wartime record do not independently link to the examined Army intake.",C),
    ]
    orgs = [existing_org(db,P+k,oid) for k,oid in (
        ("ins","c79c4406-efac-5b5b-b3b4-22bcd628e8d5"),
        ("haverford","d1b84d97-8da1-58a3-acbb-4cc7c80c9c39"),
        ("army-org","28a26f92-78af-5a1a-9c09-a843eb5975b4"),
        ("firestone","6f3db0ee-d09b-5600-8658-66e56b535f6b"),
    )]
    orgs.append(dict(key=P+"fdc",canonical_name="F-D-C Reports",historical_name="F-D-C Reports",
        aliases=["FDC Reports"],organization_type="trade-news publisher",sector="journalism_and_media",
        city="Washington",state_or_region="District of Columbia",country="United States",
        normalization_notes="Historical operation as named by Wallace Janssen. The Pink Sheet was a publication, not a separate employer. The corporate legal form at launch is unverified."))
    career = {
        (497,41): [
            result("fdc","F-D-C Reports","Founder and publisher","self_employment","high",A,
                "Founded in 1939; stepped back from day-to-day production for wartime Army service.",
                "strongly_date_bounded",
                "Werble founded and ran F-D-C Reports; Janssen took over daily production when Werble entered military service.",
                "The Army card dates entry to December 1943. The retrospective interview does not give a calendar date for the editorial handoff and does not imply that Werble sold the business.",
                ("werble-fda","janssen"),("werble-jr","army"),start="1939",last=True,
                location=("Washington","District of Columbia","United States")),
            result("ins","International News Service","News service work; exact position unspecified","employment","high",A,
                "Earlier work before founding F-D-C Reports in 1939.",EARLY,
                "Janssen recalls that Werble began his news career at International News Service before running the trade newsletter.",
                "The account identifies the named organization and sequence, not an exact start or end day or payroll title.",
                ("janssen",),("werble-fda",),field="named"),
        ],
        (498,9): [
            result("haverford","Haverford College","Undergraduate student","student","high",C,
                "Graduation in 1939; matriculation date not verified.",EARLY,
                "The Encyclopædia Iranica biography dates Wertime's Haverford graduation to 1939.",
                "The same biography reports later graduate study without precise dates. Do not label any university an employer or the last affiliation before OSS.",
                ("iranica",),("price",),end="1939",location=("Haverford","Pennsylvania","United States")),
        ],
        (498,24): [
            result("army-org","U.S. Army","Enlisted Army service","military_assignment","high",A,
                "Army entry on 1942-05-13, before OSS was established.",EARLY,
                "The concordant Army record dates Max E. West's entry to May 13, 1942.",
                "The Army record neither names the earlier police agency nor identifies his last station before OSS.",
                ("army",),("tech",),start="1942-05-13",location=(None,None,"United States")),
        ],
    }
    refs = {(497,41):("werble-fda","janssen","werble-jr"),(498,5):("werntz-directory",),
            (498,9):("iranica","price","wertime-obit"),(498,24):("max-ball",)}
    scope = set(PINS)|set(LITERALS)|{(498,6),(498,11)}
    batch = dict(bundle_version=P+"v1",reviewer="Before OSS: Box 827 review of wartime publishing, school and Army evidence",
                 sources=[dict(d,access_date=DATE) for d in docs],organizations=orgs,
                 affiliations=[],claims=[],person_updates=[],research_attempts=[])
    person_ids = {}
    for page in (497,498):
        cases = {r:(v[0],BOX,v[2],1,v[3],v[4],["Theodore Allen Wertime"] if (p,r)==(498,9) else None,
                    v[5],v[6],(("army","tech","codes") if (p,r) in scope else ())+refs.get((p,r),()),
                    career.get((p,r),[])) for (p,r),v in ROWS.items() if p==page}
        part = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=page,access_date=DATE)
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            person_ids[(page,r)] = u["person_id"]
            if cases[r][5] in {ARCHIVE,ID,"conflicting_sources"}:
                u["archival_review_priority"] = "high"
            a.update(query_variant_type="box827_documentary_review",
                query_text=f'"{cases[r][0]}": printed p. {page}, row {r}; archival, wartime role and earlier work; protected Army comparison where eligible.',
                rejection_reasons=ROWS[(page,r)][5],
                candidate_sources_rejected=int((page,r) in LITERALS and cases[r][5] in {ARCHIVE,ID} or (page,r)==(498,24)))
        for k in ("affiliations","claims","person_updates","research_attempts"):
            batch[k].extend(part[k])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,note,timing,primary,context=(),**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=note,match_notes=note,temporal_assessment=timing,**fields,
              sources=[dict(source_key=P+k) for k in primary]+
                      [dict(source_key=P+k,support_type="context_only") for k in context])

    categories = (
        (497,41,"wallace-werble-sr","author, editor, or reporter"),
        (497,42,"thomas-f-werkich","worker in manufacture of miscellaneous finished lumber products"),
        (497,43,"frank-w-werley","chauffeur or driver"),
        (498,3,"neale-l-werner","student"),(498,4,"joseph-wernersbach","shipping and receiving clerk"),
        (498,8,"sidney-s-wertheimer","routeman"),
        (498,9,"theodore-a-wertime","professional occupation, not elsewhere classified"),
        (498,13,"harry-n-wessel-jr","student"),
        (498,15,"carlin-j-west","machine-shop and related occupation, not elsewhere classified"),
        (498,16,"david-e-west","student"),(498,24,"max-e-west","police officer or public detective"),
    )
    for page,r,slug,category in categories:
        date = PINS[(page,r)][1]
        b = {497:1007,498:1008}[page]
        note = ROWS[(page,r)][5]
        timing = "The date is the Army observation, not a civilian employment end date or an individual OSS transfer."
        amend("affiliations",f"{slug}-army-occupation-row{r}-b{b}",end_date=None,date_precision=timing,
              pre_oss_temporal_basis=EARLY if (page,r)==(498,24) else OPEN,research_notes=note)
        revise(f"occupation-{slug}-row{r}-b{b}",f"The Army intake dated {date} reports the category {category}.",
               note,timing,("army","codes"),("tech",))
    amend("affiliations","doris-werntz-firestone-b1008",organization_key=P+"firestone",end_date=None,
          date_precision="Directory observation in 1941; dates of employment and OSS linkage unresolved.",
          research_notes=WERNTZ)
    revise("earlier-doris-werntz-firestone-b1008","If the probable identity is confirmed, the 1941 directory lists Doris M. Werntz as an accountant at Firestone.",
           WERNTZ,"Directory publication does not date a later departure or the last civilian role.",("werntz-directory",),("index","army"))
    revise("identity-doris-werntz-b1008","The person named in the 1941 Barberton directory remains a probable, not established, match.",
           WERNTZ,"The 1943 literal Army observation does not independently date or identify the OSS filing.",("index","werntz-directory"),("army",))
    revise("identity-theodore-wertime-b1008","The protected Army record and documented wartime OSS assignment identify Theodore Allen Wertime.",
           WERTIME,"Retrospective wartime service accounts do not give an OSS start date.",("index","army","iranica","price","wertime-obit"))
    revise("identity-roland-weschler-conflict-b1008","The two differently named printed personnel filings share a protected identifier, without an Army card that resolves the discrepancy.",
           WESCHLER,"Neither the conflict nor the search miss establishes any pre-OSS occupation.",("index",),("army",))
    batch["claims"].append(dict(key=P+"werble-identity",person_id=person_ids[(497,41)],claim_type="identity",
        claim_text="The indexed senior Wallace Werble agrees with the Army intake and the wartime publisher in the FDA oral histories.",
        evidence_paraphrase=WERBLE,identity_match_assessment=WERBLE,match_notes=WERBLE,
        temporal_assessment="The FDA accounts distinguish the 1939 startup and wartime editorial handoff without dating an OSS transfer.",
        source_quality=A,claim_confidence="high",publication_status="published",
        sources=[dict(source_key=P+k) for k in ("index","army","werble-fda","janssen","werble-jr")]))
    return EvidenceBundle.model_validate(batch)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-archive",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    cli.add_argument("--output",type=Path,default=OUT)
    args = cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(bundle.model_dump(exclude_unset=True,mode="json"),
                                      ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
