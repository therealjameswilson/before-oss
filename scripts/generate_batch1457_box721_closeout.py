"""Review Box 721 without merging same-name filings or emitting protected fields."""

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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old

BOX, DATE, P = 721, "2026-12-06", "b1457-box721-"
OUT = ROOT / f"research/evidence-box721-closeout_batch-1457_{DATE}.json"
BRADISH = "The original Army register agrees on the distinctive name and unique protected officer field. The congressional list expands his name. The West Point annual report and a later obituary independently tie his degree to 1941, and the latter explicitly reports his OSS service."
BREWSTER = "Reed records Mahlon Brewster Smith's education, and the NARA finding aid identifies the wartime Army researcher as M. Brewster Smith. Neither source independently links the researcher to the filing printed Brewster M Smith."
CARLETON = "Contemporary radio trade coverage describes the work of a broadcaster named Carleton Smith. The filing has no independent bridge to him. Keep the printed docume note and do not use the broadcaster's career as a finding."
EDWARD_R = "Three identical names are printed as distinct filings. One padded Army comparison hits for row 30 and the other comparable short field misses. A padded field, a common name and uncertain card context are not enough to attribute a foreman category to any of the three."
EDWARD_G = "The exact protected field points to an Army card with an incompatible name. Its subject is not attributed to Edward G Smith, and the record cannot support his prior work or service."

# Printed forename + middle, original research outcome, resulting identity and
# review status, decision rationale, next action, reviewed pointers.
ROWS = {
    (432,45): ("Benjamin P",ARCHIVE,U,ID,"The index prints 1st Lt. The padded search missed, and the checked Army register pages did not yield a protected match.","Compare the signed officer record, full name and branch before accepting previously returned Smith namesakes.",()),
    (432,46): ("Bernarda C",ARCHIVE,U,ARCHIVE,"The indexed spelling is clear. Exact and broader name searches did not identify a wartime biography or employer linked to the filing.","Find the original signed name and dated work or education records.",()),
    (433,1): ("Betty",ARCHIVE,U,ARCHIVE,"The bare name is insufficient to identify the indexed person. Do not attach the well-known author's biography or the separate Betty M file.","Find the signed full name and prior affiliated institution.",()),
    (433,2): ("Betty M",ARCHIVE,U,ID,"The sole literal Army lead is not independently linked to the unnumbered filing. The initial distinguishes the printed row, not necessarily the person.","Compare signed details with the Army lead; keep the adjacent Betty filing separate.",()),
    (433,3): ("Bradish J",ARCHIVE,"confirmed",OCC,BRADISH,"Locate early unit and OSS appointment orders before specifying the sending post or transfer date.",("register","congress","west","wapo")),
    (433,4): ("Brewster M",ARCHIVE,U,ID,BREWSTER,"Seek a signed original or independent OSS correspondence that shows whether Mahlon Brewster Smith was filed under the reversed name.",("reed","arb")),
    (433,5): ("Brooks C",OCC,H,OCC,"The nonshared Army field and given name agree; the card adds Jr. The Army entry is a reserve event and the civilian clerical category names no workplace. A forum listing of service papers was not accessible for inspection.","Seek the original employment statement and activation or first duty orders.",()),
    (433,6): ("Bruce L",ARCHIVE,U,ID,"Four literal Army names are not linked by an independent index identifier. Later named authors or namesakes do not identify prior work.","Find signed identification and at least two corroborating service or civilian details.",()),
    (433,7): ("Bynum E",OCC,H,OCC,"The exact nonshared match gives a student category on a reserve card. Later Texas newspaper notices cannot name the wartime school.","Seek a pre-service school register and the active-duty orders.",()),
    (433,8): ("Carleton",ARCHIVE,U,ID,CARLETON,"Read the indexed documentation and seek an independent link before using the media career.",("radio","broadcast")),
    (433,9): ("Carman H",ARCHIVE,U,ARCHIVE,"The exact initialized name and variant search did not produce an independently linked dated employer or a literal Army name result.","Find full name and original wartime title or occupation.",()),
    (433,10): ("Carter M",ARCHIVE,U,ARCHIVE,"The initialized entry lacks a protected field and no distinctive period employer or institution was independently linked.","Find the signed middle name and compare dated personnel or directory entries.",()),
    (433,11): ("Catherine L",ARCHIVE,U,ID,"A literal Army lead was returned with no independent identifier. Catherine and Katherine variants do not establish the identity.","Find signed name, location and service before testing candidates.",()),
    (433,12): ("Charles T",ARCHIVE,U,ID,"The literal Army search saturates. Multiple contemporary Smith namesakes do not identify the printed filing or employer.","Verify the full middle name and obtain two corroborating details.",()),
    (433,13): ("Charles B",ARCHIVE,U,ID,"The common-name search saturates. Do not transfer the neighboring Charles T or Charles S evidence from an initial alone.","Review the original for signed civil and service identifiers.",()),
    (433,14): ("Charles S",ARCHIVE,U,ID,"A printed 1st Lt is a rank clue. The padded Army comparison misses, the literal search saturates, and the checked register pages did not establish an exact field match.","Verify officer branch, signed names and original protected field.",()),
    (433,15): ("Clarence E",OCC,H,OCC,"The exact nonshared card confirms the reserve entry and a printing-trade grouping. The literal name saturates and unrelated military documents do not identify the civilian shop.","Find the named printer or casting shop and the activation orders.",()),
    (433,16): ("Claude W",ARCHIVE,U,ID,"The padded comparison returns a same-name card with atypical birth-year coding, but 19 literal names make coincidence plausible. No prior occupation is attributed.","Check the unpadded protected field, actual birth record or first posting before accepting the card.",()),
    (433,17): ("Clayton R",OCC,H,OCC,"The exact field distinguishes his 1944 Army intake from seven literal-name leads. The student category does not name the school.","Find a dated school register and the first posting or OSS orders.",()),
    (433,18): ("Daniel T",ARCHIVE,H,ARCHIVE,"The exact protected match is an Army event from January 1946, after formal OSS ended. It does not support an earlier occupation, unit or appointment.","Find any earlier civilian or service records. Do not backdate the 1946 card.",()),
    (433,19): ("David R",ARCHIVE,U,ID,"The note reads File sent, without a destination or date. Twenty-four literal Army leads remain unlinked.","Follow the original archival routing notation and check the signed name before selecting one namesake.",()),
    (433,20): ("Dawn E",ARCHIVE,U,ARCHIVE,"The initialized name did not establish a wartime employer. Modern Dawn Smith namesakes are not evidence about this filing.","Obtain signed full name and the recruiting office.",()),
    (433,21): ("Dewey J",ARCHIVE,U,ID,"The exact protected comparison misses. Two literal-name leads cannot be selected by the indexed Pfc alone.","Verify the original field, rank and unit and compare original service records.",()),
    (433,22): ("Donald G",OCC,H,OCC,"The exact nonshared card supports a reserve event and civilian driver category. The literal name saturates; no carrier or vehicle is identified.","Identify the driver’s employer and the active-duty posting after reserve entry.",()),
    (433,23): ("Dorothy B",ARCHIVE,U,ARCHIVE,"No independently linked dated employment was found for the B-initial filing. Keep it separate from Dorothy M.","Find the signed name, early address-free locality clue and work history.",()),
    (433,24): ("Dorothy M",ARCHIVE,U,ID,"There are seven literal Army leads but no protected link to this filing. The separate B-initial file supplies no corroboration.","Use signed middle name and original service branch to disambiguate.",()),
    (433,25): ("Edith B",ARCHIVE,U,ID,"Three literal Army leads do not identify either of the two Edith B Smith jackets. The next row is explicitly in Box 722 at a different shelf location.","Request both jackets from their separately indexed locations and compare signed identity and career papers.",()),
    (433,27): ("Edmund S",ARCHIVE,U,ARCHIVE,"No protected field or independently dated linked employer surfaced. Do not substitute the similar Edmond spelling.","Inspect the signed name and work section of the original application.",()),
    (433,28): ("Edward G",ID,"conflicting",ID,EDWARD_G,"Compare the original jacket with the index field and seek an independent officer or employer source.",()),
    (433,29): ("Edward R",ARCHIVE,U,ID,EDWARD_R,"Compare the first jacket against the other two and the original short field.",()),
    (433,30): ("Edward R",OCC,"probable",ID,EDWARD_R,"Keep the row-30 card as a private lead and verify the signed dossier before making the occupational attribution public.",()),
    (433,31): ("Edward R",ARCHIVE,U,ID,EDWARD_R,"Compare this jacket separately; do not copy the row-30 candidate.",()),
    (433,32): ("Edward B",OCC,H,OCC,"The exact field distinguishes the Army intake from 35 literal leads and supports a bookkeeping and non-bank-cashier category, not a workplace.","Find the civilian shop and first duty records.",()),
}
CARDS = {
    5: ("name_agrees","130442","105",RES,"SMITH BROOKS C JR",171,"General office clerks"),
    7: ("name_agrees","140643","992",RES,"SMITH BYNUM E",304,"Student category; school not identified"),
    15: ("name_agrees","141242","649",RES,"SMITH CLARENCE E",173,"Printing and publishing occupations, not elsewhere classified"),
    16: ("name_agrees","090140","529",ENTRY,"SMITH CLAUDE W",None,None),
    17: ("name_agrees","140244","992",ENTRY,"SMITH CLAYTON R",304,"Student category; school not identified"),
    18: ("name_agrees","100146","373",ENTRY,"SMITH DANIEL T",None,None),
    22: ("name_agrees","270243","736",RES,"SMITH DONALD G",174,"Chauffeurs and drivers, including bus, taxi, truck and tractor"),
    28: ("name_conflict","161242","678",ENTRY,None,None,None),
    30: ("name_agrees","040340","599",ENTRY,"SMITH EDWARD R",None,None),
    32: ("name_agrees","220542","101",ENTRY,"SMITH EDWARD B",171,"Bookkeepers and cashiers, except bank cashiers"),
}
PUBLISH_ARMY = {5,7,15,17,22,32}
SLUGS = {5:"brooks-c",7:"bynum-e",15:"clarence-e",17:"clayton-r",22:"donald-g",32:"edward-b"}
LITERAL = {2:(1,False),6:(4,False),7:(1,False),11:(1,False),12:(0,True),13:(0,True),14:(0,True),15:(0,True),
           16:(19,False),17:(7,False),18:(6,False),19:(24,False),21:(2,False),22:(0,True),24:(7,False),
           25:(3,False),28:(0,True),29:(0,True),30:(0,True),31:(0,True),32:(35,False)}


def verify(db,archive,register):
    rows = db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,
        coalesce(s.serial_number_normalized,''),s.source_record_id,p.person_id FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    rank = {(432,45):"1st Lt",(433,5):"T/Sgt",(433,14):"1st Lt",(433,17):"Pvt",(433,21):"Pfc"}
    notes = {(433,8):"docume",(433,19):"File sent"}
    assert [tuple(s)[:6] for s in rows] == [(g,r,v[0]+" Smith",rank.get((g,r),""),notes.get((g,r),""),"230/86/40/07")
                                             for (g,r),v in ROWS.items()]
    ids, diag = plan(db,432,433,True)
    keys = {tuple(s[-2:]) for s in rows}
    selected = {k:(v["page"],v["row"]) for k,v in diag.items() if k in keys}
    pads = {(432,45),(433,14),(433,16),(433,29),(433,30)}
    assert len(selected)==14 and set(selected.values())=={(433,r) for r in (*CARDS,21)} | pads
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"] ==
               ("seven_digit_zero_padded_lead" if pos in pads else "exact_eight_digit") for k,pos in selected.items())
    actual = {}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        pos = selected.get((card.source_record_id,card.person_id))
        if pos is not None:
            g,r=pos
            assert g==433 and r not in actual
            actual[r]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout,
                       None if r==28 else card.army_name)
    assert actual=={r:v[:5] for r,v in CARDS.items()}
    counts = {}
    for start in range(0,len(rows),12):
        probes={f"{g}-{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                for g,r,_,_,_,_,s,f,m,x,v,_,_ in rows[start:start+12]}
        counts.update({key:(len(hit.leads),hit.saturated) for key,hit in scan_name_leads_bounded(archive,probes).items()
                       if hit.leads or hit.saturated})
    assert counts=={f"433-{r}":v for r,v in LITERAL.items()}
    (field,),=db.execute("SELECT serial_number_normalized FROM source_records WHERE source_page=433 AND source_row_number=3")
    (unique,),=db.execute("SELECT count(*) FROM source_records WHERE serial_number_normalized=?",(field,))
    text=subprocess.run(["pdftotext","-f","40","-l","40","-layout",str(register),"-"],
                        capture_output=True,text=True,check=True).stdout
    entry=next((line for line in text.splitlines() if re.search(r"(?i)Smith,\s*Bradish\s+J\.",line)), "")
    if unique!=1 or not re.search(r"\([Oo0][- ]?"+re.escape(field)+r"\)",entry):
        raise ValueError("Bradish J Smith's bounded register comparison did not match.")


def roles(g,r):
    if g==433 and r==3:
        return [
            result("west-org","United States Military Academy","Cadet; B.S. recorded in 1941","student","confirmed",A,
                   "Cadet entry in July 1937; degree reported in 1941",EARLY,
                   "The Army register records cadet entry in July 1937 and a 1941 U.S. Military Academy degree.",
                   "A military academy education is not a civilian employer. The contemporary annual report corroborates the graduating class.",
                   ("register","west"),("congress","wapo"),start="1937-07-01",end="1941",location=("West Point","New York","United States")),
            result("army","U.S. Army Infantry","Second lieutenant of Infantry; first posting not established","military_assignment","confirmed",A,
                   "Commission dated June 11, 1941 in the Army register",EARLY,
                   "The Army register dates Bradish J. Smith's Infantry commission to June 11, 1941.",
                   "The commission predates formal OSS. Neither the register nor the later OSS account identifies his sending unit or exact transfer.",
                   ("register","wapo"),("congress",),start="1941-06-11"),
        ]
    if g!=433 or r not in PUBLISH_ARMY:
        return []
    _,dt,_,layout,_,_,_=CARDS[r]
    event="Enlisted Reserve Corps entry" if layout==RES else "Army intake"
    return [result("army","U.S. Army",f"{event}; first posting not established","military_assignment","high",A,
                   "Dated Army-card event only",OPEN,f"The matched Army card records {event} on {historical_entry_date(dt)}.",
                   "Reserve entry does not establish active-duty activation or OSS assignment." if layout==RES else
                   "The intake date does not establish the first posting or date of OSS assignment.",("army","tech"),start=historical_entry_date(dt))]


def docs(page,p,old):
    idx,army,tech,codes=official()
    bounds="rows 45–46" if page==432 else "rows 1–25 and 27–32 (row 26 is Box 722)"
    out=[dict(index_doc(idx,p,page,45 if page==432 else 1,BOX),
              locator=f"Printed p. {page}, {bounds}; protected fields withheld"),
         dict(army,key=p+"army",locator="Bounded Box 721 cross-check: exact and padded comparisons; protected fields withheld")]
    if page==432:
        return out
    out.append(dict(tech,key=p+"tech",locator="PDF images 44–46; reserve, Army entry and civilian code fields"))
    for n in (171,173,174,304):
        out.append(dict(codes,key=p+f"code{n}",stable_url=codes["stable_url"]+f"#page={n}",locator=f"PDF image {n}; civilian groupings"))
    old_ks,=(a for b in old for a in b["sources"] if a["key"]=="ksgenweb-codes-b886")
    out.append(dict(old_ks,key=p+"printing-codes",locator="Code 649; historical printing-trade classification transcription"))
    for k,url,title,author,pub,date,loc,q in (
        ("register","https://www.archives.gov/files/foia/pdf/nprc-crg-part5-508.pdf#page=40","Official Army Register, 1943, Active List",
         "U.S. War Department","National Archives and Records Administration","1943","Printed p. 821, PDF image 40; Bradish J. Smith; protected field withheld",A),
        ("congress","https://www.govinfo.gov/content/pkg/GPO-CRECB-1941-pt5/pdf/GPO-CRECB-1941-pt5-3-1.pdf#page=35",
         "Congressional Record, Senate, volume 87","U.S. Senate","GovInfo","1941","Printed p. 4763, PDF image 35; Bradish Johnson Smith in the cadet list",A),
        ("west","https://usmalibrary.contentdm.oclc.org/digital/api/collection/aogreunion/id/22534/download#page=44",
         "Seventy-second Annual Report of the Association of Graduates, U.S. Military Academy","Association of Graduates",
         "U.S. Military Academy Library","1941-06-10","PDF image 44, alphabetical 1941 list; Bradish J. Smith, 2d",B),
        ("wapo","https://www.washingtonpost.com/archive/local/1999/11/29/obituaries/c3929836-faa5-4a58-be1d-1ec5c67a3c62/",
         "Obituaries: Bradish Johnson Smith II",None,"The Washington Post","1999-11-29","Bradish Johnson Smith II entry; West Point and wartime OSS, paraphrase only",C),
        ("reed","https://www.reed.edu/reed-magazine/in-memoriam/archive.php?letter=S",
         "In Memoriam: Mahlon Brewster Smith","Reed Magazine","Reed College",None,"Mahlon Brewster Smith entry; Reed and Stanford study, candidate only",B),
        ("arb","https://www.archives.gov/publications/ref-info-papers/78/part-2.html","Reference Information Paper 78, Part II",
         "National Archives and Records Administration","National Archives and Records Administration",None,
         "Part II, Army Research Branch and postwar authorship; name orientation check only",A),
        ("radio","https://otrr.org/FILES/Magz_pdf/Movie%20Radio%20Guide/Movie%20-%20Radio%20Guide%20410118.pdf#page=13",
         "Movie-Radio Guide, January 18–24, 1941",None,"Movie-Radio Guide","1941-01-18","PDF image 13; NBC broadcaster named Carleton Smith, identity lead only",C),
        ("broadcast","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1941/1941-01-01-BC.pdf#page=17",
         "Broadcasting, January 1, 1941",None,"Broadcasting","1941-01-01","PDF image 17; broadcaster named Carleton Smith, identity lead only",C),
    ):
        out.append(source(p+k,url,title,author,pub,date,loc,q))
    return out


def revise(b,old,p,pids):
    def add(kind,key,**edits):
        prior,=(v for bundle in old for v in bundle[kind] if v["key"]==key)
        b[kind].append(dict(prior,**edits))
    def links(*keys):
        return [dict(source_key=p+k) for k in keys]
    for r,s in SLUGS.items():
        postfix=f"{s}-smith-b{887 if r==32 else 886}"
        _,_,_,_,why,_,_=ROWS[(433,r)]
        _,dt,_,layout,_,n,label=CARDS[r]
        timing=("Reserve entry does not date active duty or OSS. The broad civilian group names no employer or school." if layout==RES
                else "This is the classification on a dated Army card, not a dated job, named employer or OSS predecessor.")
        add("affiliations",f"{s}-smith-occupation-b{887 if r==32 else 886}",occupation=label,
            **({"role_title":label} if r==15 else {}),
            pre_oss_temporal_basis=OPEN,date_precision=f"Civilian category on Army card dated {historical_entry_date(dt)}; no dates of work",
            start_date=None,end_date=None,research_notes=timing)
        add("claims","occupation-"+postfix,claim_text=f"The matched Army civilian category is {label.lower()}.",
            evidence_excerpt=None,evidence_paraphrase=f"The Army card and the occupation list support the category {label.lower()}.",
            identity_match_assessment=why,match_notes=why,temporal_assessment=timing,
            sources=links("army",f"code{n}")+([dict(source_key=p+"printing-codes",support_type="context_only")] if r==15 else []))
        add("claims","identity-"+postfix,identity_match_assessment=why,match_notes=why,sources=links("index","army"))
    add("claims","identity-daniel-t-smith-b886",temporal_assessment=ROWS[(433,18)][4],
        match_notes=ROWS[(433,18)][4],sources=links("index","army","tech"))
    add("claims","identity-edward-g-smith-conflict-b887",identity_match_assessment=EDWARD_G,match_notes=EDWARD_G,
        temporal_assessment="The incompatible Army record does not establish chronology for this filing.",sources=links("index","army"))
    add("affiliations","edward-r-smith-occupation-b887",claim_confidence="low",publication_status="withheld_low_confidence",
        pre_oss_temporal_basis=OPEN,research_notes=EDWARD_R)
    for k in ("identity-edward-r-smith-b887","occupation-edward-r-smith-b887"):
        add("claims",k,claim_text="Row 30 has a comparison-only same-name Army lead that does not resolve the filing.",
            evidence_excerpt=None,evidence_paraphrase=EDWARD_R,identity_match_assessment=EDWARD_R,claim_confidence="low",
            publication_status="withheld_low_confidence",temporal_assessment=EDWARD_R,match_notes=EDWARD_R,sources=links("index","army"))
    b["claims"].append(dict(key=p+"bradish-identity",person_id=pids[3],claim_type="identity",
        claim_text="Bradish J Smith is the 1941 West Point graduate Bradish Johnson Smith II who later served in OSS.",
        evidence_paraphrase=BRADISH,identity_match_assessment=BRADISH,match_notes=BRADISH,
        temporal_assessment="His cadetship and commission precede formal OSS; the exact transfer is not identified.",
        source_quality=A,claim_confidence="confirmed",publication_status="published",sources=links("index","register","west","congress","wapo")))


def build(db,archive,register,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review end precedes start.")
    db.row_factory=sqlite3.Row
    verify(db,archive,register)
    old=[load_old(f"evidence-page433-smith-review_batch-{i}_2026-10-18.json") for i in (886,887)]
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    out={k:[] for k in fields}
    out.update(bundle_version=P+"v1",reviewer="Before OSS: Box 721 documentary review")
    for g in (432,433):
        p=P+f"p{g}-"
        orgs=[existing_org(db,p+k,oid) for k,oid in (
            ("army",ARMY_ID),("west-org","a6458663-2447-50ce-aa34-4a72ffa79348"))] if g==433 else []
        cases={r:(name+" Smith",BOX,prior,1,identity,status,
                  ["Bradish Johnson Smith II","Bradish J Smith, 2d"] if (g,r)==(433,3) else None,
                  why,f"Box {BOX}: {follow}",refs or (("army",) if g==432 or r in CARDS or r in LITERAL else ()),roles(g,r))
               for (page,r),(name,prior,identity,status,why,follow,refs) in ROWS.items() if g==page}
        b=assemble(db,started,completed,docs(g,p,old),orgs,cases,prefix=p,reviewer=out["reviewer"],page=g,access_date=DATE)
        pids={}
        for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
            name,_,_,_,why,_,refs=ROWS[(g,r)]
            pids[r]=u["person_id"]
            a.update(query_variant_type="box721_documentary_review",
                     query_text=f'"{name} Smith" (OSS OR "Office of Strategic Services" OR wartime) earlier work and service; '
                     "index and bounded Army comparison, exact and initial variants and dated institutional evidence."
                     +(" Sources inspected: "+", ".join(refs)+"." if refs else ""),
                     rejection_reasons=why,
                     candidate_sources_rejected=max(0,LITERAL.get(r,(0,False))[0]-int(r in PUBLISH_ARMY)) if g==433 else 0)
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        if g==433:
            revise(b,old,p,pids)
        for k in fields:
            out[k].extend(b[k])
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("army-register",Path),("started",str),("completed",str)):
        parser.add_argument("--"+field,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.army_register,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
