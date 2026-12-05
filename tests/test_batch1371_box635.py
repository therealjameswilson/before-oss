"""Verify the reviewed filings, status at recruitment and named employer evidence."""
import unittest

from oss_research.analytics import identified_employer_affiliation
from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1371_box635_closeout import ARMY, CASES, MARGOT, OLIVE, OUT, REBOA, WILLIS


class Box635Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids={100*int(a.key.split("-")[2])+int(a.key.rsplit("-",1)[1]):a.person_id
                 for a in cls.bundle.research_attempts}

    def at(self, field, k):
        return [r for r in getattr(self.bundle,field) if r.person_id==self.ids[k]]

    def test_visual_box_interruption_preserves_separate_people(self):
        self.assertEqual(set(CASES),set(range(38531,38547))|set(range(38601,38607))|{38609})
        self.assertEqual(set(self.ids),set(CASES))
        self.assertEqual(len(set(self.ids.values())),23)
        self.assertNotEqual(self.ids[38546],self.ids[MARGOT])
        self.assertNotEqual(self.ids[38543],self.ids[38544])
        self.assertFalse(self.at("affiliations",38546))
        self.assertFalse(self.at("affiliations",38544))

    def test_reboa_status_and_merchant_employment_are_not_conflated(self):
        roles=self.at("affiliations",REBOA)
        immediate,=[r for r in roles if r.immediate_pre_oss]
        last,=[r for r in roles if r.last_civilian_pre_service]
        self.assertEqual((immediate.relationship_type,immediate.pre_oss_temporal_basis,immediate.claim_confidence),
                         ("unknown","explicit_immediate","confirmed"))
        self.assertIsNone(immediate.organization_name_as_found)
        self.assertFalse(immediate.last_civilian_pre_service)
        self.assertEqual(last.organization_name_as_found,"Italian Merchant Marine")
        self.assertEqual(last.key,"constantino-reboa-italian-merchant-marine-b791")
        self.assertEqual(last.employer_name_status,"unnamed")
        self.assertFalse(identified_employer_affiliation(dict(last.model_dump(),organization_id="maritime-service")))

    def test_hood_is_a_named_employer_but_other_colleges_are_education(self):
        roles=self.at("affiliations",OLIVE)
        job,=[r for r in roles if r.relationship_type=="employment"]
        self.assertEqual((job.key,job.organization_name_as_found,job.claim_confidence),
                         ("olive-reddick-hood-college-b792","Hood College","high"))
        self.assertTrue(identified_employer_affiliation(job.model_dump()))
        self.assertEqual({r.organization_name_as_found for r in roles if r.relationship_type=="student"},
                         {"Columbia University","Ohio Wesleyan University","Radcliffe College"})
        self.assertFalse(any(r.immediate_pre_oss or r.last_civilian_pre_service for r in roles))

    def test_reported_smith_education_and_willis_army_sequence_are_qualified(self):
        for k,relationship in ((MARGOT,"student"),(WILLIS,"military_assignment")):
            r,=self.at("affiliations",k)
            self.assertEqual((r.relationship_type,r.publication_status),(relationship,"publish_qualified"))
            self.assertFalse(r.immediate_pre_oss or r.last_civilian_pre_service)

    def test_enlistment_does_not_create_a_named_school_or_civilian_employer(self):
        for k,(date,_,label,_) in ARMY.items():
            if k==REBOA:
                continue
            roles=self.at("affiliations",k)
            army,=[r for r in roles if r.relationship_type=="military_assignment"]
            self.assertEqual(army.start_date,date)
            civilian=[r for r in roles if r.relationship_type!="military_assignment"]
            self.assertEqual(len(civilian),int(label is not None))
            self.assertTrue(all(r.organization_name_as_found is None for r in civilian))
            self.assertFalse(any(r.immediate_pre_oss or r.last_civilian_pre_service for r in roles))
