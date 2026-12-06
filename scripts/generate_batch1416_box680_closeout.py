"""Document Box 680's civilian and military timelines without merging printed variants."""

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
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, EARLY, ENTRY, OPEN

P, BOX, DATE = "b1416-box680-", 680, "2026-12-06"
OUT = ROOT / f"research/evidence-box680-closeout_batch-1416_{DATE}.json"
REVIEWER = "Before OSS: Box 680 Army crosswalk, oral testimony and dated employers"
F,H,U,X,AMB = "confirmed","high_confidence","unresolved","conflicting","ambiguous"
ID,CONFLICT,OCC,PRE,VERIFIED = ("needs_identity_review","conflicting_sources","occupation_only_found",
                                "documented_prewar_employer_found","verified_employer_found")
SAWYER = ("The named OSS file, the archivist's dated 1943 Army and 1944 transfer account, and independent Smithsonian testimony identify Charles Henry Sawyer. "
          "An Army memorandum cited by NARA gives the same protected field as the neighboring W filing, but the H filing prints no field. The two source records remain separate.")
SAWYER_W = ("The PDF prints Charles W. Sawyer. Its full protected field selects an Army card for Charles H. Sawyer and agrees with a wartime Army memorandum cited "
            "by NARA for Charles Henry Sawyer. The June 21, 1943 Army entry also agrees. This may be a filed variant or an erroneous field; the signed W filing has not "
            "been checked, and Charles H.'s employers are not assigned to this record.")
SCAIFE = ("The uncommon full name Alan Magee Scaife in a contemporary business notice and a Carnegie institutional wartime roster agrees with the initialized "
          "Scaiff filing. The roster dates a military observation, not a commission date or the end of the Gulf Oil position.")
SCAMP = ("The wartime OSS interview and correspondence agree on Vincent J. Scamporino and his prewar legal occupation. Trinity identifies Vincent James and his "
         "pre-appointment correspondence. Middletown and Wesleyan records document a brief practice with Emilio Daddario in the 1942 period without naming a firm.")
SCARIANO = ("The Illinois legislative memorial identifies Anthony Scariano as an Army OSS officer. His recorded University of Illinois Springfield memoir agrees on "
            "his earlier studies, December 1942 Army entry, and eventual OSS service. A literal Army card agrees on the entry month, but its enlisted field cannot be "
            "equated with the shorter officer field. The memoir separates prewar Washington jobs from his return to the same institutions after the war.")
PAIR = "scaravelaci-scarveliaci-b842"
PAIR_NOTE = ("The adjacent Pantelli Scaravelaci and Pateli Scarveliaci filings are already grouped for review. Only Pantelli's full field agrees with a literal Army card. "
             "Nothing in that match assigns the same given name, employer, or work category to the unnumbered Pateli entry.")

# The last two fields are the reviewed outcome and specific next action.
ROWS = {
 (410,28):("William A Sawhill","CPL",ARCHIVE,2,H,TEMPORAL,("code170",),None,
    "The exact field selects one of two initialized names. The card's actors-and-actresses category does not identify an employer, production, or precise role.",
    "Find a named production or employer and the first service posting; the other Sawhill card is not attributed."),
 (410,29):("Charles H Sawyer","",VERIFIED,2,F,VERIFIED,("sawyer","sawyer-oral","sawyer-aas"),["Charles Henry Sawyer"],SAWYER,
    "Check both original filings without merging them. Obtain separately dated museum appointment and Army assignment papers."),
 (410,30):("Charles W Sawyer","PFC",ID,2,X,CONFLICT,("sawyer","index"),None,SAWYER_W,
    "Compare the signed W jacket and the H dossier at NAID 2185148. Keep the printed W and do not import H's affiliations here."),
 (410,31):("John F Sawyer","LT",ARCHIVE,2,U,ID,(),None,
    "Six initialized Army leads are not bridged to this unnumbered lieutenant filing or to a dated commission.",
    "Find the signed commission and a known service branch before assigning a candidate's work."),
 (410,32):("William L Sawyer","CAPT",ARCHIVE,2,U,ID,(),None,
    "Eleven literal Army candidates do not supply the shorter indexed field or an independent commission link.",
    "Find the original captain appointment and first organization before assigning earlier civilian work."),
 (410,33):("Issaac W Saxow","T-5",ARCHIVE,2,U,ARCHIVE,(),None,
    "The printed forename is Issaac. The exact field misses and the spelling Isaac is only a search lead, not evidence of an alias.",
    "Check the original signature and grade; obtain a second dated identifier."),
 (410,34):("Homer E Sayas","",ARCHIVE,2,U,ARCHIVE,(),None,
    "No comparable field or independent contemporary appointment identifies this ungraded filing.",
    "Search the signed name and workplace history from the jacket."),
 (410,35):("Monteor M Sayce","SGT",ARCHIVE,2,U,ARCHIVE,(),None,
    "The PDF clearly prints Monteor. The padded Army field missed; a similar given name is not an identity link.",
    "Compare the signed original and dated military or civilian documents."),
 (410,36):("Roger G Sayers","PVT",ID,2,X,CONFLICT,(),None,
    "The complete field belongs to a different name. The earlier identity conflict remains; no literal corroboration was found.",
    "Compare original signatures and protected fields. Withhold the other person's occupation and intake."),
 (410,37):("Kenneth L Sayre","T-5",ARCHIVE,2,H,TEMPORAL,("code174",),None,
    "The exact field selects one of two initialized Army records. The grouped machine-shop code names no shop or industry.",
    "Find a dated employer and the first assignment before attempting OSS sequence."),
 (410,38):("Frank P Scaffidi","PFC",ID,2,X,CONFLICT,(),None,
    "The full field belongs to a materially different name. One of two literal candidates differs by one digit and has the same intake date; no independent personal record bridges it.",
    "Compare the signed jacket and the near-field candidate before attributing its civilian category."),
 (410,39):("Alan M Scaiff","LT COL",VERIFIED,3,H,PRE,("gulf-news","scaife-cmu"),["Alan Magee Scaife"],SCAIFE,
    "Find employment end and Army appointment records to establish any immediate change from Gulf Oil. Preserve the press date as an observation, not start of continuous service."),
 (410,40):("Gerard Scala","PVT",ARCHIVE,2,U,ID,(),None,
    "Two literal Army leads have no comparable protected field or independent posting to corroborate either one.",
    "Check the signed identity and first posting; do not transfer the adjacent Scala records."),
 (410,41):("Joseph Scala","T-5",ARCHIVE,2,H,TEMPORAL,("code174",),None,
    "The exact field selects one of three literal names. A driver category does not identify employer or vehicle.",
    "Find a signed employment or transfer record and distinguish Joseph A. Scala, the adjacent officer."),
 (410,42):("Joseph A Scala","2ND LT",ARCHIVE,2,U,ID,(),None,
    "The shorter field misses. One literal enlisted card does not establish this commission.",
    "Compare original branch and appointment documents rather than using the adjacent T-5."),
 (410,43):("Dorothy M Scammon","CAF-5",ARCHIVE,2,U,ARCHIVE,("census",),None,
    "A postwar Statistical Abstract credits a matching initialized name, but does not link this person to the 1940s OSS appointment or an earlier job.",
    "Seek signed dates and prewar institutional sources; do not project the later compilation role backward."),
 (410,44):("Vincent J Scamporino","",OCC,2,F,OCC,("hoover","fdr","trinity","trinity-letters","council","wesleyan"),["Vincent James Scamporino"],SCAMP,
    "Find a period law-office directory or partnership record and final appointment letter. The completed application is not paid War Department work."),
 (410,45):("Frank L Scandura","CPL",ARCHIVE,2,H,TEMPORAL,("code171","artillery"),None,
    "The exact name and protected field agree on December 1942 intake. The artillery roster contains a literal name, but supplies no separate field or dated bridge to this person.",
    "Find original assignment papers and the office-machine employer; do not assign a unit merely from a roster name."),
 (410,46):("Frank Scanlin Jr.","SGT",ARCHIVE,2,U,ARCHIVE,(),None,
    "The exact field and literal suffixed probe miss. Neither a spelling variant nor an earlier job was corroborated.",
    "Find signed suffix and original papers, then compare a dated unit source."),
 (411,1):("Edward F Scannell","CPL",ARCHIVE,1,H,TEMPORAL,("code171",),None,
    "The full field and name agree on a March 1945 Army intake. The record does not establish whether that late intake preceded OSS or identify the bookkeeping-machine workplace.",
    "Find the employer and initial OSS appointment; do not infer an intake-to-OSS sequence."),
 (411,2):("Raymond B Scantz","PFC",ID,1,AMB,ID,(),None,
    "The initialized name did not yield a safely linked Army lead. Schantz is a search spelling; published namesakes do not bridge the filing.",
    "Check the signed name and field before assigning a different spelling or a workplace."),
 (411,3):("Albert T Scaramucci","1ST LT",ARCHIVE,3,U,ARCHIVE,(),None,
    "The shorter Army comparison and bounded literal probe miss; no separately dated branch or employer was found for the officer.",
    "Inspect the original commission; keep the other possible Scaramucci profile separate."),
 (411,4):("Pantelli Scaravelaci","PVT",ARCHIVE,1,H,TEMPORAL,("code174","index411"),None,PAIR_NOTE,
    "Identify the fireman's exact work and employer, then compare both signed jackets. Do not infer a city fire department."),
 (411,5):("Michael A Scardamaglia","PFC",ARCHIVE,1,H,TEMPORAL,("code175",),None,
    "The complete field and initialized name agree on April 1943 intake. The manufacturing foreman code names no industry or firm.",
    "Locate the named manufacturing workplace and any dated Army assignment or OSS transfer."),
 (411,6):("Anthony Scariano","1ST LT",ARCHIVE,2,H,PRE,
    ("memoir","uis","scariano-house","scariano-senate","illini","geosurvey","burnham","capitol"),None,SCARIANO,
    "Find the original Marine and Army records and first OSS posting. Civilian activities overlapped; their exact last end dates are not established."),
 (411,7):("James J Scaringi","PFC",ARCHIVE,1,H,TEMPORAL,("code174",),None,
    "The complete field and literal name agree on November 1942 intake. The textile and apparel service category does not identify an establishment.",
    "Find a dated laundry or related workplace and the first military posting."),
 (411,8):("Anthony J Scarlati","CPL",ARCHIVE,1,U,ARCHIVE,(),None,
    "No exact or initialized Army bridge was attributable. Other nearby Scar- entries are distinct.",
    "Recover the signed name and wartime posting, then identify earlier work."),
 (411,9):("Pateli Scarveliaci","",ID,1,AMB,ID,("index411",),None,PAIR_NOTE,
    "Compare the original unnumbered appointment with Pantelli's jacket. Do not migrate the latter's Army occupation or normalize the printed name into it."),
 (411,10):("Emery M Scates","CAF-4",ARCHIVE,1,U,ARCHIVE,("education",),None,
    "A postwar federal directory gives a surname lead for education research but does not corroborate this initialized wartime filing or earlier occupation.",
    "Obtain signed civilian appointment and a contemporary earlier workplace source."),
 (411,11):("John J Scattoreggio","PFC",ARCHIVE,1,H,TEMPORAL,("code171",),None,
    "Full-field and literal-name Army evidence agree on April 1943 intake. The stenographer or typist group names no organization.",
    "Find an earlier employer and dated service posting; do not project later records backward."),
}
CARDS = {
 (410,28):("name_agrees","240442","002"),(410,30):("middle_disagreement","210643","004"),
 (410,36):("name_conflict","240443","992"),(410,37):("name_agrees","090742","678"),
 (410,38):("name_conflict","250543","992"),(410,41):("name_agrees","241142","736"),
 (410,45):("name_agrees","021242","125"),(411,1):("name_agrees","080345","102"),
 (411,4):("name_agrees","060843","770"),(411,5):("name_agrees","020443","591"),
 (411,7):("name_agrees","271142","757"),(411,11):("name_agrees","230443","137"),
}
SHORT = {(410,32),(410,35),(410,42),(411,3),(411,6)}
MISSES = {(410,33),(410,46)}
LITERAL = {(410,28):2,(410,29):4,(410,30):4,(410,31):6,(410,32):11,(410,37):2,(410,38):2,
 (410,40):2,(410,41):3,(410,42):1,(410,44):1,(410,45):1,(411,1):1,(411,4):1,(411,5):1,
 (411,6):1,(411,7):1,(411,11):1}
CODES = {(410,28):(170,"Actors and actresses category"),(410,37):(174,"Machine-shop and related work, not elsewhere classified"),
 (410,41):(174,"Bus, taxi, truck or tractor driver category"),(410,45):(171,"Office-machine operators category"),
 (411,1):(171,"Bookkeeping-machine operators category"),(411,4):(174,"Firemen other than process firemen category"),
 (411,5):(175,"Manufacturing foremen category"),(411,7):(174,"Laundry, cleaning, dyeing or garment pressing category"),
 (411,11):(171,"Stenographers and typists category")}


def verify(db,archive):
    actual=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),
        coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert actual==[(*key,*v[:2],"","230/86/40/02") for key,v in ROWS.items()]
    ids,review=plan(db,410,411,True)
    selected={k:(r["page"],r["row"]) for k,r in review.items() if (r["page"],r["row"]) in ROWS}
    assert set(selected.values())==set(CARDS)|SHORT|MISSES
    assert all(not review[k]["shared_identifier"] and review[k]["comparison_basis"]==
        ("seven_digit_zero_padded_lead" if a in SHORT else "exact_eight_digit") for k,a in selected.items())
    found={}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        if key:=selected.get((card.source_record_id,card.person_id)):
            assert key not in found and card.card_layout==ENTRY
            found[key]=(card.alignment,card.entry_date_code,card.occupation_code)
            if key==(410,30):
                assert tuple(_tokens(card.army_name))==("SAWYER","CHARLES","H") and card.birth_year_code=="06"
    assert found==CARDS
    probe_rows=db.execute("""SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial,
       suffix,coalesce(serial_number_normalized,'') FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    probes={}
    for rows in (probe_rows[:15],probe_rows[15:]):
        scan={f"{p}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),field,True)
              for p,r,s,f,m,x,field in rows}
        probes.update({tuple(map(int,k.split(":"))):v for k,v in scan_name_leads_bounded(archive,scan).items()})
    assert not any(r.saturated for r in probes.values())
    assert {k:len(v.leads) for k,v in probes.items() if v.leads}==LITERAL
    assert sorted((a.digit_differences,a.entry_code) for a in probes[(410,38)].leads)==[(1,"250543"),(8,"231040")]
    assert [x.entry_code for x in probes[(411,6)].leads]==["171242"]


def sources(b841,b842):
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,410,28,BOX),locator="Printed p. 410, Box 680, rows 28–46; location 230/86/40/02"),
        dict(index_doc(idx,P,411,1,BOX),key=P+"index411",locator="Printed p. 411, Box 680, rows 1–11; location 230/86/40/02"),
        dict(army,key=P+"army",locator="Box 680 exact comparisons and bounded literal checks; protected fields withheld"),
        dict(tech,key=P+"tech",locator="PDF images 44–46: Army entry and civilian occupational category")]
    for pg,label in ((170,"actors and actresses"),(171,"clerical, machine-operator and shorthand groups"),
                     (174,"machine-shop, driver, non-process firemen, garment services"),(175,"manufacturing foremen")):
        docs.append(dict(code,key=P+f"code{pg}",stable_url=code["stable_url"]+f"#page={pg}",locator=f"PDF image {pg}: {label}"))
    for alias,k,old in (
        ("sawyer","nara-charles-h-sawyer-b841",b841),("gulf-news","broadcasting-scaife-b841",b841),
        ("scaife-cmu","cmu-mellon-news-scaife-b841",b841),("hoover","hoover-scamporino-b841",b841),
        ("fdr","fdr-mcgregor-savoldi-scamporino-b841",b841),("scariano-house","illinois-house-scariano-b842",b842),
        ("scariano-senate","illinois-senate-scariano-b842",b842),("uis","uis-oral-history-scariano-b842",b842)):
        doc,=(d for d in old["sources"] if d["key"]==k)
        if alias=="sawyer":
            doc=dict(doc,locator="Career and accession account; footnotes 1 and 9 cite personnel file and the Army memorandum")
        docs.append(dict(doc,key=P+alias))
    extra=(
     ("sawyer-oral","https://www.aaa.si.edu/collections/interviews/oral-history-interview-charles-henry-sawyer-12927",
      "Oral history interview of Charles Henry Sawyer","Charles Henry Sawyer and Thelma Newman",
      "Archives of American Art, Smithsonian Institution","1977-01-25","Opening career summary; Phillips Academy and Worcester dates",B),
     ("sawyer-aas","https://www.americanantiquarian.org/sites/default/files/proceedings/44539607.pdf#page=2",
      "Charles Sawyer memorial","American Antiquarian Society","Proceedings of the American Antiquarian Society",None,
      "Printed pp. 193–194; early training, invitation to Addison by 1930, and Worcester appointment",B),
     ("trinity","https://trinitywatkinson.libraryhost.com/repositories/3/resources/24",
      "Vincent J. Scamporino papers","Watkinson Library and College Archives","Trinity College",None,
      "Biographical note; Boston University law degree in 1934 and civilian law practice before OSS",B),
     ("trinity-letters","https://trinitywatkinson.libraryhost.com/repositories/3/resources/24/collection_organization",
      "Vincent J. Scamporino papers: collection organization","Watkinson Library and College Archives","Trinity College",None,
      "May–September 1942 War Department application correspondence; application rather than employment",B),
     ("council","https://middletown.granicus.com/MetaViewer.php?clip_id=2946&meta_id=107951&view_id=2#page=8",
      "Middletown Common Council regular meeting, July 1, 2024","City of Middletown Common Council","City of Middletown","2024-07-01",
      "Printed p. 8, historical commemoration; brief law practice with Emilio Q. Daddario",B),
     ("wesleyan","https://archives.wesleyan.edu/repositories/2/resources/279",
      "Emilio Q. Daddario congressional papers","Wesleyan University Special Collections & Archives","Wesleyan University",None,
      "Biographical chronology; Middletown practice from summer 1942; Army entry in 1943",B),
     ("memoir","https://www.yumpu.com/en/document/view/22997839/anthony-scariano-memoir-university-of-illinois-springfield",
      "Anthony Scariano memoir, Volume I","Anthony Scariano; interviewers Frank J. Waggoner and Cullom Davis",
      "University of Illinois Springfield Archives and Special Collections (transcript mirror)","1980–1984",
      "Session 2: Illinois college and Champaign jobs, Capitol Police appointment, Washington studies, Quantico and December 1942 draft",B),
     ("geosurvey","https://library.isgs.illinois.edu/pubs/pdfs/circulars/c578.pdf#page=63",
      "Illinois State Geological Survey history","Illinois State Geological Survey","Illinois State Geological Survey",None,
      "PDF image 63; historic agency context for the Urbana survey, not an individual personnel record",B),
     ("burnham","https://digital.library.illinois.edu/items/4fc16bf0-1eab-0134-1d73-0050569601ca-0",
      "Julia F. Burnham City Hospital","University of Illinois Library","University of Illinois Digital Collections",None,
      "Historical entity name and Champaign location; does not itself identify an employee",B),
     ("illini","https://illinimedia.org/digital-archives-2/","Daily Illini digital archives","Illini Media","Illini Media",None,
      "Institutional description of the newspaper archive; confirms the publication as distinct from the university employer",B),
     ("capitol","https://www.uscp.gov/mission-history","Mission & History",
      "United States Capitol Police","United States Capitol Police",None,"Historical office context; not a personnel roster",A),
     ("census","https://www2.census.gov/library/publications/1964/compendia/statab/85ed/1964-01.pdf#page=2",
      "Statistical Abstract of the United States, 1964","Bureau of the Census","U.S. Department of Commerce","1964",
      "PDF image 2, Dorothy M. Scammon as compilation staff; postwar lead only",A),
     ("education","https://upload.wikimedia.org/wikipedia/commons/2/29/Education_Directory_1955-1956_%28IA_educationdirecto00unse_4%29.pdf#page=9",
      "Education Directory, 1955–1956","U.S. Office of Education","U.S. Government Printing Office","1955",
      "PDF image 9; postwar Scates surname lead, not an earlier position",A),
     ("artillery","https://www.marshallfoundation.org/wp-content/uploads/2014/06/THE-374th-FIELD-ARTILLERY-Donated-by-Tom-H-Kelly_opt.pdf#page=182",
      "The 374th Field Artillery","374th Field Artillery","George C. Marshall Foundation digital copy",None,
      "PDF image 182, literal name; candidate unit without an independent field match",B),
    )
    docs.extend(source(P+k,*v) for k,*v in extra)
    return docs


def scariano_roles():
    urb=(None,"Illinois","United States")
    dc=("Washington","District of Columbia","United States")
    testimony=("memoir",)
    review=("uis","scariano-house")
    return [
      result("nya","National Youth Administration","Student typing work","government_assignment","high",B,
        "After returning to Chicago high school in 1936, before college",EARLY,
        "Scariano recalls paid typing work through the National Youth Administration after his return to high school.",
        "The program is named; the exact payroll appointment and dates of each duty were not found.",testimony,review,location=("Chicago","Illinois","United States")),
      result("geosurvey","Geological Survey","Student work placement through the National Youth Administration","government_assignment","high",B,
        "During his University of Illinois year before relocating in 1939",EARLY,
        "Scariano recalls a paid National Youth Administration placement at the Geological Survey while studying at the University of Illinois.",
        "The survey was the named placement; the memoir identifies the youth program as the funding channel rather than a direct survey payroll appointment.",
        testimony,("geosurvey","uis"),location=("Urbana","Illinois","United States")),
      result("burnham","Burnham City Hospital","Student cleaning work for meals","employment","high",B,
        "University of Illinois period before Washington move in 1939",EARLY,
        "Scariano recalls cleaning work at Burnham City Hospital in exchange for meals.",
        "Work in kind is documented by the participant. No exact hiring date, occupational title or wage contract is established.",
        testimony,("burnham","uis"),field="named",location=("Champaign","Illinois","United States")),
      result("hanleys","Hanley's","Restaurant work","employment","medium",B,
        "Champaign-Urbana college period, before the 1939 move",EARLY,
        "Scariano names Hanley's, a restaurant popular with students, in his account of earlier jobs.",
        "The precise duties, registered business name and pay terms are not stated.",testimony,("uis",),field="named",location=urb),
      result("daily","The Daily Illini","Student newspaper contributor","professional_affiliation","high",B,
        "University of Illinois period before the 1939 move",EARLY,
        "The memoir says Scariano prepared profiles and biographical sketches for The Daily Illini.",
        "The student newspaper assignment does not establish paid employment by the newspaper or university.",
        testimony,("illini","uis"),location=urb),
      result("capitol","U.S. Capitol Police","Capitol guard","employment","high",B,
        "June 1939 appointment as recalled; exact departure not established",EARLY,
        "Scariano describes receiving a Capitol Police job in June 1939 and working at the Capitol Building before wartime service.",
        "Senatorial patronage is not a separate payroll claim. His prewar service and his later Washington work must be kept separate.",
        testimony,("capitol","uis"),start="1939-06",field="named",location=dc),
      result("senate","Senate Office Building","Elevator operator","government_assignment","high",B,
        "Brief stint during George Washington University studies, 1939–42",EARLY,
        "Scariano recalls a short stint operating a Senate office-building elevator while attending college.",
        "The Senate workplace is documented, but exact dates and the appointing office for that specific job are not established.",
        testimony,review,location=dc),
      result("marines","U.S. Marine Corps","Tenth Candidates Class, Quantico","military_assignment","high",B,
        "Reported August 1942; left the Marine Corps by October 1942, per memoir",EARLY,
        "Scariano recalls reporting to the Tenth Candidates Class at Quantico in August 1942, before entering the Army later that year.",
        "Candidate training, not a Marine commission or an immediate OSS posting.",testimony,review,
        start="1942-08",end="1942-10",location=("Quantico","Virginia","United States")),
      result("army","U.S. Army","Army induction","military_assignment","high",B,
        "December 1942 in memoir; OSS accession not dated",EARLY,
        "Scariano recalls his Army induction in December 1942 and subsequent OSS service.",
        "A literal Army lead agrees on the month, but its enlisted field is not equated with the shorter officer field or used to publish an exact day.",
        testimony,("army","scariano-house"),start="1942-12"),
    ]


def roles(p,r):
    key=(p,r)
    if key==(411,6):
        return scariano_roles()
    if key==(410,29):
        return [
          result("harvard","Harvard University","Law and museum-studies student","student","high",B,
            "After Yale in 1929 and during the transition to museum work",EARLY,
            "NARA and the American Antiquarian Society describe Charles Sawyer's Harvard law and later museum studies.",
            "Student status does not establish employment or a Harvard degree.",("sawyer","sawyer-aas"),start="1929"),
          result("army","United States Army","Army entry before art-protection posting","military_assignment","confirmed",A,
            "June 21, 1943 intake; the Monuments, Fine Arts and Archives posting was later",EARLY,
            "The NARA archivist dates Sawyer's entry to June 21, 1943, before European civil-affairs training and assignment.",
            "Do not backdate the later art-protection posting or OSS service to the intake date.",("sawyer",),start="1943-06-21"),
        ]
    if key==(410,44):
        return [result("bu","Boston University Law School","Law student; degree in 1934","student","high",B,
          "Degree in 1934; attendance start not specified",EARLY,"Trinity's archival guide dates Scamporino's Boston University law degree to 1934.",
          "A degree does not establish work for the school or the name of a firm.",("trinity",),end="1934")]
    if key not in CODES:
        return []
    page,title=CODES[key]
    when=historical_entry_date(CARDS[key][1])
    return [
      result("army","U.S. Army","Army intake; first posting not dated","military_assignment","high",A,
        "Army entry date, not OSS accession",OPEN,f"The matched Army card dates entry to {when}.",
        "The intake record does not date the first unit or identify the immediate predecessor to OSS.",("army","tech"),start=when),
      result(None,None,title,"unknown","medium",A,"Civilian category reported at Army intake",OPEN,
        f"The matched card records the occupation category: {title}.",
        "The group does not name a workplace, a specific set of duties, or the last job.",("army",f"code{page}")),
    ]


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    b841=json.loads((ROOT/"research/evidence-page410-savino-scanlin-review_batch-841_2026-10-16.json").read_text())
    b842=json.loads((ROOT/"research/evidence-page411-scannell-schaefer-review_batch-842_2026-10-16.json").read_text())
    docs=sources(b841,b842)
    orgs=[existing_org(db,P+k,i) for k,i in (
        ("army",ARMY_ID),("phillips","e11f9963-9ea3-5c8c-a4e6-c691239abe79"),("harvard","45ddf347-21c6-59f5-a8ae-517418adf941"),
        ("gulf","76347498-a3a5-5a75-9135-36dec8456237"),("gwu","57d77c98-1b86-5405-947a-305d7d144012"),
        ("nya","7a27fa10-d12f-56a8-89c2-a811cc7fe5fe"),("marines","134b9b3a-8d97-546d-96aa-1b099c0c7e26"))]
    for k,name,kind,sector,city,state,note in (
      ("geosurvey","Illinois State Geological Survey","state geological survey","state_or_local_government","Urbana","Illinois","The survey is a work placement under the New Deal youth program, not evidence of university payroll."),
      ("burnham","Burnham City Hospital","municipal hospital","medicine_and_public_health","Champaign","Illinois","The Illinois historical collection identifies the hospital as Julia F. Burnham City Hospital."),
      ("hanleys","Hanley's (Champaign-Urbana)","restaurant","business_and_industry",None,"Illinois","Name as recalled in Scariano's memoir; registered business name and street location not verified."),
      ("daily","The Daily Illini","student newspaper","journalism_and_media",None,"Illinois","Student publication, not treated as University of Illinois employment."),
      ("capitol","United States Capitol Police","federal police force","federal_government","Washington","District of Columbia","Named by Scariano separately from a later elevator stint and senatorial patronage."),
      ("senate","United States Senate","federal legislative institution","federal_government","Washington","District of Columbia","The historical Senate Office Building is the workplace, not a verified separate employer."),
      ("bu","Boston University Law School","law school","academia_and_research","Boston","Massachusetts","Historical name as used in Watkinson's biography. Student relationship only."),
    ):
        orgs.append(dict(key=P+k,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
                         city=city,state_or_region=state,country="United States",normalization_notes=note))
    def assemble_page(page):
        return assemble(db,started,completed,docs,orgs,{
           r:(name,BOX,prior,count,identity,status,variants,match,f"Box {BOX}: {next_}",
              ("army",*refs),roles(p,r))
           for (p,r),(name,_,prior,count,identity,status,refs,variants,match,next_) in ROWS.items() if p==page
        },prefix=P,reviewer=REVIEWER,page=page,access_date=DATE)
    b=assemble_page(410)
    bb=assemble_page(411)
    for key in ("affiliations","claims","person_updates","research_attempts"):
        b[key].extend(bb[key])
    for key,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        r=ROWS[key]
        a.update(query_variant_type="box680_documentary_review",query_text=f"{r[0]}: verified printed row, eligible Army searches and applicable oral, institutional and directory research.",
            candidate_sources_rejected=int(r[4] in {U,X,AMB} or key in {(410,39),(410,44),(410,45),(411,4)}),
            rejection_reasons=r[8])
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority:
            u["archival_review_priority"]=priority
        if r[4]==X or key in {(411,4),(411,9)}:
            u["archival_review_priority"]="critical"
        if key in {(411,4),(411,9)}:
            u["possible_duplicate_group"]=PAIR
    def aff(old,key,**vars_):
        prior,=(x for x in old["affiliations"] if x["key"]==key)
        b["affiliations"].append(dict(prior,**vars_))
    def claim(old,key,refs,**vars_):
        prior,=(x for x in old["claims"] if x["key"]==key)
        b["claims"].append(dict(prior,sources=[dict(source_key=P+k) for k in refs],**vars_))
    aff(b841,"charles-h-sawyer-phillips-b841",organization_key=P+"phillips",start_date="1930",
        date_precision="At Phillips Academy from 1930 to 1940 in the oral account; individual role transitions not dated",
        research_notes="The earliest invitation is corroborated by the AAS memorial. Do not give every title a 1930 start.")
    claim(b841,"charles-h-sawyer-phillips-earlier-b841",("sawyer","sawyer-oral","sawyer-aas"),identity_match_assessment=SAWYER,match_notes=SAWYER,
        temporal_assessment="Sawyer says he was at Phillips Academy from 1930 to 1940. The invitation and later titles are separately evidenced.")
    aff(b841,"charles-h-sawyer-army-b841",organization_key=P+"army",start_date="1944-05-12",
        date_precision="MFA&A assignment May 12, 1944; direct transfer December 13, 1944",
        research_notes="The archival account separates Army intake and civil-affairs training from the May posting and December OSS transfer.")
    claim(b841,"charles-h-sawyer-army-immediate-b841",("sawyer",),identity_match_assessment=SAWYER,match_notes=SAWYER,
        temporal_assessment="A military posting in May 1944, not the June 1943 intake, leads to the dated December 1944 transfer in the archival account.")
    for r,key,refs in ((30,"identity-charles-w-sawyer-conflict-b841",("index","army","sawyer")),
                       (36,"identity-roger-g-sayers-conflict-b841",("index","army")),
                       (38,"identity-frank-p-scaffidi-conflict-b841",("index","army"))):
        msg=ROWS[(410,r)][8]
        claim(b841,key,refs,claim_text=msg,evidence_paraphrase=msg,identity_match_assessment=msg,match_notes=msg)
    aff(b841,"alan-scaife-gulf-oil-b841",organization_key=P+"gulf",start_date=None,
        date_precision="Named in print on July 27, 1942; role commencement and departure dates not established",
        last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,
        research_notes="A confirmed Gulf Oil career observation, not evidence that Gulf Oil was the final civilian employer immediately before service.")
    claim(b841,"alan-scaife-gulf-last-civilian-b841",("gulf-news","scaife-cmu"),
        claim_type="other_pre_oss_affiliation",
        claim_text="In July 1942 Alan Magee Scaife was reported as a Gulf Oil director and finance committee member newly elected vice-president.",
        evidence_paraphrase="The trade notice names Gulf Oil and the positions; the 1943 Carnegie roster independently documents his Army rank.",
        identity_match_assessment=SCAIFE,match_notes=SCAIFE,
        temporal_assessment="The 1942 notice and 1943 Army listing establish observations, not when he left Gulf or entered military or OSS service.")
    aff(b841,"vincent-scamporino-lawyer-b841",end_date=None,immediate_pre_oss=False,pre_oss_temporal_basis=EARLY,
        date_precision="Private law before OSS; documented work with Emilio Daddario in the 1942 period",
        research_notes="The municipal account names his colleague, not a firm's registered name or employment contract. The 1942 application was not a prior government assignment.")
    claim(b841,"vincent-scamporino-lawyer-immediate-b841",("trinity","trinity-letters","council","wesleyan","hoover"),
        claim_type="other_pre_oss_affiliation",
        claim_text="Scamporino practiced law before OSS; the Middletown historical record identifies a brief practice with Emilio Q. Daddario.",
        evidence_paraphrase="Trinity records his established legal career before wartime recruitment. Middletown identifies shared legal work, and Wesleyan dates Daddario's practice to 1942.",
        identity_match_assessment=SCAMP,match_notes=SCAMP,
        temporal_assessment="Private law is documented, but an exact last employer, end date, and permanent partnership title are not.")
    aff(b842,"anthony-scariano-gwu-student-b842",organization_key=P+"gwu",start_date="1939",
        date_precision="Attendance from 1939 and graduation discussed in June 1942",claim_confidence="high",publication_status="published",
        research_notes="The memoir places undergraduate study alongside Capitol employment. The later Georgetown degree is not pre-OSS.")
    claim(b842,"anthony-scariano-gwu-b842",("memoir","uis","scariano-house"),
        claim_text="Scariano recalls attending George Washington University from 1939 through June 1942 before military service.",
        evidence_paraphrase="The first-person memoir names the university, describes the course of undergraduate work and discusses graduation in June 1942.",
        identity_match_assessment=SCARIANO,match_notes=SCARIANO,
        temporal_assessment="The earlier undergraduate study is separate from his later Georgetown law degree and is not employment.",
        claim_confidence="high",publication_status="published")
    return b


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key,typ in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        p.add_argument(f"--{key}",type=typ,required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,a.army_zip,a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
