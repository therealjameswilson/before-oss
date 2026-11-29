import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1091_page181_closing as closing
from scripts import generate_batch1091_page181_opening as opening


class Page181ClosingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = json.loads(closing.OUTPUT.read_bytes())
        if raw != closing.build_bundle():
            raise AssertionError("The reviewed Batch 1091 closing bundle must be reproducible")
        cls.bundle = EvidenceBundle.model_validate(raw)

    def test_full_page_links_all_46_distinct_first_attempts(self):
        all_attempts = [a for m in (opening, closing) for a in m.build_bundle()["research_attempts"]]
        self.assertEqual({int(a["key"].rsplit("-", 1)[1]) for a in all_attempts}, set(range(1, 47)))
        self.assertEqual(len({a["person_id"] for a in all_attempts}), 46)
        self.assertTrue(all(a["attempt_number"] == 1 for a in all_attempts))

    def test_roster_training_is_neither_ordinary_army_service_nor_employment(self):
        grelecki = [a for a in self.bundle.affiliations if a.person_id == closing.GRELECKI]
        self.assertEqual({a.role_title for a in grelecki}, {"student and collegiate lacrosse player", "cadet lieutenant colonel"})
        self.assertTrue(all(a.relationship_type == "student" for a in grelecki))
        rotc = next(a for a in grelecki if a.key.endswith("-rotc"))
        self.assertEqual(rotc.pre_oss_temporal_basis, "temporal_relation_uncertain")
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in grelecki))

    def test_qualified_degree_candidate_and_withheld_french_lead(self):
        gretes, = [a for a in self.bundle.affiliations if a.person_id == closing.GRETES]
        self.assertEqual(gretes.identity_confidence, "probable")
        self.assertEqual(gretes.publication_status, "publish_qualified")
        self.assertEqual(gretes.relationship_type, "student")
        self.assertIn("candidate", gretes.role_title)
        greuzard, = [c for c in self.bundle.claims if c.person_id == closing.GREUZARD]
        self.assertEqual(greuzard.publication_status, "withheld_low_confidence")
        self.assertIsNone(greuzard.affiliation_key)

    def test_shared_and_variant_rows_stay_separate(self):
        no_occupation = {row[1] for row in closing.ARMY if row[7] is None}
        self.assertFalse(no_occupation & {a.person_id for a in self.bundle.affiliations})
        self.assertFalse(any(a.person_id == "662007d2-ddcc-51e4-a62e-2fabc2e49cdc" for a in self.bundle.affiliations))
        griesdon = next(u for u in self.bundle.person_updates if u.person_id == closing.GRIESDON)
        self.assertEqual(griesdon.name_variants, ["Edwin J. Griesdorn"])
        grider = next(u for u in self.bundle.person_updates if u.person_id == closing.GRIDER)
        self.assertEqual(grider.research_status, "conflicting_sources")
        with closing.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decisions = {r["target_id"]: r["decision"] for r in csv.DictReader(stream)}
        self.assertEqual(decisions, {a[3]: "conflicting" if a[1] == closing.GRIDER else "accepted" for a in closing.ARMY})
