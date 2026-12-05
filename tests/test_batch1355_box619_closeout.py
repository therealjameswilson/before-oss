"""Box 619 affiliation, date and filing safeguards."""
from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1355_box619_closeout import (
    ANAL, ARMY, EARLY, EARLY_ARMY, ERNEST, ERNEST_ROLE, FRANCIS, JOHN, OUT, ROGER, UNCERTAIN,
)


class Box619Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.by_row={int(a.key.rsplit("-",1)[-1]):a for a in cls.bundle.research_attempts}

    def roles(self,row):
        return [a for a in self.bundle.affiliations if a.person_id==self.by_row[row].person_id]

    def test_exact_noncontiguous_filing_scope_and_counts(self):
        self.assertEqual({*range(4,29),33},set(self.by_row))
        self.assertEqual(26,len({a.person_id for a in self.by_row.values()}))
        self.assertEqual(Counter(high=6,medium=19),Counter(c.claim_confidence for c in self.bundle.claims))

    def test_only_two_published_early_entries_and_no_reserve_activation_dates(self):
        for row,(_,day,_,label,_,layout) in ARMY.items():
            entry,category=self.roles(row)
            self.assertEqual(day,entry.start_date)
            self.assertEqual(EARLY if row in EARLY_ARMY else UNCERTAIN,entry.pre_oss_temporal_basis)
            self.assertFalse(entry.immediate_pre_oss or category.last_civilian_pre_service)
            self.assertIn(label,category.role_title)
            self.assertIsNone(category.organization_key)
            if layout=="enlisted_reserve_corps":
                self.assertIn("Reserve",entry.role_title)
                self.assertIn("activation",entry.research_notes)

    def test_conflicting_army_records_add_no_affiliation(self):
        for row in (ROGER,FRANCIS):
            self.assertEqual([],self.roles(row))
            u=next(u for u in self.bundle.person_updates if u.person_id==self.by_row[row].person_id)
            self.assertEqual("conflicting_sources",u.research_status)

    def test_ernest_earlier_roles_and_evidence_are_not_an_immediate_transfer(self):
        roles=self.roles(ERNEST)
        self.assertEqual({"government_assignment","employment","student"},{a.relationship_type for a in roles})
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in roles))
        role=next(a for a in roles if a.key==ERNEST_ROLE)
        self.assertIsNone(role.start_date)
        self.assertIsNone(role.end_date)
        self.assertIn("1937, 1938 and January 1940",role.date_precision)
        self.assertTrue(any(a.organization_name_as_found=="China Airways" and a.relationship_type=="employment" for a in roles))

    def test_college_is_not_employment_and_inaccessible_draft_lead_is_not_assigned(self):
        school,=self.roles(ANAL)
        self.assertEqual(("Barnard College","student","publish_qualified"),
            (school.organization_name_as_found,school.relationship_type,school.publication_status))
        self.assertIn("403",self.by_row[JOHN].last_error_redacted)
        self.assertNotIn("University of Chicago Library",{a.organization_name_as_found for a in self.roles(JOHN)})
        self.assertFalse(any("prevost-draft" in s.source_key for c in self.bundle.claims for s in c.sources))
