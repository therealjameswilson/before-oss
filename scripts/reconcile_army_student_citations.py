"""Correct the reviewed 992 citation date in a working copy of the private database.

Run after importing earlier evidence bundles and before exporting public data.
Dry-run by default. This updates current claim wording and locators, not the
archived evidence bundles, attempts, review decisions, grades, or classifications.
"""

import argparse
import json
import sqlite3
from pathlib import Path

from oss_research.db import utc_now
from oss_research.evidence import _stable_id
from scripts.generate_batch1061_bundle import sources as official

EARLIEST = "The August 28, 1942 War Department amendment lists 992 as a student category."
LIMIT = "The Army code is a record-level observation; it does not independently establish enrollment or its dates."
AMENDMENT = "Physical p. 304 (printed p. 284), TM 12-310 Change 11, Aug. 28, 1942; code 9 92, Students"
LATER = "Physical pp. 63 and 65; November 1, 1945 TM 12-305 §11(b)(3), later corroboration of the student definition"
SOURCE_KEY = "army-tm12-310-change11-code992-1942-08-28"
EDITS = (
    ("The contemporary May 1943 manual defines it as an aggregate code for students.", EARLIEST),
    ("The May 1943 manual defines this code as an aggregate for students.", EARLIEST),
    ("The Army entry is later than the May 1943 instruction defining student code 992.", EARLIEST),
    ("The Army entry postdates the May 1943 instruction defining student code 992.", EARLIEST),
    ("The entry is later than the May 1943 instruction defining aggregate student code 992.", EARLIEST),
    ("The June 1943 entry postdates the May 1943 instruction assigning code 992 to student records.",
     "The June 1943 entry has code 992. " + EARLIEST),
    ("The October 1943 Army entry is later than the May 1943 instruction defining aggregate student code 992.",
     "The October 1943 entry has code 992. " + EARLIEST),
    ("The June 1943 record is later than the applicable May 1943 instruction for aggregated student code 992.",
     "The June 1943 entry has code 992. " + EARLIEST),
    ("The standard-layout June 1943 entry uses civilian code 992, defined as an aggregate for students in the applicable 1943 instruction.",
     "The standard-layout June 1943 entry uses civilian code 992. " + EARLIEST),
    ("The May 1943 instruction describes code 992 as an aggregate student category.", EARLIEST),
    ("The exact match establishes the Army identity, but the entry is earlier than the verified May 1943 instruction for interpreting code 992.",
     "The exact match establishes the Army identity. " + LIMIT),
    ("The November 1942 entry also predates the verified May 1943 instruction for code 992.",
     "The November 1942 Army code remains a candidate until identity is settled."),
    ("Code 992 occurs before the May 1943 student-code instruction used here.",
     "The code 992 observation remains a candidate until the suffix discrepancy is settled."),
    ("The November 1942 entry predates the verified May 1943 instruction for code 992.",
     "The November 1942 entry records code 992. " + LIMIT),
    ("The December 1942 reserve entry predates the verified 1943 instruction on code 992.",
     "The December 1942 reserve entry records code 992; verify the reserve layout before interpreting it."),
    ("The November 1942 reserve entry predates the verified 1943 instruction on code 992.",
     "The November 1942 reserve entry records code 992; verify the reserve layout before interpreting it."),
    ("The February 1943 entry predates the verified instruction on code 992.",
     "Do not infer an institution or the OSS chronology from the February 1943 code alone."),
    ("The verified student-code instructions are later than this February 1943 entry.",
     "Verify the card layout and independently confirm dates for this February 1943 entry."),
    ("Code 992 predates the applicable 1943 instruction checked here, so a student or employment claim is withheld.",
     "The coded observation remains archival context only pending independent corroboration of earlier status."),
    ("The student-code instruction used here also postdates the entry.",
     "Do not assign the Army code to this filing until the name discrepancy is resolved."),
)
LOCATORS = {
    "Physical pp. 44–46 and 65, entry layouts and May 1943 civilian occupation instructions":
        "Physical pp. 44–46, enlistment layout; pp. 63 and 65, November 1945 civilian-occupation instructions",
    "Physical pp. 44–46 and 65, Army forms and 1943 code 992 instruction":
        "Physical pp. 44–46, Army forms; pp. 63 and 65, November 1945 corroboration of code 992",
    "Physical p. 65; May 1943 student-code instruction": LATER,
    "Physical p. 65, May 1943 instructions": LATER,
}
TEXT_COLUMNS = {
    "person_entities": ("person_id", ("identity_evidence", "next_action")),
    "affiliations": ("affiliation_id", ("research_notes",)),
    "claims": ("claim_id", ("claim_text", "evidence_paraphrase", "identity_match_assessment", "temporal_assessment", "match_notes")),
}


def correct_text(value: str) -> str:
    for old, new in EDITS:
        value = value.replace(old, new)
    return value


def reconcile(conn: sqlite3.Connection) -> dict[str, int]:
    conn.row_factory = sqlite3.Row
    counts = dict(person_entities=0, affiliations=0, claims=0, source_locators=0, link_locators=0, new_citations=0)
    claims = set()
    for table, (pk, columns) in TEXT_COLUMNS.items():
        for row in conn.execute(f"SELECT {pk}, {', '.join(columns)} FROM {table}").fetchall():
            edits = {c: correct_text(row[c]) for c in columns if row[c] and correct_text(row[c]) != row[c]}
            if not edits:
                continue
            conn.execute(f"UPDATE {table} SET {', '.join(c+'=?' for c in edits)} WHERE {pk}=?",
                         (*edits.values(), row[pk]))
            counts[table] += 1
            if table == "claims":
                claims.add(row[pk])

    _, _, tech, codes = official()
    for old, new in LOCATORS.items():
        counts["source_locators"] += conn.execute("UPDATE sources SET locator=? WHERE stable_url=? AND locator=?",
                                                    (new, tech["stable_url"], old)).rowcount
        rows = conn.execute("""SELECT cs.claim_id, cs.source_id FROM claim_sources cs JOIN sources s USING(source_id)
                               WHERE s.stable_url=? AND cs.locator_override=?""", (tech["stable_url"],old)).fetchall()
        for row in rows:
            conn.execute("UPDATE claim_sources SET locator_override=? WHERE claim_id=? AND source_id=?",
                         (new, row["claim_id"], row["source_id"]))
            counts["link_locators"] += 1
            claims.add(row["claim_id"])

    source_id = _stable_id("source", SOURCE_KEY)
    if claims:
        conn.execute("""INSERT OR IGNORE INTO sources (source_id, stable_url, archival_identifier, title, author_creator,
            repository_publisher, publication_record_date, locator, access_date, source_quality, collection_name, document_number,
            rights_notes, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", (
            source_id, codes["stable_url"], "TM 12-310, Change 11, Code No. 30, printed p. 284",
            "War Department TM 12-310: Change 11, civilian occupation code 992", "War Department, Adjutant General's Office",
            "National Archives and Records Administration", "1942-08-28", AMENDMENT, "2026-11-30", "A_direct_official",
            codes["collection_name"], "TM 12-310 (8-28-42), Chg. 11",
            "Wartime code definition only; no personal record, named institution or employer.", utc_now()))
    for claim_id in sorted(claims):
        role = conn.execute("""SELECT a.relationship_type FROM claims c
            LEFT JOIN affiliations a USING(affiliation_id) WHERE c.claim_id=?""", (claim_id,)).fetchone()
        support = "supports" if role and role[0] == "student" else "context_only"
        counts["new_citations"] += conn.execute("""INSERT OR IGNORE INTO claim_sources
            (claim_id, source_id, support_type, locator_override) VALUES (?, ?, ?, ?)""",
            (claim_id, source_id, support, AMENDMENT)).rowcount
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path, help="Existing private working copy; keep an untouched checkpoint")
    parser.add_argument("--apply", action="store_true", help="Commit the reviewed locator and wording corrections")
    args = parser.parse_args()
    path = args.db.resolve(strict=True)
    with sqlite3.connect(path) as conn:
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("BEGIN IMMEDIATE")
        counts = reconcile(conn)
        if not args.apply:
            conn.rollback()
        print(json.dumps({"applied":args.apply, **counts}, sort_keys=True))


if __name__ == "__main__":
    main()
