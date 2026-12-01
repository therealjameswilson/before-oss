"""Review exact Army comparisons for p. 261 after earlier discovery-only queries."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT
from scripts.generate_batch1138_page228_army import DATE

P = "b1171-p261-army-"
OUT = ROOT / "research/evidence-page261-army_batch-1171_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1171_page261_army.csv"
REVIEWER = "Before OSS: original p. 261 layout and narrow protected-field Army comparison"

CASES = {
    1: Case("Daniel H Kunkel Jr.", 424, "110942", "448", occupation="Pressman or plate printer", image=173),
    4: Case("Carl A Kuntze", 424, "180543", "662", occupation="Leather products manufacturing other than boots and shoes", image=173),
    9: Case("Peter Kurchock", 424, "221242", "685", occupation="Welder or flame cutter", image=174),
    13: Case("Joe Kurnik", 424, "191042", "175", occupation="Salesperson", image=171),
    16: Case("William Kurylchek", 424, "030742", "503", occupation="Aircraft construction work, not elsewhere classified", image=174),
    17: Case("Edmund P Kurz", 424, "230743", "031", occupation="Secondary-school teacher or principal", image=171),
    25: Case("Theodore R Kuse", 422, "081043", "061", alignment="name_conflict"),
    27: Case("Benjamin Kushner", 425, "180843", "031", occupation="Secondary-school teacher or principal", image=171),
    28: Case("John Kushnir", 425, "190241", "999",
             extra="An unspecified Army code does not mean he had no pre-OSS employer."),
    29: Case("John Kusma", 425, "150743", "592", occupation="Manufacturing foreman", image=175),
    31: Case("August M Kuster", 425, "281042", "992", alignment="name_conflict"),
    35: Case("George J Kutulas", 425, "130343", "992", occupation="Student category", image=304),
    37: Case("Joseph W Kuzawa", 425, "200843", "729",
             extra="Only the matching name and entry date are established here; the detailed code label still needs verification."),
    38: Case("Jerome A Kuzmack", 425, "300443", "583", occupation="Mechanic or repair worker, not elsewhere classified", image=175),
    41: Case("Elmer Kvasager", 425, "041242", "316", occupation="Farm hand on a general farm", image=172),
    44: Case("Anthony F Kwiatkowki", 425, "150743", "513", alignment="name_conflict",
             extra="The original PDF confirms the spelling Kwiatkowki; do not automatically substitute a more familiar rendering."),
    45: Case("Michael J Kwietniak", 425, "010243", "101", occupation="Bookkeeper or cashier, except bank cashier", image=171),
}


def build(db, comparison, census, started, completed):
    opening_rows = {8: ("conflicting", "rejected"), 12: ("high_confidence", "accepted")}
    result, decisions = build_exact_page(
        db, comparison=dict(comparison, rows=[r for r in comparison["rows"] if r["row"] not in opening_rows]),
        census=census, page=261, prefix=P, cases=CASES, reviewer=REVIEWER,
        access_date=DATE, started=started, completed=completed, review_after_loc_discovery=True,
    )
    for row, (identity, decision) in opening_rows.items():
        record, = [r for r in comparison["rows"] if r["page"] == 261 and r["row"] == row]
        hit, = record["matches"]
        cid, note = db.execute("""
            SELECT cm.candidate_match_id,p.identity_evidence
            FROM candidate_matches cm JOIN person_entities p ON p.person_id=cm.person_id
            WHERE cm.person_id=? AND json_extract(cm.evidence_json,'$.source_record_id')=?
            AND json_extract(cm.evidence_json,'$.bulk_record_ordinal')=? AND cm.match_assessment='unreviewed'
            AND p.identity_status=? AND p.research_attempt_number=2
        """, (record["person_id"], record["source_record_id"], hit["record_ordinal"], identity)).fetchone()
        decisions.append((cid, decision, note))
    return result, decisions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("database", "comparison", "name-census"):
        parser.add_argument("--"+option, type=Path, required=True)
    parser.add_argument("--started", required=True)
    parser.add_argument("--completed", required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle, decisions = build(db, json.loads(args.comparison.read_text()), json.loads(args.name_census.read_text()),
                                  args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    with DECISIONS.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, decision, note, REVIEWER, bundle["bundle_version"])
                         for cid, decision, note in decisions)
