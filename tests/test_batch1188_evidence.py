"""Do not turn Army code groups into employers or transfer Lindfors's education."""
from collections import Counter
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle

RESEARCH = Path(__file__).resolve().parents[1] / "research"


def evidence(stage):
    return EvidenceBundle.model_validate_json(
        (RESEARCH/f"evidence-page278-{stage}_batch-1188_2026-12-01.json").read_text(encoding="utf-8"))


class Page278CheckpointTests(unittest.TestCase):
    def test_exact_matches_and_variant_holds_are_separate(self):
        with (RESEARCH/"army_review_decisions_2026-12-01_batch1188_page278_army.csv").open(
            encoding="utf-8", newline=""
        ) as f:
            self.assertEqual(Counter(r["decision"] for r in csv.DictReader(f)),{"accepted":9,"plausible":9})
        army = evidence("army")
        self.assertEqual(len(army.research_attempts),18)
        self.assertEqual(Counter(a.claim_confidence for a in army.affiliations),{"high":5,"medium":4})
        self.assertTrue(all(a.organization_key is None and a.employer_name_status is None for a in army.affiliations))
        holds = {u.person_id for u in army.person_updates if u.research_status == "needs_identity_review"}
        self.assertEqual(len(holds),9)
        self.assertFalse(any(a.person_id in holds for a in army.affiliations))

    def test_berkeley_claim_belongs_to_supported_filing_only(self):
        bundle = evidence("lindfors")
        self.assertEqual(len({u.person_id for u in bundle.person_updates}),2)
        record, = bundle.affiliations
        stay, = [a for a in bundle.research_attempts if a.attempt_number == 2]
        self.assertEqual(record.person_id,stay.person_id)
        self.assertEqual(record.publication_status,"publish_qualified")
        self.assertEqual(record.relationship_type,"student")
        self.assertIsNone(record.employer_name_status)
        self.assertFalse(record.immediate_pre_oss)

    def test_closing_review_preserves_first_and_followup_counts(self):
        stages = [evidence(stage) for stage in ("army","lindfors","closeout")]
        attempts = [a for b in stages for a in b.research_attempts]
        self.assertEqual(len({a.person_id for a in attempts}),46)
        self.assertEqual(Counter(a.attempt_number for a in attempts),{1:45,2:2})

    def test_artillery_assignment_and_authorship_are_not_employers(self):
        b = evidence("closeout")
        self.assertEqual(len(b.affiliations),5)
        entry, = [a for a in b.affiliations if a.immediate_pre_oss]
        self.assertEqual((entry.relationship_type,entry.claim_confidence),("military_assignment","high"))
        self.assertEqual(entry.role_title,"Artillery soldier")
        self.assertFalse(any(a.employer_name_status for a in b.affiliations))
        author, = [v for v in b.affiliations if v.role_title == "Novelist"]
        self.assertIsNone(author.organization_key)
        self.assertEqual(author.publication_status,"publish_qualified")
