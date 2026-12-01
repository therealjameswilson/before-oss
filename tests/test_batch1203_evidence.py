from pathlib import Path
import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1203_page142_army import CASES, HOLDS, MULTIPLE

RESEARCH = Path(__file__).resolve().parents[1] / "research"


def load(part):
    return EvidenceBundle.model_validate_json(
        (RESEARCH / f"evidence-{part}_batch-1203_2026-12-01.json").read_text(encoding="utf-8")
    )


class SecondPassEvidenceTests(unittest.TestCase):
    def test_page142_rechecks_all_exact_hit_rows_once_without_employer_inference(self):
        data = load("page142-army")
        attempts = {int(a.key.rsplit("-",1)[1]):a for a in data.research_attempts}
        self.assertEqual(set(attempts), set(CASES) | set(MULTIPLE))
        self.assertEqual(len(attempts),17)
        self.assertTrue(all(a.attempt_number == 2 and a.sources_reviewed > 0 for a in attempts.values()))
        self.assertEqual(len(data.claims),7)
        self.assertEqual(sum(c.claim_confidence == "high" for c in data.claims),4)
        self.assertTrue(all(a.organization_key is None and not (a.immediate_pre_oss or a.last_civilian_pre_service)
                            for a in data.affiliations))
        withheld = set(HOLDS) | {22,26,40}
        self.assertTrue({attempts[row].person_id for row in withheld}.isdisjoint(c.person_id for c in data.claims))
        with (RESEARCH / "army_review_decisions_2026-12-01_batch1203_page142_army.csv").open(
                encoding="utf-8", newline="") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual(len({d["target_id"] for d in decisions}),18)
        self.assertEqual(sum(d["decision"] == "accepted" for d in decisions),7)
        self.assertEqual(sum(d["decision"] == "plausible" for d in decisions),9)
        self.assertEqual(sum(d["decision"] == "rejected" for d in decisions),2)

    def test_page330_review_records_exclusions_without_transfer_or_pseudo_completion(self):
        data = load("page330-followup")
        self.assertEqual(len(data.research_attempts),5)
        self.assertEqual({a.attempt_number for a in data.research_attempts},{3})
        self.assertTrue(all(a.rejection_reasons and a.sources_reviewed >= 2 for a in data.research_attempts))
        self.assertEqual(sum(u.research_status == "requires_archival_review" for u in data.person_updates),3)
        self.assertEqual(sum(u.research_status == "needs_identity_review" for u in data.person_updates),2)
        self.assertFalse(data.claims or data.affiliations)

    def test_mary_a_donovan_lead_is_held_without_importing_rank_or_job(self):
        data = load("page122-mary-donovan")
        update, = data.person_updates
        attempt, = data.research_attempts
        self.assertEqual((update.identity_status,update.research_status),("ambiguous","needs_identity_review"))
        self.assertIn("Mary G. Donovan",attempt.next_action)
        self.assertFalse(data.claims or data.affiliations)
        with (RESEARCH / "army_review_decisions_2026-12-01_batch1203_mary_donovan.csv").open(
                encoding="utf-8", newline="") as stream:
            decision, = csv.DictReader(stream)
        self.assertEqual(decision["decision"],"plausible")
