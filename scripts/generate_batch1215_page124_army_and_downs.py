"""Review page 124 field comparisons, documentary careers and duplicate-name originals."""
import argparse
from contextlib import closing
import csv
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1215-p124-opening-"
DATE = "2026-12-01"
REVIEWER = "Before OSS: page 124 originals, Army field comparisons and dated career records"
OUT = ROOT / "research/evidence-page124-army-and-downs_batch-1215_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1215_page124_army.csv"

CASES = {
    5:Case("William D Downey",197,"210443","736",prior_candidate_assessment="accepted"),
    6:Case("Alfred E Downs",197,"110342","006",occupation="Authors, editors, and reporters",image=170,prior_candidate_assessment="accepted",
           extra="One of five literal Army Alfred Downs names gives E.; the exact nonshared protected field also agrees. One alternative omits a middle marker. The category is not a named paper, publisher or exact job title."),
    10:Case("David W Doyle",197,"120144","224",prior_candidate_assessment="accepted"),
    21:Case("Donald E Dozois",198,"280743","736",occupation="Chauffeurs and drivers, bus, taxi, truck, and tractor",image=174,
            prior_candidate_assessment="accepted",extra="The only literal Army name agrees on E. and the protected field is nonshared. The category does not specify a vehicle, route or organization."),
    24:Case("Frank L Drago",198,"260842","781",occupation="Mechanics and repairmen, motor vehicle",image=175,
            prior_candidate_assessment="accepted",extra="One of four literal Army names gives L.; the other three differ. The category gives no repair shop or employer."),
    25:Case("Myftar S Dragoti",198,"130143","682",alignment="name_conflict",preserve_status="conflicting_sources",prior_attempts=2,
            prior_candidate_assessment="conflicting",extra="Preserve the inspected conflict with a different name."),
    29:Case("Kenneth W Drake",198,"281042","316",prior_candidate_assessment="accepted"),
    33:Case("Spiros D Drakos",198,"170942","227",alignment="middle_disagreement",preserve_status="conflicting_sources",prior_attempts=2,
            prior_candidate_assessment="conflicting",extra="Preserve the inspected conflict with a different middle initial."),
    38:Case("John W Draper",199,"150341","308",prior_candidate_assessment="accepted"),
}
LITERAL = {
    5:("DOWNEY WILLIAM D",90,5,4),6:("DOWNS ALFRED E",5,1,1),10:("DOYLE DAVID WILLIAM",26,3,3),
    21:("DOZOIS DONALD E",1,1,0),24:("DRAGO FRANK L",4,1,0),25:("DANGEL LOUIS JR",1,1,0),
    29:("DRAKE KENNETH W",27,3,3),33:("DRAKOS SPIROS J",1,0,0),38:("DRAPER JOHN W",23,6,2),
}
HOLDS = {
    5:("Among 90 literal Army names, five give D. and four omit the middle field. The exact field is a lead, but the saved press and Army material do not independently corroborate a dated locality or assignment. William W. Downey is indexed separately.",
       "Verify full D., the early posting, and a separately dated locality or workplace before attributing the broad driving category."),
    29:("Three of 27 literal Army names give W.; three omit it. The exact field is useful for follow-up but does not independently distinguish the candidate by locality, prior work or unit.",
        "Find signed W., dates and locality plus a distinct source establishing a farm or other earlier workplace."),
    38:("Six of 23 literal Army names give W., and two omit the middle marker. The exact field is a lead; a signed locality and separately corroborated unit have not been found.",
        "Verify full W., dated unit and an independently supported earlier location or employer before transferring the Army group."),
}


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Review end must follow its start.")
    other = {1,2,3,8,9,43}
    pending = select_gaps(db,page=124,limit=50)
    if pending["people_matching"] != 42 or not (CASES.keys() - {25,33}) | other <= {p["row_in_page"] for p in pending["people"]}:
        raise ValueError("Recheck the page 124 cohort.")
    bundle,decisions = build_exact_page(db,comparison=comparison,census=census,page=124,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True)
    rows = {r["row"]:r for r in comparison["rows"] if r["page"]==124}
    for row,(name,total,initial,omitted) in LITERAL.items():
        item=rows[row]
        hit,=item["matches"]
        counts=census["counts_by_printed_row"][str(row)]
        key,stored=db.execute("""SELECT candidate_match_id,json_extract(evidence_json,'$.army_name')
          FROM candidate_matches WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=?
          AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment=?
        """,(item["person_id"],item["source_record_id"],hit["record_ordinal"],CASES[row].prior_candidate_assessment)).fetchone()
        if (stored,sum(counts.values()),counts.get("middle_agrees",0),counts.get("middle_absent",0)) != (name,total,initial,omitted):
            raise ValueError(f"Recheck literal comparison at 124/{row}.")
        if row in (25,33):
            if not db.execute("SELECT 1 FROM research_attempts WHERE person_id=? AND sources_reviewed>0",(item["person_id"],)).fetchone():
                raise ValueError("Verify prior conflict inspection before excluding it from this batch.")
            decisions=[(k,d,r) for k,d,r in decisions if k!=key]
        if row in HOLDS:
            msg,next_step=HOLDS[row]
            pid=item["person_id"]
            change,=(u for u in bundle["person_updates"] if u["person_id"]==pid)
            attempt,=(u for u in bundle["research_attempts"] if u["person_id"]==pid)
            if any(a["person_id"]==pid for a in bundle["affiliations"]):
                raise ValueError("A held candidate cannot transfer an affiliation.")
            action=f"Box {CASES[row].box}: {next_step}"
            change.update(identity_status="ambiguous",research_status="needs_identity_review",identity_evidence=msg,
                          archival_review_priority="high",next_action=action)
            attempt.update(research_notes=msg,rejection_reasons=msg,next_action=action)
            decisions=[(k,"plausible",msg) if k==key else (k,d,r) for k,d,r in decisions]

    for row in other:
        expected="candidate_found" if row==8 else "no_result"
        prior=db.execute("""SELECT a.source_adapter,a.outcome,a.sources_reviewed FROM source_records s
            JOIN person_source_links USING(source_record_id) JOIN research_attempts a USING(person_id)
            WHERE s.source_page=124 AND s.source_row_number=?""",(row,)).fetchall()
        if prior!=[("loc",expected,0)]:
            raise ValueError(f"Recheck the initial discovery outcome at 124/{row}.")
    distinct=db.execute("""SELECT a.source_page,a.source_row_number,b.source_page,b.source_row_number,
            a.source_record_id != b.source_record_id,la.person_id != lb.person_id,
            CASE WHEN a.serial_number_normalized IS NOT NULL AND b.serial_number_normalized IS NOT NULL
                 THEN a.serial_number_normalized=b.serial_number_normalized ELSE NULL END
        FROM source_records a JOIN source_records b ON a.normalized_name=b.normalized_name
        JOIN person_source_links la ON a.source_record_id=la.source_record_id
        JOIN person_source_links lb ON b.source_record_id=lb.source_record_id
        WHERE (a.source_page=123 AND a.source_row_number=46 AND b.source_page=124 AND b.source_row_number=1)
           OR (a.source_page=124 AND a.source_row_number=2 AND b.source_page=124 AND b.source_row_number=3)
        ORDER BY a.source_page,a.source_row_number""").fetchall()
    if len(distinct)!=2 or any(t[4:6]!=(1,1) or t[6]==1 for t in distinct):
        raise ValueError("Recheck the separately keyed duplicate-name originals.")
    for r,basis,n in ((1,"seven_digit_zero_padded_lead",0),(3,"exact_eight_digit",0),(9,"seven_digit_zero_padded_lead",1)):
        if (rows[r]["comparison_basis"],len(rows[r]["matches"])) != (basis,n):
            raise ValueError(f"Recheck field-comparison scope at 124/{r}.")
    hit,=rows[9]["matches"]
    if (hit["name_alignment"],hit["army_entry_date_code"],hit["civilian_occupation_code"],rows[9]["shared_identifier"])!=("name_agrees","140839","546",False):
        raise ValueError("Recheck the private padded comparison without changing the printed field.")

    docs=[
        source(P+"cbs","https://www.worldradiohistory.com/Archive-CBS/CBS-Sponsored-Programs-1938-10.pdf#page=44",
               "CBS program book: reports from Europe, September 1938","Columbia Broadcasting System","CBS / World Radio History","1938-10",
               "PDF image 44, coverage log; identifies Kenneth Downs in Paris with International News Service",C),
        source(P+"press","https://resourcespacec2.svsu.edu/mount/library/archives/public/Follett/documents/65_79/KFP067_24cb.pdf#page=3",
               "Many Ports of Call: June 1939 International News Service dispatch instructions","Violet Sweet Haven",
               "Longmans, Green and Co.; Saginaw Valley State University archival scan","1940",
               "Printed pp. 170–171, PDF image 3; 1939 instructions identify Kenneth Downs as INS Paris bureau manager",C),
        source(P+"time","https://time.com/archive/6766285/battle-of-sicily-a-matter-of-days/",
               "Battle of Sicily: A Matter of Days","TIME","TIME","1943-08-09",
               "Army staff paragraph; identifies Major Kenneth Downs as Terry Allen's personal aide and a former newsman",C),
        dict(source(P+"cornell","https://s3.amazonaws.com/cul-hydra/nur/nur02024/pdfs/nur02024.pdf#page=7",
               "Field Photographic Branch progress report",None,"Cornell University Library, Nuremberg Trials Collection","1945",
               "PDF image 7, account dated September 3, 1945; identifies Lieutenant Colonel Kenneth Downs with field photographic OSS",A),
             archival_identifier="Nuremberg Trials document scan nur02024, PDF image 7"),
        source(P+"school","https://www.greshams.com/wp-content/uploads/2022/01/2014-OG-Magazine-web.pdf#page=109",
               "The Old Greshamian 2014: death notices for alumni",None,"Gresham's School","2014",
               "PDF image 109, David William Doyle entry gives years 1938–42",B),
        source(P+"paw","https://www.princeton.edu/~paw/archive_new/PAW01-02/05-1121/books.html",
               "Books: True Men and Traitors: From the OSS to the CIA","Princeton Alumni Weekly","Princeton University","2001-11-21",
               "Books entry identifies David W. Doyle as the author of his OSS memoir and notes Princeton class of 1949 (identity context only)",B),
        source(P+"dreher","https://www.worldradiohistory.com/Archive-IRE/20s/IRE-1928-04.pdf#page=22",
               "Proceedings of the Institute of Radio Engineers: New York section meeting","Institute of Radio Engineers",
               "Institute of Radio Engineers / World Radio History","1928-04",
               "PDF image 22, presentation lists Carl Dreher as an NBC staff engineer; it does not establish an OSS connection",C),
    ]
    orgs=[
        dict(key=P+"ins",canonical_name="International News Service",historical_name="International News Service",
             organization_type="news agency",sector="journalism_and_media",country="United States",
             normalization_notes="The historical wire service; this appointment was in its Paris bureau, not at CBS."),
        dict(key=P+"greshams",canonical_name="Gresham's School",historical_name="Gresham's School",
             organization_type="secondary school",sector="academia_and_research",city="Holt",state_or_region="Norfolk",country="United Kingdom",
             normalization_notes="School attendance; no employment asserted."),
    ]
    I="needs_identity_review"
    cases={
      1:("Doyle V Downey",197,"in_progress",1,"ambiguous",I,None,
         "This printed profile is separate from the same literal name at the end of page 123. The comparison-only padded lead yields no Army match. The same printed name and box do not establish that these are the same person.",
         "Box 197: request both original reference slips or signed forms, determine why the name repeats, and look for an independently corroborated earlier appointment or locality.",("army",),[]),
      2:("Millard P Downey",197,"in_progress",1,"ambiguous",I,None,
         "The printed name and middle marker agree with the immediately following line, but these are separate indexed filings. The Army comparison on the following line yields no exact match and does not establish this row's earlier work.",
         "Box 197: check both signed originals and a separately corroborated full name, locality or early posting; do not combine the profiles from name alone.",("army",),[]),
      3:("Millard P Downey",197,"in_progress",1,"ambiguous",I,None,
         "The second original prints the same name but its protected field does not return a pinned Army match. Nothing in this comparison independently establishes identity with the adjacent row or a pre-OSS assignment.",
         "Box 197: compare the signed documents and field type with a dated unit, workplace or locality; maintain distinct source rows.",("army",),[]),
      8:("Kenneth T Downs",197,"candidate_found",1,"high_confidence","verified_employer_found",None,
         "The 1945 report identifies Lieutenant Colonel Kenneth Downs with OSS, matching the indexed name and rank. A contemporary account independently identifies the earlier Army major as a former newsman, linking the rank progression and earlier occupation to CBS's Paris reporting log and the 1939 wire-service instructions.",
         "Box 197: verify exact wire-service separation date, any intervening position, first commission and date of reassignment from Terry Allen's staff to OSS. Do not mark the latest documented civilian job as conclusively last.",
         ("army","time","cornell"),[
          result("ins","International News Service","Paris bureau manager","employment","high",C,
                 "Documented September 1938 and June 1939; full tenure and separation not established","documented_prewar",
                 "CBS identified Downs as an International News Service reporter in Paris in 1938. June 1939 dispatch instructions identify him as its Paris bureau manager.",
                 "The contemporary CBS log and dated press correspondence document the prewar job. The 1943 Army profile establishes that he had been a newsman, but neither the exact end of this job nor an uninterrupted transition is shown.",
                 ("cbs","press"),("index","time","cornell"),location=("Paris",None,"France"),field="named"),
         ]),
      9:("John A Dowty",197,"in_progress",1,"probable",I,None,
         "The sole literal Army name agrees on A. The compatible 1939 candidate requires leading-zero padding of a seven-digit lead. No signed form or separate dated locality confirms the field's type or links the civilian category.",
         "Box 197: verify the field type and signed full A.; request a separately corroborated work or service record. Do not normalize the printed field to the padded comparison.",("army","tech"),[]),
      10:("David W Doyle",197,"candidate_found",1,"high_confidence","occupation_only_found",["David William Doyle"],
          "The nonshared protected field agrees with the Army record, which gives David William Doyle. The exact expanded name appears in the Gresham's School magazine, and Princeton identifies David W. Doyle as the author of a first-person OSS memoir. Taken together these are stronger than a common initialized name alone.",
          "Box 197: compare the signed posting and contemporaneous British service and U.S. transfer records. Do not treat the later Princeton education or a generic Army civilian code as a pre-OSS employer.",
          ("army","tech","paw"),[
          result("greshams","Gresham's School","Pupil","student","medium",B,
                 "School magazine gives years 1938–1942; no exact dates or qualification asserted","documented_prewar",
                 "The Gresham's School alumni magazine lists David William Doyle's school years as 1938–1942.",
                 "The school record places his education before the January 1944 U.S. Army entry; no degree, job or dates of the first OSS posting are independently established.",
                 ("school",),("index","army","paw"),start="1938",end="1942",location=("Holt","Norfolk","United Kingdom")),
         ]),
      43:("Carl Dreher",199,"in_progress",1,"probable",I,None,
          "The professional journal names Carl Dreher as a staff engineer at NBC in 1928, but this confirms the engineer's earlier career, not his identity against the OSS filing. One literal Army given-and-family name is not connected by a protected field or another identifier.",
          "Box 199: obtain the signed OSS hire or assignment form and match it to the engineer's dated institutional career before attributing any NBC, RCA or studio role.",("army","dreher"),[]),
    }
    documentary=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=124)
    for doc in documentary["sources"]:
        doc["access_date"]=DATE
    omit={rows[r]["person_id"] for r in (10,25,33)}
    for key in ("person_updates","research_attempts"):
        bundle[key]=[u for u in bundle[key] if u["person_id"] not in omit]
    for k in ("sources","affiliations","claims","person_updates","research_attempts"):
        bundle[k]+=documentary[k]
    bundle["organizations"]=documentary["organizations"]
    if len(decisions)!=7 or len(bundle["claims"])!=5 or len(bundle["research_attempts"])!=13:
        raise ValueError("Unexpected page 124 checkpoint coverage.")
    return bundle,decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,d,n,REVIEWER,bundle["bundle_version"]) for key,d,n in decisions)
