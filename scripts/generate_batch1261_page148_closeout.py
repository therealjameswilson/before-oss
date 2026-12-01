"""Record all remaining first inspections on page 148, preserving name differences."""
import argparse
from contextlib import closing
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.census_reviewed_army_names import as_tokens
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

PAGE, DATE, P = 148, "2026-12-01", "b1261-p148-close-"
OUT = ROOT / "research/evidence-page148-closeout_batch-1261_2026-12-01.json"
I, R, W, F = "needs_identity_review", "requires_archival_review", "in_progress", "candidate_found"
PRESS = {31:1,33:1,36:5,41:1,45:5}
HOLDS = {
    2:("Howard O Flake",238,W,1,1,I,
       "The one exact-name Army Reserve card records October 1942 entry and a student code. The index has nine digits; neither end-trim agrees, and only a speculative single-character deletion at either of two positions returns the card’s field. The T/5 index rank is not the card’s entry grade. No silent identifier repair, enrollment or service chronology is adopted.",
       "Compare the legible signed index field, complete O., promotion chronology and school record with the original Army and OSS documents.",()),
    3:("Sara K Flakshaar",238,W,0,0,R,
       "No literal Army name. Sara and Flakshaar appear separately on the index; Sarah and alternate consonants are discovery variants, not independently documented spellings.",
       "Verify the signed full K., spelling, earlier locality and first dated office before assigning any work.",()),
    4:("Melton J Flamm",238,W,0,0,R,
       "No literal Army result. Milton is an exploratory spelling, not an established first name, and other wartime Flamms establish no role for Melton J.",
       "Find full J., signed spelling and first assignment; then inspect local or agency work records.",()),
    6:("Eileen C Flanagan",238,W,1,1,I,
       "The only literal Army card gives C. and an auxiliary entry in March 1943. A 1970 Quebec nursing history has an author of the same name, but it does not link her to this filing or make nursing the earlier profession of the Army candidate.",
       "Verify the dated auxiliary roster and signed full C., service location and earlier civilian job; hold the Quebec author as a separate lead.",("flanagan-nursing",)),
    7:("Elizabeth A Flanagan",239,W,2,0,R,
       "Two literal Army cards give G. and L., not A. Neither their entry status nor civilian category is transferred to the indexed A.",
       "Obtain the full A., first office or unit, and dated locality before attributing any employment.",()),
    8:("Louie R Flanagan",239,W,1,1,I,
       "One exact-name Army entry dates to July 1942, but the index supplies no protected field or second identifying marker; the earlier occupation remains unassigned. A Robert Louie with a different recorded birth year does not resolve the index filing.",
       "Compare signed full R., earliest duty and documented locality against the Army original, then research local employment.",()),
    12:("Hans H Flaten",239,W,0,0,R,
        "No literal Army result or inspected historical document combining the full name with a dated assignment, school or employer.",
        "Verify signed H., nationality and wartime office first; use the appropriate civilian, naval or maritime source once localized.",()),
    13:("Hana H Flater",239,W,0,0,R,
        "No literal Army result. The nearby Harry Flater originals are separately indexed; neither their identity nor civilian category applies to Hana.",
        "Read the original signed name, full H., first posting and independent earlier locality.",()),
    17:("Lucille R Flaum",239,W,0,0,R,
        "No literal Army result or dated agency or workplace record with matching R.; namesakes with a different initial are uncorroborated.",
        "Request the signed R., recruiting office and dated address-free locality; inspect the corresponding employment directory.",()),
    18:("Ruth L Flavin",239,W,0,0,R,
        "No literal Army result. No contemporary source ties the indexed L. to a prior firm or office; similar names do not expand her initial.",
        "Establish the signed identity, first appointment and separate earlier locality before choosing among directory names.",()),
    22:("Katherine E Fleenor",239,W,0,0,R,
        "No literal Army match. Other given or middle names in the Virginia archival and directory leads do not identify this filing; a directory of names alone does not prove paid work.",
        "Find full signed E., first workplace or duty station and a second period identifier before treating Virginia as her locality.",()),
    23:("George L Fleischer",239,W,7,0,I,
        "None of seven literal Army names gives L. The uninitialled Marine surname lead supplies no corroborating location or branch for this individual.",
        "Use the signed L., branch, earliest assignment and independent dated locality before taking a service or job from a namesake.",()),
    24:("Richard Fleischer",239,W,6,0,I,
        "The trade almanac and Disney biography place film director Richard O. Fleischer at RKO-Pathé in 1942, but neither documents OSS service. The index is uninitialled; six distinct literal Army candidates add different initials. A CIA Reading Room search pointer did not yield inspectable wartime identity evidence.",
        "Obtain the full signed name and wartime assignment; require a separate archival crosswalk before assigning the director’s RKO-Pathé career.",
        ("fleischer-disney","fleischer-almanac")),
    28:("Walter I Fleishhacker",239,W,0,0,R,
        "No literal Army result or exact-field hit. Historically documented financial work by a different Fleishhacker does not establish Walter I.’s employment.",
        "Verify signed spelling and I., field type, wartime locality and job history without substituting another family member.",()),
    30:("Brooks K Fleming",239,W,1,1,I,
        "The single Army name agrees on K. and is a private entry from October 1944; the exploratory padded field does not match. The separate Flemming filing has no comparable field or documented connection.",
        "Compare signed Box 239 and Box 240 originals for spelling, full K., dated unit and place without combining claims.",()),
    31:("Carroll M Fleming",239,F,4,1,I,
        "One of four Army candidates gives M., dated August 1942. The 1955 Rockdale yearbook lists an uninitialled Carroll Fleming under 1942. Neither supplies the identifying link to the OSS original or a named prior employer.",
        "Verify the signed full M., earlier locality and service dates before assigning the yearbook or Army card; inspect the press pointer only where corroborated.",("fleming-lair",)),
    32:("Geraldine Fleming",239,W,1,0,I,
        "The one literal Army card supplies M. and a November 1943 entry. The index has neither a middle initial nor another wartime identifier for comparison.",
        "Compare the full signed names, dated assignment and locality; do not assign the Army category as a named job.",()),
    33:("Harry Fleming",240,F,21,0,I,
        "Twenty-one literal Army first-and-family names. The index lacks a middle name. Neither that result set nor the saved press pointer identifies the person or date.",
        "Require signed full name and two independent period markers, such as dated unit and locality, before adding an occupation.",()),
    35:("Ira J Fleming",240,W,0,0,R,
        "Neither the literal first-and-family name nor the exact field returned an Army card. No independently dated employer anchors a spelling variant.",
        "Compare the original signed J. and field type, with earliest known duty and prior locality.",()),
    36:("John E Fleming",240,F,239,18,I,
        "Eighteen of 239 Army names give E., including a different suffix and some post-OSS dates. No corroborating field or independently dated place establishes a match; the separate John E. Flemming filing has its own review.",
        "Require signed E. and two independent period identifiers before assigning any Army card or earlier work.",()),
    38:("Leroy W Fleming",240,W,15,0,R,
        "No W. among fifteen literal Army names; five omit a middle marker. An omitted initial does not match the printed W. or substantiate earlier work.",
        "Verify full W., earliest appointment and a separately documented locality or employer.",()),
    40:("Brooks K Flemming",240,W,0,0,I,
        "No literal Army card under the double-m spelling. The single-m Brooks K. Army candidate provides no crosswalk to this separate original, even though the initials agree.",
        "Compare signed Box 240 and Box 239 names, identity and service chronology; retain both spellings until the link is demonstrated.",()),
    41:("John E Flemming",240,F,13,2,I,
        "Two of thirteen double-m Army names give E., with separate February 1943 entries. The short printed field cannot be made into an accepted eight-digit match. The single-m OSS record is not merged.",
        "Verify original field type, full signature, dated unit and independent place before comparing both Army entries.",()),
    42:("Henry L Flerlage",240,W,0,0,I,
        "No literal Army card. The state veterans’ cemetery transcription points to a same-name lead, but does not supply the OSS assignment or a pre-service employer. The original provides no branch.",
        "Check signed full L., branch and dated locality in the OSS dossier; compare the official state veterans’ entry without assigning work from it.",("flerlage-cemetery",)),
    43:("Andrew R Fletcher",240,W,5,1,I,
        "The one agreeing R. among five literal candidates is a May 1942 Reserve entry. The short index field and lack of signed locality or other identifiers do not corroborate the card or its earlier category.",
        "Verify the indexed field type and full R., earliest unit and second contemporary identifier before using the card.",()),
    45:("Edward J Fletcher",240,F,43,4,I,
        "Four of forty-three literal Army names give J., with four separate dated entries. None is linked by the unnumbered index. The separately printed Edward G. Fletcher Jr. is not a match.",
        "Require the complete signed J., first unit and independent locality; inspect the five saved press leads only with distinguishing evidence.",()),
}


def documents():
    idx,army,tech,_ = official()
    docs = [dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=148",
                 archival_identifier="RG 226, Entry A1-224, Boxes 238–240",locator="Printed p. 148; protected fields withheld"),
            dict(army,key=P+"army",locator="Pinned literal-card, exact-field and comparison-only shortened or overlength field review"),
            dict(tech,key=P+"tech",locator="Enlistment and Reserve layouts; indexed grades need an independently dated service link")]
    for key,url,title,creator,publisher,date,locator,quality in (
        ("flanagan-nursing","https://www.erudit.org/fr/revues/haf/1971-v25-n3-haf2081/303106ar.pdf#page=3",
         "Review of Histoire de la profession infirmière au Québec",None,"Revue d’histoire de l’Amérique française",
         "1971","Image 3 and bibliographic heading: Eileen C. Flanagan named as a co-author of the 1970 work; no wartime identity link",C),
        ("fleischer-disney","https://d23.com/walt-disney-legend/richard-fleischer/",
         "Richard Fleischer",None,"The Walt Disney Company, D23",None,"Biographical section: Yale training and 1942 newsreel job; no OSS claim",B),
        ("fleischer-almanac","https://www.worldradiohistory.com/Archive-International-Television-Almanac/1989/International-Television-%26-Video-Almanac-Whos-Who1989.pdf#page=104",
         "International Television & Video Almanac: Who’s Who",None,"Quigley Publishing Company; World Radio History",
         "1989","Image 104, Richard O. Fleischer and RKO Pathé; candidate career, not a verified OSS crosswalk",C),
        ("fleming-lair","https://resources.finalsite.net/images/v1650356522/rockdaleisdnet/md3o7x5ngfuvidvxwmwl/TheLair1955.pdf#page=118",
         "The Lair, 1955",None,"Rockdale High School; Rockdale Independent School District",
         "1955","Image 118, 1942 class section names Carroll Fleming; no middle initial or wartime work",B),
        ("flerlage-cemetery","https://www.interment.net/united-states/maryland/prince-georges-county/cheltenham/cheltenham-veterans-cemetery/transcription/234.php?page=70",
         "Cheltenham Veterans Cemetery transcription",None,"Interment.net",None,
         "Alphabetical listing, page 70; candidate name reference with no earlier workplace or OSS assignment",C),
    ):
        docs.append(source(P+key,url,title,creator,publisher,date,locator,quality))
    return docs


def verify_flake_comparison(db,archive):
    protected,rank = db.execute("""SELECT serial_number_normalized,rank_raw FROM source_records
                         WHERE source_page=? AND source_row_number=2""",(PAGE,)).fetchone()
    if len(protected)!=9 or not protected.isascii() or not protected.isdigit() or rank!="T/5":
        raise ValueError("Recheck the overlength field and rank; do not normalize either.")
    digest,hits = hashlib.sha256(),[]
    with ZipFile(archive) as z, z.open(ARMY_BULK_MEMBER) as cards:
        for total,row in enumerate(cards,1):
            digest.update(row)
            if row[8:9]!=b"F" or as_tokens(row[8:32].decode("ascii","replace"))!=(b"FLAKE",b"HOWARD",b"O"):
                continue
            key=row[:8].decode("ascii")
            hits.append((key.isdigit(),protected[1:]==key,protected[:-1]==key,
                         sum(protected[:i]+protected[i+1:]==key for i in range(len(protected)))))
    if (digest.hexdigest(),total,hits)!=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS,[(True,False,False,2)]):
        raise ValueError("Recheck comparison-only Flake diagnostic without exposing either field.")


def build(db,comparison,census,context,part2,archive,started,completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started) or (
        comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pin,PAGE) or any(
        (c["payload_sha256"],c["army_records_audited"])!=pin for c in (context,part2)):
        raise ValueError("Recheck timestamps and pinned Army sources.")
    pending=select_gaps(db,page=PAGE,limit=46)
    if pending["people_matching"]!=26 or set(HOLDS)!={g["row_in_page"] for g in pending["people"]}:
        raise ValueError("Recheck all remaining page 148 first inspections.")
    counts=census["counts_by_printed_row"]
    groups=dict(context["matches_by_printed_row"])
    if "45" in groups:
        raise ValueError("The separately audited 45th row is not in the grouped context.")
    groups["45"]=part2["matches"]
    if set(groups)!={str(r) for r in HOLDS}:
        raise ValueError("Recheck separately scoped Army record groups.")
    for r,(_,_,_,n,m,*_) in HOLDS.items():
        d=counts[str(r)]
        if (sum(d.values()),d.get("middle_agrees",0),len(groups[str(r)]))!=(n,m,n):
            raise ValueError(f"Recheck literal Army counts at {PAGE}/{r}.")
    for r,name,dates in (
        (2,"FLAKE HOWARD O",["031042"]),(6,"FLANAGAN EILEEN C",["190343"]),(8,"FLANAGAN LOUIE R",["200742"]),
        (30,"FLEMING BROOKS K",["051044"]),(31,"FLEMING CARROLL M",["050842"]),(32,"FLEMING GERALDINE M",["041143"]),
        (41,"FLEMMING JOHN E",["110243","180243"]),(43,"FLETCHER ANDREW R",["200542"]),
        (45,"FLETCHER EDWARD J",["100942","140842","171143","181244"]),
    ):
        if sorted(x["entry_date_code"] for x in groups[str(r)] if x["name"]==name)!=dates:
            raise ValueError(f"Recheck Army candidate dates at {PAGE}/{r}.")
    if groups["2"][0]["layout"]!="enlisted_reserve_corps" or groups["2"][0]["occupation_code"]!="992":
        raise ValueError("Recheck Flake’s card layout, not an enrollment claim.")
    checked={e["row"]:(e["comparison_basis"],len(e["matches"])) for e in comparison["rows"] if e["page"]==PAGE and e["row"] in HOLDS}
    if checked!={28:("exact_eight_digit",0),30:("seven_digit_zero_padded_lead",0),35:("exact_eight_digit",0)}:
        raise ValueError("Recheck bounded protected-field comparisons.")
    links=db.execute("""SELECT COUNT(DISTINCT person_id) FROM person_source_links JOIN source_records USING(source_record_id)
      WHERE source_page=? AND source_row_number IN (30,36,40,41)""",(PAGE,)).fetchone()[0]
    if links!=4:
        raise ValueError("The Fleming and Flemming originals must remain separately auditable.")
    press=dict(db.execute("""SELECT s.source_row_number,COUNT(*) FROM candidate_matches c
       JOIN person_source_links USING(person_id) JOIN source_records s USING(source_record_id)
       WHERE source_page=? AND candidate_type='source' AND match_assessment='unreviewed' GROUP BY 1""",(PAGE,)))
    if {r:n for r,n in press.items() if r in HOLDS}!=PRESS:
        raise ValueError("Recheck uninspected press pointers.")
    verify_flake_comparison(db,archive)
    cases={r:(name,box,old,1,"ambiguous" if status==I else "unresolved",status,None,
              note,f"Box {box}: {follow}",("army","tech",*ctx),[])
           for r,(name,box,old,_,_,status,note,follow,ctx) in HOLDS.items()}
    b=assemble(db,started,completed,documents(),[],cases,prefix=P,
              reviewer="Before OSS: p. 148 first-inspection closeout and namesake controls",page=PAGE)
    for doc in b["sources"]:
        doc["access_date"]=DATE
    for attempt,update in zip(b["research_attempts"],b["person_updates"],strict=True):
        r=int(attempt["key"].rsplit("-",1)[1])
        attempt["query_text"]=HOLDS[r][0]+": printed OSS original, pinned Army cards and targeted documentary leads where cited."
        attempt["rejection_reasons"]=HOLDS[r][6]
        if r in PRESS:
            attempt["research_notes"]+=" Saved newspaper pointers were not counted as inspected."
        if r in {2,24,30,36,40,41}:
            update["archival_review_priority"]="high"
    return b


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census","context","part2","archive"):
        cli.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        cli.add_argument("--"+flag,required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        comparison,census,context,part2=(json.loads(p.read_text()) for p in
                                       (args.comparison,args.name_census,args.context,args.part2))
        b=build(db,comparison,census,context,part2,args.archive,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
