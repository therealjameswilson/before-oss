"""Verify predecessor, schooling, and name/date discrepancy handling in Box 575."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1311_box575_recheck import (
    CASES, COI_AFFILIATION, COI_CLAIM, DONALD, EDWARD, FELIX, OLD, OPSATA,
    OUT, RUTH, SIEGFRIED, SUSAN,
)


class Box575ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {int(a.key.rsplit("-",1)[-1]):a for a in cls.bundle.research_attempts}
        cls.people = {p.person_id:p for p in cls.bundle.person_updates}

    def roles(self, row):
        return [a for a in self.bundle.affiliations if a.person_id == self.attempts[row].person_id]

    def test_all_box_rows_and_negative_subset(self):
        self.assertEqual(set(range(7,29)), self.attempts.keys())
        self.assertEqual(22, len(self.people))
        self.assertEqual(10, sum(v[2] == OLD for v in CASES.values()))
        self.assertIn("aka Gjer", self.attempts[SUSAN].rejection_reasons)
        self.assertFalse(self.roles(RUTH))

    def test_siegfried_civilian_workplaces_and_likely_station_are_separate(self):
        examiner,hospital,command,hood = self.roles(SIEGFRIED)
        self.assertNotEqual(examiner.organization_key, hospital.organization_key)
        self.assertEqual(["Office of the Chief Medical Examiner","Bellevue Hospital"],
                         [examiner.organization_name_as_found, hospital.organization_name_as_found])
        for employer in (examiner,hospital):
            self.assertEqual(("employment","named","high"),
                             (employer.relationship_type,employer.employer_name_status,employer.claim_confidence))
            self.assertFalse(employer.immediate_pre_oss or employer.last_civilian_pre_service)
        self.assertEqual("Second Service Command",command.organization_name_as_found)
        self.assertEqual(("Camp Hood","military_assignment","medium","probable_immediate"),
                         (hood.organization_name_as_found,hood.relationship_type,hood.claim_confidence,hood.pre_oss_temporal_basis))
        self.assertTrue(hood.immediate_pre_oss)

    def test_felix_chronology_does_not_convert_school_or_infer_preceding_unit(self):
        belgium,princeton,army = self.roles(FELIX)
        self.assertEqual(("Belgian Army","1938-06"),(belgium.organization_name_as_found,belgium.start_date))
        self.assertEqual(("Princeton University","student","1942-06"),
                         (princeton.organization_name_as_found,princeton.relationship_type,princeton.end_date))
        self.assertEqual("1942",army.start_date)
        self.assertTrue(all(a.identity_confidence=="high_confidence" and not a.immediate_pre_oss
                            and a.relationship_type!="employment" for a in (belgium,princeton,army)))
        self.assertIn("ST. L", self.attempts[FELIX].next_action)
        self.assertIn("malformed surname",army.research_notes)

    def test_opsata_updates_original_keys_and_does_not_assign_an_nya_job(self):
        coi,nya = self.roles(OPSATA)
        prior_path=OUT.parent/"evidence-page351-oney-orbach-review_batch-721_2026-10-04.json"
        prior=EvidenceBundle.model_validate_json(prior_path.read_text(encoding="utf-8"))
        old, = [a for a in prior.affiliations if a.key==COI_AFFILIATION]
        self.assertEqual((old.person_id,"1941-12-05"),(coi.person_id,old.start_date))
        self.assertEqual((COI_AFFILIATION,"1941-08","1942-06-13"),(coi.key,coi.start_date,coi.end_date))
        self.assertIn("exact start unknown",coi.date_precision)
        claim, = [c for c in self.bundle.claims if c.affiliation_key==coi.key]
        self.assertEqual(COI_CLAIM,claim.key)
        self.assertEqual(("professional_affiliation","medium","temporal_relation_uncertain"),
                         (nya.relationship_type,nya.claim_confidence,nya.pre_oss_temporal_basis))
        self.assertFalse(nya.immediate_pre_oss or nya.last_civilian_pre_service)

    def test_malformed_and_postwar_entries_do_not_become_dated_assignments(self):
        self.assertFalse(self.roles(DONALD))
        category, = self.roles(EDWARD)
        self.assertEqual("unknown",category.relationship_type)
        self.assertIn("invalid month",category.date_precision)
        self.assertIsNone(category.start_date)
        self.assertIsNone(category.organization_key)
        self.assertEqual(Counter(confirmed=1,high=8,medium=17),Counter(c.claim_confidence for c in self.bundle.claims))
