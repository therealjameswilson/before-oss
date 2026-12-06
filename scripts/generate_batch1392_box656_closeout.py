"""Box 656 documentary review and cross-box Rogne/Rockne correction."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, B, EARLY, ENTRY, OCC, OPEN

DATE, PAGE, BOX, P = "2026-12-05", 398, 656, "b1392-box656-"
OUT = ROOT / f"research/evidence-box656-closeout_batch-1392_{DATE}.json"
REVIEWER = "Before OSS: Box 656 documentary review"
U, H, F, PR, ID, X = "unresolved", "high_confidence", "confirmed", "probable", "needs_identity_review", "conflicting_sources"
FOUND = "verified_employer_found"
ROGNE = "38bc7d1f-4110-5109-a9aa-a9069025ed11"
ROCKNE = "598f0234-1f43-5e74-9bbb-81e1ef7513f7"
ALIAS = ["Sverre B. Rogne", "Sverre B. Rockne", "Sverre B. Rogne (Rockne)"]
BRIDGE = ("Boxes 653 and 656 print the same unusual given name, middle initial and T-5 grade under Rockne and Rogne. "
          "The Norwegian register explicitly identifies both spellings. The nonshared Army field for Rockne "
          "corroborates the age cohort and Norwegian birth. A January 1943 photograph and Denver’s roster "
          "independently corroborate the corresponding Norwegian-American infantry record under Rogne.")
FOLLOW = ("Request both personnel jackets (Boxes 653 and 656) for the actual OSS transfer, intervening postings "
          "and the named paymaster or contracting employer for the merchant voyages.")
CARDS = {
    11: ("101242","105","ROGERS JOHN R",171,"General office clerk category"),
    12: ("140742","088","ROGERS JOHN A A",171,"Ship captains, mates, pilots and engineers category"),
    18: ("280442","760","ROGERS PRESTON",174,"Filling station and parking lot attendant category"),
    23: ("090644","137","ROGERS WILLIAM G",171,"Stenographers and typists category"),
    24: ("190543","760","ROGERS HOWARD B JR",174,"Filling station and parking lot attendant category"),
    26: ("240742","609","ROGOWSKI ANTHONY J",173,"Slaughtering and preparation of meat products category"),
}
MISMATCH = {
    6: ("name_conflict","111242","992","KORETSKY HARRY","enlisted_reserve_corps"),
    20: ("name_conflict","020243","672","ROJAS RUTIN M",ENTRY),
}
LEADS = {
    5: ("ROGERS FRED S",(3,None)), 6: ("ROGERS GEORGE A JR",(1,1)),
    13: ("ROGERS LYMAN E",(1,None)), 16: ("ROGERS MARTIN R",(1,None)),
    19: ("ROGERS RALPH T",(3,None)), 20: ("ROGERS ROBERT M",(18,4)),
    21: ("ROGERS STANWOOD N",(0,None)), 22: ("ROGERS WILLIAM W",(26,4)),
    28: ("ROHLEDER WILLIAM S",(1,None)),
}
# Twelve eligible comparisons: eight exact hits, two exact misses and two
# comparison-only padded misses. Officer-format fields are not padded.
NO_HIT, PADDED = {5,8,19,22}, {5,19}
# name, verbatim grade, reviewed identity, current disposition, assessment,
# next evidence target, independently inspected documentary context.
ROWS = {
    4: ("Fanny G Rogers","CAF-3",U,ARCHIVE,"The indexed CAF-3 grade and initialized name do not resolve a civilian appointment or link a similarly named worker.","Find the signed appointment form and prior work history.",()),
    5: ("Fred S Rogers","2D LT",U,ID,"The seven-digit padded comparison failed; three exact-name Army cards occur on different entry dates. None identifies the commissioned filing.","Confirm branch and protected field with original commission papers.",()),
    6: ("George A Rogers Jr.","S SGT","conflicting",X,"The exact field retrieves Harry Koretsky, not George A. Rogers Jr. A separate exact-name card differs in one digit and remains a lead only.","Compare both readings with the original signed service papers; do not adopt either card’s occupation.",()),
    7: ("Harold Rogers","",U,ARCHIVE,"Searches for the ungraded name returned namesakes without a signed OSS link; the name alone does not identify a pre-OSS employer.","Find a full name or independent service marker in the jacket.",()),
    8: ("J A Rogers","MAJ",U,ARCHIVE,"The initials and major’s grade do not disambiguate this person. The exact field did not yield a card in the Army enlistment file.","Locate the original commission and first wartime assignment; do not expand the initials by guesswork.",()),
    9: ("James G Rogers","CAF-15",H,FOUND,"The full distinctive name in the CIA’s account of Donovan’s 1942 recruitment and the independent Yale records support James Grafton Rogers. The civilian CAF-15 filing is compatible. The signed jacket and exact departure and entry dates remain uninspected.","Obtain the effective OSS appointment and Yale resignation dates. Do not treat his 1931–1933 federal appointment as his last employer.",("troy","yale","yale-files","state")),
    10: ("Joanne Rogers","",U,ARCHIVE,"The 1954 university article mentions a Joanne Rogers and OSS service in separate articles about different people. It does not identify this filing.","Find signed wartime papers or an independent institutional link.",("joanne",)),
    11: ("John R Rogers","PFC",F,TEMPORAL,"The exact nonshared Army match records an October 1942 intake and a general office clerk category, without a named employer or a first assignment.","Find a dated office employer, first posting and the OSS entry date.",()),
    12: ("John Albert A Rogers","T-5",F,TEMPORAL,"The exact Army field and two middle-name positions agree with the Army’s JOHN A A abbreviation. The broad maritime category does not reveal a precise title or employer.","Find the signed full name, civilian ship or office, and the earliest posting in the jacket.",()),
    13: ("Lyman E Rogers","1ST LT",PR,ID,"An exact-name May 1942 Army card is compatible chronologically but does not establish the identity of the indexed lieutenant. The distinctive index field is not a matching Army enlistment field.","Compare the candidate with a signed commission or officer roster before attributing a dated role.",()),
    14: ("Margaret E Rogers","",U,ARCHIVE,"No independent wartime appointment or dated work history distinguishes this ungraded filing from same-name civil records.","Seek the signed full name, appointments and prior work history.",()),
    15: ("Martin R Rogers","P-5",U,ID,"The two printed records agree in name but differ in grade; this P-5 row has no service field. The lieutenant’s name alone is not a merger basis.","Find the civilian appointment or a cross-reference in either original filing.",()),
    16: ("Martin R Rogers","2D LT",U,ID,"One exact-name Army entry is a lead, not an independent link to the lieutenant or the unnumbered P-5 filing. The commissioned record and the civilian filing remain separate.","Verify officer commissioning, any civilian-to-military transition and the original field privately.",()),
    17: ("Pauline W Rogers","SP-4",U,ARCHIVE,"The abbreviated grade and exact initialized name do not identify a signed appointment or employer. No similarly named biography is substituted.","Find appointment date, full signed name and previous employment statement.",()),
    18: ("Preston Rogers","CPL",F,OCC,"The Army match delimits April 1942 intake and a combined filling-station and parking-lot category. It does not identify the employer or distinguish filling-station from parking-lot work.","Find a named business and exact duty from a dated independent record.",()),
    19: ("Ralph T Rogers","CAPT",U,ID,"The padded comparison failed and three exact-name Army cards do not corroborate this captain’s identity. The 1928-born obituary namesake is not a credible WWII captain identification.","Find the original commission, branch, and a dated pre-OSS role.",("ralph",)),
    20: ("Robert M Rogers","S SGT","conflicting",X,"The exact Army match is the substantially different name Rutin M. Rojas. Eighteen Robert M. Rogers Army cards differed by at least four digits, so none is substituted.","Confirm original protected field and full signed name before assigning a card, occupation or employer.",()),
    21: ("Stanwood N Rogers","CAPT",U,ARCHIVE,"No exact-name card appeared in the Army enlistment corpus. That negative comparison does not rule out commissioned or other service, and no employer is corroborated.","Check signed commission and branch records.",()),
    22: ("William W Rogers","CPL",U,ID,"The exact field comparison missed. Twenty-six exact initialized Army name matches differ by four or more digits, so the same name alone cannot support a career assignment.","Confirm original field, full name and wartime postings.",()),
    23: ("William G Rogers","SGT",F,TEMPORAL,"The exact Army match dates June 1944 intake and lists a combined stenographers and typists category. It does not specify a task, employer or date of transfer into OSS.","Find signed work history and first Army duty.",()),
    24: ("Howard B Rogers Jr.","T-5",F,TEMPORAL,"The protected field, initials and suffix agree with May 1943 Army intake. The combined filling-station and parking-lot category does not identify a company or exact civilian job.","Find a named workplace and verify initial posting and OSS dates.",()),
    25: ("Sverre B Rogne","T-5",F,TEMPORAL,BRIDGE,FOLLOW,("register","index653","army","hennepin","denver")),
    26: ("Anthony J Rogowski","PFC",F,TEMPORAL,"The exact July 1942 Army intake records a meat-products category. It does not name a plant. An unrelated earlier death under an uninitialized name is not the indexed soldier.","Find the dated employer, Army postings and exact OSS date.",()),
    28: ("William S Rohleder","",PR,ID,"A single exact-name April 1943 Army card is an unconfirmed lead; the unnumbered OSS filing lacks a bridge. The Mansfield school principal was Glenn G. Rohleder, not this indexed William S.","Compare signed name and Army entry against OSS papers; do not assign the Mansfield principalship.",("mansfield",)),
}


def verify(db, army_zip):
    printed = db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),
                            coalesce(notes_raw,''),archive_location FROM source_records
                            WHERE box_number=? ORDER BY 1,2""", (BOX,)).fetchall()
    assert printed == [(PAGE,r,*entry[:2],"","230/86/39/05") for r,entry in ROWS.items()]
    assert db.execute("""SELECT display_name,box_number FROM source_records
                         WHERE source_page=398 AND source_row_number=27""").fetchone() == ("Karl Rohe",657)
    keys, view = plan(db,PAGE,PAGE,True)
    scoped = {k:v for k,v in view.items() if v["row"] in ROWS}
    assert {v["row"] for v in scoped.values()} == set(CARDS)|set(MISMATCH)|NO_HIT
    assert {v["row"] for v in scoped.values() if v["comparison_basis"]=="seven_digit_zero_padded_lead"} == PADDED
    assert not any(v["shared_identifier"] for v in scoped.values())
    found = {}
    for hit in _verified_scan(army_zip,keys,ARMY_BULK_SHA256)[0]:
        row=scoped.get((hit.source_record_id,hit.person_id))
        if row:
            assert row["row"] not in found
            found[row["row"]]=(hit.alignment,hit.entry_date_code,hit.occupation_code,hit.army_name,hit.card_layout)
    assert found == (MISMATCH | {r:("name_agrees",*d[:3],ENTRY) for r,d in CARDS.items()})
    probes = {}
    for row,(name,_) in LEADS.items():
        (field,)=db.execute("""SELECT coalesce(serial_number_normalized,'') FROM source_records
                               WHERE source_page=? AND source_row_number=?""", (PAGE,row)).fetchone()
        probes[str(row)] = NameProbe(tuple(name.split()),field)
    lookup = scan_name_leads(army_zip,probes)
    assert {int(r):(len(hits),min((h.digit_differences for h in hits if h.digit_differences is not None),default=None))
            for r,hits in lookup.items()} == {r:s for r,(_,s) in LEADS.items()}


def documents():
    idx, army, tech, code = official()
    docs = [
        dict(index_doc(idx,P,PAGE,4,BOX),locator="Printed p. 398, Box 656, rows 4–26 and 28; protected fields withheld"),
        dict(index_doc(idx,P,396,39,653),key=P+"index653",locator="Printed p. 396, row 39, Box 653; protected field withheld"),
        dict(army,key=P+"army",locator="Exact nonshared field and bounded name comparisons, protected fields withheld"),
        dict(tech,key=P+"tech",locator="Physical images 45–46; Army intake dates and civilian occupation field"),
    ]
    docs.extend(dict(code,key=P+f"code{i}",stable_url=code["stable_url"]+f"#page={i}",
                     locator=f"Physical image {i}; visually checked civilian occupation groups") for i in (171,173,174))
    for key,url,title,author,repository,date,locator,quality in (
        ("troy","https://www.cia.gov/readingroom/docs/CIA-RDP90-00708R000600120001-0.pdf#page=176","Donovan and the CIA: A History of the Establishment of the Central Intelligence Agency","Thomas F. Troy","Central Intelligence Agency Reading Room",None,"CIA-RDP90-00708R000600120001-0, chapter VII, physical PDF page 176; newly recruited James Grafton Rogers",B),
        ("yale","https://guides.library.yale.edu/c.php?g=296064&p=1976297","Yale Officers: Timothy Dwight College",None,"Yale University Library",None,"Roster of principals (formerly masters); James Grafton Rogers 1935–1942",B),
        ("yale-files","https://ead-pdfs.library.yale.edu/2762.pdf#page=55","Charles Seymour, President of Yale University, Records",None,"Yale University Library",None,"RU 23, box 157, folders 1330 and 1332, mastership and 1942 successor",B),
        ("state","https://history.state.gov/departmenthistory/people/rogers-james-grafton","James Grafton Rogers: Principal Officers and Chiefs of Mission",None,"U.S. Department of State, Office of the Historian",None,"Entry on duty March 10, 1931; termination March 6, 1933",A),
        ("joanne","https://oregonnews.uoregon.edu/lccn/2004260239/1954-05-17/ed-1/seq-1.pdf#page=1","Oregon Daily Emerald, May 17, 1954",None,"University of Oregon Libraries","1954-05-17","Printed p. 1; unrelated Joanne Rogers and Ralph Bunche in separate stories",C),
        ("ralph","https://www.dignitymemorial.com/obituaries/nashville-tn/ralph-rogers-6232429","Ralph Rogers memorial notice",None,"Woodlawn Memorial Park","2014","1928-born namesake, inspected for exclusion only",C),
        ("register","https://krigsseilerregisteret.no/en/sjofolk/657504","Sverre B. Rogne (Rockne)",None,"Krigsseilerregisteret / ARKIVET Peace and Human Rights Centre",None,"RA/S-3545/G/Gg; name variants and D/T Liss (1940–1941) and M/S Pleasantville (1942) engagements",B),
        ("hennepin","https://digitalcollections.hclib.org/digital/collection/MplsPhotos/id/69129/","Minneapolis Newspaper Photograph Collection: Sverre Rogne photograph","Don Berg","Hennepin County Library","1943-01-15","P68312; caption identifies Rogne’s military rank, station and Norwegian-American unit",B),
        ("denver","https://history.denverlibrary.org/sites/history/files/10th_mountain_index.pdf#page=594","Members of the 10th Mountain Division",None,"Denver Public Library",None,"Printed p. 593; Sverre B. Rogne, Company C, 99th Infantry",B),
        ("mansfield","https://www.mansfieldschools.org/Downloads/Appleseed%20Press%20Vol%202%20No%207%205-29-1941.pdf#page=1","Appleseed Press, May 29, 1941",None,"Johnny Appleseed Junior High School; Mansfield City Schools","1941-05-29","Printed p. 1; principal identified as Glenn G. Rohleder, exclusion only",C),
    ):
        docs.append(source(P+key,url,title,author,repository,date,locator,quality))
    return docs


def roles(row):
    if row==9:
        return [
            result("yale","Yale University","Master, Timothy Dwight College","employment","high",B,
                   "Mastership 1935–1942; month of handover not stated",EARLY,
                   "Yale records James Grafton Rogers as master of Timothy Dwight College from 1935 to 1942.",
                   "The CIA history dates his recruitment to 1942, but the sources do not document a direct transfer from Yale. The mastership is not inferred from student or alumni status.",
                   ("yale","yale-files"),("troy",),start="1935",end="1942",field="named",
                   location=("New Haven","Connecticut","United States")),
            result("state","Department of State","Assistant Secretary of State","government_assignment","high",A,
                   "Exact entry-on-duty and termination dates",EARLY,
                   "Rogers served as Assistant Secretary of State from March 10, 1931, to March 6, 1933.",
                   "This official federal appointment predates OSS by years and must not be treated as the last job before OSS.",
                   ("state",),("troy",),start="1931-03-10",end="1933-03-06",
                   location=("Washington","District of Columbia","United States")),
        ]
    if row==25:
        return [
            result("merchant","Norwegian merchant fleet","Messboy aboard D/T Liss","professional_affiliation","high",B,
                   "Signed on July 1, 1940; signed off March 13, 1941",EARLY,
                   "The Norwegian register records civilian merchant service as messboy aboard D/T Liss in 1940–1941.",
                   "The register gives a ship and rating, not a contractual employer. It lists a separate later Pleasantville engagement.",
                   ("register",),start="1940-07-01",end="1941-03-13"),
            result("99th","Company C, 99th Infantry Battalion (Separate)","Private first class (January 1943)","military_assignment","high",B,
                   "Company named in the roster; photograph dated January 15, 1943",OPEN,
                   "Denver’s roster lists Rogne in Company C, 99th Infantry; a dated photograph identifies the same man with the unit in January 1943.",
                   "The unit is a documented military affiliation. No transition order proves this was his last posting before OSS.",
                   ("denver","hennepin"),("register",)),
        ]
    if row not in CARDS:
        return []
    entry,code,_,page,category=CARDS[row]
    date=historical_entry_date(entry)
    grade,basis=("high",EARLY) if row==18 else ("medium",OPEN)
    return [
        result("army","U.S. Army","Army entry (unit unknown)","military_assignment",grade,A,
               "Army intake date",basis,f"The exact Army record dates entry to {date}.",
               "Army intake is not a named first posting or date of transfer to OSS.",("army","tech"),start=date),
        result(None,None,category,"unknown",grade,A,"Category recorded at Army intake",basis,
               f"The matching Army card has civilian occupation code {code}: {category}.",
               "A combined official category is not a verified employer, exact duties or independent work chronology.",
               ("army",f"code{page}")),
    ]


def build(db, army_zip, started, completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,army_zip)
    orgs=[existing_org(db,P+key,oid) for key,oid in (
        ("army",ARMY_ID),("yale","918dedde-f9d1-5db1-8304-5c218a06b9b5"),
        ("state","4d2fbb5f-218d-5445-b7b3-4c2fd22f0286"),
        ("merchant","4da4790a-00ec-548b-bc95-a5e2dd69e473"),("99th","a520c0e7-81d8-5aea-90d7-ddb0b2ce5eff"),
    )]
    cases={}
    for r,(name,_,identity,status,assessment,follow,refs) in ROWS.items():
        baseline=X if r in MISMATCH else FOUND if r==25 else ARCHIVE
        variants=ALIAS if r==25 else ["James Grafton Rogers"] if r==9 else None
        cases[r]=(name,BOX,baseline,17 if r==12 else 2,identity,status,variants,assessment,
                  f"Box 656: {follow}",(*refs,"army") if r in LEADS or r in NO_HIT else refs,roles(r))
    b=assemble(db,started,completed,documents(),orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        a.update(query_variant_type="box656_documentary_review",
                 query_text=f"{cases[r][0]}: printed filing, prior attempts, exact name with grade and OSS, candidate chronology; "+("; ".join(cases[r][9]) or "check wartime archival and civilian leads"),
                 rejection_reasons=cases[r][7],candidate_sources_rejected=int(r in {5,6,7,10,13,14,15,16,17,19,20,22,26,28}))
    # Update the vetted 99th claim in place instead of creating two entries for the same unit.
    military_role=next(x for x in b["affiliations"] if x["key"]==P+"25-2")
    military_role["key"]="sverre-rogne-99th-b817"
    military=next(x for x in b["claims"] if x["key"]==P+"25-2-claim")
    military.update(key="other-military-sverre-rogne-b817",affiliation_key="sverre-rogne-99th-b817")
    b["claims"].append(dict(key=P+"rogne-rockne-identity",person_id=ROGNE,claim_type="identity",
        claim_text="The Sverre B. Rogne and Sverre B. Rockne index filings identify the same person.",
        evidence_paraphrase=BRIDGE,identity_match_assessment=BRIDGE,
        temporal_assessment="The 1942 Army entry is compatible with the January 1943 photograph. The two personnel filings do not establish an exact transfer date.",
        source_quality=B,claim_confidence="high",publication_status="published",match_notes="Both printed names and boxes remain visible.",
        sources=[dict(source_key=P+k) for k in ("index","index653","register","army","denver","hennepin")]))
    # Both entities have the same disposition before invoking the audited
    # merger, which otherwise preserves the more advanced research status.
    b["person_updates"].append(dict(person_id=ROCKNE,identity_status=F,identity_evidence=BRIDGE,
        name_variants=ALIAS,research_status=TEMPORAL,manual_review_required=True,
        archival_review_priority="medium",next_action=FOLLOW))
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
