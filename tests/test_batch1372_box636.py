"""Publication tests for two printed filings, one card and qualified chronology."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1372_box636_closeout import (
    ARMY, CASES, EVERETT, EVERETT_SECOND, HUGH, OUT, REDFORD,
)


class Box636Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids={int(a.key.rsplit("-",1)[1]):a.person_id for a in cls.data.research_attempts}

    def at(self, field, row):
        return [r for r in getattr(self.data,field) if r.person_id==self.ids[row]]

    def test_every_filing_is_checked_but_everett_has_one_observation(self):
        self.assertEqual(set(CASES), {7,8}|set(range(10,35)))
        self.assertEqual(set(self.ids),set(CASES)-{EVERETT_SECOND})
        self.assertEqual(len(set(self.ids.values())),26)
        attempt,=self.at("research_attempts",EVERETT)
        self.assertIn("rows 13–14",attempt.query_text)
        entries=self.at("affiliations",EVERETT)
        self.assertEqual({r.relationship_type for r in entries},{"military_assignment","student"})
        self.assertEqual(len(entries),2)
        self.assertTrue(all(r.organization_name_as_found is None for r in entries if r.relationship_type=="student"))

    def test_exact_card_category_never_invents_a_named_employer(self):
        for row,(date,_,label,_) in ARMY.items():
            if row==EVERETT_SECOND:
                continue
            entries=self.at("affiliations",row)
            army,=[r for r in entries if r.relationship_type=="military_assignment"]
            self.assertEqual(army.start_date,date)
            civilian=[r for r in entries if r.relationship_type!="military_assignment"]
            self.assertEqual(len(civilian),int(label is not None))
            self.assertTrue(all(r.organization_name_as_found is None for r in civilian))
            self.assertFalse(any(r.immediate_pre_oss or r.last_civilian_pre_service for r in entries))

    def test_original_redford_article_does_not_establish_prior_duty(self):
        a,=self.at("affiliations",REDFORD)
        self.assertEqual(a.key,"ralph-redford-coast-artillery-b792")
        self.assertEqual(a.pre_oss_temporal_basis,"temporal_relation_uncertain")
        self.assertIn("1 October 1942",a.date_precision)
        self.assertIsNone(a.start_date)
        self.assertFalse(a.immediate_pre_oss)

    def test_hugh_redmond_has_qualified_affiliations_not_named_employment(self):
        roles={r.organization_name_as_found:r for r in self.at("affiliations",HUGH)}
        self.assertEqual(set(roles),{"U.S. Army","Civilian Conservation Corps"})
        self.assertEqual(roles["Civilian Conservation Corps"].relationship_type,"government_assignment")
        self.assertTrue(all(r.publication_status=="publish_qualified" for r in roles.values()))
        self.assertTrue(all(not r.immediate_pre_oss and not r.last_civilian_pre_service for r in roles.values()))

    def test_reck_identity_retains_oss_evidence_without_unproven_sequence(self):
        c,=[r for r in self.data.claims if r.key=="identity-margot-f-reck-b792"]
        self.assertIn("cartographer",c.claim_text)
        self.assertNotIn("later joined",c.claim_text)
        self.assertIn("No recruitment date",c.temporal_assessment)
