import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1151_page241_closing import CASES, OUT, P, build


class Page241ClosingTests(unittest.TestCase):
    def test_clerk_is_a_qualified_earlier_job_not_last_employer(self):
        raw = build()
        self.assertEqual(raw, json.loads(OUT.read_text(encoding="utf-8")))
        bundle = EvidenceBundle.model_validate(raw)
        affiliation, = bundle.affiliations
        self.assertEqual(CASES[1][2], affiliation.person_id)
        self.assertEqual(("employment", "American Super Mkt", "Clerk", "named"),
                         (affiliation.relationship_type, affiliation.organization_name_as_found,
                          affiliation.role_title, affiliation.employer_name_status))
        self.assertEqual(("probable", "medium", "publish_qualified"),
                         (affiliation.identity_confidence, affiliation.claim_confidence, affiliation.publication_status))
        self.assertFalse(affiliation.immediate_pre_oss or affiliation.last_civilian_pre_service)
        self.assertIsNone(affiliation.start_date)
        self.assertIsNone(affiliation.end_date)
        claim = next(c for c in bundle.claims if c.affiliation_key == affiliation.key)
        supporting = [s.source_key for s in claim.sources if s.support_type == "supports"]
        self.assertEqual([P + "prov40"], supporting)
        self.assertIn("/page/n402/", next(s.stable_url for s in bundle.sources if s.key == supporting[0]))

    def test_followups_do_not_merge_names_or_turn_wartime_observations_into_jobs(self):
        bundle = EvidenceBundle.model_validate(build())
        self.assertEqual(22, len({a.person_id for a in bundle.research_attempts if a.attempt_number == 2}))
        self.assertFalse(any(u.research_status in {"completed", "no_reliable_result_after_protocol"}
                             or u.name_variants or u.personnel_category for u in bundle.person_updates))
        identities = [c for c in bundle.claims if c.claim_type == "identity"]
        self.assertEqual(2, len(identities))
        self.assertTrue(all(c.affiliation_key is None and c.publication_status == "publish_qualified"
                            and c.claim_confidence == "medium" for c in identities))
        self.assertFalse(any(c.person_id == CASES[3][2] for c in bundle.claims))
