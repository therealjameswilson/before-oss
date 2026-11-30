import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1152_page242_army import DECISIONS as ARMY_PASS
from scripts.generate_batch1152_page242_greek import ARMY_CANDIDATE, DECISIONS, OUT, ROWS, build


class Page242NominalRollTests(unittest.TestCase):
    def setUp(self):
        raw = build()
        self.assertEqual(raw, json.loads(OUT.read_text(encoding="utf-8")))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_wartime_identity_neither_becomes_predecessor_unit_nor_employer(self):
        occupation, = self.bundle.affiliations
        self.assertEqual((ROWS[17][0], "Waiter, except in a private household", "medium"),
                         (occupation.person_id, occupation.occupation, occupation.claim_confidence))
        self.assertIsNone(occupation.organization_key)
        self.assertFalse(occupation.immediate_pre_oss or occupation.last_civilian_pre_service)
        for row in (18, 20):
            claim, = (c for c in self.bundle.claims if c.person_id == ROWS[row][0])
            self.assertEqual("identity", claim.claim_type)
            self.assertIsNone(claim.affiliation_key)
        unresolved, = (c for c in self.bundle.claims if c.person_id == ROWS[19][0])
        self.assertEqual("withheld_low_confidence", unresolved.publication_status)

    def test_corrected_army_decision_replays_after_previous_pass(self):
        self.assertLess(ARMY_PASS.name, DECISIONS.name)
        self.assertEqual({"confirmed": 3, "probable": 1}, Counter(u.identity_status for u in self.bundle.person_updates))
        self.assertEqual({ROWS[r][0] for r in (18, 20)},
                         {a.person_id for a in self.bundle.research_attempts if a.attempt_number == 1})
        with DECISIONS.open(encoding="utf-8", newline="") as stream:
            decision, = csv.DictReader(stream)
        self.assertEqual((ARMY_CANDIDATE, "accepted"), (decision["target_id"], decision["decision"]))
