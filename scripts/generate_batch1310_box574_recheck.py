"""Replay Box 574 documentary research on the Batch 1309 checkpoint."""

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
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, HQ, IDENTITY, OLD, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE = "2026-12-03"
OUT = ROOT / f"research/evidence-box574-recheck_batch-1310_{DATE}.json"
BOX, PAGES, LOC = 574, (350,351), "230/86/37/07"
CONFLICT, PREWAR = "conflicting_sources", "documented_prewar_employer_found"
THOMAS, CHARLES, ALAN, CORNELIA, DERMOT, RAY, ROBERT = 35034,35035,35037,35039,35040,35043,35045
JO, PAUL, ONTHANK, ETIENNE = 35102,35103,35104,35105
DARTMOUTH = "https://archives-manuscripts.dartmouth.edu/agents/people/2064"
PAPERS = "https://archives-manuscripts.dartmouth.edu/repositories/2/resources/2894"
GOV = "https://www.govinfo.gov/content/pkg/GOVPUB-PR32_4600-33e5253c6cc8facd1d38a8ea0d846523/html/GOVPUB-PR32_4600-33e5253c6cc8facd1d38a8ea0d846523.htm"
FAMILY = "https://lims.minneapolismn.gov/download/Agenda/1263/2025/PLAN11707_103514thAveSE_StaffReportwithattachments.pdf"
BANK = "https://www.loc.gov/item/17028197/"

# Printed name/rank, prior status/attempt counter, reviewed identity/status, evidence and next action.
CASES = {
    35027:("George Y Onada",None,ARCHIVE,2,"unresolved",ARCHIVE,
           "No literal Army name-band entry. Onada and Onoda results do not link the printed Y to this wartime file; a prominent near-name soldier is not a match.",
           "Check signed name, original assignment and pre-OSS work.",()),
    35028:("Roger OnaHary","Capt",ARCHIVE,2,"unresolved",ARCHIVE,
           "The original runs the name together as OnaHary. Onahary and Ona Hary searches do not verify the captain's branch, nationality or earlier work. The literal Army band is empty.",
           "Find the signed name and commissioning service; do not split the surname or infer nationality.",()),
    35029:("Jose V Onativia",None,ARCHIVE,2,"ambiguous",IDENTITY,
           "The official Harvard athletics list gives a José V. Oñativia, while the prewar social directory includes an initialized junior namesake. Neither establishes this wartime filing. No literal Army entry.",
           "Verify full signed name, suffix if any, birth year and dated wartime assignment.",("onativia",)),
    35030:("Marie A Onativia","Caf-2",ARCHIVE,2,"unresolved",ARCHIVE,
           "Onativia and Oñativia results did not establish a CAF-2 appointment or an earlier workplace. A surname link to the adjacent Jose V entry is not an identity bridge.",
           "Verify exact signed name, civilian grade and prior office or employer.",()),
    35031:("George S Ondreas","COX",ARCHIVE,2,"unresolved",ARCHIVE,
           "The original says COX. A leading-zero trial on the short protected field and the literal Army name band each returned no hit. The Army file cannot rule out naval service.",
           "Request the naval service number and first assignment from the signed file; check a branch muster only after the branch is known.",("tech",)),
    35032:("Everett C Oneal","Lt",ARCHIVE,2,"ambiguous",IDENTITY,
           "One compatible enlisted candidate and three different-initial Army records do not establish a match to the lieutenant. Exact and O'Neal variant searches did not bridge the rank or timing.",
           "Compare signed commission and preceding service, not the enlisted candidate's work on name alone.",()),
    35033:("Kelly Oneal",None,ARCHIVE,2,"unresolved",ARCHIVE,
           "No literal Army band entry, and Kelly O'Neal results supply no independent personnel-file linkage or dated former job. Do not infer a first-name expansion.",
           "Verify signed first name, protected reference and first wartime assignment.",()),
    THOMAS:("Thomas Oneal","T-4",OLD,2,"high_confidence",TEMPORAL,
            "The nonshared exact field links the March 27, 1944 Army card amid 24 literal names. The civilian code covers stenographers and typists; neither employer nor particular duties are recorded.",
            "Find first OSS orders and the civilian-job schedule in the signed application.",("tech","code-171")),
    CHARLES:("Charles K Oneil","Cpl","occupation_only_found",2,"high_confidence",TEMPORAL,
             "The nonshared Army field reaches Charles K with a doubled final L. Dartmouth independently names the full Charles Kendall O’Neill, his OSS service, inter-American assignment and papers from the Ecuador rehabilitation program. The institutional and Army evidence distinguish the candidate from other Charles O’Neills.",
             "Request dated assignment and pay records for the inter-American work and OSS accession. The exact status of the May 1944 Army record and the family account’s late 1943 date remain open.",
             ("tech","charles","papers","agency","charles-family")),
    35036:("William F Oneil",None,ARCHIVE,2,"ambiguous",IDENTITY,
           "Seven initialized literal Army candidates (and four missing initials) do not establish a match. The same initial on the separately printed Oneill row is not sufficient to merge them.",
           "Compare signed papers for rows 36 and 46 before deciding whether either has a reliable civilian career match.",()),
    ALAN:("Alan L Oneill",None,CONFLICT,4,"conflicting",CONFLICT,
           "The exact protected field reaches the incompatible Bruce W Johnson entry. An Alan surname-band lead has a different middle initial. Neither establishes an earlier affiliation for Alan L Oneill.",
           "Check the original written reference and signed name; publish no Army date or civilian code from the mismatched card.",("tech",)),
    35038:("Charles B Oneill",None,ARCHIVE,2,"ambiguous",IDENTITY,
           "No exact-field hit. The single B-compatible literal Army name and two uninitialized candidates lack an independent OSS bridge and are not the documented Charles K. case.",
           "Request the signed full name, original reference and earliest OSS duty.",("tech",)),
    CORNELIA:("Cornelia Oneill",None,"completed",2,"high_confidence",TEMPORAL,
              "The prior identity is supported by the obituary's full name and explicit OSS service. A family narrative points to student-exchange work before OSS, but its 'Institute of International Affairs' wording has not been matched independently to an appointment. A marriage link is not employer evidence.",
              "Find the original OSS application and employment card or education-exchange correspondence documenting the program and paying institution. Keep Smith College and the University of Minnesota as student affiliations only.",
              ("cornelia","cornelia-family","agency")),
    DERMOT:("Dermot M Oneill",None,PREWAR,2,"probable",PREWAR,
            "The Washington Post obituary supports the candidate's Shanghai police and Tokyo Embassy work. The research did not find a new archival bridge to this OSS filing; later accounts of Army service do not resolve that problem.",
            "Check signed OSS jacket or cross-reference against British diplomatic or police personnel records before upgrading the probable identity.",
            ("dermot",)),
    35041:("Ellen M Oneill","Caf-5",ARCHIVE,2,"unresolved",ARCHIVE,
           "No literal Army candidate. Ellen O'Neill and Ellen Oneil leads did not provide a usable first OSS date or establish the CAF-5 filing's earlier employer.",
           "Check full signed name and the original civilian appointment.",()),
    35042:("Lucille M Oneill","Caf-3",ARCHIVE,2,"unresolved",ARCHIVE,
           "Only one different-initial literal Army record; same-name leads did not establish a unique wartime job or the civilian grade.",
           "Check full name, previous work and CAF-3 appointment.",()),
    RAY:("Ray B Oneill","T-5",OLD,2,"high_confidence",TEMPORAL,
         "The October 29, 1942 Army card agrees on name and the nonshared field. The student category identifies neither a particular school nor a last civilian employer.",
         "Verify school, first unit and accession dates from separately dated evidence.",("tech","code-304")),
    35044:("Richard W Oneill",None,ARCHIVE,2,"ambiguous",IDENTITY,
           "The decorated World War I namesake and common Army name bands do not connect by independent markers to the unnumbered OSS filing. The Army survey contains two W-compatible records and two without an initial.",
           "Find signed middle name, birth year and prior wartime appointment before choosing among candidates.",()),
    ROBERT:("Robert G Oneill","Cpl",OLD,2,"high_confidence",TEMPORAL,
            "The nonshared exact field and literal name link the May 20, 1943 Army entry. The civilian code is the residual category for managers and officials, not an organization or specific managerial position.",
            "Find the original signed work and unit history rather than assigning an industry from the residual group.",("tech","code-171")),
    35046:("William F Oneill",None,ARCHIVE,2,"ambiguous",IDENTITY,
           "The original preserves the double L. Ten compatible and three uninitialized literal Army cards are unbridged to the filing. Keep this separate from the single-L William F Oneil.",
           "Compare signed identity fields for rows 36 and 46 and obtain a dated prior affiliation.",()),
    35101:("Walter Oney",None,ARCHIVE,2,"ambiguous",IDENTITY,
           "There is one literal Army name; the short field as a padded lead was unmatched. The Korean-era namesake and the candidate card do not establish this OSS filing.",
           "Verify whether the printed field is an officer reference; compare signed identifying and assignment records.",("tech",)),
    JO:("Jo K Ong","S/Sgt",OLD,2,"high_confidence",TEMPORAL,
        "The nonshared exact field links the August 5, 1942 Enlisted Reserve Corps entry and wholesale management category. It is not evidence of a particular employer, store, or start of active duty.",
        "Verify activation, organization and signed earlier work; do not infer Joe or an employer from the occupation group.",("tech","code-171")),
    PAUL:("Paul J Onofer",None,OLD,2,"high_confidence",TEMPORAL,
          "The exact nonshared card records December 2, 1942 Army entry. The civilian category covers electroplating, galvanizing and related work, without naming a plant or defining the exact duties.",
          "Locate the prior employer and first posting from signed independent records.",("tech","code-173")),
    ONTHANK:("Arthur H Onthank","Col",PREWAR,4,"high_confidence",PREWAR,
             "The rare Arthur Heath Onthank name matches the War Department record and A. Heath Onthank's 1917 National Shawmut Bank research publication. The official history places him on a military committee by July 1942; it does not establish his first OSS duty or a transfer from that committee.",
             "Check War Department military activation and OSS appointment orders. Keep the earlier banking publication affiliation separate from his documented civilian War Department position.",
             ("bank","bank-copy","nps")),
    ETIENNE:("Etienne Oostendorp",None,ARCHIVE,2,"high_confidence",ARCHIVE,
             "The earlier 1945 State Department letter is catalogued under a specific CIA document number, but its old public link now redirects. The November 1945 institutional history is too late to establish a predecessor and does not assign its Netherlands Intelligence Services role to Etienne. The alternative local-history identity cannot be bridged.",
             "Reopen the 1945 letter by document number and obtain a dated signed Dutch or OSS personnel record. Do not assign nationality, employer or a start date from the postwar source alone.",
             ("oost-church","oost-letter")),
    35106:("Henry Oosthoer","T-5",ARCHIVE,2,"unresolved",ARCHIVE,
           "No exact Army field hit or literal name-band result. The printed Oosthoer is clear; Oosthoek is only a search variant.",
           "Confirm signed spelling, enlistment branch and pre-OSS affiliation without substituting a near-name career.",("tech",)),
}

MATCHES = {
    THOMAS:("name_agrees","270344","137","enlistment"),
    CHARLES:("name_conflict","100544","006","enlistment"),
    ALAN:("name_conflict","110144","992","enlistment"),
    RAY:("name_agrees","291042","992","enlistment"),
    ROBERT:("name_agrees","200543","097","enlistment"),
    JO:("name_agrees","050842","073","enlisted_reserve_corps"),
    PAUL:("name_agrees","021242","674","enlistment"),
}
PADDED={35031,35101}
EXACT=set(MATCHES)|{35038,35106}
BANDS={35032:(1,0,3),35034:(24,0,0),35035:(0,3,30),35036:(7,4,78),35037:(0,0,1),
       35038:(1,2,80),35042:(0,0,1),35043:(2,0,1),35044:(2,2,23),35045:(2,1,67),
       35046:(10,3,135),35101:(1,0,0),35102:(1,0,0),35103:(1,0,0)}


def validate_baseline(db, archive):
    candidates=audit_dispositions(db,limit=100,single_attempt=True)["people"]
    if {r["source_page"]*100+r["source_row_number"] for r in candidates if r["box_number"]==BOX}!={k for k,v in CASES.items() if v[2]==OLD}:
        raise ValueError("Recheck the Box 574 single-log cohort.")
    rows=list(db.execute("""SELECT source_page*100+source_row_number,last_name,first_name,middle_name_or_initial,
                           rank_raw,archive_location,notes_raw FROM source_records WHERE box_number=?""",(BOX,)))
    if {r[0] for r in rows}!=CASES.keys() or len(rows)!=26:
        raise ValueError("Recheck Box 574 membership.")
    if any((r[4],r[5],r[6] or "")!=(CASES[r[0]][1],LOC,"") for r in rows):
        raise ValueError("Recheck printed ranks, location, and notes.")
    checks={r["page"]*100+r["row"]:r for r in compare(db,archive,*PAGES,True,True)["rows"] if r["page"]*100+r["row"] in CASES}
    if checks.keys()!=EXACT|PADDED:
        raise ValueError("Recheck the exact and padded comparison cohort.")
    for k,r in checks.items():
        hits=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],
               m["private_card_context"]["layout"]) for m in r["matches"]]
        if (r["shared_identifier"] or r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
                or hits!=([MATCHES[k]] if k in MATCHES else [])):
            raise ValueError(f"Recheck protected comparison at {k}.")
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as stream:
        bands,n,digest=count_candidate_prefixes([r[:4] for r in rows],stream)
    if (n,digest)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=CASES.keys():
        raise ValueError("Recheck the pinned Army name survey.")
    for k,v in bands.items():
        if (v["middle_agrees"]+v["middle_not_required"],v["middle_absent"],v["middle_differs"])!=BANDS.get(k,(0,0,0)):
            raise ValueError(f"Recheck name-band counts at {k}.")


def findings(k):
    if k==CHARLES:
        return [result("iiaa","Office of inter-American Affairs","Rehabilitation program work","government_assignment",
                       "high",B,"During the wartime relief program, before documented Army and OSS duties; exact dates unknown",
                       "documented_prewar",
                       "Dartmouth traces Charles Kendall O’Neill’s wartime inter-American assignment and holds papers from his work on the El Oro rehabilitation project.",
                       "The official administrative history places the project in the Institute of Inter-American Affairs under the Coordinator’s office. Neither Dartmouth nor the agency history establishes his individual title, terms of hire, or date of transfer.",
                       ("charles","papers"),("agency",),location=("El Oro Province",None,"Ecuador"))]
    if k==ONTHANK:
        return [result("shawmut","National Shawmut Bank","Banking research publication author","professional_affiliation",
                       "high",A,"1917 publication; terms of work unknown","documented_prewar",
                       "The title page of the 1917 study The Tanning Industry credits A. Heath Onthank and identifies the National Shawmut Bank in Boston.",
                       "The credit and publisher establish the research affiliation, not a payroll relationship, department title, or connection to the tanning industry as an employee.",
                       ("bank","bank-copy"),start="1917",location=("Boston","Massachusetts","United States"))]
    labels={THOMAS:("Stenographers and typists",171),RAY:("Student",304),
            ROBERT:("Managers and officials, not elsewhere classified",171),
            JO:("Wholesale managers",171),PAUL:("Electroplating, galvanizing and related occupations",173)}
    if k not in labels:
        return []
    _,d,code,layout=MATCHES[k]
    day=historical_entry_date(d)
    label,img=labels[k]
    reserve=layout=="enlisted_reserve_corps"
    branch="Enlisted Reserve Corps" if reserve else "U.S. Army"
    return [
        result("army-org",branch,"Reserve entry, activation unverified" if reserve else "Army entry, unit not established",
               "military_assignment","medium",A,f"Dated entry, {day}","temporal_relation_uncertain",
               f"The matching card records {branch} entry on {day}.",
               "The entry event alone does not establish first OSS duty or the immediately preceding unit.",
               ("army",),("tech",),start=day),
        result(None,None,label+" (Army civilian category)","student" if code=="992" else "unknown","medium",A,
               f"Code recorded {day}; activity dates unknown","temporal_relation_uncertain",
               f"The matching card records civilian category {code}: {label.lower()}.",
               "The category does not identify an employer, school or particular last civilian job.",
               ("army",f"code-{img}"),("tech",)),
    ]


def extra_sources(p,page):
    if page==350:
        return [
            source(p+"onativia","https://s3.us-east-2.amazonaws.com/sidearm.nextgen.sites/gocrimson.com/documents/2025/3/26/Men_s_Outdoor_track_record_book__3_26_25_.pdf#page=22",
                   "Harvard men’s outdoor track: all-time letterwinners",None,"Harvard Athletics",None,
                   "Image 22; namesake discovery only, no OSS linkage",B),
            source(p+"charles",DARTMOUTH,"O’Neill, Charles Kendall, 1909–1997",None,"Dartmouth Libraries",None,
                   "Biographical note, inter-American work in Latin America and subsequent wartime Army and OSS service",B),
            dict(source(p+"papers",PAPERS,"Charles O’Neill papers",None,"Dartmouth Rauner Library",None,
                        "Description of surviving reports and correspondence concerning El Oro rehabilitation",B),archival_identifier="MS-494"),
            source(p+"agency",GOV,"History of the Office of the Coordinator of Inter-American Affairs","Donald W. Rowland",
                   "U.S. Government Printing Office / GovInfo","1947",
                   "Chapter XII, pp. 137–139; chapter XIII, p. 154; official Emergency Rehabilitation program and agency structure",A),
            source(p+"charles-family",FAMILY+"#page=307","Rockwell, O’Neill Families: Charles K. O’Neill Family",None,
                   "Family history reproduced in a City of Minneapolis packet",None,
                   "Printed p. 251; indexed reproduction consulted for discovery; family timeline unverified", "E_discovery_only"),
            source(p+"cornelia-family",FAMILY+"#page=308","Morse Branch: Cornelia (Rockwell) O’Neill",None,
                   "Family history reproduced in a City of Minneapolis packet",None,
                   "Printed p. 252; indexed reproduction consulted for discovery, not employment proof","E_discovery_only"),
            source(p+"cornelia","https://www.legacy.com/us/obituaries/nytimes/name/cornelia-o-neill-obituary?id=29079588",
                   "Cornelia O’Neill obituary",None,"New York Times / Legacy","2008",
                   "Biographical paragraphs on the two colleges and OSS; no named pre-OSS employer",C),
            source(p+"dermot","https://www.washingtonpost.com/archive/local/1985/08/23/dermot-m-oneill-ex-security-expert-at-state-dept-dies/0d148939-8824-4ccf-81d6-fc8caa0058cc/",
                   "Dermot M. O’Neill, Ex-Security Expert at State Dept., Dies",None,"The Washington Post","1985-08-23",
                   "Earlier Shanghai police work and British Embassy in Tokyo; no OSS assignment verified",C),
        ]
    return [
        dict(source(p+"bank",BANK,"The Tanning Industry","A. Heath Onthank","Library of Congress / National Shawmut Bank",
                    "1917","Title page (image 9) and catalogue imprint; credited author and Boston publisher",A),
             archival_identifier="LCCN 17028197"),
        source(p+"bank-copy","https://archive.org/details/tanningindustry00onth","The Tanning Industry","A. Heath Onthank",
               "Library of Congress copy / Internet Archive","1917","Title-page transcription checked against the catalogue imprint",A),
        source(p+"nps","https://www.nps.gov/articles/a-wartime-organization-for-unconventional-warfare.htm",
               "A Wartime Organization for Unconventional Warfare","John Whiteclay Chambers II","National Park Service",
               None,"Note 122; dated July 28, 1942 committee correspondence in RG 226",B),
        source(p+"oost-church","https://www.citytabernacle.com.au/SpecPres/BOOK-WWII/CTBCeBook-WWII_Servicemen_and_Women.pdf#page=95",
               "City Tabernacle wartime servicemen and women",None,"City Tabernacle Baptist Church",
               None,"Printed p. 81; November 1945 mention; not evidence of his earlier assignment",C),
        dict(source(p+"oost-letter","https://www.cia.gov/readingroom/document/cia-rdp13x00001r000100020008-4",
                    "State Department letter concerning Etienne Oostendorp and others","U.S. Department of State",
                    "CIA FOIA Reading Room","1945","Earlier-reviewed reference; URL redirects in the present check. Request by document number.",A),
             archival_identifier="CIA-RDP13X00001R000100020008-4"),
    ]


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate_baseline(db,archive)
    idx,army,tech,codes=official()
    whole=dict(bundle_version="b1310-box574-v1",reviewer="Before OSS: Box 574 documentary recheck",sources=[],organizations=[],
               affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for page in PAGES:
        p=f"b1310-p{page}-"
        local={k:v for k,v in CASES.items() if k//100==page}
        docs=[
            dict(index_doc(idx,p,page,min(local)%100,BOX),locator=f"Printed p. {page}, Box 574; protected references withheld"),
            dict(army,key=p+"army",locator="Literal-name survey and exact or padded protected comparison where eligible"),
            dict(tech,key=p+"tech",locator="Army entry, Enlisted Reserve Corps and civilian occupation record fields"),
            source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
                   "National Archives",None,"Official finding aid only; no original OSS jacket viewed",A),
            *extra_sources(p,page),
        ]
        for image in ((171,304) if page==350 else (171,173)):
            docs.append(dict(codes,key=p+f"code-{image}",stable_url=codes["stable_url"]+f"#page={image}",
                             locator=f"Image {image}, visually checked civilian code table"))
        orgs=[existing_org(db,p+"army-org",ARMY_ID)]
        if page==350:
            orgs.append(dict(key=p+"iiaa",canonical_name="Institute of Inter-American Affairs",
                             historical_name="The Institute of Inter-American Affairs",organization_type="federal corporation",
                             sector="federal_government",country="United States",
                             parent_organization_id="3bf9d6ab-3240-5baf-adeb-677f8009c57f",
                             normalization_notes="Wartime Institute under the Office of the Coordinator of Inter-American Affairs. The relationship is documented in the official history and is not a silent agency merger."))
        else:
            orgs.append(dict(key=p+"shawmut",canonical_name="National Shawmut Bank",
                             historical_name="National Shawmut Bank",organization_type="national bank",
                             sector="finance_and_banking",city="Boston",state_or_region="Massachusetts",country="United States",
                             normalization_notes="Boston bank named in the 1917 publication; no modern successor substituted."))
        cases={k%100:(v[0],BOX,v[2],v[3],v[4],v[5],None,v[6],f"Box {BOX}, {LOC}: {v[7]}",("army","hq",*v[8]),findings(k))
               for k,v in local.items()}
        part=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer=whole["reviewer"])
        for doc in part["sources"]:
            doc["access_date"]=DATE
        for a in part["research_attempts"]:
            k=page*100+int(a["key"].rsplit("-",1)[-1])
            good,missing,other=BANDS.get(k,(0,0,0))
            a.update(query_text=f"{local[k][0]}: index and archival context; literal-name and eligible Army comparison; candidate institution and chronology.",
                     query_variant_type="box574_documentary_recheck",rejection_reasons=local[k][6],
                     research_notes=f"Army literal-name band: {good} compatible or initial not required, {missing} missing initial, {other} differing initial. Counts records, not people.")
        for u in part["person_updates"]:
            prior,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if prior in {"critical","high"}:
                u["archival_review_priority"]=prior
        for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
            whole[key].extend(part[key])
    return whole


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--database",type=Path,required=True)
    a.add_argument("--army-zip",type=Path,required=True)
    a.add_argument("--started",required=True)
    a.add_argument("--completed",required=True)
    args=a.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
