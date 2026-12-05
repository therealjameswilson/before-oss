"""Box 607 evidence: preserve the distinctions between dated roles and OSS transfers."""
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

DATE, PAGE, BOX, LOC = "2026-12-05", 370, 607, "230/86/38/05"
P = "b1343-box607-"
OUT = ROOT / f"research/evidence-box607-closeout_batch-1343_{DATE}.json"
ID, OCC, CONFLICT = "needs_identity_review", "occupation_only_found", "conflicting_sources"
U, AM, PR, H, F, CX = "unresolved", "ambiguous", "probable", "high_confidence", "confirmed", "conflicting"
PITIGLIANI, PISSIER, PITZ = 31, 28, 44
ARMY = {
    27: ("070743","1943-07-07","775","Drilling in mineral extraction or construction",175),
    40: ("170543","1943-05-17","703","Aircraft-building occupations, not elsewhere classified",174),
    41: ("100943","1943-09-10","137","Stenographers and typists",171),
}
CERTIFIED = "documented_prewar"
UNCERTAIN = "temporal_relation_uncertain"

# Each tuple identifies the frozen filing and both the actual search and
# the reason for the decision. Search alternatives do not become name variants.
CASES = {
    27: ("Giovanni Pische",ARCHIVE,H,TEMPORAL,'"Giovanni Pische" OSS Sardegna',
         "The protected field and name agree with the U.S. Army card. The Sardinian sports profile instead describes Italian air service; no evidence bridges the two records.",
         "Check for the first U.S. Army unit and a civilian drill-work employer; do not assign the Italian biographical history.",("pische-museum",)),
    28: ("Andre R Pissier",ARCHIVE,H,TEMPORAL,'"Andre Pissier" OSS war "Pissier" "S/Lt"; "André René Pissier" resistance GR 16 P 480372 profession employé',
         "The French national archives cross-link two Resistance files for André Robert Pissier. Full name, the indexed R initial, French classification, and a published OSS roster trail agree; the finding aids do not establish entry dates.",
         "Inspect the French and U.S. jackets for a confirmed branch, appointment, and earlier civilian work.",("pissier-administrative","pissier-individual","pissier-roster")),
    29: ("Aldo Pistono",ARCHIVE,PR,ID,'"Aldo Pistono" OSS 1940 captain biography; "Aldo Pistono" "Pistono Aldo" resistance militare 1944 OSS',
         "An Italian internees' association lists an Aldo Pistono of Ivrea without grade or OSS service. An Argentine jeweler and modern racing namesakes are not corroborators.",
         "Compare the signed captain's file with the Italian internment lead; do not adopt the candidate's military status.",("pistono-anei",)),
    30: ("James Piteri",OCC,F,OCC,'"James Piteri" "OSS" prewar engineer occupation; "Piteri" "James" Watertown "salesman" 1940 1941 Massachusetts',
         "The OSS board's row agrees with the index by grade and protected officer reference, and calls Piteri a civilian salesman. Both the preceding Hearst newspapers role and the nearby engineer commissioning belong to other officers. The obituary places his beverage business after Army retirement.",
         "Retain the verified Army-to-OSS sequence and occupation. Find a period sales employer through directory, payroll or personnel evidence.",("piteri-board","piteri-obit")),
    31: ("Fausto R Pitigliani",ARCHIVE,H,TEMPORAL,'"Fausto Pitigliani" wartime early economist employer British Italy; "Fausto Pitigliani" "Survey of Foreign Experts" "National Refugee Service" archives Roster 1943',
         "The unusual full name and R initial agree with Sapienza personnel file 5642. Its chronology identifies the directorship; the British index annotation and individual's OSS appointment date are not explained.",
         "Seek the Survey appointment or payroll and the dated OSS record before asserting employer, immediacy or nationality.",("pitigliani-chronology","pitigliani-cv","pitigliani-book")),
    32: ("June M Pitkanen",ARCHIVE,U,ARCHIVE,'"June Pitkanen" OSS 1940 employment; "JUNE PITKANEN" World War 1943 1944 1945 prewar',
         "Finnish surname indexes and results for men with the surname do not identify June M. Pitkanen or a wartime post.",
         "Find full given names and an appointment or address-free employment record in the original jacket.",()),
    33: ("Emily J Pitkin",ARCHIVE,U,ARCHIVE,'"Emily J Pitkin" WWII "Office of Strategic Services"; "Emily Pitkin" "Emily J" 1939 1940 1942',
         "Genealogy and obituary leads contain no independently corroborated OSS affiliation for this indexed name.",
         "Confirm fuller identity and any maiden or married variant before using a personnel directory.",()),
    34: ("Theodore B Pitman",ARCHIVE,U,ARCHIVE,'"Theodore B Pitman" major OSS biography 1940; "Theodore B. Pitman" army officer OR infantry OR engineer OR captain OR major "Pitman"',
         "Searches for Army officers with the exact name and initial did not yield an inspectable protected-field match. Initials in rosters are insufficient.",
         "Locate the commission and personnel jacket before assuming branch, unit, or earlier work.",()),
    35: ("Orleans A Pitre",ID,AM,ID,'"Orleans A Pitre" OSS military Louisiana major biography; "Orleans Pitre" collection oral history "Pitre" "Army" Cut Off 1940',
         "A Louisiana oral-history lead and other same-name records do not supply the index's middle initial, matching officer reference, or a documented OSS link.",
         "Compare the original officer file to the oral history and remove same-name candidates that fail protected checks.",()),
    36: ("Frances M Pittard",ARCHIVE,U,ARCHIVE,'"Frances M Pittard" WWII OSS 1940 occupation; "Frances M. Pittard" 1944 1942 office civil service',
         "The page confirms the literal truncated note Extract fr. Directory searching did not establish an exact indexed identity or reveal what was extracted.",
         "Retrieve the original extract and its parent file to document assignment and occupation.",()),
    37: ("Murcil M Pittard",ARCHIVE,PR,ID,'"Murcil M Pittard" OSS 1940 wartime work; "Pittard, Murcil Monroe" Wake Forest occupation 1940',
         "Wake Forest's 1924–25 bulletin supports the existing qualified student candidate but has no officer number or documented connection to the captain's 1940s filing.",
         "Check commissioning and fuller identity before promoting the college link or assigning an employer.",("pittard-bulletin",)),
    38: ("Ernest M Pittaro",ARCHIVE,U,ARCHIVE,'"Ernest M Pittaro" OSS CAF occupation 1941; "Ernest Pittaro" company 1940 OR 1941 OR 1939',
         "A 1956 trade report names Ernest B. Pittaro, not Ernest M. Pittaro. It is also too late to explain the CAF-9 entry or a pre-OSS position.",
         "Check the index grade against personnel and civil-service appointment records, without assigning the advertising namesake.",("pittaro-trade",)),
    39: ("Felicetta Pittaro",ARCHIVE,PR,ID,'"Felicetta Pittaro" OSS prewar employment; "Felicetta Pittaro" 1933 1940 1941 Brooklyn employer Hunter staff',
         "The Hunter College program names a B.A. candidate in 1933, not an employee. No corroborating document links the candidate to the wartime filing.",
         "Check the personnel file against an alumna record and dated wartime appointments.",("pittaro-hunter",)),
    40: ("Frank S Pittillo",ARCHIVE,H,TEMPORAL,'"Frank S Pittillo" OSS French 1944 1940; "Frank S. Pittillo" "Pittillo" WWII 1943 occupation North Carolina',
         "The U.S. Army card agrees on the protected field, full first name, and initial. The index note French does not cancel that evidence or by itself establish nationality.",
         "Check the first assignment, the reason for the note, and an aircraft-building employer; a postwar directory is not prewar proof.",()),
    41: ("Lawrence R Pitts",ARCHIVE,H,TEMPORAL,'"Lawrence R Pitts" "OSS" WWII occupation; "Lawrence R. Pitts" stenographer 1940 1942',
         "The Army card agrees on name, initial, and protected field. It supplies a civilian category, not a firm, precise occupation dates or the Army-to-OSS sequence.",
         "Find an independently verified employer and dated military assignment before classifying his last prewar role.",()),
    42: ("Lillian M Pitts",ARCHIVE,U,ARCHIVE,'"Lillian M Pitts" "OSS" WWII 1940; "Lillian M Pitts" WAC 1943 1944 Army clerk overseas',
         "Indexed T/1 and exact-name searches are not enough to identify a particular person or assign a branch, occupation or employer.",
         "Read the original grade and personnel history. Do not use women with a different middle initial or strand of service.",()),
    43: ("Robert F Pitts",CONFLICT,CX,CONFLICT,'"Robert F Pitts" "OSS" WWII 1940 occupation; "Robert F. Pitts" OSS corporal OR Ty5 1944 military',
         "The official merged Army file returns a substantially different full name for the protected field. No Army date or occupation from that card is assigned to Pitts.",
         "Inspect the physical jacket and the enlisted reference before accepting any namesake or resolving the conflict.",()),
    44: ("Otto G Pitz",ARCHIVE,F,TEMPORAL,'"Otto G Pitz" OSS Army Corps of Engineers prewar 1940; "Otto G. Pitz" "OSS" before military intelligence assignment 1942 1943 1944',
         "The Official Army Register agrees with the entire protected officer reference and name, and the Senate confirmation supplies Godfrey and Coast Artillery Corps. A 1940 transfer order does not establish when it was executed.",
         "Recover the OSS assignment date and officer station records; preserve the difference between an order and service at the receiving post.",("pitz-register","pitz-senate","pitz-orders","pitz-battalion")),
}


def checked_army(db, archive):
    row_set = db.execute("SELECT source_row_number FROM source_records WHERE source_page=? AND box_number=? ORDER BY 1",
                         (PAGE,BOX)).fetchall()
    if [row for row, in row_set] != list(range(27,45)):
        raise ValueError("Box 607 page membership changed.")
    diagnostic = compare(db,archive,PAGE,PAGE,True,True)
    by_row = {r["row"]: r for r in diagnostic["rows"] if r["row"] in CASES}
    if set(by_row) != {27,30,40,41,43}:
        raise ValueError("Unexpected protected field comparison set.")
    if by_row[30]["matches"] or any(r["shared_identifier"] for r in by_row.values()):
        raise ValueError("Recheck the comparison set for Piteri and shared references.")
    if [x["name_alignment"] for x in by_row[43]["matches"]] != ["name_conflict"]:
        raise ValueError("Recheck the Pitts conflict.")
    for row,(raw,_,code,_,_) in ARMY.items():
        hits = by_row[row]["matches"]
        actual = [(h["name_alignment"],h["army_entry_date_code"],h["civilian_occupation_code"],
                   h["private_card_context"]["layout"]) for h in hits]
        if actual != [("name_agrees",raw,code,"enlistment")]:
            raise ValueError(f"Recheck Army fields on row {row}.")


def roles(row):
    if row in ARMY:
        _,day,code,description,img = ARMY[row]
        return [
            result("army","U.S. Army","U.S. Army enlistment","military_assignment","medium",A,
                   "day",UNCERTAIN,f"The matching Army card records entry on {day}.",
                   "The date does not identify a unit or its relation to the individual OSS assignment.",
                   ("army-data","tech"),start=day),
            result(None,None,description+" (Army civilian category)","unknown","medium",A,
                   "unknown",UNCERTAIN,f"The linked Army entry gives civilian category {code}: {description}.",
                   "The code names neither an employer nor a specific civilian employment interval.",
                   ("army-data",f"code-{img}"),("tech",)),
        ]
    if row == PISSIER:
        return [result("resistance","French Resistance","Resistance affiliation","professional_affiliation","medium",A,
                       "unknown",UNCERTAIN,"The Service historique de la Défense indexes an individual Resistance dossier and a cross-linked administrative file for André Robert Pissier.",
                       "The span of the papers is not a term of service and does not establish the first affiliation or an employer.",
                       ("pissier-individual","pissier-administrative"),("pissier-roster",))]
    if row == PITIGLIANI:
        return [result("survey","Survey of Foreign Experts","Director, Economic Projects Office","professional_affiliation","medium",B,
                       "year",UNCERTAIN,"Sapienza's archival chronology lists Pitigliani as director of the Survey of Foreign Experts' economic projects office in New York in 1942–45.",
                       "The beginning of his individual OSS work is unknown. These dates may overlap it; the chronology does not specify paymaster or payroll status.",
                       ("pitigliani-chronology",),("pitigliani-cv",),start="1942",end="1945",
                       location=("New York","New York","United States"))]
    if row == PITZ:
        return [
            result("coast","Coast Artillery Corps","Enlisted service, 63rd Company","military_assignment","confirmed",A,
                   "day",CERTIFIED,"The 1944 Official Army Register documents Pitz's enlisted service with the 63rd Company from September 1908 to September 1911.",
                   "This predates the OSS; it is not an immediate assignment.",("pitz-register",),start="1908-09-07",end="1911-09-06"),
            result("coast","Coast Artillery Corps","Transfer to Coast Artillery Corps","military_assignment","confirmed",A,
                   "day",CERTIFIED,"The 1944 Official Army Register records Pitz's transfer to the Coast Artillery Corps on July 1, 1920.",
                   "Branch transfer long before the OSS; no immediate predecessor or end date inferred.",("pitz-register",),("pitz-senate",),start="1920-07-01"),
            result("coast","1st Battalion, 66th Coast Artillery Regiment","Battalion commander","military_assignment","high",B,
                   "day",CERTIFIED,"The U.S. Army order of battle names Pitz as 1st Battalion commander beginning February 10, 1940.",
                   "The order of battle and September station orders do not establish a reliable end date or next posting. The dated appointment precedes the OSS.",
                   ("pitz-battalion",),("pitz-register","pitz-orders"),start="1940-02-10",
                   location=(None,"Puerto Rico","United States")),
        ]
    return []


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes the start.")
    db.execute("PRAGMA temp_store=MEMORY")
    checked_army(db,archive)
    idx, army, tech, codes = official()
    docs = [
        dict(index_doc(idx,P,PAGE,27,BOX),locator="Printed p. 370, rows 27–44; protected fields withheld"),
        dict(army,key=P+"army-data",locator="Private Box 607 name and field comparison; no full fields in the bundle"),
        dict(tech,key=P+"tech",locator="Layout and Army entry-date and civilian occupational field meanings"),
        *[dict(codes,key=P+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
               locator=f"Army civilian occupational groups, PDF image {img}") for img in (171,174,175)],
    ]
    earlier = {d["key"]:d for batch in (760,761) for path in (ROOT/"research").glob(f"*batch-{batch}_2026-10-12.json")
               for d in json.loads(path.read_text(encoding="utf-8"))["sources"]}
    for key,old in (("pitigliani-cv","sapienza-pitigliani-curriculum-b760"),("pitigliani-book","pitigliani-book-b760"),
                    ("pittard-bulletin","wake-forest-bulletin-b761"),("pittaro-hunter","hunter-commencement-b761"),
                    ("pitz-senate","govinfo-pitz-b761")):
        docs.append(dict(earlier[old],key=P+key))
    def doc(k,url,title,author,publisher,date,locator,quality,identifier=None):
        docs.append(dict(source(P+k,url,title,author,publisher,date,locator,quality),archival_identifier=identifier))
    doc("pische-museum","https://www.museodellosportsardo.it/pische.html",
        "Giovanni Pische",None,"Museo dello Sport Sardo",None,"Biography; Italian air service, not a verified identity match",B)
    doc("pissier-administrative","https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_P.pdf#page=477",
        "Dossiers administratifs de résistantes et résistants: P","Service historique de la Défense","Service historique de la Défense / Musée de la Résistance en ligne",
        None,"PDF image 477; André Robert Pissier; inventory only",A,"GR 16 P 480372")
    doc("pissier-individual","https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/137b.pdf#page=170",
        "Archives de la France combattante: Dossiers individuels des agents des réseaux","Jérôme Blondet et al.","Service historique de la Défense / Musée de la Résistance en ligne",
        "2015","PDF image 170; cross-reference to administrative file; dates are file dates",A,"GR 28 P 4 170 - 58")
    doc("pissier-roster","https://polejeanmoulin.com/resources/infiltrations_en_france.pdf#page=111",
        "Historique 2ieme GM – Infiltrations en France",None,"Pôle Jean Moulin","2017","PDF image 111; OSS name and French file reference, corroborative compilation",C)
    doc("pistono-anei","https://www.anei.it/wp-content/uploads/2026/01/10-n.3-apr-set14.pdf#page=54","Ricordiamoli",
        None,"Associazione Nazionale Ex Internati","2014","No. 3, PDF image 54; names a same-name candidate of Ivrea",B)
    doc("piteri-board","https://digitalcollections.hoover.org/internal/media/dispatcher/331570/full#page=3","Proceedings of an OSS board examining personnel in Corsica",
        "Office of Strategic Services","Hoover Institution Library & Archives",None,"PDF image 3, item III only; an adjacent officer's employer is not Piteri's",A,"HIA-GOODFELLOW-4-A-9-6-2")
    doc("piteri-obit","https://www.elliottmortuary.com/obituaries/james-piteri","James R. Piteri obituary",None,
        "Elliott Mortuary","2006-07-19","Career and wartime-service paragraphs; named business was post-retirement",C)
    doc("pitigliani-chronology","https://1938-sapienza-leggirazziali.it/Sito/p_dettaglio.php?id=3923","Fausto Romano Pitigliani",
        "Archivio Storico dell'Università di Roma La Sapienza","Sapienza Università di Roma",None,"Chronology entries 1927–29 and 1942–45; university file 5642",B)
    doc("pittaro-trade","https://www.worldradiohistory.com/Archive-TV-Digest/50s/Television-Digest-1956-06.pdf#page=58",
        "Television Digest",None,"Television Digest","1956-06","PDF image 58; a postwar different-initial candidate",C)
    doc("pitz-register","https://www.archives.gov/files/foia/pdf/nprc-crg-part6-508.pdf#page=147",
        "Official Army Register, 1944","Adjutant General's Office","U.S. War Department / National Archives","1944",
        "Printed p. 738, PDF image 147; named entry, private officer reference and dated branch history",A)
    doc("pitz-orders","https://ufdcimages.uflib.ufl.edu/AA/00/09/74/26/01555/1940091201.pdf#page=8",
        "Puerto Rico World Journal: Military Orders",None,"University of Florida Digital Collections","1940-09-12",
        "Printed p. 8, Special Orders No. 209; reporting on an order, not a return of execution",C)
    doc("pitz-battalion","https://www.armyupress.army.mil/Portals/7/combat-studies-institute/csi-books/OrderofBattle2.pdf#page=556",
        "U.S. Army Order of Battle, 1919–1941, Volume 2","Steven E. Clay",
        "Combat Studies Institute Press", "2010","PDF image 556; 66th Coast Artillery Regiment, 1st Battalion commander",B)
    orgs = [
        existing_org(db,P+"army",ARMY_ID),
        existing_org(db,P+"resistance","bfd3056a-78bb-5827-a68a-c0fd2144b1db"),
        existing_org(db,P+"coast","991cf5cd-e4da-5c68-8028-f4f57adb2086"),
        dict(key=P+"survey",canonical_name="Survey of Foreign Experts",historical_name="Survey of Foreign Experts",
             organization_type="research project",sector="academia_and_research",city="New York",state_or_region="New York",
             country="United States",normalization_notes="Keep distinct from the publisher of the 1943 roster; ownership and payroll are not established."),
    ]
    cases = {}
    for r,(name,old,identity,status,_,match,follow,context) in CASES.items():
        variants = {PISSIER:["André Robert Pissier"],PITZ:["Otto Godfrey Pitz"]}.get(r)
        cases[r]=(name,BOX,old,1,identity,status,variants,match,f"Box {BOX}, {LOC}: {follow}",
                  context+(("army-data",) if r in ARMY or r==43 else ()),roles(r))
    b=assemble(db,started,completed,docs,orgs,cases,page=PAGE,prefix=P,reviewer="Before OSS: Box 607 documentary review")
    for d in b["sources"]:
        d["access_date"]=DATE
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        a.update(query_variant_type="box607_documentary_review",query_text=CASES[r][4],rejection_reasons=CASES[r][5])
    for u in b["person_updates"]:
        u["archival_review_priority"]=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()[0]
    return b


if __name__ == "__main__":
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
