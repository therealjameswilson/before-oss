from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1290_box551_recheck import CARDS, CASES, EARLY, OUT, HARVARD_ID


class Box551ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {(int(a.key.split("-")[1][1:]), int(a.key.rsplit("-", 1)[-1])): a
                        for a in cls.bundle.research_attempts}
        cls.people = {p.person_id:p for p in cls.bundle.person_updates}

    def pid(self, row, page=337):
        return self.attempts[page,row].person_id

    def test_review_dispositions_and_exclusions(self):
        self.assertEqual(CARDS.keys() | CASES.keys(), self.attempts.keys())
        self.assertEqual(Counter(requires_archival_review=4, needs_identity_review=7,
                                 needs_temporal_review=5, occupation_only_found=5),
                         Counter(p.research_status for p in self.people.values()))
        self.assertTrue(all(a.attempt_number == 2 for a in self.attempts.values()))
        self.assertTrue(all(u.personnel_file_reviewed is None for u in self.people.values()))
        for row in (42,43,44):
            self.assertEqual("ambiguous", self.people[self.pid(row)].identity_status)
        self.assertIn("substantially different protected field", self.people[self.pid(2,338)].identity_evidence)
        self.assertNotIn(self.pid(2,338), {a.person_id for a in self.bundle.affiliations})

    def test_free_thai_and_unconfirmed_student_pathways(self):
        orgs = {o.key:o for o in self.bundle.organizations}
        claims = [a for a in self.bundle.affiliations if a.person_id==self.pid(34)]
        volunteer, = (a for a in claims if a.relationship_type=="volunteer")
        student, = (a for a in claims if a.relationship_type=="student")
        self.assertEqual("Free Thai Movement", orgs[volunteer.organization_key].canonical_name)
        self.assertEqual("high", volunteer.claim_confidence)
        self.assertEqual(HARVARD_ID, orgs[student.organization_key].organization_id)
        self.assertEqual("publish_qualified", student.publication_status)
        possible, = (a for a in self.bundle.affiliations if a.person_id==self.pid(33))
        self.assertEqual("student", possible.relationship_type)
        self.assertEqual("publish_qualified", possible.publication_status)
        self.assertEqual("probable", possible.identity_confidence)
        self.assertIsNone(possible.organization_name_as_found)
        self.assertIsNone(self.people[self.pid(33)].name_variants)

    def test_reserve_entry_and_occupation_not_active_duty_or_employment(self):
        named = {a.person_id:a for a in self.bundle.affiliations if a.relationship_type=="military_assignment"}
        self.assertEqual({self.pid(r,p) for p,r in EARLY}, named.keys())
        self.assertEqual("1942-05-14", named[self.pid(32)].start_date)
        self.assertEqual("Enlisted Reserve Corps", named[self.pid(32)].organization_name_as_found)
        self.assertIn("not active-duty induction", named[self.pid(32)].research_notes)
        categories = [a for a in self.bundle.affiliations if a.relationship_type=="unknown"]
        self.assertEqual(9, len(categories))
        self.assertTrue(all(a.organization_key is None and a.publication_status=="publish_qualified" for a in categories))
        self.assertTrue(all(not (a.immediate_pre_oss or a.last_civilian_pre_service) for a in self.bundle.affiliations))
        self.assertEqual(16, len(self.bundle.claims))
