"""Review the 27 Box 757 filings and resolve a misleading roster page heading."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
import subprocess

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, PAGE, DATE, P = 757, 455, "2026-12-07", "b1493-box757-p455-"
OUT = ROOT / f"research/evidence-box757-closeout_batch-1493_{DATE}.json"
OLD = (
    "evidence-page455-mitsue-m-sugimachi-to-john-l-sullivan-review_batch-929_2026-10-27.json",
    "evidence-page455-john-l-sullivan-to-elinor-h-summers-review_batch-930_2026-10-27.json",
)
AMB, CONFLICT, CF = "ambiguous", "conflicting", "conflicting_sources"
SUKER = ("The distinctive exact name in the OSS index, the Field Artillery class roster and the alphabetical grade "
         "register agrees with archival historian Dušan Biber’s identification of the same lieutenant in the OSS. "
         "The August 2025 roster starts class 72-43 on PDF image 117; Suker appears in its left-column continuation "
         "on image 119. The class 73-43 heading begins a new list in the middle column. The alphabetical register "
         "explicitly lists 72-43, ruling out the adjacent heading. The Army enlisted padded comparison misses.")
RICHARD = ("The Richard E filing’s protected field locates an Army card for Richard P. The separate unnumbered "
           "Richard P filing lacks a protected field and an independent wartime identifier. The April 1943 card’s "
           "student category belongs to neither OSS filing without original signature and appointment evidence.")

# Printed name, identity, prior status, new status, evidence, next action.
ROWS = {
    10:("Orman Suker",H,ARCHIVE,ARCHIVE,SUKER,"Obtain his earlier signed work statement and first dated OSS orders; the roster does not establish the final assignment or civilian employer."),
    11:("Awat B Sulaiman",U,ARCHIVE,ARCHIVE,"The literal, alternate-spacing and OSS discovery probes supplied no independently linked person; directory namesakes do not prove the wartime identity.","Seek an original-language signature and corroborating archival appointment; no nationality inferred."),
    12:("Boyd Sullivan",H,ARCHIVE,ARCHIVE,"The exact Army card dates January 1946, after OSS was dissolved. The Florida Power & Light staff article concerns John Boyd Sullivan, with 1942–46 service; no independent identifier links that biography to this filing.","Compare the first wartime assignment and signed prior employer; do not use 1946 Army accessions or the Florida candidate as pre-OSS proof."),
    13:("Charles C Sullivan",U,ARCHIVE,ID,"Three bounded literal candidates do not identify the index’s shorter protected field; it is not padded to an enlisted number.","Identify the field’s originating branch and compare signatures before accepting any candidate."),
    14:("Dorothy F Sullivan",U,ARCHIVE,ARCHIVE,"No literal result or independently identifying wartime source establishes a link to a workplace.","Seek a signed middle name, dated work statement and independent locality."),
    15:("Edmund F Sullivan",H,OCC,OCC,"The exact September 1942 card’s statistical-clerk category does not name an agency or employer.","Search the signed work statement and pre-OSS personnel actions for a named employer and dated role."),
    16:("Eileen B Sullivan",U,ARCHIVE,ARCHIVE,"Neither the literal check nor reviewed index context identifies this unnumbered person’s prior work.","Seek the expanded middle name and original civilian appointment before choosing a namesake."),
    17:("Francis Sullivan",H,OCC,OCC,"The exact May 1942 card records a broad driver and chauffeur category. Seven literal Army candidates are not alternative identities for a protected match.","Find the original named workplace; do not infer bus, taxi or truck employment from the combined code."),
    18:("Herbert M Sullivan",H,OCC,OCC,"The exact January 1944 card records student status, but it identifies no school or enrollment date.","Compare a dated school record and the first OSS order with the original signed full name."),
    19:("James A Sullivan",U,ARCHIVE,ID,"Thirty-eight bounded literal leads do not identify this unnumbered filing; the initialized name supplies no decisive priority.","Obtain two non-name corroborators from the original, such as a branch and wartime locality."),
    20:("James M Sullivan",U,ARCHIVE,ID,"Thirty-six bounded literal leads include a malformed Army date. None is accepted from the name or the unusable date alone.","Verify the earliest appointment and at least two independent identifying fields."),
    21:("John A Sullivan",U,ARCHIVE,ID,"Thirty-five bounded literal leads produce no corroborated identity. The nearby John filings are not equivalent.","Use a signed full middle name and two independent wartime markers."),
    22:("John E Sullivan",U,ARCHIVE,ID,"The seven-digit padded comparison misses and the literal name probe saturates. Neither the unaltered field nor the name identifies an earlier employer.","Inspect the field’s original issuing branch and authenticated individual appointment."),
    23:("John L Sullivan",AMB,ARCHIVE,ID,"First of three consecutive same-name filings. The literal name probe saturates; the printed entry has no field to match it to one candidate.","Pull all three folders and retain a separate source-row-to-folder mapping before any merge."),
    24:("John L Sullivan",AMB,ARCHIVE,ID,"Second of three consecutive same-name filings. It lacks an independently corroborated signature, branch or dated role.","Compare each of the three originals. Shared printed name is not evidence of duplication."),
    25:("John L Sullivan",AMB,ARCHIVE,ID,"Third of three consecutive same-name filings. A saturated name probe cannot distinguish it from the other two filings.","Find this folder’s original full name and appointment before attaching any civilian biography."),
    26:("John W Sullivan",U,ARCHIVE,ID,"The six-digit field is not compared as an enlisted serial. The literal probe reaches its cap without corroborating the filing.","Identify the original field type and two independent wartime markers."),
    27:("Leo E Sullivan",H,ARCHIVE,ARCHIVE,"The exact January 1946 card dates an Army action after OSS’s dissolution. A 1945 Air Force roster names a first lieutenant with the same initials, but it cannot be assigned without independent matching evidence.","Compare original earlier orders and the wartime personnel file; a 1946 category cannot establish a pre-OSS occupation."),
    28:("Leslie F Sullivan",H,OCC,OCC,"The exact January 1941 Army accession records an earlier leather-industry occupational category, not a plant or employer.","Seek the signed work history with a named establishment and geography; enlistment does not date the end of the job."),
    29:("Mary L Sullivan",U,ARCHIVE,ID,"A literal Army lead remains unconfirmed against the unnumbered index entry.","Require the full signed middle name and corroborating branch, assignment or locality."),
    30:("Phillip B Sullivan",U,ARCHIVE,ARCHIVE,"The printed double-l spelling and middle initial have no corroborated Army or employer match.","Preserve Phillip as indexed and verify the signature before attaching a Philip variant."),
    31:("Phyllis A Sullivan",U,ARCHIVE,ID,"One literal lead does not independently corroborate employment or the unnumbered index identity.","Compare a dated appointment and the signed work history with the candidate."),
    32:("Richard E Sullivan",CONFLICT,CF,CF,RICHARD,"Review the two signed original filings and the Army record before transferring any occupation or school."),
    33:("Richard P Sullivan",AMB,ARCHIVE,ID,RICHARD,"Verify a full signed name or independent contemporaneous appointment; do not assign the E filing’s protected field."),
    34:("Thomas J Sullivan",H,OCC,OCC,"The exact Army card is acceptable for a July 1943 masonry-related category. The saturated literal probe cannot identify a named firm.","Find original employer and assignment forms; do not infer the precise craft or OSS transfer date."),
    35:("Thomas V Sullivan",H,OCC,OCC,"The exact November 1942 card establishes an automobile-manufacture category, not a specific firm, plant or shift.","Seek the named employer in the original work statement rather than attributing a manufacturer by geography."),
    36:("William H Sullivan",U,ARCHIVE,ID,"Thirty-nine literal leads do not link a common initialized name to this filing or to a particular later diplomat.","Obtain the true whole name, independent wartime affiliation, and a dated prior-work record."),
}

EXACT = {
    12:("name_agrees","1946-01-21","201"), 15:("name_agrees","1942-09-30","136"),
    17:("name_agrees","1942-05-04","736"), 18:("name_agrees","1944-01-18","992"),
    27:("name_agrees","1946-01-31","480"), 28:("name_agrees","1941-01-25","859"),
    32:("middle_disagreement","1943-04-24","992"), 34:("name_agrees","1943-07-14","724"),
    35:("name_agrees","1942-11-30","902"),
}
PAD, SAT = {10,22}, {22,23,24,25,26,34}
LITERAL = {13:3,15:3,17:7,18:3,19:38,20:36,21:35,27:6,28:1,29:1,31:1,32:9,33:6,35:6,36:39}
OCCS = {15:("edmund-f-sullivan",929),17:("francis-sullivan",929),18:("herbert-m-sullivan",929),
        28:("leslie-f-sullivan",930),34:("thomas-j-sullivan",930),35:("thomas-v-sullivan",930)}
OCS = "https://artilleryocshistory.org/uploads/1/4/5/9/145902858/"


def verify(db, archive, roster, alpha):
    rows=db.execute("""
        SELECT s.source_row_number,s.display_name,coalesce(s.rank_raw,''),coalesce(s.notes_raw,''),
               s.archive_location,p.identity_status,s.source_record_id,p.person_id,
               s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.box_number=? AND s.source_page=? ORDER BY 1
    """,(BOX,PAGE)).fetchall()
    if len({x[7] for x in rows})!=27 or [x[:6] for x in rows]!=[
        (r,v[0],"","","230/86/41/06",v[1]) for r,v in ROWS.items()]:
        raise ValueError("Box 757 no longer matches the visually inspected index.")
    positions={x[6:8]:x[0] for x in rows}
    plans, info=plan(db,PAGE,PAGE,True)
    scoped={positions[k]:v for k,v in info.items() if k in positions}
    if set(scoped)!=set(EXACT)|PAD or any(v["shared_identifier"] or
       (v["comparison_basis"]=="seven_digit_zero_padded_lead")!=(k in PAD) for k,v in scoped.items()):
        raise ValueError("Box 757 comparison scope changed.")
    selected={k:[v for v in vals if (v.source_record_id,v.person_id) in positions] for k,vals in plans.items()}
    cards=_verified_scan(archive,{k:v for k,v in selected.items() if v},ARMY_BULK_SHA256)[0]
    exact={positions[c.source_record_id,c.person_id]:(c.alignment,historical_entry_date(c.entry_date_code),c.occupation_code)
           for c in cards}
    if len(cards)!=len(EXACT) or exact!=EXACT or any(c.card_layout!="enlistment" for c in cards):
        raise ValueError("Box 757 pinned exact card results changed.")
    hits={}
    for offset in range(0,len(rows),24):
        hits.update(scan_name_leads_bounded(archive,{
            x[0]:NameProbe(tuple(_tokens(" ".join(filter(None,x[8:12])))),x[12],True) for x in rows[offset:offset+24]}))
    if {k for k,v in hits.items() if v.saturated}!=SAT or {k:len(v.leads) for k,v in hits.items() if v.leads}!=LITERAL:
        raise ValueError("Box 757 pinned literal probe results changed.")

    def extract(path,page):
        return subprocess.run(["pdftotext","-f",str(page),"-l",str(page),"-layout",str(path),"-"],
                              check=True,capture_output=True,text=True).stdout

    if (not all(s in extract(roster,117) for s in ("72-43 Class Roster","April 15, 1943","July 7, 1943"))
        or "Suker, Orman" not in extract(roster,119)
        or not any("Suker" in ln and "Orman" in ln and "72 ▪ 43" in ln for ln in extract(alpha,894).splitlines())):
        raise ValueError("Published artillery roster or cross-reference changed.")


def build(db,archive,roster,alpha,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,archive,roster,alpha)
    old=[load_old(f) for f in OLD]
    index,army,tech,codes=official()
    docs=[
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=455",
             archival_identifier="RG 226, Entry A1-224, Box 757",locator="Printed p. 455, rows 10–36; image inspected."),
        dict(army,key=P+"army",locator="Nine exact Army records and capped literal comparison for Box 757; protected fields withheld."),
        dict(tech,key=P+"tech",locator="PDF images 44–46; Army accession date is not a prior job's end date."),
        dict(codes,key=P+"codes",locator="Original civilian occupation code dictionary, broad group labels only."),
        source(P+"class-dates",OCS+"ocs_class_rosters_1940s__updated_8-6-2025_a.pdf#page=117",
               "Field Artillery OCS 1940s Class Rosters","U.S. Army Field Artillery OCS Alumni Chapter",
               "Field Artillery OCS Alumni Chapter","2025-08-06","PDF image 117, right column, dates for 72-43.",B),
        source(P+"class-name",OCS+"ocs_class_rosters_1940s__updated_8-6-2025_a.pdf#page=119",
               "Field Artillery OCS 1940s Class Rosters","U.S. Army Field Artillery OCS Alumni Chapter",
               "Field Artillery OCS Alumni Chapter","2025-08-06","PDF image 119, left column, continuation of 72-43; 73-43 starts in middle column.",B),
        source(P+"alpha",OCS+"ocs_master_alpha_list__1941-73__updated_7-21-2025a.pdf#page=894",
               "Artillery Officer Candidate School Graduates, 1941–1973","Field Artillery OCS Alumni Chapter",
               "Field Artillery OCS Alumni Chapter","2025-07-21","PDF image 894, printed p. 893, Suker, Orman, 72-43.",B),
        dict(prior_item(old,"sources","orman-suker-scholarly-study-b929"),key=P+"biber"),
        source(P+"stillwater","https://library.stillwatermn.gov/wp-content/uploads/2020/10/courier-obits.pdf#page=21",
               "Courier Death Index",None,"Stillwater Public Library","2020-10-16",
               "Printed p. 21, index row 873; September 5, 1991 newspaper pointer, not an inspected obituary.",B),
        source(P+"fpl","https://ufdcimages.uflib.ufl.edu/AA/00/04/72/68/00343/NEE_0042_0014_0001.pdf#page=11",
               "Employees: John Boyd Sullivan",None,"Florida Power & Light employee publication; University of Florida Digital Collections",
               None,"PDF image 11, namesake with no independent match to the OSS filing.",C),
        source(P+"air","https://www.5thaf.org/sullivan-leo-s8831-43bg.cfm","Leo Sullivan roster abstract",None,
               "Army Air Corps Library and Museum",None,"August 1945 roster reference for Leo E Sullivan; not a confirmed match.",C),
    ]
    refs={10:("class-dates","class-name","alpha","biber","stillwater"),12:("fpl",),27:("air",),
          32:("tech","codes"),33:("tech",)}
    cases={}
    for r,(name,identity,prior,new,note,follow) in ROWS.items():
        roles=[]
        if r in (15,17,18,28,34,35):
            day=EXACT[r][1]
            early=day<"1942-06-13"
            roles.append(result("army-org","U.S. Army","Army intake; first posting unknown","military_assignment",
                                "high" if early else "medium",A,"Dated military intake; posting and initial OSS dates unknown",
                                EARLY if early else OPEN,f"The exact Army card dates military accession to {day}.",
                                "The accession is not necessarily the immediate pre-OSS assignment, nor evidence of a civilian work end date.",
                                ("army","tech"),start=day))
        cases[r]=(name,BOX,prior,1,identity,new,None,note,"Box 757: "+follow,
                  ("army",*refs.get(r,()),*(("tech","codes") if r in OCCS else ())),roles)
    orgs=[existing_org(db,P+"army-org",ARMY_ID),prior_item(old,"organizations","field-artillery-ocs-b929")]
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=PAGE,access_date=DATE,
               reviewer="Before OSS: Box 757 original class roster and separate common-name filings")

    def amend(table,key,**changes):
        b[table].append(dict(prior_item(old,table,key),**changes))

    def cite(*support,context=()):
        return [dict(source_key=P+k) for k in support]+[
            dict(source_key=P+k,support_type="context_only") for k in context]

    timing=("The class was scheduled from April 15 to July 7, 1943; the graduate register independently lists him in it. "
            "Biber documents an OSS assignment by October 6, 1944, but does not establish the first OSS date or intervening assignments.")
    amend("affiliations","orman-suker-field-artillery-ocs-b929",claim_confidence="high",
          publication_status="published",date_precision=timing,research_notes=timing)
    amend("claims","orman-suker-field-artillery-ocs-b929",claim_confidence="high",publication_status="published",
          evidence_excerpt=None,evidence_paraphrase="The dated roster and alphabetical graduate register identify Suker with class 72-43.",
          identity_match_assessment=SUKER,match_notes=SUKER,temporal_assessment=timing,
          sources=cite("class-dates","class-name","alpha",context=("biber","index")))
    amend("claims","identity-orman-suker-b929",evidence_excerpt=None,evidence_paraphrase=SUKER,
          identity_match_assessment=SUKER,match_notes=SUKER,temporal_assessment=timing,
          sources=cite("index","class-name","alpha","biber",context=("stillwater",)))
    amend("claims","richard-e-p-sullivan-conflict-b930",evidence_excerpt=None,evidence_paraphrase=RICHARD,
          claim_text="The Richard E filing’s Army-card name reads Richard P; the separate Richard P filing is not yet linked to it.",
          identity_match_assessment=RICHARD,match_notes=RICHARD,
          temporal_assessment="The Army record’s 1943 date does not establish either person’s attendance or OSS assignment.",
          sources=cite("index","army",context=("tech","codes")))
    for r,(stem,batch) in OCCS.items():
        day=EXACT[r][1]
        finding=ROWS[r][4]
        timing=f"{day} is the Army accession date, not the end of employment or enrollment."
        amend("affiliations",f"{stem}-occupation-b{batch}",end_date=None,
              pre_oss_temporal_basis=OPEN,relationship_type="student" if r==18 else "unknown",
              employer_name_status=None,date_precision=timing,research_notes=timing)
        amend("claims",f"occupation-{stem}-b{batch}",evidence_excerpt=None,temporal_assessment=timing,
              match_notes=finding,identity_match_assessment=finding,sources=cite("army","codes",context=("tech",)))
    for r,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,new,note,_=ROWS[r]
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if r in {10,22,23,24,25,26,32,33} else priority
        a.update(query_text=f'"{name}": Box 757 row {r}; prior evidence, printed index, Army comparisons and cited records.',
                 query_variant_type="box757_documentary_review",rejection_reasons=note,
                 candidate_sources_rejected=int(r in LITERAL and r not in OCCS or r in PAD|SAT))
    EvidenceBundle.model_validate(b)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ("database","army-archive","roster","alpha"):
        parser.add_argument("--"+field,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_archive,args.roster,args.alpha,args.started,args.completed)
    args.output.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
