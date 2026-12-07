"""Review the 24 Box 737 filings without promoting same-name candidates."""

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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 737, "2026-12-07", "b1473-box737-"
OUT = ROOT / f"research/evidence-box737-closeout_batch-1473_{DATE}.json"
TORKAR = "https://www.dlib.si/details/URN:NBN:SI:DOC-WQ6DMHJB"
LOC = "https://tile.loc.gov/storage-services/service/mss/eadxmlmss/eadpdfmss/uploaded_pdf/ead_pdf_batch_12_october_2011/ms011139.pdf#page=4"
BILLBOARD = "https://www.worldradiohistory.com/Archive-All-Music/Billboard/50s/1950/Billboard%201950-12-30.pdf#page=22"
STANCE = ("Torkar identifies Jože Stante and his documented OSS alias Stanley Post in a person-specific wartime account. "
          "The distinctive surname and compatible Anglicized given name support a high-confidence rather than confirmed match to Joseph Stante.")
CAPTURE = ("Torkar describes compulsory German Army service, capture by U.S. forces in North Africa, and later OSS training in Cairo.")
ST_TIMING = ("The source establishes the order, but does not date capture, release, or first recruitment. "
             "It does not establish a direct transfer from custody to OSS or identify a camp. Captivity is a status, not employment.")
FRANK = ("The CBS executive's wartime consulting overlapped his CBS work. The Library of Congress chronology and "
         "the 1950 report of informal OSS consulting describe that candidate, but do not link him to this particular index filing.")
EDWARD = ("The two adjacent Edward L Stanton filings have different protected fields; neither returns an exact Army card. "
          "The repeated name is not sufficient to select one of the literal leads, assign a prior role, or merge the profiles.")

ROWS = {
    (443,37): ("Marie Stanhope", U, ARCHIVE, "Existing namesakes lack a dated OSS link.", "Check the signed name and earlier work statement."),
    (443,38): ("William Stanko", H, OCC, "The exact Army card records the bartender category, not a named establishment.", "Seek the dated employer and first Army posting."),
    (443,39): ("George Stankula", U, ARCHIVE, "The protected-field comparison missed; no literal Army alternative supplied a match.", "Compare signed name, branch and earlier duties."),
    (443,40): ("Carl T Stanley", H, OCC, "The exact Army card records the machinery-oiler category, not a company or industry.", "Find the signed employer entry and posting orders."),
    (443,41): ("Eugene R Stanley", H, OCC, "The exact Army card records the draftsman category without a named employer.", "Find the firm's name and the first Army posting."),
    (443,42): ("Hippolyte L Stanley", U, ARCHIVE, "The distinctive printed name has no independently corroborated earlier role in the reviewed material.", "Check signed spelling, given names and a dated work record."),
    (443,43): ("Joseph W Stanley", U, ID, "Seven literal Army leads cannot be assigned to this filing without another marker.", "Require the full signed name and independent unit or identifier evidence."),
    (443,44): ("Katherine J Stanley", U, ARCHIVE, "The printed middle initial does not by itself link an outside chronology.", "Check the signed career history and initial duty."),
    (443,45): ("Leo F Stanley", U, ID, "The literal Army lead provides no independent link to this filing. Earlier preliminary inquiries are not identity evidence.", "Seek signed name, branch and dated corroboration."),
    (443,46): ("Robert W Stanley", U, ID, "Ten literal Army leads have no verified link to the indexed filing.", "Require full signed name and two corroborating markers."),
    (444,1): ("William S Stanley", U, ID, "Two literal Army names do not establish the indexed person's identity or chronology.", "Compare signed name, service evidence and earlier work."),
    (444,2): ("Howard J Stansfield", H, OCC, "The exact Army card gives a sailor/deckhand category excluding U.S. Navy, not a company or vessel.", "Retrieve the signed work entry and first posting."),
    (444,3): ("Lorraine Stant", U, ARCHIVE, "The reviewed sources do not support extending or respelling the printed name.", "Check the signed name and employment or assignment at entry."),
    (444,4): ("Joseph Stante", H, OCC, STANCE, "Check the named POW records and personnel file for recruitment and earlier employers."),
    (444,5): ("Alfred Stanton", U, ID, "The printed Dr. and a literal Army lead do not distinguish the indexed individual. A postwar physician is not identified from title alone.", "Check full name, relevant credentials, and dated OSS link."),
    (444,6): ("Claude Stanton", "ambiguous", ID, "The printed lieutenant rank and French note do not prove that a same-name French wartime helper is this person.", "Find the signed French or Allied roster entry and corroborate the rank and work history."),
    (444,7): ("Edward L Stanton", U, ID, EDWARD, "Request this specific filing by printed row; compare signed full name and branch independently."),
    (444,8): ("Edward L Stanton", U, ID, EDWARD, "Request this specific filing separately; compare signed full name and branch independently."),
    (444,9): ("Edward B Stanton", U, ARCHIVE, "The distinct middle initial is preserved; no evidence links this filing to either Edward L.", "Request the signed name and dated work or service history."),
    (444,10): ("Frank Stanton", "ambiguous", ID, FRANK, "Check the signed Box 737 personnel record or an independent appointment document."),
    (444,11): ("George H Stanton", U, ID, "The padded comparison missed; four literal Army candidates do not establish a link.", "Verify the original branch and protected prefix, then the dated assignment."),
    (444,12): ("Gertrude A Stanton", U, ARCHIVE, "No reviewed source independently ties a prior role to this filing.", "Check the signed middle name and hiring or transfer papers."),
    (444,13): ("Helena Stanton", U, ARCHIVE, "No reviewed source establishes a documented variant or an earlier role.", "Check the signed name, location and prior work."),
    (444,14): ("Merwin C Stanton", H, OCC, "The exact Army card gives a payroll/timekeeping group, not a firm or job title.", "Seek a signed employer entry and the original Army posting."),
}
PINS = {
    (443,38): ("020741","221","STANKO WILLIAM","william-stanko","Bartenders",172),
    (443,40): ("121242","771","STANLEY CARL T","carl-t-stanley","Oilers of machinery",177),
    (443,41): ("020343","048","STANLEY EUGENE R","eugene-r-stanley","Draftsmen",171),
    (444,2): ("100442","948","STANSFIELD HOWARD J","howard-j-stansfield-row2","Sailors and deckhands, except U.S. Navy",174),
    (444,14): ("281042","126","STANTON MERWIN C","merwin-c-stanton-row14","Paymasters, payroll clerks, and timekeepers",171),
}
MISSES = {(443,39),(444,7),(444,8),(444,11)}
LITERAL = {(443,38):4,(443,40):2,(443,41):3,(443,43):7,(443,45):1,(443,46):10,
           (444,1):2,(444,2):1,(444,5):1,(444,7):2,(444,8):2,(444,11):4,(444,14):1}


def verify(db, archive):
    rows = db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,
        coalesce(s.serial_number_normalized,''),s.source_record_id,p.person_id FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    ranks={(444,5):"Dr.",(444,6):"LT"}
    assert [tuple(r)[:6] for r in rows]==[(*k,v[0],ranks.get(k,""),"French" if k==(444,6) else "",
                                          "230/86/41/03") for k,v in ROWS.items()]
    assert len(rows)==len({r[-1] for r in rows})==24
    ed=[r[-3] for r in rows if tuple(r[:2]) in {(444,7),(444,8)}]
    assert len(ed)==2 and all(ed) and ed[0]!=ed[1]
    plans,diag=plan(db,443,444,True)
    keys={tuple(r[-2:]):tuple(r[:2]) for r in rows if tuple(r[-2:]) in diag}
    assert set(keys.values())==set(PINS)|MISSES
    for ident,k in keys.items():
        assert not diag[ident]["shared_identifier"]
        assert diag[ident]["comparison_basis"]==("seven_digit_zero_padded_lead" if k==(444,11) else "exact_eight_digit")
    subset={n:[r for r in group if (r.source_record_id,r.person_id) in keys] for n,group in plans.items()}
    observed={}
    for card in _verified_scan(archive,{n:g for n,g in subset.items() if g},ARMY_BULK_SHA256)[0]:
        k=keys[card.source_record_id,card.person_id]
        assert k not in observed
        observed[k]=(card.entry_date_code,card.occupation_code,card.army_name,card.alignment,card.card_layout)
    assert observed=={k:(*v[:3],"name_agrees",ENTRY) for k,v in PINS.items()}
    seen={}
    for offset in range(0,len(rows),12):
        probes={tuple(r[:2]):NameProbe(tuple(_tokens(" ".join(filter(None,r[6:10])))),r[-3],True) for r in rows[offset:offset+12]}
        seen.update({k:(len(h.leads),h.saturated) for k,h in scan_name_leads_bounded(archive,probes).items() if h.leads or h.saturated})
    assert seen=={k:(n,False) for k,n in LITERAL.items()}


def documents():
    idx,army,tech,codes=official()
    return [dict(index_doc(idx,P,page,lo,BOX),key=P+f"index{page}",
                 locator=f"Printed p. {page}, rows {lo}–{hi}; protected fields withheld")
            for page,lo,hi in ((443,37,46),(444,1,14))] + [
        dict(army,key=P+"army",locator="Box 737 protected-field and bounded literal comparisons; protected fields withheld"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; Army entry and civilian grouping fields"),
        *[dict(codes,key=P+f"code{page}",stable_url=codes["stable_url"]+f"#page={page}",
               locator=f"PDF image {page}; Army civilian classification") for page in (171,172,174,177)],
        dict(source(P+"torkar",TORKAR,"Ozadje delovanja misij ameriške obveščevalne službe OSS v Sloveniji",
                    "Blaž Torkar","University of Primorska / Digital Library of Slovenia","2010",
                    "Biographical entry headed Jože Stante (Stanley Post); note 463 cites the Slovenian archival files",B),
             archival_identifier="URN:NBN:SI:DOC-WQ6DMHJB"),
        dict(source(P+"loc",LOC,"Frank Stanton Papers","Manuscript Division","Library of Congress",None,
                    "PDF p. 4, biographical note: overlapping CBS employment and government consulting",B),
             archival_identifier="MSS85394"),
        source(P+"billboard",BILLBOARD,"Festive Show Business Eyes Grim Upheavals Coming Up Soon",None,
               "The Billboard / World Radio History","1950-12-30",
               "Printed p. 22, continuation; retrospective report of unofficial wartime consulting",C),
    ]


def roles(k):
    if k==(444,4):
        return [result(None,None,"Prisoner of war in U.S. custody","unknown","high",B,
                       "After September 1942 mobilization and before OSS training in 1943; exact dates unknown",
                       OPEN,CAPTURE,ST_TIMING,("torkar",))]
    if k not in PINS:
        return []
    when=historical_entry_date(PINS[k][0])
    return [result("army-org","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
                  "Dated Army intake record; first posting not stated",
                  EARLY if k in {(443,38),(444,2)} else OPEN,
                  f"An exact, nonshared Army card agreeing on name records Army intake on {when}.",
                  "The card does not show the first posting, the OSS appointment date, or a direct transfer.",
                  ("army","tech"),start=when)]


def revisions(b, old):
    def amend(table,key,**changes):
        b[table].append(dict(prior_item(old,table,key),**changes))

    def links(*suffixes):
        return [dict(source_key=P+s) for s in suffixes]

    for k,(raw,_,_,slug,label,page) in PINS.items():
        when=historical_entry_date(raw)
        ending=f"{slug}-b{907 if k[0]==443 else 908}"
        affkey=ending.replace("-b","-occupation-b")
        timing=f"The Army intake card is dated {when}; it does not date civilian employment or identify an employer."
        amend("affiliations",affkey,start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
              date_precision=f"Army card dated {when}; civilian dates unknown",research_notes=timing)
        amend("claims","occupation-"+ending,claim_text=f"The {when} Army card records the civilian category {label.lower()}.",
              evidence_excerpt=None,evidence_paraphrase=ROWS[k][3],temporal_assessment=timing,
              sources=links("army",f"code{page}"))
    st_refs=links("torkar")
    for key in ("joseph-stante-miner-factory-worker-b908","joseph-stante-german-army-b908"):
        amend("affiliations",key)
    amend("claims","identity-joseph-stante-b908",evidence_excerpt=None,evidence_paraphrase=STANCE,
          identity_match_assessment=STANCE,match_notes=STANCE,temporal_assessment=ST_TIMING,
          sources=links("index444","torkar"))
    amend("claims","occupation-joseph-stante-b908",evidence_excerpt=None,sources=st_refs)
    amend("claims","military-joseph-stante-german-army-b908",sources=st_refs)
    amend("claims","candidate-frank-stanton-cbs-b908",evidence_paraphrase=FRANK,
          temporal_assessment="Concurrent CBS work and government consulting; no appointment date or formal OSS transfer for the index entry.",
          sources=links("index444","loc","billboard","cia-donovan-frank-stanton-b908"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old=[load_old(n) for n in ("evidence-page443-stamoulis-to-stanley-review_batch-907_2026-10-25.json",
                              "evidence-page444-stanley-to-stapleton-review_batch-908_2026-10-25.json")]
    docs=documents()
    for key in ("cia-donovan-frank-stanton-b908","afees-claude-stanton-b908"):
        docs.append(dict(prior_item(old,"sources",key),key=P+key))
    german=prior_item(old,"organizations","german-army-b908")
    orgs=[existing_org(db,P+"army-org",ARMY_ID),
          existing_org(db,german["key"],german["organization_id"])]
    refs={(444,4):("torkar",),(444,6):("afees-claude-stanton-b908",),
          (444,10):("loc","billboard","cia-donovan-frank-stanton-b908")}
    bundles=[]
    for page in (443,444):
        cases={}
        for (p,r),(name,identity,status,note,next_step) in ROWS.items():
            if p!=page:
                continue
            k=(p,r)
            previous=OCC if k in PINS or k==(444,4) else ARCHIVE
            n=16 if k in {(443,45),(444,6)} else (4 if page==443 else 1)
            citations=("army",*refs.get(k,()))
            if k in PINS:
                citations+=("tech",f"code{PINS[k][-1]}")
            cases[r]=(name,BOX,previous,n,identity,status,["Jože Stante","Stanley Post"] if k==(444,4) else None,
                      note,f"Box {BOX}: {next_step}",citations,roles(k))
        b=assemble(db,started,completed,docs,orgs,cases,prefix=P,
                   reviewer="Before OSS: Box 737 custody chronology and Army review",page=page,access_date=DATE)
        for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
            k=(page,r)
            name,_,_,note,_=ROWS[k]
            a.update(query_text=f'"{name}": printed p. {page} row {r}; index, protected-field and documentary comparison.',
                     query_variant_type="box737_documentary_review",
                     rejection_reasons=note,
                     candidate_sources_rejected=max(0,LITERAL.get(k,0)-int(k in PINS))+int(k in {(444,6),(444,10)}))
            u["archival_review_priority"],=db.execute(
                "SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        bundles.append(b)
    b,last=bundles
    for key in ("affiliations","claims","person_updates","research_attempts"):
        b[key].extend(last[key])
    revisions(b,old)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str),("output",Path)):
        parser.add_argument("--"+field,type=kind,required=field!="output",default=OUT if field=="output" else None)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
