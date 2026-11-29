import csv
import json
import unittest
from collections import Counter

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1091_page181_opening as opening


class Page181OpeningTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = json.loads(opening.OUTPUT.read_bytes())
        if raw != opening.build_bundle():
            raise AssertionError("Batch 1091 is not reproducible from the reviewed generator")
        cls.bundle = EvidenceBundle.model_validate(raw)

    def test_employer_and_prior_military_assignment_are_separate(self):
        william = {a.key.removeprefix(opening.P): a for a in self.bundle.affiliations if a.person_id == opening.WILLIAM}
        self.assertEqual(set(william), {"drake", "elliott", "moritz", "malt"})
        self.assertTrue(william["drake"].last_civilian_pre_service)
        self.assertFalse(william["drake"].immediate_pre_oss)
        self.assertTrue(william["elliott"].immediate_pre_oss)
        self.assertFalse(william["elliott"].last_civilian_pre_service)
        self.assertEqual(william["elliott"].relationship_type, "military_assignment")
        self.assertEqual(william["malt"].employer_name_status, "unnamed")
        self.assertIsNone(william["malt"].organization_key)

    def test_leon_and_yves_have_no_verified_employer(self):
        leon = [a for a in self.bundle.affiliations if a.person_id == opening.LEON]
        self.assertEqual([(a.occupation, a.organization_key) for a in leon], [("grain trade", None)])
        yves = [a for a in self.bundle.affiliations if a.person_id == opening.YVES]
        self.assertEqual({a.relationship_type for a in yves}, {"unknown", "professional_affiliation"})
        self.assertTrue(all(a.publication_status == "publish_qualified" and a.identity_confidence == "probable"
                            and a.pre_oss_temporal_basis == "temporal_relation_uncertain" for a in yves))
        self.assertTrue(all(not (a.immediate_pre_oss or a.last_civilian_pre_service) for a in leon + yves))

    def test_army_categories_never_imply_an_employer_or_school(self):
        rows = [a for a in self.bundle.affiliations if a.key.startswith(opening.P + "army-")]
        self.assertEqual(Counter(a.relationship_type for a in rows), {"unknown": 7, "student": 2})
        self.assertTrue(all(a.organization_key is None and a.publication_status == "publish_qualified"
                            and not (a.immediate_pre_oss or a.last_civilian_pre_service) for a in rows))
        with opening.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual({r["target_id"] for r in decisions}, {row[4] for row in opening.ARMY})
        self.assertTrue(all(r["decision"] == "accepted" for r in decisions))

    def test_twelve_distinct_dispositions_and_complete_citations(self):
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 12)
        self.assertTrue(all(a.attempt_number == 1 and a.sources_reviewed >= 2 for a in self.bundle.research_attempts))
        self.assertTrue(all(c.sources and c.evidence_paraphrase and c.identity_match_assessment
                            and c.temporal_assessment for c in self.bundle.claims))
