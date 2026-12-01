"""Turn all 17 exact-field leads on page 142 into recorded source reviews."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import RESERVE, Case, MultipleConflict, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT

P = "b1203-p142-army-"
OUT = ROOT / "research/evidence-page142-army_batch-1203_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1203_page142_army.csv"
REVIEWER = "Before OSS: second-pass page 142 Army record and historical occupation adjudication"
CASES = {
    6: Case("Elmer T Faulkner", 230, "280641", "020", occupation="Mining engineers", image=171,
            extra="Only one of four literal names agrees on T. Mining is the category, not an employer or the commodity worked."),
    7: Case("Frederick L Faulkner", 230, "040144", "992", alignment="name_conflict"),
    8: Case("Ray R Faulkner", 230, "030742", "530", occupation="Plumbers, gas fitters, and steam fitters", image=174,
            extra="Only one of five records supplies R. The group covers several trades; neither a firm nor specific duties are given."),
    20: Case("Joseph A Fazio", 230, "301242", "688"),
    21: Case("William A Fazio", 230, "120642", "185"),
    22: Case("Charles W Fealtman", 230, "081042", "736", alignment="name_conflict"),
    24: Case("Roger C Fearon", 230, "280741", "772", occupation="Stationary engineers", image=175,
             extra="The initialized name is unique and the protected field agrees. No building, plant or employer is identified."),
    26: Case("William J Federico", 230, "041242", "627", alignment="surname_given_only"),
    32: Case("Leonard J Feeney", 230, "050343", "513", occupation="Miscellaneous products manufacturing occupations", image=174,
             extra="The initialized name is unique. The group does not name a product, manufacturer, or role."),
    35: Case("Frank J Feger", 230, "200343", "992"),
    36: Case("Charles L Fegley", 230, "061140", "503", occupation="Aircraft building occupations, not elsewhere classified",
             image=175, extra="Only one of seven literal Army names agrees on L. A 1952 newspaper lead supplies no earlier evidence; no manufacturer is assigned."),
    37: Case("Otto N Feher", 230, "161142", "134", occupation="Shipping and receiving clerks", image=171,
             extra="The literal name with N. is unique; no employer, freight operation, or workplace is specified."),
    38: Case("Richard H Fehrenbach", 230, "170941", "170", occupation="Sales clerks", image=171,
             extra="Only one of two literal records agrees on H.; no store, company or industry is stated."),
    40: Case("Sidney Feinstein", 230, "190841", "105", alignment="name_conflict"),
    43: Case("Harold Feldman", 231, "220443", "101"),
    44: Case("Herman J Feldman", 231, "201142", "583"),
}
MULTIPLE = {
    9: MultipleConflict("Robert W Fauls", 230, (("230642","105",RESERVE),)*2,
                        "Compare the two Army entries with the signed dossier before assigning the spelling or occupation."),
}
LITERAL = {
    6: ("FAULKNER ELMER T", 4, 1), 7: ("FAULKNER FREDERIC L", 4, 0), 8: ("FAULKNER RAY R", 5, 1),
    9: ("FAULLS ROBERT W", 0, 0), 20: ("FAZIO JOSEPH A", 39, 8), 21: ("FAZIO WILLIAM A", 6, 1),
    22: ("DOERR WILLIAM F", 1, 1), 24: ("FEARON ROGER C", 1, 1), 26: ("FEDERICO WILLIAM", 2, 1),
    32: ("FEENEY LEONARD J", 1, 1), 35: ("FEGER FRANK J", 2, 2), 36: ("FEGLEY CHARLES L", 7, 1),
    37: ("FEHER OTTO N", 1, 1), 38: ("FEHRENBACH RICHARD H", 2, 1), 40: ("PEPITONE ANTHONY J", 5, 0),
    43: ("FELDMAN HAROLD", 26, 0), 44: ("FELDMAN HERMAN J", 14, 3),
}
HOLDS = {
    7: ("The original prints Frederick; the Army candidate gives Frederic. The exact field and L. agree, but no traced variant or independently dated duty proves the match.",
        "Find the complete signed name, first posting and another independent marker before assigning the card."),
    9: ("Two Army entries with the same field and date use Faulls; the OSS index prints Fauls. The duplicate-looking Army rows do not independently establish a spelling variant or the index identity.",
        "Check the signed spelling and first orders; retain both Army records separately and do not infer the clerical category."),
    20: ("Eight of 39 literal Army names agree on A. The exact field is one corroborating identifier, but the original supplies no second independent service or locality marker.",
         "Obtain a dated unit or locality with full A. before applying the Army occupational group."),
    21: ("One of six literal Army names provides A., and three leave the middle blank. The exact field agrees but no separately established duty, signed middle name or locality distinguishes the filing.",
         "Obtain a separate service or locality marker before attributing the sales category."),
    35: ("Both literal Army records have J. One field agrees, but no second marker resolves the match. The March 1943 card predates the separately inspected May 1943 student-code instruction.",
         "Check the signed full J., service entry and period school records. Do not infer student status."),
    43: ("Twenty-six Harold Feldman records meet the literal given-and-family test. The uninitialed index name and matching field alone are insufficient to attribute the occupational group.",
         "Require a signed full identity and separate dated locality or posting before assigning earlier work."),
    44: ("Three of fourteen literal Herman Feldman records give J. The exact field does not add a second independent identifying detail to distinguish these candidates.",
         "Verify the complete J. and another matching service or locality marker before attributing civilian duties."),
}


def build(db, comparison, census, started, completed):
    bundle, decisions = build_exact_page(db, comparison=comparison, census=census, page=142, prefix=P,
        cases=CASES, multiple_conflicts=MULTIPLE, reviewer=REVIEWER, access_date="2026-12-01",
        started=started, completed=completed, review_after_loc_discovery=True)
    rows = {item["row"]: item for item in comparison["rows"] if item["page"] == 142 and
            item["comparison_basis"] == "exact_eight_digit" and item["matches"]}
    for row, (army_name, total, agree) in LITERAL.items():
        item = rows[row]
        counts = census["counts_by_printed_row"][str(row)]
        observed = []
        for hit in item["matches"]:
            candidate, = db.execute("""
                SELECT candidate_match_id,json_extract(evidence_json,'$.army_name')
                FROM candidate_matches WHERE person_id=? AND match_assessment='unreviewed'
                AND json_extract(evidence_json,'$.source_record_id')=?
                AND json_extract(evidence_json,'$.bulk_record_ordinal')=?
            """, (item["person_id"], item["source_record_id"], hit["record_ordinal"])).fetchall()
            observed.append(candidate)
        if (sum(counts.values()), counts.get("middle_agrees",0)) != (total, agree) or any(
            candidate[1] != army_name for candidate in observed
        ):
            raise ValueError(f"Recheck the literal Army comparison at 142/{row}.")
        if row not in HOLDS:
            continue
        pid = item["person_id"]
        if any(a["person_id"] == pid for a in bundle["affiliations"]):
            raise ValueError(f"A held case cannot receive an affiliation at 142/{row}.")
        note, follow = HOLDS[row]
        action = "Box 230: "+follow if row != 43 and row != 44 else "Box 231: "+follow
        update, = [u for u in bundle["person_updates"] if u["person_id"] == pid]
        attempt, = [a for a in bundle["research_attempts"] if a["person_id"] == pid]
        update.update(identity_status="ambiguous", identity_evidence=note, research_status="needs_identity_review",
                      next_action=action, archival_review_priority="high")
        attempt.update(research_notes=note, rejection_reasons=note, next_action=action)
        ids = {candidate[0] for candidate in observed}
        decisions = [(key, "plausible", note) if key in ids else (key,d,n) for key,d,n in decisions]
    return bundle, decisions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag, type=Path, required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag, required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle, decisions = build(db, json.loads(args.comparison.read_text()), json.loads(args.name_census.read_text()),
                                  args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    with CSV.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", key, decision, note, REVIEWER, bundle["bundle_version"])
                         for key,decision,note in decisions)
