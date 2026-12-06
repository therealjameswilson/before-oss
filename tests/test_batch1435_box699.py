"""Guard Box 699's exact-field, career and status boundaries."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1435_box699_closeout import CODES, OUT, ROWS, roles


class Batch1435Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_every_filing_is_reviewed_and_sharp_conflict_is_not_a_posting(self):
        self.assertEqual(set(ROWS),set(range(15,43)))
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),28)
        self.assertEqual(ROWS[36][0],ROWS[37][0])
        self.assertEqual(ROWS[37][2],"conflicting")
        self.assertEqual(roles(37),[])
        self.assertIn("Reserve Corps entry",roles(36)[0]["role"])
        self.assertFalse(roles(36)[0]["immediate"])

    def test_classifications_are_neither_employers_nor_postings(self):
        for r in CODES:
            self.assertEqual(roles(r)[1]["kind"],"unknown")
            self.assertIsNone(roles(r)[1]["org"])
        self.assertEqual(roles(19),[])

    def test_library_school_library_employer_and_sears_are_different_affiliations(self):
        a={a.organization_name_as_found:a for a in self.bundle.affiliations if a.person_id=="058bcf30-30b6-5ff3-9b32-920b5f92a9ce"}
        library=a["Enoch Pratt Free Library"]
        school=a["Enoch Pratt Library School"]
        sears=a["Sears-Roebuck"]
        self.assertEqual((library.relationship_type,school.relationship_type,sears.relationship_type),("employment","student","employment"))
        self.assertNotEqual(library.organization_key,school.organization_key)
        self.assertEqual((library.claim_confidence,sears.claim_confidence),("high","medium"))
        self.assertIn("credential",school.research_notes)
        self.assertFalse(any(x.last_civilian_pre_service or x.immediate_pre_oss for x in a.values()))

    def test_shannon_branch_level_claim_uses_official_source(self):
        a,=[a for a in self.bundle.affiliations if a.key=="jack-shannon-army-b862"]
        c,=[c for c in self.bundle.claims if c.key=="jack-shannon-army-immediate-b862"]
        self.assertEqual((a.claim_confidence,a.immediate_pre_oss,a.last_civilian_pre_service),("high",True,False))
        self.assertEqual((a.start_date,a.end_date),("1940","1944"))
        self.assertTrue(any(s.source_key.endswith("arsof") for s in c.sources))
