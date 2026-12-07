"""Review Box 790: military commissions, radio work and study before service."""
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
from scripts.generate_batch1524_box788_closeout import DONE, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOCATION, DATE, P = 790, "230/86/42/03", "2026-12-07", "b1526-box790-"
OUT = ROOT / f"research/evidence-box790-closeout_batch-1526_{DATE}.json"
OLD = ("evidence-page476-olive-turner-to-edgar-twamley-review_batch-971_2026-10-30.json",)
D = "D_correlative_or_secondary"
V = "verified_employer_found"
TURQUET = (
    "The 1940 gazette and 1945 OSS awards attachment agree on the uncommon name and British Army pathway. The gazette identifies "
    "his corps, and its commission predates OSS; it is not an individual transfer order. The biographical "
    "record describes London Hospital training before his Army service, not a hospital payroll appointment."
)
TUTOR = (
    "The exact protected November 1942 reserve card and the archived memorial notice agree on Everett D. Tutor and his "
    "generation; the notice expressly names Detachment 101 and University of Chicago study before enlistment. The surviving copy "
    "is retrospective and does not establish a degree, an enrollment interval, or an employer."
)
TWAMLEY = (
    "The 1930 radio directory names Edgar Twamley as an announcer at WOC; the 1967 trade obituary independently places his "
    "career in Davenport. The September 1944 trade report names his earlier NBC work and a WBEN successor, and the July 1945 "
    "item names his OSS service. The 1967 obituary carries the WBEN date through 1945; it does not resolve his exact leave "
    "date or establish that he held the position throughout the wartime assignment."
)
TURZECKI = (
    "The OSS awards material directly names the unusually spelled Wladyslaw Turzecki at a wartime rank. Micgiel’s published "
    "acknowledgments explicitly link Władysław Gatnar and Turzecki. That identity evidence does not by itself verify the "
    "circulating prewar occupation or name a company."
)

ROWS = {
    (475,45):row("Margaret H Turner","Same-name civil and service references give no independent dated employment bridge to this unnumbered filing.",
                 "Find the signed middle name and two corroborators before using an employer."),
    (475,46):row("Mildred M Turner","No independent linkage identifies the earlier workplace. The Margaret and Mildred Turner filings remain distinct.",
                 "Check signed identity and earlier employment or study records."),
    (476,1):row("Olive J Turner","The exact initialized name has no independent wartime-to-earlier-work match. Nearby Turner entries do not identify this person.",
                "Recover the signed name, recruitment date and civilian history."),
    (476,2):row("Oscar Turner","Ten bounded Army literals do not identify the unnumbered filing or give a comparable person-level employer.",
                "Require independent branch or dated placement along with a second identity marker.",status=ID),
    (476,3):row("Robert A Turner","The many initialized Army returns remain unlinked. A same-name military biography cannot be assigned by name alone.",
                "Seek signed identification and two corroborating identifiers.",status=ID),
    (476,4):row("Robert E Turner","The bounded exact-name Army search saturated; name-only career entries do not identify this unnumbered record. Robert A Turner is separately indexed.",
                "Find signed role and independent chronological cross-references.",status=ID),
    (476,5):coded("Vernon R Turner","The matched May 1943 intake gives a manager or official category. It does not identify an organization or date a management appointment.",
                  "Find dated work and the named employing organization."),
    (476,7):coded("Willison H Turney","The matched June 1943 intake gives a semiskilled printing or publishing category. It does not name a printer or publisher.",
                  "Check signed occupation and dated workplace; retain Willison as printed."),
    (476,8):row("Norman R Turpin","The seven-digit padded comparison missed. One name literal does not establish a linked employer.",
                "Check the original protected field type and get independent identifying details.",status=ID),
    (476,9):row("Robert G Turpin","One literal Army lead lacks a bridge to the unnumbered OSS filing and is not a dated employer.",
                "Check signed file and at least two corroborating identifiers.",status=ID),
    (476,10):row("Sara Turpin","Sara and Sarah searches did not yield an independently matched earlier role.",
                 "Check spelling variants against the signature and personnel chronology."),
    (476,11):row("Pierre M Turquet",TURQUET,"Locate the dated British posting or secondment before OSS and any named civilian employer.",prior=H,status=DONE),
    (476,12):row("William A Turrell","The initialized name remains unlinked to earlier roles. The unnumbered filing does not distinguish the namesakes.",
                 "Recover signature, branch and dated work statement."),
    (476,13):row("Cipriano E Turri","The exact May 1943 entry agrees with the initialized name but does not name an employer. A nineteenth-century Italian business owner is not this wartime filing.",
                 "Check signed earlier work and wartime chronology.",prior=H),
    (476,14):row("Carl F Turvey","One bounded literal Army result is a lead only. The index has no protected field to establish it independently.",
                 "Resolve the literal against the signed record before using its occupation.",status=ID),
    (476,15):row("Wladyslaw Turzecki",TURZECKI,"Seek a signed Polish service and civilian statement under both names; do not guess a named insurer.",
                 identity=H),
    (476,16):row("Everett D Tutor",TUTOR,"Confirm enrollment and earlier civilian jobs in the original university and military files.",prior=H,status=DONE),
    (476,17):row("Hiram D Tuttle","The concordant December 1945 Army intake carries a substantially different birth-year context from the older Olympic equestrian. Neither the riding career nor the late intake code is pre-OSS evidence for this filing.",
                 "Find wartime service and original earlier-work history; do not conflate namesakes.",prior=H),
    (476,18):coded("Kenneth D Tuttle","The matched December 1942 reserve category concerns lumber work. The record does not name a sawmill or establish when he worked or first entered active service.",
                  "Find the signed employer and activation or posting orders."),
    (476,19):row("Shirley R Tutun","Variants and directory namesakes did not substantiate earlier work for this filing.",
                 "Seek signed full name and a dated recruitment or employer record."),
    (476,20):row("Catherine B Tuvo","No contemporary work source independently links to the unnumbered initialized entry.",
                 "Recover full signed name and any dated employer or government assignment."),
    (476,21):coded("Albert Tversky","The matched October 1942 intake gives a general office-clerk category; no employer, dates or intervening duty are identified.",
                  "Check signed occupational history and earlier unit or posting."),
    (476,22):row("Arnold E Tvinnerain","The exact Army comparison missed. Similar Scandinavian surnames do not warrant silently changing the index spelling or assigning a biography.",
                 "Check original signature and field type and use any literal variants only for searching.",status=ID),
    (476,23):row("Edgar H Twamley",TWAMLEY,"Find the original WBEN leave or resignation and the dated first government appointment.",prior=H,old=V),
}
PINS = {(476,r):("name_agrees",d,c,layout) for r,d,c,layout in (
    (5,"1943-05-20","098",ENTRY),(7,"1943-06-28","649",ENTRY),(13,"1943-05-17","993",ENTRY),
    (16,"1942-11-17","583",RES),(17,"1945-12-21","055",ENTRY),(18,"1942-12-09","306",RES),
    (21,"1942-10-10","105",ENTRY),
)}
LITERALS={(476,r):1 for r in (7,8,9,13,14,16,17,18,21)} | {(476,2):10,(476,3):31,(476,5):5}
MISSES={(476,8),(476,22)}


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    old=[load_old(n) for n in OLD]
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=476",archival_identifier="RG 226, Entry A1-224, Box 790",
             locator="Printed p. 475 rows 45–46 and p. 476 rows 1–5, 7–23; Wilmore J Turner is in Box 789."),
        dict(army,key=P+"army",locator="Scoped exact and padded comparison and bounded literal search, without identifiers."),
        dict(tech,key=P+"tech",locator="Enlistment and reserve field layouts; category observation dates and coarse age context."),
        dict(codes,key=P+"codes",locator="Army civilian categories; no dated work, enrollment or named employer included."),
    ]
    for k,key in {"awards":"nara-turquet-awards-b971","olympia":"olympedia-turquet-b971",
                  "wb44":"broadcasting-twamley-1944-b971","wb45":"broadcasting-twamley-1945-b971"}.items():
        doc=dict(prior_item(old,"sources",key),key=P+k)
        if k=="wb45":
            doc.update(stable_url=doc["stable_url"]+"#page=82",locator="PDF image 82, At Deadline; Edgar H. Twamley, former WBEN director and recent OSS service.")
        docs.append(doc)
    for k,url,title,creator,publisher,date,locator,quality in (
        ("gazette","https://www.thegazette.co.uk/London/issue/34926/supplement/5082/data.pdf",
         "Supplement to The London Gazette, 20 August 1940","War Office","The London Gazette","1940-08-20",
         "Issue 34926, p. 5082, Royal Army Medical Corps; Pierre Maurice Turquet under July 1940 commissions.",A),
        ("woc","https://westmb.org/Mobile/Who%27s%20Who%20in%20Radio%20-%20June%201930.pdf#page=103",
         "Who’s Who in Radio, June 1930",None,"World Radio History mirror at WestMB","1930-06",
         "PDF image 103, personal listings: Edgar Twamley recorded as a WOC announcer.",C),
        ("twobit","https://www.worldradiohistory.com/Archive-All-BC/FMedia/Broadcasting-Magazine/BC-1967/1967-08-07-BC.pdf#page=77",
         "Broadcasting: Deaths, Edgar H. Twamley",None,"Broadcasting Publications / World Radio History","1967-08-07",
         "PDF image 77; Davenport career context and broader WBEN dates than contemporary reports.",C),
        ("tutor","https://obituariesonthenet.com/index.php?abc=T&pg=394088&st=TN",
         "Everett D. Tutor death notice",None,"Obituaries on the Net, reproduced Memphis memorial notice","2011",
         "Everett D Tutor entry; University of Chicago studies before service and Detachment 101.",D),
        ("eagle","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=157",
         "OSS awards recommendation papers: Wladyslaw Turzecki","Office of Strategic Services",
         "National Archives and Records Administration","1945",
         "PDF image 157; Wladyslaw Turzecki in the wartime list. Does not document prior work.",A),
        ("micgiel","https://www.everand.com/book/927419537/Project-Eagle-The-Top-Secret-OSS-Operation-That-Sent-Polish-Spies-behind-Enemy-Lines-in-World-War-II",
         "Project Eagle: The Top-Secret OSS Operation That Sent Polish Spies behind Enemy Lines in World War II",
         "John S. Micgiel","Stackpole Books; public front-matter preview on Everand","2024",
         "Acknowledgments; explicit pairing of Gatnar and Turzecki. No personal relatives’ details retained.",C),
        ("tczew","https://www.dawnytczew.pl/forum/viewtopic.php?p=65423",
         "Tczewscy komandosi na terenie Rzeszy – Operacja Eagle",None,"Dawny Tczew community history discussion",None,
         "Władysław Turzecki entry; unverified insurance-office work lead, not an identified company.",D),
        ("equestrian","https://www.olympedia.org/athletes/12879",
         "Hiram Tuttle",None,"Olympedia",None,"Biographical entry gives 1882 and early equestrian service; different Army candidate.",D),
    ):
        docs.append(source(P+k,url,title,creator,publisher,date,locator,quality))
    orgs=[
        existing_org(db,P+"ramc","cbd4a40c-a104-5ad2-acc0-172be0f45a02"),
        existing_org(db,P+"chicago","f2c878b0-ee44-573d-ab30-7e4282bc85e5"),
        existing_org(db,P+"wben","e98c6f24-1230-5dd5-82f2-fcf37a13b64b"),
        existing_org(db,P+"nbc","f8b54577-fc09-5c6a-9b36-d68aee691c07"),
        dict(key=P+"lh",canonical_name="The London Hospital",historical_name="London Hospital",organization_type="teaching hospital",
             sector="medicine_and_public_health",city="London",country="United Kingdom",
             normalization_notes="Historical medical training site; attendance does not prove a paid staff role or identify a modern trust."),
        dict(key=P+"woc-org",canonical_name="WOC (Davenport radio station)",historical_name="WOC",aliases=["WOC"],
             organization_type="radio station",sector="journalism_and_media",city="Davenport",state_or_region="Iowa",country="United States",
             normalization_notes="The contemporary directory identifies the station, not a legal payroll entity. Do not conflate with Twamley’s separate later NBC and WBEN work."),
    ]
    refs={(476,11):("gazette","awards","olympia"),(476,15):("eagle","micgiel","tczew"),
          (476,16):("tutor",),(476,17):("equestrian",),(476,23):("woc","twobit","wb44","wb45")}
    variants={(476,11):["Pierre Maurice Turquet"],(476,15):["Władysław Turzecki","Władysław Gatnar"]}
    additions={
        (476,11):[result("lh","London Hospital","Medical trainee","student","medium",D,
            "Biographical chronology places hospital training before the 1940 Army commission; attendance dates and appointment status not stated.",EARLY,
            "The biographical profile places Turquet’s medical training at the London Hospital.",
            "This is a training institution, not an established employer, salaried hospital role or immediate predecessor.",
            ("olympia",),("gazette","awards"),location=("London",None,"United Kingdom"))],
        (476,16):[result("chicago","University of Chicago","Student","student","medium",D,
            "Death notice describes study before enlistment; neither start, end nor a degree is stated.",EARLY,
            "The memorial notice expressly reports that Tutor studied at the University of Chicago before military service.",
            "The matched reserve card dates intake but does not date school enrollment or document employment.",
            ("tutor",),("army",),location=("Chicago","Illinois","United States"))],
        (476,23):[result("woc-org","WOC","Announcer","employment","high",C,
            "Listed in June 1930; appointment and departure dates unknown.",EARLY,
            "The 1930 radio directory lists Edgar Twamley as a WOC announcer, and a later industry obituary confirms his Davenport career.",
            "This is earlier station work, not an inference about WBEN, the legal paymaster, or the exact first government appointment.",
            ("woc",),("twobit","wb44"),field="named",location=("Davenport","Iowa","United States"))],
    }
    parts=[]
    for page in (475,476):
        cases={r:(v[0],BOX,v[2],1,v[3],v[4],variants.get((pg,r)),v[5],f"Box 790: {v[6]}",
                  (("army","tech","codes") if (pg,r) in PINS or (pg,r) in LITERALS or (pg,r) in MISSES else ())+refs.get((pg,r),()),
                  additions.get((pg,r),[])) for (pg,r),v in ROWS.items() if pg==page}
        parts.append(assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                              reviewer="Before OSS: Box 790 commission, study and early broadcasting"))
    batch=parts[0]
    for table in ("person_updates","research_attempts","affiliations","claims"):
        batch[table].extend(parts[1][table])

    def amend(table,key,**kw):
        batch[table].append(dict(prior_item(old,table,key),**kw))

    def cite(key,statement,timing,support,context=(),**kw):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=statement,match_notes=statement,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context],**kw)

    for r in (5,7,18,21):
        slug=ROWS[(476,r)][0].lower().replace(" ","-")
        timing="The date is that of an Army or reserve category observation, not an end date for a job."
        note=ROWS[(476,r)][5]
        amend("affiliations",f"{slug}-occupation-b971",start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
              date_precision=timing,research_notes=note)
        cite(f"occupation-{slug}-b971",note,timing,("army","codes"),("tech",))

    amend("affiliations","pierre-turquet-ramc-b971",organization_key=P+"ramc",role_title="Army medical officer",
          start_date="1940-07",end_date=None,pre_oss_temporal_basis=EARLY,claim_confidence="high",source_quality=A,
          publication_status="published",date_precision="Gazetted as a lieutenant in July 1940; later a British major in the OSS record.",
          research_notes=TURQUET)
    cite("identity-pierre-turquet-b971",TURQUET,"Commission predates OSS formation; individual attachment dates remain open.",
         ("index","gazette","awards"),("olympia",))
    cite("affiliation-pierre-turquet-ramc-b971",
         "The War Office commissioned Pierre Maurice Turquet in the Royal Army Medical Corps in July 1940.",
         "This dates earlier military service, not an immediate transfer to OSS or an earlier civilian job.",
         ("gazette",),("awards","olympia"),claim_confidence="high",source_quality=A,publication_status="published")
    cite("identity-everett-d-tutor-b971",TUTOR,"Pre-service study is stated in the memorial; the first OSS assignment date is unknown.",
         ("index","army","tutor"))
    cite("identity-hiram-d-tuttle-b971",ROWS[(476,17)][5],"The December 1945 intake cannot identify a pre-OSS employer.",
         ("index","army"),("equestrian",))
    cite("identity-edgar-twamley-b971",TWAMLEY,"Earlier station work and later OSS service are independently documented.",
         ("index","wb44","wb45","woc"),("twobit",))
    amend("affiliations","edgar-twamley-wben-b971",organization_key=P+"wben",end_date=None,
          date_precision="At WBEN from 1932; a successor was reported in September 1944 and OSS service in July 1945. Exact separation and appointment dates unknown.",
          research_notes=TWAMLEY)
    amend("affiliations","edgar-twamley-nbc-b971",organization_key=P+"nbc",research_notes=TWAMLEY)
    for key in ("immediate-edgar-twamley-wben-b971","last-civilian-edgar-twamley-wben-b971"):
        cite(key,TWAMLEY,"Contemporary reports strongly bound the sequence; the retrospective obituary gives a later WBEN year.",
             ("wb44","wb45"),("twobit","woc"))
    for pos,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        page,r=pos
        name,_,_,_,status,note,_=ROWS[pos]
        oldprio,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if pos in {(476,8),(476,11),(476,15),(476,16),(476,17),(476,22),(476,23)} else oldprio
        a.update(key=f"{P}attempt-{page}-{r}",query_variant_type="box790_documentary_review",
                 query_text=f'"{name}": Box 790 p. {page}/{r}; namesake, earlier work and chronological comparison.',
                 rejection_reasons=note,candidate_sources_rejected=int(status==ID or pos in {(476,13),(476,15),(476,17),(476,23)}))
        if pos==(476,15):
            batch["claims"].append(dict(key=P+"turzecki-identity",person_id=u["person_id"],claim_type="identity",
                claim_text=TURZECKI,evidence_paraphrase=TURZECKI,identity_match_assessment=TURZECKI,match_notes=TURZECKI,
                temporal_assessment="The wartime roster and published alias corroborate identity, not earlier work.",
                source_quality=A,claim_confidence="high",publication_status="published",
                sources=[dict(source_key=P+k) for k in ("index","eagle","micgiel")]))
            batch["claims"].append(dict(key=P+"turzecki-civilian-candidate",person_id=u["person_id"],claim_type="occupation",
                claim_text="A community posting describes prewar clerical and typing work at an unnamed Polish insurer.",
                evidence_paraphrase="The discussion gives an occupational lead but no named company or inspectable signed employment statement.",
                identity_match_assessment=TURZECKI,match_notes=TURZECKI,
                temporal_assessment="Claim of prewar work not independently established.",
                source_quality=D,claim_confidence="low",publication_status="withheld_low_confidence",
                sources=[dict(source_key=P+"tczew"),dict(source_key=P+"eagle",support_type="context_only")]))
    EvidenceBundle.model_validate(batch)
    verify_cohort(db,archive,box=BOX,location=LOCATION,
                  printed={pos:PrintedRow(v[0],v[1]) for pos,v in ROWS.items()},
                  pinned=PINS,literal=LITERALS,padded_misses=frozenset({(476,8)}),exact_misses=frozenset({(476,22)}),
                  saturated=frozenset({(476,4)}))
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
