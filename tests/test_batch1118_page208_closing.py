"""Page 208's replay, confidence, and chronology boundaries."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1118_page208_army_careers as army
from scripts import generate_batch1118_page208_closing as closing
from scripts import generate_batch1118_page208_focused as focused
from scripts import generate_batch1118_page208_watts_hill as opening


class Page208ClosingTests(unittest.TestCase):
    def test_new_first_reviews_cover_distinct_filings(self):
        batches = (
            (opening.OUTPUT, opening.build()),
            (army.OUTPUT, army.build()[0]),
            (focused.OUTPUT, focused.build()),
            (closing.OUTPUT, closing.build()),
        )
        reviews = []
        for path, data in batches:
            bundle = EvidenceBundle.model_validate(data)
            self.assertEqual(EvidenceBundle.model_validate_json(path.read_text()), bundle)
            reviews.extend(bundle.research_attempts)
        self.assertEqual(45, len(reviews))  # the 46th, Roger Hilsman, was already reviewed
        self.assertEqual(45, len({r.person_id for r in reviews}))
        self.assertTrue(all(r.attempt_number == 1 and r.completed_at for r in reviews))

    def test_ambiguous_candidates_and_postwar_entry_do_not_inherit_careers(self):
        data, decisions = army.build()
        bundle = EvidenceBundle.model_validate(data)
        self.assertEqual(7, sum(state == "accepted" for _, state, _ in decisions))
        self.assertEqual(1, sum(state == "plausible" for _, state, _ in decisions))
        self.assertEqual({army.MARTIN,army.MARTTIN}, {
            p.person_id for p in bundle.person_updates if p.possible_duplicate_group == army.DUP
        })
        for a in bundle.affiliations:
            if a.person_id == army.MARTIN:
                self.assertEqual(("probable", "medium", "publish_qualified"),
                                 (a.identity_confidence,a.claim_confidence,a.publication_status))
            if a.person_id == army.KALO:
                self.assertEqual("temporal_relation_uncertain",a.pre_oss_temporal_basis)
            self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)
        self.assertFalse({
            army.MARTTIN, "6cf13899-d05d-516b-a251-bb913c95275a", "8347742f-669f-574f-95f8-c748ffbf8cf9"
        } & {a.person_id for a in bundle.affiliations})
        self.assertFalse(EvidenceBundle.model_validate(closing.build()).affiliations)

    def test_hearst_employment_and_other_relationships_are_not_interchangeable(self):
        b = EvidenceBundle.model_validate(focused.build())
        roles = {a.key.removeprefix(focused.P):a for a in b.affiliations}
        self.assertEqual("employment",roles["hilscher-hearst"].relationship_type)
        self.assertEqual("professional_affiliation",roles["hilscher-shipyard"].relationship_type)
        self.assertEqual("volunteer",roles["hill-afs"].relationship_type)
        self.assertEqual("unknown",roles["hill-law"].relationship_type)
        self.assertEqual("temporal_relation_uncertain",roles["hilscher-shipyard"].pre_oss_temporal_basis)
        self.assertTrue(all(not (a.immediate_pre_oss or a.last_civilian_pre_service) for a in roles.values()))
