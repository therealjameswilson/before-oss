import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1122_page212_opening import ANNEMARIE, HOLLAND, LOUISE, OUTPUT, build


class Page212OpeningChecks(unittest.TestCase):
    def test_replay_is_valid_and_covers_three_distinct_people(self):
        bundle = build()
        EvidenceBundle.model_validate(bundle)
        self.assertEqual(json.loads(OUTPUT.read_text()), bundle)
        self.assertEqual({p["person_id"] for p in bundle["person_updates"]}, {ANNEMARIE, HOLLAND, LOUISE})
        self.assertEqual(len(bundle["research_attempts"]), 3)

    def test_teaching_is_employment_but_publication_credit_is_not(self):
        jobs = build()["affiliations"]
        self.assertEqual(len(jobs), 6)
        credit, = [a for a in jobs if a["person_id"] == ANNEMARIE]
        self.assertEqual(credit["relationship_type"], "professional_affiliation")
        self.assertNotIn("employer_name_status", credit)
        self.assertNotIn("organization_key", credit)
        self.assertEqual(sum(a["employer_name_status"] == "named" for a in jobs if a is not credit), 5)
        self.assertTrue(all(not a.get("immediate_pre_oss") and not a.get("last_civilian_pre_service") for a in jobs))
        library, = [a for a in jobs if a.get("organization_name_as_found") == "Library of Congress"]
        self.assertEqual(library["end_date"], "1943-09-30")
