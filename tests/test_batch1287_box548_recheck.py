from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1287_box548_recheck import CARDS, CASES, OUT, REPEATED_ROW, STUDENT, YEARBOOK


class Box548ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {(int(a.key.split("-")[1][1:]), int(a.key.rsplit("-", 1)[-1])): a
                        for a in cls.bundle.research_attempts}
        cls.people = {u.person_id: u for u in cls.bundle.person_updates}

    def test_dispositions_preserve_duplicates_and_uncertainty(self):
        self.assertEqual(CARDS.keys() | CASES.keys(), self.attempts.keys())
        self.assertNotIn(REPEATED_ROW, self.attempts)
        self.assertEqual(18, len(self.people))
        self.assertEqual(Counter(needs_identity_review=7, requires_archival_review=5,
                                 needs_temporal_review=3, occupation_only_found=3),
                         Counter(u.research_status for u in self.people.values()))
        for a in self.attempts.values():
            self.assertEqual(2, a.attempt_number)
            self.assertIn("Box 548", a.next_action)
            self.assertIsNone(self.people[a.person_id].personnel_file_reviewed)
        self.assertIn("rows 39 and 40", self.people[self.attempts[335,39].person_id].identity_evidence)
        for k in ((336,2),(336,6),(336,10),(336,14)):
            self.assertEqual("ambiguous", self.people[self.attempts[k].person_id].identity_status)

    def test_yearbook_is_not_employment_or_graduation(self):
        musella = self.attempts[STUDENT].person_id
        named, = [a for a in self.bundle.affiliations if a.person_id == musella and a.organization_key]
        self.assertEqual("student", named.relationship_type)
        self.assertEqual("Saint Peter's College", named.organization_name_as_found)
        self.assertIn("yearbook comptroller", named.role_title)
        self.assertEqual("high", named.claim_confidence)
        self.assertEqual("documented_prewar", named.pre_oss_temporal_basis)
        self.assertIsNone(named.start_date)
        self.assertIsNone(named.end_date)
        source_map = {s.key: str(s.stable_url) for s in self.bundle.sources}
        claim, = [c for c in self.bundle.claims if c.affiliation_key == named.key]
        self.assertIn(YEARBOOK, {source_map[s.source_key] for s in claim.sources if s.support_type == "supports"})
        role, = [a for a in self.bundle.affiliations if a.person_id == musella and not a.organization_key]
        self.assertIn("Real estate salesperson", role.role_title)
        self.assertEqual("temporal_relation_uncertain", role.pre_oss_temporal_basis)

    def test_enlistments_do_not_become_transfers_or_civilian_employment(self):
        rows = {a.person_id: a.start_date for a in self.bundle.affiliations if a.relationship_type == "military_assignment"}
        self.assertEqual({self.attempts[335,39].person_id:"1942-02-23", self.attempts[336,20].person_id:"1942-05-20"},
                         rows)
        no_org = [a for a in self.bundle.affiliations if not a.organization_key]
        self.assertEqual(6, len(no_org))
        self.assertEqual(9, len(self.bundle.claims))
        self.assertTrue(all(a.publication_status == "publish_qualified" and a.organization_name_as_found is None for a in no_org))
        self.assertTrue(all(a.relationship_type in {"unknown", "student", "military_assignment"} and
                            not (a.immediate_pre_oss or a.last_civilian_pre_service) for a in self.bundle.affiliations))
