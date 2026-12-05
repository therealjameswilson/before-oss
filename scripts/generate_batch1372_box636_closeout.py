"""Recheck Box 636: 27 immutable filings, 26 person-level reviews."""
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

DATE, PAGE, BOX, LOC = "2026-12-05", 386, 636, "230/86/39/02"
P = "b1372-box636-"
OUT = ROOT / f"research/evidence-box636-closeout_batch-1372_{DATE}.json"
PRIOR = ROOT / "research/evidence-page386-reck-reed-review_batch-792_2026-10-14.json"
REVIEWER = "Before OSS: Box 636 documentary review"
H, U = "high_confidence", "unresolved"
EARLY, OPEN = "documented_prewar", "temporal_relation_uncertain"
REDFORD, EVERETT, EVERETT_SECOND, HUGH, REDOVIAN = 11, 13, 14, 15, 18
REDFORD_MATCH = "The original journal contents name Captain Ralph H. Redford, with the same distinctive name and officer status as the indexed major. The byline is not a personnel-file cross-reference."
REDFORD_TIME = "The September–October issue gives 1 October 1942 as its publication date, after OSS was created. The byline establishes a wartime rank, not a specific Army unit, the first OSS date, or that the article preceded that assignment."
HUGH_MATCH = "The 1952 Congressional Record gives the name Hugh Francis Redmond; the CIA log and Downey memoir describe a former paratrooper. The later profile matches that background, but its description of postwar recruitment does not independently establish when or whether the indexed OSS appointment began."
MARGOT_MATCH = "The obituary expands the middle initial to Ford and specifically reports OSS cartography. The original school and aviation files have not verified the exact wartime sequence."
MARGOT_TIME = "No recruitment date or independently verified sequence between OSS and the reported aviation service is established. Neither a prior aviation assignment nor a later transition is asserted."

CASES = {
    7:("Leonard J Redding","",H,TEMPORAL,("army","code-175"),
       "The exact April 1943 Army card gives a motor-vehicle mechanics and repair category, not a garage name. The separate Box 635 photograph note belongs to James J. Redding.",
       "Check the referenced record for a named repair employer and first wartime assignment."),
    8:("William J Redding","Cpl",U,ARCHIVE,(),
       "No identifying bridge connects this corporal to the Leonard or James Redding filings.",
       "Locate the signed identifier and prior employment declaration; keep all three Redding filings distinct."),
    10:("Maurice J Reddy","Sgt",H,TEMPORAL,("army","code-173"),
        "Exact February 1943 Army intake with a lithographers category; no printing house or hiring date is established.",
        "Find the employing lithographic shop or independently documented self-employment and first Army or OSS orders."),
    REDFORD:("Ralph H Redford","Maj",H,TEMPORAL,("journal",),REDFORD_MATCH+" "+REDFORD_TIME,
             "Seek the original captaincy, first Army posting and first COI or OSS orders before classifying a predecessor assignment."),
    12:("Jack M Redman","Pfc",U,ARCHIVE,(),
        "The extract fr note refers to an unspecified record. It is not proof of a transfer, a particular employer, or the identity of a namesake.",
        "Find the full cited extract and an independent identifier before using civilian or service records."),
    EVERETT:("Everett S Redmond","T-5",H,TEMPORAL,("army","code-304"),
             "Both printed rank spellings share one existing profile and match the same exact-name Army card. That card records June 1943 intake and a student category, but names no school. The clipped WWII ce note remains unexpanded.",
             "Compare both original filing sheets, find the school and first unit, and date the original OSS appointment."),
    EVERETT_SECOND:("Everett S Redmond","T/5",H,TEMPORAL,("army","code-304"),
                    "The companion filing retains its own rank spelling and note and contributes no second Army observation.",
                    "Review this page with the same person's first Box 636 filing."),
    HUGH:("Hugh F Redmond","Caf-5",H,TEMPORAL,("hugh","downey","ccc","cia","senate"),HUGH_MATCH,
          "Check the CCC enrollee series as digitized and seek nonmedical Army and OSS appointment orders. Distinguish wartime OSS from its postwar successors."),
    16:("Neil J Redmond","Cpl",H,TEMPORAL,("army","code-174"),
        "Exact November 1942 Army card in a broad machine-shop and related occupations group; it does not identify an employer or exact trade.",
        "Find the original named workplace and first Army and OSS assignments."),
    17:("Norris J Redmond","Sgt",H,TEMPORAL,("army","code-171"),
        "The exact Army hit records September 1942 intake and an office-machine category. The printed French note does not establish nationality, military branch or a prior employer.",
        "Find the original note, the named office and dated assignments before inferring a French connection."),
    REDOVIAN:("Martin Redovian","T-5",H,TEMPORAL,("army","code-173","greek","patent"),
              "The exact May 1943 intake gives a dairy-products-processing category. The dated-later patent and retrospective roster corroborate neither a pre-OSS employer nor a prewar garment job.",
              "Find the named dairy employer and dated Army or OSS orders; do not backdate the later patent."),
    19:("Randall C Redpath","",U,ARCHIVE,(),
        "No corroborated prior occupation follows from the record note, and Randall/Randolph variants are not merged.",
        "Identify the original referenced record, full name and locality before using contemporary directories."),
    20:("Lenore M Reece","Caf-6",U,ARCHIVE,(),
        "Reece and Reese spellings are search variants only. The civilian grade does not identify an agency or prior position.",
        "Find the signed appointment and another identifier before attributing an earlier employer."),
    21:("Benjamin W Reed","Sgt",H,TEMPORAL,("army","code-171"),
        "The exact April 1944 card gives a general office-clerk category. The clipped 1st Lt A notation does not date a commission or establish the earlier branch.",
        "Read the complete note, original rank changes and a dated civilian office record."),
    22:("Blanche Reed","Caf-3",U,ARCHIVE,(),
        "The common short name and civilian grade do not independently match a namesake or a previous employer.",
        "Read the signed application and corroborate two identifiers before using a namesake's work history."),
    23:("Catherine C Reed","Caf-7",U,ARCHIVE,(),
        "The middle initial does not distinguish similar wartime appointments by itself, and no named earlier employer was corroborated.",
        "Check the original appointment and locally corroborated civilian job."),
    24:("Dean E Reed","Caf-3",U,ARCHIVE,(),
        "The clipped Certificat note does not identify a degree, certification or earlier employer.",
        "Retrieve the original certificate, full name and civilian appointment."),
    25:("Howard A Reed","",U,ARCHIVE,(),
        "An unranked common-name filing does not independently identify candidates with military or civilian careers.",
        "Verify two additional identifiers from the original records and independently confirm employment."),
    26:("Martha S Reed","Caf-2",U,ARCHIVE,(),
        "The grade does not establish an office, occupation, or alternate surname.",
        "Find an original signed appointment and prior work declaration before assigning a namesake's work."),
    27:("Marvin J Reed","Pfc",H,TEMPORAL,("army","code-171"),
        "The exact December 1942 entry records a salespersons category, not a named company, product or military posting.",
        "Locate the civilian company or documented independent practice and the first OSS or COI order."),
    28:("Mary C Reed","Caf-7",U,ARCHIVE,(),
        "The Record note is not a job title, and the available matches do not independently establish this particular appointment.",
        "Retrieve the referenced record and corroborate any prior employer with a second identifier."),
    29:("Russell J Reed","Caf-5",U,ARCHIVE,(),
        "The clipped Extract fr note does not establish a previous agency or an identity bridge to a namesake.",
        "Locate the source extract, full appointment and signed prior employment record."),
    30:("Thomas S Reed","Caf-3",U,ARCHIVE,(),
        "A common name and civilian grade do not establish a firm, branch or occupation.",
        "Verify the full identity and use dated local records only after the original prior work statement."),
    31:("William Reeda Jr.","Maj",U,ARCHIVE,("reeda",),
        "The rendered row prints Reeda and Jr. The Franklin D. Roosevelt Library guide is not a signed military or employment record for this man. No Reed namesake is substituted.",
        "Find the original commission and full filed name. The clipped photograph note does not establish earlier work."),
    32:("Marvin B Reeder","Maj",U,ARCHIVE,("reeder-namesake",),
        "The newspaper result documents William H. Reeder, not this major. No independently matched earlier appointment or employer was established.",
        "Check original officer records for branch, exact name and earlier employment."),
    33:("Walter Reeder","Pfc",U,ARCHIVE,(),
        "Other Reeder careers are unassigned without a corroborated wartime identifier.",
        "Verify the person's signed service and prior employment papers."),
    34:("William F Reedy","T/Sgt",H,TEMPORAL,("army",),
        "The exact February 1943 Army match dates entry. This predates the verified use of the amended student code, so no student status is assigned from that number.",
        "Find the signed prior work or school declaration and early military orders."),
}
NOTES = {7:"Record",12:"extract fr",14:"WWII ce",17:"French",18:"Record",19:"Record",21:"1st Lt A",
         24:"Certificat",28:"Record",29:"Extract fr",31:"photogra"}
ARMY = {
    7:("1943-04-03","781","Mechanics and repairmen, motor vehicle",175),
    10:("1943-02-26","446","Lithographers",173),
    13:("1943-06-24","992","Students",304),
    14:("1943-06-24","992","Students",304),
    16:("1942-11-14","678","Machine shop and related occupations, not elsewhere classified",174),
    17:("1942-09-28","125","Office machine operators",171),
    18:("1943-05-11","806","Occupations in processing of dairy products",173),
    21:("1944-04-01","105","Clerks, general office",171),
    27:("1942-12-30","175","Salespersons",171),
    34:("1943-02-16","992",None,None),
}
OLD_N={r:5 for r in (21,*range(24,35))}


def verify_inputs(db,archive):
    rows=db.execute("""SELECT source_row_number,display_name,COALESCE(rank_raw,''),COALESCE(notes_raw,''),archive_location
                       FROM source_records WHERE source_page=? AND box_number=? ORDER BY 1""",(PAGE,BOX)).fetchall()
    if rows != [(r,v[0],v[1],NOTES.get(r,""),LOC) for r,v in CASES.items()]:
        raise ValueError("Recheck printed Box 636 names, notes and bounds.")
    neighbors=db.execute("SELECT box_number FROM source_records WHERE source_page=? AND source_row_number=9",(PAGE,)).fetchone()
    if neighbors!=(635,):
        raise ValueError("Recheck the Box 635 interruption.")
    matches={m["row"]:m for m in compare(db,archive,PAGE,PAGE,True,True)["rows"] if m["row"] in CASES}
    if set(matches)!=set(ARMY):
        raise ValueError("Recheck which Box 636 fields can be compared.")
    for r,m in matches.items():
        day,code,*_=ARMY[r]
        actual=[(a["name_alignment"],a["army_entry_date_code"],a["civilian_occupation_code"],
                 a["private_card_context"]["layout"]) for a in m["matches"]]
        if (m["comparison_basis"],m["shared_identifier"],actual)!=(
            "exact_eight_digit",False,[("name_agrees",datetime.fromisoformat(day).strftime("%d%m%y"),code,"enlistment")]
        ):
            raise ValueError(f"Recheck Army comparison at row {r}.")
    a,b=matches[EVERETT],matches[EVERETT_SECOND]
    if (a["person_id"]!=b["person_id"] or a["source_record_id"]==b["source_record_id"]
        or a["matches"][0]["record_ordinal"]!=b["matches"][0]["record_ordinal"]):
        raise ValueError("The two printed Everett filings must link to one person and one Army card.")
    count=db.execute("""SELECT COUNT(DISTINCT person_id) FROM source_records JOIN person_source_links USING (source_record_id)
                        WHERE source_page=? AND box_number=?""",(PAGE,BOX)).fetchone()[0]
    if count != len(CASES)-1:
        raise ValueError("Recheck the Box 636 person count.")


def roles(r):
    if r==HUGH:
        return [
            result("ccc","Civilian Conservation Corps","Work-relief enrollee","government_assignment","medium",C,
                   "Reported after high school and before Army service",EARLY,
                   "A later biographical account reports that Hugh Francis Redmond joined the Civilian Conservation Corps after high school.",
                   "This is a qualified public work-relief affiliation. No individual enrollee record, camp, dates or specific job was verified.",
                   ("hugh",),("ccc",)),
            result("army","U.S. Army","Wartime paratrooper","military_assignment","medium",B,
                   "Wartime Army service; precise dates and first OSS appointment unknown",OPEN,
                   "The CIA director's log and John T. Downey's recollection identify Redmond as a former wartime paratrooper.",
                   "The later accounts give different or incomplete rank and assignment details. The Army service is not treated as a dated immediate predecessor of the indexed civilian role.",
                   ("cia","downey"),("hugh","senate")),
        ]
    if r not in ARMY or r==EVERETT_SECOND:
        return []
    day,code,label,image=ARMY[r]
    values=[result("army","U.S. Army","Army enlistment (unit unknown)","military_assignment","medium",A,
                   "Exact match on recorded Army intake date",OPEN,f"The matched Army record dates entry to {day}.",
                   "Army intake does not establish the first unit or OSS entry. Both Everett rows use one card." if r==EVERETT else
                   "The card does not establish a unit, prior transfer or the first OSS date.",("army","tech"),start=day)]
    if label:
        values.append(result(None,None,label+" (Army civilian category)","student" if code=="992" else "unknown","medium",A,
                             "Civilian category recorded at Army intake",OPEN,
                             f"The matched Army record carries category {code}: {label}.",
                             "The code does not identify a named employer, school, dates of work or exact duties.",
                             ("army",f"code-{image}")))
    return values


def documents():
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,PAGE,7,BOX),locator="Printed p. 386, rows 7–8 and 10–34; Box 636; protected fields withheld"),
        dict(army,key=P+"army",locator="Box 636 exact-name protected-field matches; printed rows 13–14 share one observed Army card"),
        dict(tech,key=P+"tech",locator="Physical images 44–46; standard enlistment layout and civilian category"),
    ]
    for image in sorted({r[3] for r in ARMY.values() if r[3]}):
        docs.append(dict(codes,key=P+f"code-{image}",stable_url=codes["stable_url"]+f"#page={image}",locator=f"Physical codebook image {image}"))
    specs=[
        ("journal","https://cdsg.org/wp-content/uploads/2026/02/TOC-Coast-Artillery-Journal-AAJ-1922-1954.pdf#page=174",
         "Coast Artillery Journal, Volume 85, Number 5","United States Coast Artillery Association","Coast Artillery Association; Coast Defense Study Group scan",
         "1942-10-01","Physical image 174; September–October issue contents, article byline at printed p. 35, publication date at foot",C),
        ("hugh","https://www.irishcentral.com/roots/history/hugh-francis-redmond-cia-hero","Hugh Francis Redmond: Irish American CIA spy and hero",
         "CJ Clancy","IrishCentral","2023-11-25","Early-biography paragraphs on CCC and wartime Army; later chronology not adopted",C),
        ("downey","https://cup.columbia.edu/book/lost-in-the-cold-war/9780231199124/","Lost in the Cold War: The Story of Jack Downey, America's Longest-Held POW",
         "John T. Downey; edited by Thomas J. Christensen and Jack Downey","Columbia University Press","2022","Downey's prison recollection of Hugh Redmond, chapter on the prison group; airborne background, not an assignment record",B),
        ("ccc","https://www.archives.gov/st-louis/civilian-personnel/ccc-holdings-access",
         "Civilian Conservation Corps (CCC) Enrollee Records, Archival Holdings and Access","National Archives at St. Louis","National Archives",None,
         "Individual enrollee records and current access instructions; not an individual record for Redmond",A),
        ("greek","https://ossog.info/balkans/greek_08.html","Greek Group VIII",None,"Office of Strategic Services Operational Groups roster site",None,
         "Personnel list includes T/5 Martin Redovian; wartime identity context only",B),
        ("patent","https://patentimages.storage.googleapis.com/fa/c4/6d/c229a79a4ce71b/US4385572.pdf#page=1",
         "US4385572, United States patent","United States Patent and Trademark Office","United States Patent and Trademark Office","1983",
         "First image; named later inventor; discovery comparison only, not used to assign prewar work",A),
        ("reeda","https://www.fdrlibrary.org/documents/356632/390886/er_part1.pdf/91758fe2-94e1-49e7-96f5-b949eddec5b0#page=171",
         "Eleanor Roosevelt Papers, Part I: finding aid",None,"Franklin D. Roosevelt Presidential Library",None,
         "Physical image 171; correspondence index has the spelling Reeda but does not identify the subject's own work or Army service",A),
        ("reeder-namesake","https://newspaper.library.tamu.edu/lccn/sn84009780/1943-09-03/ed-1/seq-2/",
         "The Texas Aggie, September 3, 1943",None,"Texas A&M University Libraries","1943-09-03",
         "Image 2; William H. Reeder is not Marvin B. Reeder",C),
    ]
    docs.extend(source(P+k,*args) for k,*args in specs)
    prior=json.loads(PRIOR.read_text(encoding="utf-8"))
    for short,key in (("cia","cia-hugh-redmond-b792"),("senate","congress-hugh-redmond-b792"),("margot","legacy-margot-reck-b792")):
        docs.append(dict(next(d for d in prior["sources"] if d["key"]==key),key=P+short))
    return docs


def correct_earlier(db,b):
    old=json.loads(PRIOR.read_text(encoding="utf-8"))
    a=next(r for r in old["affiliations"] if r["key"]=="ralph-redford-coast-artillery-b792")
    b["organizations"].append(existing_org(db,a["organization_key"],ARMY_ID))
    b["affiliations"].append(dict(a,organization_name_as_found="U.S. Army",role_title="Captain (wartime journal byline)",
        date_precision="Rank in journal issue published 1 October 1942; unit and service dates unknown",
        pre_oss_temporal_basis=OPEN,research_notes=REDFORD_TIME))
    for c in old["claims"]:
        if c["key"]=="identity-margot-f-reck-b792":
            text="The obituary identifies Margot Ford Reck as an OSS cartographer; the published name matches the indexed name and middle initial."
            b["claims"].append(dict(c,claim_text=text,evidence_excerpt=None,evidence_paraphrase=text,temporal_assessment=MARGOT_TIME,
                identity_match_assessment=MARGOT_MATCH,match_notes=MARGOT_MATCH,
                sources=[dict(source_key=P+"margot"),dict(source_key=P+"index",support_type="context_only",
                    locator_override="Printed page 386 row 1, Box 635; index comparison only")]))
        elif c["key"] in ("identity-ralph-h-redford-b792","affiliation-ralph-h-redford-coast-artillery-b792"):
            text="The 1 October 1942 Coast Artillery Journal credits Captain Ralph H. Redford as a coauthor."
            b["claims"].append(dict(c,claim_text=text,evidence_excerpt=None,evidence_paraphrase=text,temporal_assessment=REDFORD_TIME,
                identity_match_assessment=REDFORD_MATCH,match_notes=REDFORD_TIME,
                sources=[dict(source_key=P+"journal"),dict(source_key=P+"index",support_type="context_only",
                    locator_override="Printed page 386 row 11, rank Major")]))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    verify_inputs(db,archive)
    orgs=[existing_org(db,P+"army",ARMY_ID),existing_org(db,P+"ccc","1ff0bd9b-094a-5700-abfc-ee495e8a8fd2")]
    cases={r:(name,BOX,ARCHIVE,OLD_N.get(r,3),identity,status,None,note,"Box 636: "+follow,refs,roles(r))
           for r,(name,_,identity,status,refs,note,follow) in CASES.items() if r!=EVERETT_SECOND}
    b=assemble(db,started,completed,documents(),orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for a in b["research_attempts"]:
        row=int(a["key"].rsplit("-",1)[1])
        name,_,_,_,refs,note,_=CASES[row]
        detail="; ".join(refs) if refs else "printed index and prior candidate assessment"
        target="rows 13–14" if row==EVERETT else f"row {row}"
        a.update(query_text=f'Box 636 documentary review, {target}: "{name}"; {detail}',
                 query_variant_type="box636_documentary_review",rejection_reasons=note,
                 candidate_sources_rejected=int(row in (8,HUGH,REDOVIAN,31,32)))
    for u in b["person_updates"]:
        u["archival_review_priority"],u["manual_review_required"]=db.execute(
            "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
    correct_earlier(db,b)
    for d in b["sources"]:
        d["access_date"]=DATE
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",required=True,type=Path)
    parser.add_argument("--army-zip",required=True,type=Path)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
