import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1098_page188_closing as batch
from scripts import generate_batch1098_page188_opening as opening


class Page188ClosingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw, cls.decisions = batch.build()
        cls.bundle = EvidenceBundle.model_validate(cls.raw)

    def test_exact_nonoverlapping_page_cohort_and_reproduction(self):
        self.assertEqual(self.raw, json.loads(batch.OUTPUT.read_text(encoding="utf-8")))
        attempt_rows = {int(a.key.rsplit("-", 1)[-1]): a.person_id for a in self.bundle.research_attempts}
        self.assertEqual(set(attempt_rows), set(range(1, 47)) - {5, 8, 10, 18, 20, 21})
        self.assertEqual(len(set(attempt_rows.values())), 40)
        self.assertTrue(set(attempt_rows.values()).isdisjoint({a["person_id"] for a in opening.build()[0]["research_attempts"]}))
        with batch.DECISIONS.open(encoding="utf-8", newline="") as stream:
            actual = [(r["target_type"], r["target_id"], r["decision"]) for r in csv.DictReader(stream)]
        self.assertEqual(actual, [(kind, person, decision) for kind, person, decision, _ in self.decisions])
        self.assertEqual(len(actual), 7)

    def test_name_order_correction_is_entity_only(self):
        decision = next(item for item in self.decisions if item[0] == "person_entity")
        self.assertEqual(decision[1], batch.RITCHIE)
        self.assertEqual(json.loads(decision[2].removeprefix("display_name:")), {"expected": "Ritchie Haiden", "replacement": "Haiden Ritchie"})
        self.assertEqual({a.relationship_type for a in self.bundle.affiliations if a.person_id == batch.RITCHIE}, {"student", "military_assignment"})

    def test_work_roles_and_reserve_status_are_not_employers(self):
        roles = [a for a in self.bundle.affiliations if a.person_id == batch.HAIG]
        self.assertEqual({a.relationship_type for a in roles}, {"professional_affiliation", "military_assignment", "unknown"})
        for aff in self.bundle.affiliations:
            self.assertFalse(aff.employer_name_status or aff.last_civilian_pre_service)
        immediate = [a for a in self.bundle.affiliations if a.immediate_pre_oss]
        self.assertEqual([(a.person_id, a.relationship_type) for a in immediate], [(batch.HALES, "military_assignment")])

    def test_namesake_leads_do_not_publish(self):
        for slug in ("hainault-lead", "halfman-lead"):
            claim = next(c for c in self.bundle.claims if c.key.endswith(slug))
            self.assertEqual(claim.publication_status, "withheld_low_confidence")
            self.assertFalse(any(a.person_id == claim.person_id for a in self.bundle.affiliations))
