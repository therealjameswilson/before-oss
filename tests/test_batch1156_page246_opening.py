import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1156_page246_kemenyffy import OUT, PERSON


class Page246OpeningTests(unittest.TestCase):
    def test_focusfilm_credit_is_cited_project_affiliation_only(self):
        bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        claim, = bundle.claims
        credit, = bundle.affiliations
        self.assertEqual(PERSON, credit.person_id)
        self.assertEqual(("professional_affiliation", "Cinematographer", "1936", "high"),
                         (credit.relationship_type, credit.role_title, credit.start_date, claim.claim_confidence))
        self.assertIsNone(credit.employer_name_status)
        self.assertFalse(credit.immediate_pre_oss or credit.last_civilian_pre_service)
        self.assertTrue(any(ref.source_key.endswith("-journal") and ref.support_type == "supports"
                            for ref in claim.sources))
        self.assertTrue(any(ref.source_key.endswith("-lajta") and ref.support_type == "supports"
                            for ref in claim.sources))
