"""Review Box 632 and separate broadcasting jobs, commissions, and Army card categories."""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import re
import sqlite3
import subprocess

from oss_research.evidence import EvidenceBundle
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, IDENTITY, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, LOC = "2026-12-05", 632, "230/86/39/02"
P = "b1368-box632-"
OUT = ROOT / f"research/evidence-box632-closeout_batch-1368_{DATE}.json"
REVIEWER = "Before OSS: Box 632 documentary review"
BRITISH_OLD = ROOT / "research/evidence-page383-rammage-randall-review_batch-787_2026-10-13.json"
RAMSBOTHAM, RANNEY, RANSBURG, RANCOURT = 38330, 38406, 38408, 38338
CONFLICT, VERIFIED = "conflicting_sources", "documented_prewar_employer_found"
H, U, CONF = "high_confidence", "unresolved", "confirmed"
EARLY, OPEN = "documented_prewar", "temporal_relation_uncertain"
GAZETTE = "https://www.thegazette.co.uk/London/issue/37225/supplement/4172/data.pdf"
ORAL = "https://archives.chu.cam.ac.uk/wp-content/uploads/sites/2/2022/01/Ramsbotham.pdf#page=2"
FORD = "https://www.fordlibrarymuseum.gov/sites/default/files/pdf_documents/library/document/0023/002302743.pdf#page=2"
NPS = "https://www.nps.gov/articles/instructing-for-dangerous-missions.htm"
BC = "https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/"
WRRN = BC + "BC-1941/1941-10-13-BC.pdf#page=49"
WFMJ = "https://www.worldradiohistory.com/Archive-BC/BC-1939/1939-09-15-BC.pdf#page=28"
YEARBOOK = "https://www.worldradiohistory.com/Archive-BC-YB/1942/1942-BC-YB.pdf#page=170"
WAR = ("Ramsbotham recalled War Office security work after the war began and before joining the British Army. "
       "His recollection puts Army entry in 1942 or 1943; the 1974 briefing compresses the sequence and suggests Army intelligence after leaving Oxford in 1940. "
       "Do not assign a precise start or end, employment contract, OSS date or direct transfer.")
CORPS = ("The official correction places the emergency Intelligence Corps commission on 9 June 1944. "
         "The oral history recalls an earlier period in the ranks and Reconnaissance Corps training; the commission does not date that earlier service or any OSS connection.")
RAMS_MATCH = ("The official London Gazette commission matches the full expanded name and the original protected officer field. "
              "The Churchill oral history and Ford Library briefing identify the same British career; the index entry does not establish a U.S. appointment.")
RAN_MATCH = ("The National Park Service account identifies James F. Ranney by exact name, Army Signal Corps training and OSS radio work. "
             "Contemporary industry sources link the same Ohio engineer across WFMJ and WRRN; a November 1946 item supplies the exact middle initial and Army captain rank.")

# Actual collection time is recorded for each profile. Counts below refer to prior attempts.
CASES = {
    38325: ("Tommie I Rammage","Sgt",3,"conflicting",CONFLICT,("army-data",),
            "The same protected value is printed for Rammage and Remmage in separate boxes. The Army comparison yields no entry; neither file is merged or given a namesake's occupation.",
            "Compare both original folders side by side, including signatures and original service papers."),
    38326: ("Regina T Ramold","CAF-4",3,U,ARCHIVE,(),
            "The civilian grade gives no occupation or prior employer; no independently matched earlier appointment is available.",
            "Find earlier payroll, appointment or application records with the full name and locality."),
    38327: ("Rosa C Ramos","Pvt",3,U,IDENTITY,("army-data",),
            "The optional padded comparison gives a different Army name. This does not determine the indexed person's identity, branch or civilian occupation.",
            "Check the original filing and affiliation before using any Army or other candidate."),
    38328: ("Nick E Ramoundos","Cpl",3,H,TEMPORAL,("army-data","code-172"),
            "Exact Army name and nonshared field establish the September 1942 entry and a non-household cook code. No business, customer or OSS transfer is documented there.",
            "Find any named kitchen employer and signed first OSS posting; do not use contemporary same-name businesses."),
    38329: ("Jack E Ramsberger","1st Lt",3,U,ARCHIVE,("army-data",),
            "No bounded padded Army comparison matched. Several Ramsberger and Rensberger leads do not agree in name or generation.",
            "Locate the officer's commission, earlier workplace and official identity."),
    RAMSBOTHAM: ("Peter E Ramsbotham","Maj",3,CONF,TEMPORAL,("gazette","oral","ford"),
            RAMS_MATCH,"Find the British service dossier and OSS liaison reference; establish the capacity and date of any cooperation."),
    38331: ("Charles F Ramsdell","Pvt",5,H,TEMPORAL,("army-data","code-304"),
            "Exact July 1944 Army intake with the amended student code; an institution, degree and OSS entry date are absent.",
            "Find the named school, complete Army orders and date of OSS entry."),
    38332: ("Howard H Ramsey","",3,U,ARCHIVE,("army-data",),
            "No bounded padded Army match; neither the source nor same-name results establish a branch or civilian employer.",
            "Read the full original index jacket and compare signed service and employment records."),
    38333: ("James W Ramsey","",3,U,ARCHIVE,(),
            "An unranked common name without a protected field does not support a particular occupational biography.",
            "Obtain two corroborating identifiers from the personnel file before using civilian records."),
    38334: ("Kenneth S Ramsey","Pfc",3,H,TEMPORAL,("army-data","code-172","timeline"),
            "Exact Army entry on 3 June 1942 and a fruit-farm-hand code. The date predates formal OSS but not the COI; a particular farm or transfer remains unproved.",
            "Confirm the farm employer, first unit and whether there was COI or OSS service before a formal transfer."),
    38335: ("Marie E Ramsey","Sgt",3,U,ARCHIVE,(),
            "The alphanumeric field was not treated as a zero-padded Army number. Same-name wartime hits do not establish the sergeant's first unit or employer.",
            "Verify the original prefix, branch and earlier employment statement."),
    38336: ("Winters P Ramsey","Pfc",3,H,TEMPORAL,("army-data","code-172","timeline"),
            "The matched April 1942 Army entry and general-farmer code establish no named farm or ownership. The clipped Certificat note is not decoded.",
            "Inspect the full certificate and earlier livelihood records, then establish the first OSS or COI date."),
    38337: ("Elvira L Ramthum","",3,U,ARCHIVE,(),
            "The printed Ramthum is retained. Alternative spellings are search leads only; Record is not a previous occupation.",
            "Find the full file cross-reference, contemporary spelling, locality and appointment."),
    RANCOURT: ("Philip L Rancourt","Sgt",3,H,ARCHIVE,("army-data",),
            "The exact-field October 1946 Army entry is after OSS dissolution. It can help identify this sergeant filing, but is not a pre-OSS assignment and does not establish an earlier civilian job or a bridge to the lieutenant filing.",
            "Check the sergeant's earlier service and original work papers; compare with the lieutenant's commission without merging."),
    38339: ("Philip L Rancourt","2nd Lt",3,U,IDENTITY,(),
            "The nearby sergeant has the same name but a separate filing. The date on that Army card is post-OSS and cannot be shared with this officer.",
            "Obtain a commissioning record or direct dossier cross-reference before identifying the two filings as one person."),
    38340: ("Henry J Rand","Maj",3,U,ARCHIVE,(),
            "Rank plus a common surname does not corroborate any earlier War Department or business namesake.",
            "Find the original commission, branch and dated civilian record."),
    38341: ("Frank J Randall","Pvt",3,H,TEMPORAL,("army-data","code-174"),
            "The October 1942 card is Army reserve enrollment; the broad machine-shop group gives no named shop or evidence of separate activation.",
            "Find original activation orders, named shop and OSS assignment date."),
    38342: ("Gale M Randall","Pvt",3,H,TEMPORAL,("army-data","code-174"),
            "The December 1942 card is Army reserve enrollment, with a broad construction category. This does not identify a trade, employer or active-duty date.",
            "Find activation, actual civilian contractor and first OSS paperwork."),
    38343: ("John R Randall","1st Lt",3,U,ARCHIVE,(),
            "No jointly corroborated name, officer grade and prior job was verified; the neighboring Randall entries have distinct given names.",
            "Find the officer's original appointment and independent civilian corroboration."),
    38344: ("Kenneth C Randall","Pvt",3,H,TEMPORAL,("army-data","code-175"),
            "May 1943 Army entry and a broad surveying crew classification. It does not establish a licensed surveyor, engineering firm or OSS predecessor.",
            "Find the survey employer, early Army unit and dated OSS entry."),
    38345: ("Margaret A Randall","",3,U,ARCHIVE,(),
            "The common name and incomplete fields do not support transferring civilian work from a namesake.",
            "Obtain full identity, a locality and a signed employer or appointment statement."),
    38346: ("Ruth E Randall","CAF-5",3,U,ARCHIVE,(),
            "The civilian grade does not name a federal office, prior industry or occupation. No corroborated namesake fit.",
            "Seek the signed appointment and previous employment section of the personnel file."),
    38401: ("Joseph J Randazza","Cpl",3,H,TEMPORAL,("army-data","code-171"),
            "Exact September 1942 Army entry and a stenographer-or-typist category. Postwar industry namesakes do not establish this person's prior employer.",
            "Locate the named office and unit, and the first OSS appointment."),
    38402: ("James L Randles","Cpl",3,U,ARCHIVE,("army-data",),
            "No exact match appeared in the Army comparison. Do not borrow occupation or service from Randles or Randle namesakes.",
            "Inspect the original protected field, military branch and prior employment declaration."),
    38403: ("Dorothy G Randolph","CAF-5",3,U,ARCHIVE,(),
            "The original note is clipped to photogra. It might label a document in the jacket; it is not evidence of a civilian photographer occupation.",
            "Read the full note and signed appointment, then search any actual employer or locality."),
    38404: ("Stephen T Randolph","T/5",3,H,TEMPORAL,("army-data","code-304"),
            "The May 1943 Army entry contains an amended student code; it does not identify a school, degree or first OSS date.",
            "Find signed papers giving the named school and initial assignments."),
    38405: ("Richard A Rankin","",3,U,ARCHIVE,("army-data",),
            "The optional padded search finds no Army record. The clipped Record label does not distinguish same-name people or denote a prior institution.",
            "Find the original referenced record and seek branch and employment corroboration."),
    RANNEY: ("James F Ranney","Capt",6,H,VERIFIED,("nps","wfmj","wrrn","directory","march","november","timeline"),
            RAN_MATCH,"Seek the induction-date and employer declaration, and date any KPAC job before classifying the last civilian employer."),
    38407: ("Filomena C Rano","CAF-5",3,U,ARCHIVE,(),
            "A distinctive name and grade do not corroborate a prior employer, nationality or maiden-name variant.",
            "Check the full application and dated work record, then search directories for the confirmed locality."),
    RANSBURG: ("Josephine E Ransburg","CAF-3",3,U,ARCHIVE,("powwow","achimore"),
            "A February 1943 alumni notice and a later obituary give a specific Navy-era namesake lead. Neither identifies this indexed civilian appointment or establishes that the candidate's education or military service belongs to the OSS profile.",
            "Compare the original civilian appointment with Washington State College and Navy reserve records for Josephine Ransburg Yates; do not import candidate education or postwar work."),
    38409: ("Paul B Ranslow","1st Lt",3,U,ARCHIVE,(),
            "Available near names do not jointly match the initials, commission and OSS association.",
            "Find the lieutenant's original service orders and documented civilian work history."),
}
NOTES = {38328:"One fold",38330:"Record",38336:"Certificat",38337:"Record",38403:"photogra",38405:"Record"}
ENTRY, RESERVE, M, X = "enlistment", "enlisted_reserve_corps", "name_agrees", "name_conflict"
ARMY = {
    38328: ("1942-09-22","226",ENTRY,"Cooks outside private households",172),
    38331: ("1944-07-18","992",ENTRY,"Student",304),
    38334: ("1942-06-03","315",ENTRY,"Fruit farm hands",172),
    38336: ("1942-04-25","306",ENTRY,"General farmers",172),
    38341: ("1942-10-01","678",RESERVE,"Machine shop and related occupations, not elsewhere classified",174),
    38342: ("1942-12-07","532",RESERVE,"Construction occupations, not elsewhere classified",174),
    38344: ("1943-05-29","787",ENTRY,"Chainmen, rodmen, and axmen in surveying",175),
    38401: ("1942-09-17","137",ENTRY,"Stenographers and typists",171),
    38404: ("1943-05-26","992",ENTRY,"Student",304),
}
PADDING = {38327,38329,38332,38405,38406}
NO_HITS = {38325,38329,38332,38402,38405,38406}
SPECIAL = {38327:(X,"291145","499",ENTRY), RANCOURT:(M,"021046","000",ENTRY)}
OLD_STATUS = {38325:CONFLICT,RANNEY:"completed"}


def verify_inputs(db, archive, gazette):
    rows = db.execute("""SELECT source_page,source_row_number,display_name,COALESCE(rank_raw,''),COALESCE(notes_raw,''),archive_location
                         FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    if rows != [(*divmod(k,100),v[0],v[1],NOTES.get(k,""),LOC) for k,v in CASES.items()]:
        raise ValueError("Recheck printed Box 632 bounds and as-indexed values.")
    candidates = {r["page"]*100+r["row"]:r for r in compare(db,archive,383,384,True,True)["rows"]
                  if r["page"]*100+r["row"] in CASES}
    expected = {k:(M,datetime.fromisoformat(d).strftime("%d%m%y"),code,layout) for k,(d,code,layout,*_) in ARMY.items()} | SPECIAL
    if set(candidates) != set(expected)|NO_HITS:
        raise ValueError("Recheck which Box 632 entries have comparable protected fields.")
    for k,v in candidates.items():
        matches = [(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],
                    m["private_card_context"]["layout"]) for m in v["matches"]]
        kind = "seven_digit_zero_padded_lead" if k in PADDING else "exact_eight_digit"
        if (v["comparison_basis"],v["shared_identifier"],matches) != (kind,k==38325,[expected[k]] if k in expected else []):
            raise ValueError(f"Recheck Army comparison at {divmod(k,100)}.")
    field, = db.execute("SELECT serial_number_normalized FROM source_records WHERE source_page=383 AND source_row_number=30").fetchone()
    body = subprocess.check_output(["pdftotext",str(gazette),"-"],text=True)
    # The scan's embedded OCR reads the printed 9th as gth.
    pattern = (r"Peter Edward RAMSBOTHAM\s*\("+re.escape(field or "")+
               r"\) is granted an Immediate Emerg\. Commn\.\s+from the ranks in the rank of 2nd Lt\., [9g]th June 1944")
    if not field or not re.search(pattern,body,re.I):
        raise ValueError("Recheck Gazette match privately against the official commission.")


def roles(k):
    if k == RANNEY:
        return [
            result("wfmj","WFMJ","Radio station engineer","employment","high",C,
                   "On staff in September 1939; former by autumn 1941",EARLY,
                   "The September 1939 opening report names James Ranney on the engineering staff of WFMJ in Youngstown. The 1941 WRRN staff announcement describes him as formerly of WFMJ.",
                   "The WFMJ job precedes WRRN. No exact hiring or departure date is documented.",
                   ("wfmj","wrrn"),("nps","november"),start="1939-09",location=("Youngstown","Ohio","United States"),field="named"),
            result("wrrn","WRRN","Chief engineer","employment","high",C,
                   "Announced autumn 1941; listed as of 1 January 1942; ending unknown",EARLY,
                   "The October 1941 station announcement names Ranney as head of engineering at WRRN in Warren, and the January 1942 directory lists J. F. Ranney as chief engineer.",
                   "This is the latest dated civilian job verified before his Army service. The March 1946 trade note names both Ohio stations; a November note adds undated KPAC. Neither the exact induction date nor the intervening KPAC chronology is established, so WRRN is not marked as the last civilian employer.",
                   ("wrrn","directory","march"),("nps","november"),start="1941-10",location=("Warren","Ohio","United States"),field="named"),
        ]
    if k == RAMSBOTHAM:
        return [
            result("magdalen","Magdalen College, Oxford","Student","student","high",A,
                   "At Oxford in 1938; departure reported as 1940",EARLY,
                   "Ramsbotham recalled being at Oxford in 1938. The Ford Library briefing names Magdalen College and reports that he left the university in 1940.",
                   "Attendance, not employment. The sources do not establish his exact matriculation date or a degree award.",
                   ("oral","ford"),("gazette",),end="1940",location=("Oxford","England","United Kingdom")),
        ]
    if k not in ARMY:
        return []
    day,code,layout,label,page = ARMY[k]
    reserve = layout==RESERVE
    early = k in (38334,38336)
    org = "Enlisted Reserve Corps" if reserve else "U.S. Army"
    return [
        result("reserve" if reserve else "army",org,"Army reserve entry (activation unknown)" if reserve else "Army enlistment (unit unknown)",
               "military_assignment","high" if early else "medium",A,
               "Exact recorded Army entry date",EARLY if early else OPEN,
               f"The matched Army card records {org} entry on {day}.",
               ("The Army date precedes formal OSS but not COI. No direct transfer, unit or first COI date is established."
                if early else "The card does not date the first OSS entry or any separate activation."),
               ("army-data","tech"),("timeline",) if early else (),start=day),
        result(None,None,label+" (Army civilian category)","student" if code=="992" else "unknown","medium",A,
               "Category at Army intake; earlier dates unknown",EARLY if early else OPEN,
               f"The Army entry records civilian code {code}: {label}.",
               "The intake code does not establish a named school or employer, dates of a civilian job, or that a farm was owned.",
               ("army-data",f"code-{page}")),
    ]


def documents(p,page):
    idx,army,tech,codes = official()
    first,last = (25,46) if page==383 else (1,9)
    docs = [dict(index_doc(idx,p,page,first,BOX),locator=f"Printed p. {page}, rows {first}–{last}; Box 632; protected fields withheld"),
            dict(army,key=p+"army-data",locator=f"Printed page {page} Box 632 Army field comparisons"),
            dict(tech,key=p+"tech",locator="Physical images 44–46; standard enlistment and Enlisted Reserve Corps formats")]
    for image in sorted({v[4] for k,v in ARMY.items() if k//100==page}):
        docs.append(dict(codes,key=p+f"code-{image}",stable_url=codes["stable_url"]+f"#page={image}",
                         locator=f"Physical codebook image {image}"+("; amended civilian Code No. 30" if image==304 else "")))
    specs = [
        ("timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,"COI begins July 1941; OSS begins June 1942 and ends October 1945",A)
    ]
    if page==383:
        specs += [
            ("gazette",GAZETTE,"Supplement to the London Gazette, 17 August 1945","Army Council","The London Gazette",
             "1945-08-17","Issue 37225, printed p. 4172, Intelligence Corps; corrected commission effective 9 June 1944",A),
            ("oral",ORAL,"British Diplomatic Oral History Programme: Sir Peter Ramsbotham","Malcolm McBain; Peter Ramsbotham",
             "Churchill Archives Centre","2001-01-09","Transcript pp. 2–4; Oxford, War Office and wartime Army recollection",B),
            ("ford",FORD,"Biography: Sir Peter Ramsbotham, in April 30, 1974 meeting materials",
             "Department of State","Gerald R. Ford Presidential Library","1974-04","Box 65, PDF image 2; education and brief military summary",A),
        ]
    else:
        specs += [
            ("nps",NPS,"Instructing for Dangerous Missions","John Whiteclay Chambers II","National Park Service",None,
             "Communications School section; Ranney's 8 January 2005 interview, note 158",B),
            ("wfmj",WFMJ,"WFMJ Youngstown debut and station staff",None,"Broadcasting","1939-09-15",
             "Printed p. 28; WFMJ engineering staff at the September opening",C),
            ("wrrn",WRRN,"New WRRN Personnel, Warren, O., Is Picked",None,"Broadcasting","1941-10-13",
             "Printed p. 49; WRRN engineering staff and prior WFMJ service, name printed Raney",C),
            ("directory",YEARBOOK,"Directory of Broadcasting Stations of the United States",None,"Broadcasting Yearbook","1942",
             "PDF image 170; Ohio, Warren, WRRN staff column, data corrected to 1 January 1942",C),
            ("march",BC+"BC-1946/1946-03-04-BC.pdf#page=59","Technical: Ranney's appointment at WPIK",None,"Broadcasting","1946-03-04",
             "Printed p. 59; recently released from the armed forces and previously with WRRN and WFMJ",C),
            ("november",BC+"BC-1946/1946-11-18-BC.pdf#page=68","Technical: Ranney's promotion at WPIK",None,"Broadcasting","1946-11-18",
             "Printed p. 68; former stations, undated KPAC, and Signal Corps captain",C),
            ("powwow","https://content.libraries.wsu.edu/digital/api/collection/powwows/id/9103/download","The Powwow, February 1943",
             "Washington State College Alumni Association","Washington State University Libraries","1943-02",
             "Printed p. 5, Josephine Ransburg Yates, class of 1938; candidate only",C),
            ("achimore","https://archives.starbulletin.com/2005/09/17/business/story3.html","Business owner was reservist in WWII",
             "Star-Bulletin staff","Honolulu Star-Bulletin","2005-09-17","Josephine Ransburg Achimore; wartime Navy reserve, no OSS linkage; candidate only",C),
        ]
    docs.extend(source(p+k,*args) for k,*args in specs)
    return docs


def revise_british(db,b):
    p = P+"383-"
    older = json.loads(BRITISH_OLD.read_text(encoding="utf-8"))
    for d in older["organizations"]:
        b["organizations"].append(existing_org(db,d["key"],d["organization_id"]))
    for a in older["affiliations"]:
        war = "war-office" in a["key"]
        b["affiliations"].append(dict(a,start_date=None if war else "1944-06-09",
            end_date=None if war else "1945",date_precision="Undated wartime sequence" if war else "Exact commission effective date; recalled headquarters work through 1945",
            role_title="Security work" if war else "Intelligence Corps commission and later wartime service",
            identity_confidence=CONF,research_notes=WAR if war else CORPS))
    for c in older["claims"]:
        if c["person_id"] != older["affiliations"][0]["person_id"]:
            continue
        identity = c["claim_type"]=="identity"
        war = "war-office" in c["key"]
        refs = ("index","gazette","oral","ford") if identity else ("oral","ford") if war else ("gazette","oral")
        statement = ("The indexed Peter E. Ramsbotham is Peter Edward Ramsbotham of the British Army Intelligence Corps."
                     if identity else "Ramsbotham recalled security work at the British War Office before Army service."
                     if war else "The corrected Gazette notice dates Ramsbotham's Intelligence Corps commission to 9 June 1944.")
        b["claims"].append(dict(c,claim_text=statement,evidence_excerpt=None,evidence_paraphrase=statement,
            identity_match_assessment=RAMS_MATCH,match_notes=RAMS_MATCH,temporal_assessment=WAR if war else CORPS,
            source_quality=B if war else A,claim_confidence="confirmed" if identity else "high",
            sources=[dict(source_key=p+k) for k in refs]))


def org(p,key,name,city,region,kind,sector,country,notes):
    return dict(key=p+key,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
                city=city,state_or_region=region,country=country,normalization_notes=notes)


def build(db,archive,gazette,started,completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Completion precedes review.")
    db.execute("PRAGMA temp_store=MEMORY")
    verify_inputs(db,archive,gazette)
    bundle = {k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    for page in (383,384):
        p = P+str(page)+"-"
        orgs = [existing_org(db,p+"army",ARMY_ID)]
        if page==383:
            orgs += [existing_org(db,p+"reserve","22e40bd6-d828-55e5-a17b-ea489758709a"),
                     org(p,"magdalen","Magdalen College, Oxford","Oxford","England","university college","academia_and_research",
                         "United Kingdom","College within Oxford, not a separate university or an employer in this case.")]
        else:
            orgs += [org(p,"wfmj","WFMJ (Youngstown)","Youngstown","Ohio","radio station","journalism_and_media",
                         "United States","Period radio station; not a later television employer or the newspaper."),
                     org(p,"wrrn","WRRN (Warren)","Warren","Ohio","radio station","journalism_and_media",
                         "United States","Period Warren radio station operated by Nied & Stevens. The October 1941 announcement and directory locate it in Warren; not a modern station or the separate Marion station.")]
        cases = {k%100:(name,BOX,OLD_STATUS.get(k,ARCHIVE),n,identity,status,None,note,"Box 632: "+follow,refs,roles(k))
                 for k,(name,_,n,identity,status,refs,note,follow) in CASES.items() if k//100==page}
        b = assemble(db,started,completed,documents(p,page),orgs,cases,prefix=p,reviewer=REVIEWER,page=page)
        for a in b["research_attempts"]:
            k = page*100+int(a["key"].rsplit("-",1)[1])
            name,_,_,_,_,refs,note,_ = CASES[k]
            detail = "; ".join(refs) if refs else "printed index and existing candidate assessment"
            a.update(query_text=f'Box 632 documentary review: "{name}"; {detail}',query_variant_type="box632_documentary_review",
                     rejection_reasons=note,candidate_sources_rejected=int(k in (38325,38327,38329,38338,38339,38402,38403,RANSBURG)))
        for u in b["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"] = db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        for k in bundle:
            bundle[k].extend(b[k])
    revise_british(db,bundle)
    for doc in bundle["sources"]:
        doc["access_date"] = DATE
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,**bundle)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--gazette",type=Path,required=True,help="Official London Gazette issue 37225, page 4172")
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.gazette,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
