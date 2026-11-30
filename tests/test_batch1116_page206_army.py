"""Keep Army observations, date-specific code rules, and employers distinct."""

import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1116_page206_army as army


class Page206ArmyReviewTests(unittest.TestCase):
    def setUp(self):
        payload, self.decisions = army.build()
        self.bundle = EvidenceBundle.model_validate(payload)

    def test_reproducible_twenty_first_reviews_and_nineteen_comparisons(self):
        self.assertEqual(EvidenceBundle.model_validate_json(army.OUTPUT.read_text()), self.bundle)
        self.assertEqual(20, len({a.person_id for a in self.bundle.research_attempts if a.attempt_number == 1}))
        with army.DECISIONS.open(encoding="utf-8", newline="") as stream:
            dispositions = list(csv.DictReader(stream))
        self.assertEqual(19, len({r["target_id"] for r in dispositions}))
        self.assertEqual({r[0] for r in self.decisions}, {r["target_id"] for r in dispositions})
        self.assertTrue(all(r["decision"] == "accepted" for r in dispositions))
        self.assertEqual(3, sum(army.HOLD in r["rationale"] for r in dispositions))

    def test_three_early_992_entries_are_held_and_two_later_students_unnamed(self):
        held = {line.split("|")[1] for line in army.ROWS.splitlines() if not line.split("|")[-1]}
        self.assertEqual(3, len(held))
        self.assertFalse(held & {a.person_id for a in self.bundle.affiliations})
        students = [a for a in self.bundle.affiliations if a.relationship_type == "student"]
        self.assertEqual(2, len(students))
        self.assertTrue(all(a.organization_key is None and a.occupation is None and
                            a.pre_oss_temporal_basis == "temporal_relation_uncertain" for a in students))
        occupations = [a for a in self.bundle.affiliations if a.occupation]
        self.assertEqual(14, len(occupations))
        self.assertTrue(all(a.organization_key is None and a.start_date == a.end_date for a in occupations))
        self.assertEqual(4, sum(a.pre_oss_temporal_basis == "documented_prewar" for a in occupations))

    def test_earlier_jobs_have_citations_and_do_not_transfer_between_heusers(self):
        work = [a for a in self.bundle.affiliations if a.relationship_type == "employment"]
        self.assertEqual({(army.HENRY, army.P+"umn"), (army.HENRY, army.P+"fletcher"), (army.HEYL, army.P+"nbc-org")},
                         {(a.person_id, a.organization_key) for a in work})
        harvard, = (a for a in self.bundle.affiliations if a.organization_key == army.P+"harvard-org")
        self.assertEqual("professional_affiliation", harvard.relationship_type)
        self.assertFalse(any(a.last_civilian_pre_service or a.immediate_pre_oss for a in self.bundle.affiliations))
        self.assertTrue(all(any(c.affiliation_key == a.key and any(r.support_type == "supports" for r in c.sources)
                                for c in self.bundle.claims) for a in work))
        pair = {p.person_id for p in self.bundle.person_updates if p.possible_duplicate_group == army.PAIR}
        self.assertEqual({army.HENRY, "700e0c5d-49ba-53ee-aad4-3d15dd54afdf"}, pair)
