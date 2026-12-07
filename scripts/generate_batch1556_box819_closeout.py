"""Review Box 819: pre-OSS Army entry, occupation dates and namesake controls."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import ID, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import CON, CON_STATUS, F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, PAGE, DATE, LOC, P = 819, 492, "2026-12-07", "230/86/42/07", "b1556-box819-"
OUT = ROOT / f"research/evidence-box819-closeout_batch-1556_{DATE}.json"
OLD = "evidence-page492-waters-to-watters-review_batch-1002_2026-11-03.json"
FRED = ("The printed personnel index shows a shared protected field for Fred S Watson Jr. and Harvey R Swarts. "
        "The Army bulk comparison returns no matching card for the shared field. The name and suffix checks "
        "do not justify adopting a biography, merging the filings or transferring an occupation.")
TOM = ("IBM's histories describe two separate executives, and the 1942 Roosevelt Library register has an entry "
       "for a lieutenant with the junior name. No source reviewed connects either man or that correspondence "
       "to the unnumbered Tom J Watson filing. The IBM employment is not assigned.")
ROWS = {
    17:coded("Fitch Watkins","The November 1941 Army entry is earlier than the OSS. The historical chauffeur or driver category names no employer or work interval. A similar driver biography with a different name and chronology does not belong to this filing.",
             "Find a 1940 or 1941 dated work statement and the earliest wartime unit.",prior=F),
    18:row("Frederick M Watkins","The initialized and expanded-name checks did not establish a pre-OSS job; a different middle name in a service index does not corroborate this filing.",
           "Recover the signed full name and earlier work from the original personnel file."),
    19:row("George E Watkins","The protected comparison missed, and six unlinked Army literals do not identify a dated job.",
           "Check the original protected field and use two independent identity corroborators.",status=ID),
    20:row("George L Watkins","The padded lead missed. The ten literal cards are not interchangeable and the George E filing is distinct.",
           "Read the original field, full signature and first duty before assigning earlier employment.",status=ID),
    21:row("Gladys M Watkins","No dated employer or earlier appointment was independently connected to this initialized filing.",
           "Check signed middle name, dated appointments and earlier work in the original."),
    22:row("Thomas H Watkins","Three Army literal leads do not establish the identity or a signed earlier workplace.",
           "Find a full middle name, second identity marker and dated civilian or military record.",status=ID),
    23:row("William H Watkins","The padded comparison missed. Twenty-five literal Army observations do not establish which person was indexed.",
           "Verify the protected field and then corroborate branch, birth marker or full name.",status=ID),
    24:coded("Allyn R Watson","The concordant February 1943 Army reserve observation reports student status. Neither school attendance dates nor entry on active duty are given.",
             "Find enrollment documentation and distinguish reserve from active-duty dates.",prior=F),
    25:coded("Eldon D Watson","The exact March 1941 Army card establishes earlier service and a carpenter category, but not a company. A same-initial death listing with a compatible birth year is not an earlier work source.",
             "Use a signed and dated work record, or first unit and independent prewar evidence.",prior=F),
    26:row("Fred S Watson Jr.",FRED,"Compare both signed personnel jackets for the protected field; do not merge on an unresolved duplicate.",
           prior=CON,old=CON_STATUS),
    27:row("George W Watson","Sixteen unlinked literal Army observations cannot establish his identity or earlier employment.",
           "Require a signed middle name and two independent corroborators.",status=ID),
    28:row("George L Watson","The protected comparison missed. Sixteen unlinked name records do not date a pre-OSS employer.",
           "Compare the original protected field and signed identity; distinguish George W and George H.",status=ID),
    29:row("George H Watson","Twelve unlinked literal Army observations and namesake leads do not identify an early assignment.",
           "Obtain signed full name, service branch and independent dated evidence.",status=ID),
    30:row("Henry P Watson","The indexed captain grade is preserved. The padded Army comparison missed, and two literal records are not corroboration of a unit or named workplace.",
           "Check the original rank and field against commissioned-officer orders.",status=ID),
    31:row("Hermine G Watson","No inspectable source ties a dated earlier role to the unnumbered initialized name.",
           "Find the signed full name and an original appointment or dated civilian work."),
    32:row("John T Watson","Twenty-five unlinked Army records do not establish a specific employer, assignment or identity.",
           "Obtain the signed full name, unit or birth marker before a second work search.",status=ID),
    33:row("Lee V Watson","The protected comparison missed. A military burial listing and later Texas newspaper credit do not supply a verified link to the OSS filing or evidence of pre-OSS employment.",
           "Compare the original field and signed military records; do not backdate any later press work.",status=ID),
    34:row("Mary A Watson","The earlier-work check did not distinguish an independently linked wartime and civilian identity from namesakes.",
           "Recover the signed full name and dated workplace; keep the Mary S filing separate."),
    35:row("Mary S Watson","The earlier-work check did not establish a dated affiliation for this initialized filing.",
           "Recover the signed full name and dated workplace; keep the Mary A filing separate."),
    36:row("Minerva Louis Watson","The printed given names are retained. A Louise spelling is a search variant, not a documented alias or biography match.",
           "Check the signed spelling and dated recruiting or earlier work statement."),
    37:row("Minnie L Watson","No independently supported work record joins the initialized name to this filing; Minnie is not assumed to be Minerva.",
           "Recover the signed name and a dated appointment from the original."),
    38:row("Oscar L Watson","The concordant November 1940 Army entry predates OSS. The unmatched occupation code gives no usable earlier job; a name-and-year cemetery lead does not identify a workplace.",
           "Check the original first unit and earlier civilian work. Do not select a namesake lacking independent corroboration.",prior=F),
    39:row("Tom J Watson",TOM,"Obtain the indexed jacket, full signature and two corroborating markers before applying a corporate or military history.",status=ID),
    40:row("William K Watson","Five unlinked literal Army observations and multiple namesakes do not support an earlier work attribution.",
           "Find signed middle name, branch and an independently dated role.",status=ID),
}
PINS = {(PAGE,r):("name_agrees",date,code,layout) for r,date,code,layout in (
    (17,"1941-11-13","736",ENTRY),(24,"1943-02-13","992",RES),
    (25,"1941-03-07","525",ENTRY),(38,"1940-11-07","999",ENTRY),
)}
EARLIER = frozenset({17,25,38})
LITERAL = {(PAGE,r):n for r,n in ((17,1),(19,6),(20,10),(22,3),(23,25),(24,1),(25,2),
                                  (27,16),(28,16),(29,12),(30,2),(32,25),(38,4),(40,5))}
EXACT = frozenset((PAGE,r) for r in (19,26,28,33))
PADDED = frozenset((PAGE,r) for r in (20,23,30))
SHARED = frozenset({(PAGE,26)})


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify_cohort(db,archive,box=BOX,location=LOC,
        printed={(PAGE,r):PrintedRow(v[0],v[1],"Capt." if r==30 else "") for r,v in ROWS.items()},
        pinned=PINS,literal=LITERAL,exact_misses=EXACT,padded_misses=PADDED,shared_misses=SHARED)
    # Never include the shared value in the evidence bundle; require both printed positions.
    links=db.execute("""
        SELECT peer.source_page,peer.source_row_number,peer.box_number,peer.display_name
        FROM source_records s JOIN source_records peer USING(serial_number_normalized)
        WHERE s.source_page=492 AND s.source_row_number=26
          AND peer.source_record_id<>s.source_record_id
    """).fetchall()
    if links!=[(457,16,760,"Harvey R Swarts")]:
        raise ValueError("The reported cross-box shared field has changed.")
    ids=[load_old(OLD)]
    idx,army,tech,codes=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=492",
               locator="Printed Box 819 personnel filings. Protected fields withheld."),
          dict(idx,key=P+"swarts",stable_url=idx["stable_url"]+"#page=457",
               locator="Printed page 457 row 16, Box 760. Only the shared-field conflict is cited."),
          dict(army,key=P+"army",locator="Protected Box 819 comparisons; no service numbers reproduced."),
          dict(tech,key=P+"tech",locator="Army entry date, separate reserve layout and civilian occupation fields."),
          dict(codes,key=P+"codes",locator="Historical occupation code list: drivers, carpenters and student status.")]
    docs.extend((
        source(P+"ibm-jr","https://www.ibm.com/history/thomas-watson-jr","Thomas J. Watson Jr.",None,"IBM",None,
               "From IBM to war and back; candidate career, not proof of OSS identity.",B),
        source(P+"ibm-sr","https://www.ibm.com/history/thomas-watson-sr","Thomas J. Watson Sr.",None,"IBM",None,
               "Corporate biography of the distinct senior namesake, not an attribution to the indexed filing.",B),
        source(P+"roosevelt","https://www.fdrlibrary.org/documents/356632/390886/official_num_b.pdf/eb26e075-c032-4efb-81e9-83975e7eb6ea#page=142",
               "Official File numerical list",None,"Franklin D. Roosevelt Presidential Library",None,
               "PDF image 142, OF 4785: 1942 index entry for Lt. Thomas J. Watson Jr.; not an OSS personnel linkage.",A),
    ))
    orgs=[existing_org(db,P+"army-org","28a26f92-78af-5a1a-9c09-a843eb5975b4")]
    before_oss={}
    for r in EARLIER:
        date=PINS[PAGE,r][1]
        before_oss[r]=[result("army-org","U.S. Army","Enlisted Army service","military_assignment","high",A,
                f"Army entry on {date}; no unit, end date or transfer supplied.",EARLY,
                f"The nonshared concordant record documents Army entry on {date}, before the OSS was established.",
                "This is earlier branch-level service. No unit, continuity interval or OSS transition is inferred.",
                ("army",),("tech",),start=date,location=(None,None,"United States"))]
    refs={26:("army","swarts"),39:("ibm-jr","ibm-sr","roosevelt")}
    scope={r for _,r in PINS.keys()|LITERAL.keys()|EXACT|PADDED}
    cases={r:(v[0],BOX,v[2],1,v[3],v[4],None,v[5],v[6],
              (("army","tech","codes") if r in scope else ())+refs.get(r,()),before_oss.get(r,[]))
           for r,v in ROWS.items()}
    batch=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=PAGE,access_date=DATE,
                   reviewer="Before OSS: Box 819 enlistment and identity safeguards")
    for r,slug,category in ((17,"fitch-watkins","chauffeur or driver"),(24,"allyn-r-watson","student"),
                            (25,"eldon-d-watson","carpenter")):
        timing="Army entry is an observation date, not a civilian work end date, a school interval or an OSS posting."
        batch["affiliations"].append(dict(prior_item(ids,"affiliations",slug+"-army-occupation-b1002"),
            end_date=None,date_precision=timing,pre_oss_temporal_basis=EARLY if r in EARLIER else OPEN,
            research_notes=ROWS[r][5]))
        statement=f"The concordant Army observation dated {PINS[PAGE,r][1]} records the category: {category}."
        batch["claims"].append(dict(prior_item(ids,"claims","occupation-"+slug+"-b1002"),
            claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,temporal_assessment=timing,
            sources=[dict(source_key=P+k) for k in ("army","codes")]+[dict(source_key=P+"tech",support_type="context_only")]))
    prior=prior_item(ids,"claims","conflict-fred-watson-b1002")
    batch["claims"].append(dict(prior,evidence_paraphrase=FRED,identity_match_assessment=FRED,
        sources=[dict(source_key=P+"index",locator_override="PDF page 492 row 26"),
                 dict(source_key=P+"swarts",locator_override="PDF page 457 row 16"),
                 dict(source_key=P+"army",support_type="context_only")]))
    for r,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        if cases[r][5] in {ID,ARCHIVE,CON_STATUS}:
            u["archival_review_priority"]="high"
        a.update(query_variant_type="box819_documentary_review",
                 query_text=f'"{cases[r][0]}": p. {PAGE}/{r}; initialized-name, entry, prior work and identity checks.',
                 rejection_reasons=cases[r][7],candidate_sources_rejected=int(cases[r][5] in {ID,CON_STATUS} or r in (17,25,38)))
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
