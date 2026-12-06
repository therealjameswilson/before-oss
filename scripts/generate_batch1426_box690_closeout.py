"""Box 690: dated career evidence, separate file identities and an exact WAAC bridge."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _eligible_rows, _tokens, _verified_scan, historical_entry_date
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

DATE, BOX, PAGE, P = "2026-12-06", 690, 416, "b1426-box690-"
OUT = ROOT / f"research/evidence-box690-closeout_batch-1426_{DATE}.json"
U,H,CONF,PR,X,AMB = "unresolved","high_confidence","confirmed","probable","conflicting","ambiguous"
ID,VER,OCC,CON,PRE = "needs_identity_review","verified_employer_found","occupation_only_found","conflicting_sources","documented_prewar_employer_found"
SCHURR = ("The exact initialized name and the obituary's explicit OSS economist identification agree with the NBER "
          "publication and RFF's account of his government research. The obituary dates NBER entry to 1939. "
          "The original front matter attributes the coauthored study to Schurr by December 1943; neither that "
          "edition nor the January 1944 publication dates his NBER departure or the precise federal appointment.")
SCHURMAN = ("The exact protected field and initialized name link the Cornell student and Army veteran Joseph Rathborne "
            "Schurman to the indexed technician. Harvard and the Washington Post independently document his subsequent "
            "OSS wartime service. The November 1942 Army event is reserve entry, not proof of active duty or a first posting.")
HELEN = ("The exact printed Women’s Army Auxiliary Corps field is nonshared and agrees with the initialized name "
         "on the official March 1943 auxiliary intake card. The card supplies a broad bookkeeping/cashier category, "
         "not a named employer. The original 1ST SG remains as printed; it is not the intake grade.")
LEOPOLD = ("The rare printed spelling is compatible with the name of the German editor Leopold Schwarzschild. "
           "The Leo Baeck Institute and NDB-online corroborate separate Berlin, Paris and United States pathways. "
           "Neither source ties the CAF-11 civilian filing to him by an appointment or protected identity field. "
           "The proposed link stays probable.")

# Indexed name, grade, prior status/attempts, reviewed identity/status, source context, assessment, archive task, verified variant(s).
ROWS = {
    4:("Eileen Schumaker","CAF-5",ARCHIVE,2,U,ARCHIVE,(),
       "Neither the distinct uninitialized spelling nor the CAF-5 grade points to a verified wartime office or earlier workplace.",
       "Find the signed civil-service appointment; do not adopt Schumacher without evidence.",None),
    5:("Mary H Schupp","CAF-5",ARCHIVE,2,U,ARCHIVE,(),
       "Exact-name and workplace leads did not independently match this CAF-5 filing.",
       "Find the complete name, appointing office and dated earlier employment.",None),
    6:("Joseph R Schurman","T 5",ARCHIVE,2,CONF,TEMPORAL,("schurman-post","harvard"),SCHURMAN,
       "Check the active-duty and OSS reporting orders and any paid job before the reserve date.",
       ["Joseph Rathborne Schurman"]),
    7:("Sam H Schurr","P 5",VER,2,H,VER,("schurr-post","rff","nber-front"),SCHURR,
       "Locate NBER personnel or leave records and the first dated OSS appointment. Do not equate mineral research with oil-company employment.",None),
    8:("Walter Schuschnigg","",ARCHIVE,2,AMB,ID,("walter-auth",),
       "The Walter von Schuschnigg authority is a plausible name lead, but the entry does not link this filing to a wartime position. Records about Artur or Kurt Schuschnigg cannot supply Walter's job.",
       "Check signed full name, country and first wartime appointment before assigning any civilian career.",None),
    9:("Albert H Schuster","T/SGT",CON,2,X,CON,(),
       "The first filing has its own protected field and the exact lookup returns a different name. Neither of two literal leads provides a matching field for this row.",
       "Compare the two signed jackets, preserve separate links, and withhold the other card's role and date.",None),
    10:("Albert H Schuster","T/SGT",ARCHIVE,2,H,TEMPORAL,(),
        "The second filing alone matches the initialized Army name and nonshared exact field. October 1942 intake and a combined filling-station/parking-lot category do not name a business.",
        "Identify the exact civilian job and employer and verify actual OSS orders; do not infer petroleum-industry employment.",None),
    11:("Carl Schuster","P-2",ARCHIVE,2,AMB,ID,("field-museum","guggenheim"),
        "The Field Museum documents the art historian's early museum work and later Navy service. The Guggenheim record corroborates the researcher, but neither connects him to this unnumbered P-2 filing.",
        "Compare his learned-society papers with the signed appointment; do not assign the museum curatorship or Navy role to the index on this evidence.",None),
    12:("Louis J Schutty","C.R.E",ARCHIVE,2,AMB,ID,(),
        "Later naval warrant references remain compatible with a namesake, but do not supply an authenticated crosswalk to the short field. The printed grade remains unexpanded.",
        "Find the signed branch, rank and complete field, then date any earlier civilian or naval role.",None),
    13:("Helen M Schuyler","1ST SG",ARCHIVE,2,H,TEMPORAL,("waac-history",),HELEN,
        "Check her first posting, grade progression, actual OSS date and named civilian employer.",None),
    14:("Jerome C Schuyler","CPL",ARCHIVE,2,H,ARCHIVE,("timeline",),
        "A unique field, initialized given name and compatible grade support the Army variant Chuyler. The card is dated November 1945, after OSS dissolution: that date and occupation are not pre-OSS evidence.",
        "Find the original wartime entry and any earlier civilian job; preserve both spellings.",["Jerome C. Chuyler"]),
    15:("William M Schuyler","SGT",ARCHIVE,2,U,ARCHIVE,(),
        "The complete field and the bounded literal comparison miss; common surname leads do not date a posting or work.",
        "Check the signed wartime field, rank and first active assignment.",None),
    16:("Hermann C Schwab","2ND LT",ARCHIVE,2,PR,ID,("schwab",),
        "The compatible schooling and officer biography remain probable. The shortened Army comparison and bounded literal comparison do not independently tie them to this filing.",
        "Find the signed commission and agency assignment; do not project later banking backward.",None),
    17:("Walter H Schwab","PVT",ARCHIVE,2,H,TEMPORAL,(),
        "The unique exact match selects April 1943 intake and the group combining plumbers, gas fitters and steam fitters; it does not select a specific trade or employer.",
        "Locate a signed job history, named contractor and earliest wartime assignment.",None),
    18:("John Schwabauer","CPL",ARCHIVE,2,H,TEMPORAL,(),
        "Name and nonshared Army field agree on June 1942 intake and a printing category covering pressmen and plate printers.",
        "Find the named printing office and first duty. Do not identify an OSS transfer from the Army entry date.",None),
    19:("Charles Schwanda","",ARCHIVE,2,PR,ID,("schwanda",),
        "The unusual exact-name candidate has documented Wesleyan study and wartime Army service, but the unnumbered OSS filing is not securely tied to him. The obituary does not establish button-factory employment before service.",
        "Find dated prewar work from the factory or signed jacket; do not backdate his postwar partnership.",None),
    20:("Frank Schwaner","",ARCHIVE,2,U,ARCHIVE,(),
        "The unranked name does not tie a contemporary candidate to a wartime employer or first posting.",
        "Find a signed agency appointment and independently corroborated earlier institution.",None),
    21:("Sanford Schwars","P-6",ARCHIVE,2,U,ID,("other-sanford","sanford-study"),
        "The adjacent-box Sanford Schwarz filing shares given name and P-6 grade but not a confirmed identity crosswalk. A plausible one-letter variant does not transfer his biography to this row.",
        "Compare the Box 690 and Box 691 jackets and verify both original spellings and agencies.",None),
    22:("Leopold Schwarsschild","CAF-11",PRE,3,PR,PRE,("deutsche","lbi","usia","owi"),LEOPOLD,
        "Find the signed CAF-11 appointment or dated named correspondence in the personnel and exile collections; do not equate the radio program with OSS.",None),
    23:("Esther A Schwarts","CAF-4",ARCHIVE,2,U,ARCHIVE,(),
        "Namesakes using Schwartz do not establish a signed variant, wartime office or preceding employer for this CAF-4 filing.",
        "Check the signed appointment and earlier work under the actual spelling.",None),
    24:("Adolf Schwartz","PVT",ARCHIVE,4,H,OCC,(),
        "The exact nonshared match dates February 1942 regular intake and a broad textile-product fabrication category. It does not establish a named factory or a narrower trade.",
        "Find the first dated duty and original signed civilian workplace.",None),
    25:("Bert D Schwartz","T 4",ARCHIVE,2,CONF,TEMPORAL,("assessment",),
        "The 1948 assessment-staff list and full Army match identify this soldier. An October 1942 intake and routemen category do not name a carrier, employer or initial duty.",
        "Check duty orders and a named 1942 civilian office; do not infer an employer from the assessment list.",None),
    26:("Charlotte H Schwartz","CAF-4",ARCHIVE,2,U,ARCHIVE,(),
        "The initialized name gives no protected bridge to a particular CAF-4 appointment or verified early workplace.",
        "Find the signed civil-service document and historical locality or another independent identity fact.",None),
    27:("Edward Schwartz","MAJ",ARCHIVE,2,AMB,ID,(),
        "Twenty-five literal Army leads cannot crosswalk a short officer field or identify this major.",
        "Verify the signed commission, branch and complete field before attributing any dated card.",None),
    28:("Evelyn Schwartz","CAF-4",ARCHIVE,2,U,ID,(),
        "One literal Army lead is unbridged to the civilian CAF-4 filing; the surname and given name alone do not resolve this person.",
        "Request the signed civilian appointment and earlier work; preserve military namesakes as separate leads.",None),
    29:("Gare Schwartz","",ARCHIVE,2,U,ARCHIVE,(),
        "The unusual printed given name has no corroborated expansion, independent wartime bridge or attached employer.",
        "Inspect the signed original before correcting or expanding the recorded name.",None),
    30:("George Schwartz","T 5",ARCHIVE,2,U,ID,(),
        "The full field misses, while twenty-five literal Army leads are unbridged.",
        "Locate the signed full number and grade and a second identity fact before assigning a job or enlistment.",None),
}
CARDS={
    6:("name_agrees","091142","992",RES), 9:("name_conflict","121042","736",ENTRY),
    10:("name_agrees","131042","760",ENTRY), 14:("name_conflict","021145","148",ENTRY),
    17:("name_agrees","070443","530",ENTRY),18:("name_agrees","190642","448",ENTRY),
    24:("name_agrees","280242","627",ENTRY),25:("name_agrees","121042","735",ENTRY),
}
WAAC=(13,"name_agrees","170343","101",ENTRY)
MISSES={15,30}
SHORT={16}
LITERAL={6:1,9:2,10:2,13:1,17:1,18:1,24:1,25:1,27:25,28:1,30:25}
CODES={
    10:(174,"Attendants, filling stations and parking lots"),
    13:(171,"Bookkeepers and cashiers, except bank cashiers"),
    17:(174,"Plumbers, gas fitters, and steam fitters"),
    18:(173,"Pressmen and plate printers, printing"),
    24:(173,"Occupations in fabrication of textile products, not elsewhere classified"),
    25:(174,"Routemen"),
}


def verify(db,archive):
    printed=db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
       archive_location FROM source_records WHERE box_number=? AND source_page=? ORDER BY 1""",(BOX,PAGE)).fetchall()
    assert printed==[(r,*v[:2],"","230/86/40/03") for r,v in ROWS.items()]
    assert db.execute("SELECT COUNT(*) FROM source_records WHERE box_number=?",(BOX,)).fetchone()==(len(ROWS),)
    for positions in ((9,10),(21,41)):
        rows=db.execute("""SELECT l.person_id,r.serial_number_normalized,r.box_number FROM source_records r
          JOIN person_source_links l USING(source_record_id)
          WHERE r.source_page=? AND r.source_row_number IN (?,?) ORDER BY r.source_row_number""",(PAGE,*positions)).fetchall()
        assert len({p for p,_,_ in rows})==2
        if positions==(9,10):
            assert len({n for _,n,_ in rows if n})==2
        else:
            assert [box for _,_,box in rows]==[690,691]
    ids,review=plan(db,PAGE,PAGE,True)
    selected={k:v["row"] for k,v in review.items() if v["row"] in ROWS}
    assert set(selected.values())==set(CARDS)|MISSES|SHORT
    assert all(not review[k]["shared_identifier"] and review[k]["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if row in SHORT else "exact_eight_digit")
               for k,row in selected.items())
    db.row_factory=sqlite3.Row
    waac,n=_eligible_rows(db,source_page=416,row_start=13,row_end=13,include_waac_prefix=True)
    db.row_factory=None
    assert n==1 and len(waac)==1
    member,=next(iter(waac.values()))
    assert not member.shared_identifier and member.comparison_basis=="waac_prefix_as_printed"
    assert not set(ids)&set(waac)
    hits={}
    for card in _verified_scan(archive,ids|waac,ARMY_BULK_SHA256)[0]:
        key=card.source_record_id,card.person_id
        row=selected.get(key,13 if key==(member.source_record_id,member.person_id) else None)
        if row:
            assert row not in hits
            hits[row]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
            if row==14:
                assert tuple(_tokens(card.army_name))==("CHUYLER","JEROME","C")
            if row==13:
                assert card.comparison_basis=="waac_prefix_as_printed"
    assert hits==CARDS|{WAAC[0]:WAAC[1:]}
    raw=db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,suffix,
      coalesce(serial_number_normalized,'') FROM source_records WHERE box_number=? ORDER BY 1""",(BOX,)).fetchall()
    probes={}
    for offset in (0,14):
        probes.update(scan_name_leads_bounded(archive,{str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
             for r,s,f,m,x,v in raw[offset:offset+14]}))
    assert not any(v.saturated for v in probes.values())
    assert {int(k):len(v.leads) for k,v in probes.items() if v.leads}==LITERAL
    literal,=probes["13"].leads
    assert (literal.entry_code,literal.occupation_code,literal.card_layout)==("170343","101",ENTRY)


def old_bundles():
    return [json.loads((ROOT/"research"/f).read_text(encoding="utf-8")) for f in (
        "evidence-page416-schulz-schwarts-review_batch-852_2026-10-16.json",
        "evidence-page416-schwartz-schwenn-review_batch-853_2026-10-16.json",
    )]


def bibliography(b852,b853):
    idx,army,tech,code=official()
    docs=[
        dict(index_doc(idx,P,PAGE,4,BOX),locator="Printed p. 416, rows 4–30; Box 690 at 230/86/40/03"),
        dict(index_doc(idx,P,PAGE,41,691),key=P+"other-sanford",locator="Printed p. 416, row 41; Sanford Schwarz, P-6, separately filed"),
        dict(army,key=P+"army",locator="Box 690 exact full-field, WAAC-prefix and bounded literal comparisons; protected fields withheld"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; Army entry layouts and civilian occupation field"),
        source(P+"timeline","https://www.archives.gov/research/military/ww2/oss/timeline",
               "Office of Strategic Services: Timeline","National Archives","National Archives and Records Administration",None,
               "June 1942 establishment and October 1, 1945 dissolution",A),
        source(P+"waac-history","https://history.army.mil/Research/Women-in-Army-History/World-War-II-Women-in-the-Army/",
               "World War II: Women in the Army",None,"U.S. Army Center of Military History",None,
               "WAAC establishment and 1943 transition to the Women's Army Corps",A),
        source(P+"nber-front","https://www.nber.org/system/files/chapters/c6310/c6310.pdf#page=8",
               "The Mining Industries, 1899–1939: Original Front Matter","Harold Barger and Sam H. Schurr",
               "National Bureau of Economic Research","1944","Director's Note, printed p. vii (PDF image 8), dated December 1943; prefatory credits and pp. ix–xiii",B),
        source(P+"walter-auth","https://www.deutsche-biographie.de/gnd11731644X.html",
               "Schuschnigg, Walter von",None,"Deutsche Biographie",None,"Name authority and activity dates, not an appointment record",B),
        source(P+"field-museum","https://www.fieldmuseum.org/page/carl-schuster",
               "Carl Schuster",None,"Field Museum",None,"Biographical note: candidate's education, curatorship and Navy service",B),
        source(P+"guggenheim","https://www.gf.org/fellows/carl-schuster/",
               "Carl Schuster",None,"John Simon Guggenheim Memorial Foundation",None,
               "Directory fellowship entry; corroboration of the researcher, not the OSS index identity",B),
        source(P+"usia","https://www.archives.gov/research/guide-fed-records/groups/306.html",
               "Records of the United States Information Agency",None,"National Archives and Records Administration",None,
               "RG 306.2, administrative history of the Foreign Information Service and early Voice of America broadcasts",A),
        source(P+"owi","https://www.archives.gov/research/guide-fed-records/groups/208.html",
               "Records of the Office of War Information",None,"National Archives and Records Administration",None,
               "RG 208.1, establishment on June 13, 1942 and transfer of Foreign Information Service functions",A),
    ]
    for page in sorted({page for page,_ in CODES.values()}):
        labels=", ".join(label for pg,label in CODES.values() if pg==page)
        docs.append(dict(code,key=P+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",locator=f"PDF image {page}: {labels}"))
    old={d["key"]:d for b in (b852,b853) for d in b["sources"]}
    for new,key in (("schurman-post","washpost-schurman-b852"),("harvard","hls-schurman-b852"),
                    ("schurr-post","washpost-schurr-b852"),("rff","rff-schurr-b852"),
                    ("schwab","social-register-schwab-b852"),("schwanda","introvigne-schwanda-b852"),
                    ("deutsche","deutsche-biographie-schwarzschild-b852"),("lbi","lbi-leopold-schwarzschild-ar7043"),
                    ("assessment","assessment-men-b853"),("sanford-study","cambridge-sanford-schwarz-b853")):
        docs.append(dict(old[key],key=P+new))
    return docs


def organizations(db):
    out=[existing_org(db,P+key,oid) for key,oid in (
        ("army",ARMY_ID),("waac","13cb93ac-0a5a-5267-8bc3-4a0c36294476"),
        ("exeter","4a63f797-6b62-5120-8c12-67ac5e6852ef"),
        ("rutgers","8bafe2ca-c6ed-5c2f-be6f-f3c88f92e7db"),
        ("tage","aea212f1-753b-5e3c-a216-1b73a6f02456"),
    )]
    out.extend([
        dict(key=P+"anzeiger",canonical_name="General-Anzeiger der Stadt Frankfurt",historical_name="General-Anzeiger der Stadt Frankfurt",
             organization_type="daily newspaper",sector="journalism_and_media",city="Frankfurt am Main",country="Germany",
             normalization_notes="Historical 1920 Frankfurt newspaper; do not equate with other General-Anzeiger titles."),
        dict(key=P+"voices",canonical_name="Voices from America (German-language radio program)",historical_name="Voices from America",
             organization_type="government radio program",sector="journalism_and_media",city="New York",state_or_region="New York",
             country="United States",normalization_notes="The biography uses this early program name. The specific payroll office is not determined; keep separate from later OWI and the Italian section."),
    ])
    out.append(existing_org(db,"nber-b852","d14332e0-69b3-55de-bfaf-df1b4e9f2cc2"))
    return out


def roles(row):
    if row==6:
        return [
            result("exeter","Phillips Exeter Academy","Preparatory-school student","student","high",C,
                   "Attendance before Cornell and military service; attendance years unverified",EARLY,
                   "The obituary places Schurman at Phillips Exeter Academy before Cornell and military service.",
                   "Attendance is education, not an employer or proof of a graduation date.",("schurman-post",),("harvard",),
                   location=("Exeter","New Hampshire","United States")),
            result("army","U.S. Army","Enlisted Reserve Corps entry","military_assignment","high",A,
                   "Reserve entry only; activation and OSS assignment dates unknown",OPEN,
                   "The exact-field reserve card dates Schurman's reserve entry to November 9, 1942.",
                   "Harvard and the obituary document later wartime OSS work, but do not supply an active reporting or transfer date.",
                   ("army","tech"),("harvard","schurman-post"),start="1942-11-09"),
        ]
    if row==7:
        return [result("rutgers","Rutgers University","Economics student","student","high",C,
                   "Undergraduate degree in 1938; master's degree date not stated",EARLY,
                   "The obituary identifies a 1938 Rutgers economics degree and later graduate study; RFF corroborates Rutgers attendance.",
                   "This records education before the documented 1939 NBER appointment. No work for Rutgers or dates for the Columbia doctorate are inferred.",
                   ("schurr-post","rff"),end="1938",location=(None,"New Jersey","United States"))]
    if row==22:
        qual="The biography is for the proposed name match, not a verified link to the indexed CAF-11 filing."
        return [
            result("anzeiger","General-Anzeiger der Stadt Frankfurt","Economics editor (candidate identity)","employment","medium",B,
                   "January–December 1920 in the institutional chronology",EARLY,
                   "The Deutsche Biographie lists Leopold Schwarzschild as the Frankfurt daily's economics editor in 1920.",
                   qual,("deutsche",),("lbi",),start="1920-01",end="1920-12",field="named",location=("Frankfurt am Main",None,"Germany")),
            result("tage","Das Tage-Buch","Economic section editor, later co-editor and sole editor (candidate identity)","employment","medium",B,
                   "Contributed from 1920; started editing in 1922 and became sole editor in 1927; ended in 1933",EARLY,
                   "The German biography dates the Berlin journal duties; LBI independently records the editorship before emigration.",
                   qual+" Separate from the later Paris journal.",("deutsche","lbi"),end="1933",field="named",
                   location=("Berlin",None,"Germany")),
            result("voices","Voices from America","German-language radio commentary writer (candidate identity)","professional_affiliation","medium",B,
                   "Commentaries dated January–May 1942 by the biography; payroll, broadcast and appointment dates not established",EARLY,
                   "The biography dates Schwarzschild's commentary work for the program to the first months of 1942.",
                   qual+" The biography uses the later OWI agency name for this period; NARA dates the transfer to OWI to June 13. No precise employer or OSS predecessor is asserted.",
                   ("deutsche",),("usia","owi"),location=("New York","New York","United States")),
        ]
    if row==13:
        return [
            result("waac","Women's Army Auxiliary Corps","Women's Army Auxiliary Corps intake","military_assignment","high",A,
                   "Auxiliary intake on March 17, 1943; initial post and OSS date not established",OPEN,
                   "The exact printed-prefix Army record dates Schuyler's auxiliary intake to March 17, 1943.",
                   "An auxiliary appointment is not a first unit posting, the later indexed grade, or the date of joining OSS.",
                   ("army","tech","waac-history"),start="1943-03-17"),
            result(None,None,CODES[13][1],"unknown","medium",A,
                   "Civilian occupational category recorded on the auxiliary intake card",OPEN,
                   "The matched auxiliary card records the civilian bookkeeping and cashier category, excluding bank cashiers.",
                   "The category does not distinguish bookkeeping from cashier work or identify a workplace.",
                   ("army","code171")),
        ]
    if row not in CODES:
        return []
    _,raw_date,_,_=CARDS[row]
    day=historical_entry_date(raw_date)
    basis=EARLY if day<"1942-06-13" else OPEN
    page,label=CODES[row]
    return [
        result("army","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
               "Regular Army intake date only",basis,f"The exact-field Army card dates intake to {day}.",
               "Intake is not a first military assignment, promotion or OSS transfer order.",("army","tech"),start=day),
        result(None,None,label,"unknown","medium",A,"Civilian group recorded at Army intake",basis,
               f"The matching intake card records the broad civilian category: {label}.",
               "The code does not name an employer or establish which duties were performed or when they ended.",
               ("army",f"code{page}")),
    ]


def refine_schurr(bundle,b852):
    prior,=(a for a in b852["affiliations"] if a["key"]=="sam-schurr-nber-b852")
    chronology=("The obituary places NBER entry in 1939 and names OSS as his next documented affiliation. "
                "The NBER front matter credits his study by December 1943. The publication does not date payroll, leave, "
                "or the handoff to the OSS; no 1944 employment or petroleum-company job is inferred.")
    bundle["affiliations"].append(dict(prior,date_precision="NBER from 1939; exact end and OSS appointment dates unknown",
                                       research_notes=chronology,employer_name_status="named"))
    for key in ("sam-schurr-nber-immediate-b852","sam-schurr-nber-last-civilian-b852"):
        old,=(c for c in b852["claims"] if c["key"]==key)
        revised={field:value for field,value in old.items() if field!="evidence_excerpt"}
        revised.update(identity_match_assessment=SCHURR,match_notes=SCHURR,temporal_assessment=chronology,
                       evidence_paraphrase="The obituary identifies NBER employment in 1939 and subsequent OSS work; the dated NBER front matter credits Schurr's research.",
                       sources=[dict(source_key=P+"schurr-post"),dict(source_key=P+"nber-front",support_type="context_only")])
        bundle["claims"].append(revised)


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    b852,b853=old_bundles()
    docs=bibliography(b852,b853)
    cases={r:(n,BOX,old,count,i,status,alias,decision,f"Box {BOX}: {step}",("army",*refs),roles(r))
           for r,(n,_,old,count,i,status,refs,decision,step,alias) in ROWS.items()}
    bundle=assemble(db,started,completed,docs,organizations(db),cases,prefix=P,
                    reviewer="Before OSS: Box 690 documentary review",page=PAGE,access_date=DATE)
    preserved={P+key for key in ("schwab","assessment","sanford-study")}
    for item in bundle["sources"]:
        if item["key"] in preserved:
            item["access_date"]="2026-10-16"
    refine_schurr(bundle,b852)
    for row,(u,a) in zip(ROWS,zip(bundle["person_updates"],bundle["research_attempts"],strict=True),strict=True):
        name,_,_,_,identity,_,_,assessment,_,_=ROWS[row]
        a.update(query_variant_type="box690_documentary_review",
                 query_text=f"{name}: printed filing, relevant Army/WAAC and literal checks, earlier workplaces and wartime chronology.",
                 rejection_reasons=assessment,candidate_sources_rejected=int(identity in {U,PR,X,AMB} or row in {10,14}))
        prior,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if prior and row!=13:
            u["archival_review_priority"]=prior
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument(f"--{key}",type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
