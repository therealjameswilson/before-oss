import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1490_box754_closeout import OCCS, OUT, P


class Box754ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text()))
        cls.aff = {a.key: a for a in bundle.affiliations}
        cls.claim = {c.key: c for c in bundle.claims}
        cls.org = {o.key: o for o in bundle.organizations}
        cls.attempt = {a.key: a for a in bundle.research_attempts}
        cls.source = {s.key: s for s in bundle.sources}

    def person(self, page, row):
        return self.attempt[f"{P}p{page}-attempt-{row}"].person_id

    def test_all_rows_and_distinct_filing_ids(self):
        self.assertEqual(len(self.attempt), 39)
        self.assertEqual(len({a.person_id for a in self.attempt.values()}), 39)
        for first, second in ((22, 23), (28, 29), (35, 36), (43, 44)):
            self.assertNotEqual(self.person(453,first), self.person(453,second))
        self.assertNotEqual(self.person(453,13), self.person(453,15))

    def test_candidate_school_and_officer_file_do_not_publish_as_facts(self):
        for r in (43,44):
            c = self.claim[f"identity-richard-k-stuart-candidate-row{r}-b926"]
            self.assertEqual(c.person_id, self.person(453,r))
            self.assertEqual(c.publication_status,"withheld_low_confidence")
            self.assertTrue(any(self.source[s.source_key].stable_url.endswith("richard-stuart-10172693") for s in c.sources))
        self.assertEqual(self.claim["identity-francois-strub-candidate-b926"].claim_confidence,"low")
        unresolved={self.person(453,r) for r in (25,36,43,44)}
        self.assertFalse(unresolved & {a.person_id for a in self.aff.values()})

    def test_radio_roles_and_service_chronology_remain_separate(self):
        work = self.aff["milburn-stuckwish-wsoy-b927"]
        corps = self.aff["milburn-stuckwish-signal-corps-b927"]
        self.assertEqual((work.relationship_type, work.employer_name_status),("employment","named"))
        self.assertTrue(work.last_civilian_pre_service)
        self.assertEqual(corps.relationship_type,"military_assignment")
        self.assertEqual(corps.pre_oss_temporal_basis,"probable_immediate")
        self.assertIsNone(work.end_date)
        self.assertIsNone(corps.start_date)
        self.assertIsNone(corps.end_date)
        self.assertIn("WJBL",self.org["wsoy-b927"].aliases)
        self.assertIn("March 8, 1943",self.claim["immediate-milburn-stuckwish-signal-corps-b927"].temporal_assessment)

    def test_manchester_association_and_trade_do_not_create_employer(self):
        prefix=f"{P}p453-32-"
        trade, league=(self.aff[prefix+str(n)] for n in (1,2))
        self.assertEqual(trade.relationship_type,"unknown")
        self.assertIsNone(trade.organization_key)
        self.assertEqual(league.relationship_type,"professional_affiliation")
        self.assertFalse(league.immediate_pre_oss)
        self.assertFalse(league.last_civilian_pre_service)
        self.assertTrue(self.aff["walter-struewe-exiled-trade-unionist-b926"].immediate_pre_oss)
        self.assertIsNone(self.aff["zbigniew-strzelinski-polish-armed-forces-b926"].start_date)

    def test_occupation_cards_are_not_civilian_endpoints(self):
        for stem,batch in OCCS.values():
            a=self.aff[f"{stem}-occupation-{batch}"]
            self.assertIsNone(a.end_date)
            self.assertIsNone(a.organization_key)
        reserve=self.aff[f"{P}p453-13-1"]
        self.assertIn("activation unknown",reserve.role_title)
        self.assertEqual(reserve.start_date,"1942-11-11")
        self.assertFalse(reserve.immediate_pre_oss)
