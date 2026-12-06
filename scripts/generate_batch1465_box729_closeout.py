"""Review all Box 729 filings, separating auditing work, Army intake and identity evidence."""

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

BOX, DATE, P = 729, "2026-12-06", "b1465-box729-"
OUT = ROOT / f"research/evidence-box729-closeout_batch-1465_{DATE}.json"
CONFLICT, PREWAR = "conflicting_sources","documented_prewar_employer_found"
SONAGERE = ("The unusually named veteran profile and indexed grade support identity. The profile describes Detroit "
            "carpentry training and recruitment after 82nd Airborne service, but its age-based recollection does not "
            "securely date the airborne posting or transfer. The exact Army field comparison missed.")
SONGST = ("The unusual exact name without diacritics and documented Norwegian wartime role support identity. "
          "The memorial foundation and Norwegian biography date earlier civilian work but neither identifies an OSS appointment.")
SONGY = ("The French National Archives finding aid names lieutenant Guy S. Songy in its October 1944 OSS reports. "
         "The exact name, middle initial, grade family and explicit OSS context support the match independently of the "
         "unsuccessful Army comparison. It does not identify his civilian employer or previous unit.")
SORIA = ("The rare name and compatible chronology make the émigré businessman and broadcaster a plausible candidate, "
         "but biographical and archival sources have not supplied a direct bridge to this index filing.")
SOROTA = ("A biographical match to Stephen S Sorota, the Phillips Academy coach, remains probable. The separate Steve "
          "S Sorota filing in Box 730 and the lack of a direct OSS link prevent resolving the two index records.")
CARDS = {
    25:("121242","525",ENTRY,"SONDENO EDDIE O",174,"Carpenters","eddie-o-sondeno"),
    32:("071042","992",RES,"SOO HOO YOOK L",304,"Student","yook-l-soo-hoo"),
    34:("301142","686",ENTRY,"SORBELLO SALVATORE",174,"Blacksmiths, forgemen, and hammermen","salvatore-sorbella"),
    44:("070842","002",RES,"SORG KARL G",170,"Actors and actresses","karl-g-sorg"),
    45:("260143","138",RES,"SORGENFREI JACK A",171,"Stock clerks","jack-a-sorgenfrei"),
}
DISPUTED = {29,37,40}
MISSES = {24,27,33,42}
LITERAL = dict.fromkeys((25,27,28,29,32,33,38,44,45),1)|{40:2,41:7,42:2}
RANKS = {24:"T/5",25:"T/5",27:"1st Lt",34:"T/5",44:"Pvt",45:"T/Sgt"}
VARIANTS = {24:["Henry Hank Sonagere"],27:["Sostène"],31:["Gunnar Sønsteby"],34:["Salvatore Sorbello"],
            46:["Dario Pellegrino Soria"],6:["Stephen S Sorota"]}
EXTRA = {24:("sonagere","army-history"),27:("french",),31:("snl","no24","no24-war"),
         44:("dartmouth","sorg-obit"),46:("soria-research","soria-institution","soria-nypl"),6:("sorota",)}

# Name, prior status, identity assessment, disposition, rationale and next action.
ROWS = {
    438:{
        24:("Henry Sonagere",ARCHIVE,H,"needs_temporal_review",SONAGERE,
            "Locate Army assignment orders and a dated OSS intake; verify any earlier shop or apprenticeship."),
        25:("Eddie O Sondeno",OCC,H,OCC,"The nonshared protected field and matching name identify the December 1942 Army intake card. Its carpenters category does not name a shop or employer.",
            "Find a work reference naming the employer and first Army posting."),
        26:("Hun Y Song",ARCHIVE,U,ARCHIVE,"The indexed order and abbreviated middle field were verified in print. No source bridges another transliteration or a workplace to this filing.",
            "Find the signed name and any period institutional or service identifiers before expanding it."),
        27:("Guy S Songy",ARCHIVE,H,ARCHIVE,SONGY,
            "Retrieve the OSS jacket, October 1944 report and dated earlier posting or employment evidence."),
        28:("Edgar H Sonnanstine",ARCHIVE,U,ID,"The first filing lacks a protected bridge to the Army lead or second identically named jacket. One literal lead does not establish a duplicate.",
            "Compare the original signed files, dated postings, and any cited prior work before linking."),
        29:("Edgar H Sonnanstine",CONFLICT,"conflicting",CONFLICT,"The exact protected-field comparison yields a materially different Army name. The literal name lead does not resolve the disagreement or connect the adjacent jacket.",
            "Verify the original field and signed documents; withhold the disputed work and service history."),
        30:("R Sonnenburg",ARCHIVE,U,ARCHIVE,"The index provides only the initial R. No source supports a full-name expansion or dated affiliation.",
            "Read the signed original and gather independent period corroboration."),
        31:("Gunnar Sonsteby",PREWAR,H,PREWAR,SONGST,
            "Check the OSS jacket for the nature of any U.S. association; leave SOE and Milorg distinct."),
        32:("Yook L Soo Hoo",OCC,H,OCC,"The nonshared field and literal name verify the reserve card. It records student status but no institution, employer or active-duty date.",
            "Identify schooling and later activation through independent period records."),
        33:("Louis Soos",ARCHIVE,U,ID,"The exact field misses and the literal lead lacks independent identifiers. No early job or Army induction is assigned.",
            "Check the original field, signed middle name, and dated identity clues."),
        34:("Salvatore Sorbella",OCC,H,OCC,"Full given name and the nonshared protected field corroborate the one-letter Sorbello variant. The broad metalworking category identifies no employer.",
            "Look for a signed work reference and verify the original job title."),
        35:("Victor S Sordan",ARCHIVE,U,ARCHIVE,"The printed Sordan surname is retained. The prior context and literal check do not establish a different spelling, unit or employer.",
            "Check the signed spelling and a dated work or duty record."),
        36:("Abel R Sorensen",ARCHIVE,U,ARCHIVE,"The reviewed sources provide no independently linked date, organization or employer for this filing.",
            "Locate the signed middle name and a period employment or assignment record."),
        37:("Daniel A Sorensen",CONFLICT,"conflicting",CONFLICT,"A shared field selects a materially different Army name. Neither service nor occupation is assigned from that card.",
            "Compare the original jacket and independent signed Army record before resolving the shared field."),
        38:("Hobart H Sorensen",ARCHIVE,U,ID,"One literal Army lead lacks a second independent identifier or a documented work link.",
            "Check the signed name and dated geographic or institutional evidence."),
        39:("Elsie M Sorenson",ARCHIVE,U,ARCHIVE,"The name and initial do not independently connect an earlier employer or a specific period identity.",
            "Seek the signed middle name and a dated, independently matched role."),
        40:("Robert W Sorenson",CONFLICT,"conflicting",CONFLICT,"The first Robert W filing's shared field yields a different Army name. Literal leads do not resolve it; the second Robert W has a separate field.",
            "Compare both signed jackets and exclude the different-name record unless independently resolved."),
        41:("Robert J Sorenson",ARCHIVE,U,ID,"Seven bounded literal candidates do not supply the two independent identifying markers needed for this common name.",
            "Corroborate two independent identifiers; do not borrow either Robert W history."),
        42:("Robert W Sorenson",ARCHIVE,U,ID,"This second Robert W filing has a separate protected field that misses. Literal name leads alone do not link either filing to a workplace.",
            "Compare signed initials and dated records independently of the first Robert W filing."),
        43:("Ruby E Sorenson",ARCHIVE,U,ARCHIVE,"The printed name and available comparisons do not establish a unique period identity or workplace.",
            "Seek the signed name and a contemporary work or appointment record."),
        44:("Karl G Sorg",OCC,H,OCC,"The nonshared field and name identify the August 1942 reserve card. Dartmouth independently documents enrollment; neither source names a theatre employer.",
            "Find a credited production or employer and a separate dated record of active service."),
        45:("Jack A Sorgenfrei",OCC,H,OCC,"The exact indexed name and nonshared field identify the reserve card. The stock-clerk category names no employer and does not establish active-duty entry.",
            "Verify employer and active-duty dates from separate sources."),
        46:("Dario Soria",ARCHIVE,"probable",ID,SORIA,
            "Check signed OSS or wartime personnel material; do not order the broadcaster's civilian roles relative to OSS yet."),
    },
    439:{
        6:("Stephen S Sorota",ARCHIVE,"probable",ID,SOROTA,
           "Check both Sorota jackets and wartime school records for an independent identity bridge or dates of interruption."),
    },
}


def verify(db,archive):
    rows=db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,
        coalesce(s.serial_number_normalized,''),s.source_record_id,p.person_id FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(v)[:6] for v in rows]==[(p,r,v[0],RANKS.get(r,""),"","230/86/41/02")
                                          for p,rs in ROWS.items() for r,v in rs.items()]
    ids,diag=plan(db,438,439,True)
    eligible={tuple(v[-2:]):v[1] for v in rows if tuple(v[-2:]) in diag}
    assert set(eligible.values())==set(CARDS)|DISPUTED|MISSES
    for key,r in eligible.items():
        assert diag[key]["shared_identifier"]==(r in {37,40})
        assert diag[key]["comparison_basis"]==("seven_digit_zero_padded_lead" if r==27 else "exact_eight_digit")
    got={}
    for a in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        if (r:=eligible.get((a.source_record_id,a.person_id))) is not None:
            assert r not in got
            got[r]=(a.alignment,a.card_layout)
            if r in CARDS:
                assert (a.entry_date_code,a.occupation_code,a.card_layout,a.army_name)==CARDS[r][:4]
    assert got==({r:("name_conflict",ENTRY) for r in DISPUTED}|
                 {r:("name_conflict" if r==34 else "name_agrees",d[2]) for r,d in CARDS.items()})
    counts={}
    for start in range(0,len(rows),12):
        probes={r:NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,z))))),v,True)
                for _,r,_,_,_,_,s,f,m,z,v,_,_ in rows[start:start+12]}
        counts.update({k:(len(h.leads),h.saturated) for k,h in scan_name_leads_bounded(archive,probes).items()
                       if h.leads or h.saturated})
    assert counts=={r:(n,False) for r,n in LITERAL.items()}


SOURCES = {
    "sonagere":"mariner-sands-sonagere-b897","snl":"snl-sonsteby-b897",
    "dartmouth":"dartmouth-sorg-b897","sorg-obit":"register-guard-sorg-b897",
    "soria-research":"altreitalie-soria-b897","soria-institution":"intellettualinfuga-soria-b897",
    "soria-nypl":"nypl-dorle-soria-b897","sorota":"lowell-sorota-b898",
}
ORG_IDS = {"army":ARMY_ID,"82nd":"f0133687-d4bd-5cf5-ab49-d2b155920f3d",
           "gjensidige":"731178fc-e7d3-5188-85b0-38a565f6d3e8","milorg":"6420323f-60a5-5fa2-8371-c4d1369e6f91"}


def docs(old,page):
    idx,army,tech,codes=official()
    lo,hi=min(ROWS[page]),max(ROWS[page])
    loc=f"Printed p. {page}, rows {lo}–{hi}" if lo!=hi else f"Printed p. {page}, row {lo}"
    out=[dict(index_doc(idx,P,page,lo,BOX),locator=loc+"; protected fields withheld"),
         dict(army,key=P+"army",locator="Box 729 protected-field and bounded literal comparisons; protected fields withheld"),
         dict(tech,key=P+"tech",locator="PDF images 44–46; original intake and reserve-card layouts")]
    out.extend(dict(codes,key=P+f"code{n}",stable_url=codes["stable_url"]+f"#page={n}",
                    locator=f"PDF image {n}; Army civilian classification") for n in (170,171,174,304))
    out.extend(dict(prior_item(old,"sources",key),key=P+k) for k,key in SOURCES.items())
    out.extend([
        source(P+"no24","https://www.no24.no/homepage/om-gunnar/motstandskampen/","Før Krigen",None,
               "Gunnar Sønstebys minnefond",None,"Prewar biography; bookkeeping course and 26 March 1940 Gjensidige appointment",B),
        source(P+"no24-war","https://www.no24.no/homepage/om-gunnar/4027-2/","Under krigen",None,
               "Gunnar Sønstebys minnefond",None,"Occupied Norway; Milorg courier work and subsequent British SOE role",B),
        dict(source(P+"french","https://www.vd-communication.fr/wp-content/uploads/2022/06/exportIr_compressed-1.pdf#page=161",
                    "Guerre de 1939–1945. Archives du Comité d'histoire de la Deuxième Guerre mondiale",
                    "Archives nationales","Archives nationales (France; mirrored finding aid)",None,
                    "PDF image 161, Région R 4; activity reports of OSS personnel, October 1944 Guy S. Songy entry",A),
             archival_identifier="Archives nationales, series 72AJ, Région R 4 activity reports"),
        dict(source(P+"army-history","https://www.govinfo.gov/content/pkg/STATUTE-106/pdf/STATUTE-106-Pg5390.pdf#page=2",
                    "Proclamation 6464: 82nd Airborne Division 50th Anniversary Recognition Day, 1992",
                    "President of the United States","U.S. Government Publishing Office","1992-08-12",
                    "106 Stat. 5391; paragraph dating the airborne designation to 15 August 1942",A),
             archival_identifier="106 Stat. 5391; Proclamation 6464"),
    ])
    return out


def roles(r):
    if r==31:
        return [result(None,"Maskinbokholderiskolen","Machine bookkeeping course","student","high",B,
                       "Course completion explicitly dated; start not established",EARLY,
                       "The memorial foundation dates the end of Sønsteby's machine bookkeeping course to 1 March 1940.",
                       "Training preceded his documented audit work; there is no evidence that the school employed him.",
                       ("no24",),("snl",),end="1940-03-01",location=("Oslo",None,"Norway"))]
    if r not in CARDS:
        return []
    card=CARDS[r]
    d=historical_entry_date(card[0])
    reserve=card[2]==RES
    label="Enlisted reserve record; activation not established" if reserve else "Army intake; first posting not established"
    return [result("army","U.S. Army",label,"military_assignment","high",A,"Dated Army-card event only",OPEN,
                   f"The reviewed Army record dated {d} uses the "+("enlisted reserve layout." if reserve else "enlistment layout."),
                   "The reserve record does not date entry to active duty, first posting or OSS service." if reserve else
                   "The Army intake record does not identify a first unit or date entry into OSS.",
                   ("army","tech"),start=d)]


def revise(b,old,page,pids):
    def add(table,key,**edits):
        b[table].append(dict(prior_item(old,table,key),**edits))
    def links(*keys):
        return [dict(source_key=P+k) for k in keys]
    if page==439:
        return
    for r,(dt,_,layout,_,n,label,person) in CARDS.items():
        why=ROWS[438][r][4]
        when=historical_entry_date(dt)
        timing=(f"The {when} Army record dates a "+("reserve record" if layout==RES else "recorded intake")+
                ", not a civilian employment or education interval, first duty station or OSS transfer.")
        add("affiliations",person+"-occupation-b897",occupation=label,role_title=label,start_date=None,end_date=None,
            immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=OPEN,
            research_notes=timing,date_precision=f"Army card dated {when}; civilian dates unknown")
        add("claims","occupation-"+person+"-b897",claim_text=f"The {when} Army record gives the civilian category {label.lower()}.",
            evidence_excerpt=None,evidence_paraphrase=f"The Army card and classification list support {label.lower()}; no institution or employer is named.",
            identity_match_assessment=why,match_notes=why,temporal_assessment=timing,sources=links("army",f"code{n}"))
    timing=("The later biographical account puts OSS recruitment after 82nd Airborne service, but places that unit "
            "too early in an age-based recollection. The Army did not designate the airborne division until August 1942. "
            "No exact posting or recruitment date is known.")
    add("affiliations","henry-sonagere-82nd-b897",organization_key=P+"82nd",start_date=None,end_date=None,
        date_precision="Reported assignment before recruitment; precise dates not established",
        pre_oss_temporal_basis="probable_immediate",claim_confidence="medium",publication_status="publish_qualified",
        research_notes=timing)
    add("claims","immediate-henry-sonagere-82nd-b897",
        claim_text="The 82nd Airborne Division is Henry Sonagere's probable immediate pre-OSS affiliation, but his posting and transfer dates are unverified.",
        evidence_excerpt=None,evidence_paraphrase=timing,identity_match_assessment=SONAGERE,match_notes=SONAGERE,
        temporal_assessment=timing,claim_confidence="medium",publication_status="publish_qualified",sources=links("sonagere","army-history"))
    timing="The profile describes learning carpentry in Detroit before service, not a dated job, employer, or formal apprenticeship."
    add("affiliations","henry-sonagere-carpentry-b897",start_date=None,end_date=None,
        date_precision="Before military service; exact dates not established",research_notes=timing)
    add("claims","occupation-henry-sonagere-carpentry-b897",evidence_excerpt=None,evidence_paraphrase=timing,
        identity_match_assessment=SONAGERE,match_notes=SONAGERE,temporal_assessment=timing,sources=links("sonagere"))
    timing=("The memorial foundation dates the appointment to 26 March 1940. The Norwegian biography describes "
            "subsequent audit work at Rjukan and in Oslo. Neither gives Gjensidige's exact departure date or an OSS transfer.")
    add("affiliations","gunnar-sonsteby-gjensidige-b897",organization_key=P+"gjensidige",
        start_date="1940-03-26",end_date=None,date_precision="Appointment dated; end not stated",research_notes=timing)
    add("claims","employer-gunnar-sonsteby-gjensidige-b897",
        claim_text="Gunnar Sønsteby began work as an audit assistant at Gjensidige in Oslo on 26 March 1940.",
        evidence_excerpt=None,evidence_paraphrase=timing,identity_match_assessment=SONGST,match_notes=SONGST,
        temporal_assessment=timing,sources=links("no24","snl"))
    timing=("Norwegian sources describe Milorg work before British SOE recruitment in 1942 and continued contact "
            "with Milorg. Neither dates the end of Milorg involvement or records a transfer to OSS.")
    add("affiliations","gunnar-sonsteby-milorg-b897",organization_key=P+"milorg",end_date=None,
        date_precision="Milorg work documented from 1941; end not established",research_notes=timing)
    add("claims","affiliation-gunnar-sonsteby-milorg-b897",evidence_excerpt=None,evidence_paraphrase=timing,
        identity_match_assessment=SONGST,match_notes=SONGST,temporal_assessment=timing,sources=links("snl","no24-war"))
    b["claims"].append(dict(key=P+"songy-identity",person_id=pids[27],claim_type="identity",
        claim_text="A French National Archives finding aid names Lieutenant Guy S. Songy in its October 1944 OSS reports.",
        evidence_paraphrase=SONGY,identity_match_assessment=SONGY,match_notes=SONGY,
        temporal_assessment="October 1944 attests wartime identity; no earlier posting or civilian job is established.",
        source_quality=A,claim_confidence="high",publication_status="published",sources=links("index-438","french")))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old=[load_old(n) for n in ("evidence-page438-sonagere-to-soria-review_batch-897_2026-10-18.json",
                              "evidence-page439-sorisi-to-soustelle-review_batch-898_2026-10-25.json")]
    merged=None
    for page,rs in ROWS.items():
        cases={r:(name,BOX,prior,1,identity,status,VARIANTS.get(r),why,f"Box {BOX}: {follow}",
                  ("army",*EXTRA.get(r,())),roles(r)) for r,(name,prior,identity,status,why,follow) in rs.items()}
        b=assemble(db,started,completed,docs(old,page),[existing_org(db,P+k,oid) for k,oid in ORG_IDS.items()],
                   cases,prefix=P,reviewer="Before OSS: Box 729 documentary review and prior assignments",
                   page=page,access_date=DATE)
        b["sources"][0]["key"]=P+f"index-{page}"
        pids={}
        for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
            name,_,_,_,why,_=rs[r]
            pids[r]=u["person_id"]
            a.update(query_variant_type="box729_documentary_review",
                     query_text=f'"{name}": printed filing, bounded protected-field and literal Army comparisons, dated earlier work or service.',
                     rejection_reasons=why,candidate_sources_rejected=max(0,LITERAL.get(r,0)-int(r in CARDS))+int(r in DISPUTED))
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        revise(b,old,page,pids)
        if merged is None:
            merged=b
        else:
            merged["sources"].append(b["sources"][0])
            for key in ("affiliations","claims","person_updates","research_attempts"):
                merged[key].extend(b[key])
    return merged


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+field,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
