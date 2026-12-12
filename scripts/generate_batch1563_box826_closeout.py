"""Reconcile Box 826 using the printed index, period records and protected Army comparisons."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, PAGE, LOC, DATE = 826, 497, "230/86/43/01", "2026-12-12"
P = "b1563-box826-"
OUT = ROOT / f"research/evidence-box826-closeout_batch-1563_{DATE}.json"
OLD = "evidence-page497-wells-to-werner-review_batch-1007_2026-11-03.json"
EMP, CON, AMB = "verified_employer_found", "conflicting", "ambiguous"
WELLS = ("The 1942 Wellesley yearbook gives Winifred G. Wells of Newell, West Virginia. "
         "The same hometown and class year in Winifred Wells Pickin's obituary connect the "
         "contemporary student to the woman who worked for OSS in Washington during World War II. "
         "The obituary does not date her first OSS appointment or name an intervening job.")
WENNBERG = ("The protected Army field agrees, but the Army card reads Wennberg, Henry; "
            "it does not give the indexed John H. A shared identifier does not by itself settle "
            "whether this is a name variant, an index error or a bad link. The mechanic category "
            "belongs to the unresolved Army observation and is not assigned to this person.")
WERBELL = ("The federal personnel chronology names Palmer Radar Development Laboratories as the "
           "last civilian employer before April 1943 Army entry. It distinguishes that work from "
           "the earlier Strawbridge & Clothier, L'Artisan and night-school affiliations. An "
           "additional retrospective federal memorandum repeats the July 1945 OSS start, "
           "without an original posting order or a precise earlier unit. Separate the broader "
           "Army pathway from the dated civilian employment.")

ROWS = {
    13: row("Staring Wells", "The unusual printed given name has no dated civilian or wartime corroborator in the reviewed records.",
            "Check original signature, any spelling corrections and a dated earlier role."),
    14: row("Warren R Wells", "The padded seven-digit probe missed. Two literal Army leads have different dates and neither connects to the OSS file.",
            "Identify the original branch and signed full name; do not assign a code from either literal.", status=ID),
    15: row("Winifred G Wells", WELLS, "Locate a dated first appointment or recruitment form and check whether any work intervened after the 1942 graduation.",
            identity=H, status="completed"),
    16: row("Vivian Wellwood", "Same-name directory and genealogy leads did not independently connect to this undated unnumbered filing.",
            "Check signed full name and a dated wartime appointment before selecting a namesake."),
    17: row("Jerome H Welo", "A candidate civil identity expands the middle initial, but does not document an OSS appointment or attributable work.",
            "Verify the full name and identify the first appointment and prior work in the original file."),
    18: row("Eva B Wels", "Searches retaining Wels and treating Wells as a variant did not establish an independent dated work or OSS link.",
            "Find the original signature and earlier occupation; do not silently add an l to the indexed spelling."),
    19: row("Paul J Welsh", "Four literal Army observations are unlinked to the unnumbered filing. None justifies choosing a branch, occupation or employer.",
            "Require the full middle name and at least two independent corroborators for a candidate.", status=ID),
    20: row("Luida Wendell", "No dated earlier occupation or wartime appointment was independently linked to the printed Luida spelling.",
            "Recover a signed name and the original previous-work statement."),
    21: row("Saly Wengel", "Searches including Sali and Sally did not link an earlier role or a variant to the unnumbered filing.",
            "Verify signed spelling, agency and prior occupation; do not infer nationality from the name."),
    22: coded("Irving Wenger", "The concordant December 1942 Army reserve record gives student, with no named school or enrollment dates. The other literal records are not interchangeable.",
              "Locate enrollment records and signed activation or transfer papers.", prior=F),
    23: row("John H Wennberg", WENNBERG, "Compare the original jacket and matching Army card image, and require a signed bridge before restoring the occupation.",
            prior=H, old=OCC, identity=CON, status="conflicting_sources"),
    24: coded("Carl G Wenner", "The concordant August 1943 entry gives the secondary-school teacher or principal category, not a specific school, job title or exit date.",
              "Locate a signed work history and wartime school staff directory.", prior=F),
    25: row("Luther J.G. Wenner", "The protected field and unusual given name agree, but the electronic Army surname is distorted and the initials are absent. The category does not support civilian work; an artist directory is not a wartime bridge.",
            "Check the original Army card and signed OSS file against a dated early art or work record.",
            prior=H, identity="probable", status=ID),
    26: row("Robert K Wensley", "One August 1941 literal is unlinked. Army history that mentions a Robert K. Wensley in Korea is later and does not establish this person's earlier job.",
            "Require a wartime document connecting signed name and identifiers to the prewar Army or workplace record.", status=ID),
    27: row("George Wentler", "Later occupation references do not supply an earlier work date or an independent match to this filing.",
            "Verify signed full name and pre-OSS job; do not project later patents back to the wartime index."),
    28: row("Dorothy E Wentworth", "Several civil identities share these initials. The 1943 New Era result does not give the initial or an OSS bridge.",
            "Look for signed middle name, preceding workplace and contemporary wartime evidence.", status=ID),
    29: row("Nathan H Wentworth", "The short printed field is outside the exact enlisted comparison; no independent dated prior work was linked.",
            "Establish the full name and branch or employing agency before assigning an earlier affiliation.", status=ID),
    30: row("Paul T Wentworth", "The short field is outside the exact enlisted comparison. The February 1941 literal has no independent bridge.",
            "Require a branch identifier and signed full name to test the candidate before using its work category.", status=ID),
    31: row("Robert J Wentworth", "Both adjacent unnumbered entries give the same name and both return the same two unlinked literal leads. Neither lead identifies this jacket.",
            "Compare both signed originals; do not merge rows or attach either Army occupation.", identity=AMB, status=ID),
    32: row("Robert J Wentworth", "This second unnumbered filing cannot be assigned the military or civilian history of the identical indexed name next to it.",
            "Compare both file covers and signed histories for a direct connection or disambiguating detail.", identity=AMB, status=ID),
    33: row("Russell A Wentworth", "Same-name and surname-only results do not establish the initialized OSS identity or a dated earlier employer.",
            "Recover signed full name and identify the earlier occupation and agency."),
    34: row("Donald B Wentzel", "The short printed field is outside exact enlisted matching. Two literal leads and later Congressional records do not establish an employer or independently identify his pre-OSS assignment.",
            "Compare the signed original and branch history; do not use the postwar records to date an earlier appointment.", status=ID),
    35: row("Francis G Wenzel", "The padded comparison missed. One March 1942 literal and other wartime Wenzel records do not independently identify his occupation.",
            "Verify signed full name, branch and period employer independently.", status=ID),
    36: row("Peter Wenzel", "The single April 1943 literal is unlinked to the unnumbered OSS filing. The name alone does not establish the person's nationality, branch or work.",
            "Obtain the original signature and independent occupation and wartime corroborators.", status=ID),
    37: row("Charlotte L Wepf", "Swiss surname results and later directory leads did not substantiate a dated work or OSS link.",
            "Check the signed middle name and previous-work statement before pursuing a variant."),
    38: row("Mitchell L Wer-Bell", WERBELL, "Leave the civilian chronology intact; obtain signed April 1943 and wartime posting orders to test the Fort Monmouth lead.",
            prior=F, old=EMP),
    39: row("Wilford J Werber", "The concordant September 1940 Army entry predates OSS. Its civilian category is unspecified and it names no former employer.",
            "Find the signed earlier work statement and the original duty postings between Army entry and OSS.", prior=F),
    40: coded("Leon I Werbin", "The concordant February 1942 Army entry predates OSS. The commercial-artist category identifies a trade, not a studio, client or employer.",
              "Check dated creative credits and original personnel records for the earlier workplace and initial unit.", prior=F),
}
PINS = {(PAGE,r):(alignment,date,code,layout) for r,alignment,date,code,layout in (
    (22,"name_agrees","1942-12-14","992",RES),
    (23,"name_conflict","1942-08-06","783",ENTRY),
    (24,"name_agrees","1943-08-13","031",ENTRY),
    (25,"name_conflict","1942-12-12","990",ENTRY),
    (39,"name_agrees","1940-09-16","999",ENTRY),
    (40,"name_agrees","1942-02-02","044",ENTRY),
)}
LITERAL = {(PAGE,r):n for r,n in (
    (14,2),(19,4),(22,4),(24,1),(26,1),(30,1),(31,2),(32,2),(34,2),(35,1),(36,1),(39,1),(40,1),
)}


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    rows = db.execute("""
        SELECT person_id, coalesce(serial_number_normalized,'')
        FROM source_records JOIN person_source_links USING(source_record_id)
        WHERE source_page=? AND source_row_number IN (31,32) ORDER BY source_row_number
    """, (PAGE,)).fetchall()
    if len(rows) != 2 or len({pid for pid,_ in rows}) != 2 or any(number for _,number in rows):
        raise ValueError("The two unnumbered Wentworth filings must remain separate.")
    verify_cohort(db,archive,box=BOX,location=LOC,
        printed={(PAGE,r):PrintedRow(v[0],v[1]) for r,v in ROWS.items()},
        pinned=PINS,literal=LITERAL,padded_misses=frozenset((PAGE,r) for r in (14,35,38)),
        spelling_checks={(PAGE,23):("WENNBERG","HENRY"),(PAGE,25):("WEVNEI","LUTHER")})

    old = [load_old(OLD)]
    idx,army,tech,codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=497",
             archival_identifier="RG 226, Entry A1-224, Box 826",
             locator="Printed p. 497, Box 826 rows 13–40; protected fields withheld."),
        dict(army,key=P+"army",locator="Box 826 scoped comparisons, including the disputed Army card on row 23."),
        dict(tech,key=P+"tech",locator="Army entry and reserve card layouts."),
        dict(codes,key=P+"codes",locator="Civilian occupational categories, not named employers."),
        source(P+"legenda","https://fileserver-az.core.ac.uk/download/pdf/217002905.pdf#page=114",
               "The Wellesley Legenda 1942","Wellesley College senior class","Wellesley College Archives / CORE",
               "1942","PDF image 114, senior entry for Winifred G. Wells of Newell, W. Va.",C),
        source(P+"pickin","https://www.dawsonfuneralhome.com/memorials/winifred-pickin/1889405",
               "Winifred Pickin obituary",None,"Dawson Funeral Home","2014-06",
               "Biographical paragraphs: Newell, 1942 Wellesley degree and wartime OSS work in Washington.",C),
        source(P+"wensley","https://arsof-history.org/articles/v10n1_kreuzotters_page_1.html",
               "Kreuzotters on the Loose",None,"U.S. Army Special Operations History",None,
               "Korean War account; Robert K. Wensley is a later lead, not a proven link to the 1941 card.",A),
        source(P+"new-era","https://rivertonhistory.com/wp-content/uploads/2020/07/THE-NEW-ERA-1943-05.pdf#page=11",
               "The New Era, May 1943",None,"The New Era / Historical Society of Riverton","1943-05",
               "PDF image 11; reference to a Dorothy Wentworth without corroborating OSS identity.",C),
        source(P+"wentzel","https://www.govinfo.gov/content/pkg/GPO-CRECB-1949-pt7/pdf/GPO-CRECB-1949-pt7-8.pdf#page=50",
               "Congressional Record: Senate confirmations", "United States Senate","Government Publishing Office",
               "1949-07-08","PDF image 50; Donald B. Wentzel appears in postwar records.",A),
        dict(source(P+"werbell-later","https://www.archives.gov/files/research/jfk/releases/104-10256-10058.pdf#page=1",
               "Memorandum on Mitchell Livingston WerBell III",None,"National Archives and Records Administration",
               None,"PDF image 1; retrospective OSS date, not an original wartime assignment order.",A),
             archival_identifier="104-10256-10058"),
        dict(prior_item(old,"sources","nara-werbell-history-b1007"),key=P+"werbell-history"),
        dict(prior_item(old,"sources","nara-werbell-oss-b1007"),key=P+"werbell-oss"),
    ]
    orgs = [existing_org(db,P+k,oid) for k,oid in (
        ("wellesley","4d27bf23-407b-52dc-8d4a-5862f301b835"),
        ("us-army","28a26f92-78af-5a1a-9c09-a843eb5975b4"),
    )]
    # Use the same canonical Army row when revising the existing WerBell affiliation.
    career = {15: [result("wellesley","Wellesley College","Undergraduate student","student","high",C,
        "Class of 1942; month of graduation and OSS appointment date not verified.",EARLY,
        "The 1942 yearbook lists Winifred G. Wells as a senior, and the obituary records her Wellesley degree before wartime OSS work.",
        "The yearbook and obituary corroborate education; neither identifies paid college employment or excludes intervening work.",
        ("legenda","pickin"),end="1942",location=("Wellesley","Massachusetts","United States"))]}
    for r in (39,40):
        date = PINS[(PAGE,r)][1]
        career[r] = [result("us-army","U.S. Army","Enlisted Army service","military_assignment","high",A,
            f"Entry on {date}; first unit and individual OSS-transfer date unknown.",EARLY,
            f"The matching Army record dates entry to {date}, before OSS was established.",
            "Only branch and Army entry are established, not an immediately preceding Army posting.",
            ("army",),("tech",),start=date,location=(None,None,"United States"))]
    refs = {15:("legenda","pickin"),26:("wensley",),28:("new-era",),34:("wentzel",),
            38:("werbell-history","werbell-oss","werbell-later")}
    scope = {r for _,r in PINS}|{r for _,r in LITERAL}|{38}
    cases = {r:(v[0],BOX,v[2],1,v[3],v[4],
                ["Winifred Wells Pickin"] if r==15 else None,v[5],v[6],
                (("army","tech","codes") if r in scope else ())+refs.get(r,()),career.get(r,[]))
             for r,v in ROWS.items()}
    batch = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=PAGE,access_date=DATE,
                     reviewer="Before OSS: Box 826 education, protected-field conflicts and earlier work")
    for r,u,a in zip(cases,batch["person_updates"],batch["research_attempts"],strict=True):
        if cases[r][5] in {ARCHIVE,ID,"conflicting_sources"}:
            u["archival_review_priority"] = "high"
        a.update(query_variant_type="box826_documentary_review",
                 query_text=f'"{cases[r][0]}": printed page 497, row {r}; Army comparison where eligible; wartime assignment and earlier work.',
                 rejection_reasons=ROWS[r][5],
                 candidate_sources_rejected=int(r in {14,19,23,25,26,28,30,31,32,34,35,36}))

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def revise(key,statement,note,timing,primary,context=(),**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=note,match_notes=note,temporal_assessment=timing,**fields,
              sources=[dict(source_key=P+k) for k in primary]+
                      [dict(source_key=P+k,support_type="context_only") for k in context])

    for r,slug,category in (
        (22,"irving-wenger","student"),(24,"carl-g-wenner","secondary-school teacher or principal"),
        (40,"leon-i-werbin","commercial artist"),
    ):
        day = PINS[(PAGE,r)][1]
        timing = "Army entry or reserve intake dates the code observation, not the duration of the civilian occupation or school enrollment."
        amend("affiliations",f"{slug}-army-occupation-row{r}-b1007",end_date=None,date_precision=timing,
              pre_oss_temporal_basis=EARLY if r==40 else OPEN,research_notes=ROWS[r][5])
        revise(f"occupation-{slug}-row{r}-b1007",f"The {day} Army observation records the category {category}.",
               ROWS[r][5],timing,("army","codes"),("tech",))
    amend("affiliations","john-h-wennberg-army-occupation-row23-b1007",end_date=None,
          pre_oss_temporal_basis=OPEN,identity_confidence=CON,claim_confidence=CON,
          publication_status="rejected",research_notes=WENNBERG)
    revise("occupation-john-h-wennberg-row23-b1007","Earlier attribution withdrawn because the dated Army card gives a different name.",
           WENNBERG,"The date belongs to the disputed Army observation, not the indexed person's job.",("army","index"),
           claim_confidence=CON,publication_status="rejected")

    def pid(r):
        return batch["person_updates"][list(cases).index(r)]["person_id"]

    batch["claims"] += [
        dict(key=P+"wells-identity",person_id=pid(15),claim_type="identity",
             claim_text="The indexed Winifred G. Wells is identified as the Wellesley senior later known as Winifred Wells Pickin.",
             evidence_paraphrase=WELLS,identity_match_assessment=WELLS,match_notes=WELLS,
             temporal_assessment="The 1942 yearbook and later obituary independently agree on class year and hometown.",
             source_quality=C,claim_confidence="high",publication_status="published",
             sources=[dict(source_key=P+k) for k in ("index","legenda","pickin")]),
        dict(key=P+"wennberg-conflict",person_id=pid(23),claim_type="identity",
             claim_text="The indexed John H. Wennberg and the differently named Army record cannot yet be confidently reconciled.",
             evidence_paraphrase=WENNBERG,identity_match_assessment=WENNBERG,match_notes=WENNBERG,
             temporal_assessment="No dated occupation is assigned to the person while this identity conflict is unresolved.",
             source_quality=A,claim_confidence=CON,publication_status=CON,
             sources=[dict(source_key=P+k) for k in ("index","army")]),
    ]
    amend("affiliations","werbell-army-b1007",organization_key=P+"us-army",
          date_precision="Army entry reported April 1943; OSS start reported July 1945, not an independently verified Army end date.",
          end_date=None,research_notes=WERBELL)
    revise("immediate-werbell-army-b1007",
           "The U.S. Army is the best-supported branch-level affiliation immediately before WerBell's OSS service.",
           WERBELL,"Army entry is dated to April 1943. Retrospective records report a July 1945 OSS start without proving the preceding unit or exact transfer date.",
           ("werbell-history","werbell-oss"),("werbell-later",))
    return EvidenceBundle.model_validate(batch)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-archive",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    cli.add_argument("--output",type=Path,default=OUT)
    args = cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(bundle.model_dump(exclude_unset=True,mode="json"),
                                      ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
