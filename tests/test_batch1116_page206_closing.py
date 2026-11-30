"""Page 206 dispositions establish chronology only where the source does."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1116_page206_army as army
from scripts import generate_batch1116_page206_closing as closing
from scripts import generate_batch1116_page206_opening as opening


class Page206ClosingTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(closing.build())

    def test_replay_preserves_all_forty_six_first_reviews(self):
        self.assertEqual(EvidenceBundle.model_validate_json(closing.OUTPUT.read_text()), self.bundle)
        all_attempts = [*opening.build()["research_attempts"], *army.build()[0]["research_attempts"],
                        *(x.model_dump() for x in self.bundle.research_attempts)]
        self.assertEqual(46, len(all_attempts))
        self.assertEqual(46, len({x["person_id"] for x in all_attempts}))
        self.assertTrue(all(x["attempt_number"] == 1 and x["completed_at"] for x in all_attempts))

    def test_only_two_independently_linked_army_observations(self):
        self.assertEqual({closing.HIATT, closing.HICKERSON}, {a.person_id for a in self.bundle.affiliations})
        by_person = {a.person_id: a for a in self.bundle.affiliations}
        self.assertEqual("documented_prewar", by_person[closing.HIATT].pre_oss_temporal_basis)
        self.assertEqual("temporal_relation_uncertain", by_person[closing.HICKERSON].pre_oss_temporal_basis)
        self.assertTrue(all(a.relationship_type == "military_assignment" and
                            not a.immediate_pre_oss and not a.last_civilian_pre_service and a.occupation is None
                            for a in self.bundle.affiliations))
        self.assertEqual([closing.HICKERSON], [p.person_id for p in self.bundle.person_updates if p.commissioned_officer])

    def test_possible_namesakes_stay_out_of_public_affiliations(self):
        for pid in ("20", "8", "43"):
            source, = (a for a in self.bundle.research_attempts if a.key.endswith("attempt-"+pid))
            self.assertTrue(source.rejection_reasons)
            self.assertTrue(source.next_action.startswith("Review Box "))
            self.assertNotIn(source.person_id, {c.person_id for c in self.bundle.claims})
