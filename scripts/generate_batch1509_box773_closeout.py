"""Disambiguate Box 773's Thomas filings without treating later Army cards as pre-OSS work."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.inspect_army_name_card_context import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, inspect_group_contexts,
)
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, PAGE, LOCATION, DATE, P = 773, 465, "230/86/42/01", "2026-12-07", "b1509-box773-"
OUT = ROOT / f"research/evidence-box773-closeout_batch-1509_{DATE}.json"
OLD = (
    "evidence-page465-robert-thomale-to-josephine-thomas-review_batch-949_2026-10-28.json",
    "evidence-page465-lewis-v-thomas-to-allen-j-thompson-review_batch-950_2026-10-28.json",
)
CONF, TEMP = "confirmed", "needs_temporal_review"
PIN = {
    4:("name_agrees","1945-10-31","345",ENTRY),8:("name_agrees","1942-06-01","072",ENTRY),
    11:("name_agrees","1945-03-16","525",ENTRY),12:("name_agrees","1945-11-07","070",ENTRY),
    19:("name_agrees","1942-11-18","226",ENTRY),35:("name_agrees","1943-05-19","316",ENTRY),
    39:("name_agrees","1942-03-02","768",ENTRY),
}
HITS = {5:2,6:1,8:1,9:1,11:17,12:7,13:1,16:1,17:1,18:2,22:27,23:1,25:1,26:1,
        28:1,32:16,33:9,34:22,35:9,37:1,38:3,39:1}
SATURATED = {4,14,19,21,40}
PRIOR_ATTEMPTS = {11:15}  # Earlier source-specific checks were retained in the queue.
OCCS = {
    8:("christopher-g-thomas",949,"Retail managers"),
    11:("edward-g-thomas",949,"Carpenters"),
    19:("james-a-thomas",949,"Cooks, except private family"),
    35:("rudolph-thomas",950,"Farm hands, general farms"),
    39:("wilfred-thomas",950,"Packing, filling, labeling, marking, bottling, and related occupations, not elsewhere classified"),
}
ALLISON = ("The NPS history explicitly connects Michigan legal work, Army service and OSS recruitment. "
           "The 2025 MSU exhibit independently describes the Lansing lawyer and his military service. "
           "One literal Army card agrees on full initials, birth year, Ingham County and the lawyers/judges category. "
           "The protected-field comparison did not link it directly. June 1941 accession is qualified. The older "
           "finding aid emphasizes the postwar legal career; no source establishes a prewar firm or first posting.")
LORRES = ("The 1947 Army Register identifies the cadet and the June 1943 Corps of Engineers commission. "
          "The West Point memorial index corroborates the full name and class. The earlier literal Army card's "
          "birth-year field does not corroborate this identity. Do not attach the candidate's earlier enlistment or occupation.")


def army_note(row):
    date = PIN[row][1]
    if row in (4,12):
        return (f"The concordant Army card records {date}, after OSS ended on October 1, 1945. "
                "Even if this is the indexed person, the card cannot date pre-OSS work or prove a successor agency posting.")
    return (f"The concordant Army card records {date} and the civilian category {OCCS[row][2]}. "
            "The date records accession, not a documented civilian end date, hiring organization or OSS transfer.")


ROWS = {
    4:("Albert Thomas",H,ARCHIVE,H,TEMP,None,"Find any earlier service and actual OSS or successor dates; do not backdate the post-dissolution card."),
    5:("Alfred B Thomas",U,ARCHIVE,U,ID,"Two literal Army leads do not distinguish this initialized filing.","Seek full middle name and corroborating signed work or service evidence."),
    6:("Allison K Thomas",H,OCC,H,OCC,ALLISON,"Check 1939–41 Lansing city directories and a dated law practice or roster; request Army and OSS orders for exact dates."),
    7:("Annie B Thomas",U,ARCHIVE,U,ARCHIVE,"No independently linked earlier role or employer.","Find the signed full name, dates and prior work in the folder."),
    8:("Christopher G Thomas",H,OCC,H,OCC,None,"Identify the retail establishment and actual role, not a presumed store."),
    9:("Clinton F Thomas",U,ARCHIVE,U,ID,"The literal Army result alone does not bridge the filing.","Compare signed full name and at least two independent details."),
    10:("Cynthia M Thomas",U,ARCHIVE,U,ARCHIVE,"Later same-name references do not establish a wartime identity or prior job.","Locate original names, first appointment and a dated work statement."),
    11:("Edward G Thomas",H,OCC,H,TEMP,None,"Find whether March 1945 accession preceded OSS and identify any actual shop, contractor or carpenter role."),
    12:("Francis L Thomas",H,ARCHIVE,H,TEMP,None,"Find a prior posting or original OSS appointment; the November card cannot establish an earlier employer."),
    13:("G W Thomas",U,ARCHIVE,U,ID,"Do not expand G to George. A literal lead does not link the separately printed G W and George W filings.","Compare full signed names and the chronology for both folders."),
    14:("George W Thomas",U,ARCHIVE,U,ID,"The exact comparison missed and this literal probe saturated; the adjacent initials-only filing is not a bridge.","Verify the original identifier and independent full name, dates and work evidence."),
    15:("Gertrude M Thomas",U,ARCHIVE,U,ARCHIVE,"No wartime identity or employer confirmed.","Seek signed name, first OSS appointment and previous work."),
    16:("Gregory Thomas",U,ARCHIVE,U,ID,"One literal Army lead cannot identify this uninitialized filing.","Verify full given and middle names and two corroborating details."),
    17:("Helen E Thomas",U,ARCHIVE,U,ID,"A literal Army lead does not distinguish this person from similarly initialized names.","Find a signature and independently dated work or appointment."),
    18:("Hugh R Thomas",U,ARCHIVE,U,ID,"Two literal Army leads lack independent links to the indexed filing.","Seek complete name, branch and dated earlier employment."),
    19:("James A Thomas",H,OCC,H,OCC,None,"Identify the actual kitchen and organization; the literal comparison saturated, but the exact protected-field card agrees."),
    20:("Jean Thomas",U,ARCHIVE,U,ARCHIVE,"The name alone cannot establish a wartime identity or earlier position.","Obtain signed full name, first appointment and named work."),
    21:("John L Thomas",U,ARCHIVE,U,ID,"The literal probe saturated. No candidate can be selected on the initialized name alone.","Find two independently supported identifiers before choosing a candidate."),
    22:("Joseph E Thomas",U,ARCHIVE,U,ID,"Twenty-seven literal Army leads do not select a single filing or prior job.","Use middle name, branch and signed chronology to narrow the candidates."),
    23:("Josephine Thomas",U,ARCHIVE,U,ID,"A literal Army lead and other same-name references do not establish an OSS identity.","Recover signed middle name and prior work."),
    24:("Lewis V Thomas",U,ARCHIVE,U,ARCHIVE,"No independently matched prior workplace or military assignment.","Find a dated work statement and verified first posting."),
    25:("Lloyd T Thomas",U,ARCHIVE,U,ID,"One literal lead is insufficient for the initialized filing.","Check original signature and two independent identifiers."),
    26:("Lorres C Thomas",CONF,ARCHIVE,CONF,TEMP,LORRES,"Find the first Engineers posting and earliest indexed OSS or successor role in the original folder."),
    27:("Margaret Thomas",U,ARCHIVE,U,ARCHIVE,"No corroborated work for this uninitialized name.","Find the signed full name and a dated wartime appointment."),
    28:("Martha E Thomas",U,ARCHIVE,U,ID,"The literal lead does not independently identify the filing.","Compare signed full name and corroborating dated evidence."),
    29:("Mary C Thomas",U,ARCHIVE,U,ARCHIVE,"No adequately corroborated prior employer for this common initialized name.","Verify wartime role and signed work dates."),
    30:("Melen E Thomas",U,ARCHIVE,U,ARCHIVE,"The index prints Melen. No documentary bridge to Helen, Melvin or another spelling was established.","Find an original signature and first posting without changing the indexed spelling."),
    31:("Otaway M Thomas",U,ARCHIVE,U,ID,"The padded comparison missed. Alternate spellings such as Otway or Ottaway are only search leads.","Resolve the original field and check a signed name and work record."),
    32:("Richard A Thomas",U,ARCHIVE,U,ID,"Sixteen literal hits do not identify the initialized filing.","Find signed name, branch and dates; do not move facts from Richard B Thomas."),
    33:("Richard B Thomas",U,ARCHIVE,U,ID,"Nine literal hits do not identify this separate filing.","Find verified full name and wartime history without repeating row 32's evidence."),
    34:("Roosevelt Thomas",U,ARCHIVE,U,ID,"Twenty-two literal leads do not establish identity or a work history.","Seek a signed name and independent wartime or employment details."),
    35:("Rudolph Thomas",H,OCC,H,OCC,None,"Identify a specific farm or employer; do not infer ownership or an OSS transfer date."),
    36:("Ruth E Thomas",U,ARCHIVE,U,ARCHIVE,"No linked pre-OSS role or employer for this initialized filing.","Find a first appointment and work statement."),
    37:("Sidney S Thomas",U,ARCHIVE,U,ID,"A single literal Army lead without additional identifiers cannot resolve this person.","Check the original full name and dated service history."),
    38:("Thomas H Thomas",U,ARCHIVE,U,ID,"Three literal Army leads do not select a signed work or military record.","Check the expanded middle name, dates and at least two identifiers."),
    39:("Wilfred Thomas",H,OCC,H,OCC,None,"Identify the packaging workplace and exact duties."),
    40:("William H Thomas",U,ARCHIVE,U,ID,"The field is shared with the separately indexed Paul O Ottwell. The padded comparison missed and the literal probe saturated.","Read the original signatures and field types, keeping the two filings separate."),
}


def verify_literal_context(archive):
    """Pin only the number-free historical context relevant to the two literal leads."""
    with ZipFile(archive) as z, z.open(ARMY_BULK_MEMBER) as binary:
        found = inspect_group_contexts(binary,{6:("THOMAS","ALLISON K"),26:("THOMAS","LORRES C")},
                                       5,residence_codes=True)
    if (found["payload_sha256"],found["army_records_audited"]) != (ARMY_BULK_SHA256,ARMY_BULK_RECORDS):
        raise ValueError("Literal context was not taken from the official pinned archive.")
    actual = {
        row:[(m["name"],m["entry_date_code"],m["occupation_code"],m["birth"],m["residence_codes"])
             for m in ms]
        for row,ms in found["matches_by_printed_row"].items()
    }
    if actual != {
        6:[("THOMAS ALLISON K","030641","022","14",["62","065"])],
        26:[("THOMAS LORRES C","010739","656","55",["85","141"])],
    }:
        raise ValueError("The two Thomas literal-card context checks changed.")


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old=[load_old(f) for f in OLD]
    idx,army,tech,codes=official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=465",archival_identifier="RG 226, Entry A1-224, Box 773",
             locator="Printed p. 465, rows 4–40; visually checked."),
        dict(army,key=P+"army",locator="Box 773 exact, padded and bounded literal comparisons; identifier digits withheld."),
        dict(tech,key=P+"tech",locator="PDF images 44–46; accession, birth year, locality and occupation fields."),
        dict(codes,key=P+"codes",locator="PDF images 29 and 171; Ingham County and lawyers/judges; other occupational groups are not companies."),
        source(P+"msu-exhibit","https://libguides.lib.msu.edu/c.php?g=1486367&p=11087046",
               "A Campus and a War: Major Allison Thomas","Michigan State University Libraries",
               "Michigan State University Libraries","2025","Opening biography; Lansing law practice, Army service and later OSS.",B),
        source(P+"cadl","https://catalog.cadl.org/Record/.b10140311",
               "Lansing city directory",None,"Capital Area District Libraries",None,
               "Local History Center reference holdings; wartime directories remain a retrieval lead, not proof of employment.",B),
        source(P+"west-point","https://defender.west-point.org/service/eulogies.mhtml?u=13524",
               "West Point memorial index: Lorres Charles Thomas",None,"WP-ORG alumni memorial index",None,
               "Name and June 1943 class; corroborative class listing, not a dated posting.",C),
        source(P+"termination","https://history.state.gov/historicaldocuments/frus1945-50Intel/d14",
               "Executive Order 9621: Termination of the Office of Strategic Services","Harry S. Truman",
               "U.S. Department of State, Office of the Historian","1945-09-20",
               "FRUS, Emergence of the Intelligence Establishment, document 14, section 6: effective October 1, 1945.",A),
        source(P+"formation","https://www.archives.gov/research/military/ww2/oss/timeline",
               "Office of Strategic Services timeline","National Archives and Records Administration",
               "National Archives and Records Administration",None,"June 13, 1942 formal establishment.",A),
    ]
    for k,orig in (("nps","nps-allison-thomas-b949"),("msu-faid","msu-allison-thomas-b949"),
                   ("register","army-register-1947-b950")):
        docs.append(dict(prior_item(old,"sources",orig),key=P+k))
    orgs=[prior_item(old,"organizations",key) for key in ("us-army-existing-b949","us-army-existing-b950","usma-existing-b950")]
    orgs.append(dict(prior_item(old,"organizations","us-army-existing-b949"),key=P+"army-org"))
    refs={4:("termination",),6:("nps","msu-faid","msu-exhibit","tech","codes","cadl"),
          8:("formation",),12:("termination",),26:("register","west-point","tech"),39:("formation",)}
    cases={}
    for r,(name,_,before,identity,status,note,follow) in ROWS.items():
        roles=[]
        if r in OCCS:
            date=PIN[r][1]
            pre_creation=r in {8,39}
            roles.append(result("army-org","U.S. Army","Army accession; first posting unknown","military_assignment","medium",A,
                "Date of recorded Army accession only; no dates of the earlier occupation or first OSS assignment",
                EARLY if pre_creation else OPEN,
                f"The exact concordant Army card records military accession on {date}.",
                army_note(r),("army","tech"),("formation",) if pre_creation else (),start=date))
        if r==6:
            roles.append(result("army-org","U.S. Army","Probable Army accession; first posting unknown","military_assignment","medium",A,
                "The literal card has the June 3, 1941 date; no exact protected-field concordance",EARLY,
                "A literal Army card corroborated by locality, birth year and legal work records accession on June 3, 1941.",
                ALLISON,("army","tech","codes"),("msu-faid","msu-exhibit","nps"),start="1941-06-03"))
        cases[r]=(name,BOX,before,PRIOR_ATTEMPTS.get(r,1),identity,status,["Allison Kent Thomas"] if r==6 else None,
                  note or army_note(r),"Box 773: "+follow,
                  ("army",)+refs.get(r,())+(("tech","codes") if r in PIN else ()),roles)
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=PAGE,access_date=DATE,
        reviewer="Before OSS: Box 773 institutional legal chronology, dated Army cards, and common-name disambiguation")

    def amend(table,key,**values):
        b[table].append(dict(prior_item(old,table,key),**values))

    def recite(key,note,timing,*support,context=(),**values):
        amend("claims",key,evidence_excerpt=None,evidence_paraphrase=note,match_notes=note,
              identity_match_assessment=note,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context],**values)

    for r,(slug,batch,label) in OCCS.items():
        note=army_note(r)
        amend("affiliations",f"{slug}-occupation-b{batch}",relationship_type="unknown",role_title=label,
              start_date=None,end_date=None,pre_oss_temporal_basis=EARLY if r in {8,39} else OPEN,
              date_precision="Civilian code recorded at Army accession; job dates and employer unknown.",research_notes=note)
        recite(f"identity-{slug}-b{batch}",note,"Army accession is distinct from pre-OSS employment and assignment.",
               "index","army",context=("tech",))
        recite(f"occupation-{slug}-b{batch}",note,"No civilian interval or OSS-transfer date is established.",
               "army","codes",context=("tech",),claim_text=note)
    for r,slug in ((4,"albert-thomas"),(12,"francis-l-thomas")):
        recite(f"identity-{slug}-b949",army_note(r),"Card date follows the documented dissolution; no prior job attributed.",
               "index","army",context=("termination","tech"))
    amend("affiliations","allison-thomas-army-b949",role_title="Army officer before OSS recruitment",
          date_precision="Explicit Army-to-OSS recruitment; first posting, commissioning and transfer dates not established.",
          research_notes=ALLISON)
    amend("affiliations","allison-thomas-lawyer-b949",role_title="Lawyer in Lansing",city="Lansing",
          relationship_type="unknown",last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,
          date_precision="Institutional histories describe legal work before military service; no dated work interval or firm.",
          research_notes=ALLISON)
    recite("identity-allison-thomas-b949",ALLISON,"Enlistment candidate and institutional history do not date the OSS transfer.",
           "index","nps","msu-exhibit",context=("army","msu-faid","tech","codes"))
    recite("immediate-allison-thomas-army-b949",ALLISON,"NPS explicitly places recruitment from the Army; no transfer day is supplied.",
           "nps",context=("msu-exhibit","msu-faid"))
    recite("occupation-allison-thomas-lawyer-b949",ALLISON,"Two institutional accounts support earlier legal work, not employment by a named firm.",
           "nps","msu-exhibit",context=("army","codes","msu-faid","cadl"),
           claim_text="Allison Kent Thomas practiced law in Lansing before Army service; a specific employer or firm is not established.")
    amend("affiliations","lorres-thomas-usma-b950",research_notes=LORRES)
    amend("affiliations","lorres-thomas-army-b950",research_notes=LORRES)
    recite("identity-lorres-thomas-b950",LORRES,"The officer register and class record, not the unsuitable literal hit, establish identity.",
           "index","register","west-point",context=("army","tech"))
    recite("student-lorres-thomas-usma-b950",LORRES,"The cadet and commission dates do not date first OSS duty.",
           "register","west-point")
    recite("army-lorres-thomas-b950",LORRES,"A commission is not a dated posting or OSS transfer.","register",context=("west-point",))
    for r,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[r]
        priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if r in {4,6,11,12,13,14,21,22,26,30,31,32,33,34,40} else priority
        a.update(query_text=f'"{name}": Box 773 p. 465/{r}; index, bounded Army comparison and cited sources.',
                 query_variant_type="box773_documentary_review",rejection_reasons=note or army_note(r),
                 candidate_sources_rejected=int(r==26))
    verify_cohort(db,archive,box=BOX,location=LOCATION,
        printed={(PAGE,r):PrintedRow(row[0],row[1]) for r,row in ROWS.items()},
        pinned={(PAGE,r):v for r,v in PIN.items()},literal={(PAGE,r):n for r,n in HITS.items()},
        padded_misses=frozenset({(PAGE,6),(PAGE,31),(PAGE,40)}),exact_misses=frozenset({(PAGE,14)}),
        shared_misses=frozenset({(PAGE,40)}),saturated=frozenset((PAGE,r) for r in SATURATED))
    verify_literal_context(archive)
    EvidenceBundle.model_validate(b)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
