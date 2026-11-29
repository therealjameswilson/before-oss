import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1075_genaw_bundle import GENAW, OUTPUT as GENAW_OUTPUT, build_bundle as genaw_bundle
from scripts.generate_batch1075_opening_bundle import DECISIONS, OUTPUT, ROW11, ROW12, build_bundle


class Page165OpeningTest(unittest.TestCase):
    def test_ucla_jobs_do_not_transfer_to_identifier_conflict_row(self):
        raw = build_bundle()
        self.assertEqual(raw, json.loads(OUTPUT.read_bytes()))
        bundle = EvidenceBundle.model_validate(raw)
        self.assertEqual({a.person_id for a in bundle.research_attempts}, {ROW11, ROW12})
        self.assertEqual(len(bundle.affiliations), 2)
        for a in bundle.affiliations:
            self.assertEqual((a.person_id, a.relationship_type, a.employer_name_status), (ROW11, "employment", "named"))
            self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)
        separate, = [c for c in bundle.claims if c.person_id == ROW12]
        self.assertEqual((separate.claim_type, separate.publication_status), ("identity", "conflicting"))
        self.assertIsNone(separate.affiliation_key)
        with DECISIONS.open(newline="", encoding="utf-8") as handle:
            self.assertEqual([row["decision"] for row in csv.DictReader(handle)], ["conflicting"])

    def test_genaw_student_status_does_not_assign_school_or_postwar_employer(self):
        raw = genaw_bundle()
        self.assertEqual(raw, json.loads(GENAW_OUTPUT.read_bytes()))
        bundle = EvidenceBundle.model_validate(raw)
        affiliation, = bundle.affiliations
        self.assertEqual((affiliation.person_id, affiliation.relationship_type), (GENAW, "student"))
        self.assertIsNone(affiliation.organization_key)
        self.assertIsNone(affiliation.employer_name_status)
        self.assertFalse(affiliation.immediate_pre_oss or affiliation.last_civilian_pre_service)
