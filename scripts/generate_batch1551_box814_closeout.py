"""Audit Box 814 against Army, court, and French resistance evidence."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import re
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import DONE, F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, DATE, LOCATION, P = 814, "2026-12-07", "230/86/42/07", "b1551-box814-"
OUT = ROOT / f"research/evidence-box814-closeout_batch-1551_{DATE}.json"
OLD = ("evidence-page489-wallace-to-walsh-review_batch-997_2026-11-03.json",
       "evidence-page489-walsh-to-walters-review_batch-998_2026-11-03.json")
EMP = "verified_employer_found"

WARRACK = ("The distinctive indexed name agrees with the fraternity memorial, Indiana court opinion and "
           "NSA catalog of his 1944 Third Army report. Purdue and Harvard were educational. The memorial names "
           "Standard Oil Company in China without identifying its legal subsidiary, and the 1943 opinion corroborates "
           "the Indianapolis law firm under its wartime name. Neither the court date nor the Army report fixes his "
           "leave date or tells when he undertook OSS duty.")
WALLER = ("The CIA interview introduction identifies John H. Waller’s direct transfer from State to OSS in 1944. "
          "The full-name biographical entry dates his Michigan degree to 1946 and the unspecified banking work "
          "after college. Neither is assigned as a pre-OSS role, and the State title and start date remain unverified.")
WALON = ("The rare exact name, French context, French archive cross-reference and dated historical compilation "
         "agree with the indexed French filing. The compilation places Michel Walon in an OSS wartime radio role. "
         "The individual archival jackets and accession order have not been inspected; the wartime role does not "
         "determine his earlier occupation or posting.")
HELEN = ("The journalism alumni publication confirms the Wallin name in a candidate's married-name record; "
         "an obituary describes an OSS role. Neither provides a signed index bridge or independent wartime "
         "corroboration. Do not publish the candidate's education as a fact about this filing.")
PAUL = ("The concordant October 1941 Army observation predates formal OSS establishment. It supplies an earlier Army "
        "entry and a general office-clerk category, not an employer or the immediate predecessor to OSS.")
ROBERT = ("The concordant February 1942 Army observation predates formal OSS establishment. The earlier Army entry "
          "and the railroad/car-shop category are distinct. The printed sergeant grade does not establish rank at intake, "
          "and the Army card does not identify a railroad employer, posting or OSS transfer.")

ROWS = {
    (489,8): row("Paul J Wallace",PAUL,"Find the earlier clerk employer and the initial duty, COI and OSS papers.",
                 prior=F,old=OCC,status=DONE),
    (489,9): row("Paul Kimball Wallace","A full-name wartime Navy obituary is a lead, not independent proof of the indexed OSS identity or the earlier job.",
                 "Compare signed service and personnel records before assigning Navy or civilian work.",status=ID),
    (489,10): row("Robert E Wallace",ROBERT,"Verify first unit, assignment or OSS orders and named railroad or other civilian employer.",
                  prior=F,old=OCC,status=DONE),
    (489,11): row("Sherman L Wallace","A 1946 university record cannot establish a wartime identity or earlier employer by itself.",
                  "Find a dated pre-OSS appointment and independent signature or wartime corroborator.",status=ID),
    (489,12): row("Warrack Wallace",WARRACK,"Read the original OSS jacket and SRH-108; seek earlier corporate records or a signed role for the China appointment.",
                  prior=H,old=EMP),
    (489,13): row("Maurice Gene Wallen","The protected comparison missed. Full-name and spelling variants do not establish a dated civilian and wartime link.",
                  "Check the original protected field and signed spelling."),
    (489,14): row("Victor Wallen","One literal Army observation does not independently distinguish people under Wallen and close variants.",
                  "Confirm a signed expanded name and two dated identifiers.",status=ID),
    (489,15): row("Clarence V Wallenberg","The initialized name and prominent same-surname records do not identify this individual or document his employment.",
                  "Verify spelling, signature and dated earlier work without assuming a family relationship."),
    (489,16): row("John Henry Waller",WALLER,"Find the State Department appointment and original 1944 transfer order, and check for any earlier civilian job.",
                  prior=H,old=EMP),
    (489,17): row("Mabel Aclydia Waller","The distinctive expanded name and spelling variants do not yield a dated work-to-OSS bridge.",
                  "Find the original personnel jacket and check the transcription of Aclydia."),
    (489,18): row("Helen Wallin",HELEN,"Find wartime personnel or institutional evidence tying the indexed filing to the documented candidate.",status=ID),
    (489,19): coded("Jack H Wallin","The August 1942 protected Army match supplies a general industry-clerk category, not a company or job dates.",
                    "Find a signed employer or directory and establish earliest duty.",prior=F),
    (489,20): row("Sophia A Wallon","The initialized name and variants do not establish earlier work. The adjacent French Walon filing does not corroborate this person.",
                  "Check the original signed spelling and dated appointment."),
    (489,21): row("Michel Walon",WALON,"Request comparison of GR 16 P 600602, GR 28 P 4 171/87, NARA M1623 and Box 814 for the signed first assignment and previous work.",
                  identity=H),
    (489,23): row("Emily A.T. Walsh","Punctuation and expanded-initial discovery did not produce independent evidence of an earlier workplace for this filing.",
                  "Read the signed expansion of the initials and dated civilian history."),
    (489,24): row("James B Walsh","Ten literal Army results do not identify the unnumbered filing or corroborate earlier work.",
                  "Require a signed expansion and two independent identity markers.",status=ID),
    (489,25): row("James D Walsh","The padded comparison missed. Eight same-name Army observations do not bridge the shortened field.",
                  "Check the original field and independently dated work.",status=ID),
    (489,26): coded("John P Walsh","The June 1942 protected record supplies a machinist category. The capped literal search is not corroboration for any named workshop.",
                    "Find the signed machinist employer and first posting or transfer.",prior=F),
    (489,27): row("Louis A Walsh Jr.","The indexed captain and postwar-order namesake are not linked by signed rank, branch or service evidence.",
                  "Confirm suffix, branch and dated commission or posting.",status=ID),
    (489,28): row("Lucille B Walsh","Initialized and variant names did not establish an independent wartime and dated work bridge.",
                  "Check the signed name and records of prior employment."),
    (489,29): row("Margaret E Walsh","Same-name civilian and wartime leads do not provide enough corroboration to assign an earlier job.",
                  "Recover expanded name and independent dated records.",status=ID),
    (489,30): row("Matilda R Walsh","The distinctive initialized name did not lead to a corroborated wartime appointment or earlier work.",
                  "Find the signed name and recruiting or employment statement."),
    (489,31): row("Richard L Walsh","Ten literal Army results and a different-field casualty candidate do not locate the indexed person.",
                  "Require two independently matching identifiers; keep Richard T separate.",status=ID),
    (489,32): row("Richard T Walsh","Eight literal observations give no independent identity bridge to this filing or employment.",
                  "Verify signed middle name and earlier work independently of Richard L.",status=ID),
    (489,33): row("Rutherford T Walsh","The padded comparison missed; the first-lieutenant grade and rare name did not independently establish earlier work.",
                  "Find the original commission, protected field and signed earlier job.",status=ID),
    (489,34): row("Thomas J Walsh Jr.","The protected comparison missed. Sixteen literal name observations do not independently verify this suffix-bearing filing.",
                  "Compare exact signature and protected field before assigning any earlier occupation.",status=ID),
    (489,35): row("William B Walsh","Nine literal observations and a later physician namesake do not establish the earlier identity or civilian profession.",
                  "Seek the signed wartime identity and dated prior work.",status=ID),
    (489,36): row("William F Walsh","Twenty-nine literal observations and a same-name Army lead lack a signed bridge to this filing.",
                  "Confirm a protected link or two independent matching identifiers.",status=ID),
    (489,37): row("Edmond S Walstrum","A theatrical alias lead is secondary and not independently tied to this index entry. It supplies no accepted earlier employer.",
                  "Look for an original full signature, alias evidence and a dated role."),
    (489,38): row("Austin Walter","Reversed name-order and modern candidates do not establish a signed wartime identity or earlier occupation.",
                  "Verify original name order and find dated corroboration."),
    (489,39): coded("Billy H Walter","The protected March 1943 observation supplies a broad driver category, not a named operator, route or job dates.",
                    "Check the earlier driving employer and signed military assignment.",prior=F),
    (489,40): row("Hugh T Walter","One literal Army observation and a directory lead lack independent corroboration of this filing.",
                  "Check signed full name, locality or unit and dated earlier work.",status=ID),
    (489,41): row("Martin J Walter","The reversed-name directory lead does not link to this filing or substantiate the indexed individual's earlier occupation.",
                  "Find the signed identity and earlier paid work."),
    (489,42): row("Robert B Walter","The printed Naval Reserve rating establishes an indexed personnel category. Three Army literals do not identify the naval appointment or earlier employment.",
                  "Check Navy appointment and muster records for age, unit and dated earlier work.",status=ID),
    (490,3): row("Curt Waltheim","The printed name and incomplete move annotation are not an identity bridge. A famous similar name is not accepted.",
                 "Read the original jacket and any signed archive cross-reference before expanding or correcting the name."),
}

PINS = {(489,r):("name_agrees",date,code,ENTRY) for r,date,code in (
    (8,"1941-10-06","105"),(10,"1942-02-18","579"),(19,"1942-08-04","118"),
    (26,"1942-06-25","475"),(39,"1943-03-30","736"),
)}
LITERALS = {(489,r):n for r,n in (
    (8,7),(10,36),(14,1),(19,1),(24,10),(25,8),(31,10),(32,8),(34,16),
    (35,9),(36,29),(39,1),(40,1),(42,3),
)}
EXACT = frozenset({(489,13),(489,34)})
PADDED = frozenset({(489,25),(489,33)})
SATURATED = frozenset({(489,26)})
FIELDS = {(489,10):("Sgt.",""),(489,21):("S/Lt.","French"),(489,27):("Capt.",""),
          (489,33):("1st Lt.",""),(489,42):("PhM 1/c","USNR"),(490,3):("","? Move t")}


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    count, = db.execute("SELECT notes_raw FROM source_records WHERE source_page=489 AND source_row_number=8").fetchone()
    if not re.fullmatch(r"ASN [0-9]{3}",count or ""):
        raise ValueError("Recheck the printed Paul J Wallace annotation.")
    fields = FIELDS|{(489,8):("",count)}
    verify_cohort(db,archive,box=BOX,location=LOCATION,
                  printed={pos:PrintedRow(v[0],v[1],*fields.get(pos,("",""))) for pos,v in ROWS.items()},
                  pinned=PINS,literal=LITERALS,exact_misses=EXACT,padded_misses=PADDED,saturated=SATURATED)
    old = [load_old(name) for name in OLD]
    idx,army,tech,codes = official()
    docs = [dict(idx,key=P+f"index-{p}",stable_url=idx["stable_url"]+f"#page={p}",
                 locator=f"Box 814 printed filings on PDF page {p}; protected fields withheld.") for p in (489,490)]
    docs += [dict(army,key=P+"army",locator="Protected Box 814 enlistment comparisons and bounded name probes."),
             dict(tech,key=P+"tech",locator="The date and civilian occupation fields do not record a job interval or OSS accessions."),
             dict(codes,key=P+"codes",locator="Code No. 30: broad civilian occupation instead of named employer."),
             dict(prior_item(old,"sources","phi-kappa-psi-wallace-b997"),key=P+"fraternity",
                  stable_url="https://phikappapsiarchive.com/wp-content/uploads/2012/03/1969-70_vol90_no1-4.pdf#page=59"),
             dict(prior_item(old,"sources","cia-waller-interview-b997"),key=P+"waller-interview")]
    for key,url,title,creator,publisher,date,locator,quality in (
        ("case1943","https://www.casemine.com/judgement/us/5914a28eadd7b0493469a423",
         "Department of Treasury v. International Harvester Co., 47 N.E.2d 150","Supreme Court of Indiana",
         "Indiana Reports (CaseMine transcription)","1943","Appearances: Warrack Wallace and the wartime law firm name.",A),
        ("firm","https://faegrebakerdaniels.wordpress.com/2014/01/04/faegre-baker-daniels-history/",
         "Faegre Baker Daniels History",None,"Faegre Baker Daniels","2014-01-04",
         "Firm history documents the Baker, Daniels, Wallace & Seagle name and return to Baker & Daniels in 1944.",B),
        ("third","https://www.nsa.gov/portals/75/documents/about/cryptologic-heritage/museum/national-cryptologic-museum-library-catalog.pdf#page=524",
         "National Cryptologic Museum Library Catalog",None,"National Security Agency",None,
         "SRH-108, Report on Assignment with the Third United States Army, August 15–September 18, 1944, Major Warrack Wallace.",A),
        ("waller-text","https://www.mohammadmossadegh.com/biography/john-waller/",
         "An Interview With John H. Waller: reading copy",None,"Studies in Intelligence (mirrored transcription)",None,
         "Interview introduction only; corroborates the text of the previously cited agency release, not a second independent biography.",A),
        ("waller-bio","https://www.encyclopedia.com/arts/educational-magazines/waller-john-h-1923-2004",
         "Waller, John H. 1923–2004",None,"Contemporary Authors (Encyclopedia.com)",None,
         "Education and career sections date the degree to 1946 and banking work after college.",C),
        ("shd16","https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_W.pdf#page=13",
         "Sous-série GR 16 P: dossiers administratifs de résistants, W","Service historique de la Défense",
         "Musée de la Résistance en ligne (inventory mirror)",None,"GR 16 P 600602: official inventory entry for Michel Walon.",A),
        ("shd28","https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/137b.pdf#page=170",
         "Sous-série GR 28 P 4: dossiers individuels","Service historique de la Défense",
         "Musée de la Résistance en ligne (inventory mirror)",None,"GR 28 P 4 171/87: Michel Walon, cross-references GR 16 P 600602.",A),
        ("walon-chronology","https://www.resistance-brest.net/IMG/pdf/infiltrations_en_francedec2024.pdf#page=195",
         "Historique des infiltrations en France, revision 110",None,"Résistance Brest","2024-12-31",
         "Image 195, August 1944 entries: names Michel Walon’s wartime radio role and cites both French dossier references.",C),
        ("wallin-iu","https://institutionalmemory.iu.edu/aimrest/api/core/bitstreams/9beb4b2c-2938-4b47-b8ee-1881f4d76fb9/content#page=14",
         "Newswire, fall 2004",None,"Indiana University School of Journalism","2004",
         "Alumni mention of Helen (Wallin) D’Amico, not wartime service documentation.",B),
    ):
        docs.append(source(P+key,url,title,creator,publisher,date,locator,quality))
    orgs = [existing_org(db,P+k,v) for k,v in (
        ("army","28a26f92-78af-5a1a-9c09-a843eb5975b4"),("purdue","8040e35f-6c27-5b7d-90ac-c15718c3ebfb"),
        ("harvard","3d1888ab-d78e-5a6c-a6f9-b517448ae986"),("state","4d2fbb5f-218d-5445-b7b3-4c2fd22f0286"),
        ("oil","3c14d0e2-0879-55ea-b70c-c942642a802b"),
    )]
    firm = existing_org(db,P+"law","98ed8079-be7a-5182-b9a4-6e26ee0d401c")
    alias = "Baker, Daniels, Wallace & Seagle"
    firm["aliases"] = sorted(set(firm.get("aliases",[]))|{alias})
    firm["normalization_notes"] = (
        "Contemporary 1943 Indiana reports use Baker, Daniels, Wallace & Seagle; the firm's history documents "
        "the wartime name and the 1944 return to Baker & Daniels. These names refer to the same practice."
    )
    orgs.append(firm)
    school = [
        result("purdue","Purdue University","Engineering student","student","high",B,
               "Engineering degree before China employment; exact enrollment interval unverified.",EARLY,
               "The fraternity memorial documents engineering study and graduation at Purdue before Wallace went to China.",
               "Education, not a job or exact enrollment date.",("fraternity",),("third",),
               location=("West Lafayette","Indiana","United States")),
        result("harvard","Harvard University Law School","Law student","student","high",B,
               "After Standard Oil work in China and before the reported 1923 law-firm appointment.",EARLY,
               "The fraternity memorial reports Harvard law study after his work in China.",
               "The source establishes attendance, not employment or a precisely dated qualification.",
               ("fraternity",),("third",),location=("Cambridge","Massachusetts","United States")),
    ]
    service = {}
    for r,n in ((8,"Paul J Wallace"),(10,"Robert E Wallace")):
        _,date,_,_ = PINS[489,r]
        service[r] = [result("army","U.S. Army","Army enlistment; unit not established","military_assignment","high",A,
                             f"Army intake observation on {date}; exact first unit and end date unverified.",EARLY,
                             f"The nonshared Army comparison places {n} in enlisted Army service by {date}.",
                             "The observation precedes formal OSS establishment; this does not establish an immediate OSS handoff.",
                             ("army",),("index-489","tech"),start=date)]
    scope = PINS.keys() | LITERALS.keys() | EXACT | PADDED | SATURATED
    citations = {12:("fraternity","case1943","firm","third"),16:("waller-interview","waller-text","waller-bio"),
                 18:("wallin-iu",),21:("shd16","shd28","walon-chronology")}
    batch = dict(bundle_version=P+"v1",reviewer="Before OSS: Box 814 independent names, work and wartime chronology",
                 sources=[dict(d,access_date=DATE) for d in docs],organizations=orgs,
                 affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for p in (489,490):
        cases = {}
        for (page,r),v in ROWS.items():
            if page != p:
                continue
            name,_,before,identity,status,note,follow = v
            context = ("army","tech","codes") if (p,r) in scope else ()
            context += citations.get(r,()) if p==489 else ()
            extra = (school if r==12 else service.get(r,[])) if p==489 else []
            cases[r] = (name,BOX,before,4 if p==490 else 1,identity,status,None,note,follow,context,extra)
        sub = assemble(db,started,completed,[],[],cases,prefix=P,page=p,access_date=DATE)
        for r,u,a in zip(cases,sub["person_updates"],sub["research_attempts"],strict=True):
            status,note = cases[r][5],cases[r][7]
            if status in {ID,ARCHIVE}:
                u["archival_review_priority"] = "high"
            a.update(key=P+f"attempt-{p}-{r}",query_variant_type="box814_documentary_review",
                     query_text=f'"{cases[r][0]}": printed p. {p}/{r}; exact and variant identity, employment and institutional history.',
                     rejection_reasons=note,candidate_sources_rejected=int(status==ID or (p,r) in {(489,37),(490,3)}))
            if (p,r)==(489,21):
                batch["claims"].append(dict(key=P+"walon-identity",person_id=u["person_id"],
                    claim_type="identity",claim_text="The August 1944 historical chronology names Michel Walon in a wartime OSS radio role.",
                    evidence_paraphrase="The compilation links Michel Walon with OSS and gives the same two French archive references as the inventory.",
                    identity_match_assessment=WALON,match_notes=WALON,
                    temporal_assessment="Wartime identity evidence only: prior employer, earliest OSS assignment and transfer date are unverified.",
                    source_quality=C,claim_confidence="high",publication_status="published",
                    sources=[dict(source_key=P+k,support_type=("supports" if k=="walon-chronology" else "context_only"))
                             for k in ("walon-chronology","shd16","shd28","index-489")]))
        for table in ("affiliations","claims","person_updates","research_attempts"):
            batch[table].extend(sub[table])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,note,timing,main,context=(),**fields):
        cite = [dict(source_key=P+k) for k in main]
        cite += [dict(source_key=P+k,support_type="context_only") for k in context]
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=note,match_notes=note,temporal_assessment=timing,sources=cite,**fields)

    timing = "Army intake is an observation date, not a job interval, workplace, unit posting or OSS assignment date."
    for r,slug,v,category in (
        (8,"paul-j-wallace",997,"general office clerk"),(10,"robert-e-wallace",997,"railroad or car-shop mechanic or repairman"),
        (19,"jack-h-wallin",997,"general industry clerk"),(26,"john-p-walsh",998,"machinist"),
        (39,"billy-h-walter",998,"chauffeur or vehicle driver"),
    ):
        note = ROWS[489,r][5]
        amend("affiliations",f"{slug}-army-occupation-b{v}",end_date=None,relationship_type="unknown",
              pre_oss_temporal_basis=OPEN,date_precision=timing,research_notes=note)
        revise(f"occupation-{slug}-b{v}",f"The protected Army observation dated {PINS[489,r][1]} records {category}.",
               note,timing,("army","codes"),("tech",))
    amend("affiliations","warrack-wallace-baker-daniels-b997",organization_key=P+"law",employer_name_status="named",
          date_precision="Reported joined in 1923; named in a 1943 opinion under the firm's wartime title. Exact military leave date is unknown.",
          research_notes=WARRACK)
    revise("last-civilian-warrack-wallace-b997",
           "The memorial dates Wallace’s entry to Baker & Daniels to 1923. An Indiana opinion names him and Baker, Daniels, Wallace & Seagle in 1943.",
           WARRACK,"The 1943 attorney listing corroborates the firm but does not date the leave, ongoing workload or OSS transfer.",
           ("fraternity","case1943"),("firm","third"))
    amend("affiliations","warrack-wallace-standard-oil-b997",organization_key=P+"oil",employer_name_status="named",
          research_notes=WARRACK)
    revise("earlier-standard-oil-warrack-wallace-b997",
           "The fraternity memorial identifies earlier Standard Oil Company employment in China.",
           WARRACK,"After Purdue and before Harvard law study; dates, precise role and subsidiary unverified.",("fraternity",),("third",))
    revise("identity-warrack-wallace-b997","The rare name, legal role and wartime Third Army report identify the same candidate.",
           WARRACK,"1944 Army report coverage is evidence of Army service, not the OSS accession date.",
           ("fraternity","case1943","third"),("index-489",))
    amend("affiliations","john-henry-waller-state-b997",organization_key=P+"state",research_notes=WALLER)
    revise("immediate-state-john-henry-waller-b997",
           "The CIA interview introduction records Waller joining OSS from the State Department in 1944.",
           WALLER,"Direct government-to-OSS transition; exact date, original State assignment and last civilian employer unknown.",
           ("waller-interview",),("waller-text","waller-bio"))
    EvidenceBundle.model_validate(batch)
    return batch


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-archive",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    cli.add_argument("--output",type=Path,default=OUT)
    args = cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
