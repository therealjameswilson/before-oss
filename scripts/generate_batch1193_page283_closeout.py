"""Record 18 outstanding page 283 reviews and explicit archive questions."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1166_page256_documentary import assemble

P="b1193-p283-close-"
OUT=ROOT/"research/evidence-page283-closeout_batch-1193_2026-12-01.json"
I,R,T="needs_identity_review","requires_archival_review","needs_temporal_review"
# Original, literal Army name and initial counts, outcome, targeted query clues,
# reviewed limits, signed-file request, and supporting/context publications.
CASES={
    5: ("Edwin Lord",(8,0),T,"Edwin Lord; major, Army report, textile executive and transfer dates",
        "The government histories identify an OSS major of the same name and point to his dated report. Kenneth Lord’s 1945 privately printed narrative describes the younger Edwin as president of Aberfoyle, Inc. in Norfolk before Army service and reports service in the Undersecretary of War’s office before his February 1944 transfer. The NC State text separately establishes the subsidiary but not the younger man’s appointment. No signed record or independent appointment substantiates these reported roles. The printed field’s padded Army comparison is negative.",
        "Request the signed preceding assignment and transfer order, then verify the younger executive’s dates in the Norfolk subsidiary’s officer records. Keep Aberfoyle, Inc., the parent company, and the older Charles Edwin Lord’s positions distinct.",
        ("nps","marine","lord","textile")),
    6: ("Melvin S Lord",(5,0),I,"Melvin S. Lord; lieutenant, different initialized military candidates and earlier employment",
        "None of five literal Army names agrees on S. and the padded comparison returns no card. The 1956 newspaper names a veteran Melvin H. Lord in a different family notice; other variants with E. do not match S. No employer or branch transfers.",
        "Confirm the signed complete S., commission, and first locality before adopting a contemporaneous employment lead.",()),
    8: ("Walter J Lord",(16,2),I,"Walter J. Lord; CAF-5, directories and institutional history",
        "Two of 16 literal Army names agree on J. No protected field accompanies the civilian filing. Unmatched newspaper and directory results, including Walter namesakes with other middle initials, do not establish a prior job. CAF-5 is not an occupation.",
        "Identify full J., hiring office and locality, then check a dated employment or civilian appointment source.",()),
    13: ("Carl F Lorenzen",(5,1),I,"Carl F. Lorenzen; Army lieutenant, war registers and dated occupation",
         "One of five literal Army names agrees on F.; the protected comparison has no matching card. Nearby Lorenzen or Lorenz names do not identify this officer. No reported occupation or unit is matched.",
         "Confirm complete F. and the commissioning record, then match an earlier job or station independently.",()),
    17: ("F Lorino",None,R,"F. Lorino; incomplete initial, surname variants and contemporary sources",
         "The literal Army census excludes a one-letter given name; the original has no protected field. Period search hits for longer Lorino names cannot be reduced to this initial without a signed source. The index cannot establish a branch, nationality, or job.",
         "Read the signed full given name and surname, identify a first location or appointment, then pursue an independently dated work record.",()),
    23: ("John P Losinski",(1,0),I,"John P. Losinski; technician, Army variants and Minnesota records",
         "The lone literal Army name has a different initial, and the protected check is negative. A Minnesota filing gives the same initialized name in a much later notarial capacity. It does not show an OSS link or wartime job; other military Losinskis disagree on the initial.",
         "Find complete P., wartime grade and first unit in signed records; match an earlier job before using the postwar locality.",("minn",)),
    28: ("William J Losty",(0,0),I,"William J. Losty; earlier occupation and military namesakes",
         "A same-name membership-directory entry starts in 1942 but is not connected to the ungraded filing or an employing organization. The naval casualty lead supplies M., not J. No literal Army name agrees.",
         "Verify full J. and the earliest dated appointment before seeking a workplace or connecting any membership file.",()),
    29: ("Jaroch Loswalna",(0,0),I,"Jaroch Loswalna / Loswaina / Loswalny; printed spelling, period and multilingual archives",
         "The original prints Jaroch Loswalna; expanded Polish and wartime discovery did not establish a signed alternative surname or first duty. There was no literal name or exact field match. The printed name does not establish nationality or a job.",
         "Recheck the signed name and full service field against the printed original, establish agency and location, then seek dated work evidence.",()),
    30: ("Charles M Lotito",(1,0),I,"Charles M. Lotito; technician and local wartime Army rosters",
         "The lone literal Army name has a different initial and the exact field returned no card. The New York State Military Museum roster names another given name under Lotito; related-looking surnames are not linked to Charles M.",
         "Verify full M., unit, field and first place of duty before researching a civilian workplace.",("nys",)),
    31: ("Tall K Lou",(0,0),I,"Tall K. Lou; alternate romanizations and reverse name order, official war records",
         "The page visually prints Tall and K. No literal Army name or exact field result, and the additional national and institutional queries do not identify him. Romanization, name order and nationality cannot be substituted from near surname matches.",
         "Check signed written name, language, original sequence and first duty independently. Then search the matching jurisdiction and employer.",()),
    36: ("Tom P Lourmas",(0,0),I,"Tom P. Lourmas / Thomas P. Lourmas; wartime grade and NARA claims index",
         "The same initialized name appears in an official postwar claims index. The search index does not establish the technician’s identity, duties, service or a prior employer. No literal Army name or exact field result. Tom is not expanded to Thomas from a genealogical lead.",
         "Check signed complete P., earliest unit and employer. Use the claims pointer only after confirming the separate wartime identity.",("claims",)),
    37: ("Clinton G Loustalot",(0,0),I,"Clinton G. Loustalot; commissioned officer, WWII newspaper and veterans records",
         "No literal Army name or padded result. Routinely surfaced militia, military casualty and local records name other given names or a different initial, or lack the commissioning link. Neither a grade chronology nor earlier employer is established.",
         "Check signed full G., branch and first-lieutenant dates before considering a particular locality or workplace.",()),
    39: ("Levi A Loveeren",(0,0),I,"Levi A. Loveeren / Loveren; spellings, officer registers and prior work",
         "The facsimile prints Loveeren. Neither the official Army name census nor the padded field yields a candidate. Shortening the vowel series is a search strategy, not corroboration. No first appointment or business is linked.",
         "Request signed surname and full A. plus the major’s earliest commission record and an independent work history.",()),
    40: ("Carol E Lovejoy",(0,0),R,"Carol E. Lovejoy; CAF-3, wartime directories and possible newspaper namesakes",
         "No literal Army name. A differently initialized wartime Army Lovejoy and other given-name matches are not linked to this unsigned civilian filing. No role follows from the grade.",
         "Confirm signed complete E., first office and locality, then use a dated civil-service or city directory where applicable.",()),
    41: ("Walter C Lovelace",(5,0),I,"Walter C. Lovelace; CAF-3, federal and local wartime sources",
         "Five literal Army names occur and none agrees on C. Local directories and archival indexes contain surname matches but no securely dated appointment for this person. The other original Lovelace spellings are not substituted.",
         "Obtain full C., agency and first locality. Verify dated pre-OSS work independently of later city entries.",()),
    42: ("Estelle Loveland",(0,0),R,"Estelle Loveland; CAF-5 and period institutional or newspaper sources",
         "No literal Army name. Newspaper-index and other same-name leads lack an independently matching initial and wartime appointment; some employ Loveland only as a place name. No grade title or prior employer can be inferred.",
         "Read the signed complete name, early duty station and appointment date; match any local work record before publication.",()),
    43: ("John M Lovell",(39,1),I,"John M. Lovell; Army major, officer directories and shorter printed field",
         "One of 39 literal Army names agrees on M. The six-digit printed field does not meet the comparison’s eight-digit or solely seven-digit diagnostic rule. Similar officers do not establish the person or a dated job.",
         "Check complete M., signed full protected field, date and branch of commission, and matched earlier employment.",()),
    44: ("Philip G Lovell",(1,0),I,"Philip G. Lovell / Phillip G. Lovell; lieutenant colonel and Army orders",
         "The only literal Army name has a different middle initial and the exact field did not retrieve a record. Wartime Congressional nominations for people whose middle name is Lovell do not identify an officer named Philip G. Lovell.",
         "Verify the signed full G., original surname, first commission and independently dated military or civilian employment.",()),
}


def build(db,comparison,census,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin=ARMY_BULK_SHA256,ARMY_BULK_RECORDS
    if (census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pin,283):
        raise ValueError("Use the pinned page 283 literal-name census.")
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin:
        raise ValueError("Use the pinned protected-field comparison.")
    before=db.execute("""
        SELECT s.source_row_number,p.research_attempt_number
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE s.source_page=283 AND p.research_status='not_started'
    """).fetchall()
    if len(before)!=len(CASES) or set(before)!={(r,0) for r in CASES}:
        raise ValueError("Recheck the entire set of remaining first reviews.")
    for row,(_,counts,*_) in CASES.items():
        c=census["counts_by_printed_row"].get(str(row))
        if (None if c is None else (sum(c.values()),c.get("middle_agrees",0)))!=counts:
            raise ValueError(f"Recheck the name census at 283/{row}.")
    exact, padded = "exact_eight_digit","seven_digit_zero_padded_lead"
    if {(r["row"],r["comparison_basis"],len(r["matches"])) for r in comparison["rows"] if r["page"]==283 and r["row"] in CASES} != (
        {(r,exact,0) for r in (13,23,29,30,31,36,44)} | {(r,padded,0) for r in (5,6,37,39)}
    ):
        raise ValueError("Recheck exact and padded comparison coverage.")
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=283",
             archival_identifier="RG 226, Entry A1-224, Boxes 462–464",locator="Printed p. 283"),
        dict(army,key=P+"army",locator="Pinned Army literal names and format-aware nonmatches; a nonhit does not rule out service"),
        source(P+"nps","https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm",
               "OSS in Action: The Mediterranean and European Theaters",None,"National Park Service",None,
               "Identifies Major Edwin Lord in wartime OSS; does not document the pre-OSS transfer",A),
        source(P+"marine","https://www.usmcu.edu/Portals/218/Herringbone%20Cloak%20-%20GI%20Dagger%20Marines%20Of%20The%20OSS.pdf#page=253",
               "Herringbone Cloak—GI Dagger: Marines of the OSS","Robert E. Mattingly",
               "History and Museums Division, U.S. Marine Corps",None,
               "PDF image 253, source notes identify Major Edwin Lord and his activity report dated 4 October 1944",A),
        source(P+"lord","https://www.seekingmyroots.com/members/files/G004037.pdf#page=85",
               "Certain Members of the Lord Family Who Settled in New York City in the Early 1800’s",
               "Kenneth Lord","Privately printed","1945",
               "PDF image 85, Descendants of Charles Edwin Lord IX; contemporary family career narrative, pending independent confirmation","D_correlative_or_secondary"),
        source(P+"textile","https://history.textiles.ncsu.edu/textile-people/galey-lord-origins/",
               "Galey & Lord — Origins",None,"NC State University, Textiles History",None,
               "Charles Edwin Lord section, identifies the Norfolk subsidiary and the older executive; cites Kenneth Lord for some details",B),
        source(P+"minn","https://www.lrl.mn.gov/archive/sos/film/pdf/25394.pdf#page=1",
               "Minnesota Secretary of State filing",None,"Minnesota Legislative Reference Library",None,
               "Same-name notary in a postwar record; no wartime relation, signature or personal contact data reproduced",A),
        source(P+"nys","https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-l",
               "27th Infantry Division men federalized in 1940: surnames beginning L",None,"New York State Military Museum",None,
               "The Lotito entry has a different given name; no identity or occupational evidence for Charles M.",A),
        source(P+"claims","https://www.archives.gov/files/research/foreign-policy/related-records/general-war-claims-alpha-1962-1967-kutz-zych.pdf#page=64",
               "General War Claims Program Decisions: alphabetical list",None,"National Archives and Records Administration",None,
               "Postwar alphabetical pointer, same initialized name only; no connection to the OSS index or previous work established",A),
    ]
    people={}
    for r,(name,_,status,_,notes,next_action,refs) in CASES.items():
        box=462 if r<=8 else 464 if r>=39 else 463
        confidence="unresolved" if status==R else "high_confidence" if r==5 else "ambiguous"
        people[r]=(name,box,"not_started",0,confidence,status,None,notes,
                   f"Box {box}: {next_action}",("army",*refs),[])
    b=assemble(db,started,completed,docs,[],people,prefix=P,page=283,
               reviewer="Before OSS: individual official index, Army, and period-source comparisons")
    for d in b["sources"]:
        d["access_date"]="2026-12-01"
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        a.update(query_text=f"Printed p. 283/{r}: {CASES[r][3]}; variant OSS and military searches; prior workplace discovery.",
                 query_variant_type="archival_research_and_disambiguation",rejection_reasons=CASES[r][4])
    return b


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for label in ("database","comparison","name-census"):
        p.add_argument("--"+label,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(a.comparison.read_text()),json.loads(a.name_census.read_text()),
                a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
