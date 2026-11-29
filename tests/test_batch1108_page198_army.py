"""Guard the page 198 split between identity, occupation, and employment."""

import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1108_page198_army as army


class Page198ArmyTests(unittest.TestCase):
    def setUp(self):
        doc, self.decisions = army.build()
        self.bundle = EvidenceBundle.model_validate(doc)

    def test_checked_in_outputs_are_reproducible(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(army.OUTPUT.read_text(encoding="utf-8")))
        with army.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decisions = [(r["target_id"], r["decision"], r["rationale"]) for r in csv.DictReader(stream)]
        self.assertEqual(decisions, self.decisions)
        self.assertEqual(len(decisions), 12)
        self.assertEqual(len({r.person_id for r in self.bundle.research_attempts if r.attempt_number == 1}), 16)

    def test_only_the_confirmed_card_layout_supports_student_status(self):
        student = [a for a in self.bundle.affiliations if a.relationship_type == "student"]
        self.assertEqual(len(student), 1)
        self.assertEqual((student[0].person_id, student[0].start_date), (army.HAUPTLI, "1943-06-29"))
        self.assertIsNone(student[0].organization_key)
        self.assertEqual(student[0].pre_oss_temporal_basis, "temporal_relation_uncertain")
        self.assertEqual(student[0].publication_status, "publish_qualified")

    def test_no_disputed_person_or_post_oss_civilian_code_creates_affiliation(self):
        holds = [p for p in self.bundle.person_updates
                 if p.research_status in {"conflicting_sources", "requires_archival_review"}]
        self.assertEqual(len(holds), 10)
        self.assertEqual(len([p for p in holds if p.research_status == "conflicting_sources"]), 3)
        self.assertFalse({p.person_id for p in holds} & {a.person_id for a in self.bundle.affiliations})
        self.assertTrue(all(not a.start_date or a.start_date < "1945-10-01" for a in self.bundle.affiliations))

    def test_occurrence_and_occupation_are_not_immediate_or_employment(self):
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service or a.employer_name_status
                             for a in self.bundle.affiliations))
        concert = next(a for a in self.bundle.affiliations if a.relationship_type == "professional_affiliation")
        self.assertEqual((concert.person_id, concert.organization_name_as_found, concert.start_date, concert.end_date),
                         (army.HAVSKY, "Shanghai Municipal Orchestra", "1940-11-03", "1940-11-03"))
        known = {a.person_id for a in self.bundle.affiliations if a.pre_oss_temporal_basis == "documented_prewar"}
        self.assertEqual(known, {army.HAVSKY, "cb40c9d3-16f1-5c89-bb4c-eb52eeda3bf1"})
