from __future__ import annotations

import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1063_opening_bundle import (
    FOX, FRACKENPOHL, FRAME, OUTPUT, STUDENT_OUTPUT, build_bundle, build_student_followup,
)


class Batch1063OpeningTests(unittest.TestCase):
    def test_evidence_valid_and_reproducible(self):
        data = build_bundle()
        EvidenceBundle.model_validate(data)
        self.assertEqual(data, json.loads(OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual({a["person_id"] for a in data["research_attempts"]}, {FOX, FRACKENPOHL, FRAME})
        self.assertEqual({a["attempt_number"] for a in data["research_attempts"]}, {1})

    def test_employer_and_school_relationships_remain_distinct(self):
        data = build_bundle()
        affiliations = {a["person_id"]: a for a in data["affiliations"]}
        self.assertEqual(affiliations[FOX]["relationship_type"], "employment")
        self.assertTrue(affiliations[FOX]["last_civilian_pre_service"])
        self.assertEqual(affiliations[FRACKENPOHL]["relationship_type"], "student")
        self.assertEqual(affiliations[FRAME]["relationship_type"], "professional_affiliation")
        self.assertFalse(any(a.get("immediate_pre_oss") for a in affiliations.values()))
        eastman = next(o for o in data["organizations"] if o["key"] == "eastman-school-of-music")
        self.assertEqual(eastman["organization_id"], "75c3cf84-3af1-5fcb-a494-d54192b49ca3")

    def test_meigs_followup_keeps_identity_and_employment_dispositions(self):
        data = build_student_followup()
        EvidenceBundle.model_validate(data)
        self.assertEqual(data, json.loads(STUDENT_OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual(len(data["affiliations"]), 2)
        for row in data["affiliations"]:
            self.assertEqual(row["relationship_type"], "student")
            self.assertEqual(row["publication_status"], "publish_qualified")
            self.assertNotIn("organization_key", row)
            self.assertNotIn("occupation", row)
        for row in data["person_updates"]:
            self.assertEqual(row["research_status"], "requires_archival_review")
            self.assertNotIn("identity_status", row)
