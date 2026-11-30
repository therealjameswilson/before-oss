import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1121_page211_closing import HOFF, HOFFMASTER, OUTPUT, build


class Page211ClosingChecks(unittest.TestCase):
    def test_closing_bundle_records_all_24_outcomes(self):
        bundle = build()
        EvidenceBundle.model_validate(bundle)
        self.assertEqual(json.loads(OUTPUT.read_text()), bundle)
        self.assertEqual(len({p["person_id"] for p in bundle["person_updates"]}), 24)
        self.assertEqual(len({p["person_id"] for p in bundle["research_attempts"]}), 24)
        statuses = [p["research_status"] for p in bundle["person_updates"]]
        self.assertEqual(statuses.count("requires_archival_review"), 10)
        self.assertEqual(statuses.count("needs_identity_review"), 13)

    def test_hoffs_job_has_no_company_name_or_unsupported_placement(self):
        bundle = build()
        job, service = [a for a in bundle["affiliations"] if a["person_id"] == HOFF]
        self.assertEqual(job["employer_name_status"], "unnamed")
        self.assertNotIn("organization_key", job)
        self.assertEqual(service["relationship_type"], "military_assignment")
        self.assertEqual(service["start_date"], "1941-04")
        for affiliation in (job, service):
            self.assertFalse(affiliation.get("immediate_pre_oss"))
            self.assertFalse(affiliation.get("last_civilian_pre_service"))

    def test_hoffmaster_is_a_private_name_candidate(self):
        bundle = build()
        claim, = [a for a in bundle["claims"] if a["person_id"] == HOFFMASTER]
        role, = [a for a in bundle["affiliations"] if a["person_id"] == HOFFMASTER]
        self.assertEqual(role["organization_name_as_found"], "Kaufman Advertising Agency")
        self.assertEqual((claim["publication_status"], role["publication_status"]), ("needs_review", "needs_review"))
        self.assertEqual((claim["claim_confidence"], role["identity_confidence"]), ("medium", "probable"))
