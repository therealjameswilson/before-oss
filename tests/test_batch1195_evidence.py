"""Protect Lunning's earlier civilian chronology and the underlying evidence limits."""
from collections import Counter
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle

RESEARCH = Path(__file__).resolve().parents[1] / "research"


def bundle_for(stage):
    return EvidenceBundle.model_validate_json(
        (RESEARCH / f"evidence-page285-{stage}_batch-1195_2026-12-01.json").read_text(encoding="utf-8"))


class Page285DocumentaryTests(unittest.TestCase):
    def setUp(self):
        self.bundle = bundle_for("documentary")

    def test_last_civilian_employer_is_separate_from_education_and_oss(self):
        self.assertEqual(len(self.bundle.affiliations), 4)
        jobs = [a for a in self.bundle.affiliations if a.relationship_type == "employment"]
        self.assertEqual({a.organization_name_as_found for a in jobs}, {"New York State Labor Dept.", "Georg Jensen Inc., New York"})
        last, = [a for a in jobs if a.last_civilian_pre_service]
        self.assertEqual(last.organization_name_as_found, "Georg Jensen Inc., New York")
        self.assertFalse(any(a.immediate_pre_oss for a in self.bundle.affiliations))
        schools = [a for a in self.bundle.affiliations if a.relationship_type == "student"]
        self.assertEqual({a.organization_name_as_found for a in schools}, {"Harvard College", "Harvard Law School"})
        self.assertTrue(all(a.employer_name_status is None for a in schools))

    def test_unchecked_ocr_and_impossible_agency_date_are_not_asserted(self):
        attempt, = self.bundle.research_attempts
        self.assertIn("anachronistic", attempt.rejection_reasons)
        self.assertIn("was out of OSS", attempt.rejection_reasons)
        for claim in self.bundle.claims:
            supporting, = [s for s in claim.sources if s.support_type == "supports"]
            self.assertTrue(supporting.source_key.endswith("-school"))
        jobs = [a for a in self.bundle.affiliations if a.relationship_type == "employment"]
        self.assertTrue(all(a.end_date is None for a in jobs))


class Page285ArmyAndWticTests(unittest.TestCase):
    def test_exact_comparison_does_not_override_ambiguous_name_text(self):
        bundle = bundle_for("army")
        self.assertEqual(len(bundle.research_attempts), 11)
        self.assertEqual(Counter(a.claim_confidence for a in bundle.affiliations), {"high": 1, "medium": 6})
        ambiguous = {p.person_id for p in bundle.person_updates if p.identity_status in {"ambiguous", "conflicting"}}
        self.assertEqual(len(ambiguous), 4)
        self.assertFalse(ambiguous & {a.person_id for a in bundle.affiliations})
        self.assertTrue(all(a.organization_key is None for a in bundle.affiliations))
        with (RESEARCH / "army_review_decisions_2026-12-01_batch1195_page285_army.csv").open(encoding="utf-8", newline="") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual(Counter(d["decision"] for d in decisions), {"accepted": 7, "plausible": 2, "rejected": 2})
        self.assertEqual([d["decision"] for d in decisions if "Klaue" in d["rationale"]], ["plausible"])

    def test_wtic_is_supported_without_a_last_employer_or_transfer_inference(self):
        bundle = bundle_for("luckingham")
        job, = [a for a in bundle.affiliations if a.relationship_type == "employment"]
        guard, = [a for a in bundle.affiliations if a.relationship_type == "military_assignment"]
        self.assertEqual(job.organization_name_as_found, "WTIC")
        self.assertEqual(guard.organization_name_as_found, "118th Observation Squadron, 43rd Division Aviation")
        self.assertIsNone(guard.employer_name_status)
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in (job, guard)))
        self.assertFalse(any(a.start_date or a.end_date for a in (job, guard)))
        work, = [c for c in bundle.claims if c.affiliation_key == job.key]
        self.assertEqual(len([s for s in work.sources if s.support_type == "supports"]), 2)

    def test_closeout_records_limits_without_accepting_namesake_work(self):
        bundle = bundle_for("closeout")
        self.assertEqual(len(bundle.research_attempts), 32)
        self.assertEqual(len({attempt.person_id for attempt in bundle.research_attempts}), 32)
        self.assertEqual(Counter(p.research_status for p in bundle.person_updates), {
            "requires_archival_review": 15, "needs_identity_review": 17,
        })
        self.assertTrue(all(a.attempt_number == 1 and a.sources_reviewed >= 2 and a.rejection_reasons
                            and a.next_action.startswith("Box 46") for a in bundle.research_attempts))
        self.assertFalse(bundle.organizations or bundle.affiliations or bundle.claims)
        for name, rationale in [("Michael Luciano", "Charles"), ("Lintard C. Luke", "native lengths"),
                                 ("Hilmer Lundbeck Jr.", "cruise director"), ("Alvin E. Lundquist", "1955–56")]:
            attempt, = [a for a in bundle.research_attempts if name in a.query_text]
            self.assertIn(rationale, attempt.rejection_reasons)
