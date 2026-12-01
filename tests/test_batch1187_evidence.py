"""Page 277 exact fields do not advance namesake or student-employer guesses."""
from collections import Counter
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


class Page277ArmyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.research = Path(__file__).resolve().parents[1] / "research"
        cls.bundle = EvidenceBundle.model_validate_json(
            (cls.research/"evidence-page277-army_batch-1187_2026-12-01.json").read_text(encoding="utf-8"))

    def test_name_or_identity_holds_do_not_publish_card_occupations(self):
        path = self.research/"army_review_decisions_2026-12-01_batch1187_page277_army.csv"
        with path.open(encoding="utf-8",newline="") as f:
            self.assertEqual(Counter(r["decision"] for r in csv.DictReader(f)), {"accepted":12,"plausible":3})
        held = {u.person_id for u in self.bundle.person_updates if u.research_status == "needs_identity_review"}
        self.assertEqual(len(held),3)
        self.assertFalse(any(a.person_id in held for a in self.bundle.affiliations))

    def test_post_creation_categories_are_qualified_and_do_not_name_employers(self):
        self.assertEqual(len(self.bundle.research_attempts),15)
        self.assertEqual(len(self.bundle.affiliations),12)
        self.assertEqual({a.claim_confidence for a in self.bundle.affiliations},{"medium"})
        self.assertEqual({a.publication_status for a in self.bundle.affiliations},{"publish_qualified"})
        self.assertTrue(all(a.employer_name_status is None for a in self.bundle.affiliations))
        self.assertTrue(all(not a.immediate_pre_oss for a in self.bundle.affiliations))
        self.assertEqual(sum(a.relationship_type == "student" for a in self.bundle.affiliations),3)


class Page277CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        research = Path(__file__).resolve().parents[1] / "research"
        cls.army, cls.closeout = [
            EvidenceBundle.model_validate_json(
                (research/f"evidence-page277-{stage}_batch-1187_2026-12-01.json").read_text(encoding="utf-8")
            ) for stage in ("army","closeout")
        ]

    def test_complete_cohort_has_unique_first_reviews(self):
        self.assertEqual([len(b.research_attempts) for b in (self.army,self.closeout)],[15,31])
        people = [a.person_id for b in (self.army,self.closeout) for a in b.research_attempts]
        self.assertEqual(len(set(people)),46)
        self.assertTrue(all(a.attempt_number == 1 for b in (self.army,self.closeout) for a in b.research_attempts))

    def test_confirmed_last_civilian_job_not_immediate_pre_oss(self):
        job, = [a for a in self.closeout.affiliations if a.organization_name_as_found == "University of Chicago"]
        self.assertEqual((job.relationship_type,job.claim_confidence,job.identity_confidence),
                         ("employment","confirmed","confirmed"))
        self.assertTrue(job.last_civilian_pre_service)
        self.assertFalse(job.immediate_pre_oss)
        trades = [a for a in self.closeout.affiliations if a.key.split("-")[-2] == "1"]
        self.assertEqual(len(trades),3)
        self.assertEqual(sum(a.relationship_type == "military_assignment" for a in trades),2)
        electrician, = [a for a in trades if a.relationship_type == "employment"]
        self.assertEqual(electrician.employer_name_status,"unnamed")

    def test_provisional_media_claims_stay_out_of_verified_employer_counts(self):
        entries = [a for a in self.closeout.affiliations if a.key.split("-")[-2] == "29"]
        self.assertEqual(len(entries),5)
        self.assertTrue(all(a.identity_confidence == "probable" and a.publication_status == "publish_qualified"
                            for a in entries))
        self.assertEqual({a.organization_name_as_found for a in entries if a.employer_name_status == "named"},
                         {"Dagens Tidning"})
        yale, = [a for a in self.closeout.affiliations if a.organization_name_as_found == "Yale"]
        self.assertEqual(yale.relationship_type,"student")
