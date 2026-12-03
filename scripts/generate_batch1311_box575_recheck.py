"""Replay the Box 575 documentary review, including the earlier Opsata chronology."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, _verified_scan, historical_entry_date,
)
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare, plan
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, HQ, IDENTITY, OLD, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE = "2026-12-03"
OUT = ROOT / f"research/evidence-box575-recheck_batch-1311_{DATE}.json"
BOX, PAGE, LOC, P = 575,351,"230/86/38/01","b1311-p351-"
FELIX, SIEGFRIED, SUSAN, OPSATA, DONALD, EDWARD, RUTH = 12,13,14,19,21,26,27
CONFLICT, PREWAR = "conflicting_sources","documented_prewar_employer_found"
COI_AFFILIATION, COI_CLAIM = "opsata-coi-b721","immediate-opsata-coi-b721"
PAPERS = "https://oac.cdlib.org/findaid/ark:/13030/kt3489r70p"
FELIX_MEMORIAL = "https://www.cambridge.org/core/journals/ps-political-science-and-politics/article/in-memoriam/D99C7943EB5A2B252D8DB9E97F5E1A64"
FELIX_FRANKFURT = "https://www.stolpersteine-frankfurt.de/media/pages/aktuell/f4d8ac282a-1775818817/infoblatt_25-26_april_2026_caecilienchor_final1.pdf#page=20"
COI_HISTORY = "https://goodtimesweb.org/covert-operations/2014/thomas-troy-donovan-and-the-cia-1981.pdf#page=95"
NYA = "https://documents2.theblackvault.com/documents-5/OSS/Bunche_Ralph.pdf"

# Printed name/rank, prior research status, new identity/status, evidence and unresolved question.
CASES = {
    7:("Thaddeus W Opalinski","Cpl",ARCHIVE,"unresolved",ARCHIVE,
       "No exact protected match and only a differently initialized literal Army candidate. Thaddeus, Tadeusz, Opalinski and Opaliński leads do not establish a former affiliation for this corporal.",
       "Check the signed spelling, enlisted service and earlier workplace.",("tech",)),
    8:("Elmer M Opdahl","T-5",ARCHIVE,"unresolved",ARCHIVE,
       "No exact-field or literal-name Army hit. An Opdahl roster lead lacks a stable independent link to the T-5 filing.",
       "Check signed middle name, service reference, and the original employment schedule.",("tech",)),
    9:("Richard Opfar",None,OLD,"high_confidence",TEMPORAL,
       "The exact matched Army entry is April 24, 1943; the civilian code is for advertising agents. Klemek independently names Richard Opfar in 1945 Presentation Branch meetings. This does not identify an advertising employer or first OSS posting.",
       "Inspect the Presentation Branch minutes and signed accession; distinguish Richard from the younger Theodore Richard lead.",("tech","code-171","opfar")),
    10:("Arthur Oppedisano","Sgt",OLD,"high_confidence",TEMPORAL,
        "The exact record gives October 3, 1941 Army entry, before OSS but after COI began. The civilian category covers laundry, cleaning, dyeing and pressing work; it does not establish his specific job site.",
        "Locate the intervening unit and the employer behind the category in signed records.",("tech","code-174","timeline")),
    11:("Betty T Oppenheim",None,ARCHIVE,"unresolved",ARCHIVE,
        "No literal Army candidate. Betty and Elizabeth results with Oppenheim and Oppenheimer provide no independent match to the indexed T or to a prior workplace.",
        "Verify full signed name and pre-OSS civilian status without assigning a near-name career.",()),
    FELIX:("Felix E Oppenheim","CPL",CONFLICT,"high_confidence",TEMPORAL,
           "The printed protected field reaches an Army record with a malformed Felix surname and matching birth year. The published academic memorial independently names Felix E. Oppenheim and directly documents his U.S. Army and subsequent OSS service. Frankfurt's researched biography independently corroborates his earlier Belgian military service and Princeton studies. The card's December entry date is not assumed to be the draft date described by June in the memorial.",
           "Retrieve dated U.S. Army draft and posting orders, first OSS assignment and the meaning of the printed ST. L note. Keep the original Army transcription as a discrepancy, not a corrected text.",("tech","felix","frankfurt")),
    SIEGFRIED:("Siegfried Oppenheim","T/Sgt",ARCHIVE,"confirmed","documented_prewar_employer_found",
               "The September 18, 1942 nonshared Army card and the Hoover finding aid agree on identity, chronology and stenography. The finding aid names two earlier civilian workplaces, a Second Service Command posting and later Camp Hood stationing before OSS work in 1945. The older German teacher of the same name is not this person.",
               "Confirm payroll and the sequence of the two civilian workplaces; check Camp Hood and OSS orders to determine the last unit and exact transfer date.",("tech","code-171","hoover","siegfried-nara")),
    SUSAN:("Susan Oppenheim","Caf-9",ARCHIVE,"unresolved",ARCHIVE,
           "The original prints the note 'aka Gjer'. No reliable completed spelling or independent identity link emerged from searches of Gjer and Oppenheim variants. No literal Army entry.",
           "Use the signed alternate name and opening civilian personnel documents. Do not expand the filing note.",()),
    15:("Arthur Oppenheimer","Maj",PREWAR,"high_confidence",PREWAR,
        "The short officer field has no padded Army match. The published contemporary April 1942 notice explicitly records OPA work before enlistment; the 1934 trade notice alone does not prove that Bloomingdale was the final civilian affiliation or the source of OSS recruitment.",
        "Confirm the signed officer appointment, Bloomingdale role and move to OPA, then the last Army duty before OSS.",("tech","arthur-opa","arthur-retail")),
    16:("Harry Oppenheimer","Pvt",OLD,"high_confidence",TEMPORAL,
        "The exact card records Army entry on August 6, 1943 and a meatcutting category outside slaughtering and packing houses. A retrospective family account reported OSS service in 1945 but does not date first accession or name a preceding employer.",
        "Locate contemporaneous first orders and signed work history; do not substitute the mining executive's career.",("tech","code-174")),
    17:("Frank Oprandy","T/Sgt",ARCHIVE,"unresolved",ARCHIVE,
        "No exact Army comparison or literal Army name-band hit. Oprandy and Oprandi leads lack proof of the printed rank and a 1940s assignment.",
        "Check original signed spelling, protected reference and service branch.",("tech",)),
    18:("James F Opsahl","T-5",OLD,"high_confidence",TEMPORAL,
        "The exact nonshared card gives December 12, 1942 Enlisted Reserve Corps entry and the student category. Neither school nor civilian job is named. The reserve date does not date active duty.",
        "Locate active-duty orders, first OSS posting, and independently dated education or employment.",("tech","code-304")),
    OPSATA:("James B Opsata","Caf-13","completed","high_confidence","completed",
            "The CIA administrative history documents COI recruiting work by late August 1941 and his personnel-chief role in the September administrative structure. Two dated December letters show a credential link to the National Youth Administration while he was COI Personnel Officer. They do not establish his NYA job title, payroll, or an exact transfer from NYA.",
            "Seek the original COI appointment and NYA access or appointment records; separate December correspondence from any earlier Department of Labor job.",("coi-history","nya-return","nya-ack","reserve-minutes","coi-timeline")),
    20:("John J Opyd","Pfc",ARCHIVE,"unresolved",ARCHIVE,
        "No exact Army hit and no literal John J band. Opyd family and wartime namesake references did not establish a signed military linkage or previous employment.",
        "Confirm protected identifier and full signed name before using other Opyd records.",("tech",)),
    DONALD:("Donald W Orahood","Pvt",OLD,"high_confidence",ARCHIVE,
            "The exact record dates to September 13, 1946, after OSS closed. A 1940 amateur radio directory names Donald W. Orahood but does not establish a job, OSS linkage by itself, or an earlier Army posting.",
            "Find the original wartime jacket or earlier dated orders. Do not project the post-OSS entry or its category backward.",("tech","timeline","ora-radio")),
    22:("Charles D Orangers",None,ARCHIVE,"unresolved",ARCHIVE,
        "The original prints Orangers and D. No literal Army entry; the records under Oranger do not bridge the identity to this filing or establish a predecessor.",
        "Verify signed surname and wartime appointment; keep the printed plural form.",()),
    23:("Frederick Orbach","T/Sgt",OLD,"high_confidence",TEMPORAL,
        "The nonshared exact Army card gives July 22, 1942 and the broad residual managers and officials code. A later federal index mentions OSS and cartography, without dating pre-OSS work. Cartography is not inferred from that Army code.",
        "Check the first orders and aim to verify earlier occupation from a signed job history, not undated professional descriptions.",("tech","code-171","orbach-index")),
    24:("John Orban","Pfc",OLD,"high_confidence",TEMPORAL,
        "The exact nonshared card identifies March 7, 1941 U.S. Army entry, before COI and OSS, despite ten literal John Orban records. Its industry category describes otherwise unclassified furniture manufacture, not a named business.",
        "Trace individual posting and prior employer with signed documents. Do not combine this distinct entry with another person who used the Orban name.",("tech","code-173","timeline")),
    25:("Melvin E Orchard",None,OLD,"high_confidence",TEMPORAL,
        "The exact nonshared card records Army entry on January 18, 1944 and the student category. The reviewed schooling and family leads do not establish his school or another pre-OSS job.",
        "Find the signed school, last civilian job, and first assignment chronology.",("tech","code-304")),
    EDWARD:("Edward Ordynowicz","Pfc",OLD,"high_confidence",TEMPORAL,
            "The nonshared exact record has a 1943 year field but an invalid month. The civilian code covers fabrication of metal products not elsewhere classified. A 1941 Springfield school photograph is a lead, not independently linked enrollment.",
            "Inspect dated enlistment papers or the original card to recover the month, then verify any school or factory from the signed record.",("tech","code-174","edward-school")),
    RUTH:("Ruth J Oreckovsky","Caf-3",ARCHIVE,"ambiguous",IDENTITY,
          "Ruth Jean Oreckovsky is a plausible full-name candidate; the 1951 yearbook and family material do not link her independently to the CAF-3 wartime appointment. No earlier workplace emerged that can be assigned to this filing.",
          "Check the signed CAF-3 appointment and full name independently before attaching any school or employment.",("ruth-yearbook",)),
    28:("Joseph Orefice",None,OLD,"high_confidence",TEMPORAL,
        "The exact protected field links the December 2, 1942 reserve card despite similar names. The broad machine-shop category does not document a particular occupation or employer.",
        "Verify activation, previous employer and dated first posting with the file, not a name-only trade listing.",("tech","code-174")),
}

MATCHES = {
    9:("name_agrees","240443","081","enlistment"),10:("name_agrees","031041","757","enlistment"),
    FELIX:("name_conflict","111242","000","enlistment"),SIEGFRIED:("name_agrees","180942","137","enlistment"),
    16:("name_agrees","060843","558","enlistment"),18:("name_agrees","121242","992","enlisted_reserve_corps"),
    DONALD:("name_agrees","130946","010","enlistment"),23:("name_agrees","220742","097","enlistment"),
    24:("name_agrees","070341","636","enlistment"),25:("name_agrees","180144","992","enlistment"),
    EDWARD:("name_agrees","070043","493","enlistment"),28:("name_agrees","021242","678","enlisted_reserve_corps"),
}
EXACT = set(MATCHES)|{7,8,17,20}
PADDED = {15}
BANDS = {7:(0,0,1),9:(1,0,0),10:(1,0,0),13:(1,0,0),15:(3,0,0),16:(3,0,0),18:(1,0,0),
         21:(1,0,0),23:(1,0,0),24:(10,0,0),25:(1,0,1),26:(1,0,0),28:(2,0,0)}


def validate_baseline(db, archive):
    negatives=audit_dispositions(db,limit=100,single_attempt=True)["people"]
    if {r["source_row_number"] for r in negatives if r["box_number"]==BOX}!={k for k,v in CASES.items() if v[2]==OLD}:
        raise ValueError("Recheck Box 575 single-log cohort.")
    rows=list(db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,rank_raw,
                           archive_location,notes_raw,source_page FROM source_records WHERE box_number=?""",(BOX,)))
    if {r[0] for r in rows}!=CASES.keys() or len(rows)!=22:
        raise ValueError("Recheck the Box 575 boundaries.")
    notes={FELIX:"ST. L", SUSAN:"aka Gjer"}
    if any((r[4],r[5],r[6] or "",r[7])!=(CASES[r[0]][1],LOC,notes.get(r[0],""),PAGE) for r in rows):
        raise ValueError("Recheck printed grades, notes and location.")
    check={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in CASES}
    if check.keys()!=EXACT|PADDED:
        raise ValueError("Recheck exact and padded comparison cohort.")
    for k,r in check.items():
        hits=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],
               m["private_card_context"]["layout"]) for m in r["matches"]]
        if (r["shared_identifier"] or r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
                or hits!=([MATCHES[k]] if k in MATCHES else [])):
            raise ValueError(f"Recheck protected comparison at {k}.")
    if check[FELIX]["matches"][0]["private_card_context"]["birth_year_code"]!="13":
        raise ValueError("Recheck Felix's independent year match.")
    ids,planned=plan(db,PAGE,PAGE,True)
    # Private exact-field record comparison: only the non-sensitive transcription is asserted.
    relevant={key:[i for i in items if planned[i.source_record_id,i.person_id]["row"]==FELIX] for key,items in ids.items()}
    raw,*_=_verified_scan(archive,{k:v for k,v in relevant.items() if v},ARMY_BULK_SHA256)
    if [r.army_name for r in raw]!=["WPPENHNIM FELIX"]:
        raise ValueError("Recheck the Felix spelling discrepancy.")
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as stream:
        bands,n,digest=count_candidate_prefixes([r[:4] for r in rows],stream)
    if (n,digest)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=CASES.keys():
        raise ValueError("Recheck the pinned Army literal-name survey.")
    for k,v in bands.items():
        if (v["middle_agrees"]+v["middle_not_required"],v["middle_absent"],v["middle_differs"])!=BANDS.get(k,(0,0,0)):
            raise ValueError(f"Recheck the literal-name count at {k}.")
    cohort=db.execute("""SELECT a.organization_id,a.start_date,a.end_date,a.claim_confidence,c.claim_confidence
        FROM affiliations a JOIN claims c USING(affiliation_id) JOIN person_source_links l ON l.person_id=a.person_id
        JOIN source_records s USING(source_record_id)
        WHERE s.source_page=? AND s.source_row_number=? AND a.affiliation_id=? AND c.claim_id=?""",
        (PAGE,OPSATA,_stable_id("affiliation",COI_AFFILIATION),_stable_id("claim",COI_CLAIM))).fetchone()
    if not cohort or cohort[1:]!=("1941-12-05","1942-06-13","confirmed","confirmed"):
        raise ValueError("Recheck existing Opsata claim before replacing its date.")
    return cohort[0]


def findings(k):
    if k==FELIX:
        return [
            result("belgian","Belgian Army","Soldier and reservist","military_assignment","high",C,
                   "Entered in June 1938; in service again in 1939–1940","documented_prewar",
                   "Felix E. Oppenheim served in the Belgian Army before his move to the United States.",
                   "Frankfurt’s research dates the call-up to 1938 and reserve mobilization to 1939. This was an earlier assignment, not his immediate OSS predecessor.",
                   ("frankfurt","felix"),start="1938-06",location=(None,None,"Belgium")),
            result("princeton","Princeton University","Doctoral student","student","high",C,
                   "Degree awarded June 1942; exact enrollment date not established","documented_prewar",
                   "His scholarly memorial and the Frankfurt biography place his Princeton doctorate in June 1942, before his OSS work.",
                   "Studying at Princeton does not establish a job there. Later teaching positions are not backdated.",
                   ("felix","frankfurt"),end="1942-06",location=("Princeton","New Jersey","United States")),
            result("army-org","American army","U.S. Army soldier before OSS","military_assignment","high",C,
                   "U.S. Army in 1942; draft and recorded Army entry dates differ","documented_prewar",
                   "His scholarly memorial explicitly places U.S. Army assignments before his OSS posting.",
                   "The memorial places the draft by June 1942. The protected Army card records December 11 with a malformed surname. These may reflect distinct events; no precise draft date or last unit is asserted.",
                   ("felix",),("army","tech"),start="1942"),
        ]
    if k==SIEGFRIED:
        return [
            result("ocme","Office of the Chief Medical Examiner","Stenographer","employment","high",B,
                   "Before Army service; order and dates of the two workplaces unknown","documented_prewar",
                   "Hoover’s finding aid names the Office of the Chief Medical Examiner as one of Oppenheim’s New York civilian workplaces.",
                   "The institutional description places the office in the Bronx. The Army occupation code corroborates the broad trade, not payroll dates or which civilian job came last.",
                   ("hoover",),("army","code-171"),location=("New York","New York","United States"),field="named"),
            result("bellevue","Bellevue Hospital","Stenographer","employment","high",B,
                   "Before Army service; order and dates of the two workplaces unknown","documented_prewar",
                   "Hoover’s finding aid also identifies Bellevue Hospital as a civilian workplace for Oppenheim.",
                   "Do not merge Bellevue with the medical examiner's office or infer an order of employment from the finding aid.",
                   ("hoover",),("army","code-171"),location=("New York","New York","United States"),field="named"),
            result("second","Second Service Command","Confidential stenographer","military_assignment","high",B,
                   "Posted in 1942; individual end date unknown","documented_prewar",
                   "Hoover dates Oppenheim’s confidential stenographer posting with Major General Thomas A. Terry, Second Service Command, to 1942.",
                   "His nonshared Army card gives entry on September 18, 1942; personnel orders would be needed for the exact start or end of the posting.",
                   ("hoover",),("army","siegfried-nara"),start="1942"),
            result("hood","Camp Hood","Likely preceding Army station","military_assignment","medium",B,
                   "Stationed in 1944–1945; exact departure and OSS assignment dates unknown","probable_immediate",
                   "Hoover places Oppenheim at Camp Hood in 1944 and 1945, and records the start of his OSS work in 1945.",
                   "The sequence points to Camp Hood as his likely prior station. The finding aid gives no individual transfer order or final Army unit there.",
                   ("hoover",),("siegfried-nara",),start="1944",end="1945",location=(None,"Texas","United States"),immediate=True),
        ]
    if k==OPSATA:
        return [
            result("coi","Office of the Coordinator of Information","Personnel Officer","government_assignment","confirmed",A,
                   "Documented by late August 1941; exact start unknown; agency transition June 13, 1942","explicit_immediate",
                   "The CIA administrative history places Opsata’s COI recruiting work by late August 1941. Contemporary records name him as Personnel Officer, and COI was reorganized as OSS in June 1942.",
                   "The August month is the earliest documented activity found, not a verified appointment date. The transition date refers to the agency, not cessation of his employment.",
                   ("coi-history","nya-ack","reserve-minutes","coi-timeline"),start="1941-08",end="1942-06-13",
                   location=("Washington","District of Columbia","United States"),immediate=True),
            result("nya","National Youth Administration, Federal Security Agency","Credentialed affiliation; duties not established",
                   "professional_affiliation","medium",A,"Credentials returned in December 1941 while serving in COI",
                   "temporal_relation_uncertain",
                   "December 1941 correspondence documents Opsata’s return of his National Youth Administration credentials.",
                   "The exchange establishes a credential link but does not prove payroll, his earlier role, or a direct move from NYA into COI.",
                   ("nya-return","nya-ack"),location=("Washington","District of Columbia","United States")),
        ]
    if k==EDWARD:
        return [result(None,None,"Fabrication of metal products, not elsewhere classified (Army civilian category)",
                       "unknown","medium",A,"Army year field reads 1943; invalid month","temporal_relation_uncertain",
                       "The matched Army card records civilian group 493, a broad metal-products fabrication category.",
                       "The card has an invalid month and names no employer, specific metal trade or last civilian job. No Army entry day is published.",
                       ("army","code-174"),("tech",))]
    labels={9:("Advertising agents",171),10:("Laundry, cleaning, dyeing and pressing occupations",174),
            16:("Meatcutters outside slaughtering and packing houses",174),18:("Student",304),
            23:("Managers and officials, not elsewhere classified",171),
            24:("Furniture manufacturing occupations, not elsewhere classified",173),25:("Student",304),
            28:("Machine shop and related occupations, not elsewhere classified",174)}
    if k not in labels:
        return []
    _,d,code,layout=MATCHES[k]
    day=historical_entry_date(d)
    reserve=layout=="enlisted_reserve_corps"
    name="Enlisted Reserve Corps" if reserve else "U.S. Army"
    basis="documented_prewar" if k in {10,24} else "temporal_relation_uncertain"
    label,img=labels[k]
    return [
        result("army-org",name,"Reserve entry, activation unverified" if reserve else "Army entry, unit not established","military_assignment",
               "high" if basis=="documented_prewar" else "medium",A,f"Dated entry, {day}",basis,
               f"The matching card records {name} entry on {day}.",
               "A dated entry is not a unit posting or an individual OSS transfer date.",
               ("army",),("tech","timeline") if k in {10,24} else ("tech",),start=day),
        result(None,None,label+" (Army civilian category)","student" if code=="992" else "unknown","medium",A,
               f"Category recorded {day}; work dates not established",basis,
               f"The matched Army card records civilian category {code}: {label.lower()}.",
               "The category does not identify a named school, company, precise job or date of last civilian employment.",
               ("army",f"code-{img}"),("tech",)),
    ]


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    coi_id=validate_baseline(db,archive)
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,PAGE,7,BOX),locator="Printed p. 351, Box 575; protected references withheld"),
        dict(army,key=P+"army",locator="Pinned Army file; exact, padded, and literal-name comparisons"),
        dict(tech,key=P+"tech",locator="Date, civilian occupation, and Enlisted Reserve Corps record definitions"),
        source(P+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services","National Archives",
               None,"Finding aid only; no original OSS jacket inspected",A),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",
               None,"COI creation, OSS creation and disbanding dates",A),
        source(P+"opfar","https://manifold.umn.edu/read/b6c5b784-2644-459c-bb48-20f667537ea3/section/23b3efce-eb24-4b4c-81d8-170cbce4e9d3",
               "Assembly by Design, notes to ‘The United States of America’","Olga Touloumi","University of Minnesota Press",
               "2024","Note 19, McLaughlin papers, March–April 1945 Presentation Branch meetings",C),
        source(P+"felix",FELIX_MEMORIAL,"In Memoriam: Felix E. Oppenheim",None,"PS: Political Science & Politics / Cambridge University Press",
               "2012","Felix E. Oppenheim section; cited 1993 memoir and earlier study and service chronology",C),
        source(P+"frankfurt",FELIX_FRANKFURT,"Stolperstein-Verlegungen, April 2026: Oppenheim family",None,
               "Stolpersteine Frankfurt / research by Cäcilienchor Frankfurt","2026-04","Printed pp. 19–20, earlier Belgian service and Princeton studies",B),
        dict(source(P+"hoover",PAPERS,"Siegfried Oppenheim papers, 1934–1952",None,"Hoover Institution Library & Archives / Online Archive of California",
                    None,"Biographical note and collection description; civilian and Army chronology",B),archival_identifier="ark:/13030/kt3489r70p"),
        source(P+"siegfried-nara","https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf#page=113",
               "Records of the Office of Strategic Services, RG 226: Entry 210",None,"National Archives",
               None,"PDF image 113, Master Sgt. Siegfried Oppenheim; 1947 follow-on assignment, not pre-OSS work",A),
        source(P+"arthur-opa","https://fraser.stlouisfed.org/files/docs/publications/owi/infodigest_19420414.pdf#page=8",
               "Information Digest: Appointments and Resignations",None,"Office of Government Reports / FRASER",
               "1942-04-14","Printed p. 8, resignation from OPA and Army entry",A),
        source(P+"arthur-retail","https://www.usmodernist.org/I/I-1934-06.pdf#page=28",
               "The Upholsterer and Interior Decorator, June 1934",None,"U.S. Modernist (digitized trade journal)",
               "1934-06","Printed p. 44; campaign notice naming Oppenheimer and Bloomingdale Brothers",C),
        source(P+"coi-history",COI_HISTORY,"Donovan and the CIA: A History of the Establishment of the Central Intelligence Agency",
               "Thomas F. Troy","CIA Center for the Study of Intelligence (public copy)","1981",
               "PDF image 95, chapter V: personnel work by late August 1941 and formal September administrative structure",B),
        source(P+"nya-return",NYA+"#page=33","James B. Opsata to Richard W. Bunch","James B. Opsata",
               "Coordinator of Information; OSS personnel-file scan published by The Black Vault","1941-12-11",
               "PDF image 33 of Ralph Bunche personnel file; return of agency credentials; identifying numbers withheld",A),
        source(P+"nya-ack",NYA+"#page=32","National Youth Administration acknowledgement to James B. Opsata","Richard W. Bunch",
               "Federal Security Agency; OSS personnel-file scan published by The Black Vault","1941-12-13",
               "PDF image 32 of Ralph Bunche personnel file; acknowledgement of credential return; no payroll statement",A),
        source(P+"reserve-minutes","https://fraser.stlouisfed.org/files/docs/historical/nara/bog_minutes/19411222_Minutes.pdf#page=3",
               "Minutes of the Board of Governors of the Federal Reserve System","Board of Governors","National Archives / FRASER",
               "1941-12-22","Printed p. 3, summary of the December 5 letter naming the COI Personnel Officer",A),
        source(P+"coi-timeline","https://www.archives.gov/research/military/ww2/oss","Office of Strategic Services records overview",
               None,"National Archives",None,"Historical introduction; reorganization of COI on June 13, 1942",A),
        source(P+"ora-radio","https://leehite.org/callbooks/Spring_1940_Radio_Amateur_Callbook.pdf#page=195",
               "Radio Amateur Call Book Magazine, Spring 1940",None,"Radio Amateur Call Book (digitized copy)",
               "1940","Printed p. 187, named hobbyist entry; not employment evidence; private contact information withheld",C),
        source(P+"orbach-index","https://altgov2.org/wp-content/uploads/2022/05/FBI_RIDS-dead-list_AltGov2.pdf#page=621",
               "Federal Bureau of Investigation records index",None,"FBI / AltGov2 (public copy)",None,
               "PDF image 621; undated career keywords and OSS mention, no chronology",A),
        source(P+"edward-school","https://theclassalbum.com/p/edward-ordynowicz-1941","Springfield Trade High School yearbook lead",
               None,"The Class Album","1941","Namesake discovery; no service-file linkage","E_discovery_only"),
        source(P+"ruth-yearbook","https://upload.wikimedia.org/wikipedia/commons/9/92/Southern_campus_%28IA_southerncampus1951univ%29.pdf#page=95",
               "Southern Campus, 1951",None,"University of California, Los Angeles (digitized copy)","1951",
               "PDF image 95, postwar lead for Ruth Jean Oreckovsky, not proof of a WWII employment assignment",C),
    ]
    for im in (171,173,174,304):
        docs.append(dict(codes,key=P+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                         locator=f"Image {im}; visually checked Army civilian occupation table"))
    orgs=[
        existing_org(db,P+"army-org",ARMY_ID),
        existing_org(db,P+"belgian","bc782921-6786-53ad-ac6d-c57f2b662af6"),
        existing_org(db,P+"princeton","796106dc-8d9b-508a-a11b-ed5884e89f68"),
        existing_org(db,P+"coi",coi_id),
    ]
    for k,n,kind,sector,city,region,parent,note in (
        ("ocme","Office of the Chief Medical Examiner (New York City)","municipal medical examiner office","state_or_local_government",
          "New York","New York",None,"The Hoover finding aid cites the Bronx workplace. Keep distinct from Bellevue Hospital."),
        ("bellevue","Bellevue Hospital","municipal hospital","medicine_and_public_health",
          "New York","New York",None,"The historical hospital name is used; no modern operator is substituted."),
        ("second","Second Service Command","Army regional command","military",None,None,ARMY_ID,
         "The historical U.S. Army command named in the Hoover finding aid."),
        ("hood","Camp Hood","Army installation","military",None,"Texas",ARMY_ID,
         "Historical installation name during the documented dates; not a claim about unit membership."),
        ("nya","National Youth Administration","federal relief and youth employment agency","federal_government",
         "Washington","District of Columbia","3b2e29b4-3171-54ad-af36-0660f1f5eae2",
         "Federal Security Agency relationship as shown on official 1941 letterhead; no agency consolidation."),
    ):
        orgs.append(dict(key=P+k,canonical_name=n,historical_name=n.split(" (")[0],organization_type=kind,sector=sector,
                         city=city,state_or_region=region,country="United States",parent_organization_id=parent,
                         normalization_notes=note))
    cases={k:(v[0],BOX,v[2],2,v[3],v[4],None,v[5],f"Box {BOX}, {LOC}: {v[6]}",("army","hq",*v[7]),findings(k))
           for k,v in CASES.items()}
    bundle=assemble(db,started,completed,docs,orgs,cases,page=PAGE,prefix=P,
                    reviewer="Before OSS: Box 575 documentary recheck")
    for doc in bundle["sources"]:
        doc["access_date"]=DATE
    for af in bundle["affiliations"]:
        if af["key"]==P+f"{OPSATA}-1":
            af["key"]=COI_AFFILIATION
    for claim in bundle["claims"]:
        if claim["affiliation_key"]==P+f"{OPSATA}-1":
            claim["affiliation_key"],claim["key"]=COI_AFFILIATION,COI_CLAIM
    for a in bundle["research_attempts"]:
        k=int(a["key"].rsplit("-",1)[-1])
        good,missing,other=BANDS.get(k,(0,0,0))
        a.update(query_text=f"{CASES[k][0]}: index and archival context; eligible Army comparison; exact and variant names, occupation, chronology and employer searches.",
                 query_variant_type="box575_documentary_recheck",rejection_reasons=CASES[k][5],
                 research_notes=f"Army literal-name band: {good} compatible or initial not required, {missing} missing initial, {other} differing initial. Counts records, not people.")
    for u in bundle["person_updates"]:
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority in {"critical","high"}:
            u["archival_review_priority"]=priority
    return bundle


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--database",type=Path,required=True)
    a.add_argument("--army-zip",type=Path,required=True)
    a.add_argument("--started",required=True)
    a.add_argument("--completed",required=True)
    args=a.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        evidence=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(evidence)
    OUT.write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
