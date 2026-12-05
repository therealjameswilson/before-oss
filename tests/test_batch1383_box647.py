"""Box 647: nonconsecutive rows, wartime identity and temporal qualification."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1383_box647_closeout import DOLAN, ELIZ, HAIDEN, HERSCHEL, JACK, OSKAR, OUT, OVE


class Box647Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids={int(a.key.rsplit("-",1)[1]):a.person_id for a in cls.bundle.research_attempts}

    def at(self,field,r):
        return [x for x in getattr(self.bundle,field) if x.person_id==self.ids[r]]

    def test_nonconsecutive_box_is_complete(self):
        self.assertEqual(set(self.ids),set(range(20,38))-{33})
        self.assertEqual(len(set(self.ids.values())),17)

    def test_wartime_identity_is_not_earlier_employment(self):
        for r in (OVE,ELIZ,DOLAN):
            update,=self.at("person_updates",r)
            self.assertEqual(update.identity_status,"high_confidence")
            self.assertEqual(update.research_status,"requires_archival_review")
            claim,=self.at("claims",r)
            self.assertEqual(claim.claim_type,"identity")
            self.assertFalse(self.at("affiliations",r))
        self.assertIn("Ove A. B. Rise",self.at("person_updates",OVE)[0].name_variants)
        self.assertIn("Elisabeth Risler",self.at("person_updates",ELIZ)[0].name_variants)

    def test_rismiller_exact_identifier_does_not_override_name_conflict(self):
        update,=self.at("person_updates",HERSCHEL)
        self.assertEqual((update.identity_status,update.research_status),("ambiguous","needs_identity_review"))
        self.assertIn("rather than printed G",update.identity_evidence)
        self.assertFalse(self.at("affiliations",HERSCHEL))
        self.assertFalse(self.at("claims",HERSCHEL))

    def test_rismondo_intake_and_civilian_code_do_not_date_the_degree(self):
        intake,code,degree=self.at("affiliations",OSKAR)
        self.assertEqual((intake.start_date,intake.relationship_type),("1943-11-16","military_assignment"))
        self.assertIn("Deckhands and sailors",code.role_title)
        self.assertIsNone(code.organization_key)
        self.assertEqual((degree.key,degree.pre_oss_temporal_basis),("oskar-rismondo-nyu-b807","temporal_relation_uncertain"))
        self.assertTrue(all(not a.immediate_pre_oss and a.relationship_type!="employment"
                            for a in self.at("affiliations",OSKAR)))

    def test_dartmouth_class_and_army_listing_are_distinct(self):
        college,army=self.at("affiliations",HAIDEN)
        self.assertEqual((college.key,college.relationship_type),("haiden-ritchie-dartmouth-b807","student"))
        self.assertIsNone(college.end_date)
        self.assertIn("1943",army.date_precision)
        self.assertFalse(college.immediate_pre_oss or army.immediate_pre_oss)
        self.assertTrue(all(c.claim_type!="immediate_pre_oss_affiliation" for c in self.at("claims",HAIDEN)))

    def test_jack_risler_military_sequence_remains_qualified(self):
        a,=self.at("affiliations",JACK)
        self.assertTrue(a.immediate_pre_oss)
        self.assertFalse(a.last_civilian_pre_service)
        self.assertIsNone(a.end_date)
        self.assertEqual((a.claim_confidence,a.publication_status),("medium","publish_qualified"))
