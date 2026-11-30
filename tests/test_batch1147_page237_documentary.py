import csv
import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1147_jourden_navy import OUT as JOURDEN_OUT, PID, build as build_jourden
from scripts.generate_batch1147_page237_documentary import DECISIONS, OUT, build


class Page237DocumentaryChecks(unittest.TestCase):
    def test_held_identity_leads_cannot_produce_employers(self):
        bundle, decisions = build()
        self.assertEqual(json.loads(OUT.read_text()), bundle)
        validated = EvidenceBundle.model_validate(bundle)
        self.assertEqual(len({a.person_id for a in validated.research_attempts}), 15)
        self.assertTrue(all(a.attempt_number == 1 for a in validated.research_attempts))
        self.assertEqual([d[1] for d in decisions].count("accepted"), 5)
        self.assertEqual([d[1] for d in decisions].count("probable"), 4)
        with DECISIONS.open(newline="", encoding="utf-8") as f:
            self.assertEqual([r["target_id"] for r in csv.DictReader(f)], [d[0] for d in decisions])
        self.assertEqual(len(validated.affiliations), 5)
        held = {p.person_id for p in validated.person_updates if p.identity_status != "high_confidence"}
        self.assertFalse(held & {a.person_id for a in validated.affiliations})
        for affiliation in validated.affiliations:
            self.assertIsNone(affiliation.organization_key)
            self.assertFalse(affiliation.immediate_pre_oss or affiliation.last_civilian_pre_service)
            self.assertEqual(affiliation.claim_confidence, "medium")
            self.assertEqual(affiliation.pre_oss_temporal_basis, "temporal_relation_uncertain")
        student, = [a for a in validated.affiliations if a.relationship_type == "student"]
        self.assertIsNone(student.occupation)

    def test_jourden_keeps_decree_date_separate_from_enlistment(self):
        bundle = build_jourden()
        self.assertEqual(json.loads(JOURDEN_OUT.read_text()), bundle)
        validated = EvidenceBundle.model_validate(bundle)
        self.assertEqual(validated.person_updates[0].person_id, PID)
        self.assertEqual(validated.person_updates[0].research_status, "needs_temporal_review")
        self.assertIsNone(validated.person_updates[0].commissioned_officer)
        earlier = [a for a in validated.affiliations if a.claim_confidence == "high"]
        self.assertEqual([a.start_date for a in earlier], ["1940", "1941"])
        fnfl, = [a for a in validated.affiliations if a.claim_confidence == "medium"]
        self.assertIsNone(fnfl.start_date)
        for affiliation in validated.affiliations:
            self.assertEqual(affiliation.relationship_type, "military_assignment")
            self.assertFalse(affiliation.immediate_pre_oss or affiliation.last_civilian_pre_service)
        claim, = [c for c in validated.claims if c.claim_confidence == "medium"]
        self.assertIn("Decree 366, not his signature", claim.temporal_assessment)
        self.assertTrue(any(r.source_key.endswith("-certificate") and r.support_type == "context_only" for r in claim.sources))
