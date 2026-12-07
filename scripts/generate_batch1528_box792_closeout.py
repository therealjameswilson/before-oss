"""Review Box 792: distinguish Tyson’s career stages from undated intake observations."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOCATION, DATE, P = 792, "230/86/42/04", "2026-12-07", "b1528-box792-"
OUT = ROOT / f"research/evidence-box792-closeout_batch-1528_{DATE}.json"
OLD = (
    "evidence-page476-george-tweed-to-john-tyson-review_batch-972_2026-10-30.json",
    "evidence-page477-robert-tyson-to-doris-ulmer-review_batch-973_2026-10-30.json",
)
V = "verified_employer_found"
TYSON = (
    "The Miami Herald dates entry into Hutchinson, Rivinus & Co. to 1927; the Princeton memorial dates partnership to 1936. "
    "They describe earlier shipping, railroad and dock work, and Princeton attendance without a completed degree. He volunteered "
    "after Pearl Harbor and is documented in OSS by July 1943. The broker is the last documented civilian employer; there is no "
    "dated release from the firm or signed first government appointment. The two sources do not identify an intervening paymaster."
)
TYREE = (
    "The protected comparison retrieves two January 1946 observations of the same surname and given name. One has no usable "
    "middle initial; the other agrees with the full initialized name. The coarse birth-year and nativity fields agree, but the "
    "civilian classifications differ. These are late observations, not two independently dated pre-OSS jobs."
)

ROWS = {
    (476,39):coded("Stephen Tymonko","The exact Army match carries a driver or chauffeur category. It gives neither a named fleet employer nor dates of work.",
                  "Seek a signed work history and the first dated military posting."),
    (476,40):row("Mary L Tynan","An exact-name Army literal is not a protected-field link to this unnumbered filing; same-name directories do not independently establish her earlier work.",
                 "Find signed identity and prior employer or civilian appointment.",status=ID),
    (476,41):row("Marvin E Tyree",TYREE,"Find the original wartime posting and pre-service work; keep the two late card observations distinct.",prior=H),
    (476,42):row("James P Tyrell","The unnumbered entry does not independently link to a same-name occupation. A more common Tyrrell spelling is a search variant, not a correction.",
                 "Check the signed name and earliest service or employer records."),
    (476,43):row("Evan S Tyrrell","The padded comparison missed. A single bounded literal does not establish an identity bridge or prior job.",
                 "Verify the field type and independently match the name and prior work.",status=ID),
    (476,44):row("Dorothy A Tyson","Exact-name and occupational searches did not independently join any earlier employer to the unnumbered filing.",
                 "Find signed middle name, appointment and earlier occupation; do not borrow another Tyson's record."),
    (476,45):row("James L Tyson","The bounded Army search gives eight literal candidates without selecting this unnumbered record; similarly named later political and business records do not supply a dated earlier role.",
                 "Require two corroborating identifiers beyond the common name before attributing a public history.",status=ID),
    (476,46):row("John Tyson",TYSON,"Find the signed first government appointment and any temporary attachment after the brokerage; keep the other Tyson entries separate.",prior=H,old=V),
    (477,1):coded("Robert M Tyson","The concordant February 1945 card gives a manager or official category, not an employer or dates of work. The several other name literals do not displace this match.",
                  "Find dated earlier work and posting records; do not assign John Tyson's insurance firm."),
    (477,2):coded("John D Tyus","The exact June 1943 intake gives a barber, beautician, or manicurist category. A later same-name city directory does not establish its subject's earlier shop.",
                  "Locate a signed wartime or prewar work statement; keep the later directory lead out of employer analytics."),
    (477,3):coded("Basil Tzitzis","The exact April 1943 intake gives a construction or maintenance painter category. No named contractor or prior work term follows from it.",
                  "Locate signed Greek or U.S. records using documented variants; do not infer a contractor from an occupation code."),
}
QUERIES = {
    (476,39): ('"Stephen Tymonko" 1940 1941 1942 driver biography war obituary', '"Stephen Tymonko" OR "Steve Tymonko" driver truck 1940 census obituary'),
    (476,40): ('"Mary L. Tynan" wartime Washington 1942 OSS archival employment', '"Mary L Tynan" 1940 occupation "military" OR "civil service"'),
    (476,41): ('"Marvin E Tyree" "Office of Strategic Services" World War II 1940 employment', '"Marvin Tyree" 1946 enlistment 1940 1945 American Army WWII "Tyree"'),
    (476,42): ('"James P Tyrell" "Office of Strategic Services" wartime before 1943',),
    (476,43): ('"Evan S. Tyrrell" 1940 war military prewar occupation', '"Evan Tyrrell" OR "Evan Tyrrel" Army 1940 1942 "Evan" obituary'),
    (476,44): ('"Dorothy A Tyson" 1940 1941 1942 wartime OSS employment',),
    (476,45): ('"James L. Tyson" OR "James L Tyson" "Office of Strategic Services" before war',),
    (476,46): ('"John Tyson" "Hutchinson" "Rivinus" Insurance 1935 1940 1941 1942 OSS', '"John Tyson" "Hutchinson and Rivinus" 1936 insurance partner Philadelphia', '"Captain John Tyson" "Coordinator of Information" "John Tyson" 1942 1943'),
    (477,1): ('"Robert M Tyson" "Office of Strategic Services" Army 1945 before employment', '"Robert M. Tyson" WWII Army 1945 manager business 1940 occupation'),
    (477,2): ('"John D. Tyus" 1942 1943 war military prewar occupation', '"John D Tyus" OR "J. D. Tyus" "hairdresser" before:1946-01-01'),
    (477,3): ('"Basil Tzitzis" U.S. Army 1943 Greek 1940 occupation', '"Basil" "Tzitzis" OR "Tsitsis" Greece Boston painter 1943 1940'),
}
PINS = {(476,39):("name_agrees","1943-05-13","736",ENTRY),
        (476,41):("name_agrees","1946-01-26","000",ENTRY),
        (477,1):("name_agrees","1945-02-17","097",ENTRY),
        (477,2):("name_agrees","1943-06-14","232",ENTRY),
        (477,3):("name_agrees","1943-04-22","527",ENTRY)}
ADDITIONAL = {(476,41):(("surname_given_only","1946-01-18","074",ENTRY),)}
LITERALS={(476,39):1,(476,40):1,(476,41):1,(476,43):1,(476,45):8,(476,46):3,(477,1):3,(477,2):1,(477,3):1}
PAD={(476,43)}


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    old=[load_old(n) for n in OLD]
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=476",archival_identifier="RG 226, Entry A1-224, Box 792",
             locator="Printed p. 476 rows 39–46 and p. 477 rows 1–3; original Tyrell/Tyrrell spellings kept separate."),
        dict(army,key=P+"army",locator="Scoped exact, padded and literal comparison; both late Tyree observations retained; fields withheld."),
        dict(tech,key=P+"tech",locator="Army observation-date and occupation-field conventions; no prior-work dates inferred."),
        dict(codes,key=P+"codes",locator="Historical civilian categories; does not identify a workplace or name an employer."),
    ]
    for k,key in {"princeton":"princeton-john-tyson-b972","herald":"miami-herald-john-tyson-b972",
                  "army-history":"arsof-john-tyson-b972"}.items():
        d=dict(prior_item(old,"sources",key),key=P+k)
        if k=="princeton":
            d.update(locator="John Tyson ’27 memorial; earlier jobs and partnership dated to 1936.")
        if k=="herald":
            d.update(locator="Early career paragraphs; Princeton without degree, brokerage entry in 1927, volunteering after Pearl Harbor.")
        docs.append(d)
    docs.append(source(P+"tyus-later","https://ldsgenealogy.com/CA/books/Polks-San-Francisco-San-Francisco-County-Calif-city-directory-1969-70-part-760.htm",
                       "Polk’s San Francisco city directory, 1969–70",None,"R. L. Polk; historical directory transcription","1969–1970",
                       "Business listings; later same-name hairdressing lead, not proof of identity or wartime employment.",C))
    orgs=[
        existing_org(db,P+"broker","f2fc3eaa-9e56-51e2-a777-7c354abfade9"),
        existing_org(db,P+"rail","b13c0dc1-58b7-5c40-8ab9-544db5b0da08"),
        existing_org(db,P+"college","ad6bb38c-850a-50e4-b092-d33163c93875"),
    ]
    refs={(476,46):("princeton","herald","army-history"),(477,2):("tyus-later",)}
    additions={(476,46):[
        result("broker","Hutchinson, Rivinus & Co.","Insurance brokerage employee before partnership","employment","high",C,
            "Joined in 1927 and was made a partner in 1936; exact appointment dates unknown.",EARLY,
            "The Miami Herald dates Tyson's entry into the firm to 1927, and the Princeton memorial dates his promotion to partner to 1936.",
            "Earlier stage of the same brokerage career; his later partner role is recorded separately.",("herald","princeton"),
            start="1927",end="1936",field="named"),
        result("college","Princeton University","Undergraduate student; no degree reported","student","high",B,
            "Associated with the class of 1927; exact dates of attendance are not stated.",EARLY,
            "Princeton records the class affiliation; the obituary says he attended without graduating.",
            "Attendance predates the insurance career; it is not proof of employment or a degree.",("princeton","herald")),
        result(None,None,"Ordinary seaman on freight ships","employment","medium",C,
            "Before the brokerage career; vessels, employer and dates unstated.",EARLY,
            "Both accounts describe earlier work as an ordinary seaman.",
            "The sources give no ship, hiring company, or reliable order among the short early jobs.",("princeton","herald"),field="unnamed"),
        result(None,None,"Wool-picker on the Philadelphia docks","employment","medium",C,
            "Before the brokerage career; work dates and employer unstated.",EARLY,
            "Both accounts describe wool-picking on the Philadelphia waterfront.",
            "The waterfront is a work location, not an employer or a dated employment record.",("princeton","herald"),
            field="unnamed",location=("Philadelphia","Pennsylvania","United States")),
    ]}
    parts=[]
    for page in (476,477):
        cases={r:(v[0],BOX,v[2],1,v[3],v[4],None,v[5],f"Box 792: {v[6]}",
                  (("army","tech","codes") if (pg,r) in PINS or (pg,r) in LITERALS or (pg,r) in PAD else ())+refs.get((pg,r),()),
                  additions.get((pg,r),[])) for (pg,r),v in ROWS.items() if pg==page}
        parts.append(assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                              reviewer="Before OSS: Box 792 employment sequence and late Army observations"))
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

    for g,r,b in ((476,39,972),(477,1,973),(477,2,973),(477,3,973)):
        slug=ROWS[(g,r)][0].lower().replace(" ","-")
        timing="These dates belong to Army intake observations; job dates and relation to the first OSS assignment are not established."
        amend("affiliations",f"{slug}-occupation-b{b}",start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
              date_precision=timing,research_notes=ROWS[(g,r)][5])
        cite(f"occupation-{slug}-b{b}",ROWS[(g,r)][5],timing,("army","codes"),("tech",))
    cite("identity-marvin-e-tyree-b972",TYREE,
         "Both observations postdate OSS; dates of wartime assignments and earlier work not supplied.",
         ("index","army"),("tech","codes"))
    amend("affiliations","john-tyson-hutchinson-rivinus-b972",organization_key=P+"broker",start_date="1936",end_date=None,
          pre_oss_temporal_basis="probable_immediate",
          date_precision="Partner from 1936. Volunteer activity followed Pearl Harbor; firm departure and first government appointment dates unknown.",
          research_notes=TYSON)
    amend("affiliations","john-tyson-pennsylvania-railroad-b972",organization_key=P+"rail",end_date=None,
          date_precision="Before entry into insurance in 1927; exact dates of railroad work not established.")
    cite("identity-john-tyson-b972",TYSON,
         "Documented in OSS by July 1943. No claim that the December 1941 volunteering date was the OSS appointment.",
         ("index","herald","princeton","army-history"))
    cite("immediate-john-tyson-hutchinson-b972","Hutchinson, Rivinus & Co. is Tyson's best-supported civilian predecessor; he became a partner in 1936.",
         "The employer is established, but the initial government handoff and any intervening appointment are not dated.",
         ("herald","princeton"),("army-history",))
    cite("last-civilian-john-tyson-hutchinson-b972","The two career accounts identify the brokerage before Tyson's wartime government service.",
         "This is the last documented civilian employer, not a dated resignation, leave or direct transfer.",
         ("herald","princeton"),("army-history",))
    cite("earlier-john-tyson-pennsylvania-railroad-b972","Both accounts identify earlier railroad fireman work with Pennsylvania Railroad.",
         "Earlier than the brokerage; exact work dates or order among short early jobs are not established.",
         ("herald","princeton"))
    for pos,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        page,r=pos
        name,_,_,_,status,note,_=ROWS[pos]
        prior,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if pos in {(476,40),(476,41),(476,43),(476,45),(476,46),(477,2),(477,3)} else prior
        a.update(key=f"{P}attempt-{page}-{r}",query_variant_type="box792_documentary_review",
                 query_text=f"Box 792 p. {page}/{r}: "+"; ".join(QUERIES[pos]),
                 rejection_reasons=note,candidate_sources_rejected=int(status==ID or pos in {(476,41),(476,46),(477,1),(477,2),(477,3)}))
    EvidenceBundle.model_validate(batch)
    verify_cohort(db,archive,box=BOX,location=LOCATION,printed={pos:PrintedRow(v[0],v[1]) for pos,v in ROWS.items()},
                  pinned=PINS,literal=LITERALS,additional_cards=ADDITIONAL,padded_misses=frozenset(PAD))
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
