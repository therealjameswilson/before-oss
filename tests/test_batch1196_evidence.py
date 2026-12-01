"""Protect the explicit Lutkins transfer and the unrelated earlier Lygizos jobs."""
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
