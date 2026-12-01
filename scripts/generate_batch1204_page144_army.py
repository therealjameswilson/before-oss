"""Turn page 144's 17 exact Army matches into bounded source reviews."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import RESERVE, Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT

P = "b1204-p144-army-"
OUT = ROOT / "research/evidence-page144-army_batch-1204_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1204_page144_army.csv"
REVIEWER = "Before OSS: page 144 printed originals, exact Army comparison and period codebook"
CASES = {
    1: Case("Lloyd E Ferguson",232,"300442","760",alignment="name_conflict"),
    2: Case("Peter Ferguson",232,"151242","992",layout=RESERVE),
    5: Case("Walter W Ferguson",232,"280646","010"),
    6: Case("William S Ferguson",232,"211043","065"),
    7: Case("Conrad A Ferland",232,"240241","170"),
    15: Case("Porfiro E Ferra",232,"040342","226",alignment="name_conflict"),
    21: Case("Frank Ferrara",232,"030543","502"),
    22: Case("Frank A Ferrara",232,"050243","416"),
    23: Case("Fosco Ferrari",233,"191043","992",occupation="Student",image=304,
             extra="One literal Army name and nonshared exact field. The October 1943 record follows the documented May 1943 code instruction; it is not proof of enrollment at any institution."),
    25: Case("Joseph Ferraro",233,"300143","694"),
    27: Case("Gilbert Ferreira",233,"190342","684"),
    29: Case("Thad A Ferrell",233,"280342","002",occupation="Actors and actresses",image=170,
             extra="The exact nonshared field and single initialized Army name agree. The broad category establishes no stage company, troupe or individual performance."),
    31: Case("George G Ferris",233,"230940","105"),
    34: Case("Edward G Ferry",233,"090342","878"),
    36: Case("Pasquale Fescine",233,"311042","735",occupation="Route workers",image=174,
             extra="One literal Army name; the printed category for 7/9-35 does not name a route, employer, commodity or transportation duty."),
    40: Case("Wallace K Fetterholf",233,"270543","101",alignment="name_conflict"),
    41: Case("Carl L Fetzer",233,"101242","475",occupation="Machinists",image=173,
             extra="One of four literal given-and-family names agrees on L.; the other three give different initials. Neither a shop nor assignment date is given."),
}
NAMES = {
    1: ("ROGERS LEO O",18,1), 2: ("FERGUSON PETER",5,0),
    5: ("FERGUSON WALTER W",63,3), 6: ("FERGUSON WILLIAM S",316,13),
    7: ("FERLAND CONRAD A",2,2), 15: ("FERRA PORFIRIO",0,0),
    21: ("FERRARA FRANK",39,0), 22: ("FERRARA FRANK A",39,6),
    23: ("FERRARI FOSCO",1,0), 25: ("FERRARO JOSEPH F",67,0),
    27: ("FERREIRA GILBERT",4,0), 29: ("FERRELL THAD A",1,1),
    31: ("FERRIS GEORGE G",46,1), 34: ("FERRY EDWARD G",15,1),
    36: ("FESCINE PASQUALE",1,0), 40: ("FETTEROLF WALLACE K",0,0),
    41: ("FETZER CARL L",4,1),
}
HOLDS = {
    2: ("Five literal Peter Ferguson Army names and no printed middle marker. The matched December 1942 reserve entry predates the verified May 1943 student-code instruction.",
        "Establish signed full name and a second independent locality or unit; do not infer schooling from the code."),
    5: ("Three of 63 literal Army names give W. The exact-field record dates from June 1946, after OSS dissolution, and cannot establish an earlier occupation.",
        "Find wartime papers, signed full W. and a separate relevant locality before applying any work record."),
    6: ("Thirteen of 316 Army names give S. The protected field is one corroborating identifier, but the index and press discovery do not yet independently distinguish this common-name filing.",
        "Require a second matching place or service record plus the signed full S. before assigning the civilian category."),
    7: ("Both literal Army records agree on A.; one exact field agrees but an independent second marker is missing.",
        "Find a dated assignment or employment record matching the signed full A. and a verified locality."),
    15: ("The index prints Porfiro E.; the matched Army form gives Porfirio with no printed middle marker. The exact field supports review but does not establish this spelling variant or a signed grade.",
         "Consult the original signature, full E., service notation and a second corroborating dated record."),
    21: ("There are 39 literal Frank Ferrara Army names. No middle marker appears in this original, and the adjacent Frank A. Ferrara has a separate filing.",
         "Check the complete signed names and an additional prior workplace, unit or locality; keep both original dossiers separate."),
    22: ("Six literal Army records give A. and 18 have no recorded middle marker. A second independently verified identifier is missing, including for comparison with the neighboring Frank Ferrara original.",
         "Compare signed full names and service or locality before attaching an occupation or merging names."),
    25: ("The Army form adds F., which the index does not print. Among 67 literal given-and-family names, the exact field alone cannot establish this middle name or civilian category.",
         "Require a separate dated workplace or military record with full name; do not add F. as a variant on this evidence alone."),
    27: ("Four literal Gilbert Ferreira Army names and no indexed middle, grade or dated unit. A namesake's later obituary does not corroborate the March 1942 card.",
         "Find signed full name and a dated locality or service detail independent of the exact-field match."),
    31: ("One of 46 Army names supplies G. and four do not state a middle marker. An exact-field lead and search-only press records do not establish another independent identity detail.",
         "Check full G. and a matching early unit or location; compare date and occupation in the candidate press page separately."),
    34: ("Only one of 15 supplies G. but another omits a middle marker. The exact field is insufficient to pick a work category for this common-name filing without a second independently matching detail.",
         "Verify full G., first assignment and a corroborated earlier locality."),
    40: ("The original reads Fetterholf, while the Army record reads Fetterolf. The initialized personal names and exact field agree, but the literal spelling variant is not directly demonstrated.",
         "Compare the signed family name and independent dated posting or workplace; do not silently correct the printed original."),
}


def build(db,comparison,census,started,completed):
    bundle,decisions = build_exact_page(db,comparison=comparison,census=census,page=144,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date="2026-12-01",started=started,completed=completed,review_after_loc_discovery=True)
    rows = {r["row"]:r for r in comparison["rows"] if r["page"]==144 and r["comparison_basis"]=="exact_eight_digit" and r["matches"]}
    for row,(army_name,n,m) in NAMES.items():
        item = rows[row]
        hit, = item["matches"]
        counts = census["counts_by_printed_row"][str(row)]
        candidate, = db.execute("""
            SELECT candidate_match_id,json_extract(evidence_json,'$.army_name')
            FROM candidate_matches WHERE person_id=? AND match_assessment='unreviewed'
              AND json_extract(evidence_json,'$.source_record_id')=?
              AND json_extract(evidence_json,'$.bulk_record_ordinal')=?
        """,(item["person_id"],item["source_record_id"],hit["record_ordinal"])).fetchall()
        if (candidate[1],sum(counts.values()),counts.get("middle_agrees",0))!=(army_name,n,m):
            raise ValueError(f"Recheck the literal-name evidence at 144/{row}.")
        if row in HOLDS:
            pid = item["person_id"]
            if any(a["person_id"]==pid for a in bundle["affiliations"]):
                raise ValueError(f"No occupation can be attached to a held name at 144/{row}.")
            note, follow = HOLDS[row]
            action = f"Box {CASES[row].box}: {follow}"
            update, = [u for u in bundle["person_updates"] if u["person_id"]==pid]
            attempt, = [a for a in bundle["research_attempts"] if a["person_id"]==pid]
            update.update(identity_status="ambiguous",identity_evidence=note,research_status="needs_identity_review",
                          archival_review_priority="high",next_action=action)
            attempt.update(research_notes=note,rejection_reasons=note,next_action=action)
            decisions = [(key,"plausible",note) if key==candidate[0] else (key,d,msg) for key,d,msg in decisions]
    return bundle,decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                               args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,decision,note,REVIEWER,bundle["bundle_version"]) for key,decision,note in decisions)
