"""Review Box 789 and separate documented fellowships and union work from employer claims."""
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
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import CON, CON_STATUS, DONE, F, Q, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOCATION, DATE, P = 789, "230/86/42/03", "2026-12-07", "b1525-box789-"
OUT = ROOT / f"research/evidence-box789-closeout_batch-1525_{DATE}.json"
OLD = (
    "evidence-page475-gaston-tuggle-to-euclide-turcotte-review_batch-969_2026-10-30.json",
    "evidence-page475-joseph-turcotte-to-mildred-turner-review_batch-970_2026-10-30.json",
    "evidence-page476-olive-turner-to-edgar-twamley-review_batch-971_2026-10-30.json",
)
TUMB = (
    "The wartime interview agrees with the protected Army field and rare name and identifies Tumbiolo as a CIO organizer in civilian life. "
    "It does not name a local, an employing body or dates of work. The Army entry and interview's account of induction give different dates; "
    "neither establishes a separately documented intervening military posting."
)
TUNNELL = (
    "The May 1946 Athens unit letter matches the protected field and names Tunnell; the Army card supplies the Frederic spelling and Jr. suffix. "
    "The American School's history independently identifies Frederic Harold Tunnell Jr. as its 1935–36 Norton Fellow and a 1935 Harvard graduate. "
    "It gives a teaching lead in Suez without identifying the school or dates. Neither the July 1945 intake nor the 1946 letter proves the first OSS appointment."
)
TURANO = (
    "The obituary identifies the OSS veteran and reports that he resumed commercial photography. The Persico papers inventory a recorded interview "
    "under the same name. Earlier commercial work is supported retrospectively, but no dated source places the later Bruehl studio association before wartime service."
)
RONALD = (
    "The Scotsman describes the candidate's Evening Standard work before his British SOE recruitment; the London Gazette corroborates the full name and wartime public service. "
    "The index lacks a protected identifier or second corroborator linking the filing to that candidate."
)

ROWS = {
    (475,13):row("Barney R Tumbiolo",TUMB,"Find his union affiliate, signed work history and dated induction or OSS appointment.",prior=H,old=OCC,identity=F,status=DONE),
    (475,14):row("John W Tumbridge","No dated institutional or service result independently links civilian work to the unnumbered filing.","Check signed spelling and earlier assignment; do not normalize to Tunbridge without evidence."),
    (475,15):row("Harry T Tun","One Army literal is a candidate only; wartime Burma and similar-name references do not identify the indexed person or earlier work.","Recover the signed name and independent service markers; check spelling variants.",status=ID),
    (475,16):row("Chen Dao Tung","Variant or reversed romanizations do not establish a match or an Allied, Chinese or civilian appointment.","Check the signed name and original characters or a dated archival cross-reference."),
    (475,17):row("Annis L Tunis","Office and newspaper returns mentioning Annis and Tunis separately do not identify this filing or earlier civilian work.","Seek signed full name, earliest appointment, and dated employer."),
    (475,18):row("Bill K Tunnel","There is no dated source linking this filing to a Tunnell namesake or workplace.","Do not silently expand Bill or add a second L; request signed earlier work statement."),
    (475,19):row("Edwin D Tunnell","The matching April 1942 Army card has no usable named workplace or specific occupation. The wartime John W. Tunnell reference is a different person.","Find signed prior occupation and work period; keep the Tunnell filings separate.",prior=H),
    (475,20):row("Frederick H Tunnell",TUNNELL,"Find contemporary Suez school records and the first OSS assignment; retain the original index spelling.",prior=H,old=OCC,identity=F,status=DONE),
    (475,21):row("Anthony Turano",TURANO,"Inspect the recorded Persico interview and find dated pre-service studio or trade records.",prior=H,old=OCC),
    (475,22):row("Carmen Turco","The Peedee roster and Genoa study place Staff Sergeant Carmen Turco in a wartime OSS group. The exact intake comparison missed; neither source gives an earlier unit or workplace.","Locate the signed personnel cross-reference and earlier assignments before changing the identity level.",prior=Q),
    (475,23):coded("Euclide Turcotte","The concordant April 1943 Army entry gives a semiskilled textile category, not a mill or date of employment.","Find a signed prior-work record; do not transfer Joseph Turcotte's occupation."),
    (475,24):coded("Joseph E Turcotte","The concordant January 1942 Army entry gives a machine-shop category, not a named shop or dated term.","Find the actual civilian workplace, occupation and first service posting."),
    (475,25):coded("John Turean","The matching November 1942 reserve record codes student status. It does not identify a school, date of departure or active-duty start.","Find contemporary enrollment records and a dated military assignment."),
    (475,26):row("Leonard S Turkowski","One Army literal lacks a separate bridge to the OSS filing. Same-surname directories do not identify this person's work.","Require independent service and identity evidence before assigning any occupation.",status=ID),
    (475,28):row("Carl W Turley","The concordant Army intake dates to 1946. It cannot date earlier work or identify an intervening role. Initial-different Turley leads are not assigned.","Check the signed wartime chronology and civilian employer.",prior=H),
    (475,29):row("Grady V Turley","The March 1941 Army card agrees with the name and field but returns no usable civilian occupation.","Find signed intake and first posting and a prior-work statement.",prior=H),
    (475,30):row("Dennis H Turnbull","No independent pre-OSS role can be assigned to the unnumbered filing. Other Turnbull personnel are not valid matches by surname.","Check signed full name and earliest training, unit or employer."),
    (475,31):coded("Douglas H Turnbull","The concordant February 1942 Army category is drivers and chauffeurs. It does not name a carrier or time of employment.","Find signed occupation, employer and first wartime posting."),
    (475,32):row("Fredrick Turnbull","Similar given-name spellings and other wartime Turnbulls are not independent identity evidence.","Preserve Fredrick, verify the signed full name and earlier work."),
    (475,33):row("Robert L Turnbull","Multiple initialized Army literals do not resolve the unnumbered filing; Robert T Turnbull has a separate field and separate history.","Require two independent corroborators and a dated job or unit.",status=ID),
    (475,34):coded("Robert T Turnbull","The concordant February 1941 Army card shows a recreation or amusement attendant category; no venue or employer is stated.","Check earlier signed work history and duty orders."),
    (475,35):row("Ronald B Turnbull","Independently documented wartime namesakes do not yet provide a signed link to this unnumbered filing. The strongest earlier-work candidate is withheld.","Seek the original British liaison or US personnel cross-reference and a second corroborator.",status=ID),
    (475,36):row("William Turnbull","Two literal Army leads and a same-name architect are not enough to assign records to the unnumbered filing.","Resolve name, service and occupation with two corroborating identifiers.",status=ID),
    (475,37):row("Campbell Turner","Trade advertisements document a director at Turner's Diplomatic School. They do not independently connect the director to this unnumbered filing or date appointment, departure or OSS work.","Check signed file and independent government or wartime bridge.",prior=Q),
    (475,38):row("Charles N Turner","The padded comparison missed, and literal Army and same-name service references do not resolve a common-name case.","Check the original field type and at least two corroborating identifiers.",status=ID),
    (475,39):row("Dora Turner","The name alone does not establish any of the directory or wartime matches or an earlier employer.","Seek signed middle name, recruiting record and prior work."),
    (475,40):row("Gladys Turner","A literal Army name and separate institutional biographies do not independently link to the unnumbered filing.","Confirm the signed identity and prior workplace rather than borrowing a namesake's later career.",status=ID),
    (475,41):coded("Hugh W Turner","The concordant April 1943 Army entry codes general-industry clerical work, not a named industrial employer.","Find signed employment history and the earlier unit or appointment."),
    (475,42):coded("John L Turner","The matched June 1945 intake records student status only. The other initialized cards do not resolve a school or the date of civilian study.","Check signed school or prior jobs and earliest OSS assignment."),
    (475,43):coded("John M Turner","The December 1942 reserve card records student status; neither the enrollment interval nor the institution is known. The numerous literal cards do not identify an employer.","Find signed college enrollment and activation or transfer orders."),
    (475,44):coded("Marden S Turner","The matching May 1943 record gives a manufacturing foreman code. The similarly named aviation story does not give an independent identity or factory match.","Find signed start and end dates and a named factory."),
    (476,6):row("Wilmore J Turner","The exact printed field selects an Army card with discrepant initials and name. The card's occupation is not assigned to Wilmore.","Find an original correction, signature and independent military identifiers before resolving the conflict.",prior=CON,old=CON_STATUS),
}
PINS = {(475,r):(a,d,c,layout) for r,a,d,c,layout in (
    (13,"name_agrees","1943-05-18","757",ENTRY), (19,"name_agrees","1942-04-27","999",ENTRY),
    (20,"name_conflict","1945-07-24","136",ENTRY), (23,"name_agrees","1943-04-23","619",ENTRY),
    (24,"name_agrees","1942-01-26","678",ENTRY), (25,"name_agrees","1942-11-03","992",RES),
    (28,"name_agrees","1946-01-29","345",ENTRY), (29,"name_agrees","1941-03-10","999",ENTRY),
    (31,"name_agrees","1942-02-13","736",ENTRY), (34,"name_agrees","1941-02-10","240",ENTRY),
    (41,"name_agrees","1943-04-17","118",ENTRY), (42,"name_agrees","1945-06-28","992",ENTRY),
    (43,"name_agrees","1942-12-12","992",RES), (44,"name_agrees","1943-05-19","592",ENTRY),
)}
PINS[(476,6)] = ("name_conflict","1942-01-21","525",ENTRY)
LITERALS = {(475,r):1 for r in (13,15,19,21,23,24,25,26,28,29,31,34,40,41,44)} | {
    (475,33):3,(475,36):2,(475,38):2,(475,42):29,(475,43):28,
}


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    old = [load_old(n) for n in OLD]
    idx, army, tech, codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=475",
             archival_identifier="RG 226, Entry A1-224, Box 789", locator="P. 475 rows 13–26 and 28–44; p. 476 row 6 (no other Turner entries from p. 476)."),
        dict(army,key=P+"army",locator="Scope-limited Box 789 Army and reserve field comparison; identifiers withheld."),
        dict(tech,key=P+"tech",locator="Army and reserve record layout; accession context only."),
        dict(codes,key=P+"codes",locator="Historical civilian occupation classifications; no dated work or employer inferred."),
    ]
    for k,key in {
        "turano":"nytimes-turano-obit-b969","persico":"persico-papers-turano-b969",
        "peedee":"ossog-turco-b969","turner38":"fsj-campbell-turner-1938-b970","turner42":"fsj-campbell-turner-1942-b970",
    }.items():
        docs.append(dict(prior_item(old,"sources",key),key=P+k))
    for k,url,title,creator,publisher,date,loc,quality in (
        ("board","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=73",
         "Report of the OSS Board, North African and Italian Theater","Office of Strategic Services","Hoover Institution Library & Archives",
         "1944","PDF image 73, printed p. 74, item XXXVII; Tumbiolo’s interview and civilian union role.",A),
        ("elia","https://www.elia.org.gr/userfiles/pdf_archieve/1946%205-2946%20Patras%2C%20KKE%2C%20Nationalists%2C%20Thessaloniki%2C%20Evia%2C%20OSS%20Base%2C%20Athens%2C%20ISLD%2C%20British%2C%20%5B4%20pgs%5D%20226-215-WN21205%20%28Admin%29.pdf#page=2",
         "United States Economic Research Unit, Athens: Weekly Letter","Jerome Sperling","Hellenic Literary and Historical Archive (ELIA)",
         "1946-05-29","PDF image 2, typed p. 1, office roster; Tunnell entry and verified protected field. No pre-OSS employment asserted.",A),
        ("ascsa","https://www.ascsa.edu.gr/index.php/archives/history-of-the-american-school-1882-1942-appendix-vi",
         "History of the American School 1882–1942, Appendix VI: members","Louis E. Lord","American School of Classical Studies at Athens",
         None,"List of members; Frederic Harold Tunnell Jr., Harvard A.B., Norton fellowship, and undated Suez teaching.",B),
        ("ascsa48","https://www.ascsa.edu.gr/archives/uploads/ASCSA_AR_67_1947-48.pdf#page=11",
         "Sixty-seventh Annual Report, 1947–1948",None,"American School of Classical Studies at Athens",
         "1948","PDF image 11; former member Frederic Tunnell returns, not evidence of an earlier salaried appointment.",B),
        ("genoa","https://unire.unige.it/bitstream/handle/123456789/12510/tesi33178836.pdf?group=an&isAllowed=y&sequence=1#page=133",
         "Ex pluribus unum: Come l’Office of Strategic Service ha rivoluzionato il sistema d’intelligence statunitense","Matteo Paglia","Università degli Studi di Genova",
         "2024–2025","PDF image 133; Missione Peedee and staff listing, not pre-OSS employment.",C),
        ("scotsman","https://www.scotsman.com/news/obituaries/ronald-turnbull-2469526",
         "Ronald Turnbull obituary",None,"The Scotsman",None,
         "Early career and British SOE paragraphs; employer evidence for a candidate not independently matched to the OSS filing.",C),
        ("gazette","https://www.thegazette.co.uk/London/issue/37412/supplement/285/data.pdf#page=1",
         "Supplement to the London Gazette, 9 January 1946",None,"The London Gazette",
         "1946-01-09","Issue 37412, p. 285; Ronald Bruce Turnbull’s honor and government-assistant title.",A),
    ):
        docs.append(source(P+k,url,title,creator,publisher,date,loc,quality))
    orgs = [
        existing_org(db,P+"american-school","29abce5d-fe96-5ed8-beb4-93560d4604cb"),
        existing_org(db,P+"harvard","45ddf347-21c6-59f5-a8ae-517418adf941"),
        existing_org(db,P+"diplomatic","f24ecbc7-450d-5c41-8fdf-a2e2286b41f2"),
        dict(key=P+"cio",canonical_name="Congress of Industrial Organizations",historical_name="Congress of Industrial Organizations",
             aliases=["CIO"],organization_type="labor federation",sector="labor_nonprofit_and_religion",country="United States",
             normalization_notes="The OSS interview says CIO without dating the work, naming a local, or identifying a payroll relationship. Do not substitute the later AFL–CIO."),
    ]
    refs={(475,13):("board",),(475,20):("elia","ascsa","ascsa48"),(475,21):("turano","persico"),
          (475,22):("peedee","genoa"),(475,35):("scotsman","gazette"),(475,37):("turner38","turner42")}
    variants={(475,20):["Frederic H. Tunnell","Frederic Harold Tunnell Jr."],(475,21):["Tony Turano"]}
    new = {
        (475,13):[result("cio","CIO","Union organizer","professional_affiliation","confirmed",A,
            "Civilian role recalled in wartime interview; no start or end date stated.",EARLY,
            "Tumbiolo's wartime interview identifies him as a CIO organizer in civilian life.",
            "This is union work before the documented wartime assignment; neither the affiliate nor employment arrangement is known.",("board",),("army",))],
        (475,20):[
            result("harvard","Harvard College","Undergraduate student","student","high",B,
                   "The institutional register records an A.B. in 1935; no enrollment start stated.",EARLY,
                   "The Athens register records a Harvard College A.B. for Frederic Harold Tunnell Jr. in 1935.",
                   "The degree documents education, not an employer.",("ascsa",),("elia",),end="1935"),
            result("american-school","American School of Classical Studies at Athens","Charles Eliot Norton Fellow",
                   "professional_affiliation","high",B,"Named in the 1935–36 membership and fellowship register.",EARLY,
                   "The school records Frederic Harold Tunnell Jr. as its 1935–36 Charles Eliot Norton Fellow.",
                   "The named fellowship is documented; the register does not establish salaried employment.",("ascsa",),("elia","ascsa48"),
                   start="1935",end="1936",location=("Athens",None,"Greece")),
            result(None,None,"Teacher; school unnamed","unknown","medium",B,"School register notes the occupation, but does not date the appointment.",OPEN,
                   "The Athens membership history lists Tunnell as a teacher in Suez.",
                   "The entry does not identify a school or dates; the placement relative to his first OSS service remains uncertain.",
                   ("ascsa",),("elia",),location=("Suez",None,"Egypt"))],
    }
    parts=[]
    for page in (475,476):
        cases={r:(v[0],BOX,v[2],1,v[3],v[4],variants.get((pg,r)),v[5],f"Box 789: {v[6]}",
                  (("army","tech","codes") if (pg,r) in PINS or (pg,r) in LITERALS or (pg,r)==(475,22) else ()) + refs.get((pg,r),()),
                  new.get((pg,r),[])) for (pg,r),v in ROWS.items() if pg==page}
        parts.append(assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                              reviewer="Before OSS: Box 789 union work, archaeology fellowship and earlier roles"))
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

    for r in (13,20,23,24,25,31,34,41,42,43,44):
        name,_,_,identity,_,note,_=ROWS[475,r]
        label=name.casefold().replace(" ","-")
        b=969 if r<=23 else 970
        timing="The Army or reserve intake date dates the category observation, not the end of a job or enrollment."
        amend("affiliations",f"{label}-occupation-b{b}",identity_confidence=identity,relationship_type="unknown",
              start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,date_precision=timing,research_notes=note)
        old_claim=prior_item(old,"claims",f"occupation-{label}-b{b}")["evidence_paraphrase"]
        cite(f"occupation-{label}-b{b}",old_claim+" "+timing,timing,("army","codes"),
             ("tech",)+refs.get((475,r),()),claim_type="occupation")
    cite("identity-barney-r-tumbiolo-b969",TUMB,"The Army intake and retrospective induction report should not be silently reconciled.",
         ("index","army","board"),claim_confidence="confirmed",publication_status="published")
    cite("identity-frederick-h-tunnell-b969",TUNNELL,"The 1946 letter supports identity and spelling, not the date of first OSS work.",
         ("index","army","elia","ascsa"),("ascsa48",),claim_confidence="confirmed",publication_status="published")
    cite("identity-anthony-turano-b969",TURANO,"The Bruehl connection is not securely dated before wartime.",("index","turano","persico"))
    amend("affiliations","anthony-turano-commercial-photographer-b969",research_notes=TURANO)
    cite("prewar-anthony-turano-photographer-b969",TURANO,"Occupation only; earliest commercial workplace unknown.",("turano",),("persico",))
    cite("identity-carmen-turco-b969",ROWS[(475,22)][5],
         "The 1945 unit roster supports wartime context, not previous employment.",("index","peedee","genoa"),("army",))
    amend("affiliations","campbell-turner-diplomatic-school-b970",organization_key=P+"diplomatic",
          start_date=None,end_date=None,date_precision="Advertisements in 1938 and 1942; dates of appointment and departure unknown.",
          research_notes=ROWS[(475,37)][5])
    cite("affiliation-campbell-turner-school-b970",ROWS[(475,37)][5],
         "Published advertisements date the director's role, not OSS identity or transfer.",("turner38","turner42"),("index",))
    cite("identity-conflict-wilmore-turner-b971",ROWS[(476,6)][5],
         "Identity conflict; the intake category is not attributed.",("index","army"))
    for pos,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        page,r=pos
        name,_,_,_,status,note,_=ROWS[pos]
        prev,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if pos in {(475,13),(475,20),(475,21),(475,22),(475,35),(475,37),(475,38),(476,6)} else prev
        a.update(key=f"{P}attempt-{page}-{r}",query_variant_type="box789_documentary_review",
                 query_text=f'"{name}": Box 789 p. {page}/{r}; earlier work, variants and scoped wartime evidence.',
                 rejection_reasons=RONALD if pos==(475,35) else note,
                 candidate_sources_rejected=int(status in {ID,CON_STATUS} or pos in {(475,21),(475,22),(475,28),(475,37)}))
        if pos==(475,35):
            batch["claims"].append(dict(key=P+"ronald-employer-candidate",person_id=u["person_id"],
                claim_type="other_pre_oss_affiliation",claim_text="A same-name British wartime candidate worked for London's Evening Standard before recruitment into SOE.",
                evidence_paraphrase="The obituary places journalism for the Evening Standard before SOE.",
                identity_match_assessment=RONALD,match_notes=RONALD,
                temporal_assessment="Clearly before the candidate's SOE recruitment, not independently linked to the OSS filing.",
                source_quality=C,claim_confidence="low",publication_status="withheld_low_confidence",
                sources=[dict(source_key=P+"scotsman"),dict(source_key=P+"gazette",support_type="context_only")]))
    EvidenceBundle.model_validate(batch)
    verify_cohort(db,archive,box=BOX,location=LOCATION,
                  printed={pos:PrintedRow(v[0],v[1]) for pos,v in ROWS.items()},
                  pinned=PINS,literal=LITERALS,padded_misses=frozenset({(475,21),(475,38)}),
                  exact_misses=frozenset({(475,22)}),
                  spelling_checks={(475,20):("TUNNELL","FREDERIC","H","JR"),(476,6):("TURNER","J","W")})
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
