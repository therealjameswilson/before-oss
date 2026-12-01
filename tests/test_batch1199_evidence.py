"""Keep a firsthand posting chronology separate from unattributed OSS timing."""
from pathlib import Path
import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1199_page151_army import CASES, HOLDS, LITERAL
from scripts.generate_batch1199_page151_closeout import CENSUS, PADDED_HELD

RESEARCH = Path(__file__).resolve().parents[1] / "research"


class Page151ForstenTests(unittest.TestCase):
    def test_the_memoir_byline_does_not_merge_the_adjacent_basel_account(self):
        data = EvidenceBundle.model_validate_json(
            (RESEARCH / "evidence-page151-forsten_batch-1199_2026-12-01.json").read_text(encoding="utf-8"))
        self.assertEqual(len(data.research_attempts), 1)
        self.assertEqual(len(data.claims), 2)
        self.assertEqual(len(data.affiliations), 2)
        caracas, ankara = data.affiliations
        self.assertEqual((caracas.city, caracas.start_date, caracas.end_date), ("Caracas", "1940", "1942-06-21"))
        self.assertEqual((ankara.city, ankara.start_date, ankara.end_date), ("Ankara", "1942-07", None))
        self.assertEqual(ankara.pre_oss_temporal_basis, "temporal_relation_uncertain")
        self.assertTrue(all(a.identity_confidence == "probable" and a.publication_status == "publish_qualified"
                            and a.claim_confidence == "medium" and a.employer_name_status == "named"
                            and not (a.immediate_pre_oss or a.last_civilian_pre_service)
                            for a in data.affiliations))
        self.assertNotIn("Basel", {a.city for a in data.affiliations})
        self.assertIn("Janice Plowman", data.research_attempts[0].rejection_reasons)


class Page151ArmyTests(unittest.TestCase):
    def test_exact_cohort_is_complete_and_held_cases_publish_nothing(self):
        data = EvidenceBundle.model_validate_json(
            (RESEARCH / "evidence-page151-army_batch-1199_2026-12-01.json").read_text(encoding="utf-8"))
        attempts = {int(a.key.rsplit("-", 1)[1]): a for a in data.research_attempts}
        updates = {u.person_id: u for u in data.person_updates}
        self.assertEqual(set(attempts), set(CASES) & set(LITERAL))
        self.assertEqual(len(attempts), 18)
        self.assertTrue(set(attempts).isdisjoint({9, 19, 44}))
        self.assertEqual(
            {r for r, a in attempts.items() if updates[a.person_id].research_status == "needs_identity_review"},
            set(HOLDS),
        )
        self.assertTrue({attempts[r].person_id for r in HOLDS}.isdisjoint(
            {c.person_id for c in data.claims}))
        with (RESEARCH / "army_review_decisions_2026-12-01_batch1199_page151_army.csv").open(
            encoding="utf-8", newline=""
        ) as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len({r["target_id"] for r in rows}), 18)
        self.assertEqual(sum(r["decision"] == "plausible" for r in rows), 7)
        self.assertEqual(sum(r["decision"] == "accepted" for r in rows), 11)

    def test_codes_never_become_an_employer_and_only_1941_is_time_bounded(self):
        data = EvidenceBundle.model_validate_json(
            (RESEARCH / "evidence-page151-army_batch-1199_2026-12-01.json").read_text(encoding="utf-8"))
        self.assertEqual(len(data.claims), 11)
        self.assertEqual(len(data.affiliations), 11)
        self.assertFalse(data.organizations)
        self.assertTrue(all(not (a.organization_key or a.organization_name_as_found or a.immediate_pre_oss
                                 or a.last_civilian_pre_service) for a in data.affiliations))
        self.assertEqual([a.key for a in data.affiliations if a.claim_confidence == "high"], ["b1199-p151-army-3-category"])
        self.assertTrue(all(a.publication_status == "publish_qualified"
                            and a.pre_oss_temporal_basis == "temporal_relation_uncertain"
                            for a in data.affiliations if a.claim_confidence != "high"))
        student = [a for a in data.affiliations if a.relationship_type == "student"]
        self.assertEqual([a.key for a in student], ["b1199-p151-army-46-category"])
        self.assertTrue(all(c.claim_type == "occupation" and len(c.sources) == 4 for c in data.claims))


class Page151FormichelliTests(unittest.TestCase):
    def test_board_training_and_broad_military_path_do_not_imply_civilian_job(self):
        data = EvidenceBundle.model_validate_json(
            (RESEARCH / "evidence-page151-formichelli_batch-1199_2026-12-01.json").read_text(encoding="utf-8"))
        self.assertEqual(len(data.claims), 2)
        self.assertEqual(len(data.research_attempts), 1)
        broad, training = data.affiliations
        self.assertTrue(broad.immediate_pre_oss)
        self.assertEqual((broad.start_date, broad.end_date), ("1942-04", None))
        self.assertFalse(training.immediate_pre_oss)
        self.assertEqual((training.city, training.end_date), ("Fort Belvoir", "1942-11"))
        self.assertTrue(all(a.relationship_type == "military_assignment" and a.employer_name_status is None
                            and not a.last_civilian_pre_service for a in data.affiliations))
        self.assertIn("does not name the exact duty station", broad.research_notes)
        self.assertTrue(all(c.sources[0].source_key == "b1199-p151-formichelli-board" for c in data.claims))


class Page151CloseoutTests(unittest.TestCase):
    def setUp(self):
        self.data = EvidenceBundle.model_validate_json(
            (RESEARCH / "evidence-page151-closeout_batch-1199_2026-12-01.json").read_text(encoding="utf-8"))
        self.attempts = {int(a.key.rsplit("-", 1)[1]): a for a in self.data.research_attempts}
        self.updates = {u.person_id: u for u in self.data.person_updates}

    def test_complete_first_reviews_and_no_claims_from_padded_or_unlinked_candidates(self):
        self.assertEqual(len(self.attempts), 25)
        self.assertEqual(set(self.attempts), set(CENSUS))
        self.assertTrue(all(a.attempt_number == 1 for a in self.attempts.values()))
        self.assertEqual({a.person_id for a in self.data.claims}, {self.attempts[16].person_id})
        self.assertTrue(all("padded" in self.attempts[r].rejection_reasons.lower() or
                            "padding" in self.attempts[r].rejection_reasons.lower() for r in PADDED_HELD))
        self.assertIn("after OSS dissolution", self.attempts[44].rejection_reasons)
        self.assertEqual(self.updates[self.attempts[25].person_id].personnel_category, "commissioned_naval_officer")

    def test_forman_civilian_occupation_and_military_chronology_stay_separate(self):
        leather, navy, ffl = self.data.affiliations
        self.assertEqual((leather.relationship_type, leather.employer_name_status), ("employment", "unnamed"))
        self.assertIsNone(leather.organization_key)
        self.assertTrue(all(a.relationship_type == "military_assignment" for a in (navy, ffl)))
        self.assertEqual(ffl.start_date, "1940-07-11")
        self.assertIn("September 14", ffl.date_precision)
        self.assertTrue(all(not (a.immediate_pre_oss or a.last_civilian_pre_service) for a in self.data.affiliations))
        self.assertTrue(self.updates[self.attempts[16].person_id].allied_or_foreign_personnel)
