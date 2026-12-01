"""Review 22 missing disposition explanations on pages 327 and 335."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_names
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1166_page256_documentary import assemble

DATE = "2026-12-01"
OLD = "no_reliable_result_after_protocol"
ARCHIVAL = "requires_archival_review"
OUT = ROOT / f"research/evidence-rejection-followup_batch-1267_{DATE}.json"
OVERVIEW = "https://www.archives.gov/iwg/declassified-records/rg-226-oss/personnel.html"
FR = "https://www.govinfo.gov/content/pkg/FR-1941-04-26/pdf/FR-1941-04-26.pdf#page=17"
NPS = "https://www.nps.gov/articles/oss-in-action-the-pacific-and-the-far-east.htm"
NAVY = "https://www.ibiblio.org/hyperwar/AMH/USN/Naval_Registers/1943.pdf"
NAVY_RESERVE = "https://www.ibiblio.org/hyperwar/USN/ref/BuPers/USNR-1941.pdf"
HQ = "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-folder-list.pdf"
ROLLS = {(327,15):19, (327,18):19, (335,3):10, (335,4):19,
         (335,9):19, (335,18):23, (335,22):10}

# Values after the prior attempt number are: search name(s), candidate reason,
# specific open archival question, and additional inspected source keys.
CASES = {
    327: {
        4: ("Regina Mooney", "Caf-3", 534, 2, "Regina Mooney / R. Mooney",
            "No plausible source identifies the indexed Regina by both name and wartime office. CAF-3 is a grade, not a job title or an agency.",
            "Find the signed application and first personnel action; record the office and former name before choosing a jurisdiction for directory research.", ("caf",)),
        10: ("Bernice V Moore", None, 534, 2, "Bernice V. Moore / Bernice Moore",
             "The partly matching Army names omit or disagree with V. The unranked index provides no corroborating branch, and later same-name notices do not supply an OSS bridge.",
             "Confirm the full V., capacity of service and signed pre-OSS history before using any geographic namesake.", ()),
        15: ("Douglas S Moore", "Lt", 534, 2, "Douglas S. Moore / D. S. Moore / Douglas Moore",
             "The literal Army candidates omit or disagree on S. The short printed field is outside the enlistment comparison; lieutenant alone is not a posting.",
             "Compare the branch and officer appointment orders to the original short field, then date the first posting and transfer.", ()),
        18: ("Emmett E Moore", "Capt", 534, 2, "Emmett E. Moore / Emmett Moore / Emmet Moore",
             "The NPS account of an OSS Captain Moore names Raymond E., not Emmett E. The literal Army candidates lack the indexed E. or give a different middle field.",
             "Verify the signed given name, officer branch, and predecessor orders; do not copy Raymond Moore's Georgetown or Army chronology.", ("nps",)),
        19: ("Ernestine M Moore", "Caf-5", 534, 2, "Ernestine M. Moore / Ernestine Moore",
             "No inspected contemporary document connects the full name and CAF-5 entry to a named employer. Salary classification cannot establish a secretarial title or a specific pre-OSS posting.",
             "Find the signed application and civilian position title, then seek independent employer evidence in the locality recorded there.", ("caf",)),
        32: ("Justine Moore", "Caf-3", 535, 3, "Justine Moore / J. Moore",
             "No qualifying candidate ties the undifferentiated name to this civilian file; an initial-only name or the CAF-3 grade cannot identify an office or occupation.",
             "Read the signed full name and appointment history; distinguish the hired position from the employee's previous work.", ("caf",)),
        33: ("Margeret A Moore", "Caf-5", 535, 3, "Margeret A. Moore / Margaret A. Moore / Margeret Moore",
             "The original prints Margeret with an e. Search aliases such as Margaret are not established alternate names; the genealogy leads do not link either spelling to the OSS appointment.",
             "Compare the signature, former names, first appointment, and prior employment; do not silently regularize the given name.", ("caf",)),
    },
    335: {
        2: ("Dorothy C Murphy", "Caf-4", 546, 1, "Dorothy C. Murphy / Dorothy Murphy",
            "One literal Army middle field agrees, but the unnumbered CAF-4 filing gives no way to link that record to this person. The grade is not a clerical occupation claim.",
            "Confirm the signed C. and civilian start date before considering any service or directory candidate.", ("caf",)),
        3: ("Edward J Murphy", "T-4", 546, 1, "Edward J. Murphy / Edward Murphy, Technician Fourth Grade",
            "The complete private field returns no hit in the pinned Army file. Middle agreement among numerous names is not a bridge; reject their coded jobs for this filer.",
            "Compare the original field and technician grade against the induction or discharge paperwork, initial unit and dated pre-service occupation.", ()),
        4: ("Gerald R Murphy", "Maj", 546, 1, "Gerald R. Murphy / Gerald Murphy, Major",
            "The short field's leading-zero comparison returns nothing; literal middle-field candidates in the enlistment file do not show that any is the indexed major.",
            "Confirm the commission and branch from the original dossier and use officer transfer or assignment orders to identify the predecessor role.", ()),
        5: ("Ione M Murphy", "Caf-5", 546, 1, "Ione M. Murphy / Ione Murphy",
            "The notes cell visibly ends with “also AS.” It does not identify an alias or another grade. A lookalike Ione in genealogy discovery lacks an appointment or other bridge.",
            "Read the original note, cross-reference or alias on the signed application and determine the first civilian assignment and earlier work.", ("caf",)),
        8: ("John A Murphy", None, 546, 1, "John A. Murphy / J. A. Murphy",
            "More than one literal Army record agrees with A. The unranked, unnumbered filing cannot be combined with any John A. or adjacent John Murphy row on name alone.",
            "Use the signed full A., prior home locality or employer and office to separate this jacket from the nearby Murphy filers.", ()),
        9: ("John J Murphy", "Capt", 546, 1, "John J. Murphy / J. J. Murphy, Captain",
            "The short-field comparison returns nothing. The mass of agreeing middle fields is an enlisted-file name census, not an officer appointment or a unique identity match.",
            "Find the officer appointment and earliest dated assignment. Do not attach the occupation of any same-name enlisted card without an independent bridge.", ()),
        10: ("John D Murphy", None, 547, 1, "John D. Murphy / J. D. Murphy",
             "Multiple Army names agree with D., but the index has no private field, grade or branch to discriminate. The A., J. and R. OSS rows are separate.",
             "Find the signed D., workplace locality and appointment document before comparing employment or military records.", ()),
        11: ("John R Murphy", None, 547, 1, "John R. Murphy / J. R. Murphy",
             "The short field is outside the Army exact-field test, and middle-field agreement among numerous Army names supplies no second identifier. The filing has no rank.",
             "Verify the complete reference and whether it is military; use the signed full name and earliest posting to order pre-OSS work.", ()),
        15: ("Virginia R Murphy", "Caf-5", 547, 1, "Virginia R. Murphy / Virginia Murphy",
             "The two literal Army results omit or disagree with R.; a general Murphy directory hit or civilian grade is not enough to attach a wartime employer.",
             "Find the signed R., civilian appointment office, and independent pre-OSS employment or professional history.", ("caf",)),
        17: ("William B Murphy", "Caf-12", 547, 1, "William B. Murphy / William Murphy, CAF-12",
             "The senior classification does not name a bureau or profession. Army candidates with B. lack a bridge to the civilian grade or an office-specific appointment.",
             "Inspect the appointment and dated administrative transfer papers; distinguish the employing bureau, work title and the immediately preceding assignment.", ("caf",)),
        18: ("Willis A Murphy", "Lt Com", 547, 1, "Willis A. Murphy / Murphy, Willis A. / Willis Murphy, Lieutenant Commander",
             "The readable text of the 1943 Navy and 1941 Naval Reserve registers returned no literal Willis Murphy line; OCR and edition coverage are limited. The Army results omit or disagree with A. and do not cover the naval posting.",
             "Consult the signed commission, branch and unit in Box 547 and the corresponding year's Bureau of Naval Personnel record or transfer orders.", ("navy", "usnr")),
        20: ("Cathleen Murray", "Caf-2", 547, 1, "Cathleen Murray / Kathleen Murray",
             "Neither given-name spelling yielded a corroborated civilian appointment. Kathleen is a search form only, and CAF-2 does not establish a title or employer.",
             "Confirm the spelling and complete name in the personnel action; seek any dated occupation and last civilian workplace in the signed application.", ("caf",)),
        22: ("Guy E Murray", "T-5", 547, 1, "Guy E. Murray / Guy Murray, Technician Fifth Grade",
             "The complete private field returns no hit. The three literal Army candidates carry different middle fields; none supplies a grade-and-identifier bridge.",
             "Read the complete signed given field and service paperwork; confirm first assignment and the civilian employment recorded before it.", ()),
        30: ("Morris F Murray", "CU-3", 547, 1, "Morris F. Murray / Morris Murray",
             "The grade CF or CAF is not printed here: the image reads CU-3. The literal Army names disagree with F., and the unfamiliar grade is not an occupational title.",
             "Consult the signed appointment and the issuing office's schedule to interpret CU-3 before identifying any prior affiliation.", ()),
        43: ("Margaret J Musgrove", "Caf-3", 548, 1, "Margaret J. Musgrove / Margaret Musgrove",
             "No contemporaneous candidate establishes both the full indexed name and this wartime filing. The general civilian grade and later same-name results do not establish earlier work.",
             "Identify the signed J., former name and initial hiring office. Look for the exact previous workplace on the application, not in a later namesake entry.", ("caf",)),
    },
}

EXPECTED = {
    327: {10:(4,3,0), 15:(39,5,0), 18:(15,4,0)},
    335: {2:(7,1,1), 3:(252,20,130), 4:(46,5,4), 8:(1098,42,51), 9:(856,42,293),
          10:(1115,42,34), 11:(1088,42,61), 15:(1,1,0), 17:(745,28,18),
          18:(3,2,0), 22:(3,0,0), 30:(6,0,0)},
}
FIELDS = {(335,3):"exact_eight_digit", (335,4):"seven_digit_zero_padded_lead",
          (335,9):"seven_digit_zero_padded_lead", (335,22):"exact_eight_digit"}


def build(db, army_zip, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Follow-up completion cannot precede the start.")
    targets = {(page,row) for page,cases in CASES.items() for row in cases}
    audited = audit_dispositions(db, limit=500)
    if {(r["source_page"],r["source_row_number"]) for r in audited["people"]
        if not r["has_rejection_note"]} != targets:
        raise ValueError("Reconcile the missing-note cohort before starting this batch.")
    comparison = compare(db, army_zip, 327, 335, True)
    found = {(r["page"],r["row"]):r for r in comparison["rows"] if (r["page"],r["row"]) in targets}
    if {k:r["comparison_basis"] for k,r in found.items()} != FIELDS or any(r["matches"] for r in found.values()):
        raise ValueError("Reconcile the four bounded field comparisons.")
    with ZipFile(army_zip) as z:
        for page,cases in CASES.items():
            with z.open(ARMY_BULK_MEMBER) as payload:
                census,n,sha = count_names(db,payload,page)
            if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256):
                raise ValueError("Name census payload did not match the pinned corpus.")
            for row in cases:
                counts = census[row]
                observed = tuple(counts[k] for k in ("middle_differs","middle_absent","middle_agrees"))
                expected = EXPECTED[page].get(row,(0,0,0))
                if observed != expected or sum(counts.values()) != sum(expected):
                    raise ValueError(f"Recheck literal names for page {page}, row {row}.")

    idx,army,*_ = official()
    parts = []
    for page,cases in CASES.items():
        p = f"b1267-p{page}-follow-"
        boxes = sorted({case[2] for case in cases.values()})
        docs = [
            dict(idx,key=p+"index",stable_url=idx["stable_url"]+f"#page={page}",
                 archival_identifier=f"RG 226, Entry A1-224, Boxes {boxes[0]}–{boxes[-1]}",
                 locator=f"Printed page {page}, case-specific rows; names and grades visually checked in a field-free crop"),
            dict(army,key=p+"army",locator="Pinned file: literal names and applicable private fields; no adopted identity or employment"),
            source(p+"overview",OVERVIEW,"Records relating to Personnel",None,
                   "National Archives and Records Administration",None,
                   "Entry A1-224 and additional personnel series; proves the filing context, not any prior employment",A),
            source(p+"caf",FR,"Federal Register, April 26, 1941","Division of the Federal Register",
                   "Government Printing Office","1941-04-26",
                   "Selective Service Regulations, classification definitions: CAF is the clerical, administrative and fiscal category, not a named employer",A),
            source(p+"hq",HQ,"OSS HQ & HQ Det: folder list","National Archives and Records Administration",
                   "National Archives and Records Administration",None,
                   "RG 226, UD-WX 1567, Box 100, microfilm rolls 10, 19 and 23; alphabetical bounds only, not confirmation of a card",A),
        ]
        if page==327:
            docs.append(source(p+"nps",NPS,"OSS in Action: The Pacific and the Far East","John Whiteclay Chambers II","National Park Service",None,
                               "Raymond E. Moore paragraph; reject this named captain as a bridge for Emmett E.",A))
        else:
            for key,url,title,when in (
                ("navy",NAVY,"Register of the Commissioned and Warrant Officers of the United States Navy and Marine Corps","1943-07-01"),
                ("usnr",NAVY_RESERVE,"Register of the Commissioned Officers, Cadets, Midshipmen and Warrant Officers of the United States Naval Reserve","1941"),
            ):
                docs.append(source(p+key,url,title,"Navy Department","Government Printing Office; digitized by HyperWar",
                                   when,"Readable text searched for Murphy and given name Willis; edition and OCR limitations apply",A))
        outcomes={}
        for row,(name,rank,box,prior,_,reason,action,extras) in cases.items():
            actual, = db.execute("SELECT rank_raw FROM source_records WHERE source_page=? AND source_row_number=?",
                                 (page,row)).fetchone()
            if actual!=rank:
                raise ValueError(f"Printed grade differs on page {page}, row {row}.")
            roll=ROLLS.get((page,row))
            if roll:
                action+=f" Secondary lead: Entry UD-WX 1567, Box 100, roll {roll} covers the surname alphabetically; inclusion is not verified."
                extras=(*extras,"hq")
            outcomes[row]=(name,box,OLD,prior,"unresolved",ARCHIVAL,None,
                           reason,f"Box {box}: {action}",("army","overview",*extras),[])
        part=assemble(db,started,completed,docs,[],outcomes,prefix=p,page=page,
                      reviewer="Before OSS: audit follow-up for missing named-candidate explanations")
        for attempt,update in zip(part["research_attempts"],part["person_updates"],strict=True):
            row=int(attempt["key"].rsplit("-",1)[1])
            _,_,_,_,variants,reason,_,extras=cases[row]
            d,m,a=EXPECTED[page].get(row,(0,0,0))
            if (page,row) in FIELDS:
                field_note=" The applicable private field returned no hit; a short field was checked as a leading-zero clue only." if "seven" in FIELDS[page,row] else " The complete private field returned no hit."
            else:
                field_note=" No comparable complete Army field was tested."
            attempt.update(
                query_text=f"{variants}: original index and exact literal Army census; review of identity, explicit role and chronology.",
                query_variant_type="protocol_rejection_and_original_file_followup",
                rejection_reasons=reason,
                research_notes=f"Page {page}/{row}: printed name and grade; pinned literal-name comparison: {d} different, {m} absent, {a} agreeing middle fields.{field_note} Corroborating original dossier still needed. No original personnel file was inspected.",
                candidate_sources_rejected=1 if "nps" in extras else 0,
            )
            existing,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",
                                 (update["person_id"],)).fetchone()
            update["archival_review_priority"]="critical" if existing=="critical" else "high"
        for doc in part["sources"]:
            doc["access_date"]=DATE
        parts.append(part)
    b=dict(bundle_version="b1267-rejection-followup-v1",reviewer="Before OSS: pages 327 and 335 disposition follow-up")
    for field in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        b[field]=[record for part in parts for record in part[field]]
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
