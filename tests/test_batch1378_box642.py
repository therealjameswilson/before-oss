"""Box 642 source boundaries and sequencing of documented affiliations."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1378_box642_closeout import OUT, RICHARDS, ROWS


class Box642Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids = {100*int(a.key.split("-")[2])+int(a.key.rsplit("-",1)[1]): a.person_id
                   for a in cls.bundle.research_attempts}

    def at(self, field, row):
        return [x for x in getattr(self.bundle,field) if x.person_id == self.ids[row]]

    def test_scope_and_held_cards(self):
        self.assertEqual(set(ROWS),set(range(39016,39047))|{39101})
        self.assertEqual(set(ROWS),set(self.ids))
        self.assertEqual(len(set(self.ids.values())),32)
        for k in (39020,39029,39036,39039):
            self.assertFalse(self.at("affiliations",k))
        self.assertEqual(self.at("person_updates",39029)[0].research_status,"conflicting_sources")

    def test_immediate_government_assignment_is_not_civilian_employer(self):
        roles = self.at("affiliations",RICHARDS)
        coi, = [a for a in roles if a.immediate_pre_oss]
        pine, = [a for a in roles if a.last_civilian_pre_service]
        self.assertEqual((coi.role_title,coi.relationship_type,coi.pre_oss_temporal_basis),
                         ("Deputy Coordinator","government_assignment","strongly_date_bounded"))
        self.assertEqual((pine.organization_name_as_found,pine.relationship_type,pine.end_date),
                         ("Hawaiian Pineapple Company","employment",None))
        immediate = [c for c in self.at("claims",RICHARDS) if c.claim_type=="immediate_pre_oss_affiliation"]
        self.assertEqual({(c.affiliation_key,c.publication_status) for c in immediate},
                         {(coi.key,"published"),(pine.key,"rejected")})
        last, = [c for c in self.at("claims",RICHARDS) if c.claim_type=="last_civilian_pre_service"]
        self.assertTrue(any(s.source_key.endswith("-fbi") for s in last.sources))

    def test_corporate_office_ranch_and_school_are_not_jobs(self):
        roles = self.at("affiliations",RICHARDS)
        hotel, = [a for a in roles if a.role_title=="Treasurer"]
        ranch, = [a for a in roles if a.role_title=="Co-founder and financial backer"]
        school, = [a for a in roles if a.relationship_type=="student"]
        self.assertEqual(hotel.relationship_type,"professional_affiliation")
        self.assertEqual(ranch.relationship_type,"professional_affiliation")
        self.assertEqual((hotel.start_date,hotel.end_date),(None,None))
        self.assertEqual((school.organization_name_as_found,school.end_date),("Wesleyan University","1915"))

    def test_dates_and_codes_do_not_name_employers(self):
        for k, date in ((39018,"1942-06-05"),(39033,"1940-09-21")):
            army, = [a for a in self.at("affiliations",k) if a.relationship_type=="military_assignment"]
            self.assertEqual((army.start_date,army.pre_oss_temporal_basis),(date,"documented_prewar"))
            self.assertFalse(army.immediate_pre_oss)
        for k in (39041,39043):
            reserve, code = self.at("affiliations",k)
            self.assertIn("activation unknown",reserve.role_title)
            self.assertEqual(code.claim_confidence,"medium")
            self.assertIsNone(code.organization_name_as_found)
            self.assertIsNone(code.employer_name_status)
        self.assertEqual(len(self.at("affiliations",39033)),1)
