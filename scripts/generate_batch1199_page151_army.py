"""Adjudicate all 18 exact Army candidates on printed page 151."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, RESERVE, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT

P = "b1199-p151-army-"
OUT = ROOT / "research/evidence-page151-army_batch-1199_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1199_page151_army.csv"
REVIEWER = "Before OSS: printed page 151, exact field, literal Army name and occupation category review"
CASES = {
    3: Case("Stephen R Ford", 243, "120541", "788", occupation="Warehousing or materials-handling work, not elsewhere classified", image=175,
            extra="The Army corpus has only one exact R.; the protected field also agrees. The May 1941 category predates OSS, but names no workplace."),
    4: Case("Truman M Ford", 243, "210742", "902", layout=RESERVE,
            occupation="Automobile manufacturing work, not elsewhere classified", image=174,
            extra="Only one Army name supplies M. The Reserve entry identifies neither a manufacturer nor an activation or transfer date."),
    5: Case("Wallace S Ford", 243, "230843", "105", occupation="General-office clerk category", image=171,
            extra="Only one of twelve literal names supplies S.; the protected field also agrees. The workplace is not specified."),
    6: Case("Clay J Fore", 243, "090343", "661", occupation="Boot and shoe manufacturing work", image=173,
            extra="The unique initialized Army name supplies a broad industry category but no employer or specific duties."),
    8: Case("John Thomas, Foreman", 243, "010443", "599"),
    10: Case("Robert G Foreman", 243, "190345", "306"),
    11: Case("Bertram R Forer", 243, "300942", "028", occupation="Statistician category", image=171,
             extra="The literal initialized name is unique. Statistician is the Army card’s civilian category, not proof of an employer or an OSS job."),
    17: Case("Jerome G Forman", 243, "301142", "992", layout=RESERVE),
    20: Case("John Formica", 244, "020343", "999"),
    22: Case("George J Fornes", 244, "220343", "878", occupation="Machine-shop or related work, not elsewhere classified", image=174,
             extra="Only one of two literal Army names supplies J. The category does not identify a machine shop or other employer."),
    26: Case("Charles J Forno", 244, "030444", "072", occupation="Retail manager category", image=171,
             extra="The unique initialized name and exact protected field link the sources; the card names no retailer or job duration."),
    28: Case("Robert Forrest", 244, "020742", "373"),
    29: Case("Robert L Forrest", 244, "050542", "306"),
    32: Case("Patrick J Forrester", 244, "100243", "138", layout=RESERVE, occupation="Stock clerk category", image=171,
             extra="The Reserve record’s unique initialized name and exact field agree; neither workplace nor active duty is dated by the category."),
    33: Case("Roy W Forslund", 244, "151042", "108", occupation="Insurance clerk, not elsewhere classified", image=171,
             extra="Only one of two Army names supplies W. No insurance company or length of employment is named."),
    36: Case("Lawrence L Forster", 244, "100942", "025", layout=RESERVE),
    39: Case("Frederick O Forsyth", 244, "030243", "072", occupation="Retail manager category", image=171,
             extra="Only one of four literal Army names supplies O.; the category names neither a store nor an employment interval."),
    46: Case("William F Forsyth", 244, "170144", "992", occupation="Student category", image=304,
             extra="Only one of twenty-five Army names supplies F. The January 1944 record postdates the reviewed amendment and identifies no school or employer."),
}
LITERAL = {
    3: ("FORD STEPHEN R", (3, 1)), 4: ("FORD TRUMAN M", (2, 1)),
    5: ("FORD WALLACE S", (12, 1)), 6: ("FORE CLAY J", (1, 1)),
    8: ("FOREMAN JOHN T JR", None), 10: ("FOREMAN ROBERT G", (41, 1)),
    11: ("FORER BERTRAM R", (1, 1)), 17: ("FORMAN JEROME G", (5, 2)),
    20: ("FORMICA JOHN", (3, 0)), 22: ("FORNES GEORGE J", (2, 1)),
    26: ("FORNO CHARLES J", (1, 1)), 28: ("FORREST ROBERT", (46, 0)),
    29: ("FORREST ROBERT L", (46, 5)), 32: ("FORRESTER PATRICK J", (1, 1)),
    33: ("FORSLUND ROY W", (2, 1)), 36: ("FORSTER LAWRENCE L", (3, 2)),
    39: ("FORSYTH FREDERICK O", (4, 1)), 46: ("FORSYTH WILLIAM F", (25, 1)),
}
HOLDS = {
    8: ("The index prints John Thomas, in the given-name field; the Army transcription gives John T Jr. "
        "The protected field agrees, but the initial does not independently expand to Thomas and the index does not explicitly print Jr. "
        "The literal single-given-name census excludes this row.",
        "Verify the signed name, suffix and a separate dated locality or unit; withhold the Army category."),
    10: ("The exact protected field and G. agree but there are 41 Robert Foreman entries in the Army corpus. "
         "No separate locality or posting links the March 1945 card to the indexed person.",
         "Check full G. and an independent posting or civilian address locality, without publishing any address."),
    17: ("Two of five Army names give Jerome G Forman. The protected field is not sufficient with the competing initialized name. "
         "The November 1942 Reserve entry also predates the reviewed instruction for the amended student code.",
         "Confirm the signed name, dated institution and military sequence; do not infer enrollment."),
    20: ("Three Army names give John Formica; the index lacks a middle initial, and code 999 supplies no interpretable occupation.",
         "Compare full name and a second matching wartime posting or locality. Do not infer unemployment."),
    28: ("Forty-six literal Army records use the given name and surname, including candidates with middle information. "
         "The printed row has no middle initial. No independent locality or posting supports transferring the dates or codes.",
         "Compare the signed full name and first posting; do not merge the adjacent Robert L Forrest filing."),
    29: ("Five of 46 literal records give Robert L Forrest. "
         "The May 1942 Army date precedes OSS formation, but timing cannot settle identity.",
         "Link the signed L. to an independent dated locality, unit or employer, and keep the uninitialed filing separate."),
    36: ("Two of three literal records give Lawrence L Forster. The protected field and Reserve entry are one potential linkage; "
         "no independent pharmacy record or first posting corroborates it.",
         "Verify the middle name and find an independently dated professional registration or posting before assigning a profession."),
}


def build(db, comparison, census, started, completed):
    bundle, decisions = build_exact_page(db, comparison=comparison, census=census, page=151, prefix=P, cases=CASES,
        reviewer=REVIEWER, access_date="2026-12-01", started=started, completed=completed)
    rows = {r["row"]:r for r in comparison["rows"] if r["page"] == 151}
    for row, (name, expected) in LITERAL.items():
        item = rows[row]
        counts = census["counts_by_printed_row"].get(str(row))
        actual = (sum(counts.values()), counts.get("middle_agrees", 0)) if counts is not None else None
        hit, = item["matches"]
        record = db.execute("""SELECT candidate_match_id,json_extract(evidence_json,'$.army_name')
            FROM candidate_matches WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'""",
            (item["person_id"], item["source_record_id"], hit["record_ordinal"])).fetchone()
        if actual != expected or not record or record[1] != name:
            raise ValueError(f"Recheck the literal name and census at 151/{row}.")
        if row not in HOLDS:
            continue
        if any(a["person_id"] == item["person_id"] for a in bundle["affiliations"]):
            raise ValueError(f"The held lead cannot yield a claim at 151/{row}.")
        note, action = HOLDS[row]
        action = f"Box {CASES[row].box}: {action}"
        update, = [u for u in bundle["person_updates"] if u["person_id"] == item["person_id"]]
        attempt, = [a for a in bundle["research_attempts"] if a["person_id"] == item["person_id"]]
        update.update(identity_status="ambiguous", identity_evidence=note, research_status="needs_identity_review",
                      next_action=action, archival_review_priority="high")
        attempt.update(research_notes=note, rejection_reasons=note, next_action=action)
        decisions = [(k, "plausible", note) if k == record[0] else (k, d, n) for k, d, n in decisions]
    return bundle, decisions


def main():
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


if __name__ == "__main__":
    main()
