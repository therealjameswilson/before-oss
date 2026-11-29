from __future__ import annotations

import json
import sqlite3
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1062_bundle import ARMY, OUTPUT, PRESERVE, ROOT, ROWS, build_bundle


class Batch1062Tests(unittest.TestCase):
    def test_bundle_and_person_keys_are_reproducible(self):
        data = build_bundle()
        EvidenceBundle.model_validate(data)
        self.assertEqual(data, json.loads(OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual(set(ROWS), set(range(1, 47)))
        self.assertEqual(len({record[0] for record in ROWS.values()}), 46)
        self.assertEqual(len(data["research_attempts"]), 46)
        self.assertEqual(len(data["person_updates"]), 32)

    def test_organization_free_observations(self):
        data = build_bundle()
        self.assertEqual(data["organizations"], [])
        self.assertEqual(len(data["affiliations"]), 9)
        for affiliation in data["affiliations"]:
            self.assertNotIn("organization_key", affiliation)
            self.assertNotIn("organization_name_as_found", affiliation)
            self.assertFalse(affiliation.get("immediate_pre_oss", False))
            self.assertFalse(affiliation.get("last_civilian_pre_service", False))
            self.assertEqual(affiliation["claim_confidence"], "medium")
            self.assertEqual(affiliation["pre_oss_temporal_basis"], "temporal_relation_uncertain")
        student, = [a for a in data["affiliations"] if a["relationship_type"] == "student"]
        self.assertEqual(student["person_id"], ROWS[26][0])
        self.assertNotIn("occupation", student)
        self.assertEqual(ARMY[26][1:], ("992", "student", 304))

    def test_prior_results_and_unbridged_namesakes_stay_separate(self):
        data = build_bundle()
        updates = {update["person_id"]: update for update in data["person_updates"]}
        self.assertFalse(set(updates) & {ROWS[row][0] for row in PRESERVE if row != 44})
        for row in (7, 13, 16, 17, 32):
            self.assertEqual(updates[ROWS[row][0]]["research_status"], "needs_identity_review")
        private = [c for c in data["claims"] if c["publication_status"] == "withheld_low_confidence"]
        self.assertEqual({c["person_id"] for c in private}, {ROWS[row][0] for row in (7, 13, 32)})
        self.assertEqual({c["claim_type"] for c in private}, {"identity"})
        self.assertTrue(all(c["sources"] and c["claim_confidence"] == "low" for c in private))

    def test_frozen_rows_and_private_identifier_exclusion_when_ingested(self):
        database = ROOT / "research" / "research.sqlite"
        # Core unittest CI runs before ingestion; the historical-batch step runs
        # this same test after rebuilding a source-only database.
        if not database.is_file():
            self.skipTest("Source-only database has not been rebuilt yet")
        with sqlite3.connect(f"{database.resolve(strict=True).as_uri()}?mode=ro&immutable=1", uri=True) as db:
            rows = db.execute(
                "SELECT source_row_number, display_name, box_raw, serial_number_raw "
                "FROM source_records WHERE source_page = 317",
            ).fetchall()
        self.assertEqual({row: (name, box) for row, name, box, _ in rows},
                         {row: record[1:3] for row, record in ROWS.items()})
        text = json.dumps(build_bundle(), ensure_ascii=False)
        identifiers = {value.strip() for _, _, _, value in rows if value and value.strip()}
        self.assertTrue(identifiers)
        self.assertFalse(any(value in text for value in identifiers))
