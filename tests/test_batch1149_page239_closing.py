import unittest

from oss_research.evidence import EvidenceBundle
from scripts import (
    generate_batch1149_kalassay_payroll as payroll,
    generate_batch1149_kalnay_opening as opening,
    generate_batch1149_page239_army as army,
    generate_batch1149_page239_closing as closing,
)


class Page239ClosingTests(unittest.TestCase):
    def test_one_review_per_printed_profile(self):
        bundles = [EvidenceBundle.model_validate(doc) for doc in
                   (opening.build(), payroll.build(), army.build()[0], closing.build())]
        attempts = [a for b in bundles for a in b.research_attempts]
        self.assertEqual(len(attempts), 46)
        self.assertEqual(len({a.person_id for a in attempts}), 46)
        self.assertTrue(all(a.attempt_number == 1 and a.next_action for a in attempts))
        self.assertNotIn("no_reliable_result_after_protocol",
                         {p.research_status for b in bundles for p in b.person_updates})

    def test_army_occupations_are_dated_but_not_employers(self):
        doc, decisions = army.build()
        bundle = EvidenceBundle.model_validate(doc)
        self.assertEqual(len(decisions), 21)
        self.assertEqual(sum(d[1] == "accepted" for d in decisions), 15)
        self.assertEqual(len(bundle.affiliations), 15)
        self.assertTrue(all(a.relationship_type in {"unknown", "military_assignment"} for a in bundle.affiliations))
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in bundle.affiliations))
        self.assertEqual(sum(a.pre_oss_temporal_basis == "documented_prewar" for a in bundle.affiliations), 4)

    def test_payroll_records_one_snapshot_not_an_inferred_transfer(self):
        row, = EvidenceBundle.model_validate(payroll.build()).affiliations
        self.assertEqual(row.role_title, "Assistant clerk, Press Intelligence Division")
        self.assertEqual(row.employer_name_status, "named")
        self.assertIn("December 31, 1940", row.date_precision)
        self.assertFalse(row.immediate_pre_oss)
        self.assertIsNone(row.end_date)

    def test_variant_rows_left_separate_and_context_is_not_employment(self):
        bundle = EvidenceBundle.model_validate(closing.build())
        paired = [update for update in bundle.person_updates if update.person_id in
                  {c[2] for c in closing.CASES if c[0] in {15, 20, 21}}]
        self.assertEqual(len(paired), 3)
        self.assertTrue(all(p.identity_status == "ambiguous" and p.manual_review_required for p in paired))
        row, = bundle.affiliations
        self.assertEqual(row.person_id, closing.KALIFF)
        self.assertEqual(row.relationship_type, "military_assignment")
        self.assertFalse(row.immediate_pre_oss)
        identity_claim, = [c for c in bundle.claims if c.person_id == closing.KALOUDES]
        self.assertEqual(identity_claim.claim_type, "identity")
        self.assertIsNone(identity_claim.affiliation_key)


if __name__ == "__main__":
    unittest.main()
