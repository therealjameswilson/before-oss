"""Box 610 tests: employment sequence, verified filing scope, and 9-02 correction."""
from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1346_box610_closeout import ARMY, CASES, MAGDA, OUT, POLGAR, POLONSKY, POMERANZ


class Box610Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people = {int(a.key.rsplit("-",1)[-1]):a.person_id for a in cls.bundle.research_attempts}

    def roles(self,r):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[r]]

    def test_printed_box_membership_and_evidence(self):
        self.assertEqual(set(CASES),set(self.people))
        self.assertEqual(31,len(set(self.people.values())))
        self.assertNotIn(15,self.people)
        self.assertEqual(Counter(high=6,medium=26),Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertTrue(all(c.sources for c in self.bundle.claims))

    def test_polonsky_has_two_named_early_employers_without_paramount_transfer_inference(self):
        earlier = [x for x in self.roles(POLONSKY) if x.employer_name_status=="named"]
        self.assertEqual({"Gertrude Berg","City College of New York"},
                         {x.organization_name_as_found for x in earlier})
        paramount,=[x for x in self.roles(POLONSKY) if x.key=="abraham-polonsky-paramount-b765"]
        self.assertFalse(paramount.immediate_pre_oss or paramount.last_civilian_pre_service)
        self.assertEqual("professional_affiliation",paramount.relationship_type)
        self.assertEqual("temporal_relation_uncertain",paramount.pre_oss_temporal_basis)
        self.assertTrue(any(x.role_title=="Labor organizer" and x.employer_name_status is None for x in self.roles(POLONSKY)))

    def test_library_and_student_affiliations_are_not_conflated(self):
        library,=self.roles(MAGDA)
        self.assertEqual(("employment","named","Bryn Mawr College library"),
                         (library.relationship_type,library.employer_name_status,library.organization_name_as_found))
        self.assertFalse(library.last_civilian_pre_service or library.immediate_pre_oss)
        accounting,=self.roles(POLGAR)
        self.assertEqual("student",accounting.relationship_type)
        self.assertIsNone(accounting.organization_key)

    def test_902_is_automobile_manufacture_in_both_current_and_corrected_records(self):
        _,polevoy=self.roles(20)
        mac,=[a for a in self.bundle.affiliations if a.key=="andrew-s-macdowell-army-association-b1033"]
        self.assertIn("Automobile manufacturing",polevoy.role_title)
        self.assertIn("Automobile manufacturing",mac.occupation)
        for row in ARMY:
            _,occupation=self.roles(row)
            self.assertIsNone(occupation.organization_key)
            self.assertIsNone(occupation.employer_name_status)

    def test_pomeranz_file_range_is_not_a_service_interval(self):
        dossier,=self.roles(POMERANZ)
        self.assertFalse(dossier.immediate_pre_oss)
        self.assertIsNone(dossier.start_date)
        self.assertIsNone(dossier.end_date)
