"""Review all Box 830 filings without assigning jobs from name-only matches."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOC, DATE, P = 830, "230/86/43/02", "2026-12-12", "b1567-box830-"
OUT = ROOT / f"research/evidence-box830-closeout_batch-1567_{DATE}.json"
OLD = "evidence-page500-wheelock-to-white-review_batch-1010_2026-11-03.json"

WHICHER = (
    "Morningside's October 1943 issue identifies Theodore Morris Whicher, lists him with the former class of 1943, "
    "reports his second lieutenant commission in the Coast Artillery Corps, and announces Camp Haan as his next posting. "
    "Class designation is not a departure date or a job. The announcement does not establish his first military entry, "
    "actual Camp Haan arrival, or the sequence relative to OSS."
)
WHISONANT = (
    "The Smithsonian's Scurlock Studio finding aid lists A. Lafayette Whisonant in Box 51 and Mr. Lafayette Whisonant in Box 88. "
    "These are photograph index entries, not occupations. No dated wartime or identity bridge ties either listing to the OSS jacket."
)
WHITAKER = (
    "Penn's finding aid identifies professor Arthur Preston Whitaker. The single Army literal lacks an identity bridge, and its "
    "recorded birth-year code does not corroborate the Penn candidate. Neither the professorship nor the unlinked Army card "
    "can be assigned to this unnumbered OSS filing."
)

ROWS = {
    (499,37):row("Leroy E Wheeler","One literal Army card lacks an independent bridge; Leroy and Le Roy spelling searches did not establish a dated prior job.",
        "Check the signed given-name spelling and match independently dated work or service.",status=ID),
    (499,38):row("Lois E Wheeler","Civilian, obituary and exact-name OSS searches did not tie this unnumbered filing to an earlier workplace.",
        "Recover the signed middle name and recruitment or prior-work information."),
    (499,39):row("Margaret I Wheeler","The printed middle initial does not independently connect the civilian and obituary leads to a wartime assignment or earlier work.",
        "Find the signed full name and two corroborating identifiers before attaching an earlier career."),
    (499,40):row("Nelson O Wheeler","The short protected field missed when padded. The single literal is not a substitute for the printed field or independent identity evidence.",
        "Check the original protected field and signed middle name; seek dated work only after an independent match.",status=ID),
    (499,41):row("Raymond K Wheeler","The padded comparison missed. Three literals are not a match and do not establish a prior job or branch for the OSS filing.",
        "Recover the original identifier and signed full name before comparing the different Army observations.",status=ID),
    (499,42):row("Roderick D Wheeler","Two unlinked Army literals represent separate wartime intake observations. Neither dates a job or independently identifies this unnumbered filing.",
        "Find signed orders and a second identifier; do not equate reserve intake with active service.",status=ID),
    (499,43):row("Sydney W Wheeler","Sydney and Sidney variants and earlier-work searches did not supply a wartime link and dated prior employer.",
        "Use the signed surname and given name from the file to check period sources."),
    (499,44):row("William C Wheeler","The protected comparison missed when padded, and twenty unlinked Army literals do not identify the indexed Captain or a prior employer.",
        "Compare signed commissioning and personnel-file evidence; keep the neighboring William Wheeler filings distinct.",status=ID),
    (499,45):row("William J Wheeler","The index says Navy in the notes. Seventeen literal Army results do not prove Navy identity, a change of branch or a prior job.",
        "Find Navy muster or appointment evidence with two independent identifiers before using any same-name result.",status=ID),
    (499,46):row("William M Wheeler Jr.","The index labels this distinct filing Civilian and includes Jr. Neither identifies an employer; similar unsuffixed military and newspaper mentions are not linked.",
        "Check the signed suffix and initial in a contemporary civilian appointment or work history."),
    (500,1):row("Harold J Wheelock","The printed note reads 'and Hea' and is not expanded. Neither unlinked Army literal or name-variant lead fixes the clipped wording or supplies an earlier job.",
        "Read the original jacket and any cross-reference before linking an earlier appointment.",status=ID),
    (500,2):row("Mabel Wheelwright","Exact-name and period-source searching did not connect the filing to a dated prior workplace; the uncommon name alone is insufficient.",
        "Check the original civilian work or enrollment statement and signed name."),
    (500,3):row("Alice B Whelan","Civilian, institutional and exact-name OSS leads lack the matching identifiers and dates needed to attach a prior workplace.",
        "Recover signed middle name and dated work or an earlier government appointment."),
    (500,4):row("Donald C Whelan","The exact Army comparison missed. Similar Whelan and Whalen military names do not establish a protected match or a previous employer.",
        "Check the protected field and branch before assigning any prior work or unit.",status=ID),
    (500,5):row("Howard W Whelton","Search variants including Welton are leads, not corrections; no source linked the indexed person to earlier work.",
        "Confirm the signature and spelling against a dated work record."),
    (500,6):row("Frederick C Whetzel","Whetzel and Wetzel references do not independently identify the indexed person or date a preceding role.",
        "Recover signed middle name and corroborating earlier work or service."),
    (500,7):row("Joshua C Whetzel","The Western Pennsylvania Conservancy and oral history cover Joshua C. Whetzel Jr. and his later career. The index has no suffix, and the later records do not establish the wartime identity or an earlier employer.",
        "Check signed name and suffix, then service dates and a work document before attributing the later namesake's career.",status=ID),
    (500,8):row("Theodore M Whicher",WHICHER,"Check student registers, active-duty and OSS appointment orders; seek any work before service.",
        prior=H,old="completed"),
    (500,9):row("Glenn H Whidden","Later records-release pointers were screened as discovery leads, but no document reviewed linked the OSS filing to a dated prior employer. A later intelligence record would not itself establish earlier work.",
        "Find a wartime record with full identity and an earlier dated workplace before drawing a career connection.",status=ID),
    (500,10):row("Dorothy L Whiddon","Whiddon, Whidden and initialized civilian-name searches did not corroborate an earlier job for the indexed person.",
        "Verify the signed spelling and middle name; check signed prior-work information."),
    (500,11):row("Dana de Peyst Whipple","Search spacing and fuller middle-name variants did not independently identify a wartime placement or employer; the unusual printed form is retained.",
        "Check the signed spelling and whether the middle name is abbreviated before attaching prior roles."),
    (500,12):coded("Dick W Whipple","Exact concordance supports the April 1944 Army intake's surveyor category, not the name of a surveyor's employer or the date the work ended.",
        "Seek a period survey office record or signed prior-work record naming the employer.",prior=F),
    (500,13):coded("Marcel J.A. Whipple","Exact concordance supports the March 1943 intake's general woodworking category. Other Whipples do not establish his employer; the card dates the observation, not the work.",
        "Look for independently matched workshop or manufacturer records and the date of first OSS placement.",prior=F),
    (500,14):row("Lafayette Whisonant",WHISONANT,"Check full signed name and dates in the OSS file and the Scurlock sitting records before assigning an identity or workplace.",status=ID),
    (500,15):row("Margaret T Whiston","Searches for the full initialized name and near-surname variants did not link a period directory or obituary occupation to the OSS filing.",
        "Obtain signed middle name and dated recruitment or earlier work from the original file."),
    (500,16):row("Arthur Whitaker",WHITAKER,"Recover signed full name and two identifiers before attributing a professorship or military work.",status=ID),
}
RANKS = {(499,44):"Capt.",(499,46):"Civilian"}
NOTES = {(499,45):"Navy",(500,1):"and Hea"}
PINS = {(500,12):("name_agrees","1944-04-03","064",ENTRY),(500,13):("name_agrees","1943-03-25","433",ENTRY)}
LITERALS = {
    (499,37):1,(499,40):1,(499,41):3,(499,42):2,(499,44):20,(499,45):17,
    (500,1):2,(500,12):1,(500,13):1,(500,16):1,
}
PADDED_MISSES = frozenset({(499,40),(499,41),(499,44),(500,8)})
EXACT_MISSES = frozenset({(500,4)})


def verify_box(db,archive):
    verify_cohort(db,archive,box=BOX,location=LOC,
        printed={pos:PrintedRow(v[0],v[1],RANKS.get(pos,""),NOTES.get(pos,"")) for pos,v in ROWS.items()},
        pinned=PINS,literal=LITERALS,exact_misses=EXACT_MISSES,padded_misses=PADDED_MISSES,
        literal_observations={(500,16):(("1944-10-11","306",ENTRY),)})


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    verify_box(db,archive)
    old = [load_old(OLD)]
    idx,army,tech,codes = official()
    docs = [
        dict(idx,key=P+"index",archival_identifier="RG 226, Entry A1-224, Box 830",
            locator="Printed p. 499 rows 37–46 and p. 500 rows 1–16; protected fields withheld."),
        dict(army,key=P+"army",locator="Scoped Box 830 intake comparisons; exact identifiers withheld."),
        dict(tech,key=P+"tech",locator="Army intake layout and observation dates; not employment intervals."),
        dict(codes,key=P+"codes",locator="1944 Army category 0-64 and 1943 Army category 4-33; labels are not employers."),
        dict(prior_item(old,"sources","morningside-theodore-whicher-b1010"),key=P+"morningside"),
        source(P+"penn-finding-aid","https://archives.upenn.edu/collections/finding-aid/upt50w577/",
            "Arthur P. Whitaker papers",None,"University of Pennsylvania University Archives",None,
            "Biographical note, Arthur Preston Whitaker. Unlinked candidate, not evidence of OSS affiliation.",B),
        source(P+"scurlock","https://sirismm.si.edu/EADpdfs/NMAH.AC.0618.S04.02.pdf#page=158",
            "Scurlock Studio Records: Photograph File, Mn–Z",None,"Smithsonian National Museum of American History Archives Center",None,
            "PDF pp. 158 and 232; Boxes 51 and 88 photo index names. Unlinked identity leads, not employment.",A),
        source(P+"whetzel-conservancy",
            "https://waterlandlife.org/wpc-dedicates-new-trail-in-honor-of-former-president-andboard-chairman-conservationist-joshua-c-whetzel-jr/",
            "New trail honoring Joshua C. Whetzel Jr.",None,"Western Pennsylvania Conservancy",None,
            "Later career of a suffixed candidate; no wartime proof for this OSS entry.",B),
    ]
    orgs = [existing_org(db,P+k,oid) for k,oid in (
        ("college","c10e0a10-87f6-52bc-85d8-0f27849ef80c"),("coast","991cf5cd-e4da-5c68-8028-f4f57adb2086"),
    )]
    refs={(500,7):("whetzel-conservancy",),(500,8):("morningside",),
          (500,14):("scurlock",),(500,16):("penn-finding-aid",)}
    army_scope=set(PINS)|set(LITERALS)|PADDED_MISSES|EXACT_MISSES
    batch=dict(bundle_version=P+"v1",reviewer="Before OSS: Box 830 literal-name controls and dated source review",
        sources=[dict(d,access_date=DATE) for d in docs],organizations=orgs,
        affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for page in (499,500):
        cases={r:(v[0],BOX,v[2],1,v[3],v[4],["Theodore Morris Whicher"] if (p,r)==(500,8) else None,
                  v[5],v[6],(("army","tech","codes") if (p,r) in army_scope else ())+refs.get((p,r),()),[])
               for (p,r),v in ROWS.items() if p==page}
        part=assemble(db,started,completed,docs,orgs,cases,prefix=f"{P}p{page}-",page=page,access_date=DATE)
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            pos=(page,r)
            if cases[r][5] in {ARCHIVE,ID}:
                u["archival_review_priority"]="high"
            a.update(query_variant_type="box830_documentary_review",research_agent_version=P+"v1",
                query_text=f'"{cases[r][0]}": printed p. {page}, row {r}; exact and name-variant OSS, period work, newspaper and institutional leads.',
                rejection_reasons=ROWS[pos][5],
                candidate_sources_rejected=LITERALS.get(pos,0) if pos not in PINS else 0)
        for k in ("person_updates","research_attempts"):
            batch[k].extend(part[k])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,identity,timing,*links):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              match_notes=identity,identity_match_assessment=identity,temporal_assessment=timing,
              sources=[dict(source_key=P+k,locator_override=loc,support_type=support) for k,loc,support in links])

    support="supports"
    for r,slug,category,code_page in (
        (12,"dick-w-whipple","surveyor",171),(13,"marcel-j-a-whipple","skilled general woodworking worker, not elsewhere classified",173),
    ):
        note=ROWS[(500,r)][5]
        timing="The documented intake date is a civilian category observation, not a work interval, separation date or OSS appointment."
        _,date,code,_=PINS[(500,r)]
        amend("affiliations",f"{slug}-army-occupation-row{r}-b1010",end_date=None,date_precision=timing,
              pre_oss_temporal_basis=OPEN,research_notes=note)
        revise(f"occupation-{slug}-row{r}-b1010",f"The Army intake dated {date} records the civilian category {category}. It does not name a workplace.",
               note,timing,("army",f"{date}; civilian code {code}; protected field withheld",support),
               ("codes",f"PDF image {code_page}",support),("tech","PDF images 44–46","context_only"))
    amend("affiliations","theodore-whicher-morningside-student-b1010",organization_key=P+"college",end_date=None,
          date_precision="Former class of 1943, as described in October 1943; exact attendance and departure dates not supplied.",
          pre_oss_temporal_basis=OPEN,research_notes=WHICHER)
    revise("student-theodore-whicher-morningside-b1010",
           "Morningside College's October 1943 bulletin records earlier study by identifying Whicher with its former class of 1943.",
           WHICHER,"Earlier student affiliation; the exact interval and timing relative to OSS are not established.",
           ("morningside","Printed pp. 7–8",support))
    amend("affiliations","theodore-whicher-coast-artillery-b1010",organization_key=P+"coast",
          date_precision="October 1943 announcement of commission and planned Camp Haan posting; month of appointment not established.",
          research_notes=WHICHER)
    revise("military-theodore-whicher-coast-artillery-b1010",
           "In October 1943 Morningside reported that Whicher had received his Coast Artillery second lieutenant commission and would be posted to Camp Haan.",
           WHICHER,"Commission and planned posting are documented; first active duty, arrival and OSS sequence are not established.",
           ("morningside","Printed p. 8, Service Notes",support))
    return EvidenceBundle.model_validate(batch)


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
    args.output.write_text(json.dumps(bundle.model_dump(exclude_unset=True,mode="json"),
                                     ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
