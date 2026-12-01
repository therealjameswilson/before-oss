from pathlib import Path
import csv
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1204_page144_army import CASES, HOLDS

RESEARCH = Path(__file__).resolve().parents[1] / "research"


def load(part):
    return EvidenceBundle.model_validate_json(
        (RESEARCH / f"evidence-page144-{part}_batch-1204_2026-12-01.json").read_text(encoding="utf-8")
    )


class Page144SecondPassTests(unittest.TestCase):
    def test_army_exact_hits_do_not_assign_jobs_to_ambiguous_or_conflicting_slots(self):
        data = load("army")
        attempts = {int(a.key.rsplit("-",1)[1]):a for a in data.research_attempts}
        self.assertEqual(len(attempts),17)
        self.assertEqual(attempts.keys(),CASES.keys())
        self.assertTrue(all(a.attempt_number == 2 and a.sources_reviewed > 0 for a in attempts.values()))
        self.assertEqual(len(data.claims),4)
        self.assertTrue({attempts[r].person_id for r in set(HOLDS) | {1}}.isdisjoint(c.person_id for c in data.claims))
        self.assertFalse(data.organizations)
        self.assertEqual([a.key for a in data.affiliations if a.relationship_type == "student"],
                         ["b1204-p144-army-23-category"])
        with (RESEARCH / "army_review_decisions_2026-12-01_batch1204_page144_army.csv").open(
                encoding="utf-8", newline="") as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual(len({d["target_id"] for d in decisions}),17)
        self.assertEqual(sum(d["decision"] == "accepted" for d in decisions),4)
        self.assertEqual(sum(d["decision"] == "plausible" for d in decisions),12)
        self.assertEqual(sum(d["decision"] == "rejected" for d in decisions),1)

    def test_spanish_order_names_two_distinct_candidates_and_no_exact_service_dates(self):
        data = load("documentary")
        self.assertEqual(len(data.research_attempts),5)
        high = [a for a in data.affiliations if a.claim_confidence == "high"]
        qualified = [a for a in data.affiliations if a.publication_status == "publish_qualified"]
        self.assertEqual([a.organization_name_as_found for a in high],["Lepanto","Alcaudón"])
        self.assertEqual([a.organization_name_as_found for a in qualified],["A. Antequera","Pilar",None])
        self.assertNotEqual(high[0].person_id,qualified[0].person_id)
        self.assertTrue(all(not (a.start_date or a.end_date or a.immediate_pre_oss or a.employer_name_status)
                            for a in data.affiliations))
        self.assertTrue(all(a.claim_confidence == "medium" and a.identity_confidence == "probable" for a in qualified))

    def test_service_education_and_civilian_work_are_distinct(self):
        data = load("service")
        self.assertEqual(len(data.person_updates),3)
        ferri_guidonia,ferri_spartaco,feun_army,feun_school = data.affiliations
        self.assertEqual(ferri_guidonia.relationship_type, "government_assignment")
        self.assertFalse(ferri_guidonia.immediate_pre_oss)
        self.assertTrue(ferri_spartaco.immediate_pre_oss)
        self.assertEqual((ferri_spartaco.identity_confidence,ferri_spartaco.claim_confidence),("probable","medium"))
        self.assertEqual((feun_army.start_date,feun_army.relationship_type,feun_army.claim_confidence),
                         ("1941-04-25","military_assignment","high"))
        self.assertEqual((feun_school.relationship_type,feun_school.claim_confidence),("student","medium"))
        self.assertTrue(all(a.employer_name_status is None and not a.last_civilian_pre_service for a in data.affiliations))
