"""Box 710 documented occupations and deliberately unresolved sequence."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1446_box710_closeout import CARDS, OUT, ROWS, WITHHELD, roles


class Batch1446Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))

    def test_a_saved_review_for_every_filing(self):
        self.assertEqual(set(ROWS),set(range(9,37)))
        self.assertEqual(len({a.person_id for a in self.bundle.research_attempts}),28)
        self.assertEqual(len(CARDS),7)

    def test_no_card_chronology_for_disagreements_or_organizational_entry(self):
        self.assertTrue(all(not roles(r) for r in WITHHELD.keys() | {30}))
        self.assertFalse(roles(27))

    def test_source_codebook_and_record_dates_are_kept_distinct(self):
        army,student = roles(14)
        self.assertEqual(army["start"],"1943-07-22")
        self.assertEqual(student["kind"],"student")
        self.assertIsNone(student["org"])
        self.assertEqual(student["support"],("army","code304"))
        self.assertEqual(roles(19)[0]["basis"],"documented_prewar")
        self.assertEqual(roles(36)[0]["basis"],"temporal_relation_uncertain")
        self.assertIn("automobile manufacturing",roles(36)[1]["role"])

    def test_siegel_roles_do_not_set_a_transfer_or_an_employment_from_school(self):
        ccny,study,restaurant,taxi,ociaa = roles(18)
        self.assertEqual(ccny["kind"],"student")
        self.assertEqual(study["kind"],"professional_affiliation")
        self.assertEqual(restaurant["field"],"unnamed")
        self.assertIsNone(taxi["org"])
        self.assertEqual(ociaa["kind"],"government_assignment")
        self.assertEqual(ociaa["basis"],"temporal_relation_uncertain")
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in self.bundle.affiliations))

    def test_siffredi_does_not_inherit_a_finding_aid_alias(self):
        update, = (x for x in self.bundle.person_updates if x.person_id=="f5f6a5d2-2953-5528-b1b5-dbda6ede2d6f")
        self.assertEqual(update.identity_status,"probable")
        self.assertIsNone(update.name_variants)
