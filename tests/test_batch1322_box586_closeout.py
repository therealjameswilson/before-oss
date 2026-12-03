"""Check Box 586 coverage and the public boundaries for disputed chronology."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1322_box586_closeout import OUT, PARKES, PARKIN


class Box586CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = OUT.read_text(encoding="utf-8")
        cls.bundle = EvidenceBundle.model_validate_json(cls.raw)
        cls.people_by_row = {}
        for a in cls.bundle.research_attempts:
            _, p, _, r = a.key.split("-")
            cls.people_by_row[int(p[1:])*100+int(r)] = a.person_id

    def roles(self, k):
        return [a for a in self.bundle.affiliations if a.person_id==self.people_by_row[k]]

    def test_all_18_rows_across_page_break_are_separate(self):
        self.assertEqual(set(range(35742, 35747)) | set(range(35801, 35814)), self.people_by_row.keys())
        self.assertEqual(18, len(set(self.people_by_row.values())))

    def test_padded_and_conflicting_comparisons_are_not_affiliations(self):
        for k in (35742, PARKES, 35806, 35812, 35813):
            self.assertFalse(self.roles(k))
        self.assertNotIn("1945-09-20", self.raw)
        self.assertNotIn("1942-11-13", self.raw)

    def test_fort_belvoir_remains_documented_not_immediate(self):
        teacher = next(r for r in self.roles(PARKIN) if r.relationship_type=="military_assignment")
        self.assertEqual("charles-parkin-army-corps-of-engineers", teacher.key)
        self.assertEqual("documented_prewar", teacher.pre_oss_temporal_basis)
        self.assertFalse(teacher.immediate_pre_oss)
        self.assertIsNone(teacher.start_date)  # Arrival date is not a teaching appointment date.
        c = [c for c in self.bundle.claims if c.person_id==self.people_by_row[PARKIN] and c.publication_status=="conflicting"]
        self.assertEqual(2, len(c))
        self.assertEqual({"b1322-p358-nps", "b1322-p358-frat"}, {s.source_key for claim in c for s in claim.sources})
        self.assertTrue(all(x.affiliation_key is None and x.claim_confidence=="conflicting" for x in c))

    def test_parkin_schooling_dates_are_not_employment(self):
        schools = {r.organization_name_as_found:(r.start_date, r.end_date) for r in self.roles(PARKIN) if r.relationship_type=="student"}
        self.assertEqual({
            "Penn State University":("1938","1940"),
            "Gettysburg College":("1936","1938"),
            "Lancaster (Pa.) High School":(None,"1935"),
        }, schools)
        self.assertFalse(any(r.last_civilian_pre_service for r in self.roles(PARKIN)))

    def test_reserve_entry_and_code_do_not_identify_bakery(self):
        reserve, work = self.roles(35810)
        self.assertEqual(("Army Enlisted Reserve Corps entry", "1942-06-27", "temporal_relation_uncertain"),
                         (reserve.role_title, reserve.start_date, reserve.pre_oss_temporal_basis))
        self.assertIn("Bakery-products", work.role_title)
        self.assertIsNone(work.organization_key)
        self.assertEqual("unknown", work.relationship_type)
        self.assertEqual(Counter(medium=11, conflicting=2, high=1),
                         Counter(c.claim_confidence for c in self.bundle.claims if c.key.startswith("b1322-")))
