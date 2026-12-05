"""Batch 1363 guards against attributing a candidate's career to either filing."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1363_box627_closeout import CASES, OUT, P


class Box627Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people = {
            int(a.key.rsplit("-",1)[1]): a.person_id for a in cls.bundle.research_attempts
        }

    def for_row(self, entries, row):
        return [entry for entry in entries if entry.person_id == self.people[row]]

    def test_only_printed_box627_rows_are_updated(self):
        self.assertEqual(set(CASES), set(range(8,30))-{19})
        self.assertEqual(set(self.people), set(CASES))
        self.assertEqual(len(set(self.people.values())), 21)
        self.assertEqual({u.person_id for u in self.bundle.person_updates}, set(self.people.values()))

    def test_quereau_candidate_retains_stable_keys_without_attaching_roles(self):
        for row,rank in ((22,"capt"),(23,"maj")):
            with self.subTest(rank=rank):
                self.assertFalse(self.for_row(self.bundle.affiliations, row))
                claims = self.for_row(self.bundle.claims, row)
                base = f"edmund-p-quereau-{rank}-b782"
                self.assertEqual({c.key for c in claims}, {f"{k}-{base}" for k in ("identity","last-civilian","immediate")})
                self.assertTrue(all(c.claim_confidence=="medium" and c.publication_status=="publish_qualified"
                                    and c.affiliation_key is None for c in claims))
                self.assertEqual({c.claim_type for c in claims}, {"identity","other_pre_oss_affiliation"})
                identity = next(c for c in claims if c.claim_type=="identity")
                self.assertIn(P+"quereau-ut1931", {s.source_key for s in identity.sources})
                signal = next(c for c in claims if c.key.startswith("immediate"))
                self.assertIn("direct transfer are not established", signal.temporal_assessment)

    def test_quentel_is_a_candidate_not_a_merge(self):
        self.assertFalse(self.for_row(self.bundle.affiliations,20))
        lead, = self.for_row(self.bundle.claims,20)
        self.assertEqual(lead.publication_status,"publish_qualified")
        self.assertIn("Boxes 627 and 628",lead.identity_match_assessment)

    def test_bounded_army_evidence_and_conflicts(self):
        for row,day,confidence in ((14,"1943-07-27","medium"),(21,"1943-04-23","medium"),(27,"1940-12-03","high")):
            with self.subTest(row=row):
                roles = self.for_row(self.bundle.affiliations,row)
                service, = [a for a in roles if a.relationship_type=="military_assignment"]
                self.assertEqual((service.start_date,service.claim_confidence), (day,confidence))
                self.assertFalse(service.immediate_pre_oss)
                self.assertFalse(any(a.last_civilian_pre_service for a in roles))
                self.assertEqual(len(roles),1 if row==27 else 2)
        for row in (8,9,10,15,24,29):
            self.assertFalse(self.for_row(self.bundle.affiliations,row))
        for row in (8,15,29):
            conflict, = self.for_row(self.bundle.claims,row)
            self.assertEqual(conflict.publication_status,"conflicting")
