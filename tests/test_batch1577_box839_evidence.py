"""Check Box 839's civilian, military, and educational distinctions."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1577_box839_closeout import CARDS, OUT, P, ROWS


class Box839EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {a.key:a for a in bundle.research_attempts}
        cls.people = {p.person_id:p for p in bundle.person_updates}
        cls.affiliations = {a.key:a for a in bundle.affiliations}
        cls.claims = {c.key:c for c in bundle.claims}

    def filing(self,row):
        return self.people[self.attempts[f"{P}attempt-{row}"].person_id]

    def test_every_printed_filing_has_a_separate_attempt(self):
        self.assertEqual(len(self.people),22)
        self.assertEqual(set(self.attempts),{f"{P}attempt-{r}" for r in ROWS})

    def test_garland_bureau_employment_and_coi_military_pathway(self):
        coi = self.affiliations[P+"25-1"]
        bureau = self.affiliations[P+"25-2"]
        war = self.affiliations[P+"25-3"]
        self.assertTrue(self.filing(25).commissioned_officer)
        self.assertTrue(coi.immediate_pre_oss)
        self.assertFalse(coi.last_civilian_pre_service)
        self.assertEqual(coi.relationship_type,"government_assignment")
        self.assertTrue(bureau.last_civilian_pre_service)
        self.assertFalse(bureau.immediate_pre_oss)
        self.assertEqual(bureau.relationship_type,"employment")
        self.assertEqual(war.relationship_type,"military_assignment")
        self.assertTrue(all(aff.end_date is None for aff in (coi,bureau,war)))
        disputed = self.claims[P+"garland-coi-transfer-dates"]
        self.assertIn("late fall 1941",disputed.claim_text)
        self.assertIn("early January 1942",disputed.claim_text)
        self.assertEqual(disputed.publication_status,"conflicting")

    def test_howard_remains_employment_and_fellowship_is_not(self):
        howard = self.affiliations["eric-williams-howard-university-b1015"]
        fellowship = self.affiliations[P+"19-2"]
        self.assertEqual(howard.relationship_type,"employment")
        self.assertEqual((howard.start_date,howard.end_date),("1939","1948"))
        self.assertFalse(howard.immediate_pre_oss)
        self.assertFalse(howard.last_civilian_pre_service)
        self.assertEqual(fellowship.relationship_type,"professional_affiliation")
        self.assertEqual(fellowship.start_date,"1940")
        self.assertIsNone(fellowship.end_date)
        self.assertEqual(self.affiliations[P+"19-1"].relationship_type,"student")
        self.assertNotEqual(self.filing(18).person_id,self.filing(19).person_id)
        self.assertFalse(any(a.person_id==self.filing(18).person_id for a in self.affiliations.values()))

    def test_army_entry_date_is_not_departure_from_civilian_job(self):
        for r,(_,_,slug,_) in CARDS.items():
            category = self.affiliations[f"{slug}-army-occupation-row{r}-b1015"]
            self.assertIsNone(category.organization_key)
            self.assertIsNone(category.end_date)
            self.assertEqual(category.pre_oss_temporal_basis,"temporal_relation_uncertain")
