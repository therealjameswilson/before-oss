import unittest

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import _card_context
from scripts.generate_batch1156_reserve_corrections import ORIGINAL, OUT


class ReserveCardTests(unittest.TestCase):
    def test_context_uses_column_eighty_before_reading_shifted_fields(self):
        regular = bytearray(b" " * 89 + b"\r\n")
        shifted = bytearray(regular)
        regular[63:67], regular[69:72] = b"N308", b"056"
        shifted[64:68], shifted[70:73], shifted[79] = b"2324", b"992", ord("3")
        self.assertEqual(("enlistment", "N3", "08", "056"), _card_context(bytes(regular)))
        self.assertEqual(("enlisted_reserve_corps", "23", "24", "992"), _card_context(bytes(shifted)))

    def test_correction_reuses_original_attempt_identity_and_does_not_promote(self):
        before = EvidenceBundle.model_validate_json(ORIGINAL.read_text(encoding="utf-8"))
        after = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        earlier = {a.key: a for a in before.research_attempts}
        self.assertEqual(2, len(after.research_attempts))
        self.assertFalse(after.claims or after.affiliations)
        for attempt in after.research_attempts:
            old = earlier[attempt.key]
            self.assertEqual((old.person_id, old.attempt_number), (attempt.person_id, attempt.attempt_number))
            self.assertIsNone(attempt.research_attempt_id)
            self.assertEqual(_stable_id("research-attempt", old.key), _stable_id("research-attempt", attempt.key))
            self.assertIn("Enlisted Reserve Corps", attempt.research_notes)
        self.assertTrue(all(u.research_status == "needs_identity_review" for u in after.person_updates))
