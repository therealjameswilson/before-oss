from collections import Counter
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1289_box550_recheck import CARDS, CASES, MIS, OUT, SCHOOL


class Box550ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = EvidenceBundle.model_validate_json(OUT.read_text(encoding="utf-8"))
        cls.attempts = {(int(a.key.split("-")[1][1:]), int(a.key.rsplit("-", 1)[-1])): a
                        for a in cls.bundle.research_attempts}
        cls.people = {p.person_id:p for p in cls.bundle.person_updates}

    def pid(self, row, page=337):
        return self.attempts[page,row].person_id

    def test_dispositions_and_continuity(self):
        self.assertEqual(CARDS.keys() | CASES.keys(), self.attempts.keys())
        self.assertEqual(Counter({2:24,4:3}), Counter(a.attempt_number for a in self.attempts.values()))
        self.assertEqual(Counter(requires_archival_review=13, needs_identity_review=6,
                                 needs_temporal_review=2, occupation_only_found=6),
                         Counter(p.research_status for p in self.people.values()))
        self.assertTrue(all(p.personnel_file_reviewed is None for p in self.people.values()))
        self.assertIn("rank field contains a number", self.people[self.pid(45,336)].identity_evidence)
        self.assertEqual("probable", self.people[self.pid(21)].identity_status)

    def test_exact_mis_matches_without_inferred_oss_sequence(self):
        orgs = {o.key:o.organization_id for o in self.bundle.organizations}
        school = {a.person_id:a for a in self.bundle.affiliations if orgs.get(a.organization_key) == SCHOOL}
        self.assertEqual({self.pid(23),self.pid(25)}, school.keys())
        self.assertEqual(("Camp Savage","Fort Snelling"), (school[self.pid(23)].city,school[self.pid(25)].city))
        sources = {s.key:s.stable_url for s in self.bundle.sources}
        for row, image, notation in ((23,116,"Sav43-07"),(25,117,"Snel44-08")):
            a = school[self.pid(row)]
            self.assertEqual("confirmed", a.identity_confidence)
            self.assertEqual("temporal_relation_uncertain", a.pre_oss_temporal_basis)
            self.assertIn(notation, a.date_precision)
            self.assertIsNone(a.start_date)
            self.assertIsNone(a.end_date)
            claim, = [c for c in self.bundle.claims if c.affiliation_key == a.key]
            self.assertIn(f"{MIS}#page={image}", {sources[s.source_key] for s in claim.sources if s.support_type=="supports"})
        self.assertIn("different protected reference", self.people[self.pid(18)].identity_evidence)

    def test_one_earlier_enlistment_not_employment(self):
        self.assertEqual(11, len(self.bundle.claims))
        earlier, = [a for a in self.bundle.affiliations if a.relationship_type=="military_assignment"
                    and a.pre_oss_temporal_basis=="documented_prewar"]
        self.assertEqual(self.pid(25), earlier.person_id)
        self.assertEqual("1941-08-18", earlier.start_date)
        categories = [a for a in self.bundle.affiliations if a.organization_key is None]
        self.assertEqual(8, len(categories))
        self.assertEqual(self.pid(2), next(a.person_id for a in categories if a.relationship_type=="student"))
        self.assertTrue(all(a.organization_name_as_found is None and a.publication_status=="publish_qualified" for a in categories))
        self.assertTrue(all(not (a.immediate_pre_oss or a.last_civilian_pre_service) for a in self.bundle.affiliations))
