"""Guard against inferred employers, dates, and duplicate merges in Box 837."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1575_box837_closeout import OUT, P, MYRA_GROUP


class Box837EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {a.key:a for a in b.research_attempts}
        cls.updates = {u.person_id:u for u in b.person_updates}
        cls.aff = {a.key:a for a in b.affiliations}
        cls.claims = {c.key:c for c in b.claims}

    def filing(self, row):
        return self.updates[self.attempts[f"{P}attempt-{row}"].person_id]

    def test_every_printed_filing_receives_a_checkpoint(self):
        self.assertEqual(len(self.updates),24)
        self.assertEqual(set(self.attempts),{f"{P}attempt-{n}" for n in range(4,28)})
        self.assertEqual(self.attempts[P+"attempt-17"].attempt_number,4)

    def test_repeat_name_leads_stay_distinct(self):
        first, second = self.filing(6), self.filing(18)
        self.assertNotEqual(first.person_id,second.person_id)
        for u in (first,second):
            self.assertEqual(u.possible_duplicate_group,MYRA_GROUP)
            self.assertEqual(u.identity_status,"ambiguous")
            self.assertEqual(u.research_status,"requires_archival_review")
            self.assertFalse(any(a.person_id==u.person_id for a in self.aff.values()))

    def test_depot_assignment_does_not_imply_civilian_employer(self):
        depot = self.aff[P+"20-1"]
        self.assertEqual(depot.relationship_type,"military_assignment")
        self.assertTrue(depot.immediate_pre_oss)
        self.assertFalse(depot.last_civilian_pre_service)
        self.assertIsNone(depot.end_date)
        driving, farm = self.aff[P+"20-2"], self.aff["woodrow-wilkins-army-occupation-row20-b1014"]
        self.assertEqual(driving.role_title,"Truck driver and chauffeur")
        self.assertEqual(farm.occupation,"farm hand on a general farm")
        for a in (driving,farm):
            self.assertIsNone(a.organization_key)
            self.assertIsNone(a.end_date)
            self.assertFalse(a.last_civilian_pre_service)

    def test_civilian_offices_are_distinct_from_education_and_date_conflict(self):
        prop = self.aff["hubert-will-alien-property-b1014"]
        self.assertTrue(prop.immediate_pre_oss)
        self.assertTrue(prop.last_civilian_pre_service)
        self.assertEqual(prop.relationship_type,"employment")
        self.assertEqual(prop.pre_oss_temporal_basis,"strongly_date_bounded")
        self.assertIsNone(prop.end_date)
        self.assertEqual(self.aff[P+"27-4"].relationship_type,"student")
        justice = self.aff["hubert-will-justice-tax-b1014"]
        self.assertEqual(justice.start_date,"1940")
        self.assertIsNone(justice.end_date)
        dates = self.claims[P+"will-justice-departure-conflict"]
        self.assertEqual(dates.publication_status,"conflicting")
        self.assertEqual(len(dates.sources),2)
        self.assertIn("1940–1941",dates.claim_text)
        self.assertIn("1940–1942",dates.claim_text)
