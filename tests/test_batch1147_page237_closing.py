import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1147_joyce_diplomatic import OUT as JOYCE, build as joyce
from scripts.generate_batch1147_lorents_jorgensen import OUT as JORGENSEN, build as jorgensen
from scripts.generate_batch1147_page237_closing import OUT as CLOSING, build as closing


class Page237ClosingTests(unittest.TestCase):
    def validate_saved(self, builder, path):
        data = builder()
        self.assertEqual(data, json.loads(path.read_text(encoding="utf-8")))
        return EvidenceBundle.model_validate(data)

    def test_joyce_diplomatic_path_without_city_assumption(self):
        saved = self.validate_saved(joyce, JOYCE)
        immediate, = [a for a in saved.affiliations if a.immediate_pre_oss]
        self.assertEqual(immediate.end_date, "1943-11")
        self.assertIsNone(immediate.city)
        self.assertEqual(immediate.pre_oss_temporal_basis, "explicit_immediate")
        self.assertTrue(all(a.relationship_type == "government_assignment" for a in saved.affiliations))
        havana, = [a for a in saved.affiliations if a.city == "Havana"]
        self.assertIsNone(havana.end_date)
        office, = [a for a in saved.affiliations if a.city == "Washington"]
        self.assertNotEqual(immediate.organization_key, office.organization_key)
        self.assertTrue(all(not a.last_civilian_pre_service for a in saved.affiliations))

    def test_jorgensen_school_and_army_are_not_employers(self):
        saved = self.validate_saved(jorgensen, JORGENSEN)
        self.assertEqual([a.relationship_type for a in saved.affiliations], ["student", "student", "military_assignment"])
        self.assertIsNone(saved.affiliations[1].organization_key)
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in saved.affiliations))
        self.assertEqual(saved.affiliations[2].publication_status, "publish_qualified")
        self.assertIsNone(saved.affiliations[2].start_date)

    def test_held_cases_keep_case_specific_next_steps(self):
        bundles = [self.validate_saved(b, p) for b,p in ((joyce,JOYCE),(jorgensen,JORGENSEN),(closing,CLOSING))]
        self.assertEqual(len({a.person_id for b in bundles for a in b.research_attempts}), 27)
        held = bundles[-1]
        self.assertEqual(len(held.research_attempts), 25)
        self.assertFalse(held.affiliations or held.claims)
        self.assertTrue(all(p.research_status in {"needs_identity_review", "requires_archival_review"} for p in held.person_updates))
        self.assertEqual(len({a.next_action for a in held.research_attempts}), 25)
        typo, = [a for a in held.research_attempts if "Ricahrd" in a.query_text]
        self.assertIn("search alias", typo.query_text)
        self.assertIn("Ricahrd", typo.research_notes)
