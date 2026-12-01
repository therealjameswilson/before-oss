"""Guard against transferring work from competing Army name candidates."""
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1200_page152_army import CASES, HOLDS
from scripts.generate_batch1200_page152_closeout import CASES as CLOSEOUT

RESEARCH = Path(__file__).resolve().parents[1] / "research"


class Page152ArmyTests(unittest.TestCase):
    def test_exact_field_is_not_sufficient_for_common_names_or_variants(self):
        data = EvidenceBundle.model_validate_json(
            (RESEARCH / "evidence-page152-army_batch-1200_2026-12-01.json").read_text(encoding="utf-8"))
        attempts = {int(a.key.rsplit("-", 1)[1]): a for a in data.research_attempts}
        self.assertEqual(set(attempts), set(CASES))
        self.assertEqual(len(attempts), 12)
        self.assertTrue({attempts[row].person_id for row in HOLDS}.isdisjoint({c.person_id for c in data.claims}))
        self.assertIn("after OSS dissolution", attempts[9].rejection_reasons)
        self.assertIn("Dionisios", attempts[42].rejection_reasons)
        with (RESEARCH / "army_review_decisions_2026-12-01_batch1200_page152_army.csv").open(encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len({r["target_id"] for r in rows}), 12)
        self.assertEqual(sum(r["decision"] == "accepted" for r in rows), 3)
        self.assertEqual(sum(r["decision"] == "plausible" for r in rows), 9)
        self.assertEqual(len(data.affiliations), 3)
        self.assertTrue(all(not (a.organization_key or a.immediate_pre_oss or a.last_civilian_pre_service)
                            for a in data.affiliations))
        self.assertEqual([a.person_id for a in data.affiliations if a.claim_confidence == "high"], [attempts[7].person_id])


class Page152DocumentaryTests(unittest.TestCase):
    def test_earlier_civilian_job_navy_and_bcra_affiliation_are_distinct(self):
        data = EvidenceBundle.model_validate_json(
            (RESEARCH / "evidence-page152-documentary_batch-1200_2026-12-01.json").read_text(encoding="utf-8"))
        self.assertEqual(len(data.research_attempts), 5)
        self.assertEqual(len(data.affiliations), 5)
        roper, navy, bcra, hotchkiss, williams = data.affiliations
        self.assertEqual((roper.organization_name_as_found, roper.employer_name_status), ("staff of Elmo Roper", "named"))
        self.assertTrue(roper.last_civilian_pre_service)
        self.assertIsNone(roper.start_date)
        self.assertEqual((navy.start_date, navy.relationship_type), ("1941", "military_assignment"))
        self.assertEqual(bcra.relationship_type, "government_assignment")
        self.assertTrue(all(not a.immediate_pre_oss for a in data.affiliations))
        self.assertTrue(all(a.claim_confidence == "medium" and a.identity_confidence == "probable" and
                            a.publication_status == "publish_qualified" and not a.last_civilian_pre_service
                            for a in (hotchkiss, williams)))
        self.assertEqual((hotchkiss.start_date, williams.end_date), ("1938", "1938"))

    def test_closeout_holds_employment_leads_and_corrects_the_explicit_navy_branch(self):
        data = EvidenceBundle.model_validate_json(
            (RESEARCH / "evidence-page152-closeout_batch-1200_2026-12-01.json").read_text(encoding="utf-8"))
        attempts = {int(a.key.rsplit("-", 1)[1]): a for a in data.research_attempts}
        updates = {a.person_id:a for a in data.person_updates}
        self.assertEqual(len(attempts), 27)
        self.assertEqual(set(attempts), set(CLOSEOUT))
        self.assertFalse(data.claims)
        self.assertIsNone(updates[attempts[45].person_id].name_variants)
        self.assertIn("Page 150 separately prints", attempts[45].research_notes)
        self.assertIn("General Electric Supply Corp", attempts[41].research_notes)
        self.assertEqual(updates[attempts[27].person_id].personnel_category, "commissioned_naval_officer")
