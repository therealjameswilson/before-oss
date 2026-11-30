import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1158_page248_kibre import OUT, PERSON


class KibreEvidenceTests(unittest.TestCase):
    def test_rome_fellowship_and_freelance_work_are_not_named_employment(self):
        bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        attempt, = bundle.research_attempts
        self.assertEqual(PERSON, attempt.person_id)
        self.assertEqual(1, attempt.attempt_number)
        fellowship, freelance = bundle.affiliations
        self.assertEqual("professional_affiliation", fellowship.relationship_type)
        self.assertEqual("published", fellowship.publication_status)
        self.assertEqual("American Academy in Rome", fellowship.organization_name_as_found)
        self.assertEqual("Italy", bundle.organizations[0].country)
        self.assertEqual("self_employment", freelance.relationship_type)
        self.assertEqual("publish_qualified", freelance.publication_status)
        self.assertIsNone(freelance.organization_key)
        self.assertIsNone(freelance.organization_name_as_found)
        for entry in bundle.affiliations:
            self.assertFalse(entry.immediate_pre_oss or entry.last_civilian_pre_service)
        self.assertIn("not her sister Pearl", bundle.claims[0].identity_match_assessment)
