"""Reassess Box 724, separate Army intakes, and document Nicol Smith's lecture."""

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

BOX, DATE, P = 724, "2026-12-06", "b1460-box724-"
OUT = ROOT / f"research/evidence-box724-closeout_batch-1460_{DATE}.json"
NEWSPAPER = "https://library.highpoint.edu/archives/hi-po/1940_50/1941-hi-po-SpringSemester.pdf"
MARIAN = ("A scholarly memorial identifies anthropologist Marian Wesley Smith and dates her teaching at Barnard and Columbia. "
          "The RAI collection corroborates the academic identity, but neither source connects her to the Box 724 filing "
          "printed Dr. Marian W Smith. Do not assign these appointments to the indexed person.")
NICOL = ("The rare exact name, indexed Major grade, official Free Thai mission accounts and shared Burma Road authorship "
         "corroborate the match. The college's newspaper independently dates the lecture before wartime recruitment. "
         "None of these sources establishes a payroll, publishing contract, self-employment, or final civilian role.")
AUTHOR_TIMING = ("The 1940 first edition and 1941 college coverage date the occupation before the 1942 recruitment described "
                 "by the official histories. The authorship is not evidence of a particular employer, work arrangement, "
                 "start or end of work, or uninterrupted sequence into OSS.")
R_J = ("The printed note reads File sent. The index does not state when, where or to whom it was sent, "
       "whether the file survives there, or the full name behind the initials.")
JOSEPH = ("The OSS reference is a visitor's remembrance on the Joseph W Smith obituary page, not an "
          "independently sourced statement in the obituary. It does not link this namesake to the indexed captain "
          "or identify his earlier work. No biography, service or employer is attributed from it.")
D = "D_correlative_or_secondary"

# Printed given fields, prior and new state, exact preceding attempt count,
# review outcome, follow-up, and contextual source tags.
ROWS = {
    (434,43): ("Marian J",ARCHIVE,1,"ambiguous",ID,
               "An identical Marian J filing appears on row 45. One literal Army candidate lacks linkage to either filing.",
               "Compare both original signatures and dated appointments; preserve the two jackets.",()),
    (434,44): ("Marian W",ARCHIVE,1,U,ID,MARIAN,
               "Find the signed full name and date of OSS association before comparing Barnard or Columbia records.",("marian","rai")),
    (434,45): ("Marian J",ARCHIVE,1,"ambiguous",ID,
               "Row 45 has the same printed name as row 43. No protected match or separate corroborator attaches the Army lead to this filing.",
               "Check both jackets independently; do not borrow Dr. Marian W Smith's possible career.",()),
    (434,46): ("Marie A",ARCHIVE,1,U,ARCHIVE,
               "Neither the bounded comparison nor the earlier discovery leads attach a dated workplace to this differently spelled name.",
               "Read the signed full name and first employment or appointment records.",()),
    (435,1): ("Martha F",ARCHIVE,5,U,ARCHIVE,
              "Repeat review of the index and prior exact/variant discovery has no corroborating archival or service link for the earlier work leads.",
              "Locate the signed application with a full middle name and a dated recruiting contact.",()),
    (435,2): ("Martin E",OCC,3,H,OCC,
              "The distinct nonshared protected field identifies this Martin E Smith's May 1945 Army intake and broad machine-shop category, not a named shop.",
              "Compare the two jackets and look for a work statement and dated OSS orders for this filing.",()),
    (435,3): ("Martin E",ARCHIVE,2,"ambiguous",ID,
              "The two Martin E filings have the same name but this row has no protected bridge to the other row's Army card; eight literal name results remain investigatory.",
              "Check signed identity and initial appointments for each jacket before proposing any linkage.",()),
    (435,4): ("Mary R",ARCHIVE,3,U,ID,
              "Four literal Army leads lack an independent linkage to this filing. Earlier institutional and directory candidates do not establish her workplace.",
              "Verify the precise middle name and an appointment or candidate location from period sources.",()),
    (435,5): ("Matthew D",ARCHIVE,3,U,ARCHIVE,
              "The exact name checks have not corroborated a particular earlier job or established a branch or employer.",
              "Obtain the signed full name and earliest dated transfer, unit or workplace.",()),
    (435,7): ("Murray W",ARCHIVE,3,U,ID,
              "The literal Army lead and surname variant searches do not identify the filing without a second period identifier.",
              "Look for a signed middle name and first dated assignment or application.",()),
    (435,8): ("Myron P",ARCHIVE,3,U,ARCHIVE,
              "No bounded literal Army result identifies this filing and the previous name leads supplied no corroborated earlier work.",
              "Verify the signed full name, place and dated civilian or duty history.",()),
    (435,9): ("Nelson M",ARCHIVE,3,U,ID,
              "One literal Army lead is not sufficient to place the indexed person in a unit or earlier job.",
              "Find signed middle name plus a separate wartime or employment identifier.",()),
    (435,10): ("Nicol","verified_employer_found",1,H,OCC,NICOL,
               "Review recruiting or compensation records for when travel work ended and whether any organization employed him.",
               ("nps","cia","hipo17","hipo21","book")),
    (435,11): ("Noble M",OCC,3,H,OCC,
               "The exact field and name identify the Army card. Its civilian category is payroll work; its raw year cannot be interpreted as a wartime entry date.",
               "Find a dated original service record plus the workplace name. Leave the malformed date uncorrected.",()),
    (435,12): ("Odell E",ARCHIVE,3,U,ID,
               "The single literal Army lead has no protected or independent documentary bridge; a name variant cannot establish work.",
               "Check the signed name and associated dates before comparing earlier employers.",()),
    (435,13): ("Paul L",OCC,3,H,OCC,
               "The nonshared protected field links to the Army source with the suffix Jr despite saturation of the ordinary literal probe. The driver grouping gives no employer.",
               "Verify the signed suffix, prior work site and first assignment or recruitment record.",()),
    (435,14): ("Philip J",OCC,3,H,OCC,
               "The special field links only this filing to the Philip J Smith Jr Army card. Its May 1945 classification indicates student, but no school or employment.",
               "Find the name of the school, earlier work if documented, and OSS assignment dates.",()),
    (435,15): ("Phyllis C",ARCHIVE,3,U,ARCHIVE,
               "The bounded Army probe does not identify the person. No independently linked contemporary source establishes her employment.",
               "Check signed full name and dated work testimony or recruiting correspondence.",()),
    (435,16): ("Quayle B",ARCHIVE,3,U,ID,
               "The comparison-only padded lead misses. The literal Army result and a Quayle Bowerman Smith military namesake are not a bridge to this filing.",
               "Verify the original protected field, middle name, branch and dates before using the namesake's history.",()),
    (435,17): ("R J",ARCHIVE,3,U,ARCHIVE,R_J,
               "Ask archives staff to trace the jacket and its disposition note; require a signed name before expanding either initial.",()),
    (435,18): ("Rae H",ARCHIVE,3,U,ARCHIVE,
               "The indexed spelling is Rae. No literal Army card or earlier documentary lead identifies the filing; do not substitute Ray.",
               "Check the signed name and initial appointment or last dated work.",()),
    (435,19): ("Ralph L",OCC,3,H,OCC,
               "The exact field distinguishes the Army source with Jr. Its 1944 student classification identifies no institution or pay relationship.",
               "Verify signed suffix, attendance and any intervening posting relative to OSS.",()),
    (435,20): ("Ratio P",ARCHIVE,3,U,ID,
               "The index prints Ratio. The single literal lead is not independently tied to the jacket; neither spelling nor workplace can be corrected from it.",
               "Check the signed name, earliest service or recruiting date, and a separate identity corroborator.",()),
    (435,21): ("Regina D",ARCHIVE,3,U,ARCHIVE,
               "The bounded checks and previous exact-name variants yield no corroborated earlier occupation or employer for this filing.",
               "Obtain signed identity with one earlier appointment or employment document.",()),
    (435,22): ("Richard G",ARCHIVE,3,U,ID,
               "Twenty-nine unlinked literal Army candidates make a single name-only selection unsafe; none supplies a dated workplace for this filing.",
               "Require a full middle name plus two independent period identifiers.",()),
    (435,23): ("Robert F",ARCHIVE,3,U,ID,
               "A comparison-only padded check misses and the literal name band saturates. This is not the same protected field as later Robert F filings.",
               "Compare this jacket with rows 27 and 33, preserving independent fields and assignments.",()),
    (435,27): ("Robert F",ARCHIVE,1,U,ID,
               "An exact eligible comparison misses and the name band saturates. The matched driver's classification on row 33 cannot be transferred here.",
               "Read the original protected field, signed name and dated branch or employment records.",()),
    (435,28): ("Robert B",OCC,1,H,OCC,
               "The separate protected field dates the April 1942 Army intake and the broad insurance-sales category for the filing printed M/Sgt. It does not apply to row 30.",
               "Find the named agency or carrier, rank chronology and first service assignment.",()),
    (435,30): ("Robert B",OCC,1,H,OCC,
               "The November 1944 card uses Jr, a separate protected field from the M/Sgt jacket, and records student status without a school.",
               "Verify the signed suffix, school and first posting without borrowing row 28's occupation.",()),
    (435,31): ("Robert A",ARCHIVE,15,U,ID,
               "The exact comparison misses and the literal name band saturates. Numerous prior inspections leave the first Robert A filing distinct from the linked row 32.",
               "Request the signed work and service records; confirm the protected field rather than transferring the sports classification.",()),
    (435,32): ("Robert A",OCC,1,H,OCC,
               "The distinct protected field identifies the March 1942 intake and a broad sports classification, not a sport, employer or evidence of professional play.",
               "Find the last civilian workplace and first posting; retain the distinction from row 31.",()),
    (435,33): ("Robert F",OCC,1,H,OCC,
               "The exact protected field distinguishes the dated April 1941 Army entry and driver classification from the other same-name jackets.",
               "Find the employer and duty history before OSS and keep rows 23 and 27 unlinked.",()),
}
RANK = {(434,44):"Dr.",(435,10):"Maj",(435,28):"M/Sgt"}
CARDS = {
    2:  ("110545","678","SMITH MARTIN E",174,"Machine shop and related occupations, not elsewhere classified","martin-e-smith-row2"),
    11: ("010593","126","SMITH NOBLE M",171,"Paymasters, payroll clerks, and timekeepers","noble-m-smith"),
    13: ("190143","536","SMITH PAUL L JR",174,"Chauffeurs and drivers, bus, taxi, truck, and tractor","paul-l-smith"),
    14: ("070545","992","SMITH PHILIP J JR",304,"Student","philip-j-smith"),
    19: ("140844","992","SMITH RALPH L JR",304,"Student","ralph-l-smith"),
    28: ("030442","157","SMITH ROBERT B",171,"Salesmen, insurance","robert-b-smith-row28"),
    30: ("011144","992","SMITH ROBERT B JR",304,"Student","robert-b-smith-row30"),
    32: ("170342","057","SMITH ROBERT A",171,"Athletes, sports instructors, and sports officials","robert-a-smith-row32"),
    33: ("170441","736","SMITH ROBERT F",174,"Chauffeurs and drivers, bus, taxi, truck, and tractor","robert-f-smith-row33"),
}
LITERAL = {(434,43):1,(434,45):1,(435,2):8,(435,3):8,(435,4):4,(435,7):1,(435,9):1,
           (435,11):2,(435,12):1,(435,14):20,(435,16):1,(435,17):4,(435,20):1,(435,22):29}
SATURATED = {13,19,23,27,28,30,31,32,33}
MISSES = {16,23,27,31}


def verify(db,archive):
    rows=db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,
        coalesce(s.serial_number_normalized,''),s.source_record_id,p.person_id FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(v)[:6] for v in rows]==[
        (g,r,v[0]+" Smith",RANK.get((g,r),""),"File sent" if (g,r)==(435,17) else "","230/86/41/01")
        for (g,r),v in ROWS.items()]
    ids,diag=plan(db,434,435,True)
    keys={tuple(v[-2:]) for v in rows}
    selected={k:v["row"] for k,v in diag.items() if k in keys}
    assert len(selected)==13 and set(selected.values())==set(CARDS)|MISSES
    assert all(diag[k]["page"]==435 and not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if r in {16,23} else "exact_eight_digit") for k,r in selected.items())
    actual={}
    for a in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        r=selected.get((a.source_record_id,a.person_id))
        if r is not None:
            assert r not in actual and (a.alignment,a.card_layout)==("name_agrees",ENTRY)
            actual[r]=(a.entry_date_code,a.occupation_code,a.army_name)
    assert actual=={r:v[:3] for r,v in CARDS.items()}
    actual_counts={}
    for start in range(0,len(rows),12):
        probes={f"{g}-{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,z))))),v,True)
                for g,r,_,_,_,_,s,f,m,z,v,_,_ in rows[start:start+12]}
        actual_counts.update({k:(len(h.leads),h.saturated) for k,h in scan_name_leads_bounded(archive,probes).items()
                              if h.leads or h.saturated})
    assert actual_counts==({f"{g}-{r}":(v,False) for (g,r),v in LITERAL.items()}|{f"435-{r}":(0,True) for r in SATURATED})


def roles(g,r):
    if g!=435:
        return []
    if r==10:
        return [result("high-point","High Point College","Guest lecturer on the Burma Road","professional_affiliation",
                       "high",C,"March 12, 1941; contemporary announcement and follow-up",EARLY,
                       "The college newspaper announced his illustrated Burma Road lecture and reported that he gave it.",
                       "The lecture is an earlier professional engagement, not evidence of a college job, honorarium or final affiliation before OSS.",
                       ("hipo17","hipo21"),("nps",),start="1941-03-12",end="1941-03-12",
                       location=("High Point","North Carolina","United States"))]
    if r not in CARDS or r==11:
        return []
    when=historical_entry_date(CARDS[r][0])
    early=r in {28,32,33}
    timing=("This intake predates formal OSS but supplies no date for COI or the first unit." if early else
            "The Army card dates intake. It does not establish a first unit or the relationship of the event to OSS.")
    return [result("army","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
                   "Dated Army-card event only",EARLY if early else OPEN,
                   f"The matched Army card records Army intake on {when}.",timing,("army","tech"),start=when)]


def docs(g,p,old):
    idx,army,tech,codes=official()
    out=[dict(index_doc(idx,p,g,43 if g==434 else 1,BOX),
              locator=f"Printed p. {g}, "+("rows 43–46" if g==434 else "rows 1–5, 7–23, 27–28 and 30–33")+"; protected fields withheld"),
         dict(army,key=p+"army",locator="Bounded Box 724 comparisons; private identifiers withheld")]
    if g==434:
        out.extend((
            source(p+"marian","https://www.cambridge.org/core/services/aop-cambridge-core/content/view/9E0F6848F0C83D504E54EC0E7A02B6BE/S0002731600024045a.pdf/marian-wesley-smith-1907-1961.pdf#page=2",
                   "Marian Wesley Smith, 1907–1961","Frederica de Laguna","American Antiquity / Cambridge University Press","1962-04",
                   "Vol. 27, no. 4; PDF image 2, career paragraph; identity candidate only",C),
            source(p+"rai","https://therai.org.uk/archives-and-manuscripts/manuscript-contents/0268-smith-marian-wesley-qcollectionq-ms-268/",
                   "Marian Wesley Smith collection",None,"Royal Anthropological Institute",None,"MS 268; identity candidate only",B),
        ))
    else:
        out.append(dict(tech,key=p+"tech",locator="PDF images 44–46; entry and civilian classification fields"))
        for n in (171,174,304):
            out.append(dict(codes,key=p+f"code{n}",stable_url=codes["stable_url"]+f"#page={n}",
                            locator=f"PDF image {n}; Army civilian classification"+("; change no. 11, students" if n==304 else "")))
        for k,prior in (("nps","nps-pacific-far-east-peers-smith-batch035"),("cia","cia-studies-free-thai-nicol-smith-2011")):
            rec,=(s for b in old for s in b["sources"] if s["key"]==prior)
            out.append(dict(rec,key=p+k))
        out.extend((
            source(p+"hipo17",NEWSPAPER+"#page=17","Lecture Here on March 12",None,"The Hi-Po / High Point University Libraries",
                   "1941-02-26","Vol. XV, no. 15, front page; PDF image 17; advance notice of Nicol Smith's lecture",C),
            source(p+"hipo21",NEWSPAPER+"#page=21","Burma Road Lecture Best",None,"The Hi-Po / High Point University Libraries",
                   "1941-03-19","Vol. XV, no. 17, front page and continuation; PDF images 21–22; lecture as delivered",C),
            source(p+"book","https://ci.nii.ac.jp/author/DA11386001","Nicol Smith: bibliography",None,
                   "CiNii Books, National Institute of Informatics",None,
                   "Burma Road listing, first edition, copyright 1940; bibliographic context only",B),
        ))
    return out


def links(p,*keys):
    return [dict(source_key=p+k) for k in keys]


def revise(b,old,g,p,pids):
    def add(kind,key,**edits):
        prior,=(v for bundle in old for v in bundle[kind] if v["key"]==key)
        b[kind].append(dict(prior,**edits))
    if g==434:
        b["claims"].append(dict(key=p+"marian-w-candidate",person_id=pids[44],claim_type="identity",
            claim_text="The Barnard and Columbia anthropologist is an unverified candidate for the Marian W Smith filing.",
            evidence_paraphrase=MARIAN,identity_match_assessment=MARIAN,match_notes=MARIAN,
            temporal_assessment="The sources date the academic career but cannot date an OSS affiliation for this filing.",
            source_quality=C,claim_confidence="low",publication_status="withheld_low_confidence",sources=links(p,"index","marian","rai")))
        return
    for r,(dt,code,_,n,label,slug) in CARDS.items():
        batch=890 if r<27 else 891
        field="student" if r in {14,19} else "occupation"
        student=code=="992"
        isdate=r!=11
        timing=("The classification indicates student status, not attendance dates, a school or employment. It does not date OSS service."
                if student else "The card reports a civilian category, not an employer, occupation dates or an immediate OSS predecessor."
                if isdate else "The Army entry date is malformed. The civilian category names neither a workplace nor dates of work.")
        precision=f"Army card dated {historical_entry_date(dt)}; civilian tenure not established" if isdate else "Army intake date malformed; dates of civilian work unknown"
        why=ROWS[(g,r)][5]
        type_update=dict(relationship_type="student",employer_name_status=None,organization_key=None,
                         organization_name_as_found=None) if student else {}
        add("affiliations",f"{slug}-{field}-b{batch}",occupation=label,role_title=label,pre_oss_temporal_basis=OPEN,
            start_date=None,end_date=None,date_precision=precision,research_notes=timing,**type_update)
        add("claims",f"{field}-{slug}-b{batch}",claim_type="other_pre_oss_affiliation" if student else "occupation",
            claim_text=f"The matched Army civilian category is {label.lower()}.",evidence_excerpt=None,
            evidence_paraphrase=f"The matched card and official classification list support the category {label.lower()}.",
            identity_match_assessment=why,match_notes=why,temporal_assessment=timing,sources=links(p,"army",f"code{n}"))
        add("claims",f"identity-{slug}-b{batch}",identity_match_assessment=why,match_notes=why,
            temporal_assessment="Compare the dated intake separately from the OSS chronology." if isdate else timing,
            sources=links(p,"index","army","tech"))
    add("affiliations","nicol-smith-self-employed-travel-writer",organization_key=None,organization_name_as_found=None,
        relationship_type="unknown",employer_name_status=None,start_date=None,end_date=None,
        date_precision="Publication documented in 1940; period of work not established",immediate_pre_oss=False,
        last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,research_notes=AUTHOR_TIMING)
    add("claims","immediate-nicol-smith-self-employed-writer",claim_type="occupation",
        claim_text="Nicol Smith wrote travel books before his wartime recruitment; no employer or business arrangement is established.",
        evidence_paraphrase="The official histories identify his earlier writing and the NPS ties the author of Burma Road to his wartime service. The 1941 college coverage identifies his book.",
        identity_match_assessment=NICOL,temporal_assessment=AUTHOR_TIMING,match_notes=NICOL,
        sources=links(p,"nps","cia","hipo17","hipo21","book"))
    add("claims","last-civilian-nicol-smith-self-employed-writer",claim_text="A last civilian employer or self-employment arrangement has not been established.",
        evidence_paraphrase=AUTHOR_TIMING,identity_match_assessment=NICOL,temporal_assessment=AUTHOR_TIMING,
        match_notes=NICOL,claim_confidence="unresolved",publication_status="rejected",sources=links(p,"nps","cia","hipo21"))
    add("claims","identity-nicol-smith",identity_match_assessment=NICOL,match_notes=NICOL,
        temporal_assessment="The official histories document earlier writing, early 1942 recruitment and later wartime duties; they do not establish a last work date.",
        sources=links(p,"index","nps","cia","hipo21"))
    b["claims"].append(dict(key=p+"rj-file-sent",person_id=pids[17],claim_type="archival_file_status",
        claim_text="The original personnel index marks the R J Smith filing “File sent.”",evidence_paraphrase=R_J,
        identity_match_assessment="Evidence describes the filing itself, without identifying the person.",
        match_notes=R_J,temporal_assessment="No date or destination appears in the printed note.",
        source_quality=A,claim_confidence="confirmed",publication_status="published",sources=links(p,"index")))


def prior_correction(db,started,completed,out):
    p=P+"p434-box723-"
    prior=load_old(f"evidence-box723-closeout_batch-1459_{DATE}.json")
    joe,=(s for s in prior["sources"] if s["key"]=="b1459-box723-p434-joseph")
    idx,*_=official()
    sources=[index_doc(idx,p,434,29,723),
             dict(joe,title="Joseph W Smith memorial page: posted remembrance",source_quality=D,
                  locator="Visitor remembrance below the obituary; uncorroborated OSS recollection, identity lead only")]
    case={29:("Joseph W Smith",723,ID,2,U,ID,None,JOSEPH,
              "Box 723: Check the signed full name, officer appointment and duty dates independently of the memorial.",(),[])}
    b=assemble(db,started,completed,sources,[],case,prefix=p,reviewer=out["reviewer"],page=434,access_date=DATE)
    priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(b["person_updates"][0]["person_id"],)).fetchone()
    b["person_updates"][0]["archival_review_priority"]=priority
    b["research_attempts"][0].update(query_variant_type="box723_source_attribution_correction",
        query_text="Read the source context for Joseph W Smith: obituary narrative versus separately posted memorial remembrance.",
        rejection_reasons=JOSEPH,sources_reviewed=2,candidate_sources_rejected=1)
    return b


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=[load_old(n) for n in ("evidence-page435-smith-review_batch-890_2026-10-18.json",
          "evidence-page435-smith-continuation-review_batch-891_2026-10-18.json",
          "evidence-communications-leadership-and-field-pathways_batch-035_2026-07-29.json")]
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    out={k:[] for k in fields}
    out.update(bundle_version=P+"v1",reviewer="Before OSS: Box 724 documentary review and one Box 723 citation correction")
    for g in (434,435):
        p=P+f"p{g}-"
        orgs=[existing_org(db,p+"army",ARMY_ID),dict(key=p+"high-point",canonical_name="High Point College",
              historical_name="High Point College",organization_type="college",sector="academia_and_research",
              city="High Point",state_or_region="North Carolina",country="United States",
              normalization_notes="Contemporary institutional name; listed as the host of a lecture, not the lecturer's employer.")] if g==435 else []
        cases={r:(name+" Smith",BOX,prior,n,identity,status,
                  ["Nicol Smith","Nichol Smith"] if (g,r)==(435,10) else
                  [name+" Smith Jr"] if g==435 and r in {13,14,19,30} else None,
                  why,f"Box {BOX}: {follow}",("army",*refs),roles(g,r))
               for (page,r),(name,prior,n,identity,status,why,follow,refs) in ROWS.items() if g==page}
        b=assemble(db,started,completed,docs(g,p,old),orgs,cases,prefix=p,reviewer=out["reviewer"],page=g,access_date=DATE)
        pids={}
        for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
            name,_,_,_,_,why,_,refs=ROWS[(g,r)]
            pids[r]=u["person_id"]
            a.update(query_variant_type="box724_documentary_review",query_text=
                     f'"{name} Smith": printed filing, bounded literal and protected Army comparisons, prior discovery, '
                     "and employment, assignment or archival chronology." + (" Sources: "+", ".join(refs)+"." if refs else ""),
                     rejection_reasons=why,candidate_sources_rejected=
                     max(0,LITERAL.get((g,r),0)-int(g==435 and r in CARDS))+int((g,r) in {(434,44),(435,16)}))
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        revise(b,old,g,p,pids)
        for k in fields:
            out[k].extend(b[k])
    b=prior_correction(db,started,completed,out)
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
