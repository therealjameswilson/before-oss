"""Review Box 712 with dated Army evidence, separate namesakes and explicit source disagreements."""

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
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, U, load_old

BOX, PAGE, DATE, P = 712, 428, "2026-12-06", "b1448-box712-p428-"
OUT = ROOT / f"research/evidence-box712-closeout_batch-1448_{DATE}.json"
CONFLICT = "conflicting_sources"
JAMES, CLARENCE, SEMEON = 33, 35, 37
SIMOLLARI = ("The protected field agrees across the index, bulk Army card and 1944 personnel-board record, "
             "which spells the given name Simeon. The congressional account independently corroborates OSS "
             "service. It does not resolve the difference between the card and board Army entry dates, establish "
             "a pre-Army employer, or identify the earlier Army unit.")
ENTRY_DATES = ("The exact Army bulk card records May 25, 1943, and the board report gives June 12, 1943 as Army entry. "
               "The difference could reflect separate administrative events; neither record here establishes that explanation. "
               "The board separately records assignment to OSS on August 27, 1943.")
SIMMONS = ("The full initialized name and protected field agree with the 15th Infantry Regiment Association's interment "
           "register. The shortened field did not retrieve the Army bulk card under comparison-only padding. The "
           "interment entry supports wartime regiment context but does not date the first posting or its relation to OSS.")
SILVESTRI = ("The nonshared protected comparison returns a materially different name in both given-name and surname "
             "fields. The literal same-name leads do not resolve the conflict. Neither a card date, an alternative name, "
             "nor a civilian category is assigned from the disagreement.")
SIMMS = ("The exact Army card matches Clarence E Simms. The Bataan biography gives a different protected identifier "
         "and a different Army entry date; neither its earlier farm work nor Booster Produce Company belongs to this profile.")

ROWS = {
    10:("Norman Silverman",4,H,TEMPORAL,"The exact Army comparison identifies a furrier and fur-goods fabrication grouping, not a shop or precise duties. Other same-name Army records are not assigned here.","Find the named fur business and the first OSS appointment; keep Sidney and other Silverman filings separate.",()),
    11:("Sidney Silverman",4,H,TEMPORAL,"Only the exact matching Army card, not the large same-name result set, supplies the stock-clerk grouping. The card does not name the employer.","Find the stockroom employer and dated Army or OSS orders.",()),
    12:("Raymond J Silverstein",4,H,TEMPORAL,"The exact Army card records a student category. Neither the school, degree nor an employer is known from this card.","Locate the earlier school or work statement and first posting.",()),
    13:("Carl Silvestri",4,U,ARCHIVE,"The unranked name did not yield an independently linked, dated workplace. An adjacent surname is not an identity link.","Obtain the signed name and original employment and appointment statement.",()),
    14:("Mario J Silvestri",4,"conflicting",CONFLICT,SILVESTRI,"Compare the original Army card, protected field and signed career statement before accepting an identity; do not overwrite the index.",()),
    15:("Agnes F Silvey",4,U,ARCHIVE,"No independent earlier work record was securely connected to the initialized name. Similar given names without dated corroboration were not accepted.","Find her signed work statement, complete name, and first appointment.",()),
    16:("Joseph M Silvis",4,U,ARCHIVE,"Searches surfaced people with similar names in different wars. No result tied a dated employer to this unranked filing.","Obtain the complete signed name and at least two corroborating identifiers.",()),
    17:("Irwin W Simans",4,U,ID,"The single literal Army record does not agree through an eligible protected comparison. Search-name similarity is not a correction of Simans.","Check the original field, branch and signed surname before assigning work or military events.",()),
    18:("Albert Simard",4,U,ID,"A later CIA Reading Room document describes a same-name Dr. Albert Simard but supplies no shared identifier or contemporaneous OSS appointment link. It does not establish this filing's employer.","Identify the signed occupation, nationality if recorded, and first wartime duties; compare them with the cited organizational history.",("albert",)),
    19:("Rene Simard",4,H,TEMPORAL,"The exact Army record dates January 1941 intake before COI and OSS. The occupation token was not reliably resolved in the reviewed manual; no job, employer, or citizenship is inferred.","Request the civilian work statement and first service orders; keep Albert separate.",("chronology",)),
    20:("Elizabeth K Simeon",4,U,ARCHIVE,"No independently dated role could be tied to the indexed initialized name. Later similarly named records do not establish her employment.","Verify signed name and original civilian or wartime appointment.",()),
    21:("Frank G Simeone",4,H,TEMPORAL,"The card's civilian category is metal stamping, not a military assignment, a named metalworks, or an exact tool trade.","Find the manufacturer and the first dated service orders.",()),
    22:("Dominic J Simeri",5,H,TEMPORAL,"The exact Army card records a broad student grouping; it does not identify the school or prove the person's first OSS date.","Locate the signed enrollment or career history and earliest duty orders.",()),
    23:("Uumo A Simila",4,U,ID,"An exact Army comparison missed. A cemetery transcription gives the same unusual name and a veteran designation but supplies no protected OSS linkage or pre-service occupation. Preserve Uumo.","Obtain an original military burial or service record and compare the personnel jacket before accepting a workplace.",("simila",)),
    24:("Irimie Simion",1,U,ID,"The exact U.S. Army comparison missed. A Romanian military register has a same-name entry but no matching U.S. personnel identifier or assignment. Neither nationality nor Romanian service is assigned.","Compare original signed spelling, issuing authority and other identifiers; request both archival entries as needed.",("romania",)),
    25:("Arthur T Simmons",3,U,ID,"The comparison-only padded search missed. One literal-name result does not independently identify the printed 1ST LT or the person's earlier work.","Find signed commission, branch, original identifying field and dated first posting.",()),
    26:("Aubrey E Simmons",1,U,ID,"The protected padded comparison missed. The single literal Army lead does not establish a match to this unranked filing.","Check the original field and two independent corroborating details before linking the record.",()),
    27:("Clara A Simmons",1,U,ARCHIVE,"No independently corroborated work or school record matched this initialized name. The nearby Simmons filings supply no additional identifiers.","Retrieve signed name and first wartime appointment with work history.",()),
    28:("David H Simmons",1,U,ID,"One literal Army result lacks a protected match and other corroborating identifiers. No earlier role is attributed from that Army card.","Compare full signed name and documented branch, locality or occupation.",()),
    29:("Frederick R Simmons",1,U,ID,"A literal Army lead is unsupported by a protected match or another archival link. Same-surname reports from different wars are not evidence.","Seek signed work and service statements and confirm chronology independently.",()),
    30:("Harry C Simmons",1,H,TEMPORAL,"The exact January 1942 Army record gives a furniture manufacturing category. It neither names a factory nor establishes a COI link.","Identify the plant in an original contemporaneous source and check first posting and OSS transfer orders.",("chronology",)),
    31:("Henerson B Simmons",1,U,ID,"The printed given name is Henerson. The literal Army lead does not establish an alternate spelling or a protected match.","Compare the signed spelling and original service or appointment fields before assigning a dated role.",()),
    32:("Howard E Simmons",1,H,TEMPORAL,"The exact Army card carries a checkers grouping. It does not specify a type of checking, institution or employer, and other same-name results are unlinked.","Obtain the actual employer and precise first posting.",()),
    JAMES:("James U Simmons",1,H,TEMPORAL,SIMMONS,"Obtain regiment and OSS posting orders to determine which came first; locate the earlier work statement.",("james","regiment")),
    34:("Theodore M Simmons",1,U,ARCHIVE,"No corroborated earlier job or service sequence was tied to this initialized, unranked filing.","Obtain the signed name, military or civilian status, and work history.",()),
    CLARENCE:("Clarence E Simms",1,H,TEMPORAL,SIMMS,"Find the workplace through a signed work history, and check Army and OSS orders.",("bataan","chronology")),
    36:("Louis T Simms",1,U,ARCHIVE,"No reliable dated employment was tied to the initialized filing, which is not linked by surname to Clarence E Simms.","Get the signed name and dated work or service history.",()),
    SEMEON:("Semeon Simollari",1,"confirmed",TEMPORAL,SIMOLLARI+" "+ENTRY_DATES,"Retrieve activation and transfer orders, identify the earlier unit, and seek a named civilian kitchen or other prior workplace.",("board","lynch","age-news")),
}

# Occupation codes and dates are checked; protected service numbers are never embedded.
CARDS = {
    10:("081242","421",173,"Furriers and fur-goods fabrication, not elsewhere classified","unknown"),
    11:("200143","138",171,"Stock clerks","unknown"),
    12:("170443","992",304,"Student category; school not identified","student"),
    19:("160141","985",None,None,None),
    21:("150442","688",304,"Stamping occupations in mechanical treatment of metals","unknown"),
    22:("010643","992",304,"Student category; school not identified","student"),
    30:("070142","836",173,"Furniture manufacturing occupations, not elsewhere classified","unknown"),
    32:("281242","103",171,"Checkers","unknown"),
    CLARENCE:("060841","819",173,"Textile manufacturing occupations, not elsewhere classified","unknown"),
    SEMEON:("250543","226",172,"Cooks, except private family","unknown"),
}
WITHHELD = {14:("name_conflict","140543","732",ENTRY)}
EXACT_MISSES, PADDED = {23,24},{25,26,JAMES}
LITERALS = {10:9,11:23,12:1,14:2,17:1,19:1,21:1,22:1,25:1,26:1,28:1,29:1,30:4,31:1,32:7,CLARENCE:3,SEMEON:1}
VARIANTS = ["Sam Simollari","Semeon ‘Sam’ Simollari","Simeon Simollari","Simollari, Semeon"]


def verify(db, archive):
    rows = db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(row)[:6] for row in rows]==[
        (PAGE,r,d[0],"1ST LT" if r==25 else "","","230/86/40/06") for r,d in ROWS.items()]
    ids,diag = plan(db,PAGE,PAGE,True)
    selected = {k:v["row"] for k,v in diag.items() if v["row"] in ROWS}
    assert len(selected)==16 and set(selected.values())==CARDS.keys() | WITHHELD.keys() | EXACT_MISSES | PADDED
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]==(
        "seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit") for k,r in selected.items())
    observed = {}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        r = selected.get((card.source_record_id,card.person_id))
        if r:
            assert r not in observed
            observed[r] = (card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
    assert observed=={**{r:("name_agrees",dt,code,ENTRY) for r,(dt,code,*_) in CARDS.items()},**WITHHELD}
    counts = {}
    for i in range(0,len(rows),12):
        probes = {str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                  for _,r,_,_,_,_,s,f,m,x,v in rows[i:i+12]}
        for k,hits in scan_name_leads_bounded(archive,probes).items():
            assert not hits.saturated
            if hits.leads:
                counts[int(k)] = len(hits.leads)
    assert counts==LITERALS


def roles(r):
    out = []
    if r==JAMES:
        return [result("regiment","15th Infantry","Army regiment association; timing relative to OSS unverified",
            "military_assignment","medium",C,"Recorded in the interment register; posting dates not supplied",OPEN,
            "A 15th Infantry Regiment Association register lists James U. Simmons and agrees on the protected field.",
            "The register establishes wartime regiment context but not the timing of his posting relative to OSS. Its date of death is not an assignment date.",
            ("james",),("regiment",))]
    if r in CARDS:
        dt,_,page,label,kind = CARDS[r]
        date = historical_entry_date(dt)
        if r!=SEMEON:
            basis = EARLY if r==19 else OPEN
            timing = ("January 1941 intake predates both COI and formal OSS; neither the first permanent posting nor transfer is known."
                      if r==19 else "The dated intake precedes formal OSS, but COI already existed. The card does not establish a COI or individual OSS sequence."
                      if r in {30,CLARENCE} else "The card dates an Army intake event, not the initial posting, recruiting interview, or OSS assignment.")
            out.append(result("army","U.S. Army","Army intake; initial posting not established","military_assignment","high",A,
                "Dated card event only",basis,f"The matching Army card dates its entry event to {date}.",timing,
                ("army","tech"),("chronology",) if r in {19,30,CLARENCE} else (),start=date))
        if label:
            out.append(result(None,None,label,kind,"medium",A,"Civilian category on the dated Army card",
                EARLY if r==SEMEON else OPEN,f"The Army manual gives the civilian classification: {label}.",
                "The card predates the documented August OSS assignment. It does not name a restaurant, employer or dates of work."
                if r==SEMEON else "Student classification only; the card names no school, degree or employer."
                if kind=="student" else "The broad civilian code does not identify a workplace, precise duties or military specialty.",
                ("army",f"code{page}"),("board",) if r==SEMEON else ()))
    return out


def docs(old):
    idx,army,tech,code = official()
    out = [
        dict(index_doc(idx,P,PAGE,10,BOX),locator="Printed p. 428, rows 10–37; location 230/86/40/06; protected fields withheld"),
        dict(army,key=P+"army",locator="Box 712 comparisons; ten exact full-name agreements and one exact-field discrepancy"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; Army card layouts and the separate civilian grouping field"),
    ]
    for page in (171,172,173,304):
        out.append(dict(code,key=P+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",
                        locator=f"PDF image {page}; wartime civilian occupation code table"))
    prior = {s["key"]:s for b in old for s in b["sources"]}
    for alias,key in (("albert","albert-simard-cia-lead-b876"),("lynch","simollari-lynch-b877"),
                      ("james","james-u-simmons-15inf-b877"),("bataan","clarence-simms-bataan-rejected-b877")):
        out.append(dict(prior[key],key=P+alias))
        if alias=="james":
            out[-1]["stable_url"] += "#page=12"
    records = [
        ("chronology","https://www.archives.gov/research/military/ww2/oss","OSS Records",
         "National Archives","National Archives",None,"History section; formation dates of COI and formal OSS",A),
        ("simila","https://www.interment.net/data/us/wa/whatcom/bayview-cemetery/records-s.htm",
         "Bayview Cemetery: S entries","Interment.net, transcription of Bellingham cemetery records","Interment.net",None,
         "Uumo A. Simila entry; veteran designation only. This is a lead, not a protected military identifier match.","D_correlative_or_secondary"),
        ("romania","https://www.mapn.ro/eroi/eroi_de_razboi_1877_1945.pdf#page=1448","Romanian military war-dead register, 1877–1945",
         "Romanian Ministry of National Defence","Romanian Ministry of National Defence",None,
         "PDF image 1448; soldier entry for Simion Irimie. Shared name only; no OSS linkage established.",A),
        ("regiment","https://history.army.mil/Portals/143/LineageAndHonorsDocuments/InfantryIncludingRangers/3d%20Battalion%2015th%20Infantry.pdf?ver=GFSLz1cKjY7L8vacrLc5Zg%3D%3D#page=1",
         "Lineage and Honors: 3d Battalion, 15th Infantry","U.S. Army Center of Military History","U.S. Army Center of Military History",None,
         "PDF image 1; period regiment context. Does not assign Simmons to the 3d Battalion.",A),
        ("board","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=63",
         "War Department Personnel Board: minutes of examination of OSS personnel at Bari",
         "Secretary of War's Personnel Board","Hoover Institution Library & Archives, M. Preston Goodfellow papers","1944-05-17",
         "HIA-GOODFELLOW-4-A-9-9-9, PDF image 63, printed p. 64, entry XCV. Protected field withheld.",A),
        ("age-news","https://www.stephenflynch.com/wartime-hero-gets-long-overdue-medal-for-wwii-service/",
         "Wartime hero gets long overdue medal for WWII service",None,"Stephen F. Lynch website, republished reporting","2019-05",
         "Age in the interview-based account does not match the birth year in the congressional notice. Neither is used to supply the birth year.",C),
    ]
    return out+[source(P+k,url,title,creator,pub,dt,loc,q) for k,url,title,creator,pub,dt,loc,q in records]


def revise(b,old):
    def add(kind,key,**edits):
        row, = (x for bundle in old for x in bundle[kind] if x["key"]==key)
        item = dict(row,**edits)
        b[kind].append(item)
        return item

    def links(*keys,context=(),contradicts=()):
        return ([dict(source_key=P+k) for k in keys]+[dict(source_key=P+k,support_type="context_only") for k in context]
                +[dict(source_key=P+k,support_type="contradicts") for k in contradicts])

    add("claims","identity-conflict-mario-silvestri-b876",identity_match_assessment=SILVESTRI,match_notes=SILVESTRI,
        sources=links("index",contradicts=("army",)))
    add("claims","identity-james-u-simmons-b877",identity_match_assessment=SIMMONS,match_notes=SIMMONS,
        sources=links("index","james",context=("regiment",)))
    add("claims","identity-clarence-e-simms-b877",identity_match_assessment=SIMMS,match_notes=SIMMS,
        sources=links("index","army",context=("bataan",)))
    add("affiliations","simollari-us-army-immediate-b877",organization_key=P+"army",role_title="U.S. Army service before OSS",
        start_date=None,end_date="1943-08-27",date_precision="OSS assignment date per wartime board. Earlier Army entry has two recorded dates.",
        claim_confidence="confirmed",source_quality=A,research_notes=ENTRY_DATES+" The preceding Army unit and named civilian employer are not documented.")
    identity = add("claims","identity-semeon-simollari-b877",identity_match_assessment=SIMOLLARI,match_notes=SIMOLLARI,
        evidence_paraphrase="The index, dated Army card and wartime board record agree on the protected service field. The board spells his name Simeon.",
        temporal_assessment="Each source documents wartime Army or OSS context. Neither the notice's birth year nor the reported age resolves the Army entry date.",
        sources=links("index","army","board",context=("lynch","age-news")))
    add("claims","immediate-army-semeon-simollari-b877",identity_match_assessment=SIMOLLARI,match_notes=SIMOLLARI,
        claim_text="Semeon Simollari served in the United States Army before assignment to OSS on August 27, 1943.",
        evidence_paraphrase="The board records the August 27 OSS assignment. The congressional notice independently describes recruitment from the Army.",
        temporal_assessment=ENTRY_DATES+" His pre-OSS Army unit is not documented.",claim_confidence="confirmed",source_quality=A,
        sources=links("board","lynch",context=("army",)))
    b["claims"].append(dict(key=P+"simollari-entry-dates",person_id=identity["person_id"],
        claim_type="other_pre_oss_affiliation",claim_text="Two sources give different Army entry dates for Semeon Simollari.",
        evidence_paraphrase=ENTRY_DATES,temporal_assessment=ENTRY_DATES,identity_match_assessment=SIMOLLARI,
        match_notes="Do not select an exact start date or treat the August OSS assignment as the first Army event.",
        source_quality=A,claim_confidence="conflicting",publication_status="conflicting",sources=links("army","board")))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory = sqlite3.Row
    verify(db,archive)
    old = [load_old(name) for name in (
        "evidence-page428-silsby-simila-review_batch-876_2026-10-17.json",
        "evidence-page428-simion-simon-review_batch-877_2026-10-17.json")]
    orgs = [existing_org(db,P+"army",ARMY_ID),organization(P+"regiment","15th Infantry Regiment, U.S. Army",
            "military regiment","military",normalization_notes="Regiment context only. Neither battalion nor first posting is established.")]
    cases = {r:(name,BOX,CONFLICT if r==14 else ARCHIVE,n,identity,status,VARIANTS if r==SEMEON else None,
                why,f"Box {BOX}: {follow}",(*refs,"army"),roles(r))
             for r,(name,n,identity,status,why,follow,refs) in ROWS.items()}
    reviewer = "Before OSS: Box 712 documentary review"
    b = assemble(db,started,completed,docs(old),orgs,cases,prefix=P,reviewer=reviewer,page=PAGE,access_date=DATE)
    for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,_,why,_,refs = ROWS[r]
        a.update(query_variant_type="box712_documentary_review",
                 query_text=f'"{name}" ("Office of Strategic Services" OR "OSS" OR "Army") wartime occupation OR employer; '
                 "printed index, protected Army comparison and bounded literal-name review."
                 +(" Documentary references: "+", ".join(refs)+"." if refs else ""),
                 rejection_reasons=why,candidate_sources_rejected=(LITERALS.get(r,0)-int(r in CARDS)
                     + int(r in {18,23,24,CLARENCE})))
        priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority:
            u["archival_review_priority"] = priority
    revise(b,old)
    return b


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+name,type=kind,required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
