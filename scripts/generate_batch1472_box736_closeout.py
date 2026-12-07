"""Review 24 Box 736 filings, including the outlying p. 452 row."""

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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX,DATE,P = 736,"2026-12-07","b1472-box736-"
OUT = ROOT / f"research/evidence-box736-closeout_batch-1472_{DATE}.json"
CONFLICT,TEMPORAL,PREWAR,VERIFIED = ("conflicting_sources","needs_temporal_review","documented_prewar_employer_found","verified_employer_found")
DEMETRIUS = ("The contemporaneous board report identifies Captain Demetrius G Stampados and dates his civilian entry to December 11, 1941. "
             "His signed 1944 memo identifies that work as COI employment and dates his December 1941 analytical assignment. "
             "The board's retrospective OSS wording does not make the 1941 entry an appointment to the agency established in June 1942.")
SUSAN = ("The October 1944 section memorandum explicitly identifies Susan C. Carter as Mrs. Stampados and records her transfer from "
         "the Office of the Under Secretary of War to the SEE section as a cartographer. The rare exact surname, given name and middle initial match the "
         "indexed Susan C Stampados. The evidence is person-specific work history; it is not a link inferred solely from a relative.")
STALLINGS = ("NCpedia names Laurence Tucker Stallings and documents his MGM contract and Marine return. "
            "The Wake Forest papers inventory identifies the writer's Marine orders and his OSS service certificate, independently connecting this distinctive name to wartime OSS service.")
STAIGER = ("The 1938 University of Oregon yearbook identifies Stanley Staiger, and the Klamath newspaper places a Lieutenant Stanley Staiger "
           "at Santa Ana in April 1942. Its later reporting and the Smithsonian identify Major Stanley A. Staiger in the wartime OSS role. "
           "Neither the yearbook nor the newspaper dates his first OSS posting.")

ROWS = {
    (443,9):("Frederick J Stadler",ARCHIVE,U,ID,"No document links this filing to the distinct Box 735 journalist Glen M Stadler.","Require the signed middle name and an independently dated job or unit."),
    (443,15):("Martin Stahl",ARCHIVE,"ambiguous",ID,"The literal Army name is not supported by a second marker. A reported wartime namesake supplies no established prior role for this filing.","Compare the signed full name and two independent wartime identity markers."),
    (443,16):("Ferdinando Stahly",ARCHIVE,U,ARCHIVE,"The printed forename is preserved. No secure second marker establishes work or service beyond the index.","Check the signed spelling and dated original work or military record."),
    (443,17):("Eugene L Staiger",OCC,H,OCC,"The nonshared exact Army card supplies a metal-fabrication occupation category and March 1942 intake, not a plant.","Locate the employer and initial Army assignment; do not substitute Stanley Staiger's service."),
    (443,18):("Stanley A Staiger","completed",H,"completed",STAIGER,"Find the dated Army unit and actual transfer order. Use the registrar for exact study dates."),
    (443,19):("Richard D Stainbrook",OCC,H,OCC,"The exact nonshared September 1942 card is a reserve event. The student category identifies no school, dates of enrollment or employer.","Seek the actual activation order and independently identify the school."),
    (443,20):("Laurence T Stallings",PREWAR,H,VERIFIED,STALLINGS,"Consult MS582 Box 17 Folder 20 and Box 18 for the order date and date of departure from MGM."),
    (443,21):("Peter Stamates",OCC,H,OCC,"The exact Army card shows the structural-metal-worker grouping, not a company.","Compare signed civilian work and find the first military posting."),
    (443,22):("Max Stamler",ARCHIVE,U,ID,"The padded comparison missed; a literal Army lead alone cannot identify the printed lieutenant.","Require branch and independent signed given name or middle name."),
    (443,23):("Leonard V Stamnock",ARCHIVE,"ambiguous",ID,"The printed uncommon surname cannot be altered to fit a plausible variant without a corroborating record.","Seek the full signed surname and a second dated identifier."),
    (443,24):("Thomas S Stamoulis",CONFLICT,"conflicting",CONFLICT,"The nonshared exact field points to Thomas G, not the printed Thomas S. No occupation or dated role is transferred.","Compare both initials in signed records and an independent dated service record."),
    (443,25):("Demetrius G Stampados","completed","confirmed","completed",DEMETRIUS,"Check original civilian appointment and 1942 agency-change papers; identify the role before COI if further evidence permits."),
    (443,26):("Susan C Stampados",ARCHIVE,H,TEMPORAL,SUSAN,"Find a dated War Department personnel card and the actual SEE appointment. Confirm the exact COI/OSS transition and earlier duty title."),
    (443,27):("James D Stamper",ARCHIVE,U,ID,"Three literal Army candidates are uncorroborated; the original protected prefix cannot be ignored.","Compare original branch, signed middle name and dated assignment."),
    (443,28):("Vincent C Stampone",OCC,H,OCC,"The exact nonshared Army card identifies the advertising-agent category and a July 1941 intake, not a specific agency.","Find a signed prior-work entry or independent agency roster."),
    (443,29):("Basil J Stanberg",OCC,H,OCC,"The exact nonshared Army card gives a clay-products work category but no named plant or first posting.","Compare the signed work history, dated plant employer and duty assignment."),
    (443,30):("Charles R Standen",ARCHIVE,U,ARCHIVE,"The printed middle initial and name alone do not establish a dated earlier role.","Seek a signed application and a dated prior work or service record."),
    (443,31):("Victor L Stanek",OCC,H,OCC,"An exact name and nonshared Army card support the meatcutter category, not a shop or company.","Check dated prior work records and original posting."),
    (443,32):("Phoebe E Stanfield",ARCHIVE,U,ARCHIVE,"The printed name is recoverable but no contextual evidence verifies any earlier organization.","Find signed name, hiring papers and another contemporaneous work record."),
    (443,33):("Clarence Stanford",ARCHIVE,"ambiguous",ID,"One literal Army candidate and the previously recorded wartime lead do not meet the identity standard for this filing.","Obtain a signed full name and two corroborating service or work markers."),
    (443,34):("Dorothy M Stanford",ARCHIVE,U,ID,"The exact index name has several earlier namesake leads without an independent dated link to the file.","Check signed name and employment or assignment before applying any namesake claim."),
    (443,35):("Ferdinand F Stanford",OCC,H,OCC,"The exact nonshared Army card names the carpenter category and an August 1940 intake, not a named builder.","Look for a signed employer entry and first named military unit."),
    (443,36):("George W Stanford",ARCHIVE,U,ID,"The exact eligible comparison missed. Four literal candidates do not establish the indexed T/SGT's work or service.","Verify signed full name, protected field and one independently dated unit."),
    (452,4):("Eric W Strait",ARCHIVE,U,ARCHIVE,"The printed clipped note and outlying Box 736 reference are confirmed. No expansion or link to the neighboring Strait profiles is warranted.","Retrieve the signed record and box-move annotation; verify name, earlier work and posting independently."),
}
PINS = {
    (443,17):("070342","494",ENTRY,"STAIGER EUGENE L","name_agrees","eugene-l-staiger",906,"Skilled occupations in fabrication of metal products, not elsewhere classified",174),
    (443,19):("100942","992",RES,"STAINBROOK RICHARD D","name_agrees","richard-d-stainbrook",906,"Students",304),
    (443,21):("090443","484",ENTRY,"STAMATES PETER","name_agrees","peter-stamates",906,"Skilled structural and ornamental-metal workers",173),
    (443,24):("230743","071",ENTRY,"STAMOULIS THOMAS G","middle_disagreement",None,907,None,None),
    (443,28):("140741","081",ENTRY,"STAMPONE VINCENT C","name_agrees","vincent-c-stampone",907,"Advertising agents",171),
    (443,29):("050243","866",ENTRY,"STANBERG BASIL J","name_agrees","basil-j-stanberg",907,"Unskilled occupations in production of clay products",173),
    (443,31):("190942","558",ENTRY,"STANEK VICTOR L","name_agrees","victor-l-stanek",907,"Meatcutters, except in slaughtering and packing houses",174),
    (443,35):("260840","525",ENTRY,"STANFORD FERDINAND F","name_agrees","ferdinand-f-stanford",907,"Carpenters",174),
}
MISSES={(443,22),(443,36)}
RANKS={(443,18):"Maj",(443,21):"Cpl",(443,22):"1ST Lt",(443,25):"Capt",(443,36):"T/SGT"}
LITERAL=dict.fromkeys(((443,15),(443,17),(443,19),(443,21),(443,22),(443,28),(443,29),(443,31),(443,33),(443,35)),1)
LITERAL.update({(443,27):3,(443,36):4})


def verify(db,archive):
    rows=db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,
        coalesce(s.serial_number_normalized,''),s.source_record_id,p.person_id FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(r)[:6] for r in rows]==[(*k,v[0],RANKS.get(k,""),"? Move t" if k==(452,4) else "","230/86/41/03") for k,v in ROWS.items()]
    assert len(rows)==len({r[-1] for r in rows})==24
    plans,diag=plan(db,443,452,True)
    ids={tuple(r[-2:]):tuple(r[:2]) for r in rows if tuple(r[-2:]) in diag}
    assert set(ids.values())==set(PINS)|MISSES
    for i,k in ids.items():
        assert not diag[i]["shared_identifier"]
        assert diag[i]["comparison_basis"]==("seven_digit_zero_padded_lead" if k==(443,22) else "exact_eight_digit")
    restricted={n:[r for r in group if (r.source_record_id,r.person_id) in ids] for n,group in plans.items()}
    observed={}
    for a in _verified_scan(archive,{n:g for n,g in restricted.items() if g},ARMY_BULK_SHA256)[0]:
        k=ids[a.source_record_id,a.person_id]
        assert k not in observed
        observed[k]=(a.entry_date_code,a.occupation_code,a.card_layout,a.army_name,a.alignment)
    assert observed=={k:v[:5] for k,v in PINS.items()}
    seen={}
    for i in range(0,len(rows),12):
        probes={tuple(r[:2]):NameProbe(tuple(_tokens(" ".join(filter(None,r[6:10])))),r[-3],True) for r in rows[i:i+12]}
        seen.update({k:(len(h.leads),h.saturated) for k,h in scan_name_leads_bounded(archive,probes).items() if h.leads or h.saturated})
    assert seen=={k:(n,False) for k,n in LITERAL.items()}


ELIA="https://www.elia.org.gr/userfiles/pdf_archieve/1944%2010-2344%20OSS%2C%20Theofanides%2C%20Merchant%20Seamen%2C%20King%2C%20%5B7%20pgs%5D%20226-210-WN10850%20%28Admin%29.pdf"
WAKE="https://zsr.wfu.edu/special/collections/finding-aids/ms582"
OREGANA="https://scholarsbank.uoregon.edu/server/api/core/bitstreams/9095ba10-0888-4c90-8813-761afc5b77d4/content#page=90"
NARA="https://www.archives.gov/research/military/ww2/oss/timeline"


def documents(old):
    idx,army,tech,codes=official()
    docs=[dict(index_doc(idx,P,443,9,BOX),locator="Printed p. 443 row 9 and rows 15–36; p. 452 row 4."),
          dict(army,key=P+"army",locator="Box 736 bounded exact-field review; no protected fields reproduced."),
          dict(tech,key=P+"tech",locator="PDF images 44–46; enlistment and reserve layouts.")]
    docs.extend(dict(codes,key=P+f"code{n}",stable_url=codes["stable_url"]+f"#page={n}",
                     locator=f"PDF image {n}; historical Army occupation groups.") for n in (171,173,174,304))
    for slug,k in {"ncp":"ncpedia-stallings-b906","si":"smithsonian-staiger-b906","hoover":"hoover-oss-stampados-b907"}.items():
        docs.append(dict(prior_item(old,"sources",k),key=P+slug))
    docs[-1].update(stable_url=docs[-1]["stable_url"]+"#page=49",locator="PDF images 49–50; printed pp. 50–51; XXV, Stampados only")
    docs.extend([
        dict(source(P+"memo",ELIA+"#page=4","South Eastern European Section SA/B–SI: Review, December 1941–March 1943","D. G. Stampados",
                    "Office of Strategic Services; Hellenic Literary and Historical Archive (ELIA)","1944-10-23",
                    "Printed pp. 1–4 and 6–7; December COI work and p. 4 para. B.5 transfer of Susan C. Carter",A),
             archival_identifier="RG 226, entry 210, WN 10850; declassified copy held by ELIA"),
        source(P+"timeline",NARA,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",None,
               "Timeline entries on the COI in July 1941 and the creation of OSS on June 13, 1942",A),
        dict(source(P+"wake",WAKE,"Laurence Stallings Papers",None,"Z. Smith Reynolds Library, Wake Forest University",None,
                    "Biographical note; MS582 Box 17 Folder 20 (certificate) and Box 18 Folders 2–5 (Marine orders)",B),
             archival_identifier="MS582"),
        source(P+"fitz","https://algonquinroundtable.org/a-look-at-laurence-stallings-writer/","A Look at Laurence Stallings, Writer","Kevin Fitzpatrick",
               "Algonquin Round Table","2021-11-25","Early newspaper work and Fox Movietone years; independent context from author's historical guide",C),
        source(P+"afi","https://catalog.afi.com/Catalog/moviedetails/1014","Northwest Passage (Book I—Rogers’ Rangers)",None,"AFI Catalog of Feature Films",
               "1940","Production company and adapted screenplay credit; not the employment contract",B),
        source(P+"oregana",OREGANA,"The 1938 Oregana",None,"University of Oregon Libraries, Scholars’ Bank","1938",
               "Printed p. 82, Phi Gamma Delta list; verifies campus presence, not degree completion",B),
        source(P+"herald","https://oregonnews.uoregon.edu/lccn/sn99063812/1942-04-11/ed-1/seq-14.pdf#page=1",
               "The Evening Herald, 11 April 1942",None,"The Evening Herald / Historic Oregon Newspapers","1942-04-11",
               "Printed p. 14, news brief on Lt. Stanley Staiger at Santa Ana",C),
        source(P+"news45","https://oregonnews.uoregon.edu/lccn/sn99063813/1945-09-01/ed-1/seq-1/",
               "Humanitarian Team Led by Major Staiger",None,"Herald and News / Historic Oregon Newspapers","1945-09-01",
               "Printed p. 1; full name and Army/OSS affiliation; no contact details retained",C),
    ])
    return docs


ORG={
    "army-org":ARMY_ID,"coi":"0b83aa42-d805-5c8a-bf39-fdf29c36b719","oregon":"e21c0239-53db-582a-b036-1ec043c0e8b2",
    "marines":"48217a0d-8af9-5502-b0ed-f24d49f634f9","mgm":"f40d460a-3c35-5d71-91f1-b2b1c5ea53bd",
    "wake-org":"cdc39e2c-690c-53b4-93cb-b6bdd3275925","world":"ef9de413-9196-59dd-b2cb-df2a19411f2e",
}


def organizations(db):
    found=[existing_org(db,P+k,oid) for k,oid in ORG.items()]
    for k,name,kind,sector,note in (
        ("fox","Fox Movietone News","newsreel organization","journalism_and_media","Historical name as given in the Wake Forest papers."),
        ("war","Office of the Under Secretary of War","War Department office","federal_government","The memorandum names the office and Hq.S.O.S.; the exact title or subdivision of Carter's previous post is not recorded."),
        ("see","South Eastern European Section","wartime intelligence section","federal_government","The section history spans both COI and OSS. No personal appointment date is implied by the section's name."),
    ):
        found.append(dict(key=P+k,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
                          country="United States",normalization_notes=note,
                          parent_organization_id="68b6bdd1-e6c1-5a60-8752-8c7c6ef8f961" if k=="war" else None))
    return found


def roles(k):
    if k==(443,18):
        return [result("army-org","U.S. Army","Lieutenant awaiting orders at Santa Ana air base","military_assignment","high",C,
                       "Contemporary report in April 1942; first commission and later transfer dates unknown",EARLY,
                       "The Evening Herald places Lieutenant Stanley Staiger at Santa Ana in April 1942. Later reporting and Smithsonian coverage establish his U.S. Army/OSS identity.",
                       "This dates a location and a waiting status, not a named squadron or the immediate predecessor to OSS.",
                       ("herald","news45"),("si",),start="1942-04",location=("Santa Ana","California","United States"))]
    if k==(443,20):
        return [
            result("wake-org","Wake Forest College","Undergraduate student and campus newspaper editor","student","high",B,"Attended 1912–1916",EARLY,
                   "The Wake Forest archive describes Stallings's attendance, editing of the campus newspaper and graduation in 1916.",
                   "Student editorial activity does not show an employment contract with the college.",("wake",),start="1912",end="1916"),
            result("world","New York World","Book reviewer and editorial writer","employment","high",C,"Joined the staff in 1922 as reported by Fitzpatrick",EARLY,
                   "Fitzpatrick names the New York World and dates Stallings's editorial work to 1922 onward.",
                   "The exact departure date and concurrent work are not documented here.",("fitz",),("wake",),start="1922",location=("New York","New York","United States")),
            result("fox","Fox Movietone News","Newsreel editor and foreign correspondent","employment","high",B,"Editor by 1934; assignment in Ethiopia from 1935 is reported",EARLY,
                   "Wake Forest identifies his Fox Movietone editorship; Fitzpatrick dates the editorial and foreign reporting work.",
                   "This is a distinct job before his later MGM screenwriting contract.",("wake","fitz"),start="1934"),
            result("marines","U.S. Marine Corps","Recalled Marine officer","military_assignment","high",B,
                   "Wartime recall documented in 1942; individual OSS appointment date unknown",OPEN,
                   "The Wake Forest papers inventory lists 1942–1943 Marine orders and a separate 1945 OSS certificate.",
                   "The certificate establishes service, not the first OSS day or the specific unit immediately before it.",
                   ("wake","ncp"),start="1942",location=("Washington",None,"United States")),
        ]
    if k==(443,25):
        return [result("coi","C.O.I.","Civilian analyst","government_assignment","confirmed",A,
                       "Civilian entry reported December 11, 1941; first specific COI assignment reported later that month", "strongly_date_bounded",
                       "Stampados describes his December 1941 COI analytical work and the paid civilian arrangement. The section's work spans COI and its OSS successor.",
                       "The June 1942 institutional change bounds the sequence, but an individual transfer order was not found.",
                       ("memo","hoover","timeline"),start="1941-12",immediate=True,location=("Washington",None,"United States"))]
    if k==(443,26):
        return [
            result("war","Office of the Under Secretary of War, Hq.S.O.S.","War Department staff; prior title unknown","government_assignment","high",A,
                   "Prior office named in an account of transfers during 1942; effective date not specified",OPEN,
                   "Stampados identifies Susan C. Carter, also recorded as Stampados, and names her previous War Department office.",
                   "Cartographer describes the receiving assignment; the previous post's title and date are unknown.",("memo",)),
            result("see","SEE","Cartographer","government_assignment","high",A,
                   "Transfer described in the section's March–December 1942 account",OPEN,
                   "The section memorandum identifies Susan C. Carter as the cartographer recruited from the War Department.",
                   "The receiving unit is documented; the exact transfer date and first day in the formal OSS are not stated.",("memo",),("timeline",)),
        ]
    if k not in PINS or k==(443,24):
        return []
    date,_,layout,*_ = PINS[k]
    when=historical_entry_date(date)
    reserve=layout==RES
    return [result("army-org","U.S. Army","Reserve record; activation unknown" if reserve else "Army intake; first posting not established",
                   "military_assignment","high",A,"Dated Army card event; first active assignment not stated",
                   EARLY if k in {(443,17),(443,28),(443,35)} else OPEN,
                   f"The exact record dates {'reserve entry' if reserve else 'Army intake'} to {when}.",
                   "The recorded date does not establish a first duty posting, activation or OSS appointment.",("army","tech"),start=when)]


def revise(b,old):
    def add(t,key,**changes):
        b[t].append(dict(prior_item(old,t,key),**changes))
    def links(*keys):
        return [dict(source_key=P+k) for k in keys]
    for k,(raw,_,layout,_,_,slug,batch,label,page) in PINS.items():
        if not slug:
            continue
        when=historical_entry_date(raw)
        timing=f"The Army {'reserve event' if layout==RES else 'intake'} on {when} is not a civilian employment date."
        add("affiliations",f"{slug}-occupation-b{batch}",start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
            role_title="Student; institution not identified" if layout==RES else label,
            date_precision=f"Army record dated {when}; civilian dates unknown",research_notes=timing)
        add("claims",f"occupation-{slug}-b{batch}",claim_text=f"The {when} Army record gives the civilian category {label.lower()}.",
            evidence_excerpt=None,evidence_paraphrase="The matched Army card and classification table identify a category, not a specific employer.",
            identity_match_assessment=ROWS[k][4],match_notes=ROWS[k][4],temporal_assessment=timing,sources=links("army",f"code{page}"))
    note="The 1938 Oregana records Staiger's campus presence. Later accounts describe ROTC membership, not completion of a degree."
    add("affiliations","stanley-staiger-oregon-student-b906",organization_key=P+"oregon",pre_oss_temporal_basis=EARLY,
        date_precision="Student by the 1938 yearbook; attendance dates and degree not established",research_notes=note)
    add("claims","student-stanley-staiger-oregon-b906",evidence_excerpt=None,evidence_paraphrase=note,identity_match_assessment=STAIGER,
        match_notes=STAIGER,temporal_assessment=note,sources=links("oregana","news45","si"))
    note="NCpedia dates the MGM contract to 1937. AFI credits Stallings at MGM in 1940. They do not date his precise departure from the studio."
    add("affiliations","laurence-stallings-mgm-b906",organization_key=P+"mgm",end_date=None,identity_confidence=H,
        claim_confidence="high",publication_status="published",pre_oss_temporal_basis="probable_immediate",
        date_precision="MGM contract in 1937 and 1940 screen credit; departure date unknown",research_notes=note)
    add("claims","last-civilian-laurence-stallings-mgm-b906",claim_text="MGM was Stallings's last documented civilian employer before his wartime Marine recall.",
        evidence_excerpt=None,evidence_paraphrase=note,identity_match_assessment=STALLINGS,match_notes=STALLINGS,temporal_assessment=note,
        claim_confidence="high",publication_status="published",sources=links("ncp","afi","wake"))
    add("claims","identity-laurence-t-stallings-b906",claim_text="The indexed Laurence T Stallings is a high-confidence match to the writer Laurence Tucker Stallings.",
        evidence_excerpt=None,evidence_paraphrase=STALLINGS,identity_match_assessment=STALLINGS,match_notes=STALLINGS,
        temporal_assessment="The certificate establishes OSS service without giving a first date of assignment.",
        claim_confidence="high",publication_status="published",sources=links("index","wake","ncp"))
    add("claims","identity-demetrius-stampados-b907",evidence_excerpt=None,evidence_paraphrase=DEMETRIUS,identity_match_assessment=DEMETRIUS,
        match_notes=DEMETRIUS,temporal_assessment="1941 civilian COI entry, separate from the later formal OSS and the July 1943 Air Corps commission.",
        sources=links("index","hoover","memo","timeline"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old=[load_old(n) for n in ("evidence-page443-st-thomas-to-stamnock-review_batch-906_2026-10-25.json",
                              "evidence-page443-stamoulis-to-stanley-review_batch-907_2026-10-25.json")]
    refs={(443,18):("oregana","herald","news45","si"),(443,20):("ncp","wake","afi","fitz"),
          (443,25):("hoover","memo","timeline"),(443,26):("memo","timeline")}
    variants={(443,20):["Laurence Tucker Stallings"],(443,26):["Susan C. Carter"]}
    docs,orgs=documents(old),organizations(db)
    bundles=[]
    for page in (443,452):
        group={k[1]:v for k,v in ROWS.items() if k[0]==page}
        cases={r:(name,BOX,prior,3 if page==452 else 5 if r==29 else 4,identity,status,variants.get((page,r)),note,
                 f"Box {BOX}: {follow}",("army",*refs.get((page,r),())),roles((page,r)))
               for r,(name,prior,identity,status,note,follow) in group.items()}
        batch=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer="Before OSS: Box 736 predecessor-agency and Army review",
                       page=page,access_date=DATE)
        for r,u,a in zip(cases,batch["person_updates"],batch["research_attempts"],strict=True):
            k=(page,r)
            name,_,_,_,note,_=ROWS[k]
            a.update(query_text=f'"{name}": printed p. {page} row {r}; protected-field, literal and documentary review.',
                     query_variant_type="box736_documentary_review",rejection_reasons=note,
                     candidate_sources_rejected=max(0,LITERAL.get(k,0)-int(k in PINS))+int(k==(443,24)))
            u["archival_review_priority"],=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        bundles.append(batch)
    b,last=bundles
    for k in ("affiliations","claims","person_updates","research_attempts"):
        b[k].extend(last[k])
    revise(b,old)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str),("output",Path)):
        parser.add_argument("--"+field,type=kind,required=field!="output",default=OUT if field=="output" else None)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
