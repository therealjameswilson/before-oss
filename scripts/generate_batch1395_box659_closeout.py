"""Replay the two-page Box 659 review without persisting protected Army fields."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, B, EARLY, ENTRY, OCC, OPEN

DATE, BOX, P = "2026-12-05", 659, "b1395-box659-"
OUT = ROOT / f"research/evidence-box659-closeout_batch-1395_{DATE}.json"
REVIEWER = "Before OSS: Box 659 documentary review"
U, F, H, ID, X = "unresolved", "confirmed", "high_confidence", "needs_identity_review", "conflicting_sources"
DONE, VERIFIED = "completed", "verified_employer_found"
ROSA, ALBERT, CORNELIA, GEORGE, HOWARD, KRISANTHE, ROBERT, TELPHI, LOUIS = (
    (399, r) for r in (31, 33, 35, 36, 37, 39, 41, 42, 45)
)
ROSENAU, BENJAMIN, IRWIN = ((400, r) for r in (2, 4, 7))
CARDS = {
    ALBERT: ("190942", "949", "ROSE ALBERT", 174, "Transportation occupations, not elsewhere classified"),
    GEORGE: ("030342", "101", "ROSE GEORGE F", 171, "Bookkeepers and cashiers, except bank cashiers"),
    HOWARD: ("030343", "999", "ROSE HOWARD A", None, None),
}
NO_CARD = {ROSA, ROBERT, BENJAMIN}
ROSENAU_MATCH = (
    "The initialized name, compatible enlisted status and independent USC and Princeton accounts of wartime "
    "OSS service support the index match. Although no comparable protected field is printed, the one fully "
    "matching Army name entry agrees with USC on birth year, Pennsylvania nativity and student status at intake; "
    "a different-middle-initial Army card does not match. The May date follows the first Wisconsin year described by USC."
)
ROWS = {
    ROSA: ("Robert V Rosa","T-4",ARCHIVE,2,U,ID,
           "The exact printed field did not retrieve an Army card. The initialized-name card differs in all eight digits and is not joined to this filing.",
           "Check the signed personnel jacket and the original Army field.",("army",)),
    (399,32): ("Francesco Rosapepe","",ARCHIVE,2,U,ARCHIVE,
               "No matching Army entry or independently dated civilian appointment was identified. An Italian archival discovery route does not by itself establish nationality or employment.",
               "Check the original signed name, Italian-language appointment records and any documented aliases.",("army",)),
    ALBERT: ("Albert Rose","PVT",ARCHIVE,3,F,TEMPORAL,
             "The exact unshared printed field and name agree on a September 1942 Army card with a broad transportation category.",
             "Find the named civilian workplace, Army unit and OSS effective date.",("army","code174")),
    (399,34): ("Alma E Rose","CAF-4",ARCHIVE,2,U,ARCHIVE,
               "Exact initialized-name and archival employment searches did not establish a dated workplace for the CAF-4 filer.",
               "Request the appointment record and signed earlier employment history.",()),
    CORNELIA: ("Cornelia B Rose","P-3",ARCHIVE,2,U,ID,
               "The Arlington Historical Society describes Cornelia B. Rose Jr. as a county research assistant but gives no tenure start. The index does not print Jr., and no direct OSS linkage was found.",
               "Check the signed P-3 appointment and date the county tenure before attributing any civilian workplace.",("arlington",)),
    GEORGE: ("George F Rose","1/SGT",ARCHIVE,2,F,OCC,
             "The exact unshared printed field and full initialized name agree on the March 1942 Army entry and civilian bookkeeping or cashier category.",
             "Find the named workplace and the unit or assignment preceding OSS.",("army","code171")),
    HOWARD: ("Howard A Rose","PVT",ARCHIVE,2,F,TEMPORAL,
             "The exact unshared field and initialized name agree on a March 1943 Army entry. Its civilian code does not support a particular occupation.",
             "Find the dated transfer and any pre-service employer in his signed history.",("army",)),
    (399,38): ("James F Rose","2D LT",ARCHIVE,2,U,ID,
               "Eight Army enlisted cards have the same initialized name but the six-digit officer field is not comparable. No independent commission links one to this filer.",
               "Request commissioning and officer assignment records; do not pad the printed officer field.",("army",)),
    KRISANTHE: ("Krisanthe Rose","CAF-5",DONE,2,F,DONE,
                "The previously reviewed Goodfellow interview transcript identifies Rose’s Detroit Ordnance government work as her predecessor. The full scan did not reopen this session; no new civilian employment is attributed.",
                "Retrieve the original intake transcript and request the signed civilian history if needed.",("hoover-collection",)),
    (399,40): ("Mario Rose","",ARCHIVE,2,U,ID,
               "One Army card shares the literal name. The OSS row has no comparable field or rank and no independent biographical bridge was verified.",
               "Establish a signed identity or deployment independently of the name-only hit.",("army",)),
    ROBERT: ("Robert R Rose Jr.","PFC",ARCHIVE,2,U,ID,
             "No exact protected-field result or exact suffixed Army name result. Unsuffixed alternatives differ in their protected fields; Jr. is not discarded to pick one.",
             "Check the original signed suffix and service history.",("army",)),
    TELPHI: ("Telphi Rose","",VERIFIED,2,H,VERIFIED,
             "The previously reviewed Goodfellow transcript identifies the Gotham Hotel as her prior workplace under the Telpi spelling. The full scan did not reopen this session; no precise title or payroll dates are added.",
             "Seek the signed interview or dated hotel payroll and confirm the spelling variant.",("hoover-collection",)),
    (399,43): ("Robert S Roseberry","",ARCHIVE,2,U,ARCHIVE,
               "The exact initialized name was not found in the Army intake comparison; accessible namesakes did not establish an OSS connection or dated work.",
               "Check the original jacket for branch, signed name and employment history.",("army",)),
    (399,44): ("Fred E Rosell Jr.","MAJ",ARCHIVE,2,U,ARCHIVE,
               "Neither the suffixed nor unsuffixed initialized name was found in this Army intake comparison. The short officer field is not treated as an enlisted number.",
               "Check officer orders and the signed personnel application.",("army",)),
    LOUIS: ("Louis F Rosemire","CPL",ARCHIVE,2,U,ID,
            "A single Army card has the distinctive initialized name, but there is no comparable printed field or independent unit, service or birth corroboration.",
            "Cross-check the March 1941 Army lead against the signed personnel jacket; do not attribute its role category yet.",("army",)),
    (399,46): ("David V Rosen","LT COL",ARCHIVE,2,U,ARCHIVE,
               "No exact initialized-name Army intake hit or independently verified lieutenant-colonel assignment led to a dated pre-OSS role.",
               "Use officer and transfer orders, not padded comparisons against the six-digit OSS field.",("army",)),
    (400,1): ("Ronald E Rosen","",ARCHIVE,3,U,ARCHIVE,
              "No Army entry with the exact initialized name was found and accessible results did not establish earlier civilian work for this filer.",
              "Identify the branch, signed name and earlier employer through the jacket.",("army",)),
    ROSENAU: ("James N Rosenau","T-5",DONE,3,H,TEMPORAL,ROSENAU_MATCH,
              "Locate transfer orders for his last Army unit and first OSS effective date. Wisconsin enrollment was not employment.",
              ("usc","princeton","army","code157","code304")),
    (400,3): ("Joseph H Rosenbaum","Capt",ARCHIVE,3,U,ID,
              "A single exact-name Army enlisted intake hit does not resolve this officer row. No independent commission or other matching identity anchor was inspected.",
              "Compare captain’s commissioning, transfer and signed personnel records before using the intake card.",("army",)),
    BENJAMIN: ("Benjamin Rosenberg","T-5",ARCHIVE,4,U,ID,
               "The exact field missed; eleven name-only Army candidates were found and none agrees sufficiently on the printed field.",
               "Use the signed identity, document variants and two independent corroborating identifiers.",("army",)),
    (400,5): ("Clarence R Rosenberg","CAF-2",ARCHIVE,3,U,ARCHIVE,
              "The initialized name and civilian grade do not identify any of the accessible employment leads as this filer.",
              "Request CAF-2 appointment documentation and dated work history.",()),
    (400,6): ("Elsif Rosenberg","SP-8",ARCHIVE,3,U,ARCHIVE,
              "The unusual spelling was preserved and no exact Army or independently verified civilian work record linked to it was found.",
              "Confirm the signed given-name spelling and earlier civilian work without changing the printed text.",("army",)),
    IRWIN: ("Irwin M Rosenberg","T-5",ARCHIVE,4,"conflicting",X,
            "The exact unshared printed field leads to a differently named August 1942 Army record. The literal Irwin M. Rosenberg Army card differs by six digits. Neither is accepted as this filing’s work history.",
            "Check the jacket and original Army cards for transcription or filing error; do not amend the printed field.",("army",)),
}


def verify(db, archive):
    printed = db.execute("""SELECT source_page,source_row_number,display_name,
       coalesce(rank_raw,''),coalesce(notes_raw,''),archive_location
       FROM source_records WHERE box_number=? ORDER BY 1,2""", (BOX,)).fetchall()
    assert printed == [(*k,*case[:2],"","230/86/39/06") for k,case in ROWS.items()]
    index, view = plan(db,399,400,True)
    eligible = {k:v for k,v in view.items() if (v["page"],v["row"]) in ROWS}
    assert {(v["page"],v["row"]) for v in eligible.values()} == set(CARDS) | NO_CARD | {IRWIN}
    assert all(not v["shared_identifier"] and v["comparison_basis"]=="exact_eight_digit" for v in eligible.values())
    matches = {}
    for c in _verified_scan(archive,index,ARMY_BULK_SHA256)[0]:
        v = eligible.get((c.source_record_id,c.person_id))
        if v:
            k = v["page"],v["row"]
            assert k not in matches
            matches[k] = c.alignment,c.entry_date_code,c.occupation_code,c.army_name,c.card_layout
    assert matches == ({k:("name_agrees",*v[:3],ENTRY) for k,v in CARDS.items()}
                       | {IRWIN:("name_conflict","290842","525","MORRISON GILLIES",ENTRY)})
    probes = {
        "rosenau": NameProbe(("ROSENAU","JAMES"),require_all_tokens=False),
        "james": NameProbe(("ROSE","JAMES","F")),
        "mario": NameProbe(("ROSE","MARIO"),require_all_tokens=False),
        "louis": NameProbe(("ROSEMIRE","LOUIS","F")),
        "joseph": NameProbe(("ROSENBAUM","JOSEPH","H")),
        "irwin": NameProbe(("ROSENBERG","IRWIN","M"), printed_field(db,IRWIN)),
        "benjamin": NameProbe(("ROSENBERG","BENJAMIN"), printed_field(db,BENJAMIN)),
    }
    found = scan_name_leads(archive,probes)
    counts = {k:len(v) for k,v in found.items()}
    assert counts == dict(rosenau=2,james=8,mario=1,louis=1,joseph=1,irwin=1,benjamin=11), counts
    rose = next(v for v in found["rosenau"] if v.name=="ROSENAU JAMES N")
    assert (rose.entry_code,rose.card_layout,rose.nativity_code,rose.birth_year_code,rose.occupation_code) == ("250543",ENTRY,"32","24","992")
    assert found["irwin"][0].digit_differences == 6


def printed_field(db,k):
    return db.execute("""SELECT coalesce(serial_number_normalized,'') FROM source_records
                          WHERE source_page=? AND source_row_number=?""",k).fetchone()[0]


def documents():
    idx,army,tech,code = official()
    docs = [dict(index_doc(idx,P,page,row,BOX),key=P+f"index{page}",locator=f"Printed p. {page}, rows {span}; Box 659")
            for page,row,span in ((399,31,"31–46"),(400,1,"1–7"))]
    docs += [dict(army,key=P+"army",locator="Reviewed exact-field and bounded name comparisons; protected fields withheld"),
             dict(tech,key=P+"tech",locator="Physical images 45–46; Army entry date and civilian occupation fields")]
    for i, locator in ((157,"Code No. 70; 32 is Pennsylvania"),(171,"101; clerical occupation category"),
                       (174,"949; transportation occupation category"),(304,"992; students")):
        docs.append(dict(code,key=P+f"code{i}",stable_url=code["stable_url"]+f"#page={i}",
                         locator=f"Physical image {i}; {locator}"))
    for key,url,title,author,repo,date,locator in (
        ("usc","https://dornsife.usc.edu/news/stories/in-memoriam-james-rosenau-86/","In Memoriam: James Rosenau, 86","Pamela J. Johnson","USC Dornsife","2011-09-27","Biographical paragraphs: birth cohort, Lincoln School, University of Wisconsin, Army draft and later OSS service"),
        ("princeton","https://paw.princeton.edu/memorial/james-n-rosenau-57","James N. Rosenau *57",None,"Princeton Alumni Weekly","2012-05-16","Memorial paragraph on wartime OSS service; corroboration, not a separate Army entry date"),
        ("arlington","https://arlhist.org/cornelia-b-rose-jr/","Cornelia B. Rose Jr.",None,"Arlington Historical Society",None,"Paragraph about the county manager’s research assistant; timing and linkage to index unverified"),
        ("hoover-collection","https://digitalcollections.hoover.org/objects/65227/millard-preston-goodfellow-papers","Millard Preston Goodfellow papers",None,"Hoover Institution Library & Archives",None,"Collection pointer only; original Cairo transcript citations remain in Batch 819"),
    ):
        docs.append(source(P+key,url,title,author,repo,date,locator,B))
    return docs


def roles(k):
    if k==ROSENAU:
        return [result("lincoln","Lincoln School of Teachers’ College, Columbia University","Pupil; graduated from high school",
                       "student","high",B,"Entered fourth grade in 1933; graduated in 1942",EARLY,
                       "USC’s biography identifies the Lincoln School as Rosenau’s school from 1933 to his 1942 graduation.",
                       "This is earlier school attendance, not employment or a college appointment.",
                       ("usc",),("princeton",),start="1933",end="1942")]
    if k not in CARDS:
        return []
    entry,code,_,page,label = CARDS[k]
    date = historical_entry_date(entry)
    grade,basis = ("high",EARLY) if k==GEORGE else ("medium",OPEN)
    values = [result("army","U.S. Army","Army entry (unit unknown)","military_assignment",grade,A,
                     "Army intake date",basis,f"The matching Army card records entry on {date}.",
                     "The Army record does not give a unit or the sequence and exact interval to the OSS appointment.",
                     ("army","tech"),start=date)]
    if label:
        values.append(result(None,None,label,"unknown",grade,A,"Civilian category at Army intake",basis,
                             f"The matching Army intake record uses civilian category {code}: {label}.",
                             "An intake occupation group is not a named employer, exact job title or evidence of hire dates.",
                             ("army",f"code{page}")))
    return values


def revise_rosenau(db,b,pid,organizations):
    """Revise the earlier claim under its original stable ID, not a new duplicate."""
    key = "james-rosenau-army-b820"
    stmt = db.execute("SELECT * FROM affiliations WHERE affiliation_id=?",(_stable_id("affiliation",key),))
    row = dict(zip((c[0] for c in stmt.description),stmt.fetchone(),strict=True))
    assert row["person_id"]==pid and row["immediate_pre_oss"]
    org = existing_org(db,P+"rosenau-army",row.pop("organization_id"))
    if org.get("organization_id")==organizations[0].get("organization_id"):
        org = organizations[0]
    else:
        organizations.append(org)
    for col in ("affiliation_id","created_at","updated_at"):
        row.pop(col)
    timing = ("The institutional biography places Army draft after the first Wisconsin year and before OSS deployment. "
              "The matched card dates Army entry, not his last Army posting or the effective date of the OSS transfer.")
    statement = "James N. Rosenau entered the U.S. Army on May 25, 1943, before his later wartime OSS service."
    b["affiliations"].append(dict(row,key=key,organization_key=org["key"],role_title="Army draftee (prior unit not identified)",
        occupation="military service",start_date="1943-05-25",country="United States",date_precision="Exact Army entry date",
        immediate_pre_oss=False,pre_oss_temporal_basis="strongly_date_bounded",source_quality=A,research_notes=timing))
    b["claims"].append(dict(key="james-rosenau-army-claim-b820",person_id=pid,affiliation_key=key,
        claim_type="other_pre_oss_affiliation",claim_text=statement,evidence_paraphrase=statement,
        identity_match_assessment=ROSENAU_MATCH,temporal_assessment=timing,match_notes=ROSENAU_MATCH,
        source_quality=A,claim_confidence="high",publication_status="published",
        sources=[dict(source_key=P+s) for s in ("army","usc","princeton","code157","code304")]))


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    docs = documents()
    organizations = [
        existing_org(db,P+"army",ARMY_ID),
        dict(key=P+"lincoln",canonical_name="Lincoln School (Teachers College, Columbia University)",
             historical_name="Lincoln School",organization_type="school",sector="academia_and_research",
             city="New York",state_or_region="New York",country="United States",
             normalization_notes="Historic Teachers College school attended by Rosenau, not a university job or matriculation."),
    ]
    bundle,ids = None,{}
    for page in (399,400):
        cases = {}
        for k,(name,_,old,n,identity,status,match,follow,refs) in ROWS.items():
            if k[0]==page:
                cases[k[1]] = name,BOX,old,n,identity,status,None,match,f"Box 659: {follow}",refs,roles(k)
        b = assemble(db,started,completed,docs,organizations,cases,prefix=P,reviewer=REVIEWER,page=page,access_date=DATE)
        for a in b["research_attempts"]:
            row = int(a["key"].rsplit("-",1)[1])
            ids[page,row] = a["person_id"]
            a.update(key=f"{P}attempt-{page}-{row}",query_variant_type="box659_documentary_review",
                     query_text=f"{cases[row][0]}: exact and variant names; OSS, wartime records and earlier work; "
                                + ("; ".join(cases[row][9]) or "prior leads and institutional employment search"),
                     rejection_reasons=cases[row][7],
                     candidate_sources_rejected=int((page,row) in {ROSA,CORNELIA,(399,38),(399,40),ROBERT,LOUIS,(400,3),BENJAMIN,IRWIN}))
        if bundle is None:
            bundle = b
        else:
            for key in ("affiliations","claims","person_updates","research_attempts"):
                bundle[key].extend(b[key])
    revise_rosenau(db,bundle,ids[ROSENAU],organizations)
    for page,row in (CORNELIA,LOUIS,IRWIN):
        k = page,row
        match,follow,refs = ROWS[k][6:]
        conflict = k==IRWIN
        bundle["claims"].append(dict(key=f"{P}candidate-{page}-{row}",person_id=ids[k],
            claim_type="identity",claim_text=match,evidence_paraphrase=match,
            identity_match_assessment=match,temporal_assessment="No pre-OSS affiliation can be attributed.",
            match_notes=follow,source_quality=B if k==CORNELIA else A,
            claim_confidence="conflicting" if conflict else "low",
            publication_status="conflicting" if conflict else "withheld_low_confidence",
            sources=[dict(source_key=P+f"index{page}",locator_override=f"Printed p. {page}, row {row}")]
                    +[dict(source_key=P+s) for s in refs]))
    return bundle


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
