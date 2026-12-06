"""Guard Box 662's date boundaries, civilian categories, and possible duplicates."""

import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1398_box662_closeout import (
    CARDS, DOCTOR, GROUP, LAWRENCE, NEIGHBOR, OUT, ROBERT, STEPHEN, TOVIO, WALT,
)


class Box662Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids = {int(a.key.rsplit("-",1)[1]):a.person_id for a in cls.bundle.research_attempts if a.person_id!=NEIGHBOR}

    def at(self, values, row):
        return [x for x in getattr(self.bundle,values) if x.person_id==self.ids[row]]

    def test_keeps_both_stephen_filings_linked_only_as_review_candidates(self):
        self.assertEqual(set(self.ids),set(range(16,36)))
        self.assertEqual(len(self.bundle.research_attempts),21)
        self.assertEqual(len({v.person_id for v in self.bundle.person_updates}),21)
        group = {u.person_id:u for u in self.bundle.person_updates if u.possible_duplicate_group==GROUP}
        self.assertEqual(set(group),{NEIGHBOR,self.ids[STEPHEN]})
        self.assertEqual(group[NEIGHBOR].identity_status,"unresolved")
        self.assertEqual(group[self.ids[STEPHEN]].identity_status,"high_confidence")
        self.assertFalse(any(a.person_id==NEIGHBOR for a in self.bundle.affiliations))
        army,category = self.at("affiliations",STEPHEN)
        self.assertEqual(army.start_date,"1941-01-16")
        self.assertIsNone(category.organization_key)
        self.assertIsNone(category.employer_name_status)

    def test_different_date_sources_do_not_invent_last_postings(self):
        schools = self.at("affiliations",WALT)
        self.assertEqual([a.relationship_type for a in schools],["student","student","student","employment"])
        self.assertTrue(schools[-1].last_civilian_pre_service)
        self.assertFalse(schools[-1].immediate_pre_oss)
        self.assertIsNone(schools[-1].end_date)
        vancouver,panama = [a for a in self.at("affiliations",ROBERT) if a.relationship_type=="government_assignment"]
        self.assertEqual((vancouver.role_title,vancouver.start_date),("Vice consul, Vancouver","1940"))
        self.assertEqual((panama.start_date,panama.country,panama.pre_oss_temporal_basis),(None,"Panama","temporal_relation_uncertain"))
        self.assertTrue(all(not (a.immediate_pre_oss or a.last_civilian_pre_service) for a in [vancouver,panama]))
        m, = self.at("affiliations",DOCTOR)
        self.assertEqual((m.organization_name_as_found,m.relationship_type),("University of Nebraska College of Medicine","student"))
        self.assertFalse(m.last_civilian_pre_service)
        self.assertIsNone(m.end_date)

    def test_army_categories_are_not_employers_and_conflicts_are_not_roles(self):
        for row in CARDS:
            army,category = self.at("affiliations",row)
            self.assertFalse(army.immediate_pre_oss)
            self.assertIsNone(category.organization_key)
            self.assertIsNone(category.employer_name_status)
        for row in (LAWRENCE,TOVIO):
            self.assertEqual(self.at("affiliations",row),[])
            conflict, = self.at("claims",row)
            self.assertEqual(conflict.publication_status,"conflicting")
