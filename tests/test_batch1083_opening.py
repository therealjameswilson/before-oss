import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts import generate_batch1083_opening_bundle as opening


class Page173OpeningTest(unittest.TestCase):
    def test_bundle_and_publication_boundaries(self):
        raw = opening.build_bundle()
        self.assertEqual(raw, json.loads(opening.OUTPUT.read_bytes()))
        bundle = EvidenceBundle.model_validate(raw)
        self.assertEqual(len({a.person_id for a in bundle.research_attempts}), 12)
        immediate, = [a for a in bundle.affiliations if a.immediate_pre_oss]
        self.assertEqual((immediate.person_id, immediate.relationship_type, immediate.pre_oss_temporal_basis),
                         (opening.IRVING, "government_assignment", "explicit_immediate"))
        band, = [a for a in bundle.affiliations if a.person_id == opening.RICHARD]
        self.assertEqual((band.relationship_type, band.organization_name_as_found), ("professional_affiliation", "Goldman Band"))
        laird = [a for a in bundle.affiliations if a.person_id == opening.LAIRD]
        self.assertEqual(len(laird), 3)
        self.assertTrue(all(a.relationship_type == "employment" and not a.last_civilian_pre_service for a in laird))
        army_people = {r[1] for r in opening.ARMY}
        army = [a for a in bundle.affiliations if a.person_id in army_people]
        self.assertEqual(len(army), 9)
        self.assertTrue(all(a.relationship_type in {"unknown", "student"} and a.claim_confidence == "medium"
                            and not a.organization_key for a in army))
        with opening.DECISIONS.open(encoding="utf-8", newline="") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual(len(decisions), 11)
        self.assertTrue(all(row["decision"] == "accepted" for row in decisions))
