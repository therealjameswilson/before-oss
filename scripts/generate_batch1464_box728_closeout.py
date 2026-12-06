"""Reconcile Box 728 documentary evidence without merging adjacent spellings."""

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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old

BOX, DATE, P = 728, "2026-12-06", "b1464-box728-"
OUT = ROOT / f"research/evidence-box728-closeout_batch-1464_{DATE}.json"
CONFLICT = "conflicting_sources"
VERIFIED = "verified_employer_found"
SOFFNER = ("The nonshared protected field matches the Army record under Henry C Sutton. The CIA-held article and "
           "obituary tie Sutton to the earlier name Heinrich Soffner. This does not identify the adjacent Heirich filing.")
RAF = ("The indexed name and initial agree with Vincent John Sofiano in the Royal Air Force notices and OSS awards "
       "board record. The June 1930 notice explicitly dates a change of RAF commission; it does not date OSS entry.")
SOM = ("The unusual exact name and the Army institutional biography, Foundation account and contemporary DuPont "
       "patent connect Alexis Ureyvitch Sommaripa to this filing. None identifies the separate George Sommaripa.")
OWI = ("The Army biography places Office of War Information service in England before the OSS transfer there. "
       "The Army Historical Foundation instead describes the journey to England as OSS civilian service. "
       "The sources do not resolve the effective appointment date or status on departure.")
CARDS = {
    (437,43):("061243","105","SUTTON HENRY C",171,"Clerks, general office","heinrich-soffner-henry-sutton-occupation-b895","occupation-heinrich-soffner-henry-sutton-b895"),
    (438,1):("100643","992","SOKOLOFF HERBERT K",304,"Student","herbert-k-sokoloff-occupation-b896","occupation-herbert-k-sokoloff-b896"),
    (438,8):("130543","903","SELFERINO TONY A",174,"Occupations in building of aircraft, not elsewhere classified","tony-a-solferino-occupation-b896","occupation-tony-a-solferino-b896"),
    (438,12):("020542","893","SOLOMON GEORGE J",174,"Occupations in fabrication of metal products, not elsewhere classified","george-j-solomon-occupation-b896","occupation-george-j-solomon-b896"),
    (438,16):("180144","992","SOLPER GERALD K",304,"Student","gerald-k-solper-occupation-b896","occupation-gerald-k-solper-b896"),
}
PADDED = {(438,2),(438,9),(438,10)}
MISSES = PADDED|{(438,14),(438,19)}
DISPUTED = {(438,7):("name_conflict","enlisted_reserve_corps"),(438,20):("middle_disagreement",ENTRY)}
LITERAL = {(437,46):1,**{(438,r):1 for r in (1,5,9,10,13,15,16,23)},(438,12):4}
RANKS = {(437,45):"Capt",(438,10):"Capt",(438,18):"Lt Col"}

# Indexed spelling, prior status, assessed identity, current disposition, notes, next evidence.
ROWS = {
    437:{
        43:("Heinrich C Soffner",ARCHIVE,"confirmed",ARCHIVE,SOFFNER,
            "Check dates and original names of the Austrian union and refugee organization; verify the separate Heirich filing."),
        44:("Heirich C Soffner",ARCHIVE,U,ID,"The printed Heirich spelling is real. No independent document links this filing to Heinrich C Soffner or to Sutton.",
            "Compare both original signed jackets and filing cross-references before linking any variant."),
        45:("Vincent J Sofiano",ARCHIVE,H,"needs_temporal_review",RAF,
            "Find the final RAF posting and effective OSS attachment date; the index grade is not a transfer order."),
        46:("John Soha",ARCHIVE,U,ARCHIVE,"One literal Army lead did not supply two corroborating identifiers or a dated workplace.",
            "Check signed name, geography or unit in the jacket, then seek period work or service records."),
    },
    438:{
        1:("Herbert K Sokoloff",OCC,H,OCC,"The nonshared Army field and matching name support the dated Army card and student category, not a school or paid work.",
           "Identify the school and any intervening work or unit without treating education as employment."),
        2:("Harry L Solberg",ARCHIVE,U,ID,"The padded field test missed; this comparison cannot establish identity or the original field value.",
           "Check signed name, original field, and dated service or civilian history."),
        3:("Kemp D Solcher",ARCHIVE,U,ARCHIVE,"The spelling was verified in print; the bounded literal comparison yielded no independent identity or work record.",
           "Check the signed spelling and an original dated appointment or employment record."),
        4:("Ann Soldano",ARCHIVE,U,ARCHIVE,"No signed cross-reference or dated employer links the reviewed name candidates to this filing.",
           "Obtain a full name and established period affiliation without borrowing the adjacent Soldano history."),
        5:("Nicholas J Soldano",ARCHIVE,U,ID,"One literal Army lead does not independently identify the indexed person or a workplace.",
           "Verify the full middle name and a geographically or institutionally specific record."),
        6:("Katherine R Soldst",ARCHIVE,U,ARCHIVE,"The unusual printed spelling was checked. No supporting document justifies a correction or dated affiliation.",
           "Read the signed original and verify spelling before expanding search variants."),
        7:("Harvy T Solee",CONFLICT,"conflicting",CONFLICT,"A shared protected field yields a reserve record with a materially different name. Do not attribute that card or its occupation.",
           "Compare the original signed filing, field and any unit records to separate the candidates."),
        8:("Tony A Solferino",OCC,H,OCC,"The nonshared Army field, exact Tony A and one-letter surname difference support the Selferino card as a documented variant. The code names no aircraft employer.",
           "Seek a signed employment reference naming the plant or employer; retain both spellings."),
        9:("Donald M Soliday",ARCHIVE,U,ID,"The padded comparison missed and a literal lead lacks an independent identity bridge.",
           "Read the original field and verify a second identifier before attributing a workplace."),
        10:("McCord Sollenberger",ARCHIVE,H,ARCHIVE,"The earlier law-school record and named wartime account support identity. Neither attendance nor later wartime duties identifies a civilian employer. The padded field test missed.",
            "Check period work records and the first wartime appointment; do not infer legal practice from law school."),
        11:("Florence H Solomon",ARCHIVE,U,ARCHIVE,"No independently matched middle name, dated personnel document or employer was established.",
            "Check signed middle name and location, then corroborate a period employer independently."),
        12:("George J Solomon",OCC,H,OCC,"A nonshared protected comparison and matching full indexed name identify the Army card among four literal candidates. The broad metal-fabrication code names no employer.",
            "Find a dated work reference naming the company, workplace and exact occupation."),
        13:("Julius H Solomon",ARCHIVE,U,ID,"A literal Army lead has no independent link to the filing; no affiliation is attributed.",
            "Verify full middle name and a second independent service or civilian identifier."),
        14:("Myron Solomon",ARCHIVE,U,ID,"The exact protected comparison missed and the index does not give a middle name. A namesake's career cannot supply an employer.",
            "Check signed original and compare period identity markers before assigning a lead."),
        15:("Harry Solov",ARCHIVE,U,ID,"The single literal lead is not enough to link a prior job or military intake.",
            "Verify signed full name and independent period geography, organization or unit."),
        16:("Gerald K Solper",OCC,H,OCC,"The nonshared protected comparison and exact indexed name identify the dated Army card; its student code names no institution or employer.",
            "Locate attendance and first posting records and document any earlier paid work separately."),
        17:("Gordon L Soltau",ARCHIVE,U,ARCHIVE,"The reviewed filing and literal band do not establish a dated earlier employer or service.",
            "Find signed identity and a dated work reference or posting order."),
        18:("J M Somer",ARCHIVE,U,ARCHIVE,"Two printed initials and Lt Col do not establish a full name, branch or earlier unit.",
            "Check the signed appointment and branch before expanding J or M."),
        19:("Dwight L Somers",ARCHIVE,U,ID,"The eligible protected comparison missed. The print and comparison alone cannot attribute earlier work.",
            "Verify the original protected field and a dated independent record."),
        20:("Robert M Somers",CONFLICT,"conflicting",CONFLICT,"The Army candidate disagrees with the indexed middle initial. No signed cross-reference permits attaching its work or military history.",
            "Resolve the middle-name disagreement against original signed records; withhold occupational attribution."),
        21:("Alexis Sommaripa",VERIFIED,"confirmed",VERIFIED,SOM,
            "Find the dated OWI and OSS orders; reconcile departure and attachment accounts without changing DuPont's civilian role."),
        22:("George Sommaripa",ARCHIVE,U,ARCHIVE,"No source connects the separate George filing to Alexis's work or confirms the earlier histories of other named Georges.",
            "Check signed full name and an independently dated work record; keep the two histories distinct."),
        23:("Francis F Sommer",ARCHIVE,U,ID,"One literal Army lead does not corroborate both identity and the pre-OSS sequence.",
            "Verify signed full middle name and corroborate any dated work or duty record."),
    },
}


def verify(db, archive):
    rows=db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,
        coalesce(s.serial_number_normalized,''),s.source_record_id,p.person_id FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(v)[:6] for v in rows]==[(p,r,v[0],RANKS.get((p,r),""),"","230/86/41/01")
                                           for p,rs in ROWS.items() for r,v in rs.items()]
    ids,diag=plan(db,437,438,True)
    eligible={tuple(v[-2:]):tuple(v[:2]) for v in rows if tuple(v[-2:]) in diag}
    assert set(eligible.values())==set(CARDS)|set(DISPUTED)|MISSES
    for key,v in eligible.items():
        assert diag[key]["shared_identifier"]==(v==(438,7))
        assert diag[key]["comparison_basis"]==("seven_digit_zero_padded_lead" if v in PADDED else "exact_eight_digit")
    got={}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        v=eligible.get((card.source_record_id,card.person_id))
        if v:
            assert v not in got
            got[v]=(card.alignment,card.card_layout)
            if v in CARDS:
                assert (card.entry_date_code,card.occupation_code,card.army_name)==CARDS[v][:3]
    assert got=={**DISPUTED,**{v:("name_conflict" if v in {(437,43),(438,8)} else "name_agrees",ENTRY) for v in CARDS}}
    counts={}
    for start in range(0,len(rows),12):
        probes={(p,r):NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,z))))),serial,True)
                for p,r,_,_,_,_,s,f,m,z,serial,_,_ in rows[start:start+12]}
        counts.update({k:(len(h.leads),h.saturated) for k,h in scan_name_leads_bounded(archive,probes).items()
                       if h.leads or h.saturated})
    assert counts=={v:(n,False) for v,n in LITERAL.items()}


SOURCE_KEYS = {
    "gaz25":"london-gazette-sofiano-1925-b895",
    "gaz46":"london-gazette-sofiano-1946-b895",
    "award":"nara-oss-awards-104-10165-10120-b895",
    "cia":"cia-reading-room-henry-sutton-b895",
    "obit":"washington-post-henry-sutton-b895",
    "swcs":"army-swcs-sommaripa-b896",
    "ahf":"army-historical-foundation-sommaripa-b896",
    "abmc":"abmc-sommaripa-b896",
}
CONTEXT = {(437,43):("cia","obit"),(437,45):("gaz25","gaz30","gaz46","award"),(438,21):("swcs","ahf","abmc","patent")}
VARIANTS = {(437,43):["Henry C Sutton"],(437,45):["Vincent John Sofiano"],
            (438,8):["Tony A Selferino"],(438,21):["Alexis Ureyvitch Sommaripa"]}
ORG_IDS = {
    "army":ARMY_ID,
    "raf":"48ee5835-b4bd-58f5-8be5-99e6928decea",
    "dupont":"56fab3ab-aef0-50bb-898c-fcd523fea818",
    "qmb":"b3fe98e6-7697-5a2a-948c-12712c61ecaf",
    "owi":"b685a211-98e3-5936-bd79-4f9b9438bff0",
}


def prior_item(old, table, key):
    row,=(o for b in old for o in b[table] if o["key"]==key)
    return row


def docs(old, page):
    idx,army,tech,codes=official()
    lo,hi=min(ROWS[page]),max(ROWS[page])
    src=[dict(index_doc(idx,P,page,lo,BOX),locator=f"Printed p. {page}, rows {lo}–{hi}; protected fields withheld"),
         dict(army,key=P+"army",locator="Box 728 protected-field and bounded literal comparisons; protected fields withheld"),
         dict(tech,key=P+"tech",locator="PDF images 44–46; Army entry date and civilian grouping fields")]
    for n in (171,174,304):
        src.append(dict(codes,key=P+f"code{n}",stable_url=codes["stable_url"]+f"#page={n}",
                        locator=f"PDF image {n}; Army civilian classification"))
    src.extend(dict(prior_item(old,"sources",key),key=P+k) for k,key in SOURCE_KEYS.items())
    src.extend([
        source(P+"gaz30","https://www.thegazette.co.uk/London/issue/33612/page/3495/data.pdf#page=1",
               "The London Gazette, issue 33612","Air Ministry","The Gazette","1930-06-03",
               "Printed p. 3495; RAF Reserve, notice for Vincent John Sofiano, effective 26 May 1930",A),
        dict(source(P+"patent","https://patents.google.com/patent/US2251962A/en",
                    "Artificial thread and method for preparing same","Alexis Sommaripa",
                    "U.S. Patent Office (Google Patents facsimile)","1941-08-12",
                    "Front page; name, DuPont assignment and filing on 25 August 1938",A),archival_identifier="US2251962A"),
    ])
    return src


def roles(v):
    if v==(437,45):
        return [result("raf","Supplementary List, R.A.F.","Flying officer appointed to a short-service commission",
                       "military_assignment","high",A,"Effective appointment date; end not established",EARLY,
                       "The Air Ministry notice records Sofiano relinquishing one commission on appointment to a short-service RAF Supplementary List commission effective 26 May 1930.",
                       "This is a change of commission, not a duty station, civilian job, or OSS attachment date.",
                       ("gaz30",),("gaz25","award"),start="1930-05-26",location=(None,None,"United Kingdom"))]
    if v==(438,21):
        return [result("dupont","E. I. du Pont de Nemours Company (DuPont)","Director of national sales surveys",
                       "employment","medium",B,"Reported after textile-development work; exact dates not established",EARLY,
                       "The Army Historical Foundation reports that DuPont promoted Sommaripa to direct national sales surveys after his earlier textile-development work.",
                       "The patent corroborates an earlier DuPont association but does not give the later title, promotion date, or departure date.",
                       ("ahf",),("patent","swcs"))]
    if v not in CARDS or v==(437,43):
        return []
    when=historical_entry_date(CARDS[v][0])
    early=v==(438,12)
    return [result("army","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
                   "Dated Army-card event only",EARLY if early else OPEN,f"The reviewed Army record dates intake to {when}.",
                   "The intake predates formal OSS, but the card does not establish COI service or first duty station." if early else
                   "The card does not establish a first unit, a precise OSS entry date, or that the Army was the immediate predecessor.",
                   ("army","tech"),start=when)]


def revise(b,old,page,pids):
    def add(table,key,**edits):
        b[table].append(dict(prior_item(old,table,key),**edits))
    def links(*keys):
        return [dict(source_key=P+k) for k in keys]
    for (p,r),(dt,_,_,n,label,key,claim) in CARDS.items():
        if p!=page:
            continue
        why=ROWS[p][r][4]
        timing="The date belongs to the Army card, not the civilian role. The card does not establish employment or education dates or the last role before OSS."
        when=historical_entry_date(dt)
        add("affiliations",key,occupation=label,role_title=label,start_date=None,end_date=None,
            immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=OPEN,
            research_notes=timing,date_precision=f"Army card dated {when}; civilian dates unknown")
        add("claims",claim,claim_text=f"The {when} Army record gives the civilian category {label.lower()}.",
            evidence_excerpt=None,evidence_paraphrase=f"The card and contemporary classification list support {label.lower()}; no institution or employer is named.",
            identity_match_assessment=why,match_notes=why,temporal_assessment=timing,
            sources=links("army",f"code{n}",*CONTEXT.get((p,r),())))
    if page==437:
        timing="RAF rank and wartime activity are attested, but no dated OSS transfer or final RAF posting has been identified."
        add("affiliations","vincent-sofiano-royal-air-force-b895",organization_key=P+"raf",
            role_title="RAF officer; later documented as group captain",end_date=None,pre_oss_temporal_basis="probable_immediate",
            claim_confidence="medium",publication_status="publish_qualified",research_notes=timing,
            date_precision="1925 permanent commission, 1930 commission change, wartime RAF call-up and 1945 group captain reference; service end not stated")
        add("claims","military-vincent-sofiano-royal-air-force-b895",
            claim_text="The Royal Air Force is Vincent John Sofiano's probable immediate pre-OSS affiliation; the last posting and exact attachment date are not known.",
            evidence_excerpt=None,evidence_paraphrase=timing,identity_match_assessment=RAF,match_notes=RAF,
            temporal_assessment=timing,claim_confidence="medium",publication_status="publish_qualified",
            sources=links("gaz25","gaz30","gaz46","award"))
        return
    dtime=("The Foundation dates DuPont work trips to 1935 and 1937. The 1938 filing provides a dated DuPont "
           "connection. The last documented civilian employer is DuPont, but the role's exact dates are unknown.")
    add("affiliations","alexis-sommaripa-dupont-b896",organization_key=P+"dupont",end_date=None,
        date_precision="Work trips in 1935 and 1937; patent filing in 1938; employment and promotion dates not stated",
        research_notes=dtime)
    add("claims","employer-alexis-sommaripa-dupont-b896",
        claim_text="DuPont was Sommaripa's last documented civilian employer; he worked there in textile development before a reported promotion.",
        evidence_excerpt=None,evidence_paraphrase=dtime,identity_match_assessment=SOM,match_notes=SOM,
        temporal_assessment=dtime,sources=links("ahf","swcs","patent"))
    qtime=("Part-time Army Quartermaster Board field-testing advice overlapped full-time DuPont employment. "
           "The Army biography also places him at Camp Lee with the board while awaiting a Navy commission; "
           "the precise dates and employment terms are not documented.")
    add("affiliations","alexis-sommaripa-quartermaster-board-b896",organization_key=P+"qmb",
        date_precision="Concurrent with DuPont; precise dates unknown",research_notes=qtime)
    add("claims","government-alexis-sommaripa-quartermaster-b896",
        evidence_excerpt=None,evidence_paraphrase=qtime,identity_match_assessment=SOM,match_notes=SOM,
        temporal_assessment=qtime,sources=links("swcs","ahf"))
    add("affiliations","alexis-sommaripa-owi-b896",organization_key=P+"owi",end_date=None,
        pre_oss_temporal_basis="probable_immediate",claim_confidence="medium",publication_status="publish_qualified",
        date_precision="Accounts differ on his status when sent to England; effective transfer date unknown",research_notes=OWI)
    add("claims","immediate-alexis-sommaripa-owi-b896",
        claim_text="The Office of War Information may have been Sommaripa's immediate pre-OSS assignment; published accounts differ.",
        evidence_excerpt=None,evidence_paraphrase=OWI,identity_match_assessment=SOM,match_notes=SOM,
        temporal_assessment=OWI,claim_confidence="medium",publication_status="publish_qualified",sources=links("swcs","ahf"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=[load_old(n) for n in ("evidence-page437-snyder-to-soha-review_batch-895_2026-10-18.json",
                              "evidence-page438-sokoloff-to-sommer-review_batch-896_2026-10-18.json")]
    merged=None
    for page,rs in ROWS.items():
        cases={r:(name,BOX,prior,2 if (page,r)==(437,43) else 1,identity,status,VARIANTS.get((page,r)),why,
                  f"Box {BOX}: {follow}",("army",*CONTEXT.get((page,r),())),roles((page,r)))
               for r,(name,prior,identity,status,why,follow) in rs.items()}
        b=assemble(db,started,completed,docs(old,page),[existing_org(db,P+k,oid) for k,oid in ORG_IDS.items()],
                   cases,prefix=P,reviewer="Before OSS: Box 728 documentary review and career chronology",
                   page=page,access_date=DATE)
        # Each row number is unique in this box; preserve page-specific index pointers in both installments.
        index_key=P+f"index-{page}"
        b["sources"][0]["key"]=index_key
        pids={}
        for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
            name,_,_,_,why,_=rs[r]
            pids[r]=u["person_id"]
            v=(page,r)
            a.update(query_variant_type="box728_documentary_review",
                     query_text=f'"{name}": printed filing, bounded exact-field and literal Army comparisons, dated earlier work or service.',
                     rejection_reasons=why,candidate_sources_rejected=max(0,LITERAL.get(v,0)-int(v in CARDS))+int(v in DISPUTED))
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        revise(b,old,page,pids)
        if merged is None:
            merged=b
        else:
            merged["sources"].append(b["sources"][0])
            for key in ("affiliations","claims","person_updates","research_attempts"):
                merged[key].extend(b[key])
    return merged


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+field,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
