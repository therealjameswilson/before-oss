"""Review Box 655 from the printed roster, exact fields, and bounded name leads."""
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

DATE, BOX, P = "2026-12-05", 655, "b1391-box655-"
OUT = ROOT / f"research/evidence-box655-closeout_batch-1391_{DATE}.json"
REVIEWER = "Before OSS: Box 655 documentary review"
U, H, F, I, CONFLICT = "unresolved","high_confidence","confirmed","needs_identity_review","conflicting_sources"
JOSE, RODY, HENRY, ROE, DELMAR, ROEL, HELMUTH = ((397,r) for r in range(33,40))
ROESSEL, CHARLES, LOUIS, ANITA, ALBERT, ALFRED, BRUCE = ((397,r) for r in range(40,47))
CAMDEN,CARL,DANA = (398,1),(398,2),(398,3)
CARDS = {
    RODY:("280642","583","RODY HARRY",177,"Mechanics and repairmen, not elsewhere classified"),
    ROESSEL:("150542","401","ROESSEL WILLIAM G",173,"Bakers"),
    LOUIS:("070942","716","ROFRANO LOUIS C",174,"Painters, except construction and maintenance"),
    ALBERT:("110643","736","ROGERS ALBERT S",174,"Chauffeurs and drivers, bus, taxi, truck and tractor"),
}
NO_HIT = {JOSE,HENRY,CHARLES,CAMDEN,DANA}
SHORT = {CHARLES,DANA}
LOOKUPS = {
    JOSE:("RODRIGUEZ JOSE O",(("RODRIGUEZ JOSE O","120446",7),)),
    HENRY:("RODZIEWICZ HENRY F",(("RODZIEWICZ HENRY F","190443",2),)),
    DELMAR:("ROEDER DELMAR M",(("ROEDER DELMAR M","300445",1),)),
    ROEL:("ROEL JOSE",()),
    HELMUTH:("ROEMER HELMUTH H",(("ROEMER HELMUTH H","201042",None),)),
    CHARLES:("ROETHE CHARLES E",(("ROETHE CHARLES E","061042",None),)),
    ALFRED:("ROGERS ALFRED C",(("ROGERS ALFRED C","040942",None),("ROGERS ALFRED C","120241",None))),
    CAMDEN:("ROGERS CAMDEN",()),
    DANA:("ROGERS DANA",(("ROGERS DANA G","310342",None),("ROGERS DANA M","091142",None),("ROGERS DANA E","170343",None))),
}
DELMAR_MATCH = ("The exact protected-field hit is William R. Calary, rejected as a substantive name conflict. "
                "A separate name lookup finds one April 1945 Army card for Delmar M. Roeder whose field differs "
                "in one digit; the Indiana name and place are consistent with an Evansville patent from 1965, "
                "not proof of the original OSS identifier or an earlier employer.")
BRUCE_MATCH = ("The 1939 Oregon yearbook lists transferee Bruce Rogers from Newberg, business administration "
               "and an Oregon delegation to Japan. A firsthand retrospective identifies former Osaka consular service, "
               "and a separate wartime history supports later OSS service. The typographer and an unlinked Oregon "
               "Bureau of Mines namesake are not substituted.")
ROWS = {
    (397,31):("Edward F Rodriguez","Maj",ARCHIVE,2,U,ARCHIVE,"Wartime same-name results do not supply a signed commission or independent bridge to the indexed major.","Confirm signed full name, branch and a distinctive pre-OSS posting.",()),
    (397,32):("Fernando O Rodriguez","Caf-9",ARCHIVE,2,U,ARCHIVE,"The CAF-9 entry and middle initial do not identify a pre-OSS workplace or link similarly named personnel.","Find the signed appointment and earlier employer or profession.",()),
    JOSE:("Jose O Rodriguez","Pvt",ARCHIVE,2,U,ARCHIVE,"The precise Army comparison failed. A name-only card has seven differing digits and was made in April 1946, after OSS; no unit or work was attributed.","Check original protected field and earliest signed service papers.",()),
    RODY:("Harry Rody","S/Sgt",ARCHIVE,2,F,TEMPORAL,"The exact nonshared Army record dates June 1942 intake and gives a general mechanics and repairmen category. Later OSS roster context does not identify his first posting or workplace.","Find signed orders and a dated named shop or earlier employer.",()),
    HENRY:("Henry F Rodziewicz","PVT",ARCHIVE,2,"probable",I,"The exact field did not match. A separate full-name Army card from April 1943 has two differing digits. Its occupation and intake are not assigned to the indexed private without documentary confirmation.","Compare both fields with original Army or OSS personnel papers before attributing the work.",()),
    ROE:("Richard A Roe","CSK",ARCHIVE,2,U,ARCHIVE,"CSK means a naval chief storekeeper rating; it is not a civilian retail occupation. Other initialized entries do not independently identify the indexed person.","Find Navy muster entries and pre-OSS orders, then seek dated civilian evidence.",("csk",)),
    DELMAR:("Delmar M Roeder","PVT",CONFLICT,2,"conflicting",CONFLICT,DELMAR_MATCH,"Compare the signed jacket against both Army cards before attributing any work or replacing a printed value.",("roeder-patent",)),
    ROEL:("Jose A Roel","",ARCHIVE,2,U,ARCHIVE,"No exact surname-and-given-name Army card or contemporaneous signed bridge to an earlier occupation was found. Different spellings are not silently equated.","Check complete signed name and relevant institution; try archival civilian and Allied lists.",()),
    HELMUTH:("Helmuth H Roemer","",ARCHIVE,2,"probable",I,"The exact full name appears on an October 1942 Army Reserve Corps card, but the OSS entry has no rank or protected field to connect it independently. The candidate's intake and occupational category remain unassigned.","Check Box 655 for a protected field, name variant spelling and duty history.",()),
    ROESSEL:("William G Roessel","S SGT",ARCHIVE,2,F,OCC,"The exact May 1942 Army record predates formal OSS and gives the baker category. The 1942 Providence directory does not assign the adjacent John J. Roessel employer to William; a postwar salesperson listing is too late.","Identify the named bakery through a dated directory, draft card or employer record.",("roessel-1942","roessel-1950","roessel-ri")),
    CHARLES:("Charles E Roethe","CPL",ARCHIVE,2,"probable",I,"An exact name in an October 1942 Army card and the Fennimore veteran list are a plausible lead, but the comparison-only padded field did not match. The known newspaper editorship is postwar, and a relative's prewar business is not his own employment record.","Check original service field and a dated prewar payroll or newspaper staff listing.",("roethe-veterans","roethe-press")),
    LOUIS:("Louis C Rofrano","PVT",ARCHIVE,2,F,TEMPORAL,"The exact September 1942 Army record gives the painter category excluding construction and maintenance; it does not name a workplace. The older Louis Robert Rofrano Army card is a separate person with a different name and birth year.","Seek a dated employer and actual first posting before OSS service.",("rofrano-other",)),
    ANITA:("Anita M Rogenmoser","CAF-4",ARCHIVE,2,U,ARCHIVE,"No inspected record independently links the indexed initialized name and CAF-4 grade to a first OSS appointment or an earlier workplace.","Obtain signed civilian personnel and work history; do not assume similarly named individuals are aliases.",()),
    ALBERT:("Albert S Rogers","T-5",ARCHIVE,2,F,TEMPORAL,"The exact field separates the June 1943 Army card and broad driver category from other Albert S. Rogers Army cards. The type of vehicle, company and OSS starting date remain unstated.","Obtain dated duty and employment records for the specific confirmed identity.",()),
    ALFRED:("Alfred C Rogers","MAJ",ARCHIVE,2,U,I,"Two full-name Army cards have different birth years and dates of service. Name alone does not identify the indexed major, or establish a previous employer or occupational category.","Compare the signed commission and distinctive background with the two same-name candidates.",()),
    BRUCE:("Bruce Rogers","",ARCHIVE,2,H,TEMPORAL,BRUCE_MATCH,"Find Pacific College registration, a dated Osaka staff roster and actual transition into OSS. The later camp encounter does not independently establish a prior agency.",("bruce-oregana","bruce-pacific","bruce-oss","pacific-history","bruce-mines")),
    CAMDEN:("Camden L Rogers","T-4",ARCHIVE,4,U,ARCHIVE,"Both the exact-field and bounded surname/given-name Army searches were negative. Similar names do not resolve the indexed T-4's career.","Check original service field and dated personnel records under documented variants.",()),
    CARL:("Carl Rogers","P-7",ARCHIVE,2,U,ARCHIVE,"The P-7 grade and common name do not establish employment. The psychologist Carl Ransom Rogers is not linked to this filing by a dated OSS record or protected field.","Inspect the original P-7 appointment and signed earlier employer information.",()),
    DANA:("Dana Rogers","CH SP",ARCHIVE,2,U,I,"Three Army cards share the surname and given name but have different middle initials and entry years. The comparison-only padded field was negative. None interprets CH SP or establishes a qualifying match.","Check the original grade and full name in the appropriate service records before attributing a job.",()),
}


def verify(db,army_zip):
    printed=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),archive_location
                          FROM source_records WHERE box_number=655 ORDER BY 1,2""").fetchall()
    assert len(printed)==19 and {(p,r) for p,r,*_ in printed}==ROWS.keys()
    for p,r,name,rank,note,location in printed:
        assert (name,rank,note,location)==(*ROWS[p,r][:2],"","230/86/39/05")
    keys,records=plan(db,397,398,True)
    target={k:(d["page"],d["row"]) for k,d in records.items() if (d["page"],d["row"]) in ROWS}
    assert set(target.values())==set(CARDS)|NO_HIT|{DELMAR}
    for key,row in target.items():
        assert not records[key]["shared_identifier"] and records[key]["comparison_basis"]==(
            "seven_digit_zero_padded_lead" if row in SHORT else "exact_eight_digit")
    hits={}
    for c in _verified_scan(army_zip,keys,ARMY_BULK_SHA256)[0]:
        row=target.get((c.source_record_id,c.person_id))
        if row:
            assert c.card_layout==ENTRY and row not in hits
            hits[row]=(c.alignment,c.entry_date_code,c.occupation_code,c.army_name)
    assert hits==({k:("name_agrees",*v[:3]) for k,v in CARDS.items()}|{DELMAR:("name_conflict","120645","503","CALARY WILLIAM R")})
    probes={}
    for (page,row),(name,_) in LOOKUPS.items():
        (field,)=db.execute("""SELECT serial_number_normalized FROM source_records WHERE source_page=? AND source_row_number=?""",(page,row)).fetchone()
        tokens=tuple(name.split())
        probes[str(page)+"/"+str(row)]=NameProbe(tokens,field or "",len(tokens)>2)
    leads=scan_name_leads(army_zip,probes)
    assert {k:tuple((a.name,a.entry_code,a.digit_differences) for a in v) for k,v in leads.items()}=={
        f"{p}/{r}":result for (p,r),(_,result) in LOOKUPS.items()}


def roles(row):
    if row==BRUCE:
        return [result("pacific-college","Pacific College","Student (later transferred to Oregon)","student","high",B,
                       "Transfer noted in the 1939 yearbook; Pacific College dates unknown",EARLY,
                       "The University of Oregon's 1939 yearbook records Bruce Rogers as a transfer from Pacific College.",
                       "George Fox University's institutional history confirms Pacific College was the historical Newberg name. Attendance is not employment or a completed degree.",
                       ("bruce-oregana",),("pacific-history",),location=("Newberg","Oregon","United States"))]
    if row not in CARDS:
        return []
    code,occ,_,page,category=CARDS[row]
    grade,basis=("high",EARLY) if row==ROESSEL else ("medium",OPEN)
    date=historical_entry_date(code)
    context=("roessel-1942","roessel-ri") if row==ROESSEL else ()
    return [
        result("army","U.S. Army","Army entry (unit unknown)","military_assignment",grade,A,
               "Army card intake date",basis,f"The exact Army record dates entry to {date}.",
               "The card does not identify his first Army unit or later transfer to OSS.",("army","tech"),start=date),
        result(None,None,category+" (Army civilian category)","unknown",grade,A,
               "Civilian category at Army intake",basis,f"The matching Army card gives civilian category {occ}: {category}.",
               "The category is not a named employer, exact job duty or dated independent employment record.",
               ("army",f"code{page}"),context),
    ]


def documents():
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,397,31,BOX),locator="Printed p. 397, rows 31–46; Box 655; protected fields withheld"),
          dict(index_doc(idx,P,398,1,BOX),key=P+"index398",locator="Printed p. 398, rows 1–3; Box 655; protected fields withheld"),
          dict(army,key=P+"army",locator="Exact name/field and independent name-only checks; protected fields withheld"),
          dict(tech,key=P+"tech",locator="Physical images 45–46; Army record layout, date and civilian categories")]
    docs.extend(dict(code,key=P+f"code{i}",stable_url=code["stable_url"]+f"#page={i}",
                     locator=f"Physical image {i}; civilian occupation codes") for i in (173,174,177))
    for key,url,title,creator,repo,date,loc,grade in (
        ("csk","https://digitalarchives.sec.state.ma.us/wp-content/uploads/2024/10/Searching_the_Index_of_MA_Casualties_WWII_2024.pdf#page=6","Searching the Index of Massachusetts Casualties in World War II",None,"Massachusetts Digital Archives","2024","Page 6 rank glossary; CSK abbreviation, not identification",A),
        ("roeder-patent","https://patents.google.com/patent/US3186001A/en","U.S. Patent 3,186,001","Delmar M. Roeder","U.S. Patent Office","1965-05-25","Inventor and city only; postwar namesake corroboration, not earlier work",A),
        ("roessel-1942","https://ldsgenealogy.com/RI/books/Polks-Providence-Providence-County-RI-city-directory-1942-part-243.htm","Polk’s Providence city directory, 1942","R. L. Polk & Co.","R. L. Polk & Co.; digitized transcription","1942","Part 243, Roessel entries; John J.'s occupation and employer are not William's",C),
        ("roessel-1950","https://ldsgenealogy.com/RI/books/Polks-Providence-Providence-County-RI-city-directory-1950-part-245.htm","Polk’s Providence city directory, 1950","R. L. Polk & Co.","R. L. Polk & Co.; digitized transcription","1950","Part 245, William G. Roessel; salesman notation is postwar",C),
        ("roessel-ri","https://riveterangravesflags.ri.gov/media/621/download?language=en#page=14","Rhode Island veteran graves register",None,"Rhode Island Office of Veterans Services",None,"Physical image 14, name, matching birth year and WWII service",A),
        ("roethe-veterans","https://fennimore.com/wp-content/uploads/2015/07/World-War-II-Vet-List-July-2014.pdf#page=4","Fennimore Memorial Park veteran list",None,"City of Fennimore","2014","Physical image 4; Charles E. Roethe in WWII list, no OSS or original protected field",B),
        ("roethe-press","https://libsysdigi.library.illinois.edu/OCA/Books2012-01/guidetowisconsin00iloehl/guidetowisconsin00iloehl.pdf","Guide to Wisconsin Newspapers, 1833–1957",None,"State Historical Society of Wisconsin; University of Illinois digital copy",None,"Entry 694, Fennimore Times; postwar Charles and Donald Roethe listing",B),
        ("rofrano-other","https://www.interment.net/data/us/ny/suffolk/national/records-rod-rol.htm","Long Island National Cemetery: veteran burial transcription",None,"Interment.net",None,"Louis Robert Rofrano is an older same-first-and-last-name WWII namesake",C),
        ("bruce-oregana","https://scholarsbank.uoregon.edu/server/api/core/bitstreams/9095ba10-0888-4c90-8813-761afc5b77d4/content#page=193","Oregana: 1939 University of Oregon yearbook",None,"University of Oregon Scholars' Bank","1939","Physical p. 193, printed 183; listed hometown Newberg, transfer from Pacific College and conference delegation",B),
        ("bruce-pacific","https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.063_%2326_Dec_23_1966.pdf#page=27","Pacific Citizen holiday issue: Charlotte DeForest's wartime recollection","Charlotte DeForest","Pacific Citizen","1966-12-23","Physical image 27, section B-3; former Osaka consular service, no consular title or dates",C),
        ("bruce-oss","https://www.worldradiohistory.com/BOOKSHELF-ARH/History/Radio-Warfare-L-Soley-1989.pdf#page=184","Radio Warfare: OSS and CIA Subversive Propaganda","Lawrence C. Soley","Praeger","1989","Chapter 5, printed pp. 166 and 171; wartime OSS identity, not a pre-OSS timeline",C),
        ("pacific-history","https://digitalcommons.georgefox.edu/heritage_honor/13/","A Heritage to Honor, A Future to Fulfill: George Fox College, 1891–1991","Ralph Beebe","George Fox University Archives","1991","Institutional history: Pacific College of Newberg and 1949 name change, not a personal record",B),
        ("bruce-mines","https://oregonnews.uoregon.edu/lccn/sn96088460/1945-09-08/ed-1/seq-2.pdf#page=1","Albany Democrat-Herald: local news briefs",None,"Albany Democrat-Herald; University of Oregon Libraries","1945-09-08","Printed page 2, local Bureau of Mines reference not linked to the Osaka/OSS profile",C),
    ):
        docs.append(source(P+key,url,title,creator,repo,date,loc,grade))
    return docs


def build(db,army_zip,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,army_zip)
    orgs=[existing_org(db,P+"army",ARMY_ID),
          dict(key=P+"pacific-college",canonical_name="Pacific College (Newberg, Oregon)",historical_name="Pacific College",
               organization_type="college",sector="academia_and_research",city="Newberg",state_or_region="Oregon",country="United States",
               normalization_notes="Historical Newberg institution, renamed George Fox College in 1949. Distinct from Pacific University in Forest Grove.")]
    docs=documents()
    combined=None
    for page in (397,398):
        cases={}
        for k,(name,_,before,n,identity,status,match,follow,refs) in ROWS.items():
            if k[0]!=page:
                continue
            if k in CARDS or k in LOOKUPS or k in NO_HIT:
                refs=(*refs,"army")
            cases[k[1]]=(name,BOX,before,n,identity,status,None,match,f"Box 655: {follow}",refs,roles(k))
        batch=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=page)
        for a in batch["research_attempts"]:
            row=int(a["key"].rsplit("-",1)[1])
            a.update(key=P+f"attempt-{page}-{row}",query_variant_type="box655_documentary_review",
                     query_text=f"{cases[row][0]}: print review; "+("; ".join(cases[row][9]) or "exact-name and prior candidate review"),
                     rejection_reasons=cases[row][7],candidate_sources_rejected=int((page,row) in {JOSE,HENRY,DELMAR,ROESSEL,CHARLES,LOUIS,ALFRED,BRUCE,CARL,DANA}))
        if page==398:
            for claim in batch["claims"]:
                for citation in claim["sources"]:
                    if citation["source_key"]==P+"index":
                        citation["source_key"]=P+"index398"
        if combined is None:
            combined=batch
        else:
            for field in ("affiliations","claims","person_updates","research_attempts"):
                combined[field]+=batch[field]
    for d in combined["sources"]:
        d["access_date"]=DATE
    for u in combined["person_updates"]:
        u["archival_review_priority"],u["manual_review_required"]=db.execute(
            "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
    for page,row in (HENRY,DELMAR,HELMUTH,CHARLES,ALFRED,DANA):
        p=next(a["person_id"] for a in combined["research_attempts"] if a["key"]==P+f"attempt-{page}-{row}")
        summary=ROWS[page,row][6]
        sources=[dict(source_key=P+"army"),dict(source_key=P+("index398" if page==398 else "index"),support_type="context_only")]
        sources.extend(dict(source_key=P+k,support_type="context_only") for k in ROWS[page,row][8])
        combined["claims"].append(dict(key=P+f"identity-lead-{page}-{row}",person_id=p,claim_type="identity",
            claim_text=summary,evidence_paraphrase=summary,identity_match_assessment=summary,match_notes=ROWS[page,row][7],
            temporal_assessment="Candidate entry dates do not establish a pre-OSS role.",
            source_quality=A,claim_confidence="low",publication_status="withheld_low_confidence",sources=sources))
    return combined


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
