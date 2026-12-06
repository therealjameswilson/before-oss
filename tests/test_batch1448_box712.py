"""Box 712 preserves two Army entry dates without inventing a civilian employer."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1448_box712_closeout import (
    CARDS, CLARENCE, EXACT_MISSES, JAMES, OUT, PADDED, ROWS, SEMEON, WITHHELD, roles,
)


class Batch1448Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_entire_box_has_saved_attempts(self):
        self.assertEqual(set(ROWS),set(range(10,38)))
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),28)
        self.assertEqual(len(CARDS),10)
        self.assertTrue(all(not roles(r) for r in EXACT_MISSES | WITHHELD.keys() | (PADDED-{JAMES})))

    def test_code_manual_distinguishes_textiles_and_metal_stamping_from_employers(self):
        _, stamping = roles(21)
        _, textiles = roles(CLARENCE)
        self.assertIn("Stamping",stamping["role"])
        self.assertEqual(stamping["support"],("army","code304"))
        self.assertIn("Textile manufacturing",textiles["role"])
        self.assertIsNone(textiles["org"])
        self.assertFalse(any(a.last_civilian_pre_service for a in self.bundle.affiliations))

    def test_unknown_civilian_code_has_no_published_occupation(self):
        entry, = roles(19)
        self.assertEqual(entry["start"],"1941-01-16")
        self.assertEqual(entry["basis"],"documented_prewar")
        self.assertEqual(entry["kind"],"military_assignment")

    def test_interment_register_never_supplies_immediate_predecessor(self):
        record, = roles(JAMES)
        self.assertFalse(record["immediate"])
        self.assertIsNone(record["start"])
        self.assertEqual(record["basis"],"temporal_relation_uncertain")

    def test_published_simollari_claim_keeps_entry_dates_and_assignment_separate(self):
        immediate, = (a for a in self.bundle.affiliations if a.immediate_pre_oss)
        self.assertEqual(immediate.end_date,"1943-08-27")
        self.assertIsNone(immediate.start_date)
        self.assertEqual(immediate.claim_confidence,"confirmed")
        civilian, = roles(SEMEON)
        self.assertEqual(civilian["role"],"Cooks, except private family")
        self.assertIsNone(civilian["org"])
        dates, = (c for c in self.bundle.claims if c.key.endswith("simollari-entry-dates"))
        self.assertEqual(dates.publication_status,"conflicting")
        self.assertIn("May 25, 1943",dates.evidence_paraphrase)
        self.assertIn("June 12, 1943",dates.evidence_paraphrase)
        self.assertEqual({s.source_key.rsplit("-",1)[1] for s in dates.sources},{"army","board"})

    def test_conflicting_card_and_rejected_namesake_remain_explicit(self):
        simms, = (c for c in self.bundle.claims if c.key=="identity-clarence-e-simms-b877")
        self.assertIn("Booster Produce Company",simms.match_notes)
        self.assertIn("neither",simms.match_notes)
        silvestri, = (c for c in self.bundle.claims if c.key=="identity-conflict-mario-silvestri-b876")
        self.assertEqual(silvestri.publication_status,"conflicting")
        self.assertIn("contradicts",{s.support_type for s in silvestri.sources})
