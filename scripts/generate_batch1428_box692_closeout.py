"""Reconcile the 34 Box 692 filings without conflating name repetitions."""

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
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import ENTRY, OPEN, RES

DATE, BOX, PAGE, P = "2026-12-06", 692, 417, "b1428-box692-"
OUT = ROOT / f"research/evidence-box692-closeout_batch-1428_{DATE}.json"
U,H,AMB = "unresolved","high_confidence","ambiguous"
ID = "needs_identity_review"
SCOLERI = ("The rare exact initialized name and nonshared Army field establish the March 1943 card. "
           "Paglia and the historical roster place a compatible Patrick or Patric Scoleri in an OSS wartime assignment "
           "documented in August 1944. The roster sources may trace to related records. Neither gives his first OSS "
           "reporting date, a civilian employer, or a readable independent meaning for the three-character intake code.")

# Indexed name, exact grade/note, previous attempt count, identity/status, assessment, archive request, source context.
ROWS = {
    12:("Isabelle A Scofield","","",1,U,ARCHIVE,
        "A grave-list namesake lacks the indexed initial and does not identify an appointment or preceding workplace.",
        "Find the signed name, any contemporary locality and a dated application.",()),
    13:("Melvin W Scofield","","",1,U,ARCHIVE,
        "No matching full Army identifier or literal card was selected; patent results with different initials are not workplace evidence.",
        "Read the signed field and earlier work statement before choosing an institution.",()),
    14:("John W Scoggin","SGT","",1,H,TEMPORAL,
        "The exact nonshared field selects the October 1943 card among two initialized literal leads. It records student status without a school or graduation. The institutional John K. Scoggin record carries a different initial.",
        "Find a dated school register or statement with a second identifier; establish the first duty and any earlier paid work.",()),
    15:("Patrick E Scoleri","","",1,H,TEMPORAL,SCOLERI,
        "Find the original signed draft or employment statement and initial OSS order. Treat a surname-only tank battalion listing as unbridged.",("paglia","wartime-roster")),
    16:("Glenn R Scoles","","",1,U,ARCHIVE,
        "The padded short comparison was negative. Scoles is not normalized to Scholes or Scales on sight.",
        "Find the original full field and any independent identification before choosing a civil or service record.",()),
    17:("* Scory","LT","no first n",1,U,ARCHIVE,
        "The first-name placeholder and truncated note are original. Lieutenant alone cannot identify an individual or branch.",
        "Request the signed first name or full jacket and a jurisdiction; exclude generic surname-only literature from publication.",()),
    18:("* Scott","","no first n",1,U,ARCHIVE,
        "The index supplies no usable given name, grade, or unique field for this extremely common surname.",
        "Obtain the signed name or contemporaneous letter before attempting candidate assignment.",()),
    19:("Beverly Scott","","",1,AMB,ID,
        "Two literal Army leads and no padded match do not resolve this filing. A Korean War account does not date any earlier employment.",
        "Confirm signed full name and grade and another independent identifier before linking either lead.",()),
    20:("Carl A Scott","","",1,H,TEMPORAL,
        "The exact field selects the October 1942 Reserve Corps record from three literal matches. Its residual railroad clerks group names no carrier.",
        "Find a dated railroad employer and actual active-duty reporting and OSS order; keep reserve entry separate from both.",()),
    21:("Caroline Scott","","",1,AMB,ID,
        "The unranked name is insufficient to distinguish possible wartime appointments. No signed variant or named pre-OSS workplace is established.",
        "Recover the full name, appointing office or an independent dated locality before consulting directories.",()),
    22:("Charles B Scott","","",1,AMB,ID,
        "Seventeen literal Army leads and a negative padded field do not establish this particular initialized name.",
        "Check the complete original field or appointment; do not collapse him with the separately indexed Dharles R. Scott.",()),
    23:("Clarence E Scott","","",1,AMB,ID,
        "Twelve literal Army leads give no protected or independent person-specific bridge to this unranked filing.",
        "Find the signed full name or an independently documented prior assignment.",()),
    24:("Dagmar S Scott","","",3,U,ARCHIVE,
        "The literal comparison and earlier searches did not identify a dated appointment. OCR results where Dagmar and Scott are different people are excluded.",
        "Find a signed original and check variant or previous surname only when documented; no employer is presently attributable.",()),
    25:("Delbert Scott","","",1,H,TEMPORAL,
        "The exact nonshared field selects the July 1945 Army card from four literal leads. It records a student category. The relationship to any earlier application or wartime OSS assignment is not dated.",
        "Find the school and first OSS association separately; do not use late-war intake as evidence of a transfer.",()),
    26:("Dharles R Scott","","",14,U,ARCHIVE,
        "The PDF shows Dharles, not Charles. Neither a useful literal card nor earlier repeated searches link this spelling to a dated workplace.",
        "Check the signed jacket before correcting or assigning any biography for Charles R. Scott.",()),
    27:("Edward F Scott","SGT","",1,AMB,ID,
        "The only printed grade in this three-filing cluster is SGT on this row. Eight literal Army leads are not a crosswalk to it.",
        "Read the original grade, field and appointment for this jacket, separately from the two blanks.",()),
    28:("Edward F Scott","","",1,AMB,ID,
        "The exact field comparison missed. Eight literal name leads cannot identify this row or justify transferring the adjacent sergeant's grade.",
        "Verify the protected field and a signed posting, and compare the three jackets without merging on spelling.",()),
    29:("Edward F Scott","","",1,AMB,ID,
        "The third filing remains a separate unresolved candidate. The eight common-name Army leads are not attributable to this filing.",
        "Compare its first signed appointment and identifiers with rows 27–28; do not assume the same person or earlier employer.",()),
    30:("Franklin D Scott","","",1,AMB,ID,
        "One literal Army lead does not establish a named workplace or a match to the unranked filing.",
        "Find the full first and middle names and a dated branch or workplace before selecting a candidate.",()),
    31:("George Scott","","",1,U,ARCHIVE,
        "The common-name literal comparison reached its stopping bound. George H. Scott's matched card belongs only to the initialized filing.",
        "Obtain two corroborating identifiers before making a namesake match.",()),
    32:("George H Scott","","",1,H,TEMPORAL,
        "The nonshared full field selects one of twenty-six literal comparisons, an October 1943 card with suffix Sr. The category combines filling-station and parking-lot attendants and names no business.",
        "Check a dated city directory and signed application for the actual work and company; do not presume oil-company employment.",("indy-directory",)),
    33:("Gordon Scott","","",1,U,ID,
        "Two literal Army leads are unbridged. The printed British note belongs to Herbert W. Scott on the following row, not this filing.",
        "Obtain a signed wartime appointment and independent locality. Do not assign a British service branch or earlier job.",()),
    34:("Herbert W Scott","","British Ci",1,U,ARCHIVE,
        "The note British Ci is aligned to Herbert W. Scott. The note does not identify a service branch or employer. The six literal U.S. Army leads have no exact bridge.",
        "Compare the original identifying note and full signed name with British civilian or service records before assigning a position.",()),
    35:("James H Scott","","",1,U,ARCHIVE,
        "The literal Army comparison saturated and did not identify the person. The James M. record is separately filed and independently matched.",
        "Find original signed full name and at least two corroborating identifiers.",()),
    36:("James M Scott","","",1,H,TEMPORAL,
        "The exact nonshared field selects the January 1944 entry from thirty-nine literal leads. The code groups embalmers and undertakers, not a named firm or a specific credential.",
        "Obtain a dated licensing or firm directory with an independent identity match, and the first posting order.",()),
    37:("Janice L Scott","","",1,U,ARCHIVE,
        "The index's initialized name is not tied to an independently dated appointment or earlier workplace.",
        "Find the signed first appointment and a full name, locality or earlier institution.",()),
    38:("Jesse W Scott","","",1,U,ID,
        "The six literal Army leads lack an independent bridge to this unranked index filing.",
        "Find a signed exact identifier and independent dated institution or assignment.",()),
    39:("John L Scott","","",1,U,ID,
        "Thirty-four literal Army alternatives do not resolve the indexed identity or date a prior relationship.",
        "Use full signed name and at least two independent identifiers before attributing work to one candidate.",()),
    40:("Lillie Scott","","",1,U,ARCHIVE,
        "No signed or distinctive wartime association separates the unranked name from earlier and later namesakes.",
        "Find an original appointment and confirm the exact spelling before reviewing dated work.",()),
    41:("Marianne Scott","","",1,AMB,ID,
        "The first of two literal index repeats lacks an authenticated bridge to the other filing or to the single literal Army lead.",
        "Compare the signed first name, complete field if present and agency dates with the second filing; withhold the later librarian career.",()),
    42:("Marianne Scott","","",1,AMB,ID,
        "The second filing is a separate source record. The shared bare name and the same one literal Army lead do not establish duplication.",
        "Find independently corroborated identifiers on both jackets before merging or assigning a civilian employer.",()),
    43:("Mary C Scott","","",1,U,ARCHIVE,
        "The common initialized name has no established crosswalk to a signed wartime appointment or dated civilian source.",
        "Locate a signed full name, agency, and named earlier job rather than inferring one from a directory namesake.",()),
    44:("R W Scott","","",1,U,ARCHIVE,
        "R and W are initials; indexing and literal checks do not establish expansion, grade or branch.",
        "Read the signed first and middle names and jurisdiction before searching for earlier work or duty.",()),
    45:("Richard P Scott","","",1,U,ID,
        "A single literal Army lead and a negative padded field do not complete an identity match.",
        "Compare the original full field and an independent wartime post or dated work statement.",()),
}
CARDS = {
    14:("221043","992",ENTRY,"48","25"),
    15:("020343","993",ENTRY,"39","24"),
    20:("271042","111",RES,"53","22"),
    25:("110745","992",ENTRY,"54","27"),
    32:("251043","760",ENTRY,"75","07"),
    36:("120144","065",ENTRY,"75","15"),
}
SHORT={16,19,22,45}
LITERAL={14:2,15:1,19:2,20:3,22:17,23:12,25:4,27:8,28:8,29:8,30:1,32:26,33:2,34:6,36:39,38:6,39:34,41:1,42:1,45:1}
SATURATED={31,35}
CODES={
    14:(304,"Student; institution not identified","student"),
    20:(171,"Railroad clerks, not elsewhere classified","unknown"),
    25:(304,"Student; institution not identified","student"),
    32:(174,"Attendants, filling stations and parking lots","unknown"),
    36:(171,"Embalmers and undertakers","unknown"),
}


def verify(db,archive):
    printed=db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),archive_location
        FROM source_records WHERE box_number=? AND source_page=? ORDER BY 1""",(BOX,PAGE)).fetchall()
    assert printed==[(r,*v[:3],"230/86/40/03") for r,v in ROWS.items()]
    assert db.execute("SELECT COUNT(*) FROM source_records WHERE box_number=?",(BOX,)).fetchone()==(len(ROWS),)
    for positions in ((27,28,29),(41,42)):
        q=",".join("?" for _ in positions)
        group=db.execute(f"""SELECT l.person_id,p.possible_duplicate_group FROM source_records r
            JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
            WHERE r.source_page=? AND r.source_row_number IN ({q})""",(PAGE,*positions)).fetchall()
        assert len({i for i,_ in group})==len(positions)
        assert len({g for _,g in group if g})==1 and all(g for _,g in group)
    found=db.execute("""SELECT r.source_row_number,p.allied_or_foreign_personnel FROM source_records r
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE r.source_page=? AND r.source_row_number IN (33,34) ORDER BY 1""",(PAGE,)).fetchall()
    assert found==[(33,None),(34,1)]
    ids,indexed=plan(db,PAGE,PAGE,True)
    selected={k:v["row"] for k,v in indexed.items() if v["row"] in ROWS}
    assert set(selected.values())==set(CARDS)|SHORT|{28}
    assert all(not indexed[k]["shared_identifier"] and indexed[k]["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if n in SHORT else "exact_eight_digit") for k,n in selected.items())
    hits={}
    for c in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        r=selected.get((c.source_record_id,c.person_id))
        if r:
            assert r not in hits and c.alignment=="name_agrees"
            hits[r]=(c.entry_date_code,c.occupation_code,c.card_layout,c.nativity_code,c.birth_year_code)
            if r==32:
                assert tuple(_tokens(c.army_name))==("SCOTT","GEORGE","H","SR")
    assert hits==CARDS
    raw=db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,suffix,
        coalesce(serial_number_normalized,'') FROM source_records WHERE box_number=? ORDER BY 1""",(BOX,)).fetchall()
    probes={}
    for off in (0,12,24):
        probes.update(scan_name_leads_bounded(archive,{str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
            for r,s,f,m,x,v in raw[off:off+12] if r not in (17,18)}))
    assert {int(k) for k,x in probes.items() if x.saturated}==SATURATED
    assert {int(k):len(x.leads) for k,x in probes.items() if x.leads and not x.saturated}==LITERAL


def bibliography():
    idx,army,tech,codes=official()
    out=[
        dict(index_doc(idx,P,PAGE,12,BOX),locator="Printed p. 417, rows 12–45; Box 692 at 230/86/40/03"),
        dict(army,key=P+"army",locator="Box 692 exact-field and bounded literal comparisons; protected fields withheld"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; layouts, entry date, civilian occupation and name fields"),
        source(P+"paglia","https://unire.unige.it/bitstream/handle/123456789/12510/tesi33178836.pdf?group=an&isAllowed=y&sequence=1#page=128",
               "Ex pluribus unum. Come l’Office of Strategic Service ha rivoluzionato il sistema d’intelligence statunitense",
               "Matteo Paglia","Università degli Studi di Genova",None,
               "Academic year 2024/2025, §4.3, PDF image 128; dated roster reference used only to corroborate surname, given name and wartime chronology",C),
        source(P+"wartime-roster","https://ossog.info/personnel.html", "Office of Strategic Services Operational Groups: Personnel",
               None,"OSS Operational Groups historical roster",None,
               "Walla Walla personnel roster; variant Patric Scoleri, identity context, not a signed appointment","D_correlative_or_secondary"),
        source(P+"indy-directory","https://www.slcl.org/research-learn/genealogy/city-directories/missouri-excluding-st-louis-city-and-county",
               "Missouri City Directories, excluding St. Louis City and County",None,"St. Louis County Library",
               None,"Independence 1940 city directory listing; microfilm locator for possible follow-up only",C),
    ]
    for pg in sorted({item[0] for item in CODES.values()}):
        names=", ".join(dict.fromkeys(label for n,label,_ in CODES.values() if n==pg))
        out.append(dict(codes,key=P+f"code{pg}",stable_url=codes["stable_url"]+f"#page={pg}",locator=f"PDF image {pg}: {names}"))
    return out


def roles(row):
    if row not in CARDS:
        return []
    raw_date,_,layout,*_=CARDS[row]
    day=historical_entry_date(raw_date)
    reserve=layout==RES
    event="Enlisted Reserve Corps entry" if reserve else "Army intake"
    temporal=("Reserve entry is not the active-duty reporting date, a unit posting or an OSS assignment." if reserve else
              "The intake date itself does not establish a first unit or the date of first OSS association.")
    context=()
    if row==15:
        temporal+=" A separate dated roster documents later wartime OSS activity by August 1944, not his initial appointment."
        context=("paglia","wartime-roster")
    out=[result("army","U.S. Army",event+"; first posting not established","military_assignment","high",A,
        "Official intake date only",OPEN,f"The exact-field Army record dates {event} to {day}.",
        temporal,("army","tech"),context,start=day)]
    if row in CODES:
        page,label,kind=CODES[row]
        note=("The code does not identify a school, start or end of study, or paid work." if kind=="student" else
              "The category does not name the business or establish an exact job title or the last civilian employer.")
        out.append(result(None,None,label,kind,"medium",A,"Civilian category recorded at Army intake",OPEN,
            f"The Army civilian occupation field records the category: {label}.",note,("army",f"code{page}")))
    return out


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    cases={r:(n,BOX,ARCHIVE,count,i,status,["George H. Scott Sr."] if r==32 else None,assessment,
        f"Box {BOX}: {follow}",("army",*context),roles(r))
        for r,(n,_rank,_notes,count,i,status,assessment,follow,context) in ROWS.items()}
    b=assemble(db,started,completed,bibliography(),[existing_org(db,P+"army",ARMY_ID)],cases,
        prefix=P,reviewer="Before OSS: Box 692 documentary review",page=PAGE,access_date=DATE)
    for row,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,_,identity,_,assessment,*_=ROWS[row]
        a.update(query_variant_type="box692_documentary_review",
            query_text=f"{name}: printed row, eligible exact/short Army fields, bounded literal names and targeted earlier-work evidence.",
            rejection_reasons=assessment,
            candidate_sources_rejected=int(identity in {U,AMB} or LITERAL.get(row,0)>1))
        prior,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if prior:
            u["archival_review_priority"]=prior
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+key,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
