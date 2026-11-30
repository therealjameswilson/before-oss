import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1154_page244_opening import KEFALOS, KEEP, OUT, build


class Page244OpeningTests(unittest.TestCase):
    def setUp(self):
        raw = json.loads(OUT.read_text(encoding="utf-8"))
        self.assertEqual(raw,build())
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_keep_earlier_employer_school_and_transition_are_distinct(self):
        keep = [a for a in self.bundle.affiliations if a.person_id==KEEP]
        employers = [a for a in keep if a.relationship_type=="employment"]
        self.assertEqual(["Previews, Inc.","Scudder, Stevens and Clark"],
                         [a.organization_name_as_found for a in employers])
        self.assertTrue(employers[0].last_civilian_pre_service)
        self.assertFalse(employers[1].last_civilian_pre_service)
        self.assertTrue(all(not a.immediate_pre_oss for a in keep))
        self.assertEqual(2,len([a for a in keep if a.relationship_type=="student"]))

    def test_kefalos_code_names_no_employer(self):
        occupation, = (a for a in self.bundle.affiliations if a.person_id==KEFALOS)
        self.assertEqual("Hotel or restaurant manager",occupation.occupation)
        self.assertEqual("high",occupation.claim_confidence)
        self.assertIsNone(occupation.organization_key)
        self.assertTrue(all(a.attempt_number==1 for a in self.bundle.research_attempts))
