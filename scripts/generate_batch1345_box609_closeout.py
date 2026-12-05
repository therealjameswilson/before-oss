"""Audited Box 609 recheck; never borrow a neighboring filing's grade."""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, LOC = "2026-12-05", 609, "230/86/38/05"
P = "b1345-box609-"
OUT = ROOT / f"research/evidence-box609-closeout_batch-1345_{DATE}.json"
U, PR, H, X, AM = "unresolved", "probable", "high_confidence", "conflicting", "ambiguous"
ID, CON = "needs_identity_review", "conflicting_sources"
ENTRY, RES = "enlistment", "enlisted_reserve_corps"
EARLY, UNDATED = "documented_prewar", "temporal_relation_uncertain"
PLEVA, PLOWMAN, PLUNKETT, POE, POESCH = 37130, 37132, 37137, 37144, 37202

# Layout date code, interpreted date, civilian code and physical codebook image.
ARMY = {
    37129: ("230941","1941-09-23","137","Stenographers and typists",171,ENTRY),
    37134: ("091042","1942-10-09","427","Fabrication of textile products, not elsewhere classified",173,RES),
    PLUNKETT: ("190643","1943-06-19","949","Transportation occupations, not elsewhere classified",174,ENTRY),
    37138: ("140443","1943-04-14","878","Machine-shop and related occupations, not elsewhere classified",174,ENTRY),
    37139: ("290143","1943-01-29","050","Laboratory technicians and assistants",171,ENTRY),
    37140: ("201142","1942-11-20","992","Students",304,RES),
    37142: ("280842","1942-08-28","776","Inspectors, not elsewhere classified",175,RES),
    37201: ("210442","1942-04-21","306","General farmers",172,ENTRY),
    37203: ("030144","1944-01-03","103","Checkers (clerical category)",171,ENTRY),
    37204: ("090243","1943-02-09","639","Manufacture of miscellaneous finished lumber products, not elsewhere classified",173,ENTRY),
    37206: ("020342","1942-03-02","736","Chauffeurs or bus, taxi, truck, and tractor drivers",174,ENTRY),
    37209: ("270141","1941-01-27","105","General office clerks",171,ENTRY),
    37211: ("250343","1943-03-25","573","Crane, derrick, hoist, or shovel operators",175,ENTRY),
    37213: ("050842","1942-08-05","699","Manufacture of electrical machinery and accessories, not elsewhere classified",174,RES),
}
NO_HIT = {37127,37128,PLOWMAN,37135,37205,37210}
CONFLICT = {37131,37143,POE}
SHORT = {37128,PLOWMAN,37205,37210}
EARLY_ROWS = {37129,37201,37206,37209}

PROBES = [
    "\"William P Pleitz\" WWII \"Office of Strategic Services\" occupation",
    "\"Richard J Pleska\" OSS wartime Lieutenant before military",
    "\"Ralph A Plesko\" OSS 1940 prewar occupation",
    "\"Edward G Pleva\" \"Office of Strategic Services\" wartime geographer appointment before OSS",
    "\"Henry P Plourde\" OSS WWII occupation 1940",
    "\"Harry B Plowman\" WWII OSS 1940 Army occupation",
    "\"Anne E Plumb\" OSS wartime occupation 1940 CAF-3",
    "\"Vincent W Plumeri\" OSS military occupation prewar",
    "\"Nathan Plung\" OSS WWII military employer 1942",
    "\"Richard F Plunkett\" OSS WWII occupation before Army",
    "\"Stanley A Pobutkiewicz\" WWII OSS 1940 job",
    "\"Francis M Poche\" OSS WWII occupation prewar",
    "\"Peter G Pocock\" OSS WWII civilian 1940 employer",
    "\"Nicholas Podar\" OSS World War II 1940 occupation",
    "\"Robert G Podewils\" OSS wartime occupation before army",
    "\"Andy N Podolak\" OSS WWII 1940 job",
    "\"Charles M Poe\" OSS WWII Army prewar occupation",
    "\"Lois Poe\" OSS World War II 1940 civilian personnel",
    "\"Ophelia Poe\" Office of Strategic Services wartime before",
    "\"Theadfield L Poehl\" OSS WWII prewar employer",
    "\"Jessie Poesch\" OSS CAF-4 before wartime work",
    "\"Danny A Poggioli\" WWII OSS occupation 1940",
    "\"Stanley M Pogwist\" OSS WWII Army prewar civilian occupation",
    "\"Herbert O Pohl\" OSS WWII occupation before war",
    "\"George W Pohle\" OSS WWII civilian job 1940",
    "\"Joseph A Pohling\" OSS World War II early career",
    "\"William B Pohlman\" Office of Strategic Services WWII 1940 employer",
    "\"Cornelius Poillon\" OSS WWII 1940 before Army employment",
    "\"John D Poindexter\" OSS WWII civilian employment",
    "\"Maurice C Poissant\" OSS WWII occupation before wartime",
    "\"Edwin W Poitras\" OSS WWII 1940 civilian occupation",
    "\"John J Poklar\" OSS WWII pre-war occupation",
    "\"Julian Pokrwyka\" OSS 1943 OR Pokrywka prewar"
]

# Expected printed name, resulting identity and disposition, reviewed findings,
# case-specific archival follow-up, and contextual sources.
CASES = {
    37127: ("William P Pleitz",U,ARCHIVE,
            "The Army merged file has no exact hit. Local discharge indexes and Plietz spelling do not provide an identity bridge.",
            "Verify the original field and fuller name. A merged-file miss is not absence of service.",()),
    37128: ("Richard J Pleska",U,ARCHIVE,
            "The indexed second lieutenant's shortened field has no zero-padded auxiliary hit. The Plesko entries are not a match.",
            "Find the commission or signed original before naming a branch, unit, or employer.",()),
    37129: ("Ralph A Plesko",H,TEMPORAL,
            "Name and exact field agree with the 1941 Army card. The occupation category does not say whether he typed or took dictation, or for whom.",
            "Identify the first Army station, OSS transfer and a named clerical employer.",()),
    PLEVA: ("Edward G Pleva",PR,ID,
            "Western's Senate dates Edward Gustav Pleva's arrival as a geographer to 1938. Its calendar names him as faculty. Neither source establishes an OSS link for the unnumbered index row.",
            "Compare a signed appointment or identity with Western's personnel records before attributing the employer.",("pleva-senate","pleva-calendar")),
    37131: ("Henry P Plourde",X,CON,
            "The protected reference returns a substantially different Army name. Burial and Maine rosters do not resolve the conflict.",
            "Compare the original jacket and Army card before attributing either date or civilian code.",("army-data",)),
    PLOWMAN: ("Harry B Plowman",AM,ID,
            "Fort Worden's oral-history index gives a 1942 Army start for an exact-name officer. A later Congressional Record entry under that name has a different numeric reference from Box 609. The wartime identity remains unverified.",
            "Compare wartime and later appointments and the original OSS jacket before attributing the oral-history career.",("plowman-oral","plowman-senate")),
    37133: ("Anne E Plumb",U,ARCHIVE,
            "CAF-3 is documented, but exact and variant searches do not yield a signed appointment or previous employer. The modern writer is a namesake.",
            "Retrieve the civilian personnel form and fuller name before supporting an institutional link.",()),
    37134: ("Vincent W Plumeri",H,TEMPORAL,
            "Name and protected field agree with the reserve card. The textile category does not identify a mill; reserve entry does not establish activation.",
            "Find the company or union record, activation, first unit and OSS transfer date.",()),
    37135: ("Nathan Plung",PR,ID,
            "The prior 1945 report citation remains an identity lead. A modern artist is a namesake and the Army comparison has no hit.",
            "Locate the cited wartime report and original file for an appointment and occupational chronology.",()),
    PLUNKETT: ("Richard F Plunkett",H,TEMPORAL,
            "The separate Box 625 M/Sgt and Box 609 T/Sgt filings share the exact name and protected reference with the Army card. Their existing person link is supported; their grades and filing locations remain separate facts.",
            "Inspect both jackets to date the grades and discover the particular transportation employer. Do not infer promotion order.",("plunkett-625",)),
    37138: ("Stanley A Pobutkiewicz",H,TEMPORAL,
            "Name and protected field agree with the Army card. The machine-shop group is not an employer; a modern obituary does not establish this wartime job.",
            "Find the machining employer and dated OSS transfer.",()),
    37139: ("Francis M Poche",H,TEMPORAL,
            "The exact Army card gives a laboratory category without naming the lab or a specialty. Searches for Poche and Poché did not establish a workplace.",
            "Find the named laboratory, first Army posting and OSS appointment.",()),
    37140: ("Peter G Pocock",H,TEMPORAL,
            "The exact reserve card marks student. Neither the extract note nor public namesakes establish a school, activation, or employer.",
            "Find the parent extract, school, reserve activation and dated OSS assignment.",()),
    37141: ("Nicholas Podar",U,ARCHIVE,
            "Name variants without a matching wartime appointment or another contemporaneous identifier do not establish prior work.",
            "Find the original appointment and fuller name before assigning a workplace or nationality.",()),
    37142: ("Robert G Podewils",H,TEMPORAL,
            "The reserve card agrees on full indexed name and protected field. The inspector category gives no employer or industry.",
            "Find the inspection role, activation, and OSS chronology; do not attribute Milwaukee namesake records.",()),
    37143: ("Andy N Podolak",X,CON,
            "The matched numeric field returns a materially different Army name. Andy/Andrew is a search alternative, not identity evidence.",
            "Inspect the signed original and Army docket before resolving the conflict.",("army-data",)),
    POE: ("Charles M Poe",X,CON,
           "The field is also printed for Joe M. Charles in Box 119 and returns a materially different Army name. It does not resolve either identity.",
           "Compare both OSS jackets and signatures. Do not attribute the disputed Army date or civilian occupation.",("charles-119","army-data")),
    37145: ("Lois Poe",U,ARCHIVE,
            "The unnumbered Extract fr filing and exact-name searches do not identify an appointment, employer, or parent file.",
            "Recover the parent extract and corroborate the full name before connecting directory candidates.",()),
    37146: ("Ophelia Poe",U,ARCHIVE,
            "Civil and regional newspaper candidates do not link the unnumbered name to a wartime role; adjacent Poe entries do not support identity.",
            "Check the original OSS jacket and earlier institutional or personnel records.",()),
    37201: ("Theadfield L Poehl",H,TEMPORAL,
            "The protected field and unusual name support a pre-OSS Army date and general-farmer code. A 1942 county paper attests the name without naming a farm or documenting ownership.",
            "Identify the farm or employer and military-to-OSS sequence; do not infer self-employment.",("poehl-caldwell",)),
    POESCH: ("Jessie Poesch",PR,ID,
            "Two institutional memorials identify Jessie Jean Poesch and document her Antioch education without bridging the CAF-4 filing. The relief work was postwar and Tulane employment began in 1963.",
            "Compare the name and start date in the original OSS appointment with Antioch records before attributing education or work.",("poesch-aas","poesch-sah")),
    37203: ("Danny A Poggioli",H,TEMPORAL,
            "The Army card agrees on name and exact field. The checker code is clerical and does not prove a company or worksite.",
            "Find the worksite and date of the individual's OSS appointment.",()),
    37204: ("Stanley M Pogwist",H,TEMPORAL,
            "The exact Army card indicates finished lumber products, not a mill or company.",
            "Find the employer and first unit from period sources, then date the OSS assignment.",()),
    37205: ("Herbert O Pohl",U,ARCHIVE,
            "The short field has no defensible auxiliary hit. Wider search results do not verify the middle initial and wartime assignment together.",
            "Compare the signed appointment or personnel jacket before adopting a candidate.",()),
    37206: ("George W Pohle",H,TEMPORAL,
            "The exact card records Army entry before OSS and a combined driver code, not a vehicle or employer. Extract fr remains incomplete.",
            "Recover the parent extract, first unit and original employer.",()),
    37207: ("Joseph A Pohling",U,ARCHIVE,
            "Extract fr does not identify a parent record, and available name matches do not corroborate wartime or civilian work.",
            "Retrieve the original extract and parent folder before naming an affiliation.",()),
    37208: ("William B Pohlman",U,ARCHIVE,
            "The short field does not qualify for Army bulk comparison. Register and same-name candidates lack a full field or signed appointment.",
            "Find the signed commission or appointment and full identifier.",()),
    37209: ("Cornelius Poillon",H,TEMPORAL,
            "The Army card supports 1941 entry and an office-clerk category. The 1945 newspaper discovery concerns William; a modern obituary does not establish the wartime individual's work.",
            "Find the pre-service office and personal OSS date; do not assign family businesses.",()),
    37210: ("John D Poindexter",U,ARCHIVE,
            "The shortened field produces no auxiliary hit. Same-name war and civil records do not establish a second matching identifier.",
            "Read the original file for fuller name and dated personnel history.",()),
    37211: ("Maurice C Poissant",H,TEMPORAL,
            "The Army card matches name and field. The hoisting and excavation machinery group names no employer or equipment specificity; an athletics roster is not linked to the Army filing.",
            "Compare the Army, college, and employment records independently and establish the OSS chronology.",("poissant-bc",)),
    37212: ("Edwin W Poitras",U,ARCHIVE,
            "Name-only records and differing initials do not identify the unnumbered OSS filer.",
            "Obtain the original appointment and an independent institutional bridge before attributing any employer.",()),
    37213: ("John J Poklar",H,TEMPORAL,
            "An exact-name reserve card gives the electrical machinery and accessories group, not a specific company or activation. A modern obituary does not establish earlier work.",
            "Find the employer, activation, transfer date and individual OSS documents.",()),
    37215: ("Julian Pokrwyka",U,ARCHIVE,
            "The printed surname is Pokrwyka. Pokrywka candidates are search alternatives and do not establish an identity or affiliation.",
            "Inspect the original personnel file before adding any spelling variant or candidate history.",()),
}

FOLLOW = {
    PLEVA:'"Edward Gustav Pleva" archives OSS wartime Washington map Edward G Pleva Canadian 1945',
    PLOWMAN:'"Harry B. Plowman" site:fortwordenoralhistoryprogram.org OR site:archives.gov OR site:govinfo.gov OR site:army.mil',
    37135:'"Nathan Plung" "July 1945" OSS archives report',
    37201:'"Theadfield" "Poehl" farm farmer "Theadfield" Burleson 1940',
    POESCH:'"Jessie Poesch" "OSS" OR "strategic services" 1944 1945 1943',
    37211:'"Maurice C Poissant" army football 1942 1944 WWII "OSS"',
}


def check_scope(db, archive):
    rows=db.execute("SELECT source_page*100+source_row_number FROM source_records WHERE box_number=? ORDER BY 1",(BOX,)).fetchall()
    if [r for r, in rows]!=list(CASES) or len(PROBES)!=len(CASES):
        raise ValueError("Box membership or query list changed.")
    # Both rows must exist, with their individual recorded grade and box.
    pair=db.execute("""
        SELECT s.box_number, s.rank_raw, l.person_id,
               s.serial_number_normalized=(SELECT serial_number_normalized FROM source_records WHERE source_page=371 AND source_row_number=37)
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        WHERE s.source_page=371 AND s.source_row_number IN (36,37) ORDER BY s.source_row_number
    """).fetchall()
    if [(box,rank,same) for box,rank,_,same in pair]!=[(625,"M/Sgt",1),(609,"T/Sgt",1)] or pair[0][2]!=pair[1][2]:
        raise ValueError("Review the two linked Plunkett filings.")
    records={r["page"]*100+r["row"]:r for r in compare(db,archive,371,372,True,True)["rows"]
             if r["page"]*100+r["row"] in CASES}
    if set(records)!=set(ARMY)|NO_HIT|CONFLICT:
        raise ValueError("Army comparison set changed.")
    for r,item in records.items():
        basis="seven_digit_zero_padded_lead" if r in SHORT else "exact_eight_digit"
        if (item["comparison_basis"],item["shared_identifier"])!=(basis,r==POE):
            raise ValueError(f"Unexpected field comparison at {r}.")
        actual=[(h["name_alignment"],h["army_entry_date_code"],h["civilian_occupation_code"],h["private_card_context"]["layout"])
                for h in item["matches"]]
        if r in ARMY:
            code,_,occ,_,_,layout=ARMY[r]
            if actual!=[("name_agrees",code,occ,layout)]:
                raise ValueError(f"Unexpected Army entry at {r}.")
        elif r in CONFLICT:
            if [v[0] for v in actual]!=["name_conflict"]:
                raise ValueError(f"Recheck conflict at {r}.")
        elif actual:
            raise ValueError(f"Recheck previously missing Army record at {r}.")


def roles(r):
    if r not in ARMY:
        return []
    _,day,code,label,img,layout=ARMY[r]
    reserve=layout==RES
    prior=r in EARLY_ROWS
    title="Enlisted Reserve Corps entry" if reserve else "U.S. Army enlistment"
    timing=("Reserve entry does not establish activation." if reserve
            else "The date names neither a first unit nor the individual's OSS transfer.")
    return [
        result("army","U.S. Army",title,"military_assignment","high" if prior else "medium",A,"day",EARLY if prior else UNDATED,
               f"The linked Army record dates {title} to {day}.",timing,("army-data","tech"),start=day),
        result(None,None,label+" (Army civilian category)","student" if code=="992" else "unknown","medium",A,
               "unknown",EARLY if prior else UNDATED,f"The same entry gives civilian category {code}: {label}.",
               "The code does not name an employer, school, workplace or interval of activity.",("army-data",f"code-{img}"),("tech",)),
    ]


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes work.")
    db.execute("PRAGMA temp_store=MEMORY")
    check_scope(db,archive)
    idx,army,tech,codes=official()
    reviewer="Before OSS: Box 609 documentary review"
    output={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    probes=dict(zip(CASES,PROBES,strict=True))
    for page,first,last,skip in ((371,27,46,36),(372,1,15,14)):
        p=f"{P}{page}-"
        docs=[
            dict(index_doc(idx,p,page,first,BOX),locator=f"Printed p. {page} rows {first}–{last}, except row {skip}; protected fields withheld"),
            dict(army,key=p+"army-data",locator="Box 609 private field comparison; no service numbers transcribed"),
            dict(tech,key=p+"tech",locator="Army entry, reserve and civilian category fields"),
            *[dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                   locator=f"Occupation codebook PDF image {img}") for img in sorted({v[4] for r,v in ARMY.items() if r//100==page})],
        ]
        def doc(k,url,title,author,publisher,date,locator,quality):
            docs.append(source(p+k,url,title,author,publisher,date,locator,quality))
        if page==371:
            docs.append(dict(index_doc(idx,p,371,36,625),key=p+"plunkett-625",
                             locator="Printed p. 371 row 36; M/Sgt filing at Box 625, distinct from Box 609 row 37"))
            docs.append(dict(index_doc(idx,p,77,31,119),key=p+"charles-119",
                             locator="Printed p. 77 row 31; Box 119 Joe M. Charles filing, separate conflict"))
            doc("pleva-senate","https://www.uwo.ca/univsec/pdf/senate/minutes/2008/m0802sen.pdf#page=2",
                "Minutes of Senate, 15 February 2008","University of Western Ontario Senate","Western University","2008-02-15",
                "PDF image 2, S.08-25; 1938 appointment, identity lead only",B)
            doc("pleva-calendar","https://dasc.lib.uwo.ca/files/original/75ec06d9e5b3ca37b95e7f4c67f010f555c53cad.pdf#page=126",
                "University of Western Ontario Announcement, 1955–1956","University of Western Ontario","Western Libraries","1955",
                "Printed p. 123, Officers of Instruction; full name and 1938 entry",A)
            doc("plowman-oral","https://fortwordenoralhistoryprogram.org/wp-content/uploads/2012/01/comp-list-mil-dxtx-parks.pdf#page=71",
                "Fort Worden Oral History Program: Comprehensive List of Interviews",None,"Fort Worden Oral History Program",None,
                "Printed p. 71; 2004 interview entry for same-name Army officer; audio not inspected",B)
            doc("plowman-senate","https://www.govinfo.gov/content/pkg/GPO-CRECB-1954-pt8/pdf/GPO-CRECB-1954-pt8-9.pdf#page=79",
                "Congressional Record: Senate",None,"U.S. Government Printing Office","1954",
                "Printed p. 10815, PDF image 79; exact name with different number",A)
        else:
            doc("poehl-caldwell","https://texashistory.unt.edu/ark:/67531/metapth175526/m1/5/",
                "The Caldwell News and The Burleson County Ledger",None,"The Portal to Texas History","1942-10-30",
                "Printed p. 5; name attestation, no farm identified",C)
            doc("poesch-aas","https://www.americanantiquarian.org/annualreports/2011.pdf#page=40",
                "American Antiquarian Society Annual Report, In Memoriam",None,"American Antiquarian Society","2011",
                "Printed p. 38; Jessie Jean Poesch and Antioch degree year, no OSS connection",B)
            doc("poesch-sah","https://www.sah.org/wp-content/uploads/2025/08/2011-vol-55-no-3.pdf#page=12",
                "Dr. Jessie J. Poesch","Karen Kingsley","Society of Architectural Historians","2011",
                "Volume 55 no. 3, PDF image 12; postwar relief work, no OSS appointment",B)
            doc("poissant-bc","https://bceagles.com/sports/football/roster/maurice-c--poissant/22025",
                "Maurice C. Poissant football roster entry",None,"Boston College Athletics",None,
                "Exact-name roster entry with no established tie to the wartime Army card",B)
        cases={}
        for r,(name,identity,status,assess,action,context) in CASES.items():
            if r//100==page:
                if r in NO_HIT:
                    context += ("army-data",)
                if r in (37131,37143,POE):
                    old=CON
                else:
                    old=ARCHIVE
                cases[r%100]=(name,BOX,old,3 if r==37143 else 1,identity,status,None,assess,
                              f"Box {BOX}, {LOC}: {action}",context,roles(r))
        b=assemble(db,started,completed,docs,[existing_org(db,p+"army",ARMY_ID)],cases,page=page,prefix=p,reviewer=reviewer)
        for d in b["sources"]:
            d["access_date"]=DATE
        for a in b["research_attempts"]:
            r=page*100+int(a["key"].rsplit("-",1)[-1])
            a.update(query_variant_type="box609_documentary_review",research_notes=CASES[r][3],rejection_reasons=CASES[r][3],
                     query_text="; ".join([probes[r],*([FOLLOW[r]] if r in FOLLOW else [])]))
        for u in b["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        for key in output:
            output[key].extend(b[key])
    return dict(bundle_version=P+"v1",reviewer=reviewer,**output)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
