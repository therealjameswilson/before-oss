"""Box 641: early employment and evidence that must not become employment."""
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1377_box641_closeout import (
    JACK, OUT, RHETTS, RHULE, RIBARICH, ROWS, WIL,
)


class Box641Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.ids={100*int(a.key.split("-")[2])+int(a.key.rsplit("-",1)[1]):a.person_id
                 for a in cls.bundle.research_attempts}

    def at(self,field,k):
        return [x for x in getattr(self.bundle,field) if x.person_id==self.ids[k]]

    def test_scope_and_unattributed_namesakes(self):
        self.assertEqual(set(ROWS),set(range(38931,38947))|set(range(39001,39016)))
        self.assertEqual(set(ROWS),set(self.ids))
        self.assertEqual(len(set(self.ids.values())),31)
        for row in (38942,39012,RIBARICH,39014):
            self.assertFalse(self.at("affiliations",row))
        self.assertNotEqual(self.ids[39012],self.ids[RIBARICH])
        self.assertEqual(self.at("person_updates",39014)[0].research_status,"conflicting_sources")

    def test_rhetts_labor_title_and_separate_education(self):
        roles=self.at("affiliations",RHETTS)
        labor,=[a for a in roles if a.role_title=="Associate Solicitor of Labor"]
        self.assertEqual((labor.organization_name_as_found,labor.claim_confidence,labor.relationship_type),
                         ("Department of Labor","high","employment"))
        self.assertFalse(labor.immediate_pre_oss or labor.last_civilian_pre_service)
        c,=[x for x in self.at("claims",RHETTS) if x.affiliation_key==labor.key]
        self.assertEqual({s.source_key.split("-")[-1] for s in c.sources},
                         {"register39","register40","batashoe","truman"})
        self.assertEqual({a.organization_name_as_found for a in roles if a.relationship_type=="student"},
                         {"Harvard Law School","Dartmouth College"})
        self.assertFalse(any("Rifle" in (a.organization_name_as_found or "") for a in roles))
        navy,=[a for a in roles if a.relationship_type=="military_assignment"]
        self.assertFalse(navy.immediate_pre_oss)
        self.assertEqual(navy.pre_oss_temporal_basis,"temporal_relation_uncertain")

    def test_rhule_earlier_sports_do_not_define_last_employer(self):
        wrestling,basketball=self.at("affiliations",RHULE)
        self.assertEqual((wrestling.role_title,wrestling.employer_name_status),
                         ("Professional wrestler","unnamed"))
        self.assertEqual((basketball.organization_name_as_found,basketball.relationship_type,basketball.claim_confidence),
                         ("New York Shamrocks","professional_affiliation","medium"))
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in (wrestling,basketball)))

    def test_riback_families_not_crossed_and_reserve_not_activated(self):
        army,school=self.at("affiliations",JACK)
        self.assertEqual(army.start_date,"1943-06-07")
        self.assertEqual((school.relationship_type,school.organization_name_as_found),
                         ("student","University of Oregon"))
        self.assertFalse(school.immediate_pre_oss or school.last_civilian_pre_service)
        reserve,actors=self.at("affiliations",WIL)
        self.assertEqual(reserve.start_date,"1942-08-10")
        self.assertIn("activation unknown",reserve.role_title)
        self.assertIsNone(actors.organization_name_as_found)
        self.assertFalse(any("oregon" in (a.organization_key or "") for a in (reserve,actors)))
