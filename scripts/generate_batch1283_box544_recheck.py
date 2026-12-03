"""Recheck all 20 Box 544 single-log negative dispositions without namesake merges."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, PRINTED_BASIS,
    _eligible_rows, _verified_scan, historical_entry_date,
)
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, HQ, IDENTITY, OCCUPATION, Case
from scripts.generate_batch1281_box542_recheck import OLD

DATE = "2026-12-02"
PAGE = 333
BOX = 544
P = "b1283-p333-"
OUT = ROOT / f"research/evidence-box544-recheck_batch-1283_{DATE}.json"
IRVINGTON = "https://www.digifind-it.com/maplewood/data/city-directories/1934/1934_p13.pdf#page=39"
ACS = "https://pubs.acs.org/doi/pdf/10.1021/cen-v031n038.p3909#page=5"

CASES = {
    9: Case("Harold Mrazik",(0,0,0),"unresolved",ARCHIVE,
        "The source gives Harold with no grade, initial or reference. The literal Army-name band is empty. A published history of a Frank Mrazik veteran is not evidence for Harold.",
        "Obtain signed full name and dates of service or employment, including any alternate given name."),
    10: Case("Ante Mrgudic",(0,0,0),"unresolved",ARCHIVE,
        "The visible spelling is Mrgudic, with no grade. Mrgudić and Mrgudich searches returned later names, but no independent wartime identity or prior work link.",
        "Read the original signed name, status and first assignment. Search regional archives only once wartime locality and name spelling are independently supported."),
    11: Case("Edmund A Mroz",(1,0,0),"ambiguous",IDENTITY,
        "The literal Army band has one exact initialized name, with an entry dated January 1942. The index's shortened officer reference does not directly identify that enlisted entry. No roster bridges the candidate to the indexed captain.",
        "Obtain signed full name and an officer-to-enlisted reference or commission, then compare earlier work or training with the Army entry.",("hq",)),
    12: Case("Edward J Mroziz",(0,0,0),"unresolved",ARCHIVE,
        "The image confirms Mroziz and SP 2/c. The comparison-only Army lookup does not test Navy service. Mrozic and Mrozik are search variants; the literal index notation does not establish an occupation, adjudication or conduct.",
        "Obtain the signed naval name and rating or correct branch, and early station or civilian work. Examine the original note only in filing context.",("hq",)),
    15: Case("William L Mudge",(0,0,4),"unresolved",ARCHIVE,
        "All four Army literal-name results differ on the middle initial. A service-directory name or later technical name without a wartime bridge does not identify the unranked filing.",
        "Use the signed middle name and dated earliest posting to guide a prior work search."),
    19: Case("Charles A Mueke",(0,0,0),"ambiguous",IDENTITY,
        "The original reads Mueke, not Muecke. The 1934 Irvington directory's Charles Muecke is a candidate lacking the printed initial and a service bridge. No literal Army result establishes the indexed lieutenant.",
        "Request the signed surname, expanded middle name and commission or first posting before attaching the directory occupation.",("irvington","hq")),
    22: Case("Elizabeth Mueller",(2,0,0),"ambiguous",IDENTITY,
        "Two Army name-band entries exist, but the index gives neither an initial nor a grade/reference. The band does not select a namesake or branch.",
        "Pull at 230/86/37/02, not /03. Confirm full or alternate name, hiring status and earlier work before choosing any candidate."),
    23: Case("Erna L Mueller",(0,0,0),"unresolved",ARCHIVE,
        "The index gives initial L but no grade. Mueller, Müller and Erna-initial variants did not supply a wartime identity anchor and dated earlier work.",
        "Obtain the signed full name, any alternate surname, and the date and type of first appointment."),
    24: Case("Gustave A Mueller",(1,0,2),"ambiguous",IDENTITY,
        "One literal Army name agrees on A; the seven-digit comparison-only lookup does not hit the captain's shortened printed reference. The same-name card cannot establish an earlier employer or unit.",
        "Compare commissioned orders, surname and middle-name spelling and any earlier enlisted file. Do not infer branch or employment from grade alone.",("hq",)),
    26: Case("Walter J Mueller",(6,4,34),"ambiguous",IDENTITY,
        "Six literal Army entries agree on J and four omit an initial. None agrees on the eligible exact field. A similar name or approximate grade does not select the indexed private.",
        "Verify the signed Army reference and full name and ask for a date and unit before checking a namesake's employment.",("hq",)),
    27: Case("William A Mueller",(6,6,66),"ambiguous",IDENTITY,
        "Six literal Army names agree on A and six omit a middle initial. No grade or eligible field identifies the index record among those names.",
        "Request a dated first appointment, expanded middle name and civilian or service status. Preserve neighboring William entries individually."),
    28: Case("William L Mueller",(10,6,62),"ambiguous",IDENTITY,
        "Ten literal Army names agree on L and six omit a middle initial. The shortened field has no comparison-only hit. The neighbor with M is not a substitute.",
        "Check the original reference type, signed name and chronology; obtain two independent identifiers before assigning a biography.",("hq",)),
    29: Case("William M Mueller",(3,6,69),"ambiguous",IDENTITY,
        "Three full given/surname candidates have the correct middle initial and six omit one. A captain's burial-register lead is not linked by the original protected field or an OSS posting.",
        "Confirm full middle name, branch, commission and first posting; compare the commander or rank register only after that bridge.",("hq",)),
}

# Name-band counts, date/occupation codes, page from the official manual,
# layout and conservative label, which may be a group rather than a job.
ARMY = {
    13: ("Frank F Mucciolo",(1,0,1),"191042","072",171,"enlistment","Retail manager","unknown",
         "Find the named retailer and dates, and do not infer ownership.",()),
    14: ("Gordon M Muchow",(1,0,1),"121242","007",170,"enlisted_reserve_corps","Chemist, assayer or metallurgist","unknown",
         "Identify exact wartime discipline and named earlier institution. Do not backdate the 1953 Monsanto appointment.",("acs",)),
    16: ("Nick Mudrick",(2,0,0),"280641","736",174,"enlistment","Chauffeur or bus, taxi, truck or tractor driver","unknown",
         "Find the actual driving job and named employer; do not attach the other same-name Army card or the separate Rudolph Mudrick row.",()),
    20: ("Arnold W Mueller",(1,0,12),"101242","338",172,"enlistment","Nursery operator or flower grower","unknown",
         "Identify the actual work and business or employer. Do not equate the group with self-employment or the unrelated postwar technical lead.",()),
    21: ("Charles K Mueller",(1,3,58),"060242","106",171,"enlistment","Financial-institution clerk, not elsewhere classified","unknown",
         "Find the actual employer and job dates; the group does not distinguish a bank from another financial institution.",()),
    25: ("Johanna B Mueller",(1,0,0),"250243","032",171,"enlistment","Teacher or instructor, not elsewhere classified","unknown",
         "Obtain the named school or employer, teaching role and first assignment; the prefixed match does not alone date a transfer into OSS.",()),
    30: ("John P Muench",(1,0,3),"180144","992",304,"enlistment","Student","student",
         "Find the school, dates and first posting. A student code is not evidence of employment.",()),
}
PREFIXED = 25
SHORT = {12,24,28}
NUMERIC_NO_HIT = {26}


def validate_baseline(db, archive):
    flagged={r["source_row_number"] for r in audit_dispositions(db,limit=500,single_attempt=True)["people"]
             if (r["source_page"],r["box_number"])==(PAGE,BOX)}
    if flagged!=CASES.keys()|ARMY.keys():
        raise ValueError("Recheck the Box 544 selection.")
    exact=ARMY.keys()-{PREFIXED}
    fields={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in flagged}
    if fields.keys()!=exact|SHORT|NUMERIC_NO_HIT:
        raise ValueError("Recheck the eligible numerical fields.")
    for r,f in fields.items():
        basis="seven_digit_zero_padded_lead" if r in SHORT else "exact_eight_digit"
        expected=[("name_agrees",*ARMY[r][2:4],ARMY[r][5])] if r in exact else []
        actual=[(h["name_alignment"],h["army_entry_date_code"],h["civilian_occupation_code"],h["private_card_context"]["layout"])
                for h in f["matches"]]
        if f["comparison_basis"]!=basis or f["shared_identifier"] or actual!=expected:
            raise ValueError(f"Recheck the private field comparison at row {r}.")
    db.row_factory=sqlite3.Row
    try:
        ids,n=_eligible_rows(db,source_page=PAGE,row_start=PREFIXED,row_end=PREFIXED,include_waac_prefix=True)
    finally:
        db.row_factory=None
    hits,total,sha,_=_verified_scan(archive,ids,ARMY_BULK_SHA256)
    hit,=hits
    if (n,total,sha,hit.alignment,hit.comparison_basis,hit.shared_identifier,hit.army_name,
        hit.entry_date_code,hit.occupation_code,hit.card_layout)!=(
        1,ARMY_BULK_RECORDS,ARMY_BULK_SHA256,"name_agrees",PRINTED_BASIS,False,"MUELLER JOHANNA B","250243","032","enlistment"):
        raise ValueError("Recheck the printed letter-prefixed comparison.")
    names=[r for r in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial
            FROM source_records WHERE source_page=? AND box_number=?""",(PAGE,BOX)) if r[0] in flagged]
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as f:
        counts,n,sha=count_candidate_prefixes(names,f)
    if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256):
        raise ValueError("Unverified literal Army input.")
    for r,c in counts.items():
        expect=CASES[r].counts if r in CASES else ARMY[r][1]
        if (c["middle_agrees"]+c["middle_not_required"],c["middle_absent"],c["middle_differs"])!=expect:
            raise ValueError(f"Recheck literal Army band at row {r}.")
    for row,loc in db.execute("SELECT source_row_number,archive_location FROM source_records WHERE source_page=? AND box_number=?",(PAGE,BOX)):
        if row in flagged and loc!=("230/86/37/02" if row==22 else "230/86/37/03"):
            raise ValueError(f"Recheck the printed archive location at row {row}.")


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("The review ended before it began.")
    validate_baseline(db,archive)
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,PAGE,9,BOX),locator="Printed p. 333, Box 544; selected name and rank cells"),
        dict(army,key=P+"army",locator="Pinned 9,200,232-record extract; nonshared exact numeric, printed prefix and literal names"),
        dict(tech,key=P+"tech",locator="Images 44–46; regular and Enlisted Reserve Corps card layouts"),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",
               None,"COI created July 1941; OSS became its principal successor June 13, 1942",A),
        source(P+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives and Records Administration",None,"Box 100; use verified branch and grade in the relevant surname range; not an inspected individual card",A),
        source(P+"acs",ACS,"People","Chemical & Engineering News",
               "American Chemical Society","1953","Volume 31, issue 38; Monsanto appointment notice for Gordon M. Muchow; postwar only",C),
        source(P+"irvington",IRVINGTON,"Irvington Directory (1934)",None,"Digitized New Jersey city directories","1934",
               "Printed p. 757; Charles Muecke, no middle initial or OSS bridge; candidate only",C),
    ]
    for img in sorted({a[4] for a in ARMY.values()}):
        docs.append(dict(codes,key=P+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"Physical PDF image {img}; verified civilian group"))
    cases={
        r:(c.name,BOX,OLD,1 if r<=23 else 2,c.identity,c.status,None,
           c.assessment,f"Box {BOX}: {c.follow}",("army",*c.refs),[])
        for r,c in CASES.items()
    }
    for r,(name,_,entry,_,img,layout,label,kind,todo,extra) in ARMY.items():
        day=historical_entry_date(entry)
        service="Army Enlisted Reserve Corps" if layout=="enlisted_reserve_corps" else "Army"
        how="printed letter-prefixed" if r==PREFIXED else "eight-digit"
        note=(f"The indexed name and nonshared {how} reference agree with the {day} {service} card. "
              "The civilian field gives a category only; it names no employer or school.")
        if r==16:
            note+=" A different Army record of the same name was not joined to this profile."
        if r==14:
            note+=" The 1953 trade notice cannot establish a wartime workplace."
        if day<"1941-07-11":
            timing="The card predates COI and OSS. The date is when the category was recorded, not the dates of employment."
        elif day<"1942-06-13":
            timing="The card predates formal OSS creation but not COI. The employer and personal service chronology are unknown."
        else:
            timing="The card records the category on that date; it does not establish the actual employment or school dates relative to first OSS service."
        role=result(None,None,f"{label} (Army civilian category)",kind,"medium",A,f"Recorded on {day}",
                    "documented_prewar" if day<"1942-06-13" else "temporal_relation_uncertain",
                    f"{name}'s matched {service} card records the civilian category {label.lower()} on {day}.",
                    timing,("army",f"code-{img}"),("tech","timeline",*extra))
        cases[r]=(name,BOX,OLD,1 if r<=23 else 2,"high_confidence",OCCUPATION,None,note,
                  f"Box {BOX}: {todo}",("army","tech",f"code-{img}",*extra),[role])
    out=assemble(db,started,completed,docs,[],cases,page=PAGE,prefix=P,reviewer="Before OSS: Box 544 documentary and card review")
    for d in out["sources"]:
        d["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        counts=CASES[r].counts if r in CASES else ARMY[r][1]
        a.update(query_text=f"{cases[r][0]}: printed row, literal name band, eligible private references and targeted wartime employer and identity checks.",
                 query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Literal Army name band: {sum(counts)} records, not identified people.",
                 rejection_reasons=cases[r][7])
    return out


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
