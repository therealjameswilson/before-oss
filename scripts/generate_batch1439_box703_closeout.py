"""Document Box 703 employment, the COI chronology, and bounded Army matches."""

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
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import AMB, H, ID, OCC, U, VER, load_old
from scripts.generate_batch1435_box699_closeout import PRE

BOX, DATE, P = 703, "2026-12-06", "b1439-box703-"
OUT = ROOT / f"research/evidence-box703-closeout_batch-1439_{DATE}.json"
WHITNEY = ("The full name Whitney Hart Shepardson links the 1938 professional profile to the Roosevelt Library papers and "
           "the Council on Foreign Relations biography documenting OSS service. Trade and government appointments before that "
           "service are distinguishable from board and editorial work. The 1942 embassy and OSS chronology is not day-bounded.")
SHERA = ("The distinctive name and expanded middle name agree across the contemporary librarianship notice, federal project preface "
         "and institutional biography. 1941 accounts retrospectively use the name OSS. The formal organization dates from June "
         "1942; a scholarly source places Shera in the Coordinator of Information in the intervening period, pending original orders.")
CLEATUS = ("The exact unshared field and both given-name elements agree with the Army spelling Cleatus E. Shepherd. The existing "
           "review accepts this documented surname variant while keeping the printed Sheperd. His late 1944 card cannot prove that "
           "its student category or intake dates precede his own OSS assignment.")
SHERACK = ("The exact index field selects a wholly different Army surname. A wartime caption naming a private supplies no "
           "bridge to the indexed captain. Do not attach either man's intake or work to this filing.")

ROWS = {
    (423,23):("Hubert L Shepard",1,AMB,ID,"The short protected field is not an eligible eight-digit enlistment comparison. Records for other initialized Shepards supply no prior work for this file.",
              "Identify the source of the short field, then compare the signed career statement and orders.",()),
    (423,24):("John M Shepard",1,H,TEMPORAL,"The exact field identifies one of three literal Army leads. The May 1943 entry and electricians classification name no business or personal OSS reporting date.",
              "Locate the civilian workplace, first Army assignment and OSS reporting papers.",()),
    (423,25):("Stanley J Shepard",1,H,TEMPORAL,"An exact unshared field selects one of two literal candidates and dates the March 1943 card. The photographers grouping is not proof of a studio or an Army specialty.",
              "Look for a signed work statement and actual transfer, not an employer inferred from photography.",()),
    (423,26):("William B Shepard",1,U,ID,"Three literal Army leads do not corroborate the unnumbered printed Ensign rank or distinguish a naval namesake.",
              "Locate an officer register or original signed Navy service papers, then find the civilian employer.",()),
    (423,27):("Whitney Shepardson",1,H,PRE,WHITNEY,
              "Obtain the company appointment and separation records and first embassy/OSS reporting orders; do not substitute a parent company or treat board roles as payroll.",
              ("cfr","key38","key37","fdr3","fdr4","fdr5","fdr6","shipping","travel","rail-note")),
    (423,28):("Cleatus E Sheperd",2,H,TEMPORAL,CLEATUS,
              "Verify the source spellings and obtain the school and first duty records. Do not correct Sheperd in the index or assume an Army-to-OSS sequence.",()),
    (423,29):("Dorothea Sheppard",1,U,ARCHIVE,"The unnumbered, uninitialized filing does not identify a corroborated civilian role or institution.",
              "Review the signed personnel history and any dated earlier employment or school statement.",()),
    (423,30):("James A Sheppard",1,U,ID,"Three literal Army results without a protected field or matching independent wartime documents do not establish identity.",
              "Obtain the full signed name, initial assignment and prior civilian records.",()),
    (423,31):("Robert B Sheppard",1,U,ID,"The printed CAPT and three literal Army leads do not identify a specific officer or prior affiliation.",
              "Locate a commission record with the complete name, then check the earlier role and routing.",()),
    (423,32):("Walter L Sheppard",1,U,ARCHIVE,"The short protected field is not an eligible comparison and no literal lead supplies an independent bridge.",
              "Determine which service or personnel system issued the field, and locate signed orders and work history.",()),
    (423,33):("William S Sheppard",1,H,TEMPORAL,"The exact field and name identify the July 1943 entry. The historical students category names no school and does not establish sequence with OSS.",
              "Find actual school attendance and the first Army and OSS orders.",()),
    (423,34):("Charles Sheputa",1,AMB,ID,"A literal-name lead and published wartime biography do not independently connect the unnumbered filing to one dated civilian career.",
              "Seek a signed corroborating identifier; postwar training or work cannot fill the pre-OSS gap.",("sheputa",)),
    (423,35):("Jesse H Shera",1,H,VER,SHERA,
              "Obtain the signed 1941 personnel action and 1942 successor-agency order; keep the Library of Congress project, Scripps and Miami employment distinct.",
              ("case","acrl2","acrl3","preface","coi","shera-study","shera-obit","zandonade")),
    (423,36):("Louis W Sherack",1,"conflicting","conflicting_sources",SHERACK,
              "Review original officer field and signed duty histories; the mismatched card and private's caption cannot resolve the captain.",("sherack",)),
    (423,37):("Thomas A Sherard",1,H,TEMPORAL,"The exact field dates June 1942 Army intake. The cotton-farm occupation group does not identify a farm, self-employment, or a posting.",
              "Identify the actual farm or employer if recorded and verify the first assignment and personal OSS chronology.",()),
    (423,38):("Robert L Sherbert",1,H,TEMPORAL,"The exact field selects one of two literal Army leads. The January 1943 card's cooks category does not distinguish a specific hotel, restaurant or other employer.",
              "Obtain the prior workplace and dated Army and OSS orders.",()),
    (423,39):("Edith L Sherbine",1,AMB,ID,"The index's truncated From Vo note is incomplete and does not by itself classify her training, office or employer.",
              "Read the original note and signed hiring papers. Do not expand From Vo speculatively.",("sherbine",)),
    (423,40):("Wetzor O P Sherbowita",1,U,ID,"The unusual split name and initials suggest a compound-surname candidate. The academic sources do not independently link that person to the OSS filing.",
              "Obtain a signed original spelling and a wartime personnel reference before assigning any appointment.",("cua","aha","wetzor37")),
    (423,41):("Ervin L Sherbrooke",2,H,TEMPORAL,"The exact name and field agree on December 1942 intake. The civilian drivers category does not identify a carrier, route or military job.",
              "Locate a dated pre-service work statement and first Army and OSS assignments.",()),
    (423,42):("Lee L Sherdell",1,H,OCC,"The exact Army match dates March 1941 intake, before formal OSS. The civilian cooks category does not identify an establishment or an Army posting.",
              "Find the establishment if recorded and locate initial posting and subsequent transfer documentation.",()),
    (423,43):("Bernard T P Sherer",4,H,TEMPORAL,"The exact field and both initials identify the February 1943 Enlisted Reserve Corps entry. A messenger-category label establishes neither employer nor immediate active duty.",
              "Verify the date of the first active assignment and locate the earlier employer and OSS orders.",()),
    (423,44):("Oscar Sherer",1,U,ARCHIVE,"An unnumbered, uninitialized filing and no bounded literal hit do not identify a prior employer or prove no wartime service.",
              "Check signed forms and distinguish officials with the same surname before assigning work history.",()),
    (423,45):("William H Sherertz",1,H,TEMPORAL,"The exact protected field dates the August 1942 card. The machinist apprentice category provides neither the employer nor a training institution.",
              "Locate a signed apprenticeship or work history and the dated active-duty/OSS papers.",()),
    (423,46):("Harold S Sheridan",1,U,ID,"A literal Army name lead is not an identity bridge to the unnumbered filing.",
              "Use complete signed names and first wartime orders before adopting any civilian biography.",()),
    (424,1):("Thomas J Sheridan",1,U,ID,"The padded field misses the Army file and six literal alternatives lack independent corroboration.",
             "Verify the complete protected field and rank or agency in the jacket.",()),
    (424,2):("William B Sheridan",1,U,ID,"Two literal candidates and no matching protected field do not identify this unnumbered person or a workplace.",
             "Find a full signed name, first posting and dated civilian work statement.",()),
    (424,3):("William T Sheridan",1,H,TEMPORAL,"The exact field and initialized name select one of three literal Army candidates; March 1943 intake records a messenger category, not an agency or employer.",
             "Obtain the specific workplace and dated orders; do not use William B Sheridan's candidates.",()),
}
RANKS={(423,26):"Ensign",(423,31):"CAPT",(423,36):"CAPT"}
CARDS={
    (423,24):("120543","497",ENTRY,174,"Electricians","unknown"),
    (423,25):("220343","056",ENTRY,171,"Photographers","unknown"),
    (423,28):("281044","992",ENTRY,304,"Students (school not identified)","student"),
    (423,33):("090743","992",ENTRY,304,"Students (school not identified)","student"),
    (423,37):("160642","302",ENTRY,172,"Cotton farmers","unknown"),
    (423,38):("150143","226",ENTRY,172,"Cooks, except private family","unknown"),
    (423,41):("041242","736",ENTRY,174,"Chauffeurs and drivers, bus, taxi, truck, and tractor","unknown"),
    (423,42):("280341","226",ENTRY,172,"Cooks, except private family","unknown"),
    (423,43):("170243","123",RES,171,"Messengers, errand boys, and office boys and girls","unknown"),
    (423,45):("040842","794",ENTRY,175,"Machinists’ apprentices","unknown"),
    (424,3):("040343","123",ENTRY,171,"Messengers, errand boys, and office boys and girls","unknown"),
}
CONFLICTS={(423,28):("SHEPHERD","CLEATUS","E"),(423,36):("MAZIARZ","JOHN","J")}
REJECTED=(423,36)
PADDED=(424,1)
LITERALS={(423,24):3,(423,25):2,(423,26):3,(423,30):3,(423,31):3,(423,33):1,
          (423,34):1,(423,36):1,(423,37):1,(423,38):2,(423,41):1,(423,42):1,
          (423,43):1,(423,45):1,(423,46):1,(424,1):6,(424,2):2,(424,3):3}


def verify(db,archive):
    raw=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(row)[:6] for row in raw]==[
        (pg,r,data[0],RANKS.get((pg,r),""),"From Vo" if (pg,r)==(423,39) else "","230/86/40/05")
        for (pg,r),data in ROWS.items()]
    ids,diag=plan(db,423,424,True)
    selected={k:(v["page"],v["row"]) for k,v in diag.items() if (v["page"],v["row"]) in ROWS}
    assert set(selected.values())==CARDS.keys() | {REJECTED,PADDED}
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if pos==PADDED else "exact_eight_digit") for k,pos in selected.items())
    seen={}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        pos=selected.get((card.source_record_id,card.person_id))
        if pos:
            assert pos not in seen
            assert card.alignment==("name_conflict" if pos in CONFLICTS else "name_agrees")
            if pos in CONFLICTS:
                assert tuple(_tokens(card.army_name))==CONFLICTS[pos]
            seen[pos]=(card.entry_date_code,card.occupation_code,card.card_layout)
    assert seen=={**{k:v[:3] for k,v in CARDS.items()},REJECTED:("130141","583",ENTRY)}
    counts={}
    for i in range(0,len(raw),12):
        probes={f"{p}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                for p,r,_,_,_,_,s,f,m,x,v in raw[i:i+12]}
        for key,hits in scan_name_leads_bounded(archive,probes).items():
            assert not hits.saturated
            if hits.leads:
                counts[tuple(map(int,key.split(":")))]=len(hits.leads)
    assert counts==LITERALS


def roles(pos):
    if pos in CARDS:
        raw,_,layout,page,label,kind=CARDS[pos]
        day=historical_entry_date(raw)
        basis=EARLY if day<"1942-06-13" else OPEN
        verb="Enlisted Reserve Corps entry" if layout==RES else "Army intake"
        detail=("Reserve entry is not an active-duty reporting date." if layout==RES else
                "This date is before formal OSS creation, not necessarily first contact with a predecessor agency." if basis==EARLY else
                "The card does not establish when the individual first entered OSS.")
        return [
            result("army","U.S. Army",verb+"; first posting not established","military_assignment","high",A,
                   "Dated card event only",basis,f"The selected official card dates {verb} to {day}.",
                   detail+" It does not give the subsequent unit or transfer.",("army","tech"),start=day),
            result(None,None,label,kind,"medium",A,"Civilian category at Army intake or Reserve entry",basis,
                   f"The official codebook translates the group as {label}.",
                   detail+" The group does not name an employer, school, agency or military specialty.",("army",f"code{page}")),
        ]
    if pos==(423,27):
        return [
            result("shipping-board","United States Shipping Board","Attorney","employment","confirmed",A,
                   "Official appointment and formal resignation dates",EARLY,
                   "The official staff return lists Shepardson as appointed attorney May 2, 1917 and resigned August 15, 1918.",
                   "The personal papers' finding aid summarizes service through July 1918; the official staff return supplies the stated formal resignation date in August.",
                   ("shipping","travel"),("fdr5",),start="1917-05-02",end="1918-08-15",field="named"),
            result("gray","P. N. Gray and Co.","European manager","employment","high",B,
                   "Work documented in the 1921–22 correspondence; appointment and separation dates unknown",EARLY,
                   "Shepardson's Roosevelt Library papers describe him as European manager of P. N. Gray and Co. in Vienna.",
                   "The 1921–22 folder dates anchor the work, not its precise term. The governments served were clients, not the employer.",
                   ("fdr5",),location=("Vienna",None,"Austria"),field="named"),
            result("geb","General Education Board","Director","professional_affiliation","high",B,
                   "1925–27, according to the Roosevelt Library",EARLY,
                   "The Roosevelt Library describes Shepardson as director of the General Education Board in 1925–27.",
                   "The source confirms the named office without specifying an employment contract or paid status.",
                   ("fdr5","key37"),start="1925",end="1927",location=("New York","New York","United States")),
            result("cfr-org","Council on Foreign Relations","Principal editor, The United States in World Affairs","professional_affiliation","high",B,
                   "1934–40",EARLY,
                   "The Council biography and Roosevelt Library register identify Shepardson as principal editor of the Council's annual review in 1934–40.",
                   "The editorial role is separate from board and treasurer service. No payroll relationship is inferred.",
                   ("cfr","fdr3"),("key38",),start="1934",end="1940",location=("New York","New York","United States")),
            result("rail","International Railways of Central America","Vice president","employment","high",B,
                   "Contemporaneously documented in 1937–38; scholarly note reports service through 1942",EARLY,
                   "Phi Beta Kappa announcements identify Shepardson as vice president of International Railways of Central America. His archival register confirms that role.",
                   "A scholarly biographical note places his tenure into 1942. No original recruitment or resignation date establishes the last job immediately before OSS.",
                   ("key37","key38","fdr3"),("rail-note",),field="named"),
            result(None,"United States Embassy, London","Special assistant to the U.S. ambassador to Great Britain","government_assignment","medium",B,
                   "Documented in 1942; precedence or overlap with OSS not established",OPEN,
                   "The Roosevelt Library registration statement lists Shepardson as the U.S. ambassador's special assistant in 1942.",
                   "The finding aid also reports wartime OSS service but does not sequence them. The posting is not presented as a civilian job immediately before OSS.",
                   ("fdr3",),location=("London",None,"United Kingdom")),
            result("st-marks","St. Mark’s School","Teacher","employment","high",C,
                   "One year between Oxford and Harvard, as described in the 1938 profile",EARLY,
                   "Burgess reports Shepardson taught for a year at St. Mark’s School in Massachusetts after Oxford and before Harvard.",
                   "The school held an earlier teaching role. The specific academic year, subject, and appointment letter remain unverified.",
                   ("key38",),("fdr4","fdr5"),location=("Southborough","Massachusetts","United States"),field="named"),
            result("bates","Bates International Bag Co.","President","employment","high",B,
                   "1928–30, according to the Roosevelt Library register",EARLY,
                   "The descriptive list identifies Shepardson as president of Bates International Bag Co. in 1928–30 and locates a 1930 company statement.",
                   "The archival description is specific, but the corporate statement itself has not been examined. This is earlier employment, not his last job.",
                   ("fdr6",),field="named"),
            result("colgate","Colgate","Student; 1910 graduate","student","high",B,
                   "Graduated in 1910; start date unknown",EARLY,
                   "The Roosevelt Library and Burgess's profile identify Shepardson's 1910 graduation from Colgate.",
                   "Education is not employment by Colgate.",("fdr4","key38"),end="1910",
                   location=("Hamilton","New York","United States")),
            result("balliol","Balliol College, Oxford","Rhodes scholar in modern history","student","high",B,
                   "Rhodes Scholar from 1910; three years at Balliol; 1913 honors correspondence",EARLY,
                   "The archive describes three years of modern history at Balliol as a Rhodes Scholar and records his 1913 honors; the 1938 profile agrees.",
                   "Rhodes funding does not make Balliol an employer.",("fdr4","key38"),start="1910",end="1913",
                   location=("Oxford",None,"United Kingdom")),
            result("hls","Harvard Law School","Law student; 1917 graduate","student","high",B,
                   "1914–17 student materials; law degree reported in 1917",EARLY,
                   "The finding aid locates Shepardson's 1914–17 law-school materials, and Burgess reports that he took his Harvard law degree in 1917.",
                   "The law degree is student background, not Harvard employment or the date of bar admission.",
                   ("fdr5","key38"),start="1914",end="1917",location=("Cambridge","Massachusetts","United States")),
        ]
    if pos==(423,35):
        return [
            result("miami","Miami University Library","Assistant cataloguer / assistant to the librarian","employment","high",B,
                   "Early appointment reported in 1927–28; exact start and end dates differ or are unspecified",EARLY,
                   "The ACRL obituary identifies his initial appointment at Miami University Library; Zandonade describes the cataloguing role before Scripps.",
                   "This was a library job, separate from earning a degree there and from the Scripps Foundation employment.",
                   ("shera-obit","zandonade"),location=("Oxford","Ohio","United States"),field="named"),
            result("miami","Miami University","Student; A.B. in English","student","high",B,
                   "Graduation in 1925; enrollment date unknown",EARLY,
                   "Zandonade dates the Miami A.B. in English to 1925; the contemporary profile also identifies Miami as a school he attended.",
                   "The degree and subsequent library work are different affiliations.",
                   ("zandonade","acrl3"),end="1925",location=("Oxford","Ohio","United States")),
            result("yale","Yale University","Graduate student; master’s in English literature","student","high",B,
                   "Degree in 1927; precise attendance dates unknown",EARLY,
                   "Zandonade identifies a 1927 Yale master's degree; the 1944 profile confirms Yale education.",
                   "Yale is his educational affiliation only, not an employer.",
                   ("zandonade","acrl3"),end="1927",location=("New Haven","Connecticut","United States")),
            result("coi-org","Coordinator of Information","Reported assignment to the OSS predecessor","government_assignment","medium",C,
                   "Reported from 1941; no individual personnel action inspected",EARLY,
                   "A scholarly account identifies the 1941 assignment as service in the Coordinator of Information. The contemporary account retrospectively calls its 1941–44 span OSS.",
                   "Formal OSS establishment was in June 1942. The 1941 predecessor affiliation is qualified; no exact individual appointment, role title or transition is claimed.",
                   ("shera-study","acrl3"),("coi",),start="1941",location=("Washington","District of Columbia","United States")),
        ]
    return []


def organizations(db,pg,p):
    out=[existing_org(db,p+"army",ARMY_ID)]
    if pg==424:
        return out
    for key,oid in (
        (p+"cfr-org","9244edb3-b1aa-546a-b280-a12d8ae26f8b"),
        (p+"geb","3f869c60-8b0b-533e-aeb5-82b2ac7b53d0"),
        (p+"miami","12732bd1-3c3d-5557-91a2-116741345e66"),
        (p+"yale","918dedde-f9d1-5db1-8304-5c218a06b9b5"),
        (p+"coi-org","7717ee63-f94b-59b6-a06e-5b0f44350338"),
        (p+"st-marks","43eb1599-6dd7-5df1-b2dc-38539bded49e"),
        (p+"colgate","eef2b268-6ed2-5e7d-acf4-5e89cb45be91"),
        (p+"balliol","39cf8038-aaed-5f42-913a-e714d2527be1"),
        (p+"hls","3d1888ab-d78e-5a6c-a6f9-b517448ae986"),
        ("library-of-congress-b867","11a2ad2b-e917-5a2a-abe3-9c391b43a51a"),
        ("scripps-foundation-population-b867","4a78c90a-e5e2-51b7-ad0f-6ae548e9332a"),
    ):
        out.append(existing_org(db,key,oid))
    for key,name,kind,sector,place,aliases in (
        ("shipping-board","United States Shipping Board","federal agency","federal_government",
         ("Washington","District of Columbia","United States"),["U.S. Shipping Board"]),
        ("gray","P. N. Gray and Co.","shipping and purchasing agency","business_and_industry",
         (None,None,"United States"),["P.N. Gray and Co."]),
        ("rail","International Railways of Central America","railroad company","business_and_industry",
         (None,None,None),["IRCA"]),
        ("bates","Bates International Bag Co.","industrial company","business_and_industry",
         (None,None,None),["Bates International Bag Company"]),
    ):
        existing=db.execute("SELECT organization_id FROM organizations WHERE canonical_name=?",(name,)).fetchall()
        if existing:
            assert len(existing)==1
            out.append(existing_org(db,p+key,existing[0][0]))
            continue
        out.append(dict(key=p+key,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
            aliases=aliases,city=place[0],state_or_region=place[1],country=place[2],
            normalization_notes="Use the documented historical entity, not a client organization, successor, or parent company."))
    return out


def sources_for(pg,p,old):
    idx,army,tech,code=official()
    lo,hi=(23,46) if pg==423 else (1,3)
    docs=[dict(index_doc(idx,p,pg,lo,BOX),locator=f"Printed p. {pg}, rows {lo}–{hi}; location 230/86/40/05"),
          dict(army,key=p+"army",locator=f"Box 703, p. {pg}; reviewed comparisons with protected fields withheld"),
          dict(tech,key=p+"tech",locator="PDF images 44–46; dated enlistment and Reserve entries, civilian classification")]
    for cp in sorted({v[3] for (g,_),v in CARDS.items() if g==pg}):
        docs.append(dict(code,key=p+f"code{cp}",stable_url=code["stable_url"]+f"#page={cp}",
                         locator=f"PDF image {cp}; " + ("amended Students grouping" if cp==304 else "civilian occupation table")))
    if pg==424:
        return docs
    prior={s["key"]:s for s in old["sources"]}
    docs.extend(dict(prior[k],key=p+a) for a,k in (
        ("case","case-jesse-shera"),("miami-history","miami-scripps-history"),("sheputa","enterprise-charles-sheputa-2007"),
        ("sherbine","new-castle-news-edith-sherbine-1956"),("sherack","evening-herald-louis-sherack-1943"),
    ))
    fdr="https://www.fdrlibrary.org/documents/356632/390886/findingaid_shepardson.pdf/f127a67f-603b-45c9-bfc1-1650f43d157b"
    acrl="https://distantreader.org/stacks/journals/crl/crl-10115.pdf"
    for k,url,t,a,pub,date,loc,q in (
        ("cfr","https://www.cfr.org/support-cfr/whitney-h-shepardson-fellowship","The Whitney H. Shepardson Fellowship",
         None,"Council on Foreign Relations",None,"Biographical section: annual review editorship 1934–40 and distinctive OSS identity",B),
        ("key37","https://www.keyreporter.org/Media/Default/PdfArchives/TKRFall1937.pdf#page=4","The Key Reporter, Fall 1937",
         None,"Phi Beta Kappa","1937","PDF image 4; election to treasurer and explicit railways vice presidency",C),
        ("key38","https://www.keyreporter.org/Media/Default/PdfArchives/tkrwinter1938.pdf#page=5","Whitney Hart Shepardson",
         "W. Randolph Burgess","Phi Beta Kappa, The Key Reporter","1938","PDF image 5, printed p. 5; railways office and concurrent board and editorial roles",C),
        ("fdr3",fdr+"#page=3","Papers of Whitney Hart Shepardson, Registration Statement","Franklin D. Roosevelt Library",
         "Franklin D. Roosevelt Presidential Library and Museum",None,"PDF image 3; railways, Council editorship, wartime embassy and OSS roles",B),
        ("fdr4",fdr+"#page=4","Papers of Whitney Hart Shepardson, Descriptive List","Franklin D. Roosevelt Library",
         "Franklin D. Roosevelt Presidential Library and Museum",None,"PDF image 4, Box 1; Colgate, Balliol and 1913 correspondence",B),
        ("fdr5",fdr+"#page=5","Papers of Whitney Hart Shepardson, Descriptive List","Franklin D. Roosevelt Library",
         "Franklin D. Roosevelt Presidential Library and Museum",None,"PDF image 5, Box 2; P. N. Gray, General Education Board, Shipping Board and Harvard Law School",B),
        ("fdr6",fdr+"#page=6","Papers of Whitney Hart Shepardson, Descriptive List","Franklin D. Roosevelt Library",
         "Franklin D. Roosevelt Presidential Library and Museum",None,"PDF image 6, before Box 3; Bates presidency and 1930 company statement locator",B),
        ("shipping","https://www.govinfo.gov/content/pkg/GPO-CRECB-1924-pt1-v65/pdf/GPO-CRECB-1924-pt1-v65-13.pdf#page=2",
         "U.S. Shipping Board Staff Return, Congressional Record","United States Shipping Board","U.S. Government Publishing Office","1923-12-19",
         "Printed p. 412, PDF image 2; right-hand staff table; appointment and formal resignation dates",A),
        ("travel","https://www.govinfo.gov/content/pkg/SERIALSET-07583_00_00-022-1390-0000/pdf/SERIALSET-07583_00_00-022-1390-0000.pdf#page=4",
         "U.S. Shipping Board travel statement, fiscal year 1918","United States Shipping Board","U.S. Government Publishing Office","1918",
         "PDF image 4; Whitney H. Shepardson, attorney, October 1917",A),
        ("rail-note","https://www.ifz-muenchen.de/heftarchiv/1992_4_4_heideking.pdf#page=30",
         "Vierteljahrshefte für Zeitgeschichte, archival-document notes","Jürgen Heideking and Christof Mauch",
         "Institut für Zeitgeschichte München–Berlin","1992","PDF image 30, note 115; biographical context for railways office through 1942",C),
        ("acrl2",acrl+"#page=2","Appointments to College and University Library Positions: Jesse H. Shera",None,"College & Research Libraries","1944-12",
         "Printed p. 77, PDF image 2; Scripps reference and bibliography work and the 1940 Library of Congress appointment",C),
        ("acrl3",acrl+"#page=3","Appointments to College and University Library Positions: Jesse H. Shera (continued)",None,"College & Research Libraries","1944-12",
         "Printed p. 78, PDF image 3; education and retrospective 1941–44 label for wartime service",C),
        ("preface","https://dspace.gipe.ac.in/xmlui/bitstream/handle/10973/35966/GIPE-020490.pdf?isAllowed=y&sequence=3#page=4",
         "General Censuses and Vital Statistics in the Americas, preface","Irene B. Taeuber",
         "Library of Congress and Bureau of the Census / Gokhale Institute digital copy",
         "1943","Printed p. iv, image 4; identifies Shera as the first supervisor; scan host can restrict access",A),
        ("project","https://www.govinfo.gov/content/pkg/GOVPUB-GP3-63bb34b747b05042a7f07658742b0ed7/pdf/GOVPUB-GP3-63bb34b747b05042a7f07658742b0ed7.pdf#page=25",
         "United States Government Publications Monthly Catalog, March 1944","U.S. Government Printing Office",
         "U.S. Government Publishing Office","1944-03",
         "Image 25; government catalog and note identify the Library of Congress/Bureau of the Census cooperative project, founded in fall 1940",A),
        ("coi","https://www.archives.gov/research/guide-fed-records/groups/226.html",
         "Guide to Federal Records: Records of the Office of Strategic Services","National Archives","National Archives",None,
         "RG 226 §§226.1 and 226.2; institutional succession and June 1942 start, not individual personnel orders",A),
        ("shera-study","https://dialnet.unirioja.es/descarga/articulo/6038247.pdf#page=5",
         "Jesse Shera, the Wars and the Pietá: Social Epistemology as Criticism of Information Ontology","Rodrigo Porto Bozzetti and Gustavo Saldanha",
         "Brazilian Journal of Information Science: Research Trends","2017","PDF image 5; distinguishes his 1941 entry as service in COI",C),
        ("shera-obit","https://crln.acrl.org/index.php/crlnews/article/download/18966/21846#page=5","Jesse Shera obituary",None,
         "College & Research Libraries News","1982","PDF image 5; Miami University Library, Scripps and Library of Congress chronology",B),
        ("zandonade","https://www.ideals.illinois.edu/items/1798/bitstreams/6347/data.pdf#page=6",
         "Social Epistemology from Jesse Shera to Steve Fuller","Tarcisio Zandonade","Library Trends / University of Illinois IDEALS","2004",
         "Printed p. 815, PDF image 6; 1925 and 1927 degrees, Miami job and different retrospective Scripps endpoint",C),
        ("cua","https://guides.lib.cua.edu/c.php?g=1425439&p=10573474","History Fields and Professors: Eastern Europe – Sherbowitz-Wetzor",
         None,"Catholic University of America Library",None,"Teaching and stated 1939 Georgetown transfer; unresolved candidate only",B),
        ("aha","https://www.historians.org/wp-content/uploads/2024/08/1939-Annual-Report.pdf#page=46",
         "American Historical Association annual meeting proceedings","American Historical Association","American Historical Association",
         "1939-12-30","Printed p. 30, image 46; candidate Olgerd P. Sherbowitz-Wetzor listed with Georgetown",C),
        ("wetzor37","https://web.bc.edu/jsdc/jsl/wlet_19371001.pdf#page=85","Varia: faculty appointments",None,
         "Woodstock Letters / Boston College Digital Collections","1937-10-01",
         "Printed p. 433; assistant professor of mediaeval history appointment for the academic candidate, not OSS linkage",C),
    ):
        docs.append(source(p+k,url,t,a,pub,date,loc,q))
    return docs


def revise(part,p,old):
    def add(kind,key,**edits):
        item,=(x for x in old[kind] if x["key"]==key)
        part[kind].append(dict(item,**edits))

    def links(*keys,context=()):
        return [dict(source_key=p+k) for k in keys]+[dict(source_key=p+k,support_type="context_only") for k in context]

    add("affiliations","jesse-shera-library-congress-b867",role_title="Supervisor, Census Library Project",
        immediate_pre_oss=False,date_precision="Appointed in 1940; service reported through 1941",
        research_notes="The project preface and 1944 account confirm the title. This is the last documented civilian government work "
                       "before the wartime intelligence pathway, not a demonstrated direct transfer to formal OSS.")
    add("affiliations","jesse-shera-scripps-b867",role_title="Bibliographer and research associate",end_date=None,employer_name_status="named",
        date_precision="From 1928; sources report through 1938 or 1940",
        research_notes="A 1944 professional account describes work through 1940 and a later scholarly account through 1938. "
                       "Neither provides a signed separation record; the Scripps employer and tasks are corroborated.")
    add("claims","identity-jesse-h-shera-b867",identity_match_assessment=SHERA,
        temporal_assessment="The documented librarian and indexed person match; the 1941 affiliation requires the agency-name distinction.",
        evidence_paraphrase="The federal project preface, contemporary professional notice and institutional biography describe the same librarian.",
        sources=links("index","case","acrl2","acrl3","preface",context=("coi",)))
    add("claims","immediate-jesse-h-shera-b867",publication_status="needs_review",claim_confidence="low",
        claim_text="A direct Library of Congress-to-OSS transition is not demonstrated.",
        evidence_paraphrase="The Library of Congress title is well supported; contemporary and retrospective accounts use the OSS name for 1941.",
        identity_match_assessment=SHERA,
        temporal_assessment="Formal OSS begins June 1942; original transfer orders are needed.",
        match_notes="Superseded as an immediate claim. The last documented civilian appointment remains separately supported.",
        sources=links("acrl2","acrl3","case",context=("coi","shera-study")))
    add("claims","last-civilian-jesse-h-shera-b867",
        claim_text="The Library of Congress Census Library Project was Jesse Hauk Shera's last documented civilian government appointment before his wartime intelligence service.",
        evidence_paraphrase="The 1944 notice dates his 1940 appointment; the project's own preface confirms that he was its first supervisor.",
        identity_match_assessment=SHERA,
        temporal_assessment="The civilian job precedes the reported 1941 intelligence-service interval. No direct move from the civilian project to formal OSS is inferred.",
        match_notes="The project was at the Library of Congress and served multiple federal agencies. Do not infer Bureau of the Census employment from that support.",
        sources=links("preface","acrl2","case",context=("acrl3","coi","project")))
    add("claims","earlier-jesse-h-shera-b867",
        claim_text="Jesse Hauk Shera worked as bibliographer and research associate for the Scripps Foundation for Research in Population Problems.",
        evidence_paraphrase="Professional sources place him at the Foundation from 1928, performing bibliographic, cataloguing and reference work.",
        temporal_assessment="Earlier work is established. The 1944 notice describes work through 1940; Zandonade reports an endpoint of 1938. The departure date remains open.",
        match_notes="Keep Scripps separate from the earlier Miami University Library job and from his later Library of Congress work.",
        sources=links("acrl2","shera-obit","case",context=("miami-history","zandonade")))
    add("claims","conflict-louis-w-sherack-b867",identity_match_assessment=SHERACK,match_notes=SHERACK,
        sources=[dict(source_key=p+"index"),dict(source_key=p+"army",support_type="contradicts"),
                 dict(source_key=p+"sherack",support_type="context_only")])


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=load_old("evidence-page423-shepard-sheridan-review_batch-867_2026-10-17.json")
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    out=dict(bundle_version=P+"v1",reviewer="Before OSS: Box 703 documentary review",**{k:[] for k in fields})
    for pg in (423,424):
        p=P+f"p{pg}-"
        variants={(423,27):["Whitney Hart Shepardson","Whitney H. Shepardson"],
                  (423,28):["Cleatus E. Shepherd"],(423,35):["Jesse Hauk Shera"]}
        cases={r:(n,BOX,{(423,35):VER,REJECTED:"conflicting_sources"}.get((g,r),ARCHIVE),
                  count,identity,status,variants.get((g,r)),why,
                  f"Box {BOX}: {follow}",tuple(dict.fromkeys((*refs,"army"))),roles((g,r)))
               for (g,r),(n,count,identity,status,why,follow,refs) in ROWS.items() if g==pg}
        part=assemble(db,started,completed,sources_for(pg,p,old),organizations(db,pg,p),cases,
                      prefix=p,reviewer=out["reviewer"],page=pg,access_date=DATE)
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            name,_,identity,_,why,_,_=ROWS[pg,r]
            a.update(query_variant_type="box703_documentary_review",
                     query_text=f"{name}: printed index, exact eligible fields and bounded name scans, dated institutional and employment evidence.",
                     rejection_reasons=why,candidate_sources_rejected=int(identity in {U,AMB,"conflicting"}))
            if (pg,r)==(423,40):
                a["research_notes"]=("The Olgerd P. Sherbowitz-Wetzor sources document Slavic history teaching, "
                                     "but not a direct connection to the split-name OSS filing; no association is assigned.")
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        if pg==423:
            revise(part,p,old)
        for f in fields:
            out[f].extend(part[f])
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+name,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
