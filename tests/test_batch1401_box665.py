"""Keep Box 665's affiliations, unnamed jobs and possible duplicates distinct."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1401_box665_closeout import CARDS, ERYL, JACK, OUT, RODD, ROWS, RUBY, RUDD, RUDDOCK, SHARED_REVIEW_GROUP


class Box665Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids = {tuple(map(int,a.key.split("-")[-2:])):a.person_id for a in cls.data.research_attempts}

    def at(self, field, case):
        return [v for v in getattr(self.data,field) if v.person_id == self.ids[case]]

    def test_dated_london_roles_do_not_create_named_employers(self):
        six=self.at("affiliations",ERYL)
        self.assertEqual(len(six),6)
        self.assertEqual(sum(a.relationship_type=="student" for a in six),2)
        self.assertEqual(sum(a.employer_name_status=="unnamed" for a in six),3)
        self.assertTrue(all(a.organization_key is None for a in six if a.employer_name_status=="unnamed"))
        self.assertTrue(all(not (a.immediate_pre_oss or a.last_civilian_pre_service) for a in six))
        self.assertEqual(self.at("person_updates",ERYL)[0].identity_status,"confirmed")

    def test_all_index_rows_and_shared_field_dispute_are_preserved(self):
        self.assertEqual(set(self.ids),set(ROWS)|{RODD})
        self.assertEqual(len(set(self.ids.values())),23)
        updates = {u.person_id for u in self.data.person_updates if u.possible_duplicate_group == SHARED_REVIEW_GROUP}
        self.assertEqual(updates,{self.ids[RUDD],self.ids[RODD]})
        self.assertEqual(self.at("affiliations",RUDD),[])
        claim,=self.at("claims",RUDD)
        self.assertEqual(claim.publication_status,"conflicting")
        self.assertTrue(any(s.source_key.endswith("peer") for s in claim.sources))

    def test_uncertain_army_sequence_and_undecoded_occupation(self):
        for case in CARDS:
            army,*civilian=self.at("affiliations",case)
            self.assertFalse(army.immediate_pre_oss)
            self.assertEqual(army.pre_oss_temporal_basis,"temporal_relation_uncertain")
            if case==RUBY:
                self.assertFalse(civilian)
            else:
                self.assertIsNone(civilian[0].organization_key)

    def test_employment_dates_and_roles_are_not_extended_by_analogy(self):
        harvard,mutual,station=self.at("affiliations",RUDDOCK)
        self.assertEqual(harvard.relationship_type,"student")
        self.assertIsNone(mutual.end_date)
        self.assertIsNone(station.end_date)
        self.assertFalse(mutual.immediate_pre_oss or station.last_civilian_pre_service)
        school,employer=self.at("affiliations",JACK)
        self.assertEqual(school.relationship_type,"student")
        self.assertTrue(employer.last_civilian_pre_service)
        self.assertIsNone(employer.role_title)
