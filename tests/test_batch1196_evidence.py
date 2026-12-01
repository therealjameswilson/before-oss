"""Protect the explicit Lutkins transfer and the unrelated earlier Lygizos jobs."""
from collections import Counter
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle

RESEARCH = Path(__file__).resolve().parents[1] / "research"


def bundle(name):
    return EvidenceBundle.model_validate_json(
        (RESEARCH / f"evidence-page286-{name}_batch-1196_2026-12-01.json").read_text(encoding="utf-8"))


class Page286DocumentaryTests(unittest.TestCase):
    def test_lutkins_explicit_transfer_does_not_backdate_a_state_post(self):
        evidence = bundle("lutkins")
        immediate, = [a for a in evidence.affiliations if a.immediate_pre_oss]
        self.assertEqual(immediate.organization_name_as_found,"Army, Fort Belvoir")
        self.assertEqual(immediate.claim_confidence,"confirmed")
        self.assertEqual(immediate.pre_oss_temporal_basis,"explicit_immediate")
        state, = [a for a in evidence.affiliations if a.relationship_type=="government_assignment"]
        self.assertEqual(state.start_date,"1942-03")
        self.assertFalse(state.immediate_pre_oss)
        self.assertTrue(all(a.employer_name_status is None for a in evidence.affiliations))

    def test_lygizos_earlier_named_restaurant_is_not_unnamed_last_job(self):
        evidence = bundle("lygizos")
        last, = [a for a in evidence.affiliations if a.last_civilian_pre_service]
        self.assertEqual((last.employer_name_status,last.city),("unnamed","Holyoke"))
        restaurant, = [a for a in evidence.affiliations if a.employer_name_status=="named"]
        self.assertEqual(restaurant.organization_name_as_found,"Gavallas restaurant")
        assignment, = [a for a in evidence.affiliations if a.relationship_type=="military_assignment"]
        self.assertEqual(assignment.publication_status,"publish_qualified")
        self.assertFalse(any(a.immediate_pre_oss for a in evidence.affiliations))

    def test_army_dispositions_do_not_overwrite_two_documentary_profiles(self):
        evidence = bundle("army")
        self.assertEqual(Counter(a.attempt_number for a in evidence.research_attempts), {1: 19, 2: 2})
        self.assertEqual(Counter(a.claim_confidence for a in evidence.affiliations), {"high": 4, "medium": 5})
        followed = {a.person_id for a in evidence.research_attempts if a.attempt_number == 2}
        self.assertFalse(followed & {p.person_id for p in evidence.person_updates})
        self.assertFalse(followed & {a.person_id for a in evidence.affiliations})
        with (RESEARCH / "army_review_decisions_2026-12-01_batch1196_page286_army.csv").open(encoding="utf-8", newline="") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual(Counter(d["decision"] for d in decisions), {"accepted": 12, "plausible": 7, "rejected": 2})
        self.assertEqual([d["decision"] for d in decisions if "spacing-only" in d["rationale"]], ["accepted"])

    def test_lyford_disney_and_lutken_v_force_are_distinct_claims(self):
        evidence = bundle("lutken-lyford")
        self.assertEqual(Counter(a.attempt_number for a in evidence.research_attempts), {1: 1, 2: 1})
        vforce, = [a for a in evidence.affiliations if a.immediate_pre_oss]
        disney, = [a for a in evidence.affiliations if a.last_civilian_pre_service]
        self.assertEqual(vforce.organization_name_as_found, "British V Force")
        self.assertEqual(vforce.relationship_type, "military_assignment")
        self.assertEqual(disney.organization_name_as_found, "Disney Studio")
        self.assertEqual(disney.employer_name_status, "named")
        self.assertNotEqual(vforce.person_id, disney.person_id)
        self.assertTrue(all(a.organization_name_as_found != "Harvard Business School" for a in evidence.affiliations))
