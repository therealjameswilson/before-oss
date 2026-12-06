"""Review Box 670 without merging the Ryans or mistaking reserve for active duty."""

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
from scripts.generate_batch1064_opening_bundle import ROOT, source, organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, B, EARLY, ENTRY, OPEN, RES

DATE, BOX, PAGE, P = "2026-12-05", 670, 405, "b1406-box670-"
OUT = ROOT / f"research/evidence-box670-closeout_batch-1406_{DATE}.json"
REVIEWER = "Before OSS: Box 670 prewar ski business lead, wartime education, and Army comparisons"
F,U,X,PR = "confirmed","unresolved","conflicting","probable"
ID, CONFLICT = "needs_identity_review", "conflicting_sources"
THEODORE = ("The Aspen Historical Society research cites the developer's first-person account as Theodore S. Ryan. "
            "The National Register nomination and an interview-based local history connect that developer to OSS. "
            "The matching initial and civilian grade favor Box 670, but no signed personnel file distinguishes it from uninitialed Box 669.")
RYAVEC = ("Exact and unshared Army field, initialized name, and PFC grade agree with the March 1945 fraternity roster. "
          "The August 1942 roster identifies the same initialized name in Columbia's chapter; Columbia's alumni list confirms his class. "
          "The 1945 roster separately shows Army training at Chicago.")

ROWS = {
 28:("Theodore S Ryan","CAF-2",ID,PR,ID,["Ted Ryan"],("convery","boattow","ashcroft","board","memo"),THEODORE,
     "Compare both jackets and find the signed appointment. Request the 1965 interview transcript and dated business records; do not infer an OSS accession in 1941."),
 29:("William C Ryan","S SGT",ARCHIVE,F,TEMPORAL,None,("code172",),
     "The exact field selects the April 1943 intake. Thirteen literal Army leads do not override the protected match; the civilian code does not identify a specific job title.",
     "Find a named workplace and the original early unit and OSS detail papers."),
 30:("William H Ryan","T-5",ARCHIVE,F,TEMPORAL,None,("code175",),
     "The exact field selects the November 1942 Enlisted Reserve Corps record from 24 literal candidates. The residual repair category identifies no shop.",
     "Find activation and transfer dates and a named civilian employer."),
 31:("William P Ryan","PVT",CONFLICT,X,CONFLICT,None,(),
     "The unshared full field belongs to a different Army name. None of 27 literal leads is independently linked to this filing.",
     "Reconcile printed field with the signed file; require two corroborators before assigning any work."),
 32:("William S Ryan","T-5",ARCHIVE,U,ID,None,(),
     "The full printed field misses. Eight literal initialized-name leads do not have the field or a second independent bridge.",
     "Find the signed name and original Army field and compare dated early work and unit records."),
 33:("Albert P Ryavec","PFC",ARCHIVE,F,TEMPORAL,None,("code173","sae42","sae45","columbia"),RYAVEC,
     "Confirm Columbia attendance and wartime training dates, active duty orders and the dated OSS assignment; identify a bakery employer only with separate evidence."),
 34:("Robert L Rybovich","PFC",CONFLICT,X,CONFLICT,None,(),
     "The exact field names someone else. A single literal Rybovich card differs by one digit. A Florida boat-company namesake is not independently linked to OSS.",
     "Check signed field, birthplace and appointment in the jacket before attributing the near match or a shipyard employer."),
 35:("Oliver A Ryder","1ST LT",ARCHIVE,U,ID,None,(),
     "The shorter-field probe misses; one literal initialized-name Army candidate lacks a comparable field and a dated commission.",
     "Find the signed officer appointment and independent corroboration before using this lead."),
 36:("John Rydgis","PFC",CONFLICT,X,CONFLICT,None,(),
     "The complete nonshared field identifies a different Army surname and given initials; the literal name probe misses.",
     "Check the signed full name and original field. Do not use the inconsistent card's occupation."),
 37:("Edward S Rydvinski","T-5",ARCHIVE,U,ARCHIVE,None,(),
     "The exact field and bounded literal-name search miss. No located earlier civilian job was independently tied to this filing.",
     "Ask for signed surname, alternative spelling and Army entry, then document the named source of any employment."),
 38:("William L Rye","T-5",ARCHIVE,F,TEMPORAL,None,("code172",),
     "The agreeing exact field and single literal lead date Army intake to December 1942. Crossing watchmen and bridge tenders are grouped together.",
     "Find a specific post and employer and the dated Army-to-OSS detail."),
 39:("Viola Rygg","SP-5",ARCHIVE,U,ARCHIVE,None,(),
     "No literal Army candidate or independent workplace bridge to this SP-5 filing. The grade is not a civilian profession.",
     "Retrieve the signed SP-5 appointment and career statement; preserve the designation as printed."),
 40:("Steven Ryjewski","PFC",ARCHIVE,U,ARCHIVE,None,(),
     "The exact and literal Army probes miss. The name appears in later sources but without a dated wartime bridge.",
     "Confirm a complete name, field and wartime geography without relying on relatives; find an earlier occupation from the original file."),
 41:("Joseph M Rzonca","1ST LT",ARCHIVE,U,ID,None,(),
     "The comparison-only shorter field points to a different name; the single literal Army lead lacks a dated commission and an independent link.",
     "Do not promote the zero-padded comparison to a service field. Find the original commission and signed civilian career statement."),
}

CARDS = {
 29:("name_agrees","010443","225",ENTRY,"10","31"),
 30:("name_agrees","061142","583",RES,"23","62"),
 31:("name_conflict","271142","138",ENTRY,"22","13"),
 33:("name_agrees","100842","402",RES,"22","53"),
 34:("name_conflict","240642","599",ENTRY,"17","41"),
 36:("name_conflict","051042","306",ENTRY,"20","45"),
 38:("name_agrees","301242","262",ENTRY,"21","48"),
 41:("name_conflict","150743","702",ENTRY,"24","11"),
}
LITERALS={29:13,30:24,31:27,32:8,33:1,34:1,35:1,38:1,41:1}
OCCUPATIONS={
 29:("code172","Housekeepers, stewards and hostesses category"),
 30:("code175","Mechanics and repair workers, not elsewhere classified"),
 33:("code173","Skilled bakery-product production work, not elsewhere classified"),
 38:("code172","Crossing watchmen and bridge tenders category"),
}


def verify(db, archive):
    printed = db.execute("""SELECT source_row_number,display_name,rank_raw,coalesce(notes_raw,''),archive_location
        FROM source_records WHERE source_page=? AND box_number=? ORDER BY 1""",(PAGE,BOX)).fetchall()
    assert printed == [(r,*v[:2],"","230/86/39/07") for r,v in ROWS.items()]
    assert db.execute("SELECT display_name,box_number FROM source_records WHERE source_page=? AND source_row_number=27",
                      (PAGE,)).fetchone()==("Theodore Ryan",669)
    indexed,reviews=plan(db,PAGE,PAGE,True)
    selected={k:v for k,v in reviews.items() if v["row"] in ROWS}
    assert {v["row"] for v in selected.values()}==set(CARDS)|{32,35,37,40}
    assert {v["row"] for v in selected.values() if v["comparison_basis"]!="exact_eight_digit"}=={35,41}
    assert not any(v["shared_identifier"] for v in selected.values())
    seen={}
    for card in _verified_scan(archive,indexed,ARMY_BULK_SHA256)[0]:
        if selected_row:=selected.get((card.source_record_id,card.person_id)):
            row=selected_row["row"]
            assert row not in seen
            seen[row]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout,card.birth_year_code,card.nativity_code)
    assert seen==CARDS
    probes={str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(last,first,mi,suffix))))),field or "",True)
            for r,last,first,mi,suffix,field in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,
                suffix,serial_number_normalized FROM source_records WHERE source_page=? AND box_number=? ORDER BY 1""",(PAGE,BOX))}
    results=scan_name_leads_bounded(archive,probes)
    assert {int(k):len(v.leads) for k,v in results.items() if v.leads}==LITERALS
    assert not any(v.saturated for v in results.values())
    lead,=results["34"].leads
    assert (lead.entry_code,lead.digit_differences)==("310143",1)


def documents():
    idx,army,tech,code=official()
    ds=[dict(index_doc(idx,P,PAGE,28,BOX),locator="Printed p. 405, rows 28–41; Box 670"),
        dict(army,key=P+"army",locator="Exact and comparison-only fields and bounded literal-name probes; protected fields withheld"),
        dict(tech,key=P+"tech",locator="PDF images 45–46, 48; entry, civilian categories and reserve card layout")]
    for page,label in ((172,"housekeepers, stewards and hostesses; crossing watchmen and bridge tenders"),
                       (173,"bakery-products production occupations"),(175,"mechanics and repairmen")):
        ds.append(dict(code,key=P+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",locator=f"PDF image {page}: {label}"))
    for key,url,title,creator,publisher,date,locator,quality in (
      ("convery","https://assets.archiveaspen.org/assets/2025/03/Ski-Heil-Highland-Bavarian-Corporation-origin_by-William-J.-Convery_searchable-1.pdf#page=7",
       "The Highland Bavarian Corporation and the Origins of Commercial Skiing in Aspen","William J. Convery","Aspen Historical Society","1997-02-18",
       "PDF image 7, note 8 identifies Theodore S. Ryan's interview; subsequent narrative and 1938 shareholders' notice document company activity",B),
      ("boattow","https://npgallery.nps.gov/GetAsset/4f3de46f-0d68-4c8a-a4a2-ffedbb96b06d#page=5",
       "National Register of Historic Places Registration Form: Boat Tow","Roxanne Eflin","National Park Service","1989",
       "Section 8 pp. 1–2, PDF images 4–5; ties the developer to OSS, but cannot date OSS accession to 1941",B),
      ("ashcroft","https://assets.archiveaspen.org/assets/2025/03/78.27.01-Memories-Worth-Saving-A-story-of-Ashcroft-CO-searchable-1.pdf#page=182",
       "Memories Worth Saving: The Story of Ashcroft","Charlene K. Knoll","Aspen Historical Society (digitized copy)","1977",
       "Printed pp. 166–171 and 177–178; business development, New York office, and wartime sequence based on interviews and named contemporary records",C),
      ("board","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=9",
       "OSS board of officers personnel interview report","Office of Strategic Services","Hoover Institution Library & Archives","1944",
       "HIA-GOODFELLOW-4-A-9-9-9, printed p. 9, interview XXVII names Theodore Ryan in 1942 West Africa association; no middle initial",A),
      ("memo","https://www.cia.gov/readingroom/docs/ZSOLT%20ARADI%20VOL.%202_0012.pdf#page=1",
       "OSS memorandum addressed to Theodore Ryan","Office of Strategic Services","CIA Reading Room","1945-04-26",
       "Zsolt Aradi, volume 2; addressee and Reports Board role only; no middle initial",A),
      ("sae42","https://saearchives.net/wp-content/uploads/2023/10/1942_Aug_the_record_Vol62_No3__.pdf#page=27",
       "Revised List of 1942 Rush Captains","Sigma Alpha Epsilon","The Record of Sigma Alpha Epsilon","1942-08",
       "PDF image 27, printed p. 313; New York Mu, Columbia University, names Albert P. Ryavec",C),
      ("sae45","https://saearchives.net/wp-content/uploads/2023/10/1945_Mar_the_record_Vol65_No1__.pdf#page=35",
       "Wartime service roster, New York Mu","Sigma Alpha Epsilon","The Record of Sigma Alpha Epsilon","1945-03",
       "PDF image 35; name, PFC grade, class, exact protected field and University of Chicago Army training",C),
      ("columbia","https://www.college.columbia.edu/cct/archive/sites/cct/files/JanFeb2011_CCT.pdf#page=48",
       "Obituaries, Class of 1944","Columbia College","Columbia College Today","2011-01",
       "PDF image 48; Albert P. Ryavec, Class of 1944; no assertion of precise attendance or degree dates",B),
    ):
        ds.append(source(P+key,url,title,creator,publisher,date,locator,quality))
    return ds


def roles(r):
    if r==28:
        return [result("highland","Highland-Bavarian Corporation","Co-founder and ski-area developer","self_employment","medium",B,
            "Corporation active by fall 1936; appointment and departure dates not established",EARLY,
            "Aspen Historical Society research places Theodore S. Ryan among the people who founded and developed Highland-Bavarian Corporation.",
            "The initialized filing is favored but unresolved. The nomination links this work to subsequent OSS service but cannot establish a 1941 accession, a sole immediate predecessor, or a sale of his stake.",
            ("convery","ashcroft"),("boattow","board","memo"),start="1936",location=("Aspen area","Colorado","United States"))]
    if r not in OCCUPATIONS:
        return []
    ref,title=OCCUPATIONS[r]
    date=historical_entry_date(CARDS[r][1])
    reserve=CARDS[r][3]==RES
    intake="Enlisted Reserve Corps entry" if reserve else "Army entry; first unit unknown"
    evidence_role="Enlisted Reserve Corps" if reserve else "U.S. Army"
    records = [
      result("army",evidence_role,intake,"military_assignment","high",A,
        "Reserve entry only; active duty and OSS dates unknown" if reserve else "Army intake date; not OSS accession",OPEN,
        f"The agreeing name and unshared field identify {intake.lower()} dated {date}.",
        "The reserve card does not establish the start of active duty or the transfer to OSS." if reserve else
        "The intake card does not establish first posting or the transfer to OSS.",("army","tech"),start=date),
      result(None,None,title,"unknown","medium",A,"Civilian category recorded on Army card",OPEN,
        f"The Army card lists civilian code {CARDS[r][2]}: {title}.",
        "This category names no employer and does not establish specific duties or job dates.",("army",ref)),
    ]
    if r==33:
        records.extend([
          result("columbia-u","Columbia University","Student; Class of 1944","student","high",B,
              "Columbia chapter roster in August 1942, Class of 1944 in alumni record",OPEN,
              "The contemporary fraternity roster places Ryavec in Columbia's chapter by August 1942; Columbia lists him in the Class of 1944.",
              "The class designation does not independently date graduation or the OSS entry; attendance is not employment.",
              ("sae42","columbia"),("sae45",),location=("New York","New York","United States")),
          result("chicago","University of Chicago","Army Specialized Training Program trainee","military_assignment","high",C,
              "Listed in March 1945; report does not give posting or OSS dates",OPEN,
              "The March 1945 fraternity roster lists PFC Albert P. Ryavec with the Army Specialized Training Program at the University of Chicago.",
              "The grade and protected field agree with the OSS index. The space in the roster does not prove this was his immediate OSS predecessor.",
              ("sae45",),("army",),location=("Chicago","Illinois","United States")),
        ])
    return records


def identity(key,pid,match,refs,grade,status):
    return dict(key=key,person_id=pid,claim_type="identity",claim_text=match,evidence_paraphrase=match,
                identity_match_assessment=match,match_notes=match,
                temporal_assessment="This identity assessment does not establish the date of any OSS appointment or civilian departure.",
                source_quality=A if grade=="conflicting" else B,claim_confidence=grade,publication_status=status,
                sources=[dict(source_key=P+ref) for ref in ("index",*refs)])


def build(db, archive, started, completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    orgs=[existing_org(db,P+k,oid) for k,oid in (
      ("army",ARMY_ID),("columbia-u","00c59a69-e069-5d73-bb96-9a18bd7ceaee"),("chicago","5c46a62c-625d-5463-b0be-1d5e06f962e0"))]
    orgs.append(organization(P+"highland","Highland-Bavarian Corporation","ski resort development company","business_and_industry",
        aliases=["Highland Bavarian Corporation"],city="Aspen area",state_or_region="Colorado",
        normalization_notes="The prewar company is separate from the postwar Aspen Skiing Corporation. The lodge was a site, not a second employer."))
    cases={r:(name,BOX,old,3,who,status,variants,match,f"Box 670: {follow}",("army",*refs),roles(r))
           for r,(name,_,old,who,status,variants,refs,match,follow) in ROWS.items()}
    b=assemble(db,started,completed,documents(),orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE,access_date=DATE)
    ids={}
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        ids[r]=a["person_id"]
        a.update(query_variant_type="box670_documentary_review",
                 query_text=f"{ROWS[r][0]}: printed Box 670 name, exact or comparison-only Army field and bounded literal search; "+"; ".join(ROWS[r][6]),
                 candidate_sources_rejected=int(r in {28,31,32,34,35,36,39,40,41}),rejection_reasons=ROWS[r][7])
    b["claims"].append(identity(P+"identity-match-28",ids[28],THEODORE,
        ("convery","ashcroft","boattow","board"),"medium","publish_qualified"))
    for r,k in ((31,"conflict-william-p-ryan-b831"),(34,"conflict-robert-l-rybovich-b831"),(36,"conflict-john-rydgis-b831")):
        b["claims"].append(identity(k,ids[r],ROWS[r][7],("army",),"conflicting","conflicting"))
    for r in (32,35,41):
        b["claims"].append(identity(P+f"unaccepted-lead-{r}",ids[r],ROWS[r][7],("army",),"low","withheld_low_confidence"))
    for u in b["person_updates"]:
        if u["person_id"] in {ids[r] for r in (28,31,34,36)}:
            u["archival_review_priority"]="critical"
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",required=True,type=Path)
    parser.add_argument("--army-zip",required=True,type=Path)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
