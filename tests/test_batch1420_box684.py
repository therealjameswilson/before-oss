"""Check that Box 684 preserves source rows and does not fabricate handoffs."""
import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1420_box684_closeout import (
    ARMY_ROLES, CODES, DECISIONS, LITERAL, OUT, PRINTED_NOTES, ROWS, review_rows, roles,
)


class Batch1420Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_coverage_boundaries_and_common_name_leads(self):
        self.assertEqual({(412,r) for r in range(43,47)} | {(413,r) for r in range(1,28)}, set(ROWS))
        self.assertEqual(PRINTED_NOTES, {(413,2):"ASN is n",(413,12):"Consulta"})
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}), 31)
        self.assertEqual((LITERAL[7],LITERAL[21]), (2,16))
        self.assertEqual((ROWS[(413,7)][0],ROWS[(413,21)][0]), ("Robert C Schmid", "Robert C Schmidt"))
        for pos in ((412,45),(413,3),(413,7),(413,10),(413,18),(413,20),(413,21),(413,22),(413,23)):
            self.assertFalse(roles(*pos))

    def test_protected_matches_and_categories_remain_narrow(self):
        self.assertEqual((len(ARMY_ROLES),len(CODES)), (11,8))
        for pos in ARMY_ROLES:
            entry,*occupation=roles(*pos)
            self.assertFalse(entry["immediate"])
            for record in occupation:
                self.assertEqual((record["kind"],record["org"],record["grade"]), ("unknown",None,"medium"))
                self.assertFalse(record["last"])
        self.assertEqual(roles(413,4)[0]["role"],"Enlisted Reserve Corps intake")
        self.assertIn("H. W. Schlickenmaier",ROWS[(412,44)][7])
        self.assertEqual(ROWS[(413,6)][7],["Joseph L. Schmid Jr."])

    def test_earlier_roles_and_transfer_corrections(self):
        bern,= (a for a in self.bundle.affiliations if a.key=="bernadotte-schmitt-chicago-b847")
        self.assertEqual((bern.relationship_type,bern.start_date,bern.end_date),("employment","1924","1946"))
        self.assertFalse(bern.immediate_pre_oss or bern.last_civilian_pre_service)
        self.assertEqual({r["kind"] for r in roles(413,24)},{"employment","professional_affiliation","military_assignment"})
        self.assertEqual(roles(413,8)[0]["kind"], "student")
        self.assertEqual(roles(413,2)[0]["grade"], "medium")
        schley,= (a for a in self.bundle.affiliations if a.key=="reeve-schley-army-cavalry-b845")
        self.assertIsNone(schley.start_date)
        with DECISIONS.open(encoding="utf-8",newline="") as handle:
            self.assertEqual([tuple(line) for line in list(csv.reader(handle))[1:]],review_rows())
