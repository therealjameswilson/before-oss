"""Test identification, pre-service categories, and restraint around actual jobs."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1578_box840_closeout import NEW_CODES, OUT, P, PRIOR, ROWS


class Box840EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts={a.key:a for a in b.research_attempts}
        cls.people={p.person_id:p for p in b.person_updates}
        cls.aff={a.key:a for a in b.affiliations}
        cls.claims={c.key:c for c in b.claims}

    def filing(self,p,n):
        return self.people[self.attempts[f"{P}p{p}-attempt-{n}"].person_id]

    def test_all_printed_filings_receive_separate_attempts(self):
        self.assertEqual(len(self.people),36)
        self.assertEqual(set(self.attempts),{f"{P}p{p}-attempt-{n}" for p,n in ROWS})
        for (p,n),prior in PRIOR.items():
            self.assertEqual(self.attempts[f"{P}p{p}-attempt-{n}"].attempt_number,prior+1)

    def test_decoded_trade_groups_do_not_create_employers_or_end_dates(self):
        for (p,n),term in NEW_CODES.items():
            entry=self.filing(p,n)
            self.assertEqual(entry.research_status,"occupation_only_found")
            a=self.aff[f"{P}{n}-1"]
            self.assertEqual(a.occupation,term)
            self.assertIsNone(a.organization_key)
            self.assertIsNone(a.end_date)
            self.assertEqual(a.pre_oss_temporal_basis,"temporal_relation_uncertain")
            self.assertEqual(self.claims[f"{P}{n}-1-claim"].claim_type,"occupation")

    def test_post_oss_and_conflicting_records_do_not_supply_careers(self):
        for p,n in ((505,30),(506,9),(506,12),(506,13)):
            entry=self.filing(p,n)
            self.assertFalse(any(a.person_id==entry.person_id for a in self.aff.values()))
        c=self.claims["norman-williams-army-conflict-b1016"]
        self.assertIn("two Army entries",c.claim_text)
        self.assertEqual(c.publication_status,"conflicting")

    def test_nbc_is_not_assigned_as_immediate_and_lansing_match_is_identity_only(self):
        nbc=self.aff["ian-wythe-williams-nbc-b1015"]
        self.assertEqual(nbc.relationship_type,"employment")
        self.assertFalse(nbc.immediate_pre_oss)
        self.assertFalse(nbc.last_civilian_pre_service)
        refs=self.claims["ian-wythe-williams-nbc-claim-b1015"].sources
        self.assertEqual({r.source_key for r in refs if r.support_type=="supports"},
                         {P+"billboard",P+"broadcast42"})
        lansing=self.filing(506,1)
        self.assertEqual(lansing.identity_status,"high_confidence")
        self.assertEqual(lansing.research_status,"requires_archival_review")
        self.assertEqual(self.claims[P+"lansing-identity"].claim_type,"identity")
        self.assertFalse(any(a.person_id==lansing.person_id for a in self.aff.values()))
