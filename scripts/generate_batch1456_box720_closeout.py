"""Box 720 documentary review, with protected Army comparisons kept private."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import re
import sqlite3
import subprocess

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
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1451_box715_closeout import PREWAR

BOX, PAGE, DATE, P = 720, 432, "2026-12-06", "b1456-box720-p432-"
OUT = ROOT / f"research/evidence-box720-closeout_batch-1456_{DATE}.json"
JANE = ("The biographical sheet gives Jane Constance Smiley, and a separate firsthand interview names Jane C. Smiley "
        "with OSS in Cairo. Cornell independently records wartime OSS service and details her education. The initialed filing "
        "is the stronger match; no signed jacket or protected field ties the uninitialed filing to the same person.")
BARE = ("The previously attached Jane Smiley Hart biography names Jane Constance Smiley in its full-name data sheet, "
        "and independent interview evidence explicitly uses Jane C. Smiley in OSS. The distinct initialed filing is stronger. "
        "Do not attribute that teaching job to this uninitialed filing or merge the files without archival evidence.")
SMILLIE = ("The OSS index, Army intake card and original War Department casualty roll agree on the nonshared protected field "
           "and compatible name; the Army sources add Jr. A separate 274th Infantry roster lists the same initialized name "
           "with Jr. The sources do not date any OSS detail or identify a civilian employer.")
SMETS = ("The compiled 1945 chronology agrees on Jan Smets and Belgian service context. No independently verified signed service "
         "or OSS file links the record. A wartime event alone is not an earlier assignment or identity proof.")

# Printed spelling, starting disposition, identity decision, review outcome,
# application-specific evidence or rejection notes, next archival action, sources.
ROWS = {
    20: ("Kathryn W Smail",ARCHIVE,U,ARCHIVE,"The blank-rank row and name/initial variants do not connect a dated job. Kathleen Smail is not a supported alternate name.","Find the signed middle name and earliest personnel application.",()),
    21: ("Martha V Smail",ARCHIVE,U,ARCHIVE,"The printed initial V is clear. Smail family notices and first-name matches lack identity identifiers or attach the name to another person.","Request signed identity and the civilian experience section.",()),
    22: ("Dorris Smalet",ARCHIVE,U,ARCHIVE,"Dorris is the printed spelling. Doris and doubled-consonant variants did not identify matching wartime work or a corroborated institutional record.","Locate the original written name and recruiting papers.",()),
    23: ("Francis M Small",ARCHIVE,U,ARCHIVE,"The broad wartime Small and Francis Small results are not evidence about this initialized filing. No protected comparison field is printed.","Find the complete middle name and branch before matching a namesake.",()),
    24: ("Joe R Small",OCC,H,OCC,"The Army-reserve card matches the nonshared field and name. Its civilian category indicates student status; it names no school and does not date activation.","Find the enrolment record and original reserve-to-active-duty papers.",()),
    25: ("Robert G Smalley",ARCHIVE,U,ID,"One literal Army lead has no protected index field or independently linked OSS reference. Other Smalley and Small military biographies were not attributed.","Compare signed identification and first posting with the sole literal lead.",()),
    26: ("Jessica M Smart",ARCHIVE,U,ARCHIVE,"Searches on Jessica Smart and initialized forms did not link a period employer. Recent namesakes and Thomas Smart's Army record do not belong to this filing.","Locate a signed work history or dated employer reference.",()),
    27: ("Thomas W Smart",OCC,H,OCC,"The exact, nonshared Army match identifies his intake and a broad managers and officials category. It does not identify the industry, title, or organization.","Verify the job title and workplace from signed civilian work history.",()),
    28: ("Mary E Smathers",ARCHIVE,U,ARCHIVE,"The name and initial retrieved no independently linked wartime job. Similar Smathers personnel and undated namesake references do not resolve the filed identity.","Find the signed middle name and recruiting or transfer papers.",()),
    29: ("Alvin L Smay",ARCHIVE,U,ID,"The printed note reads two midd. The nonshared exact Army comparison misses, and current namesakes provide no historical bridge.","Check both middle names and the original field transcription before testing alternative records.",()),
    30: ("Stanley Smeeton",ARCHIVE,U,ID,"A literal Army name hit is not independently linked to the unnumbered filing. British or Dominion records about other given names do not establish his nationality or service.","Find signed name and branch or nationality before choosing a service file.",()),
    31: ("John C Smeltzer",OCC,H,OCC,"The exact Army match records an electricians grouping. Neither a later burial index nor a similarly named serviceman identifies a civilian employer.","Find an electrician's employer and check first assignment or transfer orders.",()),
    32: ("Jan Smets",ARCHIVE,"probable",ARCHIVE,SMETS,"Compare Belgian and British personnel papers with the indexed jacket; seek an independently dated earlier posting or civilian employment.",("smets",)),
    33: ("Jane Smiley",PREWAR,U,ID,BARE,"Compare both signed jackets and their OSS dates before making any identity or teaching attribution to this row.",("hart-name","parker","anera","cornell")),
    34: ("Jane C Smiley",ARCHIVE,H,OCC,JANE,"Identify the unnamed Alfred public school through contemporary staff records. Compare the two signed OSS jackets to test possible duplication.",("hart","hart-name","parker","anera","cornell","obit")),
    35: ("Wiliam C Smiley",OCC,H,OCC,"The nonshared Army field, surname and initials agree; the card spells the given name William rather than Wiliam. The Army-reserve entry and managerial category do not establish the workplace.","Retain both spellings and check activation dates, signed role and employer.",()),
    36: ("Thomas T Smillie",OCC,"confirmed",TEMPORAL,SMILLIE,"Find the name of the grounds employer, and obtain the first duty and any OSS detail orders rather than inferring an earlier 274th posting.",("casualty","roster","burial")),
    37: ("Walter W Smirnow",OCC,H,OCC,"His exact Army card identifies the broad utility and communications line work grouping. Neither the category nor a similar Smirnow family name identifies the company.","Locate career records naming a utility or communication employer and the first military post.",()),
    38: ("Alfred G Smith",ARCHIVE,U,ID,"The padded comparison misses. Ten literal-name leads demonstrate the risk of a namesake match and none supplies an independent link to this filing.","Inspect the original unpadded field, full middle name and wartime assignment before re-querying.",()),
    39: ("Aline Smith",ARCHIVE,U,ARCHIVE,"The broad OSS search finds Aline Griffith, not a documented alternate name for this Aline Smith. No job is assigned from that biography.","Find a signed name and prior employer. Do not attach the Griffith profile absent a direct alias link.",()),
    40: ("Amy E Smith",ARCHIVE,U,ARCHIVE,"Neither the printed initial nor broad contemporary searches distinguished an indexed person from Smith namesakes.","Find complete middle name, locality and first appointment to disambiguate.",()),
    41: ("Anne C Smith",ARCHIVE,U,ARCHIVE,"Anne and Ann variants provide no second identifier or dated employer. The name is not enough to use another Smith filing.","Find the original application and verify names and dated employer references.",()),
    42: ("Arline Smith",ARCHIVE,U,ID,"The one literal Army lead has no printed protected field; neither the name nor spelling variants establish a specific prior job.","Compare a full signed name and first assignment with the literal lead.",()),
    43: ("Arthur E Smith",ARCHIVE,U,ID,"The nonshared exact comparison misses, and the bounded literal search saturates. Common-name results cannot be attributed to the index filing.","Find the original field, complete middle name and two independent identity clues before expanding searches.",()),
    44: ("Asa A Smith",OCC,H,OCC,"The exact Army match records a bookkeeping and non-bank-cashier classification. That is not evidence of a particular shop or an occupational sequence.","Find the workplace and earliest posting in his signed Army or OSS papers.",()),
}

CARDS = {
    24: ("name_agrees","081042","992",RES,"SMALL JOE R",304,"Student category; institution not identified"),
    27: ("name_agrees","151242","097",ENTRY,"SMART THOMAS W",171,"Managers and officials, not elsewhere classified"),
    31: ("name_agrees","291242","497",ENTRY,"SMELTZER JOHN C",174,"Electricians"),
    35: ("name_conflict","250842","098",RES,"SMILEY WILLIAM C",171,"Managers and officials, not elsewhere classified"),
    36: ("name_agrees","020643","340",ENTRY,"SMILLIE THOMAS T JR",172,"Gardeners and groundskeepers, including parks and cemeteries"),
    37: ("name_agrees","040342","553",ENTRY,"SMIRNOW WALTER W",174,"Linemen and servicemen, telegraph, telephone, and power"),
    44: ("name_agrees","220743","101",ENTRY,"SMITH ASA A",171,"Bookkeepers and cashiers, except bank cashiers"),
}
LEGACY_SLUGS = {24:"joe-r-small",27:"thomas-w-smart",31:"john-c-smeltzer",35:"wiliam-c-smiley",
                36:"thomas-t-smillie",37:"walter-w-smirnow",44:"asa-a-smith"}
LITERAL = {24:(1,False),25:(1,False),27:(1,False),30:(1,False),31:(1,False),37:(1,False),
           38:(10,False),42:(1,False),43:(0,True),44:(1,False)}


def verify(db, archive, casualty_crop):
    rows = db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    notes = {29:"two midd",32:"Belgian"}
    assert [tuple(r)[:6] for r in rows] == [
        (PAGE,r,v[0],"S/Sgt" if r==24 else "",notes.get(r,""),"230/86/40/07") for r,v in ROWS.items()
    ]
    ids, diag = plan(db,PAGE,PAGE,True)
    selected = {k:v["row"] for k,v in diag.items() if v["row"] in ROWS}
    assert len(selected)==10 and set(selected.values())==set(CARDS)|{29,38,43}
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"] ==
               ("seven_digit_zero_padded_lead" if r==38 else "exact_eight_digit") for k,r in selected.items())
    actual = {}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        row = selected.get((card.source_record_id,card.person_id))
        if row is not None:
            assert row not in actual
            actual[row] = (card.alignment,card.entry_date_code,card.occupation_code,card.card_layout,card.army_name)
    assert actual == {r:v[:5] for r,v in CARDS.items()}
    counts = {}
    for start in range(0,len(rows),12):
        probes = {str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                  for _,r,_,_,_,_,s,f,m,x,v in rows[start:start+12]}
        counts.update({int(r):(len(h.leads),h.saturated) for r,h in scan_name_leads_bounded(archive,probes).items()
                       if h.leads or h.saturated})
    assert counts == LITERAL
    # OCR is limited to the single cropped image-only honor-list entry.
    # Neither the recognized text nor the compared identifier is emitted.
    (expected,), = db.execute("SELECT serial_number_normalized FROM source_records WHERE source_page=? AND source_row_number=36",(PAGE,))
    (hits,), = db.execute("SELECT count(*) FROM source_records WHERE serial_number_normalized=?",(expected,))
    ocr = subprocess.run(["tesseract",str(casualty_crop),"stdout","--psm","7"],
                         capture_output=True,text=True,check=True).stdout
    if hits!=1 or not re.search(r"SM[I1L][L1][L1]IE|SMILLIE",ocr,re.I) or expected not in re.sub(r"\D","",ocr):
        raise ValueError("The protected field or name did not match in the bounded honor-list crop.")


def roles(r):
    if r == 34:
        return [
            result("cornell-org","Cornell University","Undergraduate; B.A. recorded","student","high",B,
                   "Cornell lists the B.A. in 1942",EARLY,
                   "Cornell records Jane Smiley Hart's B.A. in 1942. The oral-history biography identifies the same university.",
                   "The university is an educational affiliation, not a named employer. Cornell places OSS after graduation.",
                   ("obit","hart","cornell"),end="1942",location=("Ithaca","New York","United States")),
            result("school","Public school in Alfred, New York (name not recorded)","English teacher","employment","high",B,
                   "One year reported; the dates of employment are not stated",EARLY,
                   "The oral-history summary describes one year teaching English at an unnamed public school in Alfred, New York.",
                   "ANERA places school teaching before wartime OSS work in Cairo. The school, exact calendar dates and immediate transition are not known.",
                   ("hart","anera"),("cornell","obit"),location=("Alfred","New York","United States"),field="unnamed"),
        ]
    if r not in CARDS:
        return []
    _,dt,_,layout,_,_,_=CARDS[r]
    event = "Enlisted Reserve Corps entry" if layout==RES else "Army intake"
    timing = ("This is a reserve entry date, not active-duty activation or OSS posting." if layout==RES else
              "The card dates Army intake, not the first active posting or any OSS assignment.")
    out=[result("army","U.S. Army",f"{event}; first posting not established","military_assignment","confirmed" if r==36 else "high",A,
                "Dated Army-card event only",OPEN,f"The matched Army card records {event} on {historical_entry_date(dt)}.",
                timing,("army","tech"),start=historical_entry_date(dt))]
    if r==36:
        out.append(result("army","274th Infantry Regiment, 70th Infantry Division","Private, Company C, 274th Infantry Regiment",
                          "military_assignment","medium",C,"Documented wartime unit; exact posting dates not established",OPEN,
                          "The regimental roster and burial record identify Thomas T. Smillie Jr. with the 274th Infantry Regiment.",
                          "Neither source dates an OSS detail or places the regiment immediately before such a detail.",
                          ("roster","burial"),("army",)))
    return out


def docs(old):
    idx,army,tech,codes=official()
    out=[dict(index_doc(idx,P,PAGE,20,BOX),locator="Printed p. 432, rows 20–44; Box 720; protected fields withheld"),
         dict(army,key=P+"army",locator="Bounded Box 720 comparisons; protected fields and raw rows withheld"),
         dict(tech,key=P+"tech",locator="PDF images 44–46; intake event and civilian-category field definitions")]
    for n in (171,172,174,304):
        out.append(dict(codes,key=P+f"code{n}",stable_url=codes["stable_url"]+f"#page={n}",
                        locator=f"PDF image {n}; Army civilian categories"))
    prior={v["key"]:v for v in old["sources"]}
    out += [dict(prior["anera-hart-b885"],key=P+"anera",stable_url=prior["anera-hart-b885"]["stable_url"]+"#page=2"),
            dict(prior["smets-infiltration-b885"],key=P+"smets",stable_url=prior["smets-infiltration-b885"]["stable_url"]+"#page=219")]
    jane="https://tile.loc.gov/storage-services/service/mss/mfdip/2004/2004har13/2004har13.pdf"
    parker="https://tile.loc.gov/storage-services/service/mss/mfdip/2004/2004har14/2004har14.pdf"
    for k,url,title,author,pub,date,loc,q in (
        ("hart",jane+"#page=1","Interview with Jane Smiley Hart","Penne Laingen","Library of Congress / ADST","1988-03-30","Editorial summary, PDF image 1; education and one year teaching English in Alfred",B),
        ("hart-name",jane+"#page=94","Interview with Jane Smiley Hart","Penne Laingen","Library of Congress / ADST","1988-03-30","Biographical sheet, PDF image 94; full name before marriage and college",B),
        ("parker",parker+"#page=9","Interview with Parker T. Hart","Association for Diplomatic Studies and Training",
         "Library of Congress / ADST",None,"PDF image 9; explicit Jane C. Smiley and wartime OSS identification",B),
        ("cornell","https://ecommons.cornell.edu/bitstream/handle/1813/41350/2012_NovemberDecember.pdf#page=60",
         "Cornell Alumni Magazine class notes, November–December 2012",None,"Cornell University Library eCommons","2012-11",
         "PDF image 60; OSS service 1943–45 and State Department and SAIS chronology after the war",B),
        ("obit","https://cornellalumnimagazine.com/images/stories/cam_issues/2013_janfeb/Jf13_Obits.pdf#page=2",
         "Cornell Alumni Magazine obituaries, January–February 2013",None,"Cornell Alumni Magazine","2013-01",
         "PDF image 2, Jane Smiley Hart; B.A. 1942 and wartime OSS corroboration",B),
        ("roster","https://trailblazersww2.org/rosters/C_274.pdf#page=6","Company C, 274th Infantry Regiment roster",None,
         "70th Infantry Division Association",None,"PDF image 6; Thomas T. Smillie Jr., private; private details withheld",C),
        ("casualty","https://nara-media-001.s3.amazonaws.com/arcmedia/media/images/28/31/28-3059a.gif",
         "World War II Honor List of Dead and Missing Army and Army Air Forces Personnel from Massachusetts",
         "War Department, Adjutant General's Office","National Archives and Records Administration","1946-06",
         "NAID 305294, printed p. 27, Middlesex; Thomas T. Smillie Jr., protected field withheld",A),
        ("burial","https://www.interment.net/data/france/epinal/epinal-american-cemetery/records-s.htm","Épinal American Cemetery: burials, S",
         None,"Interment.net (cemetery transcription)",None,"Thomas T. Smillie Jr. entry; regiment and grade; protected fields withheld",
         "D_correlative_or_secondary"),
    ):
        out.append(source(P+k,url,title,author,pub,date,loc,q))
    return out


def revise(b,old,pids):
    def add(kind,key,**edits):
        prior,=(v for v in old[kind] if v["key"]==key)
        b[kind].append(dict(prior,**edits))

    def links(*keys):
        return [dict(source_key=P+k) for k in keys]

    for r,s in LEGACY_SLUGS.items():
        _,_,_,_,why,_,refs=ROWS[r]
        _,dt,_,layout,_,page,label=CARDS[r]
        timing=("The civilian category is recorded on the reserve card; it does not date active duty or OSS transfer." if layout==RES else
                "This is a civilian category on the intake card. It does not name an employer, precise duties or when the person joined OSS.")
        add("affiliations",s+"-occupation-b885",occupation=label,pre_oss_temporal_basis=OPEN,identity_confidence=ROWS[r][2],
            date_precision=f"Civilian grouping on Army card dated {historical_entry_date(dt)}; no dates of work",
            start_date=None,end_date=None,research_notes=timing)
        add("claims","occupation-"+s+"-b885",claim_text=f"The Army civilian category for {ROWS[r][0]} is {label.lower()}.",
            evidence_excerpt=None,evidence_paraphrase=f"The matched Army card and the codebook support the category {label.lower()}.",
            identity_match_assessment=why,match_notes=why,temporal_assessment=timing,sources=links("army",f"code{page}"))
        add("claims","identity-"+s+"-b885",identity_match_assessment=why,match_notes=why,
            claim_confidence="confirmed" if r==36 else "high",sources=links("index","army",*refs))
    add("affiliations","jane-smiley-alfred-school-b885",organization_key=P+"school",identity_confidence=U,
        claim_confidence="low",publication_status="rejected",research_notes=BARE)
    for key in ("identity-jane-smiley-hart-b885","employment-jane-smiley-school-b885"):
        add("claims",key,claim_text="The evidence about Jane Smiley Hart more strongly matches the separate Jane C Smiley filing.",
            evidence_excerpt=None,evidence_paraphrase=BARE,identity_match_assessment=BARE,match_notes=BARE,temporal_assessment=BARE,
            claim_confidence="low",publication_status="rejected",sources=links("index","hart-name","parker"))
    b["claims"].append(dict(key=P+"jane-c-identity",person_id=pids[34],claim_type="identity",
        claim_text="Jane C Smiley is the stronger match for the documented Jane Constance Smiley who served in OSS in Cairo.",
        evidence_paraphrase="The oral-history biographical record gives the full name; another participant names Jane C. Smiley in the same office.",
        identity_match_assessment=JANE,match_notes=JANE,temporal_assessment="Cornell reports 1943–45 service; no exact appointment date is documented.",
        source_quality=B,claim_confidence="high",publication_status="published",sources=links("index","hart-name","parker","cornell")))
    add("claims","identity-jan-smets-b885",identity_match_assessment=SMETS,match_notes=SMETS,
        temporal_assessment="The 1945 event alone does not establish a pre-OSS chronology.",sources=links("index","smets"))


def build(db,archive,casualty_crop,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes start.")
    db.row_factory=sqlite3.Row
    verify(db,archive,casualty_crop)
    old=load_old("evidence-page432-small-smith-review_batch-885_2026-10-18.json")
    orgs=[existing_org(db,P+k,oid) for k,oid in (
        ("army",ARMY_ID),("cornell-org","e1357e85-f9f9-5409-b56d-a75b4c3326fa"),
        ("school","fbd7341b-d530-5e4f-a95b-166c9449cb61"))]
    cases={r:(name,BOX,prior,14 if r==32 else 1,identity,status,
              ["Jane Constance Smiley","Jane Smiley Hart","Smiley, Jane C"] if r==34 else ["Smiley, Jane"] if r==33 else None,
              why,f"Box {BOX}: {follow}",refs,roles(r))
           for r,(name,prior,identity,status,why,follow,refs) in ROWS.items()}
    b=assemble(db,started,completed,docs(old),orgs,cases,prefix=P,reviewer="Before OSS: Box 720 documentary review",page=PAGE,access_date=DATE)
    pids={}
    for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,_,why,_,refs=ROWS[r]
        pids[r]=u["person_id"]
        a.update(query_variant_type="box720_documentary_review",
                 query_text=f'"{name}" (OSS OR "Office of Strategic Services" OR wartime) earlier work and service; '
                 "printed index, bounded Army comparison and literal names; exact/initial and occupation or institution variants."
                 + (" Reviewed documents: "+", ".join(refs)+"." if refs else ""),
                 rejection_reasons=why,candidate_sources_rejected=(10 if r==38 else int(r in {20,23,25,26,28,30,39,42,43})))
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority:
            u["archival_review_priority"]=priority
        if r in (33,34):
            u["possible_duplicate_group"]="b1456-jane-smiley-jackets"
        if r==33:
            u["replace_name_variants"]=True
    revise(b,old,pids)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name,kind in (("database",Path),("army-zip",Path),("casualty-crop",Path),("started",str),("completed",str)):
        parser.add_argument("--"+name,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.casualty_crop,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
