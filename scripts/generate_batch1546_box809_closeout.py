"""Review Box 809, distinguishing earlier teaching, dated service and unresolved repeats."""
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
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import AMB, CON_STATUS, F, Q, U, coded, row
from scripts.generate_batch1536_box800_closeout import existing_from
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, DATE, LOCATION, P = 809, "2026-12-07", "230/86/42/06", "b1546-box809-"
OUT = ROOT / f"research/evidence-box809-closeout_batch-1546_{DATE}.json"
OLD = ("evidence-page486-voyer-to-vydra-review_batch-991_2026-10-30.json",
       "evidence-page486-vyhnal-to-wadsworth-review_batch-992_2026-11-03.json")
EMP, EARLIER = "verified_employer_found", "documented_prewar_employer_found"

DUP = ("The Penn papers describe Alexander Vucinich’s education, and two scholarly studies independently place an "
       "Alexander Vuchinich in OSS work. These sources establish a serious person-level lead but do not distinguish "
       "the two exact printed Alexander S Vuchinich filings, only one of which has a protected field. "
       "Neither folder is merged or assigned the candidate’s work or education. Wayne S Vucinich is separately documented.")
WAYNE = ("The Hoover finding aid records a 1939 history teaching assistantship, a 1941 doctorate and a 1942 OSS start. "
         "Stanford and Berkeley accounts corroborate the wartime identity and education. Those accounts do not date "
         "the end of the teaching or exclude a job between the assistantship and OSS. The teaching remains documented "
         "earlier work; Berkeley graduate study and doctoral research in Prague are educational, not additional employment.")
GEORGE = ("The wartime OSS personnel survey gives the exact initialized name and agrees with the index’s protected field "
          "after its leading zero is restored. It reports Pan American Airways in Africa, an October 1942 direct Army commission, "
          "and OSS assignment in August 1943. The Congressional account and obituary place the civilian airport work in "
          "Accra and the Army command in Lagos. One source calls him airport manager and another assistant airport manager; "
          "the sources do not show whether the title changed. The enlisted-file padded miss is not conflicting evidence.")
VROOM = ("A January 1944 notice identifies an Army captain and Princeton alumnus with this unusual name, middle initial and "
         "suffix. Its reference to a future instructing assignment in Princeton, New Jersey does not identify the appointing "
         "institution or establish that he took the post. The index and notice support a candidate, not a signed OSS "
         "employment history. A 1949 Senate record corroborates Army identity context, not an earlier employer.")
VREELAND = ("Yale's Yale-China Association finding aid names Herbert H. Vreeland Jr. as trustee, executive secretary and treasurer. "
            "Army publications include initialized Vreeland names with different suffixes. The correspondence span is not an "
            "individual appointment interval, and neither candidate is linked to this unnumbered OSS filing.")

ROWS = {
    3:row("Lazareth Vracarich","The padded comparison missed. A January 1941 literal and a later obituary for an Army officer named Lazar Vracarich supply leads. The obituary’s 1960s brokerage job is not a pre-OSS employer, and the military link is not independently tied to the printed field.","Find a signed spelling, first enlistment and contemporaneous workplace before adopting the candidate.",status=ID),
    4:row("Mary T Vranesh","Exact and initialized variants did not establish a dated earlier appointment and signed wartime identity for the unnumbered filing.","Recover the full signed name and an independent civil or wartime work record."),
    5:coded("John Vratimos","The protected November 1942 card records an unskilled transportation-equipment construction category, not a named works or company.","Locate a signed civilian employer statement and the first service assignment.",prior=F),
    6:row("George Vrbanic","A March 1941 literal lacks a protected identity bridge and supplies no usable civilian category. Similar surnames are not evidence of an alias.","Recover the signed name and independently dated work or service.",status=ID),
    7:coded("George W Vredenburg","The protected June 1941 card records pressmen and plate printers. Historical Rochester printed sources name a Vredenburg printing firm but do not connect this individual to it.","Use a signed work statement and an independently dated trade or plant record.",prior=F),
    8:row("Herbert H Vreeland",VREELAND,"Use the signed suffix, branch and appointment dates to distinguish the Yale-China trustee and later initialized candidates.",status=ID),
    9:row("Guysbert B Vroom Jr.",VROOM,"Check the Princeton class archive, Army schooling orders and the indexed jacket; do not assign the university as an employer.",identity=Q,status=ID),
    10:row("Frances Elinor Vrydaugh","The exact full name and variant Vrydaugh results did not supply both a dated earlier role and an independent OSS identity link.","Find the signed name, local chronology and employment details."),
    11:row("James B Vuchetich","An October 1942 Reserve literal and a same-name Army veteran obituary do not independently tie the record to this filing or establish an active-duty date. No named employer was found.","Compare signed service record and precisely dated work, without treating Reserve entry as a dated job.",status=ID),
    12:row("Alexander S Vuchinich",DUP,"Review the protected jacket alongside Penn's personal papers and the original OSS documents credited in the research.",prior=AMB,old=CON_STATUS),
    13:row("Alexander S Vuchinich",DUP,"Review this unnumbered jacket alongside the numbered one; require a direct bridge before applying the historian’s chronology.",prior=AMB,old=CON_STATUS),
    14:row("Wayne S Vucinich",WAYNE,"Check a Berkeley payroll or appointment record and the signed OSS accession for the actual end of teaching.",prior=H,old=EMP,status=EARLIER),
    15:row("Pierre A Vuille","Francophone name and accent variants did not provide an independently matched wartime appointment. A modern namesake’s law practice cannot supply historical work.","Recover the full signed identity and contemporary occupation or service."),
    16:row("Daniel Vujnovich","Daniel Vujovick is an alternative spelling lead only. The neighboring George M Vujnovich evidence is specific to George and does not establish either Daniel’s identity.","Compare both Daniel jackets and two identifiers; no conflation with George.",prior=AMB,status=ID),
    17:row("George M Vujnovich",GEORGE,"Seek the original Pan Am appointment and the Army base posting to clarify the airport title and exact civilian job start.",prior=H,old=EMP,identity=F),
    18:row("Daniel Vujovick","A nearby Daniel Vujnovich filing is not a verified duplicate or name correction. No matched signed work record was found.","Compare original signatures and second identifiers; keep both files separate.",prior=AMB,status=ID),
    19:row("Theodore Vukelich","The spelling and related-name variants did not support an independent wartime-to-civilian link for this unnumbered record.","Recover signed middle name and a dated job or branch."),
    20:row("Joseph Vukmanic","Punctuation and South Slavic variants provided discovery leads without corroborating signed identity or pre-OSS work dates.","Review the unnumbered jacket for original name and appointment chronology."),
    21:row("George Vuletic","The protected April 1943 intake agrees with the printed name, and the Army historical roster corroborates OSS service. The reviewed civilian code is not sufficient to name a usable earlier occupation; the roster concerns OSS itself.","Seek the signed civilian occupations and first Army assignment; do not treat his OSS role as the pre-OSS role.",prior=F),
    22:row("Carr Vuletich","Carr and later Vuletich variants did not independently identify this filing. George Vuletic’s Army match does not apply.","Recover the original signature, full name and a dated assignment."),
    23:row("Ladislav Hugh Vydra","Historical and Czech spelling leads did not match both the indexed Hugh and a wartime-to-civilian chronology. Modern business records and similar surnames do not qualify.","Compare a signed name or alias and two dated wartime or civil corroborators."),
    24:row("William Vyhnal","Name variants and dated directories did not identify an earlier workplace for the specific unnumbered filing.","Find the signed original name, wartime appointment and civilian work history."),
}

PINS = {(486,r):("name_agrees",day,code,ENTRY) for r,day,code in (
    (5,"1942-11-05","905"),(7,"1941-06-11","448"),(21,"1943-04-15","993"))}
LITERAL = {(486,r):1 for r in (3,5,6,7,11,21)}
PADDED = frozenset({(486,3),(486,17)})
FIELDS = {9:("Capt.",""),14:("Lt. (jg)","USNR")}


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify_cohort(db,archive,box=BOX,location=LOCATION,printed={
        (486,r):PrintedRow(v[0],v[1],*FIELDS.get(r,("",""))) for r,v in ROWS.items()},
        pinned=PINS,literal=LITERAL,padded_misses=PADDED)
    old=[load_old(n) for n in OLD]
    idx,army,tech,codes=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=486",locator="Box 809, printed p. 486 rows 3–24; protected fields withheld."),
          dict(army,key=P+"army",locator="Box 809 protected comparison and separate initialized-name observations."),
          dict(tech,key=P+"tech",locator="Intake and Reserve enrollment fields, not intervals of civilian work."),
          dict(codes,key=P+"codes",locator="Historical occupational category list; no employer field.")]
    for k,prior in (
        ("wayne","oac-wayne-vucinich-b991"),("stanford","stanford-wayne-vucinich-b991"),
        ("congress09","congress-vujnovich-2009-b991"),("congress10","congress-vujnovich-2010-b991"),
        ("la","latimes-vujnovich-b991"),("roster","arsof-vuletic-b991"),
    ):
        docs.append(dict(prior_item(old,"sources",prior),key=P+k))
    for k,url,title,author,publisher,date,locator,q in (
        ("board","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=69",
         "Report of the OSS Board, North African and Italian Theater","Office of Strategic Services","Hoover Institution Library & Archives",
         "1944","Digital object 331573, PDF image 69, printed p. 70, item XIII; names Pan American Airways, October 1942 commission and August 1943 OSS assignment.",A),
        ("berkeley","https://ihouse.berkeley.edu/alumni/notable-alumni","Notable Alumni: Wayne Vucinich",None,
         "International House, University of California, Berkeley",None,"Biographical entry; graduate study including Charles University, followed by OSS.",B),
        ("penn","https://archives.upenn.edu/collections/finding-aid/upt50v986/","Alexander Vucinich Papers",None,
         "University of Pennsylvania University Archives",None,"UPT 50 V986 biographical note; University of Belgrade degree and Berkeley M.A. in 1941.",B),
        ("biber","https://hrcak.srce.hr/file/280840#page=3","Neuspeh jedne misije","Dušan Biber",
         "Časopis za suvremenu povijest","1990","PDF image 3; discussion of a spring 1943 OSS analytical assignment by Alexander Vuchinich.",C),
        ("acta","https://zdjp.si/wp-content/uploads/2024/12/Acta-Histriae-32-2024-4-Gorazd-Bajc-Toma%C5%BE-Hvala-Darko-Fri%C5%A1.pdf#page=40",
         "Contribution to the Biography of Franc Snoj – American Years, 1941–1943","Gorazd Bajc, Tomaž Hvala and Darko Friš",
         "Acta Histriae","2024","PDF image 40; names Wayne and Alexander and distinguishes their wartime biographical context.",C),
        ("vroom","https://newspaperarchive.com/bath-independent-jan-13-1944-p-7/","Bath Independent: January 13, 1944",None,
         "Bath Independent","1944-01-13","Page 7, Vroom notice; Army captain, Princeton alumnus, prospective instructor posting without institution.",C),
        ("vroom-senate","https://www.govinfo.gov/content/pkg/GPO-CRECB-1949-pt1/pdf/GPO-CRECB-1949-pt1-7-1.pdf#page=95",
         "Congressional Record: Senate, 1949",None,"U.S. Government Publishing Office","1949",
         "PDF image 95, printed p. 391; Army entry for Guysbert Bogart Vroom Jr., postwar identity context only.",A),
        ("vracarich","https://www.washingtonpost.com/archive/local/2000/10/10/obituaries/a7e74430-87e6-42d1-8c85-77ea200ad48c/",
         "Obituaries: Lazar Vracarich",None,"The Washington Post","2000-10-10","Retired Army officer of similar name; brokerage employment is explicitly postwar.",C),
        ("vreeland","https://ead-pdfs.library.yale.edu/2898.pdf#page=47","Yale-China Association records",None,
         "Yale University Library",None,"RU 232, Box 100 folders 815–816; correspondence and roles for Herbert H. Vreeland Jr.",B),
        ("vreeland-army","https://www.armyupress.army.mil/Portals/7/combat-studies-institute/csi-books/OrderofBattle2.pdf#page=333",
         "Order of Battle of the United States Army, 1919–1941",None,"U.S. Army Center of Military History",None,
         "PDF image 333; same-initialed Vreeland candidate in Organized Reserve entries.",A),
        ("print","https://tile.loc.gov/storage-services/public/gdcmassbookdig/rochesterpowerci01roch/rochesterpowerci01roch.pdf#page=90",
         "Rochester, the Power City",None,"Library of Congress digital copy",None,
         "PDF image 90, printed p. 78; Vredenburg & Co. directory entry; does not establish an employment link.",C),
        ("vuchetich","https://www.legacy.com/us/obituaries/name/james-vuchetich-obituary?pid=191626639",
         "James B. Vuchetich obituary",None,"Hitzeman Funeral Home / Legacy","2019-02",
         "Names a WWII Army veteran, no dated appointment or earlier workplace.",C),
    ):
        doc=source(P+k,url,title,author,publisher,date,locator,q)
        if k=="board":
            doc["archival_identifier"]="Hoover Institution Library & Archives digital object 331573"
        docs.append(doc)
    orgs=[existing_from(db,old,k) for k in (
        "uc-berkeley-b991","pan-american-b991","us-army-b991","university-belgrade-b991")]
    orgs.append(existing_org(db,P+"charles","4cd0dfa2-2869-5dce-a026-7b5e0fd9a140"))
    refs={3:("vracarich",),7:("print",),8:("vreeland","vreeland-army"),9:("vroom","vroom-senate"),
          11:("vuchetich",),12:("penn","biber","acta"),13:("penn","biber","acta"),14:("wayne","berkeley","stanford"),
          17:("board","congress09","congress10","la"),21:("roster",)}
    scope={r for _,r in set(PINS)|LITERAL.keys()|PADDED}
    cases={r:(v[0],BOX,v[2],1 if r==24 else 2,v[3],v[4],None,v[5],v[6],
              (("army","tech","codes") if r in scope else ())+refs.get(r,()),[]) for r,v in ROWS.items()}
    cases[14]=(*cases[14][:-1],[
        result("charles","Charles University","Doctoral research student","student","high",B,
               "Doctoral research in Prague, 1937–38.",EARLY,
               "Hoover dates Vucinich’s doctoral research at Charles University to 1937–38; Berkeley corroborates he studied there.",
               "Educational research affiliation, not a university appointment or employer.",("wayne","berkeley"),("stanford",),
               start="1937",end="1938",location=("Prague",None,"Czechoslovakia")),
        result(None,"University of California, Berkeley","Graduate student in history","student","high",B,
               "Degrees span 1936–41; doctorate awarded in 1941.",EARLY,
               "Hoover and Berkeley record Vucinich’s graduate study and 1941 doctorate.",
               "Graduate education is separate from the documented earlier teaching assistantship.",("wayne","berkeley"),("stanford",),
               end="1941",location=("Berkeley","California","United States")),
    ])
    batch=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=486,
                   reviewer="Before OSS: Box 809 employment chronology, wartime personnel board, and separate repeated filings")

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,match,timing,support,context=(),**fields):
        cites=[dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context]
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=match,match_notes=match,temporal_assessment=timing,sources=cites,**fields)

    for r,stem,category in ((5,"john-vratimos","unskilled transportation-equipment construction other than cars or aircraft"),
                            (7,"george-w-vredenburg","pressmen and plate printers")):
        note=ROWS[r][5]
        timing="Army intake is the observation date, not an employer, a civilian employment interval or an OSS accession date."
        amend("affiliations","vratimos-occupation-b991" if r==5 else "vredenburg-occupation-b991",
              end_date=None,relationship_type="unknown",pre_oss_temporal_basis=OPEN,date_precision=timing,research_notes=note)
        revise(f"occupation-{stem}-b991",f"The protected Army observation dated {PINS[486,r][1]} records the category: {category}.",
               note,timing,("army","codes"),("tech",)+refs.get(r,()))

    amend("affiliations","wayne-vucinich-berkeley-b991",employer_name_status="named",end_date=None,
          immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,research_notes=WAYNE,
          date_precision="Teaching appointment in 1939; doctorate in 1941 and OSS start in 1942 are separate events.")
    for k in ("berkeley-wayne-vucinich-immediate-b991","berkeley-wayne-vucinich-civilian-b991"):
        revise(k,"Hoover’s chronology names a 1939 history teaching appointment at Berkeley, before Vucinich’s OSS accession in 1942.",
               WAYNE,"Documented earlier work; no individual payroll end date or immediate handoff established.",("wayne",),
               ("berkeley","stanford"),claim_type="other_pre_oss_affiliation")
    revise("identity-wayne-s-vucinich-b991",WAYNE,WAYNE,"His education and wartime affiliation are corroborated; the last civilian position is unproven.",
           ("index","wayne","stanford"),("berkeley",))

    amend("affiliations","george-vujnovich-pan-am-b991",start_date=None,end_date="1942-10",employer_name_status="named",
          role_title="Airport management employee",occupation="airport management",identity_confidence=F,claim_confidence="confirmed",
          source_quality=A,research_notes=GEORGE,date_precision="Commission reported in October 1942, following Pan Am airport work; exact starting date and title sequence unknown.")
    amend("affiliations","george-vujnovich-army-b991",start_date="1942-10",end_date="1943-08",
          identity_confidence=F,claim_confidence="confirmed",research_notes=GEORGE,
          date_precision="Contemporary OSS report gives October 1942 commission and August 1943 OSS assignment; location derives from retrospective testimony.")
    amend("affiliations","george-vujnovich-belgrade-b991",identity_confidence=F)
    revise("identity-george-m-vujnovich-b991",GEORGE,GEORGE,"The wartime survey dates the two transitions.",
           ("index","board"),("congress09","la"),claim_confidence="confirmed",source_quality=A)
    revise("pan-am-george-vujnovich-b991","A wartime OSS personnel survey states that he worked for Pan American Airways in Africa before his October 1942 commission.",
           GEORGE,"Last documented civilian employer; assistant-manager versus manager wording is preserved without assuming promotion.",
           ("board","congress09","la"),claim_confidence="confirmed",source_quality=A)
    revise("army-george-vujnovich-b991","The wartime survey dates Army commissioning to October 1942 and assignment to OSS to August 1943.",
           GEORGE,"The commission and OSS assignment are dated to month, not day.",("board","congress09"),("la",),claim_confidence="confirmed",source_quality=A)
    revise("identity-george-vuletic-b991",ROWS[21][5],ROWS[21][5],
           "April 1943 is Army intake; the wartime roster does not give civilian jobs.",("index","army","roster"),("tech","codes"))
    distinct_groups=((12,13,14),(16,17,18),(21,22))
    people={r:u["person_id"] for r,u in zip(ROWS,batch["person_updates"],strict=True)}
    for group in distinct_groups:
        if len(set(people[r] for r in group)) != len(group):
            raise ValueError("Keep the reviewed groups separate absent a direct signed identity bridge.")

    for r,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[r]
        if status in {ARCHIVE,CON_STATUS,ID}:
            u["archival_review_priority"]="high"
        a.update(query_variant_type="box809_documentary_review",
                 query_text=f'"{name}": Box 809 p. 486/{r}; dated civilian directory, official wartime or variant-name checks.',
                 rejection_reasons=note,candidate_sources_rejected=int(status in {ID,CON_STATUS} or r in (7,15,23)))
    EvidenceBundle.model_validate(batch)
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
