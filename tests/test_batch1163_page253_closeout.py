import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1163_page253_army import DECISIONS, OUT as ARMY
from scripts.generate_batch1163_page253_closeout import OUT as CLOSE
from scripts.generate_batch1163_page253_documentary import OUT as DOC
from scripts.generate_batch1163_page253_opening import OUT as OPEN


def read(path):
    return EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8"))


class Page253CloseoutTests(unittest.TestCase):
    def test_exactly_one_first_review_per_person(self):
        bundles = [read(p) for p in (OPEN, ARMY, DOC, CLOSE)]
        attempts = [a for b in bundles for a in b.research_attempts]
        first = [a for a in attempts if a.attempt_number == 1]
        self.assertEqual(49, len(attempts))
        self.assertEqual(46, len(first))
        self.assertEqual(46, len({a.person_id for a in first}))
        self.assertEqual(35, sum(len(b.claims) for b in bundles))
        self.assertTrue(all(a.completed_at and a.next_action for a in attempts))

    def test_army_layout_does_not_publish_padded_or_late_hits(self):
        b = read(ARMY)
        self.assertEqual(14, len(b.affiliations))
        self.assertFalse(any(a.immediate_pre_oss or a.relationship_type == "employment" for a in b.affiliations))
        self.assertFalse(any("1945" in a.date_precision for a in b.affiliations))
        self.assertEqual(2, sum(a.relationship_type=="student" for a in b.affiliations))
        with DECISIONS.open(encoding="utf-8",newline="") as f:
            self.assertEqual(["accepted"] * 16, [r["decision"] for r in csv.DictReader(f)])

    def test_klinger_and_klosson_keep_distinct_roles(self):
        b = read(DOC)
        klinger = [a for a in b.affiliations if a.person_id=="6e84b55c-18e9-5a7b-bc3e-1dfb231d16dc"]
        immediate, = [a for a in klinger if a.immediate_pre_oss]
        last, = [a for a in klinger if a.last_civilian_pre_service]
        self.assertEqual("military_assignment", immediate.relationship_type)
        self.assertEqual(("employment","Warner Bros.","named"), (last.relationship_type,last.organization_name_as_found,last.employer_name_status))
        analyst, = [a for a in b.affiliations if a.role_title=="Analyst at an aircraft company"]
        self.assertEqual("unnamed", analyst.employer_name_status)
        self.assertIsNone(analyst.organization_key)
        self.assertFalse(analyst.immediate_pre_oss or analyst.last_civilian_pre_service)
