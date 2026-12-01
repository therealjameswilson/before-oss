"""Preserve both Army card decisions without double-counting an occupation."""
from collections import Counter
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


RESEARCH = Path(__file__).resolve().parents[1] / "research"
LIPTON = "de515065-577e-51ff-94fe-89866d6982ba"


class Page279ArmyCheckpointTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate_json(
            (RESEARCH / "evidence-page279-army_batch-1189_2026-12-01.json").read_text(encoding="utf-8")
        )

    def test_first_reviews_and_card_decisions_have_separate_totals(self):
        attempts = self.bundle.research_attempts
        self.assertEqual(len({a.person_id for a in attempts}), 17)
        self.assertEqual(Counter(a.attempt_number for a in attempts), {1: 17})
        with (RESEARCH / "army_review_decisions_2026-12-01_batch1189_page279_army.csv").open(
            encoding="utf-8", newline=""
        ) as f:
            self.assertEqual(
                Counter(row["decision"] for row in csv.DictReader(f)),
                {"accepted": 10, "plausible": 7, "rejected": 1},
            )
        self.assertEqual(Counter(a.claim_confidence for a in self.bundle.affiliations), {"high": 1, "medium": 8})
        self.assertTrue(all(
            a.organization_key is None and a.employer_name_status is None and not a.immediate_pre_oss
            for a in self.bundle.affiliations
        ))

    def test_lipton_has_one_qualified_occupation_with_a_dual_card_locator(self):
        occupation, = [a for a in self.bundle.affiliations if a.person_id == LIPTON]
        self.assertEqual(occupation.role_title, "Lawyer or judge (combined category)")
        self.assertEqual(occupation.publication_status, "publish_qualified")
        claim, = [c for c in self.bundle.claims if c.person_id == LIPTON]
        self.assertTrue(any("Two concordant Army Reserve" in (s.locator_override or "") for s in claim.sources))

    def test_documentary_employer_and_military_assignment_stay_distinct(self):
        bundle = EvidenceBundle.model_validate_json(
            (RESEARCH / "evidence-page279-documentary_batch-1189_2026-12-01.json").read_text(encoding="utf-8")
        )
        scout, military = bundle.affiliations
        self.assertEqual((scout.role_title, scout.employer_name_status),
                         ("Assistant director, Research and Statistical Service", "named"))
        self.assertEqual(military.relationship_type, "military_assignment")
        self.assertIsNone(military.employer_name_status)
        self.assertTrue(all(a.claim_confidence == "high" and not a.immediate_pre_oss and not a.last_civilian_pre_service
                            for a in bundle.affiliations))

    def test_closeout_covers_remaining_people_without_moving_the_bureau_back_in_time(self):
        closeout = EvidenceBundle.model_validate_json(
            (RESEARCH / "evidence-page279-closeout_batch-1189_2026-12-01.json").read_text(encoding="utf-8")
        )
        self.assertEqual(len({a.person_id for a in closeout.research_attempts}), 26)
        self.assertEqual(Counter(a.attempt_number for a in closeout.research_attempts), {1: 26})
        self.assertEqual(Counter(a.claim_confidence for a in closeout.claims), {"high": 3, "medium": 1})
        teaching, = [a for a in closeout.affiliations if a.role_title == "History instructor"]
        self.assertEqual((teaching.employer_name_status, teaching.start_date, teaching.end_date), ("named", "1930", "1948"))
        bureau, = [a for a in closeout.affiliations if a.role_title == "Executive director"]
        self.assertEqual((bureau.pre_oss_temporal_basis, bureau.publication_status),
                         ("temporal_relation_uncertain", "publish_qualified"))
        self.assertIsNone(bureau.employer_name_status)
        self.assertTrue(all(not a.last_civilian_pre_service and not a.immediate_pre_oss for a in closeout.affiliations))
