"""Check Box 700 affiliations, source locators and duplicate boundaries."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1436_box700_closeout import CODES, OUT, ROWS, roles


class Batch1436Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_all_rows_and_unaccepted_numeric_conflict(self):
        self.assertEqual(set(ROWS),{(421,i) for i in range(43,47)}|{(422,i) for i in range(1,20)})
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),23)
        self.assertEqual(ROWS[(422,9)][0],ROWS[(422,10)][0])
        self.assertEqual(ROWS[(422,9)][2],"conflicting")
        self.assertFalse(roles((422,9)))
        self.assertEqual(roles((422,10))[1]["role"],"Clerks, general office")
        self.assertNotIn((422,19),CODES)

    def test_humble_citations_use_correct_physical_pages_and_no_false_end_date(self):
        a,=[a for a in self.bundle.affiliations if a.key=="lee-sharrar-humble-b863"]
        c,=[c for c in self.bundle.claims if c.key=="lee-sharrar-humble-employment-b863"]
        self.assertEqual((a.employer_name_status,a.end_date,a.last_civilian_pre_service),("named",None,False))
        self.assertEqual(c.claim_type,"other_pre_oss_affiliation")
        cited={s.source_key for s in c.sources if s.support_type=="supports"}
        locators={s.stable_url.rsplit("#",1)[-1] for s in self.bundle.sources if s.key in cited and "-humble-" in s.key}
        self.assertEqual(locators,{"page=51","page=92","page=26"})

    def test_doris_education_and_british_worksite_do_not_imply_employment(self):
        a,=[a for a in self.bundle.affiliations if a.person_id=="6cf300e3-bf39-5847-a2ab-50c7320d26cd"]
        self.assertEqual(a.key,"doris-sharrar-montgomery-blair-student")
        self.assertEqual((a.relationship_type,a.end_date,a.employer_name_status),("student","1940",None))
        squadron,worksite=roles((422,14))
        self.assertEqual((squadron["grade"],worksite["kind"],worksite["org"]),("medium","government_assignment",None))
        self.assertFalse(any(x["immediate"] or x["last"] for x in (squadron,worksite)))
