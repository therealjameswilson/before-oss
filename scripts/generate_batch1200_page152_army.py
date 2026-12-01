"""Review the entire exact Army cohort on index page 152."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT

P = "b1200-p152-army-"
OUT = ROOT / "research/evidence-page152-army_batch-1200_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1200_page152_army.csv"
REVIEWER = "Before OSS: printed page 152, exact fields, literal-name census and occupation codebook"
CASES = {
    5: Case("Mario J Forte", 244, "071242", "788"),
    7: Case("Theodore G Fortier", 244, "141041", "240", occupation="Recreation or amusement attendant, not elsewhere classified",
            image=172, extra="Only one of four literal records agrees on G. The exact field is nonshared. No venue or employer is named."),
    8: Case("Virgil A Fortney", 245, "040144", "983", alignment="name_conflict"),
    9: Case("Walter H Fortuna", 245, "201045", "373"),
    12: Case("Frank Forzano", 245, "150743", "558", occupation="Meatcutter, except slaughtering and packing houses",
             image=174, extra="The literal name is unique and the exact field is nonshared; the category does not name a shop or employer."),
    15: Case("Bertrand R Foss", 245, "260443", "064", occupation="Surveyor category",
             image=171, extra="The distinctive literal initialized name is unique. The category identifies no firm, project or assignment dates."),
    22: Case("Alfred W Foster Jr.", 245, "210942", "993"),
    24: Case("Carl L Foster", 245, "100741", "878"),
    28: Case("James P Foster", 245, "181043", "002"),
    31: Case("Joseph A Foster", 245, "231142", "039"),
    40: Case("Walter W Foster", 245, "150345", "678"),
    42: Case("Dionisius Fotinatos", 245, "121042", "226", alignment="name_conflict"),
}
LITERAL = {
    5: ("FORTE MARIO J", 6, 3), 7: ("FORTIER THEODORE G", 4, 1),
    8: ("FORTNEY VIRGI A", 2, 0), 9: ("FORTUNA WALTER H", 5, 2),
    12: ("FORZANO FRANK", 1, 0), 15: ("FOSS BERTRAND R", 1, 1),
    22: ("FOSTER ALFRED W", 29, 4), 24: ("FOSTER CARL L", 47, 1),
    28: ("FOSTER JAMES P", 465, 12), 31: ("FOSTER JOSEPH A", 106, 15),
    40: ("FOSTER WALTER WILLIAM", 94, 6), 42: ("FOTINATOS DIONISIOS", 0, 0),
}
HOLDS = {
    5: ("Three of six literal Mario Forte records have J. The exact field agrees but no named employer, locality or independent assignment resolves the competition.",
        "Find full J. and a separate dated locality or service record before assigning a work category."),
    8: ("The index prints Virgil A.; the Army transcription reads Virgi A. The exact field and A. agree, but this may be a truncation rather than a proved variant. No literal Virgil candidate supplies A.; independent service with the same mark has not been verified.",
        "Compare the original Army card and signed index dossier for the spelling and a separate first posting."),
    9: ("Two of five literal Walter Fortuna entries give H. The matched card is dated October 20, 1945, after OSS dissolution. It cannot establish a pre-OSS occupation or chronology.",
        "Require a separately dated earlier assignment or employer; do not assume reenlistment or attribute the late card to earlier service."),
    22: ("The index prints Jr. alongside Alfred, while the Army reading has no suffix. Four of 29 literal records have W. but the exact protected field cannot settle the missing suffix or name alternatives alone.",
         "Verify full W., suffix and corroborating locality or posting independently of the Army card."),
    24: ("Only one of 47 literal Carl Foster records supplies L., and three do not state a middle initial. The exact field is one useful link, but no independent posting or locality settles which common-name filing this was.",
         "Find complete L. and a separate dated pre-service locality before attaching the July 1941 civilian category."),
    28: ("Twelve of 465 literal Army records give James P Foster. The index and exact field do not add a second identifier beyond the name and service field.",
         "Check full P., first duty and another dated unit or locality before assigning an earlier job."),
    31: ("Fifteen of 106 literal records give Joseph A Foster. The exact protected field agrees, yet the Army category and initial do not distinguish the indexed original with independent evidence.",
         "Verify full A., original service type and an early locality or employer beyond the Army record."),
    40: ("Six of 94 Walter Foster records agree on W. The matched Army card expands it to William; the index does not. The early work category and name expansion remain unassigned.",
         "Verify the full signed middle name and an independent dated posting, not the initial alone."),
    42: ("The printed given name is Dionisius; the exact-field Army candidate spells it Dionisios. An alternate transliteration is plausible but unproved and the literal index form has no separate Army hit.",
         "Compare the signed names, spelling or transliteration and early locality before assigning the recorded civilian category."),
}


def build(db, comparison, census, started, completed):
    evidence, decisions = build_exact_page(db, comparison=comparison, census=census, page=152, prefix=P, cases=CASES,
        reviewer=REVIEWER, access_date="2026-12-01", started=started, completed=completed)
    rows = {r["row"]:r for r in comparison["rows"] if r["page"] == 152}
    for row, (name, total, middle) in LITERAL.items():
        item = rows[row]
        counts = census["counts_by_printed_row"][str(row)]
        hit, = item["matches"]
        record = db.execute("""SELECT candidate_match_id,json_extract(evidence_json,'$.army_name')
            FROM candidate_matches WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'""",
            (item["person_id"], item["source_record_id"], hit["record_ordinal"])).fetchone()
        if (sum(counts.values()), counts.get("middle_agrees", 0)) != (total, middle) or not record or record[1] != name:
            raise ValueError(f"Recheck the literal name and census at 152/{row}.")
        if row not in HOLDS:
            continue
        if any(a["person_id"] == item["person_id"] for a in evidence["affiliations"]):
            raise ValueError(f"The held lead cannot yield a claim at 152/{row}.")
        note, action = HOLDS[row]
        action = f"Box {CASES[row].box}: {action}"
        update, = [u for u in evidence["person_updates"] if u["person_id"] == item["person_id"]]
        attempt, = [a for a in evidence["research_attempts"] if a["person_id"] == item["person_id"]]
        update.update(identity_status="ambiguous", identity_evidence=note, research_status="needs_identity_review",
                      next_action=action, archival_review_priority="high")
        attempt.update(research_notes=note, rejection_reasons=note, next_action=action)
        decisions = [(k, "plausible", note) if k == record[0] else (k, d, n) for k, d, n in decisions]
    return evidence, decisions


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
