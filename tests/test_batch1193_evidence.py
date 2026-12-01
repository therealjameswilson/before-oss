"""Protect distinctions between cited early work, education and wartime chronology."""
from collections import Counter
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle

PATH = Path(__file__).resolve().parents[1] / "research/evidence-page283-documentary_batch-1193_2026-12-01.json"

def stage(name):
    return EvidenceBundle.model_validate_json(
        PATH.with_name(f"evidence-page283-{name}_batch-1193_2026-12-01.json").read_text(encoding="utf-8"))


class Page283DocumentaryTests(unittest.TestCase):
    def test_three_first_reviews_with_two_distinct_employers(self):
        bundle = EvidenceBundle.model_validate_json(PATH.read_text(encoding="utf-8"))
        self.assertEqual(Counter(a.attempt_number for a in bundle.research_attempts), {1:3})
        self.assertEqual(Counter(a.claim_confidence for a in bundle.affiliations), {"high":5})
        named = [item for item in bundle.affiliations if item.employer_name_status == "named"]
        self.assertEqual(len({a.person_id for a in named}), 2)
        self.assertTrue(all(a.relationship_type == "employment" for a in named))
        self.assertTrue(all(not a.immediate_pre_oss and not a.last_civilian_pre_service
                            for a in bundle.affiliations))

    def test_chicago_parent_is_distinct_and_postwar_oil_is_not_claimed(self):
        bundle = EvidenceBundle.model_validate_json(PATH.read_text(encoding="utf-8"))
        institute, = [o for o in bundle.organizations if "Oriental Institute" in o.canonical_name]
        chicago, = [o for o in bundle.organizations if o.canonical_name == "University of Chicago"]
        self.assertEqual(institute.parent_organization_id, chicago.organization_id)
        self.assertFalse(any("Atlantic Refining" in o.canonical_name for o in bundle.organizations))
        earlier, = [a for a in bundle.affiliations if a.organization_key == institute.key]
        self.assertIn("not before OSS", earlier.research_notes)

    def test_all_stages_review_44_distinct_first_attempts(self):
        bundles = [stage(n) for n in ("documentary","army","targets","closeout")]
        attempts = [a for b in bundles for a in b.research_attempts]
        self.assertEqual(Counter(a.attempt_number for a in attempts), {1:44})
        self.assertEqual(len({a.person_id for a in attempts}), 44)
        self.assertEqual(Counter(a.claim_confidence for b in bundles for a in b.affiliations),
                         {"high":11,"medium":7})
        with PATH.with_name("army_review_decisions_2026-12-01_batch1193_page283_army.csv").open(
            encoding="utf-8",newline=""
        ) as f:
            self.assertEqual(Counter(a["decision"] for a in csv.DictReader(f)),
                             {"accepted":9,"plausible":5,"rejected":2})

    def test_lossowski_records_remain_separate_and_work_does_not_transfer(self):
        b = stage("targets")
        pair = {int(a.key.rsplit("-",1)[1]):a for a in b.research_attempts
                if "Vincent Lossowski" in a.query_text}
        self.assertEqual(set(pair), {25,26})
        reviewed = [a for a in b.affiliations if a.person_id == pair[26].person_id]
        self.assertEqual({a.relationship_type for a in reviewed}, {"employment","military_assignment"})
        employer, = [a for a in reviewed if a.relationship_type == "employment"]
        self.assertEqual(employer.organization_name_as_found, "Brundy Engineering plant")
        self.assertFalse(employer.last_civilian_pre_service)
        self.assertFalse(any(a.person_id == pair[25].person_id for a in b.affiliations))

    def test_unknown_502_code_never_becomes_a_work_claim(self):
        b=stage("army")
        person,=[a.person_id for a in b.research_attempts if "Nicos C Los" in a.query_text]
        self.assertFalse(any(a.person_id==person for a in b.affiliations))
