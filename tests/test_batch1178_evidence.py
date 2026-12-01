"""Keep civilian and military pathways distinct in the page 268 checkpoint."""
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle

ROOT=Path(__file__).resolve().parents[1] / "research"


class Page268EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc=EvidenceBundle.model_validate_json(
            (ROOT / "evidence-page268-documentary_batch-1178_2026-11-30.json").read_text(encoding="utf-8")
        )
        cls.army=EvidenceBundle.model_validate_json(
            (ROOT / "evidence-page268-army_batch-1178_2026-11-30.json").read_text(encoding="utf-8")
        )

    def test_laughlin_retains_civilian_and_military_predecessors(self):
        archive,=[a for a in self.doc.affiliations if a.last_civilian_pre_service]
        posting,=[a for a in self.doc.affiliations if a.immediate_pre_oss]
        self.assertEqual(archive.organization_name_as_found,"The National Archives")
        self.assertEqual(archive.claim_confidence,"confirmed")
        self.assertEqual(archive.relationship_type,"employment")
        self.assertEqual(posting.person_id,archive.person_id)
        self.assertEqual(posting.relationship_type,"military_assignment")
        self.assertIsNone(posting.employer_name_status)
        c,=[c for c in self.doc.claims if c.affiliation_key==archive.key]
        self.assertTrue(any(s.source_key.endswith("-guggenheim") for s in c.sources))

    def test_laverge_earlier_employers_are_not_backdated_later_titles(self):
        a=[a for a in self.doc.affiliations if a.organization_name_as_found in ("American Tobacco Company","Universal")]
        self.assertEqual(len(a),2)
        self.assertEqual(len({v.person_id for v in a}),1)
        self.assertTrue(all(x.employer_name_status=="named" and x.relationship_type=="employment" for x in a))
        self.assertTrue(all(not x.last_civilian_pre_service and not x.immediate_pre_oss for x in a))

    def test_army_followups_do_not_duplicate_documentary_claims(self):
        for row in (1,5):
            a,=[a for a in self.army.research_attempts if a.key.endswith(f"-attempt-{row}")]
            self.assertEqual(a.attempt_number,2)
            self.assertFalse(any(c.person_id==a.person_id for c in self.army.claims))
        self.assertEqual(len(self.army.person_updates),16)
        self.assertEqual(len(self.army.claims),6)
