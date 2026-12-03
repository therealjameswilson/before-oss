"""Recheck Box 593: earlier teaching, reserve records and identity conflicts."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import historical_entry_date
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, LOC = "2026-12-03", 593, "230/86/38/03"
OUT = ROOT / f"research/evidence-box593-closeout_batch-1329_{DATE}.json"
P361 = ROOT / "research/evidence-page361-pearson-peck-review_batch-742_2026-10-04.json"
P362 = ROOT / "research/evidence-page362-peck-peledes-review_batch-743_2026-10-04.json"
PRIOR_PEERS = ROOT / "research/evidence-communications-leadership-and-field-pathways_batch-035_2026-07-29.json"
U,H,PROB,AMB,CF,CONF = "unresolved","high_confidence","probable","ambiguous","conflicting","confirmed"
ID,EMP,COMP = "needs_identity_review","verified_employer_found","completed"
WALTER,PECQUET,PEDRICK,PEERS,PEISS = (361,46),(362,3),(362,11),(362,16),(362,20)
MATCH_PEDRICK = (
    "The exact Army record and the Norwich materials align on Richard L. Pedrick. "
    "The university documents his Class of 1942 affiliation and later OSS service. The Army card "
    "specifically dates a reserve entry on June 24, 1942, not active duty or OSS appointment."
)
MATCH_PEISS = (
    "The distinctive exact name and civilian grade align with Reuben Peiss, whom the University of California "
    "memorial identifies as a prewar teacher and librarian who later joined OSS. The earlier teaching and "
    "library-science study do not replace Harvard College Library as his latest documented civilian employer."
)
PEISS_ARCHIVE = "https://digicoll.lib.berkeley.edu/record/81203/files/inmemoriam1957.pdf#page=58"
PEISS_STUDY = "https://crimereads.com/librarian-spy/"
PECQUET_MEMO = "https://www.archives.gov/files/research/jfk/releases/104-10165-10143.pdf"
VERCORS = "https://www.vercors-resistance.fr/notices-biographiques/"
CASES = {
    (361,41):("Herbert M Peck Jr.","Pvt",H,
        "The suffix is printed. The exact Army match dates March 1944 entry and the accountants and auditors group, not an accounting firm.",
        "Find the named employer and first Army-to-OSS posting.",()),
    (361,42):("Lea Peck","Caf-11",U,
        "The name Lea and CAF-11 grade are printed. The separate Rea filing has a different given name and a routing note; no bridge identifies the two as one person.",
        "Compare signed appointment and prior employment with the separate Rea Peck folder; do not merge.",("lea","rea")),
    (361,43):("Lyle V Peck",None,AMB,
        "A padded comparison reaches a name-agreeing Army card. This is comparison-only; neither an expanded middle name nor the candidate occupation is attributed.",
        "Find a signed service reference and original full name.",()),
    (361,44):("Marion H Peck","Caf-2",U,
        "The H and CAF-2 do not establish an earlier department or distinguish other Marion Peck records.",
        "Find the original civilian appointment and signed job history.",()),
    (361,45):("Rea Peck",None,U,
        "The given name is printed Rea with the note One fold. The note does not authorize a merger or expansion to Lea.",
        "Locate the separate signed record and check for a cross-reference before attributing an affiliation.",("lea","rea")),
    WALTER:("Walter H Peck","S/Sgt",CONF,
        "The official OSS order agrees on name, grade and protected reference. The exact Army card dates July 1941 entry and a broad bakery-products production group; the 1945 OSS order does not give the first OSS date.",
        "Find the first transfer orders and named civilian bakery or other workplace.",("walter-order",)),
    (362,1):("William J Peck","Sgt",CF,
        "The exact Army field gives a name conflict, Eck instead of Peck. This may be a transcription issue or a different person; the candidate chronology is withheld.",
        "Read the original Army card and signed Box 593 papers before accepting a spelling or service date.",()),
    (362,2):("Joseph N Peckham",None,U,
        "The N initial is clear. The ungraded index record provides no bridge to similarly named wartime or civilian candidates.",
        "Obtain signed first appointment and prior job history.",()),
    PECQUET:("Andre E Pecquet","Capt",PROB,
        "Wartime OSS correspondence names First Lieutenant Andre E. Pecquet and links his Paray name to the French institutional biography. The Army reference and the index's protected field differ in length and value; the index gives Captain. The relationship between the two reference fields and rank dates has not been established.",
        "Compare the Captain's promotion and signed OSS jacket to the contemporary lieutenant's records. French Army service in 1940 is a strong candidate lead, not yet attributed to the index profile.",
        ("pecquet-memo","pecquet-wire","vercors")),
    (362,4):("Lloyd. E Peddicord Jr.","Maj",H,
        "Lloyd. Jr. is printed in the first-name column. Official Navy and Park Service histories identify the Army officer and earlier 1942 Scout and Raider connection; they do not name a civilian employer or prove the exact first OSS transfer.",
        "Obtain first OSS appointment and earlier Army orders or civilian work history.",("peddicord-navy","peddicord-nps")),
    (362,5):("John C/G Peden","T/Sgt",PROB,
        "The index preserves C/G while the exact-field Army candidate reads John G. Peden. No signed document resolves the middle-field disagreement.",
        "Verify the literal C/G notation before adopting the Army candidate's chronology.",()),
    (362,6):("Andrew D Pedersen","Pfc",CF,
        "The matching-name Army card shares its protected reference with the separate Chester E Peterson filing. The discrepancy is unresolved.",
        "Compare both signed files and the original Army card before attributing any Army date or earlier job.",("peterson",)),
    (362,7):("Herbert J Pedersen","Pvt",H,
        "The exact record is an Enlisted Reserve Corps entry in August 1942, not an active-duty start. The inspectors category supplies no trade or employer.",
        "Find reserve activation, first OSS orders, and the civilian inspection workplace.",()),
    (362,8):("Karl A Pedersen",None,U,
        "The index has no grade or corroborating Army field. Similar Danish, Norwegian and American names do not establish this person's identity.",
        "Find the signed name, nationality or branch if stated, and earlier work.",()),
    (362,9):("John Pedone","Sgt",H,
        "The exact Army card dates April 1943 entry and the carpenters' apprentice group. It supplies no shop or specific apprenticeship.",
        "Find a dated apprenticeship record naming the employer and first Army-to-OSS orders.",()),
    (362,10):("Charles E Pedonti","Pfc",H,
        "The exact Army card dates September 1944 entry and the welders and flame cutters group. The later Foreign Service material does not identify an employer before Army service.",
        "Find the pre-service employer and first OSS appointment; do not backdate embassy work.",("pedonti-lead",)),
    PEDRICK:("Richard L Pedrick","T-4",CONF,MATCH_PEDRICK,
        "Check Norwich attendance or graduation dates and obtain the Army activation and first OSS orders; do not treat a reserve entry as a proven intervening assignment.",
        ("norwich-guidon","norwich-record")),
    (362,12):("Rene J Pedro","S/Lt",U,
        "The note French and the S/Lt grade are printed. A shared surname in French Resistance records does not link this person to a particular unit or prior employer.",
        "Check the signed full name, French commission and first transfer orders.",()),
    (362,13):("Mary E Peed","Caf-2",U,
        "The printed E and CAF-2 do not establish a connection to any particular civilian workplace or similarly named record.",
        "Get the original civilian appointment and previous employer.",()),
    (362,14):("Frederick W Peel","Capt",U,
        "The padded Army comparison was empty. The captain's rank and initials do not match any earlier assignment with sufficient corroboration.",
        "Find original commission, branch and earlier service records.",()),
    (362,15):("Eunice B Peele","Pvt",H,
        "The exact Army record dates January 1944 entry. The coded occupation field does not identify an employer or a specific civilian occupation.",
        "Find signed civilian work history and first assignment orders.",()),
    PEERS:("William R Peers","Col",H,
        "The participant-authored account and official history support Army infantry service before early OSS cadre selection, but no checked source names a more precise predecessor unit.",
        "Locate original infantry posting and transfer order into the early OSS cadre.",("peers-cia","peers-nps")),
    (362,17):("James B Peery","Sgt",CF,
        "The exact name agrees with Peery but the protected reference is shared with the separate James B Perry filing. The two source rows and identity questions remain distinct.",
        "Compare both signed jackets and the original Army record before applying either candidate date or occupation.",("perry",)),
    (362,18):("Edythe L Pegg","Caf-4",U,
        "Edythe is preserved as printed. Other Pegg spellings and same-name civilian leads lack a corroborated wartime appointment.",
        "Find signed name, prior workplace and start date.",()),
    (362,19):("Helen E Peirce",None,U,
        "Peirce is printed, not Pierce or Pearce. Similar records without wartime corroborators do not identify an employer.",
        "Get the signed name and civilian work history before adopting a variant.",()),
    PEISS:("Reuben Peiss","Caf-11",H,MATCH_PEISS,
        "For a closer employment timeline, seek the Hartford teaching appointment and Harvard personnel and leave records; retain the verified Harvard-to-OSS sequence.",
        ("peiss-memorial","peiss-study")),
    (362,21):("Joseph G Pekar","T-5",PROB,
        "Combine is printed and the exact-field Army candidate adds Jr. The filing note does not identify the record to combine or resolve the suffix.",
        "Find the signed cross-reference and suffix evidence before accepting the Army chronology.",()),
    (362,22):("James S Pekich","1st Lt",PROB,
        "The padded Army comparison was empty. The later government-services candidate is not independently linked to the indexed lieutenant.",
        "Request the original commission and first OSS appointment and check the later records against it.",()),
}
NOTES={(361,45):"One fold",(362,12):"French",(362,21):"Combine"}
M="name_agrees"
MATCHES={
    (361,41):(M,"280344","001","enlistment"),(361,43):(M,"160642","141","enlistment"),
    WALTER:(M,"140741","602","enlistment"),(362,1):("name_conflict","010241","145","enlistment"),
    (362,5):("middle_disagreement","070141","983","enlistment"),(362,6):(M,"270743","992","enlistment"),
    (362,7):(M,"280842","776","enlisted_reserve_corps"),(362,9):(M,"210443","793","enlistment"),
    (362,10):(M,"040944","485","enlistment"),PEDRICK:(M,"240642","170","enlisted_reserve_corps"),
    (362,15):(M,"240144","992","enlistment"),(362,17):(M,"190242","736","enlistment"),
    (362,21):(M,"310343","999","enlistment"),
}
EMPTY,PADDED={(362,14),(362,22)},{(361,43),(362,14),(362,22)}
SHARED={(362,6):(365,39,"Chester E Peterson"),(362,17):(364,27,"James B Perry")}
OCCUPATIONS={
    (361,41):("Accountants and auditors",170),WALTER:("Bakery-products production not elsewhere classified",173),
    (362,7):("Inspectors not elsewhere classified",175),(362,9):("Carpenters' apprentices",175),
    (362,10):("Welders and flame cutters",174),PEDRICK:("Sales clerks",171),
}
ADOPTED=set(OCCUPATIONS)|{(362,15)}
OLD={**dict.fromkeys(((361,43),(362,1),PECQUET,(362,5),(362,6),(362,17),(362,21),(362,22)),ID),
     **dict.fromkeys(((362,4),PEDRICK,PEERS),COMP),PEISS:EMP}
NEW={**OLD,**dict.fromkeys(ADOPTED,TEMPORAL)}


def validate(db,archive):
    rows=list(db.execute("""SELECT source_page,source_row_number,rank_raw,archive_location,notes_raw
                            FROM source_records WHERE box_number=?""",(BOX,)))
    if len(rows)!=28 or {r[:2] for r in rows}!=CASES.keys() or any(
        r[2:]!=(CASES[r[:2]][1],LOC,NOTES.get(r[:2])) for r in rows
    ):
        raise ValueError("Recheck Box 593 coverage, grade, notes or routing.")
    print_fields=db.execute("""SELECT first_name_raw,middle_initial_raw FROM source_records
                                WHERE source_page=362 AND source_row_number IN (4,5)
                                ORDER BY source_row_number""").fetchall()
    if print_fields!=[("Lloyd. Jr.","E"),("John","C/G")]:
        raise ValueError("Recheck dotted forename, suffix and slash-letter field.")
    for k,other in SHARED.items():
        twins=db.execute("""SELECT o.source_page,o.source_row_number,p.display_name FROM source_records r
                            JOIN source_records o ON o.serial_number_normalized=r.serial_number_normalized
                              AND o.source_record_id<>r.source_record_id
                            JOIN person_source_links l ON l.source_record_id=o.source_record_id
                            JOIN person_entities p USING(person_id)
                            WHERE r.source_page=? AND r.source_row_number=?""",k).fetchall()
        if twins!=[other]:
            raise ValueError(f"Recheck shared protected reference at {k}.")
    items={(r["page"],r["row"]):r for r in compare(db,archive,361,362,True,True)["rows"]
           if (r["page"],r["row"]) in CASES}
    if items.keys()!=MATCHES.keys()|EMPTY:
        raise ValueError("Recheck Box 593 Army comparison eligibility.")
    for k,r in items.items():
        cards=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
               for m in r["matches"]]
        if cards!=([MATCHES[k]] if k in MATCHES else []) or r["shared_identifier"]!=(k in SHARED) or (
            r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
        ):
            raise ValueError(f"Recheck Army comparison at row {k}.")


def findings(k):
    if k==PEISS:
        return [
            result("hartford-federal","Hartford Federal College","Philosophy instructor","employment","high",B,
                "Approximately 1934–37; three years after Harvard graduate study and before Michigan enrollment",
                "documented_prewar",
                "Before joining the Harvard College Library, Peiss taught philosophy for three years at Hartford Federal College.",
                "The memorial dates the preceding degree and the subsequent library-science enrollment, not the exact teaching contract.",
                ("peiss-memorial","peiss-study"),(),start="1934",end="1937",
                location=("Hartford","Connecticut","United States"),field="named"),
            result("michigan","University of Michigan","Library science student","student","high",B,
                "1937 enrollment; graduated the following year", "documented_prewar",
                "Peiss entered the University of Michigan's Department of Library Science in 1937 and graduated the following year.",
                "The source describes professional training, not a job at Michigan.",
                ("peiss-memorial",),("peiss-study",),start="1937",end="1938",
                location=("Ann Arbor","Michigan","United States")),
        ]
    if k not in ADOPTED:
        return []
    _,raw,code,layout=MATCHES[k]
    day=historical_entry_date(raw)
    reserve=layout=="enlisted_reserve_corps"
    title="Enlisted Reserve Corps entry" if reserve else "U.S. Army enlistment"
    basis="documented_prewar" if k==WALTER else "temporal_relation_uncertain"
    contexts=("norwich-record",) if k==PEDRICK else ("walter-order",) if k==WALTER else ("timeline",)
    timing=("The reserve record dates entry into the Enlisted Reserve Corps, not active duty or an OSS appointment."
            if reserve else "The exact card dates Army entry, not the predecessor unit or first OSS appointment.")
    roles=[result("army","U.S. Army",title,"military_assignment","high" if k==WALTER else "medium",A,
                  f"Recorded {day}; start of active duty or OSS service not established",basis,
                  f"The matching Army record gives {day} for {title}.",timing,
                  ("army-data","tech"),contexts,start=day)]
    if k in OCCUPATIONS:
        label,img=OCCUPATIONS[k]
        roles.append(result(None,None,label+" (Army civilian category)","unknown","medium",A,
            f"Recorded {day}; dates of civilian work unknown",basis,
            f"The Army record gives civilian category {code}: {label.lower()}.",
            "The group does not identify a job title, an employer or the most recent pre-service workplace.",
            ("army-data",f"code-{img}"),("tech",)))
    return roles


def revise_pedrick(part,prior,p):
    job=next(a for a in prior["affiliations"] if a["key"]=="richard-pedrick-norwich-b743")
    claim=next(c for c in prior["claims"] if c.get("affiliation_key")==job["key"])
    timing=("Norwich identifies him with the Class of 1942, not an exact enrollment or departure date. "
            "His Army card records a reserve entry in the same month in which the alumni account places "
            "the start of OSS service; their precise sequence is not established.")
    stmt="Richard L. Pedrick was a Norwich University student and cadet associated with the Class of 1942 before his documented wartime OSS service."
    part["affiliations"].append(dict(job,organization_key=p+"norwich",start_date=None,end_date=None,
        date_precision="Class of 1942; actual matriculation and departure dates not established",
        immediate_pre_oss=False,pre_oss_temporal_basis="documented_prewar",research_notes=timing))
    part["claims"].append(dict(claim,claim_type="other_pre_oss_affiliation",claim_text=stmt,evidence_excerpt=None,
        evidence_paraphrase=stmt,temporal_assessment=timing,identity_match_assessment=MATCH_PEDRICK,match_notes=MATCH_PEDRICK,
        sources=[dict(source_key=p+k) for k in ("norwich-guidon","norwich-record","army-data")]))


def checked_id(db,name):
    oid,=db.execute("SELECT organization_id FROM organizations WHERE canonical_name=?",(name,)).fetchone()
    return oid


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    prior361,prior362,peers=(json.loads(p.read_text(encoding="utf-8")) for p in (P361,P362,PRIOR_PEERS))
    prev={s["key"]:s for prior in (prior361,prior362,peers) for s in prior["sources"]}
    idx,army,tech,codes=official()
    out=dict(bundle_version="b1329-box593-closeout-v1",reviewer="Before OSS: Box 593 documentary review",
             sources=[],organizations=[],affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for page,start,end in ((361,41,46),(362,1,22)):
        p=f"b1329-p{page}-"
        docs=[
            dict(index_doc(idx,p,page,start,BOX),locator=f"Printed p. {page}, rows {start}–{end}; protected fields withheld"),
            dict(army,key=p+"army-data",locator="Pinned Army file; exact and comparison-only padded fields"),
            dict(tech,key=p+"tech",locator="Army card layout and distinction between reserve and ordinary entry"),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
                   "COI and formal OSS dates",A),
            *[dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                   locator=f"Army occupation classification, PDF image {im}") for im in ((170,173) if page==361 else (171,174,175))],
        ]
        orgs=[existing_org(db,p+"army",ARMY_ID)]
        if page==361:
            docs.extend((dict(prev["nara-oss-special-orders-walter-peck-b742"],key=p+"walter-order"),
                         dict(index_doc(idx,p,361,42,BOX),key=p+"lea"),
                         dict(index_doc(idx,p,361,45,BOX),key=p+"rea")))
        else:
            docs.extend([
                *[dict(prev[old],key=p+k) for k,old in (
                    ("peddicord-navy","navspecwar-history-peddicord-b743"),
                    ("peddicord-nps","nps-oss-pacific-peddicord-b743"),
                    ("norwich-guidon","norwich-guidon-pedrick-b743"),
                    ("norwich-record","norwich-record-pedrick-b743"))],
                source(p+"peers-cia","https://www.cia.gov/resources/csi/studies-in-intelligence/archives/vol-4-no-3/intelligence-operations-of-oss-detachment-101/",
                    "Intelligence Operations of OSS Detachment 101","William R. Peers","Central Intelligence Agency",
                    None,"Byline and early recruitment context; not evidence of a specific predecessor Army unit",A),
                dict(prev["nps-oss-pacific-peddicord-b743"],key=p+"peers-nps",
                    locator="Detachment 101 section; William R. Peers identified as an infantry officer selected for early OSS work"),
                dict(index_doc(idx,p,365,39,599),key=p+"peterson"),
                dict(index_doc(idx,p,364,27,597),key=p+"perry"),
                dict(prev["uc-in-memoriam-peiss-b743"],key=p+"peiss-memorial",stable_url=PEISS_ARCHIVE,
                    locator="Printed pp. 137–139; Hartford teaching, Michigan study and Harvard appointment"),
                source(p+"peiss-study",PEISS_STUDY,"My Uncle, the Librarian-Spy","Kathy Peiss","CrimeReads","2020",
                    "Research-based excerpt describing Hartford Federal College, Michigan study and 1938 Harvard library work",C),
                source(p+"pecquet-memo",PECQUET_MEMO+"#page=17","OSS London Correspondence No. 1","Office of Strategic Services",
                    "National Archives","1945-03-08","NARA 104-10165-10143, image 17; name, grade and alias only",A),
                source(p+"pecquet-wire",PECQUET_MEMO+"#page=36","OSS London Correspondence No. 1","Office of Strategic Services",
                    "National Archives",None,"NARA 104-10165-10143, image 36; protected reference compared, not reproduced",A),
                source(p+"vercors",VERCORS,"Notices biographiques: André Pecquet",None,
                    "Association nationale des pionniers et combattants volontaires du maquis du Vercors",
                    None,"André Pecquet entry; 1940 French Army and later OSS assignment; index identity not independently established",B),
                source(p+"pedonti-lead","https://afsa.org/sites/default/files/fsj-1956-10-october_0.pdf#page=38",
                    "The Foreign Service Journal, October 1956",None,"American Foreign Service Association",
                    "1956-10","Printed personnel listing for Charles E. Pedonti; late career only",C),
            ])
            orgs.extend((
                existing_org(db,p+"norwich",checked_id(db,"Norwich University")),
                existing_org(db,p+"michigan","4ee8a858-3cd1-5a2d-94a7-0d3c7a3fdb3a"),
                organization(p+"hartford-federal","Hartford Federal College","college",
                    city="Hartford",state_or_region="Connecticut",
                    normalization_notes="New Deal-era emergency-relief college; distinct from modern Hartford institutions."),
            ))
        cases={}
        for k,(name,_,identity,match,follow,context) in CASES.items():
            if k[0]!=page:
                continue
            n=4 if k==PECQUET else 3 if k==PEERS else 2
            cases[k[1]]=(name,BOX,OLD.get(k,ARCHIVE),n,identity,NEW.get(k,ARCHIVE),None,match,
                         f"Box {BOX}, {LOC}: {follow}",
                         ("army-data",*context) if k in MATCHES or k in EMPTY else context,findings(k))
        part=assemble(db,started,completed,docs,orgs,cases,prefix=p,page=page,reviewer=out["reviewer"])
        for s in part["sources"]:
            s["access_date"]=DATE
        if page==362:
            revise_pedrick(part,prior362,p)
        for attempt in part["research_attempts"]:
            k=page,int(attempt["key"].rsplit("-",1)[-1])
            name,_,_,match,_,_=CASES[k]
            attempt.update(query_variant_type="box593_documentary_review",research_notes=match,rejection_reasons=match,
                query_text=f"{name}: verify the index, eligible Army field and relevant institutional, civilian or wartime sources.")
        for update in part["person_updates"]:
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",
                                 (update["person_id"],)).fetchone()
            update["archival_review_priority"]="medium" if priority=="low" and update["research_status"]==TEMPORAL else priority
        for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
            out[key].extend(part[key])
    return out


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        payload=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(payload)
    OUT.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
