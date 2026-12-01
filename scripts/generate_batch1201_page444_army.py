"""Adjudicate the eight previously unstarted exact-field cases on page 444."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT

P = "b1201-p444-army-"
OUT = ROOT / "research/evidence-page444-army_batch-1201_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1201_page444_army.csv"
REVIEWER = "Before OSS: page 444, exact fields and civilian occupation codebook"
DRIVER = "Chauffeurs and drivers, bus, taxi, truck and tractor"
CASES = {
    24: Case("John J Starahs", 738, "030343", "992"),
    28: Case("Sidney A Stark", 738, "260245", "736", occupation=DRIVER, image=174,
             extra="Only one of five literal names provides A. Do not select a vehicle, employer or specific driving job."),
    32: Case("Olin B Starkey", 739, "020243", "992",
             extra="The February 1943 date precedes the separately verified May 1943 instruction for this education code. No student status or school is inferred."),
    33: Case("Paul L Starks", 739, "240943", "736", occupation=DRIVER, image=174,
             extra="Only one of four literal names provides L. Do not select a specific vehicle or employer."),
    36: Case("Lloyd L Starman", 739, "040542", "736", occupation=DRIVER, image=174,
             extra="The initialized literal name is unique. Record the May 1942 group, not a company or named duty."),
    40: Case("Harold W Starr", 739, "280344", "022"),
    41: Case("Joshua Starr", 739, "061143", "006", occupation="Authors, editors, and reporters", image=170,
             extra="The literal Army name is unique. The group does not identify a publisher or specific job."),
    46: Case("Roger S Starr", 739, "080643", "006"),
}
OLD = {2: "Howard J Stansfield", 14: "Merwin C Stanton", 17: "Bernard N Stanziola", 21: "Richard F Staples"}
NAMES = {
    24: ("STARAHS JOHN J JR", 1, 1), 28: ("STARK SIDNEY A", 5, 1),
    32: ("STARKEY OLIN B", 1, 1), 33: ("STARKS PAUL L", 4, 1),
    36: ("STARMAN LLOYD L", 1, 1), 40: ("STARR HAROLD W", 22, 3),
    41: ("STARR JOSHUA", 1, 0), 46: ("STARR ROGER S", 1, 1),
}
HOLDS = {
    24: ("The Army form adds Jr., unprinted in the index. The exact field and unusual initialized name are strong clues, "
         "but signed corroboration is missing. The card predates the verified May 1943 instruction for the education code.",
         "Verify the suffix in the original and compare a separately dated early locality or posting."),
    40: ("Three of 22 literal records agree on W. The exact field agrees, but there is no independent military, biographical "
         "or documentary marker connecting one earlier civilian occupation to this indexed filing.",
         "Verify complete W. and a second corroborating identifier beyond the matching protected field."),
    46: ("The original immediately above has the same initialized name but no comparable field. The present row matches "
         "one Army record; this does not differentiate the two original dossiers or identify which, if either, belongs "
         "to the later New York writer.",
         "Compare both Box 739 dossiers for signed full names, first orders and employment. Keep the two originals separate."),
}


def build(db, comparison, census, started, completed):
    hits = {r["row"]: r for r in comparison["rows"] if r["page"] == 444 and
            r["comparison_basis"] == "exact_eight_digit" and r["matches"]}
    if hits.keys() != OLD.keys() | CASES.keys():
        raise ValueError("Recheck the full twelve-hit population on printed page 444.")
    for row, printed in OLD.items():
        item = hits[row]
        hit, = item["matches"]
        saved, = db.execute("""
            SELECT p.display_name,p.research_status,c.match_assessment
            FROM candidate_matches c JOIN person_entities p USING(person_id)
            WHERE c.person_id=? AND json_extract(c.evidence_json,'$.source_record_id')=?
              AND json_extract(c.evidence_json,'$.bulk_record_ordinal')=?
        """, (item["person_id"], item["source_record_id"], hit["record_ordinal"])).fetchall()
        if saved != (printed, "occupation_only_found", "accepted"):
            raise ValueError(f"Do not overwrite the earlier accepted review at 444/{row}.")
    cohort = dict(comparison, rows=[r for r in comparison["rows"] if r["page"] == 444 and r["row"] in CASES])
    evidence, decisions = build_exact_page(db, comparison=cohort, census=census, page=444, prefix=P, cases=CASES,
        reviewer=REVIEWER, access_date="2026-12-01", started=started, completed=completed)
    for row, (name, literal, middle) in NAMES.items():
        item = hits[row]
        hit, = item["matches"]
        counts = census["counts_by_printed_row"][str(row)]
        candidate, = db.execute("""
            SELECT candidate_match_id,json_extract(evidence_json,'$.army_name')
            FROM candidate_matches WHERE person_id=? AND match_assessment='unreviewed'
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=?
        """, (item["person_id"], item["source_record_id"], hit["record_ordinal"])).fetchall()
        if (candidate[1], sum(counts.values()), counts.get("middle_agrees", 0)) != (name, literal, middle):
            raise ValueError(f"Recheck the literal candidate census at 444/{row}.")
        if row not in HOLDS:
            continue
        pid = item["person_id"]
        if any(a["person_id"] == pid for a in evidence["affiliations"]):
            raise ValueError(f"A held candidate cannot receive an affiliation at 444/{row}.")
        note, action = HOLDS[row]
        action = f"Box {CASES[row].box}: {action}"
        update, = [u for u in evidence["person_updates"] if u["person_id"] == pid]
        attempt, = [a for a in evidence["research_attempts"] if a["person_id"] == pid]
        update.update(identity_status="ambiguous", identity_evidence=note, research_status="needs_identity_review",
                      next_action=action, archival_review_priority="high")
        attempt.update(research_notes=note, rejection_reasons=note, next_action=action)
        decisions = [(k, "plausible", note) if k == candidate[0] else (k, d, n) for k, d, n in decisions]
    return evidence, decisions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database", "comparison", "name-census"):
        parser.add_argument("--"+flag, required=True, type=Path)
    for flag in ("started", "completed"):
        parser.add_argument("--"+flag, required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        evidence, decisions = build(db, json.loads(args.comparison.read_text()), json.loads(args.name_census.read_text()),
                                    args.started, args.completed)
    EvidenceBundle.model_validate(evidence)
    OUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    with CSV.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", key, decision, note, REVIEWER, evidence["bundle_version"])
                         for key, decision, note in decisions)
