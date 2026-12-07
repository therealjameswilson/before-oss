import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1477_box741_closeout import OUT, P, ROWS


class Box741ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text()))
        cls.aff = {a.key: a for a in bundle.affiliations}
        cls.claim = {c.key: c for c in bundle.claims}
        cls.attempt = {a.key: a for a in bundle.research_attempts}
        cls.update = {u.person_id: u for u in bundle.person_updates}

    def test_all_29_and_distinct_conflict_and_officer_filings(self):
        self.assertEqual(set(ROWS), {*range(32, 47), *range(1, 15)})
        self.assertEqual(len({a.person_id for a in self.attempt.values()}), 29)
        for row in (41, 5):
            pid = self.attempt[P+f"attempt-{row}"].person_id
            self.assertEqual(self.update[pid].identity_status, "conflicting")
            self.assertNotIn(pid, {a.person_id for a in self.aff.values()})
        self.assertIn("p. 446 row 7", self.attempt[P+"attempt-7"].query_text)

    def test_stees_commission_and_immediate_pool_do_not_imply_workplace(self):
        primary = self.aff[P+"7-1"]
        self.assertTrue(primary.immediate_pre_oss)
        self.assertFalse(primary.last_civilian_pre_service)
        self.assertEqual((primary.claim_confidence, primary.relationship_type), ("confirmed", "military_assignment"))
        self.assertEqual((primary.start_date, primary.end_date), (None, "1944-01"))
        self.assertTrue(self.update[primary.person_id].commissioned_officer)
        self.assertEqual(self.update[primary.person_id].personnel_category, "commissioned_army_officer")
        self.assertFalse(self.aff[P+"7-2"].immediate_pre_oss)

    def test_chronologies_are_bounded_without_collapsing_categories(self):
        stefan = self.aff["thomas-stefan-army-b911"]
        self.assertTrue(stefan.immediate_pre_oss)
        self.assertIsNone(stefan.end_date)
        for month in ("August", "November"):
            self.assertIn(month, self.claim["immediate-thomas-stefan-army-b911"].temporal_assessment)
        self.assertTrue(self.aff["thomas-stefan-arch-street-b911"].last_civilian_pre_service)
        self.assertFalse(self.aff["philip-stearns-princeton-b910"].immediate_pre_oss)
        self.assertEqual(self.aff[P+"14-1"].relationship_type, "student")
        self.assertEqual(self.aff[P+"43-1"].relationship_type, "professional_affiliation")

    def test_usgs_employment_is_qualified_and_has_no_extrapolated_end_date(self):
        norah = self.aff["norah-stearns-usgs-b910"]
        self.assertEqual((norah.relationship_type, norah.identity_confidence), ("employment", "probable"))
        self.assertEqual(norah.publication_status, "publish_qualified")
        self.assertIsNone(norah.end_date)
        self.assertFalse(norah.last_civilian_pre_service or norah.immediate_pre_oss)
