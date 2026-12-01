"""Save the remaining 24 page 284 adjudications and case-specific file requests."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1166_page256_documentary import assemble

P="b1194-p284-close-"
OUT=ROOT/"research/evidence-page284-closeout_batch-1194_2026-12-01.json"
I,R="needs_identity_review","requires_archival_review"
# Literal name count and middle-initial agreement are discovery checks only.
# Each outcome distinguishes the reviewed limit from the next archival step.
CASES={
    1: ("Everett A Lovenbein",(1,1),I,
        "Everett A. Lovenbein; lieutenant, Veterans Affairs transcriptions, earlier employment",
        "The exact initialized Army census name occurs once, but the printed protected field does not retrieve that card. A veteran burial transcription independently lists a same-name Army first lieutenant. It does not link the Army card or its occupation to the printed filing, or name civilian work.",
        "Compare signed full A., grade and first wartime assignment with the memorial branch and the original Army record. Seek a dated prior-work statement.",("everett",)),
    5: ("Gong Low",(0,0),I,
        "Gong Low / Low Gong; alternate name order, naval rosters and period records",
        "Neither the literal Army census nor the padded field retrieved a result, which does not rule out naval service. Near-name Chinese community and Navy-register results do not substantiate a signed original, place or employer. The printed specialist grade is preserved.",
        "Obtain the signed name, name order and specialist rating; determine branch and national jurisdiction from the file before looking for prior work.",()),
    7: ("Albert L Lowe",(28,3),I,
        "Albert L. Lowe; second lieutenant, suffix omitted, and first commission",
        "Three of 28 literal Army names agree on L.; the exact field is negative. Row 8 contains Junior, a distinct field, and a different grade. The suffix-less original is not assumed to be the Junior filing, a senior name, or a relative.",
        "Read the two signed commissioning records independently; match full middle name, protected field and prior occupation without relying on surname or box.",()),
    8: ("Albert L Lowe Jr.",(28,3),I,
        "Albert L. Lowe Jr.; captain, explicit suffix, wartime and period directories",
        "The captain’s Junior suffix is visibly printed in the given-name column. The shared census counts alone do not match the individual and there is no exact-field card. The suffix-less second lieutenant remains distinct; no workplace is shared.",
        "Verify Junior and the initial captain appointment against the signed file; identify a separately corroborated earlier employer.",()),
    10: ("Francis S Lowe",(6,0),R,
         "Francis S. Lowe / Francis Lowe; P-1 and period civil-service discovery",
         "None of six literal Army names agrees on S. No protected field or employer appears in the civilian filing. Namesake, editorial and business-directory leads lack the corroborating full name, appointment date and locality.",
         "Read complete S., the P-1 hiring office and date, then verify the prior job against a dated source.",()),
    11: ("Henry W Lowe",(31,2),I,
         "Henry W. Lowe; common name, wartime directories and government documents",
         "Two of 31 literal Army names agree on W.; the ungraded printed original supplies no corroborating protected field. In the surfaced Interior Department decision the indexed name and occupation are not linked. No namesake work is assigned.",
         "Confirm complete W., the first locality and work history in the signed file. Do not use a surname occurrence without contemporaneous identifiers.",()),
    12: ("James R Lowe",(193,18),I,
         "James R. Lowe; second lieutenant, officer orders and civilian occupation",
         "Eighteen of 193 literal Army names agree on R.; no exact-field candidate was returned. Near matches in wartime officers’ registers do not independently establish this filed officer or his last civilian job.",
         "Require full R., branch, first commission and independently dated locality or employer before linking any candidate.",()),
    16: ("Emil Lowenstein",(0,0),I,
         "Emil Lowenstein / Emil Löwenstein / Emil Loewenstein; CAF-11, industry and federal discovery",
         "No literal Army result is expected to resolve this unnumbered civilian row. A Smithsonian catalog entry contains the firm name Emil, Lowenstein & Company; it does not identify the indexed person. Other spellings and immigration-era names are leads, not employers.",
         "Find signed original spelling, complete name, office and date of appointment; match an earlier employer independently.",("smithsonian",)),
    17: ("Frank Lowenstein",(3,0),I,
         "Frank Lowenstein / Frank Loewenstein; printed specialist grade, naval sources and civilian chronology",
         "Three literal Army names occur, and the padded service-field check is negative. A much earlier Frank Emil namesake with a prewar death is not used, and adjacent Lowenstein filings do not identify his section or workplace.",
         "Verify the signed original rating and name, then compare a Navy or civilian roster and an independently dated prior employer.",()),
    18: ("Herbert G Lowenstein",(2,0),I,
         "Herbert G. Lowenstein / Herbert G. Löwenstein; commissioned service, archives and earlier work",
         "Neither of two literal Army names agrees on G. No comparable protected field or verified initial commission identifies this lieutenant. Wartime results for other given or middle names do not establish any employer.",
         "Read signed branch and full G., locate the commissioning record and compare independent earlier employment evidence.",()),
    20: ("David Lowenthal",(2,0),I,
         "David Lowenthal; Harvard, Army intelligence and the distinct OSS filing",
         "The British Academy memoir and the Vermont archive detail the geographer’s Harvard study and wartime Army intelligence work, but do not establish his appointment to OSS. This original is ungraded and unnumbered, and there are two literal Army names. Military intelligence is not automatically OSS, and the later State Department work is not backdated.",
         "Ask for a signed OSS assignment and independent name or location corroboration from Box 465; compare the Army itinerary and named archive before using the candidate's study or work.",("british","uvm")),
    21: ("Elmer W Lower",(0,0),R,
         "Elmer W. Lower / Elmer Lower; wartime archives, press and local civilian work",
         "No literal Army name or signed alternative spelling has been located. The ungraded filing supplies no location or early employer. Instances in which Lower is descriptive, or a different initialized person, do not close identity.",
         "Recover full W., initial location and first OSS role from the signed file, then consult a matching period directory or appointment.",()),
    23: ("Cecil T Lowndes",(0,0),R,
         "Cecil T. Lowndes / Cecil Lowndes; soldier and civilian directory searches",
         "No literal Army name or protected field. The Thomas C. Lowndes candidate on this page is a separate original with different initials and first name. Similar surnames and partial initials do not establish a first assignment or employer.",
         "Verify written first name, full T., earliest posting and earlier workplace without transferring evidence from Thomas.",()),
    26: ("William K Lowry",(60,1),I,
         "William K. Lowry; veterans registers, wartime press and employment",
         "Only one of 60 literal Army names agrees on K.; no padded result supports that candidate. Initials and general WWII service references do not identify a locality, unit or employer for this original.",
         "Verify complete K., signed full field and first assignment, then seek a dated prior-work source.",()),
    27: ("Leo Loxterkamp",(0,0),I,
         "Leo Loxterkamp; Railroad Retirement Board, law school, and signed service",
         "The inspected 1938 Creighton alumni page identifies a Leo Loxterkamp as first assistant secretary of the Railroad Retirement Board and a third-year Georgetown law student. Neither role alone identifies the indexed major, and a later Leo J. namesake is not automatically the same person. The literal Army name did not appear and the short protected field does not support the comparison.",
         "Request the signed major’s career statement and check federal personnel directories, the law-school roster and full signed name. Distinguish the excellent employment lead from a verified attachment.",("creighton",)),
    32: ("Helen S Lubell",(0,0),R,
         "Helen S. Lubell / Helen Lubell; wartime civilian sources and dated employment",
         "No literal Army name or protected field. Federal and local entity discovery did not produce a separate signed appointment or an earlier job under the initialized name. A later Lubell career is not projected back.",
         "Obtain the full signed name, earliest agency and locality, then seek period employment or professional records.",()),
    36: ("Edgar M Lucas",(8,1),I,
         "Edgar M. Lucas; Maryland sports association, wartime personnel and earlier work",
         "The May 1940 sports journal records an Edgar M. Lucas as vice president of the Maryland Golf Association. The article does not establish a paid job or connect him to OSS. One of eight literal Army names matches M.; this ungraded filing has no field that verifies that card.",
         "Verify full M., region and initial duty before following the association records. Seek a separate signed paid role, if any.",("golf",)),
    37: ("James R Lucas",(186,17),I,
         "James R. Lucas; captain, Army registers and independent occupation",
         "Seventeen of 186 literal Army names agree on R. The printed officer filing has no usable protected comparison. Similar given names in military nominations or local notices do not establish this captain or earlier employment.",
         "Match full R., branch, commission, unit or dated locality in signed and independent records. Do not transfer a candidate's occupation.",()),
    38: ("Louise M Lucas",(0,0),R,
         "Louise M. Lucas; civilian and institutional directory discovery",
         "No literal Army name. Local notices and later name indexes do not link the ungraded printed original to a complete M., a first wartime posting or a dated job.",
         "Obtain signed full name, first location and appointment; search the matching dated institutional or city records.",()),
    39: ("Michel Lucas",(0,0),I,
         "Michel Lucas / Michel Luc(as); French archival context, first assignment and work",
         "No literal Army name or protected field. French wartime and later sources for similar names do not independently match this unsigned filing. Neither nationality, branch nor an earlier role follows from the given name.",
         "Check signed name and first liaison location in the dossier before relying on a regional French military or civilian archive.",()),
    40: ("Robert A Lucas",(147,7),I,
         "Robert A. Lucas; common name and separate Robert L. filing",
         "Seven of 147 literal Army names agree on A. No comparable field exists for this original. A postwar-born namesake and differently initialized veterans do not resolve him. Do not transfer information from Robert L.",
         "Require full A. plus two independent dated identifiers or a direct signed file before adopting earlier work.",()),
    42: ("Theodore W Lucas",(10,1),I,
         "Theodore W. Lucas / Theodore Lucas; period military and civic records",
         "One of ten literal Army names agrees on W.; no protected field corroborates the case. Later appearances of the name or different initials do not show a first OSS appointment or a wartime employer.",
         "Verify full W., first location or duty, and prior job using two documentary identifiers where the name is shared.",()),
    43: ("Michaels S Lucatorto",(0,0),I,
         "Michaels S. Lucatorto / Michael S. Lucatorto; technician and wartime service",
         "The image prints Michaels separately from S. An obituary describes Army wartime service for Michael S. but does not supply the technician grade or a signed OSS link; its institutional description is imprecise. It dates the lithographic job after the war. The exact protected comparison was negative, and no earlier employer or corrected name is adopted.",
         "Check if the trailing s is a signed form, verify complete S. and earliest unit, and request the actual pre-service work declaration.",("lucatorto",)),
    45: ("Salvatore Lucci",(0,0),R,
         "Salvatore Lucci; Italian and U.S. wartime archives, occupation and first appointment",
         "No literal Army name or matched protected evidence. The examined 1940 Italian official notice gives Luigi Lucci, not Salvatore. Contemporary or modern surname occurrences do not confirm identity, nationality or earlier work.",
         "Read first location, signed full name and branch before consulting the appropriate wartime national archive or workplace register.",("italy",)),
}


def build(db,census,comparison,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin=ARMY_BULK_SHA256,ARMY_BULK_RECORDS
    if (census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pin,284):
        raise ValueError("Use the pinned page 284 name census.")
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin:
        raise ValueError("Use the pinned field comparison.")
    remaining=db.execute("""
        SELECT s.source_row_number,p.research_attempt_number
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE s.source_page=284 AND p.research_status='not_started'
    """).fetchall()
    if len(remaining)!=len(CASES) or set(remaining)!={(r,0) for r in CASES}:
        raise ValueError("Recheck the full remaining cohort.")
    for row,(_,counts,*_) in CASES.items():
        c=census["counts_by_printed_row"][str(row)]
        if (sum(c.values()),c.get("middle_agrees",0))!=counts:
            raise ValueError(f"Recheck the name census at p. 284/{row}.")
    exact,padded="exact_eight_digit","seven_digit_zero_padded_lead"
    if {(r["row"],r["comparison_basis"],len(r["matches"])) for r in comparison["rows"]
        if r["page"]==284 and r["row"] in CASES} != (
        {(r,exact,0) for r in (1,7,8,12,43)} | {(r,padded,0) for r in (5,17,26)}
    ):
        raise ValueError("Recheck the exact and padded nonmatches.")
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=284",
             archival_identifier="RG 226, Entry A1-224, Boxes 464–466",locator="Printed p. 284; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned literal-name and protected-field comparison; negative hits do not exclude service"),
        source(P+"everett","https://www.interment.net/data/us/co/veterans-burials/records.php?page=981",
               "Veterans Buried in Colorado Cemeteries, page 981",None,"Interment.net, Veterans Affairs data transcription",None,
               "Same-name Army first lieutenant; no protected match, wartime posting or earlier employer",C),
        source(P+"smithsonian","https://www.americanhistory.si.edu/pt/collections/archival-item/sova-nmah-ac-0060-s01-01-furniture-ref835",
               "Emil, Lowenstein & Company, Portland, Oregon",None,"National Museum of American History",None,
               "Trade literature title is a firm, not the identified individual",B),
        source(P+"british","https://www.thebritishacademy.ac.uk/documents/919/Memoirs_18-17-Lowenthal.pdf#page=6",
               "David Lowenthal, 1923–2018",None,"British Academy, Biographical Memoirs of Fellows",None,
               "PDF images 5–7; Harvard and Army military-intelligence chronology; no signed OSS appointment",B),
        source(P+"uvm","https://scfindingaids.uvm.edu/resources/lowenthaldavid",
               "David Lowenthal Papers",None,"University of Vermont Special Collections",None,
               "Biographical note and wartime records; distinct from a signed OSS identification",B),
        source(P+"creighton","https://cdr.creighton.edu/server/api/core/bitstreams/d571ca61-71de-482d-897f-0e2abd5d5afe/content#page=14",
               "Creighton Alumnus, 1938, no. 2",None,"Creighton University", "1938",
               "PDF image 14, class notes: Leo Loxterkamp, ’28, first assistant secretary at Railroad Retirement Board and Georgetown law student",B),
        source(P+"golf","https://archive.lib.msu.edu/tic/golfd/article/1940may32.pdf#page=3",
               "Golf Clinics Study Pros’ Problems",None,"Golfdom / Michigan State University Libraries", "1940-05",
               "PDF image 3, Maryland Golf Association vice president on the program; no paid role or OSS match",C),
        source(P+"lucatorto","https://www.legacy.com/us/obituaries/azcentral/name/michael-lucatorto-obituary?id=24885087",
               "Michael S. Lucatorto obituary",None,"The Arizona Republic", "2007-12",
               "Service and return to civilian work; distinguishes postwar lithography from any earlier employment",C),
        source(P+"italy","https://www.gazzettaufficiale.it/eli/gu/1940/07/02/153/sg/pdf#page=16",
               "Gazzetta Ufficiale del Regno d’Italia, no. 153",None,"Gazzetta Ufficiale", "1940-07-02",
               "Printed p. 2408 lists Luigi Lucci, not Salvatore",B),
    ]
    people={}
    for r,(name,_,status,_,decision,follow,refs) in CASES.items():
        box=464 if r<=19 else 465 if r<=42 else 466
        identity="unresolved" if status==R else "probable" if r in (1,20,27,43) else "ambiguous"
        people[r]=(name,box,"not_started",0,identity,status,None,decision,f"Box {box}: {follow}",("army",*refs),[])
    b=assemble(db,started,completed,docs,[],people,prefix=P,page=284,
               reviewer="Before OSS: original index and Army comparisons with individual period-source adjudication")
    for d in b["sources"]:
        d["access_date"]="2026-12-01"
    for a in b["research_attempts"]:
        row=int(a["key"].rsplit("-",1)[1])
        a.update(query_text=f"Printed p. 284/{row}: {CASES[row][3]}; exact and variant OSS and career discovery.",
                 query_variant_type="archival_research_and_disambiguation",rejection_reasons=CASES[row][4])
    return b


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        p.add_argument("--"+flag,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(a.name_census.read_text()),json.loads(a.comparison.read_text()),a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
