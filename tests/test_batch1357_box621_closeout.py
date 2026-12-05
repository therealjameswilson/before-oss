"""Box 621 state, chronology, identity, and organization regression checks."""
from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1357_box621_closeout import ARMY, BANK_ID, BANK_KEY, EDGAR, HERBERT, KATE, NANCY, OUT


class Box621Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.people = {int(a.key.rsplit("-",1)[-1]):a.person_id for a in cls.bundle.research_attempts}

    def roles(self,row):
        return [a for a in self.bundle.affiliations if a.person_id==self.people[row]]

    def test_batch_covers_23_distinct_filings(self):
        self.assertEqual(set(range(2,25)),set(self.people))
        self.assertEqual(23,len(set(self.people.values())))
        self.assertEqual(Counter(high=3,medium=15),Counter(c.claim_confidence for c in self.bundle.claims))
        self.assertEqual({a.key for a in self.bundle.affiliations},{c.affiliation_key for c in self.bundle.claims})

    def test_disputed_spellings_and_unlinked_candidates_have_no_roles(self):
        updates = {u.person_id:u for u in self.bundle.person_updates}
        for row,status in ((EDGAR,"conflicting"),(NANCY,"ambiguous"),
                           (6,"unresolved"),(10,"unresolved"),(19,"unresolved"),(21,"unresolved")):
            self.assertEqual(status,updates[self.people[row]].identity_status)
            self.assertEqual([],self.roles(row))

    def test_codes_do_not_create_employers_and_unknown_code_stays_unpublished(self):
        for row,(_,_,entry_date,_,label,_) in ARMY.items():
            entry,*groups = self.roles(row)
            self.assertEqual(entry_date,entry.start_date)
            self.assertEqual("documented_prewar" if row==3 else "temporal_relation_uncertain",entry.pre_oss_temporal_basis)
            self.assertEqual("military_assignment",entry.relationship_type)
            self.assertEqual(bool(label),bool(groups))
            if label:
                group, = groups
                self.assertIn(label,group.role_title)
                self.assertEqual("unknown",group.relationship_type)
                self.assertIsNone(group.organization_key)
            self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in self.roles(row)))

    def test_berkeley_is_education_not_employment(self):
        role, = self.roles(KATE)
        self.assertEqual(("student","1931","University of California, Berkeley"),
                         (role.relationship_type,role.end_date,role.organization_name_as_found))

    def test_chicago_union_trust_is_not_the_dc_bank_or_first_national(self):
        union_role,first_national = self.roles(HERBERT)
        self.assertEqual(("Union Trust Company","Advertising manager"),(union_role.organization_name_as_found,union_role.role_title))
        self.assertEqual(BANK_KEY,first_national.key)
        self.assertNotEqual(union_role.organization_key,first_national.organization_key)
        org = next(o for o in self.bundle.organizations if o.key==union_role.organization_key)
        self.assertEqual(("Chicago","Illinois",BANK_ID),(org.city,org.state_or_region,org.successor_organization_id))
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service for a in self.roles(HERBERT)))
        self.assertIsNone(union_role.start_date)
        self.assertIsNone(union_role.end_date)
        self.assertIn("March 1930",first_national.date_precision)
