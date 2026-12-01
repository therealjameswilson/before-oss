"""Review all exact Army comparisons for page 285 without accepting mismatched names."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, RESERVE, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT

P = "b1195-p285-army-"
OUT = ROOT / "research/evidence-page285-army_batch-1195_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1195_page285_army.csv"
REVIEWER = "Before OSS: page 285 exact fields, literal names and dated Army categories"
CASES = {
    3: Case("Ben K Luck", 466, "120844", "992"),
    9: Case("Russell W Ludeman", 466, "271042", "497", layout=RESERVE,
            occupation="Electrician category", image=174,
            extra="The literal initialized name is unique. Reserve entry does not establish active-duty or OSS timing, specialty, or employer."),
    11: Case("Philip A Ludwick", 466, "080743", "101",
             occupation="Bookkeeper or cashier, except bank cashiers", image=171,
             extra="The literal initialized name is unique. The combined group does not resolve which job was held."),
    19: Case("Joseph L Luf", 466, "110543", "913",
             occupation="Miscellaneous-product manufacturing, not elsewhere classified", image=174,
             extra="The literal initialized name is unique. The group includes the 9-13 class and does not name a product, plant, or trade."),
    22: Case("Joseph A Luizzi", 466, "280643", "583",
             occupation="Mechanic or repair worker, not elsewhere classified", image=175,
             extra="Two literal given and family names occur, but only one supplies the printed A. The other lacks an initial; it is not adopted as a second filing for this person."),
    28: Case("Fred Lukoff", 467, "230942", "006",
             occupation="Author, editor, or reporter (combined category)", image=170,
             extra="One literal Army name occurs; the category does not pick a title. Published language research is not evidence of being a newspaper employee."),
    29: Case("Steve H Lukuchko", 467, "240142", "578", occupation="Millwright category", image=175,
             extra="The literal initialized name is unique. The January 1942 date precedes OSS; no mill or employer is named."),
    30: Case("Christ G Lulas", 467, "241142", "229", alignment="name_conflict"),
    31: Case("Mark L Lulley", 467, "231143", "530", alignment="middle_disagreement"),
    39: Case("Loyal G Lundegard", 467, "020643", "992", occupation="Student category", image=304,
             extra="The literal initialized name is unique. No institution, program, teaching post, or attendance dates are inferred."),
    41: Case("Henry M Lundh", 467, "180343", "992", alignment="middle_disagreement"),
}

# The machine-level name hint can agree on an initial while truncating the
# significance of the rest of the name field. The literal strings govern review.
EXCEPTIONS = {
    3: ("LUCK BEN KLAUE M", "plausible", "ambiguous", "needs_identity_review",
        "The Army field reads Luck Ben Klaue M, not the literal Ben K. Luck shown on the original. The automated prefix agrees on K but does not explain Klaue or the additional M. A corrupted or composite name is possible; do not assign the student category."),
    30: ("LULAS CHRIS G", "plausible", "ambiguous", "needs_identity_review",
         "Chris G. on the Army card is close to, but not identical with, Christ G. in the OSS original. The exact field is a lead; neither the possible short form nor the occupation is accepted without a separate name source."),
    31: ("LULLEY MARK K", "rejected", "conflicting", "conflicting_sources",
         "The Army card gives Mark K. Lulley and the original gives Mark L. Lulley. Neither missing nor conflicting middle information is normalized away. Do not transfer the Army candidate’s earlier trade to this profile."),
    41: ("LUNDH HENRY N", "rejected", "conflicting", "conflicting_sources",
         "The Army card gives Henry N. Lundh and the original gives Henry M. Lundh. The shared first and last names do not resolve the incompatible initials. Do not transfer the student category or a date to this profile."),
}
NAME_COUNTS = {3:(1,1), 9:(1,1), 11:(1,1), 19:(1,1), 22:(2,1), 28:(1,0), 29:(1,1),
               30:(0,0), 31:(1,0), 39:(1,1), 41:(1,0)}


def build(db, comparison, census, started, completed):
    bundle, decisions = build_exact_page(db, comparison=comparison, census=census, page=285, prefix=P,
        cases=CASES, reviewer=REVIEWER, access_date="2026-12-01", started=started, completed=completed)
    rows = {r["row"]: r for r in comparison["rows"] if r["page"] == 285}
    for row, expected in NAME_COUNTS.items():
        counts = census["counts_by_printed_row"][str(row)]
        if (sum(counts.values()), counts.get("middle_agrees", 0)) != expected:
            raise ValueError(f"Recheck the literal name census at p. 285/{row}.")
    for row, (name, decision, identity, status, reason) in EXCEPTIONS.items():
        item = rows[row]
        hit, = item["matches"]
        key, actual = db.execute("""
            SELECT candidate_match_id,json_extract(evidence_json,'$.army_name') FROM candidate_matches
            WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=? AND
            json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """, (item["person_id"], item["source_record_id"], hit["record_ordinal"])).fetchone()
        if actual != name:
            raise ValueError(f"Recheck the literal Army name at p. 285/{row}.")
        if any(a["person_id"] == item["person_id"] for a in bundle["affiliations"]):
            raise ValueError(f"An unresolved match cannot contribute an occupation: 285/{row}.")
        update, = [u for u in bundle["person_updates"] if u["person_id"] == item["person_id"]]
        attempt, = [a for a in bundle["research_attempts"] if a["person_id"] == item["person_id"]]
        follow = f"Box {CASES[row].box}: request the signed name and original service and employment chronology."
        update.update(identity_status=identity, identity_evidence=reason, research_status=status,
                      archival_review_priority="high", next_action=follow)
        attempt.update(research_notes=reason, rejection_reasons=reason, next_action=follow)
        decisions = [(k, decision, reason) if k == key else (k, d, n) for k, d, n in decisions]
    return bundle, decisions


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for flag in ("database", "comparison", "name-census"):
        p.add_argument("--"+flag, type=Path, required=True)
    p.add_argument("--started", required=True)
    p.add_argument("--completed", required=True)
    a = p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle, decisions = build(db, json.loads(a.comparison.read_text()), json.loads(a.name_census.read_text()), a.started, a.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    with CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", key, status, note, REVIEWER, bundle["bundle_version"]) for key, status, note in decisions)
