"""Verify evidence, chronology, and separate candidate treatment for the 204 Army checkpoint."""

import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1114_page204_army_careers as army


class Page204ArmyCareerTests(unittest.TestCase):
    def setUp(self):
        data, self.decisions = army.build()
        self.bundle = EvidenceBundle.model_validate(data)

    def test_reproducible_first_reviews_and_decisions(self):
        self.assertEqual(self.bundle, EvidenceBundle.model_validate_json(army.OUTPUT.read_text(encoding="utf-8")))
        with army.DECISIONS.open(encoding="utf-8", newline="") as stream:
            records = list(csv.DictReader(stream))
        self.assertEqual(self.decisions, [(r["target_id"], r["decision"], r["rationale"]) for r in records])
        self.assertEqual(17, len({r.person_id for r in self.bundle.research_attempts}))
        self.assertTrue(all(r.attempt_number == 1 for r in self.bundle.research_attempts))
        self.assertEqual({"accepted": 8, "rejected": 1, "probable": 1},
                         {decision: sum(row[1] == decision for row in self.decisions)
                          for decision in ("accepted", "rejected", "probable")})

    def test_occupation_fields_do_not_name_employers_or_transfer(self):
        observations = [a for a in self.bundle.affiliations if a.relationship_type == "unknown"]
        self.assertEqual(8, len(observations))
        self.assertEqual(2, sum(a.publication_status == "published" for a in observations))
        self.assertEqual(6, sum(a.pre_oss_temporal_basis == "temporal_relation_uncertain" and
                                a.publication_status == "publish_qualified" for a in observations))
        self.assertTrue(all(a.organization_key is None and a.organization_name_as_found is None
                            and not a.immediate_pre_oss and not a.last_civilian_pre_service for a in observations))

    def test_herbst_and_herchenroeder_do_not_imply_immediate_transfer(self):
        jobs = [a for a in self.bundle.affiliations if a.employer_name_status == "named"]
        self.assertEqual([army.HERBST], [a.person_id for a in jobs])
        job, = jobs
        self.assertEqual(("1942-05", "published", "documented_prewar"),
                         (job.end_date, job.publication_status, job.pre_oss_temporal_basis))
        reporting, = [a for a in self.bundle.affiliations if a.relationship_type == "professional_affiliation"]
        self.assertEqual(army.HERBST, reporting.person_id)
        self.assertIsNone(reporting.employer_name_status)
        stenography, = [a for a in self.bundle.affiliations if a.person_id == army.DOROTHY]
        self.assertEqual(("government_assignment", "temporal_relation_uncertain", "publish_qualified"),
                         (stenography.relationship_type, stenography.pre_oss_temporal_basis, stenography.publication_status))
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service
                            for a in (job, stenography, reporting)))

    def test_henschels_and_pseudonym_are_not_promoted(self):
        held = {army.HENSCHEL_A, army.HENSCHEL_B, army.RAFFORD}
        self.assertFalse(held & {a.person_id for a in self.bundle.affiliations})
        rafford, = [c for c in self.bundle.claims if c.person_id == army.RAFFORD]
        self.assertEqual("withheld_low_confidence", rafford.publication_status)
        paired = [p for p in self.bundle.person_updates if p.possible_duplicate_group == "p204-walter-henschel-b613"]
        self.assertEqual({"conflicting", "ambiguous"}, {p.identity_status for p in paired})
