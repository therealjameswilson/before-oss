"""Release boundaries for the page 209 review."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1119_page209_army_careers as army
from scripts import generate_batch1119_page209_closing as closing
from scripts import generate_batch1119_page209_focused as focused
from scripts import generate_batch1119_page209_hiss as opening


class Page209ClosingTests(unittest.TestCase):
    def test_replay_has_45_distinct_new_first_reviews(self):
        cases=[(opening.OUTPUT,opening.build()),(army.OUTPUT,army.build()[0]),
               (focused.OUTPUT,focused.build()),(closing.OUTPUT,closing.build())]
        attempts=[]
        for path,data in cases:
            batch=EvidenceBundle.model_validate(data)
            self.assertEqual(EvidenceBundle.model_validate_json(path.read_text()),batch)
            attempts.extend(batch.research_attempts)
        self.assertEqual(45,len(attempts))  # Charles Hitch was reviewed in a previous release
        self.assertEqual(45,len({a.person_id for a in attempts}))
        self.assertTrue(all(a.attempt_number==1 and a.completed_at for a in attempts))

    def test_dated_name_boundaries(self):
        data,decisions=army.build()
        b=EvidenceBundle.model_validate(data)
        self.assertEqual(5,sum(s=="accepted" for _,s,_ in decisions))
        self.assertEqual(3,sum(s=="plausible" for _,s,_ in decisions))
        self.assertEqual(1,sum(s=="conflicting" for _,s,_ in decisions))
        held={army.HIPP,army.ERWIN,army.ERWIN_ALT,"6ab23616-b60b-51df-b91e-06311dc01162"}
        self.assertFalse(held & {a.person_id for a in b.affiliations})
        hirakawa,= [a for a in b.affiliations if a.person_id==army.HIRAKAWA]
        self.assertEqual(("military_assignment",True,False),(hirakawa.relationship_type,
                         hirakawa.immediate_pre_oss,hirakawa.last_civilian_pre_service))
        grandval,= [a for a in b.affiliations if a.person_id==army.GRANDVAL and a.relationship_type=="employment"]
        self.assertIsNone(grandval.organization_key)
        self.assertEqual("unnamed",grandval.employer_name_status)
        self.assertFalse(EvidenceBundle.model_validate(closing.build()).affiliations)

    def test_documented_firm_is_not_an_immediate_transfer_and_other_units_are_qualified(self):
        b=EvidenceBundle.model_validate(focused.build())
        hinks=[a for a in b.affiliations if a.person_id==focused.HINKS]
        firm,= [a for a in hinks if a.relationship_type=="employment"]
        navy,= [a for a in hinks if a.relationship_type=="military_assignment"]
        self.assertTrue(firm.last_civilian_pre_service)
        self.assertFalse(firm.immediate_pre_oss or navy.immediate_pre_oss)
        self.assertEqual("temporal_relation_uncertain",navy.pre_oss_temporal_basis)
        h,= [a for a in b.affiliations if a.person_id==focused.HJELTNESS]
        self.assertEqual("publish_qualified",h.publication_status)
        self.assertFalse(h.immediate_pre_oss)
