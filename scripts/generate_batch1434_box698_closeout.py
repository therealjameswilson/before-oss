"""Review all Box 698 filings with documentary and protected Army comparisons."""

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
from scripts.generate_batch1433_box697_closeout import AMB, H, ID, OCC, POSS, U, VER, load_old

BOX,DATE,P=698,"2026-12-06","b1434-box698-"
OUT=ROOT/f"research/evidence-box698-closeout_batch-1434_{DATE}.json"
CONF,PRE="confirmed","documented_prewar_employer_found"
SHAHEEN=("The exact initialized name, naval rank progression, and express OSS service agree across the printed row, "
         "the National Park Service history and the appointment papers preserved by the Ford Presidential Library. "
         "The papers name an earlier Illinois banking-department role and a pre-Pearl Harbor call-up. Neither source establishes his final civilian role or Navy-to-OSS transfer day.")
SHALLCROSS=("The name, lieutenant-colonel grade and Cavalry branch agree with the July 1945 OSS award. Retain the prior protected-field match from the clearer copy; "
            "a nearby scan or automatic transcription must not silently override it. The Army historical compilation reports 1944–45 field-army postings but does not date his OSS transfer.")
KURT=("The printed Shaffenberger name and master-sergeant grade match Kurt Schaffenberger’s interview about Army and OSS service. "
      "Ken Bald and Bob Boyajian independently recall Pratt, then Jack Binder’s studio around May 1941. Fawcett was a publisher for whom the studio produced comics, not a proven separate prewar employer.")
SHAMSEE=("The full name in a 1948 UN roster and in a scholarly footnote is consistent with the initialized OSS filing. "
         "The footnote cites an undated printed commendation attached to September 1939 material; it does not establish the candidate’s employment, school or link to this wartime personnel file.")

# Position -> indexed name, baseline attempt count, identity, disposition, assessment, follow-up, consulted sources.
ROWS={
    (420,40):("Dorothy Shackelton",5,AMB,ID,"The unnumbered and uninitialized name is not bridged to an independent wartime file. A different spelling does not fix the identity.",
        "Compare the signed surname and full given name to a dated wartime workplace or appointment.",()),
    (420,41):("Daniel Shacter",5,POSS,ID,"The Library of Congress roster gives the unusual name in a mission beginning November 1945. It is not evidence of work prior to the wartime OSS.",
        "Find a signed wartime role and match an independent date or assignment before accepting the postwar candidate.",("loc","loc-intro")),
    (420,42):("Hazel Shadix",5,AMB,ID,"Exact and variant leads do not bridge the unnumbered printed name to earlier work. Keep the observed surname until a signed record supplies a variant.",
        "Compare signed name and corroborated wartime hiring record, then check earlier employment.",()),
    (420,43):("Jack Shafer",5,H,TEMPORAL,"The nonshared exact field selects one June 1943 Army intake despite two literal candidates. The 992 value has no verified civilian label.",
        "Find original work statement, first posting and OSS order; retain S/SGT as printed.",()),
    (420,44):("William F Shafer",5,AMB,ID,"Two literal Army candidates cannot be separated by the blank protected field, and name alone cannot attach an employer.",
        "Obtain the signed middle name, branch and dated independent identifiers before selecting a candidate.",()),
    (420,45):("Kurt P Shaffenberger",5,H,VER,KURT,
        "Confirm Pratt attendance dates, studio payroll and the formal name of the Army art agency without moving Fawcett into the last-employer slot.",("kurt","pratt-oral")),
    (420,46):("Andrew W Shaffer",6,H,OCC,"The full initialized name and protected field date March 1941 Army intake and record carpenters. The classification gives no contractor or business.",
        "Find the actual shop or contracting employer and first posting.",()),
    (421,1):("Eugene Shaffer",3,AMB,ID,"A zero-padded seven-digit comparison misses and two literal candidates do not prove the 2ND LT’s identity or earlier work.",
        "Verify signed branch, commission and protected field against a commissioned-officer register.",()),
    (421,2):("Robert B Shaffer",2,AMB,ID,"Five literal Army candidates supply no Navy bridge to the printed LT CMD rank.",
        "Check the Navy commission and officer register first; require corroborating records before using the Army name band.",()),
    (421,3):("Theodore F Shaffer",2,H,OCC,"The protected field selects the December 1941 Army intake from two literal candidates. The code describes motor-vehicle mechanics and repairmen, not a garage employer.",
        "Find the named garage or motor works and dates of civilian work and first posting.",()),
    (421,4):("Paula Shaffran",2,U,ARCHIVE,"The printed form is confirmed but an earlier employer or wartime hiring record did not identify this unnumbered entry.",
        "Request signed name, original occupation and reporting date before considering variant spellings.",()),
    (421,5):("Janet D Shafroth",2,U,ARCHIVE,"The unnumbered initial and genealogy leads are not an independent OSS or dated employment bridge.",
        "Find the signed middle name and contemporaneous employer or agency record; do not infer a relative’s employer.",()),
    (421,6):("John M Shaheen",2,CONF,PRE,SHAHEEN,
        "Obtain dated Illinois Banking Department personnel action and the party appointment, Naval Reserve orders and first OSS reporting. Do not attach postwar refinery employment to the pre-OSS profile.",("ford","nps","obit")),
    (421,7):("Clara K Shaina",3,U,ID,"One literal Army lead lacks a matching indexed field or corroborated branch. Do not replace the exact printed surname with a variant.",
        "Request original signature, employer and service nature; compare the literal only after establishing independent identifiers.",()),
    (421,8):("Joseph S Shalett",2,U,ID,"The exact printed-field test misses. Similar surnames and initials are not independently linked to the wartime file.",
        "Confirm the signed field and branch before attributing civilian history.",()),
    (421,9):("Lawrence B Shallcross",2,CONF,TEMPORAL,SHALLCROSS,
        "Request transfer and reporting orders and the 1948 Ground General School notes quoted by the Army compilation; do not use an insurance line where Lawrence B. is another person.",("award","army-bios","senate")),
    (421,10):("Robert B Shallenberger",2,U,ID,"The printed T/4 and exact-field miss do not identify a military posting or civilian job. Do not move data from a Shaffer filing.",
        "Verify signed surname, Army field and first duty orders.",()),
    (421,11):("Donald D Shallow",2,U,ARCHIVE,"Neither a qualifying exact field nor a bounded literal lead connects this initialized name to pre-OSS work.",
        "Order signed personnel jacket and civilian work statement before pursuing less precise aliases.",()),
    (421,12):("George H Shambos",3,U,ID,"The exact comparison misses; variant spellings or Greek-context records cannot substitute for a dated identity bridge.",
        "Check the signature, original protected field and any documented nationality or unit.",()),
    (421,13):("Muddassir A Shamsee",2,POSS,ID,SHAMSEE,
        "Compare Quaid-i-Azam Papers file 96 and signed Box 698 papers; find the dated role independently. Do not backdate UN service.",("un","shamsee-study")),
    (421,14):("Alice Shanahan",2,U,ARCHIVE,"The genuine vacant rank and field supply no link to neighboring John J Shanahan or a same-name civilian.",
        "Obtain full signed name and dated OSS and civilian employment records.",()),
}
RANKS={(420,43):"S/SGT",(420,45):"M/SGT",(420,46):"SGT",(421,1):"2ND LT",(421,2):"LT CMD",
       (421,6):"LT CMD",(421,9):"LT COL",(421,10):"T/4"}
CARDS={(420,43):("280643","992",ENTRY),(420,46):("190341","525",ENTRY),(421,3):("161241","781",ENTRY)}
MISSES={(421,r) for r in (1,8,10,12)}
LITERALS={(420,43):2,(420,44):2,(420,46):1,(421,1):2,(421,2):5,(421,3):2,(421,7):1}
CODES={(420,46):(174,"Carpenters"),(421,3):(175,"Mechanics and repairmen, motor vehicle")}
FORD="https://www.fordlibrarymuseum.gov/sites/default/files/pdf_documents/library/document/0204/1513374.pdf#page=8"
AWARD="https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=80"
STUDY="https://www.cambridge.org/core/journals/modern-asian-studies/article/abs/jinnah-and-the-pakistan-demand/38775F354C51EFD61F1F50A3A29D5C85"


def verify(db,archive):
    raw=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(x)[:6] for x in raw]==[(p,r,v[0],RANKS.get((p,r),""),"","230/86/40/04") for (p,r),v in ROWS.items()]
    ids,diag=plan(db,420,421,True)
    narrowed={k:(v["page"],v["row"]) for k,v in diag.items() if (v["page"],v["row"]) in ROWS}
    assert set(narrowed.values())==set(CARDS)|MISSES
    assert all(not diag[k]["shared_identifier"] and
               diag[k]["comparison_basis"]==("seven_digit_zero_padded_lead" if p==(421,1) else "exact_eight_digit")
               for k,p in narrowed.items())
    seen={}
    for x in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        pos=narrowed.get((x.source_record_id,x.person_id))
        if pos:
            assert x.alignment=="name_agrees" and pos not in seen
            seen[pos]=(x.entry_date_code,x.occupation_code,x.card_layout)
    assert seen==CARDS
    counts={}
    for i in range(0,len(raw),12):
        probes={f"{p}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                for p,r,_,_,_,_,s,f,m,x,v in raw[i:i+12]}
        hits=scan_name_leads_bounded(archive,probes)
        assert not any(h.saturated for h in hits.values())
        counts.update({tuple(map(int,k.split(":"))):len(h.leads) for k,h in hits.items() if h.leads})
    assert counts==LITERALS


def roles(pos):
    if pos in CARDS:
        day=historical_entry_date(CARDS[pos][0])
        basis=EARLY if day<"1942-06-13" else OPEN
        out=[result("army","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
                    "Dated personnel-card event only",basis,f"The matching Army card dates intake to {day}.",
                    "The intake date is not an OSS reporting date.",("army","tech"),start=day)]
        if pos in CODES:
            p,label=CODES[pos]
            out.append(result(None,None,label,"unknown","medium",A,"Civilian classification at intake",basis,
                              f"The verified civilian code identifies the occupational group {label}.",
                              "No particular company, business or last civilian job is identified.",("army",f"code{p}")))
        return out
    if pos==(420,45):
        return [result("pratt","Pratt Institute","Art student","student","high",C,
                       "Classmate recalls fall 1938 entry; Binder employment followed in 1941",EARLY,
                       "Ken Bald recalls entering Pratt with Schaffenberger in fall 1938. His colleague Bob Boyajian also places Schaffenberger at Pratt before Binder Studio.",
                       "The interviews establish attendance. They do not establish an academic credential or paid appointment.",
                       ("pratt-oral","kurt"),start="1938",location=("Brooklyn","New York","United States"))]
    if pos==(421,6):
        return [
            result("banking","Banking Department, State of Illinois","Department head","employment","high",A,
                   "Listed before the pre-Pearl Harbor Naval Reserve call-up; appointment and separation dates unstated",EARLY,
                   "The appointment dossier’s biographical sheet identifies Shaheen as a departmental head in the State of Illinois Banking Department.",
                   "The sheet lists this civilian role before call-up but does not date it precisely or identify it as his last civilian job. It does not name a commercial bank.",
                   ("ford",),("nps",),field="named",location=(None,"Illinois","United States")),
            result("reserve","Naval Reserve","Ensign called to active duty","military_assignment","high",A,
                   "Called up before Pearl Harbor; exact date not supplied",EARLY,
                   "Shaheen’s biographical sheet says he was a Naval Reserve ensign called up before Pearl Harbor.",
                   "The paper distinguishes Naval Reserve entry from the subsequent OSS service. It does not establish the effective dates of either.",
                   ("ford",),("nps",),location=(None,None,"United States")),
            result("secnav","Navy Department (Office of the Secretary of the Navy)","Navy officer; specific duties not given","military_assignment","high",A,
                   "Described after the pre-Pearl Harbor call-up and before the OSS role; dates unstated",OPEN,
                   "The Ford Library document reports Navy Department service in the Secretary of the Navy’s office and subsequent OSS work.",
                   "The résumé sequences service broadly. The original posting and transfer orders are needed to establish immediacy or a press-office title.",
                   ("ford",),("nps",),location=(None,None,"United States")),
            result("illinois","University of Illinois","University student; Army ROTC participant","student","high",A,
                   "Early education, listed before civilian work and Naval Reserve call-up",EARLY,
                   "The biographical sheet records attendance at the University of Illinois and identifies Army ROTC.",
                   "ROTC and attendance are not civilian employment, Army active-duty orders, or proof of graduation.",
                   ("ford",),location=(None,"Illinois","United States")),
            result("uchicago","University of Chicago","University student","student","high",A,
                   "Early education; precise dates and school not supplied",EARLY,
                   "The biographical sheet lists the University of Chicago among the institutions Shaheen attended.",
                   "The list names the university and Navy and OSS schools; no University of Chicago degree or employment is claimed.",
                   ("ford",),location=("Chicago","Illinois","United States")),
        ]
    if pos==(421,9):
        return [result(org,name,title,"military_assignment","medium",C,precision,OPEN,
                       statement,"The historical compilation transcribes earlier Army notes. The OSS certificate identifies the officer, but does not establish the initial transfer date.",
                       ("army-bios",),("award",),start=start,end=end)
                for org,name,title,precision,statement,start,end in (
                    ("ninth","Ninth U.S. Army, G3 Section","Army operations staff officer","July 10 through October 20, 1944, as reported",
                     "The Army biographical compilation places Shallcross in the Ninth Army G3 Section from July 10 to October 20, 1944.","1944-07-10","1944-10-20"),
                    ("third","Third U.S. Army, G2 Section","Army intelligence staff officer","October 21, 1944 through June 13, 1945, as reported",
                     "The Army compilation places Shallcross in the Third Army G2 Section from October 21, 1944 through June 13, 1945.","1944-10-21","1945-06-13"))]
    return []


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old={420:load_old("evidence-page420-severance-shaffer-review_batch-861_2026-10-17.json"),
         421:load_old("evidence-page421-shaffer-shannon-review_batch-862_2026-10-17.json")}
    documents={s["key"]:s for b in old.values() for s in b["sources"]}
    refs={420:{"loc":"loc-shacter-b861","kurt":"graphicvisions-schaffenberger-b861"},
          421:{"nps":"nps-shaheen-b862","un":"un-shamsee-b862"}}
    bibli={420:[
      ("loc-intro","https://guides.loc.gov/european-mission/introduction","European Mission and Cooperative Acquisitions Project: introduction",None,
       "Library of Congress",None,"History of the European Mission; contextual only",B),
      ("pratt-oral","https://twomorrows.com/media/AlterEgo55Preview.pdf#page=11","Alter Ego 55: interviews with Ken Bald and Bob Boyajian",
       "Jim Amash; Ken Bald and Bob Boyajian","TwoMorrows Publishing","2005-12","PDF images 5 and 11–12; peers recall Pratt and entering Binder Studio around May 1941",C)],
      421:[
      ("ford",FORD,"U.S. Advisory Commission on Information reappointment papers: John M. Shaheen",None,
       "Gerald R. Ford Presidential Library",None,"Walker, William (1), document 1513374, PDF image 8, biographical sheet; protected fields withheld",A),
      ("award",AWARD,"OSS Mission to France: Award of Unit Certificate of Merit","Office of Strategic Services",
       "National Archives (JFK Assassination Records Collection)","1945-07-19","104-10165-10120, PDF image 80; name, branch and grade; protected fields withheld",A),
      ("army-bios","https://www.scribd.com/document/55434364/Whoswho-US-Intel","Who's Who in U.S. Army Military Intelligence: Shallcross entry",
       None,"Public transcript on Scribd; compiler not verified",None,
       "Alphabetical Shallcross entry quotes 1948 Intelligence Division, Ground General School notes; verify original notes on archival follow-up",C),
      ("senate","https://www.congress.gov/76/crecb/1940/12/09/GPO-CRECB-1940-pt12-v86-34.pdf#page=6","Congressional Record: Insurance company directors",
       "U.S. Senate","U.S. Government Publishing Office","1940-12-09","Printed p. 13858, Commonwealth Insurance Co.; Lawrence B. Elliman and Cecil F. Shallcross are separate names",A),
      ("obit","https://www.washingtonpost.com/archive/local/1985/11/03/obituaries/afd8131c-017a-4a74-a42d-93343610aa68/",
       "John M. Shaheen obituary",None,"The Washington Post","1985-11-03","Reports wartime Navy and OSS and later oil career; generic early oil reference has no dates or prewar firm",C),
      ("shamsee-study",STUDY,"Jinnah and the Pakistan Demand","R. J. Moore","Modern Asian Studies / Cambridge University Press",None,
       "Note 63, Quaid-i-Azam Papers file 96; undated printed commendation attached to a September 1939 address",C)]}
    idx,army,tech,code=official()
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    out=dict(bundle_version=P+"v1",reviewer="Before OSS: Box 698 documentary review",**{f:[] for f in fields})
    for page,bounds in ((420,(40,46)),(421,(1,14))):
        p=P+f"p{page}-"
        docs=[dict(index_doc(idx,p,page,bounds[0],BOX),locator=f"Printed p. {page}, rows {bounds[0]}–{bounds[1]}; location 230/86/40/04"),
              dict(army,key=p+"army",locator=f"Box 698, index p. {page}; protected fields withheld"),
              dict(tech,key=p+"tech",locator="PDF images 44–46; regular intake and civilian occupation fields")]
        docs.extend(dict(documents[key],key=p+alias) for alias,key in refs[page].items())
        for (pg,_),(img,label) in CODES.items():
            if pg==page:
                docs.append(dict(code,key=p+f"code{img}",stable_url=code["stable_url"]+f"#page={img}",
                                 locator=f"PDF image {img}; {label}"))
        docs.extend(source(p+k,url,title,by,repo,date,locator,q) for k,url,title,by,repo,date,locator,q in bibli[page])
        orgs=organizations(db,page,p)
        variants={(420,45):["Kurt Schaffenberger"],(421,13):["Muddassir Ali Shamsee"]}
        cases={r:(name,BOX,VER if (pg,r)==(420,45) else ARCHIVE,n,identity,status,variants.get((pg,r)),why,
                  f"Box {BOX}: {follow}",tuple(dict.fromkeys((*refs,"army"))),roles((pg,r)))
               for (pg,r),(name,n,identity,status,why,follow,refs) in ROWS.items() if pg==page}
        part=assemble(db,started,completed,docs,orgs,cases,prefix=p,reviewer=out["reviewer"],page=page,access_date=DATE)
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            name,_,identity,_,why,*_=ROWS[page,r]
            a.update(query_variant_type="box698_documentary_review",
                     query_text=f"{name}: checked visual filing, bounded Army name and protected-field comparisons, wartime identity and pre-service roles.",
                     rejection_reasons=why,candidate_sources_rejected=int(identity in {AMB,POSS,U} or (page,r) in {(421,6),(421,9)}))
            v,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if v:
                u["archival_review_priority"]=v
        revise(part,page,p,old[page])
        for f in fields:
            out[f].extend(part[f])
    return out


def organizations(db,page,p):
    if page==420:
        return [existing_org(db,k,i) for k,i in ((p+"army",ARMY_ID),(p+"pratt","83cfbbef-6eaf-5478-b131-ca5845eada73"),
                        ("binder-studio-canonical-b861","5731e99c-4a5b-5d0e-b347-7ace9a2e326b"))]
    existing={"army":ARMY_ID,"reserve":"1b90fcf6-604d-588b-8a30-7bb08c930c6f",
              "uchicago":"f2c878b0-ee44-573d-ab30-7e4282bc85e5","illinois":"43e2ed32-130f-5604-9973-b99d09d4c8be",
              "third":"33440506-e30b-518c-b37a-da05a9bae4cd"}
    orgs=[existing_org(db,p+k,oid) for k,oid in existing.items()]
    orgs.append(existing_org(db,"illinois-republican-party-b862","c2e31b72-5ca0-572c-ab67-004a72e6acee"))
    for k,name,kind,sector,region,note in (
        ("banking","Banking Department, State of Illinois","state department","state_or_local_government","Illinois",
         "Historical wording on the résumé. Not a commercial bank or a claim about a modern successor agency."),
        ("secnav","Office of the Secretary of the Navy","naval department office","military",None,
         "The résumé does not specify a suboffice or press title or give an effective date."),
        ("ninth","United States Ninth Army","field army","military",None,
         "Keep the field army separate from its staff section, shown in the as-found role."),
    ):
        orgs.append(dict(key=p+k,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
                         state_or_region=region,country="United States",normalization_notes=note))
    return orgs


def revise(part,page,p,old):
    def add(kind,name,**edits):
        record,=(x for x in old[kind] if x["key"]==name)
        part[kind].append(dict(record,**edits))
    def links(*keys,context=()):
        return [dict(source_key=p+k) for k in keys]+[dict(source_key=p+k,support_type="context_only") for k in context]
    if page==420:
        add("affiliations","kurt-schaffenberger-binder-b861",employer_name_status="named",
            date_precision="Colleagues recall joining the studio around May 1941. Schaffenberger places Army induction about a year after leaving Pratt.",
            research_notes=KURT)
        add("claims","kurt-schaffenberger-binder-last-civilian-b861",
            evidence_paraphrase="Schaffenberger recalls joining Binder before induction. Coworkers name the same studio and date the move from Pratt to about May 1941.",
            sources=links("kurt","pratt-oral"))
    else:
        add("claims","identity-john-shaheen-b862",identity_match_assessment=SHAHEEN,match_notes=SHAHEEN,
            sources=links("index","nps","ford",context=("obit",)))
        add("affiliations","john-shaheen-illinois-republican-b862",
            end_date=None,date_precision="Reported as a former role in the NPS account of a September 1943 OSS mission; no verified appointment or termination dates.",
            pre_oss_temporal_basis=OPEN,research_notes="The source names the state party publicity office, not a salary, exact dates or which organization handled payroll.")
        add("claims","john-shaheen-publicity-b862",
            temporal_assessment="The role predates his documented OSS mission. The source does not date the first OSS appointment, the party appointment or a legal employment relationship.",
            sources=links("nps",context=("ford","obit")))
        add("claims","identity-lawrence-shallcross-b862",identity_match_assessment=SHALLCROSS,match_notes=SHALLCROSS,
            sources=links("index","award",context=("army-bios",)))
        add("claims","identity-muddassir-shamsee-b862",identity_match_assessment=SHAMSEE,match_notes=SHAMSEE,
            sources=links("index","un",context=("shamsee-study",)))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+key,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
