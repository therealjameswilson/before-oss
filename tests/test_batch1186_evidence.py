"""Keep the 1941 predecessor appointment separate from civilian and Allied roles."""
from collections import Counter
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle

RESEARCH = Path(__file__).resolve().parents[1] / "research"


def bundle(stage):
    path = RESEARCH / f"evidence-page276-{stage}_batch-1186_2026-12-01.json"
    return EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8"))


class Page276OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = bundle("opening")

    def test_earlier_coi_government_service_does_not_create_a_named_employer(self):
        immediate, = [a for a in self.bundle.affiliations if a.immediate_pre_oss]
        self.assertEqual(immediate.relationship_type, "government_assignment")
        self.assertEqual(immediate.pre_oss_temporal_basis, "strongly_date_bounded")
        self.assertEqual((immediate.start_date, immediate.end_date), ("1941-10", "1942-06"))
        self.assertTrue(all(a.employer_name_status is None for a in self.bundle.affiliations))

    def test_french_commands_and_education_have_no_asserted_oss_transition(self):
        commands = [a for a in self.bundle.affiliations if a.relationship_type == "military_assignment"]
        self.assertEqual(len(commands), 3)
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in commands))
        self.assertEqual(len([a for a in self.bundle.affiliations if a.relationship_type == "student"]), 2)


class Page276CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.army, cls.closeout = bundle("army"), bundle("closeout")

    def test_one_recorded_outcome_per_original_person(self):
        stages = [bundle("opening"), self.army, self.closeout]
        self.assertEqual([len(b.research_attempts) for b in stages], [2,9,35])
        all_attempts = [a for b in stages for a in b.research_attempts]
        self.assertEqual(len({a.person_id for a in all_attempts}), 46)
        self.assertEqual(Counter(a.attempt_number for a in all_attempts), {1:45, 2:1})

    def test_three_identity_holds_and_two_rejections_have_no_conflicting_card_occupations(self):
        path = RESEARCH / "army_review_decisions_2026-12-01_batch1186_page276_army.csv"
        with path.open(encoding="utf-8",newline="") as f:
            self.assertEqual(Counter(r["decision"] for r in csv.DictReader(f)),
                             {"accepted":4,"plausible":3,"rejected":2})
        self.assertEqual({a.key.split("-")[-2] for a in self.army.affiliations if "literal" not in a.key},
                         {"15","21","37","44"})
        lia, = [a for a in self.army.affiliations if "38-literal-category" in a.key]
        self.assertEqual((lia.publication_status,lia.claim_confidence), ("publish_qualified","medium"))
        self.assertIsNone(lia.employer_name_status)
        liap, = [p for p in self.army.person_updates if p.person_id == lia.person_id]
        self.assertEqual(liap.research_status,"conflicting_sources")

    def test_home_comfort_is_qualified_last_civilian_not_immediate_pre_oss(self):
        self.assertEqual({a.relationship_type for a in self.closeout.affiliations},
                         {"employment","military_assignment"})
        job, = [a for a in self.closeout.affiliations if a.last_civilian_pre_service]
        self.assertEqual(job.organization_name_as_found,"Home Comfort Insulation")
        self.assertEqual(job.publication_status,"publish_qualified")
        self.assertFalse(any(a.immediate_pre_oss for a in self.closeout.affiliations))
