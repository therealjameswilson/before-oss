import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1481_box745_closeout import OCCS, OUT, P


class Box745ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bundle = EvidenceBundle.model_validate(json.loads(OUT.read_text()))
        cls.aff = {a.key: a for a in bundle.affiliations}
        cls.claim = {c.key: c for c in bundle.claims}
        cls.source = {s.key: s for s in bundle.sources}
        cls.attempt = {a.key: a for a in bundle.research_attempts}
        cls.update = {u.person_id: u for u in bundle.person_updates}

    def pid(self, p, r):
        return self.attempt[P+f"p{p}-attempt-{r}"].person_id

    def test_source_scope_and_no_identity_inheritance(self):
        self.assertEqual(set(self.attempt), {
            *(P+f"p447-attempt-{r}" for r in range(43,47)),
            *(P+f"p448-attempt-{r}" for r in range(1,23)),
        })
        self.assertEqual(len(self.update),26)
        ids = {self.pid(448,r) for r in (6,12,13,19,22)}
        self.assertFalse(ids.intersection(a.person_id for a in self.aff.values()))
        steuber = self.update[self.pid(448,6)]
        self.assertEqual((steuber.identity_status,steuber.research_status),("conflicting","conflicting_sources"))
        self.assertEqual(self.attempt[P+"p448-attempt-22"].attempt_number,18)

    def test_pillsbury_work_remains_separate_from_the_standard_oil_client(self):
        oil = self.aff["harley-stevens-standard-oil-b915"]
        self.assertEqual((oil.relationship_type,oil.claim_confidence,oil.publication_status),
                         ("professional_affiliation","medium","publish_qualified"))
        self.assertFalse(oil.immediate_pre_oss or oil.last_civilian_pre_service)
        self.assertEqual(self.claim["last-civilian-harley-stevens-standard-oil-b915"].publication_status,"rejected")
        self.assertEqual(self.source[P+"p448-frus"].publication_record_date,"1951-04-09")
        firm = self.aff["harley-stevens-pillsbury-b915"]
        self.assertEqual((firm.relationship_type,firm.claim_confidence),("employment","high"))
        self.assertFalse(firm.immediate_pre_oss or firm.last_civilian_pre_service)

    def test_army_intake_does_not_date_education_or_civilian_work(self):
        for (page,row),(stem,batch,kind) in OCCS.items():
            role=self.aff[P+f"p{page}-{row}-1"]
            self.assertEqual(role.relationship_type,"military_assignment")
            self.assertFalse(role.immediate_pre_oss or role.last_civilian_pre_service)
            self.assertIsNotNone(role.start_date)
            earlier=self.aff[f"{stem}-occupation-b{batch}"]
            self.assertIsNone(earlier.end_date)
            self.assertEqual(earlier.relationship_type,kind)
        self.assertEqual(self.aff[P+"p447-43-1"].role_title,"Enlisted Reserve Corps intake")
