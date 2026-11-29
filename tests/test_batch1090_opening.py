import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1090_opening_bundle as review
from scripts import generate_batch1090_greenawalt_bundle as greenawalt


class Page180OpeningTest(unittest.TestCase):
    def setUp(self):
        data = review.build_bundle()
        self.assertEqual(data, json.loads(review.OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(data)

    def test_11_distinct_first_reviews_and_9_army_decisions(self):
        self.assertEqual(len(self.bundle.research_attempts), 11)
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 11)
        self.assertTrue(all(a.attempt_number == 1 for a in self.bundle.research_attempts))
        with review.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual(len(decisions), 9)
        self.assertEqual({a["target_id"] for a in decisions}, {row[4] for row in review.ARMY})

    def test_an_editorial_credit_is_neither_a_wage_record_nor_a_final_employer(self):
        (editor,) = [a for a in self.bundle.affiliations if a.person_id == review.GREENBIE]
        self.assertEqual(editor.role_title, "assistant editor")
        self.assertEqual(editor.relationship_type, "professional_affiliation")
        self.assertEqual(editor.publication_status, "publish_qualified")
        self.assertEqual(editor.pre_oss_temporal_basis, "documented_prewar")
        self.assertFalse(editor.immediate_pre_oss or editor.last_civilian_pre_service)

    def test_call_book_is_private_discovery_and_student_category_names_no_school(self):
        self.assertFalse(any(a.person_id == review.GREENDYK for a in self.bundle.affiliations))
        (lead,) = [c for c in self.bundle.claims if c.person_id == review.GREENDYK]
        self.assertEqual(lead.publication_status, "withheld_low_confidence")
        (student,) = [a for a in self.bundle.affiliations if a.relationship_type == "student"]
        self.assertIsNone(student.organization_key)
        self.assertFalse(student.last_civilian_pre_service)


class GreenawaltSupplementTest(unittest.TestCase):
    def test_same_person_and_separate_prewar_roles(self):
        raw = greenawalt.build_bundle()
        self.assertEqual(raw, json.loads(greenawalt.OUTPUT.read_bytes()))
        bundle = EvidenceBundle.model_validate(raw)
        (update,) = bundle.person_updates
        self.assertEqual(update.identity_status, "high_confidence")
        self.assertIn("Norman Earl Greenawalt", update.name_variants)
        roles = {a.relationship_type: a for a in bundle.affiliations}
        self.assertEqual(roles["student"].organization_key, "clark")
        self.assertEqual(roles["government_assignment"].organization_key, "coi")
        self.assertIsNone(roles["unknown"].organization_key)
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in roles.values()))
        self.assertEqual(len(bundle.research_attempts), 1)
