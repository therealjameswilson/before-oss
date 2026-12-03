"""Check Box 574’s institutional claims, source limits and Army context."""

from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1310_box574_recheck import (
    ALAN, BANK, CASES, CHARLES, CORNELIA, DERMOT, ETIENNE, JO, OLD,
    ONTHANK, OUT, PAUL, RAY, ROBERT, THOMAS,
)


class Box574ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people = {p.person_id: p for p in cls.bundle.person_updates}
        cls.attempts = {}
        for a in cls.bundle.research_attempts:
            _, page, _, row = a.key.split("-")
            cls.attempts[int(page[1:])*100+int(row)] = a
        cls.sources = {s.key:s for s in cls.bundle.sources}

    def roles(self, row):
        return [a for a in self.bundle.affiliations if a.person_id == self.attempts[row].person_id]

    def test_box_spans_two_pages_and_covers_all_negative_dispositions(self):
        self.assertEqual(set(range(35027,35047)) | set(range(35101,35107)), self.attempts.keys())
        self.assertEqual(26, len(self.people))
        self.assertEqual(5, sum(case[2] == OLD for case in CASES.values()))
        self.assertTrue(all(p.next_action.startswith("Box 574, 230/86/37/07:") for p in self.people.values()))

    def test_government_institute_and_banking_imprint_are_not_payroll_claims(self):
        charles, = self.roles(CHARLES)
        bank, = self.roles(ONTHANK)
        self.assertEqual(("government_assignment","published","documented_prewar"),
                         (charles.relationship_type,charles.publication_status,charles.pre_oss_temporal_basis))
        self.assertEqual("Office of inter-American Affairs", charles.organization_name_as_found)
        self.assertEqual("Institute of Inter-American Affairs",
                         next(o.canonical_name for o in self.bundle.organizations if o.key==charles.organization_key))
        self.assertIsNone(charles.start_date)
        self.assertIsNone(charles.end_date)
        self.assertEqual(("professional_affiliation","1917","National Shawmut Bank"),
                         (bank.relationship_type, bank.start_date, bank.organization_name_as_found))
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in (bank,charles)))
        claim, = [c for c in self.bundle.claims if c.affiliation_key == bank.key]
        self.assertIn(BANK,[self.sources[s.source_key].stable_url for s in claim.sources])

    def test_do_not_publish_conflicting_or_discovery_only_leads(self):
        for row in (ALAN,CORNELIA,DERMOT,ETIENNE,35036,35046):
            self.assertFalse(self.roles(row))
        self.assertNotEqual(self.attempts[35036].person_id,self.attempts[35046].person_id)
        self.assertIn("redirects", self.attempts[ETIENNE].rejection_reasons)
        self.assertEqual("conflicting_sources", self.people[self.attempts[ALAN].person_id].research_status)
        self.assertTrue(all(self.sources[s.source_key].source_quality!="E_discovery_only"
                            for c in self.bundle.claims for s in c.sources))

    def test_five_exact_army_cases_do_not_create_employers(self):
        for row,date,label in (
            (THOMAS,"1944-03-27","Stenographers and typists"), (RAY,"1942-10-29","Student"),
            (ROBERT,"1943-05-20","Managers and officials"),
            (JO,"1942-08-05","Wholesale managers"), (PAUL,"1942-12-02","Electroplating"),
        ):
            army,category = self.roles(row)
            self.assertEqual(("military_assignment",date,"temporal_relation_uncertain"),
                             (army.relationship_type,army.start_date,army.pre_oss_temporal_basis))
            self.assertIsNone(category.organization_key)
            self.assertTrue(category.role_title.startswith(label))
            self.assertFalse(army.immediate_pre_oss or category.last_civilian_pre_service)
        self.assertEqual("Enlisted Reserve Corps", self.roles(JO)[0].organization_name_as_found)
        self.assertEqual("student", self.roles(RAY)[1].relationship_type)
        self.assertEqual(Counter(high=2,medium=10), Counter(c.claim_confidence for c in self.bundle.claims))
