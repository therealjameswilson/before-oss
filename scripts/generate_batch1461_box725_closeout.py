"""Review Box 725 and cross-check two Army cards against an original OSS order."""

import argparse
from contextlib import closing
from datetime import datetime
from hashlib import sha256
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
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old

BOX, DATE, P = 725, "2026-12-06", "b1461-box725-"
OUT = ROOT / f"research/evidence-box725-closeout_batch-1461_{DATE}.json"
ROSTER_URL = "https://www.archives.gov/files/research/jfk/releases/2018/104-10165-10121.pdf"
ROSTER_SHA256 = "91308875b296cdf837448d3f73ba98cfe2c22c11b7673149d655fbed6728a717"
THOMAS = ("The exact nonshared protected field reaches an Army card that spells the given name Homas and adds Jr. "
          "Truncation is plausible but no independent record confirms this common-name filing. Withhold the prior "
          "occupation rather than copy it onto this row or either of the other Thomas R Smith jackets.")
WARREN_D = ("The exact protected field points to a materially different Army name. Only the given name agrees. "
            "Neither that card's work or grade nor Warren J Smith's roster entry is assigned to Warren D Smith.")
SUNDAY = ("The nonshared protected field and name agree independently in the index, Army intake record and OSS order. "
          "The 9 May 1945 order lists Staff Sergeant Sunday B Smith when assigning personnel who were already "
          "with the command. The January 1944 card's filling-station and parking-lot classification names no company.")
WARREN_J = ("The nonshared protected field and name agree in the reserve card and the original OSS order across "
            "independent documents. The 9 May 1945 order names Sergeant Warren J Smith. The 1943 card records "
            "reserve entry and a student classification, not active-duty reporting, a school or an employer.")
ROSTER_TIMING = ("The order dates an internal OSS assignment after the men had already joined the command. "
                 "It does not date enlistment, OSS recruitment, or the last pre-OSS affiliation.")

# Exact filing name, prior outcome, assessed identity, new outcome and documented next action.
ROWS = {
    (435,24): ("Robert W",ARCHIVE,U,ID,
               "The common-name Army probe reached its cap. No protected bridge or independent documentary evidence attaches a job to this Robert W filing.",
               "Find signed full name and two period identity clues. Do not borrow an adjacent Robert Smith record."),
    (435,25): ("Robert G",OCC,H,OCC,
               "A nonshared protected field resolves this card despite a saturated literal probe. The 1943 card names a welding and flame-cutting category, not a workshop or employer.",
               "Check signed work history, first unit and recruitment before deciding chronology."),
    (435,26): ("Robert K",ARCHIVE,U,ID,
               "The bounded literal probe saturated. The printed middle initial does not link this filing to any one candidate among common names.",
               "Find signed middle name and corroborating contemporary service or locality documentation."),
    (435,29): ("Robert M",ARCHIVE,U,ID,
               "The name probe saturated. Adjacent Robert Smith cards represent other initialed filings and do not establish a workplace for this one.",
               "Check signed identity and original occupational or recruiting documents independently."),
    (435,34): ("Russell K",ARCHIVE,U,ID,
               "The comparison-only padded field did not match. Four literal Army leads cannot establish identity, grade or employment.",
               "Compare the unpadded source field and signed full name with an independent period record."),
    (435,35): ("Ruth A",ARCHIVE,U,ID,
               "Four unlinked literal results cannot identify the indexed Ruth A Smith, and the earlier work leads lack a filing bridge.",
               "Check original signed name and documentary earlier employment or appointment."),
    (435,36): ("Ruth E",ARCHIVE,U,ID,
               "Three literal Army candidates do not resolve the filing. Prior archival and other documentary checks also lacked a second independent identifier.",
               "Read the signed full name and entry or recruitment paperwork; verify the specific work lead separately."),
    (435,37): ("Ruthanna",ARCHIVE,U,ARCHIVE,
               "The printed given name is Ruthanna. Similar shortened names and same-name newspaper leads lack an independently dated identity bridge.",
               "Use the original signed spelling, appointment records and dated identifiers before trying variants."),
    (435,38): ("Sam M",OCC,H,OCC,
               "The exact nonshared protected field establishes the August 1942 Army intake. The general-office classification names no office or employer.",
               "Find the employer and first dated Army or OSS assignment."),
    (435,39): ("Sands",OCC,H,OCC,
               "The exact protected field ties this filing to the Army card variant Sands Smith Jr. Student is a reported category, not attendance at a particular institution.",
               "Read the signed suffix, school and dates of work if any; test contemporary educational records against the jacket."),
    (435,40): ("Sara E",ARCHIVE,U,ARCHIVE,
               "No bounded literal Army lead or earlier documentary source securely identifies this filing. Sara is the printed spelling.",
               "Check original full name, branch or civilian status and first documented affiliation."),
    (435,41): ("Saul",ARCHIVE,U,ID,
               "Nine literal leads for the uninitialed name are not a reason to ascribe a middle name or merge with Saul M Smith.",
               "Request signed name and independent dated work or unit information."),
    (435,42): ("Saul M",ARCHIVE,U,ID,
               "One literal lead lacks an index-protected field or independent match. Keep it separate from the uninitialed Saul filing.",
               "Compare both jackets' signed identities and earliest duty or civilian records before assigning any job."),
    (435,43): ("Sidney B",ARCHIVE,U,ID,
               "Nine literal Army leads lack independent corroboration. Similar Sidney or Sydney names do not establish prior work.",
               "Find signed middle name and two independent supporting identifiers."),
    (435,44): ("Stella T",ARCHIVE,U,ARCHIVE,
               "No Army literal result or independently connected institutional record identifies a dated employer for this filing.",
               "Obtain an original signed record with complete name and recruiting or employment history."),
    (435,45): ("Stephen J",OCC,H,OCC,
               "The exact protected field identifies the February 1941 Army intake and architects category. Neither that category nor a similar name in professional references proves a license, firm or architectural project.",
               "Find a signed work history and check the actual firm or professional association against it."),
    (435,46): ("Sunday B",OCC,"confirmed",OCC,SUNDAY,
               "Find the named workplace and first duty orders. Do not turn the 1945 internal OSS assignment into the date of joining OSS."),
    (436,1): ("Susan",ARCHIVE,U,ARCHIVE,
              "The uninitialed name is insufficient for identity resolution. No bounded Army clue or independent wartime link attaches an employer.",
              "Obtain signed full name and at least two contemporary corroborators."),
    (436,2): ("Thomas J",OCC,H,OCC,
              "A nonshared exact field and agreeing name identify the May 1942 Army intake and chauffeur and driver category, not a transit company or truck employer.",
              "Find the specific workplace and verify the date and nature of first OSS duties."),
    (436,3): ("Thomas R",OCC,H,OCC,
              "The exact protected field and full name agree for this jacket. The July 1943 card's secondary-school teaching and principal category supplies no school or exact job.",
              "Find the named school and job, and keep this person's duties distinct from the other two Thomas R jackets."),
    (436,4): ("Thomas R",OCC,"conflicting",ID,THOMAS,
              "Read signed name, suffix and original protected field together with a separate duty or employment record."),
    (436,5): ("Thomas M",ARCHIVE,U,ID,
              "The padded comparison misses, and the literal name band saturated. The results cannot identify this Thomas M or connect him to an employer.",
              "Verify original unpadded field and signed middle name, then test the first posting."),
    (436,6): ("Thomas F",OCC,H,OCC,
              "The exact protected field distinguishes one card in a saturated literal band. The June 1943 student classification names no school or employer.",
              "Find documented study dates and prior work, if any, without assuming timing of OSS duties."),
    (436,7): ("Thomas A",ARCHIVE,U,ID,
              "The common-name Army probe saturated. No prior match connects a specific employer to the indexed Thomas A Smith.",
              "Get signed full middle name and two independent identity clues."),
    (436,8): ("Thomas R",ARCHIVE,U,ID,
              "The third filing's padded comparison misses and the literal band saturates. Do not assign either the teaching category or the unverified card from the other two rows.",
              "Check the signed records for all three jackets without merging or normalizing their protected fields to each other."),
    (436,9): ("Turner T",ARCHIVE,U,ARCHIVE,
              "The source prints Lt. No corroborated military or occupational source ties a named employer, duty station or independently verified branch to this row.",
              "Find signed name, original rank history and a dated duty or civilian record."),
    (436,10): ("Vera M",ARCHIVE,U,ID,
               "Two literal Army leads have no protected or independently established bridge to this filing.",
               "Find signed middle name and a documented first assignment or known earlier institution."),
    (436,11): ("Vincent R",ARCHIVE,U,ID,
               "A single literal candidate does not connect this filing to a service history or an employer. Vincent P is a separate row.",
               "Check signed identifiers, first duties and employment independently of Vincent P."),
    (436,12): ("Vincent P",ARCHIVE,U,ID,
               "The padded comparison misses and five literal results remain unlinked. Preserve the printed initial.",
               "Verify the original field and dated affiliation rather than adopting another Vincent Smith biography."),
    (436,13): ("Virginia K",ARCHIVE,U,ARCHIVE,
               "No bounded literal result or corroborated occupational source places the indexed Virginia K Smith at a workplace.",
               "Read signed full name and original appointment or civilian work references."),
    (436,14): ("Walter",ARCHIVE,U,ID,
               "The uninitialed name saturates the bounded probe. The adjacent Walter M filing has a printed rank and remains a separate case.",
               "Check signed complete name and an independent wartime record before assigning any employment."),
    (436,15): ("Walter M",ARCHIVE,U,ID,
               "The index prints Capt. The padded comparison misses, and 35 literal Army leads do not independently identify the officer or his employer.",
               "Check dated commission, branch and protected field in the original jacket before using namesake histories."),
    (436,16): ("Warren D",ARCHIVE,"conflicting",ID,WARREN_D,
               "Compare original signed identity, protected field and independent assignment records before picking an Army candidate."),
    (436,17): ("Warren J",OCC,"confirmed",OCC,WARREN_J,
               "Obtain the school, last civilian status and active-duty or recruiting orders. Keep this OSS roster evidence separate from Warren D and Warren O."),
    (436,18): ("Warren O",ARCHIVE,U,ID,
               "Five literal candidates have no corroborated protected, unit or workplace bridge. The separate Warren J order does not support this filing.",
               "Check original complete name and independent early assignment or work records."),
}

# date, raw civilian code, layout, source name, printed code-list image, label, prior key
CARDS = {
    (435,25): ("100543","485",ENTRY,"SMITH ROBERT G",174,"Welders and flame cutters","robert-g-smith-row25"),
    (435,38): ("040842","105",ENTRY,"SMITH SAM M",171,"Clerks, general office","sam-m-smith-row38"),
    (435,39): ("030743","992",ENTRY,"SMITH SANDS JR",304,"Student","sands-smith-row39"),
    (435,45): ("070241","003",ENTRY,"SMITH STEPHEN J",170,"Architects","stephen-j-smith-row45"),
    (435,46): ("110144","760",ENTRY,"SMITH SUNDAY B",174,"Attendants, filling stations and parking lots","sunday-b-smith-row46"),
    (436,2): ("190542","736",ENTRY,"SMITH THOMAS J",174,"Chauffeurs and drivers, bus, taxi, truck, and tractor","thomas-j-smith-row2"),
    (436,3): ("260743","031",ENTRY,"SMITH THOMAS R",171,"Teachers (secondary school) and principals","thomas-r-smith-row3"),
    (436,6): ("180643","992",ENTRY,"SMITH THOMAS F",304,"Student","thomas-f-smith-row6"),
    (436,17): ("110843","992",RES,"SMITH WARREN J",304,"Student","warren-j-smith-row17"),
}
CONFLICTS = {(436,4),(436,16)}
PADDED = {(435,34),(436,5),(436,8),(436,12),(436,15)}
ORDERED = {(435,46),(436,17)}
RANKS = {(436,9):"Lt",(436,15):"Capt"}
LITERAL = {(435,34):4,(435,35):4,(435,36):3,(435,38):4,(435,41):9,(435,42):1,(435,43):9,
           (435,45):14,(435,46):1,(436,10):2,(436,11):1,(436,12):5,(436,15):35,(436,16):18,(436,17):21,(436,18):5}
SATURATED = {(435,24),(435,25),(435,26),(435,29),(436,2),(436,3),(436,4),(436,5),(436,6),(436,7),(436,8),(436,14)}


def verify_roster(db,path):
    assert sha256(path.read_bytes()).hexdigest()==ROSTER_SHA256
    def ocr(*crop, psm, digits=False):
        png=subprocess.run(["pdftoppm","-f","8","-l","8","-singlefile","-gray",*crop,"-png",str(path)],
                           check=True,capture_output=True).stdout
        return subprocess.run(["tesseract","stdin","stdout","--psm",psm,
                               *(["-c","tessedit_char_whitelist=0123456789"] if digits else [])],
                              input=png,check=True,capture_output=True).stdout.decode()
    keys={}
    for g,r in ORDERED:
        value,=db.execute("SELECT serial_number_normalized FROM source_records WHERE source_page=? AND source_row_number=?",(g,r)).fetchone()
        keys[g,r]=value
    sunday=ocr("-r","230",psm="3")
    assert any(keys[435,46] in re.sub(r"\D","",l) for l in sunday.splitlines()
               if re.search("Sunday B",l,re.I)), "Sunday roster match must be confirmed privately."
    # The copy is skewed. A separate higher-resolution crop covers only the
    # protected field on the left-column Warren J Smith line.
    warren=ocr("-r","460","-x","1380","-y","1724","-W","332","-H","92",psm="6",digits=True)
    assert re.sub(r"\D","",warren)==keys[436,17], "Warren roster match must be confirmed privately."


def verify(db,archive,roster):
    rows=db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,
        coalesce(s.serial_number_normalized,''),s.source_record_id,p.person_id FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(v)[:6] for v in rows]==[(g,r,v[0]+" Smith",RANKS.get((g,r),""),"","230/86/41/01")
                                             for (g,r),v in ROWS.items()]
    ids,diag=plan(db,435,436,True)
    keys={tuple(v[-2:]) for v in rows}
    selected={k:(v["page"],v["row"]) for k,v in diag.items() if k in keys}
    assert len(selected)==16 and set(selected.values())==set(CARDS)|CONFLICTS|PADDED
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if pos in PADDED else "exact_eight_digit") for k,pos in selected.items())
    actual={}
    conflicts=set()
    for a in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        pos=selected.get((a.source_record_id,a.person_id))
        if pos is None:
            continue
        if a.alignment=="name_conflict":
            conflicts.add(pos)
            if pos==(436,4):
                assert a.army_name=="SMITH HOMAS R JR"
            elif pos==(436,16):
                assert "WARREN" in a.army_name.split() and "SMITH" not in a.army_name.split()
        else:
            assert a.alignment=="name_agrees" and pos not in actual
            actual[pos]=(a.entry_date_code,a.occupation_code,a.card_layout,a.army_name)
    assert actual=={pos:v[:4] for pos,v in CARDS.items()} and conflicts==CONFLICTS
    counts={}
    for start in range(0,len(rows),12):
        probes={f"{g}-{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,z))))),v,True)
                for g,r,_,_,_,_,s,f,m,z,v,_,_ in rows[start:start+12]}
        counts.update({k:(len(h.leads),h.saturated) for k,h in scan_name_leads_bounded(archive,probes).items()
                       if h.leads or h.saturated})
    assert counts==({f"{g}-{r}":(v,False) for (g,r),v in LITERAL.items()}|{f"{g}-{r}":(0,True) for g,r in SATURATED})
    verify_roster(db,roster)


def roles(pos):
    if pos not in CARDS:
        return []
    dt,_,layout,*_=CARDS[pos]
    when=historical_entry_date(dt)
    event="Enlisted Reserve Corps entry" if layout==RES else "Army intake"
    early=pos in {(435,45),(436,2)}
    timing=("Reserve entry does not date reporting for active duty, first posting or OSS entry." if layout==RES else
            "The intake predates formal OSS without establishing COI service, transfer or a first unit." if early else
            "The Army intake date does not identify the first unit or establish when OSS service began.")
    return [result("army","U.S. Army",event+"; first posting not established","military_assignment","high",A,
                   "Dated Army-card event only",EARLY if early else OPEN,f"The Army card records {event} on {when}.",
                   timing,("army","tech"),("order",) if pos in ORDERED else (),start=when)]


def docs(g,p):
    idx,army,tech,codes=official()
    out=[dict(index_doc(idx,p,g,24 if g==435 else 1,BOX),
              locator=f"Printed p. {g}, "+("rows 24–26, 29 and 34–46" if g==435 else "rows 1–18")+"; protected fields withheld"),
         dict(army,key=p+"army",locator="Bounded Box 725 exact and literal comparisons; protected fields withheld"),
         dict(tech,key=p+"tech",locator="PDF images 44–46; Army entry layouts, date fields and civilian classifications")]
    for n in ((170,171,174,304) if g==435 else (171,174,304)):
        out.append(dict(codes,key=p+f"code{n}",stable_url=codes["stable_url"]+f"#page={n}",
                        locator=f"PDF image {n}; Army civilian classification"+("; 1942 change no. 11, students" if n==304 else "")))
    out.append(dict(source(p+"order",ROSTER_URL+"#page=8","OSS Operational Group Command, Special Orders Number 9",
                           "Headquarters, Operational Group Command, Office of Strategic Services",
                           "National Archives and Records Administration","1945-05-09",
                           "PDF images 7–8; original page 2, paragraph 4, left column; protected fields withheld",A),
                    archival_identifier="104-10165-10121",collection_name="John F. Kennedy Assassination Records Collection",
                    document_number="Special Orders Number 9"))
    return out


def revise(b,old,g,p,pids):
    def add(table,key,**edits):
        prior,=(a for v in old for a in v[table] if a["key"]==key)
        b[table].append(dict(prior,**edits))
    def links(*keys):
        return [dict(source_key=p+k) for k in keys]
    batch=891 if g==435 else 892
    for pos,(dt,code,_,_,n,label,slug) in CARDS.items():
        if pos[0]!=g:
            continue
        why=ROWS[pos][4]
        student=code=="992"
        ordered=pos in ORDERED
        changes=dict(relationship_type="student",employer_name_status=None,organization_key=None,organization_name_as_found=None) if student else {}
        timing=("The entry card reports student status, but neither the institution, attendance dates, paid work nor OSS timing." if student else
                "The Army card records a broad civilian category, not a particular employer, job dates or an immediate pre-OSS affiliation.")
        add("affiliations",f"{slug}-occupation-b{batch}",occupation=label,role_title=label,start_date=None,end_date=None,
            date_precision=f"Army card dated {historical_entry_date(dt)}; civilian dates unknown",pre_oss_temporal_basis=OPEN,
            identity_confidence="confirmed" if ordered else H,research_notes=timing,**changes)
        add("claims",f"occupation-{slug}-b{batch}",claim_type="other_pre_oss_affiliation" if student else "occupation",
            claim_text=f"The matched Army civilian category is {label.lower()}.",evidence_excerpt=None,
            evidence_paraphrase=f"The matched Army card and code list support the category {label.lower()}.",
            identity_match_assessment=why,match_notes=why,temporal_assessment=timing,sources=links("army",f"code{n}"))
        add("claims",f"identity-{slug}-b{batch}",identity_match_assessment=why,match_notes=why,
            claim_text=("The index, Army card and May 1945 OSS order identify the same person." if ordered
                        else "The indexed person and the matched Army card agree."),
            claim_confidence="confirmed" if ordered else "high",
            evidence_excerpt=None,evidence_paraphrase=why,temporal_assessment=ROSTER_TIMING if ordered else timing,
            sources=links("index","army",*(("order",) if ordered else ())))
    if g==436:
        never_publish=dict(claim_confidence="low",publication_status="withheld_low_confidence")
        add("affiliations","thomas-r-smith-row4-occupation-b892",identity_confidence="conflicting",
            pre_oss_temporal_basis=OPEN,research_notes=THOMAS,**never_publish)
        add("claims","occupation-thomas-r-smith-row4-b892",claim_text="An Army occupation is not attributed to this jacket.",
            evidence_excerpt=None,evidence_paraphrase=THOMAS,identity_match_assessment=THOMAS,match_notes=THOMAS,
            temporal_assessment="No entry or work date is accepted from that mismatched card.",sources=links("index","army"),**never_publish)
        add("claims","identity-thomas-r-smith-row4-b892",claim_text="The Army card has a differing given name and suffix.",
            evidence_excerpt=None,evidence_paraphrase=THOMAS,identity_match_assessment=THOMAS,match_notes=THOMAS,
            temporal_assessment="The discrepant card does not establish timing for the indexed person.",
            claim_confidence="conflicting",publication_status="conflicting",sources=links("index","army"))
        b["claims"].append(dict(key=p+"warren-d-name-conflict",person_id=pids[16],claim_type="identity",
            claim_text="The Army card's surname differs from the index filing.",evidence_paraphrase=WARREN_D,
            identity_match_assessment=WARREN_D,match_notes=WARREN_D,
            temporal_assessment="The conflicting name does not establish an earlier event for this person.",
            source_quality=A,claim_confidence="conflicting",publication_status="conflicting",sources=links("index","army")))


def build(db,archive,roster,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes start.")
    db.row_factory=sqlite3.Row
    verify(db,archive,roster)
    old=[load_old(n) for n in ("evidence-page435-smith-continuation-review_batch-891_2026-10-18.json",
                              "evidence-page436-smith-review_batch-892_2026-10-18.json")]
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    out={k:[] for k in fields}
    out.update(bundle_version=P+"v1",reviewer="Before OSS: Box 725 review and May 1945 order corroboration")
    for g in (435,436):
        p=P+f"p{g}-"
        orgs=[existing_org(db,p+"army",ARMY_ID)]
        cases={r:(name+" Smith",BOX,prior,14 if (g,r)==(435,36) else 1,identity,status,
                  ["Sands Smith Jr"] if (g,r)==(435,39) else [] if (g,r)==(436,4) else None,
                  why,f"Box {BOX}: {follow}",("army","order") if (g,r) in ORDERED else ("army",),roles((g,r)))
               for (page,r),(name,prior,identity,status,why,follow) in ROWS.items() if g==page}
        b=assemble(db,started,completed,docs(g,p),orgs,cases,prefix=p,reviewer=out["reviewer"],page=g,access_date=DATE)
        pids={}
        for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
            pos=(g,r)
            name,_,_,_,why,_=ROWS[pos]
            pids[r]=u["person_id"]
            a.update(query_variant_type="box725_documentary_review",query_text=
                     f'"{name} Smith": printed filing, bounded literal and protected Army comparisons, '
                     "review of earlier work, service chronology and candidate evidence."
                     +(" Cross-check: independently released Special Orders Number 9." if pos in ORDERED else ""),
                     rejection_reasons=why,
                     candidate_sources_rejected=max(0,LITERAL.get(pos,0)-int(pos in CARDS))+int(pos in CONFLICTS))
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        revise(b,old,g,p,pids)
        for k in fields:
            out[k].extend(b[k])
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("roster-pdf",Path),("started",str),("completed",str)):
        parser.add_argument("--"+field,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.roster_pdf,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
