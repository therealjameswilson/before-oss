"""Review Box 697, and consolidate the two public Columbia attendance entries."""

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

BOX, PAGE, DATE, P = 697, 420, "2026-12-06", "b1433-box697-p420-"
OUT = ROOT / f"research/evidence-box697-closeout_batch-1433_{DATE}.json"
H,POSS,U,AMB="high_confidence","probable","unresolved","ambiguous"
ID,VER,OCC="needs_identity_review","verified_employer_found","occupation_only_found"
SEROT=("The indexed lieutenant-colonel rank and French Air note agree with the independent French Air Force dossier "
       "and Paillole’s aviation chronology. The separately catalogued infantry lieutenant-colonel of similar name is not this candidate. "
       "Neither the French file index nor the account dates his original OSS relationship.")
SERVAAS=("The exact initialized name and naval officer context agree between the printed Ensign entry, the institutional "
         "memorial and the obituary. Both accounts put Shortridge teaching before recruitment. Earlier Indiana University "
         "Extension Division work was reported separately; Purdue graduate study was concurrent, not DuPont employment.")
SEYD=("The uncommon name and bylines, German National Library authority, and 1937 Bremen transcription identify a "
      "consistent author candidate. The indexed middle initial lacks a documented match and no direct OSS appointment has "
      "been found. A byline, publisher credit and later library role are not evidence of a publisher’s payroll.")
NO_EMPLOYER="The recorded occupation is not a named employer or an immediate pre-OSS position."

# Index spelling, resulting identity and disposition, assessment, archival follow-up, reviewed context.
ROWS={
    11:("Edison C Serna",H,TEMPORAL,"The full initialized name and nonshared protected field date Reserve entry in December 1942. Code 992 supplies no verified civilian occupation label.",
        "Find a signed civilian work statement and the first active-duty and OSS appointments.",()),
    12:("Andre Serot",H,TEMPORAL,SEROT,
        "Request French SHD dossier AI 1 P 31510 4 and the signed OSS cross-reference in Box 697; establish whether this was liaison, assignment or another relationship.",("serot","shd","infantry-namesake")),
    13:("Michael Serotko",U,ARCHIVE,"The unnumbered printed name and variant checks do not identify a corresponding candidate. The nearby Sérot filing does not supply nationality or service clues.",
        "Check the signature, original nationality and pre-OSS occupation statement.",()),
    14:("John J Sersen",H,TEMPORAL,"Exact protected-field agreement dates March 1943 Army intake; the later OSS roster helps corroborate service. The 999 field does not identify a job.",
        "Find the work-history line, first posting and actual OSS reporting order.",("sersen",)),
    15:("Donald P Serton",POSS,ID,"One initialized Army literal lacks a printed field, signed identity or corroborating posting. Do not transfer the card’s chronology to this jacket.",
        "Verify middle name and identify original assignments before considering the literal candidate.",()),
    16:("Beurt R SerVaas",H,VER,SERVAAS,
        "Compare IU Extension staff records and school board appointment dates, then document exact termination and first OSS reporting.",("atsu","obituary","congress","iu")),
    17:("Jean A Servais",U,ARCHIVE,"The printed rank is blank. The similar entertainment and military names do not independently connect to this OSS filing.",
        "Request signed names, nationality, first assignment and dated civilian occupation.",()),
    18:("Harry M Servis",H,OCC,"The protected match dates May 1942 Army intake and preserves the residual inspectors group; it does not identify a workplace.",
        "Find a named inspection employer or signed trade in the jacket.",()),
    19:("Raymond P Sessions",H,OCC,"The exact field dates July 1942 Army intake. The general farm hands classification names no farm or proprietor.",
        "Find the actual farm employer and first posting; verify Army-to-OSS timing.",()),
    20:("Robert D Sethian",U,ID,"The exact printed numeric comparison misses. A visible initial and similar surnames are not grounds to alter the field.",
        "Check the signed original field and branch before adopting any variant.",()),
    21:("Frank Settipani",U,ID,"The exact protected-field test misses and no independent posting bridges the printed name.",
        "Recover the full initialized name, first appointment and the civilian employment statement.",()),
    22:("Joseph J Setton",U,ARCHIVE,"The unnumbered entry gives no occupational clue; exact and variant names do not establish a named employer.",
        "Compare the signed spelling, first assignment and previous work before considering variants.",()),
    23:("Paul D Sevcik",U,ID,"The protected comparison is a miss. No reasonably similar name is a substitute for a signed comparison identifier.",
        "Verify signed field and middle name before adapting search aliases.",()),
    24:("Francis D Severance",H,ARCHIVE,"The exact field agrees only with a February 1946 intake. Its civilian code is not retroactive proof of pre-OSS work.",
        "Request original wartime service and work statement; retain the 1946 card as identity context only.",()),
    25:("Dante Severi",U,ID,"The printed T/5 and exact-field miss are reproducible. Other same-name references do not link to this rank and protected field.",
        "Compare original service field and first Army posting before attaching any civilian record.",()),
    26:("William K Severin",H,OCC,"The matching field is a July 1942 Reserve entry, not active duty. Code 902 is the residual automobile manufacturing group, not a named manufacturer.",
        "Find shop and employer in the civilian statement; compare orders for active duty and OSS.",()),
    27:("Glen H Severt",H,OCC,"The printed name and field agree with November 1942 Army intake and a general farm hands group.",
        "Identify the actual farm or employer, first posting and OSS date.",()),
    28:("Marjorie M Severyns",H,TEMPORAL,"The University of Washington institutional biography confirms the same OSS person and earlier UW and Fletcher study. It mentions Board of Economic Warfare work during the war without sequencing it before OSS.",
        "Seek Fletcher enrollment and appointment records plus the original OSS and Board of Economic Warfare personnel actions. Do not treat exchange study as employment.",("uw-severyns",)),
    29:("Joe H Sevier",H,OCC,"The exact field identifies a May 1943 intake that also records Jr. The electricians category names no employer.",
        "Find signed suffix, employer and posting rather than choosing a business from the trade alone.",()),
    30:("Lewis V Sevier",H,OCC,"A nonshared protected field dates February 1942 Army intake. The salespersons category does not identify merchandise, firm or employment dates.",
        "Find a signed firm and dated sales work statement before attributing any employer.",()),
    31:("Oscar C Sewall",U,ARCHIVE,"The six-character printed field is outside this comparison lane. No prefix has been restored and no earlier role has an independent identity bridge.",
        "Verify branch, original reference and pre-OSS work history in the signed papers.",()),
    32:("Andrew Sexton",U,ARCHIVE,"No rank or serial distinguishes the unnumbered entry; exact names and branch guesses are insufficient.",
        "Locate signed full name, agency or branch and earlier occupation.",()),
    33:("Richard H L Sexton",U,ARCHIVE,"The visual index has both H and L. The short field does not qualify as an Army match, and a single initial is not an equivalent identity.",
        "Recover both expanded middle names, branch and employer from signed papers.",()),
    34:("Felizia M Seyd",POSS,OCC,SEYD,
        "Request the signed OSS application and middle name; check contracts only if the file identifies a publisher or work arrangement.",("passenger","dnb","time","nypl")),
    35:("Dale Seymour",AMB,ID,"The unnumbered printed form and multiple candidates do not distinguish an earlier employer or military posting.",
        "Recover full name and independently sourced appointment dates; keep other Seymour filings separate.",()),
    36:("Elizabeth A Seymour",POSS,ARCHIVE,"A board register names an Elizabeth A. Seymour in the wartime civilian context. It does not give a pre-OSS employer. The repository limits consultation of the report to its reading room.",
        "Request Goodfellow papers, board report register entry 497 and interview XXVI, and compare the signed OSS appointment with Box 697.",("hoover-register",)),
    37:("George A Seymour",AMB,ID,"The exact protected comparison misses. Three literal Army candidates are not a bridge to this filing; none can assign a prior occupation.",
        "Request signed field, branch and at least two corroborating identifiers before using a same-name card.",()),
    38:("Pete S Sfikas",H,OCC,"The indexed name, sergeant grade and protected card support the same person. The January 1942 intake records a chauffeur and driver group, not an employer.",
        "Find the actual operator or employer and military posting; do not treat the group as a company or Army driver's assignment.",()),
    39:("Victor E Sgarlata",U,ID,"One initialized Army literal and unsourced family references do not link a pre-OSS employer to the jacket.",
        "Find signed identifiers and original chronological work statement; disregard unsourced family references.",()),
}
RANKS={12:"LT COL",16:"Ensign",25:"T/5",26:"PFC",38:"SGT"}
CARDS={
    11:("121242","992",RES),14:("260343","999",ENTRY),18:("070542","776",ENTRY),
    19:("230742","316",ENTRY),24:("270246","010",ENTRY),26:("250742","902",RES),
    27:("231142","316",ENTRY),29:("200543","497",ENTRY),30:("120242","175",ENTRY),38:("090142","736",ENTRY),
}
LITERALS={n:1 for n in (11,14,15,18,19,24,26,27,30,38,39)}|{37:3}
MISSES={20,21,23,25,37}
CODES={
    18:(175,"Inspectors, not elsewhere classified"),19:(172,"Farm hands, general farms"),
    26:(174,"Occupations in manufacture of automobiles, not elsewhere classified"),27:(172,"Farm hands, general farms"),
    29:(174,"Electricians"),30:(171,"Salespersons"),38:(174,"Chauffeurs and drivers, bus, taxi, truck, and tractor"),
}
SHD="https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2020-11/SHDAI_Dossiers-Carriere-militaires_Air_1856_1920_0.pdf#page=644"
PASSENGER=("https://www.public-juling.de/passagierlisten/listen.php?ArchivIdent=AIII15-02.02.1937_N"
           "&ID=673088&abreisehafen=Bremen&ankunftshafen=New+York&lang=de&pass=Fischer")


def verify(db,archive):
    raw=db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE source_page=? AND box_number=? ORDER BY 1""",(PAGE,BOX)).fetchall()
    assert [tuple(x)[:5] for x in raw]==[(r,v[0],RANKS.get(r,""),"FR. AIR" if r==12 else "",
                                          "230/86/40/04") for r,v in ROWS.items()]
    ids,diagnostic=plan(db,PAGE,PAGE,True)
    selected={k:v["row"] for k,v in diagnostic.items() if v["row"] in ROWS}
    assert set(selected.values())==set(CARDS)|MISSES
    assert all(not diagnostic[k]["shared_identifier"] and diagnostic[k]["comparison_basis"]=="exact_eight_digit" for k in selected)
    observed={}
    for x in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        r=selected.get((x.source_record_id,x.person_id))
        if r:
            assert r not in observed and x.alignment=="name_agrees"
            if r==29:
                assert tuple(_tokens(x.army_name))==("SEVIER","JOE","H","JR")
            observed[r]=(x.entry_date_code,x.occupation_code,x.card_layout)
    assert observed==CARDS
    literals={}
    for i in range(0,len(raw),12):
        probes={str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                for r,_,_,_,_,s,f,m,x,v in raw[i:i+12]}
        hits=scan_name_leads_bounded(archive,probes)
        assert not any(h.saturated for h in hits.values())
        literals.update({int(k):len(v.leads) for k,v in hits.items() if v.leads})
    assert literals==LITERALS


def roles(r):
    if r==12:
        return [
            result(None,"French Army infantry","Infantry soldier","military_assignment","high",B,
                   "Volunteered in 1915; training followed in 1916",EARLY,
                   "Paillole dates Sérot’s enlistment in the infantry to 1915.",
                   "The French Air Force dossier corroborates the identity, not the initial infantry regiment.",
                   ("serot",),("shd",),start="1915",location=(None,None,"France")),
            result("saint-cyr","Saint-Cyr","Officer cadet","military_assignment","high",B,
                   "Officer training in 1916; aviation transfer the next year",EARLY,
                   "Paillole recounts that Sérot became an officer cadet at Saint-Cyr in 1916.",
                   "Military training, not civilian university employment or a confirmed date of commission.",
                   ("serot",),("shd",),start="1916",location=(None,None,"France")),
            result("aviation","French military aviation","Assigned to aviation","military_assignment","high",B,
                   "Transferred to aviation in 1917; unit and dates thereafter not established",EARLY,
                   "Paillole places Sérot’s move into French military aviation one year after his 1916 training.",
                   "No immediate OSS predecessor is asserted. This was military aviation in 1917, not an appointment to an independent Air Force.",
                   ("serot",),("shd",),start="1917",location=(None,None,"France")),
            result(None,"French military counterintelligence in Algiers","Military counterintelligence officer","military_assignment","high",B,
                   "Placed in Algiers in January 1943; relation to original OSS filing not dated",OPEN,
                   "Paillole’s account places Sérot in French military counterintelligence work at Algiers in January 1943.",
                   "A French posting, not a U.S. OSS assignment or demonstrated immediate predecessor.",
                   ("serot",),("shd",),start="1943-01",location=("Algiers",None,"Algeria")),
        ]
    if r==16:
        return [
            result("iu-extension","Indianapolis IU Extension Division","Janitorial worker","employment","medium",C,
                   "After 1937 high school graduation and before returning to Indiana University in 1939",EARLY,
                   "The Indianapolis Star obituary recounts that SerVaas held a janitorial job at Indiana University’s Indianapolis Extension Division while taking science classes.",
                   "The earlier job is reported retrospectively, not supported by a payroll record. The Extension Division is kept distinct from the Bloomington campus.",
                   ("obituary",),("iu","atsu"),field="named",location=("Indianapolis","Indiana","United States")),
            result("mexico","University of Mexico","Student of Spanish","student","medium",C,
                   "Before returning to Indiana in 1939; term dates not stated",EARLY,
                   "The obituary reports study at the University of Mexico before SerVaas returned to Indiana in 1939.",
                   "No degree or paid appointment is identified. Historical name follows the source.",
                   ("obituary",),("atsu",),location=("Mexico City",None,"Mexico")),
            result("iu","Indiana University","Bachelor’s student; 1941 graduate","student","high",B,
                   "Bachelor’s degree recorded in 1941; obituary gives May",EARLY,
                   "Indiana University’s alumni publication lists a 1941 bachelor’s degree and the obituary gives the May graduation.",
                   "The degree is distinct from the earlier work at the Indianapolis Extension Division.",
                   ("iu","obituary"),("atsu",),end="1941",location=(None,"Indiana","United States")),
            result("purdue","Purdue University","Graduate chemistry student","student","high",B,
                   "During Shortridge teaching after May 1941 and before OSS recruitment",EARLY,
                   "Both published accounts place Purdue graduate study during the school-teaching period that preceded OSS recruitment.",
                   "The reported DuPont scholarship is not a DuPont job. No Purdue degree or paid Purdue appointment is asserted.",
                   ("atsu","obituary"),location=(None,"Indiana","United States")),
        ]
    if r not in CARDS or r==24:
        return []
    day=historical_entry_date(CARDS[r][0])
    basis=EARLY if day<"1942-06-13" else OPEN
    reserve=CARDS[r][2]==RES
    event="Enlisted Reserve Corps entry" if reserve else "Army intake"
    timing="Reserve entry is not active duty or an OSS reporting date." if reserve else "The card does not date the first posting or OSS assignment."
    out=[result("army","U.S. Army",event+"; first posting not established","military_assignment","high",A,
                "Dated personnel-card event only",basis,f"The matching personnel card dates {event} to {day}.",
                timing,("army","tech"),("sersen",) if r==14 else (),start=day)]
    if r in CODES:
        page,group=CODES[r]
        out.append(result(None,None,group,"unknown","medium",A,"Civilian classification recorded at intake",basis,
                          f"The Army card records the civilian occupational group {group}.",NO_EMPLOYER,("army",f"code{page}")))
    return out


def load_old(name):
    return json.loads((ROOT/"research"/name).read_text(encoding="utf-8"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    box_old=load_old("evidence-page420-sereda-sevcik-review_batch-860_2026-10-16.json")
    seyd_old=load_old("evidence-page420-severance-shaffer-review_batch-861_2026-10-17.json")
    earlier=load_old("evidence-page419-selvig-serao-review_batch-859_2026-10-16.json")
    recent=load_old("evidence-box695-closeout_batch-1431_2026-12-06.json")
    bundles=(box_old,seyd_old,earlier,recent)
    prior={i["key"]:i for b in bundles for i in b["sources"]}
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,PAGE,11,BOX),locator="Printed p. 420, rows 11–39; location 230/86/40/04"),
          dict(army,key=P+"army",locator="Box 697 exact-field and name-band comparisons; protected fields withheld"),
          dict(tech,key=P+"tech",locator="PDF images 44–46; regular and Reserve layouts and civilian occupation field")]
    for page in sorted({i for i,_ in CODES.values()}):
        docs.append(dict(code,key=P+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",
            locator=f"PDF image {page}; "+", ".join(dict.fromkeys(group for i,group in CODES.values() if i==page))))
    refs={"serot":"aassdn-serot-b860","atsu":"atsu-servaas-b860","congress":"govinfo-servaas-b860","sersen":"ossog-sersen-b860",
          "dnb":"dnb-seyd-b861","time":"time-seyd-b861","uw-severyns":"uw-severyns-b861","smithsonian":"smithsonian-selz-b859",
          "moma":"b1431-box695-p419-moma-early","chicago":"b1431-box695-p419-uchicago"}
    docs.extend(dict(prior[k],key=P+alias) for alias,k in refs.items())
    entries=[
        ("shd",SHD,"Dossiers de carrière des militaires de l’armée de l’Air, 1856–1920",None,
         "Service historique de la Défense",None,"PDF image 644, dossier AI 1 P 31510 4: André Sérot, colonel",A),
        ("infantry-namesake","https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2020-01/SHDGR_REP_8YE_O-Z.pdf#page=289",
         "Dossiers militaires: André Laurent Frédéric Sérot",None,"Service historique de la Défense",None,
         "PDF image 289, GR 8 YE 63066; infantry; distinct name; comparison only",A),
        ("obituary","https://www.legacy.com/us/obituaries/indystar/name/beurt-servaas-obituary?id=19942310","Beurt R. SerVaas obituary",
         None,"The Indianapolis Star (via Legacy)","2014-02","Early-life paragraphs: Indianapolis Extension Division job, Mexico studies, 1941 graduation, Purdue and Shortridge",C),
        ("iu","https://institutionalmemory.iu.edu/aimrest/api/core/bitstreams/70c02f24-d8b2-4036-ab07-1ac50bba41f5/content#page=3",
         "Indiana University Alumni Notebook",None,"Indiana University",None,"PDF image 3; notes list Beurt R. SerVaas, bachelor’s degree 1941",B),
        ("passenger",PASSENGER,"Bremen passenger list transcription: New York sailing, 2 February 1937",None,
         "Bremen State Archive and Die Maus, Bremen Society for Family Research","1937-02-02","AIII15-02.02.1937_N, sheet 3, entry 35; transcription, not original image",C),
        ("nypl","https://archives.nypl.org/the/22650","Edwin Justus Mayer papers",None,"New York Public Library",None,
         "Correspondence series: Felizia Seyd noted as a novelist",B),
        ("hoover-register","https://digitalcollections.hoover.org/objects/73269/board-of-officers-report",
         "Board of officers report","OSS Board of Officers","Hoover Institution Library & Archives","1944",
         "Goodfellow papers: register entry 497; cross-reference to interview XXVI, printed p. 14. Full item onsite.",A),
    ]
    docs.extend(source(P+k,url,title,by,repo,dated,loc,q) for k,url,title,by,repo,dated,loc,q in entries)
    existing={"army":ARMY_ID,"purdue":"8040e35f-6c27-5b7d-90ac-c15718c3ebfb","iu":"ecd82ddd-7273-5a66-bce2-f0adbc172dd5",
              "aviation":"d7ee7a95-e024-5be2-9aaa-6481d2cc2a88"}
    orgs=[existing_org(db,P+k,i) for k,i in existing.items()]
    orgs.append(existing_org(db,"shortridge-high-b860","b4aaddd6-42e4-5008-baa8-e777aa4c4763"))
    orgs.extend(existing_org(db,k,"87e3d52a-9ace-512a-9677-e966b7fbd5e5")
                for k in ("columbia-canonical-b859","b1431-box695-p419-columbia"))
    for k,name,kind,sector,city,region,country,note in (
        ("saint-cyr","École spéciale militaire de Saint-Cyr","military training school","military",None,None,"France",
         "Historical French Army officer training. The source calls the school Saint-Cyr."),
        ("iu-extension","Indiana University Extension Division (Indianapolis)","university extension division","academia_and_research",
         "Indianapolis","Indiana","United States","Historical Indianapolis division as identified in the obituary; not a modern successor campus."),
        ("mexico","University of Mexico","university","academia_and_research","Mexico City",None,"Mexico",
         "English rendering as found. No modern institutional successor is asserted."),
    ):
        orgs.append(dict(key=P+k,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
                         city=city,state_or_region=region,country=country,normalization_notes=note))
    variants={12:["André Sérot"],16:["Beurt R. SerVaas"],28:["Marjorie Severyns Ravenholt"],29:["Joe H. Sevier Jr."],34:["Felizia Seyd"]}
    cases={r:(n,BOX,{16:VER,34:OCC}.get(r,ARCHIVE),2 if r<=23 else 5,i,status,variants.get(r),evidence,
              f"Box {BOX}: {follow}",tuple(dict.fromkeys((*refs,"army"))),roles(r))
           for r,(n,i,status,evidence,follow,refs) in ROWS.items()}
    out=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer="Before OSS: Box 697 documentary review",page=PAGE,access_date=DATE)
    for r,u,a in zip(cases,out["person_updates"],out["research_attempts"],strict=True):
        name,identity,_,notes,*_=ROWS[r]
        a.update(query_variant_type="box697_documentary_review",
                 query_text=f"{name}: checked visual index, protected-field and exact literal Army comparisons where eligible, and staged wartime, institutional and employment sources.",
                 rejection_reasons=notes,candidate_sources_rejected=int(identity in {POSS,U,AMB} or r in {12,24}))
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority:
            u["archival_review_priority"]=priority
    replace(out,bundles)
    return out


def replace(out,bundles):
    def add(kind,name,**edits):
        old,=(x for b in bundles for x in b[kind] if x["key"]==name)
        out[kind].append(dict(old,**edits))

    def links(*keys,context=()):
        return [dict(source_key=P+k) for k in keys]+[dict(source_key=P+k,support_type="context_only") for k in context]

    add("claims","identity-andre-serot-b860",identity_match_assessment=SEROT,match_notes=SEROT,
        sources=links("shd","index","serot",context=("infantry-namesake",)))
    add("claims","felizia-seyd-author-b861",
        claim_text="Felizia Seyd was described as a writer in 1937 and is documented as a published author before OSS existed.",
        evidence_paraphrase="The 1937 Bremen passage transcription lists a writer; the German National Library and a 1940 books list independently attest to her works.",
        identity_match_assessment=SEYD,match_notes=SEYD,
        temporal_assessment="The 1937–1940 sources predate OSS but do not establish employment, the date of her recruitment, or the identity of the indexed middle initial.",
        sources=links("passenger","dnb","time",context=("nypl",)))
    add("affiliations","beurt-servaas-shortridge-b860",employer_name_status="named")
    for key in ("beurt-servaas-shortridge-immediate-b860","beurt-servaas-shortridge-last-civilian-b860"):
        add("claims",key,sources=links("atsu","obituary",context=("congress","iu",)))
    add("affiliations","peter-selz-columbia-student-b859",role_title="University student",
        research_notes="The Smithsonian dates attendance to 1937–1938. The MoMA interview independently places one year of attendance before the Brooklyn brewery job. Student attendance is not a degree or employment.")
    add("claims","peter-selz-columbia-other-b859",
        evidence_paraphrase="The Smithsonian biography gives 1937–1938; Selz’s MoMA interview recalls one year at Columbia before the brewery job.",
        sources=links("smithsonian","moma",context=("chicago",)))
    # Retain the private records and their original citations as an auditable supersession.
    add("affiliations","b1431-box695-p419-25-3",publication_status="rejected",
        research_notes="Duplicate account of the same student attendance; consolidated into peter-selz-columbia-student-b859, not a historical rejection.")
    add("claims","b1431-box695-p419-25-3-claim",publication_status="rejected",
        temporal_assessment="Superseded as a duplicate citation for the same attendance, not rejected as false.",
        sources=links("moma","chicago"))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+key,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
