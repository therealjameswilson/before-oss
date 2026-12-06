"""Distinguish cast credits, Army intake, and documented transfer dates in Box 685."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES

DATE, BOX, PAGE, P = "2026-12-06", 685, 413, "b1421-box685-"
OUT = ROOT / f"research/evidence-box685-closeout_batch-1421_{DATE}.json"
REVIEWER = "Before OSS: Box 685 documentary review"
H, U, PR, CONF = "high_confidence", "unresolved", "probable", "confirmed"
ID, OCC = "needs_identity_review", "occupation_only_found"
SCHMITZ = ("The protected field and initialized name agree with the contemporary OSS account, which separately dates "
           "October 1942 Army entry, Infantry OCS commissioning in June 1943, and June 23 OSS assignment. "
           "The padded Army field check and four literal leads do not improve on that direct match.")
SCHNABEL = ("The distinctive name, prewar acting career and obituary's explicit OSS service link the actor to the indexed civilian. "
           "The National Portrait Gallery identifies him in an Old Vic production; Broadway League records identify his "
           "Mercury and later cast credits. The performing venues and producers are not proven payroll employers.")
SNOW = ("The October 23 newspaper names William G. Schneeflock of Creswell as a mechanic recruit. One bounded literal "
        "Army card of the same initialized name dates to the same week but lacks a protected bridge to the indexed "
        "second lieutenant. The sources do not establish a promotion, school employer, or first OSS appointment.")

# Printed name, rank, attempt count, identity, next status, additional citations, assessment, next step.
ROWS = {
    28: ("Robert J Schmitz", "1ST LT", 1, CONF, TEMPORAL, ("hoover",), SCHMITZ,
         "Find the OCS reporting and graduation orders and the signed earlier civilian history."),
    29: ("William R Schmitz", "PVT", 1, H, TEMPORAL, (),
         "Exact field and name select one of three literal Army leads, a November 1942 reserve entry with a laboratory technicians and assistants category.",
         "Find the named laboratory and active-duty orders. Reserve intake is not an activation date."),
    30: ("Alice M Schmutz", "CAF-4", 1, U, ARCHIVE, (),
         "The matching search terms and alphabetic index row supply no corroborating wartime appointment or employer. The unnumbered name does not yield an Army lead.",
         "Request the signed civilian appointment and dated earlier work without guessing the office from the CAF grade."),
    31: ("Stefan A Schnabel", "CAF-9", 1, H, TEMPORAL, ("npg", "obit", "ibdb", "glamour", "welles", "afi", "cherry", "land"), SCHNABEL,
         "Find the first OSS appointment and cast or broadcaster contracts. Do not place the 1943 or 1944 credits on the pre-OSS side without a date."),
    32: ("Herbert M Schnall", "T 5", 1, U, ARCHIVE, (),
         "The full field and literal Army probe miss. Other Schnall work histories lack the middle initial and a military bridge.",
         "Compare the signed full name, service field, duty and independently dated workplace."),
    33: ("Solomon H Schnaps", "PFC", 1, H, TEMPORAL, (),
         "The exact normalized Army comparison identifies an October 1942 reserve entry and the combined accountants and auditors category. No practice or trade name is given.",
         "Find a contemporary practice or payroll source and first active-duty orders."),
    34: ("Lyle M Schneeberger", "S/SGT", 1, U, ID, ("mn-veterans",),
         "The shortened field comparison misses. One initialized literal Army card and other Schneeberger veterans in a regional roster do not bridge to this sergeant.",
         "Check the signed identifier and duty. Do not conflate same-surname roster entries."),
    35: ("William G Schneeflock", "2ND LT", 1, PR, ID, ("oregon",), SNOW,
         "Locate the commission and signed identifier linking the recruit to the OSS second lieutenant. Do not use the unlinked Army occupational field as a teaching career."),
    36: ("Alphonse J Schneider", "S/SGT", 3, H, OCC, (),
         "Exact name and field select May 1942 Army entry and a shipping and receiving clerks category, not a named carrier, warehouse or trade.",
         "Find the workplace in a dated source and distinguish first Army and OSS assignments."),
    37: ("Anthony G Schneider", "T/SGT", 1, H, OCC, (),
         "Exact field and name select April 1941 intake with a combined lines and service work category. The card does not distinguish telegraph, telephone or power duty.",
         "Identify the specific job and employer, excluding later similarly named professionals."),
    38: ("Franklin Q Schneider", "S/SGT", 1, H, OCC, (),
         "Exact initialized name and field select March 1942 intake and an office clerks category, with no office or employer named.",
         "Find the exact office and civilian dates and earliest military posting."),
    39: ("George M Schneider", "2ND LT", 1, U, ID, (),
         "The seven-character lead comparison misses and three initialized literal Army leads lack independent links to this officer.",
         "Find the original commission, branch and a second independent identifier."),
    40: ("Harold J Schneider", "CAPT", 1, U, ID, (),
         "The unnumbered captain has eleven literal Army leads. Similar officer biographies do not corroborate the initialized name, grade and date for this filing.",
         "Compare the signed commission, branch and dated appointment before attributing a prewar job."),
    41: ("Henry Schneider", "OFF", 1, U, ID, (),
         "Seventeen literal Army leads and no protected bridge leave the OFF filing unresolved. The plausible attorney namesake still lacks a second corroborating identifier.",
         "Keep the local law practice and ownership leads unassigned; seek the signed full name and first assignment."),
    42: ("Inez G Schneider", "CAF-5", 1, U, ARCHIVE, (),
         "The exact-name and institutional checks do not connect any candidate to the CAF-5 office. No branch or payroll was inferred.",
         "Review the signed civilian employment record and locate a separately corroborated earlier workplace."),
    43: ("James Schneider", "Major", 1, U, ID, (),
         "The generic name and rank without a compatible card or independent branch marker cannot distinguish the possible wartime officers.",
         "Find a signed commission and original duty and use the complete middle name or service field."),
    44: ("Jerome C Schneider", "SGT", 1, U, ID, (),
         "The exact protected field misses; the single initialized literal lead differs substantially in its field and lacks corroboration.",
         "Find the signed field and duty date before assigning an Army intake or civilian work."),
    45: ("John E Schneider", "T 5", 1, H, TEMPORAL, (),
         "Only the exact field singles out the September 1942 reserve intake from eighteen literal candidates. The particular card supplies no interpretable civilian occupation.",
         "Find active-duty orders and earlier employment; do not use the occupations of other literal candidates."),
}
CARDS = {
    29: ("name_agrees","061142","050",RES),33: ("name_agrees","011042","001",RES),
    36: ("name_agrees","160542","134",ENTRY),37: ("name_agrees","140441","753",ENTRY),
    38: ("name_agrees","280342","105",ENTRY),45: ("name_agrees","300942","992",RES),
}
FULL_MISSES = {32,44}
SHORT_MISSES = {28,34,39}
LITERAL = {28:4,29:3,33:1,34:1,35:1,36:1,37:1,38:1,39:3,40:11,41:17,44:1,45:18}
CODES = {
    29: (171,"Laboratory technicians and assistants"),
    33: (170,"Accountants and auditors"),
    36: (171,"Shipping and receiving clerks"),
    37: (174,"Linemen and servicemen, telegraph, telephone, and power"),
    38: (171,"Clerks, general office"),
}


def verify(db,archive):
    cohort=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),
      coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert cohort==[(PAGE,r,*v[:2],"","230/86/40/02") for r,v in ROWS.items()]
    ids,review=plan(db,PAGE,PAGE,True)
    selected={k:v["row"] for k,v in review.items() if v["row"] in ROWS}
    assert set(selected.values())==set(CARDS)|FULL_MISSES|SHORT_MISSES
    assert all(not review[k]["shared_identifier"] and review[k]["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if r in SHORT_MISSES else "exact_eight_digit")
               for k,r in selected.items())
    found={}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        if row:=selected.get((card.source_record_id,card.person_id)):
            assert row not in found
            found[row]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
    assert found==CARDS
    raw=db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,suffix,
       coalesce(serial_number_normalized,'') FROM source_records WHERE box_number=? ORDER BY 1""",(BOX,)).fetchall()
    probes={}
    for offset in (0,12):
        probes.update(scan_name_leads_bounded(archive,{str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(s,g,m,x))))),v,True)
             for r,s,g,m,x,v in raw[offset:offset+12]}))
    assert not any(v.saturated for v in probes.values())
    assert {int(r):len(v.leads) for r,v in probes.items() if v.leads}==LITERAL
    for r in CARDS:
        hit,=(a for a in probes[str(r)].leads if a.digit_differences==0)
        assert hit.entry_code==CARDS[r][1]
    snow,=probes["35"].leads
    assert snow.entry_code=="191042" and snow.digit_differences is None


def bibliography(old):
    idx,army,tech,code=official()
    docs=[
      dict(index_doc(idx,P,PAGE,28,BOX),locator="Printed p. 413, rows 28–45; Box 685 at 230/86/40/02"),
      dict(army,key=P+"army",locator="Box 685 protected-field and bounded literal-name comparisons"),
      dict(tech,key=P+"tech",locator="Army enlistment and reserve-card layout; civilian category is not an employer"),
      source(P+"npg","https://www.npg.org.uk/collections/search/portrait/mw144811/The-cast-of-As-You-Like-It",
        "The cast of As You Like It","Yevonde","National Portrait Gallery, London","1936/1937",
        "NPG x11654; cast list and note on the Old Vic production and February 1937 transfer",B),
      source(P+"glamour","https://www.ibdb.com/broadway-production/glamour-preferred-1033",
        "Glamour Preferred (Original Broadway Production)","The Broadway League","Internet Broadway Database",
        "1940-11-15/1940-11-23","Opening Night Cast and Production Staff: Stefan Schnabel as Nicholas Jorga; Brock Pemberton, producer",B),
      source(P+"land","https://www.ibdb.com/broadway-production/land-of-fame-1336",
        "Land of Fame (Original Broadway Production)","The Broadway League","Internet Broadway Database","1943-09",
        "Cast and production dates; no documented comparison with his first OSS appointment",B),
      source(P+"cherry","https://www.ibdb.com/broadway-production/the-cherry-orchard-1383",
        "The Cherry Orchard (1944 Revival)","The Broadway League","Internet Broadway Database","1944",
        "Cast and production dates; no documented comparison with his first OSS appointment",B),
      source(P+"welles","https://archives.iu.edu/html/InU-Li-VAC2791.html",
        "Welles mss., 1930–1950","Lilly Library","Indiana University Bloomington",None,
        "Correspondence listing for Stefan Schnabel; finding-aid pointer only, not evidence of a lease or contract",B),
      dict(source(P+"afi","https://catalog.afi.com/Film/27290-JOURNEY-INTO-FEAR",
        "Journey into Fear","American Film Institute","AFI Catalog of Feature Films","1943-02-12",
        "Cast, Production Credits, Details, and History: Purser; production January–March 1942, additional scenes later, February 1943 release",B),
        archival_identifier="AFI Catalog film 27290"),
      source(P+"mn-veterans","https://mnmilarchive.libraryhost.com/repositories/2/digital_objects/25",
        "Grant County Historical Society Veteran Database","Grant County Historical Society","Minnesota Military Museum Archives",
        None,"Alphabetic Schneeberger listings, contextual namesakes only; does not identify Lyle M.",B),
    ]
    for new,key in (("hoover","hoover-schmitz-b847"),("oregon","eugene-registerguard-b847"),
                    ("obit","independent-schnabel-b847"),("ibdb","ibdb-schnabel-b847")):
        delivered,=(doc for doc in old["sources"] if doc["key"]==key)
        docs.append(dict(delivered,key=P+new))
    for pg in sorted({pg for pg,_ in CODES.values()}):
        labels=", ".join(label for image,label in CODES.values() if image==pg)
        docs.append(dict(code,key=P+f"code{pg}",stable_url=code["stable_url"]+f"#page={pg}",locator=f"PDF image {pg}: {labels}"))
    return docs


def organizations(db):
    return [
        existing_org(db,P+"army",ARMY_ID),
        existing_org(db,"infantry-school-b847","df28e5e1-940d-56d1-81db-3ce596e545a7"),
        existing_org(db,"army-air-corps-b847","27378252-f855-504f-b916-d3fb6fb40fd0"),
        dict(key=P+"oldvic",canonical_name="Old Vic Company",historical_name="Old Vic",
             organization_type="repertory theatre company",sector="arts_and_culture",city="London",state_or_region="England",
             country="United Kingdom",normalization_notes="The acting company is distinguished from the Old Vic and New Theatre venues; no payroll claim is made."),
    ]


def roles(row):
    if row==28:
        return [result("army","U.S. Army","Army entry; initial posting not stated","military_assignment","confirmed",A,
                "October 1942 Army entry; OCS reporting date unknown",EARLY,
                "A contemporary OSS officers report places Robert J. Schmitz's Army entry in October 1942.",
                "The report dates Army entry separately from Infantry OCS and the June 1943 OSS assignment.",
                ("hoover",),start="1942-10")]
    if row==31:
        return [
            result("oldvic","Old Vic","Repertory actor; Charles in As You Like It","professional_affiliation","high",B,
                "Joined in 1933; cast documented in 1936–37; exact departure from the company unknown",EARLY,
                "The obituary places Schnabel with the Old Vic from 1933; the National Portrait Gallery identifies him in its 1936–37 cast.",
                "This is work with the company, not a documented payroll contract. The production transferred venues; this does not imply a new employer.",
                ("npg","obit"),start="1933",location=("London","England","United Kingdom")),
            result(None,None,"Actor as Nicholas Jorga in Glamour Preferred","professional_affiliation","high",B,
                "Opening-night cast; production November 15–23, 1940",EARLY,
                "The Broadway League records Schnabel as Nicholas Jorga in the 1940 production.",
                "The production list names the producer and the Booth Theatre venue, but it does not identify the contracting employer.",
                ("glamour",),("ibdb",),start="1940-11-15",location=("New York","New York","United States")),
            result(None,None,"Actor as the Purser in Journey into Fear","professional_affiliation","medium",B,
                "Principal production January–March 1942; release February 1943; actor's shooting dates unknown",OPEN,
                "The AFI catalogue credits Schnabel as the Purser in Journey into Fear.",
                "The production and distribution credits identify companies, not Schnabel's employer. Later additional scenes and his undated OSS start "
                "prevent a secure pre-OSS or immediate sequence for this credit.",("afi",),("obit",)),
        ]
    if row not in CARDS:
        return []
    _, code_date, _, layout=CARDS[row]
    day=historical_entry_date(code_date)
    reserve=layout==RES
    basis=EARLY if row in {36,37,38} else OPEN
    records=[result("army","U.S. Army Enlisted Reserve Corps" if reserve else "U.S. Army",
        "Enlisted Reserve Corps intake" if reserve else "Army intake; first posting not established",
        "military_assignment","high",A,"Intake date; first duty and OSS transfer not dated",basis,
        f"The reviewed Army card dates {'Enlisted Reserve Corps' if reserve else 'Army'} intake to {day}.",
        "Reserve intake does not establish activation or initial duty." if reserve else "Army intake is not a first posting or OSS transfer date.",
        ("army","tech"),start=day)]
    if row in CODES:
        pg,label=CODES[row]
        records.append(result(None,None,label,"unknown","medium",A,"Civilian category on the intake card",basis,
             f"The Army intake record gives the civilian group {label}.",
             "This does not give the named employer, actual duties, or last civilian position.",("army",f"code{pg}")))
    return records


def refine(bundle,old):
    army,=(a for a in old["affiliations"] if a["key"]=="robert-schmitz-infantry-school-b847")
    timing=("The contemporary report places Infantry OCS commissioning in June 1943 and OSS assignment on June 23. "
            "It does not state the date he reported to OCS, graduated, or left Fort Benning.")
    bundle["affiliations"].append(dict(army,start_date=None,end_date="1943-06",
        date_precision="Commission in June 1943; OSS assignment June 23; other OCS dates unknown",research_notes=timing))
    bases={c["key"]:c for c in old["claims"] if c.get("affiliation_key")==army["key"]}
    assert len(bases)==1
    claim,=bases.values()
    bundle["claims"].append(dict(claim,claim_text="Robert J. Schmitz was commissioned through Infantry OCS in June 1943 and assigned to OSS on June 23.",
        evidence_paraphrase="The 1944 account distinguishes entry into the Army, commissioning, and OSS assignment.",
        temporal_assessment=timing,identity_match_assessment=SCHMITZ,match_notes=SCHMITZ,
        sources=[dict(source_key=P+"hoover")]))
    snow,=(a for a in old["affiliations"] if a["key"]=="william-schneeflock-air-corps-b847")
    bundle["affiliations"].append(dict(snow,start_date=None,occupation=None,
        date_precision="Reported October 23, 1942; recruitment and posting effective dates unverified",
        pre_oss_temporal_basis=OPEN,research_notes=SNOW))
    prev,=(c for c in old["claims"] if c.get("affiliation_key")==snow["key"])
    bundle["claims"].append(dict(prev,claim_text="An October 1942 newspaper named William G. Schneeflock as an Army Air Corps mechanic recruit.",
        evidence_paraphrase="The newspaper identifies a mechanic recruitment candidate from Creswell; it does not document an assignment start or commission.",
        temporal_assessment="The date is the publication date, and the relation to first OSS service remains unverified.",
        identity_match_assessment=SNOW,match_notes=SNOW,
        sources=[dict(source_key=P+"oregon"),dict(source_key=P+"army",support_type="context_only")]))


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    old=json.loads((ROOT/"research/evidence-page413-schmitt-schneider-review_batch-847_2026-10-16.json").read_text(encoding="utf-8"))
    docs=bibliography(old)
    cases={r:(n,BOX,ARCHIVE,attempts,ident,status,None,match,f"Box {BOX}: {step}",("army",*refs),roles(r))
           for r,(n,_,attempts,ident,status,refs,match,step) in ROWS.items()}
    out=assemble(db,started,completed,docs,organizations(db),cases,prefix=P,reviewer=REVIEWER,page=PAGE,access_date=DATE)
    old_access={d["key"]:d["access_date"] for d in docs if d["key"] in {P+"hoover",P+"oregon"}}
    for doc in out["sources"]:
        if doc["key"] in old_access:
            doc["access_date"]=old_access[doc["key"]]
    refine(out,old)
    for r,u,a in zip(ROWS,out["person_updates"],out["research_attempts"],strict=True):
        n,_,_,ident,_,_,match,_=ROWS[r]
        a.update(query_variant_type="box685_documentary_review",
                 query_text=f"{n}: printed filing, eligible Army comparison, exact-name checks and dated work or duties.",
                 rejection_reasons=match,candidate_sources_rejected=int(ident in {U,PR} or r in {28,31,45}))
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority:
            u["archival_review_priority"]=priority
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument(f"--{key}",type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
