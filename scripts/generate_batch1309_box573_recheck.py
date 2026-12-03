"""Replay the Box 573 review and replace the stale qualified O'Meara claim in place."""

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

DATE = "2026-12-03"
OUT = ROOT / f"research/evidence-box573-recheck_batch-1309_{DATE}.json"
P, BOX, PAGE, LOC = "b1309-p350-", 573, 350, "230/86/37/07"
CONFLICT = "conflicting_sources"
PREWAR = "documented_prewar_employer_found"
LOIS, JOHNE, JOHNP, ROBERT, HARRY, JOSEPH, CARLA, DONN, WALTER, MALCOLM = 11, 9, 10, 15, 17, 20, 22, 23, 25, 26
JWT_AFFILIATION = "walter-omeara-jwt-b720"
JWT_CLAIM = "immediate-walter-omeara-jwt-b720"
RADIO = "https://www.worldradiohistory.com/Archive-Radio-Daily/RD-1943/RA-1943-05.pdf#page=123"
BROADCAST = "https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1943/1943-12-27-BC.pdf#page=62"
PAPERS = "https://storage.googleapis.com/mnhs-finding-aids-public/library/findaids/00076.html"
BARD = "https://www.bard.edu/library/archive/newspapers/students/Bardian/1943/BA43_03_04.pdf#page=12"

# Printed name, grade, prior queue status/counter, reviewed identity/queue state, basis, follow-up, context.
CASES = {
    7: ("Herbert W Olson","Caf-11",ARCHIVE,2,"unresolved",ARCHIVE,
        "One W-compatible Army card exists among many different-initial records. Neither the CAF-11 entry nor the available employer and period records supplies an independent bridge to that Army candidate.",
        "Check signed middle name, civilian grade and former employer.",()),
    8: ("Howard J Olson","Capt",ARCHIVE,2,"ambiguous",IDENTITY,
        "Two J-compatible Army cards and one missing-initial card cannot resolve this captain. Testing the printed short field as a padded lead returned no match. Aircraft and Navy namesakes lack the needed branch or OSS link.",
        "Check signed commission, branch and dated prior posting; do not treat padding as a correction.",("tech",)),
    JOHNE: ("John E Olson","Pvt",CONFLICT,2,"ambiguous",CONFLICT,
        "The protected field leads to a card under Olsen and is shared with the separate John E Olsen entry in Box 572, printed page 349 row 40. The literal Olson candidates and shared field do not prove the two filings refer to one person.",
        "Compare both signed boxes and the earliest orders before merging names or assigning the Army card's occupation.",("tech","john-index")),
    JOHNP: ("John P Olson",None,OLD,2,"high_confidence",TEMPORAL,
        "The matching name fields and nonshared protected reference link the January 3, 1944 Army entry despite other John P candidates. The card records the student category without a school or a named employer.",
        "Trace the first OSS order and the school or civilian work using the signed application; the 1944 date alone cannot order the OSS transition.",("tech","code-304")),
    LOIS: ("Lois Olson","P-5",ARCHIVE,2,"ambiguous",IDENTITY,
        "The PDF prints the note 'aka Regi'. One literal Army name has the additional initial A; no independent grade, alias or other identifier connects it to this filing. Regi is preserved as a search lead, not expanded to Regina.",
        "Find the signed use of Regi, the first appointment, and work before that appointment.",()),
    12: ("Lynn H Olson","P-2",ARCHIVE,2,"unresolved",ARCHIVE,
        "The literal Army name has a different initial, and the exact and Olsen searches do not link the P-2 Grade to an earlier affiliation.",
        "Confirm signed middle name, P-2 appointment and previous organization.",()),
    13: ("Mable E Olson","Caf-7",ARCHIVE,2,"unresolved",ARCHIVE,
        "No literal Army record; Mable, Mabel and Olson/Olsen searches did not identify a corroborated earlier employer. The original CAF-7 entry is not corrected from a near-name directory result.",
        "Verify signed given name, first duty and previous work.",()),
    14: ("Oliver A Olson",None,ARCHIVE,2,"ambiguous",IDENTITY,
        "The literal Olson band has ten different-initial records. The similar Oliver A Olsen filing in Box 572 has no strong linking identifier. Neither spelling can be adopted as a correction.",
        "Review both original jackets, dates and full signed names before attributing any Army or civilian history.",("john-index",)),
    ROBERT: ("Robert A Olson",None,OLD,2,"high_confidence",TEMPORAL,
        "The exact record and nonshared field identify the January 18, 1944 Army entry amid 22 initial-compatible names in the literal band. The student category does not identify a school, job or a last civilian employer.",
        "Request first OSS assignment and the civilian section of the signed file; confirm schooling independently.",("tech","code-304")),
    16: ("Mary L Olsson","Caf-5",ARCHIVE,2,"unresolved",ARCHIVE,
        "No literal Army candidate. Common Olson variant and contemporary directory results lack a link to the original two-s Olsson filing and CAF-5 grade.",
        "Verify signed spelling, full given names, appointment and previous work.",()),
    HARRY: ("Harry A Olwell","T-3",OLD,2,"high_confidence",TEMPORAL,
        "The exact nonshared card dates Army entry to May 5, 1942, before OSS but after COI began. Code 001 records the accounting and auditing category, not a particular company.",
        "Find detailed Army posting and original accession; consult signed application for the employing organization.",("tech","code-170","timeline")),
    18: ("Frank P Omalley","1st Lt",ARCHIVE,2,"unresolved",ARCHIVE,
        "The padded short reference returned no Army hit; the P-compatible enlisted card is no proof of a commission. Other O'Malley notices lack a matching wartime affiliation.",
        "Identify the issuing service, signed commission and previous unit or work.",("tech",)),
    19: ("John M Omalley","T-3",OLD,2,"high_confidence",TEMPORAL,
        "The nonshared matching card records Army entry on March 11, 1943. Its civilian category groups bookkeepers and non-bank cashiers. No name-only O'Malley biography establishes his employer.",
        "Locate the first OSS orders and name the employer and work dates from the signed file.",("tech","code-171")),
    21: ("Robert C Omalley","Sgt",OLD,2,"high_confidence",TEMPORAL,
        "The exact nonshared card records Army entry on May 10, 1943, and the sales-clerk category. The file does not identify a retailer or establish the last unit before OSS.",
        "Seek signed employment and posting history; exclude histories of different-initial O'Malley soldiers.",("tech","code-171")),
    CARLA: ("Carla A Oman","T-4",CONFLICT,4,"conflicting",CONFLICT,
        "Visual review confirms Carla A Oman. The protected-reference comparison reaches a discrepant Carl A Oman record. No signed wartime document resolves the discrepancy, so no entry date or occupation is assigned to Carla.",
        "Compare original service and OSS paperwork; do not correct the printed name or borrow Carl's occupation.",("tech",)),
    DONN: ("Donn M Omeara","T-5",CONFLICT,2,"conflicting",CONFLICT,
        "The printed protected field reaches the incompatible Albert L Monett record. A search by name finds a Donn M O'Meara Army candidate under a different service reference, and 1943 Bard student press names Donn O'Meara. Neither ties that candidate to this T-5 filing, and the shared name does not justify overwriting the index.",
        "Compare the signed OSS jacket with the alternate Army candidate, confirm the middle name and use Bard records to date student status if identity is established.",("tech","bard")),
    24: ("Eugene F Omeara","Capt",ARCHIVE,2,"unresolved",ARCHIVE,
        "No F-compatible literal enlisted card; other Eugene O'Meara notices do not identify the captain's service or a previous employer.",
        "Verify branch, commission and first assignment in original papers.",()),
    WALTER: ("Walter A Omeara","P-8",PREWAR,2,"high_confidence","verified_employer_found",
        "The indexed P-8 name, Walter O'Meara papers and the contemporary notice explicitly linking his J. Walter Thompson leave to OSS agree. December 1943 reporting also links the same advertising career to the later Office of Price Administration.",
        "Compare OSS appointment dates and the Minnesota Historical Society OSS folder with the 1942 agency appointment. The verified advertising predecessor does not establish exact accession day, formal rank or a military transfer.",
        ("papers","radio","broadcast")),
    MALCOLM: ("Malcolm B Omelia","Lt",ARCHIVE,2,"ambiguous",IDENTITY,
        "A single compatible enlisted candidate and a 1951 roster for Malcolm B O'Melia are promising, but neither links the printed short officer field to the lieutenant. The Korean-era service does not date a pre-OSS assignment.",
        "Check signed wartime officer and enlisted linkage for the candidate, then trace the preceding unit and civilian work.",("tech","1951")),
}

MATCHES = {
    JOHNE:("name_conflict","030543","789","enlisted_reserve_corps"),
    JOHNP:("name_agrees","030144","992","enlistment"),
    ROBERT:("name_agrees","180144","992","enlistment"),
    HARRY:("name_agrees","050542","001","enlistment"),
    19:("name_agrees","110343","101","enlistment"),
    21:("name_agrees","100543","170","enlistment"),
    CARLA:("name_conflict","170342","525","enlistment"),
    DONN:("name_conflict","010443","759","enlistment"),
}
PADDED={8,18,MALCOLM}
BANDS={7:(1,0,33),8:(2,1,42),9:(16,7,129),10:(5,7,140),11:(1,0,0),12:(0,0,1),14:(0,0,10),
       15:(22,1,203),17:(1,0,0),18:(1,0,8),19:(7,2,102),20:(0,2,34),21:(2,1,27),23:(1,0,0),
       24:(0,0,2),25:(0,0,1),26:(1,0,0)}


def validate_baseline(db, archive):
    queue=audit_dispositions(db,limit=100,single_attempt=True)["people"]
    if {r["source_row_number"] for r in queue if r["box_number"]==BOX}!={k for k,v in CASES.items() if v[2]==OLD}:
        raise ValueError("Recheck the Box 573 single-log cohort.")
    rows=list(db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,
           rank_raw,archive_location,notes_raw,source_page FROM source_records WHERE box_number=?""",(BOX,)))
    if {r[0] for r in rows}!=set(CASES)|{JOSEPH} or len(rows)!=20:
        raise ValueError("Recheck Box 573 membership.")
    if any((r[4],r[5],r[6] or "",r[7])!=(CASES[r[0]][1],LOC,"aka Regi" if r[0]==LOIS else "",PAGE)
           for r in rows if r[0]!=JOSEPH):
        raise ValueError("Recheck printed ranks, page, location and alias note.")
    comparisons={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in CASES}
    if set(comparisons)!=MATCHES.keys()|PADDED:
        raise ValueError("Recheck the eligible protected comparisons.")
    for k,r in comparisons.items():
        result_rows=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],
                      m["private_card_context"]["layout"]) for m in r["matches"]]
        if (r["shared_identifier"]!=(k==JOHNE)
                or r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
                or result_rows!=([MATCHES[k]] if k in MATCHES else [])):
            raise ValueError(f"Recheck protected match at {k}.")
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as stream:
        bands,n,digest=count_candidate_prefixes([r[:4] for r in rows],stream)
    if (n,digest)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=CASES.keys()|{JOSEPH}:
        raise ValueError("Recheck the pinned Army name survey.")
    for k,v in bands.items():
        if (v["middle_agrees"]+v["middle_not_required"],v["middle_absent"],v["middle_differs"])!=BANDS.get(k,(0,0,0)):
            raise ValueError(f"Recheck the Army literal-name count at {k}.")
    base=db.execute("""SELECT a.person_id,a.organization_id,a.pre_oss_temporal_basis,a.claim_confidence,
                       a.immediate_pre_oss,c.claim_confidence
                       FROM affiliations a JOIN claims c USING(affiliation_id)
                       WHERE a.affiliation_id=? AND c.claim_id=?""",
                    (_stable_id("affiliation",JWT_AFFILIATION),_stable_id("claim",JWT_CLAIM))).fetchone()
    walter=db.execute("""SELECT person_id FROM source_records JOIN person_source_links USING(source_record_id)
                         WHERE source_page=? AND source_row_number=?""",(PAGE,WALTER)).fetchone()
    if not base or base[0]!=walter[0] or not base[1] or base[2:]!=("probable_immediate","medium",1,"medium"):
        raise ValueError("Expected to replace the existing qualified J. Walter Thompson claim, not create a second one.")
    return base[1]


def findings(k):
    if k==WALTER:
        return [
            result("jwt","J. Walter Thompson Co.","Advertising executive; plans board in 1942","employment","high",C,
                   "Rejoined in 1942; OSS leave began before May 21, 1943; exact day unknown","explicit_immediate",
                   "Walter A. O’Meara took leave from J. Walter Thompson to serve on the OSS staff. A May 1943 trade notice records his return to the agency.",
                   "The contemporary notice links the agency leave directly to OSS. The finding aid identifies his 1942 plans-board role; do not infer the exact title on the day of leave. The later OPA appointment was announced after his return.",
                   ("radio","papers"),("broadcast",),start="1942",location=("New York","New York","United States"),immediate=True,field="named"),
            result("jwt","J. Walter Thompson","Copywriter in the Chicago office","employment","high",B,
                   "Earlier Chicago tenure before joining Benton & Bowles in 1932; start year uncertain","documented_prewar",
                   "The Minnesota Historical Society finding aid dates the Chicago phase of O’Meara’s J. Walter Thompson career before his 1932 move to Benton & Bowles.",
                   "Separate Chicago tenure, not the 1942 New York return. The precise starting year is uncertain because the finding aid also puts his newspaper work after graduation.",
                   ("papers",),("broadcast",),end="1932",location=("Chicago","Illinois","United States"),field="named"),
            result("commonwealth","Fond du Lac Commonwealth","Newspaper worker","employment","medium",C,
                   "Before his advertising career; precise dates unknown","documented_prewar",
                   "A 1943 trade profile names the Fond du Lac Commonwealth as one of the newspapers where O’Meara worked before entering advertising.",
                   "The item identifies both papers and agrees on other employers. This specific paper is named in only one reviewed account. Job title, dates, and the order of the newspaper jobs remain open.",
                   ("broadcast",),("papers",),location=("Fond du Lac","Wisconsin","United States"),field="named"),
        ]
    categories={
        JOHNP:("Student",304),ROBERT:("Student",304),HARRY:("Accountants and auditors",170),
        19:("Bookkeepers and cashiers, except bank cashiers",171),21:("Sales clerks",171),
    }
    if k not in categories:
        return []
    _,d,code,_=MATCHES[k]
    day=historical_entry_date(d)
    label,im=categories[k]
    basis="documented_prewar" if k==HARRY else "temporal_relation_uncertain"
    return [
        result("army-org","U.S. Army","Army entry; unit not established","military_assignment",
               "high" if k==HARRY else "medium",A,f"Dated entry, {day}",basis,
               f"The matching Army card records entry on {day}.",
               "An entry record does not establish a unit posting or the date of first OSS service.",
               ("army",),("tech","timeline") if k==HARRY else ("tech",),start=day),
        result(None,None,label+" (Army civilian category)","student" if code=="992" else "unknown","medium",A,
               f"Code recorded {day}; dates of activity unknown",basis,
               f"The matching Army card records category {code}: {label.lower()}.",
               "The classification does not name an employing organization, school or specific last civilian job.",
               ("army",f"code-{im}"),("tech",)),
    ]


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    jwt_id=validate_baseline(db,archive)
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,PAGE,7,BOX),locator="Printed p. 350, Box 573 rows; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned Army file: exact, padded, and literal-name comparisons"),
        dict(tech,key=P+"tech",locator="Army entry and civilian occupation-field documentation"),
        source(P+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services","National Archives",None,
               "Finding aid only; no original OSS jacket inspected",A),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
               "COI and OSS dates; not a person-level appointment record",A),
        dict(index_doc(idx,P,349,40,572),key=P+"john-index",locator="Printed p. 349; adjacent Box 572 filings"),
        source(P+"radio",RADIO,"Agencies: Walter O’Meara returns to J. Walter Thompson",None,"Radio Daily / World Radio History",
               "1943-05-21","Printed p. 7, PDF image 123; trade brief on OSS leave and return",C),
        source(P+"broadcast",BROADCAST,"Heads OPA Information",None,"Broadcasting and Broadcast Advertising / World Radio History",
               "1943-12-27","Printed p. 62, PDF image 62; OPA appointment and earlier newspaper work",C),
        dict(source(P+"papers",PAPERS,"Walter O’Meara: An Inventory of His Papers at the Minnesota Historical Society",
                    "Frank Hennessy (processing archivist)","Minnesota Historical Society",None,
                    "Biographical Note; Advertising and Writing Career, shelf 149.B.15.2F, box 1",B),
             archival_identifier="MNHS catalog 990017148650104294"),
        source(P+"bard",BARD,"Social Organization of Bard",None,"The Bardian / Bard College Student Newspaper Archive",
               "1943-03-04","Printed p. 10 (PDF image 12); committee list names Donn O’Meara, no military identifier",B),
        source(P+"1951","https://www.rcmcollection.com/archives/45th-div-roster-dec-1951.pdf#page=4",
               "Personnel Directory, 45th Infantry Division","45th Infantry Division","RCM Collection (scan)",
               "1951-12","PDF image 4, Military Police Company; postwar namesake context",A),
    ]
    for im in (170,171,304):
        docs.append(dict(codes,key=P+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                         locator=f"Image {im}; visually checked civilian category"))
    orgs=[
        existing_org(db,P+"army-org",ARMY_ID),
        existing_org(db,P+"jwt",jwt_id),
        dict(key=P+"commonwealth",canonical_name="Fond du Lac Commonwealth",historical_name="Fond du Lac Commonwealth",
             organization_type="newspaper",sector="journalism_and_media",city="Fond du Lac",state_or_region="Wisconsin",
             country="United States",normalization_notes="Name used in the 1943 career notice. The exact masthead dates and predecessor/successor relationships are not established."),
    ]
    cases={k:(v[0],BOX,v[2],v[3],v[4],v[5],
              ["Walter A. O’Meara","Walter O’Meara"] if k==WALTER else None,
              v[6],f"Box {BOX}, {LOC}: {v[7]}",("army","hq",*v[8]),findings(k))
           for k,v in CASES.items()}
    bundle=assemble(db,started,completed,docs,orgs,cases,page=PAGE,prefix=P,
                    reviewer="Before OSS: Box 573 documentary recheck")
    for doc in bundle["sources"]:
        doc["access_date"]=DATE
    for af in bundle["affiliations"]:
        if af["key"]==P+f"{WALTER}-1":
            af["key"]=JWT_AFFILIATION
    for claim in bundle["claims"]:
        if claim["affiliation_key"]==P+f"{WALTER}-1":
            claim["affiliation_key"],claim["key"]=JWT_AFFILIATION,JWT_CLAIM
    for a in bundle["research_attempts"]:
        k=int(a["key"].rsplit("-",1)[-1])
        good,missing,other=BANDS.get(k,(0,0,0))
        a.update(query_text=f"{CASES[k][0]}: index and OSS collection context, eligible Army and name-variant comparison, wartime work and institutional searches.",
                 query_variant_type="box573_documentary_recheck",rejection_reasons=CASES[k][6],
                 research_notes=f"Literal Army survey: {good} compatible or initial not required, {missing} missing initial, {other} differing initial. Counts records, not people.")
    for u in bundle["person_updates"]:
        prior,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if prior in {"high","critical"}:
            u["archival_review_priority"]=prior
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
