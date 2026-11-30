from collections import Counter
from datetime import datetime
import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1160_page250_closeout import CASES, OUT as CLOSE
from scripts.generate_batch1160_page250_documentary import (
    CONFLICTS, DECISIONS, OUT as DOC, ROBIN, ROLES,
)
from scripts.generate_batch1160_page250_kingman import OUT as KINGMAN


class Page250Tests(unittest.TestCase):
    def test_research_outcomes_preserve_all_filings(self):
        bundles = [EvidenceBundle.model_validate_json(p.read_text(encoding="utf-8"))
                   for p in (KINGMAN, DOC, CLOSE)]
        self.assertEqual(set(range(1,47))-{32,33,36}, CASES.keys() | ROLES.keys() | CONFLICTS.keys())
        attempts = [attempt for bundle in bundles for attempt in bundle.research_attempts]
        self.assertEqual(46,len(attempts))
        self.assertEqual(46,len({a.person_id for a in attempts if a.attempt_number==1 and a.outcome=="source_reviewed"}))
        self.assertTrue(all(datetime.fromisoformat(a.completed_at)>=datetime.fromisoformat(a.started_at)
                            for a in attempts))
        self.assertFalse(bundles[-1].claims)

    def test_no_unsupported_oss_transfer_or_employer(self):
        doc = EvidenceBundle.model_validate_json(DOC.read_text(encoding="utf-8"))
        robin = [a for a in doc.affiliations if a.person_id==ROBIN]
        self.assertEqual({"Columbia Broadcasting System":"employment","The New York Times":"employment",
                          "Office of the Coordinator of Information":"government_assignment"},
                         {a.organization_name_as_found:a.relationship_type for a in robin})
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in robin))
        army = [a for a in doc.affiliations if a.person_id!=ROBIN]
        self.assertEqual({"medium":6,"high":2},Counter(a.claim_confidence for a in army))
        self.assertEqual(2,sum(a.relationship_type=="student" for a in army))
        self.assertFalse(any(a.organization_name_as_found for a in army))
        with DECISIONS.open(encoding="utf-8") as handle:
            self.assertEqual({"accepted":8,"conflicting":1},
                             Counter(row["decision"] for row in csv.DictReader(handle)))
