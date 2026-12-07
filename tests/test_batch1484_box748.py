import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1484_box748_closeout import OCCS, OUT, P


class Box748ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text()))
        cls.aff = {a.key: a for a in bundle.affiliations}
        cls.claim = {c.key: c for c in bundle.claims}
        cls.attempt = {a.key: a for a in bundle.research_attempts}
        cls.update = {u.person_id: u for u in bundle.person_updates}

    def pid(self, p, r):
        return self.attempt[P+f"p{p}-attempt-{r}"].person_id

    def test_preserved_noncontiguous_box_and_postwar_lead(self):
        self.assertEqual(set(self.attempt), {
            *(P+f"p449-attempt-{r}" for r in (25,*range(32,47))),
            *(P+f"p450-attempt-{r}" for r in range(1,14) if r!=10),
        })
        self.assertEqual(len(self.update),28)
        self.assertFalse(any(a.person_id==self.pid(449,41) for a in self.aff.values()))
        self.assertIn("after OSS dissolution",self.attempt[P+"p449-attempt-41"].research_notes)

    def test_tom_stix_three_distinct_types_no_civilian_employer(self):
        p=self.pid(450,4)
        roles=[a for a in self.aff.values() if a.person_id==p]
        self.assertEqual([a.relationship_type for a in roles],["military_assignment","volunteer","student","student"])
        self.assertTrue(roles[0].immediate_pre_oss)
        self.assertEqual(roles[0].pre_oss_temporal_basis,"explicit_immediate")
        self.assertTrue(all(not a.last_civilian_pre_service for a in roles))
        self.assertTrue(all(not a.immediate_pre_oss for a in roles[1:]))
        self.assertEqual(roles[1].claim_confidence,"high")
        self.assertIsNone(roles[0].start_date)

    def test_stiver_and_stockly_chronology_is_not_implied_by_institutional_context(self):
        stiver=self.aff["michael-l-stiver-coi-b919"]
        self.assertEqual(stiver.relationship_type,"professional_affiliation")
        self.assertFalse(stiver.immediate_pre_oss)
        stockly=self.aff[P+"p450-8-1"]
        self.assertEqual((stockly.identity_confidence,stockly.claim_confidence),("probable","medium"))
        self.assertEqual(stockly.pre_oss_temporal_basis,"temporal_relation_uncertain")
        self.assertIsNone(stockly.start_date)
        self.assertFalse(stockly.immediate_pre_oss)

    def test_intakes_and_hobby_radio_do_not_name_employers(self):
        for (page,row),stem in OCCS.items():
            a=self.aff[f"{stem}-occupation-b918"]
            self.assertIsNone(a.end_date)
            self.assertEqual(a.relationship_type,"unknown")
            self.assertFalse(self.aff[P+f"p{page}-{row}-1"].immediate_pre_oss)
        signal=self.aff[P+"p449-43-1"]
        self.assertEqual(signal.relationship_type,"military_assignment")
        self.assertEqual(signal.identity_confidence,"probable")
        self.assertFalse(signal.last_civilian_pre_service)
        self.assertFalse(signal.immediate_pre_oss)
