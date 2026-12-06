"""Review Box 707's institutional roles, prior work, and dated Army cards."""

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
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, VER, load_old
from scripts.generate_batch1435_box699_closeout import PRE

BOX, DATE, P = 707, "2026-12-06", "b1443-box707-"
OUT = ROOT / f"research/evidence-box707-closeout_batch-1443_{DATE}.json"
CONF = "confirmed"
SHOOP=("The exact name appears both on Sullivan & Cromwell's New York letterhead and in NARA's OSS glossary. "
       "The scholarly account describes a later Paris practice and a distinct wartime role. The letter does not date the Paris appointment or separation.")
SHORE=("The 1935 byline identifies Henry Shore at RCA Communications, Inc., while the patent records name Radio Corporation of America as assignee. "
       "The wartime archival account independently connects an RCA radio specialist of the same name to OSS; it uses the grade major, "
       "rather than the index's lieutenant colonel. No personal appointment or promotion order has been inspected.")
SHPUR=("The uncommon exact name and Wilkes-Barre context agree in the 1939 newspaper and obituary, while the index and exact Army card identify "
       "the wartime person. The newspaper records a club office, not payroll. The obituary independently places his War Department civilian work before Army service.")
SHRADY=("The exact initialized name and June 1943 card agree with the institutional account of Frederick Charles Shrady. "
       "It documents pre-service training and full-time painting, not the contractual form of his civilian work. "
       "The later sculpting career is not used as a prewar occupation.")

ROWS={
    (425,36):("Elizabeth Shoop",1,U,ARCHIVE,ARCHIVE,"The unnumbered indexed name lacks a verified occupational record. Shared surname alone does not attach anyone else's practice.","Find the signed application, earlier work and an independent identity document.",()),
    (425,37):("Max Shoop",1,CONF,VER,VER,SHOOP,"Identify the Paris firm appointment, relocation and separation dates and verify whether the hospital board role preceded or overlapped OSS.",("glossary","sullivan","wieviorka")),
    (425,38):("Elsic Shoopman",1,H,ARCHIVE,TEMPORAL,"An exact Army match confirms the printed personal name and gives a July 1942 intake and broad transportation grouping. It names no employer.","Request the original duty and prior employment records; retain Elsic unless a documented variant is found.",()),
    (425,39):("George G Shor",1,U,ARCHIVE,ARCHIVE,"No independently matched earlier institution, occupation or official name variant.","Check the signed full name and personnel orders; do not correct Shor to Shore.",()),
    (425,40):("George Shorall",1,H,ARCHIVE,TEMPORAL,"The exact March 1943 Army match records the student category but does not name a school or date OSS service.","Find a period enrollment record and original orders; do not infer an employer from student status.",()),
    (425,41):("Henry Shore",1,H,PRE,PRE,SHORE,"Verify the signed employment and appointment records, exact scope of the subsidiary role, and wartime promotion sequence.",("ire","patent","hoover","cia")),
    (425,42):("Blaine Short",1,U,ARCHIVE,ID,"One literal Army lead is not an independently corroborated match to the unnumbered filing.","Check full name, signed prior work statement and matching wartime identifiers.",()),
    (425,43):("Charley Short",1,H,ARCHIVE,TEMPORAL,"An exact field links the April 1943 Army card. The mining group identifies no mine or employer.","Find the actual workplace and first active and OSS orders.",()),
    (425,44):("Dorothy Q Short",1,U,ARCHIVE,ARCHIVE,"No verified independent record connects the initialized name with a dated career before OSS.","Use the original signed name and hiring papers to distinguish candidates.",()),
    (425,45):("George J Shotzbarger",1,H,ARCHIVE,TEMPORAL,"The exact protected field and name identify the August 1942 card and civilian stock-clerk group, not an organization.","Find the prior workplace and transfer date; do not infer a retailer or warehouse.",()),
    (425,46):("Evelyn N Showers",1,U,ARCHIVE,ARCHIVE,"The name is not tied by independent evidence to a dated occupational or institutional record.","Check the signed middle name and prior employment form.",()),
    (426,1):("Myron Shpur",1,CONF,VER,VER,SHPUR,"Seek the civilian War Department appointment for office and title and locate the dated transition to OSS.",("shpur-obit","weekly")),
    (426,2):("Henry J Shrader",1,U,ARCHIVE,ID,"The eligible exact Army comparison missed. The result is not evidence of no work or wartime service.","Verify the original protected field and issuing authority and find the signed employment record.",()),
    (426,3):("Frederick C Shrady",1,CONF,VER,OCC,SHRADY,"Look for commissions, gallery or employer records, dates of training and a signed OSS routing order for the Camp Upton posting.",("mmwf","league")),
    (426,4):("Ernest H Shrenzel",1,U,ARCHIVE,ARCHIVE,"No independent record ties this printed spelling and initials to a prior occupation.","Compare the signed original spelling and dates; do not adopt a similarly spelled candidate without corroboration.",()),
    (426,5):("Robert F Shreves",1,H,ARCHIVE,TEMPORAL,"Exact comparison dates September 1942 Reserve entry and gives a student grouping, not active duty or a campus.","Seek actual enrollment, active reporting papers, and original OSS orders.",()),
    (426,6):("Charles E Shrewsbury",3,U,ARCHIVE,ID,"One literal Army result did not resolve the original filing without a second identifier.","Obtain signed middle name and distinguish earlier candidates with duty and workplace documents.",()),
    (426,7):("Kathleen Shrier",1,U,ARCHIVE,ARCHIVE,"No independently supported earlier workplace or institution for this uninitialized entry.","Review signature and civil employment history before applying namesake evidence.",()),
    (426,8):("Glenn K Shriver",1,U,ARCHIVE,ARCHIVE,"The indexed initialized name has no independently matched dated earlier occupation.","Find contemporary assignment and previous employment documents, not a similar surname.",()),
    (426,9):("Shirley Shropshire",1,U,ARCHIVE,ARCHIVE,"No corroborating dated work or school survives in the sources consulted for the exact indexed name.","Verify the signed full name and earlier work in the personnel folder.",()),
}
RANKS={(425,41):"LT COL",(426,1):"T/SGT",(426,5):"T/5"}
CARDS={
    (425,38):("170742","949",ENTRY,174,"Transportation occupations, not elsewhere classified","unknown"),
    (425,40):("080343","992",ENTRY,304,"Students (school not identified)","student"),
    (425,43):("070443","721",ENTRY,174,"Miners and mining-machine operators","unknown"),
    (425,45):("150842","138",ENTRY,171,"Stock clerks","unknown"),
    (426,1):("130842","137",ENTRY,171,"Stenographers and typists","unknown"),
    (426,3):("210643","044",ENTRY,171,"Commercial artists","unknown"),
    (426,5):("170942","992",RES,304,"Students (school not identified)","student"),
}
LITERALS={(425,38):1,(425,40):1,(425,41):1,(425,42):1,(425,43):1,(426,1):1,(426,3):1,(426,5):1,(426,6):1}


def verify(db,archive):
    raw=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(row)[:6] for row in raw]==[
        (g,r,item[0],RANKS.get((g,r),""),"","230/86/40/05") for (g,r),item in ROWS.items()]
    ids,diag=plan(db,425,426,True)
    selected={k:(v["page"],v["row"]) for k,v in diag.items() if (v["page"],v["row"]) in ROWS}
    assert set(selected.values())==CARDS.keys() | {(426,2)}
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]=="exact_eight_digit" for k in selected)
    seen={}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        pos=selected.get((card.source_record_id,card.person_id))
        if pos:
            assert pos not in seen and card.alignment=="name_agrees"
            seen[pos]=(card.entry_date_code,card.occupation_code,card.card_layout)
    assert seen=={pos:values[:3] for pos,values in CARDS.items()}
    counts={}
    for i in range(0,len(raw),12):
        probes={f"{g}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                for g,r,_,_,_,_,s,f,m,x,v in raw[i:i+12]}
        for key,hits in scan_name_leads_bounded(archive,probes).items():
            assert not hits.saturated
            if hits.leads:
                counts[tuple(map(int,key.split(":")))]=len(hits.leads)
    assert counts==LITERALS


def roles(pos):
    if pos not in CARDS:
        return []
    date,_,layout,page,label,kind=CARDS[pos]
    day=historical_entry_date(date)
    verb="Enlisted Reserve Corps entry" if layout==RES else "Army intake"
    context=("shpur-obit",) if pos==(426,1) else ("mmwf",) if pos==(426,3) else ()
    basis=EARLY if context else OPEN
    timing=("Reserve entry does not establish active reporting or an OSS assignment." if layout==RES else
            "A later account records his separate wartime OSS role; this card is not the effective OSS appointment."
            if context else "The dated card does not establish the individual's OSS sequence.")
    out=[
        result("army","U.S. Army",verb+"; first posting not established","military_assignment","high",A,
               "Dated event on official Army card",basis,f"The exact Army match dates {verb.lower()} to {day}.",
               timing,("army","tech",*context),start=day),
        result(None,None,label,kind,"medium",A,"Civilian grouping recorded at Army or Reserve entry",basis,
               f"The official manual translates the Army card's civilian grouping as {label}.",
               "The recorded group does not identify an employer, school, exact duties or military specialty.",("army",f"code{page}"),context),
    ]
    if pos==(426,1):
        out.append(result("club","Ukrainian Youth Club of Wilkes-Barre","Elected club president","professional_affiliation","high",C,
                   "Elected for 1939 at the December 29, 1938 annual meeting",EARLY,
                   "The contemporary weekly reports that Myron Shpur was elected to lead the Wilkes-Barre youth club for 1939.",
                   "The uncommon full name and city match the obituary. The source documents an elected position, not a salary or employer.",
                   ("weekly",),("shpur-obit",),start="1939",location=("Wilkes-Barre","Pennsylvania","United States")))
    if pos==(426,3):
        for org,name,role,location in (
            ("choate","The Choate School","School student",("Wallingford","Connecticut","United States")),
            ("asl","Art Students League of New York","Student of painting and drawing",("New York","New York","United States")),
            ("orleans","École des Beaux-Arts in Orleans","Student of painting and drawing",("Orléans",None,"France")),
            ("new-college","New College, Oxford University","Student of art history and architecture",("Oxford",None,"United Kingdom")),
            (None,"Yasushi Tanaka","Painting apprentice",("Paris",None,"France")),
        ):
            out.append(result(org,name,role,"student","high",B,"Earlier training described by the institutional biography; exact dates unknown",EARLY,
                       f"The institutional biography identifies Shrady's earlier training with {name}.",
                       "This describes education or mentorship. Payment, qualifications and precise enrollment dates are not established.",
                       ("mmwf",),("league",) if org=="asl" else (),location=location))
        out.append(result("camp","Camp Upton","Head, Fine Arts Department","military_assignment","medium",B,
                   "Appointed in July 1943; dated order not located",OPEN,
                   "The Monuments Men and Women Foundation dates the fine-arts appointment at Camp Upton to July 1943.",
                   "This was an Army posting, not civilian employment. The biography does not date the start of his short OSS assignment.",
                   ("mmwf",),("army",),start="1943-07",location=(None,"New York","United States")))
    return out


def docs(pg,p,old):
    idx,army,tech,code=official()
    lo,hi=(36,46) if pg==425 else (1,9)
    out=[dict(index_doc(idx,p,pg,lo,BOX),locator=f"Printed p. {pg}, rows {lo}–{hi}; location 230/86/40/05"),
         dict(army,key=p+"army",locator=f"Box 707, p. {pg}; exact comparisons with protected fields withheld"),
         dict(tech,key=p+"tech",locator="PDF images 44–46; date, civilian grouping and Reserve layout")]
    for page in sorted({v[3] for (g,_),v in CARDS.items() if g==pg}):
        out.append(dict(code,key=p+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",
                        locator=f"PDF image {page}; "+("amended student grouping" if page==304 else "civilian occupational grouping")))
    prior={s["key"]:s for b in old for s in b["sources"]}
    if pg==425:
        for k,v in (("glossary","nara-glossary-max-shoop-b871"),("wieviorka","wieviorka-max-shoop-b871"),
                    ("cia","cia-shore-b871"),("sullivan","fraser-max-shoop-b871")):
            item=dict(prior[v],key=p+k)
            if k=="sullivan":
                item.update(stable_url=item["stable_url"]+"#page=32",publication_record_date="1925-10-17",
                            locator="PDF image 32; original New York letterhead; Max Shoop listed in the firm")
            out.append(item)
        specs=(
            ("ire","https://www.worldradiohistory.com/Archive-IRE/30s/IRE-1935-12.pdf#page=39",
             "Photoradio Apparatus and Operating Technique Improvements","J. L. Callahan, J. N. Whitaker and Henry Shore",
             "Proceedings of the Institute of Radio Engineers","1935-12","Vol. 23, no. 12, printed p. 1441, image 39; author-affiliation line",B),
            ("patent","https://patentimages.storage.googleapis.com/5a/ae/a8/922ef24fbc3302/US2095717.pdf#page=2",
             "U.S. Patent 2,095,717: title and assignment record","United States Patent Office","United States Patent Office",
             "1937-10-12","Image 2; inventor and assignee names only, not a personnel record",A),
            ("hoover","https://digitalcollections.hoover.org/internal/media/dispatcher/266796/full#page=4",
             "Wartime OSS chronology: RCA staff references",None,"Hoover Institution Library & Archives",None,
             "Digital object 266796, PDF image 4; names Henry Shore with the grade major and RCA affiliation",A),
        )
    else:
        out.extend(dict(prior[k],key=p+new) for new,k in (
            ("shpur-obit","washpost-myron-shpur-b872"),("mmwf","mmwf-frederick-shrady-b872")))
        specs=(
            ("weekly","https://archive.ukrweekly.com/wp-content/uploads/The_Ukrainian_Weekly_1939-03.pdf#page=4",
             "Wilkes-Barre club officers","Julia Postupak","The Ukrainian Weekly","1939-01-21",
             "Vol. VII, no. 3, printed p. 4; election report and Myron Shpur named as president for 1939",C),
            ("league","https://library.si.edu/sites/default/files/pdf/generalpages/aslephemeraartistnames.pdf#page=98",
             "Art Students League of New York Ephemera: Artist Index","Smithsonian Libraries",
             "Smithsonian Libraries",None,"PDF image 98; artist file index, not a dated enrollment register",B),
        )
    out.extend(source(p+k,url,t,a,pub,date,loc,q) for k,url,t,a,pub,date,loc,q in specs)
    return out


def orgs(db,pg,p):
    out=[existing_org(db,p+"army",ARMY_ID)]
    if pg==425:
        out.extend(existing_org(db,k,oid) for k,oid in (
            ("rca-communications-b1443","5dff25ac-68a2-57f5-8913-bedd7524bbdb"),
            ("sullivan-cromwell-b871","db1ec179-5bfe-5bfc-a710-1f3cec66e7c4")))
        return out
    out.extend(existing_org(db,k,oid) for k,oid in (
        ("war-department-b872","68b6bdd1-e6c1-5a60-8752-8c7c6ef8f961"),(p+"asl","a83354ff-b39f-57cc-9f82-4ef2e0a53707")))
    for key,name,kind,sector,city,region,country,note in (
        ("club","Ukrainian Youth Club of Wilkes-Barre","community association","labor_nonprofit_and_religion",
         "Wilkes-Barre","Pennsylvania","United States","Local club named in a 1939 election notice. Do not equate it with another Ukrainian association."),
        ("choate","The Choate School","school","academia_and_research",
         "Wallingford","Connecticut","United States","Historical school name as used by the biography."),
        ("orleans","École des Beaux-Arts (Orléans)","art school","academia_and_research",
         "Orléans",None,"France","The institutional biography names Orléans, not the Paris school of the same name."),
        ("new-college","New College, Oxford","college","academia_and_research",
         "Oxford",None,"United Kingdom","Specific college named in the institutional source; not a generic employer."),
        ("camp","Camp Upton","Army installation","military",
         None,"New York","United States","Wartime installation named in the institutional biography; do not infer a later command."),
    ):
        out.append(dict(key=p+key,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
                        city=city,state_or_region=region,country=country,normalization_notes=note))
    return out


def revise(b,pg,p,old):
    def add(kind,key,**edits):
        item,=(x for bundle in old for x in bundle[kind] if x["key"]==key)
        b[kind].append(dict(item,**edits))
    def links(*ids,context=()):
        return [dict(source_key=p+k) for k in ids]+[dict(source_key=p+k,support_type="context_only") for k in context]
    if pg==425:
        add("affiliations","max-shoop-sullivan-cromwell-b871",end_date=None,city=None,country=None,
            pre_oss_temporal_basis=EARLY,date_precision="Named on New York letterhead October 17, 1925; later Paris practice reported",
            research_notes="The 1925 letterhead places Shoop at the firm. A later archival study also describes his law practice and leadership in the Paris context. "
                           "The exact dates of the branch title and firm departure are not established.")
        add("claims","identity-max-shoop-b871",identity_match_assessment=SHOOP,match_notes=SHOOP,
            sources=links("index","glossary","sullivan",context=("wieviorka",)))
        add("claims","max-shoop-sullivan-cromwell-claim-b871",identity_match_assessment=SHOOP,match_notes=SHOOP,
            evidence_paraphrase="Sullivan & Cromwell's original October 17, 1925 letterhead lists Max Shoop. Wieviorka identifies his later position in the Paris law-firm context.",
            temporal_assessment="Named firm before the war; later place and title reported. No exact firm-separation date or immediate transfer order.",
            sources=links("sullivan","wieviorka",context=("glossary",)))
        add("affiliations","henry-shore-rca-b871",organization_key="rca-communications-b1443",organization_name_as_found="RCA Communications, Inc.",
            role_title="Radio engineer; photoradio research",city="New York",state_or_region="New York",
            date_precision="Institutional byline in December 1935; term unknown",
            research_notes="The coauthored paper gives RCA Communications, Inc. as institutional affiliation. A separate patent lists the parent RCA as assignee. "
                           "Patent assignment alone is not an employment or payroll record. No immediate predecessor is asserted.")
        add("claims","identity-henry-shore-b871",identity_match_assessment=SHORE,match_notes=SHORE,
            temporal_assessment="Prewar technical role was dated; promotion and personal transfer dates remain unverified.",
            sources=links("index","ire","hoover",context=("patent","cia")))
        add("claims","henry-shore-rca-claim-b871",identity_match_assessment=SHORE,match_notes=SHORE,
            claim_text="In 1935, Henry Shore published radio research under the affiliation RCA Communications, Inc.",
            evidence_paraphrase="The 1935 paper names Henry Shore and RCA Communications, Inc. The official patent lists the distinct parent corporation as assignee.",
            temporal_assessment="Contemporary publication confirms earlier affiliation; no hire date, end date or immediate OSS transfer is established.",
            sources=links("ire","hoover",context=("patent","cia")))
        return
    add("affiliations","myron-shpur-war-department-b872",end_date=None,date_precision="Brief civilian work before Army service; August 1942 intake established",
        research_notes="The obituary sequences the brief civilian War Department appointment before Army and OSS service. "
                       "The intake card supplies a date anchor, not a civilian end date, exact duty title or office.")
    add("claims","identity-myron-shpur-b872",identity_match_assessment=SHPUR,match_notes=SHPUR,
        sources=links("index","army","shpur-obit",context=("weekly",)))
    add("claims","last-civilian-myron-shpur-b872",identity_match_assessment=SHPUR,
        temporal_assessment="Civilian work precedes the Army period; the card dates intake, not the employer's separation action.",
        sources=links("shpur-obit",context=("army","weekly")))
    add("affiliations","frederick-shrady-self-employed-b872",organization_key=None,organization_name_as_found=None,
        role_title="Full-time painter",occupation="painter",relationship_type="unknown",last_civilian_pre_service=False,
        date_precision="Art career before his June 1943 enlistment; employment form unverified",
        research_notes="The Foundation describes full-time painting before the Army. It does not establish an employer, a commission or contractual independence. "
                       "He later concentrated on sculpture; do not backdate that occupation.")
    add("claims","identity-frederick-shrady-b872",identity_match_assessment=SHRADY,match_notes=SHRADY,
        sources=links("index","army","mmwf",context=("league",)))
    add("claims","last-civilian-frederick-shrady-b872",claim_type="occupation",identity_match_assessment=SHRADY,match_notes=SHRADY,
        claim_text="Frederick C. Shrady was a full-time painter before his June 1943 Army enlistment.",
        evidence_paraphrase="The institutional biography places the beginning of his full-time painting career in Paris in 1931.",
        temporal_assessment="Painting predates Army entry. The sources do not establish an employer or contractual self-employment.",
        sources=links("mmwf",context=("army","league")))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=[load_old(s) for s in ("evidence-page425-shoemaker-showers-review_batch-871_2026-10-17.json",
                              "evidence-page426-shpur-shumate-review_batch-872_2026-10-17.json")]
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    out=dict(bundle_version=P+"v1",reviewer="Before OSS: Box 707 documentary review",**{k:[] for k in fields})
    for pg in (425,426):
        p=P+f"p{pg}-"
        variants={(426,3):["Frederick Charles Shrady"]}
        cases={r:(name,BOX,prior,n,identity,status,variants.get((g,r)),why,
                  f"Box {BOX}: {follow}",(*refs,"army"),roles((g,r)))
               for (g,r),(name,n,identity,prior,status,why,follow,refs) in ROWS.items() if g==pg}
        b=assemble(db,started,completed,docs(pg,p,old),orgs(db,pg,p),cases,prefix=p,
                   reviewer=out["reviewer"],page=pg,access_date=DATE)
        for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
            name,_,identity,_,_,why,_,refs=ROWS[(pg,r)]
            a.update(query_variant_type="box707_documentary_review",
                     query_text=f"{name}: printed filing, exact protected comparison when eligible, literal-name probe, earlier-role sources.",
                     rejection_reasons=why,candidate_sources_rejected=int((pg,r)==(426,2) or identity==U and (pg,r) in LITERALS))
            if refs:
                a["query_text"]+=" Documentary sources: "+", ".join(refs)+"."
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        revise(b,pg,p,old)
        for f in fields:
            out[f].extend(b[f])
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
