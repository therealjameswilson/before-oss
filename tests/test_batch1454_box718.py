"""Test Box 718 evidence decisions without exposing protected values."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1454_box718_closeout import (
    CAPT, OUT, ROWS, SLEPICKA, SLESICKI, SLOCKBOWER, SLOCUM, SLOTKIN, roles,
)


class Batch1454Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_all_filings_got_real_review_attempts(self):
        self.assertEqual(len(ROWS),24)
        self.assertEqual(len({v.person_id for v in self.bundle.research_attempts}),24)
        self.assertFalse(roles(CAPT))
        self.assertNotEqual(ROWS[CAPT][0],ROWS[SLOCUM][0])

    def test_slocum_education_civic_and_army_roles_are_not_employment(self):
        affiliations=roles(SLOCUM)
        self.assertEqual({a["kind"] for a in affiliations},{"student","military_assignment","professional_affiliation"})
        self.assertTrue(all(not a["immediate"] and not a["last"] for a in affiliations))
        army=[a for a in affiliations if a["kind"]=="military_assignment"]
        self.assertEqual([a["end"] for a in army],["1918-04-01","1919-06-03"])

    def test_independent_wwi_comparison_does_not_resolve_birth_year(self):
        identity,=(c for c in self.bundle.claims if c.key=="identity-tokutaro-slocum-b884")
        self.assertEqual(identity.claim_confidence,"confirmed")
        conflict,=(c for c in self.bundle.claims if c.key.endswith("slocum-birthyear-conflict"))
        self.assertEqual(conflict.publication_status,"conflicting")

    def test_slockbower_masthead_does_not_verify_railroad_career(self):
        campus,=roles(SLOCKBOWER)
        self.assertEqual((campus["as_found"],campus["kind"]),("The Drew Acorn","professional_affiliation"))
        self.assertEqual(ROWS[SLOCKBOWER][1],"probable")

    def test_partial_names_are_not_employers(self):
        _,school=roles(SLEPICKA)
        _,teaching=roles(SLOTKIN)
        self.assertEqual((school["kind"],teaching["role"]),("student","Secondary-school teachers and principals"))
        self.assertIsNone(teaching["org"])
        self.assertFalse(roles(SLESICKI))
