"""Review the seventeen Box 540 one-log dispositions without inferring employers."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import re
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, _card_context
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

DATE = "2026-12-01"  # New York local research date.
PAGE = 331
BOX = 540
P = "b1279-box540-"
OUT = ROOT / f"research/evidence-box540-recheck_batch-1279_{DATE}.json"
NEGATIVE = "no_reliable_result_after_protocol"

# The card records period civilian categories, not exact duties, named
# employers or unspecified school attendance. Dates are entry dates.
ARMY = {
    1: ("Thomas T Morrison",(1,4,73),"190843","1943-08-19","678",174,"enlistment",
        "Machine-shop or related work, not elsewhere classified","unknown",
        "Find the signed work history or named machine-shop employer and first OSS appointment; do not turn this broad category into machinist."),
    3: ("Edward F Morrissey",(6,0,16),"170543","1943-05-17","480",174,"enlistment",
        "Tinsmith, coppersmith, or sheet-metal worker","unknown",
        "Request signed trade and named employer. The code does not distinguish any one of the three occupations."),
    4: ("Robert H Morrissey",(1,0,19),"170842","1942-08-17","992",304,"enlisted_reserve_corps",
        "Student","student",
        "Request school and attendance dates. Do not use the Oregon wartime student list for a differently initialed John F. Morrissey."),
    6: ("John E Morrone",(2,0,3),"120542","1942-05-12","999",177,"enlistment",
        None,None,
        "The Army category is miscellaneous, not elsewhere classified. Request earlier work and the first OSS posting; do not treat the catch-all as unemployment or a specific job."),
    8: ("Charlie B Morrow",(1,1,7),"270144","1944-01-27","064",171,"enlistment",
        "Surveyor","unknown",
        "Request the named surveying employer, dates and military assignment. Separate Charlie B. from other Charles or Charlie Morrow files."),
    9: ("Lloyd J Morrow",(2,0,6),"260843","1943-08-26","415",173,"enlistment",
        "Textile weaver","unknown",
        "Find the mill or other employer in signed hiring records; do not assign any leading regional textile firm from the occupation code."),
    11: ("Charles E Morse",(10,1,45),"080642","1942-06-08","105",171,"enlisted_reserve_corps",
         "General office clerk","unknown",
         "Locate the signed employer and earliest service chronology. The Army record is before OSS's creation, but COI already existed and assignment or employment dates are unverified."),
    12: ("George P Morse",(1,5,40),"290345","1945-03-29","094",171,"enlistment",
         "Public official, not elsewhere classified","unknown",
         "Request the named public office and dates; the 1949 CIA appointment-book reference does not identify the 1945 civilian role."),
    19: ("Arlo G Morton",(1,0,1),"160743","1943-07-16","583",178,"enlistment",
         "Repairer or mechanic, not elsewhere classified","unknown",
         "Request the employer and actual trade. Do not infer work on motor vehicles or aircraft from the general repair category."),
    26: ("George Moschinsky",(1,0,0),"171041","1941-10-17","736",174,"enlistment",
         "Chauffeur or bus, taxi, truck, or tractor driver","unknown",
         "Request the actual driving role, named firm and first OSS assignment. Do not assign the unbridged postwar artist's biography."),
}

CASES = {
    2: Case("William D Morrison",(16,12,230),"ambiguous",IDENTITY,
        "Sixteen literal Army names agree on D, and the six-character officer field was not padded. The enlistment dataset and public Major namesakes do not identify this commissioned officer.",
        "Request the commissioned register entry, full middle name and first posting. Use the HQ officer card range only after establishing branch.",("hq",)),
    5: Case("Billie J Morrone",(0,0,0),"unresolved",ARCHIVE,
        "The original reads Billie J and Caf-9. Same-surname and Bill/Billy variants did not establish a wartime identity. Caf-9 does not name a preceding civilian office.",
        "Request the original federal personnel forms, signed forename and earliest recorded department and work."),
    15: Case("Roberta H Morse",(0,0,0),"unresolved",ARCHIVE,
        "The exact name, middle initial and alternate-role searches did not tie contemporary or later namesakes to the index. A crossword credit does not establish earlier employment.",
        "Establish signed full name, alternate surname if any, dated work and status in the agency."),
    17: Case("Derek G Mortlock",(1,0,0),"ambiguous",IDENTITY,
        "The 1940 Oranges directory gives the exact distinctive name without an occupation. A 1941 same-name Army record has no exact printed-reference bridge; the comparison-only leading-zero field returned no match. The British D. G. Mortlock is Douglas Gerald, not Derek.",
        "Compare the American Army candidate's birth cohort, enlistment and any commission with both Box 540 and HQ roll 19 if Army. Do not borrow the British officer's assignments.",("oranges","gazette","hq")),
    18: Case("Guy Mortner",(0,0,0),"unresolved",ARCHIVE,
        "The literal printed surname is Mortner and rank is Capt. Searches for Mortimer and Mortnier are variant leads only and did not establish the indexed identity.",
        "Request signed name, nationality and branch. If the jacket supports U.S. Army, look in HQ officer roll 19; a rank abbreviation does not identify the nation.",("hq",)),
    20: Case("Dorothy V Morton",(0,0,2),"unresolved",ARCHIVE,
        "The original gives V and Caf-2. Both literal Army name matches have a different initial, and none of the civilian exact-name leads establishes a wartime predecessor.",
        "Request the jacket at location 230/86/37/02, not /03. Compare signed name, department and earlier position."),
    24: Case("Chalen Mory",(0,0,0),"unresolved",ARCHIVE,
        "The original shows Chalen in the given-name column and Mory as surname. Morey and Charles are search variants only, with no verified posting or occupation.",
        "Read the original form for signed spelling, forename, branch or civilian grade and prior employer. Do not normalize a variant by guess."),
}


def validate_baseline(db,archive):
    rows={x["source_row_number"] for x in audit_dispositions(db,limit=500,single_attempt=True)["people"]
          if (x["source_page"],x["box_number"])==(PAGE,BOX)}
    if rows!=CASES.keys()|ARMY.keys():
        raise ValueError("The one-log Box 540 selection changed.")
    hits={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in rows}
    if hits.keys()!=ARMY.keys()|{17}:
        raise ValueError("Eligible private-field selection changed.")
    for r,f in hits.items():
        if f["shared_identifier"]:
            raise ValueError(f"Check shared reference on row {r}.")
        if r==17:
            if f["comparison_basis"]!="seven_digit_zero_padded_lead" or f["matches"]:
                raise ValueError("Recheck the comparison-only Mortlock field.")
        else:
            hit,=f["matches"]
            card=ARMY[r]
            if (f["comparison_basis"],hit["name_alignment"],hit["army_entry_date_code"],
                hit["civilian_occupation_code"],hit["private_card_context"]["layout"])!=(
                    "exact_eight_digit","name_agrees",card[2],card[4],card[6]):
                raise ValueError(f"Recheck exact card for row {r}.")
    names=[r for r in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial
                      FROM source_records WHERE source_page=? AND box_number=?""",(PAGE,BOX)) if r[0] in rows]
    derek=[]
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as f:
        def payload():
            for line in f:
                field=line[8:32].lstrip()
                if field.startswith(b"MORTLOCK") and re.findall(rb"[A-Z0-9]+",field)[:3]==[b"MORTLOCK",b"DEREK",b"G"]:
                    derek.append((line[41:47].decode("ascii"),_card_context(line)[0]))
                yield line
        counts,n,fingerprint=count_candidate_prefixes(names,payload())
    if (n,fingerprint)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or derek!=[("030541","enlistment")]:
        raise ValueError("Army payload or Mortlock candidate changed.")
    for r,c in counts.items():
        if (c["middle_agrees"]+c["middle_not_required"],c["middle_absent"],c["middle_differs"])!=(
            CASES[r].counts if r in CASES else ARMY[r][1]
        ):
            raise ValueError(f"Recheck the literal name band for row {r}.")


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End time precedes review start.")
    validate_baseline(db,archive)
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,PAGE,1,BOX),locator="Printed p. 331, Box 540 selected names and ranks visually checked; Dorothy V. Morton separately located at /02"),
        dict(army,key=P+"army",locator="Pinned 9,200,232-record comparison, nonshared exact fields and one comparison-only leading-zero lead"),
        dict(tech,key=P+"tech",locator="PDF images 44–46, Army and Enlisted Reserve Corps layout and civilian coding fields"),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",None,
               "June 13, 1942 formal creation of OSS; COI preceded it",A),
        source(P+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives and Records Administration",None,"Box 100, Army officer roll 19; surname range, not an individual card",A),
        source(P+"oranges","https://www.digifind-it.com/maplewood/data/city-directories/1940/1940_p8.pdf#page=46",
               "Oranges Directory, 1940","Price & Lee Co.","Price & Lee Co.; Maplewood directory collection","1940",
               "Physical PDF image 46, Derek G. Mortlock, no occupation recorded",C),
        source(P+"gazette","https://www.thegazette.co.uk/London/issue/37867/supplement/547/data.pdf#page=1",
               "Supplement to The London Gazette, January 31, 1947",None,"The London Gazette","1947-01-31",
               "Printed p. 547, Douglas Gerald Mortlock, not Derek; no service field reproduced",A),
        source(P+"uoregon","https://scholarsbank.uoregon.edu/server/api/core/bitstreams/c34eae0d-af46-40c6-92f9-a1ab69e7f0ee/content#page=25",
               "Students in Army Programs, 1943–44",None,"University of Oregon Libraries",None,
               "Image 25, John F. Morrissey; not an enrollment record for Robert H.",A),
        source(P+"cia-morse","https://www.cia.gov/readingroom/docs/1949-05-02.pdf#page=41",
               "CIA director appointment records, May–June 1949",None,"CIA Reading Room","1949",
               "May–June 1949 George P. Morse appointments; after OSS and no earlier employer or identity bridge",A),
        source(P+"ukr-moschinsky","https://archive.ukrweekly.com/wp-content/uploads/The_Ukrainian_Weekly_1965-27.pdf#page=3",
               "The Ukrainian Weekly, 1965, no. 27",None,"The Ukrainian Weekly","1965",
               "Image 3, George Moschinsky in a later art feature; no evidence of identity or 1941 employer",C),
    ]
    for image in sorted({v[5] for v in ARMY.values()}):
        docs.append(dict(codes,key=P+f"code-{image}",stable_url=codes["stable_url"]+f"#page={image}",
                         locator=f"Physical PDF image {image}; civilian groups visually checked"))
    cases={r:(c.name,BOX,NEGATIVE,1,c.identity,c.status,None,c.assessment,f"Box {BOX}: {c.follow}",("army",*c.refs),[])
           for r,c in CASES.items()}
    for r,(name,_,_,day,code,image,layout,label,kind,todo) in ARMY.items():
        context={4:("uoregon",),12:("cia-morse",),26:("ukr-moschinsky",)}.get(r,())
        service="Army Enlisted Reserve Corps" if layout=="enlisted_reserve_corps" else "Army"
        docs_used=("army","tech",f"code-{image}","timeline",*context)
        if label is None:
            evidence=f"The {day} {service} entry agrees on exact nonshared printed field and name. Code 9-99 is a catch-all and identifies neither work nor unemployment."
            role=[]
        else:
            before=day<"1942-06-13"
            basis="documented_prewar" if before else "temporal_relation_uncertain"
            evidence=f"The exact nonshared name and reference identify the {day} {service} entry. Its civilian category is {label.lower()}, with no named employer or school."
            timing=("The dated category precedes formal OSS establishment, but does not establish employer, tenure or timing against COI or first OSS work."
                    if before else "The card dates the Army recording of a category. No employment or enrollment dates, first OSS date or prior-assignment sequence are established.")
            role=[result(None,None,f"{label} (Army civilian category)",kind,"medium",A,
                         f"Recorded on {day}",basis,
                         f"{name}'s matched {service} entry records the civilian category {label.lower()} on {day}.",
                         timing,("army",f"code-{image}"),("tech","timeline",*context))]
        cases[r]=(name,BOX,NEGATIVE,1,"high_confidence",OCCUPATION if role else ARCHIVE,None,evidence,
                  f"Box {BOX}: {todo}",docs_used,role)
    out=assemble(db,started,completed,docs,[],cases,page=PAGE,prefix=P,
                 reviewer="Before OSS: Box 540 documentary review")
    for doc in out["sources"]:
        doc["access_date"]=DATE
    for attempt in out["research_attempts"]:
        r=int(attempt["key"].rsplit("-",1)[1])
        name=cases[r][0]
        counts=ARMY[r][1] if r in ARMY else CASES[r].counts
        attempt.update(query_text=f"{name}: rendered index, literal Army band and eligible private fields, exact and variant identity and employment checks.",
                       query_variant_type="single_log_disposition_manual_revisit",
                       research_notes=f"Literal surname/given-name Army band: {sum(counts)} historical records, not identified persons.",
                       rejection_reasons=cases[r][7])
    return out


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    a=cli.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,a.army_zip,a.started,a.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
