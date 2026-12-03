from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1284_box545_recheck import CARDS, CASES, OUT, PREFIXED, SCHOOL


class Box545ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {
            (int(a.key.split("-")[1][1:]), int(a.key.rsplit("-", 1)[-1])): a
            for a in cls.bundle.research_attempts
        }
        cls.updates = {u.person_id: u for u in cls.bundle.person_updates}

    def test_case_count_status_and_exact_archive_routes(self):
        self.assertEqual(CARDS.keys() | CASES.keys(), self.attempts.keys())
        self.assertEqual(32, len(self.updates))
        self.assertEqual(Counter(occupation_only_found=9, needs_identity_review=9, requires_archival_review=14),
                         Counter(u.research_status for u in self.updates.values()))
        for (page, _), attempt in self.attempts.items():
            self.assertEqual(3 if page == 333 else 2, attempt.attempt_number)
            self.assertIsNone(self.updates[attempt.person_id].personnel_file_reviewed)
            self.assertIn("Box 545", attempt.next_action)
        self.assertEqual({(333,38), (334,11)}, {k for k, a in self.attempts.items() if "230/86/37/02" in a.next_action})

    def test_nine_categories_do_not_become_a_named_workplace_or_unemployment(self):
        categories = [a for a in self.bundle.affiliations if a.relationship_type == "unknown"]
        by_person = {a.person_id: k for k, a in self.attempts.items()}
        self.assertEqual(9, len(categories))
        self.assertEqual({k for k, card in CARDS.items() if card[-1]}, {by_person[a.person_id] for a in categories})
        self.assertEqual({(333,32),(334,4),(334,9),(334,13)},
                         {by_person[a.person_id] for a in categories if a.pre_oss_temporal_basis == "documented_prewar"})
        self.assertTrue(all(a.organization_name_as_found is None and a.publication_status == "publish_qualified"
                            for a in categories))
        self.assertNotIn(self.attempts[333,41].person_id, {a.person_id for a in self.bundle.affiliations})
        prefixed = self.updates[self.attempts[PREFIXED].person_id]
        self.assertIn("printed letter-prefixed", prefixed.identity_evidence)

    def test_named_military_roles_keep_the_dating_limits(self):
        mukai = self.attempts[333,34].person_id
        mukanos = self.attempts[333,35].person_id
        positions = {a.person_id: a for a in self.bundle.affiliations if a.relationship_type == "military_assignment"}
        self.assertEqual({mukai, mukanos}, positions.keys())
        self.assertEqual("confirmed", self.updates[mukai].identity_status)
        self.assertIn("Wallace Sada Mukai", self.updates[mukai].name_variants)
        schools = {o.key: o.organization_id for o in self.bundle.organizations}
        self.assertEqual(SCHOOL, schools[positions[mukai].organization_key])
        self.assertIsNone(positions[mukai].end_date)
        self.assertEqual("1943-02", positions[mukanos].start_date)
        self.assertIn("February 24 and memorial February 23", positions[mukanos].date_precision)
        self.assertTrue(all(a.pre_oss_temporal_basis == "temporal_relation_uncertain" for a in positions.values()))
        self.assertTrue(all(not (a.immediate_pre_oss or a.last_civilian_pre_service) for a in self.bundle.affiliations))
        self.assertEqual(11, len(self.bundle.claims))
