"""Reconcile Box 735 press, Allied and Army records without changing index rows."""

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
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 735,"2026-12-07","b1471-box735-"
OUT = ROOT / f"research/evidence-box735-closeout_batch-1471_{DATE}.json"
CONFLICT, PREWAR, TEMPORAL = "conflicting_sources","documented_prewar_employer_found","needs_temporal_review"
ANONDA = ("The Carnegie Tartan names Anonda Srivardhana in its July 1944 service column on printed page 4. "
          "Reynolds explicitly matches Anond Siwatthana to Srivardhana in the Free Thai context. The college connection is student evidence, not employment.")
KARAWEK = ("Reynolds matches Karawek Siwichan and Srivicharn and identifies the December 1942 Free Thai commissioning group. "
           "The Thai institutional biography and chronology distinguish his prior Thai Army status from civil engineering study and the Allied liaison.")
STADLER = ("The 1942 trade press and 1944 contemporary newspaper identify the same Glen Stadler in United Press and CBS work. "
           "Neither independently connects the journalist to the indexed Glen M Stadler or dates an OSS appointment.")
AARON = ("The nonshared exact Army card identifies Aaron Squires and a civilian photography category. Two published historical accounts favor Aaron for the Deer Team; "
         "the National Park Service uses Alan Squires. The disagreement is preserved and no named studio or Army specialty is inferred.")

# Person, prior outcome, identity, reviewed outcome, finding, next evidence.
ROWS = {
    (442,27):("Aaron Squires",CONFLICT,H,CONFLICT,AARON,"Compare the signed Deer Team roster, initial OSS posting and dated civilian photography work."),
    (442,28):("Emerson Squires",ARCHIVE,U,ID,"The indexed M/Sgt is not identified by the distinct Emerson T Squire card in Box 734.","Check signed surname and unit in both jackets before any linkage."),
    (442,29):("Roy W Squires",ARCHIVE,U,ID,"The printed lieutenant grade and initial do not isolate a namesake or show branch or earlier work.","Compare commissioning orders and a second dated identifier."),
    (442,31):("Anonda Srivardhana","completed",H,"completed",ANONDA,"Ask for a dated transcript or registrar entry and original Free Thai enrollment or liaison papers; do not infer a degree or an employer."),
    (442,32):("Karawek Srivicharn",ARCHIVE,H,TEMPORAL,KARAWEK,"Compare the original Thai Army commission, U.S. registrar entries, and Free Thai appointment order."),
    (442,33):("Philemon A St. Amant",ARCHIVE,U,ARCHIVE,"The exact printed surname is verified, including St. and the separated given name and initial. The indexed row alone does not identify a workplace.","Check St. Amant and Saint-Amant on signed forms and dated earlier duty or work."),
    (442,34):("Alice E St. Clair",CONFLICT,"conflicting",CONFLICT,"The same protected field appears for Alice E Gibson under a different surname. No original document explains the two indexed names or assigns prior work.","Compare the Box 735 and Box 271 signed files; do not infer a marital or other name change."),
    (442,35):("James T St. Clair",ARCHIVE,U,ID,"The padded comparison missed; four literal Army candidates are not evidence that any is this captain.","Use a dated commission and another marked identity record before checking civilian work."),
    (442,36):("Rodman A St. Clair",ARCHIVE,U,ID,"One literal Army name band does not establish the indexed lieutenant colonel's identity or first assignment.","Find the full signed name, dated branch and unit or civilian employer."),
    (442,37):("Joseph R St. Gelais",ARCHIVE,U,ID,"One literal return is not independently corroborated, and the padded comparison missed.","Compare original protected reference and first posting; retain the printed form."),
    (442,38):("Laurent M St. Georges",ARCHIVE,U,ARCHIVE,"The separate given and surname fields are verified; a similarly formed surname supplies no dated employer or earlier unit.","Check full name and occupation on the original application."),
    (442,39):("Lawrence S St. Jean",ARCHIVE,U,ID,"The exact eligible comparison missed. No dated earlier work is assigned from surname variants.","Verify the protected reference and independently identify the branch or company."),
    (442,40):("Wilfred T St. Laurence",ARCHIVE,H,ARCHIVE,"A nonshared protected field with an otherwise matching name gives the spelling St Lawrence, but the card dates March 1946, after OSS. No earlier job or duty follows from it.","Compare the signed spelling and the original pre-OSS work or service record."),
    (442,41):("Antonio L St. Laurent",OCC,H,OCC,"An exact nonshared Army card gives the machine-shop category, not a particular workshop or contract.","Find signed civilian work papers or a company roster linked to this person."),
    (442,42):("Ramond P St. Laurent",CONFLICT,"conflicting",CONFLICT,"The seven-digit field is shared across separately indexed people and gives no usable padded comparison. Do not transfer work from Eugene K Matthews or expand Ramond to Raymond.","Compare the signed Box 735 and Box 492 jackets and independent unit, name, and protected field."),
    (442,43):("Albert J St. Michel",OCC,H,OCC,"The nonshared exact Army card gives a February 1941 date and broad textile-work category, not a mill.","Find a named textile employer and the actual first assignment."),
    (442,44):("Ivan B St. Onge",ARCHIVE,H,TEMPORAL,"The exact nonshared Army card dates intake to May 1941. No safely decoded civilian occupation or named employer is established.","Find a dated posting and the original civilian work history; do not infer an occupation from the undecoded field."),
    (442,45):("Wallace J St. Pierre",ARCHIVE,H,ARCHIVE,"The same protected field appears in a damaged-name November 1945 card. It is after OSS dissolution and does not establish earlier work.","Seek the original undamaged name and independently dated pre-OSS duties or work."),
    (442,46):("Pierre G St. Sauveur",OCC,H,OCC,"The exact nonshared Army card supplies the broad textile category, not a named plant or OSS appointment.","Check signed prior work and the first military assignment."),
    (443,1):("Jean St. Thomas",OCC,H,OCC,"The exact Army card supplies a photography category, not a named studio or branch specialty.","Look for a civilian employer and dated first posting."),
    (443,2):("Jacov Staal",ARCHIVE,U,ID,"The printed Capt and Dutch Ar note are recoverable. The Dutch Allied roster and variant searches give no independent appointment for this particular Jacov Staal.","Locate the signed Dutch name and identify the Army unit; do not substitute a similarly spelled civilian."),
    (443,3):("J R Staats",ARCHIVE,U,ID,"The index prints a given-name initial and a separate middle initial. They cannot be expanded by a namesake's career.","Check full signed name and independent dated work or service."),
    (443,4):("Ryneer A Staats",ARCHIVE,U,ID,"The eligible exact comparison missed. The original given-name spelling is not corrected from an unsourced variant.","Verify signed spelling, protected field and dated prior role."),
    (443,5):("Clifford D Stack",ARCHIVE,U,ID,"The eligible exact comparison missed; it is not corroboration of any same-name assignment.","Verify the signed name reference and a second dated work or service marker."),
    (443,6):("James F Stacy",OCC,H,OCC,"An exact nonshared Army card gives the general office clerk category. The other literal name result does not name an employer for this profile.","Check the specific employing office and the first military posting."),
    (443,7):("John A Stacy",ARCHIVE,U,ID,"The literal Army lead lacks a second independent marker. No link to James Stacy is implied.","Compare signed full name and a dated record from the particular unit or employer."),
    (443,8):("Howard A Stadermann",ARCHIVE,U,ARCHIVE,"The printed full name alone supplies no dated occupation or earlier assignment.","Seek a signed application and matching dated evidence."),
    (443,10):("Glen M Stadler",PREWAR,"probable",PREWAR,STADLER,"Seek an OSS hiring or liaison record under the complete name; distinguish already documented United Press from later CBS reporting."),
    (443,11):("Jimmie Stafford",ARCHIVE,U,ID,"Two literal Army leads are uncorroborated and give no authority to expand Jimmie or choose an occupation.","Compare signed full given name, dated locality and first work or service record."),
    (443,12):("Walter E Stafford",OCC,H,OCC,"The exact nonshared Army field distinguishes one candidate and its driver category. The drivers' firm or employer is not stated.","Check a dated civilian transport employer and first posting."),
    (443,13):("Ella M Stagg",ARCHIVE,U,ARCHIVE,"The printed middle initial is preserved; no independently dated role was found in the reviewed evidence.","Check first civil-service or wartime application and a dated pre-service job."),
    (443,14):("Donald C Stahl",OCC,H,OCC,"The exact card identifies a driver category, not the employer or a named Army unit.","Find the signed civilian work history and assignment record."),
}
PINS = {
    (442,27):("130141","056","SQUIRES AARON","name_agrees","aaron-squires",905,"Photographers",170),
    (442,40):("200346","345","ST LAWRENCE WILFRED T","name_conflict",None,905,None,None),
    (442,41):("031142","678","ST LAURENT ANTONIO L","name_agrees","antonio-l-st-laurent",905,"Semiskilled machine-shop and related occupations, not elsewhere classified",174),
    (442,43):("240241","819","ST MICHEL ALBERT J","name_agrees","albert-j-st-michel",905,"Unskilled occupations in manufacture of textiles, not elsewhere classified",174),
    (442,44):("070541","999","ST ONGE IVAN B","name_agrees",None,905,None,None),
    (442,45):("201145","195","ST IERRE WALLACE J","name_conflict",None,905,None,None),
    (442,46):("230443","819","ST SAUVEUR PIERRE G","name_agrees","pierre-g-st-sauveur",905,"Unskilled occupations in manufacture of textiles, not elsewhere classified",174),
    (443,1):("130243","056","ST THOMAS JEAN","name_agrees","jean-st-thomas",906,"Photographers",170),
    (443,6):("030743","105","STACY JAMES F","name_agrees","james-f-stacy",906,"Clerks, general office",172),
    (443,12):("160343","736","STAFFORD WALTER E","name_agrees","walter-e-stafford",906,"Chauffeurs and drivers, bus, taxi, truck, and tractor",174),
    (443,14):("200443","736","STAHL DONALD C","name_agrees","donald-c-stahl",906,"Chauffeurs and drivers, bus, taxi, truck, and tractor",174),
}
PADDED={(442,35),(442,37),(442,42)}
MISSES=PADDED|{(442,39),(443,4),(443,5)}
LITERAL=dict.fromkeys(((442,27),(442,36),(442,37),(442,41),(442,43),(442,44),(442,46),(443,1),(443,7)),1)
LITERAL.update({(442,35):4,(443,6):2,(443,11):2,(443,12):3,(443,14):2})
RANKS={(442,28):"M/Sgt",(442,29):"LT",(442,35):"Capt",(442,36):"Lt. Col",(442,42):"Capt",(443,2):"Capt"}
PREVIOUS_ATTEMPTS={k:5 if k==(443,5) else 4 for k in ROWS if k[0]==443}


def verify(db, archive):
    rows = db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,
        coalesce(s.serial_number_normalized,''),s.source_record_id,p.person_id FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(v)[:6] for v in rows]==[
        (*k,v[0],RANKS.get(k,""),"Dutch Ar" if k==(443,2) else "","230/86/41/02") for k,v in ROWS.items()
    ]
    assert len(rows)==len({r[-1] for r in rows})==32
    for selected,expected in (((442,34),{"Alice E St. Clair","Alice E Gibson"}),((442,42),{"Ramond P St. Laurent","Eugene K Matthews"})):
        values={name for name, in db.execute("""SELECT DISTINCT p.display_name FROM source_records s
            JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
            WHERE s.serial_number_normalized=(SELECT serial_number_normalized FROM source_records
                WHERE source_page=? AND source_row_number=?)""",selected)}
        assert values==expected
    plans,diag=plan(db,442,443,True)
    ids={tuple(r[-2:]):tuple(r[:2]) for r in rows if tuple(r[-2:]) in diag}
    assert set(ids.values())==set(PINS)|MISSES
    for i,k in ids.items():
        assert diag[i]["shared_identifier"]==(k==(442,42))
        assert diag[i]["comparison_basis"]==("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
    found={}
    for m in _verified_scan(archive,plans,ARMY_BULK_SHA256)[0]:
        if (key:=ids.get((m.source_record_id,m.person_id))) is not None:
            assert key not in found and m.card_layout==ENTRY
            found[key]=(m.entry_date_code,m.occupation_code,m.army_name,m.alignment)
    assert found=={k:v[:4] for k,v in PINS.items()}
    counts={}
    for start in range(0,len(rows),12):
        probes={tuple(r[:2]):NameProbe(tuple(_tokens(" ".join(filter(None,r[6:10])))),r[-3],True) for r in rows[start:start+12]}
        counts.update({k:(len(h.leads),h.saturated) for k,h in scan_name_leads_bounded(archive,probes).items() if h.leads or h.saturated})
    assert counts=={k:(n,False) for k,n in LITERAL.items()}


CMU = "https://iiif.library.cmu.edu/file/TAR_1944_38_24_07251944/TAR_1944_38_24_07251944.pdf#page=4"
KPI = "https://kpi.ac.th/wp-content/uploads/2025/11/07-April-2568.pdf#page=4"
PRIDI = "https://pridi.or.th/sites/default/files/pdf/200903-pridi-book-resize.pdf#page=129"
VIET = "https://en.nhandan.vn/the-vietnam-america-joint-military-unit-post84411.html"


def documents(old):
    idx,army,tech,codes=official()
    docs=[dict(index_doc(idx,P,442,27,BOX),locator="Box 735; printed p. 442 rows 27–29, 31–46; p. 443 rows 1–8, 10–14."),
          dict(army,key=P+"army",locator="Box 735 exact and bounded comparison-only checks; protected fields withheld."),
          dict(tech,key=P+"tech",locator="PDF images 44–46; historical enlistment layout.")]
    docs.extend(dict(codes,key=P+f"code{n}",stable_url=codes["stable_url"]+f"#page={n}",
                     locator=f"PDF image {n}; historical civilian occupation category.") for n in (170,172,174))
    for k,oldkey in {"cam":"cambridge-free-thai-b905","cia":"cia-free-thai-b905",
        "apus":"apus-aaron-squires-b905","nps":"nps-aaron-squires-b905","up":"broadcasting-stadler-b906"}.items():
        docs.append(dict(prior_item(old,"sources",oldkey),key=P+k))
    docs.extend([
        dict(source(P+"cmu",CMU,"Salute in Khaki","Jerry Brickman","The Carnegie Tartan / Carnegie Mellon University Libraries",
                    "1944-07-25","Vol. 38, no. 24, printed p. 4, first column; Anonda Srivardhana by name",B),
             archival_identifier="TAR_1944_38_24_07251944"),
        source(P+"kpi",KPI,"การะเวก ศรีวิจารณ์ : ผู้ถูกฆ่ากลางลำโขง",None,"King Prajadhipok’s Institute",
               "2025-04","Newsletter pp. 4–5; prior Army schooling and U.S. engineering education",B),
        source(P+"pridi",PRIDI,"ปรีดี พนมยงค์: รัฐบุรุษผู้อภิวัฒน์","Anusorn Tamajai","Pridi Banomyong Institute",
               None,"Printed p. 127; initial Free Thai officers and former Thai Army rank; Srivardhana named in the chronology",B),
        source(P+"viet",VIET,"The Vietnam–America joint military unit",None,"Nhân Dân","2020",
               "Deer Team historical roster; corroborating Aaron spelling",C),
        source(P+"cbs", "https://ufdcimages.uflib.ufl.edu/UF/00/10/14/47/04165/10-21-1944.pdf#page=4",
               "Verklaart Portugal oorlog?","Aneta","Amigoe di Curaçao / University of Florida Digital Collections","1944-10-21",
               "Image 4, Wereld-Nieuws column; CBS correspondent Glen Stadler reporting from Madrid",C),
        source(P+"press", "https://www.worldradiohistory.com/Archive-BC/BC-1945/1945-07-30-BC.pdf#page=56",
               "Broadcasting, July 30, 1945: career notices",None,"Broadcasting / World Radio History","1945-07-30",
               "PDF image 56; previously a CBS foreign correspondent",C),
    ])
    return docs


ORG={
    "army-org":ARMY_ID,"thai":"5f47ec53-aaad-5e9b-8a12-84cae3309d18","free":"d6608e13-a6d3-51a6-bb10-9e41eef6df7c",
    "mit":"c254b90a-52af-5598-a9f9-9ac1d4406f16",
    "carnegie":"2e6df4f4-0b85-535e-8eca-6ec228be9e52","up-org":"ea6250da-ba89-5ae0-8c8c-d3d2897c6a21",
    "cbs-org":"8ca1ac9d-d2bb-52be-8317-b871153e531f",
}


def roles(k):
    if k==(442,31):
        return [result("free","Free Thai","American-branch participant","volunteer","high",B,
                       "Recorded as a participant by the time of American wartime cooperation; exact enrollment unknown",OPEN,
                       "Reynolds and the Thai chronology identify Srivardhana as a Free Thai participant connected to OSS wartime work.",
                       "Volunteer involvement is documented; the first date and any U.S. hiring action are not established.",("cam","pridi"),("cia",))]
    if k==(442,32):
        return [
            result("thai","Thai Army","Junior officer before Free Thai appointment","military_assignment","high",B,
                   "Prior rank recorded retrospectively; effective commission and first unit not dated",EARLY,
                   "The Pridi Institute chronology identifies Srivicharn as already holding a junior Thai Army rank; the King Prajadhipok’s Institute profile records prior Army education.",
                   "Preexisting Thai Army status is distinct from the later Free Thai rank or any U.S. appointment.",("pridi","kpi")),
            result("mit","Massachusetts Institute of Technology","Civil engineering student","student","high",B,
                   "Undergraduate degree reported in June 1941; enrollment date unknown",EARLY,
                   "The institutional biography traces Srivicharn’s civil engineering studies at MIT and reports completion in June 1941.",
                   "Study does not show employment by MIT.",("kpi",),end="1941-06",location=("Cambridge","Massachusetts","United States")),
            result(None,None,"Graduate study (institution unverified)","student","medium",B,
                   "Graduate study and completion in 1942 are reported",EARLY,
                   "The Thai institute biography reports a graduate year after MIT, with completion the following June.",
                   "Neither the institution nor the field of study is independently established here.",("kpi",)),
            result("free","Free Thai","Commissioned with first Free Thai group","military_assignment","high",C,
                   "December 1942 group commission; exact individual date not supplied",OPEN,
                   "Reynolds identifies him in the group photographed after receiving Free Thai commissions in December 1942.",
                   "The evidence establishes a Thai commission, not a U.S. Army commission or formal OSS hire.",("cam","pridi"),("cia",),start="1942-12"),
        ]
    if k==(443,10):
        return [result("cbs-org","CBS","Madrid correspondent (possible index match)","employment","medium",C,
                       "Documented in October 1944 for the journalist; relationship to the OSS filing unknown",OPEN,
                       "Amigoe di Curaçao identifies CBS correspondent Glen Stadler reporting from Madrid in October 1944; Broadcasting describes his earlier CBS work in 1945.",
                       "The employment is documented for the journalist, but this profile match and the sequence relative to OSS are not verified.",("cbs","press"),location=("Madrid",None,"Spain"))]
    if k not in PINS or k in {(442,40),(442,45)}:
        return []
    date=historical_entry_date(PINS[k][0])
    return [result("army-org","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
                   "Exact Army card event; no named duty unit",EARLY if k in {(442,27),(442,43),(442,44)} else OPEN,
                   f"The exact protected comparison dates Army intake to {date}.",
                   "The record does not date a first duty posting or an OSS appointment.",("army","tech"),start=date)]


def revise(b,old):
    def add(t,key,**changes):
        b[t].append(dict(prior_item(old,t,key),**changes))
    def links(*keys):
        return [dict(source_key=P+k) for k in keys]
    for k,(raw,_,_,_,slug,batch,label,page) in PINS.items():
        if not slug:
            continue
        date=historical_entry_date(raw)
        temporal=f"The Army intake date, {date}, does not date the civilian job or its end."
        add("affiliations",f"{slug}-occupation-b{batch}",start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
            research_notes=temporal,date_precision=f"Army card dated {date}; civilian dates unknown")
        add("claims",f"occupation-{slug}-b{batch}",claim_text=f"The {date} Army record gives the civilian category {label.lower()}.",
            evidence_excerpt=None,evidence_paraphrase="The reviewed card and classification table document the category without a named employer.",
            identity_match_assessment=ROWS[k][4],match_notes=ROWS[k][4],temporal_assessment=temporal,sources=links("army",f"code{page}"))
    add("claims","aaron-squires-deer-team-conflict-b905",claim_text="Sources favor Aaron Squires as the OSS Deer Team photographer but disagree on the first name.",
        evidence_excerpt=None,evidence_paraphrase=AARON,identity_match_assessment=AARON,match_notes=AARON,
        temporal_assessment="The 1945 wartime association does not date first OSS service or identify a previous workplace.",sources=links("apus","nps","viet","index"))
    note="The July 1944 Carnegie campus paper places Srivardhana among independent Tech men then in service. It does not date attendance, a degree, or formal OSS induction."
    add("affiliations","anonda-srivardhana-carnegie-tech-b905",organization_key=P+"carnegie",research_notes=note,
        date_precision="Previously at Carnegie Tech by reporting in July 1944; exact attendance dates unknown")
    add("claims","student-anonda-srivardhana-carnegie-b905",claim_text="Anonda Srivardhana had a Carnegie Tech student affiliation; no employment there is established.",
        evidence_excerpt=None,evidence_paraphrase=note,identity_match_assessment=ANONDA,match_notes=ANONDA,temporal_assessment=note,sources=links("cmu","pridi"))
    add("claims","identity-anonda-srivardhana-b905",evidence_excerpt=None,identity_match_assessment=ANONDA,match_notes=ANONDA,sources=links("cmu","cam","pridi","index"))
    note="Documented United Press work in occupied France and later detention; there is no exact end date for his UP employment or corroborated OSS start."
    add("affiliations","glen-stadler-united-press-b906",organization_key=P+"up-org",end_date=None,
        date_precision="Paris reporting documented before the June 1942 retrospective; exact end of UP employment unknown",research_notes=note)
    add("claims","prewar-glen-stadler-united-press-b906",evidence_excerpt=None,evidence_paraphrase=note,identity_match_assessment=STADLER,
        temporal_assessment=note,match_notes=STADLER,sources=links("up"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old=[load_old(n) for n in ("evidence-page442-squillacioti-to-st-sauveur-review_batch-905_2026-10-25.json",
                              "evidence-page443-st-thomas-to-stamnock-review_batch-906_2026-10-25.json")]
    refs={(442,27):("apus","nps","viet"),(442,31):("cmu","cam","pridi"),(442,32):("kpi","cam","pridi","cia"),
          (443,10):("up","press","cbs")}
    variants={(442,31):["Anond Siwatthana","Anond Siwattana","อานนท์ ศรีวรรธนะ"],
              (442,32):["Karawek Siwichan","การะเวก ศรีวิจารณ์"],(442,40):["Wilfred T St. Lawrence"]}
    docs,orgs=documents(old),[existing_org(db,P+k,oid) for k,oid in ORG.items()]
    batches=[]
    for page in (442,443):
        group={k[1]:v for k,v in ROWS.items() if k[0]==page}
        cases={r:(name,BOX,prior,PREVIOUS_ATTEMPTS.get((page,r),1),identity,status,variants.get((page,r)),note,
                 f"Box {BOX}: {follow}",("army",*refs.get((page,r),())),roles((page,r)))
               for r,(name,prior,identity,status,note,follow) in group.items()}
        batch=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer="Before OSS: Box 735 academic, Allied and Army review",
                       page=page,access_date=DATE)
        for r,u,a in zip(cases,batch["person_updates"],batch["research_attempts"],strict=True):
            k=(page,r)
            name,_,_,_,note,_=ROWS[k]
            a.update(query_text=f'"{name}": printed p. {page} row {r}; bounded Army comparisons and review of affiliations and unresolved alternatives.',
                     query_variant_type="box735_documentary_review",rejection_reasons=note,
                     candidate_sources_rejected=max(0,LITERAL.get(k,0)-int(k in PINS))+int(k in {(442,34),(442,42)}))
            u["archival_review_priority"],=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        batches.append(batch)
    b,second=batches
    for k in ("affiliations","claims","person_updates","research_attempts"):
        b[k].extend(second[k])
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
