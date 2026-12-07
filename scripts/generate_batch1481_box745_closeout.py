"""Record Box 745, distinguishing an oil-company client from an employer."""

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
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 745, "2026-12-07", "b1481-box745-"
OUT = ROOT / f"research/evidence-box745-closeout_batch-1481_{DATE}.json"
OLD = ("evidence-page447-stenzel-to-stern-review_batch-914_2026-10-25.json",
       "evidence-page448-stern-to-stevens-review_batch-915_2026-10-25.json")
CON, CONFLICT = "conflicting", "conflicting_sources"
VERIFIED = "verified_employer_found"
HARLEY = ("The CIA-hosted review identifies Harley Stevens as the Chungking OSS detachment commander. "
          "The contemporaneous 1946 report independently identifies the China veteran as a lawyer, and the "
          "later interview profile prints Harley C. Stevens. This supports the index identity, not an Army-to-OSS date.")
OIL = ("The memorial and obituary report that his law firm assigned him to Standard Oil Company of California. "
       "The closely parallel accounts do not establish when direct company employment began, who was paying him "
       "just before OSS, or whether another assignment intervened. The 1946 report describes postwar oil-company work.")
STEUBER = ("James M. Steuber and James M. Strueber are separate filings sharing a protected field. The matching "
           "Army card spells Stueber; no exact literal result or second signed document identifies which filing "
           "it belongs to. The Reserve date and civilian category are assigned to neither.")
GEORGE = ("The Signal Corps order independently identifies the wartime filmmaker George C. Stevens. The protected "
          "field transcribed from that order does not agree with the index field; the exact Army comparison also "
          "missed. No assignment or studio employer is transferred to the uninitialized index row.")

# Indexed name, previous identity/status/attempts, new identity/status, finding, archival handoff.
ROWS = {
    447:{
        43:("David S Stern",H,OCC,1,H,OCC,
            "The nonshared field distinguishes one of two literal Army names. The December 1942 card is Reserve intake; its student category names no school or work.",
            "Check an enrollment record, signed work history and active-duty orders; locate a first OSS appointment."),
        44:("Floyd L Stern",H,OCC,1,H,OCC,
            "The exact name and nonshared field identify April 1941 Army intake. The metal-fabrication category names neither his actual job title nor his employer.",
            "Find original work or union evidence naming the employer, and the initial Army posting."),
        45:("Ludwig S Stern",U,ARCHIVE,1,U,ID,
            "The padded comparison missed. The one literal Army lead does not independently identify the indexed lieutenant or his earlier work.",
            "Find a signed full name, birth detail or commissioning order before assigning the Army lead."),
        46:("Michael F Stern",H,OCC,1,H,OCC,
            "The exact nonshared field and compatible name date May 1943 Army intake. The stenography and typing category provides no firm, branch or work-end date.",
            "Read the signed employment statement and the first Army and OSS orders."),
    },
    448:{
        1:("Samuel Stern",U,ARCHIVE,1,U,ID,
           "The exact field comparison missed, and seventeen literal Army names remain. None supplies two independent markers corresponding to this filing.",
           "Get the signed full name, wartime geography and role before distinguishing a candidate's employment."),
        2:("Louis Stern II",H,OCC,1,H,OCC,
           "The exact nonshared Army field provides a March 1943 card. The index prints Stern II in the surname column and the card renders the suffix with slashes. The managerial category names no workplace.",
           "Check the original signed suffix and a dated employment or company record. Do not borrow another Louis Stern's career."),
        3:("Ann Sterrett",U,ARCHIVE,1,U,ARCHIVE,
           "The literal Army and dated specialist searches did not connect an exact-name worker to this index filing.",
           "Establish a signed full name, first wartime appointment and independently dated civilian work."),
        4:("Robert E Stettler",U,ARCHIVE,1,U,ID,
           "The padded comparison missed. One literal Army card remains an unassigned candidate; an initialized name does not establish an earlier acting affiliation or work.",
           "Compare the original name and protected field with a second dated military or employment source."),
        5:("Henry L Steuben",H,OCC,1,H,OCC,
           "The exact nonshared field and initialized name identify a January 1943 Army card. It records a broad laboratory category, not the institution, specialty or place of employment.",
           "Seek a signed work history and a laboratory directory; distinguish the Steuber and Steuert filings."),
        6:("James M Steuber",CON,CONFLICT,1,CON,CONFLICT,STEUBER,
           "Compare the signed Box 745 and 755 files jointly, including each name, field and service chronology."),
        7:("Julian Steuer",H,OCC,1,H,OCC,
           "The exact nonshared field distinguishes one of two literal Army candidates. Its student code does not name a school, degree, paid work or the last day of enrollment.",
           "Find an independently dated enrollment record and initial assignment orders."),
        8:("Eugene A Steuert",U,ARCHIVE,1,U,ARCHIVE,
           "The exact and literal Army checks missed. Similar names and period references do not establish a dated affiliation for Eugene.",
           "Read the signed full name and original field and seek a period work or appointment reference."),
        9:("Robert G Steuert",U,ARCHIVE,1,U,ID,
           "One initialized Reserve candidate has no filing-specific second identifier. The Reserve date and category are not assigned.",
           "Find signed full name and wartime appointment before attributing the Reserve card or a workplace."),
        10:("Anthony Stevens",U,ARCHIVE,1,U,ID,
            "A single literal Army lead is not a match for this incomplete, unnumbered filing. No independent employer or wartime role connects them.",
            "Seek a signed middle name, location and an independently dated service or civilian role."),
        11:("Charles R Stevens",U,ARCHIVE,1,U,ID,
            "Fifteen initialized Army candidates remain without protected or second period identifiers for the index filing.",
            "Use a signed middle name, unit and period geography to select a candidate before assigning any work."),
        12:("Dorothy Stevens",U,ARCHIVE,1,U,ID,
            "A literal Army name lead and a contemporary Camp Adair service-club namesake do not establish a bridge to the unnumbered OSS filing. Neither work nor service is transferred.",
            "Compare the signed OSS application with a dated Camp Adair staff record and independent identity markers."),
        13:("Edmund Stevens",U,ARCHIVE,1,U,ID,
            "The Monitor's institutional history and Pulitzer listing identify a correspondent, but do not tie his career to the indexed person. The prize is postwar and not timing evidence.",
            "Find a signed wartime appointment, independent earlier bylines and employer documentation without adopting the journalist by name alone."),
        14:("Eldora K Stevens",U,ARCHIVE,1,U,ARCHIVE,
            "Variant given names and other initials do not link a period work record to this filing. The literal Army search missed.",
            "Find the full signed name and a dated affiliation or payroll source."),
        15:("Elinor N Stevens",U,ARCHIVE,1,U,ARCHIVE,
            "Elinor and Eleanor queries and the literal Army check do not supply a corroborated wartime identity or dated workplace.",
            "Check signed spelling, middle name and first appointment; seek dated work separately."),
        16:("Evelyn M Stevens",U,ARCHIVE,1,U,ARCHIVE,
            "Initialized and institutional searches do not distinguish this name from other Evelyn Stevens records or establish an earlier employer.",
            "Find a signed first appointment and contemporary work reference."),
        17:("Frances W Stevens",U,ARCHIVE,1,U,ARCHIVE,
            "The printed full initials are not independently corroborated by a period service or work record. No literal Army hit.",
            "Establish the signed name and a place, office or workplace corroborated in a second source."),
        18:("Frank E Stevens",U,ARCHIVE,1,U,ID,
            "Six literal Army candidates have different service and occupational evidence. Name alone cannot justify transferring any of them.",
            "Use signed full name and at least two corroborating identity markers before assigning work."),
        19:("George Stevens",U,ARCHIVE,1,U,ID,GEORGE,
            "Reread the signed service record and both protected fields; seek original orders independently linking a named candidate to this filing."),
        20:("Harley C Stevens",H,VERIFIED,1,H,VERIFIED,HARLEY,
            "Find an appointment, payroll or leave letter establishing the last civilian employer, and the signed first OSS transfer or assignment order."),
        21:("John A Stevens",H,OCC,1,H,OCC,
            "The exact nonshared field distinguishes one of nineteen literal Army names. The farm-work category neither names a farm nor identifies exact duties.",
            "Find dated employer or farm records and the first military posting."),
        22:("Lawrence N Stevens",U,ARCHIVE,17,U,ARCHIVE,
            "The indexed ensign remains distinct from a single literal enlisted Army lead. Neither the card nor the reviewed period references corroborate the Navy identity and a pre-OSS workplace.",
            "Check the original file and wartime Navy register or signed commissioning papers before further namesake searches."),
    },
}

PINS = {
    (447,43):("131242","992","name_agrees",RES),
    (447,44):("250441","494","name_agrees",ENTRY),
    (447,46):("030543","137","name_agrees",ENTRY),
    (448,2):("220343","099","name_agrees",ENTRY),
    (448,5):("120143","050","name_agrees",ENTRY),
    (448,6):("311042","583","name_conflict",RES),
    (448,7):("220243","992","name_agrees",ENTRY),
    (448,21):("040242","316","name_agrees",ENTRY),
}
PAD = {(447,45),(448,4)}
MISSES = PAD|{(448,1),(448,8),(448,19)}
LITERAL = {
    (447,43):2,(447,44):1,(447,45):1,(447,46):1,
    (448,1):17,(448,4):1,(448,7):2,(448,9):1,(448,10):1,(448,11):15,(448,12):1,
    (448,18):6,(448,19):17,(448,21):19,(448,22):1,
}
RANKS = {(447,45):"LT",(448,20):"LT COL",(448,22):"Ensign"}
OCCS = {
    (447,43):("david-s-stern",914,"student"),
    (447,44):("floyd-l-stern",914,"unknown"),
    (447,46):("michael-f-stern",914,"unknown"),
    (448,2):("louis-stern-ii",915,"unknown"),
    (448,5):("henry-l-steuben",915,"unknown"),
    (448,7):("julian-steuer",915,"student"),
    (448,21):("john-a-stevens",915,"unknown"),
}
REFS = {(448,6):("strueber-index",),(448,13):("monitor","pulitzer"),
        (448,19):("film","order"),(448,20):("cia","aub","chronicle","journal","iowan","wrmea","frus")}


def verify(db,archive):
    rows=db.execute("""SELECT s.source_page,s.source_row_number,p.display_name,coalesce(s.rank_raw,''),
        coalesce(s.notes_raw,''),s.archive_location,s.source_record_id,p.person_id,p.identity_status,
        s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [x[:6] for x in rows]==[(pg,r,v[0],RANKS.get((pg,r),""),"","230/86/41/04")
                                    for pg,band in ROWS.items() for r,v in band.items()]
    assert len({x[7] for x in rows})==len(rows)==26
    assert all(x[8]==ROWS[x[0]][x[1]][1] for x in rows)
    assert [(x[9],x[12]) for x in rows if x[:2]==(448,2)]==[("Stern","II")]
    assert db.execute("""SELECT s.source_page,s.source_row_number,s.display_name FROM source_records s
        JOIN source_records a USING(serial_number_normalized)
        WHERE a.source_page=448 AND a.source_row_number=6 ORDER BY 1,2""").fetchall()==[
            (448,6,"James M Steuber"),(453,27,"James M Strueber")]
    plans,diag=plan(db,447,448,True)
    keys={x[6:8]:x[:2] for x in rows if x[6:8] in diag}
    assert set(keys.values())==PINS.keys()|MISSES
    assert {v for k,v in keys.items() if diag[k]["shared_identifier"]}=={(448,6)}
    assert {v for k,v in keys.items() if diag[k]["comparison_basis"]=="seven_digit_zero_padded_lead"}==PAD
    selected={n:[x for x in group if (x.source_record_id,x.person_id) in keys] for n,group in plans.items()}
    observed={}
    aliases={(448,2):"STERN LOUIS //",(448,6):"STUEBER JAMES M"}
    for card in _verified_scan(archive,{k:v for k,v in selected.items() if v},ARMY_BULK_SHA256)[0]:
        r=keys[card.source_record_id,card.person_id]
        assert r not in observed
        observed[r]=(card.entry_date_code,card.occupation_code,card.alignment,card.card_layout)
        if r in aliases:
            assert card.army_name==aliases[r]
    assert observed==PINS
    leads={}
    for i in (0,24):
        probes={f"{x[0]}/{x[1]}":NameProbe(tuple(_tokens(" ".join(filter(None,x[9:13])))),x[13],True) for x in rows[i:i+24]}
        leads.update(scan_name_leads_bounded(archive,probes))
    assert not any(v.saturated for v in leads.values())
    assert {k:len(v.leads) for k,v in leads.items() if v.leads}=={f"{p}/{r}":n for (p,r),n in LITERAL.items()}


def documents(old,page,prefix):
    index,army,tech,_=official()
    docs=[
        dict(index_doc(index,prefix,page,min(ROWS[page]),BOX),
             locator=f"Printed p. {page}, "+("rows 43–46" if page==447 else "rows 1–22")),
        dict(army,key=prefix+"army",locator="Box 745 exact, padded and initialized-name comparison; protected fields withheld"),
        dict(tech,key=prefix+"tech",locator="Physical PDF images 44–46; intake fields, civilian category and layout"),
        dict(prior_item(old,"sources",f"army-codes-b{914 if page==447 else 915}"),key=prefix+"code"),
    ]
    if page==447:
        return docs
    docs.append(dict(index_doc(index,prefix,453,27,755),key=prefix+"strueber-index",
                     locator="Printed p. 453 row 27: separate James M. Strueber filing"))
    for k,key,locator in (
        ("cia","cia-harley-stevens-b915","Physical image 6; identifies Harley Stevens's Chungking OSS command"),
        ("aub","aub-harley-stevens-b915","Physical image 66, In Memoriam II; text closely parallels the San Francisco obituary"),
        ("chronicle","sfgate-harley-stevens-b915","Paragraphs describing the firm's client assignment, wartime service and 1947 oil-company departure"),
    ):
        d=prior_item(old,"sources",key)
        docs.append(dict(d,key=prefix+k,locator=locator))
    for key,url,title,creator,repo,date,locator,quality in (
        ("journal","https://www.jstor.org/stable/3022725","Business and Politics in China","Harley Stevens","Far Eastern Survey","1946-09-25",
         "Article metadata only; the contemporaneous newspaper describes the editor's note",C),
        ("iowan","https://dailyiowan.lib.uiowa.edu/DI/1946/di1946-09-29.pdf#page=2",
         "Postwar China: Associated Press report on Harley Stevens's article","James D. White","The Daily Iowan / University of Iowa Libraries",
         "1946-09-29","Image 2, Associated Press column, describing the author and his postwar oil-company work",C),
        ("wrmea","https://www.wrmea.org/1987-august/personality-georgiana-stevens.html","Personality: Georgiana Stevens",None,
         "Washington Report on Middle East Affairs","1987-08","Opening paragraphs give Harley C. Stevens and San Francisco legal work",C),
        ("frus","https://history.state.gov/historicaldocuments/frus1951v05/d119","Foreign Relations of the United States, 1951, vol. V, doc. 119",
         "U.S. Department of State","U.S. Department of State, Office of the Historian","1951-04-09",
         "Participants and opening paragraphs identify the postwar Aminoil affiliation, not pre-OSS work",A),
        ("monitor","https://www.marybakereddylibrary.org/research/podcast/65-the-christian-science-monitor-in-moscow/",
         "The Monitor in Moscow","The Mary Baker Eddy Library","The Mary Baker Eddy Library",None,
         "Episode 65, correspondent context; no OSS filing identifier",B),
        ("pulitzer","https://www.pulitzer.org/winners/edmund-stevens","Edmund Stevens, The Christian Science Monitor",None,
         "The Pulitzer Prizes","1950","International Reporting award; postwar identity context only",B),
        ("film","https://unwritten-record.blogs.archives.gov/2014/09/09/the-first-d-day-documentary/","The First D-Day Documentary",
         "Steve Greene","National Archives and Records Administration","2014-09-09",
         "Narrative on Army filmmaker George Stevens and attached original orders",B),
        ("order","https://unwritten-record.blogs.archives.gov/wp-content/uploads/sites/6/2014/09/dday-2-s.jpg",
         "Special Photographic Coverage","Supreme Headquarters Allied Expeditionary Force","National Archives and Records Administration",None,
         "RG 331, Public Relations Division, folder 334; order names George C. Stevens, Signal Corps; protected fields withheld",A),
    ):
        docs.append(source(prefix+key,url,title,creator,repo,date,locator,quality))
    return docs


def roles(page,r):
    if (page,r) not in OCCS:
        return []
    when=historical_entry_date(PINS[page,r][0])
    if (page,r)==(447,43):
        return [result("army-org","Enlisted Reserve Corps","Enlisted Reserve Corps intake","military_assignment","high",A,
                       "Dated Reserve record; active duty reporting date unknown",OPEN,
                       f"The matching Enlisted Reserve Corps card is dated {when}.",
                       "Neither the active reporting date nor the first posting or OSS assignment is established.",
                       ("army","tech"),start=when)]
    return [result("army-org","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
                   "Dated Army intake record; first OSS assignment unknown",OPEN,
                   f"The matched Army intake card is dated {when}.",
                   "The card dates Army intake, not the end of education or a civilian job and not the first OSS appointment.",
                   ("army","tech"),start=when)]


def revise(b,old,page,prefix):
    def edit(table,key,**changes):
        b[table].append(dict(prior_item(old,table,key),**changes))
    def links(*keys,context=()):
        return [dict(source_key=prefix+k) for k in keys]+[
            dict(source_key=prefix+k,support_type="context_only") for k in context]

    for (p,r),(stem,batch,kind) in OCCS.items():
        if p!=page:
            continue
        date=historical_entry_date(PINS[p,r][0])
        edit("affiliations",f"{stem}-occupation-b{batch}",relationship_type=kind,end_date=None,
             date_precision=f"Army card dated {date}; civilian dates and employer unstated",research_notes=ROWS[p][r][6])
        edit("claims",f"occupation-{stem}-b{batch}",evidence_excerpt=None,
             temporal_assessment="The dated Army field does not establish when a job or schooling ended, or the OSS sequence.",
             sources=links("army","code",context=("tech",)))
    if page!=448:
        return
    edit("affiliations","harley-stevens-standard-oil-b915",organization_key=P+"socal",
         role_title="Law-firm assignment to an oil-company client",occupation="attorney",
         relationship_type="professional_affiliation",claim_confidence="medium",publication_status="publish_qualified",
         source_quality=C,immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,
         start_date=None,end_date=None,date_precision="Client assignment reported before wartime OSS; employment dates unknown",
         research_notes=OIL)
    edit("claims","immediate-harley-stevens-standard-oil-b915",claim_type="other_pre_oss_affiliation",
         claim_text="Harley C. Stevens is reported to have worked on a Standard Oil Company of California assignment through his law firm before his OSS service.",
         evidence_excerpt=None,evidence_paraphrase=OIL,identity_match_assessment=HARLEY,
         match_notes="The named client work is reported before his OSS service. The evidence does not date a direct company appointment.",
         temporal_assessment="Retrospective sequence supports earlier client work, not the last civilian employer or immediate predecessor.",
         claim_confidence="medium",source_quality=C,publication_status="publish_qualified",
         sources=links("chronicle",context=("aub","iowan","cia")))
    edit("claims","last-civilian-harley-stevens-standard-oil-b915",publication_status="rejected",claim_confidence="unresolved",
         claim_text="The earlier interpretation that Standard Oil was the last civilian employer is not established by the reviewed sources.",
         evidence_excerpt=None,evidence_paraphrase=OIL,identity_match_assessment=HARLEY,
         match_notes="The published earlier client affiliation is separate; this rejected interpretation is retained for audit.",
         temporal_assessment="The 1946 oil-company association and 1947 departure do not prove direct employment just before OSS.",
         sources=links("chronicle","iowan",context=("aub","frus")))
    edit("affiliations","harley-stevens-pillsbury-b915",organization_key=P+"pillsbury",source_quality=C,
         date_precision="Earlier San Francisco law-firm work, dates unstated",
         research_notes="The named law firm is documented as earlier work. The last civilian employer and first OSS appointment remain undated.")
    edit("claims","earlier-harley-stevens-pillsbury-b915",evidence_excerpt=None,source_quality=C,
         evidence_paraphrase="The Chronicle names the San Francisco law firm; the 1987 profile corroborates his legal work and complete initialized name. The AUB memorial closely repeats the firm and client wording.",
         identity_match_assessment=HARLEY,
         temporal_assessment="Earlier direct legal employment; neither the final civilian employer nor the exact end date is established.",
         sources=links("chronicle",context=("wrmea","aub","cia")))
    edit("claims","identity-harley-c-stevens-b915",evidence_excerpt=None,identity_match_assessment=HARLEY,match_notes=HARLEY,
         evidence_paraphrase=HARLEY,temporal_assessment="Service in Chungking is supported; no original intake or first transfer date.",
         sources=links("cia","iowan",context=("wrmea","index")))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old=[load_old(f) for f in OLD]
    orgs=[existing_org(db,P+key,oid) for key,oid in (
        ("army-org",ARMY_ID),("socal","656018b6-ac9c-5305-acee-2e630a6ee0e9"),
        ("pillsbury","8f0d10e1-e388-5573-9968-29ac98c77c18"))]
    base={}
    for page,rows in ROWS.items():
        prefix=f"{P}p{page}-"
        cases={r:(v[0],BOX,v[2],v[3],v[4],v[5],None,v[6],f"Box {BOX}: {v[7]}",
                  ("army",*REFS.get((page,r),()),*(("tech","code") if (page,r) in OCCS else ())),roles(page,r))
               for r,v in rows.items()}
        b=assemble(db,started,completed,documents(old,page,prefix),[],cases,prefix=prefix,page=page,access_date=DATE,
                   reviewer="Before OSS Box 745: index, Army and documentary review; separate client work from payroll")
        for a in b["affiliations"]:
            if a["organization_key"]:
                a["organization_key"]=P+a["organization_key"][len(prefix):]
        next(d for d in b["sources"] if d["key"]==prefix+"code")["access_date"]=prior_item(
            old,"sources",f"army-codes-b{914 if page==447 else 915}")["access_date"]
        for r,u,a in zip(rows,b["person_updates"],b["research_attempts"],strict=True):
            v=rows[r]
            a.update(query_text=f'"{v[0]}": printed p. {page} row {r}; bounded Army and paired name review, '
                     "civilian dates and source checks where applicable.",
                     query_variant_type="box745_documentary_review",rejection_reasons=v[6],
                     candidate_sources_rejected=int((page,r) in {
                         (447,43),(447,45),(448,1),(448,4),(448,6),(448,7),(448,9),(448,10),(448,11),
                         (448,12),(448,13),(448,14),(448,15),(448,18),(448,19),(448,20),(448,21),(448,22)}))
            u["archival_review_priority"],=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",
                                                       (u["person_id"],)).fetchone()
            if (page,r) in OCCS or (page,r)==(448,20):
                # Prior codebook reading or metadata-only journal pointer.
                a["sources_reviewed"]-=1
        revise(b,old,page,prefix)
        for k,v in b.items():
            if isinstance(v,list):
                base.setdefault(k,[]).extend(v)
            else:
                base[k]=v
    base.update(bundle_version=P+"v1",organizations=orgs)
    EvidenceBundle.model_validate(base)
    return base


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str),("output",Path)):
        parser.add_argument("--"+field,type=kind,required=field!="output",default=OUT if field=="output" else None)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
