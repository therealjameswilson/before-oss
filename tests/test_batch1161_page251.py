import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1161_page251_army import OUT as ARMY, ROLES
from scripts.generate_batch1161_page251_closeout import CASES as CLOSEOUT, OUT as CLOSE
from scripts.generate_batch1161_page251_documentary import CASES as DOC_CASES, KISS, OUT as DOC
from scripts.generate_batch1161_page251_kishinami import ID as KISHINAMI


class Page251Tests(unittest.TestCase):
    def test_review_cohort_and_rejected_leads(self):
        self.assertEqual(set(range(1,47))-{18}, ROLES.keys()|DOC_CASES.keys()|CLOSEOUT.keys())
        army, docs, close = [EvidenceBundle.model_validate_json(p.read_text(encoding="utf-8"))
                             for p in (ARMY,DOC,CLOSE)]
        self.assertEqual(45,len({a.person_id for b in (army,docs,close) for a in b.research_attempts}))
        self.assertEqual(25,len(close.research_attempts))
        self.assertFalse(close.claims)
        self.assertEqual({KISS},{a.person_id for a in docs.affiliations})
        self.assertEqual({"high":2,"medium":3},Counter(a.claim_confidence for a in docs.affiliations))
        self.assertEqual(1,sum(a.relationship_type=="student" for a in docs.affiliations))
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in docs.affiliations))

    def test_army_categories_and_kishinami_chronology(self):
        bundle = EvidenceBundle.model_validate_json(ARMY.read_text(encoding="utf-8"))
        self.assertEqual({"high":4,"medium":12},Counter(a.claim_confidence for a in bundle.affiliations))
        self.assertEqual(4,sum(a.relationship_type=="student" for a in bundle.affiliations))
        self.assertFalse(any(a.organization_name_as_found or a.immediate_pre_oss for a in bundle.affiliations))
        kish, = (a for a in bundle.affiliations if a.person_id==KISHINAMI)
        self.assertEqual("General office clerk",kish.role_title)
        self.assertEqual("confirmed",kish.identity_confidence)
        self.assertIn("predates his documented pending OSS recruitment",kish.research_notes)
        update, = (u for u in bundle.person_updates if u.person_id==KISHINAMI)
        self.assertEqual("requires_archival_review",update.research_status)
