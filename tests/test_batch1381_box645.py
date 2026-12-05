"""Box 645: distinguish newspaper employment, contributions, and military records."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1381_box645_closeout import IVAN, OUT, RIESS, RIGOT


class Box645Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids = {int(a.key.rsplit("-", 1)[1]):a.person_id for a in cls.bundle.research_attempts}

    def at(self, field, r):
        return [x for x in getattr(self.bundle,field) if x.person_id==self.ids[r]]

    def test_index_boundary_has_one_outcome_per_filing(self):
        self.assertEqual(set(self.ids),set(range(21,47)))
        self.assertEqual(len(set(self.ids.values())),26)
        for r in (22,27,33,41):
            self.assertFalse(self.at("affiliations",r))

    def test_riess_newspapers_and_contribution_are_distinct(self):
        roles = self.at("affiliations",RIESS)
        self.assertEqual({a.organization_name_as_found for a in roles if a.relationship_type=="employment"},
                         {"Paris-soir","12-Uhr-Blatt"})
        contribution, = [a for a in roles if a.organization_name_as_found=="Esquire"]
        self.assertEqual(contribution.relationship_type,"professional_affiliation")
        freelance, = [a for a in roles if a.key=="curt-riess-freelance-b804"]
        self.assertEqual(freelance.pre_oss_temporal_basis,"temporal_relation_uncertain")
        self.assertTrue(all(a.end_date is None for a in roles))
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in roles))
        self.assertIn("declined",self.at("person_updates",RIESS)[0].identity_evidence)

    def test_french_assignments_are_qualified_and_non_immediate(self):
        roles = self.at("affiliations",RIGOT)
        self.assertEqual({a.organization_name_as_found for a in roles},{"Régiment des Zouaves de Constantine","BCRA"})
        for a in roles:
            self.assertEqual((a.relationship_type,a.claim_confidence,a.publication_status),
                             ("military_assignment","medium","publish_qualified"))
            self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)

    def test_army_codes_never_name_a_civilian_employer(self):
        army,occupation = self.at("affiliations",IVAN)
        self.assertEqual(army.start_date,"1942-04-01")
        self.assertIn("Teachers and instructors",occupation.role_title)
        self.assertIsNone(occupation.organization_key)
        self.assertTrue(all(a.organization_name_as_found!="Pratt Institute" for a in self.bundle.affiliations))

    def test_john_riley_soldiers_have_distinct_date_and_occupation_evidence(self):
        self.assertNotEqual(self.ids[42],self.ids[43])
        army,occupation = self.at("affiliations",42)
        reserve,student = self.at("affiliations",43)
        self.assertEqual(army.start_date,"1945-03-05")
        self.assertEqual(reserve.start_date,"1942-12-15")
        self.assertIn("activation unknown",reserve.role_title)
        self.assertIn("drivers",occupation.role_title)
        self.assertIn("Students",student.role_title)
        self.assertTrue(all(not a.immediate_pre_oss for a in (army,occupation,reserve,student)))
