"""Save individual identity limits and requests for the remaining page 286 originals."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1166_page256_documentary import assemble

P="b1196-p286-close-"
OUT=ROOT/"research/evidence-page286-closeout_batch-1196_2026-12-01.json"
I,R="needs_identity_review","requires_archival_review"
CASES={
    1:("Joseph E Luntz",(1,1),I,"Joseph E. Luntz; CAF-7, civil service, 1940 employer and obituary",
        "The Army census has one literal name with E., but the civilian-grade row has no protected comparison. The same-initialed obituary describes a person born in 1943, not a wartime CAF-7 employee. Neither lead establishes the original’s occupation or locality.",
        "Confirm the signed full name, civilian hiring office and pre-appointment locality before connecting the indexed employee to a work record.",("luntz",)),
    5:("Donald L Luques",(0,0),I,"Donald L. Luques / Donald Luques; wartime officer, contemporary regional directories and Army",
        "No literal Army match or padded comparison. A later Navy veteran of the same full name with Junior was born in 1944. A parent name and locality reported by a later source do not identify the indexed wartime captain, his employer or commission.",
        "Obtain complete L., signed commission and branch, and independent locality. Distinguish earlier and later men rather than assuming a suffix.",()),
    6:("A R Lusey",(0,0),R,"A. R. Lusey / A R Lusey; OSS, wartime archives and initials",
        "The image prints A as the first-name field, not a complete forename. This is outside literal full-name comparison scope. Edward D. Lusey is an adjacent distinct original; the earlier occupation for Edward does not carry to the initial-only entry.",
        "Read the full signed forenames and first appointment, and use separately dated circumstances before selecting an employer or combining any records.",()),
    8:("Ernest H Lusk Jr.",(1,0),I,"Ernest H. Lusk Jr. / Ernest Lusk / Ernest H. Lusk; wartime enlisted Army and early work",
        "The printed suffix is explicit. The one literal Army record does not agree on H. and the exact-field check is negative. Nearby Lusk names in period Army rosters or familial reports do not identify the same enlisted individual.",
        "Confirm expanded H., Junior and first unit on the signed file; require a separately dated locality before using civilian sources.",()),
    11:("Joseph E Lussier",(12,2),I,"Joseph E. Lussier; wartime Army, Navy, early employment and regional rosters",
         "Two of 12 literal Army names agree on E. The padded comparison is negative. Several military and institutional leads omit E. or give a different branch. A squadron diary result could not be read from its direct item. No role transfers from other Lussier rows.",
         "Confirm full E., protected-field length and branch, and then resolve namesakes with a dated first locality and workplace.",()),
    15:("Robert E Luther",(29,6),I,"Robert E. Luther; wartime Army or Navy, obituary and 1940 occupation",
         "Six of 29 literal Army names supply E. A veteran burial transcription describes a same-initialed wartime Navy signalman, but this ungraded original gives no linked branch or dates. Do not attach that candidate’s service or another relative’s affiliation.",
         "Verify full E., branch and initial posting using the original and an independent dated place before selecting earlier work.",()),
    17:("Albert T Luthold",(0,0),R,"Albert T. Luthold / Albert Leuthold; wartime occupation and archive discovery",
         "No literal Army name or independent dated connection. The occupation searches retrieve other surnames or differently initialized people; no place or prior employer is supported by the ungraded original.",
         "Confirm signed surname spelling and full T., first duty and locality before searching for a matching employer or alternate form.",()),
    18:("Walter P Luthy",(1,0),I,"Walter P. Luthy / Walter Luthy / Walter Lüthy; wartime grade, Army Air Forces and Navy",
         "No padded hit and the single literal Army name does not match P. The Army Air Corps Library and Museum result is Walter F. Luthy. Its 324th Fighter Group details are not transferred to this filing, and the original U2C is not assigned a guessed branch or occupation.",
         "Compare the signed middle name, branch grade and first posting; keep the separate Walter F. military material as a rejected namesake lead.",("luthy",)),
    24:("Robert C Lydon",(3,0),I,"Robert C. Lydon / Robert Lydon; wartime occupation and regional historical news",
         "None of three literal Army names has C. No exact field is available. Regional newspaper and cemetery discovery does not tie the original to a dated early role; do not attach the filing beside Eric W. Lydon to the same employer.",
         "Read complete C., branch and initial locality; require a matching period employer or independent identifier.",()),
    28:("Vollie Lykins",(0,0),I,"Vollie Lykins / Volly Lykins; Navy chief specialist, earlier occupation and chronology",
         "A VA cemetery transcription identifies a wartime Navy chief specialist with the distinctive name Vollie Lykins, but does not date his first naval or OSS posting. The padded comparison is negative and the literal Army census is uninformative for Navy service. The printed CSP P P is not expanded from the surname lead.",
         "Check original naval appointment and rating, complete protected field and signed unit chronology. Establish prior civilian work or direct OSS transfer from those records.",("lykins",)),
    29:("Henry R Lyman",(7,0),I,"Henry R. Lyman; sergeant, Army service, OSS orders and wartime civilian employer",
         "Seven literal Army names and no agreement on R.; the exact-field comparison is negative. A wartime dossier search did not identify Henry R. in the inspected order, and other Lyman profiles are not evidence of his duty or work.",
         "Verify full R., branch and first assignment, then seek independent dated locality and work details without borrowing evidence from other Lyman files.",()),
    32:("Thomas M Lyman",(8,1),I,"Thomas M. Lyman; CPC-3, 1940 federal work, local directories and chronology",
         "One of eight literal Army names agrees on M. A much earlier local notice and recent namesake results do not connect the original federal grade or an earlier employer. No exact field corroborates the literal candidate.",
         "Obtain original appointment office, complete M. and hiring date; connect a dated prior work record to the same person.",()),
    34:("David C Lynch",(25,2),I,"David C. Lynch; CAF-9, wartime government office and previous employment",
         "Only two of 25 literal Army names agree on C. The CAF-9 record has no matched field; wartime namesake and agency hits do not identify a dated appointment or first location. No other Lynch record supplies evidence for him.",
         "Check full C., civilian hiring section, date and locality, then compare appointment or directory records independently.",()),
    35:("Dorothy M Lynch",(2,1),I,"Dorothy M. Lynch; wartime CAF-5, civilian directories and employment",
         "One of two literal Army names has M., but no protected field or civilian appointment links that candidate. A burial register lead uses a different middle initial, and similarly named civilian-directory results lack a matched date and located hiring office.",
         "Require signed full M., wartime hiring office and one independently dated prior workplace or institutional record.",()),
    36:("Gladys E Lynch",(0,0),R,"Gladys E. Lynch; civilian wartime directories, government agency and employment",
         "No literal Army result for this ungraded filing. A surfaced directory reference does not establish the occupation of the parenthetical person, and no dated clerkship or employer is corroborated. Do not assign another household member’s workplace.",
         "Verify signed full E. and the first office or locality; seek a separate entry where the indexed person is the named worker.",()),
    39:("Jean A Lynch",(0,0),R,"Jean A. Lynch; ungraded OSS filing, civilian wartime sources and occupation",
         "No literal Army result or separate identified appointment. Military, research and local institutional results for different middle initials or undated names do not establish an employer under the printed name.",
         "Obtain full A., first government office or location, and dated prior employment evidence before attaching any namesake result.",()),
    41:("John T Lynch",(489,27),I,"John T. Lynch / John Thomas Lynch; WWII institutional and military context",
         "Twenty-seven of 489 literal Army names agree on T. The ungraded record supplies no exact protected field. Other Army and grave records lack the necessary linking identifiers, and John F. Lynch is a distinct adjacent filing.",
         "Require signed full T., first posting and a second instance of dated locality or work before selecting any Army or civilian name.",()),
    42:("Joseph F Lynch",(198,15),I,"Joseph F. Lynch; WWII Army, overseas archives and previous occupation",
         "Fifteen of 198 literal Army names agree on F. No exact comparison is available. Wartime veteran and government mentions supply neither a complete verified name nor a coherent pre-OSS timeline; a same-initialed name is insufficient.",
         "Verify signed full F., branch, first posting and any prior employer in the original and a separate dated source.",()),
    43:("Marjorie L Lynch",(1,0),R,"Marjorie L. Lynch; civilian CAF-7, wartime civilian employment and directory",
         "The literal Army name does not agree on L. Search results for later civil service or broad wartime handbooks are not proof of a specific appointment. No earlier named employer is linked to the original.",
         "Recover complete L., first civilian office, appointment date and earlier work from a signed statement or matching period directory.",()),
    44:("Richard H Lynch",(83,8),I,"Richard H. Lynch; World War II corporal, early employer and veterans rosters",
         "Eight of 83 literal Army names agree on H.; the exact protected-field comparison is negative. Search results for an earlier-war Richard Lynch or other ranks do not corroborate this corporal. No place or employer is assigned.",
         "Verify full H., branch and first locality using the signed original and independent dated sources before adopting an earlier work record.",()),
}


def build(db,census,comparison,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin=ARMY_BULK_SHA256,ARMY_BULK_RECORDS
    if (census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pin,286):
        raise ValueError("Use the pinned page 286 census.")
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin:
        raise ValueError("Use the pinned protected-field comparison.")
    cohort=db.execute("""SELECT s.source_row_number,p.research_attempt_number FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.source_page=286 AND p.research_status='not_started'""").fetchall()
    if len(cohort)!=len(CASES) or set(cohort)!={(r,0) for r in CASES}:
        raise ValueError("Recheck the remaining first-review profiles.")
    for row,(_,counts,*_) in CASES.items():
        actual=census["counts_by_printed_row"][str(row)]
        if (sum(actual.values()),actual.get("middle_agrees",0))!=counts:
            raise ValueError(f"Recheck literal name census at 286/{row}.")
    exact,padded="exact_eight_digit","seven_digit_zero_padded_lead"
    outcomes={(a["row"],a["comparison_basis"],len(a["matches"])) for a in comparison["rows"]
              if a["page"]==286 and a["row"] in CASES}
    if outcomes!=({(r,exact,0) for r in (8,29,44)}|{(r,padded,0) for r in (5,11,18,28)}):
        raise ValueError("Recheck exact and padded nonmatches.")
    index,army,*_=official()
    docs=[
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=286",
             archival_identifier="RG 226, Entry A1-224, boxes 467–468",locator="PDF image 286, original spellings, suffixes and grades"),
        dict(army,key=P+"army",locator="Pinned literal name census and protected-field comparisons; absence is not evidence of nonservice"),
        source(P+"luntz","https://www.legacy.com/us/obituaries/butlereagle/name/joseph-luntz-obituary?id=8613720",
               "Joseph E. Luntz obituary",None,"Butler Eagle","2012-02","Biographical paragraph gives 1943 birth, rejecting this name candidate",C),
        source(P+"luthy","https://www.12af.org/luthy-walter-l4691-324fg.cfm","Walter Luthy, 324th Fighter Group",None,
               "Army Air Corps Library and Museum",None,"Career caption identifies Walter F., not Walter P. on the source row",C),
        source(P+"lykins","https://www.interment.net/data/us/ca/losangeles/lanat/l/lanat_l11.htm","Los Angeles National Cemetery transcription (L)",None,
               "Interment.net; Veterans Affairs data transcription",None,"Vollie Lykins, Navy chief specialist; no enlistment date or unit confirmed",C),
    ]
    people={}
    for row,(name,_,status,_,note,action,refs) in CASES.items():
        box=467 if row<=12 else 468
        identity="unresolved" if status==R else "probable" if row==28 else "ambiguous"
        people[row]=(name,box,"not_started",0,identity,status,None,note,f"Box {box}: {action}",("army",*refs),[])
    bundle=assemble(db,started,completed,docs,[],people,prefix=P,page=286,
                    reviewer="Before OSS: individualized archive requests and documented disambiguation outcomes")
    for document in bundle["sources"]:
        document["access_date"]="2026-12-01"
    for attempt in bundle["research_attempts"]:
        row=int(attempt["key"].rsplit("-",1)[1])
        attempt.update(query_text=f"Printed p. 286/{row}: {CASES[row][3]}",
                       query_variant_type="archival_research_and_disambiguation",rejection_reasons=CASES[row][4])
    return bundle


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        p.add_argument("--"+flag,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(a.name_census.read_text()),json.loads(a.comparison.read_text()),a.started,a.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
