from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1159_page249_army import OUT as ARMY, CASES as ARMY_CASES
from scripts.generate_batch1159_page249_closing import OUT as CLOSE, CASES as CLOSE_CASES
from scripts.generate_batch1159_page249_documentary import OUT as DOC, CASES as DOC_CASES


class Page249Tests(unittest.TestCase):
    def setUp(self):
        self.docs, self.army, self.close = (
            EvidenceBundle.model_validate_json(f.read_text(encoding="utf-8")) for f in (DOC,ARMY,CLOSE)
        )

    def test_all_remaining_rows_have_first_attempts_without_unproved_claims(self):
        self.assertEqual(set(range(1,47))-{8,43}, set(DOC_CASES)|set(ARMY_CASES)|set(CLOSE_CASES))
        attempts=self.docs.research_attempts+self.army.research_attempts+self.close.research_attempts
        self.assertEqual(44,len({v.person_id for v in attempts if v.attempt_number==1}))
        self.assertEqual(3,Counter(v.identity_status for v in self.army.person_updates)["conflicting"])
        self.assertEqual({"high":2,"medium":6},Counter(v.claim_confidence for v in self.army.affiliations))
        self.assertFalse(self.close.claims)

    def test_court_transitions_and_educational_status_are_explicit(self):
        affs={a.key.split("-doc-")[1]:a for a in self.docs.affiliations}
        self.assertEqual(14,len(affs))
        self.assertTrue(affs["33-last"].immediate_pre_oss and affs["33-last"].last_civilian_pre_service)
        self.assertEqual("1944-12-30",affs["33-last"].end_date)
        self.assertEqual("Triplett & Barton",affs["33-last"].organization_name_as_found)
        self.assertEqual(("1941","1944"),(affs["33-berg"].start_date,affs["33-berg"].end_date))
        self.assertFalse(any("Lockheed" in org.canonical_name for org in self.docs.organizations))
        self.assertEqual("student",affs["2-college"].relationship_type)
        self.assertTrue(affs["2-signal"].immediate_pre_oss)
        self.assertFalse(affs["5-practice"].immediate_pre_oss or affs["5-practice"].last_civilian_pre_service)
        self.assertEqual("temporal_relation_uncertain",affs["5-practice"].pre_oss_temporal_basis)
