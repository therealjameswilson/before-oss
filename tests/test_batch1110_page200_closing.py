"""Check every printed p. 200 row has a disposition and guard Hearn's chronology."""

import re
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import (
    generate_batch1110_page200_army as army,
    generate_batch1110_page200_closing as closing,
    generate_batch1110_page200_directory as directory,
    generate_batch1110_page200_opening as opening,
)


class Page200ClosingTests(unittest.TestCase):
    def test_reproducible_and_46_first_reviews_preserve_person_entities(self):
        bundles = [EvidenceBundle.model_validate(raw) for raw in (
            opening.build(), army.build()[0], directory.build(), closing.build(),
        )]
        self.assertEqual(bundles[-1], EvidenceBundle.model_validate_json(closing.OUTPUT.read_text(encoding="utf-8")))
        first_attempts = [a for b in bundles for a in b.research_attempts if a.attempt_number == 1]
        self.assertEqual((46, 46), (len(first_attempts), len({a.person_id for a in first_attempts})))
        # All bundles use stable person IDs; confirm that the final segment
        # contains its own 26 distinct printed rows across both boxes.
        last = bundles[-1].research_attempts
        self.assertEqual(26, len(last))
        self.assertEqual({int(line.split("|")[0]) for line in closing.HELD.splitlines()} | {30},
                         {int(re.search(r"Printed p\. 200/(\d+)", a.query_text)[1]) for a in last})

    def test_immediate_marine_assignment_is_not_his_college_or_a_civilian_employer(self):
        bundle = EvidenceBundle.model_validate(closing.build())
        military, school = bundle.affiliations
        self.assertEqual("military_assignment", military.relationship_type)
        self.assertEqual("explicit_immediate", military.pre_oss_temporal_basis)
        self.assertTrue(military.immediate_pre_oss)
        self.assertEqual("student", school.relationship_type)
        self.assertFalse(school.immediate_pre_oss)
        self.assertTrue(all(not a.last_civilian_pre_service and a.employer_name_status is None
                            for a in bundle.affiliations))
        self.assertEqual({a.person_id for a in bundle.affiliations}, {closing.HEARN})
        held = {p.person_id for p in bundle.person_updates if p.person_id != closing.HEARN}
        self.assertTrue(all(c.publication_status == "withheld_low_confidence" for c in bundle.claims
                            if c.person_id in held))
