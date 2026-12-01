import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1269_access_closeout import CASES, NEVADA, NOEL, NOWAKOWSKI, OUT


class AccessCloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))

    def test_name_census_keeps_rows_from_distinct_pages_separate(self):
        a,b = (324,6),(331,6)
        rows = [(a,"Scott","John","K"),(b,"Scott","John","L")]
        record = b"00000000" + b"SCOTT JOHN K".ljust(24,b" ") + b" " * 57 + b"\r\n"
        counts,total,_ = count_candidate_prefixes(rows,[record])
        self.assertEqual(1,total)
        self.assertEqual({a:{"middle_agrees":1},b:{"middle_differs":1}},counts)
        with self.assertRaisesRegex(ValueError,"selected twice"):
            count_candidate_prefixes(rows+[rows[0]],[])

    def test_alternatives_do_not_turn_blocked_requests_into_negative_evidence(self):
        attempts = {a.key:a for a in self.bundle.research_attempts}
        updates = {u.person_id:u for u in self.bundle.person_updates}
        self.assertEqual(13,len(attempts))
        self.assertEqual(13,len(updates))
        for (page,row), (_,box,prior,_,_,_,_) in CASES.items():
            a = attempts[f"b1269-p{page}-access-attempt-{row}"]
            self.assertEqual(prior+1,a.attempt_number)
            self.assertEqual("source_reviewed",a.outcome)
            self.assertIn("Past access failures stand",a.research_notes)
            self.assertIn(f"Box {box}:",updates[a.person_id].next_action)
            self.assertNotEqual("no_reliable_result_after_protocol",updates[a.person_id].research_status)
            self.assertEqual((page,row) in {NEVADA,NOWAKOWSKI},
                             any(f.person_id==a.person_id for f in self.bundle.affiliations))
            if (page,row)==NOEL:
                self.assertIn("zero was not printed",a.rejection_reasons)
        self.assertEqual(7,sum(u.research_status=="requires_archival_review" for u in updates.values()))

    def test_two_rosters_support_historical_employer_but_not_immediate_or_final_work(self):
        employment, = (r for r in self.bundle.affiliations if r.relationship_type=="employment")
        education, = (r for r in self.bundle.affiliations if r.relationship_type=="student")
        navy, = (r for r in self.bundle.affiliations if r.relationship_type=="military_assignment")
        self.assertEqual("Shattuck School",employment.organization_name_as_found)
        self.assertEqual(("1930","1932"),(employment.start_date,employment.end_date))
        self.assertEqual("high",employment.claim_confidence)
        self.assertEqual("documented_prewar",employment.pre_oss_temporal_basis)
        self.assertEqual(education.person_id,employment.person_id)
        self.assertEqual("Marietta College",education.organization_name_as_found)
        self.assertEqual("publish_qualified",navy.publication_status)
        self.assertEqual("temporal_relation_uncertain",navy.pre_oss_temporal_basis)
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in self.bundle.affiliations))
        claim, = (c for c in self.bundle.claims if c.affiliation_key==employment.key)
        keys = {s.source_key for s in claim.sources if s.support_type=="supports"}
        self.assertEqual({"b1269-p340-access-shads31","b1269-p340-access-shads32"},keys)
