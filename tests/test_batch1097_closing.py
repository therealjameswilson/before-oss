import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1097_page187_closing as batch
from scripts import generate_batch1097_page187_followup as focused
from scripts import generate_batch1097_page187_opening as opening


class Page187ClosingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw, cls.decisions = batch.build_bundle()
        cls.bundle = EvidenceBundle.model_validate(cls.raw)

    def test_exact_disjoint_page_cohort_and_repeatable_files(self):
        self.assertEqual(self.raw, json.loads(batch.OUTPUT.read_text(encoding="utf-8")))
        rows = [int(a.key.rsplit("-", 1)[-1]) for a in self.bundle.research_attempts]
        excluded = {4, 6, 11, 21, 26, 31, 46, *focused.PEOPLE}
        self.assertEqual(set(rows), set(range(1, 47)) - excluded)
        self.assertEqual(len(rows), len(set(a.person_id for a in self.bundle.research_attempts)))
        self.assertTrue({a.person_id for a in self.bundle.research_attempts}.isdisjoint({a["person_id"] for a in opening.build_bundle()["research_attempts"]}))
        with batch.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual([r["target_id"] for r in csv.DictReader(stream)], [item[0] for item in self.decisions])
        self.assertEqual(len(self.decisions), 6)

    def test_eleanor_student_and_dorm_role_not_employers(self):
        roles = [a for a in self.bundle.affiliations if a.person_id == batch.ELEANOR]
        self.assertEqual(len(roles), 3)
        self.assertEqual([(a.relationship_type, a.organization_name_as_found) for a in roles if a.immediate_pre_oss], [("student", "Radcliffe College")])
        self.assertFalse(any(a.employer_name_status or a.last_civilian_pre_service for a in roles))
        self.assertTrue(any("1944" in claim.temporal_assessment for claim in self.bundle.claims if claim.person_id == batch.ELEANOR))

    def test_college_appointment_and_board_service_are_not_conflated_for_hagen(self):
        roles = [a for a in self.bundle.affiliations if a.person_id == batch.EVERETT]
        self.assertEqual([(a.organization_name_as_found, a.relationship_type) for a in roles],
                         [("Michigan State College", "employment"), ("National Resources Planning Board", "government_assignment")])
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in roles))
        self.assertEqual(roles[1].publication_status, "publish_qualified")

    def test_late_army_entry_is_not_civilian_evidence(self):
        haggerty = next(item[1] for item in batch.ARMY if item[0] == 38)
        self.assertFalse(any(a.person_id == haggerty for a in self.bundle.affiliations))
        self.assertTrue(any(c.person_id == haggerty and "postdates" in c.temporal_assessment for c in self.bundle.claims))
        hagio = next(p for p in self.bundle.person_updates if p.person_id == "3658fec8-8c95-5786-b7ce-4236fe530335")
        self.assertIsNone(hagio.name_variants)
        self.assertEqual(hagio.research_status, "requires_archival_review")
