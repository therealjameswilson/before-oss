"""Recheck Box 605 and distinguish verified earlier companies, schools and military service."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import historical_entry_date
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, LOC, PAGE = "2026-12-03", 605, "230/86/38/05", 369
OUT = ROOT / f"research/evidence-box605-closeout_batch-1341_{DATE}.json"
PRIOR = ROOT / "research/evidence-page369-piday-pikanski-review_batch-757_2026-10-12.json"
ID, EMP, DONE, OCC_ONLY, CONFLICT = ("needs_identity_review","documented_prewar_employer_found",
    "completed","occupation_only_found","conflicting_sources")
U, AM, PR, H, YES, CF = "unresolved","ambiguous","probable","high_confidence","confirmed","conflicting"
PIER, HUBERT, PIERREL, ROBERT, PIETRO, PIETROWIAK = 6,13,16,19,22,23
PIETSCH_LEAD, PIETSCH, GUIDO, EDWARD, BERTRAND, ENIS, ADAM, ALBERT, PILERT, MAX = 24,25,26,28,29,31,32,33,34,35
M, X, E, R = "name_agrees","name_conflict","enlistment","enlisted_reserve_corps"
HOOVER = "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=46"
GUIDO_MEMO = "https://upload.wikimedia.org/wikipedia/commons/3/31/NDL9884139_Personnel%2C_IPS_part1.pdf#page=7"
PIETSCH_REGISTER = "https://www.archives.gov/files/foia/pdf/nprc-crg-part10-508.pdf#page=2"
HITS = {
    7:(M,"1943-03-05",E), 9:(M,"1942-02-10",E), HUBERT:(X,None,E),
    15:(M,"1942-09-25",E), 18:(M,"1943-10-28",E), ROBERT:(M,"1942-12-05",R),
    PIETRO:(M,"1942-10-26",E), PIETROWIAK:(M,"1942-09-01",R), 27:None,
    EDWARD:(X,None,E), BERTRAND:(M,"1942-09-04",R), ENIS:None, ADAM:(M,"1942-01-09",E),
    ALBERT:(M,"1942-09-21",E), PILERT:None, MAX:(M,"1942-09-29",E),
}
OCC = {7:("736","Chauffeurs and bus, taxi, truck or tractor drivers",174),
       15:("261","Guards and watchmen except crossing watchmen",172),
       18:("525","Carpenters",174),
       PIETRO:("138","Stock clerks",171),
       PIETROWIAK:("306","General farmers",172),
       BERTRAND:("165","Stock and bond sales workers",171),
       ADAM:("486","Blacksmiths, forgemen and hammermen",174),
       ALBERT:("760","Filling-station and parking-lot attendants",174),
       MAX:("137","Stenographers and typists",171)}

# Printed name and grade; prior workflow state; saved assessment and next action.
CASES = {
    PIER:("Kenneth M Pier","Lt. Cmdr",DONE,1,H,DONE,
          "Army historical work identifies the officer in the Navy Field Photographic Office before his July 1944 OSS Maritime Unit leadership. The evidence does not identify an earlier civilian photographic employer.",
          "Retain the established Navy predecessor; seek original appointment and a documented civilian employer.",("pier-navy",)),
    7:("Spiros D Pieratos","Pvt",ARCHIVE,1,H,TEMPORAL,
       "The exact Army record dates March 1943 entry and a driver category. Neither the driving occupation nor a commercial employer is identified more specifically; the Pierratos spelling is a discovery lead only.",
       "Find the wartime transfer and named employer.",()),
    8:("Christian J Pierce","CAF-3",ID,1,AM,ID,
       "The CAF-3 filing has no eligible Army field or independent marker linking a namesake to the early civilian office.",
       "Recover the signed identity and employing office.",()),
    9:("Donald S Pierce","Cpl",ARCHIVE,1,H,TEMPORAL,
       "An exact nonshared Army record gives February 1942 entry; the civilian field is not treated as a known occupation or employer.",
       "Recover his civilian work and dated individual orders.",()),
    10:("Frederick S Pierce","Capt",ID,1,AM,ID,
        "The name and a captain's rank do not distinguish same-name search results; a register or appointment with a corroborating identifier was not located.",
        "Locate original commissioning and OSS appointment records.",()),
    11:("George W Pierce","S/Sgt",ID,1,AM,ID,
        "The printed identifier uses spreadsheet-like notation and was not expanded. Later military or academic biographies under the same name do not identify the indexed staff sergeant.",
        "Check the personnel jacket for the unaltered field and earliest job.",()),
    12:("Guy R Pierce",None,ID,1,AM,ID,
        "Folder al is a truncated filing note, not a different employer or identity. Public military and directory candidates do not independently match this file.",
        "Recover the complete folder note and signed employment history.",()),
    HUBERT:("Hubert B Pierce","Pvt",ARCHIVE,1,H,ARCHIVE,
        "The existing identity assessment accepts the initial and protected-field agreement with an Army card whose surname appears damaged. This pass did not find a signed original that resolves the name discrepancy, so no service date or civilian code is promoted.",
        "Compare the personnel jacket and original Army card image before attributing a wartime unit or civilian group.",()),
    14:("W Ruth Pierce","CAF-3",ID,1,AM,ID,
        "The printed given-name cell is W and the middle-name cell is Ruth. Name-order searches did not establish a signed identity or a documented earlier employer.",
        "Verify the given-name structure on the original civilian application.",()),
    15:("Roger L Pierre",None,ARCHIVE,1,H,TEMPORAL,
        "The exact Army card dates September 1942 entry and records a civilian guard category. It does not name the employing institution or establish French service.",
        "Find the specific employer and first military posting.",()),
    PIERREL:("Gilbert Pierrel","Sous Lt",ARCHIVE,1,U,ARCHIVE,
        "The French-language rank is preserved. Published resistance namesakes carry a different given name or lack a row-specific identity link.",
        "Check Allied liaison, French military and personnel records for a signed identity and pre-OSS work.",()),
    17:("Esther Pierson",None,ID,1,AM,ID,
        "The cross-reference Also 331 remains literal; institution and directory candidates do not give an independent appointment connecting them to this filing.",
        "Compare original records in both indicated boxes and identify the earlier employment.",()),
    18:("Glen Pierson",None,ARCHIVE,1,H,TEMPORAL,
        "The exact Army card dates October 1943 entry and the carpentry category. Current and later namesakes cannot identify the employer or early duty.",
        "Find an apprenticeship, employer record or initial orders.",()),
    ROBERT:("Robert C Pierson","Pfc",DONE,1,H,DONE,
        "The exact reserve record and contemporary-life details in the family obituary support the existing Army predecessor and West Virginia University study. A reserve entry is not a duty date and does not replace those findings.",
        "Retain the two earlier findings; seek a signed transfer order and any civilian employment before service.",("pierson-obit",)),
    20:("Walter R Pierson",None,ARCHIVE,1,U,ARCHIVE,
        "Name and middle initial cannot select one contemporary namesake without an independent service, employment or filing reference.",
        "Find signed identity and civilian or military assignment history.",()),
    21:("Anna V Pietri","CAF-2",ARCHIVE,1,U,ARCHIVE,
        "The printed civilian grade does not identify an occupation or employing agency. Earlier and wartime directory results are not independently linked.",
        "Review original civilian appointment and work history.",()),
    PIETRO:("Emmanuel Pietromartire","T/5",ARCHIVE,1,H,TEMPORAL,
        "An exact protected-field Army match dates October 1942 entry and the stock clerk category. A regional historical account independently names him in wartime service but does not name a prior employer.",
        "Obtain the specific employer and initial Army-to-OSS orders.",("pietromartire-roster",)),
    PIETROWIAK:("Bernard M Pietrowiak",None,ARCHIVE,3,H,TEMPORAL,
        "The exact match records September 1942 reserve entry and general farming. Similar names in postwar lists and farm records do not prove his workplace, farm ownership or activation date.",
        "Identify the particular farm and obtain activation and OSS orders.",()),
    PIETSCH_LEAD:("William H Pietsch","Capt",ID,1,PR,ID,
        "This printed captain filing has no officer reference. The Army register matches the second, numbered filing. Both remain separate; the confirmed officer's history is not copied to this unnumbered record.",
        "Compare the unnumbered jacket directly with the confirmed numbered filing; do not infer duplication from the adjacent printing.",
        ("pietsch-register","pietsch-museum")),
    PIETSCH:("William H Pietsch","Capt",ID,1,YES,DONE,
        "The Army register agrees on the exact protected officer reference, name with Jr. suffix, and wartime captain grade. The CIA museum independently documents his OSS service under William H. Pietsch Jr.; a later appointment record gives Hiram. The unnumbered filing does not independently confirm a second link.",
        "Retain the verified West Point education and infantry commission; locate his individual transfer order and compare the adjacent unnumbered jacket.",
        ("pietsch-register","pietsch-museum","pietsch-name")),
    GUIDO:("Guido Pignatelli",None,ARCHIVE,1,YES,EMP,
        "A signed first-person career statement and its 1946 official cover memorandum identify Guido Pignatelli. The statement explicitly identifies his OSS employment in 1943–44, names and dates two earlier employers, and distinguishes later work.",
        "Find the final civilian position immediately before the 1943 OSS assignment. Confirm dates for the separately mentioned Harris Upham role and obtain the exact Florence education records.",
        ("guido-memo","guido-ndl","florence-law")),
    27:("Joseph W Pignatelli",None,ID,1,AM,ID,
        "The padded Army comparison is empty. Guido's personnel memorandum and other Pignatelli biographies do not establish the separate Joseph W. identity.",
        "Recover the signed application and actual prior employment.",()),
    EDWARD:("Edward J Pikanski","M/Sgt",CONFLICT,1,CF,CONFLICT,
        "The matched Army name uses Piekanski, as does the separate Box 604 record on the same protected field. This is a competing identification, not evidence that the Box 605 record is the earlier Army card's person.",
        "Compare the signed original records from both boxes before resolving the identity or displaying prior employment.",
        ("piekanski-other",)),
    BERTRAND:("Bertrand F Pike","S/Sgt",ARCHIVE,1,H,TEMPORAL,
        "An exact Army comparison records reserve entry and a securities-sales category. A same-name early town history reports wartime Marine service. It is not used to assign a second branch or an employer.",
        "Compare original Army and Marine records; find the actual brokerage or other employer and verify activation and transfer.",("pike-history",)),
    30:("Emily G Pike",None,ID,1,AM,ID,
        "A 1962 campaign document identifies a later exact-name campaign manager. It does not tie the candidate to wartime OSS identity or establish a pre-OSS employer.",
        "Obtain the signed wartime appointment and an independently documented earlier employer.",("emily-archive",)),
    ENIS:("Enis H Pike","1st Lt",ARCHIVE,1,H,ARCHIVE,
        "The same uncommon name appears in a WWII Army veteran's obituary. The source reports jobs in his later career and does not establish a prior unit or pre-OSS employer.",
        "Find original commissioning and early service records. Do not project the later jobs backward.",("enis-obit",)),
    ADAM:("Adam E Pikul","S/Sgt",ARCHIVE,3,H,TEMPORAL,
        "The exact Army record dates January 1942 entry and a broad blacksmithing and forging group. It does not name a shop or military post.",
        "Find employer or apprenticeship records and the first assignment.",()),
    ALBERT:("Albert L Pilaroscia",None,ARCHIVE,1,H,TEMPORAL,
        "The exact Army record dates September 1942 entry and the filling-station and parking-lot category. Neither identifies a specific employer, petroleum company, or exact duties. The Rochester degree record is postwar.",
        "Find the named business, civilian dates and first military post.",("pilaroscia-rochester",)),
    PILERT:("Edward Pilert","1st Lt",ID,1,YES,OCC_ONLY,
        "A wartime personnel report identifies Edward J. Pilert Jr. by the index's exact protected officer reference and first lieutenant grade. It describes civilian food brokerage, Army entry, Camp Lee commissioning and a later OSS assignment.",
        "Identify the canned-food broker's employer or independent firm, and the Quartermaster posting after Camp Lee and before OSS.",
        ("pilert-personnel",)),
    MAX:("Max Pilger",None,ARCHIVE,1,H,TEMPORAL,
        "An exact Army match records September 1942 entry and a stenographer and typist category. An obituary of a same-name WWII veteran names Monarch Electrical Supply without pre-service dates.",
        "Find the typed or stenographic work employer and date his ownership before attributing Monarch to the pre-OSS period.",
        ("pilger-obit",)),
}


def validate(db, archive):
    expected={r:(d[1],{12:"Folder al",17:"Also 331"}.get(r),LOC) for r,d in CASES.items()}
    original={r:tuple(fields) for r,*fields in db.execute(
        "SELECT source_row_number,rank_raw,notes_raw,archive_location FROM source_records WHERE box_number=? AND source_page=?",(BOX,PAGE))}
    if expected!=original or len(CASES)!=30:
        raise ValueError("Recheck Box 605 routing, grades and original printed rows.")
    comparisons={x["row"]:x for x in compare(db,archive,PAGE,PAGE,True,True)["rows"] if x["row"] in CASES}
    if comparisons.keys()!=HITS.keys():
        raise ValueError("Unexpected Army comparison scope.")
    for r,x in comparisons.items():
        matches=x["matches"]
        outcome=[(c["name_alignment"],historical_entry_date(c["army_entry_date_code"]) if c["name_alignment"]==M else None,
                  c["private_card_context"]["layout"]) for c in matches]
        basis="seven_digit_zero_padded_lead" if r in {27,ENIS,PILERT} else "exact_eight_digit"
        if outcome!=([HITS[r]] if HITS[r] else []) or x["shared_identifier"]!=(r==EDWARD) or x["comparison_basis"]!=basis:
            raise ValueError(f"Recheck Army comparison for p. {PAGE}, r. {r}.")
        if r in OCC and matches[0]["civilian_occupation_code"]!=OCC[r][0]:
            raise ValueError(f"Recheck occupation for p. {PAGE}, r. {r}.")
    pairs=db.execute("""SELECT s.source_row_number,l.person_id,(s.serial_number_normalized IS NOT NULL)
          FROM source_records s JOIN person_source_links l USING(source_record_id)
          WHERE s.source_page=? AND s.source_row_number IN (3,24,25,28)
          ORDER BY s.source_row_number""",(PAGE,)).fetchall()
    if len(pairs)!=4 or len({row[1] for row in pairs})!=4 or [row[2] for row in pairs]!=[1,0,1,1]:
        raise ValueError("Recheck the separate Pietsch and Piekanski/Pikanski filings.")


def roles(r):
    if r==GUIDO:
        return [
            result("hoe","R. Hoe and Company","Secretary","employment","confirmed",A,
                "1923–1925 in the retrospective career statement","documented_prewar",
                "Pignatelli’s career statement says he worked as a secretary at R. Hoe and Company from 1923 through 1925.",
                "The statement explicitly identifies later employment by OSS. This does not establish that R. Hoe was his final civilian employer.",
                ("guido-memo",),("guido-ndl",),start="1923",end="1925",field="named"),
            result("murphy","G. M. P. Murphy and Company","Brokerage customer representative","employment","confirmed",A,
                "1935–1937 in the retrospective career statement","documented_prewar",
                "Pignatelli’s career statement dates his customer representative work at G. M. P. Murphy and Company to 1935–1937.",
                "Neither the dated Murphy work nor the separately mentioned but undated Harris Upham work establishes his exact last civilian employer.",
                ("guido-memo",),("guido-ndl",),start="1935",end="1937",field="named"),
            result(None,None,"Real-estate work","unknown","high",A,
                "1925–1929 in the retrospective career statement","documented_prewar",
                "Pignatelli reported doing some work in real estate between 1925 and 1929.",
                "No employing firm, company ownership or precise role is named.",
                ("guido-memo",),start="1925",end="1929"),
            result("palermo","University of Palermo","Law study (reported)","student","medium",A,
                "Reported prior to his 1922 arrival in the United States; attendance dates unknown","documented_prewar",
                "Pignatelli’s career statement describes law study in Florence and Palermo before he moved to the United States.",
                "This is participant-reported study, not an independently documented degree or employer. The exact Florence institution is not assigned.",
                ("guido-memo",),("palermo-history","florence-law"),location=("Palermo",None,"Italy")),
        ]
    if r==PILERT:
        return [
            result(None,None,"Canned-food broker","unknown","confirmed",A,
                "Civilian period before January 1942 Army entry; work dates unknown","documented_prewar",
                "The wartime personnel report identifies civilian canned-food brokerage before Army entry in January 1942.",
                "The source names neither an employer nor an independent firm; it documents an occupation, not the employment arrangement.",
                ("pilert-personnel",)),
            result("army","U.S. Army","Enlisted soldier","military_assignment","confirmed",A,
                "January 1942 entry; August 1943 OSS assignment stated separately","documented_prewar",
                "The personnel report places Pilert’s Army entry in January 1942 and his OSS assignment in August 1943.",
                "This describes documented earlier Army service without identifying the immediate pre-OSS unit.",
                ("pilert-personnel",),start="1942-01"),
            result("qmc","Quartermaster Corps Officer Candidate School, Camp Lee","Officer candidate and commissioned graduate","military_assignment","confirmed",A,
                "Commissioned through the school in December 1942; enrolment date unknown","documented_prewar",
                "The wartime personnel report identifies the Quartermaster officer candidate school at Camp Lee as Pilert’s route to his December 1942 commission.",
                "The training was before OSS duty; the record does not date an intervening Quartermaster posting.",
                ("pilert-personnel",),end="1942-12",location=(None,"Virginia","United States")),
        ]
    if r==PIETSCH:
        return [
            result("westpoint","U.S. Military Academy at West Point","Cadet and graduate","student","confirmed",A,
                "August 1939 cadet entry; January 1943 graduation supported by Army register and obituary","documented_prewar",
                "The official Army register records Pietsch’s 1939 cadet entry and 1943 United States Military Academy degree.",
                "The registry identifies the numbered filing, not the unnumbered neighbor. Being a cadet does not establish civilian employment.",
                ("pietsch-register",),("pietsch-museum",),start="1939-08",end="1943",
                location=("West Point","New York","United States")),
            result("army","U.S. Army Infantry","Infantry officer","military_assignment","confirmed",A,
                "Active duty from January 1943; appointment in February with rank effective in January","documented_prewar",
                "The Army register dates Pietsch’s start of active duty in January 1943 and his infantry commission, before the documented wartime OSS assignment.",
                "The date records his officer status and branch but not his first unit or the last unit immediately before OSS.",
                ("pietsch-register",),("pietsch-museum",),start="1943-01"),
        ]
    if r not in HITS or not HITS[r] or r in {HUBERT,ROBERT,EDWARD}:
        return []
    _,day,layout=HITS[r]
    title="Enlisted Reserve Corps entry" if layout==R else "U.S. Army enlistment"
    claims=[result("army","U.S. Army",title,"military_assignment","medium",A,
        f"Recorded {day}; first actual posting and transfer unknown","temporal_relation_uncertain",
        f"The matched Army card dates {title} to {day}.",
        "Reserve entry does not establish activation or the first duty." if layout==R else "The entry does not date the individual transfer to OSS.",
        ("army-data","tech"),("timeline",),start=day)]
    if r in OCC:
        code,label,image=OCC[r]
        claims.append(result(None,None,label+" (Army civilian category)","unknown","medium",A,
            f"Civilian group recorded {day}; employment dates not known","temporal_relation_uncertain",
            f"The matched Army card gives civilian category {code}: {label.lower()}.",
            "The category does not establish a named employer or individual job chronology.",
            ("army-data",f"code-{image}"),("tech",)))
    return claims


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion must follow review start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    idx,army,tech,codes=official()
    previous={s["key"]:s for s in json.loads(PRIOR.read_text(encoding="utf-8"))["sources"]}
    p="b1341-p369-"
    docs=[
        dict(index_doc(idx,p,PAGE,6,BOX),locator="Printed p. 369, rows 6–35; protected values not transcribed"),
        dict(index_doc(idx,p,PAGE,3,604),key=p+"piekanski-other"),
        dict(army,key=p+"army-data",locator="Comparison of named Army cards and printed reference fields; no protected values transcribed"),
        dict(tech,key=p+"tech",locator="Wartime Army entry and reserve record layouts"),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
               "Establishment and dissolution of OSS",A),
        *[dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
               locator=f"Army civilian occupational classification, PDF image {im}")
          for im in sorted({v[2] for v in OCC.values()})],
        dict(previous["arsof-maritime-b757"],key=p+"pier-navy"),
        dict(previous["pierson-obituary-b757"],key=p+"pierson-obit"),
        source(p+"pietsch-register",PIETSCH_REGISTER,"Official Army Register: Active List","War Department",
               "National Archives, National Personnel Records Center",None,
               "Printed p. 887, PDF image 2; cadet, degree, infantry commission and ranks; protected field withheld",A),
        dict(previous["cia-pietsch-b757"],key=p+"pietsch-museum"),
        source(p+"pietsch-name","https://www.congress.gov/81/crecb/1949/01/17/GPO-CRECB-1949-pt1-7.pdf#page=105",
               "Congressional Record: Army appointments","United States Congress","Government Printing Office","1949",
               "PDF image 105; postwar appointment corroborates full name, not early employment; protected field withheld",A),
        source(p+"pilert-personnel",HOOVER,"Wartime OSS personnel report: Edward J. Pilert Jr. entry",None,
               "Hoover Institution Library & Archives, Preston Goodfellow papers",None,
               "PDF image 46, section IX; civilian occupation, entry, Camp Lee commission and OSS dates; protected field withheld",A),
        source(p+"guido-memo",GUIDO_MEMO,"Memorandum in re Guido Pignatelli","Guido Pignatelli",
               "National Diet Library, Japan / SCAP International Prosecution Section records","1946-02-03",
               "PDF image 7; earlier employment and reported law study; official cover record in preceding images",A),
        dict(source(p+"guido-ndl","https://dl.ndl.go.jp/pid/9884139","Personnel, IPS, part 1",None,
                    "National Diet Library Digital Collections",None,"Collection identifier for the 1946 personnel statement",A),
             archival_identifier="NDL persistent identifier 9884139"),
        source(p+"florence-law","https://www.giurisprudenza.unifi.it/upload/sub/guida200607.pdf#page=7",
               "Guida della Facoltà di Giurisprudenza","Università degli Studi di Firenze",
               "University of Florence, Faculty of Law","2006",
               "PDF image 7; the faculty of law was organized in 1924; Florence institution before this not assigned",B),
        source(p+"palermo-history","https://www.unipa.it/ateneo/Storia-dellAteneo/","Storia dell’Ateneo",None,
               "Università degli Studi di Palermo",None,"Historical institution and law education context, not evidence of attendance",B),
        source(p+"pietromartire-roster","https://anpiginolombardiversilia.it/wp-content/uploads/2024/02/il-settore-apuoversiliese-della-Linea-Gotica.pdf#page=8",
               "Il settore apuoversiliese della Linea Gotica",None,"ANPI Gino Lombardi Versilia (digital copy)",None,
               "PDF image 8; wartime personnel list, used as identity corroboration only",C),
        source(p+"pike-history","https://ldsgenealogy.com/ME/books/Biographies-of-Dover-Foxcroft-part-11.htm",
               "Biographies of Dover-Foxcroft: Pike entry",None,"Local biographical history, digitized text",None,
               "Pike entry; describes wartime Marine service, not the Army record's identity or pre-OSS employer",C),
        source(p+"emily-archive","https://www.nixonlibrary.gov/sites/default/files/virtuallibrary/documents/whsfreturned/WHSF_Box_63/WHSF63-23.pdf#page=48",
               "White House Special Files: Box 63, Folder 23",None,"Richard Nixon Presidential Library and Museum",None,
               "PDF image 48; 1962 campaign context, not wartime identity or work",A),
        source(p+"enis-obit","https://www.raderfh.com/obituaries/enis-pike/obituary","Enis H. Pike obituary",None,
               "Rader Funeral Home","2017","WWII Army service and later career; no pre-OSS employer",C),
        source(p+"pilaroscia-rochester","https://www.lib.rochester.edu/IN/RBSCP/University-History/ATTACHMENTS/Commencement/1951.pdf#page=18",
               "University of Rochester commencement program","University of Rochester","University of Rochester Libraries",
               "1951","PDF image 18; postwar degree entry, not pre-OSS education or work",B),
        source(p+"pilger-obit","https://njjewishnews.timesofisrael.com/max-pilger/","Max Pilger obituary",None,
               "New Jersey Jewish News","2017-04-06","WWII Army service and ownership with no pre-service dates",C),
    ]
    orgs=[existing_org(db,p+k,v) for k,v in (
        ("army",ARMY_ID),("westpoint","371712c6-2b6f-592d-a8cc-0346c042d2ff"),
        ("qmc","66963819-ea87-5a6c-9410-638d7d46882c"))]
    for k,n,kind,sector,country,note in (
        ("hoe","R. Hoe and Company","company","business_and_industry","United States",
         "Historical employer name as reported in the personnel statement; do not substitute a modern successor."),
        ("murphy","G. M. P. Murphy and Company","brokerage","finance_and_banking","United States",
         "Firm name as reported in the dated 1935–1937 entry; distinct from Harris Upham and Company."),
        ("palermo","University of Palermo","university","academia_and_research","Italy",
         "Reported law study; not an employer. The statement's reference to Florence is not used to merge the institutions."),
    ):
        orgs.append(dict(key=p+k,canonical_name=n,historical_name=n,organization_type=kind,sector=sector,
                         country=country,normalization_notes=note))
    cases={}
    for r,(name,_,old,n,identity,status,match,follow,context) in CASES.items():
        variants={PIETSCH:["William Hiram Pietsch Jr."],PILERT:["Edward J. Pilert Jr."]}.get(r)
        cases[r]=(name,BOX,old,n,identity,status,variants,match,f"Box {BOX}, {LOC}: {follow}",
                  context+(("army-data",) if r in HITS else ()),roles(r))
    result_bundle=assemble(db,started,completed,docs,orgs,cases,page=PAGE,prefix=p,reviewer="Before OSS: Box 605 documentary review")
    result_bundle["bundle_version"]="b1341-box605-closeout-v1"
    for d in result_bundle["sources"]:
        d["access_date"]=DATE
    for attempt in result_bundle["research_attempts"]:
        r=int(attempt["key"].rsplit("-",1)[-1])
        name,_,_,_,_,_,match,_,_=CASES[r]
        attempt.update(query_variant_type="box605_documentary_review",research_notes=match,rejection_reasons=match,
                       query_text=f"{name}: review the printed row, applicable Army fields, the earliest affiliation, and independent identity evidence.")
    for update in result_bundle["person_updates"]:
        update["archival_review_priority"]=db.execute(
            "SELECT archival_review_priority FROM person_entities WHERE person_id=?",(update["person_id"],)).fetchone()[0]
    return result_bundle


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        payload=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(payload)
    OUT.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
