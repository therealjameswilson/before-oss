"""Replay the documentary recheck of the 34 Box 577 filings on printed page 352."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, historical_entry_date,
)
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, HQ, IDENTITY, OLD, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1298_box562_recheck import RESERVE_ID
from scripts.generate_batch1312_box576_recheck import WAC

DATE, P, PAGE, BOX, LOC = "2026-12-03", "b1313-p352-", 352, 577, "230/86/38/01"
OUT = ROOT / f"research/evidence-box577-recheck_batch-1313_{DATE}.json"
CS, VERIFIED, HIGH, U = "conflicting_sources", "verified_employer_found", "high_confidence", "unresolved"
MARINE = "https://www.usmcu.edu/Portals/218/Always%20Faithful_web.pdf#page=211"
SYRACUSE = "https://library.syracuse.edu/digital/guides/o/osborne_fam.htm"
FSJ = "https://afsa.org/sites/default/files/fsj-1933-04-april_0.pdf#page=16"
CENTRAL_NY = "https://www.tcpl.org/sites/default/files/content/archive/Central_Vol_2_p689to750.pdf#page=8"
ORSER = "https://texashistory.unt.edu/ark:/67531/metapth639081/m1/112/"

# Printed name, grade, original status, reviewed identity/status, assessment, archive action, extra sources.
CASES = {
    9: ("Betsy S Orr","P-2",ARCHIVE,U,ARCHIVE,
        "Neither the printed P-2 grade nor the name establishes a named employer or signed wartime identity; there is no literal Army match.",
        "Read signed civilian appointment and former-work statements.",()),
    10: ("Harold R Orr","M/Sgt",OLD,HIGH,TEMPORAL,
         "The exact nonshared reference supports the fuller form Harold R. Orr Jr. The Army record indicates Enlisted Reserve Corps entry and a general office clerk category; the truncated 'see also' names no second file.",
         "Check the cross-reference, active-duty orders, first OSS date and employer.",()),
    11: ("Paul E Orr","Pvt",CS,"conflicting",CS,
         "The protected field returns a different given name and surname. Four initial-compatible records do not explain that conflict.",
         "Verify the signed reference and identity before using a card's date or civilian category.",()),
    12: ("R D Orr","Capt",ARCHIVE,U,ARCHIVE,
         "The padded short-field comparison has no hit. Initials alone and the printed grade do not justify expanding either initial.",
         "Locate signed full name and branch in the commission or assignment papers.",()),
    13: ("Regenia A Orr","Caf-2",ARCHIVE,U,ARCHIVE,
         "The 'aka Edw' note is clipped. No literal Army card or evidence justifies expanding the note or adopting a different surname.",
         "Read the original alias and civilian appointment documents.",()),
    14: ("Theresa A Orroch","Sgt",CS,"conflicting",CS,
         "The shared protected field cannot resolve the different surname, middle initial and grade between this entry and Corporal Theresa Orocchi. The 1943 Blackland roster names Orocchi, not Orroch; no WAC posting is transferred.",
         "Compare the signed Box 576 and Box 577 records and WAC transfer orders.",("wac","orocchi")),
    15: ("Emma L Orschiedt",None,ARCHIVE,U,ARCHIVE,
         "No literal Army record or corroborated variant links a dated civilian role to this filing.",
         "Check the signed surname, earlier work and first OSS date.",()),
    16: ("William E Orser","Pvt",ARCHIVE,U,ARCHIVE,
         "No exact Army match; both literal Army entries carry different middle initials. The inspected Twelfth Armored Division scrapbook does not corroborate the indexed name and grade.",
         "Read the signed military reference and preceding orders before attributing any unit or workplace.",("scrapbook",)),
    17: ("Livio M Orsi","Pfc",ARCHIVE,U,ARCHIVE,
         "Neither the exact Army field nor the literal-name band identifies an Army card for this filing. The printed grade does not establish a branch, nationality or occupation.",
         "Obtain signed full name, branch and earliest orders.",()),
    18: ("Lucien J Orsoni",None,ARCHIVE,U,ARCHIVE,
         "No exact or literal Army hit; no independent link supports attaching a French-language namesake or occupation to this filing.",
         "Check the signed language, identity and dated employer or unit.",()),
    19: ("Robert L Ort","T-3",OLD,HIGH,TEMPORAL,
         "The exact nonshared match identifies an October 1942 Enlisted Reserve Corps entry and the combined musician or teacher of music category. It does not select between those occupations.",
         "Use signed work history and active-duty orders to determine the role, employer and OSS sequence.",()),
    20: ("Roman X Ortega",None,ARCHIVE,U,ARCHIVE,
         "The literal Army band contains only a differing middle initial. The printed X does not independently identify the namesake or a civilian role.",
         "Verify the full signed name, country or service and work dates.",()),
    21: ("Teresa L Ortega",None,ARCHIVE,U,ARCHIVE,
         "No literal Army candidate or independent evidence connects a namesake to the indexed middle initial and OSS service.",
         "Read the signed identity and any earlier employment or Allied appointment.",()),
    22: ("Leo J Ortego",None,CS,"conflicting",CS,
         "The protected field reaches a different name despite one literal initial-compatible name card elsewhere. Neither resolves the conflict.",
         "Compare the signed reference and date before selecting a candidate or importing any Army metadata.",()),
    23: ("Theodore P Orth","Cpl",OLD,HIGH,TEMPORAL,
         "The exact nonshared card gives April 1943 Army enlistment and a broad foreman category; the category names no industry, employer or exact title.",
         "Use dated employer history and first assignment orders to identify the role and chronology.",()),
    24: ("Gilbert Ortiz","RM 3/c",ARCHIVE,"ambiguous",IDENTITY,
         "The padded Army search is empty; twelve literal cards cannot identify this naval-grade entry. No radioman employer or prior unit is inferred.",
         "Check Navy muster rolls against the signed reference and first duty orders.",()),
    25: ("Peter J Ortiz","Maj",VERIFIED,HIGH,VERIFIED,
         "Marine Corps institutional history names Peter Julien Ortiz and identifies a 1942 posting to Company D, 1st Battalion, 23d Marines before its discussion of the OSS loan request. The unit adds detail without replacing the broad Marine Corps transition.",
         "Use original orders to date the unit posting and loan; establish any actual civilian employment between services.",("marine",)),
    26: ("John G Ortlepp",None,ARCHIVE,"ambiguous",IDENTITY,
         "The padded field has no hit. The lone literal initial-compatible Army card does not justify a match or a specific rank.",
         "Check the signed reference, grade and earlier employer or unit.",()),
    28: ("Robert J Orwin","Capt",ARCHIVE,"ambiguous",IDENTITY,
         "The adjacent Robert Orwin is a first lieutenant in Box 578. 'possibly' has no printed completion in this row and the padded short field has no hit; the two records remain separate.",
         "Pull both boxes; compare full names, dates and commissions before reconsidering the relationship.",("other-orwin",)),
    29: ("Takashi G Osaki",None,ARCHIVE,U,ARCHIVE,
         "No literal Army band or firm bridge links the indexed G initial to the Oregon lumber-work namesake. That candidate's civilian employer is not assigned to this filing.",
         "Check the signed middle name or transliteration and first OSS appointment.",()),
    30: ("Birginia Osborn","Caf-4",ARCHIVE,U,ARCHIVE,
         "The page reads Birginia; a Virginia search spelling is not a correction. There is no literal Army candidate or dated civilian appointment identified.",
         "Check original signed spelling and earlier civilian work.",()),
    31: ("Lithgow Osborne","PD",VERIFIED,"confirmed",VERIFIED,
         "The April 1933 Foreign Service Journal names Osborne as vice president of the Auburn Publishing Company and editor of The Citizen-Advertiser, and documents earlier State Department service. The contemporary county history names the same publisher and office. Syracuse's family papers inventory independently links the publishing, conservation and OSS periods.",
         "Consult the collection's dated correspondence for appointment and newspaper tenure; keep the later state job as the immediate predecessor.",("fsj","county","syracuse")),
    32: ("Marguerite G Osborne",None,ARCHIVE,U,ARCHIVE,
         "The literal Army candidate has a different initial. Similar surnames and the adjacent Osborne filing are not evidence of identity or employer.",
         "Find the signed name and civilian or military appointment before choosing candidates.",()),
    33: ("Robert G Osborne","T-4",OLD,HIGH,TEMPORAL,
         "The exact nonshared card supports March 1943 Army enlistment. No specific occupation is accepted from code 993; multiple compatible cards in the name band would not identify him without the exact field.",
         "Find prior work and first OSS date in signed personnel records.",()),
    34: ("James P Osbourn","Caf-2",ARCHIVE,U,ARCHIVE,
         "The note reads 'folder se' and no complete instruction is visible. Two compatible literal Army cards do not establish an identity for the civilian-grade entry.",
         "Obtain the original folder routing and signed civilian appointment.",()),
    35: ("Stanley Oscar","Pfc",OLD,HIGH,TEMPORAL,
         "An exact nonshared match shows Enlisted Reserve Corps entry and the combined metal filing, grinding, buffing and polishing group. It names no particular shop or trade within the group.",
         "Find earlier named employer and dated transition from reserve to active duty or OSS.",()),
    36: ("Dorothy P Osfield","Caf-3",ARCHIVE,U,ARCHIVE,
         "There is no literal Army match or independently dated civilian employer that can be linked to the CAF-3 filing.",
         "Read signed civilian appointment, work history and first OSS date.",()),
    37: ("Frederic C Osgood",None,CS,"conflicting",CS,
         "The exact field reaches a different name on a postwar card; a literal compatible name elsewhere does not resolve it. No Army card metadata are assigned.",
         "Obtain the signed original reference before disambiguating the earlier assignment.",()),
    38: ("Robert L Osgood",None,ARCHIVE,"ambiguous",IDENTITY,
         "Two literal initial-compatible cards are not distinguishable by this filing; same-name military biographies do not resolve the issue.",
         "Read signed service or civilian identifiers to distinguish the candidates.",()),
    39: ("Justin J Oshea",None,ARCHIVE,U,ARCHIVE,
         "Apostrophe variants do not identify a contemporary employment or service bridge to this entry; the literal Army band is empty.",
         "Check signed spelling and first government or military appointment.",()),
    40: ("Harry T Oshima","P-2",ARCHIVE,U,ARCHIVE,
         "Later economics publications under this exact initialized name neither corroborate the P-2 filing nor establish employment before OSS.",
         "Seek signed full name and dated earlier civilian or government work.",()),
    41: ("Leonard Oshrain",None,OLD,HIGH,TEMPORAL,
         "An exact nonshared match shows Enlisted Reserve Corps entry and the technical manual's Students category. No school, enrollment dates or civilian employer is named.",
         "Use signed schooling and active-duty records to establish the institution and chronological sequence.",()),
    42: ("Francis J Osinskie","Sgt",OLD,HIGH,TEMPORAL,
         "The exact nonshared card records August 1942 Army enlistment and the combined chauffeur/driver group. The category does not identify one type of vehicle, route or employer.",
         "Find signed service and civilian employment history, not a carrier inferred from the category.",()),
    44: ("Helen Osmun",None,ARCHIVE,HIGH,ARCHIVE,
         "Earlier corroboration identifies Helen Edith Osmun and documents her 1941 Swarthmore graduation as student status. The graduation is not evidence of employment at the college or the last role before OSS.",
         "Find dated work or training between graduation and the first OSS appointment.",()),
}

MATCHES = {
    10:("name_agrees","141042","105","enlisted_reserve_corps"),
    11:("name_conflict","201043","524","enlistment"),
    19:("name_agrees","311042","024","enlisted_reserve_corps"),
    22:("name_conflict","070543","344","enlistment"),
    23:("name_agrees","230443","599","enlistment"),
    33:("name_agrees","010343","993","enlistment"),
    35:("name_agrees","281142","677","enlisted_reserve_corps"),
    37:("name_conflict","020746","000","enlistment"),
    41:("name_agrees","031242","992","enlisted_reserve_corps"),
    42:("name_agrees","210842","736","enlistment"),
}
PADDED = {12,24,26,28}
EMPTY_EXACT = {16,17,18}
BANDS = {
    10:(2,1,18),11:(4,0,15),16:(0,0,2),19:(1,0,9),20:(0,0,1),22:(1,0,0),23:(1,0,1),
    24:(12,0,0),25:(0,0,1),26:(1,0,0),28:(1,0,1),32:(0,0,1),33:(4,10,98),34:(2,0,1),
    35:(1,0,0),37:(1,0,0),38:(2,1,8),41:(1,0,0),42:(1,0,0),
}
NOTES = {10:"see also",13:"aka Edw",28:"possibly",34:"folder se"}
LABELS = {
    10:("Clerks, general office",171),
    19:("Musicians and teachers of music",171),
    23:("Foremen, not elsewhere classified",175),
    35:("Metal filers, grinders, buffers and polishers",174),
    41:("Students",304),
    42:("Chauffeurs and drivers, bus, taxi, truck and tractor",174),
}


def validate_baseline(db, archive):
    old = {r for r,v in CASES.items() if v[2] == OLD}
    cohort = audit_dispositions(db,limit=100,single_attempt=True)["people"]
    if {r["source_row_number"] for r in cohort if r["box_number"] == BOX and r["source_page"] == PAGE} != old:
        raise ValueError("Recheck the seven Box 577 single-log dispositions.")
    rows = list(db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,
                             rank_raw,archive_location,notes_raw,source_page
                             FROM source_records WHERE box_number=?""",(BOX,)))
    if len(rows) != 34 or {r[0] for r in rows} != CASES.keys():
        raise ValueError("Recheck the printed Box 577 roster.")
    if any((r[4],r[5],r[6] or "",r[7]) != (CASES[r[0]][1],LOC,NOTES.get(r[0],""),PAGE) for r in rows):
        raise ValueError("Recheck printed grade, routing or notes.")
    matches = {r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in CASES}
    if matches.keys() != MATCHES.keys() | PADDED | EMPTY_EXACT:
        raise ValueError("Recheck the eligible protected comparisons.")
    for r,m in matches.items():
        items = [(v["name_alignment"],v["army_entry_date_code"],v["civilian_occupation_code"],v["private_card_context"]["layout"])
                 for v in m["matches"]]
        if (m["shared_identifier"] or m["comparison_basis"] != ("seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit")
                or items != ([MATCHES[r]] if r in MATCHES else [])):
            raise ValueError(f"Recheck protected comparison at {PAGE}/{r}.")
    shared = db.execute("""SELECT count(DISTINCT s.serial_number_normalized),count(DISTINCT l.person_id)
                           FROM source_records s JOIN person_source_links l USING(source_record_id)
                           WHERE s.source_page=? AND s.source_row_number IN (6,14)""",(PAGE,)).fetchone()
    orwin = list(db.execute("""SELECT s.box_number,p.display_name,p.person_id
                               FROM source_records s JOIN person_source_links l USING(source_record_id)
                               JOIN person_entities p USING(person_id)
                               WHERE s.source_page=? AND s.source_row_number IN (27,28) ORDER BY s.source_row_number""",(PAGE,)))
    if shared != (1,2) or [r[:2] for r in orwin] != [(578,"Robert Orwin"),(577,"Robert J Orwin")] or orwin[0][2] == orwin[1][2]:
        raise ValueError("Recheck the paired Orroch/Orocchi or Orwin filings.")
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as stream:
        bands,n,digest = count_candidate_prefixes([r[:4] for r in rows],stream)
    if (n,digest) != (ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys() != CASES.keys()-{12}:
        raise ValueError("Recheck the pinned Army name survey.")
    for r,v in bands.items():
        if (v["middle_agrees"]+v["middle_not_required"],v["middle_absent"],v["middle_differs"]) != BANDS.get(r,(0,0,0)):
            raise ValueError(f"Recheck the name band at {PAGE}/{r}.")


def findings(r):
    if r == 25:
        return [result("marines-d","Company D, 1st Battalion, 23d Marines","Marine lieutenant",
                       "military_assignment","high",B,"1942; dated order not yet located","documented_prewar",
                       "Marine Corps University Press identifies Company D, 1st Battalion, 23d Marines at Camp Lejeune as an assignment before the OSS requested Ortiz on loan.",
                       "The history places the unit before the loan request but does not rule out an intervening training assignment. The existing immediate Marine Corps affiliation is left intact.",
                       ("marine",),start="1942",location=("Camp Lejeune","North Carolina","United States"))]
    if r == 31:
        return [
            result("auburn","Auburn Publishing Company","Vice president; editor of The Citizen-Advertiser","employment",
                   "high",C,"In office by 1933; exact newspaper tenure not established","documented_prewar",
                   "The April 1933 Foreign Service Journal identifies Lithgow Osborne as company vice president and newspaper editor; the contemporary local history independently names the company office.",
                   "The newspaper was the company's publication, not a second employer. This appointment preceded the confirmed state conservation role.",
                   ("fsj","county"),("syracuse",),location=("Auburn","New York","United States"),field="named"),
            result("state","Division of Western European Affairs in the Department of State","Department of State official",
                   "government_assignment","high",C,"1919–1921, years as reported","documented_prewar",
                   "The Foreign Service Journal records that Osborne held a position in the Department of State's Division of Western European Affairs from 1919 to 1921.",
                   "The source does not give the title of the division appointment. This was decades before OSS and is not his immediate predecessor.",
                   ("fsj",),("syracuse",),start="1919",end="1921",location=("Washington","District of Columbia","United States")),
        ]
    if r not in MATCHES or MATCHES[r][0] != "name_agrees":
        return []
    _, date, code, layout = MATCHES[r]
    day = historical_entry_date(date)
    reserve = layout == "enlisted_reserve_corps"
    event = "Enlisted Reserve Corps entry" if reserve else "U.S. Army enlistment"
    records = [result("reserve" if reserve else "army-org","Enlisted Reserve Corps" if reserve else "U.S. Army",event,
                      "military_assignment","medium",A,f"Recorded {day}; unit and first OSS date unknown","temporal_relation_uncertain",
                      f"The exact nonshared Army comparison documents {event} on {day}.",
                      ("Reserve entry is not a date of reporting to active duty or transfer to OSS."
                       if reserve else "Enlistment alone does not identify the preceding unit or date of the first OSS assignment."),
                      ("army",),("tech","timeline"),start=day)]
    if r in LABELS:
        label, im = LABELS[r]
        records.append(result(None,None,label+" (Army civilian category)","student" if r == 41 else "unknown",
                              "medium",A,f"Category recorded {day}; earlier dates unknown","temporal_relation_uncertain",
                              f"The matched Army record gives civilian category {code}: {label.lower()}.",
                              "The category names no employer, school, exact role or date range; its relationship to the first OSS assignment is unknown.",
                              ("army",f"code-{im}"),("tech",)))
    return records


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate_baseline(db,archive)
    idx,army,tech,codes = official()
    docs = [
        dict(index_doc(idx,P,PAGE,9,BOX),locator="Printed p. 352; all 34 Box 577 lines, protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned public bulk file; exact and padded comparisons and literal name-band survey"),
        dict(tech,key=P+"tech",locator="Army card date and civilian occupation fields; reserve entry distinguished from active service"),
        source(P+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives",None,"Finding aid; no original Box 577 personnel jacket consulted",A),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
               "OSS establishment does not date the first assignment in an individual case",A),
        dict(index_doc(idx,P,PAGE,6,576),key=P+"orocchi",locator="Printed p. 352, row 6, Box 576; separate Orocchi filing"),
        dict(index_doc(idx,P,PAGE,27,578),key=P+"other-orwin",locator="Printed p. 352, row 27, Box 578; separate Robert Orwin filing"),
        source(P+"wac",WAC,"Blackland Army Air Field classbook","Blackland Army Air Field",
               "U.S. Army Air Forces (digitized copy)","1943",
               "PDF image 66; Orocchi in the 748th WAC Post Headquarters Company, not evidence that the Orroch filing is identical",A),
        source(P+"scrapbook",ORSER,"Twelfth Armored Division, Scrapbook 5",None,"The Portal to Texas History",
               None,"Image 112, Troop E listing; does not corroborate the William E. Orser filing",A),
        source(P+"marine",MARINE,"Always Faithful: Colonel Peter J. Ortiz, chapter 21","Jonathan Bernstein",
               "Marine Corps University Press","2024","PDF image 211; individual Marine assignment, OSS loan request and notes 3–4",B),
        source(P+"fsj",FSJ,"The Foreign Service Journal, April 1933",None,"American Foreign Service Association",
               "1933-04","PDF image 16; appointment notice, publishing work and earlier State Department post",C),
        source(P+"county",CENTRAL_NY,"History of Central New York, vol. II","Harry Roberts Melone","Tompkins County Public Library",
               "1932","Printed p. 696 (PDF image 8), Lithgow Osborne's company office and newspaper",C),
        dict(source(P+"syracuse",SYRACUSE,"Osborne Family Papers: an inventory",None,"Syracuse University Libraries",
                    None,"Biographical history and box inventory: State Conservation Department (229), OSS (267)",B),
             archival_identifier="Osborne Family Papers, Special Collections Research Center, Syracuse University Libraries"),
    ]
    for im in sorted({v[1] for v in LABELS.values()}):
        docs.append(dict(codes,key=P+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                         locator=f"PDF image {im}; checked civilian categories"+(" (corrected Students entry)" if im==304 else "")))
    organizations = [
        existing_org(db,P+"army-org",ARMY_ID),existing_org(db,P+"reserve",RESERVE_ID),
        existing_org(db,P+"state","613feed5-c272-5dde-b6a4-c31ba002c6af"),
        dict(key=P+"auburn",canonical_name="Auburn Publishing Company",historical_name="Auburn Publishing Company",
             organization_type="newspaper publishing company",sector="journalism_and_media",city="Auburn",
             state_or_region="New York",country="United States",
             normalization_notes="The Citizen-Advertiser is the company’s newspaper and is not counted as a second employer."),
        dict(key=P+"marines-d",canonical_name="Company D, 1st Battalion, 23d Marines",
             historical_name="Company D, 1st Battalion, 23d Marines",organization_type="Marine Corps company",sector="military",
             country="United States",parent_organization_id="48217a0d-8af9-5502-b0ed-f24d49f634f9",
             normalization_notes="Specific 1942 unit; not merged with the Marine Corps branch or the OSS."),
    ]
    variants = {10:["Harold R. Orr Jr."],25:["Peter Julien Ortiz"],44:["Helen Edith Osmun"]}
    cases = {r:(v[0],BOX,v[2],3 if r==25 else 2,v[3],v[4],variants.get(r),v[5],
                f"Box {BOX}, {LOC}: {v[6]}",("army","hq",*v[7]),findings(r)) for r,v in CASES.items()}
    bundle = assemble(db,started,completed,docs,organizations,cases,page=PAGE,prefix=P,reviewer="Before OSS: Box 577 documentary recheck")
    bundle["bundle_version"] = "b1313-box577-v1"
    for d in bundle["sources"]:
        d["access_date"] = DATE
    for a in bundle["research_attempts"]:
        r = int(a["key"].rsplit("-",1)[-1])
        good,missing,other = BANDS.get(r,(0,0,0))
        band = ("Initial-only forename excluded from the literal full-name band." if r==12 else
                f"Literal Army band: {good} compatible or initial not required, {missing} missing initial, {other} differing initial. These counts are records, not people.")
        a.update(query_text=f"{CASES[r][0]}: printed locator; eligible protected field, name-band or linked-filing comparison; existing source assessments and applicable documentary leads.",
                 query_variant_type="box577_documentary_recheck",research_notes=band,rejection_reasons=CASES[r][5])
    for u in bundle["person_updates"]:
        priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority in {"high","critical"}:
            u["archival_review_priority"] = priority
    return bundle


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database",type=Path,required=True)
    p.add_argument("--army-zip",type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    args = p.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
