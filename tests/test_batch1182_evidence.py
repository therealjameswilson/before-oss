"""Check that page 272 review preserves contradictory identities and dated roles."""
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle


class Page272OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1] / "research"
        for field, name in (("bundle","lemberger"),("army","army"),("closeout","closeout")):
            path = root / f"evidence-page272-{name}_batch-1182_2026-11-30.json"
            setattr(cls,field,EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8")))
        with (root / "army_review_decisions_2026-11-30_batch1182_page272_army.csv").open(encoding="utf-8") as f:
            cls.decisions = list(csv.DictReader(f))

    def test_mining_and_legal_work_do_not_invent_an_employer(self):
        jobs = [a for a in self.bundle.affiliations if a.relationship_type=="employment"]
        self.assertEqual({j.role_title for j in jobs},{"Coal miner","Legal trainee"})
        self.assertTrue(all(j.employer_name_status=="unnamed" and j.organization_key is None for j in jobs))
        miner, = [j for j in jobs if j.role_title=="Coal miner"]
        self.assertEqual((miner.start_date,miner.city,miner.claim_confidence),("1941","Carmaux","high"))
        self.assertTrue(all(not j.last_civilian_pre_service and not j.immediate_pre_oss for j in jobs))

    def test_wartime_affiliations_preserve_timing_and_distinct_relationships(self):
        legion, = [a for a in self.bundle.affiliations if a.relationship_type=="military_assignment"]
        resistance, = [a for a in self.bundle.affiliations if a.relationship_type=="professional_affiliation"]
        self.assertEqual(legion.publication_status,"publish_qualified")
        self.assertEqual(resistance.pre_oss_temporal_basis,"temporal_relation_uncertain")
        self.assertFalse(legion.immediate_pre_oss)
        self.assertFalse(resistance.immediate_pre_oss)
        attempt, = self.bundle.research_attempts
        self.assertEqual(attempt.attempt_number,1)

    def test_every_printed_row_has_a_distinct_first_attempt(self):
        all_attempts = self.bundle.research_attempts + self.army.research_attempts + self.closeout.research_attempts
        self.assertEqual(len(all_attempts),46)
        self.assertEqual(len({a.person_id for a in all_attempts}),46)
        self.assertTrue(all(a.attempt_number==1 for a in all_attempts))

    def test_held_army_matches_have_no_public_claims(self):
        self.assertEqual(len(self.army.claims),12)
        self.assertEqual(sorted(d["decision"] for d in self.decisions),["accepted"]*12+["plausible"]*2+["rejected"]*2)
        for row in (8,31,37,42):
            attempt, = [a for a in self.army.research_attempts if a.key.endswith(f"-attempt-{row}")]
            self.assertFalse(any(c.person_id==attempt.person_id for c in self.army.claims))
        late, = [a for a in self.closeout.research_attempts if a.key.endswith("-attempt-19")]
        self.assertFalse(any(c.person_id==late.person_id for c in self.closeout.claims))
        self.assertIn("1946",late.rejection_reasons)

    def test_navy_is_a_dated_earlier_assignment_not_civilian_employment(self):
        navy, = [a for a in self.closeout.affiliations if a.organization_name_as_found=="Marina"]
        claim, = [c for c in self.closeout.claims if c.affiliation_key==navy.key]
        self.assertEqual((navy.relationship_type,navy.state_or_region),("military_assignment","Sardinia"))
        self.assertFalse(navy.immediate_pre_oss or navy.last_civilian_pre_service)
        self.assertIsNone(navy.employer_name_status)
        self.assertEqual({s.source_key.rsplit("-",1)[1] for s in claim.sources},{"gazette","corriere"})

    def test_legal_occupation_does_not_impute_a_firm_or_contract(self):
        lawyer, = [a for a in self.closeout.affiliations if a.role_title=="Lawyer"]
        self.assertIsNone(lawyer.organization_key)
        self.assertEqual(lawyer.relationship_type,"unknown")
        self.assertFalse(lawyer.immediate_pre_oss or lawyer.last_civilian_pre_service)
        assignments = [a for a in self.closeout.affiliations if a.person_id==lawyer.person_id and a.key!=lawyer.key]
        self.assertEqual({a.relationship_type for a in assignments},{"military_assignment","government_assignment"})
        self.assertTrue(all(a.employer_name_status is None for a in assignments))
