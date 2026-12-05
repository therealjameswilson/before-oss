"""Check Box 630's employer, education and Army evidence boundaries."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1366_box630_closeout import (
    ARMY, CASES, EDWIN, EMMY, EUGENE, JOHN, NATHAN, OUT, RAEMER, RAFFA,
)


class Box630Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids={int(a.key.split("-")[2])*100+int(a.key.rsplit("-",1)[1]):a.person_id
                 for a in cls.b.research_attempts}

    def at(self,kind,row):
        return [x for x in getattr(self.b,kind) if x.person_id==self.ids[row]]

    def test_scope_includes_crossbox_identity_and_next_page(self):
        self.assertEqual(set(CASES),set(range(38224,38247))|{38301})
        self.assertEqual(set(self.ids),set(CASES))
        self.assertEqual(len(set(self.ids.values())),24)
        self.assertEqual(len(self.b.person_updates),24)

    def test_emmy_retains_qualified_last_civilian_employer_and_earlier_roles(self):
        roles=self.at("affiliations",EMMY)
        work,=[r for r in roles if r.last_civilian_pre_service]
        earlier,=[r for r in roles if r.relationship_type=="employment" and not r.last_civilian_pre_service]
        study,=[r for r in roles if r.relationship_type=="student"]
        self.assertEqual(work.employer_name_status,"named")
        self.assertEqual(work.organization_name_as_found,"U.S. Committee for care of European Children")
        self.assertEqual((work.claim_confidence,work.publication_status),("medium","publish_qualified"))
        self.assertIsNone(earlier.organization_key)
        self.assertIsNone(study.end_date)
        self.assertFalse(any(r.immediate_pre_oss for r in roles))
        identity,=[c for c in self.at("claims",EMMY) if c.claim_type=="identity"]
        self.assertEqual(identity.claim_confidence,"high")
        self.assertTrue(any(s.source_key.endswith("-emmy-roll") for s in identity.sources))

    def test_raffa_stays_historical_and_later_university_is_not_attributed(self):
        employer,=self.at("affiliations",RAFFA)
        self.assertEqual(employer.key,"aldo-raffa-georgetown-b785")
        self.assertEqual(employer.organization_name_as_found,"Georgetown University")
        self.assertTrue(employer.last_civilian_pre_service)
        self.assertFalse(employer.immediate_pre_oss)
        self.assertEqual(employer.publication_status,"publish_qualified")
        self.assertIsNone(employer.end_date)

    def test_conflicted_army_fields_attach_no_roles(self):
        for row in (JOHN,EDWIN,EUGENE,NATHAN,38228):
            with self.subTest(row=row):
                self.assertFalse(self.at("affiliations",row))
        for row in (EUGENE,NATHAN):
            self.assertEqual(self.at("person_updates",row)[0].research_status,"conflicting_sources")

    def test_army_cards_create_qualified_categories_not_employers(self):
        for row,(day,category,_) in ARMY.items():
            with self.subTest(row=row):
                roles=self.at("affiliations",row)
                army,=[r for r in roles if r.relationship_type=="military_assignment"]
                work,=[r for r in roles if r.relationship_type!="military_assignment"]
                self.assertEqual((army.start_date,army.claim_confidence),(day,"medium"))
                self.assertFalse(any(r.immediate_pre_oss or r.last_civilian_pre_service for r in roles))
                self.assertIn(category,work.role_title)
                self.assertIsNone(work.organization_key)
                if row==RAEMER:
                    self.assertIn("activation unknown",army.role_title)
                    self.assertEqual(work.relationship_type,"student")
