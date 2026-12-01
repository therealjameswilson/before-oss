"""Keep page 275 original filings, earlier work, and student status distinct."""
from collections import Counter
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle

RESEARCH = Path(__file__).resolve().parents[1] / "research"


def review(stage):
    p = RESEARCH / f"evidence-page275-{stage}_batch-1185_2026-12-01.json"
    return EvidenceBundle.model_validate_json(p.read_text(encoding="utf-8"))


class Page275OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = review("opening")

    def test_levy_worked_for_publications_not_oil_companies(self):
        jobs=[a for a in self.bundle.affiliations if a.relationship_type=="employment"]
        self.assertEqual({a.organization_name_as_found for a in jobs},{"Fortune magazine","Petroleum Press Service"})
        sectors={o.key:o.sector for o in self.bundle.organizations}
        self.assertTrue(all(sectors[a.organization_key]=="journalism_and_media" for a in jobs))
        immediate,=[a for a in jobs if a.immediate_pre_oss]
        self.assertEqual(immediate.organization_name_as_found,"Fortune magazine")
        self.assertEqual(immediate.pre_oss_temporal_basis,"strongly_date_bounded")
        self.assertTrue(all(not a.last_civilian_pre_service for a in jobs))

    def test_levitines_studies_and_military_service_are_not_employment(self):
        students=[a for a in self.bundle.affiliations if a.relationship_type=="student"]
        self.assertEqual(len(students),2)
        self.assertTrue(all(a.employer_name_status is None for a in students))
        armies=[a for a in self.bundle.affiliations if a.relationship_type=="military_assignment"]
        self.assertEqual({a.organization_name_as_found for a in armies},{"French Army","U.S. Army"})
        self.assertTrue(all(not a.immediate_pre_oss for a in armies))
        self.assertIn("Doug Farquhar",{s.author_creator for s in self.bundle.sources})


class Page275CloseoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.army = review("army")
        cls.closeout = review("closeout")

    def test_one_first_outcome_per_person_with_two_original_reserve_rows(self):
        bundles = [review("opening"), self.army, self.closeout]
        self.assertEqual([len(b.research_attempts) for b in bundles], [2, 9, 34])
        self.assertEqual(len({a.person_id for b in bundles for a in b.research_attempts}), 45)
        ira, = [a for a in self.army.research_attempts if "rows 24 and 25" in a.query_text]
        claim, = [c for c in self.army.claims if c.person_id == ira.person_id]
        self.assertIn("rows 24 and 25", claim.sources[0].locator_override)
        with (RESEARCH/"army_review_decisions_2026-12-01_batch1185_page275_army.csv").open(
            encoding="utf-8", newline=""
        ) as f:
            self.assertEqual(Counter(r["decision"] for r in csv.DictReader(f)),
                             {"accepted": 8, "plausible": 1, "rejected": 1})

    def test_education_and_provisional_earlier_work_do_not_fill_employer_gap(self):
        by_row = lambda row: [a for a in self.closeout.affiliations if a.key.split("-")[-2] == str(row)]
        self.assertEqual({a.relationship_type for a in by_row(2)}, {"student"})
        self.assertTrue(all(a.claim_confidence == "medium" and a.employer_name_status is None for a in by_row(2)))
        self.assertEqual({a.relationship_type for a in by_row(33)}, {"employment", "government_assignment"})
        self.assertTrue(all(a.publication_status == "publish_qualified" for a in by_row(33)))
        self.assertEqual(len(by_row(42)), 3)
        self.assertTrue(all(a.claim_confidence == "high" for a in by_row(42)))
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service
                             for a in self.closeout.affiliations))

    def test_no_claims_cross_to_separate_or_conflicting_filings(self):
        self.assertFalse(any(a.key.split("-")[-2] in {"16", "26"} for a in self.closeout.affiliations))
        self.assertFalse(any(a.key.split("-")[-2] in {"25", "32", "38"} for a in self.army.affiliations))
