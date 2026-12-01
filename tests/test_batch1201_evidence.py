"""The final first reviews must not imply completion or collapse dossiers."""
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle

RESEARCH = Path(__file__).resolve().parents[1] / "research"


def bundle(tag):
    return EvidenceBundle.model_validate_json(
        (RESEARCH / f"evidence-page444-{tag}_batch-1201_2026-12-01.json").read_text(encoding="utf-8"))


class FinalFirstReviewTests(unittest.TestCase):
    def test_first_reviews_cover_each_remaining_original_once(self):
        army, closeout = bundle("army"), bundle("closeout")
        attempts = army.research_attempts + closeout.research_attempts
        first = [a for a in attempts if a.attempt_number == 1]
        self.assertEqual(sorted(int(a.key.rsplit("-", 1)[1]) for a in first), list(range(24, 47)))
        self.assertEqual(len({a.person_id for a in first}), 23)
        self.assertEqual(len(attempts), 24)
        self.assertTrue(all(a.sources_reviewed and a.next_action for a in attempts))
        self.assertTrue(all(u.research_status not in {"completed", "no_reliable_result_after_protocol"}
                            for u in army.person_updates + closeout.person_updates))

    def test_roger_starr_files_are_distinct_and_have_no_employer_claims(self):
        pair = [a for b in [bundle("army"), bundle("closeout")] for a in b.research_attempts
                if a.key.endswith(("-45", "-46"))]
        self.assertEqual(len({a.person_id for a in pair}), 2)
        for b in [bundle("army"), bundle("closeout")]:
            self.assertTrue({c.person_id for c in b.claims}.isdisjoint(a.person_id for a in pair))

    def test_employment_and_academic_claims_keep_confidence_and_chronology(self):
        data = bundle("closeout")
        self.assertEqual(len(data.claims), 5)
        roles = {a.role_title: a for a in data.affiliations}
        self.assertEqual(roles["Mining-equipment installation supervisor"].employer_name_status, "named")
        self.assertEqual(roles["Coal miner at Madeley Wood Colliery"].employer_name_status, "unnamed")
        student = roles["Research student (probable identity match)"]
        self.assertEqual((student.relationship_type, student.employer_name_status), ("student", None))
        self.assertEqual((student.start_date, student.end_date), ("1933", "1935"))
        self.assertTrue(all(a.publication_status == "publish_qualified" and a.claim_confidence == "medium"
                            for a in data.affiliations if a.identity_confidence == "probable"))
        self.assertTrue(all(not (a.immediate_pre_oss or a.last_civilian_pre_service) for a in data.affiliations))
        self.assertTrue(all(not (a.organization_key or a.organization_name_as_found)
                            for a in bundle("army").affiliations))
