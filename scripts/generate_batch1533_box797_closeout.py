"""Review Box 797 without merging same-name cross-box filings or undated leads."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import AMB, DONE, Q, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOCATION, DATE, P = 797, "230/86/42/04", "2026-12-07", "b1533-box797-"
OUT = ROOT / f"research/evidence-box797-closeout_batch-1533_{DATE}.json"
OLD = ("evidence-page479-melchiore-valeriano-to-william-van-cleef-review_batch-977_2026-10-30.json",
       "evidence-page479-william-van-cleef-to-samuel-van-hyning-review_batch-978_2026-10-30.json",
       "evidence-page480-elizabeth-van-kuyk-to-robert-vance-review_batch-979_2026-10-30.json")
VALVIS = ("The protected May 1943 Army card agrees on the distinctive name, and the individual's 1944 OSS memorial "
          "entry independently corroborates the wartime identity. The Army code is a driver category, not a named firm or "
          "civilian work date. Neither record establishes a specific assignment immediately before OSS.")
ALBERT = ("The comparison-only zero-padded Army field returned the same initialized name in September 1943. "
          "The original seven-digit notation and the printed Sergeant grade need a signed cross-reference. The Army card "
          "is a sailor/deckhand civilian category, not a named ship, naval assignment, employer or dates of work.")
ARCHBOLD = ("TIME records Cue promotion by 1939; paragraph 13 of the published court findings dates the corporate "
            "treasurership from September 1937 to September 1942 and the presidency from March 1944. The 1945 masthead "
            "independently credits him as president. Archival reporting places him in OSS by March 1945; no first appointment "
            "date or evidence of a direct transfer from the newspaper has been established.")
MICHELINE = ("The contemporaneous Williams Bay school publication and Chicago finding aid support Micheline Van Biesbroeck's "
             "earlier schooling. The unusual name is a probable expansion of the printed, truncated spelling. Neither source "
             "independently links that student to an OSS appointment or a paid role.")
FRANK = ("The protected September 1942 reserve observation records a technician category, not an employer or dates of work. "
         "Another literal Army entry and an obituary for a similar initialized serviceman do not independently identify the "
         "same OSS filing or prove that a particular wartime unit preceded OSS.")
CLEEF = ("Two adjacent filings print the same initialized name but different box numbers. The Box 797 filing has no "
         "eligible independent Army match, and no signed cross-reference links either filing to the same person or an earlier workplace.")
VANASSE = ("A retrospective catalogue attributes papers from Fort Benning to a person of the exact initialized name "
           "and describes an OSS connection. Its description does not show a signed personnel bridge or date the Fort Benning "
           "material relative to OSS. The exact Army comparison missed; other same-name wartime references do not close the gap.")
VALUSIS_REVIEW = ("Aloyzas Valušis is a candidate based on the initial, surname and wartime U.S. context. The Lithuanian "
                  "encyclopedia and the 1943 émigré paper document the candidate's own earlier career and contemporary activity. "
                  "No independent signed link identifies him as the person in the unnumbered OSS filing; not published as a match.")

ROWS = {
    (479,9):row("A Valusis","The initial and surname do not independently resolve this unnumbered filing. A plausible wartime biographical lead has no signed OSS cross-reference.","Find the full signature and a contemporaneous individual OSS or allied-service record.",status=ID),
    (479,10):row("Marcos Valvis",VALVIS,"Request the signed prior-work and first wartime posting records; avoid assigning a particular carrier from an intake category.",prior=H,old=OCC,status=DONE),
    (479,11):row("William L Van Alen","The architect is an exact-initial namesake, not an independently matched OSS person. His building credits cannot establish earlier work for this filing.","Require a signed wartime connection and a second identity corroborator.",prior=AMB,status=ID),
    (479,12):row("Greta Van Antwerp","Exact and Antwerpen variant results do not securely tie a wartime or civilian role to the unnumbered filing.","Find the literal signed name and separately corroborated prior appointment."),
    (479,13):row("Gerhard P Van Arkel","Dutch and American same-surname leads do not establish this initialized person's earlier employer or nationality.","Check the signed full name and a dated government, military or civilian role."),
    (479,14):row("Ruth B Van Arkel","No independently linked earlier workplace was located. Do not borrow the career or nationality of another Van Arkel.","Confirm the signed middle name, wartime appointment and dated earlier work."),
    (479,15):row("Albert H Van Arsdale",ALBERT,"Verify the original field type, signed Army linkage and the actual earlier employer independently.",identity=Q,status=ID),
    (479,16):row("Douglas W Van Arsdale","Same-surname Army and civilian leads do not date work for this filing. Albert's protected observation is not Douglas's.","Find signed name and two independent identity corroborators."),
    (479,17):row("Charles J Van Bergen","No independent wartime or employment document securely links the precise initialized name to this filing.","Find the signed earlier-employment statement and first appointment."),
    (479,18):row("Archbold Van Beuren",ARCHBOLD,"Locate first OSS duties or appointment and an individual payroll record before claiming immediate employment.",prior=H,old=DONE),
    (479,19):row("Micheline Van Biesbroec",MICHELINE,"Find a signed OSS bridge for the probable longer spelling and an independently dated earlier position.",prior=Q,status=ID),
    (479,20):row("Cornelius C Van Boecop","The Dutch colonial aviation namesake has no independent link to the initialized OSS filing. No prior aviation employer is assigned.","Check signed spelling and wartime records before linking the person to an airline or colonial institution.",prior=AMB,status=ID),
    (479,21):coded("Frank Van Brunt",FRANK,"Find a signed work statement and first active Army posting; do not attach the alternative literal card."),
    (479,24):row("William R Van Cleef",CLEEF,"Examine both separately indexed jackets and any signed references before assigning identity, employer, or dates.",prior=AMB,status=ID),
    (479,25):row("Richard L Van Cleve","The clipped move note does not establish a destination or connect him to the adjacent Van Cleef or Thomas Van Cleve filings.","Find the original written relocation reference and signed previous work."),
    (480,22):row("Robert J Vanasse",VANASSE,"Find dated signed Army or OSS orders and verify the catalogue attribution before interpreting the Fort Benning period.",prior=AMB,identity=Q,status=ID),
}
PINS={(479,10):("name_agrees","1943-05-13","736",ENTRY),(479,15):("name_agrees","1943-09-26","948",ENTRY),
      (479,21):("name_agrees","1942-09-26","066",RES)}
LITERAL={(479,10):1,(479,15):1,(479,21):2}
FIELDS={(479,15):("Sgt",""),(479,25):("","? Move t"),(480,22):("S/Sgt","")}


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old=[load_old(n) for n in OLD]
    idx,army,tech,codes=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=479",archival_identifier="RG 226, Entry A1-224, Box 797",
               locator="Printed pp. 479/9–21 and 479/24–25, plus 480/22; adjacent Box 798 Van Cleef remains separate."),
          dict(army,key=P+"army",locator="Scoped protected exact/padded and literal comparison; protected numbers withheld."),
          dict(tech,key=P+"tech",locator="Army intake/reserve card field and date semantics."),
          dict(codes,key=P+"codes",locator="Historical civilian-status classes, not dated jobs.")]
    for k,key in {
        "time":"time-archbold-van-beuren-cue-b977","crec":"congressional-record-archbold-van-beuren-b977",
        "chicago":"uchicago-van-biesbroeck-finding-aid-b977","bay":"bay-leaves-micheline-van-biesbroeck-b977",
    }.items():
        d=dict(prior_item(old,"sources",key),key=P+k)
        if k=="crec":
            d.update(stable_url=d["stable_url"]+"#page=6",locator="Printed p. 6688, dated wartime leadership reference; excludes surrounding allegations.")
        docs.append(d)
    for k,url,title,creator,publisher,date,loc,q in (
        ("cue","https://transcription.si.edu/projects/nmaahc/15360/NMAAHC-2013_46_25_274_1_004/view",
         "Cue, 1945: masthead", "Cue Publishing Co., Inc.","Smithsonian Transcription Center / NMAAHC","1945",
         "Object NMAAHC-2013_46_25_274_1_004; printed company masthead names president; not a start date.",A),
        ("court","https://openjurist.org/22/tcm/1428/van-beuren-v-commissioner-4812621",
         "Van Beuren v. Commissioner, 22 TCM 1428","United States Tax Court","OpenJurist","1963",
         "Findings of fact, paragraph 13: officer terms and board appointment; private financial details not used.",A),
        ("diamond","https://psiu.org/wp-content/uploads/2023/05/Diamond-of-Psi-Upsilon-1946-1.-Vol032-Num2-Jan.pdf#page=8",
         "The Brothers Keep of the Delta Delta","Archbold van Beuren","The Diamond of Psi Upsilon","1946-01",
         "PDF image 8; byline and editor's introduction identify college cohort and Cue role.",B),
        ("previews","https://www.newyorker.com/magazine/1956/11/17/the-third-most-important-day",
         "The Third Most Important Day",None,"The New Yorker","1956-11-17",
         "Founding account names Van Beuren among the directors; no salary or final date asserted.",C),
        ("valvis","https://uswarmemorials.org/html/people_details.php?PeopleID=24835",
         "Valvis Marcos: Greek Operational Group memorial",None,"United States War Memorials",None,
         "Individual entry, wartime group and 1944 service; no civilian employer.","D_correlative_or_secondary"),
        ("vas","https://docs.prod-indb.io/2025/06/22/112908_5670961_76ea3d7700e2e896f22afded38af47da.pdf#page=5",
         "Drouot sale catalogue results, 21 June 2025: Vanasse portfolio",None,"Gazette Drouot / auction catalogue","2025-06-21",
         "PDF image 5; catalogue attribution includes exact initialized name and Fort Benning; chronology not given.","D_correlative_or_secondary"),
        ("valusis","https://www.vle.lt/straipsnis/aloyzas-valusis/","Aloyzas Valušis",None,
         "Visuotinė lietuvių enciklopedija",None,"Candidate biographic context only; no independent OSS match.",B),
        ("draugas","https://www.draugas.org/archive/1943_reg/1943-03-31-DRAUGASw-i7-8.pdf#page=2",
         "Draugas, 31 March 1943: N.Y. Lithuanian Council announcement",None,"Draugas","1943-03-31",
         "PDF image 2; period reference to an initialized candidate, no OSS appointment.",C),
    ):
        docs.append(source(P+k,url,title,creator,publisher,date,loc,q))
    orgs=[]
    for key,name in (("publication","Cue magazine"),("williams","Williams College"),("previews","Previews, Inc.")):
        oid,=db.execute("SELECT organization_id FROM organizations WHERE canonical_name=?",(name,)).fetchone()
        orgs.append(existing_org(db,P+key,oid))
    orgs.extend([
        existing_org(db,P+"army-org","28a26f92-78af-5a1a-9c09-a843eb5975b4"),
        dict(key=P+"cue-org",canonical_name="Cue Publishing Co., Inc.",historical_name="Cue Publishing Co., Inc.",
             aliases=["Cue, Inc."],organization_type="publisher",sector="journalism_and_media",country="United States",
             normalization_notes="Corporate publisher in court findings and masthead; distinct from Cue magazine, its publication."),
    ])
    additions={
        (479,10):[
            result("army-org","United States Army","Army entrant","military_assignment","high",A,
                   "May 1943 Army entry; 1944 published wartime group observation.",EARLY,
                   "The protected record documents Army entry in May 1943, before the memorial's documented 1944 OSS context.",
                   "Neither source supplies a specific immediate pre-OSS unit, departure date, or civilian employer.",
                   ("army",),("valvis",),start="1943-05-13"),
        ],
        (479,15):[
            result(None,None,"Sailors and deckhands category (Army-card candidate)","unknown","medium",A,
                   "September 1943 intake observation; not an occupation start or end date.",OPEN,
                   "A zero-padded Army comparison returns this category for the same initialized name.",
                   "The comparison is only a lead and does not identify a named job or prove the Army and OSS files are the same.",
                   ("army","codes"),("tech",)),
        ],
        (479,18):[
            result("cue-org","Cue, Inc.","Corporate treasurer","professional_affiliation","high",A,
                   "21 September 1937–25 September 1942; no transfer date or pay inferred.",EARLY,
                   "The court's findings date Van Beuren's term as treasurer of the corporation.",
                   "The corporate title and Cue promotion are not evidence of the exact final employment before OSS.",
                   ("court",),("time","cue"),start="1937-09-21",end="1942-09-25"),
            result("previews","See-It-First Bureau, later Previews","Founding director","professional_affiliation","high",C,
                   "Early 1930s, in the account of the company's founding; dates of later active service unstated.",EARLY,
                   "The retrospective account identifies Van Beuren among the original directors of the real-estate venture.",
                   "A corporate board role is not proof of an employer or subsequent paid work.",
                   ("previews",),("time",)),
            result("williams","Williams College","College student","student","high",B,
                   "College context corroborated by class-of-1927 chapter byline; no degree or precise dates asserted.",EARLY,
                   "TIME identifies his Williams college connection, and his fraternity byline independently identifies his college cohort.",
                   "The sources corroborate an educational association, not degree conferral or employment.",
                   ("time","diamond"),location=("Williamstown","Massachusetts","United States")),
        ],
    }
    refs={(479,9):("valusis","draugas"),(479,10):("valvis",),(479,18):("time","crec","cue","court","diamond","previews"),
          (479,19):("chicago","bay"),(480,22):("vas",)}
    scope=set(PINS)|set(LITERAL)|{(480,22)}
    batch=None
    for page in (479,480):
        cases={r:(v[0],BOX,v[2],1,v[3],v[4],["Micheline Van Biesbroeck"] if (pg,r)==(479,19) else None,
                  v[5],f"Box 797: {v[6]}",(("army","tech","codes") if (pg,r) in scope else ())+refs.get((pg,r),()),additions.get((pg,r),[]))
               for (pg,r),v in ROWS.items() if pg==page}
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                      reviewer="Before OSS: Box 797 publishing offices, Army comparisons and unresolved cross-box names")
        if batch is None:
            batch=part
        else:
            for key in ("affiliations","claims","person_updates","research_attempts"):
                batch[key].extend(part[key])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def cite(key,statement,timing,support,context=(),**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=statement,match_notes=statement,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context],**fields)

    for r,slug in ((10,"marcos-valvis"),(21,"frank-van-brunt")):
        note=ROWS[479,r][5]
        timing="The Army card dates intake or reserve enrollment, not civilian work."
        amend("affiliations",f"{slug}-occupation-b977",relationship_type="unknown",start_date=None,end_date=None,
              pre_oss_temporal_basis=OPEN,date_precision=timing,research_notes=note)
        cite(f"occupation-{slug}-b977",note,timing,("army","codes"),("tech",),claim_type="occupation")
    cite("identity-marcos-valvis-army-b977",VALVIS,"Army intake in May 1943 and documented wartime work in 1944 do not date a civilian job.",
         ("index","army","valvis"))
    amend("affiliations","archbold-van-beuren-cue-b977",organization_key=P+"publication",start_date=None,end_date=None,
          date_precision="Promotion reported in August 1939; exact role start and end unstated.",research_notes=ARCHBOLD)
    cite("identity-archbold-van-beuren-b977",ARCHBOLD,"The corporate presidency and published OSS duty overlap in the record; transfer not shown.",
         ("index","time","crec","court"),("cue","diamond"))
    cite("other-archbold-van-beuren-cue-b977","Van Beuren participated in promoting Cue by August 1939.",
         "The publication promotion is separate from the corporate treasurer role and the later presidency.",("time",),("court","cue"))
    cite("identity-micheline-van-biesbroeck-b977",MICHELINE,"The school role is dated; the OSS bridge is not established.",("index","bay","chicago"))
    for pos,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[pos]
        if status==ID or pos in {(479,10),(479,18)}:
            u["archival_review_priority"]="high"
        a.update(key=f"{P}attempt-{pos[0]}-{pos[1]}",query_variant_type="box797_documentary_review",
                 query_text=f'"{name}": Box 797 p. {pos[0]}/{pos[1]}; wartime identity, earlier work, contemporary and institutional records.',
                 rejection_reasons=note,candidate_sources_rejected=int(status==ID or pos==(479,21)))
        if pos==(479,9):
            a.update(research_notes=f"{note} {VALUSIS_REVIEW}",rejection_reasons=VALUSIS_REVIEW)
        if pos==(480,22):
            batch["claims"].append(dict(key=P+"identity-vanasse",person_id=u["person_id"],claim_type="identity",
                claim_text=VANASSE,evidence_paraphrase=VANASSE,identity_match_assessment=VANASSE,match_notes=VANASSE,
                temporal_assessment="Undated catalogue reference is not a pre-OSS assignment chronology.",
                source_quality="D_correlative_or_secondary",claim_confidence="medium",publication_status="publish_qualified",
                sources=[dict(source_key=P+"index"),dict(source_key=P+"vas")]))
    cleef=db.execute("""SELECT s.box_number,l.person_id FROM source_records s JOIN person_source_links l USING(source_record_id)
        WHERE s.source_page=479 AND s.source_row_number IN (23,24) AND s.display_name='William R Van Cleef'
        ORDER BY s.source_row_number""").fetchall()
    if [r[0] for r in cleef]!=[798,797] or len({r[1] for r in cleef})!=2:
        raise ValueError("The two cross-box Van Cleef filings no longer match the review.")
    EvidenceBundle.model_validate(batch)
    verify_cohort(db,archive,box=BOX,location=LOCATION,printed={pos:PrintedRow(v[0],v[1],*FIELDS.get(pos,("",""))) for pos,v in ROWS.items()},
                  pinned=PINS,literal=LITERAL,padded_matches=frozenset({(479,15)}),exact_misses=frozenset({(480,22)}))
    return batch


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-archive",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    cli.add_argument("--output",type=Path,default=OUT)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
