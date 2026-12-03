from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1292_box553_recheck import CARDS, CASES, NAURA, J_NEFF, NECCI, OUT, R_NEFF, ROSTER


class Box553ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {
            (int(a.key.split("-")[1][1:]), int(a.key.rsplit("-",1)[-1])): a
            for a in cls.bundle.research_attempts
        }
        cls.people = {p.person_id:p for p in cls.bundle.person_updates}

    def update(self, key):
        return self.people[self.attempts[key].person_id]

    def test_dispositions_and_uninterpreted_fields(self):
        self.assertEqual(CARDS.keys() | CASES.keys(), self.attempts.keys())
        self.assertEqual(Counter(requires_archival_review=9, needs_identity_review=4,
                                 needs_temporal_review=2, occupation_only_found=3),
                         Counter(p.research_status for p in self.people.values()))
        self.assertTrue(all(a.attempt_number==2 for a in self.attempts.values()))
        self.assertTrue(all(p.personnel_file_reviewed is None for p in self.people.values()))
        self.assertIn("Part sent", self.update(NECCI).identity_evidence)
        self.assertIn("seven following digits", self.update(J_NEFF).identity_evidence)

    def test_naura_uses_out_of_sequence_box_and_undated_division(self):
        u = self.update(NAURA)
        self.assertEqual(["Charles J Nuara"], u.name_variants)
        self.assertIn("Box 565", u.next_action)
        self.assertIn("230/86/37/06", u.next_action)
        division, = [a for a in self.bundle.affiliations if a.person_id==u.person_id and a.organization_key]
        self.assertEqual("36th Infantry Division", division.organization_name_as_found)
        self.assertEqual("temporal_relation_uncertain", division.pre_oss_temporal_basis)
        self.assertFalse(division.immediate_pre_oss)
        self.assertIsNone(division.start_date)
        claim, = [c for c in self.bundle.claims if c.affiliation_key==division.key]
        urls = {s.key:s.stable_url for s in self.bundle.sources}
        self.assertEqual({ROSTER}, {urls[s.source_key] for s in claim.sources if s.support_type=="supports"})

    def test_neff_only_verified_earlier_and_categories_never_employment(self):
        earlier, = [a for a in self.bundle.affiliations if a.claim_confidence=="high"
                    and a.pre_oss_temporal_basis=="documented_prewar"]
        self.assertEqual(self.update(R_NEFF).person_id, earlier.person_id)
        self.assertEqual(["Robert P Neff"], self.update(R_NEFF).name_variants)
        self.assertIn("P/R", self.update(R_NEFF).identity_evidence)
        self.assertEqual("1941-02-17", earlier.start_date)
        self.assertEqual("military_assignment", earlier.relationship_type)
        self.assertFalse(earlier.immediate_pre_oss)
        self.assertFalse(earlier.last_civilian_pre_service)
        cats = [a for a in self.bundle.affiliations if a.claim_confidence=="medium"]
        self.assertEqual(5, len(cats))
        self.assertTrue(all(a.relationship_type=="unknown" and a.organization_key is None
                            and a.publication_status=="publish_qualified" for a in cats))
        self.assertEqual(7, len(self.bundle.claims))
