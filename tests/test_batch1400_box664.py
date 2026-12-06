"""Guard distinct employers, predecessor assignments and unbridged Army leads."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1400_box664_closeout import (
    ALVIN, CARDS, DAVID, HERBERT, MISMATCHES, MORTON, OUT, ROWS,
)


class Box664Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids = {int(a.key.rsplit("-", 1)[1]): a.person_id for a in cls.data.research_attempts}

    def at(self, field, row):
        return [i for i in getattr(self.data, field) if i.person_id == self.ids[row]]

    def test_all_printed_rows_receive_distinct_attempts(self):
        self.assertEqual(set(self.ids), set(ROWS))
        self.assertEqual(len(set(self.ids.values())), 29)
        for row in MISMATCHES:
            self.assertEqual(self.at("affiliations", row), [])
            self.assertEqual(self.at("claims", row)[0].publication_status, "conflicting")

    def test_coded_categories_do_not_name_employers(self):
        for row in CARDS:
            army, category, *_ = self.at("affiliations", row)
            self.assertFalse(army.immediate_pre_oss)
            self.assertIsNone(category.organization_key)
            self.assertIsNone(category.employer_name_status)
            self.assertFalse(category.last_civilian_pre_service)

    def test_alvin_rowe_postings_and_herbert_roye_guard_are_not_oss_transfer_claims(self):
        gov = [i for i in self.at("affiliations", ALVIN) if i.relationship_type == "government_assignment"]
        self.assertEqual([i.city for i in gov], ["Bluefields", "Bogotá", "Kobe", "Yokohama", "Tokyo", "Taihoku",
                                               "Shanghai", "Manila", "Foochow (Fuzhou)", "Shanghai", "Managua"])
        self.assertTrue(all(not i.immediate_pre_oss and not i.last_civilian_pre_service for i in gov))
        last, = [i for i in self.at("affiliations", ALVIN) if i.last_civilian_pre_service]
        self.assertEqual((last.relationship_type, last.end_date), ("employment", "1942-08-11"))
        unnamed, = [i for i in self.at("affiliations", ALVIN) if i.employer_name_status == "unnamed"]
        self.assertIsNone(unnamed.organization_key)
        guard, = self.at("affiliations", HERBERT)
        self.assertEqual((guard.city, guard.relationship_type), ("Richmond", "military_assignment"))
        self.assertEqual(self.at("person_updates", HERBERT)[0].identity_status, "confirmed")

    def test_predecessor_assignments_do_not_conflate_princeton_or_federal_writers_project(self):
        affiliations = self.at("affiliations", DAVID)
        self.assertEqual(sum(i.relationship_type == "student" for i in affiliations), 5)
        last, = [i for i in affiliations if i.last_civilian_pre_service]
        coi, = [i for i in affiliations if i.immediate_pre_oss]
        self.assertEqual((last.end_date, last.pre_oss_temporal_basis), ("1943", "documented_prewar"))
        self.assertEqual((coi.claim_confidence, coi.pre_oss_temporal_basis), ("medium", "probable_immediate"))
        branch, fwp = self.at("affiliations", MORTON)
        self.assertEqual((branch.start_date, branch.pre_oss_temporal_basis), ("1942-04", "strongly_date_bounded"))
        self.assertTrue(branch.immediate_pre_oss)
        self.assertFalse(fwp.immediate_pre_oss)
        self.assertIsNone(fwp.start_date)
