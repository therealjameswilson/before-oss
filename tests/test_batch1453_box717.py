"""Test Box 717 evidence decisions without exposing the private comparison fields."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1453_box717_closeout import (
    CARDS, FRANK, OUT, ROWS, SKOOG, SKOURAS, SLADEK, roles,
)


class Batch1453Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def affiliation(self,key):
        item,=(a for a in self.bundle.affiliations if a.key==key)
        return item

    def test_review_preserves_the_full_box(self):
        self.assertEqual(len(ROWS),17)
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),17)
        self.assertEqual(len(CARDS),7)

    def test_warner_role_and_chain_ownership_are_distinct(self):
        warner,=roles(SKOURAS)
        self.assertEqual((warner["kind"],warner["end"],warner["field"]),("employment","1931","named"))
        chain=self.affiliation("skouras-theatre-chain-b882")
        self.assertEqual(chain.relationship_type,"self_employment")
        self.assertIsNone(chain.end_date)
        self.assertFalse(chain.last_civilian_pre_service)

    def test_replacement_depot_intervened_after_541st(self):
        _,school,depot=roles(FRANK)
        self.assertIsNone(school["org"])
        self.assertTrue(depot["immediate"])
        self.assertIn("replacement depot",depot["as_found"])
        self.assertFalse(self.affiliation("skokoski-541st-b882").immediate_pre_oss)

    def test_academic_timeline_does_not_raise_oss_identity_confidence(self):
        study,fellowship,visit=roles(SKOOG)
        self.assertEqual(ROWS[SKOOG][1],"probable")
        self.assertEqual([a["kind"] for a in (study,fellowship,visit)],
                         ["student","professional_affiliation","professional_affiliation"])
        self.assertFalse(self.affiliation("skoog-johns-hopkins-b882").last_civilian_pre_service)

    def test_library_of_congress_is_earlier_not_immediate(self):
        loc=self.affiliation("sladek-library-of-congress-b883")
        self.assertEqual(loc.relationship_type,"employment")
        self.assertFalse(loc.immediate_pre_oss)
        self.assertFalse(loc.last_civilian_pre_service)
        self.assertTrue(all(a["kind"]=="student" for a in roles(SLADEK)))

    def test_postwar_war_crimes_role_is_not_an_earlier_claim(self):
        self.assertEqual(ROWS[21][1],"probable")
        self.assertFalse(roles(21))
        self.assertFalse(roles(26))
