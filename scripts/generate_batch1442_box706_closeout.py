"""Review Box 706 independently of lookalike names and postwar Army cards."""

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
from scripts.generate_batch1433_box697_closeout import AMB, H, ID, OCC, POSS, U, VER, load_old
from scripts.generate_batch1435_box699_closeout import PRE

BOX, PAGE, DATE, P = 706, 425, "2026-12-06", "b1442-box706-p425-"
OUT = ROOT / f"research/evidence-box706-closeout_batch-1442_{DATE}.json"
SHISKIN=("The distinctive exact name matches the economist documented by Congress, Rutgers and NBER. "
         "None of the retrieved records independently links that career to his individual OSS filing, so the match stays probable.")
SHIRE=("The exact name appears in an official OSS award list and a memorial that identifies his OSS service, Paris education, "
       "and later industry. A gem-trade profile adds work for Harry Winston but gives incompatible age and wartime chronology; "
       "do not rely on that chronology for an exact date or immediate role.")
SHOLAR=("Only the upper Herbert B Sholar filing agrees in both exact name and protected field with the direct wartime OSS "
        "assessment. It identifies the Air Operational Division civilian job before July 2, 1943 Army intake. The lower filing "
        "has a different recorded field and no independent bridge to that job.")
SHOLINE=("The exact protected field and name identify a September 1942 Reserve event; the Colorado A&M sources independently "
         "document student activity. The 1942–43 letterwinner year is not a graduation, an active-duty reporting date or employment.")
SHIREY=("The detailed obituary identifies the initialized name, Penn State student status, then Army service and a later "
        "OSS assignment. It supplies no precise enrollment dates, induction order or prior civilian employer.")

# Number lengths, comparison outcomes and historical codes are kept separate from employment findings.
CARDS={
    9:("220443","993",ENTRY),
    19:("120343","999",ENTRY),
    22:("141245","050",ENTRY),
    24:("300643","736",ENTRY),
    27:("020743","039",ENTRY),
    31:("250942","992",RES),
}
LITERALS={7:1,9:1,11:3,15:1,19:1,21:1,22:4,24:4,25:1,27:1,28:1,30:1,31:1}
ROWS={
    6:("James S Shinn",1,U,ARCHIVE,ARCHIVE,"No eligible protected-field comparison or independently matched earlier job.",
       "Verify signed middle name, unit or office, and the prior work history in the filing.",()),
    7:("Lee F Shinn",1,U,ARCHIVE,ID,"The printed field is too short for an eligible exact or padded comparison; a literal lead is not an independent identity match.",
       "Identify the field's issuing system and corroborate the original signed name.",()),
    8:("Paul K Shinsei",1,U,ARCHIVE,ARCHIVE,"No evidence links this initialized name to one dated occupation, school or military posting.",
       "Check the signed name and original-language spelling before expanding variants or assigning an earlier job.",()),
    9:("Harry Shiomos",1,H,ARCHIVE,TEMPORAL,"The exact Army match and OSS roster agree on identity. The April 1943 record dates intake but supplies no usable named occupation or employer.",
       "Find a dated transfer and prior civilian work; do not infer one from the roster.",("shiomos-roster",)),
    10:("James Shiozaki",1,U,ARCHIVE,ARCHIVE,"No independent link to a dated institution, civilian workplace or Japanese-language assignment was found.",
        "Look for the signed full name and corroborating official records before applying any namesake's work or training.",()),
    11:("Ralph E Shipley",1,U,ARCHIVE,ID,"The padded comparison missed; three literal Army leads do not independently link a dated earlier role.",
        "Check the original protected field and signed work and duty history.",()),
    12:("Archie J Shipman",1,U,ARCHIVE,ARCHIVE,"The initialized name did not produce an independently linked dated career.",
        "Request the signed application, prior employer and first wartime assignment.",()),
    13:("Raymond Shipman",1,U,ARCHIVE,ARCHIVE,"The uninitialized name has no corroborated earlier workplace or institution in the sources checked.",
        "Look for additional initials, appointment details and a signed employment record.",()),
    14:("Saikichi Shirasawa",1,POSS,ARCHIVE,ID,"Bancroft and Pacific Citizen results offer leads for an exact-name candidate, not an independent bridge from the OSS index to a prior job.",
        "Compare wartime identifiers and signed name before attributing a residence, job, or military affiliation.",()),
    15:("Maurice Shire",1,H,ARCHIVE,TEMPORAL,SHIRE,"Obtain a school register, original Winston employment or payroll record, and dated OSS intake papers.",("shire-award","shire-mem","shire-trade","ecole-history","winston-history")),
    16:("Erna B Shirer",1,U,ARCHIVE,ARCHIVE,"No independently identified earlier employer or institutional role follows from this filing.",
        "Find the expanded signed name, career statement and initial appointment date.",()),
    17:("Clayton L Shirey",1,H,OCC,OCC,SHIREY,"Confirm the historical Penn State enrollment dates and effective Army and OSS orders.",("shirey",)),
    18:("Marion A Shirland",1,U,ARCHIVE,ARCHIVE,"The printed initialized name does not identify a supported earlier affiliation.",
        "Read the original application and distinguish namesakes by career and wartime duty.",()),
    19:("Kenneth O Shirley",1,H,ARCHIVE,TEMPORAL,"Exact field and name date March 1943 Army intake. The comparison does not name a civilian workplace or establish the OSS sequence.",
        "Locate the original prior-work statement and first Army and OSS orders.",()),
    20:("Julius Shiskin",1,POSS,PRE,PRE,SHISKIN,"Locate the original OSS personnel file and first duties before sequencing it against 1942–45 War Production Board service.",("bls","ford","senate","nber","rutgers-econ")),
    21:("Ray A Shiver",1,U,ARCHIVE,ID,"One literal Army lead lacks a second independent identifier and is not assigned to the filing.",
        "Trace the signed middle name, actual prior role and first wartime assignment.",()),
    22:("William E Shockley",1,H,ARCHIVE,ARCHIVE,"The exact official Army match dates to December 1945, after formal OSS ended. Neither that card nor the famous different-middle-name scientist supplies a pre-OSS job.",
        "Find earlier orders or a signed OSS employment history. Keep any later Army chronology outside the predecessor fields.",("coi",)),
    23:("Clifton B Shoemaker",3,U,ARCHIVE,ARCHIVE,"The prior comparisons do not provide a corroborated identity or dated earlier workplace; no newly eligible number.",
        "Recheck the original field and use additional signed identifiers rather than a similar name.",()),
    24:("David L Shoemaker",1,H,ARCHIVE,TEMPORAL,"The exact field selects one of four literal Army candidates. The dated card's drivers category names no carrier or specific military assignment.",
        "Find the named employer and sequence his original Army and OSS postings.",()),
    25:("Joel Shoemaker",1,U,ARCHIVE,ID,"One literal Army candidate does not independently identify the unnumbered uninitialized filing.",
        "Locate expanded original name and corroborate another archival identifier.",()),
    26:("Charles W Shoenhair",3,U,ARCHIVE,ID,"The eligible exact comparison missed. Aviation namesakes and similar spellings do not tie a job to this initialized filing.",
        "Verify the original name and field; seek duty and prior-employment papers.",()),
    27:("Herbert B Sholar",1,"confirmed",VER,VER,SHOLAR,"Find the precise initial OSS order and the original Air Staff appointment; request both indexed folders separately.",("hoover","rg18")),
    28:("Herbert B Sholar",1,U,ID,ID,"This lower filing is distinct in the index. Its shorter protected field does not bridge to the upper matched Army and OSS reports despite the identical name.",
        "Pull both records; determine whether the shorter field is alternate, abbreviated, or evidence of a different person before importing any career claim.",("hoover",)),
    29:("Susan K Sholar",1,H,ARCHIVE,ARCHIVE,"Her obituary identifies both University of South Carolina education and her own OSS duty. It names no civilian employer before the OSS job.",
        "Seek university registers and career records between attendance and the 1941 move; do not assign another family member's employer.",("susan",)),
    30:("Marion F Sholes",1,U,ARCHIVE,ID,"The printed field is not an eligible digit-only comparison, and one literal candidate does not provide separate corroboration.",
        "Read signed applications and corroborate the issuing service and earlier position.",()),
    31:("Edwin L Sholine",1,H,OCC,OCC,SHOLINE,"Verify active-duty and OSS reporting dates and any civilian work distinct from schooling.",("csu","sae")),
    32:("Frederick E Shoninger",1,U,ARCHIVE,ARCHIVE,"The indexed initialized name did not lead to an independently corroborated earlier occupation.",
        "Seek the signed middle name, archival duty orders and earlier employer.",()),
    33:("Leon Shoob",1,U,ARCHIVE,ARCHIVE,"The unnumbered filing does not independently connect the uncommon name to prior employment.",
        "Locate a signed personnel history and a dated corroborating record.",()),
    34:("Henrietta R Shook",1,U,ARCHIVE,ARCHIVE,"No independent earlier workplace or institution is supported for the initialized name.",
        "Check signed prior work and appointment dates; do not import a namesake's record.",()),
    35:("Frank Shoonmaker",1,AMB,ID,ID,"The distinct Frank Schoonmaker filing in Box 687 and a named OSS career are plausible variant leads, not proof that the two jackets refer to one person.",
        "Compare both unnumbered personnel folders using signatures, titles and dated postings. Keep the printed spelling and separate profiles.",("other-index","schoonmaker-study")),
}


def verify(db,archive):
    raw=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(row)[:6] for row in raw]==[(PAGE,r,entry[0],"","","230/86/40/05") for r,entry in ROWS.items()]
    assert len(raw[21][10])==8 and len(raw[22][10])==6
    ids,diag=plan(db,PAGE,PAGE,True)
    selected={k:v["row"] for k,v in diag.items() if v["row"] in ROWS}
    assert set(selected.values())==CARDS.keys() | {11,15,26}
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if r==11 else "exact_eight_digit") for k,r in selected.items())
    seen={}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        r=selected.get((card.source_record_id,card.person_id))
        if r:
            assert r not in seen and card.alignment=="name_agrees"
            seen[r]=(card.entry_date_code,card.occupation_code,card.card_layout)
    assert seen==CARDS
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
    if r in CARDS and r!=22:
        d,_,layout=CARDS[r]
        day=historical_entry_date(d)
        verb="Enlisted Reserve Corps entry" if layout==RES else "Army intake"
        caveat=("The Reserve entry is not a documented active-duty start or personal OSS assignment." if layout==RES
                else "The card does not independently date the first OSS assignment.")
        sources=("army","tech","hoover") if r==27 else ("army","tech")
        output=[result("army","U.S. Army",verb+"; first posting not established","military_assignment","high",A,
                       "Dated Army card event",OPEN,f"The exact Army record dates {verb} to {day}.",
                       caveat+" No first unit or specific transfer is supplied.",sources,start=day)]
        if r==24:
            output.append(result(None,None,"Chauffeurs and drivers, bus, taxi, truck, and tractor","unknown","medium",A,
                "Civilian category at Army intake",OPEN,"The codebook gives the civilian group as chauffeurs and drivers.",
                "No specific vehicle work, firm, military specialty or personal OSS sequence is stated.",("army","code174")))
        return output
    if r==15:
        return [
            result("ecole","Ecole de Travail","Vocational student","student","medium",C,"Paris schooling is reported before departure; dates unverified",EARLY,
                   "The OSS Society memorial and the jewelry-trade account identify Maurice Shire's schooling at the École de Travail in Paris.",
                   "The student register is not yet identified. The present ORT relationship should not be substituted for the historical school.",
                   ("shire-mem","shire-trade"),("ecole-history",),location=("Paris",None,"France")),
            result(None,"Harry Winston","Jewelry work; title not established","employment","medium",C,
                   "Earlier work reported; start and end not established",OPEN,
                   "A jewelry trade profile reports that Maurice Shire worked for Harry Winston after leaving France.",
                   "The profile's birth year and wartime age are inconsistent. Treat the employer as reported, do not assign a year or assume the legal employing entity or an immediate OSS sequence.",
                   ("shire-trade",),("shire-mem","winston-history"),field="named"),
        ]
    if r==17:
        return [result("army","U.S. Army","Wartime Army service; initial assignment unknown","military_assignment","high",C,
                  "Wartime entry after college; individual date and first unit not stated",EARLY,
                  "The obituary reports Army entry during World War II, followed by assignment to the Office of Strategic Services.",
                  "This is a retrospective account of sequence and broad branch, not a dated direct transfer or specific predecessor unit.",("shirey",))]
    if r==20:
        return [
            result("rutgers","Rutgers University","Student; B.S. and M.A.","student","medium",A,
                   "Degrees reported; individual award dates not established here",EARLY,
                   "The Senate hearing biography reports bachelor's and master's degrees from Rutgers.",
                   "This is earlier education, separate from his 1934–38 instructional appointment. The OSS match is still probable.",
                   ("senate","bls"),("rutgers-econ",),location=("New Brunswick","New Jersey","United States")),
            result("columbia","Columbia University","Graduate study in economics","student","medium",A,"Graduate work in 1936–37",EARLY,
                   "The Senate hearing biography dates further graduate studies at Columbia to 1936 and 1937.",
                   "This does not establish a Columbia degree or employment; it may overlap his separately documented Rutgers appointment.",
                   ("senate","ford"),start="1936",end="1937",location=("New York","New York","United States")),
        ]
    return []


def sources(old):
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,PAGE,6,BOX),locator="Printed p. 425, rows 6–35; location 230/86/40/05"),
          dict(index_doc(idx,P,414,33,687),key=P+"other-index",locator="Printed p. 414, row 33; separate Box 687 filing"),
          dict(army,key=P+"army",locator="Box 706 comparisons; protected fields withheld"),
          dict(tech,key=P+"tech",locator="PDF images 44–46; date and Reserve/active distinction"),
          dict(code,key=P+"code174",stable_url=code["stable_url"]+"#page=174",locator="PDF image 174; civilian drivers group")]
    prior={v["key"]:v for b in old for v in b["sources"]}
    for key,original in (("shire-award","nara-oss-awards-b870"),("shire-mem","oss-society-shire-b870"),
                         ("bls","bls-shiskin-b870"),("ford","ford-shiskin-b870"),("shirey","washpost-shirey-b870"),
                         ("shiomos-roster","ossog-shiomos-b870"),("susan","washpost-susan-sholar-b871"),
                         ("csu","csu-sholine-b871"),("sae","sae-sholine-b871"),("hoover","hoover-sholar-b871")):
        item=dict(prior[original],key=P+key)
        if key=="shire-mem":
            item.update(stable_url=item["stable_url"]+"#page=73",locator="PDF image 73; obituary: training in Paris and wartime OSS identity")
        if key=="hoover":
            item.update(stable_url=item["stable_url"]+"#page=56",locator="PDF image 56, item LV; civilian A-2 Section post and Army intake")
        docs.append(item)
    for k,url,title,author,pub,date,locator,quality in (
        ("senate","https://www.govinfo.gov/content/pkg/CHRG-95shrg99122O/pdf/CHRG-95shrg99122O.pdf#page=23",
         "Nomination of Julius Shiskin: Hearing, October 6, 1977","U.S. Senate Committee on Human Resources","U.S. Government Publishing Office",
         "1977-10-06","PDF image 23; biographical statement: Rutgers and Columbia study and the three earlier appointments",A),
        ("nber","https://www.nber.org/system/files/chapters/c9924/c9924.pdf#page=8",
         "A Significance Test for Time Series and Other Ordered Observations","W. Allen Wallis and Geoffrey H. Moore","National Bureau of Economic Research",
         "1941-09","Image 8, printed p. xi; 1939–40 research context and acknowledgment of comments from Shiskin",B),
        ("rutgers-econ","https://econweb.rutgers.edu/sheflin/HISTORY%20OF%20THE%20RUTGERS%20NEW%20BRUNSWICK%20DEPARTMENT%20OF%20ECONOMICS.pdf#page=10",
         "History of the Rutgers New Brunswick Department of Economics",None,"Rutgers University Department of Economics",None,
         "PDF image 10; institutional chronology identifies Shiskin as a graduate and instructor",B),
        ("rg18","https://www.archives.gov/research/guide-fed-records/groups/018.html",
         "Records of the Army Air Forces","National Archives","National Archives",None,
         "RG 18; Air Staff context only, not the individual appointment record",A),
        ("shire-trade","https://www.jckonline.com/magazine-article/maurice-shire-honored-by-agta/",
         "Maurice Shire Honored by AGTA",None,"JCK","2003",
         "Biographical paragraphs: Paris school, reported Winston role and inconsistent age at departure",C),
        ("ecole-history","https://ortarchive.ort.org/fileadmin/d/history_books/d04a016.pdf#page=57",
         "80 Years of ORT",None,"ORT Archive",None,
         "PDF image 57; describes the addition of the existing Paris school to the ORT network in the 1950s",B),
        ("winston-history","https://www.harrywinston.com/en/the-house/mr-winston","The History of the House",
         "Harry Winston","Harry Winston",None,"Chronology: company established by the jeweler in 1932; not an employee roster",B),
        ("coi","https://www.archives.gov/research/guide-fed-records/groups/226.html",
         "Guide to Federal Records: Records of the Office of Strategic Services","National Archives","National Archives",None,
         "RG 226 §§226.1–226.2, institutional timeline including termination",A),
        ("schoonmaker-study","https://www.revistaaportes.com/index.php/aportes/article/download/905/485/2509#page=14",
         "El Servicio Vasco de Información y la Office of Strategic Services","David Mota Zurdo","Aportes",None,
         "PDF image 14; names the documented Frank Schoonmaker; not an independent match for the Box 706 jacket",C),
    ):
        docs.append(source(P+k,url,title,author,pub,date,locator,quality))
    return docs


def revise(b,old):
    def add(kind,key,**edits):
        item,=(x for bundle in old for x in bundle[kind] if x["key"]==key)
        b[kind].append(dict(item,**edits))
    def links(*sup,context=()):
        return [dict(source_key=P+k) for k in sup]+[dict(source_key=P+k,support_type="context_only") for k in context]
    add("affiliations","herbert-sholar-air-staff-b871",date_precision="Immediately before Army intake on July 2, 1943; civilian hire date not stated",
        research_notes="Item LV explicitly places the civilian A-2 Section role before Army entry and the 1944 wartime assessment identifies later OSS duty. "
                       "The signed order or effective date for that duty was not located. Applies only to the upper filing.")
    add("claims","identity-herbert-sholar-b871",identity_match_assessment=SHOLAR,match_notes=SHOLAR,
        sources=links("index","army","hoover",context=("rg18",)))
    add("claims","herbert-sholar-air-staff-claim-b871",identity_match_assessment=SHOLAR,match_notes=SHOLAR,
        temporal_assessment="Explicit sequence from the civilian post to July 2, 1943 Army intake, not a documented direct civilian-to-OSS transition.",
        sources=links("hoover","army",context=("rg18","index")))
    add("affiliations","shiskin-rutgers-b870",date_precision="1934–38 reported; separate education also documented",
        research_notes="Congress and the Bureau of Labor Statistics date instruction in economics and statistics to 1934–38. This is employment, distinct from earning degrees.")
    add("affiliations","shiskin-nber-b870",date_precision="1938–42; 1941 NBER work acknowledged contemporaneously",
        research_notes="Senate biography and BLS identify the paid staff role before the 1942 War Production Board appointment. "
                       "A 1941 NBER publication acknowledges his research comments, not authorship. The personal OSS sequence is unknown.")
    add("affiliations","shiskin-wpb-b870",date_precision="1942–45 as reported by BLS; entry year corroborated by Senate biography",
        research_notes="Official sources name the planning division post. The personnel-file date and relation of that role to OSS remain open.")
    add("claims","identity-julius-shiskin-b870",identity_match_assessment=SHISKIN,match_notes=SHISKIN,
        sources=links("index","senate","bls",context=("ford","nber","rutgers-econ")))
    add("claims","shiskin-rutgers-claim-b870",identity_match_assessment=SHISKIN,
        temporal_assessment="1934–38 named teaching appointment; no direct OSS sequence.",sources=links("senate","bls","rutgers-econ"))
    add("claims","shiskin-nber-claim-b870",identity_match_assessment=SHISKIN,
        temporal_assessment="Last documented civilian employment before the War Production Board, not a proved immediate OSS predecessor.",
        sources=links("senate","bls",context=("nber",)))
    add("claims","shiskin-wpb-claim-b870",identity_match_assessment=SHISKIN,
        temporal_assessment="The 1942 appointment and reported 1945 endpoint are independent of the filing; no OSS relation is established.",
        sources=links("senate","bls","ford"))
    add("affiliations","edwin-sholine-colorado-am-b871",pre_oss_temporal_basis=OPEN,
        research_notes="Contemporary student evidence and 1942–43 letterwinner record do not establish the schooling endpoint or active service. The exact September 1942 comparison is a Reserve entry.")
    add("claims","edwin-sholine-colorado-am-claim-b871",identity_match_assessment=SHOLINE,match_notes=SHOLINE,
        temporal_assessment="The August college affiliation and 1942–43 record are separate from Reserve entry; neither dates active duty or OSS.",
        sources=links("csu","sae",context=("army",)))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=[load_old(name) for name in (
        "evidence-page425-shimomura-shoemaker-review_batch-870_2026-10-17.json",
        "evidence-page425-shoemaker-showers-review_batch-871_2026-10-17.json")]
    orgs=[existing_org(db,k,oid) for k,oid in (
        (P+"army",ARMY_ID),(P+"rutgers","8bafe2ca-c6ed-5c2f-be6f-f3c88f92e7db"),
        (P+"columbia","87e3d52a-9ace-512a-9677-e966b7fbd5e5"),
        ("rutgers-b870","8bafe2ca-c6ed-5c2f-be6f-f3c88f92e7db"),
        ("nber-b870","1abbcabe-dcf5-51dd-85d3-82e44b0291e4"),
        ("wpb-b870","92be7d87-ebc8-5b56-b469-380867bdafe1"),
        ("air-staff-a2-b871","21fd336e-0c00-5e92-b63d-3ac083e5219c"),
        ("colorado-am-b871","85d5f4fd-691d-50b5-861a-38eda0b8d383"))]
    orgs.append(dict(key=P+"ecole",canonical_name="École de Travail (Paris)",historical_name="École de Travail",
                     organization_type="vocational school",sector="academia_and_research",city="Paris",country="France",
                     normalization_notes="Historical Paris school as named in the sources. It joined the ORT network after the war; do not backdate the later organization name."))
    cases={r:(name,BOX,prior,n,identity,status,None,why,f"Box {BOX}: {follow}",(*refs,"army"),roles(r))
           for r,(name,n,identity,prior,status,why,follow,refs) in ROWS.items()}
    out=assemble(db,started,completed,sources(old),orgs,cases,prefix=P,reviewer="Before OSS: Box 706 documentary review",page=PAGE,access_date=DATE)
    for r,u,a in zip(cases,out["person_updates"],out["research_attempts"],strict=True):
        name,_,identity,_,_,why,_,refs=ROWS[r]
        a.update(query_variant_type="box706_documentary_review",
                 query_text=f"{name}: printed row, eligible exact field, bounded name comparisons and earlier roles.",
                 rejection_reasons=why,candidate_sources_rejected=int(r in {11,22,26,28,35} or identity==U and r in LITERALS))
        if refs:
            a["query_text"]+=" Documentary checks: "+", ".join(refs)+"."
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
