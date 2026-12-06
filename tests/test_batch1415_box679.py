"""Box 679 evidence and separation of sport, service, and employers."""

import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1415_box679_closeout import OUT, ROWS, roles


class Batch1415Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = json.loads(OUT.read_text())
        EvidenceBundle.model_validate(cls.bundle)
        cls.affiliations = {a["key"]:a for a in cls.bundle["affiliations"]}

    def test_printed_coverage_and_note_assignment(self):
        self.assertEqual(set(ROWS), {(409,45),(409,46)} | {(410,r) for r in range(1,28)})
        self.assertEqual(len({a["person_id"] for a in self.bundle["research_attempts"]}),29)
        self.assertIn("note belongs to this row",ROWS[(410,23)][7])
        self.assertIn("printed row has no Hollas note",ROWS[(410,22)][7])
        self.assertIsNone(ROWS[(410,23)][6])

    def test_earlier_professional_contract_not_college_employment(self):
        student,bears = roles(410,26)
        self.assertEqual(student["kind"],"student")
        self.assertEqual(bears["kind"],"employment")
        self.assertEqual(bears["start"],"1930-11-22")
        self.assertEqual(tuple(bears["support"]),("ap","nfl"))
        self.assertFalse(bears["last"])
        self.assertFalse(self.affiliations["joseph-savoldi-professional-wrestler"]["immediate_pre_oss"])

    def test_canal_geology_and_colby_are_not_overstated(self):
        job, = roles(410,12)
        self.assertEqual(job["field"],"unnamed")
        self.assertIsNone(job["org"])
        self.assertIn("later agency",job["timing"])
        colby=self.affiliations["carleton-savage-colby-b840"]
        self.assertFalse(colby["last_civilian_pre_service"] or colby["immediate_pre_oss"])
        self.assertIsNone(colby["end_date"])

    def test_intake_is_not_a_commission_or_activation(self):
        sauro, = roles(410,8)
        self.assertEqual(sauro["start"],"1941-03-10")
        self.assertIsNone(self.affiliations["peter-sauro-army-b840"]["start_date"])
        entry,occupation=roles(410,16)
        self.assertIn("reserve",entry["timing"])
        self.assertIsNone(occupation["org"])
        self.assertFalse(roles(410,19))
        self.assertFalse(roles(410,27))
