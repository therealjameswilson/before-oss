"""Reconstruct Box 702 education, press work, legal employment and Army pathways."""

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
from scripts.generate_batch1433_box697_closeout import AMB, H, ID, U, VER, load_old
from scripts.generate_batch1435_box699_closeout import PRE

BOX, PAGE, DATE, P = 702, 423, "2026-12-06", "b1438-box702-"
OUT = ROOT / f"research/evidence-box702-closeout_batch-1438_{DATE}.json"
FIRM = "Oppenheimer, Dickson, Hodgson, Brown & Donnelly"
FIRM_ID = "7e8d4bac-e5ee-5ce9-9c31-19454ad9edfd"
SHEPARD = ("The firm's historical account, which includes Shepard's recollection, places the Yale graduate at its St. Paul office "
           "in 1939 and subsequently in wartime OSS service. Its letterhead description and 1939–42 court reports give the longer "
           "firm name. The officer chronology has no exact intake or OSS transfer date, and the padded Army search does not resolve it.")
ALFRED = ("The initialed Henry W. Sheinwold Army record is separate. The interview with Alfred places his Brooklyn College "
          "attendance before magazine and newspaper work. ACBL dates the beginning of his Bridge World editorial role to 1934; "
          "it does not establish continuous employment through WWII. The interview and obituary document separate work at an unnamed "
          "New York newspaper, but not its exact start, end or verified sequence immediately before OSS.")

ROWS = {
    8:("Avdulla Sheh",1,U,ARCHIVE,"The index supplies no field or dated prior affiliation. Variant searches do not connect a wartime person to the filing.",
       "Seek a signed name, locality, and dated prior work or service; do not infer nationality or silently substitute Shehu.",()),
    9:("Alfred Sheinwold",1,H,PRE,ALFRED,
       "Locate the early mastheads, the named New York newspaper and the first wartime appointment. Keep education and the two editorial contexts separate.",
       ("acbl","profile","obit")),
    10:("Henry W Sheinwold",1,H,TEMPORAL,"The nonshared exact field and name date February 1943 Army intake. The general-office clerical category does not name a workplace. This is not Alfred's literary career.",
        "Obtain the first posting and OSS reporting dates and a signed prior civilian job statement.",()),
    11:("Emily L Shek",1,U,ID,"The alphanumeric field is not eligible for an Army numeric comparison. A single literal-name lead is not an identity or previous-job bridge.",
        "Verify the field and signed name on the original jacket; check staff assignment and earlier employment.",()),
    12:("Raymond T Shelby",1,U,ARCHIVE,"The short field and initialized name supply no securely dated workplace or military assignment.",
        "Determine the record system for the short field before linking a name or inferring a personnel category.",()),
    13:("Arnold H Sheldon",3,H,TEMPORAL,"The exact field and initialized name support April 1943 Army intake. The laboratory grouping does not specify a lab, scientific specialty, employer or military assignment.",
        "Find the pre-service laboratory and date the first Army and OSS orders.",()),
    14:("George F Sheldon",1,H,TEMPORAL,"One of two bounded literal names agrees with the exact nonshared field. His July 1943 card gives the historical student category, but no school, degree or OSS transfer date.",
        "Find the school and dates of attendance. Verify chronology before assigning any documented earlier work.",()),
    15:("Helen S Sheldon",1,AMB,ID,"The unnumbered and initialized filing has no independent corroboration of an earlier job or affiliation.",
        "Check the signed file and date-bounded prior work statements before using any same-name results.",()),
    16:("Bonnie F Shelley",1,U,ARCHIVE,"The exact name comparison adds no distinct identity or employer information beyond the unnumbered filing.",
        "Obtain a signed full name and pre-employment history.",()),
    17:("Edna E Shelley",1,U,ARCHIVE,"No independently dated earlier work was linked to this unnumbered filing.",
        "Review signed forms, name variants if documented, and previous work or institutional history.",()),
    18:("James G Shelley",1,H,TEMPORAL,"The exact field and name date September 1942 Enlisted Reserve Corps entry. The civilian public-service policing category supplies no rank, department or evidence of immediate active duty.",
        "Find the actual agency and first active-duty and OSS orders; do not assume Reserve entry is transfer or identify a police department.",()),
    19:("Howard W Shelton",1,AMB,ID,"Wartime namesakes do not establish a link to this unnumbered initialized filing or prior work.",
        "Use the original signature, prior work and agency orders rather than name agreement alone.",()),
    20:("Ollie M Shelton",1,U,ARCHIVE,"The printed initialized person cannot yet be given a documented pre-OSS institutional role.",
        "Request complete name and employer statement from the original case materials.",()),
    21:("Lucille M Sheneman",1,U,ARCHIVE,"The uncommon written name nevertheless lacks an independently confirmed wartime identity or earlier work.",
        "Check signed alternate surnames if documented, and any pre-OSS appointment or work statement.",()),
    22:("Gordon Shepard",1,H,VER,SHEPARD,
        "Find signed entry and OSS transfer papers, confirm the precise Yale credential, and avoid adopting an unlinked Army namesake's record.",
        ("firmhistory","memoir","letterhead","egan","deluxe","overpeck","guardian")),
}
CARDS = {
    10:(("SHEINWOLD","HENRY","W"),"100243","105",ENTRY,171,"Clerks, general office","unknown"),
    13:(("SHELDON","ARNOLD","H"),"270443","050",ENTRY,171,"Laboratory technicians and assistants","unknown"),
    14:(("SHELDON","GEORGE","F"),"220743","992",ENTRY,304,"Students (school not identified)","student"),
    18:(("SHELLEY","JAMES","G"),"280942","266",RES,172,"Police officers and detectives, public service","unknown"),
}
RANKS = {13:"PFC",14:"PFC",22:"2ND LT"}
LITERALS = {10:1,11:1,13:1,14:2,18:1}


def verify(db, archive):
    raw = db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? AND source_page=? ORDER BY 1""",(BOX,PAGE)).fetchall()
    assert [tuple(x)[:5] for x in raw] == [(r,v[0],RANKS.get(r,""),"","230/86/40/05") for r,v in ROWS.items()]
    assert db.execute("SELECT count(*) FROM source_records WHERE box_number=?",(BOX,)).fetchone()[0]==15
    ids, diag = plan(db,PAGE,PAGE,True)
    selected = {k:v["row"] for k,v in diag.items() if v["row"] in ROWS}
    assert set(selected.values()) == CARDS.keys() | {22}
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"] ==
               ("seven_digit_zero_padded_lead" if r==22 else "exact_eight_digit")
               for k,r in selected.items())
    found = {}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        r = selected.get((card.source_record_id,card.person_id))
        if r:
            assert r not in found and card.alignment=="name_agrees"
            found[r] = (tuple(_tokens(card.army_name)),card.entry_date_code,card.occupation_code,card.card_layout)
    assert found == {r:val[:4] for r,val in CARDS.items()}
    counts = {}
    for i in range(0,len(raw),12):
        probes = {str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                  for r,_,_,_,_,s,f,m,x,v in raw[i:i+12]}
        for k,v in scan_name_leads_bounded(archive,probes).items():
            assert not v.saturated
            if v.leads:
                counts[int(k)] = len(v.leads)
    assert counts == LITERALS


def roles(r):
    if r in CARDS:
        _, date, _, layout, cp, label, relationship = CARDS[r]
        day = historical_entry_date(date)
        verb = "Enlisted Reserve Corps entry" if layout==RES else "Army intake"
        timing = ("The reserve event is not an active-duty reporting date." if layout==RES else
                  "The card documents intake, not the first active-duty posting.")
        return [
            result("army","U.S. Army",verb+"; first posting not established","military_assignment","high",A,
                "Dated official card event only",OPEN,f"The exact Army match dates {verb} to {day}.",
                timing+" The date of this individual's OSS relationship is not established.",("army","tech"),start=day),
            result(None,None,label,relationship,"medium",A,"Civilian category recorded on Army card",OPEN,
                f"The occupation table identifies the civilian grouping {label}.",
                "This does not identify a specific employer, agency, school or military unit, or prove the chronology relative to OSS.",
                ("army",f"code{cp}")),
        ]
    if r==9:
        return [
            result("brooklyn","Brooklyn College","Student","student","medium",C,"Reported attendance before 1930s editorial work; term unknown",EARLY,
                   "A first-person profile places Sheinwold at Brooklyn College when he took up competitive bridge.",
                   "The chronological context is prewar. Neither a degree nor campus employment is documented.",
                   ("profile",),("obit",),location=("Brooklyn","New York","United States")),
            result(None,None,"Newspaper staff member; bridge columnist","employment","high",C,
                   "About two years before wartime service, according to his 1993 profile; precise dates unknown",EARLY,
                   "An interview-based profile identifies staff work writing bridge columns for an unnamed New York newspaper.",
                   "The title of the paper and the interval to OSS are not given; it is neither the magazine nor later syndication.",
                   ("profile","obit"),field="unnamed",location=("New York","New York","United States")),
        ]
    if r==22:
        return [result("yale","Yale","Student; reported graduate","student","medium",B,"Graduated before firm entry in 1939; school or degree not specified",EARLY,
                       "The institutional firm history places Yale graduation before Shepard's bar admission and 1939 appointment.",
                       "The source does not specify the Yale school or degree. Attendance is not university employment.",
                       ("firmhistory",),("memoir",),location=("New Haven","Connecticut","United States"))]
    return []


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=load_old("evidence-page423-sheeks-shepard-review_batch-866_2026-10-17.json")
    prior={s["key"]:s for s in old["sources"]}
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,PAGE,8,BOX),locator="Printed p. 423 rows 8–22; location 230/86/40/05"),
          dict(army,key=P+"army",locator="Box 702; protected comparison fields withheld"),
          dict(tech,key=P+"tech",locator="PDF images 44–46; Army intake and Reserve date, civilian occupation fields")]
    for cp in sorted({v[4] for v in CARDS.values()}):
        docs.append(dict(code,key=P+f"code{cp}",stable_url=code["stable_url"]+f"#page={cp}",
                         locator=f"PDF image {cp}; "+("amended Students grouping" if cp==304 else "civilian occupation table")))
    docs.extend(dict(prior[k],key=P+a,**edits) for a,k,edits in (
        ("profile","latimes-alfred-sheinwold-1993",{}),("obit","latimes-alfred-sheinwold-1997",{}),
        ("memoir","rchs-gordon-shepard-2011",{"locator":"Printed p. 27; PDF image 5; starts at firm in 1939 and serves in OSS"}),
    ))
    docs.extend(source(P+k,url,t,a,pub,date,loc,q) for k,url,t,a,pub,date,loc,q in (
        ("acbl","https://cdn.acbl.org/nabc/2022/02/bulletins/db2.pdf#page=10",
         "Daily Bulletin, Providence NABC: Alfred Sheinwold","American Contract Bridge League","American Contract Bridge League",
         "2022-07-16","PDF image 10 and printed p. 10, lower left; a Bridge World editor from 1934",B),
        ("firmhistory","https://rchs.com/wp-content/uploads/2015/11/RCHS_Spring1997_Martin.pdf#page=12",
         "Oppenheimer Wolff & Donnelly and Its 111-Year History—1886–1997","Virginia L. Martin","Ramsey County Historical Society",
         "1997","PDF image 12, printed p. 13, central column; Shepard recalls his work; Yale, legal hire, wartime interruption and return",B),
        ("letterhead","https://rchs.com/wp-content/uploads/2015/11/RCHS_Spring1997_Martin.pdf#page=7",
         "Oppenheimer Wolff & Donnelly and Its 111-Year History—1886–1997","Virginia L. Martin","Ramsey County Historical Society",
         "1997","PDF image 7, Moving Up; description of the predecessor's 1930s letterhead",B),
        ("egan","https://syfert.com/federal/circuits/cases/102-f-2d-373/egan-chevrolet-co-v-bruner",
         "Egan Chevrolet Co. v. Bruner, 102 F.2d 373","U.S. Court of Appeals for the Eighth Circuit","Federal Reporter (public reproduction)",
         "1939","Counsel list: historical firm name only; no assertion Shepard appeared as counsel",A),
        ("deluxe","https://www.leagle.com/decision/194032336fsupp2871219","In re De Luxe Oil Co., 36 F. Supp. 287",
         "U.S. District Court for the District of Minnesota","Federal Supplement (public reproduction)","1940",
         "Counsel list for Leach and the predecessor firm; no assertion Shepard appeared as counsel",A),
        ("overpeck","https://www.casemine.com/judgement/us/5914a2e0add7b0493469f7e5",
         "In re Guardianship of Overpeck","Minnesota Supreme Court","Minnesota Reports (public reproduction)","1942-01-23",
         "Counsel list, predecessor firm still named; an appearance by Foster, not Shepard",A),
        ("guardian","https://www.opc.org/cfh/guardian/Volume_13/1944-02-10.pdf#page=20",
         "The Presbyterian Guardian: reports on servicemen",None,"Orthodox Presbyterian Church","1944-02-10",
         "PDF image 20, Gresham item; unbridged same-name soldier, not a source for Shepard's 1942 induction",C),
    ))
    firm=existing_org(db,"oppenheimer-wolff-donnelly-b866",FIRM_ID)
    assert firm["canonical_name"]=="Oppenheimer Wolff & Donnelly"
    firm.update(canonical_name=FIRM,historical_name=FIRM,aliases=list(dict.fromkeys([
        "Oppenheimer Dickson Hodgson Brown and Donnelly","Oppenheimer Wolff & Donnelly",*firm["aliases"]])),
        normalization_notes="Name attested in period counsel lists in 1939–42 and the 1930s letterhead described by the firm's historian. "
                            "Later firm names remain searchable aliases, not the name recorded in the relevant period.")
    orgs=[firm,existing_org(db,P+"army",ARMY_ID),
          existing_org(db,"the-bridge-world-b866","782bc25d-6e98-5988-b09d-6352dac29b8f"),
          existing_org(db,P+"brooklyn","8f419f2a-9478-5d6d-944c-1949855cf8c5"),
          existing_org(db,P+"yale","918dedde-f9d1-5db1-8304-5c218a06b9b5")]
    cases={r:(n,BOX,{9:PRE,22:VER}.get(r,ARCHIVE),count,identity,status,None,why,
              f"Box {BOX}: {follow}",tuple(dict.fromkeys((*refs,"army"))),roles(r))
           for r,(n,count,identity,status,why,follow,refs) in ROWS.items()}
    out=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer="Before OSS: Box 702 documentary review",page=PAGE,access_date=DATE)
    for r,u,a in zip(cases,out["person_updates"],out["research_attempts"],strict=True):
        name,_,identity,_,why,_,_=ROWS[r]
        a.update(query_variant_type="box702_documentary_review",
                 query_text=f"{name}: printed index, eligible exact fields, bounded Army name search, and employment or chronology evidence.",
                 rejection_reasons=why,candidate_sources_rejected=int(identity in {U,AMB} or r==22))
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority:
            u["archival_review_priority"]=priority
    revise(out,old)
    return out


def revise(out,old):
    def add(kind,key,**edits):
        row,=(o for o in old[kind] if o["key"]==key)
        out[kind].append(dict(row,**edits))
    def links(*keys,context=()):
        return [dict(source_key=P+k) for k in keys]+[dict(source_key=P+k,support_type="context_only") for k in context]

    add("affiliations","alfred-sheinwold-bridge-world-b866",end_date=None,employer_name_status="named",
        date_precision="Editorial work from 1934 in retrospective account; pre-OSS end date undetermined",
        research_notes="The bulletin gives a longer span through 1963. Do not interpret this as a continuous prewar and wartime term; "
                       "the named editorial role and the unnamed newspaper job are separately documented.")
    add("claims","other-alfred-sheinwold-bridge-world-b866",
        claim_text="Alfred Sheinwold was an editor at The Bridge World beginning in 1934.",
        evidence_paraphrase="The association bulletin identifies him as an editor of the magazine beginning in 1934.",
        identity_match_assessment=ALFRED,match_notes="Magazine editorial work is distinct from his later prewar newspaper staff work.",
        temporal_assessment="The documented start precedes OSS; continuity, the exact title and the immediate predecessor remain unproved.",
        sources=links("acbl",context=("profile","obit")))
    # Preserve the existing occupation claim key and tie it to the actual
    # unnamed-employer affiliation without publishing duplicate claims.
    out["claims"]=[c for c in out["claims"] if c["key"]!=P+"9-2-claim"]
    add("claims","occupation-alfred-sheinwold-newspaper-b866",affiliation_key=P+"9-2",
        claim_type="other_pre_oss_affiliation",identity_match_assessment=ALFRED,
        temporal_assessment="Documented before wartime OSS service; no date or named paper supports an immediate-predecessor claim.",
        match_notes="The interview and obituary do not name the newspaper. Later publications and syndication are not proof of the earlier employer.",
        sources=links("profile","obit"))
    add("claims","identity-alfred-sheinwold-b866",identity_match_assessment=ALFRED,sources=links("index","profile","obit",context=("acbl",)))
    add("affiliations","gordon-shepard-oppenheimer-b866",organization_name_as_found=FIRM,employer_name_status="named",
        end_date=None,date_precision="Joined in 1939; date of wartime departure not established",immediate_pre_oss=False,
        research_notes="The contemporary firm name is attested in court reports. The reference to wartime interruption does not date "
                       "the last day of practice or the initial military/OSS assignment.")
    add("claims","identity-gordon-shepard-b866",identity_match_assessment=SHEPARD,
        sources=links("index","firmhistory","memoir",context=("letterhead","guardian")))
    add("claims","last-civilian-gordon-shepard-b866",claim_text=f"{FIRM} was Gordon Shepard's last documented civilian employer before wartime service.",
        evidence_paraphrase="The firm history places his legal hire in 1939, before wartime service. The long firm name is attested in contemporary counsel listings.",
        temporal_assessment="The sources bound civilian practice to the period before wartime service, but do not supply a first assignment, date of entry, or immediate OSS predecessor.",
        sources=links("firmhistory","memoir","letterhead",context=("egan","deluxe","overpeck")))
    add("claims","immediate-gordon-shepard-b866",publication_status="needs_review",claim_confidence="low",
        claim_text="The immediate pre-OSS affiliation of Gordon Shepard is not established.",
        evidence_paraphrase="The firm history documents the last civilian work but does not identify the wartime reporting or transfer sequence.",
        identity_match_assessment=SHEPARD,temporal_assessment="Do not treat postwar retrospective sequence as evidence of an immediate transfer.",
        match_notes="Withheld from public results pending personnel orders. The last civilian employer remains a distinct supported claim.",
        sources=links("firmhistory",context=("guardian",)))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+name,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
