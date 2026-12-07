import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1487_box751_closeout import OCCUPATIONS, OUT, P


class Box751ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = EvidenceBundle.model_validate(json.loads(OUT.read_text()))
        cls.attempts = {x.key: x for x in data.research_attempts}
        cls.updates = {x.person_id: x for x in data.person_updates}
        cls.aff = {x.key: x for x in data.affiliations}
        cls.claims = {x.key: x for x in data.claims}
        cls.sources = {x.key: x for x in data.sources}

    def pid(self, p, r):
        return self.attempts[P + f"p{p}-attempt-{r}"].person_id

    def test_original_yale_page_supports_named_oil_employer_but_not_immediacy(self):
        self.assertEqual(len(self.attempts), 29)
        oil = self.aff["b1146-storrs-early-oil-aff"]
        self.assertEqual(oil.person_id, self.pid(451, 31))
        self.assertEqual((oil.start_date, oil.end_date), ("1923", "1927"))
        self.assertEqual(oil.organization_name_as_found, "Oil Reclamation Company of Oklahoma")
        self.assertEqual(oil.claim_confidence, "high")
        self.assertFalse(oil.immediate_pre_oss)
        self.assertFalse(oil.last_civilian_pre_service)
        claim = self.claims["b1146-storrs-early-oil-claim"]
        primary = next(c for c in claim.sources if c.support_type == "supports")
        self.assertTrue(self.sources[primary.source_key].stable_url.endswith("1949-50.pdf#page=113"))

    def test_two_advisory_firms_are_not_one_job_or_ordered(self):
        items = {
            a.organization_name_as_found: a for a in self.aff.values()
            if a.person_id == self.pid(451, 31) and a.role_title == "Investment advisory department manager"
        }
        self.assertEqual(set(items), {"Fuller, Rodney & Company", "Shearson, Hammill & Company"})
        self.assertEqual(len({a.organization_key for a in items.values()}), 2)
        for a in items.values():
            self.assertIsNone(a.start_date)
            self.assertIsNone(a.end_date)
            self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)

    def test_military_service_and_accession_date_remain_distinct(self):
        item = self.aff["hans-storhaug-nic1-b922"]
        self.assertIsNone(item.start_date)
        self.assertIn("1941", item.date_precision)
        conflict = self.claims[P + "p451-storhaug-date-conflict"]
        self.assertEqual(conflict.publication_status, "conflicting")
        self.assertTrue(any(link.support_type == "contradicts" for link in conflict.sources))
        self.assertEqual(self.updates[self.pid(451, 40)].identity_status, "conflicting")
        self.assertFalse(any(a.person_id == self.pid(451, 40) for a in self.aff.values()))

    def test_identity_and_occupation_do_not_supply_an_employer_or_work_dates(self):
        carl = self.pid(452, 1)
        self.assertEqual(self.updates[carl].identity_status, "confirmed")
        for a in [a for a in self.aff.values() if a.person_id == carl]:
            self.assertIsNone(a.organization_name_as_found)
            self.assertEqual(a.employer_name_status, "unnamed")
            self.assertEqual(a.claim_confidence, "medium")
        self.assertEqual(len(OCCUPATIONS), 6)
        for stem, batch, _ in OCCUPATIONS.values():
            a = self.aff[f"{stem}-occupation-{batch}"]
            self.assertIsNone(a.end_date)
            self.assertIn(a.relationship_type, {"unknown", "student"})
