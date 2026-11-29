"""Regression checks for page 194 and the Henningsen cross-reference."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1104_crossborder as cross
from scripts import generate_batch1104_page194_army as army


class Batch1104EvidenceTest(unittest.TestCase):
    def test_generated_bundles_reproduce_the_review(self):
        for module, payload in ((cross, cross.build()), (army, army.build()[0])):
            self.assertEqual(EvidenceBundle.model_validate(payload),
                             EvidenceBundle.model_validate_json(module.OUTPUT.read_text(encoding="utf-8")))

    def test_harrs_offices_are_not_credited_as_named_employment(self):
        bundle = EvidenceBundle.model_validate(cross.build())
        roles = [a for a in bundle.affiliations if a.person_id == cross.HARR]
        self.assertEqual(len(roles), 2)
        self.assertEqual({a.city for a in roles}, {"New York", "Chicago"})
        self.assertTrue(all(a.relationship_type == "professional_affiliation" and not a.immediate_pre_oss for a in roles))
        self.assertEqual(next(c for c in bundle.claims if c.key.endswith("postal-lead")).publication_status,
                         "withheld_low_confidence")

    def test_brazil_assignment_is_not_parent_company_employment(self):
        bundle = EvidenceBundle.model_validate(cross.build())
        earlier, later = [a for a in bundle.affiliations if a.person_id == cross.HENNINGSEN]
        self.assertEqual(earlier.relationship_type, "employment")
        self.assertEqual(earlier.end_date, "1941-11")
        self.assertFalse(earlier.immediate_pre_oss)
        self.assertNotEqual(earlier.organization_key, later.organization_key)
        self.assertEqual(later.publication_status, "publish_qualified")
        self.assertTrue(later.immediate_pre_oss)
        self.assertIsNone(later.employer_name_status)

    def test_army_categories_are_not_employers_or_schools(self):
        payload, decisions = army.build()
        bundle = EvidenceBundle.model_validate(payload)
        self.assertEqual(len(bundle.research_attempts), 13)
        self.assertEqual(len(decisions), 13)
        self.assertEqual(len({cid for cid, _, _ in decisions}), 13)
        self.assertEqual(sum(a.relationship_type == "student" for a in bundle.affiliations), 2)
        self.assertTrue(all(a.organization_key is None and a.employer_name_status is None and not a.immediate_pre_oss
                            for a in bundle.affiliations))
        self.assertTrue(all(a.key not in {army.P + "entry-14", army.P + "entry-44", army.P + "entry-46"}
                            for a in bundle.affiliations))

    def test_only_the_noncrossed_simon_record_carries_its_own_role(self):
        payload, _ = army.build()
        bundle = EvidenceBundle.model_validate(payload)
        simons = {"4d40aeef-3e60-5b82-a878-34660f727675", "dba8b70e-ef25-5f39-bf15-102d6d4d7440"}
        self.assertEqual([a.person_id for a in bundle.affiliations if a.person_id in simons],
                         ["4d40aeef-3e60-5b82-a878-34660f727675"])
        self.assertTrue(all(p.possible_duplicate_group is None for p in bundle.person_updates))
