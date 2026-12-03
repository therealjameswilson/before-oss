"""Recheck Box 592 and distinguish Pearson's editorial projects from employment."""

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

DATE, BOX, PAGE, LOC, P = "2026-12-03", 592, 361, "230/86/38/03", "b1328-p361-"
OUT = ROOT / f"research/evidence-box592-closeout_batch-1328_{DATE}.json"
PRIOR = ROOT / "research/evidence_institutional-pathways_batch-011_2026-07-29.json"
U, H, PR = "unresolved", "high_confidence", "probable"
ID_REVIEW, EMP = "needs_identity_review", "verified_employer_found"
NORMAN, AMOS = 30, 34
YALE = "https://ead-pdfs.library.yale.edu/1856.pdf"
ACADEMY = "https://poets.org/academy-american-poets/contributor/norman-holmes-pearson"
STATE = "https://history.state.gov/departmenthistory/people/peaslee-amos-jenkins"
AIR = "https://airforceescape.org/newsletters/index-to-newsletters/index-to-evaders-and-pows-m-z/"
MATCH_NORMAN = (
    "The indexed name and initial align with Norman Holmes Pearson, whom Yale independently "
    "identifies as both a member of the English faculty and an OSS officer. His papers name the "
    "same earlier editions and distinguish those projects from the faculty appointment."
)
TIMING_NORMAN = (
    "Yale dates the appointment to 1941 and the Academy of American Poets dates recruitment to 1942. "
    "The dates describe different events; they do not establish his last day at Yale, his effective "
    "OSS appointment, or whether another role intervened. Yale remains his latest documented civilian employer."
)
CASES = {
    16:("Frank J Pearce","T-4",H,
        "The exact Army card dates March 1941 entry and a broad group of general farm hands. It supplies no farm, location or employing arrangement.",
        "Find the civilian work records and the earliest Army duty orders.",()),
    17:("George W Pearce","1st Lt",H,
        "The exact Army enlistment card dates November 1942 entry and the guards and watchmen group. Neither the job site nor the date of commission is established by the card.",
        "Find the employer, signed commission and preceding duty station.",()),
    18:("Hollingsworth, Pearce","Sgt",U,
        "The first-name column really ends in a comma. The exact Army comparison was empty; neither an altered spelling nor the earlier deceased namesake is adopted.",
        "Check the full signed name, enlisted branch, and dated predecessor work in the original jacket.",()),
    19:("Joseph T Pearce","Pvt",H,
        "The exact Army card dates January 1942 entry and a cooks' category, not an establishment or a specific kitchen.",
        "Find the workplace and first Army-to-OSS transfer orders.",()),
    20:("Ronald H Pearce","Maj",U,
        "The escape-and-evasion index lists an Australian Ronald H. Pearce. An aviation archive identifies a similarly named Australian airman as a flight lieutenant; neither source connects him to the indexed major or to OSS.",
        "Locate the original officer file and compare the candidate's signed service record before assigning a unit.",("evasion-lead","aviation-lead")),
    21:("Stanley R Pearce","Caf-5",U,
        "The CAF-5 grade and R initial do not resolve earlier civilian jobs or possible namesakes.",
        "Find the signed appointment and preceding workplace.",()),
    22:("Dorothy N Pearson",None,U,
        "The N is printed, with no grade. The civilian candidates lack a corroborating wartime appointment.",
        "Obtain the full signed name and dated prior work.",()),
    23:("Eric E Pearson","Pvt",H,
        "The exact Army card dates May 1942 entry and an electricians group, not a company, worksite or OSS start date.",
        "Find the named employer and first OSS orders.",()),
    24:("Franklin H Pearson","T-4",H,
        "The exact Army card dates June 1942 entry and a schoolteacher group, not a named school or precise classroom role.",
        "Locate the named school, staff records, and dated Army-to-OSS transfer.",()),
    25:("Helen E Pearson","Caf-4",U,
        "The printed CAF-4 and E do not distinguish the civilian namesakes or establish an earlier department.",
        "Request the original civilian appointment and previous employer.",()),
    26:("James G Pearson","Pvt",H,
        "The exact card records February 1945 Army entry and the photographers group. Neither a studio nor a demonstrated pre-OSS sequence is identifiable from the card.",
        "Check the precise OSS start and earlier civilian employer before assuming the late-war Army record preceded OSS.",()),
    27:("Joan H Pearson","SP-4",U,
        "SP-4 is preserved as printed; it does not establish earlier personnel status or an employer.",
        "Find original grade, signed appointment and predecessor records.",()),
    28:("John W Pearson","Cpl",U,
        "The exact Army comparison was empty; common-name corporal candidates lack independent corroboration.",
        "Get signed recruitment, enlistment and duty records before accepting a namesake.",()),
    29:("Kathleen Pearson","Caf-4",U,
        "No middle initial is printed. The CAF-4 grade does not distinguish same-name wartime leads.",
        "Find signed full name and dated civilian work history.",()),
    NORMAN:("Norman H Pearson",None,H,MATCH_NORMAN,
        "Request Yale leave and personnel records and YCAL MSS 899, Box 246, alongside Box 592 for the exact recruitment and appointment sequence.",
        ("yale-history","yale-archive","poets","yale-oss","yale-royalties")),
    31:("William C Pearson",None,U,
        "No rank or protected Army field is printed. Other William Pearson wartime records lack a corroborated linkage.",
        "Request signed full name, grade or role, and employment chronology.",()),
    32:("Burl E Pease","Pfc",H,
        "The exact Army card dates March 1943 entry and a drivers category. It does not identify a vehicle, carrier or employer.",
        "Find the civilian carrier or other employer and signed first OSS orders.",()),
    33:("Patricia Pease","Caf-2",U,
        "CAF-2 and the printed name do not corroborate a civilian namesake or previous office.",
        "Request signed appointment and earlier workplace.",()),
    AMOS:("Amos J Peaslee",None,PR,
        "Earlier reviewed records identify Amos Jenkins Peaslee II as a lawyer and wartime Coast Guard officer; the State Department entry corroborates his distinct full name, not membership in OSS. The candidate is still probable, not confirmed.",
        "Seek a wartime OSS appointment or original jacket directly linking Peaslee II and check the sequence of law practice, Coast Guard service and OSS.",("peaslee-lead",)),
    35:("Al Peavey",None,U,
        "Al is the literal given name, not necessarily Alfred or Albert. No candidate records establish the full name or earlier work.",
        "Find signed full name and wartime linkage before expanding Al.",()),
    36:("Paul D Peay","T-3",H,
        "The exact Army card dates April 1942 entry and a residual printing and publishing group, not a named newspaper, press or worksite.",
        "Find the actual printing workplace, earliest assignment and OSS transfer dates.",()),
    37:("Charles K Peck Jr.","1st Lt",U,
        "The suffix is printed; the padded Army check was empty. No contemporary source connects the screenwriter namesake to this lieutenant.",
        "Find signed commission, Army record and preceding employment.",()),
    38:("Edward T Peck Jr.",None,U,
        "Jr. is printed with the given name. Same-name candidates lack a wartime bridge or distinctive personnel field.",
        "Check the signed name, personnel category and prior role.",()),
    39:("George T Peck","ENSIGN",U,
        "The printed ensign grade provides a naval search clue but neither a prior unit nor independent corroboration for the namesake candidates.",
        "Find a matching naval officer register or signed appointment and preceding duty orders.",()),
    40:("Helen B Peck","Caf-4",U,
        "The B and CAF-4 are clear. Same-name civilian records do not establish an earlier workplace for this filing.",
        "Seek original appointment and civilian work history.",()),
}
M = "name_agrees"
MATCHES = {
    16:(M,"170341","316","enlistment"),17:(M,"241142","261","enlistment"),
    19:(M,"300142","226","enlistment"),23:(M,"120542","497","enlistment"),
    24:(M,"270642","030","enlistment"),26:(M,"130245","056","enlistment"),
    32:(M,"160343","736","enlistment"),36:(M,"090442","649","enlistment"),
}
EMPTY, PADDED = {18,28,37}, {37}
OCCUPATIONS = {
    16:("General farm hands",172),
    17:("Guards and watchmen, except crossing watchmen",172),
    19:("Cooks, except private family",172),
    23:("Electricians",174),
    24:("Teachers, primary school and kindergarten",171),
    26:("Photographers",171),
    32:("Chauffeurs and drivers of buses, taxis, trucks or tractors",174),
    36:("Occupations in printing and publishing not elsewhere classified",173),
}
OLD = {NORMAN:EMP, AMOS:ID_REVIEW}
NEW = {**OLD, **dict.fromkeys(MATCHES,TEMPORAL)}


def validate(db,archive):
    rows=list(db.execute("""SELECT source_page,source_row_number,rank_raw,archive_location,notes_raw
                            FROM source_records WHERE box_number=?""",(BOX,)))
    if len(rows)!=25 or {r[1] for r in rows}!=CASES.keys() or any(
        (r[0],*r[2:])!=(PAGE,CASES[r[1]][1],LOC,None) for r in rows
    ):
        raise ValueError("Recheck Box 592 coverage, grade, notes or routing.")
    spellings=dict(db.execute("""SELECT source_row_number,first_name_raw FROM source_records
                                  WHERE box_number=? AND source_row_number IN (18,37,38)""",(BOX,)))
    if spellings!={18:"Hollingsworth,",37:"Charles, Jr.",38:"Edward, Jr."}:
        raise ValueError("Recheck the literal given names and suffix placement.")
    items={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in CASES}
    if items.keys()!=MATCHES.keys()|EMPTY:
        raise ValueError("Recheck Box 592 comparison eligibility.")
    for k,r in items.items():
        cards=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
               for m in r["matches"]]
        if cards!=([MATCHES[k]] if k in MATCHES else []) or r["shared_identifier"] or (
            r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
        ):
            raise ValueError(f"Recheck Army comparison at row {k}.")


def findings(k):
    if k==NORMAN:
        return [
            result("modern-library","The Modern Library","Editor, Hawthorne novels and selected tales",
                "professional_affiliation","high",B,"1937 publication; exact editorial work dates not established",
                "documented_prewar","The Modern Library published Pearson's edition of Hawthorne's novels and selected tales in 1937.",
                "This is an editorial publication credit, not evidence of employment or a salaried appointment at the imprint.",
                ("yale-archive",),("modern-book",),location=("New York","New York","United States")),
            result("oxford-press","Oxford University Press","Co-editor, Oxford Anthology of American Literature",
                "professional_affiliation","high",B,"1938 publication; Yale lists later royalty records beginning in 1939",
                "documented_prewar","Pearson co-edited the 1938 Oxford Anthology of American Literature with William Rose Benét.",
                "Yale lists Oxford University Press royalty files. The publication credit and description do not establish regular employment by the press.",
                ("yale-archive","poets"),("yale-royalties",),location=("New York","New York","United States")),
        ]
    if k not in MATCHES:
        return []
    _,raw,code,_=MATCHES[k]
    day=historical_entry_date(raw)
    label,img=OCCUPATIONS[k]
    prior=k==16
    basis="documented_prewar" if prior else "temporal_relation_uncertain"
    return [
        result("army","U.S. Army","U.S. Army enlistment","military_assignment","high" if prior else "medium",A,
               f"Recorded {day}; first unit and transfer date not established",basis,
               f"The exact name-matching Army card dates entry to {day}.",
               "The card does not identify a predecessor unit, exact OSS start or direct transfer.",
               ("army-data","tech"),("timeline",),start=day),
        result(None,None,label+" (Army civilian category)","unknown","medium",A,
               f"Recorded {day}; dates of civilian work unknown",basis,
               f"The Army card records civilian category {code}: {label.lower()}.",
               "A coded group does not identify exact duties, a workplace or the last civilian employer.",
               ("army-data",f"code-{img}"),("tech",)),
    ]


def revise_norman(part,prior):
    job=next(a for a in prior["affiliations"] if a["key"]=="norman-pearson-yale-english")
    part["affiliations"].append(dict(job,organization_key=P+"yale",role_title="Instructor in English",
        end_date=None,date_precision="1941 appointment; employment end or leave date unverified",
        immediate_pre_oss=False,pre_oss_temporal_basis="documented_prewar",research_notes=TIMING_NORMAN))
    for c in prior["claims"]:
        if c.get("affiliation_key")!=job["key"]:
            continue
        immediate=c["claim_type"]=="immediate_pre_oss_affiliation"
        stmt=("Yale is the best-documented candidate for Pearson's immediate civilian affiliation at recruitment, "
              "but the available records do not establish the exact transition."
              if immediate else "Yale University, which appointed Pearson an instructor in English in 1941, "
              "is his latest documented civilian employer before wartime intelligence service.")
        part["claims"].append(dict(c,claim_text=stmt,evidence_paraphrase=stmt,temporal_assessment=TIMING_NORMAN,
            identity_match_assessment=MATCH_NORMAN,match_notes=MATCH_NORMAN,
            claim_confidence="medium" if immediate else "high",
            publication_status="publish_qualified" if immediate else "published",
            sources=[dict(source_key=P+k) for k in ("yale-history","poets","yale-oss")]))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    prior=json.loads(PRIOR.read_text(encoding="utf-8"))
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,PAGE,16,BOX),locator="Printed p. 361, rows 16–40; protected fields withheld"),
        dict(army,key=P+"army-data",locator="Pinned Army file; exact and comparison-only padded fields"),
        dict(tech,key=P+"tech",locator="Army card layout, recorded dates and civilian occupation field"),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
               "Formal OSS dates",A),
        *[dict(codes,key=P+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
               locator=f"Army occupation classification, PDF image {im}") for im in (171,172,173,174)],
        dict(next(s for s in prior["sources"] if s["key"]=="yale-english-history-pearson"),key=P+"yale-history"),
        dict(source(P+"yale-archive",YALE+"#page=140","Norman Holmes Pearson Papers",None,"Beinecke Library, Yale University",
               None,"YCAL MSS 899, Series II overview, printed p. 140; 1937 and 1938 editorial projects",B),
             archival_identifier="YCAL MSS 899"),
        dict(source(P+"yale-oss",YALE+"#page=228","Norman Holmes Pearson Papers",None,"Beinecke Library, Yale University",
               None,"YCAL MSS 899, Series V, p. 228, Box 246, OSS material dated 1942–43; folder description only",B),
             archival_identifier="YCAL MSS 899"),
        dict(source(P+"yale-royalties",YALE+"#page=244","Norman Holmes Pearson Papers",None,"Beinecke Library, Yale University",
               None,"YCAL MSS 899, Series VI, p. 244, Box 300, Oxford University Press royalty folders; not inspected",B),
             archival_identifier="YCAL MSS 899"),
        source(P+"poets",ACADEMY,"About Norman Holmes Pearson",None,"Academy of American Poets",
               None,"Biographical section on the 1938 anthology, 1941 instructor appointment and 1942 recruitment",B),
        source(P+"modern-book","https://books.google.com/books/about/The_Complete_Novels_and_Selected_Tales_o.html?id=9NcEAQAAIAAJ",
               "The Complete Novels and Selected Tales of Nathaniel Hawthorne","Nathaniel Hawthorne",
               "The Modern Library / Google Books","1937","Edition title and imprint; bibliographic record",B),
        source(P+"peaslee-lead",STATE,"Amos Jenkins Peaslee II (1887–1969)",None,
               "Office of the Historian, U.S. Department of State",None,"Biographical identity lead only; no wartime OSS bridge",A),
        source(P+"evasion-lead",AIR,"Index to Evaders and POWs, M–Z",None,"Air Forces Escape & Evasion Society",
               None,"Ronald H. Pearce entry; same-name lead only",C),
        source(P+"aviation-lead","https://caspir.warplane.com/personnel/unit-search/p/600032325",
               "Ronald Evennett Holt Pearce",None,"Canadian Warplane Heritage Museum / CASPIR",None,
               "Entry for Australian flight lieutenant; same-name lead only",C),
    ]
    yale,=db.execute("""SELECT a.organization_id FROM affiliations a
                        JOIN person_source_links l USING(person_id) JOIN source_records r USING(source_record_id)
                        WHERE r.source_page=? AND r.source_row_number=? AND a.last_civilian_pre_service=1
                        AND a.organization_name_as_found='Yale'""",(PAGE,NORMAN)).fetchone()
    oxford,=db.execute("SELECT organization_id FROM organizations WHERE canonical_name='Oxford University Press'").fetchone()
    if db.execute("SELECT 1 FROM organizations WHERE lower(canonical_name) LIKE '%modern library%'").fetchone():
        raise ValueError("Recheck existing imprint IDs before adding The Modern Library.")
    orgs=[existing_org(db,P+"army",ARMY_ID),existing_org(db,P+"yale",yale),existing_org(db,P+"oxford-press",oxford),
          organization(P+"modern-library","The Modern Library","publishing imprint","journalism_and_media",
                       city="New York",state_or_region="New York",
                       normalization_notes="Historical imprint as named in the 1937 edition; publication credit is not employment.")]
    cases={}
    for k,(name,_,identity,match,follow,context) in CASES.items():
        cases[k]=(name,BOX,OLD.get(k,ARCHIVE),3 if k==NORMAN else 4 if k==32 else 2,identity,NEW.get(k,ARCHIVE),
                  None,match,f"Box {BOX}, {LOC}: {follow}",
                  ("army-data",*context) if k in MATCHES or k in EMPTY else context,findings(k))
    part=assemble(db,started,completed,docs,orgs,cases,page=PAGE,prefix=P,reviewer="Before OSS: Box 592 documentary review")
    part["bundle_version"]="b1328-box592-closeout-v1"
    for s in part["sources"]:
        s["access_date"]=DATE
    revise_norman(part,prior)
    for attempt in part["research_attempts"]:
        k=int(attempt["key"].rsplit("-",1)[-1])
        name,_,_,match,_,_=CASES[k]
        attempt.update(query_variant_type="box592_documentary_review",research_notes=match,rejection_reasons=match,
            query_text=f"{name}: compare the original index, eligible Army field and applicable institutional, occupational and wartime sources.")
    for update in part["person_updates"]:
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",
                             (update["person_id"],)).fetchone()
        update["archival_review_priority"]=priority
    return part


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
