import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1124_page214_opening import HOLT, HOMOLA, OUTPUT, build


class Page214OpeningChecks(unittest.TestCase):
    def test_editorial_role_is_earlier_employment_without_invented_dates(self):
        bundle = build()
        EvidenceBundle.model_validate(bundle)
        self.assertEqual(json.loads(OUTPUT.read_text()), bundle)
        role, = bundle["affiliations"]
        self.assertEqual(role["person_id"], HOLT)
        self.assertEqual(role["organization_name_as_found"], "The New York World")
        self.assertEqual(role["relationship_type"], "employment")
        self.assertFalse(role.get("immediate_pre_oss"))
        self.assertFalse(role.get("last_civilian_pre_service"))
        self.assertNotIn("start_date", role)
        self.assertNotIn("end_date", role)

    def test_homola_postwar_match_does_not_supply_prior_work(self):
        bundle = build()
        claim, = [c for c in bundle["claims"] if c["person_id"] == HOMOLA]
        self.assertEqual(claim["claim_type"], "identity")
        self.assertNotIn("affiliation_key", claim)
        self.assertIn("May 13, 1946", claim["temporal_assessment"])
