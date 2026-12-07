import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1491_box755_closeout import OCCS, OUT, P


class Box755ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text()))
        cls.aff = {x.key:x for x in bundle.affiliations}
        cls.claim = {x.key:x for x in bundle.claims}
        cls.source = {x.key:x for x in bundle.sources}
        cls.attempt = {x.key:x for x in bundle.research_attempts}

    def person(self, pg, row):
        return self.attempt[f"{P}p{pg}-attempt-{row}"].person_id

    def test_review_covers_twenty_separately_linked_rows(self):
        self.assertEqual(len(self.attempt),20)
        self.assertEqual(len({a.person_id for a in self.attempt.values()}),20)
        self.assertNotEqual(self.person(454,8),self.person(454,9))
        self.assertIn("single surname",self.attempt[P+"p454-attempt-15"].research_notes)
        self.assertFalse({self.person(453,27),self.person(454,12),self.person(454,15)} &
                         {a.person_id for a in self.aff.values()})

    def test_an_officer_number_cross_reference_does_not_merge_or_duplicate_work(self):
        confirmed_row = self.claim["identity-andre-joseph-studler-candidate-row8-b927"]
        possible_row = self.claim["identity-andre-joseph-studler-candidate-row9-b927"]
        self.assertEqual((confirmed_row.person_id,confirmed_row.claim_confidence),
                         (self.person(454,8),"high"))
        self.assertEqual((possible_row.person_id,possible_row.publication_status),
                         (self.person(454,9),"publish_qualified"))
        self.assertFalse(any(a.person_id==possible_row.person_id for a in self.aff.values()))
        self.assertTrue(any(self.source[x.source_key].archival_identifier=="HS 9/1425/6; Discovery C9975205"
                            for x in possible_row.sources))

    def test_studler_distilling_not_conflated_with_employer_or_military_service(self):
        prefix=P+"p454-8-"
        army,distillery,cognac,french=(self.aff[prefix+str(n)] for n in range(1,5))
        self.assertEqual(army.start_date,"1942-12-15")
        self.assertEqual(french.relationship_type,"military_assignment")
        self.assertIsNone(french.start_date)
        self.assertEqual(distillery.employer_name_status,"unnamed")
        self.assertIsNone(cognac.organization_key)
        self.assertEqual(cognac.relationship_type,"unknown")
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in (distillery,cognac,army,french)))

    def test_stuehrmann_yearbook_is_student_status(self):
        school = self.aff[P+"p454-10-2"]
        self.assertEqual((school.relationship_type,school.claim_confidence),("student","high"))
        self.assertEqual(school.organization_name_as_found,"Monrovia-Arcadia-Duarte High School")
        self.assertIsNone(school.employer_name_status)
        self.assertTrue(any(self.source[c.source_key].stable_url.endswith("#page=33")
                            for c in self.claim[P+"p454-10-2-claim"].sources))
        for stem in OCCS.values():
            self.assertIsNone(self.aff[f"{stem}-occupation-b927"].end_date)
