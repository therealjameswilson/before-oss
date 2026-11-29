"""Guard page 200 Army dispositions and separation of occupations and employers."""

import csv
import unittest

from oss_research.evidence import EvidenceBundle
from oss_research.analytics import eligible_affiliation, identified_employer_affiliation
from scripts import generate_batch1110_page200_army as army
from scripts import generate_batch1110_page200_directory as directory


class Page200ArmyTests(unittest.TestCase):
    def test_review_artifacts_reproduce_14_distinct_first_attempts(self):
        raw, decisions = army.build()
        bundle = EvidenceBundle.model_validate(raw)
        self.assertEqual(bundle, EvidenceBundle.model_validate_json(army.OUTPUT.read_text(encoding="utf-8")))
        with army.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(decisions, [(r["target_id"], r["decision"], r["rationale"]) for r in csv.DictReader(stream)])
        self.assertEqual(14, len({a.person_id for a in bundle.research_attempts if a.attempt_number == 1}))
        self.assertEqual(16, len({candidate for candidate, _, _ in decisions}))
        for claim in bundle.claims:
            self.assertEqual(len(claim.sources), len({s.source_key for s in claim.sources}))

    def test_holds_never_become_previous_employers(self):
        raw, _ = army.build()
        bundle = EvidenceBundle.model_validate(raw)
        self.assertEqual(6, len(bundle.affiliations))
        self.assertEqual(1, sum(a.relationship_type == "student" for a in bundle.affiliations))
        self.assertEqual(5, sum(a.relationship_type == "unknown" for a in bundle.affiliations))
        self.assertEqual(1, sum(a.pre_oss_temporal_basis == "documented_prewar" for a in bundle.affiliations))
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service and not a.organization_key
                            for a in bundle.affiliations))
        variant_people = [p for p in bundle.person_updates if p.possible_duplicate_group]
        self.assertEqual(2, len(variant_people))
        self.assertEqual(1, len({p.possible_duplicate_group for p in variant_people}))
        self.assertTrue(all(p.research_status == "needs_identity_review" for p in variant_people))
        provisional = {p.person_id for p in bundle.person_updates if p.identity_status == "probable"}
        self.assertTrue(all(c.publication_status == "withheld_low_confidence" for c in bundle.claims
                            if c.person_id in provisional))
        self.assertTrue(provisional.isdisjoint({a.person_id for a in bundle.affiliations}))

    def test_scanned_directory_is_cited_but_job_not_counted_as_pre_oss(self):
        bundle = EvidenceBundle.model_validate(directory.build())
        self.assertEqual(bundle, EvidenceBundle.model_validate_json(directory.OUTPUT.read_text(encoding="utf-8")))
        job, = [a for a in bundle.affiliations if a.employer_name_status == "named"]
        self.assertEqual((job.person_id, job.organization_name_as_found, job.pre_oss_temporal_basis),
                         (directory.ALBERT, "Bunny's Waffle Shop", "temporal_relation_uncertain"))
        self.assertFalse(job.immediate_pre_oss or job.last_civilian_pre_service)
        self.assertEqual("publish_qualified", job.publication_status)
        raw = job.model_dump() | {"temporal_basis": job.pre_oss_temporal_basis}
        self.assertTrue(identified_employer_affiliation(raw))
        self.assertFalse(eligible_affiliation({"identity_status": "high_confidence"}, raw))
        claim, = [c for c in bundle.claims if c.affiliation_key == job.key]
        citation, = [s for s in bundle.sources if s.key == directory.P + "directory"]
        self.assertTrue(any(ref.source_key == citation.key for ref in claim.sources))
        self.assertIn("Printed p. 637", citation.locator)
        self.assertEqual(4, len({a.person_id for a in bundle.research_attempts if a.attempt_number == 1}))
