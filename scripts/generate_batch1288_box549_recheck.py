"""Reproduce the documented Box 549 second inspections from the prior checkpoint."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_RECORD_LENGTH, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, historical_entry_date,
)
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, HQ, IDENTITY, OCCUPATION, TEMPORAL, Case, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1281_box542_recheck import OLD

DATE = "2026-12-02"
BOX = 549
PAGE = 336
P = "b1288-p336-"
OUT = ROOT / f"research/evidence-box549-recheck_batch-1288_{DATE}.json"
SENATE = "https://www.govinfo.gov/content/pkg/GPO-CRECB-1947-pt5/pdf/GPO-CRECB-1947-pt5-7-1.pdf#page=38"

CASES = {
    21: Case("Harry Myers",(94,0,0),"ambiguous",IDENTITY,
        "The index gives T-4 and no middle initial. The eligible exact comparison found no record and the literal Army band contains 94 records. A name and grade cannot select one.",
        "Request the signed full name and reference and the earliest unit before attaching any work history.",("hq",)),
    22: Case("Hugh H Myers",(0,2,13),"ambiguous",IDENTITY,
        "Two literal Army entries omit the middle initial and none gives H. No signed reference or named workplace distinguishes these and other same-name leads from the unranked filing.",
        "Get full middle name and earliest military or civilian appointment; then use locality and date for earlier work."),
    24: Case("Julian G Myers",(1,0,6),"ambiguous",IDENTITY,
        "One literal Army entry agrees on G; the original has no rank or protected reference. No independent OSS or workplace source ties the literal candidate to the filing.",
        "Request original signature, earliest appointment and predecessor work; retain the candidate without merging."),
    25: Case("Nicholas J Myers",(1,1,0),"ambiguous",IDENTITY,
        "One Army candidate agrees on J and one omits it. The unranked index row provides no matching reference, and exact and variant period searches did not supply a second bridge.",
        "Identify full middle name, branch or appointing office and predecessor organization."),
    27: Case("Richard E Myers",(19,3,133),"ambiguous",IDENTITY,
        "Nineteen literal Army records agree on E. The index lacks a grade and protected reference. The later judicial namesake is not wartime identity evidence.",
        "Get the signed name and earliest posting or civilian appointment, then compare contemporary records."),
    28: Case("Robert J Myers",(33,21,400),"ambiguous",IDENTITY,
        "The index is unranked and has no protected reference. Thirty-three Army entries agree on J and 21 omit a middle initial; earlier employment cannot be assigned to a common-name candidate.",
        "Acquire branch or appointing office, signed full name and dated prior work from the original."),
    29: Case("Thomas E Myers",(14,8,79),"ambiguous",IDENTITY,
        "Fourteen Army records agree on E and eight omit a middle initial. The adjacent Thomas L. Myers has a different initial and its exact Army match cannot be borrowed.",
        "Use signed middle name, wartime appointment and earlier workplace; keep Thomas L. separate."),
    34: Case("Charles P Myhra",(1,0,0),"ambiguous",IDENTITY,
        "One literal Army record agrees on P, but the index row has no comparable reference or grade. No independent filing link attaches the Army and burial namesake to this person.",
        "Find the signed reference, early unit or appointing office and actual work history.",("hq",)),
    41: Case("Frederick Myskill",(0,0,0),"unresolved",ARCHIVE,
        "The original reads Myskill and has no grade or reference. The empty historic Army name band and surname-variant searches did not yield an independent dated workplace or wartime bridge.",
        "Request the signed spelling, any original-language variant, first appointment and prior work."),
    42: Case("John E Mysza",(0,0,0),"ambiguous",IDENTITY,
        "The 1947 Senate scan lists John E. Mysza under Air Corps, with the published reference obscured. The shorter index field cannot be compared to that page. The later service record alone does not establish the earlier identity or chronology.",
        "Use the original signed service reference and commission history to compare the Air Corps lead, then date his predecessor posting.",("senate","hq")),
}

# Indexed name, compatible/missing/differing middle initial counts, date code,
# civilian field, manual PDF image, category, Army card layout.
CARDS = {
    30: ("Thomas L Myers",(6,8,87),"250442","002",170,"Actor","enlistment"),
    31: ("Walter R Myers",(9,5,92),"080743","999",None,None,"enlistment"),
    32: ("William L Myers",(35,16,447),"061042","993",None,None,"enlisted_reserve_corps"),
    37: ("Richard Myrick",(4,0,0),"060742","002",170,"Actor","enlisted_reserve_corps"),
    40: ("James H Mysberch",(0,0,0),"151041","073",171,"Wholesale manager","enlistment"),
}
ARMY_BEFORE_OSS = {30,40}
ARMY_VARIANTS = {30:("MYERS THOMAS L JR","Thomas L Myers Jr"), 40:("MYSBERGH JAMES H","James H Mysbergh")}


def validate_baseline(db,archive):
    selected={(r["source_page"],r["source_row_number"]) for r in
              audit_dispositions(db,limit=500,single_attempt=True)["people"] if r["box_number"]==BOX}
    if selected!={(PAGE,r) for r in CASES.keys()|CARDS.keys()}:
        raise ValueError("The 15 original one-log Box 549 dispositions changed.")
    fields={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if (PAGE,r["row"]) in selected}
    if fields.keys()!=CARDS.keys()|{21}:
        raise ValueError("Recheck numeric comparison eligibility or six-digit officer lead.")
    for r,f in fields.items():
        hits=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
              for m in f["matches"]]
        label="name_conflict" if r==40 else "name_agrees"
        expected=[(label,*CARDS[r][2:4],CARDS[r][-1])] if r in CARDS else []
        if f["shared_identifier"] or f["comparison_basis"]!="exact_eight_digit" or hits!=expected:
            raise ValueError(f"Recheck the protected comparison at {PAGE}/{r}.")
    names=[]
    for r,l,f,m,loc,serial in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,
        archive_location,serial_number_normalized FROM source_records WHERE source_page=? AND box_number=?""",(PAGE,BOX)):
        if (PAGE,r) not in selected:
            continue
        if loc!="230/86/37/04" or (r==42 and (len(serial or "")!=6 or not serial.isdecimal())):
            raise ValueError(f"Recheck the location or alternate field at {PAGE}/{r}.")
        names.append((r,l,f,m))
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as stream:
        bands,n,sha=count_candidate_prefixes(names,stream)
        if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=CASES.keys()|CARDS.keys():
            raise ValueError("Recheck the pinned Army corpus or literal bands.")
        for r,(expected,_) in sorted(ARMY_VARIANTS.items(),key=lambda v:fields[v[0]]["matches"][0]["record_ordinal"]):
            o=fields[r]["matches"][0]["record_ordinal"]
            stream.seek((o-1)*ARMY_RECORD_LENGTH)
            raw=stream.read(ARMY_RECORD_LENGTH)
            observed=" ".join(raw[8:32].decode("ascii").strip().split())
            if observed!=expected:
                raise ValueError(f"Manually recheck the Army name at {PAGE}/{r}.")
    for r,c in bands.items():
        expected=CARDS[r][1] if r in CARDS else CASES[r].counts
        if (c["middle_agrees"]+c["middle_not_required"],c["middle_absent"],c["middle_differs"])!=expected:
            raise ValueError(f"Recheck the literal name band at {PAGE}/{r}.")


def assemble_page(db,started,completed):
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,PAGE,21,BOX),locator="Printed page 336, selected Box 549 name, rank and location cells"),
        dict(army,key=P+"army",locator="Pinned 9,200,232-record extract; four exact names and one reviewed spelling difference"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; entry date, civilian classifications, and Enlisted Reserve Corps layout"),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",
               None,"Institutional benchmarks: COI July 1941 and OSS June 13, 1942",A),
        source(P+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives and Records Administration",None,"Box 100; branch and surname ranges, not individual file inspection",A),
        source(P+"senate",SENATE,"Congressional Record, Senate, May 29, 1947","United States Senate",
               "United States Government Publishing Office","1947-05-29","Printed page 6071, digital image 38; Air Corps namesake, reference obscured",A),
    ]
    for img in (170,171):
        docs.append(dict(codes,key=P+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"PDF image {img}; civilian label visually checked"))
    cases={r:(c.name,BOX,OLD,1 if r<24 else 3,c.identity,c.status,None,c.assessment,
              f"Box {BOX}: {c.follow}",("army",*c.refs),[]) for r,c in CASES.items()}
    for r,(name,_,entry,code,img,label,layout) in CARDS.items():
        day=historical_entry_date(entry)
        reserve=layout=="enlisted_reserve_corps"
        card="Enlisted Reserve Corps card" if reserve else "Army enlistment card"
        note=f"The indexed name and nonshared eight-digit reference agree with the {day} {card}."
        variants=[ARMY_VARIANTS[r][1]] if r in ARMY_VARIANTS else None
        if r==30:
            note+=" The matched Army card adds the Jr. suffix; the index text is not changed."
        if r==40:
            note=("The signed name is not available from these sources. James H. and the nonshared protected field match, "
                  "but the Army surname reads Mysbergh rather than the indexed Mysberch. The preexisting documentary "
                  "review also recorded Mysbergh in a Detachment 101 report. The former repository link no longer "
                  "returned the report on this recheck; the Army spelling is independently verified.")
        if reserve:
            note+=" This is the reserve entry, not proof of the active-duty date."
        roles=[]
        ctx=["army","tech","timeline"]
        follow="Find the dated military orders, first OSS assignment and named civilian employer."
        if r in ARMY_BEFORE_OSS:
            roles.append(result("army-org","United States Army","Army enlistment","military_assignment","high",A,
                f"Enlistment recorded {day}","documented_prewar",
                f"The matched Army enlistment card records {name}'s entry on {day}.",
                "Enlistment predates formal OSS creation but not COI. No immediate predecessor unit or transfer to OSS is identified.",
                ("army",),("tech","timeline"),start=day))
        if label:
            precision="documented_prewar" if r in ARMY_BEFORE_OSS else "temporal_relation_uncertain"
            timing=("The civilian category is recorded before formal OSS creation. It does not date the work or identify a workplace."
                    if r in ARMY_BEFORE_OSS else
                    "This reserve record postdates formal OSS creation. It does not establish an active-duty date or when the work occurred relative to his OSS assignment.")
            roles.append(result(None,None,f"{label} (Army civilian category)","unknown","medium",A,
                f"Recorded {day}",precision,f"The matched {card} for {name} records civilian category {code}, {label.lower()}.",
                timing,("army",f"code-{img}"),("tech","timeline")))
            ctx.append(f"code-{img}")
            if code=="002":
                follow="Identify the documented theater, troupe or workplace if any; obtain orders for the earliest military and OSS service."
        else:
            note+=f" Civilian code {code} remains uninterpreted; it does not identify a job or unemployment."
        status=TEMPORAL if r in ARMY_BEFORE_OSS else OCCUPATION if label else ARCHIVE
        cases[r]=(name,BOX,OLD,3,"high_confidence",status,variants,note,
                  f"Box {BOX}: {follow}",tuple(ctx),roles)
    bundle=assemble(db,started,completed,docs,[existing_org(db,P+"army-org",ARMY_ID)],
                    cases,page=PAGE,prefix=P,reviewer="Before OSS: Box 549 documentary recheck")
    bundle["bundle_version"]="b1288-box549-v1"
    for src in bundle["sources"]:
        src["access_date"]=DATE
    for a in bundle["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        bands=CARDS[r][1] if r in CARDS else CASES[r].counts
        a.update(query_text=f"{cases[r][0]}: printed filing, protected Army comparison, literal names and dated occupation, period or official records.",
                 query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Literal Army name band: {bands[0]} compatible, {bands[1]} missing middle initial, {bands[2]} different middle initial. Entries are not unique people.",
                 rejection_reasons=cases[r][7])
    for u in bundle["person_updates"]:
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority in {"high","critical"}:
            u["archival_review_priority"]=priority
    return bundle


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    validate_baseline(db,archive)
    return assemble_page(db,started,completed)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
