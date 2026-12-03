from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1293_box554_recheck import CARDS, CASES, NEGRE, NEILL, NEILSON, NELLER, NICHOLAS, OUT, ROUTING_ONLY


class Box554ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {int(a.key.rsplit("-",1)[-1]):a for a in cls.bundle.research_attempts}
        cls.people = {p.person_id:p for p in cls.bundle.person_updates}

    def update(self, row):
        return self.people[self.attempts[row].person_id]

    def test_one_log_rechecks_and_three_routing_only_corrections(self):
        self.assertEqual(CARDS.keys() | CASES.keys(), self.attempts.keys())
        self.assertEqual(Counter(requires_archival_review=4, needs_identity_review=4,
                                 needs_temporal_review=2, occupation_only_found=5),
                         Counter(self.update(r).research_status for r in self.attempts))
        routing = [p for p in self.people.values() if p.person_id not in {a.person_id for a in self.attempts.values()}]
        self.assertEqual(len(ROUTING_ONLY),len(routing))
        for update in routing:
            self.assertEqual({"person_id","next_action"}, update.model_fields_set)
            self.assertIn("Box 554, location 230/86/37/05", update.next_action)
        self.assertIn("Box 554 shelf location 230/86/37/04", self.update(NELLER).next_action)
        self.assertIn("Lt in the M I column", self.update(NEGRE).identity_evidence)
        self.assertTrue(all(a.attempt_number==2 for a in self.attempts.values()))
        self.assertTrue(all(p.personnel_file_reviewed is None for p in self.people.values()))

    def test_reserve_and_enlistment_have_distinct_dates_and_neither_predicts_transfer(self):
        early = {a.person_id:a for a in self.bundle.affiliations if a.claim_confidence=="high"}
        self.assertEqual({self.update(r).person_id for r in (NEILL,NEILSON)},early.keys())
        reserve = early[self.update(NEILL).person_id]
        enlisted = early[self.update(NEILSON).person_id]
        self.assertEqual(("1942-06-10","Enlisted Reserve Corps entry"), (reserve.start_date,reserve.role_title))
        self.assertEqual(("1941-06-06","Army enlistment"), (enlisted.start_date,enlisted.role_title))
        self.assertIn("not active-duty induction", reserve.research_notes)
        self.assertTrue(all(a.relationship_type=="military_assignment" and a.pre_oss_temporal_basis=="documented_prewar"
                            and not a.immediate_pre_oss and not a.last_civilian_pre_service for a in early.values()))

    def test_occupational_codes_and_namesake_leads_do_not_become_employers(self):
        student, = [a for a in self.bundle.affiliations if a.relationship_type=="student"]
        self.assertEqual(self.update(NICHOLAS).person_id,student.person_id)
        self.assertEqual("temporal_relation_uncertain",student.pre_oss_temporal_basis)
        cats = [a for a in self.bundle.affiliations if a.claim_confidence=="medium"]
        self.assertEqual(7,len(cats))
        self.assertTrue(all(a.organization_key is None and a.relationship_type in {"unknown","student"}
                            and a.publication_status=="publish_qualified" for a in cats))
        self.assertIn("Ralph Hatcher, not Neill", self.attempts[NEILL].rejection_reasons)
        self.assertEqual(9,len(self.bundle.claims))
