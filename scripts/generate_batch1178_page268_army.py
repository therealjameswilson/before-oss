"""Review all exact Army results on page 268, preserving separate near names."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, RESERVE, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1178-p268-army-"
OUT = ROOT / "research/evidence-page268-army_batch-1178_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1178_page268_army.csv"
REVIEWER = "Before OSS: exact-field review; namesake, near-name and chronology safeguards"
CASES = {
    1: Case("Clarence J Laughlin",435,"231142","056",preserve_status="verified_employer_found",prior_attempts=1,
            extra="The signed September 1942 National Archives job and the Signal Corps chronology have separate sources. Do not duplicate them as an occupational-code claim."),
    5: Case("Leonard P Laundergan",438,"110942","105",layout=RESERVE,preserve_status="occupation_only_found",prior_attempts=1,
            extra="The dated clerk category is already supported in the documentary checkpoint; no workplace follows from it."),
    7: Case("Frank J Laureta",436,"300143","138",alignment="name_conflict",
            extra="The 1944 radio script refers to a Corporal Frank J. Laureta. It does not establish the protected field for this indexed filing, or the earlier occupation."),
    10: Case("Svend Laursen",436,"250943","039",occupation="Professional work, not elsewhere classified",image=171,
             extra="The broad category is not the later documented profession of a Danish namesake."),
    12: Case("David H Laux",436,"020242","088",
             occupation="Ship mate, pilot, engineer, or captain (combined category)",image=177),
    13: Case("Guido A Laval",436,"151242","906",
             extra="The occupation string cannot be securely interpreted from the reviewed layout and is not published as an occupation."),
    14: Case("Albert G Lavallee",436,"190942","783",
             occupation="Mechanic or repair worker, not elsewhere classified",image=177),
    16: Case("Donato F Lavanga",436,"220842","819",occupation="Textile manufacturing work, not elsewhere classified",image=173),
    18: Case("Francis I Laveroure",436,"270143","137",alignment="name_conflict"),
    21: Case("Edmund J Lavoie",436,"200842","861",alignment="name_conflict",
             extra="The different Army name and nearby Edmund J. Laudie filing cannot be used to infer this man's occupation or justify merging the dossiers."),
    26: Case("James F Lawler",437,"130843","072",alignment="name_conflict"),
    28: Case("Thomas J Lawlor",437,"280743","530"),
    36: Case("Richard A Lawrence",437,"140143","992"),
    37: Case("Steve M Lawrence",437,"020343","682",occupation="Foundry work, not elsewhere classified",image=174),
    41: Case("August Lawson",437,"131240","175",occupation="Salesperson",image=171),
    42: Case("Orville Lawson",437,"300643","521"),
    43: Case("Robert G Lawson",437,"050842","580",layout=RESERVE),
    45: Case("William C Lawson",437,"070643","316"),
}
AMBIGUOUS = {
    28: (16,7,"Find the full J., enlistment locality and earlier workplace before using the Army category."),
    36: (72,5,"Compare Richard A. and Richard L. separately and verify branch and school from signed records."),
    42: (15,0,"Verify full given and any middle name, duty and locality before assigning the occupation."),
    43: (145,4,"Compare the Robert G. and Robert W. dossiers and corroborate the full name and civilian history."),
    45: (187,16,"Compare the separate William C. and William E. filings and verify branch, birthplace or first duty."),
}


def build(db,comparison,census,started,completed):
    bundle,decisions=build_exact_page(db,comparison=comparison,census=census,page=268,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed)
    rows={r["row"]:r for r in comparison["rows"] if r["page"]==268}
    radio="https://www.otrr.org/FILES/Scripts_pdf/Abbott_And_Costello/Abbott_And_Costello_44-10-05.pdf#page=22"
    bundle["sources"].append(dict(source(P+"laureta-radio",radio,"Abbott and Costello, October 5, 1944 broadcast script",
                                        None,"Old Time Radio Researchers, script scan","1944-10-05",
                                        "PDF image 22, radio salute to Corporal Frank J. Laureta; not a civilian work record",C),
                                  access_date=DATE))
    laureta,=[a for a in bundle["research_attempts"] if a["person_id"]==rows[7]["person_id"]]
    laureta["research_notes"]+=f" Reviewed source: {radio}."
    laureta["sources_reviewed"]+=1
    for group in ("p267-p268-edmund-j-laudie-lavoie-b619","p268-richard-lawrence-b619",
                  "p268-robert-lawson-b619","p268-william-lawson-b619"):
        if db.execute("SELECT count(DISTINCT person_id) FROM person_entities WHERE possible_duplicate_group=?",
                      (group,)).fetchone()[0]!=2:
            raise ValueError(f"Recheck the separate near-name records in {group}.")
    for r,(expected_total,expected_middle,follow) in AMBIGUOUS.items():
        counts=census["counts_by_printed_row"][str(r)]
        if (sum(counts.values()),counts.get("middle_agrees",0))!=(expected_total,expected_middle):
            raise ValueError(f"Recheck name alternatives at 268/{r}.")
        item=rows[r]
        person=item["person_id"]
        hit,=item["matches"]
        candidate,=db.execute("""
            SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """,(person,item["source_record_id"],hit["record_ordinal"])).fetchone()
        tally=(f"{expected_middle} of {expected_total} literal Army names agree on the printed middle portion."
               if expected_middle else f"The index gives no middle portion; the Army census has {expected_total} literal names.")
        reason=f"The exact field and name are a strong candidate. {tally} The reviewed sources do not furnish a second independent identifying marker for this common-name case; no work or enrollment is assigned."
        action=f"Box {CASES[r].box}: {follow}"
        u,=[u for u in bundle["person_updates"] if u["person_id"]==person]
        a,=[a for a in bundle["research_attempts"] if a["person_id"]==person]
        u.update(identity_status="ambiguous",identity_evidence=reason,research_status="needs_identity_review",
                 archival_review_priority="high",next_action=action)
        a.update(research_notes=reason,rejection_reasons=reason,next_action=action)
        decisions=[(cid,"plausible",reason) if cid==candidate else (cid,status,note) for cid,status,note in decisions]
    return bundle,decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                               args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as fh:
        writer=csv.writer(fh,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,bundle["bundle_version"])
                         for cid,decision,note in decisions)
