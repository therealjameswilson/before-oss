"""Recheck Box 723 across two nonconsecutive spans of the printed index."""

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
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old

BOX, DATE, P = 723, "2026-12-06", "b1459-box723-"
OUT = ROOT / f"research/evidence-box723-closeout_batch-1459_{DATE}.json"
JESSE = ("The protected field, given name and middle initial agree, but the Army source spells the surname Tmith. "
         "This may be a one-letter transcription error; without an independent record the earlier chauffeur "
         "classification cannot be assigned securely.")
JOSEPH = ("A 2017 obituary records a Joseph W Smith who recalled OSS service. It does not establish the indexed "
          "captain's rank, protected field or signed full name and does not establish earlier employment. "
          "Treat it as a candidate, not as the biography of this filing.")
MEHLON = ("The index prints Mehlon B Smith and files the row in Box 723 among Box 724 filings. Reed documents "
          "a similarly named Mahlon Brewster Smith's study and Army psychological work, but it does not "
          "connect him to this jacket or the separate Brewster M Smith filing. Do not substitute or merge the names.")
STUDENT = ("The nonshared protected field and full indexed name agree. The December 1942 reserve card records "
           "a civilian student classification. The amended code list defines it; neither the school nor any job is named.")

# Printed name, prior status, assessed identity, current status, findings,
# original-file follow-up, and any further contextual sources.
ROWS = {
    (434,13): ("Howard E",OCC,H,OCC,"One of two Howard E Smith rows. Its distinct protected field links to the May 1943 Army card and general-farm category; do not assign the other Howard's trade.",
               "Find the name of the farm, the first posting and the specific OSS entry record.",()),
    (434,14): ("Howard E",OCC,H,OCC,"Its distinct protected field links to the February 1942 Army card and window-dressing grouping; do not borrow farm work from row 13.",
               "Identify the store or firm and determine whether any duty intervened before OSS.",()),
    (434,15): ("Howard L",ARCHIVE,U,ID,"The literal Army name probe saturated. The two Howard E Smith protected fields do not identify this separately initialed filing.",
               "Check signed middle name and two independently corroborated service or locality clues.",()),
    (434,16): ("J B",ARCHIVE,U,ID,"Both name fields are initials. Thirty-six literal Army leads are not evidence for choosing an expansion, including James B or John D.",
               "Read signed full name and early dates before expanding the initials.",()),
    (434,17): ("Jack C",OCC,H,OCC,"The exact nonshared protected field identifies the July 1943 intake. The classification covers petroleum and coal products; neither any specific company nor refinery is named.",
               "Identify the named employer, product and first assignment. Do not add this record to the Oil Companies list without evidence of a company.",()),
    (434,18): ("Jacqueline H",ARCHIVE,U,ARCHIVE,"No literal Army lead or securely linked published employer. No personnel category can be inferred from absence in the Army file.",
               "Obtain the signed full name and dated application or prior employer.",()),
    (434,19): ("James J",ARCHIVE,U,ID,"The literal Army probe saturated and no protected field ties this common name to a card.",
               "Use the full middle name plus two corroborating identifiers from the original record.",()),
    (434,20): ("James R",ARCHIVE,U,ID,"The literal Army probe saturated; the different initials prevent transferring the other James filings' affiliations.",
               "Check signed identity, approximate age and first duty or employer.",()),
    (434,21): ("James B",ARCHIVE,H,OCC,STUDENT,"Find the institution, any dated job, the activation orders and the subsequent OSS assignment.",()),
    (434,22): ("James G",ARCHIVE,H,ARCHIVE,"The protected field and exact name establish the April 1941 intake. The reported civilian code yields no specific occupation, institution or employer.",
               "Find signed civilian history, first Army posting and a dated OSS assignment.",()),
    (434,23): ("Jeanne M",ARCHIVE,U,ID,"One literal Army lead is not corroborated by a protected field or an independent link to the indexed person.",
               "Check signed middle name and the earliest documented workplace or appointment.",()),
    (434,24): ("Jesse L",OCC,"conflicting",ID,JESSE,"Compare the printed protected field and a signed name with independently sourced unit or employment records.",()),
    (434,25): ("Jewett J",ARCHIVE,U,ID,"One literal Army lead is compatible with the initial, but no originating record links that candidate to the indexed jacket. Prewar deceased same-name candidates are not credible matches.",
               "Check original middle name and branch against period sources before using an employer or occupation.",()),
    (434,26): ("John D",OCC,H,OCC,"The nonshared protected field resolves one Army card despite a saturated literal name probe. The 1942 category is bookkeeping and non-bank cashier work, not a named employer or exact job.",
               "Locate the named workplace and the earliest assignment or OSS order.",()),
    (434,27): ("John F",ARCHIVE,U,ID,"The index prints Maj Gen. A comparison-only padded field found no Army card and the common-name literal probe saturated. Neither the grade nor historical namesakes establish his identity.",
               "Read the signed identity and officer record; verify rank, branch and the printed field without padding it as fact.",()),
    (434,28): ("John P",ARCHIVE,U,ID,"The bounded literal probe saturated and supplies no bridge between this initial and a particular official or civilian record.",
               "Confirm full middle name, branch or first documented posting, and earlier work.",()),
    (434,29): ("Joseph W",ARCHIVE,U,ID,JOSEPH,"Look for a signed name, officer appointment and duty dates to test the obituary lead before using it.",("joseph",)),
    (434,30): ("Judson B",ARCHIVE,U,ID,"One literal Army candidate and a period Raleigh directory lead lack an independent bridge to the indexed major. They do not establish his workplace.",
               "Compare original signature, branch and prior locality with the directory lead before assigning it.",("raleigh",)),
    (434,31): ("Kate E",ARCHIVE,U,ARCHIVE,"The exact and initial searches do not establish a dated work statement or a corroborating personnel record.",
               "Read the original signed application for a full name and the last civilian activity.",()),
    (434,32): ("Lambert A",ARCHIVE,U,ID,"The exact eligible protected field did not match the bounded Army source. Similar-name wartime leads do not corroborate the OSS filing.",
               "Check original signed name, branch and protected field before using a civilian namesake.",()),
    (434,33): ("Lane M",ARCHIVE,U,ID,"One literal Army lead lacks protected or independent corroboration. Lane and Lena are separate as printed.",
               "Verify signed name and a dated institution, unit or workplace.",()),
    (434,34): ("Lena M",ARCHIVE,U,ARCHIVE,"No literal Army candidate establishes the identity, and the published leads do not establish a workplace for this filing.",
               "Look for signed middle name, prior employment and independent recruiting context.",()),
    (434,35): ("Leo J",ARCHIVE,U,ID,"Twenty-one literal Army candidates are too many to assign a name-only match. The index supplies no protected field.",
               "Find the signed middle name and two independent identity clues.",()),
    (434,36): ("Leonard L",ARCHIVE,U,ID,"The index prints T/4. The exact eligible protected field missed; 28 literal Army leads cannot identify a particular Leonard or supply his work.",
               "Check original number, unit and rank history, then locate signed civilian work history.",()),
    (434,37): ("Leslie J",OCC,H,OCC,"The nonshared protected field distinguishes the exact Army intake from literal namesakes. The farm-hand category names no farm, person or employer.",
               "Find the named work site and first Army or OSS posting.",()),
    (434,38): ("Lewis Y",OCC,H,OCC,"The rare exact name and nonshared protected field establish the 1942 Army intake. Insurance sales is a category, not the name of a company or proof of self-employment.",
               "Request signed work history naming the carrier or agency and earliest orders.",()),
    (434,39): ("Lloyd G",ARCHIVE,U,ID,"The index prints Capt but supplies no eligible field for matching the 17 literal Army leads. A later rank namesake is not proof of identity.",
               "Verify signed full name, commission and branch before following candidate work leads.",()),
    (434,40): ("Mabel",ARCHIVE,U,ID,"An uninitialed common name and one literal Army clue cannot identify the person or connect a civilian record.",
               "Obtain signed complete name and independent wartime or work identifiers.",()),
    (434,41): ("Marcella A",ARCHIVE,U,ARCHIVE,"No literal Army clue or independently corroborated published work record. Preserve the complete printed name and initial.",
               "Check signed work history or appointment documents in the original jacket.",()),
    (434,42): ("Margaret H",ARCHIVE,U,ID,"A literal Army lead provides no protected or independently verified bridge to the filing or to earlier work.",
               "Use a signed complete name and dated first appointment or original recruiting correspondence.",()),
    (435,6): ("Mehlon B",ARCHIVE,U,ID,MEHLON,"Request the original Box 723 jacket; compare signed name and service chronology with the Box 721 jacket only if supported.",("reed","box721")),
}
RANKS = {24:"S/Sgt",27:"Maj Gen",29:"Capt",30:"Maj",36:"T/4",39:"Capt"}
CARDS = {
    13: ("name_agrees","220543","316",ENTRY,"SMITH HOWARD E",172,"Farm hands, general farms"),
    14: ("name_agrees","140242","043",ENTRY,"SMITH HOWARD E",171,"Decorators and window dressers"),
    17: ("name_agrees","090743","856",ENTRY,"SMITH JACK C",173,"Occupations in production of miscellaneous petroleum and coal products"),
    21: ("name_agrees","111242","992",RES,"SMITH JAMES B",304,"Students"),
    22: ("name_agrees","180441","999",ENTRY,"SMITH JAMES G",None,None),
    24: ("name_conflict","260643","736",ENTRY,None,None,None),
    26: ("name_agrees","070942","101",ENTRY,"SMITH JOHN D",171,"Bookkeepers and cashiers, except bank cashiers"),
    37: ("name_agrees","180144","316",ENTRY,"SMITH LESLIE J",172,"Farm hands, general farms"),
    38: ("name_agrees","200742","157",ENTRY,"SMITH LEWIS Y",171,"Salesmen, insurance"),
}
SLUGS = {13:"howard-e-smith-row13",14:"howard-e-smith-row14",17:"jack-c-smith",
         26:"john-d-smith",37:"leslie-j-smith",38:"lewis-y-smith"}
LITERAL = {16:36,17:40,23:1,24:39,25:1,30:1,33:1,35:21,36:28,37:10,38:1,39:17,40:1,42:1}
SATURATED = {13,14,15,19,20,21,22,26,27,28,29}
MISSES = {27,32,36}


def verify(db, archive):
    rows = db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,
        coalesce(s.serial_number_normalized,''),s.source_record_id,p.person_id FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(v)[:6] for v in rows] == [(g,r,v[0]+" Smith",RANKS.get(r,"") if g==434 else "","","230/86/41/01")
                                             for (g,r),v in ROWS.items()]
    ids,diag=plan(db,434,435,True)
    keys={tuple(v[-2:]) for v in rows}
    selected={k:v["row"] for k,v in diag.items() if k in keys}
    assert len(selected)==12 and set(selected.values())==set(CARDS)|MISSES
    assert all(diag[k]["page"]==434 and not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if r==27 else "exact_eight_digit") for k,r in selected.items())
    actual={}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        r=selected.get((card.source_record_id,card.person_id))
        if r is not None:
            assert r not in actual
            actual[r]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout,
                       card.army_name if card.alignment=="name_agrees" else None)
            if r==24:
                assert card.army_name=="TMITH JESSE L"
    assert actual=={r:v[:5] for r,v in CARDS.items()}
    actual_counts={}
    for start in range(0,len(rows),12):
        probes={f"{g}-{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,z))))),v,True)
                for g,r,_,_,_,_,s,f,m,z,v,_,_ in rows[start:start+12]}
        actual_counts.update({k:(len(h.leads),h.saturated) for k,h in scan_name_leads_bounded(archive,probes).items()
                              if h.leads or h.saturated})
    assert actual_counts==({f"434-{r}":(v,False) for r,v in LITERAL.items()}|{f"434-{r}":(0,True) for r in SATURATED})


def roles(g,r):
    if g!=434 or r not in CARDS or r==24:
        return []
    _,dt,_,layout,_,_,_=CARDS[r]
    event="Enlisted Reserve Corps entry" if layout==RES else "Army intake"
    when=historical_entry_date(dt)
    timing=("Reserve entry dates neither active-duty reporting nor an OSS posting." if layout==RES else
            "This intake predates formal OSS, but does not establish prior COI association or a first posting." if r in {14,22} else
            "The card dates intake, not a specific unit, posting or OSS transfer.")
    out=[result("army","U.S. Army",f"{event}; first posting not established","military_assignment","high",A,
                "Dated Army-card event only",EARLY if r in {14,22} else OPEN,
                f"The matched Army card records {event} on {when}.",timing,("army","tech"),start=when)]
    if r==21:
        out.append(result(None,None,"Student (civilian classification)","student","high",A,
                   "Reported on the December 1942 reserve entry card; attendance dates unknown",OPEN,
                   "The matched reserve card records the civilian category that the amended Army code list defines as students.",
                   "No institution, attendance period, job, or sequence relative to OSS is established by the category.",
                   ("army","code304")))
    return out


def docs(g,p):
    idx,army,tech,codes=official()
    out=[dict(index_doc(idx,p,g,13 if g==434 else 6,BOX),
              locator=f"Printed p. {g}, "+("rows 13–42" if g==434 else "row 6, filed out of sequence")+"; protected fields withheld"),
         dict(army,key=p+"army",locator="Bounded Box 723 comparisons; private identifiers withheld")]
    if g==434:
        out.append(dict(tech,key=p+"tech",locator="PDF images 44–46; entry layouts, date and civilian classification"))
        for n in (171,172,173,304):
            out.append(dict(codes,key=p+f"code{n}",stable_url=codes["stable_url"]+f"#page={n}",
                            locator=f"PDF image {n}; Army civilian classification"+("; 1942 change no. 11, students" if n==304 else "")))
        out.extend((
            source(p+"joseph","https://www.dignitymemorial.com/obituaries/washington-dc/joseph-smith-7289516",
                   "Joseph W Smith obituary",None,"Dignity Memorial","2017",
                   "Obituary narrative: OSS recollection, identity candidate only",C),
            source(p+"raleigh","https://lib.digitalnc.org/record/25789","Hill’s Raleigh City Directory, 1940",None,
                   "Hill Directory Company / DigitalNC","1940","Alphabetical Smith listings, PDF image 186; identity lead only",C),
        ))
    else:
        out.extend((
            source(p+"reed","https://www.reed.edu/reed-magazine/in-memoriam/obituaries/december2012/mahlon-brewster-smith-1939.html",
                   "Mahlon Brewster Smith ’39",None,"Reed Magazine","2012-12",
                   "Earlier study and wartime Army research, spelling-variant lead only",B),
            dict(index_doc(idx,p,433,4,721),key=p+"box721",locator="Printed p. 433, row 4; Brewster M Smith, separate filing"),
        ))
    return out


def revise(b,old,p,pids):
    def add(kind,key,**edits):
        prior,=(v for bundle in old for v in bundle[kind] if v["key"]==key)
        b[kind].append(dict(prior,**edits))
    def links(*keys):
        return [dict(source_key=p+k) for k in keys]
    for r,slug in SLUGS.items():
        k=f"{slug}-b{888 if r<24 else 889}"
        _,dt,_,_,_,n,label=CARDS[r]
        query=ROWS[(434,r)][4]
        timing="The category is on the dated card. It names neither an employer nor a specific job or period of work."
        add("affiliations",k.replace("-b","-occupation-b"),occupation=label,pre_oss_temporal_basis=OPEN,
            role_title=label,start_date=None,end_date=None,research_notes=timing,
            date_precision=f"Army card dated {historical_entry_date(dt)}; civilian tenure unknown")
        add("claims","occupation-"+k,claim_text=f"The matched Army civilian category is {label.lower()}.",
            evidence_excerpt=None,evidence_paraphrase=f"The exact Army card and official code list support {label.lower()}.",
            identity_match_assessment=query,match_notes=query,temporal_assessment=timing,sources=links("army",f"code{n}"))
        add("claims","identity-"+k,identity_match_assessment=query,match_notes=query,sources=links("index","army"))
    for r,slug in ((21,"james-b"),(22,"james-g")):
        why=ROWS[(434,r)][4]
        add("claims",f"identity-{slug}-smith-b888",identity_match_assessment=why,match_notes=why,evidence_excerpt=None,
            evidence_paraphrase="The nonshared protected field and indexed name agree with the matched Army card.",
            temporal_assessment="The earlier service chronology is limited to the dated card event.",
            sources=links("index","army","tech"))
    withdrawn=dict(claim_confidence="low",publication_status="withheld_low_confidence")
    add("affiliations","jesse-l-smith-occupation-b889",identity_confidence="conflicting",
        pre_oss_temporal_basis=OPEN,research_notes=JESSE,**withdrawn)
    add("claims","occupation-jesse-l-smith-b889",claim_text="An unverified Army card records a civilian classification.",
        evidence_excerpt=None,evidence_paraphrase=JESSE,identity_match_assessment=JESSE,match_notes=JESSE,
        temporal_assessment="Do not infer timing or previous work for the indexed person.",sources=links("index","army"),**withdrawn)
    add("claims","identity-jesse-l-smith-b889",claim_text="The surname differs between the indexed filing and the Army card.",
        evidence_excerpt=None,evidence_paraphrase=JESSE,identity_match_assessment=JESSE,match_notes=JESSE,
        temporal_assessment="This conflict does not establish earlier employment or military entry.",claim_confidence="conflicting",
        publication_status="conflicting",sources=links("index","army"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=[load_old(f"evidence-page434-smith-review_batch-{i}_2026-10-18.json") for i in (888,889)]
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    out={k:[] for k in fields}
    out.update(bundle_version=P+"v1",reviewer="Before OSS: Box 723 documentary review")
    for g in (434,435):
        p=P+f"p{g}-"
        orgs=[existing_org(db,p+"army",ARMY_ID)] if g==434 else []
        cases={r:(name+" Smith",BOX,prior,3 if g==435 else 1,identity,status,None,why,f"Box {BOX}: {follow}",
                  ("army",*refs),roles(g,r))
               for (page,r),(name,prior,identity,status,why,follow,refs) in ROWS.items() if g==page}
        b=assemble(db,started,completed,docs(g,p),orgs,cases,prefix=p,reviewer=out["reviewer"],page=g,access_date=DATE)
        pids={}
        for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
            name,_,_,_,why,_,refs=ROWS[(g,r)]
            pids[r]=u["person_id"]
            a.update(query_variant_type="box723_documentary_review",query_text=
                     f'"{name} Smith": printed filing, bounded protected-field and literal Army comparison, and '
                     "assessment of dated wartime and civilian leads." + (" Sources: "+", ".join(refs)+"." if refs else ""),
                     rejection_reasons=why,candidate_sources_rejected=
                     (max(0,LITERAL.get(r,0)-int(r in CARDS and r!=24)) if g==434 else 0)
                     +int((g,r) in {(434,24),(434,29),(434,30),(435,6)}))
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        if g==434:
            revise(b,old,p,pids)
        for k in fields:
            out[k].extend(b[k])
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+field,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
