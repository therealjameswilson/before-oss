"""Save adjudicated Army comparisons for page 287 without publishing card identifiers."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, RESERVE, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT

P = "b1197-p287-army-"
OUT = ROOT / "research/evidence-page287-army_batch-1197_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1197_page287_army.csv"
REVIEWER = "Before OSS: page 287 facsimile, Army name comparison, chronology, and historical civilian categories"
CASES = {
    1: Case("William D Lynch", 469, "220142", "736"),
    2: Case("Bernard L Lynn", 469, "130542", "340"),
    7: Case("Henry Lyon", 469, "090942", "049"),
    11: Case("Norman Lyon", 469, "051242", "031", layout=RESERVE),
    12: Case("Richard H Lyon", 469, "140842", "693"),
    16: Case("John M Lyons", 469, "061042", "992", layout=RESERVE),
    17: Case("John J Lyons Jr.", 469, "290842", "760"),
    19: Case("Junior M Lyons", 469, "170842", "136", occupation="Statistical clerk or compiler", image=171,
             extra="The initialized literal name is unique in the comparison corpus; Junior is printed as a given name here, not a suffix."),
    20: Case("Leo C Lyons", 469, "270846", "345"),
    23: Case("William W Lytzen", 469, "240243", "554", occupation="Utility-service work, not elsewhere classified", image=174,
             extra="The initialized literal name is unique. The category gives no utility, utility type, or actual work dates."),
    24: Case("William J Mabie", 470, "061143", "097", occupation="Manager or official, not elsewhere classified", image=171,
             extra="The initialized literal name is unique. The broad managerial and official category does not distinguish an executive title, employing organization, or industry."),
    34: Case("Ronald J MacCallum", 470, "030144", "992", alignment="name_conflict", spacing_only=True),
    35: Case("Achille Maccarone", 470, "300642", "686", prior_attempts=1, preserve_status="occupation_only_found",
             extra="The literal name is unique, and dated published sources independently place Army entry in 1942 after the worker's coal and steel jobs. Neither the card nor those sources names a company."),
    36: Case("Chester C Maccarone", 470, "020143", "799", occupation="Apprentice to another trade (unspecified)", image=175,
             extra="The initialized literal name is unique. The category gives no trade or employer, and no occupation is carried over from the separate Achille filing."),
    41: Case("Ernest J MacDonald", 470, "030144", "992", alignment="name_conflict", spacing_only=True),
    46: Case("Robert W MacDonald", 470, "050342", "783", alignment="name_conflict", spacing_only=True),
}
LITERAL = {
    1: ("LYNCH WILLIAM D", 286, 18),
    2: ("LYNN BERNARD L", 5, 2),
    7: ("LYON HENRY H", 5, 0),
    11: ("LYON NORMAN", 10, 0),
    12: ("LYON RICHARD H", 35, 1),
    16: ("LYONS JOHN M", 283, 17),
    17: ("LYONS JOHN J", 283, 56),
    19: ("LYONS JUNIOR M", 1, 1),
    20: ("LYONS LEO C", 16, 1),
    23: ("LYTZEN WILLIAM W", 1, 1),
    24: ("MABIE WILLIAM J", 1, 1),
    34: ("MAC CALLUM RONALD J", 0, 0),
    35: ("MACCARONE ACHILLE", 1, 0),
    36: ("MACCARONE CHESTER C", 1, 1),
    41: ("MAC DONALD ERNEST J", 0, 0),
    46: ("MAC DONALD ROBERT W", 12, 4),
}
HOLDS = {
    1: ("Eighteen of 286 literal Army names have D. An agreeing field distinguishes this candidate card, but an independent dated locality or posting is still necessary to assign the earlier driving category.",
        "Compare the corporal's signed initial posting, locality and civilian work statement."),
    2: ("Two of five literal Army names have L. The field is a lead, but no independent service posting or location confirms which Bernard Lynn filing can be associated with the earlier gardening category.",
        "Find a signed middle name, wartime station and work chronology."),
    7: ("The index prints no middle initial while this card prints H. Five Army records have the literal name stem; none supplies a second independent identifier for the original filing. The engineer category is not assigned.",
        "Check signed middle name and a corroborating posting or employer before adopting the extra initial."),
    11: ("Ten literal Army records share the name stem. This is an Army Reserve entry, not a teaching appointment or proof of active OSS duty; no independent dated source identifies this ungraded filing.",
         "Find the signed activation and wartime posting, then check any school or personnel directory."),
    12: ("One of 35 literal Army names has H., but no independent dated duty or locality confirms this filing. The category is withheld despite the exact protected field.",
         "Compare the original dated duty and hometown against the Army record and investigate the earlier workplace."),
    16: ("Seventeen of 283 literal Army names have M. An Army Reserve category does not name a school or prove attendance. No independent dated posting ties the card to this original.",
         "Find the signed wartime posting and educational evidence; keep the other Lyons filings separate."),
    17: ("Fifty-six literal records have the middle initial J.; three combine J. and Jr. The exact card omits the printed suffix. Neither the filling-station or parking category nor the separate John J. Lyons P-2 filing is assigned to this original.",
         "Compare both signed dossiers for the suffix, dates and duty; do not merge the neighboring originals."),
    20: ("The candidate is dated August 1946, after OSS dissolved. Neither the later civilian category nor the date shows a pre-OSS role, and no independent wartime posting ties it to this filing.",
         "Locate a signed wartime assignment and pre-1945 career record separate from later Army entry."),
    34: ("The Army and index spellings differ at a word boundary. The exact field and spacing-normalized name are a lead; the card names no school and no signed independent document confirms the spelling variant here.",
         "Confirm the signed surname, date of first posting and any actual attendance."),
    41: ("The Army card splits the family name. It shares the entry date of the unrelated MacCallum candidate on this page, which is not independent corroboration of either spelling variant or enrollment.",
         "Check the signed surname and separate wartime posting before looking for an institution."),
    46: ("The exact card splits the surname; four of twelve literal candidates with the unspaced name stem have W. No independent wartime posting distinguishes the card from the other Robert MacDonald leads. The adjoining Robert H. filing remains separate.",
         "Confirm W., the signed wartime posting and civilian work statement; do not merge Robert H."),
}


def build(db, comparison, census, started, completed):
    if census["suffix_counts_by_printed_row"]["17"] != {
        "suffix_absent": 260, "suffix_agrees": 22, "both_agree": 3, "suffix_differs": 1,
    }:
        raise ValueError("Recheck the John J. Lyons suffix comparisons at 287/17.")
    padded, = [r for r in comparison["rows"] if r["page"] == 287 and r["row"] == 3]
    if padded["comparison_basis"] != "seven_digit_zero_padded_lead" or len(padded["matches"]) != 1:
        raise ValueError("Recheck the separate padded-only lead at 287/3.")
    bundle, decisions = build_exact_page(db, comparison=comparison, census=census, page=287, prefix=P, cases=CASES,
        reviewer=REVIEWER, access_date="2026-12-01", started=started, completed=completed)
    rows = {r["row"]: r for r in comparison["rows"] if r["page"] == 287}
    for row, (name, total, middle) in LITERAL.items():
        item = rows[row]
        counts = census["counts_by_printed_row"][str(row)]
        hit, = item["matches"]
        observed = db.execute("""SELECT candidate_match_id, json_extract(evidence_json,'$.army_name')
            FROM candidate_matches WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'""",
            (item["person_id"], item["source_record_id"], hit["record_ordinal"])).fetchone()
        if (sum(counts.values()), counts.get("middle_agrees", 0)) != (total, middle) or observed[1] != name:
            raise ValueError(f"Recheck the literal name and census at 287/{row}.")
        if row not in HOLDS:
            continue
        if any(a["person_id"] == item["person_id"] for a in bundle["affiliations"]):
            raise ValueError(f"Cannot publish an occupational category from the held lead at 287/{row}.")
        rationale, action = HOLDS[row]
        action = f"Box {CASES[row].box}: {action}"
        update, = [u for u in bundle["person_updates"] if u["person_id"] == item["person_id"]]
        attempt, = [a for a in bundle["research_attempts"] if a["person_id"] == item["person_id"]]
        update.update(identity_status="ambiguous", identity_evidence=rationale, research_status="needs_identity_review",
                      archival_review_priority="high", next_action=action)
        attempt.update(research_notes=rationale, rejection_reasons=rationale, next_action=action)
        decisions = [(k, "plausible", rationale) if k == observed[0] else (k, d, n) for k, d, n in decisions]
    return bundle, decisions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database", "comparison", "name-census"):
        parser.add_argument("--" + flag, type=Path, required=True)
    for flag in ("started", "completed"):
        parser.add_argument("--" + flag, required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)) as db:
        evidence, decisions = build(db, json.loads(args.comparison.read_text()), json.loads(args.name_census.read_text()),
                                    args.started, args.completed)
    EvidenceBundle.model_validate(evidence)
    OUT.write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with CSV.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", key, decision, note, REVIEWER, evidence["bundle_version"])
                         for key, decision, note in decisions)
