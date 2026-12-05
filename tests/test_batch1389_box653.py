"""Validate named-person and affiliation corrections from Box 653."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1389_box653_closeout import CORNELIA, FRED, OUT, ROWS, STUART, SVERRE, WILLY


class Box653Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids = {
            tuple(map(int, a.key.rsplit("-", 2)[1:])): a.person_id
            for a in cls.bundle.research_attempts
        }

    def at(self, field, row):
        return [record for record in getattr(self.bundle, field) if record.person_id == self.ids[row]]

    def test_full_two_page_scope(self):
        self.assertEqual(set(self.ids), set(ROWS))
        self.assertEqual(set(self.ids), {(396,r) for r in range(33,47)} | {(397,r) for r in range(1,11)})
        self.assertEqual(len(set(self.ids.values())), 24)

    def test_rodell_rejects_yale_preserving_stable_audit_keys(self):
        claims = self.at("claims", FRED)
        rejected = {c.key for c in claims if c.publication_status == "rejected"}
        self.assertEqual(rejected, {"identity-fred-rodell-b814", "last-civilian-fred-rodell-yale-b814"})
        for c in claims:
            if c.key in rejected:
                self.assertTrue(any(link.support_type == "contradicts" for link in c.sources))
        update, = self.at("person_updates", FRED)
        self.assertIn("Alfred Rosenfeld", update.name_variants)
        jobs = [a for a in self.at("affiliations", FRED) if a.relationship_type == "employment" and a.publication_status == "published"]
        self.assertEqual(len(jobs), 1)
        self.assertEqual((jobs[0].role_title, jobs[0].employer_name_status), ("Restaurant porter", "unnamed"))
        self.assertFalse(jobs[0].last_civilian_pre_service)

    def test_cornelia_transfer_and_schools_stay_distinct(self):
        affiliations = self.at("affiliations", CORNELIA)
        exchange, = [a for a in affiliations if a.immediate_pre_oss]
        self.assertEqual(exchange.publication_status, "publish_qualified")
        self.assertIsNone(exchange.organization_key)
        self.assertEqual(exchange.organization_name_as_found, "Institute of International Affairs")
        self.assertEqual({a.organization_name_as_found for a in affiliations if a.relationship_type=="student"},
                         {"Smith College", "University of Minnesota"})

    def test_sverre_voyage_predates_army_but_is_not_a_named_employer(self):
        voyage, = [a for a in self.at("affiliations", SVERRE) if a.relationship_type == "professional_affiliation"]
        self.assertEqual((voyage.start_date, voyage.end_date), ("1942-05-28", "1942-06-08"))
        self.assertFalse(voyage.last_civilian_pre_service)
        self.assertFalse(voyage.immediate_pre_oss)

    def test_stuart_pre_draft_state_service_is_not_army_entry(self):
        affiliations = {a.relationship_type:a for a in self.at("affiliations", STUART)}
        self.assertEqual(affiliations["military_assignment"].start_date, "1944-10-11")
        self.assertIsNone(affiliations["military_assignment"].end_date)
        self.assertEqual(affiliations["government_assignment"].start_date, "1941")
        self.assertTrue(affiliations["government_assignment"].last_civilian_pre_service)
        self.assertFalse(affiliations["government_assignment"].immediate_pre_oss)

    def test_french_candidate_gives_no_prior_unit(self):
        self.assertFalse(self.at("affiliations", WILLY))
        update, = self.at("person_updates", WILLY)
        self.assertEqual(update.identity_status, "probable")
