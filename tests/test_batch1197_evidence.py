"""Keep the page 287 chronology, identity holds, and occupations distinct."""
from collections import Counter
import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle

RESEARCH = Path(__file__).resolve().parents[1] / "research"


def bundle(stage):
    return EvidenceBundle.model_validate_json(
        (RESEARCH / f"evidence-page287-{stage}_batch-1197_2026-12-01.json").read_text(encoding="utf-8"))


class Page287DocumentaryTests(unittest.TestCase):
    def test_macbain_assistant_coach_is_not_the_1929_student_role(self):
        data = bundle("macbain")
        job, = [a for a in data.affiliations if a.relationship_type == "employment"]
        study, = [a for a in data.affiliations if a.relationship_type == "student"]
        self.assertEqual((job.role_title, job.employer_name_status), ("Assistant crew coach", "named"))
        self.assertIsNone(study.employer_name_status)
        self.assertEqual(study.end_date, "1929")
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in data.affiliations))

    def test_maccarone_industrial_work_has_no_invented_employer(self):
        data = bundle("maccarone")
        work, = data.affiliations
        self.assertEqual(work.employer_name_status, "unnamed")
        self.assertTrue(work.last_civilian_pre_service)
        self.assertFalse(work.immediate_pre_oss)
        self.assertIsNone(work.organization_key)
        self.assertIsNone(work.organization_name_as_found)

    def test_army_review_does_not_turn_candidates_or_categories_into_employers(self):
        data = bundle("army")
        self.assertEqual(Counter(a.attempt_number for a in data.research_attempts), {1: 15, 2: 1})
        self.assertEqual(Counter(p.research_status for p in data.person_updates), {
            "needs_identity_review": 11, "occupation_only_found": 4,
        })
        self.assertEqual({a.role_title for a in data.affiliations}, {
            "Statistical clerk or compiler", "Utility-service work, not elsewhere classified",
            "Manager or official, not elsewhere classified", "Apprentice to another trade (unspecified)",
        })
        self.assertEqual(len(data.claims), 4)
        self.assertTrue(all(a.claim_confidence == "medium" and a.publication_status == "publish_qualified"
                            and a.pre_oss_temporal_basis == "temporal_relation_uncertain"
                            and not (a.organization_key or a.employer_name_status or a.immediate_pre_oss
                                     or a.last_civilian_pre_service) for a in data.affiliations))
        self.assertTrue(all(len(c.sources) == 4 for c in data.claims))
        followed, = [a.person_id for a in data.research_attempts if a.attempt_number == 2]
        industrial, = bundle("maccarone").affiliations
        self.assertEqual(followed, industrial.person_id)
        self.assertNotIn(followed, {u.person_id for u in data.person_updates})
        with (RESEARCH / "army_review_decisions_2026-12-01_batch1197_page287_army.csv").open(
            encoding="utf-8", newline="",
        ) as stream:
            decisions = list(csv.DictReader(stream))
        self.assertEqual(Counter(d["decision"] for d in decisions), {"accepted": 5, "plausible": 11})
        self.assertTrue(all(d["decision"] == "plausible" for d in decisions
                            if "omits the printed suffix" in d["rationale"] or "August 1946" in d["rationale"]))
        self.assertFalse(any("Charles J Lynn" in a.query_text for a in data.research_attempts))

    def test_consular_clerk_job_does_not_establish_the_immediate_oss_transfer(self):
        data = bundle("foreign-service")
        self.assertEqual(len(data.research_attempts), 3)
        self.assertEqual(Counter(p.research_status for p in data.person_updates), {
            "documented_prewar_employer_found": 1, "requires_archival_review": 1, "needs_identity_review": 1,
        })
        position, = data.affiliations
        self.assertEqual((position.role_title, position.employer_name_status, position.country),
                         ("Consular clerk", "named", "France"))
        self.assertEqual((position.identity_confidence, position.claim_confidence), ("high_confidence", "high"))
        self.assertFalse(position.immediate_pre_oss or position.last_civilian_pre_service)
        evidence, = data.claims
        self.assertEqual([c.source_key.rsplit("-", 1)[1] for c in evidence.sources
                          if c.support_type == "supports"], ["june"])
        self.assertFalse(any(p.person_id == position.person_id for p in data.person_updates
                             if p.research_status != "documented_prewar_employer_found"))

    def test_closeout_keeps_disputed_hiring_date_and_distinct_originals(self):
        data = bundle("closeout")
        self.assertEqual(len(data.research_attempts), 25)
        self.assertTrue(all(a.attempt_number == 1 and a.sources_reviewed >= 2
                            and a.next_action.startswith(("Box 469:", "Box 470:"))
                            for a in data.research_attempts))
        self.assertEqual(Counter(p.research_status for p in data.person_updates), {
            "needs_identity_review": 19, "requires_archival_review": 5, "needs_temporal_review": 1,
        })
        work, = data.affiliations
        self.assertEqual((work.employer_name_status, work.identity_confidence, work.publication_status),
                         ("unnamed", "probable", "publish_qualified"))
        self.assertFalse(work.immediate_pre_oss or work.last_civilian_pre_service or work.organization_name_as_found)
        conflict, = [c for c in data.claims if c.claim_confidence == "conflicting"]
        self.assertEqual((conflict.person_id, conflict.publication_status, conflict.affiliation_key),
                         (work.person_id, "conflicting", None))
        eo, = [c for c in conflict.sources if c.support_type == "contradicts"]
        self.assertTrue(eo.source_key.endswith("-eo"))
        three = [a for a in data.research_attempts if a.key.rsplit("-", 1)[1] in {"27", "30", "31"}]
        self.assertEqual(len({a.person_id for a in three}), 3)
        warrant, = [p for p in data.person_updates if p.personnel_category == "warrant_officer"]
        self.assertFalse(warrant.commissioned_officer)
        self.assertFalse(data.organizations)
