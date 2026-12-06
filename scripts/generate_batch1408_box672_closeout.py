"""Review Box 672: earlier journalism, education, and Army field discrepancies."""

import argparse
from collections import Counter
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, _stable_id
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
from scripts.generate_batch1399_box663_closeout import revise

DATE,BOX,P="2026-12-05",672,"b1408-box672-"
OUT=ROOT/f"research/evidence-box672-closeout_batch-1408_{DATE}.json"
REVIEWER="Before OSS: Box 672 independent historical sources and protected-field intake review"
F,H,U,X,PR="confirmed","high_confidence","unresolved","conflicting","probable"
ID,CONFLICT,EMP,DOC="needs_identity_review","conflicting_sources","verified_employer_found","documented_prewar_employer_found"
SAGE,SAHAROV,SAHL,SAKAI,SONGE,RICHARD,WILLIAM=(20,23,24,29,32,36,37)
SAKAI_ID=("The collection-specific UCLA finding aid and the 1948 press account both identify the reporter and OSS employee Yoneo Sakai. "
          "The later obituary agrees on Asahi reporting and the Navy-language-school-to-OSS sequence.")
SAHL_ID=("The Marbach papers and earlier OSS correspondence agree on the distinctive name. The Deutsche Biographie and Bruns study link "
         "the same writer and critic to Varian Fry's Marseille refugee work, without establishing a paid appointment.")

# Printed name/grade, previous status, verified attempts, new identity and status,
# citations inspected, finding and the next independent source to consult.
ROWS={
 20:("Jerry M Sage","LT COL",EMP,4,H,EMP,("sage",),
     "A contemporary profile links Washington State education, his reserve commission, Procter & Gamble sales and 1941 active duty. Its 1941 OSS shorthand does not date the OSS appointment.",
     "Obtain a named reserve-unit record and exact active-duty, COI and OSS orders; keep the prior civilian employer separate."),
 21:("William H Sage","",ARCHIVE,3,U,ID,(),
     "Five literal military names lack a comparable index field or independent date and appointment marker.",
     "Retrieve the signed full name and identify earlier work from a dated independent source."),
 22:("Philip Sagon","T-4",ARCHIVE,3,F,TEMPORAL,("code171","bar","medill"),
     "The exact unshared field dates August 1943 Army entry and a legal occupation category. A 1931 bar notice lists Philip I. Sagon; the exact printed file supplies no middle initial or firm.",
     "Check the original bar admission and dated law-office records before assigning a firm or treating a postwar practice as prewar."),
 23:("George M Saharov","P-6",DOC,3,H,DOC,("icc","usda44","usda57"),
     "His distinctive initialized name and economics work agree between the 1941 ICC catalogue and government faculty profiles. The later listed degree and studies do not date an OSS transition.",
     "Obtain the earlier college and official ICC/OSS appointments; date any teaching at another institution before attributing it to pre-OSS years."),
 24:("Hans Sahl","",DOC,5,F,DOC,("sahl","marbach","bruns"),
     SAHL_ID,"Find dated original letters and an accession record before selecting his immediate employer; distinguish publication bylines from employment."),
 25:("Nils G Sahlin","",ARCHIVE,5,U,ARCHIVE,(),
     "The literal Army probe and inspected namesake leads provide no independently matched earlier workplace for this ungraded file.",
     "Find signed name, geography and an independent dated civilian affiliation."),
 26:("Kataro Saimoto","",ARCHIVE,5,U,ARCHIVE,(),
     "No literal Army result or dated appointment matched this spelling; it does not provide a warranted transliteration correction.",
     "Obtain the signed original and a contemporaneous record with spelling and earlier workplace."),
 27:("James W Sain","T-5",ARCHIVE,5,F,TEMPORAL,("code174",),
     "Two Army cards agree on name, exact field and January 1942 intake. They also agree on a combined filling-station/parking-lot category. This is one intake, not two enlistments.",
     "Request the signed earlier work record. The occupation code cannot identify an oil-company employer."),
 28:("Henry A Sajma","T-5",ARCHIVE,5,PR,ID,(),
     "The exact field returns Henry A. Sajna. The internal letter differs, and the literal Sajma name is absent from the checked cards.",
     "Compare the written original of both records. The close spelling is a lead, not a recorded alias or attributable occupational code."),
 29:("Yoneo Sakai","",EMP,5,H,EMP,("pc","sakai-post","sakai-papers"),
     SAKAI_ID,"Check original Asahi departure and Navy appointment dates in UCLA box 8. Do not resolve the reported one-week overlap by inference."),
 30:("Muneo Sakane","P-1",ARCHIVE,5,U,ARCHIVE,(),
     "No literal Army match or dated civilian appointment establishes this person's identity or job beyond the printed grade.",
     "Locate a signed P-1 appointment plus a second identifying record; verify earlier employment independently."),
 31:("George C Sakellaris","CAPT",EMP,5,F,EMP,("sakellaris",),
     "The contemporary interview provides the protected field and rank, names cost accounting for Cities Service Company, and places him in the Army before OSS.",
     "Find the employer work location, hiring date and original Army detail; do not conflate him with Sachs's oil-company consulting."),
 32:("Songe S Sakornbut","T-5",ARCHIVE,5,F,TEMPORAL,("forest-list","forest-study","duke-guide"),
     "The exact field and literal name agree on July 1943 intake. A professional directory records degrees in 1941 and 1942 without clearly naming the earlier schools. A later bibliographic record expands the middle name.",
     "Consult the 1941 and 1942 records before naming either school. Later Duke doctoral work and Texas Forest Service work do not establish the pre-OSS employer."),
 33:("Vitaly W Sakouta","PVT",ARCHIVE,5,PR,ID,(),
     "The exact Army field gives Vitaly M. Sakouta, not the printed W. The literal initialized name is not present; neither middle initial should be expanded without evidence.",
     "Use the original signatures and dated posting to determine whether the initials identify one person; withhold the occupation."),
 34:("Matthew J Sakowski","CPL",ARCHIVE,5,X,CONFLICT,(),
     "The full field returns another Army name. A single initialized-name card differs by one digit; no dated unit independently selects it.",
     "Reconcile signed field, commission or orders and identity evidence before assigning any intake or employer."),
 35:("Louis Salamacha","PFC",ARCHIVE,5,X,CONFLICT,("peer762",),
     "The field is shared with a differently named Box 762 index filing, and the Army card agrees with the other filing rather than Louis. No literal Louis result was found.",
     "Compare both original personnel jackets. Do not merge the two filings or attribute the other Army card to Louis."),
 36:("Richard S Salant","",EMP,5,H,EMP,("salant-tv","salant-post"),
     "The exact initialized name and two biographies agree on the legal and wartime naval career. They do not date an OSS transfer or specify which naval posting preceded it.",
     "Obtain the original Naval Reserve appointment, dates of detail and service role. Keep earlier law training separate from paid employment."),
 37:("William A Salant","MAJ",EMP,5,H,EMP,("william-congress","william-truman"),
     "The Senate biography and Truman Library corroborate the economist and his White House and OSS sequence. The Senate biography lists two Harvard degrees; the shorter Army comparison misses.",
     "Check appointment and graduate records for precise transitions; use the official career chronology rather than an enlisted namesake."),
 38:("Konstantine A Salaris","T-5",ARCHIVE,5,F,TEMPORAL,("code172",),
     "The exact name and field date Army intake to March 1943. The card lists a waiting-service occupation without a named workplace.",
     "Find the specific employer or job and dated postings before OSS."),
 39:("Henry Salazar","T-4",ARCHIVE,5,U,ID,(),
     "The full field misses. Three literal same-name cards do not supply a comparable field and a second identity marker.",
     "Find a signed field and unit before attaching an occupation to this filer."),
 40:("Edward T Saldana","T-4",ARCHIVE,5,F,TEMPORAL,("code172",),
     "The exact field selects the October 1942 reserve record. Its civilian category covers bellmen and related occupations.",
     "Find the business and the active-duty and OSS dates; reserved status is not activation."),
 41:("William J Sale","CU-1",ARCHIVE,5,U,ARCHIVE,(),
     "No literal Army candidate or matching earlier office identifies the CU-1 filer; do not infer a military branch or occupation.",
     "Request the signed appointment, complete name and documented prior job."),
 42:("Benedetto J Salerno","CAF-2",ARCHIVE,5,U,ID,(),
     "The one initialized Army candidate is not corroborated by a comparable field or an independent civilian appointment.",
     "Check the signed CAF appointment and earlier work statement; keep the Army candidate separate."),
 43:("Gaspare Salerno","CPL",ARCHIVE,5,F,TEMPORAL,("code174",),
     "The agreeing full field and distinctive name identify March 1943 intake and a residual machine-shop category.",
     "Find a named shop and a dated assignment sequence; the code does not identify an exact trade."),
 44:("Joseph R Salerno","CPL",ARCHIVE,5,X,CONFLICT,(),
     "The exact field belongs to an unrelated name. Two literal initialized entries do not match the protected field.",
     "Obtain the original file and two corroborating indicators before assigning an intake or earlier job."),
 45:("Joseph E Sales","T-5",ARCHIVE,5,F,TEMPORAL,("code304",),
     "The one agreeing exact card dates intake to May 1943 and records a broad student category.",
     "Identify the school and any job separately; neither later training nor a student code supplies an earlier employer."),
 46:("Theodore S Saliaris","T-5",ARCHIVE,5,F,TEMPORAL,("code172",),
     "The agreeing field and distinctive initialized name date intake to October 1942. The card records cooks outside private-family employment.",
     "Find the named kitchen or institution and dated Army-to-OSS orders."),
 101:("Edgar Salinger","",ARCHIVE,5,H,ARCHIVE,("salinger-nypl",),
     "The 1945 New Yorker correspondence is a literary lead, not pre-OSS employment. The previously documented civic and translation roles give no immediate predecessor.",
     "Seek a dated Japanese-language or other civilian contract and timed OSS papers. Do not backdate the literary correspondence."),
 102:("Peter F Salisbury","",ARCHIVE,5,U,ID,(),
     "One literal Army candidate lacks a comparable field and independently dated connection to the ungraded OSS filer.",
     "Compare signed appointment, geography and age cohort before using the Army lead or its occupation."),
 103:("Herbert J Salisman","CAF-11",ARCHIVE,5,U,ARCHIVE,(),
     "No literal Army match or corroborated preceding civilian job was identified. The CAF-11 grade does not establish his former occupation.",
     "Find the signed appointment and dated employer statement, preserving the printed spelling."),
}
CARDS={
 22:("name_agrees","160843","022",ENTRY,"08","23"),
 27:("name_agrees","170142","760",ENTRY,"18","84"),
 28:("name_conflict","110942","882",ENTRY,"22","76"),
 32:("name_agrees","200743","993",ENTRY,"17","P7"),
 33:("middle_disagreement","210643","031",ENTRY,"06","O9"),
 34:("name_conflict","261045","245",ENTRY,"21","23"),
 35:("name_conflict","150742","242",ENTRY,"21","32"),
 38:("name_agrees","300343","227",ENTRY,"23","13"),
 40:("name_agrees","241042","222",RES,"20","O3"),
 43:("name_agrees","080343","678",ENTRY,"14","63"),
 44:("name_conflict","100942","971",ENTRY,"22","23"),
 45:("name_agrees","270543","992",ENTRY,"23","23"),
 46:("name_agrees","141042","226",ENTRY,"20","N7"),
}
LITERALS={21:5,22:1,27:4,32:1,34:1,38:1,39:3,40:1,42:1,43:1,44:2,45:1,46:1,102:1}
OCCUPATIONS={
 22:(171,"Lawyers and judges category"),27:(174,"Filling-station and parking-lot attendants category"),
 38:(172,"Waiter or waitress, except in a private household"),40:(172,"Bellmen and related occupations"),
 43:(174,"Semiskilled machine-shop and related occupations, not elsewhere classified"),
 45:(304,"Student category; school unknown"),46:(172,"Cooks, except in a private household"),
}


def slot(page,row):
    return row if page==406 else 100+row


def verify(db,archive):
    listed=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),archive_location
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [(slot(p,r),name,grade,note,location) for p,r,name,grade,note,location in listed]==[
        (r,*v[:2],"","230/86/39/07") for r,v in ROWS.items()]
    indexed,views=plan(db,406,407,True)
    selected={k:v for k,v in views.items() if slot(v["page"],v["row"]) in ROWS}
    assert {slot(v["page"],v["row"]) for v in selected.values()}==set(CARDS)|{37,39}
    assert {v["row"] for v in selected.values() if v["comparison_basis"]!="exact_eight_digit"}=={37}
    assert {v["row"] for v in selected.values() if v["shared_identifier"]}=={35}
    assert db.execute("""SELECT source_page,source_row_number,display_name,box_number FROM source_records
        WHERE serial_number_normalized=(SELECT serial_number_normalized FROM source_records WHERE source_page=406 AND source_row_number=35)
        ORDER BY 1,2""").fetchall()==[(406,35,"Louis Salamacha",672),(458,46,"Stanley F Szalamacha",762)]
    actual=Counter()
    for card in _verified_scan(archive,indexed,ARMY_BULK_SHA256)[0]:
        if v:=selected.get((card.source_record_id,card.person_id)):
            r=slot(v["page"],v["row"])
            actual[r,(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout,card.birth_year_code,card.nativity_code)]+=1
            if r in {28,33,35}:
                assert tuple(_tokens(card.army_name))=={28:("SAJNA","HENRY","A"),33:("SAKOUTA","VITALY","M"),35:("SZALAMACHA","STANLEY","F")}[r]
    assert actual==Counter({(r,v):2 if r==27 else 1 for r,v in CARDS.items()})
    probes=[(str(slot(p,r)),NameProbe(tuple(_tokens(" ".join(filter(None,(last,first,mi,suffix))))),field or "",True))
            for p,r,last,first,mi,suffix,field in db.execute("""SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial,
                suffix,serial_number_normalized FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,))]
    hits={int(k):v for group in (probes[:24],probes[24:]) for k,v in scan_name_leads_bounded(archive,dict(group)).items()}
    assert {r:len(v.leads) for r,v in hits.items() if v.leads}==LITERALS and not any(v.saturated for v in hits.values())
    assert hits[34].leads[0].digit_differences==1


def documents():
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,406,20,BOX),locator="Printed p. 406, rows 20–46; Box 672"),
          dict(index_doc(idx,P,407,1,BOX),key=P+"index407",locator="Printed p. 407, rows 1–3; Box 672"),
          dict(index_doc(idx,P,458,46,762),key=P+"peer762",locator="Printed p. 458 row 46; Box 762; distinct filing sharing an Army field"),
          dict(army,key=P+"army",locator="Exact, comparison-only and literal-name comparisons; protected fields withheld"),
          dict(tech,key=P+"tech",locator="PDF images 45–46; intake and civilian occupational field")]
    for page,label in ((171,"lawyers and judges"),(172,"bellmen, cooks and waiting service"),(174,"filling stations, parking lots and machine-shop occupations"),(304,"student category")):
        docs.append(dict(code,key=P+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",locator=f"PDF image {page}; {label}"))
    for k,url,title,by,repo,date,loc,q in (
      ("sage","https://osssociety.org/pdfs/Behind%20the%20Lines%20Series%20Compilation.pdf#page=66","About Our Stories of the OSS: Major Jerry Sage",None,"Blue Book (OSS Society digital compilation)","1946–1949","PDF image 66, editorial profile; Washington State, reserve commission, commercial sales and active duty",C),
      ("bar","https://bklyn-genealogy-info.stevemorse.org/Professional/1931.Lawyers.August.html","500 from Brooklyn and Long Island Pass Bar Examinations",None,"Brooklyn Genealogy Information (transcription of August 1931 notice)","1931-08","Brooklyn list, Philip I. Sagon; an indirect professional lead only","D_correlative_or_secondary"),
      ("medill","https://magazine.medill.northwestern.edu/2020/11/14/","November 14, 2020 alumni notices",None,"Northwestern University Medill Magazine","2020-11-14","Patricia Sagon memorial mentions her father's later legal and property work; no dated prewar practice",B),
      ("icc","https://agris.fao.org/search/en/providers/122535/records/65dddf697c7033e84be884c7","Distribution of the natural resources of the United States by freight rate territories","Interstate Commerce Commission","USDA National Agricultural Library record in AGRIS","1941","Catalogue note explicitly identifies George M. Saharov as associate economist in this work",A),
      ("usda44","https://upload.wikimedia.org/wikipedia/commons/b/be/Graduate_School_bulletin_%28IA_CAT31332222001%29.pdf#page=86","Graduate School Bulletin","United States Department of Agriculture","U.S. Department of Agriculture (digitized copy)","1944-08","PDF images 26 and 86: Russian course and faculty entry; no assured pre-OSS teaching sequence",A),
      ("usda57","https://upload.wikimedia.org/wikipedia/commons/f/f2/Information_and_courses%2C_graduate%2C_undergraduate_and_non-academic_..._Education_and_training_by_and_for_federal_employees_%28IA_CAT11088222005%29.pdf#page=78","Education and training by and for federal employees","United States Department of Agriculture","U.S. Department of Agriculture (digitized copy)",None,"PDF image 78: Russian faculty biography lists A.B. University of California at Los Angeles but no degree date",A),
      ("sahl","https://www.deutsche-biographie.de/sfz109546.html","Sahl, Hans (eigentlich Salomon)","Neue Deutsche Biographie","Historische Kommission bei der Bayerischen Akademie der Wissenschaften","2005","Biographie: named German press contributions and Marseille work in 1940–41",B),
      ("marbach","https://www.dla-marbach.de/find/opac/id/BF00012700","A:Sahl, Hans — Nachlass","Deutsches Literaturarchiv Marbach","Deutsches Literaturarchiv Marbach",None,"BF00012700; correspondence and Emergency Rescue Committee materials",B),
      ("bruns","https://doi.org/10.5771/9783869169200-11","Der Chronist des Augenblicks","Brigitte Bruns","Nomos eLibrary",None,"Printed pp. 104–105: Hans Sahl worked as interviewer at Centre Américain de Secours through March 1941",C),
      ("pc","https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.026_%2308_Feb_21_1948.pdf#page=3","Bill Permits Sakai to Stay In United States",None,"Pacific Citizen","1948-02-21","Printed p. 3; prewar employers and Navy/OSS chronology; reported Asahi and Navy dates overlap",C),
      ("sakai-post","https://www.washingtonpost.com/archive/local/1978/11/24/yoneo-sakai-78-correspondent-for-japanese-newspapers-here/bb68e104-3606-4b22-896f-67c54b8a5e32/","Yoneo Sakai, 78, Correspondent for Japanese Newspapers Here",None,"The Washington Post","1978-11-24","Asahi reporting, then Navy school at Boulder and OSS, without exact transfer dates",C),
      ("sakai-papers","https://cdn.calisphere.org/data/13030/sv/ft2h4n99sv/files/ft2h4n99sv.pdf#page=4","Finding Aid for the Yoneo Sakai Papers",None,"UCLA Library Special Collections","1999","Collection 1426, box 8 folders 1, 7 and 8; Navy, separate MIS language folder, and 1945 OSS material",B),
      ("sakellaris","https://digitalcollections.hoover.org/internal/media/dispatcher/331585/full#page=68","OSS board interview with Captain George C. Sakellaris","Office of Strategic Services","Hoover Institution Library & Archives","1944","Printed p. 67, interview LX; Army service, Camp Carson and earlier cost accounting",A),
      ("forest-list","https://doi.org/10.1093/jof/48.8.z7","Journal of Forestry: professional directory","Society of American Foresters","Journal of Forestry","1950-08","Volume 48 issue 8, directory PDF image 58, S.S. Sakornbut: degrees 1941 and 1942; does not name their institutions",C),
      ("forest-study","https://upload.wikimedia.org/wikipedia/commons/3/35/Shortleaf_pine_bibliography_%28IA_shortleafpinebib48hane%29.pdf#page=49","Shortleaf pine bibliography","United States Forest Service","U.S. Department of Agriculture (digitized copy)",None,"Printed p. 43, identifies Songe Sook Sakornbut and his separate 1948 Duke thesis",A),
      ("duke-guide","https://guides.library.duke.edu/c.php?g=456471&p=3118885","Finding Graduate and Professional Students","Duke University Libraries","Duke University Libraries",None,"Request instructions for undigitized commencement programs; does not prove the 1941 or 1942 school",B),
      ("salant-tv","https://www.tvencyclopedia.org/tv-encyclopedia-14/salant-richard-s","Salant, Richard S.",None,"Encyclopedia of Television",None,"Biography: Harvard College, law school, federal attorney posts and 1943–46 Naval Reserve",B),
      ("salant-post","https://www.washingtonpost.com/archive/local/1993/02/17/richard-s-salant-dies/cdf0c368-8e2e-4f2b-853c-3c99d2d51dcb/","Richard S. Salant Dies","J.Y. Smith","The Washington Post","1993-02-17","Prewar education at Phillips Exeter and Harvard and wartime Navy service",C),
      ("william-congress","https://www.govinfo.gov/content/pkg/GPO-CRECB-1963-pt11/pdf/GPO-CRECB-1963-pt11-8-1.pdf#page=17","Biographical entry for William A. Salant","United States Senate","Congressional Record","1963-08-14","Printed p. 14872: Harvard degrees, named government posts and OSS chronology",A),
      ("william-truman","https://www.trumanlibrary.gov/library/personal-papers/william-salant-papers","William A. Salant Papers",None,"Harry S. Truman Presidential Library",None,"Collection scope identifies the economist and distinct wartime appointments",B),
      ("salinger-nypl","https://nyplorg-data-archives.s3.amazonaws.com/uploads/collection/pdf_finding_aid/nyorker.pdf#page=537","New Yorker records guide",None,"New York Public Library",None,"PDF image 537; correspondence about an Edgar Salinger profile dated July 3, 1945; no proof of preceding employment",B),
    ):
        docs.append(source(P+k,url,title,by,repo,date,loc,q))
    return docs


def military(r):
    date=historical_entry_date(CARDS[r][1])
    reserve=CARDS[r][3]==RES
    return result("army","Enlisted Reserve Corps" if reserve else "U.S. Army",
        "Enlisted Reserve Corps entry" if reserve else "Army intake; first unit unknown","military_assignment","high",A,
        "Reserve entry; activation and OSS dates unknown" if reserve else "Army intake date; first unit and OSS dates unknown",
        EARLY if date<"1942-06-13" else OPEN,f"The protected field and agreeing printed name date Army intake to {date}.",
        "This is not proof of active duty or of transfer to OSS." if reserve else
        "Two agreeing Army cards document one intake; the first posting is unknown." if r==27 else "The card does not date the transfer to OSS.",
        ("army","tech"),start=date)


def roles(r):
    if r in OCCUPATIONS or r==SONGE:
        items=[military(r)]
        if r==SONGE:
            items.append(result(None,None,"Bachelor’s and forestry master’s degrees; institutions unconfirmed","student","medium",C,
                "Bachelor’s reported in 1941; master’s in 1942",EARLY,
                "The 1950 forestry directory lists a bachelor's degree in 1941 and a forestry master's degree in 1942.",
                "Neither earlier school is established. The 1948 Duke thesis and 1950 employer cannot be used as pre-OSS evidence.",
                ("forest-list",),("forest-study","duke-guide"),start="1941",end="1942"))
        else:
            pg,label=OCCUPATIONS[r]
            items.append(result(None,None,label,"student" if r==45 else "unknown","medium",A,"Civilian category at Army intake",OPEN,
                f"The card lists category {CARDS[r][2]}: {label}.",
                "The classification identifies neither an institution nor a named employer."+
                (" It cannot distinguish a filling station from a parking lot." if r==27 else ""),("army",f"code{pg}")))
        return items
    if r==SAGE:
        return [result("wsu","Washington State","Student and reserve-officer trainee","student","high",C,
            "Completed before commercial sales and 1941 active duty; enrollment dates not stated",EARLY,
            "The contemporary profile records campus attendance and award of a reserve commission.",
            "Student and reserve training are separate from the later commercial salary and full-time Army service.",
            ("sage",),location=("Pullman","Washington","United States"))]
    if r==SAHAROV:
        return [
          result("ucla","California at Los Angeles","Student; A.B. reported","student","medium",A,
            "Reported in the federal school biography; date and OSS sequence unknown",OPEN,
            "A federal school catalogue reports an A.B. at the University of California at Los Angeles.",
            "The date is not supplied and this does not establish an employer.",("usda57",)),
          result("usda-gs","Graduate School, United States Department of Agriculture","Russian-language instructor","professional_affiliation","high",A,
            "Listed in the 1944 bulletin; start and OSS sequence unknown",OPEN,
            "The 1944 faculty roster and course list name Saharov as a Russian instructor.",
            "The listing does not show when he began teaching, salary, or whether this preceded the name's first OSS appointment.",
            ("usda44",),("icc",)),
        ]
    if r==SAHL:
        return [result(org,name,"Political journalist and critic","professional_affiliation","high",B,
                "Berlin years before emigration in 1933; dates of individual contributions not established",EARLY,
                f"The Deutsche Biographie names {name} among the publications for which Sahl worked before emigration.",
                "This is documented publication work; no payroll or exclusive staff contract is established.",
                ("sahl",),location=("Berlin",None,"Germany"))
            for org,name in (("tage","Das Tage-Buch"),("montag","Montag Morgen"),("courier","Berliner Börsen-Courier"),("neue","Neue Montags-Zeitung"))]
    if r==SAKAI:
        return [
          result("graphic","International Graphic Magazine","Publication employee; title not given","employment","high",C,
            "After arriving in 1926 until 1929; exact hiring and leaving dates not recorded",EARLY,
            "Pacific Citizen reports Sakai's employment by International Graphic Magazine in New York and his later transfer to Los Angeles.",
            "The source names the employer but does not identify his precise role or transfer date.",("pc",),("sakai-papers",),end="1929",field="named"),
          result("rafu","Rafu Shimpo","Newspaper employee; title not given","employment","high",C,
            "After International Graphic and before the April 1932 Asahi appointment",EARLY,
            "Pacific Citizen places Sakai at Rafu Shimpo in Los Angeles between the magazine and Asahi.",
            "The article gives the sequence but no precise Rafu payroll dates or title.",("pc",),("sakai-papers",),field="named",location=("Los Angeles","California","United States")),
        ]
    if r==RICHARD:
        return [
          result("exeter","Phillips Exeter Academy","Student","student","high",C,"Before Harvard; exact enrollment dates unknown",EARLY,
            "The obituary identifies Phillips Exeter as part of Salant's education.","Attendance is not a job.",("salant-post",)),
          result("harvard","Harvard College","English student; A.B. in 1935","student","high",B,"1931–1935 per biographical chronology",EARLY,
            "The biographies document undergraduate study at Harvard and graduation in 1935.","Not employment.",("salant-tv","salant-post"),start="1931",end="1935"),
          result("hls","Harvard Law School","Law student; Law Review","student","high",B,"1935–1938 per biographical chronology",EARLY,
            "The biographies place Salant at Harvard Law School after college and before federal work.","Law Review participation does not show a paid role.",("salant-tv","salant-post"),start="1935",end="1938"),
          result("usnr","U.S. Naval Reserve","Officer; first posting not documented here","military_assignment","high",B,
            "Naval Reserve service beginning in 1943; individual OSS detail not dated",OPEN,
            "The television encyclopedia places Salant in the Naval Reserve from 1943, corroborated in broad sequence by the obituary.",
            "Neither biography names the unit or establishes an immediate transfer to OSS.",("salant-tv","salant-post"),start="1943"),
        ]
    if r==WILLIAM:
        return [result("harvard","Harvard","Student; A.B. in 1937 and M.A. in 1941","student","high",A,
            "Degrees in 1937 and 1941 per Congressional Record",EARLY,
            "The Senate biography separately dates Salant’s two Harvard degrees.",
            "Degree years may overlap his government chronology; do not treat study as a payroll appointment.",
            ("william-congress",),("william-truman",),end="1941")]
    return []


def assemble_box(db,started,completed,docs,orgs):
    combined=None
    ids={}
    for p in (406,407):
        keys=[r for r in ROWS if (r<100)==(p==406)]
        cases={}
        for r in keys:
            name,_,prior,n,who,outcome,refs,match,follow=ROWS[r]
            variants=({SONGE:["Songe Sook Sakornbut"],SAHL:["Hans Salomon"],SAKAI:["Sakai Yoneo"]}).get(r)
            cases[r%100]=(name,BOX,prior,n,who,outcome,variants,match,f"Box {BOX}: {follow}",("army",*refs),roles(r))
        b=assemble(db,started,completed,docs,orgs,cases,prefix=P+("p407-" if p==407 else ""),page=p,reviewer=REVIEWER,access_date=DATE)
        for key in ("claims","affiliations"):
            if p==407:
                assert not b[key]
        for a in b["research_attempts"]:
            r=slot(p,int(a["key"].rsplit("-",1)[1]))
            ids[r]=a["person_id"]
            a.update(query_variant_type="box672_documentary_review",query_text=f"{ROWS[r][0]}: Box 672 printed name, bounded comparisons, and selected sources; "+"; ".join(ROWS[r][6]),
                     candidate_sources_rejected=int(r in {21,22,28,32,33,34,35,39,42,44,101,102}),rejection_reasons=ROWS[r][7])
        if combined is None:
            combined=b
        else:
            for k in ("affiliations","claims","person_updates","research_attempts"):
                combined[k].extend(b[k])
    return combined,ids


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    original={
      "refugee":("hans-sahl-refugee-aid-b833","hans-sahl-refugee-aid-claim-b833"),
      "navy-school":("yoneo-sakai-navy-school-b833","yoneo-sakai-language-school-claim-b833"),
      "asahi":("yoneo-sakai-asahi-b833","yoneo-sakai-asahi-claim-b833"),
      "saharov-icc":("george-saharov-icc-b832","george-saharov-icc-prewar-b832"),
    }
    known={"army":ARMY_ID,"ucla":"bc75e59c-1f1e-5523-a553-f33cc0e88e44","harvard":"45ddf347-21c6-59f5-a8ae-517418adf941",
           "hls":"3d1888ab-d78e-5a6c-a6f9-b517448ae986","usnr":"1b90fcf6-604d-588b-8a30-7bb08c930c6f"}
    known["wsu"],=db.execute("SELECT organization_id FROM organizations WHERE canonical_name='Washington State University'").fetchone()
    for k,(akey,_) in original.items():
        known[k],=db.execute("SELECT organization_id FROM affiliations WHERE affiliation_id=?",(_stable_id("affiliation",akey),)).fetchone()
    orgs=[existing_org(db,P+k,v) for k,v in known.items()]
    for o in orgs:
        if o["key"]==P+"refugee":
            o.update(canonical_name="Centre Américain de Secours",historical_name="Centre Américain de Secours",
                     aliases=["Refugee aid organization associated with Varian Fry"],
                     normalization_notes="Marseille organization undertaking the Emergency Rescue Committee’s work; payroll not established.")
    for k,name,typ,sector,city,region,country in (
      ("usda-gs","Graduate School, United States Department of Agriculture","graduate school","academia_and_research","Washington","District of Columbia","United States"),
      ("tage","Das Tage-Buch","periodical","journalism_and_media","Berlin",None,"Germany"),
      ("montag","Montag Morgen","newspaper","journalism_and_media","Berlin",None,"Germany"),
      ("courier","Berliner Börsen-Courier","newspaper","journalism_and_media","Berlin",None,"Germany"),
      ("neue","Neue Montags-Zeitung","newspaper","journalism_and_media","Berlin",None,"Germany"),
      ("graphic","International Graphic Magazine","magazine","journalism_and_media",None,None,"United States"),
      ("rafu","Rafu Shimpo","newspaper","journalism_and_media","Los Angeles","California","United States"),
      ("exeter","Phillips Exeter Academy","school","academia_and_research","Exeter","New Hampshire","United States"),
    ):
        orgs.append(dict(key=P+k,canonical_name=name,historical_name=name,organization_type=typ,sector=sector,city=city,
                         state_or_region=region,country=country,normalization_notes="Historical name as used in the cited sources; no successor substituted."))
    b,ids=assemble_box(db,started,completed,documents(),orgs)
    revise(db,b,*original["refugee"],"refugee",SAHL_ID,
        "Hans Sahl worked as an interviewer with the Centre Américain de Secours in Marseille in 1940–41.",
        "The centre carried out Emergency Rescue Committee work in Marseille. No salary or immediate transfer to OSS is established.",
        ("bruns","sahl"),("marbach",),prefix=P,start_date="1940",end_date="1941-03",date_precision="1940–March 1941; start day unknown",
        organization_name_as_found="Centre Américain de Secours",role_title="Refugee-aid interviewer",claim_confidence="high",source_quality=B,publication_status="published")
    revise(db,b,*original["navy-school"],"navy-school",SAKAI_ID,
        "Sakai taught Japanese at the Navy school in Boulder before the reported June 1945 OSS appointment.",
        "The 1948 account reports a December 1, 1942 Navy start and May 1945 end. The UCLA aid lists a separate MIS Language School file; it is not assumed to be the Navy school. The claimed Navy start overlaps the printed Asahi end.",
        ("pc","sakai-post"),("sakai-papers",),prefix=P,start_date="1942-12",end_date="1945-05",
        date_precision="Reported December 1942–May 1945; appointment-day and Asahi overlap require review")
    revise(db,b,*original["asahi"],"asahi",SAKAI_ID,
        "Pacific Citizen reports that Sakai joined Asahi as a correspondent in April 1932, following earlier newspaper work.",
        "Asahi is his last documented nongovernment employer. The end date printed by Pacific Citizen overlaps its reported Navy start and is not used as a verified payroll date.",
        ("pc","sakai-post"),("sakai-papers",),prefix=P,start_date="1932-04",end_date=None,
        date_precision="Reported start April 1932; reported December 1942 departure overlaps Navy start",role_title="Correspondent")
    revise(db,b,*original["saharov-icc"],"saharov-icc",ROWS[SAHAROV][7],
        "The 1941 ICC item names George M. Saharov as an associate economist assisting its statistical work.",
        "The report date shows he was in the role by 1941. It does not date his first appointment or transfer into OSS.",
        ("icc",),("usda44","usda57"),prefix=P,start_date=None,date_precision="Documented in a 1941 publication; start and end unknown")
    for r,grade,status,refs in (
      (28,"low","withheld_low_confidence",("army",)),(33,"low","withheld_low_confidence",("army",)),
      (34,"conflicting","conflicting",("army",)),(35,"conflicting","conflicting",("army","peer762")),
      (44,"conflicting","conflicting",("army",)),
    ):
        match=ROWS[r][7]
        b["claims"].append(dict(key=P+f"identity-{r}",person_id=ids[r],claim_type="identity",claim_text=match,evidence_paraphrase=match,
            identity_match_assessment=match,match_notes=ROWS[r][8],temporal_assessment="Neither intake dates nor earlier work are accepted from these cards.",
            source_quality=A,claim_confidence=grade,publication_status=status,
            sources=[dict(source_key=P+"index",locator_override=f"Printed p. 406, row {r}")]+[dict(source_key=P+k) for k in refs]))
    for u in b["person_updates"]:
        if u["person_id"] in {ids[34],ids[35],ids[44]}:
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
