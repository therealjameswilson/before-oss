import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1152_page242_careers import KAST, KATES, KATSIRUBAS, KAUFFMAN, OUT, P, ROWS, build


class Page242CareerSourceTests(unittest.TestCase):
    def setUp(self):
        raw = build()
        self.assertEqual(raw, json.loads(OUT.read_text(encoding="utf-8")))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_paramount_is_the_only_named_employer_and_never_the_last(self):
        employers = [a for a in self.bundle.affiliations if a.employer_name_status]
        employer, = employers
        self.assertEqual((KATES, "Paramount", "employment"), (employer.person_id, employer.organization_name_as_found, employer.relationship_type))
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in self.bundle.affiliations))
        context, = (c for c in self.bundle.claims if c.key == P + "idc-bridge-claim")
        self.assertIsNone(context.affiliation_key)
        self.assertEqual("identity", context.claim_type)

    def test_military_education_and_publication_do_not_count_as_employers(self):
        kast = [a for a in self.bundle.affiliations if a.person_id == KAST]
        self.assertEqual({"student": 2, "military_assignment": 1}, Counter(a.relationship_type for a in kast))
        author, = (a for a in self.bundle.affiliations if a.person_id == KAUFFMAN)
        self.assertEqual(("Author", "unknown", None), (author.occupation, author.relationship_type, author.organization_key))
        navy = [a for a in self.bundle.affiliations if a.person_id == KATSIRUBAS]
        self.assertTrue(navy)
        self.assertTrue(all(a.identity_confidence == "probable" and a.publication_status == "publish_qualified" for a in navy))
        self.assertEqual(set(ROWS), {a.person_id for a in self.bundle.research_attempts if a.attempt_number == 1})
