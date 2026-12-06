"""Reconcile Box 696's school, worksite, employer and Army evidence."""

import argparse
from contextlib import closing
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, ARMY_RECORD_LENGTH,
    PRINTED_BASIS, _card_context, _eligible_rows, _field, _tokens, _verified_scan,
    historical_entry_date,
)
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

BOX, DATE, P = 696, "2026-12-06", "b1432-box696-"
OUT = ROOT / f"research/evidence-box696-closeout_batch-1432_{DATE}.json"
H,F,POSS,U = "high_confidence","confirmed","probable","unresolved"
ID,VER,DONE,OCC,PRE = ("needs_identity_review","verified_employer_found",
                     "completed","occupation_only_found","documented_prewar_employer_found")
MARIO=("The printed name and nonshared protected field agree with the Army card and OSS interview. "
       "The card dates Army intake May 21, 1943; the board narrative says entered May 23, 1943. "
       "Retain both dates without treating them as proven separate administrative events. The interview, not the cooks code, names Palmer House.")
SENTMAN=("The board's entry CII agrees on the full name and protected field. It records November 27, 1917 and a September 1942 OSS assignment. "
         "The same-name January 1939 bulk card has a different field and cannot change the sequence. The neighboring entries' work does not belong to Sentman.")
SERA=("The printed prefixed field, full initialized name, and WAC card agree. The 1943 student directory and the School of Pharmacy's later "
      "alumni list independently align on campus and graduation. The pharmacists code cannot identify a job or workplace, and the WAC intake date is not an OSS accession date.")
SERENO=("The scholarly memorial, participant recollection and 1942 OWI archival citation describe the same political-science researcher. "
        "The indexed name is distinctive but has no service field, and these records do not establish his OSS transfer. "
        "Keep the candidate qualified and do not attach Paolo Sereno's records.")
BORIS=("The Smithsonian record, contemporary interview and aviation history describe the same aviator as the already linked wartime personnel profile. "
       "The Holland Tunnel was a worksite, the Sikorsky and Helicopter Corporation roles are distinct, and the dates do not prove the immediate OSS predecessor.")

# Visual index facts and per-person disposition; typed evidence roles are separate.
ROWS={
    (419,26):("Mary Semack",5,H,TEMPORAL,"The nonshared printed prefixed field, full name and Auxiliary card agree. The verified code describes general maids; it names no household, agency or hotel.",
              "Find the first Auxiliary appointment, later OSS reporting date and dated civilian workplace.",("wac-history",)),
    (419,27):("Hercules J Sembrakis",5,H,TEMPORAL,"The exact Army card dates U.S. intake. The roster and published history identify the same corporal, and the latter describes earlier Greek Army service without a dated posting.",
              "Seek the Greek service record and original U.S. orders; keep the two national services separate.",("greek-roster","greek-history")),
    (419,28):("Amato A Semenza",5,H,ARCHIVE,"The Congressional tribute gives wartime Signal and Psychological Warfare assignments, but neither it nor one initialized Army literal dates a predecessor unit before OSS.",
              "Seek signed service entries and the civilian work statement; do not promote later New York Guard duty.",("semenza",)),
    (419,29):("Agnes T Semin",6,U,ARCHIVE,"The printed field is not an eligible Army field and the unbridged county-history name does not identify her wartime employment.",
              "Check signed surname, branch marker and civilian workplace directly in the jacket.",()),
    (419,30):("Antonino J Seminara",5,H,OCC,"The protected card dates March 1941 intake and records a stenographer/typist group, not a named office.",
              "Seek the actual office and initial reporting order.",()),
    (419,31):("Mario V Semolich",5,F,VER,MARIO,"Request original induction and assignment orders and hotel records. Do not infer a precise departure date or transfer from the reported two-day difference.",("board-start","board-cook","board-summary")),
    (419,32):("Alfonso A Senatore",5,H,TEMPORAL,"Matching initialized field is a November 1942 Reserve entry with a residual managers-and-officials code.",
              "Find a signed civilian business and the active reporting order, not a guessed branch or firm.",()),
    (419,33):("Frank J Senft",5,H,TEMPORAL,"The nonshared field, both initials and compatible Army context support the earlier review's one-letter Senft/Senfft variation. Do not correct the printed spelling.",
              "Check signed surname and a dated lithography employer rather than treating the Army category as payroll evidence.",()),
    (419,34):("Lester L Seng",5,H,TEMPORAL,"Exact Army intake on June 17, 1942 does not establish which agency or unit preceded OSS. The recorded occupation code has no verified label in the checked edition.",
              "Find the precise civilian title and original duty order; do not map the code by resemblance.",()),
    (419,35):("Frederick A Senger",5,H,TEMPORAL,"The matching field dates January 1943 Army intake and gives a broad machine-shop group, not a named employer.",
              "Locate the employer and first posting independently, without assigning Helen's row or identity.",()),
    (419,36):("Helen L Senger",5,U,ARCHIVE,"No independent employer or earlier appointment links to this exact unnumbered filing.",
              "Find the signed name and dated work statement; do not rely on the adjacent same surname.",()),
    (419,37):("Royal F Sengstacken",5,H,TEMPORAL,"The nonshared field matches Royal F. Sengstacken Jr. and the Reserve card distinguishes him from the older physician already documented in 1919. The acting category does not name a production.",
              "Find a dated theater or radio employer and first active-duty order. Do not transfer the physician's roles.",("nyu-senior",)),
    (419,38):("Edward Senior",5,U,ID,"One Army literal lead lacks a bridge to the printed captain grade and no earlier workplace is documented.",
              "Verify the signed grade, branch and two corroborating identifiers before using the lead.",()),
    (419,39):("Faith A Senior",5,U,ARCHIVE,"No independent evidence links the exact printed name to a dated earlier affiliation. The neighboring surname is not an identity link.",
              "Compare the signed cover sheet and civilian employment line without borrowing Edward Senior's rank.",()),
    (419,40):("Louis P Senser",5,U,ARCHIVE,"The unnumbered initialized entry lacks an identity bridge to named earlier employment.",
              "Seek signed middle name, branch and earlier appointment; treat spelling variants as search leads only.",()),
    (419,41):("John W Senter",5,U,ID,"The index prints CAMDR. A wartime OWI and Army officer candidate lacks an independent link to the printed grade or this filing.",
              "Find the signed grade, branch and reporting order. Do not assume the officer in a restitution history is the index person.",()),
    (419,42):("Amos E Sentman",5,F,DONE,SENTMAN,"Request the precise 1942 transfer order and any original civilian statement. Preserve the interview's Regular Army predecessor without naming a unit.",("board-sentman","board-register")),
    (419,43):("Sylvester J Sepanski",5,U,ID,"The single initialized Army literal has no matching printed field or independent OSS identification.",
              "Compare the signed file and an independent military or civilian employer record.",()),
    (419,44):("August V Sepetauc",5,H,OCC,"The exact initialized card dates February 1942 Army entry and classifies meatcutting outside slaughtering and packing houses.",
              "Identify the actual meat retailer or other establishment, and the first posting.",()),
    (419,45):("Toshiye A Sera",5,H,OCC,SERA,"Find the June 1944 duty orders and any pharmacy employment record. Keep the graduation, occupation category and OSS assignment distinct.",("relocation","pharmacy","wac-history")),
    (419,46):("Anthony Serao",5,U,ARCHIVE,"The exact unnumbered record lacks a dated military or civilian employment bridge.",
              "Recover the signed name and work history; do not move Toshiye Sera's information across the spelling boundary.",()),
    (420,1):("Walter Sereda",2,H,TEMPORAL,"The nonshared exact field corroborates January 1942 Army intake despite two literal leads. The 999 field supplies no interpretable occupation or employer.",
             "Seek the signed employment history and first assignment. Do not choose the other same-name Army card.",()),
    (420,2):("Anthony J Serelis",2,H,TEMPORAL,"The protected card dates September 1942 Army intake. The later Greek-American unit roster helps identify him but does not name the civilian restaurant or first posting.",
             "Find the named food-service employer and the first assignment orders.",("serelis-roster",)),
    (420,3):("William Seremitis",2,H,TEMPORAL,"The exact nonshared field and same first name support the prior linked one-vowel form William G. Seremetis. Preserve the printed spelling and record the middle initial as a sourced variant.",
             "Locate a signed copy and an independent dated retail employer. The code does not identify one.",()),
    (420,4):("Renzo Sereno",2,POSS,PRE,SERENO,"Locate the signed September 1942 OWI letter in RG 208, Box 1080, and an OSS appointment or direct file crosswalk.",("sereno-memorial","sereno-owi","chicago-recollection")),
    (420,5):("Boris Sergievsky",2,H,PRE,BORIS,"Find the contractor on the tunnel, any breaks in the Sikorsky appointment, the Helicopter Corporation separation date, and the military appointment and transfer orders.",("sergievsky-interview","sikorsky-archive","sergievsky-vintage","sergievsky-memoir")),
    (420,6):("Edwin P Serian",2,H,TEMPORAL,"A matching field dates October 1942 intake. The recorded occupation code was not assigned a label from an unverified dictionary mapping.",
             "Find an independently verified occupation key or original signed work statement and duty order.",()),
    (420,7):("Alexander Serigos",4,U,ID,"The protected comparison misses and no exact Army literal supplies a corroborating case.",
             "Find the signed original field and a second wartime identifier before testing spellings.",()),
    (420,8):("Robert L Seriven",2,U,ARCHIVE,"Seriven is the visible printed surname. Similar Scriven entries do not support a correction or dated workplace.",
             "Read the signature and signed prior employment before assigning any variant.",()),
    (420,9):("Albert Serkes",2,U,ARCHIVE,"The bare name gives neither an eligible field nor a securely dated predecessor.",
             "Locate the original application and corroborate a full name, earlier work and OSS appointment.",()),
    (420,10):("Edna D Serlick",2,POSS,ID,"An indexed 1941 Springfield yearbook lead and a postwar directory suggest a school candidate, but neither establishes the OSS appointment.",
              "Verify signed identity and pre-1945 employment; a school record and later candidate cannot establish an employer.",("serlick-yearbook",)),
}
PRIORS={(419,31):VER,(419,42):DONE,(420,4):PRE,(420,5):PRE}
RANKS={(419,33):"SGT",(419,38):"CAPT",(419,41):"CAMDR",(419,45):"CPL"}
CARDS={
    (419,26):("110343","207",ENTRY),(419,27):("050443","619",ENTRY),(419,30):("050341","137",ENTRY),
    (419,31):("210543","226",ENTRY),(419,32):("041142","097",RES),(419,33):("120842","446",ENTRY),
    (419,34):("170642","583",ENTRY),(419,35):("180143","678",ENTRY),(419,37):("080842","002",RES),
    (419,44):("110242","558",ENTRY),(420,1):("090142","999",ENTRY),(420,2):("190942","227",ENTRY),
    (420,3):("220643","072",ENTRY),(420,6):("021042","411",ENTRY),
}
WAC=(419,45)
LITERALS={(419,n):1 for n in (26,27,28,30,31,32,34,35,38,42,43,44,45)} | {(420,1):2,(420,2):1,(420,6):1}
CODES={
    (419,26):(172,"Maids, general"),
    (419,27):(173,"Occupations in manufacture of textiles, not elsewhere classified"),
    (419,30):(171,"Stenographers and typists"),(419,31):(172,"Cooks, except private family"),
    (419,32):(171,"Managers and officials, not elsewhere classified"),(419,33):(173,"Lithographers"),
    (419,35):(174,"Machine-shop and related occupations (metal), not elsewhere classified"),
    (419,37):(170,"Actors and actresses"),(419,44):(174,"Meatcutters, except in slaughtering and packing houses"),
    WAC:(171,"Pharmacists"),(420,2):(172,"Waiters and waitresses, except private family"),
    (420,3):(171,"Retail managers"),
}


def verify_wac_private_card(archive,member,expected):
    """Review an exact printed post-conversion card without widening the AUX gate."""
    assert member.comparison_basis==PRINTED_BASIS and not member.shared_identifier
    digest=hashlib.sha256()
    hits=[]
    with ZipFile(archive) as z, z.open(ARMY_BULK_MEMBER) as f:
        for count,rec in enumerate(f,1):
            assert len(rec)==ARMY_RECORD_LENGTH and rec[-2:]==b"\r\n"
            digest.update(rec)
            if rec[:8]==member.identifier:
                code=_field(rec,41,47)
                assert historical_entry_date(code)>="1943-09-01"
                assert (_field(rec,47,51),_field(rec,51,53))==("PVT","8W")
                assert _tokens(_field(rec,8,32))==_tokens(expected)
                layout,_,_,occupation=_card_context(rec)
                hits.append((code,occupation,layout))
    assert count==ARMY_BULK_RECORDS and digest.hexdigest()==ARMY_BULK_SHA256
    assert len(hits)==1
    return hits[0]


def verify(db,archive):
    raw=db.execute("""SELECT source_page,source_row_number,display_name,COALESCE(rank_raw,''),
        COALESCE(notes_raw,''),archive_location,last_name,first_name,middle_name_or_initial,suffix,
        COALESCE(serial_number_normalized,'') FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(r)[:6] for r in raw]==[(pg,r,v[0],RANKS.get((pg,r),""),"","230/86/40/04") for (pg,r),v in ROWS.items()]
    ids,diagnostic=plan(db,419,420,True)
    selected={k:(v["page"],v["row"]) for k,v in diagnostic.items() if (v["page"],v["row"]) in ROWS}
    assert set(selected.values())==(set(CARDS)-{(419,26)})|{(420,7)}
    assert all(not diagnostic[k]["shared_identifier"] and diagnostic[k]["comparison_basis"]=="exact_eight_digit" for k in selected)
    prefixed,_=_eligible_rows(db,source_page=419,row_start=26,row_end=46,include_waac_prefix=True)
    paired={}
    for field,items in prefixed.items():
        for m in items:
            if m.comparison_basis==PRINTED_BASIS:
                assert not m.shared_identifier
                paired[m.source_row_number]=m
                if m.source_row_number==26:
                    ids[field]=[m]
                    selected[m.source_record_id,m.person_id]=(419,26)
    assert set(paired)=={26,45}
    found={}
    spelling={(419,33):("SENFFT","FRANK","J"),(419,37):("SENGSTACKEN","ROYAL","F","JR"),(420,3):("SEREMETIS","WILLIAM","G")}
    for x in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        p=selected.get((x.source_record_id,x.person_id))
        if p:
            assert p not in found and x.alignment==("name_conflict" if p in {(419,33),(420,3)} else "name_agrees")
            assert p not in spelling or tuple(_tokens(x.army_name))==spelling[p]
            found[p]=(x.entry_date_code,x.occupation_code,x.card_layout)
    assert found==CARDS
    assert verify_wac_private_card(archive,paired[45],"SERA TOSHIYE A")==("080644","025",ENTRY)
    counts={}
    for i in range(0,len(raw),12):
        probes={f"{p}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
            for p,r,_,_,_,_,s,f,m,x,v in raw[i:i+12]}
        hits=scan_name_leads_bounded(archive,probes)
        assert not any(h.saturated for h in hits.values())
        counts.update({tuple(map(int,k.split(":"))):len(h.leads) for k,h in hits.items() if h.leads})
    assert counts==LITERALS


BOARD="https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full"
INTERVIEW="https://www.newyorker.com/magazine/1940/11/09/sergievsky"
MEMORIAL="https://www.cambridge.org/core/services/aop-cambridge-core/content/view/850CE565AD20916EEE1AF3A449024752/S0003055400283214a.pdf/div-class-title-the-rev-arthur-a-north-s-j-div.pdf"


def bibliography(page,p,prior):
    idx,army,tech,code=official()
    first,last=(26,46) if page==419 else (1,10)
    out=[dict(index_doc(idx,p,page,first,BOX),locator=f"Printed p. {page}, rows {first}–{last}; location 230/86/40/04"),
         dict(army,key=p+"army",locator=f"Box 696, p. {page}; exact and contextual name comparisons; protected fields withheld"),
         dict(tech,key=p+"tech",locator="PDF images 44–46; regular and reserve card layout, date and civilian field")]
    for image in sorted({i for pos,(i,_) in CODES.items() if pos[0]==page}):
        labels=", ".join(dict.fromkeys(l for pos,(i,l) in CODES.items() if pos[0]==page and i==image))
        out.append(dict(code,key=p+f"code{image}",stable_url=code["stable_url"]+f"#page={image}",locator=f"PDF image {image}; {labels}"))
    existing={
        419:{"semenza":"govinfo-semenza-b859","greek-roster":"ossog-sembrakis-b859"},
        420:{"serelis-roster":"uswm-serelis-b860","chicago-recollection":"degrazia-sereno-b860","sereno-context":"rihs-sereno-b860",
             "smithsonian":"smithsonian-sergievsky-b860","sikorsky-date":"newyorker-sergievsky-b860","aviation-history":"historynet-sergievsky-b860"},
    }
    for k,old in existing[page].items():
        out.append(dict(prior[old],key=p+k))
    entries={
        419:[
            ("wac-history","https://history.army.mil/portals/143/Images/Publications/catalog/30-14.pdf#page=34",
             "The Women's Army Corps, 1945–1978","Bettie J. Morden","U.S. Army Center of Military History","1990",
             "Printed p. 12; law establishing the Women's Army Corps on July 1, 1943",A),
            ("relocation","https://digicoll.lib.berkeley.edu/record/176281/files/cubanc_35_1_00263103ta.pdf#page=31",
             "Directory of American Students of Japanese Ancestry","National Japanese American Student Relocation Council",
             "University of California, Berkeley, Bancroft Library (digital copy)","1943-06",
             "Printed p. 28, PDF image 31; Toshiye Sera listed at University of Colorado, Boulder",B),
            ("pharmacy","https://digitalcollections.cuanschutz.edu/downloads/b9bes-asm49/CUHSLSSP_M448.pdf#page=7",
             "School of Pharmacy News: Alumni roll",None,"University of Colorado Health Sciences Center","2000-01-19",
             "Printed p. 7; Toshiye A. Sera recorded as a graduate in 1943; list introduction p. 6 specifies graduation years",B),
            ("greek-history","https://dokumen.pub/after-the-battle-behind-the-scenes-with-the-oss-in-greece-186.html",
             "OSS Behind the Lines in Greece","Robert E. Perdue","After the Battle","2019",
             "Issue 186, printed pp. 5–6; identifies Corporal Sembrakis and reports earlier Greek Army service",C),
            ("nyu-senior","https://archives.med.nyu.edu/_flysystem/fedora/nyumed_1404_OBJ.pdf#page=9",
             "New York University and Bellevue Hospital Medical College, Announcements 1919–1920",None,
             "NYU Health Sciences Library Archives","1919","PDF image 9; older namesake Royal Sengstacken, M.D. listed in surgery",B),
            ("board-start",BOARD+"#page=26","OSS board of officers report on arrival at Naples",
             "OSS Board of Officers","Hoover Institution Library & Archives","1944-05","Goodfellow papers, entry CXVII, printed p. 26: May 23 Army entry in the board narrative",A),
            ("board-cook",BOARD+"#page=27","OSS board of officers report on arrival at Naples",
             "OSS Board of Officers","Hoover Institution Library & Archives","1944-05","Goodfellow papers, entry CXVII continuation, printed p. 27; Palmer House cook and recruitment context",A),
            ("board-summary","https://digitalcollections.hoover.org/internal/media/dispatcher/331577/full#page=12",
             "OSS board report: Semolich summary entry","OSS Board of Officers","Hoover Institution Library & Archives","1944-05",
             "Goodfellow papers, PDF image 12; confirms civilian cook at Palmer House, does not resolve May Army date discrepancy",A),
            ("board-sentman",BOARD+"#page=64","OSS board of officers report on arrival at Naples",
             "OSS Board of Officers","Hoover Institution Library & Archives","1944-05-17","Goodfellow papers, entry CII: Regular Army entry and OSS assignment; PDF image 64",A),
            ("board-register","https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=18",
             "OSS board report: Interview register","OSS Board of Officers","Hoover Institution Library & Archives","1944-05",
             "Printed p. 17, entries 495–496; separate Semolich and Sentman interview locators",A),
        ],
        420:[
            ("sereno-memorial",MEMORIAL+"#page=1","News and Notes: Memorial to Renzo Sereno",None,
             "American Political Science Review / Cambridge University Press","1966",
             "Printed p. 487; University of Rome degrees, Mosca assistantship, Chicago research and wartime OWI",C),
            ("sereno-owi","https://www.altreitalie.it/kdocs/78692/17.pdf#page=16",
             "The politics of Christopher Columbus and World War II","George E. Pozzetta and Gary R. Mormino","Altreitalie","1998",
             "PDF image 16, note 25; Renzo Sereno to Eugene Katz, September 26, 1942, OWI records, Box 1080",C),
            ("sergievsky-interview",INTERVIEW,"Sergievsky",None,"The New Yorker","1940-11-09",
             "Original printed issue; work on Holland Tunnel, Sikorsky chronology and 1940 helicopter ownership and test work",C),
            ("sikorsky-archive","https://sikorskyarchives.com/wp-content/uploads/archives-newsletters/NEWS-2000-06.pdf#page=4",
             "Sikorsky Archives News: Earlier flight test history",None,"Igor I. Sikorsky Historical Archives","2000-06",
             "PDF image 4; aviation archive dates Sergievsky's S-42 work in 1934",B),
            ("sergievsky-vintage","https://eaavintage.org/october-mystery-answer/","October 2013 Mystery Plane: de Bothezat GB-5",None,
             "Vintage Aircraft Association","2013-10","Biographical account reports a 1932 return to Sikorsky and the later helicopter-company role; exact date of OSS transfer not independently authenticated",C),
            ("sergievsky-memoir","https://press.syr.edu/supressbooks/310/airplanes-women-and-song/",
             "Airplanes, Women, and Song: Memoirs of a Fighter Ace, Test Pilot, and Adventurer",
             "Boris Sergievsky; editors Allan Forsyth and Adam Hochschild","Syracuse University Press","2017",
             "Publisher's memoir description confirms the White Army, 1923 U.S. arrival and Sikorsky work; does not give precise U.S. payroll dates",C),
            ("serlick-yearbook","https://theclassalbum.com/p/gladys-frances-lever-1941",
             "Indexed 1941 Caduceus yearbook activity roster",None,"The Class Album (discovery only)","1941",
             "Indexed text names Edna Serlick; original Springfield City Library yearbook item caduceus1941high still needs inspection","E_discovery_only"),
        ],
    }
    return out+[source(p+k,url,title,author,repo,date,loc,q) for k,url,title,author,repo,date,loc,q in entries[page]]


def organizations(db,page,p):
    known={
        419:{"army":ARMY_ID,"waac":"13cb93ac-0a5a-5267-8bc3-4a0c36294476","wac":"6de4acc9-1159-53e0-b9aa-887ba656b902",
             "colorado":"a8b04832-946d-527b-9c16-854d9052f157","greece":"6cb219a8-d038-5df4-b023-14fe8bd65d8b",
             "palmer-house-b859":"bb489c98-ec81-5373-bf61-418d261f0dd1"},
        420:{"army":ARMY_ID,"owi":"c48b74b9-1a67-5480-bb47-8dd73d10abf4",
             "uchicago-canonical-b860":"f2c878b0-ee44-573d-ab30-7e4282bc85e5",
             "sikorsky-aircraft-b860":"d94423ad-76bd-5906-bb31-efdf9ee8d1b1",
             "helicopter-corp-america-b860":"248ec8c1-f3b4-5a11-8cf7-da677becc20e"},
    }
    revisions={"palmer-house-b859","uchicago-canonical-b860","sikorsky-aircraft-b860","helicopter-corp-america-b860"}
    orgs=[existing_org(db,k if k in revisions else p+k,n) for k,n in known[page].items()]
    if page==419:
        orgs.append(existing_org(db,"us-army-canonical-b859",ARMY_ID))
    else:
        orgs.append(dict(key=p+"rome",canonical_name="University of Rome",historical_name="University of Rome",
             organization_type="university",sector="academia_and_research",city="Rome",country="Italy",
             normalization_notes="Historical university as named in the professional-journal memorial. Student status is not a payroll appointment."))
    return orgs


def roles(pos):
    if pos==(419,31):
        return []  # Reconcile the existing dated employer and identity claims in place.
    if pos==(420,4):
        return [
            result("rome","University of Rome","Political science student; later held a doctorate","student","medium",C,
                   "Before U.S. visit in 1933; degree date not stated",EARLY,
                   "The political-science memorial attributes his degrees and early work with Gaetano Mosca to his time at the University of Rome.",
                   "This supports schooling for the probable candidate, not an employment contract or an exact dissertation date.",("sereno-memorial",)),
            result("owi","Office of War Information","Wartime staff member; unit to be verified","government_assignment","medium",C,
                   "Wartime service independently placed in September 1942; first OSS date not established",OPEN,
                   "The memorial identifies wartime OWI service. An archival reference in a scholarly article dates correspondence to September 26, 1942.",
                   "The evidence supports OWI work for the probable candidate but does not establish an immediate or last affiliation. No precise title ascribed.",
                   ("sereno-memorial","sereno-owi"),("sereno-context",),location=(None,None,"United States")),
        ]
    if pos==(420,5):
        return [
            result(None,"Holland Tunnel construction project","Construction laborer","employment","high",C,
                   "After arriving in 1923 and before early civilian aircraft work; exact payroll dates unestablished",EARLY,
                   "The contemporary interview records Sergievsky working on Holland Tunnel excavation before his Sikorsky pilot career.",
                   "The tunnel is a worksite, not a contractor. The source does not identify the person or organization issuing wages.",
                   ("sergievsky-interview",),("sergievsky-memoir",),field="unnamed",location=("New York City","New York","United States")),
            result(None,"Russian military","Infantry officer and pilot in World War I","military_assignment","high",C,
                   "First World War; initial and final exact posting dates unstated",EARLY,
                   "The publisher's description of Sergievsky's memoir identifies infantry and aviation roles during World War I.",
                   "This is earlier military service, not an Army Air Forces or OSS posting and not a civilian employer.",
                   ("sergievsky-memoir","sergievsky-vintage"),location=(None,None,"Russia")),
        ]
    if pos not in CARDS and pos!=WAC:
        return []
    raw=(CARDS[pos] if pos!=WAC else ("080644","025",ENTRY))[0]
    day=historical_entry_date(raw)
    basis=EARLY if day<"1942-06-13" else OPEN
    org,label=("waac","Women's Army Auxiliary Corps") if pos==(419,26) else ("wac","Women's Army Corps") if pos==WAC else ("army","U.S. Army")
    event=("Auxiliary Corps intake" if pos==(419,26) else "Women's Army Corps intake" if pos==WAC else
           "Enlisted Reserve Corps entry" if CARDS[pos][2]==RES else "Army intake")
    timing=("Reserve entry is not an active-duty or OSS reporting date." if "Reserve" in event
            else "The record dates this intake, not a first posting or OSS transfer.")
    ctx={WAC:("wac-history",),(419,26):("wac-history",),(419,27):("greek-roster",),(420,2):("serelis-roster",)}.get(pos,())
    out=[result(org,label,event+"; first posting not established","military_assignment","high",A,
                "Dated personnel-card event only",basis,f"The matching personnel card dates {event} to {day}.",
                timing,("army","tech"),ctx,start=day)]
    if pos in CODES:
        image,group=CODES[pos]
        out.append(result(None,None,group,"unknown","medium",A,"Civilian classification recorded at intake",basis,
                     f"The Army card records the civilian occupational group {group}.",
                     "The category is not evidence of a named workplace, last civilian employer or military assignment.",
                     ("army",f"code{image}")))
    if pos==WAC:
        out.append(result("colorado","University of Colorado, Boulder, School of Pharmacy","Pharmacy student; 1943 graduate","student","high",B,
                     "Listed in June 1943; graduation year 1943; before June 1944 WAC intake",OPEN,
                     "The 1943 student directory places Sera at the University of Colorado, Boulder; the school's alumni list records the exact initialized name and 1943 graduation.",
                     "Education, not employment. The Army card independently supports a civilian occupational classification, not an OSS start date, licensing or pharmacy payroll.",
                     ("relocation","pharmacy"),("army",),end="1943",location=("Boulder","Colorado","United States")))
    if pos==(419,27):
        out.append(result("greece","Greek Army","Earlier service in the Greek Army (reported)","military_assignment","medium",C,
                     "Reported before emigration and before U.S. Army entry in April 1943; exact dates and unit unknown",EARLY,
                     "The historical account identifies Sembrakis as a corporal in the OSS and reports earlier service in the Greek Army.",
                     "The wartime roster corroborates the later service context. No Greek appointment or precise OSS predecessor is established.",
                     ("greek-history",),("greek-roster","army"),location=(None,None,"Greece")))
    return out


def revise(part,page,p,old):
    def links(*names,context=()):
        return [dict(source_key=p+k) for k in names]+[dict(source_key=p+k,support_type="context_only") for k in context]

    if page==419:
        affiliations={
            "mario-semolich-palmer-house-b859":dict(
                date_precision="Before Army entry in May 1943; Army card and board give May 21 and May 23; hotel dates unestablished",
                research_notes=MARIO,employer_name_status="named"),
            "amos-sentman-army-b859":dict(research_notes=SENTMAN),
        }
        claims={
            "identity-mario-semolich-b859":dict(temporal_assessment=MARIO,sources=links("board-start","army",context=("board-register",))),
            "mario-semolich-palmer-house-last-civilian-b859":dict(
                temporal_assessment=MARIO,evidence_paraphrase="The board explicitly reports the civilian cook job and names Palmer House. The matching Army record separately records a broad cooks category.",
                sources=links("board-cook","board-summary",context=("army","board-start"))),
            "amos-sentman-army-immediate-b859":dict(
                temporal_assessment=SENTMAN,sources=links("board-sentman",context=("board-register",))),
        }
    else:
        affiliations={
            "renzo-sereno-uchicago-b860":dict(
                research_notes="The memorial corroborates Chicago research, and the participant recollection describes the assistantship. The exact start and end and the link to the indexed OSS entry remain unproven.",
                employer_name_status="named"),
            "boris-sergievsky-sikorsky-b860":dict(
                date_precision="Documented as a test pilot in 1934 and 1937. The 1940 interview places departure around 1938; continuity is not established.",
                research_notes="Contemporary and retrospective accounts differ on the early sequence. Do not infer continuous service from the first reported association.",
                employer_name_status="named"),
            "boris-sergievsky-helicopter-b860":dict(
                role_title="Vice-president and test pilot; also described as an owner",
                date_precision="Vice-president and active test pilot documented in 1940; exact appointment and departure dates not established",
                research_notes="The 1940 interview reports ownership and test flights, and the August article gives the title. The aviation history places activity through 1944, but the exact end and what immediately preceded Army or OSS remain uncertain.",
                employer_name_status="named"),
        }
        claims={
            "renzo-sereno-uchicago-other-b860":dict(
                evidence_paraphrase="A participant recalls his research assistantship with Harold Lasswell and the journal memorial independently places him among the University of Chicago political-science researchers.",
                temporal_assessment="Earlier work is documented for the probable candidate, not a confirmed immediately prior assignment.",
                sources=links("chicago-recollection","sereno-memorial",context=("sereno-owi","sereno-context",))),
            "boris-sergievsky-sikorsky-other-b860":dict(
                evidence_paraphrase="The flight archive documents Sikorsky flying in 1934, the Smithsonian record agrees for 1937, and a 1940 interview recalls his test pilot career.",
                temporal_assessment="Documented earlier employment. The sources differ in their account of the early timeline, so no continuous term or exact appointment date is asserted.",
                sources=links("sikorsky-archive","smithsonian","sergievsky-interview",context=("sergievsky-vintage",))),
            "boris-sergievsky-helicopter-other-b860":dict(
                claim_text="In 1940 Boris V. Sergievsky was vice-president and a test pilot at the Helicopter Corporation of America.",
                evidence_paraphrase="The August print profile gives the vice-presidential title; the November interview describes his ownership role and current test flight work.",
                temporal_assessment="The contemporary sources establish the 1940 role; a later reported 1944 endpoint does not show a direct transfer into OSS.",
                sources=links("sikorsky-date","sergievsky-interview",context=("sergievsky-vintage",))),
        }
    for name,edits in affiliations.items():
        a,=(v for v in old["affiliations"] if v["key"]==name)
        part["affiliations"].append(dict(a,**edits))
    for name,edits in claims.items():
        a,=(v for v in old["claims"] if v["key"]==name)
        part["claims"].append(dict(a,**edits))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old={}
    for page,slug in ((419,"419-selvig-serao-review_batch-859"),(420,"420-sereda-sevcik-review_batch-860")):
        old[page]=json.loads((ROOT/f"research/evidence-page{slug}_2026-10-16.json").read_text(encoding="utf-8"))
    sources={s["key"]:s for bundle in old.values() for s in bundle["sources"]}
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    out=dict(bundle_version=P+"v1",reviewer="Before OSS: Box 696 documentary review",**{f:[] for f in fields})
    variants={(419,33):["Frank J. Senfft"],(419,37):["Royal F. Sengstacken Jr."],(420,3):["William G. Seremetis"]}
    for page in (419,420):
        p=P+f"p{page}-"
        cases={r:(n,BOX,PRIORS.get((pg,r),ARCHIVE),count,i,status,variants.get((pg,r)),evidence,
                  f"Box {BOX}: {follow}",tuple(dict.fromkeys((*refs,"army"))),roles((pg,r)))
               for (pg,r),(n,count,i,status,evidence,follow,refs) in ROWS.items() if pg==page}
        part=assemble(db,started,completed,bibliography(page,p,sources),organizations(db,page,p),cases,
                      prefix=p,reviewer=out["reviewer"],page=page,access_date=DATE)
        revise(part,page,p,old[page])
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            n,_,i,_,evidence,*_=ROWS[(page,r)]
            a.update(query_variant_type="box696_documentary_review",
                     query_text=f"{n}: original row, protected Army and bounded exact-name comparison where applicable, and targeted employer, military and institutional sources.",
                     rejection_reasons=evidence,candidate_sources_rejected=int(i in {U,POSS} or (page,r) in {(419,37),(419,42)}))
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        for key in fields:
            out[key].extend(part[key])
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+key,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
