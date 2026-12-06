"""Replay Box 662's documentary review and retain both Rosetti/Rossetti filings."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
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

DATE, BOX, PAGE, P = "2026-12-05", 662, 401, "b1398-box662-"
OUT = ROOT / f"research/evidence-box662-closeout_batch-1398_{DATE}.json"
REVIEWER = "Before OSS: Box 662 documentary review"
U, F, H, ID, X, DOCUMENTED, FOUND = (
    "unresolved","confirmed","high_confidence","needs_identity_review","conflicting_sources",
    "documented_prewar_employer_found","verified_employer_found",
)
PETER, CLARENCE, STEPHEN, LAWRENCE, THOMAS, HAROLD, OTTO, DOCTOR, DOMINIC, ROBERT, JOSEPH, WALT, TOVIO, CECIL = (
    16,17,20,21,22,23,24,25,26,27,28,29,30,31
)
NEIGHBOR = "c88b90aa-01bc-514f-9a0c-7b61f605e125"
GROUP = _stable_id("review-duplicate-group","stephen-o-rosetti-rossetti-400-401")
CARDS = {
    PETER:("240443","432","ROSSELLO PETER S",ENTRY,173,"Cabinetmaker category"),
    THOMAS:("130142","175","ROSSI THOMAS G",ENTRY,171,"Salesperson category"),
    OTTO:("140644","581","ROSSMEYER OTTO",ENTRY,178,"Motor vehicle repair and mechanic category"),
    JOSEPH:("040543","992","ROST JOSEPH A",ENTRY,304,"Student category; school unknown"),
}
MISMATCHES = {
    LAWRENCE:("name_conflict","060342","525",ENTRY,"20","13"),
    TOVIO:("name_conflict","220442","736",ENTRY,"09","K2"),
}
PADDED, MISS = {CLARENCE,HAROLD,WALT,CECIL}, {CLARENCE,DOMINIC,WALT,CECIL}
ROSETTI_NOTE = ("The rare name, middle initial and printed major grade resemble the separate Rossetti filing "
                "on p. 401, but only the Rosetti filing carries a printed field and it does not independently "
                "link to the VA memorial or Army intake record. The filings are flagged as a possible pair, not merged.")
STEPHEN_MATCH = ("The Veterans Legacy Memorial and the unique literal-name Army card agree on Stephen O. "
                 "Rossetti, the 1918 birth cohort and Army service. The memorial’s lieutenant-colonel grade "
                 "is compatible with the earlier indexed major. There is no comparable field on this filing.")
DOCTOR_MATCH = ("The distinctive Harold R. Rossmiller name, Nebraska medical thesis and the NPS account "
                "of Captain Harold Rossmiller of the Army Medical Corps support a high-confidence link. "
                "The NPS account describes an OSS duty, not a prior hospital employer or proof of the entry date.")
ROBERT_MATCH = ("The March and September 1940 Foreign Service Journal issues and the 1947 biography converge "
                 "on the full suffixed name, education, commission and named overseas posts. Wartime second-lieutenant "
                 "rank agrees with the index, but none of these notices dates his OSS transfer.")
WALT_MATCH = ("The named economics instructor in the Columbia department budget matches Walt Whitman Rostow "
               "of Balliol and the major in the index. The department’s November 1942 letter places him in "
               "wartime work in Washington; it does not name the agency or an effective transfer date.")
ROWS = {
    PETER:("Peter S Rossello","PVT",ARCHIVE,3,F,TEMPORAL,
           "The exact nonshared field and initialized name match an April 1943 Army card that gives a cabinetmaker category.",
           "Locate a cabinet shop or employer record and the first dated OSS assignment.",("army","code173")),
    CLARENCE:("Clarence B Rosser Jr.","2D LT",ARCHIVE,5,U,ID,
              "One Army card has the initialized name and suffix, but the short officer field does not match even under isolated padding. No signed commission bridges the records.",
              "Check commissioning and transfer orders before assigning any civilian occupation from the card.",("army",)),
    18:("Garnet L Rosset","",ARCHIVE,3,U,ARCHIVE,
        "Literal and variant searches found no exact-name Army card or independently dated civilian appointment for this filer.",
        "Check the signed name, appointment and prior work statement in the jacket.",("army",)),
    19:("Guiseppe Rossetti","",ARCHIVE,3,U,ARCHIVE,
        "No literal Army record or corroborated Giuseppe spelling was found. The unusual printed spelling is retained unchanged.",
        "Request the original signed name and assignment; do not infer nationality or equate him with Stephen O. Rossetti.",("army",)),
    STEPHEN:("Stephen O Rossetti","MAJ",ARCHIVE,3,"probable",OCC,STEPHEN_MATCH,
             "Confirm the enlisted-to-officer transition, the workplace, and whether the p. 400 Rosetti filing is a duplicate.",("army","vlm","index400")),
    LAWRENCE:("Lawrence F Rossi","T-5",ARCHIVE,3,"conflicting",X,
              "The exact unshared field retrieves a differently named Army card. There is no literal initialized-name hit for the printed name.",
              "Compare the protected field and signed name against the jacket and original Army image.",("army",)),
    THOMAS:("Thomas G Rossi","T SGT",ARCHIVE,3,F,OCC,
            "The exact field and name match a January 1942 Army card and salesperson category. The occupation group does not identify a firm.",
            "Find the named employer and military posting before OSS.",("army","code171")),
    HAROLD:("Harold T Rossman","SGT",ARCHIVE,3,U,ID,
            "The literal initialized name appears on a 1939 Army card only after padding the short printed field. Neither another identifier nor a specific civilian code establishes attribution.",
            "Compare the signed index and original card; do not treat the padded field as an exact match.",("army",)),
    OTTO:("Otto Rossmeyer","SGT",ARCHIVE,3,F,TEMPORAL,
          "The exact name and field match a June 1944 Army entry with a motor-vehicle mechanic category. His obituary names several businesses without fixing when he worked for them.",
          "Seek dated business records before attributing an employer; request the OSS start and transfer order.",("army","code178","obit-otto")),
    DOCTOR:("Harold R Rossmiller","MAJ",DOCUMENTED,3,"probable",ARCHIVE,DOCTOR_MATCH,
            "Obtain commissioned Medical Corps orders and a dated residency, hospital, or private-practice record.",("nebraska","medcatalog","nps")),
    DOMINIC:("Dominic Rossow","T SGT",ARCHIVE,3,U,ID,
             "The exact field misses. A single one-digit-off literal Army card is from June 1946 and cannot date WWII entry or pre-OSS work.",
             "Find earlier military or signed civilian records before accepting the alternate.",("army",)),
    ROBERT:("Robert Rossow Jr.","2D LT",DOCUMENTED,3,H,TEMPORAL,ROBERT_MATCH,
            "Request the dated Panama posting, leave or transfer orders, and Army-to-OSS effective dates.",("fs40bio","fs40post","fs43","fs47")),
    JOSEPH:("Joseph A Rost","SGT",ARCHIVE,3,F,TEMPORAL,
            "The exact field and initialized name match May 1943 Army entry and the student category. Neither the school nor transition to OSS is documented.",
            "Find a dated education record or earlier work and the transfer order.",("army","code304")),
    WALT:("Walt W Rostow","MAJ",DOCUMENTED,4,H,FOUND,WALT_MATCH,
          "Retrieve the Columbia leave and wartime appointment orders; distinguish Columbia payroll end from the start of OSS assignment.",("colbudget","colletter","balliol","lat","wilson","lbj")),
    TOVIO:("Tovio D Roswall","PFC",ARCHIVE,3,"conflicting",X,
           "The exact unshared field retrieves a differently named Army record. Neither the printed spelling nor the Toivo search variant has a comparable initialized-name result.",
           "Check the signed surname and original Army field without correcting the index spelling by inference.",("army",)),
    CECIL:("Cecil W Rote","1ST LT",ARCHIVE,5,U,ID,
           "One literal-name Army enlisted candidate exists, but the short field comparison misses and no commissioning record links it to the indexed lieutenant.",
           "Compare two independent identifiers, especially a signed commission and earlier enlisted-to-officer linkage.",("army",)),
    32:("George W Rote","CPL-5",ARCHIVE,3,U,ARCHIVE,
        "There is no comparable field or literal initialized-name card. The unusual rank string is preserved; it does not identify a workplace.",
        "Find a signed name and dated appointment rather than reclassifying the printed grade.",("army",)),
    33:("Nancy F Rotella","CAF-4",ARCHIVE,3,U,ARCHIVE,
        "Civilian-grade and initialized-name searches did not connect the filer to a dated earlier job.",
        "Request appointment and earlier work history under the signed full name.",("army",)),
    34:("John S Roth","CAF-4",ARCHIVE,3,U,ID,
        "Four initialized-name Army cards do not identify this civilian filer with no comparable number or corroborating identifier.",
        "Find the signed CAF-4 appointment and earlier employment before selecting any namesake.",("army",)),
    35:("Morris L Roth","",ARCHIVE,3,U,ID,
        "Two Army cards share the literal initialized name, but their cohorts and dates differ. The ungraded filing cannot select one.",
        "Use the signed personnel record and a non-name identifier to resolve the alternatives.",("army",)),
}


def compare_scope(db,archive):
    printed = db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),
        coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1""",(BOX,)).fetchall()
    assert printed==[(r,*v[:2],"","230/86/39/06") for r,v in ROWS.items()]
    two = db.execute("""SELECT source_page,source_row_number,s.display_name,l.person_id,
        box_number,coalesce(length(serial_number_normalized),0),p.possible_duplicate_group
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE (source_page=400 AND source_row_number=29) OR (source_page=401 AND source_row_number=20)
        ORDER BY 1,2""").fetchall()
    assert two[0]==(400,29,"Stephen O Rosetti",NEIGHBOR,660,7,None)
    assert two[1][:3]==(401,20,"Stephen O Rossetti") and two[1][3]!=NEIGHBOR and two[1][4:]==(662,0,None)
    index,review = plan(db,PAGE,PAGE,True)
    view = {k:v for k,v in review.items() if v["row"] in ROWS}
    assert {m["row"] for m in view.values()}==set(CARDS)|set(MISMATCHES)|MISS|{HAROLD}
    assert {m["row"] for m in view.values() if m["comparison_basis"]=="seven_digit_zero_padded_lead"}==PADDED
    assert not any(m["shared_identifier"] for m in view.values())
    matches={}
    for c in _verified_scan(archive,index,ARMY_BULK_SHA256)[0]:
        if v:=view.get((c.source_record_id,c.person_id)):
            assert v["row"] not in matches
            matches[v["row"]] = c.alignment,c.entry_date_code,c.occupation_code,c.card_layout,c.birth_year_code,c.nativity_code
            if v["row"] in CARDS:
                assert c.army_name==CARDS[v["row"]][2]
    context = {PETER:("21","O0"),THOMAS:("19","22"),OTTO:("13","22"),JOSEPH:("23","53")}
    assert matches==({r:("name_agrees",v[0],v[1],v[3],*context[r]) for r,v in CARDS.items()}
                     | MISMATCHES | {HAROLD:("name_agrees","290339","999",ENTRY,"99","32")})
    probes={}
    for r,last,first,mi,suffix,protected in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,
        suffix,serial_number_normalized FROM source_records WHERE box_number=? ORDER BY 1""",(BOX,)):
        probes[str(r)] = NameProbe(tuple(_tokens(" ".join(filter(None,(last,first,mi,suffix))))),protected or "",True)
    probes.update({"19-variant":NameProbe(("ROSSETTI","GIUSEPPE"),require_all_tokens=False),
                   "20-variant":NameProbe(("ROSETTI","STEPHEN","O")),
                   "30-variant":NameProbe(("ROSWALL","TOIVO","D")),
                   "17-variant":NameProbe(("ROSSER","CLARENCE","B"))})
    hits = scan_name_leads(archive,probes)
    assert tuple(len(hits[str(r)]) for r in ROWS)==(1,1,0,0,1,0,1,1,1,0,1,0,1,0,0,1,0,0,4,2)
    assert not any(hits[k] for k in probes if k.endswith("-variant"))
    assert hits["26"][0].digit_differences==1 and hits["26"][0].entry_code=="260646"
    c, = hits["20"]
    assert (c.entry_code,c.occupation_code,c.card_layout,c.birth_year_code)==("160141","105",ENTRY,"18")


def documents():
    idx,army,tech,code = official()
    docs = [dict(index_doc(idx,P,PAGE,16,BOX),locator="Printed p. 401, rows 16–35; Box 662"),
            dict(index_doc(idx,P,400,29,660),key=P+"index400",locator="Printed p. 400 row 29; separate Box 660 Rosetti filing"),
            dict(army,key=P+"army",locator="Exact-field comparisons and bounded literal and variant name checks; protected fields withheld"),
            dict(tech,key=P+"tech",locator="Images 45–46; Army intake dates and civilian occupation fields")]
    docs += [dict(code,key=P+f"code{i}",stable_url=code["stable_url"]+f"#page={i}",
                  locator=f"Physical image {i}; civilian occupation groups") for i in (171,173,178,304)]
    for k,url,title,by,repo,date,locator,quality in (
        ("vlm","https://www.vlm.cem.va.gov/STEPHENOROSSETTI/209DC","Stephen O. Rossetti",None,"VA Veterans Legacy Memorial",
         None,"209DC; Army service, birth cohort and burial rank; no direct OSS filing crosswalk",A),
        ("obit-otto","https://www.legacy.com/us/obituaries/mycentraljersey/name/otto-rossmeyer-obituary?id=6634123","Otto Rossmeyer obituary",
         None,"MyCentralJersey / Legacy","2014","Career paragraphs: Army OSS service and businesses without start dates",C),
        ("nebraska","https://digitalcommons.unmc.edu/mdtheses/544/","Peripheral vascular diseases; special reference to non-surgical treatment",
         "Harold R. Rossmiller","University of Nebraska Medical Center DigitalCommons","1937","M.D. Theses 544, College of Medicine; catalog record only",B),
        ("medcatalog","https://digitalcommons.unmc.edu/bulletin_com/27/","Annual Catalog of the College of Medicine, 1936–1937",
         "University of Nebraska College of Medicine","University of Nebraska Medical Center DigitalCommons","1936","Catalog record confirms the contemporary institutional name; full text access blocked",B),
        ("nps","https://www.nps.gov/articles/instructing-for-dangerous-missions.htm","Instructing for Dangerous Missions",
         "John Whiteclay Chambers II","National Park Service",None,"Section on camp leadership staffs; medical officer Capt. Harold Rossmiller, summer 1942",B),
        ("fs40bio","https://afsa.org/sites/default/files/fsj-1940-03-march_0.pdf#page=44","The Foreign Service Journal, March 1940",
         None,"American Foreign Service Association","1940-03","PDF image 44, new officer biographical notice; Colgate and Georgetown dates",C),
        ("fs40post","https://afsa.org/sites/default/files/fsj-1940-09-september_0.pdf#page=38","The Foreign Service Journal, September 1940",
         None,"American Foreign Service Association","1940-09","PDF image 38, appointments and transfers; Rossow assigned as vice consul at Vancouver",C),
        ("fs43","https://afsa.org/sites/default/files/fsj-1943-06-june_0.pdf#page=58","The Foreign Service Journal, June 1943",
         None,"American Foreign Service Association","1943-06","PDF image 58, roster listing Robert Rossow Jr. in Panama, not an assignment or transfer order",C),
        ("fs47","https://afsa.org/sites/default/files/fsj-1947-07-july_0.pdf#page=44","The Foreign Service Journal, July 1947",
         None,"American Foreign Service Association","1947-07","PDF image 44, Rossow notice; officer commission, posts, prior schooling and WWII grade",C),
        ("balliol","https://archives.balliol.ox.ac.uk/History/rhodes1.asp","Rhodes Scholars at Balliol College",
         None,"Balliol College Archives",None,"1936 cohort; named US Rhodes scholar Walt Rostow",B),
        ("lat","https://www.latimes.com/archives/la-xpm-2003-feb-15-me-rostow15-story.html","Walt Rostow, 86; Top Advisor on Vietnam",
         None,"Los Angeles Times","2003-02-15","Early career biography: Yale degrees, Balliol, Columbia and WWII OSS",C),
        ("wilson","https://acrosskarman.wilsoncenter.org/walt-rostow","Walt Rostow",
         None,"Wilson Center",None,"Opening academic chronology; Yale, Balliol and Columbia before wartime service",B),
        ("lbj","https://discoverlbj.org/item/bio-rostoww","Rostow, W. W. (Walt Whitman), 1916–2003",
         None,"LBJ Presidential Library",None,"Existing biographical citation and wartime OSS chronology; public item did not reopen during this pass",B),
        ("colbudget","https://www.irwincollier.com/category/columbia/page/5/","Salary Structure of Economics Staff at Columbia and Barnard, 1941–42",
         "Columbia University Department of Economics","Columbia University Libraries; public transcription by Irwin Collier","1941",
         "Department of Economics Collection, Box 3, budget folders 1940–41 and July 1941–June 1942; instructor line; historical pay omitted",B),
        ("colletter","https://www.irwincollier.com/columbia-economics-department-in-wwii-excerpt-from-letter-to-president-butler-nov-1942/",
         "Columbia economics department budget letter to President Butler","Robert Murray Haig","Columbia University Archives; public transcription by Irwin Collier",
         "1942-11-30","Central Files, Box 386, Haig folder July 1942–January 1943; named college instructors and wartime work",B),
    ):
        docs.append(source(P+k,url,title,by,repo,date,locator,quality))
    return docs


def roles(row):
    if row==STEPHEN:
        return [
            result("army","U.S. Army","Army entry; initial unit unknown","military_assignment","high",A,"Army intake January 16, 1941",EARLY,
                   "The Army card identified with Stephen O. Rossetti dates entry to January 16, 1941.",
                   "The card and memorial support a prior Army pathway but not the exact unit or OSS transfer.",
                   ("army","vlm"),start="1941-01-16"),
            result(None,None,"General office clerk category","unknown","high",A,"Civilian category at January 1941 intake",EARLY,
                   "The Army card classifies Rossetti under the general office clerk occupation group.",
                   "The category does not name a business, government office, or exact prior job.",
                   ("army","code171"),("vlm",)),
        ]
    if row==ROBERT:
        return [
            result("colgate","Colgate University","Student","student","high",C,"1935–1936",EARLY,
                   "The contemporary biographical notice lists Rossow’s attendance at Colgate from 1935 to 1936.",
                   "Separate from the later Georgetown degree; no employment is established.",("fs40bio","fs47"),start="1935",end="1936"),
            result("georgetown","Georgetown University, School of Foreign Service","Student; B.S. in Foreign Service","student","high",C,
                   "1936–1939; degree in 1939",EARLY,
                   "The Foreign Service Journal names Georgetown’s School of Foreign Service and his B.S. degree.",
                   "His student status is separate from the 1940 State appointment.",("fs40bio","fs47"),start="1936",end="1939",
                   location=("Washington","District of Columbia","United States")),
            result("state","Foreign Service","Vice consul, Vancouver","government_assignment","high",C,"Assignment announced by September 1940",EARLY,
                   "The September 1940 journal lists Rossow’s vice consul assignment at Vancouver.",
                   "This is a documented earlier posting, not a presumed last State posting or an immediate transfer into OSS.",
                   ("fs40post","fs47"),start="1940",location=("Vancouver","British Columbia","Canada")),
        ]
    if row==WALT:
        return [
            result("yale","Yale University","Undergraduate; bachelor’s degree","student","high",B,"Bachelor’s degree in 1936",EARLY,
                   "Biographical accounts place Rostow’s bachelor's degree at Yale in 1936.",
                   "The education does not establish a Yale teaching appointment.",("lat","wilson"),end="1936",location=("New Haven","Connecticut","United States")),
            result("balliol","Balliol College, Oxford","Rhodes scholar","student","high",B,"1936–1938",EARLY,
                   "Balliol lists Rostow as a 1936 Rhodes Scholar; biographical sources place him there through 1938.",
                   "This is earlier study at Balliol, not the Oxford teaching he did later.",
                   ("balliol","lat"),("wilson",),start="1936",end="1938",location=("Oxford",None,"United Kingdom")),
            result("yale","Yale University","Graduate student; doctorate","student","high",B,"Doctorate in 1940",EARLY,
                   "Rostow returned to Yale after Balliol and received a doctorate in 1940.",
                   "Degree and year are distinct from his 1936 undergraduate record and Columbia employment.",
                   ("lat","wilson"),end="1940",location=("New Haven","Connecticut","United States")),
        ]
    if row not in CARDS:
        return []
    raw,code,_,_,codepage,label = CARDS[row]
    date = historical_entry_date(raw)
    grade,basis = ("high",EARLY) if row==THOMAS else ("medium",OPEN)
    return [
        result("army","U.S. Army","Army entry (unit unknown)","military_assignment",grade,A,"Recorded Army entry date",basis,
               f"The matching Army card records entry on {date}.","The Army card does not establish a unit or dated transfer into OSS.",
               ("army","tech"),start=date),
        result(None,None,label,"student" if row==JOSEPH else "unknown",grade,A,"Civilian category at Army intake",basis,
               f"The matching Army card records category {code}: {label}.",
               "The category is not a named employer, school, dated payroll or direct predecessor.",
               ("army",f"code{codepage}")),
    ]


def revise(db,b,akey,ckey,org_key,match,statement,timing,support,context=(),**changes):
    q=db.execute("SELECT * FROM affiliations WHERE affiliation_id=?",(_stable_id("affiliation",akey),))
    old=dict(zip((c[0] for c in q.description),q.fetchone(),strict=True))
    old.update(changes)
    for k in ("affiliation_id","organization_id","created_at","updated_at"):
        old.pop(k)
    b["affiliations"].append(dict(old,key=akey,organization_key=P+org_key,research_notes=timing))
    b["claims"].append(dict(key=ckey,person_id=old["person_id"],affiliation_key=akey,
        claim_type="last_civilian_pre_service" if old["last_civilian_pre_service"] else "other_pre_oss_affiliation",
        claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=match,
        temporal_assessment=timing,match_notes=match,source_quality=old["source_quality"],
        claim_confidence=old["claim_confidence"],publication_status=old["publication_status"],
        sources=[dict(source_key=P+s) for s in support]+[dict(source_key=P+s,support_type="context_only") for s in context]))


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    compare_scope(db,archive)
    doc = documents()
    orgs = [existing_org(db,P+key,oid) for key,oid in (
       ("army",ARMY_ID),("colgate","eef2b268-6ed2-5e7d-acf4-5e89cb45be91"),
       ("georgetown","b9d4129e-c34a-5bf9-b43c-2452b39b0d53"),
       ("yale","918dedde-f9d1-5db1-8304-5c218a06b9b5"),("balliol","39cf8038-aaed-5f42-913a-e714d2527be1"),
    )]
    for k,v in (("columbia","walt-rostow-columbia-instructor"),("state","robert-rossow-state-b823")):
        oid,=db.execute("SELECT organization_id FROM affiliations WHERE affiliation_id=?",(_stable_id("affiliation",v),)).fetchone()
        orgs.append(existing_org(db,P+k,oid))
    orgs.append(dict(key=P+"nebraska",canonical_name="University of Nebraska College of Medicine",
        historical_name="University of Nebraska College of Medicine",organization_type="medical school",
        sector="academia_and_research",city="Omaha",state_or_region="Nebraska",country="United States",
        normalization_notes="Contemporary historical catalog name. UNMC DigitalCommons is the modern digital repository, not a 1937 employer."))
    cases = {r:(name,BOX,old,n,H if r in (STEPHEN,DOCTOR) else identity,status,None,match,
                f"Box 662: {follow}",refs,roles(r))
             for r,(name,_,old,n,identity,status,match,follow,refs) in ROWS.items()}
    b=assemble(db,started,completed,doc,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE,access_date=DATE)
    ids={}
    leads={CLARENCE,LAWRENCE,HAROLD,DOMINIC,TOVIO,CECIL,34,35}
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        ids[r]=a["person_id"]
        a.update(query_variant_type="box662_documentary_review",
             query_text=f"{cases[r][0]}: literal and variant name, archival work histories and wartime service; "
                        + "; ".join(cases[r][9]),candidate_sources_rejected=int(r in leads),
             rejection_reasons=cases[r][7])
    for u in b["person_updates"]:
        if u["person_id"]==ids[STEPHEN]:
            u.update(possible_duplicate_group=GROUP,archival_review_priority="high")
    # Review the possible other filing, without transferring claims or changing
    # its immutable printed fields, role, or person identifier.
    peer_cases={29:("Stephen O Rosetti",660,ARCHIVE,4,U,ID,None,ROSETTI_NOTE,
        "Compare both personnel folders and the original officer field before considering any link.",("vlm","army","index"),[])}
    peer=assemble(db,started,completed,doc,orgs,peer_cases,prefix=P+"neighbor-",reviewer=REVIEWER,page=400,access_date=DATE)
    peer_update,=peer["person_updates"]
    assert peer_update["person_id"]==NEIGHBOR
    peer_update.update(possible_duplicate_group=GROUP,archival_review_priority="high")
    peer_attempt,=peer["research_attempts"]
    peer_attempt.update(query_variant_type="cross_box_possible_duplicate",sources_reviewed=4,
        query_text="Stephen O Rosetti / Rossetti: compare printed p. 400, row 29 with p. 401, row 20, VA memorial and Army name lead",
        candidate_sources_rejected=1,rejection_reasons=ROSETTI_NOTE)
    b["person_updates"].append(peer_update)
    b["research_attempts"].append(peer_attempt)
    revise(db,b,"walt-rostow-columbia-instructor","claim-rostow-last-civilian-columbia","columbia",WALT_MATCH,
        "Columbia University was Rostow’s last documented civilian employer before wartime service; the 1941–1942 budget lists him as an economics instructor.",
        "The November 30, 1942 department letter already lists him in war work in Washington. The records do not establish the date Columbia payroll stopped or identify a separate pre-OSS federal employer.",
        ("colbudget","colletter","lat"),("wilson",),end_date=None,
        date_precision="From 1940; listed in 1941–1942 budget; exact end and transfer dates unknown")
    revise(db,b,"robert-rossow-state-b823","prewar-robert-rossow-state-b823","state",ROBERT_MATCH,
        "The June 1943 Foreign Service Journal lists Robert Rossow Jr. in Panama.",
        "This is a separately documented wartime posting, not proof of uninterrupted tenure from 1940 or of an immediate OSS transition. The earlier Vancouver appointment is listed separately.",
        ("fs43","fs47"),start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
        date_precision="Listed in June 1943; exact assignment and OSS dates unknown",city=None,state_or_region=None,country="Panama")
    revise(db,b,"harold-r-rossmiller-unmc-student-b823","prewar-harold-r-rossmiller-unmc-b823","nebraska",DOCTOR_MATCH,
        "Harold R. Rossmiller submitted an M.D. thesis through the University of Nebraska College of Medicine in 1937.",
        "The thesis record documents study and the historical catalog identifies the college. Neither documents a civilian hospital job, postdoctoral appointment, or the date he entered military service.",
        ("nebraska","nps"),("medcatalog",),organization_name_as_found="University of Nebraska College of Medicine",
        identity_confidence=H,claim_confidence="high",publication_status="published",end_date=None,
        date_precision="Thesis dated 1937; admission and graduation dates not proved")
    for row,key,text_,match,quality,refs in (
        (STEPHEN,"identity-stephen-o-rossetti-b822",
         "Army and VA records support a high-confidence identification of the double-t Stephen O. Rossetti filing.",
         STEPHEN_MATCH,A,("index","army","vlm")),
        (DOCTOR,"identity-harold-r-rossmiller-b823",
         "The medical thesis author is a high-confidence match to indexed Harold R. Rossmiller.",
         DOCTOR_MATCH,B,("index","nebraska","nps")),
    ):
        b["claims"].append(dict(key=key,person_id=ids[row],claim_type="identity",claim_text=text_,
            evidence_paraphrase=match,identity_match_assessment=match,
            temporal_assessment="The records agree on the broad sequence but do not date the actual OSS transfer.",
            match_notes=ROWS[row][7],source_quality=quality,claim_confidence="high",publication_status="published",
            sources=[dict(source_key=P+r) for r in refs]))
    for r in sorted(leads):
        match,follow=ROWS[r][6:8]
        conflict=r in MISMATCHES
        b["claims"].append(dict(key=f"{P}identity-{r}",person_id=ids[r],claim_type="identity",
            claim_text=match,evidence_paraphrase=match,identity_match_assessment=match,match_notes=follow,
            temporal_assessment="No earlier civilian role or military posting is attributable from these candidates.",
            source_quality=A,claim_confidence="conflicting" if conflict else "low",
            publication_status="conflicting" if conflict else "withheld_low_confidence",
            sources=[dict(source_key=P+"index",locator_override=f"Printed p. 401, row {r}"),dict(source_key=P+"army")]))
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
