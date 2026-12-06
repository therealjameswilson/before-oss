"""Review Box 675 without letting surname variants or Army codes invent employers."""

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
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, B, EARLY, ENTRY, OPEN
from scripts.generate_batch1399_box663_closeout import revise

DATE,BOX,PAGE,P="2026-12-05",675,408,"b1411-box675-"
OUT=ROOT/f"research/evidence-box675-closeout_batch-1411_{DATE}.json"
REVIEWER="Before OSS: Box 675 signed correspondence, university chronology and matched Army card review"
F,H,U,X,PR="confirmed","high_confidence","unresolved","conflicting","probable"
ID,CONFLICT,COMPLETE="needs_identity_review","conflicting_sources","completed"
SANDOE=("A 1943 Dartmouth notice gives the expanded name; the August 1943 Dartmouth directory lists Nichol M. Sandoe Jr. in OSS. "
        "A separate institutional biography explicitly states that he interrupted Dartmouth studies to enter OSS.")
SANDRESKY=("The unshared complete Army field, rare surname and given name identify the exact card. "
           "It gives H, as does Clemens Harold Sandresky's obituary, where the index gives M. Both printed forms are retained.")
SANDS=("The signed May 31, 1944 OSS letter at the Roosevelt Library states Oliver Jackson Sands Jr. and lieutenant colonel. "
       "Name, initial, suffix, grade and employing agency agree with this filing, not the uninitialized adjacent C Sands.")
SANDTORY=("The unshared complete field points to Ole B. Sandtorv, not the index's Sandtory. "
          "A one-letter difference and agreement on the given name and initial make this plausible, but no signed cross-reference resolves the spelling.")

ROWS={
 3:("Robert J Sander","T-4",ARCHIVE,H,TEMPORAL,("code174",),
    "One of three literal Army candidates agrees on the complete field, August 1942 entry and initialized name. The code combines filling-station and parking-lot attendants.",
    "Find a named business and dated Army-to-OSS orders; do not infer oil-company employment."),
 4:("Ann P Sanders","CAF-4",ARCHIVE,U,ARCHIVE,(),
    "No independently dated appointment here bridges the initialized civilian filing to an earlier employer.",
    "Obtain the original application with a prior-employment entry and a second identifier."),
 5:("Dale Sanders","1ST LT",ARCHIVE,U,ID,(),
    "The padded shorter-field probe misses; the one literal Army candidate cannot establish this officer's commission or workplace.",
    "Check the dated commission and at least one independent wartime marker before assigning any occupation."),
 6:("Emily D Sanders","CAF-2",ARCHIVE,U,ARCHIVE,(),
    "No reviewed candidate ties the initialized name and this grade to an earlier employer.",
    "Locate a signed OSS appointment and documented earlier position; do not select a name-only match."),
 7:("John L Sanders","PFC",ARCHIVE,U,ID,(),
    "The exact field misses. None of 19 initialized Army leads is close enough in field or independently corroborated to select.",
    "Check original service documentation and require an independent location or unit corroborator."),
 8:("Joseph J Sanders Jr.","CAF-2",ARCHIVE,U,ID,(),
    "The literal Army lead offers no complete index-field comparison or dated match to the CAF-2 record.",
    "Compare the signed civilian appointment with independently dated earlier work; keep suffix distinctions."),
 9:("Leo Sanders","T-4",ID,X,CONFLICT,(),
    "A substantive name difference remains on the exact-field card. One of three literal leads differs by one digit, without a second independent bridge.",
    "Compare the signed field and early unit rather than assigning the conflicting card's occupation."),
 10:("Robert H Sanders","T-4",ARCHIVE,H,TEMPORAL,("code174",),
    "The complete nonshared field selects one of 18 initialized Army cards. The 1942 civilian category specifies neither construction trade nor employer.",
    "Verify dated posting and find a source naming the construction employer."),
 11:("David E Sanderson","",ARCHIVE,U,ARCHIVE,(),
    "No agreeing service field or dated civilian appointment corroborates this ungraded filing.",
    "Locate a signed application, earlier position and second independent identifying fact."),
 12:("Elizabeth D Sanderson","P-2",ARCHIVE,U,ARCHIVE,(),
    "The P-2 grade and initialized name did not independently link to a period employer or a documented foreign-language appointment.",
    "Consult the P-2 jacket and earlier position history. Do not infer role or profession from grade."),
 13:("Fred M Sanderson","P-6",ARCHIVE,U,ID,(),
    "One literal Army candidate does not match a printed field or corroborate a civilian P-6 appointment.",
    "Locate the original P-6 appointment and documented earlier employment."),
 14:("Kenneth D Sandmire","CAF-3",ARCHIVE,U,ID,(),
    "A literal Army candidate lacks a corresponding index field or independent signed match. Later namesake mentions cannot establish an earlier workplace.",
    "Check the signed CAF-3 appointment, any military chronology, and earlier work records."),
 15:("Nichol M Sandoe Jr.","CAF-5",COMPLETE,H,COMPLETE,("sandoe43","sandoejan","sandoe49"),
    SANDOE,"Check the dated university interruption and signed OSS appointment for an exact transition date."),
 16:("Ralph W Sandoz","BM1C",ARCHIVE,U,ARCHIVE,(),
    "The naval rating is printed, but no independently identified prior vessel, employer or dated naval entry is established.",
    "Find the original ship muster and transfer record with corroborating name and rating."),
 17:("Clemens M Sandresky","T-3",COMPLETE,F,COMPLETE,("obit","glee","berry","code170"),
    SANDRESKY,"Check the named pre-Army workplace and exact Princeton transfer orders. The Army category is not proof of a theater employer."),
 18:("C Sands","",ARCHIVE,U,ARCHIVE,(),
    "The single given initial and blank grade do not tie this filing to the separately indexed lieutenant colonel or to another candidate.",
    "Retrieve the full signed name and distinct OSS or prior employment documentation."),
 19:("Oliver J Sands Jr.","LT COL",ARCHIVE,F,TEMPORAL,("sands-letter","hooiveld","richmond"),
    SANDS,"Obtain the dated Army Reserve appointment and any intervening orders; confirm school dates and earlier civilian work without assigning the older bank biography."),
 20:("John H Sandstrom","T-4",ID,X,CONFLICT,(),
    "The exact nonshared field yields a substantive name difference. The sole initialized literal lead differs by one digit and no second contemporary source selects it.",
    "Check the signed field and early posting; do not attach either candidate's Army occupation without resolving identity."),
 21:("Ole B Sandtory","PVT",ARCHIVE,PR,ID,(),
    SANDTORY,"Obtain the accessible item-level Norwegian sailor record and the signed Army/OSS file. Do not assign the preliminary register hit to a vessel or employer."),
 22:("Arthur A Sandusky","1ST LT",ARCHIVE,U,ID,("sandusky51",),
    "One literal Army lead lacks a verified commission. A later Congressional Record name match does not document a pre-OSS profession or workplace.",
    "Use prewar bar or personnel records only with independent wartime identity evidence."),
 23:("Elizabeth R Sanford","",ARCHIVE,U,ARCHIVE,(),
    "No reviewed dated employment evidence links this initialized, ungraded filing to a candidate. Nearby Sanford names are not identity evidence.",
    "Locate a signed OSS appointment and a separately identifying earlier record."),
 24:("Fillmore H Sanford","LT",COMPLETE,H,COMPLETE,("harvard41","hovland"),
    "Harvard verifies the 1941 psychology doctorate but not a teaching appointment. A later Yale correspondence listing does not date an earlier employer.",
    "Find the original commission and pre-OSS appointment, and distinguish a publication byline from employment."),
}
CARDS={
 3:("name_agrees","240842","760",ENTRY),
 9:("name_conflict","090942","768",ENTRY),
 10:("name_agrees","150842","732",ENTRY),
 17:("middle_disagreement","270641","002",ENTRY),
 20:("name_conflict","030942","684",ENTRY),
 21:("name_conflict","250343","748",ENTRY),
}
LITERALS={3:3,5:1,7:19,8:1,9:3,10:18,13:1,14:1,20:1,22:1}
OCCUPATIONS={3:("code174","Filling-station and parking-lot attendants category"),
             10:("code174","Construction occupations, not elsewhere classified"),
             17:("code170","Actor occupational category")}


def verify(db,archive):
    originals=db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),
       coalesce(notes_raw,''),archive_location FROM source_records
       WHERE source_page=? AND box_number=? ORDER BY 1""",(PAGE,BOX)).fetchall()
    assert originals==[(r,*v[:2],"","230/86/40/01") for r,v in ROWS.items()]
    idx, reviews=plan(db,PAGE,PAGE,True)
    selected={k:v["row"] for k,v in reviews.items() if v["row"] in ROWS}
    assert set(selected.values())==set(CARDS)|{5,7}
    assert {r for k,r in selected.items() if reviews[k]["comparison_basis"]!="exact_eight_digit"}=={5}
    assert not any(reviews[k]["shared_identifier"] for k in selected)
    matches={}
    for card in _verified_scan(archive,idx,ARMY_BULK_SHA256)[0]:
        if r:=selected.get((card.source_record_id,card.person_id)):
            assert r not in matches
            matches[r]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
            if r in {17,21}:
                assert tuple(_tokens(card.army_name))=={
                    17:("SANDRESKY","CLEMENS","H"),21:("SANDTORV","OLE","B")}[r]
    assert matches==CARDS
    probes={str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(last,first,mi,suffix))))),field or "",True)
        for r,last,first,mi,suffix,field in db.execute("""SELECT source_row_number,last_name,first_name,
        middle_name_or_initial,suffix,serial_number_normalized FROM source_records WHERE box_number=?""",(BOX,))}
    names=scan_name_leads_bounded(archive,probes)
    assert {int(r):len(a.leads) for r,a in names.items() if a.leads}==LITERALS
    assert not any(a.saturated for a in names.values())
    assert {r for r in (9,20) if any(a.digit_differences==1 for a in names[str(r)].leads)}=={9,20}


def documents():
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,PAGE,3,BOX),locator="Printed p. 408, rows 3–24; Box 675"),
          dict(army,key=P+"army",locator="Exact-field and bounded literal-name review; service identifiers withheld"),
          dict(tech,key=P+"tech",locator="PDF images 45–46; enlistment date and civilian occupation")]
    for pg,label in ((170,"actors and actresses"),(174,"construction; filling-station and parking-lot attendants")):
        docs.append(dict(code,key=P+f"code{pg}",stable_url=code["stable_url"]+f"#page={pg}",locator=f"PDF image {pg}: {label}"))
    for batch,file,links in (
      ("836","sanchez-sanford",(("sandoe49","dartmouth-sandoe-b836"),("obit","winston-salem-journal-sandresky-b836"))),
      ("837","sanford-santucci",(("harvard41","harvard-doctoral-alumni-b837"),)),
    ):
        old=json.loads((ROOT/f"research/evidence-page408-{file}-review_batch-{batch}_2026-10-16.json").read_text())
        for ref,key in links:
            d,=(d for d in old["sources"] if d["key"]==key)
            docs.append(dict(d,key=P+ref))
    for ref,url,title,creator,publisher,date,locator,quality in (
      ("sandoejan","https://archive.dartmouthalumnimagazine.com/article/1943/1/1/the-undergraduate-chair","The Undergraduate Chair",None,
       "Dartmouth Alumni Magazine","1943-01","Student notice naming Nichol Main Sandoe Jr.",C),
      ("sandoe43","https://archive.dartmouthalumnimagazine.com/article/1943/8/1/washington","Washington","Dartmouth Alumni Magazine",
       "Dartmouth Alumni Magazine","1943-08","Roster lists Sandoe, Nichol M. Jr., Class of 1945, at OSS",C),
      ("glee","https://archive.dartmouthalumnimagazine.com/article/1937/4/1/glee-club-on-tour","Glee Club on Tour",None,
       "Dartmouth Alumni Magazine","1937-04","Contemporary notice identifies Sandresky, Class of 1938, as a tour soloist",C),
      ("berry","https://www.academia.edu/145457749/On_the_Early_Diffusion_of_Schenkerian_Ideas_A_View_from_1930s_Ohio",
       "On the Early Diffusion of Schenkerian Ideas: A View from 1930s Ohio","David Carson Berry","Theoria (author's copy)","2025",
       "Vol. 29, around p. 167; 1938 Harvard enrollment and wartime interruption",C),
      ("sands-letter","https://nara-media.s3.amazonaws.com/presidential-libraries/roosevelt/fdr-fdrmrp/mr0438.pdf#page=2",
       "Signed OSS correspondence to Col. Richard Park Jr.","Office of Strategic Services","Franklin D. Roosevelt Presidential Library",
       "1944-05-31","Map Room file mr0438, PDF image 2; signature and typewritten name and grade",A),
      ("hooiveld","https://smallwarsjournal.com/jrnl/art/oss-influence-early-us-special-forces-forgotten-ones",
       "OSS Influence on Early US Special Forces: the Forgotten Ones","Jelle Hooiveld","Small Wars Journal","2021-05-17",
       "Biographical paragraph and note 3; undated education and earlier Army Reserve service based on unpublished material",C),
      ("richmond","https://richmondmagazine.com/news/richmond-history/by-train-to-the-center-of-the-universe/","By Train to the Center of the Universe",
       None,"Richmond Magazine",None,"Bank and railway account names a same-name man in an earlier generation; not evidence of the indexed officer's career",C),
      ("sandusky51","https://www.congress.gov/82/crecb/1951/07/13/GPO-CRECB-1951-pt6-13.pdf#page=2","Congressional Record, July 13, 1951",
       "United States Congress","Government Printing Office","1951-07-13","Printed p. 8113; postwar public register name match only",A),
      ("hovland","https://ead-pdfs.library.yale.edu/3652.pdf#page=6","Guide to the Carl Iver Hovland Papers","Yale University Library",
       "Manuscripts and Archives, Yale University Library",None,"PDF image 6, Sanford correspondence entry; not an employment record",B),
    ):
        docs.append(source(P+ref,url,title,creator,publisher,date,locator,quality))
    return docs


def roles(r):
    if r in OCCUPATIONS:
        ref,occupation=OCCUPATIONS[r]
        date=historical_entry_date(CARDS[r][1])
        time=EARLY if r==17 else OPEN
        extra=("obit",) if r==17 else ()
        entries=[
          result("army","U.S. Army","Army intake; first posting not dated","military_assignment","high",A,
            "Army card date, not the date of a posting or OSS accession",time,
            f"The attributable Army card dates intake to {date}.","The card does not date a specific posting or transfer.",
            ("army","tech"),extra,start=date),
          result(None,None,occupation,"unknown","medium",A,"Civilian category as recorded at Army intake",time,
            f"The Army card records the civilian category: {occupation}.",
            "A civilian code is not a named employer, specific workplace or evidence of an OSS posting.",("army",ref),extra),
        ]
        if r==17:
            entries.extend([
              result("dartmouth","Dartmouth College","Undergraduate music student","student","high",C,
                "Class of 1938; confirmed present in 1937",EARLY,
                "The 1937 alumni notice lists Sandresky in the Class of 1938, and his obituary records the 1938 music degree.",
                "Attendance and a degree do not make Dartmouth an employer.",("glee","obit"),end="1938",
                location=("Hanover","New Hampshire","United States")),
              result("glee-org","Dartmouth College Glee Club","Piano soloist on the 1937 tour","professional_affiliation","high",C,
                "Announced for the spring 1937 tour",EARLY,
                "A contemporary announcement schedules Sandresky as a piano soloist on the college glee club's spring tour.",
                "This was announced as a student activity; the source does not establish paid work or verify each performance.",
                ("glee",),start="1937",end="1937",location=("Hanover","New Hampshire","United States")),
            ])
        return entries
    if r==19:
        return [
          result("reserve","Field Artillery, U.S. Army Reserve","Field Artillery Reserve service","military_assignment","medium",C,
           "Earlier service reported, without dates",EARLY,
           "Hooiveld reports that Sands initially served in Field Artillery in the U.S. Army Reserve.",
           "The published account describes earlier reserve service, not activation, a particular battery, or a direct transfer to OSS.",
           ("hooiveld",),("sands-letter",)),
          *[
            result(key,name,"Student (reported)","student","medium",C,"Attendance dates not reported",OPEN,
                f"Hooiveld lists {name} in Sands's educational background.",
                "The account does not specify dates, a degree or paid employment.",("hooiveld",),("sands-letter",))
            for key,name in (("princeton","Princeton University"),("harvard","Harvard University"))
          ],
        ]
    return []


def identity(key,pid,notes,refs,grade,visibility,quality=A):
    return dict(key=key,person_id=pid,claim_type="identity",claim_text=notes,evidence_paraphrase=notes,
          identity_match_assessment=notes,match_notes=notes,
          temporal_assessment="Identity evidence is not an OSS accession or civilian employment date.",
          source_quality=quality,claim_confidence=grade,publication_status=visibility,
          sources=[dict(source_key=P+x) for x in ("index",*refs)])


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    orgs=[existing_org(db,P+k,oid) for k,oid in (
        ("army",ARMY_ID),("reserve","22e40bd6-d828-55e5-a17b-ea489758709a"),
        ("princeton","ad6bb38c-850a-50e4-b092-d33163c93875"),("harvard","45ddf347-21c6-59f5-a8ae-517418adf941"),
        ("dartmouth","876621b2-b018-55a7-800e-242fe98b2deb"))]
    orgs.append(dict(key=P+"glee-org",canonical_name="Dartmouth College Glee Club",historical_name="Dartmouth College Glee Club",
        organization_type="student musical ensemble",sector="arts_and_culture",city="Hanover",state_or_region="New Hampshire",
        country="United States",parent_organization_id="876621b2-b018-55a7-800e-242fe98b2deb",
        normalization_notes="Student ensemble, not the parent college's payroll."))
    variants={15:["Nichol Main Sandoe Jr."],17:["Clemens H Sandresky","Clemens Harold Sandresky"],19:["Oliver Jackson Sands Jr."]}
    cases={r:(name,BOX,old,5,who,status,variants.get(r),match,f"Box 675: {follow}",("army",*refs),roles(r))
        for r,(name,_,old,who,status,refs,match,follow) in ROWS.items()}
    b=assemble(db,started,completed,documents(),orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE,access_date=DATE)
    ids={}
    for attempt,(r,row) in zip(b["research_attempts"],ROWS.items(),strict=True):
        ids[r]=attempt["person_id"]
        attempt.update(query_variant_type="box675_documentary_review",
            query_text=f"{row[0]}: printed p. 408 and Army probes as applicable; documentary checks "+", ".join(row[5]),
            candidate_sources_rejected=int(row[4] in (ID,CONFLICT) or r==19),rejection_reasons=row[6])
    for row,key,refs,confidence,visibility in (
      (9,P+"conflict-leo",("army",),"conflicting","conflicting"),
      (15,"identity-nichol-sandoe-b836",("sandoe43","sandoe49"),"high","published"),
      (17,"identity-clemens-sandresky-b836",("army","obit","glee"),"confirmed","published"),
      (19,P+"identity-sands",("sands-letter",),"confirmed","published"),
      (20,P+"conflict-sandstrom",("army",),"conflicting","conflicting"),
      (21,"identity-ole-sandtory-b836",("army",),"medium","publish_qualified"),
    ):
        b["claims"].append(identity(key,ids[row],ROWS[row][6],refs,confidence,visibility,C if row==15 else A))
    for u in b["person_updates"]:
        if u["person_id"] in {ids[r] for r in (9,19,20,21)}:
            u["archival_review_priority"]="critical"
    revise(db,b,"nichol-sandoe-dartmouth-student-b836","nichol-sandoe-dartmouth-claim-b836","dartmouth",SANDOE,
        "Sandoe interrupted his Dartmouth studies to serve in OSS; a contemporary college list already places him at OSS by its August 1943 publication.",
        "Dartmouth student status explicitly preceded OSS. Publication and return dates do not fix the exact withdrawal or appointment date.",
        ("sandoe49","sandoe43"),("sandoejan",),prefix=P,date_precision="Student status before OSS; listed in OSS by August 1943")
    revise(db,b,"clemens-sandresky-harvard-student-b836","clemens-sandresky-harvard-claim-b836","harvard",SANDRESKY,
        "Sandresky studied music at Harvard beginning in fall 1938, before his 1941 Army intake.",
        "His pre-Army studies are separate from the graduate degree awarded in 1952. No Harvard employment is documented.",
        ("berry","obit"),("army",),prefix=P,start_date="1938",end_date="1941",identity_confidence=F,
        date_precision="Fall 1938 to the 1941 military interruption, at year precision")
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
