import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1065_opening_bundle import PERSON
from scripts.generate_batch1065_page155_bundle import ARMY, OUTPUT, ROWS, build_bundle


class Batch1065Page155Test(unittest.TestCase):
    def setUp(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        self.bundle = EvidenceBundle.model_validate(raw)

    def affiliations(self, row):
        return [record for record in self.bundle.affiliations if record.person_id == ROWS[row][0]]

    def test_cohort_excludes_independent_frechtling_checkpoint(self):
        self.assertEqual(set(ROWS), set(range(1, 47)) - {12})
        ids = {a.person_id for a in self.bundle.research_attempts}
        self.assertEqual(len(ids), 45)
        self.assertEqual(ids, {a.person_id for a in self.bundle.person_updates})
        self.assertNotIn(PERSON, ids)

    def test_separate_civilian_and_military_evidence(self):
        employer, assignment = self.affiliations(27)
        self.assertEqual(employer.relationship_type, "employment")
        self.assertTrue(employer.last_civilian_pre_service)
        self.assertFalse(employer.immediate_pre_oss)
        self.assertEqual(assignment.relationship_type, "military_assignment")
        self.assertTrue(assignment.immediate_pre_oss)
        self.assertFalse(assignment.last_civilian_pre_service)
        usda, coi = self.affiliations(5)
        self.assertEqual(usda.claim_confidence, "confirmed")
        self.assertEqual(coi.relationship_type, "government_assignment")
        self.assertEqual(coi.publication_status, "publish_qualified")
        self.assertFalse(usda.immediate_pre_oss or coi.immediate_pre_oss)

    def test_code_760_and_court_admission_do_not_supply_employers(self):
        for row in ARMY:
            (record,) = self.affiliations(row)
            self.assertEqual(record.claim_confidence, "medium")
            self.assertIsNone(record.organization_key)
            self.assertFalse(record.last_civilian_pre_service or record.immediate_pre_oss)
        self.assertEqual(ARMY[14][1], "760")
        self.assertEqual(ARMY[37][1], "760")
        (bar,) = self.affiliations(19)
        self.assertEqual(bar.relationship_type, "professional_affiliation")
        self.assertEqual(bar.start_date, "1942-01-14")
        self.assertFalse(self.affiliations(6) or self.affiliations(18))

    def test_friedlein_alias_does_not_replace_printed_name(self):
        self.assertEqual(ROWS[41][1], "Herbert H Freidlein")
        anchor = next(a for a in self.bundle.person_updates if a.person_id == ROWS[41][0])
        self.assertIn("Herbert Herman Friedlein", anchor.name_variants)
        citation = next(c for c in self.bundle.claims if c.person_id == ROWS[41][0])
        self.assertTrue(any(s.source_key.endswith("-iowa") for s in citation.sources))
