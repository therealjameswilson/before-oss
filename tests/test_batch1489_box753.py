import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1489_box753_closeout import OCCS, OUT, P


class Box753ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b = EvidenceBundle.model_validate(json.loads(OUT.read_text()))
        cls.aff = {x.key: x for x in b.affiliations}
        cls.claim = {x.key: x for x in b.claims}
        cls.source = {x.key: x for x in b.sources}
        cls.attempt = {x.key: x for x in b.research_attempts}

    def person(self, p, r):
        return self.attempt[P + f"p{p}-attempt-{r}"].person_id

    def test_library_staff_role_distinct_from_education_and_professional_office(self):
        self.assertEqual(len(self.attempt), 28)
        prefix = P + "p453-5-"
        work, study, office = (self.aff[prefix+str(n)] for n in (1, 2, 3))
        self.assertEqual((work.organization_name_as_found, work.claim_confidence),
                         ("Minneapolis Public Library", "high"))
        self.assertEqual(work.role_title, "Library staff member; grade unstated")
        self.assertEqual(study.relationship_type, "student")
        self.assertEqual(office.relationship_type, "professional_affiliation")
        self.assertFalse(work.immediate_pre_oss or work.last_civilian_pre_service)
        self.assertIsNone(work.end_date)
        c = self.claim[prefix+"1-claim"]
        self.assertTrue(any(self.source[s.source_key].stable_url.endswith("Bulletin_1941.pdf#page=93")
                            for s in c.sources if s.support_type == "supports"))

    def test_strimenos_guard_entry_not_unnamed_cafe_or_final_unit(self):
        immediate = self.aff["theophanes-strimenos-alabama-guard-b924"]
        self.assertTrue(immediate.immediate_pre_oss)
        self.assertEqual(immediate.organization_name_as_found, "U.S. Army")
        early = self.aff[P+"p452-46-1"]
        self.assertEqual(early.organization_name_as_found, "Alabama National Guard")
        self.assertFalse(early.immediate_pre_oss)
        cafe = self.aff["theophanes-strimenos-cafe-b924"]
        self.assertTrue(cafe.last_civilian_pre_service)
        self.assertEqual(cafe.employer_name_status, "unnamed")
        self.assertIsNone(cafe.end_date)

    def test_no_occupation_or_intake_leaks_to_second_strickland_or_strieff(self):
        self.assertNotEqual(self.person(452,41), self.person(452,42))
        self.assertNotEqual(self.person(452,32), self.person(452,44))
        self.assertFalse(any(a.person_id in {self.person(452,r) for r in (31,32,42,44)} for a in self.aff.values()))
        for stem, batch in OCCS.values():
            a = self.aff[f"{stem}-occupation-{batch}"]
            self.assertIsNone(a.end_date)
            self.assertIsNone(a.organization_name_as_found)
        self.assertIsNone(self.aff["anthony-strobl-disney-b925"].end_date)

    def test_qualified_records_preserve_box_disagreement_and_open_dates(self):
        c = self.claim["identity-stephen-streeter-b924"]
        self.assertIn("Box 752", c.match_notes)
        self.assertIn("Box 753", c.match_notes)
        self.assertEqual(c.publication_status, "publish_qualified")
        a = self.aff["birger-stromsheim-contractor-b925"]
        self.assertEqual(a.relationship_type,"unknown")
        self.assertIsNone(a.end_date)
        self.assertFalse(a.last_civilian_pre_service)
