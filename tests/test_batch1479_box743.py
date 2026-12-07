import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1479_box743_closeout import OUT, P


class Box743ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = OUT.read_text()
        bundle = EvidenceBundle.model_validate(json.loads(cls.text))
        cls.aff = {a.key: a for a in bundle.affiliations}
        cls.claim = {c.key: c for c in bundle.claims}
        cls.attempts = {a.key: a for a in bundle.research_attempts}
        cls.updates = {u.person_id: u for u in bundle.person_updates}
        cls.org = {o.key: o for o in bundle.organizations}

    def test_exact_box_rows_and_ambiguous_padded_card(self):
        self.assertEqual(set(self.attempts), {
            *(P+f"p446-attempt-{i}" for i in (16,17,24,46)),
            *(P+f"p447-attempt-{i}" for i in range(1,23)),
        })
        self.assertEqual(len(self.updates), 26)
        stemnock = self.attempts[P+"p447-attempt-18"].person_id
        self.assertEqual(self.updates[stemnock].identity_status, "ambiguous")
        self.assertNotIn(stemnock, {a.person_id for a in self.aff.values()})
        self.assertNotIn("serial_number", self.text)
        self.assertNotIn("3114 India", self.text)

    def test_certificate_is_training_not_work_and_clipping_names_no_employer(self):
        course = self.aff[P+"p447-2-1"]
        self.assertEqual((course.relationship_type, course.end_date), ("student", "1943-06-21"))
        self.assertFalse(course.last_civilian_pre_service)
        tire = self.aff["bernd-steinitz-johnson-tire-b913"]
        self.assertIsNone(tire.organization_key)
        self.assertIsNone(tire.organization_name_as_found)
        self.assertEqual(tire.employer_name_status, "unnamed")
        self.assertFalse(tire.immediate_pre_oss or tire.last_civilian_pre_service)
        self.assertIn("other inspector", self.claim["other-bernd-steinitz-johnson-tire-b913"].evidence_paraphrase)

    def test_stellar_names_and_uncertain_dates_are_distinct(self):
        ndrc = self.aff["eliot-stellar-ndrc-b913"]
        self.assertEqual(ndrc.relationship_type, "government_assignment")
        self.assertEqual(self.org[ndrc.organization_key].canonical_name, "National Defense Research Committee")
        self.assertEqual(ndrc.organization_name_as_found, "National Defense Research Council (NDRC)")
        self.assertIsNone(ndrc.end_date)
        self.assertFalse(ndrc.last_civilian_pre_service)
        army = self.aff["eliot-stellar-usaaf-b913"]
        self.assertTrue(army.immediate_pre_oss)
        self.assertEqual(army.claim_confidence, "high")
        self.assertIsNone(army.end_date)

    def test_stello_is_qualified_and_reserve_is_not_active_duty(self):
        for i in range(1,5):
            a = self.aff[P+f"p447-12-{i}"]
            self.assertEqual((a.identity_confidence,a.publication_status), ("probable","publish_qualified"))
            self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)
        stelling = self.aff[P+"p447-11-1"]
        self.assertEqual(stelling.role_title,"Enlisted Reserve Corps intake")
        self.assertIn("active duty reporting date unknown", stelling.date_precision)
        self.assertIsNone(self.aff["john-l-stelling-occupation-b913"].end_date)
