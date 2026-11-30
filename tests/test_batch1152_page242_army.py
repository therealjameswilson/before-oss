import csv
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1152_page242_army import DECISIONS, OBSERVATIONS, OUT, P


class Page242ArmyTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_occupation_fields_have_date_bounds_and_no_employer(self):
        self.assertEqual({P + f"observation-{r}" for r in OBSERVATIONS}, {a.key for a in self.bundle.affiliations})
        self.assertEqual({"high": 2, "medium": 3}, Counter(c.claim_confidence for c in self.bundle.claims))
        for a in self.bundle.affiliations:
            self.assertEqual("unknown", a.relationship_type)
            self.assertIsNone(a.organization_key)
            self.assertIsNone(a.employer_name_status)
            self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)
        self.assertEqual(2, sum(a.pre_oss_temporal_basis == "documented_prewar" for a in self.bundle.affiliations))

    def test_probable_and_rejected_candidates_do_not_inherit_army_careers(self):
        self.assertEqual({"needs_identity_review": 11, "occupation_only_found": 5, "requires_archival_review": 1},
                         Counter(u.research_status for u in self.bundle.person_updates))
        self.assertEqual(17, len({a.person_id for a in self.bundle.research_attempts if a.attempt_number == 1}))
        withheld = {u.person_id for u in self.bundle.person_updates if u.research_status != "occupation_only_found"}
        self.assertFalse(withheld & {a.person_id for a in self.bundle.affiliations})
        with DECISIONS.open(newline="", encoding="utf-8") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual({"accepted": 7, "probable": 8, "rejected": 3}, Counter(d["decision"] for d in decisions))
