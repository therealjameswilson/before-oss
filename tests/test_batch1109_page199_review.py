"""Verify complete, nonoverlapping page 199 review cohorts and claim boundaries."""

import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1109_page199_army as army
from scripts import generate_batch1109_page199_closing as closing
from scripts import generate_batch1109_page199_opening as opening


class Page199ReviewTests(unittest.TestCase):
    def setUp(self):
        a, self.decisions = army.build()
        self.army = EvidenceBundle.model_validate(a)
        self.closing = EvidenceBundle.model_validate(closing.build())

    def test_generated_outputs_reproduce_and_count_first_reviews(self):
        for doc, path in [(self.army, army.OUTPUT), (self.closing, closing.OUTPUT)]:
            self.assertEqual(doc, EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8")))
        with army.DECISIONS.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(self.decisions, [(r["target_id"], r["decision"], r["rationale"]) for r in csv.DictReader(stream)])
        first = [{opening.HAYCOX}, {a.person_id for a in self.army.research_attempts},
                 {a.person_id for a in self.closing.research_attempts}]
        self.assertEqual([len(cohort) for cohort in first], [1, 15, 28])
        self.assertEqual(len(set.union(*first)), 44)

    def test_army_group_definitions_do_not_create_a_named_employer(self):
        self.assertTrue(all(a.employer_name_status is None and not a.last_civilian_pre_service and not a.immediate_pre_oss
                            for a in self.army.affiliations))
        student, = [a for a in self.army.affiliations if a.relationship_type == "student"]
        self.assertEqual((student.person_id, student.pre_oss_temporal_basis), (army.ROBERT_HAY, "temporal_relation_uncertain"))
        held = {p.person_id for p in self.army.person_updates if p.research_status in {"conflicting_sources", "needs_identity_review"}}
        self.assertEqual(len(held), 2)
        self.assertFalse(held.intersection(a.person_id for a in self.army.affiliations))
        self.assertEqual([d[1] for d in self.decisions].count("rejected"), 1)

    def test_portland_pastor_and_british_assignment_have_no_inferred_transfer(self):
        church, = [a for a in self.army.affiliations if a.person_id == army.HAYASHI]
        soe, = self.closing.affiliations
        self.assertEqual((church.relationship_type, church.city), ("professional_affiliation", "Portland"))
        self.assertEqual((soe.relationship_type, soe.person_id), ("military_assignment", closing.JACK))
        self.assertTrue(all(a.pre_oss_temporal_basis == "documented_prewar" and not a.immediate_pre_oss for a in [church, soe]))
        self.assertTrue(any("Box 322" in (p.next_action or "") for p in self.closing.person_updates))
