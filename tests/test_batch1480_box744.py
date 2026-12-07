import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1480_box744_closeout import OUT, P


class Box744ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text()))
        cls.aff = {a.key: a for a in bundle.affiliations}
        cls.claim = {c.key: c for c in bundle.claims}
        cls.attempt = {a.key: a for a in bundle.research_attempts}
        cls.update = {u.person_id: u for u in bundle.person_updates}

    def pid(self, row):
        return self.attempt[P+f"attempt-{row}"].person_id

    def test_twenty_source_specific_attempts(self):
        self.assertEqual(set(self.attempt), {P+f"attempt-{r}" for r in range(23,43)})
        self.assertEqual(len(self.update),20)
        self.assertEqual(len({self.pid(r) for r in range(23,43)}),20)

    def test_post_oss_interpreter_and_unresolved_artist_do_not_become_jobs(self):
        ids = {self.pid(r) for r in (23,24,25,31,37)}
        self.assertFalse(ids.intersection(a.person_id for a in self.aff.values()))
        self.assertEqual(self.update[self.pid(23)].identity_status, "ambiguous")
        self.assertEqual(self.update[self.pid(24)].identity_status, "ambiguous")
        self.assertIn("after OSS dissolution",self.update[self.pid(23)].identity_evidence)
        self.assertIn("do not prove CCC employment",self.update[self.pid(25)].identity_evidence)

    def test_shared_stern_field_does_not_transfer_evidence(self):
        p = self.pid(42)
        self.assertEqual(self.update[p].identity_status, "conflicting")
        self.assertEqual(self.update[p].research_status, "conflicting_sources")
        self.assertNotIn(p,{a.person_id for a in self.aff.values()})
        self.assertNotIn(p,{c.person_id for c in self.claim.values()})

    def test_dated_intakes_are_distinct_from_dated_civilian_work(self):
        for r in (30,35,40,41):
            military = self.aff[P+f"{r}-1"]
            self.assertEqual(military.relationship_type, "military_assignment")
            self.assertFalse(military.immediate_pre_oss or military.last_civilian_pre_service)
            self.assertIsNotNone(military.start_date)
        self.assertIn("active duty reporting date unknown",self.aff[P+"40-1"].date_precision)
        for stem in ("raymond-r-stephens","john-h-stephenson","aaron-r-stern","alfred-stern"):
            previous = self.aff[stem+"-occupation-b914"]
            self.assertEqual(previous.relationship_type,"unknown")
            self.assertIsNone(previous.end_date)
            self.assertIsNone(previous.organization_key)
