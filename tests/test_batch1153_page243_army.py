import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1153_page243_army import DECISIONS, OUT, P, READS


class Batch1153ArmyTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))
        self.by_row = {int(a.key.rsplit("-",1)[1]): a for a in self.bundle.research_attempts}

    def test_fourteen_first_attempts_with_thirteen_persistent_decisions(self):
        self.assertEqual(set(READS), set(self.by_row))
        self.assertEqual(14,len({a.person_id for a in self.by_row.values() if a.attempt_number == 1}))
        with DECISIONS.open(newline="",encoding="utf-8") as handle:
            counts = Counter(row["decision"] for row in csv.DictReader(handle))
        self.assertEqual({"accepted":10,"probable":2,"rejected":1},counts)
        self.assertEqual("candidate_rejected",self.by_row[43].outcome)
        self.assertIn("zero-padded",self.by_row[43].rejection_reasons)

    def test_probable_conflicting_and_uncoded_records_publish_no_claim(self):
        withheld = {self.by_row[row].person_id for row in (13,35,37,43,46)}
        self.assertFalse(withheld & {claim.person_id for claim in self.bundle.claims})
        student, = (a for a in self.bundle.affiliations if a.key == P+"16-category")
        self.assertEqual(("student","publish_qualified",None), (
            student.relationship_type,student.publication_status,student.organization_key))

    def test_only_named_employer_is_distinct_from_military_posting(self):
        job, = (a for a in self.bundle.affiliations if a.relationship_type == "employment")
        self.assertEqual("Earl Newsom & Co.",job.organization_name_as_found)
        self.assertFalse(job.immediate_pre_oss or job.last_civilian_pre_service)
        post, = (a for a in self.bundle.affiliations if a.relationship_type == "military_assignment")
        self.assertEqual("Camp Shelby",post.organization_name_as_found)
        self.assertFalse(post.immediate_pre_oss or post.last_civilian_pre_service)
        self.assertEqual(10,len(self.bundle.claims))
