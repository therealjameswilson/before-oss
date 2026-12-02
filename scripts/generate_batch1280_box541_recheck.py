"""Review 19 Box 541 dispositions with separate identity and temporal checks."""
import argparse
from collections import defaultdict
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import re
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, PRINTED_BASIS,
    _card_context, _eligible_rows, _verified_scan, historical_entry_date,
)
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, HQ, IDENTITY, OCCUPATION, TEMPORAL, Case, existing_org

DATE = "2026-12-01"
BOX = 541
OUT = ROOT / f"research/evidence-box541-recheck_batch-1280_{DATE}.json"
NEGATIVE = "no_reliable_result_after_protocol"
ARMY_ID = "28a26f92-78af-5a1a-9c09-a843eb5975b4"
OCS_ID = "f65c1423-2504-5c02-aa98-8ea079fa7711"
OCS = "https://artilleryocshistory.org/uploads/1/4/5/9/145902858/ocs_class_rosters_1940s__updated_7-21-2025_.pdf"
OCS_CONTEXT = "https://artilleryocshistory.org/fa-ocs-in-world-war-ii.html"
RITCHIE = "https://www.theritchieboys.com/complete-roster/m-o-surnames"

CASES = {
    (331,28): Case("Cornelia N Mose",(0,0,0),"unresolved",ARCHIVE,
        "The printed Caf-9 is a grade, not an employer. Exact-name and surname-variant leads did not connect this person to dated earlier work. Do not link the adjacent entry by surname.",
        "Request signed full name, alternate surname if recorded, and the civilian appointment or predecessor employer."),
    (331,29): Case("Eric O Mose",(0,0,0),"unresolved",ARCHIVE,
        "The printed Caf-12 and middle initial O are clear. No literal Army-name entry or independently identified earlier institution was found in the checked sources.",
        "Read the civilian application for signed name, predecessor department or employer, and dates. Keep this entry separate from Cornelia N. Mose."),
    (331,31): Case("Margaret V Moseley",(0,0,1),"unresolved",ARCHIVE,
        "The printed Caf-5 and V distinguish this row from a differently initialed Army entry. No date-and-identity bridge makes an exact-name lead usable for employment.",
        "Request the signed middle name and any earlier agency or employer in the federal personnel forms."),
    (331,32): Case("Rea B Moseley",(1,0,0),"ambiguous",IDENTITY,
        "The name agrees with an April 1942 Army entry, but the eligible private fields disagree by one character. This is a discrepancy, not a correction or a confirmed identity.",
        "Compare the signed reference on the Box 541 original with the HQ Army enlisted card and April 1942 entry; record earlier work only after reconciliation.",("hq",)),
    (331,33): Case("Herbert G Moselle",(1,0,0),"ambiguous",IDENTITY,
        "A January 1942 Army card agrees on the distinctive name and initial, but the comparison-only padded officer field has no hit. The printed Capt does not supply a commission history.",
        "Trace the signed officer appointment and identify any earlier enlisted-to-commissioned bridge before attaching that candidate's occupation.",("hq",)),
    (331,35): Case("Henry B Moses",(1,8,17),"ambiguous",IDENTITY,
        "One literal Army-name record agrees on B and eight omit a middle initial; neither is proof of the identity of the indexed Caf-2 employee.",
        "Establish signed middle name, prior work and induction or civil-service history before evaluating the namesakes."),
    (331,36): Case("James R Moses",(6,17,43),"ambiguous",IDENTITY,
        "Six Army records agree on the initial R; the comparison-only padded officer field has no hit. Do not transfer an earlier role to this lieutenant from an unbridged namesake.",
        "Compare the signed full middle name and branch with the appropriate officer card, then look for the prior posting or employer.",("hq",)),
    (331,37): Case("McClora Moses",(1,0,0),"ambiguous",IDENTITY,
        "The unusual literal name appears on a May 1942 Army entry and in a later Quantico burial transcription. Neither connects the protected Army entry to the index row, which leaves grade blank and says 'also AS'.",
        "Read both name/filing references, verify whether the OSS record belongs to the Army candidate and examine signed prior work.",("quantico","hq")),
    (331,38): Case("Mabelle W Mosher",(0,0,0),"unresolved",ARCHIVE,
        "The source spells Mabelle with double l and prints Caf-4. Mabel and similar surnames are discovery aliases only; no eligible earlier job has an independent bridge.",
        "Find the signed variant, civilian appointment and prior employer or work status. Do not substitute Mabel in this printed row."),
    (331,45): Case("Ann C Mosleh",(0,0,0),"unresolved",ARCHIVE,
        "The Caf-2 row reads Mosleh, not Mosley. Ann, Anne and surname variants did not establish a signed wartime link or dated earlier employment.",
        "Ask for the signed surname, civil-service appointment and previous employer. Do not use the Mosley row as a substitute."),
    (331,46): Case("Rosa Mosler",(0,0,0),"unresolved",ARCHIVE,
        "The printed row gives Rosa and no grade. Similar spellings and later biographical leads do not connect dated earlier work to this indexed person.",
        "Identify signed given name and variants, wartime program or status, and previous affiliation from the original. Do not infer a relationship to Rudolf."),
    (332,2): Case("Wilson H Mosley",(0,1,0),"ambiguous",IDENTITY,
        "The exact eight-digit comparison yields no hit. The one literal-name Army entry lacks the printed middle initial H. Moseley is not a correction to Mosley.",
        "Identify the signed middle name, branch or civilian grade and earliest posting before attaching an unmatched Army record.",("hq",)),
    (332,4): Case("George W Moss",(12,4,38),"ambiguous",IDENTITY,
        "Twelve literal Army entries agree on W and four omit a middle initial. No independent evidence joins one to the indexed lieutenant. The adjacent George H. Moss is a different entry.",
        "Obtain the signed middle name and branch/commission chronology to separate the lieutenant from other George Moss namesakes.",("hq",)),
}

# Name-band counts, entry date code, occupation code, codebook PDF image, label.
EXACT = {
    (331,39): ("Robert K Mosher",(1,1,36),"130843","016",170,"Civil engineer","unknown","enlistment"),
    (331,42): ("Jerome Moskol",(1,0,0),"300141","175",171,"Salesperson","unknown","enlistment"),
    (331,43): ("Theodore Moskowitz",(4,0,0),"021043","022",171,"Lawyer or judge","unknown","enlistment"),
    (331,44): ("Mary Moskwa",(1,0,0),"150543","878",174,"Machine-shop or related work, not elsewhere classified","unknown","enlistment"),
    (332,3): ("George H Moss",(7,4,43),"071242","992",304,"Student","student","enlisted_reserve_corps"),
}
RUDOLF = (332,1)
ALTERNATE = {
    b"MOSELEY REA B": ((331,32),"210442","185",True),
    b"MOSELLE HERBERT G": ((331,33),"120142","001",False),
    b"MOSES MCCLORA": ((331,37),"070542","932",False),
    b"MOSLER RUDOLF L": (RUDOLF,"220242","097",False),
    b"MOSLEY WILSON": ((332,2),"150844","788",False),
}


def validate_baseline(db, archive):
    flagged={(r["source_page"],r["source_row_number"]) for r in
             audit_dispositions(db,limit=500,single_attempt=True)["people"] if r["box_number"]==BOX}
    if flagged!=CASES.keys()|EXACT.keys()|{RUDOLF}:
        raise ValueError("Review the Box 541 single-log cohort again.")
    protected=dict(((p,r),v or "") for p,r,v in db.execute(
        "SELECT source_page,source_row_number,serial_number_normalized FROM source_records WHERE box_number=?",(BOX,)))
    exact_numeric=EXACT.keys()-{(331,44)}
    empty_numeric={(331,32),(331,33),(331,36),RUDOLF,(332,2)}
    fields={(r["page"],r["row"]):r for r in compare(db,archive,331,332,True,True)["rows"]
            if (r["page"],r["row"]) in flagged}
    if fields.keys()!=exact_numeric|empty_numeric:
        raise ValueError("Review eligible numeric comparisons again.")
    for k,f in fields.items():
        expected_basis="seven_digit_zero_padded_lead" if k in {(331,33),(331,36),RUDOLF} else "exact_eight_digit"
        if f["shared_identifier"] or f["comparison_basis"]!=expected_basis:
            raise ValueError(f"Unexpected comparison basis at {k}.")
        hits=[(h["name_alignment"],h["army_entry_date_code"],h["civilian_occupation_code"],h["private_card_context"]["layout"])
              for h in f["matches"]]
        expected=[("name_agrees",EXACT[k][2],EXACT[k][3],EXACT[k][7])] if k in exact_numeric else []
        if hits!=expected:
            raise ValueError(f"Review original match at {k}.")
    db.row_factory=sqlite3.Row
    try:
        prefixed,count=_eligible_rows(db,source_page=331,row_start=44,row_end=44,include_waac_prefix=True)
    finally:
        db.row_factory=None
    hits,n,sha,_=_verified_scan(archive,prefixed,ARMY_BULK_SHA256)
    hit,=hits
    if (n,sha,count,hit.comparison_basis,hit.shared_identifier,hit.army_name,hit.alignment,
        hit.entry_date_code,hit.occupation_code,hit.card_layout)!=(
        ARMY_BULK_RECORDS,ARMY_BULK_SHA256,1,PRINTED_BASIS,False,"MOSKWA MARY","name_agrees","150543","878","enlistment"):
        raise ValueError("Review the lone printed-prefix match again.")
    rows=[((p,r),s,f,m) for p,r,s,f,m in db.execute("""
        SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial
        FROM source_records WHERE box_number=?""",(BOX,)) if (p,r) in flagged]
    alternatives=defaultdict(list)
    prefixes={k.split()[0] for k in ALTERNATE}
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as data:
        def payload():
            for record in data:
                if record[8:13] in {b"MOSEL",b"MOSES",b"MOSLE"}:
                    tokens=re.findall(rb"[A-Z0-9]+",record[8:32])
                    name=b" ".join(tokens[:3])
                    if tokens and tokens[0] in prefixes and name in ALTERNATE:
                        k=ALTERNATE[name][0]
                        ref=record[:8].decode("ascii")
                        one=(len(ref)==len(protected[k]) and sum(a!=b for a,b in zip(ref,protected[k]))==1)
                        alternatives[k].append((record[41:47].decode("ascii"),_card_context(record)[-1],one))
                yield record
        counts,n,sha=count_candidate_prefixes(rows,payload())
    if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256):
        raise ValueError("Army payload fingerprint failed.")
    for k in flagged:
        expected=CASES[k].counts if k in CASES else EXACT[k][1] if k in EXACT else (1,0,0)
        c=counts[k]
        if (c["middle_agrees"]+c["middle_not_required"],c["middle_absent"],c["middle_differs"])!=expected:
            raise ValueError(f"Review the literal candidate band at {k}.")
    for k,day,code,one in ALTERNATE.values():
        if alternatives[k]!=[(day,code,one)]:
            raise ValueError(f"Review the named candidate at {k}.")
    mosher=db.execute("""SELECT archive_location FROM source_records
        WHERE source_page=331 AND source_row_number=39 AND box_number=?""",(BOX,)).fetchone()
    if mosher!=("230/86/37/02",):
        raise ValueError("Review Mosher's original pull location.")


def page_bundle(db,page,started,completed):
    p=f"b1280-p{page}-"
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,p,page,28 if page==331 else 1,BOX),
             locator=f"Printed p. {page}; selected Box 541 name and rank cells"),
        dict(army,key=p+"army",locator="Pinned full extract; nonshared protected fields and literal name-card recheck"),
        dict(tech,key=p+"tech",locator="Images 44–46; civilian occupations, dates and regular versus reserve layouts"),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",
               None,"COI, July 1941; formal establishment of OSS, June 1942",A),
        source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives and Records Administration",None,"Box 100; Army enlisted roll 9, Army officers roll 19, naval officers roll 23; range pointers only",A),
    ]
    for image in sorted({v[4] for k,v in EXACT.items() if k[0]==page}|({171} if page==332 else set())):
        docs.append(dict(codes,key=p+f"code-{image}",stable_url=codes["stable_url"]+f"#page={image}",
                         locator=f"Physical PDF image {image}; applicable occupational group visually checked"))
    cases={r:(c.name,BOX,NEGATIVE,1,c.identity,c.status,None,c.assessment,f"Box {BOX}: {c.follow}",("army",*c.refs),[])
           for (pg,r),c in CASES.items() if pg==page}
    for (pg,r),(name,_,entry,_,image,label,kind,layout) in EXACT.items():
        if pg!=page:
            continue
        day=historical_entry_date(entry)
        service="Army Enlisted Reserve Corps" if layout=="enlisted_reserve_corps" else "Army"
        comparison="printed prefixed" if r==44 and pg==331 else "eight-digit"
        extra={(331,42):" The Army entry adds middle initial J; the original gives none.",
               (332,3):" The Army entry adds Jr.; the indexed row has no suffix and has the note 'also AS'."}.get((pg,r),"")
        evidence=(f"The nonshared {comparison} reference and name agree with the {day} {service} entry."
                  f"{extra} The civilian field gives a category only, with no named employer or school.")
        before_coi=day<"1941-07-11"
        phase="documented_prewar" if before_coi else "temporal_relation_uncertain"
        timing=("The recording predates both COI and OSS but does not name an employer or date the job."
                if before_coi else "This dates the recording of a category, not a job, school enrollment or the first OSS posting.")
        claim=result(None,None,f"{label} (Army civilian category)",kind,"medium",A,
                     f"Recorded on {day}",phase,
                     f"{name}'s matched {service} entry records the civilian category {label.lower()} on {day}.",
                     timing,("army",f"code-{image}"),("tech","timeline"))
        route={
            (331,39):" at 230/86/37/02: find the named engineering employer and first OSS posting.",
            (331,42):": find the business or product and the dated transition into military or OSS service.",
            (331,43):": verify the exact occupation and institution; the code cannot distinguish lawyer from judge.",
            (331,44):": find the exact machine-shop duties, employer and first posting. Do not infer a specific machinist job or OSS transfer.",
            (332,3):": obtain the school name, dates, suffix and first assignment without dropping the alternate-filing lead.",
        }[pg,r]
        cases[r]=(name,BOX,NEGATIVE,1,"high_confidence",OCCUPATION,None,evidence,
                  f"Box {BOX}"+route,("army","tech",f"code-{image}"),[claim])
    orgs=[]
    if page==331:
        docs.append(source(p+"quantico","https://www.interment.net/data/us/va/princew/quantnat/quantico_mobmus.htm",
                           "Quantico National Cemetery burial transcription, Mob–Mus",None,"Interment.net",None,
                           "McClora Moses entry; corroboration of a possible Army candidate only",C))
    else:
        docs.extend([
            source(p+"ocs",OCS+"#page=47","Field Artillery Officer Candidate School: 1940s class rosters",
                   "Artillery OCS Heritage Society","Artillery OCS Heritage Society","2025-07-21",
                   "Class 35-42 header and alphabetical roster, PDF pp. 45–47; Rudolf L Mosler and class dates",B),
            source(p+"fort-sill",OCS_CONTEXT,"FA OCS in World War II","Artillery OCS Heritage Society",
                   "Artillery OCS Heritage Society",None,"Wartime school at Fort Sill, Oklahoma",B),
            source(p+"ritchie",RITCHIE,"Complete Roster: M–O Surnames",None,"The Ritchie Boys",None,
                   "Mosler, Rudolf L.; corroborative trainee roster, no exact date or phase established","D_correlative_or_secondary"),
        ])
        orgs=[existing_org(db,p+"army-org",ARMY_ID),existing_org(db,p+"ocs-org",OCS_ID)]
        match=("The rare full initialized name and lieutenant rank fit the Fort Sill graduate and Camp Ritchie trainee rosters. "
               "The February 1942 enlisted-entry name also agrees, but it has no exact officer-reference bridge. "
               "Earlier Army entry is qualified and there is no verified OSS transfer date.")
        roles=[
            result("army-org","United States Army","Army enlistment (same-name entry)","military_assignment","medium",A,
                   "Enlistment card dated February 22, 1942","documented_prewar",
                   "A U.S. Army entry dated February 22, 1942 records the uncommon name Rudolf L. Mosler.",
                   "Before formal establishment of OSS but after COI began. The enlisted-to-officer documentation is missing; the entry is not a verified direct predecessor.",
                   ("army",),("tech","ocs","ritchie","timeline"),start="1942-02-22"),
            result(None,None,"Manager or official, not elsewhere classified (Army civilian category)","unknown","medium",A,
                   "Recorded February 22, 1942","documented_prewar",
                   "The February 1942 Army entry for Rudolf L. Mosler gives a broad civilian managerial or official category.",
                   "No named organization, tenure or specific title; same-name Army entry is not a verified officer-reference match.",
                   ("army","code-171"),("tech","ocs","timeline")),
            result("ocs-org","Field Artillery Officer Candidate School","Officer candidate, class 35-42","military_assignment","medium",B,
                   "Class dates July 30 to October 22, 1942","temporal_relation_uncertain",
                   "The Fort Sill class 35-42 roster lists Rudolf L. Mosler in its July–October 1942 officer candidate course.",
                   "The dates describe the roster's course, not the date he began OSS duty or an immediate posting; the course began after OSS was founded.",
                   ("ocs","fort-sill"),("ritchie","timeline"),start="1942-07-30",end="1942-10-22",location=("Fort Sill","Oklahoma","United States")),
        ]
        cases[1]=("Rudolf L Mosler",BOX,NEGATIVE,1,"high_confidence",TEMPORAL,None,match,
                  "Box 541: obtain the enlisted-to-officer bridge and order the original Camp Ritchie and OSS orders; look for the named civilian employer.",
                  ("army","hq","ocs","ritchie"),roles)
    out=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer="Before OSS: Box 541 documentary recheck")
    for doc in out["sources"]:
        doc["access_date"]=DATE
    for attempt in out["research_attempts"]:
        r=int(attempt["key"].rsplit("-",1)[1])
        k=page,r
        band=CASES[k].counts if k in CASES else EXACT[k][1] if k in EXACT else (1,0,0)
        attempt.update(query_text=f"{cases[r][0]}: rendered index, Army literal band, eligible references and targeted identity, occupation and chronology checks.",
                       query_variant_type="single_log_disposition_manual_revisit",
                       research_notes=f"Literal Army name band: {sum(band)} records, not identified people.",
                       rejection_reasons=cases[r][7])
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end precedes start.")
    validate_baseline(db,archive)
    left,right=(page_bundle(db,p,started,completed) for p in (331,332))
    left["bundle_version"]="b1280-box541-v1"
    for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        left[k].extend(right[k])
    return left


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
