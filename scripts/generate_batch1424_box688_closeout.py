"""Recheck the Box 688 originals and distinguish 1941 employment from Army intake."""

import argparse
from contextlib import closing
from datetime import datetime
from itertools import islice
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES

DATE, BOX, PAGE, P = "2026-12-06", 688, 415, "b1424-box688-"
OUT = ROOT / f"research/evidence-box688-closeout_batch-1424_{DATE}.json"
H, U, PR, CONF = "high_confidence", "unresolved", "probable", "confirmed"
ID, DONE, EARLIER = "needs_identity_review", "completed", "documented_prewar_employer_found"
SCHUBEL = ("The index and the dated Army card agree on the complete initialized name and nonshared protected field. "
           "The card's Union County residence matches the Cranford community in the 1941 notice, and the uncommon full "
           "name is the only bounded literal Army match. The newspaper separately identifies his safety-engineering job. "
           "The civilian occupation code on the later card is not used to identify that job.")
SCHRIEVER = ("The CIA History Staff account connects the initialized name and indexed captain to his 1933 University of Missouri "
             "degree, February 1942 Army entry, Aleutian service, Officer Candidate School and subsequent OSS duty.")
SCHRYVER = ("The university obituary connects the unusual complete name to a 1934 degree and wartime civilian-economist service, "
            "compatible with the indexed grade. Pittsburgh's conference history dates Putnam to the 1950s. "
            "Neither the institutional obituary nor the correspondence indexes dates a publishing job before OSS.")

# Indexed name, verbatim rank, previous outcome and attempts, identity, outcome, consulted citations, decision, next question.
ROWS = {
    7:("George A Schriever","CAPT",DONE,2,CONF,DONE,("cia",),SCHRIEVER,
        "Find dated civilian employment between the 1933 degree and February 1942 entry and retain the separately documented school-to-OSS sequence."),
    8:("Beryl H Schroeder","CAF-5",ARCHIVE,2,U,ARCHIVE,(),
        "No signed civilian position or independent bridge from the initialized name and printed CAF-5 grade to a specific workplace.",
        "Find the dated civil-service appointment, prior department or earlier application."),
    9:("Louis W Schroeder","",ARCHIVE,2,U,ID,(),
        "Three literal Army leads remain unbridged to the unranked filing. Their respective dates and occupations cannot be assigned.",
        "Find a signed wartime appointment and a second independent identity discriminator."),
    10:("Gustave A Schroer","T-3",ARCHIVE,2,U,ARCHIVE,(),
        "The complete field and the literal Army comparison miss. A different Schroer spelling does not name a posting.",
        "Verify the signed field, first posting and earlier employment statement."),
    11:("Clarice C Schrott","CAF-4",ARCHIVE,2,U,ARCHIVE,(),
        "No independent record joins this exact civilian name and grade to a wartime civil-service appointment or earlier office.",
        "Find the signed appointment and dated employment statement without relying on underspecified namesakes."),
    12:("Willy Schrott","",ARCHIVE,2,U,ARCHIVE,(),
        "German-language and English leads did not link the bare-name filing to a specific wartime person. No nationality or expansion to Wilhelm is established.",
        "Look for a signed name or transliteration, employing office and chronology."),
    13:("Richard E Schrunk","1ST ST",ARCHIVE,2,U,ARCHIVE,(),
        "The unfamiliar grade is preserved as printed. A nearby spelling or a plausible expansion is not a branch or identity bridge.",
        "Check the signed grade, unit and earliest civilian or military entry."),
    14:("Elliott W Schryver","P -5",ARCHIVE,2,H,ARCHIVE,("uchicago","pitt","columbia","indiana"),SCHRYVER,
        "Look for a signed wartime federal appointment and dated publishing records before the first OSS assignment."),
    15:("Robert H Schubel","CPL",ARCHIVE,2,H,EARLIER,("cranford","counties","smithsonian"),SCHUBEL,
        "Identify the insurer's full legal name, check whether the job continued to Army entry and date the first military posting and OSS assignment."),
    16:("Adella H Schubert","CAF-4",ARCHIVE,2,U,ARCHIVE,(),
        "The CAF-4 filing cannot be linked to an independent agency or earlier employer from its initialized name.",
        "Inspect the first and previous appointments in the personnel file."),
    17:("Arthur J Schubert","T 5",ARCHIVE,4,H,TEMPORAL,(),
        "Only the nonshared complete field selects the September 1942 reserve entry. The other literal card and the Rochester directory name are not linked.",
        "Find activation orders, first duty and the named office behind the broad clerks category."),
    18:("Evelyn V Schubert","CAF-7",ARCHIVE,2,U,ARCHIVE,(),
        "The unnumbered CAF-7 filing has no independently matched civilian department or dated earlier employer.",
        "Check the signed agency transfer and dated preceding employment."),
    19:("Richard L Schubert","1ST LT",ARCHIVE,2,U,ID,(),
        "A same-name Army card does not have a protected index bridge or independently documented commission and OSS link.",
        "Check the original commission and assignment records, keeping unmatched Army entry evidence separate."),
    20:("Edward C Schuberth","2ND LT",ARCHIVE,2,U,ARCHIVE,(),
        "No signed commission or bounded literal card joins an external chronology to the indexed second lieutenant.",
        "Locate the signed full name, branch and first duty; preserve the final h."),
    21:("Kenneth D Schuckers","PVT",ARCHIVE,2,PR,ID,("separate-index",),
        "The Army card agrees with the Box 688 spelling, but the protected field is shared with Kenneth D. Shuckers, Box 708. This is a lead, not a resolved duplicate.",
        "Compare the signed filings in both boxes before attributing the Army date, job group or an earlier employer."),
    22:("Helen J Schudlik","CAF-5",ARCHIVE,2,U,ARCHIVE,(),
        "The distinctive surname and civilian grade did not establish a prior workplace or an independent wartime appointment.",
        "Seek a signed appointment and any earlier employer under the indexed name or a documented variant."),
    23:("Gloria M Schuette","CAF-4",ARCHIVE,2,U,ID,(),
        "Same-name references lack a common service or agency discriminator. Later biographical listings identify neither this filing nor an earlier workplace.",
        "Verify the signed full name and civilian appointment before selecting a candidate."),
    24:("Ann M Schuetz","CAF-3",ARCHIVE,2,U,ARCHIVE,(),
        "The initialized name and CAF-3 grade do not tie any candidate to a wartime agency or earlier employer.",
        "Inspect the signed appointment, earlier work and any verified name variant."),
    25:("John G Schuetz","T 4",ARCHIVE,2,H,TEMPORAL,(),
        "The exact nonshared Army field and the only literal hit match the September 1942 reserve entry and general office clerks category.",
        "Find activation, first duty and a named civilian office; an Army Reserve entry is not an active assignment."),
}
CARDS = {15:("210644","294",ENTRY),17:("170942","118",RES),21:("310744","316",ENTRY),25:("210942","105",RES)}
LITERAL = {9:3,15:1,17:2,19:1,21:1,25:1}
CLERKS = {17:"General industry clerks",25:"Clerks, general office"}


def verify(db, archive):
    printed=db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),
         coalesce(notes_raw,''),archive_location FROM source_records
         WHERE box_number=? AND source_page=? ORDER BY 1""",(BOX,PAGE)).fetchall()
    assert db.execute("SELECT COUNT(*) FROM source_records WHERE box_number=?",(BOX,)).fetchone()==(len(ROWS),)
    assert printed==[(r,*v[:2],"","230/86/40/03") for r,v in ROWS.items()]
    ids, review=plan(db,PAGE,PAGE,True)
    rows={k:v["row"] for k,v in review.items() if v["row"] in ROWS}
    assert set(rows.values())=={7,10,*CARDS}
    for k,r in rows.items():
        assert review[k]["shared_identifier"]==(r==21)
        assert review[k]["comparison_basis"]==("seven_digit_zero_padded_lead" if r==7 else "exact_eight_digit")
    found={}
    for c in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        r=rows.get((c.source_record_id,c.person_id))
        if r is None:
            continue
        assert c.alignment=="name_agrees" and r not in found
        found[r]=(c.entry_date_code,c.occupation_code,c.card_layout)
        if r==15:
            # Recheck the official residence fields (not an address), only in memory.
            with ZipFile(archive) as z:
                with z.open(next(n for n in z.namelist() if n.upper().endswith("ASNEF.FIN.DAT"))) as f:
                    card=next(islice(f,c.ordinal-1,c.ordinal))
            assert card[32:37]==b"22039"
    assert found==CARDS
    shared=db.execute("""SELECT r.source_page,r.source_row_number,r.display_name,r.box_number,l.person_id
         FROM source_records r JOIN person_source_links l USING(source_record_id)
         WHERE r.serial_number_normalized=(SELECT serial_number_normalized FROM source_records WHERE source_page=415 AND source_row_number=21)
         ORDER BY 1,2""").fetchall()
    assert [v[:4] for v in shared]==[(415,21,"Kenneth D Schuckers",688),(426,15,"Kenneth D Shuckers",708)]
    assert len({v[4] for v in shared})==2
    raw=db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,suffix,
         coalesce(serial_number_normalized,'') FROM source_records WHERE box_number=? ORDER BY 1""",(BOX,)).fetchall()
    hits={}
    for offset in (0,10):
        group={str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
               for r,s,f,m,x,v in raw[offset:offset+10]}
        hits.update(scan_name_leads_bounded(archive,group))
    assert not any(v.saturated for v in hits.values())
    assert {int(k):len(v.leads) for k,v in hits.items() if v.leads}==LITERAL


def bibliography():
    idx,army,tech,code=official()
    prior=json.loads((ROOT/"research/evidence-page415-schreiber-schuette-review_batch-850_2026-10-16.json").read_text(encoding="utf-8"))
    old={d["key"]:d for d in prior["sources"]}
    return [
        dict(index_doc(idx,P,PAGE,7,BOX),locator="Printed p. 415, rows 7–25; Box 688 at 230/86/40/03"),
        dict(index_doc(idx,P,426,15,708),key=P+"separate-index",locator="Printed p. 426, row 15; separate Shuckers filing"),
        dict(army,key=P+"army",locator="Reviewed row-specific Army enlistment/reserve records and bounded literal comparisons; protected fields withheld"),
        dict(tech,key=P+"tech",locator="PDF images 44–46, Army card date, layout and residence fields"),
        dict(code,key=P+"counties",stable_url=code["stable_url"]+"#page=40",
             locator="PDF image 40, TM 12-310, state and county code, New Jersey, Union County"),
        dict(code,key=P+"code171",stable_url=code["stable_url"]+"#page=171",
             locator="PDF image 171, general industry clerks and general office clerks"),
        dict(old["cia-ruffner-schriever-b850"],key=P+"cia",
             stable_url=old["cia-ruffner-schriever-b850"]["stable_url"]+"#page=23"),
        dict(old["uchicago-schryver-b850"],key=P+"uchicago"),
        source(P+"pitt","https://www.english.pitt.edu/history-department/1950s/1950s-overview",
               "1950s Overview: Western Pennsylvania Conference for Writers",None,"University of Pittsburgh Department of English",None,
               "1950s panelists; Elliott Schryver listed as an editor at G. P. Putnam",B),
        source(P+"columbia","https://www.columbia.edu/cu/libraries/inside/projects/findingaids/scans/pdfs/ldpd_rbml_4079685.pdf#page=182",
               "Curtis Brown Ltd. Records: Finding Aid",None,"Columbia University Libraries",None,
               "Finding aid, PDF image 182, Box 1008, Schryver entry; item list not employment chronology",B),
        source(P+"indiana","https://archives.iu.edu/html/InU-Li-VAB8925.html",
               "Untermeyer mss. III, 1917–1977",None,"Indiana University, Lilly Library",None,
               "Indexed correspondents, item 82; presence in the collection does not date a first publishing job",B),
        source(P+"cranford","https://www.digifind-it.com/cranford/data/newspapers/citizen-and-chronicle/1941/1941-05-22.pdf#page=4",
               "Cranford Citizen and Chronicle, May 22, 1941: Local Weddings",None,"Cranford Citizen and Chronicle","1941-05-22",
               "Printed p. 6 (PDF image 4), Local Weddings notice, continuing below the Cranford Trust Company advertisement",C),
        source(P+"smithsonian","https://americanhistory.si.edu/ko/collections/archival-item/sova-nmah-ac-0060-s01-01-insurance-ref998",
               "Liberty Insurance Company, New York, New York",None,"Smithsonian National Museum of American History",None,
               "Warshaw Collection of Business Americana; company name and city as cataloged, no payroll or succession details",B),
    ]


def roles(r):
    if r==7:
        return [result("army","US Army","Army service in the Aleutian Islands","military_assignment","high",A,
                       "Enlisted in February 1942; posting dates not given",EARLY,
                       "The official history places Schriever's Army service in the Aleutian Islands before Officer Candidate School and OSS.",
                       "February 1942 is the Army entry month, not a date for the Aleutian posting or a civilian job.",
                       ("cia",))]
    if r==15:
        return [
            result("liberty","Liberty Insurance Company","Safety engineer","employment","high",C,
                   "Documented on May 22, 1941; tenure boundaries unknown",EARLY,
                   "The May 1941 Cranford newspaper names Robert H. Schubel as a safety engineer with Liberty Insurance Company in New York.",
                   "The job is documented in 1941 before Army entry in 1944. No source establishes it was his last civilian job or his immediate predecessor to OSS.",
                   ("cranford",),("army","counties","smithsonian"),field="named",location=("New York","New York","United States")),
            result("army","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
                   "Intake date only",OPEN,"The matching Army record dates Robert H. Schubel's intake to June 21, 1944.",
                   "This is a dated Army event, not the day of OSS transfer. The civilian code does not establish the job held in 1944.",
                   ("army","tech"),start="1944-06-21"),
        ]
    if r in CLERKS:
        day=historical_entry_date(CARDS[r][0])
        label=CLERKS[r]
        return [
            result("army","U.S. Army","Enlisted Reserve Corps entry","military_assignment","high",A,
                   "Reserve entry only; activation and first unit not established",OPEN,
                   f"The reserve card gives an Enlisted Reserve Corps entry on {day}.",
                   "This is not active-duty reporting, a first unit assignment or the OSS transfer date.",
                   ("army","tech"),start=day),
            result(None,None,label,"unknown","medium",A,"Civilian category on the reserve card",OPEN,
                   f"The matching reserve card records the civilian category: {label}.",
                   "The category does not name a civilian employer or establish the last job before active service.",
                   ("army","code171")),
        ]
    return []


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    cases={r:(n,BOX,old,count,i,status,None,decision,f"Box {BOX}: {next_step}",("army",*refs),roles(r))
           for r,(n,_,old,count,i,status,refs,decision,next_step) in ROWS.items()}
    orgs=[existing_org(db,P+"army",ARMY_ID),
          dict(key=P+"liberty",canonical_name="Liberty Insurance Company (New York)",historical_name="Liberty Insurance Company",
               organization_type="insurance company",sector="finance_and_banking",city="New York",state_or_region="New York",
               country="United States",normalization_notes="The 1941 notice and Smithsonian catalog use this name and city. "
               "Not merged with Liberty Mutual or a present-day insurer without a documented corporate bridge.")]
    out=assemble(db,started,completed,bibliography(),orgs,cases,prefix=P,reviewer="Before OSS: Box 688 documentary review",
                 page=PAGE,access_date=DATE)
    for row,(update,attempt) in zip(ROWS,zip(out["person_updates"],out["research_attempts"],strict=True),strict=True):
        n,_,_,_,identity,_,_,assessment,_=ROWS[row]
        attempt.update(query_variant_type="box688_documentary_review",
                       query_text=f"{n}: printed filing, Army field where eligible, literal Army comparison, earlier work and chronology.",
                       rejection_reasons=assessment,candidate_sources_rejected=int(identity in {U,PR} or row in {7,14,15,17}))
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(update["person_id"],)).fetchone()
        if priority:
            update["archival_review_priority"]=priority
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument(f"--{key}",type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
