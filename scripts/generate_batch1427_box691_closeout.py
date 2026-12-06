"""Box 691: preserve separate filings and distinguish intake, study and employment."""

import argparse
from collections import Counter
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

DATE, BOX, P = "2026-12-06", 691, "b1427-box691-"
OUT = ROOT / f"research/evidence-box691-closeout_batch-1427_{DATE}.json"
U, H, F, PR, X, AMB = "unresolved", "high_confidence", "confirmed", "probable", "conflicting", "ambiguous"
ID, OCC, CON, PRE = "needs_identity_review", "occupation_only_found", "conflicting_sources", "documented_prewar_employer_found"
HARRY = ("The Columbia classmate's first-person account identifies an economist named Harry Schwartz at OSS. "
         "The officer filing is a plausible candidate, but the interview supplies no crosswalk and the short indexed field "
         "does not qualify for exact Army comparison. The distinct T 5 filing has its own nonshared Army match.")
SANFORD = ("The 1941 acknowledgments, contemporary book credit and Schachter memorial corroborate the work of "
           "Sanford Schwarz with Shotwell, but none ties it to a particular P-6 jacket. The separately indexed "
           "Sanford Schwars in Box 690 has not been identified as the same person.")
SCLATER = ("The official awards record names British Major Arthur Sclater and his wartime affiliation. "
           "The original Herald obituary identifies the same officer and wartime role, and places wood-pulp work "
           "at the outbreak of war. Its earlier-work account does not name a firm.")

# Indexed name, grade, prior status/attempt count, revised identity/status, context keys,
# identity assessment, next action and corroborated name variants.
ROWS = {
    (416,31):("Harry Schwartz","2ND LT",ARCHIVE,2,PR,ID,("klarman",),HARRY,
        "Compare the signed commission and Columbia graduate record; do not attribute the technician card or a later newspaper job to this officer.",None),
    (416,32):("Harry Schwartz","T 5",ARCHIVE,2,H,TEMPORAL,(),
        "The nonshared exact field identifies the technician's August 1943 Army intake. The broad professional group neither identifies a profession nor links him to the Columbia economist.",
        "Find the intake work statement and first duty; compare the separate lieutenant jacket only through independent identifiers.",None),
    (416,33):("Irving S Schwartz","T 4",ARCHIVE,2,H,TEMPORAL,(),
        "The nonshared exact name and field tie this filing to February 1944 intake and the statistical clerks and compilers group.",
        "Check the original work statement for a named agency or company and verify first duty and OSS dates.",None),
    (416,34):("John Schwartz","PVT",ARCHIVE,2,H,TEMPORAL,("john-oss",),
        "The exact protected field selects a March 1943 Army record from eleven literal candidates. The official historical study independently names John Schwartz in OSS wartime service. The civilian category is miscellaneous manufacturing, not a particular product, firm, or trade.",
        "Find the original signed work statement and first assignment order; exclude the ten unbridged literal alternatives.",None),
    (416,35):("Joseph K Schwartz","S/SGT",ARCHIVE,2,H,TEMPORAL,(),
        "The exact initialized Army match dates July 1943 intake and records a combined category of secondary teachers and principals. It does not name a school or select one title.",
        "Check contemporary school staff directories once a dated locality or signed work statement confirms the institution.",None),
    (416,36):("Martin V Schwartz","",CON,2,X,CON,(),
        "The exact field returns a materially different printed surname. Raw damage or an index error is possible but not established. The returned occupation and reserve date are withheld.",
        "Compare the original card image and the signed OSS jacket before correcting the spelling or assigning a work history.",None),
    (416,37):("Myrtil Schwartz","",OCC,2,PR,OCC,("myrtil-fbi",),
        "The rare name fits the federal wartime manifest reference. It neither crosswalks the unranked index filing nor names an earlier employing institution.",
        "Find the signed employment or assignment record; use the federal manifest description only as identity context.",None),
    (416,38):("Stanley C Schwartz","PFC",ARCHIVE,2,H,TEMPORAL,(),
        "Two physical bulk records agree on the complete protected field, initialized name, February 1943 entry and the post-office-clerks group. They support one entry event, not two enlistments. A civilian category alone does not identify a specific post office.",
        "Find the signed first duty and earlier employment record; verify postal station or payroll agency independently.",None),
    (416,39):("Nathan Schwartzapfel","SGT",ARCHIVE,2,H,TEMPORAL,(),
        "The nonshared exact field and distinctive name link August 1942 reserve entry and the retail managers group. Neither an active duty date nor a shop is established.",
        "Find the named store and active-duty reporting order; preserve the printed surname.",None),
    (416,40):("Dorothy Schwarz","",ARCHIVE,2,U,ARCHIVE,(),
        "An unranked entry and same-name results do not identify a signed appointment or dated earlier work. A Schwartz spelling by itself is not a bridge.",
        "Identify a signed full name, initial or documented locality before examining workplace records.",None),
    (416,41):("Sanford Schwarz","P-6",ARCHIVE,2,PR,ID,("cambridge","sanford-other","carnegie-archive"),SANFORD,
        "Compare both P-6 jackets and the Carnegie Endowment personnel and correspondence files; verify any appointment, university degree date, and work after early 1941.",None),
    (416,42):("Anthon F Schweer","T-3",ARCHIVE,2,U,ARCHIVE,(),
        "The exact protected field and bounded literal search do not return a matching Army card. Anton is an unverified search spelling only.",
        "Inspect the signed first name, branch and complete field before accepting a variant or civilian occupation.",None),
    (416,43):("Bernard R Schweid","M SGT",ARCHIVE,2,F,OCC,(),
        "The exact initialized field supports March 1942 Army intake, before OSS was formed, and a retail managers category. The card does not name a store or date his first unit.",
        "Locate a signed named employer and duty order; withhold both immediate and last civilian designations.",None),
    (416,44):("Raymond G Schweiker","",ARCHIVE,2,H,TEMPORAL,(),
        "The nonshared field and initialized name tie this filing to November 1942 reserve intake. The category groups several metal-finishing trades and does not identify the trade or firm.",
        "Find the effective active duty date and employer or job title in a signed record.",None),
    (416,45):("Murray Schweitzer","CAF-4",ARCHIVE,2,U,ID,(),
        "A single literal Army lead does not tie its printed person to this civilian CAF-4 filing. No dated civil appointment confirms the proposed connection.",
        "Retrieve the signed civilian appointment with an independent identity identifier before assigning military or early employment history.",None),
    (416,46):("Ruth M Schwenn","CAF-5",ARCHIVE,2,U,ARCHIVE,(),
        "Name, initial and grade do not independently identify the appointing office or a dated employer.",
        "Locate the original application and civil-service appointment. Do not correct Schwenn to a more common surname.",None),
    (417,1):("Anna F Schwiebert","CAF-5",ARCHIVE,1,U,ARCHIVE,(),
        "The name and CAF-5 grade do not establish the signed appointment or supply a named earlier workplace.",
        "Read the civil-service appointment and initial work statement, preserving the indexed surname.",None),
    (417,2):("Jerry Sciales","PVT",ARCHIVE,1,U,ARCHIVE,(),
        "The exact protected field and bounded literal search do not identify an Army intake. A same-surname result does not establish a variant or earlier work.",
        "Compare the original field and signed first name with branch-specific records.",None),
    (417,3):("Alfred Sciarrotta","",OCC,1,PR,OCC,("sciarrotta",),
        "An institutional or company identifier connecting the indexed Alfred with the Naples engineering candidate remains missing. Later craft work cannot supply a pre-OSS employer.",
        "Check a signed earlier employment statement and the proposed Alfred/Alfredo variant; do not assign the later commercial activity to this period.",None),
    (417,4):("Edward A Scigliano","PFC",ARCHIVE,1,H,TEMPORAL,(),
        "The nonshared exact field selects one March 1943 card from two literal leads. Actors and actresses is a broad civilian category, not a specific production, union, or employer.",
        "Find a dated programme, cast list or signed application with an independent identifier and establish the earlier posting.",None),
    (417,5):("Phillip Scinto","PVT",ARCHIVE,1,H,TEMPORAL,(),
        "The nonshared exact field and surname agree with Philip Scinto on the March 1943 card; the one-letter given-name variant is kept alongside the printed Phillip. The occupation code is not securely interpretable.",
        "Find a signed spelling and dated job or duty without inferring an employer from the occupation field.",["Philip Scinto"]),
    (417,6):("Frank Sciortino","PVT",ARCHIVE,1,H,TEMPORAL,(),
        "The exact protected field and name support December 1942 intake. The three-character occupation field does not map securely to a printed code entry consulted.",
        "Find a named employer and first military posting in the signed jacket; do not interpolate a trade.",None),
    (417,7):("Arthur Sclater","MAJ",ARCHIVE,1,F,OCC,("sclater-oss","wood-pulp"),SCLATER,
        "Verify the named wood-pulp firm and earlier petroleum lead independently; establish the Royal Marines reporting date and nature of Allied association rather than assuming OSS employment.",["Arthur William Sclater"]),
    (417,8):("Kenneth Scoca","CAF-2",ARCHIVE,1,U,ID,(),
        "One literal name lead lacks an independent connection to the civilian CAF-2 record. The grade does not identify a specific job.",
        "Find the signed appointment and named prior work. Hold the military name lead separately.",None),
    (417,9):("Richard G Scoffone","PVT",ARCHIVE,1,H,TEMPORAL,(),
        "The exact protected field and initials support November 1942 intake. The occupation field is not securely decoded; nearby beverage codes have different prefixes.",
        "Find the signed job history and dated first military posting. Do not infer a beverage employer.",None),
    (417,10):("Carleton F Scofield","P-7",PRE,1,F,PRE,("buffalo","yale"),
        "The initialized name and SUNY's account of Buffalo psychology and OSS service corroborate this civilian filing. Yale's departmental list gives a psychology Ph.D. in 1928. It is educational evidence, not a Yale job.",
        "Find the original Buffalo appointment and leave papers, and the dated OSS appointment; the 1947 chair title cannot alone be moved back before the war.",None),
    (417,11):("Charles Scofield","",ARCHIVE,1,AMB,ID,(),
        "One literal Army card without a shared protected field does not disambiguate this unranked name. No common-name candidate is selected.",
        "Retrieve the signed initial or full name, locality and earliest wartime affiliation before assigning a workplace.",None),
}
CARDS = {
    (416,32):("name_agrees","260843","039",ENTRY),
    (416,33):("name_agrees","290244","136",ENTRY),
    (416,34):("name_agrees","120343","513",ENTRY),
    (416,35):("name_agrees","270743","031",ENTRY),
    (416,36):("name_conflict","280942","497",RES),
    (416,38):("name_agrees","280243","127",ENTRY),
    (416,39):("name_agrees","010842","072",RES),
    (416,43):("name_agrees","250342","072",ENTRY),
    (416,44):("name_agrees","171142","677",RES),
    (417,4):("name_agrees","120343","002",ENTRY),
    (417,5):("name_conflict","100343","700",ENTRY),
    (417,6):("name_agrees","091242","040",ENTRY),
    (417,9):("name_agrees","131142","503",ENTRY),
}
VARIANT = (417,5)
REPEATED = (416,38)
MISSES = {(416,42),(417,2)}
LITERAL = {(416,r):n for r,n in {33:1,34:11,35:1,38:3,39:1,41:1,43:1,44:1,45:1}.items()} | {
    (417,r):n for r,n in {4:2,6:1,8:1,9:1,11:1}.items()}
SATURATED = {(416,31),(416,32)}
CODES = {
    (416,32):(171,"Professional occupations, not elsewhere classified"),
    (416,33):(171,"Statistical clerks and compilers"),
    (416,34):(174,"Occupations in the manufacture of miscellaneous products, not elsewhere classified"),
    (416,35):(171,"Teachers (secondary school) and principals"),
    (416,38):(171,"Post office clerks"),
    (416,39):(171,"Retail managers"),
    (416,43):(171,"Retail managers"),
    (416,44):(174,"Filers, grinders, buffers, and polishers (metal)"),
    (417,4):(170,"Actors and actresses"),
}


def verify(db, archive):
    printed = db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),
        coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert printed == [(*pos,*entry[:2],"","230/86/40/03") for pos,entry in ROWS.items()]
    for positions in ((31,32),(21,41)):
        rows=db.execute("""SELECT l.person_id,r.serial_number_normalized,r.box_number FROM source_records r
            JOIN person_source_links l USING(source_record_id) WHERE r.source_page=416
            AND r.source_row_number IN (?,?) ORDER BY r.source_row_number""",positions).fetchall()
        assert len({person for person,_,_ in rows}) == 2
        if positions==(31,32):
            assert len({field for _,field,_ in rows if field})==2
        else:
            assert [box for _,_,box in rows]==[690,691]
    ids,indexed=plan(db,416,417,True)
    selected={k:(v["page"],v["row"]) for k,v in indexed.items() if (v["page"],v["row"]) in ROWS}
    assert set(selected.values())==set(CARDS)|MISSES
    assert all(not indexed[k]["shared_identifier"] and indexed[k]["comparison_basis"]=="exact_eight_digit"
               for k in selected)
    hits=Counter()
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        pos=selected.get((card.source_record_id,card.person_id))
        if pos:
            assert (card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)==CARDS[pos]
            hits[pos]+=1
            if pos==VARIANT:
                assert tuple(_tokens(card.army_name))==("SCINTO","PHILIP")
    assert hits==Counter({pos:2 if pos==REPEATED else 1 for pos in CARDS})
    raw=db.execute("""SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial,suffix,
        coalesce(serial_number_normalized,'') FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    probes={}
    for offset in (0,14):
        probes.update(scan_name_leads_bounded(archive,{f"{p}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
             for p,r,s,f,m,x,v in raw[offset:offset+14]}))
    pos=lambda key: tuple(map(int,key.split(":")))
    assert {pos(k) for k,v in probes.items() if v.saturated}==SATURATED
    assert {pos(k):len(v.leads) for k,v in probes.items() if v.leads and not v.saturated}==LITERAL


def bibliography(page,p):
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,p,page,min(r for x,r in ROWS if x==page),BOX),
               locator=f"Printed p. {page}, rows {'31–46' if page==416 else '1–11'}; Box 691 at 230/86/40/03"),
          dict(army,key=p+"army",locator="Box 691 exact-field and bounded literal comparisons; protected fields withheld"),
          dict(tech,key=p+"tech",locator="PDF images 44–46; regular and reserve layouts and civilian occupation field")]
    for pg in sorted({pg for pos,(pg,_) in CODES.items() if pos[0]==page}):
        labels=", ".join(dict.fromkeys(label for pos,(n,label) in CODES.items() if pos[0]==page and n==pg))
        docs.append(dict(code,key=p+f"code{pg}",stable_url=code["stable_url"]+f"#page={pg}",locator=f"PDF image {pg}: {labels}"))
    filename=("evidence-page416-schwartz-schwenn-review_batch-853_2026-10-16.json" if page==416 else
              "evidence-page417-schwiebert-scott-review_batch-854_2026-10-16.json")
    previous={d["key"]:d for d in json.loads((ROOT/"research"/filename).read_text(encoding="utf-8"))["sources"]}
    references=(
        (("john-oss","nmi-houseboat-b853"),("cambridge","cambridge-sanford-schwarz-b853"),("myrtil-fbi","fbi-myrtil-schwartz-b853"))
        if page==416 else (("sclater-oss","nara-sclater-b854"),("buffalo","buffalo-tech-scofield-b854"),
                          ("yale","yale-scofield-b854"),("sciarrotta","provincetown-sciarrotta-b854"))
    )
    for k,item in references:
        doc=dict(previous[item],key=p+k)
        if k=="yale":
            doc["publication_record_date"]=None  # 1928 is the degree year, not the web publication date.
        if k=="sclater-oss":
            doc["stable_url"]+="#page=154"
        docs.append(doc)
    if page==416:
        docs.extend([
            dict(index_doc(idx,p,416,21,690),key=p+"sanford-other",locator="Printed p. 416 row 21; Sanford Schwars, P-6, separately filed"),
            source(p+"klarman","https://www.nlm.nih.gov/hmd/nichsr/klarman.html",
                "History of Health Services Research Project: Interview with Herbert Klarman",
                "Herbert Klarman; interviewed by Edward Berkowitz","U.S. National Library of Medicine",None,
                "Early Army recollections, paragraphs on the OSS office visit and the Columbia classmate Harry Schwartz",B),
            dict(source(p+"sanford-book","https://dokumen.pub/research-in-international-economics-by-federal-agencies-9780231889650.html",
                "Research in International Economics by Federal Agencies","Sanford Schwarz","Columbia University Press","1941",
                "Printed pp. vii and ix–x; Eugene Staley foreword and Schwarz's January 1941 acknowledgments",B),
                archival_identifier="DOI 10.7312/schw92626; digitally reprinted ISBN 9780231889650"),
            source(p+"sanford-review","https://doi.org/10.1086/ahr/46.3.640",
                "Review of The Cost of the World War to Germany and to Austria-Hungary","Kenuon E. Poole",
                "The American Historical Review","1941-04","Volume 46, issue 3, pp. 640–642; bibliographic credit for 1940 volumes",C),
            source(p+"carnegie-archive","https://library.columbia.edu/libraries/rbml/collecting/philanthropy/carnegie.html",
                "Carnegie Collections",None,"Columbia University Libraries",None,
                "Carnegie Endowment for International Peace records, RBML; repository pointer only",B),
        ])
    else:
        docs.append(source(p+"wood-pulp","https://www.heraldscotland.com/news/11956251.arthur-sclater/",
            "Arthur Sclater",None,"The Herald","2002-07-19",
            "Obituary paragraph on reserved wood-pulp work at the outbreak of war and entry to the Royal Marines",C))
    return docs


def orgs(db,page,p):
    ids={"army":ARMY_ID}
    if page==416:
        ids.update(columbia="f0e20e74-1141-5640-a54e-9696c066d401",
                   carnegie="59763070-c988-5869-860f-d311f5e65355")
    else:
        ids.update(yale="918dedde-f9d1-5db1-8304-5c218a06b9b5")
    return [existing_org(db,p+k,i) for k,i in ids.items()]


def roles(pos):
    if pos==(416,31):
        return [result("columbia","Columbia","Undergraduate (candidate identity)","student","medium",B,
            "Undergraduate together before the wartime meeting; degree year not established here",EARLY,
            "Herbert Klarman remembered Harry Schwartz as a fellow Columbia undergraduate when he encountered him at OSS.",
            "This records the candidate's education; it does not link him to the printed lieutenant with a second identifier or document a paid Columbia role.",
            ("klarman",),location=("New York","New York","United States"))]
    if pos==(416,41):
        return [result("carnegie","Carnegie Endowment for International Peace","Associate editor, historical supplementary volumes (candidate identity)",
            "professional_affiliation","medium",B,"Credited in 1940 and attested in acknowledgments dated January 1941",EARLY,
            "Schwarz credits over two years of association with James T. Shotwell at the Endowment in January 1941. A contemporary review records the 1940 associate-editor credit.",
            "The two dated documents support scholarly work with the Endowment. They do not establish payroll dates, the final civilian job, or which P-6 jacket is his.",
            ("sanford-book","sanford-review"),("cambridge",),location=("New York","New York","United States"))]
    if pos==(417,7):
        return [result(None,None,"Wood-pulp agent","employment","high",C,
            "Working in the trade at the outbreak of war in 1939; hiring and departure dates unknown",EARLY,
            "The Herald identifies Sclater as a wood-pulp agent at the outbreak of war, an occupation temporarily reserved from active service.",
            "The obituary names no employer and does not give the exact service reporting date. The official awards record corroborates the wartime officer; no oil-company or final employer claim is made.",
            ("wood-pulp",),("sclater-oss",),field="unnamed",location=(None,None,"United Kingdom"))]
    if pos==(417,10):
        return [result("yale","Yale University","Psychology doctoral student","student","high",B,
            "Psychology doctorate awarded in 1928; enrollment start unknown",EARLY,
            "Yale's Department of Psychology lists Carleton F. Scofield among its 1928 doctoral graduates.",
            "The Buffalo account corroborates the name and profession; the Yale record does not establish paid teaching or research work.",
            ("yale",),("buffalo",),end="1928",location=("New Haven","Connecticut","United States"))]
    if pos not in CARDS or CARDS[pos][0]!="name_agrees" and pos!=VARIANT:
        return []
    _,raw_date,_,layout=CARDS[pos]
    day=historical_entry_date(raw_date)
    basis=EARLY if day<"1942-06-13" else OPEN
    is_reserve=layout==RES
    entry="Enlisted Reserve Corps entry" if is_reserve else "Army intake"
    warning=("Reserve intake does not establish the beginning of active duty, a military posting, or the first OSS date." if is_reserve else
             "Intake by itself is not an assignment order, commission or first OSS date.")
    if pos==REPEATED:
        warning+=" Two physical lines agree on this event; it is not counted twice."
    items=[result("army","U.S. Army",entry+"; first posting not established","military_assignment","high",A,
        "Recorded Army entry date only",basis,f"The matched Army record dates {entry} to {day}.",
        warning,("army","tech"),start=day)]
    if pos in CODES:
        pg,label=CODES[pos]
        items.append(result(None,None,label,"unknown","medium",A,"Civilian category recorded at Army intake",basis,
            f"The matched Army card records the civilian occupation category: {label}.",
            "The group does not name an employer, select exact duties, or establish the last civilian job.",
            ("army",f"code{pg}")))
    return items


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    out=dict(bundle_version=P+"v1",reviewer="Before OSS: Box 691 documentary review",
             sources=[],organizations=[],affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for page in (416,417):
        p=P+f"p{page}-"
        cases={r:(n,BOX,old,count,i,status,alias,match,f"Box {BOX}: {step}",("army",*refs),roles((pg,r)))
               for (pg,r),(n,_,old,count,i,status,refs,match,step,alias) in ROWS.items() if pg==page}
        docs=bibliography(page,p)
        part=assemble(db,started,completed,docs,orgs(db,page,p),cases,prefix=p,reviewer=out["reviewer"],
                      page=page,access_date=DATE)
        for item in part["sources"]:
            if item["key"].removeprefix(p) in {"cambridge","john-oss","myrtil-fbi","sclater-oss","sciarrotta"}:
                item["access_date"]="2026-10-16"
        for row,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            n,_,_,_,identity,_,_,assessment,_,_=ROWS[(page,row)]
            a.update(query_variant_type="box691_documentary_review",
                query_text=f"{n}: printed filing, bounded literal and protected Army checks, and indexed earlier work/chronology evidence.",
                rejection_reasons=assessment,
                candidate_sources_rejected=int(identity in {U,PR,X,AMB} or LITERAL.get((page,row),0)>1))
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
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
