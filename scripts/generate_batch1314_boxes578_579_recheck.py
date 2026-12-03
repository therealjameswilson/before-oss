"""Recheck Box 578 and the remaining single-log dispositions, using pinned evidence."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle, _stable_id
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

DATE, LOC = "2026-12-03", "230/86/38/01"
OUT = ROOT / f"research/evidence-boxes578-579-recheck_batch-1314_{DATE}.json"
U, H, CF, CS = "unresolved", "high_confidence", "conflicting", "conflicting_sources"
OCC, PFI_STATUS = "occupation_only_found", "documented_prewar_employer_found"
OSTHEIMER, OSTHUS, OSTROFF, OTTERSLAND, OURAL, OWYANG, OXHOLM = 35303,35305,35307,35318,35329,35407,35408
COHORT = {35301,35302,OSTHEIMER,OSTHUS,35325,35331,35332,35333,35341,35342}
PFI, PFI_CLAIM = "axel-oxholm-pfi-b727","pfi-axel-oxholm-b727"
PRIOR = ROOT / "research/evidence-page354-owens-packer-review_batch-727_2026-10-04.json"
HOOVER = "https://digitalcollections.hoover.org/internal/media/dispatcher/331585/full#page=77"
COMMERCE_19 = "https://fraser.stlouisfed.org/files/docs/publications/commerce/ar_commerce_1919.pdf#page=87"
COMMERCE_34 = "https://apps.bea.gov/scb/pdf/1934/0134cont.pdf#page=2"
CONGRESS = "https://www.govinfo.gov/content/pkg/GPO-CRECB-1940-pt2-v86/pdf/GPO-CRECB-1940-pt2-v86-10.pdf#page=84"
OTTERSLAND_ACCOUNT = "https://gjefsjo.no/en/2019/04/the-unknown-heroes-from-operasjon-rype/"
VESSEL = "https://www.krigsseilerregisteret.no/skip/15757"

# Name, rank, prior status, revised identity/status, assessment, next action, evidence keys.
CASES = {
    35227:("Robert Orwin","1st Lt",ARCHIVE,"ambiguous",IDENTITY,
           "The short Army field has no padded match; two literal names cannot distinguish this first lieutenant from the adjacent captain. 'Polish Ar' is not an independently verified branch or assignment.",
           "Check the signed commission and Box 577 captain’s file before merging either identity.",("capt-orwin",)),
    35243:("Frank C Osment","Lt",ARCHIVE,U,ARCHIVE,
           "The clipped note 'aka Atna' is recoverable, but no literal Army candidate or signed alias expands it or links an earlier posting.",
           "Read the complete alias, branch and preceding orders from the original filing.",()),
    35245:("Edward A Osowski","GM 3/c",ARCHIVE,"ambiguous",IDENTITY,
           "The padded Army comparison is empty. Two literal compatible Army names are not evidence of identity for this naval-rated filing.",
           "Use Navy muster rolls and signed naval service papers to identify the individual and antecedent assignment.",()),
    35246:("Harold Ossman",None,CS,CF,CS,
           "The exact protected field reaches an unrelated Army name. One compatible literal candidate under a different field does not resolve that contradiction.",
           "Find the original signed field and only then select a candidate’s chronology.",()),
    35301:("Robert J Osterbur","T-4",OLD,H,TEMPORAL,
           "The exact protected match gives September 1942 Army enlistment and the general-farm-hands category. No named farm or dated first OSS posting is supplied.",
           "Find the work statement, earlier named farm and first OSS orders.",()),
    35302:("Gustav F Osterman","T-4",OLD,H,TEMPORAL,
           "The exact protected record gives June 1942 Enlisted Reserve Corps entry and a combined actor category. Neither specific productions nor a theater employer is documented.",
           "Find the signed active-duty reporting date and civilian theater or other work, rather than infer an employer from an occupation code.",()),
    OSTHEIMER:("Fred R Ostheimer",None,OLD,H,IDENTITY,
           "The 1945 government award names Fred R. Ostheimer in its civilian section. A 1926 U.S. patent names an exact initialized French inventor in Paris; a 1943 patent list repeats the patent attribution. Neither alone links the inventor to the OSS civilian beyond name and country context, and neither names a civilian employer.",
           "Use signed date of birth or technical history to distinguish the inventor candidate and identify a prior affiliation.",("fred-award","fred-patent","fred-register")),
    35304:("John W Ostheimer",None,ARCHIVE,U,ARCHIVE,
           "No literal Army match. The neighboring Fred R. Ostheimer’s award is not evidence for this row.",
           "Obtain the original fuller name and role before considering related records.",()),
    OSTHUS:("Roy N Osthus","T-3",OLD,"confirmed",ARCHIVE,
           "The original OSS orders confirm exact name, grade and protected field. They concern a reassignment within OSS, not an immediate pre-OSS unit. The exact Army field and literal name band have no match.",
           "Trace orders preceding the OSS posting and read any civilian work statement.",("roy-orders",)),
    35306:("W E Ostrander",None,ARCHIVE,U,ARCHIVE,
           "The initial-only given name is ineligible for the literal first-name band. The printed note reads 'fodler co' and cannot be safely expanded.",
           "Read the linked folder routing and signed full name before selecting namesakes.",()),
    OSTROFF:("Julius Ostroff","CY",OCC,"confirmed",OCC,
           "The Cairo interview matches the index name and protected naval reference, and explicitly dates Navy entry to February 1942 and entry into OSS to June 1943. Naval Command in Washington is described in answer to what he did upon joining OSS, not as a verified earlier unit.",
           "Find earlier Navy assignment orders and the name of the civilian employer behind his documented sales work.",("ostroff-board",)),
    35308:("Paul Ostroner","Caf-2",ARCHIVE,U,ARCHIVE,
           "No literal Army result or independently identified earlier civilian employer or grade counterpart.",
           "Verify signed surname and civilian appointment and earlier employer.",()),
    35309:("Steve S Ostrowski","T-5",ARCHIVE,U,ARCHIVE,
           "Exact protected and literal Army comparisons are empty. Steve/Stephen and other Ostrowski spellings do not identify the individual without corroboration.",
           "Check signed name, Army entry and first duty before selecting a candidate.",()),
    35310:("Garth B Oswald","Capt",ARCHIVE,"ambiguous",IDENTITY,
           "One initial-compatible enlisted Army name does not establish this officer’s commission or service. The printed reference does not qualify for the ordinary Army padded comparison.",
           "Check the commission, branch and original signed number before assigning a prior occupation.",()),
    35311:("Walter S Oswalo","CPC-4",ARCHIVE,U,ARCHIVE,
           "The surname is printed Oswalo. No literal Army match or independent earlier work evidence supports changing it to the adjacent surname Oswald.",
           "Check signed spelling, CPC-4 appointment and prior work.",()),
    35312:("Raymond R Otake","T-4",CS,CF,CS,
           "The exact protected field reaches a different middle initial. The clipped 'charge s' note does not identify the candidate or resolve the R/K disagreement.",
           "Compare signed originals before importing the other card’s date or occupation.",()),
    35313:("Lawrence G Otera",None,ARCHIVE,"ambiguous",IDENTITY,
           "A single initialized literal Army candidate gives a lead, not a bridge from this unnumbered filing. Otera and Otake are not merged.",
           "Find signed branch, status and service field for an independent match.",()),
    35314:("James Otoole",None,ARCHIVE,"ambiguous",IDENTITY,
           "Forty-nine literal uninitialized candidates cannot be attributed to this unnumbered filing. An apostrophe variant is not an independent identifier.",
           "Get middle name, service, signed identifier and earlier setting from the file.",()),
    35315:("Sarah A Ott","P-1",ARCHIVE,U,ARCHIVE,
           "No literal Army candidate or evidence tying a directory namesake to the printed P-1 appointment before OSS.",
           "Check the signed appointment and prior work records.",()),
    35316:("Cecilia B Otter","Caf-5",ARCHIVE,U,ARCHIVE,
           "No literal Army candidate or date-bearing independent link to a CAF-5 employee of this exact initialized name.",
           "Find the first civilian appointment and signed prior employer.",()),
    35317:("Richard M Otter",None,ARCHIVE,U,ARCHIVE,
           "The literal Army name has a different initial, and the unnumbered filing supplies no bridge to that person.",
           "Check full signed middle name, service and dated earlier role.",()),
    OTTERSLAND:("Gerald Ottersland","T-5",OCC,H,OCC,
           "The historical account identifying Gjerulf Ottersland and the later 99th Battalion placement dates an earlier 1939 hire aboard John P. Pedersen. The Norwegian wartime shipping register corroborates the vessel, not his hiring contract. Keep the later unnamed Brooklyn shipyard separate.",
           "Seek signed crew papers to verify the hiring entity, exact role and duration; identify the later Brooklyn shipyard separately.",("ottersland","vessel","ottersland-order")),
    35323:("Paul O Ottwell","T-4",CS,CF,CS,
           "The padded shared field did not match and is recorded under a different surname elsewhere in the index. No date or civilian occupation is attributed.",
           "Compare both signed filings and distinguish Ottwell from Paul L Otwell.",()),
    35325:("Paul L Otwell","T-3",OLD,H,TEMPORAL,
           "An exact nonshared card documents January 1942 Army entry and the general office clerk category. This is not the separate Paul O Ottwell filing.",
           "Find exact civilian employer and intervening units before OSS.",()),
    OURAL:("Jose R Oural","Pvt",OCC,"confirmed",OCC,
           "The exact Army card records the Students category at entry in June 1943, before his documented May 1944 OSS activity. The university interview's catalog description does not establish a school or work contract.",
           "Find signed enrollment records or the original civilian history to identify the school and prior work.",("oural-interview",)),
    35331:("Stephen Ovary","T-5",OLD,H,TEMPORAL,
           "The exact nonshared Army entry dates to January 1942, before formal OSS establishment, and records the drafting category without naming a workplace.",
           "Find the named drafting employer and trace intervening military orders.",()),
    35332:("Alvin M Overall","M/Sgt",OLD,H,TEMPORAL,
           "The matched Army event is dated November 1945, after OSS dissolution. The date supports a later record linkage, not a pre-OSS Army posting or civilian occupation.",
           "Find original wartime accession/reenlistment documents to separate the earlier service, if any, from the post-OSS Army event.",()),
    35333:("Sven Overbo",None,OLD,H,TEMPORAL,
           "The exact comparison supports Sven I. Overbo, but the October 1945 Army event falls after OSS dissolution. It cannot establish pre-OSS work or identify the initial Army posting.",
           "Work back from the signed wartime and postwar orders rather than applying the later coded field.",()),
    35335:("Carla R Overly","Pvt",CS,CF,CS,
           "Carla is printed. The Army card tied to the protected field reads Carl and carries a late date. The difference is not corrected or treated as an alias without an independent record.",
           "Check the original signed name and reference; preserve the conflicting evidence.",()),
    35341:("Auburn E Owen","Sgt",OLD,H,TEMPORAL,
           "The exact nonshared field supports the fuller name Auburn E. Owen Jr., a May 1943 Army enlistment and a carpenter category. The Army record does not identify a business or OSS start date.",
           "Locate the signed work history and wartime transfer orders.",()),
    35342:("Charles W Owen",None,OLD,H,TEMPORAL,
           "The exact nonshared card is dated March 1946. Its connection to the indexed reference does not make its civilian category a pre-OSS occupation.",
           "Find individual wartime and postwar paperwork to date the relevant civilian work and first OSS assignment.",()),
    35403:("Owen J Owens","S/SGT",ARCHIVE,H,TEMPORAL,
           "The exact nonshared Army card documents July 1941 enlistment and a broad chauffeur/driver category, not a named fleet or employer.",
           "Find the specific driver role, employer and wartime unit before OSS.",()),
    35404:("Richard C Owens","Cpl",ARCHIVE,H,TEMPORAL,
           "The exact nonshared match supports Richard C. Owens Jr., February 1941 Army enlistment and a kitchen-work category outside private households. 'also AS' remains a separate filing note.",
           "Check the additional filing and signed civilian work history for an actual employer.",()),
    OWYANG:("Ned K Owyang",None,OCC,H,OCC,
           "The exact match gives June 1943 Army entry and a manufacturing-foreman occupation category. This does not identify a plant or negate the documented 1942 college entry.",
           "Find work records and the first OSS appointment, keeping the 1942 student record separate.",()),
    OXHOLM:("Axel H Oxholm","Lt Col",PFI_STATUS,H,PFI_STATUS,
           "The same distinctive full initialized name and specialist forest-products work recur in Commerce's 1919 and 1934 records, the February 1940 Congressional Record, and June 1942 trade press. The two later sources name the same managing-director role. The indexed rank and 1946 institutional report connect the executive to the officer, not to a precise OSS start date.",
           "Read the 'also AS' filing and signed induction documents to establish whether another civilian affiliation intervened and to date the OSS assignment.",("commerce1919","commerce1934","congress1940","builder","nga")),
}

MATCHES = {
    35246:("name_conflict","080344","098","enlistment"),
    35301:("name_agrees","090942","316","enlistment"),
    35302:("name_agrees","300642","002","enlisted_reserve_corps"),
    35312:("middle_disagreement","231142","175","enlistment"),
    35325:("name_agrees","140142","105","enlistment"),
    OURAL:("name_agrees","170643","992","enlistment"),
    35331:("name_agrees","290142","048","enlistment"),
    35332:("name_agrees","191145","244","enlistment"),
    35333:("name_agrees","131045","345","enlistment"),
    35335:("name_conflict","210945","038","enlistment"),
    35341:("name_agrees","260543","525","enlistment"),
    35342:("name_agrees","270346","405","enlistment"),
    35403:("name_agrees","150741","736","enlistment"),
    35404:("name_agrees","170241","229","enlistment"),
    OWYANG:("name_agrees","110643","592","enlistment"),
}
PADDED = {35227,35245,OSTROFF,35323}
EMPTY = {OSTHUS,35309,OTTERSLAND}
POST_OSS = {35332,35333,35342}
BANDS = {
    35227:(2,0,0),35245:(2,0,3),35246:(1,0,0),35301:(1,0,0),35302:(1,0,0),OSTROFF:(1,0,0),
    35310:(1,0,0),35312:(0,0,1),35313:(1,0,0),35314:(49,0,0),35317:(0,0,1),35325:(1,0,0),
    OURAL:(1,0,0),35331:(1,0,0),35332:(1,0,0),35333:(1,0,0),35341:(1,0,0),35342:(7,2,63),
    35403:(1,1,3),35404:(10,7,45),OWYANG:(1,0,0),
}
NOTES = {35227:"Polish Ar",35243:"aka Atna",35306:"fodler co",35312:"charge s",35404:"also AS",OXHOLM:"also AS"}
LABELS = {
    35301:("Farm hands, general farms",172),35302:("Actors and actresses",170),
    35325:("Clerks, general office",171),OURAL:("Students",304),35331:("Draftsmen",171),
    35341:("Carpenters",174),35403:("Chauffeurs and drivers, bus, taxi, truck and tractor",174),
    35404:("Kitchen workers outside private households, not elsewhere classified",172),
    OWYANG:("Foremen, manufacturing",175),
}


def box_of(k):
    return 578 if k <= 35318 else 579


def validate_baseline(db,archive):
    cohort = audit_dispositions(db,limit=120,single_attempt=True)["people"]
    if {r["source_page"]*100+r["source_row_number"] for r in cohort} != COHORT:
        raise ValueError("Recheck the remaining single-log cohort.")
    allrows = list(db.execute("""SELECT source_page*100+source_row_number,last_name,first_name,middle_name_or_initial,
                                rank_raw,archive_location,notes_raw,box_number
                                FROM source_records WHERE box_number IN (578,579)"""))
    rows = [r for r in allrows if r[0] in CASES]
    if {r[0] for r in allrows if r[7]==578} != {k for k in CASES if box_of(k)==578} or len(rows) != len(CASES):
        raise ValueError("Recheck Box 578 and the selected Box 579 locators.")
    if any((r[4],r[5],r[6] or "",r[7]) != (CASES[r[0]][1],LOC,NOTES.get(r[0],""),box_of(r[0])) for r in rows):
        raise ValueError("Recheck the printed rank, note or location.")
    comps = {r["page"]*100+r["row"]:r for r in compare(db,archive,352,354,True,True)["rows"] if r["page"]*100+r["row"] in CASES}
    if comps.keys() != MATCHES.keys() | PADDED | EMPTY:
        raise ValueError("Recheck exact and padded comparison eligibility.")
    for k,r in comps.items():
        parts = [(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
                 for m in r["matches"]]
        if (r["shared_identifier"]!=(k==35323)
                or r["comparison_basis"] != ("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
                or parts != ([MATCHES[k]] if k in MATCHES else [])):
            raise ValueError(f"Recheck compared card at {k}.")
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as stream:
        bands,n,digest = count_candidate_prefixes([r[:4] for r in rows],stream)
    if (n,digest) != (ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys() != CASES.keys()-{35306}:
        raise ValueError("Recheck the pinned archive and name survey.")
    for k,v in bands.items():
        if (v["middle_agrees"]+v["middle_not_required"],v["middle_absent"],v["middle_differs"]) != BANDS.get(k,(0,0,0)):
            raise ValueError(f"Recheck the literal name band at {k}.")
    pfi = db.execute("""SELECT a.relationship_type,a.organization_name_as_found,a.claim_confidence,c.claim_type
                       FROM affiliations a JOIN claims c USING(affiliation_id)
                       WHERE a.affiliation_id=? AND c.claim_id=?""",(_stable_id("affiliation",PFI),_stable_id("claim",PFI_CLAIM))).fetchone()
    if pfi != ("employment","Pacific Forest Industries","medium","last_civilian_pre_service"):
        raise ValueError("The reviewed Pacific Forest Industries claim changed; do not duplicate it.")


def findings(k):
    if k==OSTROFF:
        return [result("navy","U.S. Navy","Navy entry before OSS service","military_assignment","confirmed",A,
                       "Navy entry February 1942; OSS entry June 1943, according to interview","documented_prewar",
                       "Ostroff told the OSS Board he entered the Navy in February 1942 and OSS in June 1943.",
                       "The interview does not identify an immediately preceding Navy unit. Naval Command is mentioned as an OSS-entry assignment.",
                       ("ostroff-board",),start="1942-02")]
    if k==OTTERSLAND:
        return [result("ship","John P. Pedersen","Merchant-ship crew (specific duties not established)",
                       "professional_affiliation","medium",C,"Reported departure September 29, 1939; discharge date unknown","documented_prewar",
                       "A family interview names John P. Pedersen as the vessel on which Ottersland was hired for a voyage in September 1939.",
                       "The Norwegian register corroborates the ship and its historical owner, not the person’s contract or payroll employer. This was earlier than the reported Brooklyn shipyard work.",
                       ("ottersland",),("vessel","ottersland-order"),start="1939-09-29")]
    if k==OXHOLM:
        return [
            result("pfi","Pacific Forest Industries","Managing director","employment","high",A,
                   "Documented in February 1940 and June 1942; start and end dates unverified","documented_prewar",
                   "The 1940 Congressional Record and June 1942 American Builder independently identify Axel H. Oxholm as managing director of Pacific Forest Industries.",
                   "This is the latest currently documented civilian employer before wartime officer service; no source closes the gap to his initial OSS assignment.",
                   ("congress1940","builder"),("index","nga"),location=("Tacoma","Washington","United States"),last=True,field="named"),
            result("commerce","Department of Commerce","Trade commissioner investigating lumber markets",
                   "government_assignment","high",A,"Role reported in the 1919 annual report","documented_prewar",
                   "The 1919 Secretary of Commerce report names Axel H. Oxholm among trade commissioners completing lumber investigations.",
                   "A later federal directory identifies another title. The sources are dated snapshots, not proof of uninterrupted tenure.",
                   ("commerce1919",),("commerce1934","congress1940"),start="1919",location=(None,None,"United States")),
            result("commerce","Bureau of Foreign and Domestic Commerce, Department of Commerce","Chief, Lumber–Paper commodity division",
                   "government_assignment","high",A,"Listed in January 1934; appointment and separation dates unknown","documented_prewar",
                   "The January 1934 Survey of Current Business lists Oxholm as chief for Lumber–Paper in the Bureau of Foreign and Domestic Commerce.",
                   "The 1934 division listing is earlier than the documented 1940 civilian role and does not establish the immediate predecessor to OSS.",
                   ("commerce1934",),("commerce1919","congress1940"),start="1934-01",location=("Washington","District of Columbia","United States")),
        ]
    if k not in MATCHES or MATCHES[k][0]!="name_agrees" or k in POST_OSS:
        return []
    _,date,code,layout = MATCHES[k]
    day = historical_entry_date(date)
    basis = "documented_prewar" if day<"1942-06-13" or k==OURAL else "temporal_relation_uncertain"
    reserve = layout=="enlisted_reserve_corps"
    event = "Enlisted Reserve Corps entry" if reserve else "U.S. Army enlistment"
    records = []
    if k!=OURAL:  # An earlier reviewed claim already records the same enlistment.
        records.append(result("reserve" if reserve else "army-org","Enlisted Reserve Corps" if reserve else "U.S. Army",
                              event,"military_assignment","high" if basis=="documented_prewar" else "medium",A,
                              f"Recorded {day}; exact first unit and OSS date unknown",basis,
                              f"The exact nonshared Army match records {event} on {day}.",
                              ("Reserve entry does not date reporting to active duty." if reserve
                               else "Army entry alone does not date the first unit or OSS assignment."),
                              ("army",),("tech","timeline"),start=day))
    if k in LABELS:
        label,im = LABELS[k]
        records.append(result(None,None,label+" (Army civilian category)","student" if k==OURAL else "unknown","medium",A,
                              f"Category recorded {day}; civilian dates unknown",basis,
                              f"The matched Army record gives civilian category {code}: {label.lower()}.",
                              "The code gives no named school, workplace, exact duties or civilian work dates.",
                              ("army",f"code-{im}"),("tech","oural-interview") if k==OURAL else ("tech",)))
    return records


def extra_docs(page,p,idx):
    if page==352:
        return [dict(index_doc(idx,p,352,28,577),key=p+"capt-orwin",
                     locator="Printed p. 352, row 28; captain Robert J Orwin in Box 577, separate filing")]
    if page==353:
        return [
            source(p+"fred-award","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=83",
                   "OSS Mission to France awards memorandum","Office of Strategic Services","National Archives","1945-07",
                   "PDF image 83, civilian awards list; names Fred R. Ostheimer",A),
            dict(source(p+"fred-patent","https://patents.google.com/patent/US1578753A/en",
                        "Elastic steering wheel for motor vehicles","Fred R. Ostheimer","U.S. Patent Office (digitized copy)","1926-03-30",
                        "Applicant/inventor line; earlier inventor candidate, not a confirmed identity match",A),archival_identifier="US1578753A"),
            source(p+"fred-register","https://www.govinfo.gov/content/pkg/FR-1943-04-17/pdf/FR-1943-04-17.pdf#page=108",
                   "Federal Register patent list","Office of the Federal Register","GovInfo","1943-04-17",
                   "PDF image 108; original patent attribution only, not an OSS employment link",A),
            source(p+"roy-orders","https://www.archives.gov/files/research/jfk/releases/2018/104-10165-10121.pdf#page=7",
                   "Operational Group Command Special Orders No. 9","Office of Strategic Services","National Archives",None,
                   "PDF image 7; exact indexed name, grade and protected field, reassignment within OSS",A),
            dict(source(p+"ostroff-board",HOOVER,"OSS Cairo Board proceedings: Julius Ostroff interview","Office of Strategic Services",
                        "Hoover Institution Library & Archives","1944",
                        "Item LXVI, printed p. 74; Navy and OSS entry chronology, protected field withheld",A),
                 archival_identifier="Hoover digital media item 331585"),
            source(p+"ottersland",OTTERSLAND_ACCOUNT,"The unknown heroes from Operasjon Rype",None,"Fædrelandsvennen / Gjefsjøen Fjellgård",
                   "2019-04-14","Family interview section before 'Battalion 99'; crew hire and voyage, exact duties not stated",C),
            dict(source(p+"vessel",VESSEL,"M/T John P. Pedersen",None,"Krigsseilerregisteret / ARKIVET",None,
                        "Ship entry, historical name and ownership context only; not an individual crew contract",B),archival_identifier="Krigsseilerregisteret ship 15757"),
            source(p+"ottersland-order","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=127",
                   "OSS award recommendations for Norwegian Operational Group","Office of Strategic Services","National Archives",None,
                   "PDF image 127; name and grade bridge, not the earlier hire",A),
            dict(source(p+"oural-interview","https://digitalcommons.usf.edu/span_civil_war_oh/25/",
                        "Jose Oural Oral History Interview","Jose Oural; Ana María Varela-Lago, interviewer","University of South Florida Libraries",
                        "1997-03","Repository item description and identity context only, not evidence of enrollment",B),archival_identifier="S64-00017"),
        ]
    previous = {x["key"]:x for x in json.loads(PRIOR.read_text(encoding="utf-8"))["sources"]}
    return [
        source(p+"commerce1919",COMMERCE_19,"Annual Report of the Secretary of Commerce","U.S. Department of Commerce","GovInfo / FRASER",
               "1919","Printed p. 85, PDF image 87; trade commissioners' lumber investigations",A),
        source(p+"commerce1934",COMMERCE_34,"Survey of Current Business: Department of Commerce directory","Bureau of Foreign and Domestic Commerce",
               "U.S. Department of Commerce / BEA","1934-01","PDF image 2; commodity divisions and chiefs, Lumber–Paper",A),
        source(p+"congress1940",CONGRESS,"Congressional Record: House proceedings, February 21, 1940","U.S. Congress",
               "U.S. Government Printing Office / GovInfo","1940-02-21","Printed p. 1804, PDF image 84; Pacific Forest Industries managing director",A),
        dict(previous["american-builder-oxholm-b727"],key=p+"builder",source_id=_stable_id("source","american-builder-oxholm-b727")),
        dict(previous["nga-oxholm-b727"],key=p+"nga",source_id=_stable_id("source","nga-oxholm-b727")),
    ]


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate_baseline(db,archive)
    idx,army,tech,codes=official()
    fields = ("sources","organizations","affiliations","claims","person_updates","research_attempts")
    whole = dict(bundle_version="b1314-boxes578-579-v1",reviewer="Before OSS: Boxes 578 and 579 documentary recheck",
                 **{k:[] for k in fields})
    for page in (352,353,354):
        p=f"b1314-p{page}-"
        local={k:v for k,v in CASES.items() if k//100==page}
        docs = [
            dict(index_doc(idx,p,page,min(local)%100,box_of(min(local))),locator=f"Printed p. {page}, reviewed Box 578/579 lines; protected fields withheld"),
            dict(army,key=p+"army",locator="Pinned public Army file; selected protected-field and literal-name comparisons"),
            dict(tech,key=p+"tech",locator="Army card date and civilian occupation fields, distinguishing Reserve Corps entry"),
            source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
                   "National Archives",None,"Finding aid only; no original personnel jacket inspected",A),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
                   "OSS formal establishment June 1942 and dissolution effective October 1, 1945",A),
            *extra_docs(page,p,idx),
        ]
        for im in sorted({v[1] for k,v in LABELS.items() if k in local}):
            docs.append(dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                             locator=f"Code No. 30, PDF image {im}; selected civilian category"))
        orgs=[]
        if page in (353,354):
            orgs.append(existing_org(db,p+"army-org",ARMY_ID))
        if page==353:
            orgs.extend([existing_org(db,p+"reserve",RESERVE_ID),
                         existing_org(db,p+"navy","72039334-3be1-5674-b788-41418310030a"),
                         dict(key=p+"ship",canonical_name="M/T John P. Pedersen",historical_name="John P. Pedersen",
                              organization_type="merchant vessel",sector="business_and_industry",country="Norway",
                              normalization_notes="The ship is an affiliation, not a corporate employer. The register lists A/S Havtank and Helmer Staubo & Co. as ship history, not as a verified personal payroll contract.")])
        if page==354:
            orgs.extend([existing_org(db,p+"commerce","2c144ed0-23ad-5a5f-aefe-cb0473b68357"),
                         existing_org(db,p+"pfi",_stable_id("organization","pacific-forest-industries-b727"))])
        variants = {35333:["Sven I. Overbo"],35341:["Auburn E. Owen Jr."],35404:["Richard C. Owens Jr."]}
        cases = {k%100:(v[0],box_of(k),v[2],4 if k in (35245,35310) else 2,v[3],v[4],variants.get(k),v[5],
                        f"Box {box_of(k)}, {LOC}: {v[6]}",("army","hq",*v[7]),findings(k)) for k,v in local.items()}
        part=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer=whole["reviewer"])
        for doc in part["sources"]:
            if doc["key"]!=p+"nga":
                doc["access_date"]=DATE
        if page==354:
            for a in part["affiliations"]:
                if a["key"]==p+"8-1":
                    a.update(key=PFI,occupation="forest-products executive")
            for c in part["claims"]:
                if c["affiliation_key"]==p+"8-1":
                    c.update(key=PFI_CLAIM,affiliation_key=PFI)
        for attempt in part["research_attempts"]:
            k=page*100+int(attempt["key"].rsplit("-",1)[-1])
            good,missing,other=BANDS.get(k,(0,0,0))
            band=("Initial-only forename excluded from the literal full-name comparison." if k==35306 else
                  f"Literal name band: {good} compatible or initial not required, {missing} missing initial, {other} differing initial. Counts records, not people.")
            attempt.update(query_text=f"{CASES[k][0]}: printed routing; eligible exact and variant Army comparisons; dossier history and selected contemporary sources.",
                           query_variant_type="boxes578_579_documentary_recheck",rejection_reasons=CASES[k][5],research_notes=band)
        for u in part["person_updates"]:
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority in {"high","critical"}:
                u["archival_review_priority"]=priority
        for key in fields:
            whole[key].extend(part[key])
    return whole


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database",type=Path,required=True)
    p.add_argument("--army-zip",type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    args=p.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
