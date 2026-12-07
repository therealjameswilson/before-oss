import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1482_box746_closeout import OCCS, OUT, P


class Box746ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text()))
        cls.aff = {a.key: a for a in bundle.affiliations}
        cls.claims = bundle.claims
        cls.attempt = {a.key: a for a in bundle.research_attempts}
        cls.update = {u.person_id: u for u in bundle.person_updates}

    def test_complete_box_and_unresolved_names_do_not_inherit_matches(self):
        self.assertEqual(set(self.attempt), {
            *(P+f"p448-attempt-{r}" for r in range(23, 47)),
            *(P+f"p449-attempt-{r}" for r in range(1, 7)),
        })
        self.assertEqual(len(self.update), 30)
        unresolved = {(448, 31), (448, 42), (449, 2), (449, 3)}
        ids = {self.attempt[P+f"p{p}-attempt-{r}"].person_id for p, r in unresolved}
        self.assertFalse(ids & {a.person_id for a in self.aff.values()})
        self.assertTrue(all(self.update[i].research_status == "needs_identity_review" for i in ids))

    def test_stewart_leave_dates_transition_not_resignation_or_reporting(self):
        job = self.aff[P+"p448-43-1"]
        self.assertEqual((job.relationship_type, job.claim_confidence), ("employment", "high"))
        self.assertTrue(job.immediate_pre_oss and job.last_civilian_pre_service)
        self.assertEqual((job.start_date, job.end_date), ("1923", None))
        claims = [c for c in self.claims if c.affiliation_key == job.key]
        self.assertTrue(any(P+"p448-board" in {s.source_key for s in c.sources} for c in claims))
        self.assertTrue(all("October 1, 1944" in c.temporal_assessment for c in claims))

    def test_reported_alberta_research_is_not_a_council_payroll_record(self):
        research = self.aff[P+"p448-43-2"]
        self.assertEqual((research.relationship_type, research.claim_confidence),
                         ("professional_affiliation", "medium"))
        self.assertIsNone(research.organization_key)
        self.assertFalse(research.immediate_pre_oss or research.last_civilian_pre_service)
        claim = next(c for c in self.claims if c.affiliation_key == research.key)
        self.assertIn("1921", claim.temporal_assessment)
        self.assertIn(P+"p448-ags-history", {s.source_key for s in claim.sources})

    def test_army_intake_is_neither_a_posting_nor_a_civilian_end_date(self):
        for (p, r), stem in OCCS.items():
            role = self.aff[P+f"p{p}-{r}-1"]
            self.assertEqual(role.relationship_type, "military_assignment")
            self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)
            earlier = self.aff[f"{stem}-occupation-b{916 if p == 448 else 917}"]
            self.assertIsNone(earlier.end_date)
        self.assertEqual(self.aff[P+"p448-36-2"].relationship_type, "student")
        ordnance = self.aff[P+"p448-36-3"]
        self.assertEqual((ordnance.relationship_type, ordnance.claim_confidence),
                         ("military_assignment", "medium"))
        self.assertFalse(ordnance.immediate_pre_oss)
