import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1152_page242_opening import KA, KB, OUT, P, build


class Page242OpeningTests(unittest.TestCase):
    def test_katek_earlier_employment_is_distinct_from_disputed_transition(self):
        raw = build()
        self.assertEqual(raw, json.loads(OUT.read_text(encoding="utf-8")))
        bundle = EvidenceBundle.model_validate(raw)
        affiliations = {a.key: a for a in bundle.affiliations if a.person_id == KA}
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in affiliations.values()))
        self.assertEqual("high", affiliations[P + "morton-teaching"].claim_confidence)
        self.assertEqual("employment", affiliations[P + "morton-teaching"].relationship_type)
        self.assertEqual("medium", affiliations[P + "northwestern-teaching"].claim_confidence)
        self.assertEqual("student", affiliations[P + "northwestern-study"].relationship_type)
        self.assertEqual("professional_affiliation", affiliations[P + "federation"].relationship_type)
        review, = [c for c in bundle.claims if c.person_id == KA and c.claim_confidence == "conflicting"]
        self.assertEqual("conflicting", review.publication_status)
        self.assertEqual("immediate_pre_oss_affiliation", review.claim_type)
        self.assertEqual({"zacek": "supports", "lukes": "contradicts"}, {
            s.source_key.removeprefix(P): s.support_type for s in review.sources if s.support_type != "context_only"
        })

    def test_kattenburg_campus_study_does_not_enter_employer_totals(self):
        bundle = EvidenceBundle.model_validate(build())
        affiliations = [a for a in bundle.affiliations if a.person_id == KB]
        self.assertCountEqual(["military_assignment", "student", "student"], [a.relationship_type for a in affiliations])
        pathway, = [a for a in affiliations if a.immediate_pre_oss]
        self.assertEqual("explicit_immediate", pathway.pre_oss_temporal_basis)
        self.assertIsNone(pathway.start_date)
        self.assertFalse(any(a.last_civilian_pre_service or a.employer_name_status for a in affiliations))
        self.assertEqual({KA, KB}, {a.person_id for a in bundle.research_attempts if a.attempt_number == 1})
