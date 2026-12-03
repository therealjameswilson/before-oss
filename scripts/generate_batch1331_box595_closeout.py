"""Recheck Box 595, preserving a documented oil employer without disputed dates."""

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

DATE, BOX, PAGE, LOC, P = "2026-12-03", 595, 363, "230/86/38/03", "b1331-p363-"
OUT = ROOT / f"research/evidence-box595-closeout_batch-1331_{DATE}.json"
P745 = ROOT / "research/evidence-page363-pendleton-peratino-review_batch-745_2026-10-05.json"
P746 = ROOT / "research/evidence-page363-percic-perkins-review_batch-746_2026-10-05.json"
U,H,PR,CONF,CF = "unresolved","high_confidence","probable","confirmed","conflicting"
ID,EMP,PREWAR,OCC,CS = ("needs_identity_review","verified_employer_found","documented_prewar_employer_found",
                       "occupation_only_found","conflicting_sources")
PENROSE,PEPPER,PERATINO,PERICA,PERICHA = 14,21,23,32,34
BOARD = "https://digitalcollections.hoover.org/internal/media/dispatcher/331585/full"
SENATE = "https://www.ilga.gov/documents/legislation/97/SR/PDF/09700SR0021.pdf#page=1"
RITCHIE = "https://encyclopedia.ushmm.org/content/en/article/ritchie-boys"
MATCH_PERICA = (
    "The exact Army card agrees with the indexed Nick Perica name and protected reference. The Alton obituary "
    "and Illinois Senate tribute name the same employer, Army service and OSS sequence. The tribute closely "
    "repeats the obituary, so it is not independent corroboration of its 1941 date. The card dates the recorded "
    "enlistment to November 4, 1942. The adjacent Nick Pericha has no usable matching reference."
)
TIMING_PERICA = (
    "Standard Oil Barge Line employment is documented in the obituary and repeated in the legislative tribute. "
    "The sources differ on Army entry, and the card's separate glass-products occupation group does not name "
    "an employer. Exact employment dates and whether this was the final civilian role remain unresolved."
)
TIMING_PENROSE = (
    "The 1944 interview retrospectively dates his entry into wartime intelligence work to May 10, 1942, "
    "before the OSS was formally established in June. The exact Near East College Association departure date "
    "and the effective date of the formal transition are not established. The association is the best documented prior employer."
)
CASES = {
    9:("Leroy Pennington","S/Sgt",U,
       "The exact Army comparison is empty. Same-name records do not identify an earlier assignment for this staff sergeant.",
       "Request original enlistment, earlier unit and work history.",()),
    10:("William Pennington","Pvt",H,
        "The exact Army record dates January 1943 entry and an aircraft-building occupational group, not a named plant or employer.",
        "Find the aircraft manufacturer or other workplace and first assignment orders.",()),
    11:("John P Pennsovecchi","T/5",PR,
        "Pennsovecchi is printed; the exact-field Army candidate spells the surname Pensovecchio and is a reserve record. No signed bridge resolves the spelling.",
        "Compare original Army card and signed jacket before assigning a reserve date or occupation.",()),
    12:("Herbert L Penny","Cpl",H,
        "The exact Army card dates July 1942 entry and a residual bakery-products category, not a bakery or specific job.",
        "Find a named workplace, first unit and transfer orders.",()),
    13:("Clement B Penrose","Pfc",PR,
        "The name-agreeing Army candidate adds Jr. and dates from after formal OSS dissolution; neither a wartime occupation nor an earlier unit follows.",
        "Check the suffix and find actual wartime service papers.",("timeline",)),
    PENROSE:("Stephen B. L. Penrose",None,CONF,
        "The Cairo Board interview names Stephen Beasley Linnard Penrose Jr. and Whitman's finding aid independently connects his teaching and Near East College Association work. It also records one year as assistant dean at Whitman.",
        "Check Whitman's appointment file and the association's last payroll or leave date; distinguish the May 1942 reported entry from the establishment of formal OSS.",
        ("penrose-board","whitman","timeline")),
    15:("Billie S Pentecost","Pvt",U,
        "Billie S is literal. The exact Army comparison is empty; neither a name expansion nor a civilian namesake is accepted.",
        "Locate the signed name, first duty assignment and civilian employer.",()),
    16:("Anthony Pepe","T/5",H,
        "The exact Army card dates December 1942 entry and an industrial-chemicals production group. It names no plant or employer.",
        "Find the actual worksite and first OSS orders.",()),
    17:("Frank Pepe","T/Sgt",U,
        "The padded Army candidate disagrees on name and dates after dissolution. Neither the candidate nor the nearby Anthony Pepe filing is used for this person's chronology.",
        "Find a wartime record matching the signed name and unpadded reference.",("timeline",)),
    18:("Stanley J Pepera","Pfc",H,
        "The exact Army card dates April 1943 entry and a group of animal and livestock farmers. It does not establish a particular farm or employment arrangement.",
        "Find the prior workplace and earliest transfer papers.",()),
    19:("Louis J Pepin",None,H,
        "The exact Army card gives June 1946, too late to establish any pre-OSS assignment or coded civilian job. Earlier duty is unresolved.",
        "Locate service records from before October 1945 and relevant dated civilian evidence.",("timeline",)),
    20:("Nelson A Pepin","M/Sgt",H,
        "The exact card dates February 1942 entry and the machinists group; it does not identify a factory, machine shop or first unit.",
        "Request named employer and dated earlier Army assignment.",()),
    PEPPER:("Elias Pepper","S/Sgt",H,
        "The detailed 1952 employer profile names Elias John Pepper, describes the earlier Papachristos spelling and distinguishes Army schools from OSS transfer. The exact-field Army card has a conflicting name, so it is not used as identity evidence.",
        "Seek original military orders and dated evidence of the final civilian job; the Panama Railroad employment is documented but not marked last before service.",
        ("pepper-pe","ritchie")),
    22:("William Peratino","1st Lt",U,
        "The two William Peratino rows have different protected references. The Cairo Board interview describes the corporal; the lieutenant's padded comparison was empty.",
        "Find the signed officer commission and a cross-reference before attributing either the corporal's Army history or accounting work.",
        ("peratino-lt","peratino-cpl")),
    PERATINO:("William Peratino","Cpl",CONF,
        "The Cairo interview repeats the corporal's name, grade and protected reference. Its May 15, 1943 Army entry matches the Army card; the interview separately dates OSS entry to August 9.",
        "Find the original Army duty assignment and civilian accounting employer; do not merge with the lieutenant.",
        ("peratino-board","peratino-lt","peratino-cpl")),
    24:("Joseph Percic","T/4",H,
        "The exact Army card dates January 1941 entry and a broad miners and mining-machine operators group, not a named mine or company.",
        "Find the actual mine, employer and individual service-to-OSS chronology.",()),
    25:("Thomas E Percival",None,U,
        "There is no grade and the exact Army comparison is empty. Other Thomas Percival records lack a linked wartime appointment.",
        "Get the signed name and earlier employment history.",()),
    26:("Bonnie L Perdue",None,H,
        "The exact Army card dates May 1942 entry and the construction-and-maintenance painters group. It supplies no contractor or worksite.",
        "Find the prior employer and first OSS orders.",()),
    27:("James S Perdum",None,PR,
        "The reference is shared with a separate James S Purdum lieutenant entry. A later congressional nomination names Purdum but does not independently place the ungraded Perdum spelling in the same wartime file.",
        "Compare Box 625 and Box 595 original officer and personnel papers before merging the two spellings.",("purdum","congress")),
    28:("Albert Perez","Pfc",CF,
        "The Army name agrees with Perez but the reference is also used for a separately printed Albert Perz, also Pfc. The surname conflict is not resolved by the Army card alone.",
        "Compare both signed jackets and the original Army record; withhold the candidate chronology and job.",("perz",)),
    29:("Francisco A Perez","Pvt",H,
        "The exact Army card dates February 1942 entry and a broad arts group. It does not establish employment as a specific kind of artist or teacher.",
        "Locate a dated job or signed civilian work history and earlier Army orders.",()),
    30:("Richard M Perez","Pvt",H,
        "The exact Army card dates December 1941 entry but supplies no specific occupation from its 999 field. A personal first OSS date cannot be deduced from its year.",
        "Find the actual civilian job and original assignment and transfer documents.",()),
    31:("Ivan Peric",None,PR,
        "A wartime communication names an Ivan Peric in an OSS mission, but the printed ungraded row provides no second identifier and the sources name no earlier occupation.",
        "Locate signed nationality, assignment and biographical markers to confirm the identity.",("peric-lead",)),
    PERICA:("Nick Perica","Cpl",H,MATCH_PERICA,
        "Find actual enlistment and first OSS orders, the Standard Oil Barge Line job title and dates, and evidence for any later civilian position.",
        ("perica-obit","perica-senate","perica-index","pericha")),
    33:("John Perich","S/Sgt",H,
        "The exact Army card dates July 1943 entry and a waiters/waitresses occupational group, not a restaurant or exact service role.",
        "Find the employer and earliest posting. Keep the different first-name filings separate.",()),
    PERICHA:("Nick Pericha","Cpl",U,
        "Pericha is printed separately with the same grade. Its protected field appears in scientific notation; it cannot be reconstructed or matched reliably to Perica's original identifier.",
        "Find the original protected reference and signed name before transferring any of Perica's employment history.",
        ("perica-index","pericha")),
    35:("Anne W Perin","CAF-5",U,
        "The W and CAF-5 are printed. Candidate records for Anne or Ann Perin do not independently establish a specific wartime identity or work history.",
        "Get original signed appointment and earlier workplace.",()),
    36:("Nancy S Perin",None,U,
        "The S is clear. The nearby Perin filing has a different forename, and there is no wartime employment bridge for either.",
        "Find original signed name and earlier work.",()),
    37:("A Flore Perino",None,U,
        "The given-name field is A and the middle field is Flore. The index does not establish an expansion, a grade or any earlier employer.",
        "Request signed original name and wartime appointment; do not expand A.",()),
}
M="name_agrees"
MATCHES={
    10:(M,"250143","703","enlistment"),11:("name_conflict","180942","170","enlisted_reserve_corps"),
    12:(M,"140742","602","enlistment"),13:(M,"110246","992","enlistment"),
    16:(M,"301242","652","enlistment"),17:("name_conflict","241145","000","enlistment"),
    18:(M,"030443","307","enlistment"),19:(M,"110646","431","enlistment"),
    20:(M,"230242","475","enlistment"),PEPPER:("name_conflict","071242","116","enlistment"),
    PERATINO:(M,"150543","001","enlistment"),24:(M,"280141","721","enlistment"),
    26:(M,"010542","727","enlistment"),28:(M,"010743","595","enlistment"),
    29:(M,"280242","004","enlistment"),30:(M,"231241","999","enlistment"),
    PERICA:(M,"041142","665","enlistment"),33:(M,"300743","227","enlistment"),
}
EMPTY,PADDED={9,15,22,25},{17,22}
SHARED={27:(380,20,625,"James S Purdum"),28:(365,8,598,"Albert Perz")}
OCCUPATIONS={
    10:("Occupations in building aircraft not elsewhere classified",174),
    12:("Bakery-products production not elsewhere classified",173),
    16:("Occupations in production of industrial chemicals",173),18:("Animal and livestock farmers",172),
    20:("Machinists",173),24:("Miners and mining-machine operators",174),
    26:("Painters in construction and maintenance",174),29:("Artists, sculptors and teachers of art",170),
    33:("Waiters and waitresses, except private family",172),
}
ADOPTED=set(OCCUPATIONS)|{30}
OLD={**dict.fromkeys((11,13,22,27,28,31,PERICHA),ID),PENROSE:EMP,PEPPER:PREWAR,PERATINO:OCC,PERICA:EMP}
NEW={**OLD,**dict.fromkeys(ADOPTED,TEMPORAL),PERICA:CS}


def validate(db,archive):
    rows=list(db.execute("""SELECT source_page,source_row_number,rank_raw,archive_location,notes_raw
                            FROM source_records WHERE box_number=?""",(BOX,)))
    if len(rows)!=29 or {r[1] for r in rows}!=CASES.keys() or any(
        (r[0],*r[2:])!=(PAGE,CASES[r[1]][1],LOC,"Extract fr" if r[1]==PENROSE else None) for r in rows
    ):
        raise ValueError("Recheck Box 595 coverage, grade, notes or routing.")
    for k,other in SHARED.items():
        same=db.execute("""SELECT o.source_page,o.source_row_number,o.box_number,p.display_name
                           FROM source_records r JOIN source_records o ON o.serial_number_normalized=r.serial_number_normalized
                               AND o.source_record_id<>r.source_record_id
                           JOIN person_source_links l ON l.source_record_id=o.source_record_id
                           JOIN person_entities p USING(person_id) WHERE r.source_page=? AND r.source_row_number=?""",(PAGE,k)).fetchall()
        if same!=[other]:
            raise ValueError(f"Recheck the shared reference at {k}.")
    peratinos=db.execute("""SELECT serial_number_normalized FROM source_records
                                WHERE source_page=? AND source_row_number IN (22,23)""",(PAGE,)).fetchall()
    if len(peratinos)!=2 or any(not r[0] for r in peratinos) or peratinos[0]==peratinos[1]:
        raise ValueError("Do not conflate independently filed Peratino references.")
    items={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in CASES}
    if items.keys()!=MATCHES.keys()|EMPTY:
        raise ValueError("Recheck Box 595 Army comparison eligibility.")
    for k,r in items.items():
        cards=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
               for m in r["matches"]]
        if cards!=([MATCHES[k]] if k in MATCHES else []) or r["shared_identifier"]!=(k==28) or (
            r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
        ):
            raise ValueError(f"Recheck Army comparison at row {k}.")


def findings(k):
    if k==PENROSE:
        return [result("whitman","Whitman College","Assistant Dean of Men","employment","high",B,
            "One year; exact dates and overlap with teaching appointment not established","documented_prewar",
            "Whitman's archival finding aid says Penrose served for one year as assistant dean of men at Whitman College.",
            "A documented administrative role at the same employer; the source does not identify exact dates or a separate employment contract.",
            ("whitman",),("penrose-board",),location=("Walla Walla","Washington","United States"),field="named")]
    if k==PEPPER:
        return [
            result("army","U.S. Army","Army service before OSS transfer","military_assignment","high",C,
                "Induction reported December 7, 1942; OSS transfer reported November 1944","documented_prewar",
                "The Pacific Electric biography dates Pepper's Army induction to the first anniversary of Pearl Harbor and his OSS transfer to November 1944.",
                "A period account gives the chronology; the name-conflicting Army candidate was not used. The exact unit just before OSS is not established.",
                ("pepper-pe",),("timeline",),start="1942-12-07"),
            result("aaf-school","AAF Administration School","Army administrative training","military_assignment","medium",C,
                "After December 1942 induction; duration and exact dates unknown","documented_prewar",
                "The profile names the Army Air Forces Administration School in Greeley, Colorado, as Pepper's first school after induction.",
                "A training assignment within the Army, not employment by a civilian college.",
                ("pepper-pe",),(),location=("Greeley","Colorado","United States")),
            result("ritchie-center","Military Intelligence Training Center","Army military-intelligence training assignment",
                "military_assignment","medium",C,"After the Greeley assignment and before overseas posting; dates uncertain","documented_prewar",
                "Pepper's profile reports orders to the Military Intelligence Training Center in Maryland after the Greeley school.",
                "The institutional history identifies the Maryland center at Camp Ritchie. Neither source places this training immediately before OSS.",
                ("pepper-pe",),("ritchie",),location=("Cascade","Maryland","United States")),
        ]
    if k==PERATINO:
        return [result("army","U.S. Army","Army service before OSS assignment","military_assignment","confirmed",A,
            "Army entry and reported OSS start dated to the day; predecessor unit not identified","strongly_date_bounded",
            "Peratino's Board interview dates Army entry to May 15, 1943 at Camp Lee and OSS entry to August 9, 1943. He says he applied while still a civilian.",
            "Application while a civilian does not establish a direct employer-to-OSS transition. The documented predecessor is broad Army service, not a specific Camp Lee unit.",
            ("peratino-board","army-data"),(),start="1943-05-15",end="1943-08-09",immediate=True)]
    if k==PERICA:
        return [
            result("army","U.S. Army","Army service before wartime OSS selection","military_assignment","high",A,
                "Army entry date disputed; first unit and OSS transfer date not established","documented_prewar",
                "The obituary and legislative tribute describe Army service followed by OSS selection; the official Army record documents a later recorded enlistment.",
                "The available evidence does not settle the first Army entry date or the immediate predecessor unit.",
                ("army-data","perica-obit"),("perica-senate",)),
            result(None,None,"Occupations in production of glass and glass products (Army civilian category)",
                "unknown","medium",A,"Recorded in November 1942; dates of civilian work unknown","temporal_relation_uncertain",
                "The Army card records civilian category 665, glass and glass-products production.",
                "The code does not identify a company and cannot be converted into a job at Standard Oil Barge Line or a later employer.",
                ("army-data","code-173"),("tech",)),
        ]
    if k not in ADOPTED:
        return []
    _,raw,code,_=MATCHES[k]
    day=historical_entry_date(raw)
    prior=k==24
    basis="documented_prewar" if prior else "temporal_relation_uncertain"
    roles=[result("army","U.S. Army","U.S. Army enlistment","military_assignment","high" if prior else "medium",A,
                  f"Recorded {day}; first unit and transfer date not established",basis,
                  f"The exact name-matching Army card dates entry to {day}.",
                  "The card does not date the first OSS appointment or establish an immediate transfer.",
                  ("army-data","tech"),("timeline",),start=day)]
    if k in OCCUPATIONS:
        label,img=OCCUPATIONS[k]
        roles.append(result(None,None,label+" (Army civilian category)","unknown","medium",A,
            f"Recorded {day}; dates of civilian work unknown",basis,
            f"The Army card records civilian category {code}: {label.lower()}.",
            "A coded group does not identify exact duties, an employer or the final civilian workplace.",
            ("army-data",f"code-{img}"),("tech",)))
    return roles


def revise(part,penrose_prior,perica_prior):
    job=next(a for a in penrose_prior["affiliations"] if a["key"]=="stephen-penrose-neca-b745")
    part["affiliations"].append(dict(job,organization_key=P+"neca",end_date=None,immediate_pre_oss=False,
        pre_oss_temporal_basis="documented_prewar",date_precision="Earlier employment documented; departure date unverified",
        research_notes=TIMING_PENROSE))
    for c in penrose_prior["claims"]:
        if c.get("affiliation_key")!=job["key"]:
            continue
        immediate=c["claim_type"]=="immediate_pre_oss_affiliation"
        statement=("The Near East College Association is the best-documented candidate for Penrose's immediate civilian "
                   "affiliation at recruitment, but an exact transition date is not established." if immediate else
                   "The Near East College Association, where Penrose served as assistant director, is his latest documented civilian employer before wartime intelligence work.")
        part["claims"].append(dict(c,claim_text=statement,evidence_excerpt=None,evidence_paraphrase=statement,
            temporal_assessment=TIMING_PENROSE,match_notes=TIMING_PENROSE,
            claim_confidence="medium" if immediate else "high",
            publication_status="publish_qualified" if immediate else "published",
            sources=[dict(source_key=P+k) for k in ("whitman","penrose-board","timeline")]))
    job=next(a for a in perica_prior["affiliations"] if a["key"]=="nick-perica-standard-oil-b746")
    claim=next(c for c in perica_prior["claims"] if c.get("affiliation_key")==job["key"])
    stmt=("Nick Perica worked for Standard Oil Barge Line before wartime OSS service. "
          "The exact dates, role and status as the final civilian employer are unverified.")
    part["affiliations"].append(dict(job,organization_key=P+"standard-oil",end_date=None,last_civilian_pre_service=False,
        date_precision="Employment before wartime service is documented; specific dates disputed or unknown",
        pre_oss_temporal_basis="documented_prewar",research_notes=TIMING_PERICA))
    part["claims"].append(dict(claim,claim_type="other_pre_oss_affiliation",claim_text=stmt,evidence_excerpt=None,
        evidence_paraphrase=stmt,temporal_assessment=TIMING_PERICA,identity_match_assessment=MATCH_PERICA,match_notes=MATCH_PERICA,
        sources=[dict(source_key=P+"perica-obit"),dict(source_key=P+"perica-senate",support_type="context_only"),
                 dict(source_key=P+"army-data",support_type="context_only")]))
    for name,grade,stmt in (
        ("perica-obit",C,"The obituary places Nick Perica's Army entry in 1941 while he was working for Standard Oil Barge Line."),
        ("army-data",A,"The exact name-matching Army card records enlistment on November 4, 1942."),
    ):
        part["claims"].append(dict(key=P+"perica-entry-"+name,person_id=job["person_id"],claim_type="other_pre_oss_affiliation",
            claim_text=stmt,evidence_paraphrase=stmt,identity_match_assessment=MATCH_PERICA,match_notes=MATCH_PERICA,
            temporal_assessment=TIMING_PERICA,source_quality=grade,claim_confidence="conflicting",publication_status="conflicting",
            sources=[dict(source_key=P+name)]))


def org_for(db,row,name):
    oid,=db.execute("""SELECT a.organization_id FROM affiliations a JOIN person_source_links l USING(person_id)
                        JOIN source_records r USING(source_record_id)
                        WHERE r.source_page=? AND r.source_row_number=? AND a.organization_name_as_found=?""",
                    (PAGE,row,name)).fetchone()
    return oid


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    b745,b746=(json.loads(p.read_text(encoding="utf-8")) for p in (P745,P746))
    prev={s["key"]:s for prior in (b745,b746) for s in prior["sources"]}
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,PAGE,9,BOX),locator="Printed p. 363, rows 9–37; protected fields withheld"),
        dict(army,key=P+"army-data",locator="Pinned Army file; exact and comparison-only padded fields"),
        dict(tech,key=P+"tech",locator="Army card layout, entry dates and civilian occupation field"),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
               "COI establishment, formal OSS dates and dissolution",A),
        *[dict(codes,key=P+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
               locator=f"Army occupation classification, PDF image {im}") for im in (170,172,173,174)],
        *[dict(prev[old],key=P+k) for k,old in (
            ("whitman","whitman-penrose-papers-b745"),("perica-obit","edglen-perica-b746"),
            ("peric-lead","venona-peric-b746"),("congress","congress-purdum-b746"))],
        dict(prev["pacific-electric-pepper-b745"],key=P+"pepper-pe",author_creator="Sam Akers",
            stable_url=prev["pacific-electric-pepper-b745"]["stable_url"]+"#page=26",
            locator="April 1952, printed pages 26–27, sections on Panama Railroad, military schools and later OSS transfer"),
        dict(prev["hoover-oss-board-cairo-b745"],key=P+"penrose-board",stable_url=BOARD+"#page=6",
            locator="Cairo Board, interview III, Penrose; image 6, date on entry and earlier teaching and administrative work"),
        dict(prev["hoover-oss-board-cairo-b745"],key=P+"peratino-board",stable_url=BOARD+"#page=40",
            locator="Cairo Board, interview XXXIII, corporal Peratino; image 40, Army entry, civilian accounting, OSS start"),
        source(P+"perica-senate",SENATE,"Illinois Senate Resolution 21, 97th General Assembly",None,
            "Illinois General Assembly","2011","Printed p. 1, prior Standard Oil work and enlistment chronology; closely repeats obituary",A),
        source(P+"ritchie",RITCHIE,"Ritchie Boys",None,"United States Holocaust Memorial Museum",None,
            "Historical identification of the Military Intelligence Training Center in Maryland; no individual attendance claim",B),
        *[dict(index_doc(idx,P,page,row,box),key=P+k) for page,row,box,k in (
            (363,22,595,"peratino-lt"),(363,23,595,"peratino-cpl"),(363,32,595,"perica-index"),
            (363,34,595,"pericha"),(365,8,598,"perz"),(380,20,625,"purdum"))],
    ]
    orgs=[existing_org(db,P+"army",ARMY_ID),
          existing_org(db,P+"whitman",org_for(db,PENROSE,"Whitman College")),
          existing_org(db,P+"neca",org_for(db,PENROSE,"Near East College Association")),
          existing_org(db,P+"standard-oil",org_for(db,PERICA,"Standard Oil Barge Line")),
          existing_org(db,P+"ritchie-center","f7369fe8-6bb0-58cc-b026-374afe9c2165"),
          organization(P+"aaf-school","Army Air Forces Administration School (Greeley)","military school","military",
                       city="Greeley",state_or_region="Colorado",parent_organization_id=ARMY_ID,
                       normalization_notes="Historical Army training school; not merged with a civilian college.")]
    cases={}
    for k,(name,_,identity,match,follow,context) in CASES.items():
        cases[k]=(name,BOX,OLD.get(k,ARCHIVE),4 if k==28 else 2,identity,NEW.get(k,ARCHIVE),
                  None,match,f"Box {BOX}, {LOC}: {follow}",
                  ("army-data",*context) if k in MATCHES or k in EMPTY else context,findings(k))
    part=assemble(db,started,completed,docs,orgs,cases,page=PAGE,prefix=P,reviewer="Before OSS: Box 595 documentary review")
    part["bundle_version"]="b1331-box595-closeout-v1"
    for s in part["sources"]:
        s["access_date"]=DATE
    revise(part,b745,b746)
    for attempt in part["research_attempts"]:
        k=int(attempt["key"].rsplit("-",1)[-1])
        name,_,_,match,_,_=CASES[k]
        attempt.update(query_variant_type="box595_documentary_review",research_notes=match,rejection_reasons=match,
                       query_text=f"{name}: check original index, Army field and relevant wartime, occupational and institutional records.")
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
