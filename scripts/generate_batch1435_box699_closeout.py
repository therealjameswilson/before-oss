"""Review Box 699, distinguishing firsthand work history from similarly named files."""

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
from scripts.generate_batch1433_box697_closeout import AMB, H, ID, OCC, U, load_old

BOX,PAGE,DATE,P=699,421,"2026-12-06","b1435-box699-p421-"
OUT=ROOT/f"research/evidence-box699-closeout_batch-1435_{DATE}.json"
DONE,PRE,CONFLICT="completed","documented_prewar_employer_found","conflicting"
SHAPIRO=("The exact initialized name and nonshared protected field tie the index to the Army card. The card's 1913 birth year "
         "and March 1941 intake agree independently with the Library of Congress chronology and the Guardian's specific entry month. "
         "Shapiro recalls his Baltimore draft, Medical Corps clerical appointment, two years at Johns Hopkins and prior library work. "
         "The Army card does not establish when he first worked with OSS.")
SHANNON=("The Army History Office independently links the exact initialized officer name, active-duty entry in 1940 and early 1944 OSS recruitment. "
         "The previous specialized history also identifies the officer as a lieutenant colonel in the wartime lineage. The padded Army field is a miss, "
         "not supporting identity evidence. The 1951 enlistee in the VA notice is a different man.")
JOHN_LOWER=("The second John B Sharp line is ungraded. Its exact eight-digit field points to a different given name and surname. "
            "Its Reserve date and name differ from the CPL line. No card evidence is transferred across the two dossiers.")

# Name, previous attempts, new identity/status, assessment, archival follow-up, consulted sources.
ROWS={
    15:("John J Shanahan",2,H,TEMPORAL,"The nonshared field and both initials agree with John J. Shanhan on the September 1942 Reserve card. This documented variation is not a correction to the OSS index.",
        "Verify the signed spelling, actual reporting and civilian workplace. Do not use Alice Shanahan's record.",()),
    16:("Robert J Shane",2,H,TEMPORAL,"The exact initialized name and nonshared field date Army entry in March 1943. The 999 value does not identify a civilian workplace.",
        "Obtain first posting, employment records and OSS reporting date.",()),
    17:("Murray Shanfeld",2,U,ARCHIVE,"No bounded Army literal or reliable wartime employer record connects to this unnumbered name.",
        "Check signed name, civilian occupation line and agency or branch before using variants.",()),
    18:("Julius L Shanker",2,H,OCC,"The nonshared field and L initial agree with the September 1943 card and civilian lawyers-and-judges group. No court, law firm or practice arrangement is established.",
        "Seek a dated bar or employer record keyed to the signed middle name. Do not attach this card to Julius A.",()),
    19:("Julius A Shanker",2,U,ARCHIVE,"The original A differs from Julius L. The unnumbered row has no signed evidence linking it to the adjacent record or an employer.",
        "Request the full middle name and civilian work statement; keep both files separate.",()),
    20:("Bascom M Shanks",4,U,ID,"The exact numeric comparison misses. Similar names and an unrelated employer in genealogy do not identify an OSS worker.",
        "Find original field, expanded middle name and agency or branch before attaching dated documents.",()),
    21:("Sam Shanley",2,U,ID,"The seven-digit field gives no hit after padding; stage and occupational leads lack a wartime identity bridge.",
        "Verify signed name, branch and identifying field rather than joining a similar surname or career.",()),
    22:("Jack T Shannon",2,H,DONE,SHANNON,
        "Obtain the initial commission and orders, precise previous Army unit, and early 1944 transfer date; seek earlier civilian work independently.",("arsof","shoulders","va-other")),
    23:("John A Shannon",2,H,OCC,"The nonshared field selects the January 1943 Army card among seven literal leads. Its waiters-and-waitresses group names no restaurant or other workplace.",
        "Find the actual establishment and reporting orders. Jack's officer career does not belong to this filing.",()),
    24:("Eli Shapiro",1,AMB,ID,"Two literal Army leads for a bare name, without a printed field or grade, do not identify this filing or its employer.",
        "Find full signed name, branch or first assignment and another independent wartime identifier.",()),
    25:("Herbert Shapiro",1,AMB,ID,"A padded-field miss and ten literal leads are insufficient to choose a person, employer or occupation.",
        "Verify the signed field and two independent identifiers before attaching any candidate record.",()),
    26:("I D Shapiro",1,U,ARCHIVE,"The visual entry is an I in the given-name column and D in the middle column. Neither expands to a particular first name or person.",
        "Recover the full signed name and wartime appointment from Box 699 before performing identity merges.",()),
    27:("Karl J Shapiro",1,H,PRE,SHAPIRO,
        "Request Pratt staff appointment and payroll dates, prewar Sears records and the first signed OSS appointment; preserve the disputed library-school credential.",("loc","heritage","paris","thesis","graduation","guardian")),
    28:("Marjorie F Shapiro",1,U,ARCHIVE,"An initialized civilian candidate without a dated OSS or employer link does not identify this unnumbered entry.",
        "Seek the signed full name, original hiring agency and earlier role; do not assume variants or a modern namesake.",()),
    29:("Nathan Shapiro",1,AMB,ID,"The exact numeric comparison misses; 34 literal Army leads cannot assign a single person or earlier employer.",
        "Recover the signed protected field and at least two corroborating wartime identifiers.",()),
    30:("Sidney Shapiro",1,AMB,ID,"Twenty-seven literal Army candidates cannot distinguish the unnumbered filing. No documented identity connects it to a published biography.",
        "Find a signed middle name, military assignment or recruiting agency and dated civilian record.",()),
    31:("Sol Shapiro",1,H,OCC,"The nonshared field selects the January 1941 intake among ten literal leads. The code identifies non-bank bookkeeping or cashier work, not a named workplace.",
        "Find the bookkeeping or cashier employer and first posting; do not assume a particular profession or a bank.",()),
    32:("Harold E Sharber",1,U,ID,"One literal Army lead is not an identity bridge to an unnumbered filing. The source does not identify which previous job belongs to this person.",
        "Check signed middle name and independent wartime documentation before attaching the literal candidate.",()),
    33:("Louis J Sharlip",1,U,ID,"The padded field misses and one literal candidate is not independently linked. An exact-name Pennsylvania civil index is later and does not establish an OSS appointment or profession.",
        "Verify the signed field and compare a dated independent employment or institutional record.",("sharlip-index",)),
    34:("George C Sharp",1,U,ID,"One initialized Army literal is not enough without a printed field or a branch and dated posting link.",
        "Find original middle name and confirm branch and work chronology; do not transfer the adjacent Sharp history.",()),
    35:("Irving J Sharp",1,H,OCC,"The initialized name and protected field link a June 1941 Army card. Its broad textile manufacturing category does not identify a mill or any particular product.",
        "Identify named textile employer, specific duties and dated military-to-OSS reporting.",()),
    36:("John B Sharp",1,H,TEMPORAL,"The upper CPL filing's nonshared field agrees with March 24, 1943 Reserve entry. It is distinct from the lower ungraded row and from an active-duty or OSS posting.",
        "Compare the upper row's signed field and original duty orders; do not inherit evidence from the other John B Sharp.",()),
    37:("John B Sharp",1,CONFLICT,ID,JOHN_LOWER,
        "Examine the lower signed jacket, card transcription and primary service orders; do not merge or reuse the upper row's history.",()),
    38:("John E Sharp",1,AMB,ID,"The exact numeric comparison misses. Fourteen literal leads do not identify the separate CPL line.",
        "Verify signed field and middle name, then locate a dated posting and independent civilian affiliation.",()),
    39:("Samuel L Sharp",1,U,ID,"This upper initialized line has an exact-field miss; its blank grade does not distinguish an earlier employer.",
        "Compare the signed field to each personnel file and do not adopt the lower line's role or identity.",()),
    40:("Samuel L Sharp",1,U,ARCHIVE,"The lower line lacks an eligible comparison field and has no independent bridge to the upper row. Matching names do not establish duplication.",
        "Check signed name and index cross-reference against both original jackets; establish civilian work independently.",()),
    41:("Tom C Sharp",1,H,TEMPORAL,"The exact field supports the Reserve card's documented Jr. variant. November 1942 Reserve entry is not first active duty or an OSS date.",
        "Find the dated civilian workplace and original military reporting order, not an occupation inferred from code 992.",()),
    42:("Walter R Sharp",1,U,ID,"One Army literal and an unnumbered initialized filing do not prove a military identity or former employer.",
        "Check signed middle name and obtain corroboration for the first posting and named employer.",()),
}
RANKS={22:"LT COL",36:"CPL",38:"CPL"}
CARDS={15:("210942","992",RES),16:("030343","999",ENTRY),18:("200943","022",ENTRY),
       23:("220143","227",ENTRY),27:("250341","137",ENTRY),31:("290141","101",ENTRY),35:("230641","819",ENTRY),
       36:("240343","992",RES),37:("200343","992",RES),41:("181142","992",RES)}
MISSES={20,21,22,25,29,33,38,39}
PADDED={21,22,25,33}
SPELLINGS={15:("SHANHAN","JOHN","J"),37:("BLETZ","FRED","R"),41:("SHARP","TOM","C","JR")}
LITERALS={15:7,16:1,18:1,22:1,23:7,24:2,25:10,27:1,29:34,30:27,31:10,32:1,33:1,34:1,35:1,36:5,37:5,38:14,42:1}
CODES={18:(171,"Lawyers and judges"),23:(172,"Waiters and waitresses, except private family"),
       27:(171,"Stenographers and typists"),31:(171,"Bookkeepers and cashiers, except bank cashiers"),
       35:(173,"Occupations in manufacture of textiles, not elsewhere classified")}
ARSOF="https://arsof-history.org/icons/shannon.html"
PARIS="https://www.theparisreview.org/interviews/2820/the-art-of-poetry-no-36-karl-shapiro"
THESIS="https://api.drum.lib.umd.edu/server/api/core/bitstreams/2fde1154-ad9f-4de4-9d45-e68cc324b740/content#page=24"


def verify(db,archive):
    raw=db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? AND source_page=? ORDER BY 1""",(BOX,PAGE)).fetchall()
    assert [tuple(x)[:5] for x in raw]==[(r,v[0],RANKS.get(r,""),"","230/86/40/04") for r,v in ROWS.items()]
    ids,diag=plan(db,PAGE,PAGE,True)
    selected={k:v["row"] for k,v in diag.items() if v["row"] in ROWS}
    assert set(selected.values())==set(CARDS)|MISSES
    assert all(not diag[k]["shared_identifier"] and
               diag[k]["comparison_basis"]==("seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit")
               for k,r in selected.items())
    seen={}
    for x in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        r=selected.get((x.source_record_id,x.person_id))
        if r:
            assert x.alignment==("name_conflict" if r in {15,37} else "name_agrees") and r not in seen
            if r in SPELLINGS:
                assert tuple(_tokens(x.army_name))==SPELLINGS[r]
            if r==27:
                assert x.birth_year_code=="13"
            seen[r]=(x.entry_date_code,x.occupation_code,x.card_layout)
    assert seen==CARDS
    counts={}
    for i in range(0,len(raw),12):
        probes={str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                for r,_,_,_,_,s,f,m,x,v in raw[i:i+12]}
        hits=scan_name_leads_bounded(archive,probes)
        assert not any(h.saturated for h in hits.values())
        counts.update({int(k):len(v.leads) for k,v in hits.items() if v.leads})
    assert counts==LITERALS


def roles(r):
    if r==37 or r not in CARDS:
        return []
    day=historical_entry_date(CARDS[r][0])
    basis=EARLY if day<"1942-06-13" else OPEN
    reserve=CARDS[r][2]==RES
    event="Enlisted Reserve Corps entry" if reserve else "Army intake"
    out=[result("army","U.S. Army",event+"; first posting not established","military_assignment","high",A,
                "Dated personnel-card event only",basis,f"The reviewed Army card dates {event} to {day}.",
                "Reserve entry is not active duty or OSS reporting." if reserve else "The intake date is not an OSS reporting date.",
                ("army","tech"),start=day)]
    if r in CODES:
        page,label=CODES[r]
        out.append(result(None,None,label,"unknown","medium",A,"Civilian classification recorded at intake",basis,
                          f"The verified Army code describes the occupational group {label}.",
                          "The code names no specific employer, payroll role or practice arrangement.",("army",f"code{page}")))
    if r==27:
        out.extend([
            result("pratt-library","Enoch Pratt Free Library","Library worker; exact title unknown","employment","high",C,
                   "Reported before March 1941 draft; employment dates and hours are not known",EARLY,
                   "Shapiro recalled working at a large library before he was drafted. Lee names the Enoch Pratt Free Library as his employer.",
                   "Sources independently document study at its library school. This employer claim does not arise from enrollment and does not establish the last civilian job.",
                   ("paris","thesis"),("heritage","army"),field="named",location=("Baltimore","Maryland","United States")),
            result("sears","Sears-Roebuck","Night worker; exact job title not stated","employment","medium",C,
                   "Reported during Johns Hopkins attendance, dated separately to 1937–1939",EARLY,
                   "The Guardian obituary reports a night job at Sears-Roebuck to fund his studies at Johns Hopkins.",
                   "Only one inspected source names this job. The dates derive from his enrollment dates, not a payroll record.",
                   ("guardian",),("loc",),field="named"),
            result("hopkins","Johns Hopkins University","University student","student","high",B,
                   "1937–1939 in the Library of Congress biographical chronology",EARLY,
                   "The Library of Congress dates his student affiliation to 1937–1939, and Shapiro recalled two years at Johns Hopkins.",
                   "The later Johns Hopkins faculty appointment is postwar; do not treat this attendance as employment.",
                   ("loc","paris"),start="1937",end="1939",location=("Baltimore","Maryland","United States")),
            result("medical","Medical Corps","Company headquarters clerk","military_assignment","high",C,
                   "After his March 1941 draft; date of first clerical assignment not stated",EARLY,
                   "Shapiro recalled assignment to the Medical Corps after the Baltimore draft and clerical work in company headquarters.",
                   "The interview dates the sequence before the United States entered the war; the initial transfer or any distinct OSS relationship remains unknown.",
                   ("paris",),("army","loc")),
            result("virginia","University of Virginia","University student","student","medium",C,
                   "Reported before a period of traveling sales; term and dates not stated in this source",EARLY,
                   "The Guardian obituary places an early period of study at the University of Virginia before the traveling sales work.",
                   "This single retrospective account supports qualified attendance, not a degree or precise date.",
                   ("guardian",),location=("Charlottesville","Virginia","United States")),
            result(None,None,"Traveling sales worker","employment","medium",C,
                   "Reported between University of Virginia and Johns Hopkins study; no precise dates",EARLY,
                   "The Guardian obituary describes about two years traveling to sell samples after his University of Virginia attendance.",
                   "The account names no firm or product. Do not attribute another person's oil business or infer payroll or self-employment.",
                   ("guardian",),field="unnamed"),
        ])
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=(load_old("evidence-page421-shaffer-shannon-review_batch-862_2026-10-17.json"),
         load_old("evidence-page421-shapiro-sharrar-review_batch-863_2026-10-17.json"))
    prior={x["key"]:x for doc in old for x in doc["sources"]}
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,PAGE,15,BOX),locator="Printed p. 421, rows 15–42; location 230/86/40/04"),
          dict(army,key=P+"army",locator="Box 699; exact, padded and bounded name comparisons; protected fields withheld"),
          dict(tech,key=P+"tech",locator="PDF images 44–46; intake dates, civilian field and birth-year coding")]
    for page in sorted({p for p,_ in CODES.values()}):
        docs.append(dict(code,key=P+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",
                         locator=f"PDF image {page}; "+", ".join(dict.fromkeys(t for p,t in CODES.values() if p==page))))
    for k,prev in {"loc":"loc-karl-shapiro-b863","heritage":"baltimore-karl-shapiro-b863","shoulders":"shoulders-shannon-b862"}.items():
        docs.append(dict(prior[prev],key=P+k))
    entries=(
        ("arsof",ARSOF,"Colonel Jack T. Shannon",None,"U.S. Army Special Operations History Office",None,
         "Biographical opening: active duty in 1940 and recruitment to OSS in early 1944",A),
        ("va-other","https://news.va.gov/32100/army-veteran-jack-shannon/","Army Veteran Jack Shannon",None,
         "U.S. Department of Veterans Affairs",None,"First service paragraph: a different Jack Shannon enlisted in 1951",A),
        ("paris",PARIS,"Karl Shapiro, The Art of Poetry No. 36","Robert Phillips, interviewer; Karl Shapiro",
         "The Paris Review","1986","Spring 1986; interview on being drafted, library work, university study and Medical Corps clerical service",C),
        ("thesis",THESIS,"Reimagining the Public Library as Public Space","Christopher Joon Pho Lee","University of Maryland Digital Repository",
         "2016","PDF image 24; names the Enoch Pratt Free Library as the young Karl Shapiro’s employer",C),
        ("graduation","https://api.drum.lib.umd.edu/server/api/core/bitstreams/3af9bdc3-5a9c-49b6-a5c3-6735794a531f/content#page=99",
         "The Sole Measure of Service: A Social History of Baltimore’s Public Libraries During World War II",
         "Gwenlyn Coddington","University of Maryland Digital Repository","2019",
         "PDF image 99, note 19; calls Shapiro a graduate, citing Kalisch p. 160; contrasts with his own account",C),
        ("guardian","https://www.theguardian.com/news/2000/may/18/guardianobituaries2","Karl Shapiro obituary","Christopher Hawtree",
         "The Guardian","2000-05-18","Early-life paragraphs: University of Virginia, traveling sales, Sears-Roebuck and March 1941 Army intake",C),
        ("sharlip-index","https://www.phmc.state.pa.us/bah/dam/rg/di/r11_090_DeathIndexes/Death_1965/D-65%20S.pdf#page=95",
         "Pennsylvania death index, 1965 (S)",None,"Pennsylvania Historical and Museum Commission","1965",
         "PDF image 95; exact-name civil candidate; no wartime appointment or employer named",A),
    )
    docs.extend(source(P+k,url,title,by,repo,date,loc,q) for k,url,title,by,repo,date,loc,q in entries)
    ids={P+"army":ARMY_ID,"us-army-b862":ARMY_ID,
         P+"hopkins":"eaf88b32-6153-57ab-8918-940e56a54628",P+"sears":"828d7e84-4e57-5d11-8402-bd07bb580340",
         P+"virginia":"f3baa7be-ba28-5bc2-b57d-0681447132d4",P+"medical":"684d8dc3-57fe-51f0-88a2-084514015c8f",
         "enoch-pratt-library-school-b863":"81bfa2cf-bf32-5e62-a00c-ba228a2e2284"}
    orgs=[existing_org(db,k,i) for k,i in ids.items()]
    orgs.append(dict(key=P+"pratt-library",canonical_name="Enoch Pratt Free Library",historical_name="Enoch Pratt Free Library",
                     organization_type="public library",sector="state_or_local_government",city="Baltimore",
                     state_or_region="Maryland",country="United States",
                     normalization_notes="The public library employer is distinct from the historical training school; training attendance is not merged into employment."))
    variants={15:["John J. Shanhan"],27:["Karl Jay Shapiro"],41:["Tom C. Sharp Jr."]}
    cases={r:(name,BOX,ARCHIVE,n,i,status,variants.get(r),why,f"Box {BOX}: {follow}",
              tuple(dict.fromkeys((*refs,"army"))),roles(r)) for r,(name,n,i,status,why,follow,refs) in ROWS.items()}
    out=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer="Before OSS: Box 699 documentary review",page=PAGE,access_date=DATE)
    for r,u,a in zip(cases,out["person_updates"],out["research_attempts"],strict=True):
        name,_,i,_,why,*_=ROWS[r]
        a.update(query_variant_type="box699_documentary_review",
                 query_text=f"{name}: printed index comparison, protected Army and bounded literal queries, and targeted official, occupational and institutional checks.",
                 rejection_reasons=why,candidate_sources_rejected=int(i in {U,AMB,CONFLICT} or r in {15,22,27}))
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority:
            u["archival_review_priority"]=priority
    revise(out,old)
    return out


def revise(out,old):
    def add(kind,name,**edits):
        value,=(x for b in old for x in b[kind] if x["key"]==name)
        out[kind].append(dict(value,**edits))
    def links(*keys,context=()):
        return [dict(source_key=P+k) for k in keys]+[dict(source_key=P+k,support_type="context_only") for k in context]
    add("affiliations","jack-shannon-army-b862",organization_name_as_found="U.S. Army",role_title="Army officer",
        start_date="1940",end_date="1944",date_precision="Entered active duty in 1940; recruited for OSS in early 1944. Unit and effective dates remain unknown.",
        identity_confidence=H,claim_confidence="high",source_quality=A,publication_status="published",
        research_notes="The Army History Office supports the branch-level immediately preceding affiliation. No exact unit or pre-service civilian employer is stated.")
    add("claims","identity-jack-shannon-b862",claim_text="The indexed Jack T. Shannon is a high-confidence match to the Army officer recruited into OSS in early 1944.",
        evidence_paraphrase="The Army biography names the officer, dates his Army entry and specifically identifies the 1944 recruitment.",
        identity_match_assessment=SHANNON,match_notes=SHANNON,source_quality=A,claim_confidence="high",publication_status="published",
        sources=links("index","arsof",context=("shoulders","va-other")))
    add("claims","jack-shannon-army-immediate-b862",claim_text="Jack T. Shannon was recruited into OSS in early 1944 while serving in the U.S. Army.",
        evidence_paraphrase="The Army biography dates entry to 1940, earlier Army training and early 1944 OSS recruitment.",
        identity_match_assessment=SHANNON,match_notes=SHANNON,source_quality=A,claim_confidence="high",publication_status="published",
        temporal_assessment="The Army was the branch-level predecessor; exact unit, orders and transition date are not documented.",
        sources=links("arsof","shoulders"))
    add("affiliations","karl-shapiro-enoch-pratt-b863",role_title="Library-school student",
        date_precision="Reported enrollment in 1939; the March 1941 draft interrupted study",
        research_notes="Attendance is documented. Shapiro says he missed the final examination after being drafted; a later study calls him a graduate. Do not assert a credential. The separate public-library employment is not inferred from schooling.")
    add("claims","karl-shapiro-student-b863",
        evidence_paraphrase="Baltimore Heritage identifies the library school. Shapiro recalled that the draft interrupted his final examination.",
        temporal_assessment="Study precedes the March 1941 draft. A later study calls him a graduate, but the credential is unverified and not asserted.",
        sources=links("paris","heritage",context=("army","graduation")))
    add("claims","identity-karl-shapiro-b863",identity_match_assessment=SHAPIRO,match_notes=SHAPIRO,
        sources=links("index","army","loc","paris",context=("guardian",)))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+key,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
