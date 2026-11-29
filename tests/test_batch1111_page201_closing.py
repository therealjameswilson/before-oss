"""Validate the closing review without attaching a later role to either duplicate."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import (
    generate_batch1111_page201_army as army,
    generate_batch1111_page201_closing as closing,
    generate_batch1111_page201_hector as hector,
    generate_batch1111_page201_opening as opening,
)


class Page201ClosingTests(unittest.TestCase):
    def test_45_people_reviewed_without_conflating_the_46_rows(self):
        bundles = [EvidenceBundle.model_validate(x) for x in (
            opening.build(), army.build()[0], hector.build(), closing.build(),
        )]
        self.assertEqual(bundles[-1], EvidenceBundle.model_validate_json(closing.OUTPUT.read_text(encoding="utf-8")))
        firsts = [a.person_id for b in bundles for a in b.research_attempts if a.attempt_number == 1]
        self.assertEqual((45, 45), (len(firsts), len(set(firsts))))
        self.assertEqual(31, len(bundles[-1].research_attempts))
        self.assertFalse(bundles[-1].affiliations)

    def test_postwar_dispatch_and_request_log_do_not_assign_a_job_or_identity(self):
        bundle = EvidenceBundle.model_validate(closing.build())
        katherine = [c for c in bundle.claims if c.key.endswith(("lead-8", "lead-9"))]
        self.assertEqual(2, len(katherine))
        self.assertTrue(all(c.publication_status == "withheld_low_confidence" and c.claim_type == "identity"
                            for c in katherine))
        erma, = [c for c in bundle.claims if c.person_id == closing.ERMA]
        self.assertEqual(("identity", "medium", "publish_qualified", None),
                         (erma.claim_type, erma.claim_confidence, erma.publication_status, erma.affiliation_key))
        peter, = [c for c in bundle.claims if c.person_id == closing.PETER]
        self.assertEqual("withheld_low_confidence", peter.publication_status)
        self.assertFalse(next(p for p in bundle.person_updates if p.person_id == closing.PETER).name_variants)
