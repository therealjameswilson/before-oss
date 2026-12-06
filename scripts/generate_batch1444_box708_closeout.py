"""Review Box 708 from the index, earlier employer evidence and protected comparisons."""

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
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import AMB, H, ID, POSS, U, load_old
from scripts.generate_batch1435_box699_closeout import PRE

BOX, PAGE, DATE, P = 708, 426, "2026-12-06", "b1444-box708-p426-"
OUT = ROOT / f"research/evidence-box708-closeout_batch-1444_{DATE}.json"
D = "D_correlative_or_secondary"
SUHLING=("The published Army history and archival folder register agree on Lt. Col. William G. Suhling Jr. in the OSS context. "
         "The state nomination and university collection connect that individual to the 8th Evacuation Hospital; the VMI register "
         "transcription lists him as company president. Preserve the printed Shuling and distinguish the junior from other Suhlings.")
SHYNN=("The 2021 scholarly study supplies the romanized name Doo Sik Shynn and the characters 申斗湜, and identifies the 1938 editorship. "
       "The Korean historical register and contemporary newspaper index provide independent context for the name. "
       "They do not independently establish that this editor is the person in the OSS file.")
SHUCKERS=("A protected field is shared with Box 688's distinct Kenneth D Schuckers filing. The Army name does not agree with the "
          "Box 708 spelling, and sharing the field cannot establish that the two jackets are duplicates.")
SHWETZER=("The exact protected field points to a different given name. This is not an accepted match, and the late October 1945 "
          "Army event does not supply a pre-OSS route even for the candidate.")

ROWS={
    10:("Marshall E Shroyer",1,H,ARCHIVE,TEMPORAL,"The exact Army record dates intake and carries a broad mining and mining-machine group, not an employer.","Find the actual workplace and dated Army and OSS orders.",()),
    11:("Mortimer Shuart",1,U,ARCHIVE,ARCHIVE,"The unnumbered name has no independently linked earlier employer.","Check the signed name, prior employment and individual appointment.",()),
    12:("Elizabeth C Shub",1,U,ARCHIVE,ARCHIVE,"No earlier career can be independently matched to this initialized filing.","Seek signed records and do not attach the similarly named publishing career without two corroborating details.",()),
    13:("Louise K Shuberg",1,U,ARCHIVE,ARCHIVE,"The initialized name does not independently identify a specific pre-OSS employer or school.","Find a signed employment statement and corroborate the expanded middle name.",()),
    14:("Richard T Shubert",1,U,ARCHIVE,ID,"One uncorroborated literal Army result supplies no verified identity or workplace.","Check the signed identity, original posting, and prior employer.",()),
    15:("Kenneth D Shuckers",1,AMB,ID,ID,SHUCKERS,"Pull both Box 688 and Box 708; compare signatures and original identifying fields before attributing a career.",("other-index",)),
    16:("Marcia V Shufelt",1,U,ARCHIVE,ARCHIVE,"No linked dated civilian occupation or institution has been established for the indexed name.","Review signed work history and original hiring date.",()),
    17:("Rachel M Shugars",1,U,ARCHIVE,ID,"The 1946 Foreign Service Journal provides an exact-name lead but not a wartime file bridge or a pre-OSS employer.","Check original OSS and State personnel records; do not project a later posting back into the earlier career.",("shugars",)),
    18:("Herman Shukovsky",1,U,ARCHIVE,ID,"The eligible exact Army comparison missed. That is not proof of no wartime service or prior work.","Verify the original field and issuing authority and find a signed occupational record.",()),
    19:("W G Shuling",1,H,PRE,PRE,SUHLING,"Find the original corporate registry, production or personnel records for precise company dates, and the signed hospital-to-OSS transfer order.",("cmh","icardi","vmi","company","hans20","hans21","evac","letter")),
    20:("Harvey B Shulman",1,H,ARCHIVE,TEMPORAL,"The exact field dates April 1943 Army intake and a broad bookkeeping/cashiers group. No specific employer is named.","Find the workplace, unit, and individual OSS timing; do not infer bank employment.",()),
    21:("Helen Shulman",1,U,ARCHIVE,ARCHIVE,"The uninitialized name lacks corroboration for an earlier employer or office.","Obtain a signed middle name and career statement; do not attach another Shulman's work.",()),
    22:("Ralph C Shultz",1,U,ARCHIVE,ID,"Two literal Army leads do not establish the indexed person's identity or earlier employer.","Check the full signed name and corroborate an independent historical identifier.",()),
    23:("Marshall J Shumate",1,H,ARCHIVE,TEMPORAL,"The exact Army card dates September 1941 intake, before formal OSS, but gives no usable civilian occupation and no personal transfer.","Confirm the original employer and any predecessor assignment or first OSS date.",("nara-chronology",)),
    24:("Leon E Shurman",4,U,ARCHIVE,ID,"One literal Army lead without independent corroboration is not an accepted identity.","Find signed prior work and wartime orders, then compare candidate spelling and dates.",()),
    25:("Bertha Shurtok",4,U,ARCHIVE,ID,"A 1945 diplomatic periodical mentions a visitor of this name from Naples, but gives neither the earlier career nor an independent OSS identity bridge.","Seek staff appointment history and the OSS intake date; do not infer employment or posting from a visitation list.",("shurtok",)),
    26:("Merle R Shuster",4,H,ARCHIVE,TEMPORAL,"The exact Army match dates May 1943 intake and gives a motor-vehicle mechanics grouping, not a garage or Army specialty.","Check the signed employer and first duty and transfer dates.",()),
    27:("Robert L Shutt",4,U,ARCHIVE,ID,"One literal Army candidate does not resolve the unnumbered indexed filing.","Compare the complete signed name and Army or civilian personnel papers.",()),
    28:("Michael Shuwarger",4,H,ARCHIVE,TEMPORAL,"The exact Army record dates March 1943 intake and records the accountants/auditors category, not an employer or credential.","Identify the employing firm or agency and obtain the sequence of signed orders.",()),
    29:("Emily L Shwetzer",4,"conflicting",ID,ID,SHWETZER,"Verify the original given name and both records; attach no card event, gender inference, or prior occupation absent signed corroboration.",("nara-chronology",)),
    30:("Doosik Shynn",4,POSS,PRE,PRE,SHYNN,"Find the editor's original appointment record, wartime entry and personnel-file identity before assigning any immediate or intervening affiliation.",("sarim","korean-history","press1935","press1937","oac")),
    31:("Helen K Shynn",4,U,ARCHIVE,ARCHIVE,"The printed note docume appears truncated and authentic to the index. Neither it nor the surname proves a role, occupation or connection to the adjacent Shynn.","Ask for the full jacket note and signed career record. Keep the printed note unexpanded.",()),
}
CARDS={
    10:("010842","721",174,"Miners and mining-machine operators"),
    20:("200443","101",171,"Bookkeepers and cashiers, except bank cashiers"),
    23:("030941","999",None,None),
    26:("150543","781",175,"Mechanics and repairmen, motor vehicles"),
    28:("240343","001",170,"Accountants and auditors"),
}
CONFLICTS={15:("name_conflict","310744","316",ENTRY),29:("name_conflict","241045","371",ENTRY)}
LITERALS={10:1,14:1,20:1,22:2,23:1,24:1,26:1,27:1,28:1}


def verify(db, archive):
    raw=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(row)[:6] for row in raw]==[
        (PAGE,r,data[0],"LT COL" if r==19 else "","docume" if r==31 else "","230/86/40/06") for r,data in ROWS.items()]
    other=db.execute("""SELECT s.display_name,s.box_number,s.serial_number_normalized,p.person_id
        FROM source_records s JOIN person_source_links p USING(source_record_id)
        WHERE s.source_page=415 AND s.source_row_number=21""").fetchone()
    current=db.execute("""SELECT s.serial_number_normalized,p.person_id
        FROM source_records s JOIN person_source_links p USING(source_record_id)
        WHERE s.source_page=426 AND s.source_row_number=15""").fetchone()
    assert tuple(other)[:2]==("Kenneth D Schuckers",688) and other[2] and other[2]==current[0] and other[3]!=current[1]
    ids,diag=plan(db,PAGE,PAGE,True)
    selected={k:v["row"] for k,v in diag.items() if v["row"] in ROWS}
    assert set(selected.values())==CARDS.keys() | CONFLICTS.keys() | {18}
    assert all(diag[k]["shared_identifier"]==(r==15) and diag[k]["comparison_basis"]=="exact_eight_digit"
               for k,r in selected.items())
    seen={}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        r=selected.get((card.source_record_id,card.person_id))
        if r:
            assert r not in seen
            seen[r]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
    assert seen=={**{r:("name_agrees",date,code,ENTRY) for r,(date,code,_,_) in CARDS.items()},**CONFLICTS}
    counts={}
    for i in range(0,len(raw),12):
        probes={str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                for _,r,_,_,_,_,s,f,m,x,v in raw[i:i+12]}
        for k,hits in scan_name_leads_bounded(archive,probes).items():
            assert not hits.saturated
            if hits.leads:
                counts[int(k)]=len(hits.leads)
    assert counts==LITERALS


def roles(r):
    if r in CARDS:
        date,_,page,label=CARDS[r]
        day=historical_entry_date(date)
        basis=EARLY if r==23 else OPEN
        context=("nara-chronology",) if r==23 else ()
        timing=("The dated intake predates formal OSS, but individual subsequent duty and any predecessor assignment remain open."
                if r==23 else "The intake date does not establish the individual's first OSS assignment or unit.")
        out=[result("army","U.S. Army","Army intake; initial posting not established","military_assignment","high",A,
                   "Dated Army card event only",basis,f"The exact Army record dates intake to {day}.",timing,
                   ("army","tech"),context,start=day)]
        if label:
            out.append(result(None,None,label,"unknown","medium",A,"Civilian grouping on dated Army intake card",basis,
                f"The official manual translates the card's civilian grouping as {label}.",
                "No civilian organization, exact duties, professional credentials, or military specialty are established.",("army",f"code{page}")))
        return out
    if r==19:
        return [
            result("evac-unit","8th Evacuation Hospital","Reported executive officer before OSS transfer","military_assignment","medium",B,
                   "Wartime post; transfer reported while the unit was at Teano in early 1944", "explicit_immediate",
                   "The Virginia historic-register narrative identifies Suhling as the unit's executive officer. A published unit history reports his transfer from that unit to OSS.",
                   "The sequence is reported retrospectively. No formal effective date or original transfer order has been inspected. The university-sponsored Army unit is not a civilian university appointment.",
                   ("hans21","evac"),("letter","cmh"),immediate=True),
            result("vmi-org","Virginia Military Institute","Cadet, Class of 1918","student","medium",D,
                   "Listed with Class of 1918; exact attendance or graduation dates not independently verified",EARLY,
                   "The 1939 former-cadet register transcription lists Suhling in the Class of 1918.",
                   "This is evidence of education. It does not establish a particular graduation date or employment by the institute.",
                   ("vmi",),location=("Lexington","Virginia","United States")),
        ]
    return []


def sources(old):
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,PAGE,10,BOX),locator="Printed p. 426, rows 10–31; location 230/86/40/06"),
          dict(index_doc(idx,P,415,21,688),key=P+"other-index",locator="Printed p. 415, row 21; distinct Box 688 Schuckers filing"),
          dict(army,key=P+"army",locator="Box 708 comparisons; protected fields withheld; two nonaccepted cards"),
          dict(tech,key=P+"tech",locator="PDF images 44–46; date and civilian grouping")]
    for page in (170,171,174,175):
        docs.append(dict(code,key=P+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",locator=f"PDF image {page}; civilian occupation table"))
    prior={s["key"]:s for b in old for s in b["sources"]}
    for key,k in (("cmh","cmh-covert-legions-suhling-b872"),("vmi","vmi-register-suhling-b872"),
                  ("company","govinfo-suhling-company-b872"),("sarim","sarim-doo-sik-shynn-b873")):
        s=dict(prior[k],key=P+key)
        if key=="cmh":
            s["stable_url"]+="#page=156"
        docs.append(s)
    hans="https://www.dhr.virginia.gov/VLR_to_transfer/PDFNoms/005-5329_Hanshill_2011_FINAL_NR_nomination.pdf"
    for k,url,t,a,pub,date,loc,q in (
        ("hans20",hans+"#page=20","Hanshill, National Register nomination: business context","W. Scott Breckinridge Smith",
         "Virginia Department of Historic Resources","2011-03-09","PDF image 20, Section 8; discusses the junior's role in the family company, not a dated appointment",B),
        ("hans21",hans+"#page=21","Hanshill, National Register nomination: wartime career","W. Scott Breckinridge Smith",
         "Virginia Department of Historic Resources","2011-03-09","PDF image 21, Section 8; names 8th Evacuation Hospital and subsequent overseas OSS work",B),
        ("evac","https://www.med-dept.com/unit-histories/8th-evacuation-hospital/","8th Evacuation Hospital Unit History",None,
         "WW2 US Medical Research Centre",None,"Paragraph beginning While the unit was located at Teano; names Suhling's reported transfer to OSS; printed copy of order not inspected",C),
        ("letter","https://arvasarchive.org/catalog/viu_repositories_7_resources_112_c144",
         "W. G. Suhling Jr. letter to Byrd Stuart Leavell on the 8th Evacuation Hospital","W. G. Suhling Jr.",
         "University of Virginia / ARVAS finding aid","1962","8th Evacuation Hospital collection; item catalog only, not a review of the letter text",B),
        ("icardi","https://www.archives.gov/files/iwg/declassified-records/rgs-60-131-204-justice/icardi-folder-list.pdf#page=15",
         "Justice Department records: folder list","National Archives","National Archives",None,
         "PDF image 15; alphabetical folder entry for William G. Suhling Jr., identity context only",A),
        ("korean-history","https://contents.history.go.kr/mobile/kc/view.do?levelId=kc_o402110","Sinhan Minbo (The New Korea)",None,
         "National Institute of Korean History",None,"Section on Korean- and English-language staff; names 신두식 among editors of the Korean-language section",B),
        ("press1935","https://db.history.go.kr/modern/level.do?levelId=npsh_1935_07_25_v0001_0230","The New Korea, July 25, 1935: newspaper index",None,
         "National Institute of Korean History","1935-07-25","p. 1, column 6; index includes 신두식; not a masthead or hiring record",A),
        ("press1937","https://db.history.go.kr/modern/level.do?levelId=npsh_1937_07_15_v0002_0080","The New Korea, July 15, 1937: newspaper index",None,
         "National Institute of Korean History","1937-07-15","p. 2, column 1; name index for an association meeting report, not proof of employment in 1937",A),
        ("oac","https://oac.cdlib.org/findaid/ark%3A%2F13030%2Fc8862pbk_aspace_d535ed777af0db99aa88867cd334753f",
         "Sinhan minbo = New Korea: publication inventory",None,"Online Archive of California",None,
         "Serial inventory identifies the publisher and parallel titles; does not identify staff",B),
        ("shurtok","https://afsa.org/sites/default/files/fsj-1945-05-may_0.pdf#page=65","Foreign Service Journal, May 1945: visitors",None,
         "American Foreign Service Association","1945-05","PDF image 65, Department visitor list; career and individual OSS sequence unestablished",C),
        ("shugars","https://afsa.org/sites/default/files/fsj-1946-04-april_0.pdf#page=70","Foreign Service Journal, April 1946: overseas staff notice",None,
         "American Foreign Service Association","1946-04","PDF image 70; same-name postwar notice, not evidence of an earlier job",C),
        ("nara-chronology","https://www.archives.gov/research/guide-fed-records/groups/226.html","Guide to Federal Records: Records of the Office of Strategic Services",
         "National Archives","National Archives",None,"RG 226 §§226.1–226.2, predecessor and termination dates for the organization",A),
    ):
        docs.append(source(P+k,url,t,a,pub,date,loc,q))
    return docs


def revise(b,old):
    def add(kind,key,**edits):
        item,=(x for bundle in old for x in bundle[kind] if x["key"]==key)
        b[kind].append(dict(item,**edits))
    def links(*ids,context=(),contradicts=()):
        return ([dict(source_key=P+k) for k in ids]
                +[dict(source_key=P+k,support_type="context_only") for k in context]
                +[dict(source_key=P+k,support_type="contradicts") for k in contradicts])
    add("affiliations","william-suhling-company-b872",date_precision="Presidency reported by the 1939 former-cadet register; term unknown",
        research_notes="The 1939 register transcription supplies the title; a Virginia historical nomination supports the business context. "
                       "Neither the company's regulatory listing nor the family association establishes individual appointment or separation dates.")
    add("claims","identity-william-suhling-b872",identity_match_assessment=SUHLING,match_notes=SUHLING,
        sources=links("index","cmh","icardi",context=("vmi","hans21","letter")))
    add("claims","prewar-employment-william-suhling-b872",identity_match_assessment=SUHLING,match_notes=SUHLING,
        temporal_assessment="Earlier presidency is reported in 1939; no civilian departure date or direct transfer to OSS is established.",
        sources=links("vmi",context=("hans20","company","cmh")))
    add("affiliations","doo-sik-shynn-new-korea-b873",end_date=None,date_precision="Editor in chief documented in 1938; exact appointment and separation dates unresolved",
        research_notes="The scholarly account names the editor in 1938, and the national historical account recognizes him among Korean-language editors. "
                       "Earlier newspaper indexes mention the person but do not establish dates of his employment or an independent OSS identity bridge.")
    add("claims","identity-doo-sik-shynn-b873",identity_match_assessment=SHYNN,match_notes=SHYNN,
        temporal_assessment="The candidate's prewar occupation is documented, not the initial OSS assignment.",
        sources=links("index","sarim","korean-history",context=("press1935","press1937","oac")))
    add("claims","prewar-employment-doo-sik-shynn-b873",identity_match_assessment=SHYNN,match_notes=SHYNN,
        evidence_paraphrase="The 2021 study identifies Doo Sik Shynn as editor in chief in 1938. Korea's historical institute also lists him among the Korean-language editors.",
        temporal_assessment="Earlier work is documented in 1938. No hire or departure day, intervening employer or direct OSS handoff is established.",
        sources=links("sarim","korean-history",context=("press1935","press1937","oac")))
    add("claims","identity-kenneth-shuckers-b872",identity_match_assessment=SHUCKERS,match_notes=SHUCKERS,
        sources=links("index","other-index",contradicts=("army",)))
    add("claims","identity-conflict-emily-shwetzer-b873",identity_match_assessment=SHWETZER,match_notes=SHWETZER,
        sources=links("index",context=("nara-chronology",),contradicts=("army",)))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=[load_old(name) for name in ("evidence-page426-shpur-shumate-review_batch-872_2026-10-17.json",
                                    "evidence-page426-shurman-sicuranza-review_batch-873_2026-10-17.json")]
    orgs=[existing_org(db,k,oid) for k,oid in (
        (P+"army",ARMY_ID),(P+"vmi-org","5cb93615-91aa-572c-b5be-3043d0f2ef1c"),
        ("suhling-company-b872","98391d6b-f21d-5ba4-81f4-9c526d407e5c"),
        ("new-korea-newspaper-b873","a343bd65-d185-58c5-bbec-64fc02444f4e"))]
    orgs.append(dict(key=P+"evac-unit",canonical_name="8th Evacuation Hospital",historical_name="8th Evacuation Hospital",
                     organization_type="Army hospital unit",sector="military",country="United States",
                     aliases=["University of Virginia Evacuation Hospital No. 8"],
                     normalization_notes="University-sponsored wartime U.S. Army unit; it is distinct from the University of Virginia and its civilian hospital."))
    variants={19:["William G. Suhling Jr.","William Gerhard Suhling Jr."],30:["Doo Sik Shynn","申斗湜","신두식"]}
    cases={r:(name,BOX,prior,n,identity,status,variants.get(r),why,f"Box {BOX}: {follow}",(*refs,"army"),roles(r))
           for r,(name,n,identity,prior,status,why,follow,refs) in ROWS.items()}
    out=assemble(db,started,completed,sources(old),orgs,cases,prefix=P,reviewer="Before OSS: Box 708 documentary review",page=PAGE,access_date=DATE)
    for r,u,a in zip(cases,out["person_updates"],out["research_attempts"],strict=True):
        name,_,identity,_,_,why,_,refs=ROWS[r]
        a.update(query_variant_type="box708_documentary_review",
                 query_text=f"{name}: printed filing, exact eligible comparisons, bounded literal-name review and documented earlier roles.",
                 rejection_reasons=why,candidate_sources_rejected=int(r in {15,17,25,29} or identity==U and r in LITERALS))
        if refs:
            a["query_text"]+=" Documentary context: "+", ".join(refs)+"."
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority:
            u["archival_review_priority"]=priority
    revise(out,old)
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
