from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1288_box549_recheck import CARDS, CASES, OUT, SENATE


class Box549ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.by_row = {int(a.key.rsplit("-", 1)[-1]): a for a in cls.bundle.research_attempts}
        cls.by_person = {u.person_id: u for u in cls.bundle.person_updates}

    def pid(self, row):
        return self.by_row[row].person_id

    def test_second_log_does_not_reset_prior_attempt_ordinals(self):
        self.assertEqual(CARDS.keys() | CASES.keys(), self.by_row.keys())
        self.assertEqual(Counter({2:2,4:13}), Counter(a.attempt_number for a in self.by_row.values()))
        self.assertEqual(Counter(needs_identity_review=9, requires_archival_review=3,
                                 needs_temporal_review=2, occupation_only_found=1),
                         Counter(u.research_status for u in self.by_person.values()))
        self.assertTrue(all(u.personnel_file_reviewed is None for u in self.by_person.values()))
        self.assertTrue(all("Box 549" in a.next_action for a in self.by_row.values()))

    def test_documented_variant_and_dated_earlier_army_entries(self):
        self.assertEqual(["James H Mysbergh"], self.by_person[self.pid(40)].name_variants)
        self.assertIn("Mysberch", self.by_person[self.pid(40)].identity_evidence)
        self.assertEqual(["Thomas L Myers Jr"], self.by_person[self.pid(30)].name_variants)
        military = {a.person_id:a for a in self.bundle.affiliations if a.relationship_type == "military_assignment"}
        self.assertEqual({self.pid(30),self.pid(40)}, military.keys())
        self.assertEqual("1942-04-25", military[self.pid(30)].start_date)
        self.assertEqual("1941-10-15", military[self.pid(40)].start_date)
        self.assertTrue(all(a.pre_oss_temporal_basis == "documented_prewar" and a.claim_confidence == "high"
                            and not a.immediate_pre_oss for a in military.values()))

    def test_actors_do_not_become_employers_or_reserve_turn_into_active_duty(self):
        categories = {a.person_id:a for a in self.bundle.affiliations if a.relationship_type == "unknown"}
        self.assertEqual({self.pid(30),self.pid(37),self.pid(40)}, categories.keys())
        self.assertEqual("temporal_relation_uncertain", categories[self.pid(37)].pre_oss_temporal_basis)
        self.assertIn("does not establish an active-duty date", categories[self.pid(37)].research_notes)
        self.assertTrue(all(a.organization_name_as_found is None and a.publication_status == "publish_qualified"
                            and not a.last_civilian_pre_service for a in categories.values()))
        self.assertEqual("ambiguous", self.by_person[self.pid(42)].identity_status)
        self.assertIn(SENATE, {s.stable_url for s in self.bundle.sources})
