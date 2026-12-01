"""Regression checks for the reviewed evidence in the page 269 checkpoint."""
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


class Page269EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1] / "research"
        evidence = root / "evidence-page269-documentary_batch-1179_2026-11-30.json"
        cls.bundle = EvidenceBundle.model_validate_json(evidence.read_text(encoding="utf-8"))
        army = root / "evidence-page269-army_batch-1179_2026-11-30.json"
        cls.army = EvidenceBundle.model_validate_json(army.read_text(encoding="utf-8"))
        closeout = root / "evidence-page269-closeout_batch-1179_2026-11-30.json"
        cls.closeout = EvidenceBundle.model_validate_json(closeout.read_text(encoding="utf-8"))
        with (root / "army_review_decisions_2026-11-30_batch1179_page269_army.csv").open(encoding="utf-8") as f:
            cls.decisions = list(csv.DictReader(f))

    def test_three_first_reviews_for_distinct_profiles(self):
        self.assertEqual(len(self.bundle.research_attempts), 3)
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 3)
        self.assertTrue(all(a.attempt_number == 1 for a in self.bundle.research_attempts))

    def test_earlier_teaching_separate_from_editorship(self):
        jobs = [a for a in self.bundle.affiliations if a.relationship_type == "employment"]
        editor, = [a for a in self.bundle.affiliations if a.relationship_type == "professional_affiliation"]
        self.assertSetEqual({a.organization_name_as_found for a in jobs}, {"AUB", "University of Miami"})
        self.assertTrue(all(a.person_id == editor.person_id and a.employer_name_status == "named" for a in jobs))
        self.assertIsNone(editor.employer_name_status)
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in jobs + [editor]))

    def test_military_predecessor_is_not_employment(self):
        military, = [a for a in self.bundle.affiliations if a.immediate_pre_oss]
        self.assertEqual(military.relationship_type, "military_assignment")
        self.assertEqual(military.pre_oss_temporal_basis, "strongly_date_bounded")
        self.assertIsNone(military.employer_name_status)
        self.assertFalse(military.last_civilian_pre_service)
        claim, = [c for c in self.bundle.claims if c.affiliation_key == military.key]
        self.assertTrue(any(s.source_key.endswith("-lebaigue-study") for s in claim.sources))

    def test_unverified_name_match_does_not_publish_education(self):
        candidate, = [p for p in self.bundle.person_updates if p.research_status == "needs_identity_review"]
        self.assertFalse(any(a.person_id == candidate.person_id for a in self.bundle.affiliations))
        self.assertFalse(any(c.person_id == candidate.person_id for c in self.bundle.claims))
        self.assertFalse(candidate.name_variants)

    def test_army_namesakes_have_individual_nonclaim_outcomes(self):
        self.assertEqual(len(self.army.research_attempts),15)
        self.assertEqual(len(self.decisions),16)
        self.assertEqual(len({d["target_id"] for d in self.decisions}),16)
        self.assertEqual(sum(d["decision"]=="rejected" for d in self.decisions),3)
        for row in (1,2,9,16,23,37,42,44):
            a, = [a for a in self.army.research_attempts if a.key.endswith(f"-attempt-{row}")]
            self.assertFalse(any(c.person_id==a.person_id for c in self.army.claims))
        collision, = [a for a in self.army.research_attempts if a.key.endswith("-attempt-44")]
        person, = [p for p in self.army.person_updates if p.person_id==collision.person_id]
        self.assertEqual(person.identity_status,"conflicting")

    def test_army_categories_are_cited_not_employer_claims(self):
        self.assertEqual(len(self.army.affiliations),7)
        self.assertEqual(sum(c.claim_confidence=="high" for c in self.army.claims),2)
        self.assertEqual(sum(c.claim_confidence=="medium" for c in self.army.claims),5)
        for a in self.army.affiliations:
            self.assertIsNone(a.employer_name_status)
            self.assertIsNone(a.organization_key)
            self.assertFalse(a.last_civilian_pre_service)
            self.assertFalse(a.immediate_pre_oss)

    def test_closeout_completes_45_first_reviews_with_no_reused_person(self):
        all_attempts = self.bundle.research_attempts + self.army.research_attempts + self.closeout.research_attempts
        self.assertEqual(len(all_attempts),45)
        self.assertEqual(len({a.person_id for a in all_attempts}),45)
        self.assertTrue(all(a.attempt_number==1 for a in all_attempts))
        self.assertEqual(len(self.closeout.person_updates),27)

    def test_auxiliary_record_separates_service_and_civilian_category(self):
        self.assertEqual(len(self.closeout.affiliations),2)
        aux, = [a for a in self.closeout.affiliations if a.relationship_type=="military_assignment"]
        clerk, = [a for a in self.closeout.affiliations if a.relationship_type=="unknown"]
        self.assertEqual(aux.person_id,clerk.person_id)
        self.assertEqual(aux.start_date,"1943-07-09")
        self.assertIsNone(clerk.organization_key)
        for a in (aux,clerk):
            self.assertIsNone(a.employer_name_status)
            self.assertEqual(a.claim_confidence,"medium")
            self.assertEqual(a.pre_oss_temporal_basis,"temporal_relation_uncertain")
            self.assertFalse(a.last_civilian_pre_service)
            self.assertFalse(a.immediate_pre_oss)
