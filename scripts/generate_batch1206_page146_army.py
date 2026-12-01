"""Review the 14 page 146 exact Army comparisons not already adjudicated."""

import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import RESERVE, Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT

PREFIX = "b1206-p146-army-"
OUT = ROOT / "research/evidence-page146-army_batch-1206_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1206_page146_army.csv"
REVIEWER = "Before OSS: page 146 originals, exact Army comparisons and period codebook"

CASES = {
    3: Case("Henry L Finger", 235, "300743", "074", occupation="Department heads and buyers, store", image=171,
            extra="Only one of three literal given-and-family names also gives L.; the category names no store or retailer."),
    5: Case("Irwin R Fink", 235, "140743", "992", occupation="Student", image=304,
            extra="The sole literal Army name also gives R.; the July entry follows the verified May 1943 instruction, and a different Fink in a university roster is not this person."),
    8: Case("David D Finley", 235, "190143", "137"),
    10: Case("Arthur N Finn", 235, "020443", "150"),
    12: Case("John D Finn", 235, "200842", "105", layout=RESERVE),
    19: Case("Irving R Finold", 235, "150942", "591", alignment="middle_disagreement"),
    21: Case("Frank F Fiore Jr.", 235, "110441", "655"),
    22: Case("Louis V Fiorella", 235, "080343", "992"),
    35: Case("Mario Fischetto", 236, "010543", "992"),
    36: Case("Fritz S Fischl", 236, "240743", "736", occupation="Chauffeurs and drivers, bus, taxi, truck and tractor", image=174,
             extra="One literal Army name agrees on S. and the protected field is not shared. The broader category establishes no particular driving job or employer."),
    39: Case("Albert J Fisher", 236, "040643", "401"),
    40: Case("Albert Fisher", 236, "241142", "898", layout=RESERVE),
    43: Case("David M Fisher", 236, "170242", "097", alignment="surname_given_only"),
    44: Case("Floyd Fisher", 236, "240643", "024"),
}

LITERAL = {
    3: ("FINGER HENRY L", 3, 1), 5: ("FINK IRWIN R", 1, 1),
    8: ("FINLEY DAVID D", 6, 1), 10: ("FINN ARTHUR N", 4, 1),
    12: ("FINN JOHN D", 88, 3), 19: ("FINOLD IRVING E", 1, 0),
    21: ("FIORE FRANK F JR", 31, 4), 22: ("FIORELLA LOUIS V", 2, 1),
    35: ("FISCHETTO MARIO", 1, 0), 36: ("FISCHL FRITZ S", 1, 1),
    39: ("FISHER ALBERT J JR", 79, 11), 40: ("FISHER ALBERT", 79, 0),
    43: ("FISHER DAVID", 64, 5), 44: ("FISHER FLOYD", 32, 0),
}

# (rationale, next action, identity hold or verified-link chronology hold)
HOLDS = {
    8: ("Among six literal Army names one gives D., but one omits a middle marker. Without independent locality or unit evidence the exact-field lead is not enough to transfer an occupation.",
        "Compare the signed full D. and a dated workplace, locality or unit independent of the exact-field comparison.", True),
    10: ("One of four literal Army names gives N. and another is uninitialed. No separate locality or unit or verified interpretation of this record's category establishes a publishable pre-OSS role.",
         "Verify the signed full N., locality or assignment and find a dated career statement naming actual work.", True),
    12: ("Three of 88 literal Army names give D. The nonshared field is one corroborating detail, not independent corroboration of locality or assignment for this common name.",
         "Obtain signed full D., original reserve paperwork and a separately dated workplace or posting.", True),
    21: ("Four of 31 literal Army names give F.; this exact-field entry adds the same Jr. suffix. The period code groups petroleum-refining work, but the record and codebook name no company, plant or distinct job. A second independently corroborating record is missing.",
         "Compare the signed junior suffix and full F. with an independent locality or unit; request dated employer or refinery evidence. Do not classify as an oil-company employee without a named employer.", True),
    22: ("The unusual printed name with V. agrees on the nonshared field. The March 1943 record precedes the documented May student-code instruction; the comparison establishes no school or enrollment.",
         "Read the signed schooling and first OSS assignment on the original before assigning student status or a specific institution.", False),
    35: ("The only literal Army name and the nonshared field agree. The entry is dated May 1, 1943; the effective chronology of the May student-code instruction cannot be established for that day here.",
         "Find a dated signed schooling or occupation entry and first OSS assignment; do not infer a school or student status.", False),
    39: ("Eleven of 79 literal Army names give J. The exact-field form adds Jr., which this original does not print. The next Albert Fisher filing is uninitialed and has its own source row and comparison.",
         "Compare signed names, suffix, unit or locality independently. Keep the two Albert Fisher dossiers distinct.", True),
    40: ("There are 79 literal Albert Fisher Army names. This separate uninitialed filing does not justify borrowing the initial, suffix or work from the neighboring record.",
         "Verify signed full name plus a second matching locality or posting; keep the two Albert Fisher dossiers distinct.", True),
    43: ("The exact-field Army candidate omits M. and 14 of 64 literal names omit a middle marker. The five records with M. show why an independent identifier matters.",
         "Find signed full M. and an independent dated locality, unit or employer before transferring a category.", True),
    44: ("The original has no middle marker and there are 32 literal Floyd Fisher Army names. No second corroborating dated locality or posting distinguishes the exact-field candidate.",
         "Verify the signed full name and independent dated service or workplace evidence.", True),
}


def build(db, comparison, census, started, completed):
    rows = {r["row"]: r for r in comparison["rows"] if r["page"] == 146
            and r["comparison_basis"] == "exact_eight_digit" and r["matches"]}
    if rows.keys() != CASES.keys() | {26, 31}:
        raise ValueError("Recheck the complete exact-hit population on page 146.")
    for row in (26, 31):
        item = rows[row]
        profile = db.execute("SELECT research_status,research_attempt_number FROM person_entities WHERE person_id=?",
                             (item["person_id"],)).fetchone()
        if profile != ("conflicting_sources", 2) or len(item["matches"]) != 2:
            raise ValueError(f"Adjudicate the mixed comparison at 146/{row} first.")
        for hit in item["matches"]:
            assessment, = db.execute("""SELECT match_assessment FROM candidate_matches
                WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=?
                AND json_extract(evidence_json,'$.bulk_record_ordinal')=?""",
                (item["person_id"], item["source_record_id"], hit["record_ordinal"])).fetchone()
            if (hit["name_alignment"], assessment) not in {("name_agrees", "plausible"), ("name_conflict", "rejected")}:
                raise ValueError(f"Recheck the saved decision on page 146 row {row}.")
    subset = dict(comparison, rows=[r for r in comparison["rows"] if (r["page"], r["row"]) not in {(146, 26), (146, 31)}])
    bundle, decisions = build_exact_page(db, comparison=subset, census=census, page=146, prefix=PREFIX, cases=CASES,
        reviewer=REVIEWER, access_date="2026-12-01", started=started, completed=completed, review_after_loc_discovery=True)
    for row, expected in LITERAL.items():
        item = rows[row]
        hit, = item["matches"]
        pid = item["person_id"]
        counts = census["counts_by_printed_row"][str(row)]
        key, name = db.execute("""SELECT candidate_match_id,json_extract(evidence_json,'$.army_name')
            FROM candidate_matches WHERE person_id=? AND match_assessment='unreviewed'
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=?""",
            (pid, item["source_record_id"], hit["record_ordinal"])).fetchone()
        if (name, sum(counts.values()), counts.get("middle_agrees", 0)) != expected:
            raise ValueError(f"Recheck literal-name evidence for page 146 row {row}.")
        if row not in HOLDS:
            continue
        if any(a["person_id"] == pid for a in bundle["affiliations"]):
            raise ValueError(f"Do not publish an affiliation from a held comparison at 146/{row}.")
        note, follow, identity_hold = HOLDS[row]
        action = f"Box {CASES[row].box}: {follow}"
        update, = (u for u in bundle["person_updates"] if u["person_id"] == pid)
        attempt, = (a for a in bundle["research_attempts"] if a["person_id"] == pid)
        update.update(identity_evidence=note, next_action=action)
        if identity_hold:
            update.update(identity_status="ambiguous", research_status="needs_identity_review", archival_review_priority="high")
        attempt.update(research_notes=note, rejection_reasons=note, next_action=action)
        if row == 21:
            attempt.update(sources_reviewed=4, research_notes=note + " Codebook PDF image 173, category 6-55.")
        decisions = [(k, "plausible" if identity_hold else "accepted", note) if k == key else (k, d, msg)
                     for k, d, msg in decisions]
    return bundle, decisions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database", "comparison", "name-census"):
        parser.add_argument("--" + flag, type=Path, required=True)
    for flag in ("started", "completed"):
        parser.add_argument("--" + flag, required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        bundle, decisions = build(db, json.loads(args.comparison.read_text()), json.loads(args.name_census.read_text()),
                                  args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with CSV.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", key, decision, note, REVIEWER, bundle["bundle_version"])
                         for key, decision, note in decisions)
