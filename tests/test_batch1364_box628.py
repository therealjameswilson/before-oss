"""Guard Box 628 scope and prevent dates and positions migrating between people."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1364_box628_closeout import (
    AKELEY, CASES, FRANK, HAROLD, MARTIN, MAURICE, OUT, QUENTEL, QUILL, ROBERT, WALDO,
)


class Box628Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids = {
            int(a.key.split("-")[2])*100+int(a.key.rsplit("-",1)[1]): a.person_id
            for a in cls.bundle.research_attempts
        }

    def records(self, kind, row):
        return [a for a in getattr(self.bundle,kind) if a.person_id==self.ids[row]]

    def test_scope_and_shared_candidate(self):
        self.assertEqual(set(CASES),{38119}|set(range(38130,38147))|set(range(38201,38206)))
        self.assertEqual(set(self.ids), set(CASES))
        self.assertEqual(len(set(self.ids.values())), 23)
        self.assertFalse(self.records("affiliations",QUENTEL))
        candidate, = self.records("claims",QUENTEL)
        self.assertEqual(candidate.publication_status,"publish_qualified")
        self.assertIn("Box 627",candidate.identity_match_assessment)

    def test_three_cards_distinguish_occupation_and_reserve_from_activation(self):
        for person,day,kind in ((QUILL,"1942-07-02","unknown"),(MAURICE,"1942-10-21","student"),(FRANK,"1942-10-06","unknown")):
            with self.subTest(person=person):
                roles=self.records("affiliations",person)
                military, = [a for a in roles if a.relationship_type=="military_assignment"]
                category, = [a for a in roles if a.relationship_type==kind]
                self.assertEqual((military.start_date,military.claim_confidence),(day,"medium"))
                self.assertEqual(military.pre_oss_temporal_basis,"temporal_relation_uncertain")
                self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in roles))
                self.assertIsNone(category.organization_key)
                if person==MAURICE:
                    self.assertEqual(military.organization_name_as_found,"Enlisted Reserve Corps")
                    self.assertIn("activation unknown",military.role_title)

    def test_quigley_employment_and_likely_coi_stay_distinct(self):
        education, = [a for a in self.records("affiliations",MARTIN) if a.relationship_type=="student"]
        firm, = [a for a in self.records("affiliations",MARTIN) if a.last_civilian_pre_service]
        coi, = [a for a in self.records("affiliations",MARTIN) if a.immediate_pre_oss]
        self.assertEqual(education.end_date,"1939")
        self.assertEqual(firm.key,"martin-quigley-publishing-b783")
        self.assertFalse(firm.immediate_pre_oss)
        self.assertEqual((coi.pre_oss_temporal_basis,coi.end_date),("probable_immediate",None))
        self.assertEqual(coi.relationship_type,"government_assignment")

    def test_unlinked_roles_and_namesakes_do_not_become_employers(self):
        for person in (HAROLD,WALDO,AKELEY):
            with self.subTest(person=person):
                self.assertFalse(self.records("affiliations",person))
                note, = self.records("claims",person)
                self.assertEqual(note.claim_type,"identity")
                self.assertEqual(note.publication_status,"published" if person==AKELEY else "withheld_low_confidence")
        command, = self.records("affiliations",ROBERT)
        self.assertEqual((command.start_date,command.end_date),("1943-11-09",None))
        self.assertFalse(command.immediate_pre_oss)
