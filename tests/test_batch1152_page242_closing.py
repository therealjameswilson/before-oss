import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1152_page242_closing import CASES, KATZSON, SIDNEY, OUT, build


class Page242ClosingTests(unittest.TestCase):
    def setUp(self):
        raw = json.loads(OUT.read_text(encoding="utf-8"))
        links = {int(a["key"].rsplit("-", 1)[1]): (a["person_id"], int(a["query_text"].split("Box ")[1][:3]))
                 for a in raw["research_attempts"]}
        self.assertEqual(raw, build(links))
        self.bundle = EvidenceBundle.model_validate(raw)

    def test_every_remaining_index_row_has_an_individual_first_outcome(self):
        attempts = self.bundle.research_attempts
        self.assertEqual(set(CASES), {int(a.key.rsplit("-", 1)[1]) for a in attempts})
        self.assertEqual(17, len({a.person_id for a in attempts if a.attempt_number == 1}))
        self.assertEqual({"requires_archival_review": 4, "needs_identity_review": 13},
                         Counter(u.research_status for u in self.bundle.person_updates))
        self.assertEqual(17, len({u.person_id for u in self.bundle.person_updates}))

    def test_only_katzson_qualified_employer_and_no_unlinked_sidney_career(self):
        affiliation, = self.bundle.affiliations
        self.assertEqual((KATZSON, "Denver Tailor Supply", "publish_qualified"),
                         (affiliation.person_id, affiliation.organization_name_as_found, affiliation.publication_status))
        self.assertEqual("probable", affiliation.identity_confidence)
        self.assertFalse(affiliation.immediate_pre_oss or affiliation.last_civilian_pre_service)
        sidney, = (c for c in self.bundle.claims if c.person_id == SIDNEY)
        self.assertEqual("identity", sidney.claim_type)
        self.assertIsNone(sidney.affiliation_key)
        profile, = (u for u in self.bundle.person_updates if u.person_id == SIDNEY)
        self.assertNotIn("merchant", " ".join((sidney.claim_text, sidney.match_notes, sidney.temporal_assessment,
                                                profile.identity_evidence, profile.next_action)).lower())
        attempt, = (a for a in self.bundle.research_attempts if a.person_id == SIDNEY)
        self.assertIn("merchant seaman", attempt.research_notes)
