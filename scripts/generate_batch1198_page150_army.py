"""Review the eight exact Army candidates on the original page 150."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT

P = "b1198-p150-army-"
OUT = ROOT / "research/evidence-page150-army_batch-1198_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1198_page150_army.csv"
REVIEWER = "Before OSS: printed page 150, exact field, literal name and historical Army category review"
CASES = {
    4: Case("Ferard F.X. Foley", 242, "160743", "150", alignment="name_conflict"),
    7: Case("Peter F Foley", 242, "270241", "957"),
    13: Case("Salvatore Folsoi", 242, "180543", "072", occupation="Retail manager category", image=171,
             extra="The distinctive literal name is unique; this category names no store or dated civilian appointment."),
    17: Case("Ralph H Fong", 242, "250343", "794", occupation="Machinist’s apprentice category", image=175,
             extra="Only one of two literal names supplies H. and the protected field independently agrees. No shop, school or employer is named."),
    30: Case("Jack Forbes", 242, "050341", "736"),
    35: Case("Costanzo Forcione", 243, "070743", "105", occupation="General-office clerk category", image=171,
             extra="The distinctive literal name is unique. Neither the office nor the clerk’s dated employment is identified."),
    38: Case("Frank J Ford", 243, "300443", "048"),
    44: Case("Merton A Ford", 243, "161143", "097", occupation="Manager or official, not elsewhere classified", image=171,
             extra="The initialized literal name is unique. This broad category separates neither a particular title nor named institution."),
}
LITERAL = {
    4: ("FOLEY GVJARD F", 0, 0), 7: ("FOLEY PETER F", 11, 3), 13: ("FOLSOI SALVATORE", 1, 0),
    17: ("FONG RALPH H", 2, 1), 30: ("FORBES JACK", 10, 0), 35: ("FORCIONE COSTANZO", 1, 0),
    38: ("FORD FRANK J", 70, 9), 44: ("FORD MERTON A", 1, 1),
}
HOLDS = {
    4: ("conflicting", "conflicting_sources",
        "The OSS facsimile distinctly prints Ferard and F.X.; the Army transcription prints Gvjard and F. The exact field and surname are a lead, but the nonstandard given-name transcription could reflect an underlying transcription error or a different record. Do not correct either spelling or transfer the Army category.",
        "Compare the original Army image and signed OSS application for both initials and the first name before assigning any date or earlier work."),
    7: ("ambiguous", "needs_identity_review",
        "Three of eleven literal Army names have F. The field agrees, but no independent early locality or posting identifies the printed PFC. The February 1941 category is withheld.",
        "Verify complete F., dated first unit and an independent pre-service locality or named workplace."),
    30: ("ambiguous", "needs_identity_review",
         "Ten Army names use the literal Jack Forbes string. Neither the protected field nor March 1941 card gives independent confirmation that the driving category belongs to this indexed original.",
         "Check whether Jack is the signed given name or a variant; require a dated locality and posting independent of the Army card."),
    38: ("ambiguous", "needs_identity_review",
         "Nine of seventy literal Army names have J. No independent dated assignment or civilian locality links the draftsmanship category to this filing. Nearby Ford profiles remain separate.",
         "Verify signed full J., first posting and a second matching locality before assigning a civilian occupation."),
}


def build(db, comparison, census, started, completed):
    bundle, decisions = build_exact_page(db, comparison=comparison, census=census, page=150, prefix=P, cases=CASES,
        reviewer=REVIEWER, access_date="2026-12-01", started=started, completed=completed)
    rows = {r["row"]: r for r in comparison["rows"] if r["page"] == 150}
    for row, (name, total, middle) in LITERAL.items():
        item = rows[row]
        counts = census["counts_by_printed_row"][str(row)]
        hit, = item["matches"]
        record = db.execute("""SELECT candidate_match_id,json_extract(evidence_json,'$.army_name')
            FROM candidate_matches WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'""",
            (item["person_id"], item["source_record_id"], hit["record_ordinal"])).fetchone()
        if (sum(counts.values()), counts.get("middle_agrees", 0)) != (total, middle) or record[1] != name:
            raise ValueError(f"Recheck the literal name and census at 150/{row}.")
        if row not in HOLDS:
            continue
        if any(a["person_id"] == item["person_id"] for a in bundle["affiliations"]):
            raise ValueError(f"The held lead cannot yield a claim at 150/{row}.")
        identity, status, note, action = HOLDS[row]
        action = f"Box {CASES[row].box}: {action}"
        update, = [u for u in bundle["person_updates"] if u["person_id"] == item["person_id"]]
        attempt, = [a for a in bundle["research_attempts"] if a["person_id"] == item["person_id"]]
        update.update(identity_status=identity, identity_evidence=note, research_status=status, next_action=action,
                      archival_review_priority="high")
        attempt.update(research_notes=note, rejection_reasons=note, next_action=action)
        decisions = [(k, "plausible", note) if k == record[0] else (k, d, n) for k, d, n in decisions]
    return bundle, decisions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database", "comparison", "name-census"):
        parser.add_argument("--"+flag, type=Path, required=True)
    for flag in ("started", "completed"):
        parser.add_argument("--"+flag, required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        evidence, decisions = build(db, json.loads(args.comparison.read_text()), json.loads(args.name_census.read_text()),
                                    args.started, args.completed)
    EvidenceBundle.model_validate(evidence)
    OUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    with CSV.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", key, decision, note, REVIEWER, evidence["bundle_version"])
                         for key, decision, note in decisions)
