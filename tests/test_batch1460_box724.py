import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1460_box724_closeout import OUT, P, ROWS, roles


class Box724ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))

    def test_every_filing_plus_separate_correction(self):
        attempts={a.key:a for a in self.bundle.research_attempts}
        keys={f"{P}p{g}-attempt-{r}" for g,r in ROWS}
        self.assertEqual(len(keys),32)
        correction=f"{P}p434-box723-attempt-29"
        self.assertEqual(set(attempts),keys|{correction})
        self.assertEqual(len({a.person_id for a in attempts.values()}),33)
        self.assertEqual(attempts[correction].query_variant_type,"box723_source_attribution_correction")

    def test_lecture_is_dated_and_not_employment(self):
        lecture,=roles(435,10)
        self.assertEqual((lecture["kind"],lecture["start"],lecture["end"]),
                         ("professional_affiliation","1941-03-12","1941-03-12"))
        self.assertEqual(lecture["support"],("hipo17","hipo21"))
        self.assertFalse(lecture["immediate"] or lecture["last"])
        prior,=(a for a in self.bundle.affiliations if a.key=="nicol-smith-self-employed-travel-writer")
        self.assertIsNone(prior.organization_key)
        self.assertEqual(prior.relationship_type,"unknown")
        self.assertFalse(prior.immediate_pre_oss or prior.last_civilian_pre_service)
        claim,=(c for c in self.bundle.claims if c.key=="last-civilian-nicol-smith-self-employed-writer")
        self.assertEqual(claim.publication_status,"rejected")

    def test_distinct_namesakes_and_noble_date(self):
        for eligible,missing in ((2,3),(32,31),(33,27)):
            self.assertEqual(len(roles(435,eligible)),1)
            self.assertEqual(roles(435,missing),[])
        self.assertEqual(roles(435,11),[])
        noble,=(a for a in self.bundle.affiliations if a.key=="noble-m-smith-occupation-b890")
        self.assertIsNone(noble.start_date)
        self.assertIn("malformed",noble.date_precision)

    def test_student_categories_and_unverified_academic_match(self):
        wanted={"philip-j-smith-student-b890","ralph-l-smith-student-b890","robert-b-smith-row30-occupation-b891"}
        students=[a for a in self.bundle.affiliations if a.key in wanted]
        self.assertEqual(len(students),3)
        self.assertTrue(all(a.relationship_type=="student" and a.organization_key is None for a in students))
        marian,=(c for c in self.bundle.claims if c.key==P+"p434-marian-w-candidate")
        self.assertEqual(marian.publication_status,"withheld_low_confidence")
        self.assertFalse(any(a.person_id==marian.person_id for a in self.bundle.affiliations))
