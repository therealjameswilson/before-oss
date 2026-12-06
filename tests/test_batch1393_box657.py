"""Verify the Box 657 source boundaries, employment proof, and exclusions."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1393_box657_closeout import (
    CARDS, CHARLENE, DATE, FEDENCIO, OUT, P, RELLER, ROHE, ROLKA, ROLL, ROLOFF,
    ROLLOW, ROMANOSKI, ROMEO, ROMNEY, ROMUALDI, THOMAS,
)


class Box657Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids={tuple(map(int,a.key.rsplit("-",2)[1:])):a.person_id for a in cls.bundle.research_attempts}

    def rows(self, field, key):
        return [x for x in getattr(self.bundle,field) if x.person_id==self.ids[key]]

    def test_box_scope_and_displaced_grade_never_become_an_initial(self):
        self.assertEqual(set(self.ids), {RELLER,(398,27)}|{(398,n) for n in range(29,47)}|
                         {(399,n) for n in range(1,12)})
        self.assertEqual(len(set(self.ids.values())),31)
        update,=self.rows("person_updates",CHARLENE)
        self.assertIn("middle-initial column",update.identity_evidence)
        self.assertFalse(self.rows("affiliations",CHARLENE))

    def test_wmal_is_last_documented_civilian_employer_and_fort_is_not_immediate(self):
        job,posting=self.rows("affiliations",ROMNEY)
        self.assertEqual((job.organization_name_as_found,job.role_title),("WMAL, Washington","News editor"))
        self.assertEqual(job.employer_name_status,"named")
        self.assertTrue(job.last_civilian_pre_service)
        self.assertFalse(job.immediate_pre_oss)
        self.assertEqual(posting.relationship_type,"military_assignment")
        self.assertFalse(posting.immediate_pre_oss or posting.last_civilian_pre_service)
        self.assertIsNone(job.start_date)
        self.assertFalse(any("not name his" in c.claim_text for c in self.rows("claims",ROMNEY)))

    def test_postwar_records_and_conflicting_card_matches_never_generate_roles(self):
        for key in (ROHE,THOMAS,FEDENCIO,RELLER,ROMEO,ROLLOW,ROMANOSKI):
            with self.subTest(key=key):
                self.assertFalse(self.rows("affiliations",key))
        for key in (RELLER,ROMEO,ROLLOW,ROMANOSKI):
            lead,=self.rows("claims",key)
            self.assertEqual((lead.claim_type,lead.publication_status),("identity","withheld_low_confidence"))

    def test_coded_work_and_student_categories_name_no_organization(self):
        for key in set(CARDS)-{ROMNEY}:
            for role in self.rows("affiliations",key):
                self.assertFalse(role.last_civilian_pre_service or role.immediate_pre_oss)
                self.assertIsNone(role.employer_name_status)
                if role.relationship_type!="military_assignment":
                    self.assertIsNone(role.organization_key)
        for key in (ROLL,ROLOFF):
            student,=[r for r in self.rows("affiliations",key) if r.relationship_type=="student"]
            self.assertIsNone(student.organization_name_as_found)
        self.assertEqual(self.rows("affiliations",ROLKA)[1].claim_confidence,"high")

    def test_current_cornell_guide_corroborates_four_older_claims_without_merging_categories(self):
        claims=self.rows("claims",ROMUALDI)
        self.assertEqual(len(claims),4)
        self.assertTrue(all({P+"cornell","cornell-romualdi-b818"} <= {s.source_key for s in c.sources} for c in claims))
        self.assertEqual(set(c.claim_type for c in claims),{
            "other_pre_oss_affiliation","last_civilian_pre_service","immediate_pre_oss_affiliation"})

    def test_review_dates_instead_of_the_template_date(self):
        current=[s for s in self.bundle.sources if s.key.startswith((P,"b1392-box656-"))]
        self.assertEqual(len(current),38)
        self.assertTrue(all(s.access_date==DATE for s in current))
        self.assertTrue(all(s.access_date=="2026-10-15" for s in self.bundle.sources if s.key.endswith("-b818")))
