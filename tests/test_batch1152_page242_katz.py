import csv
import json
import unittest
from contextlib import closing
from pathlib import Path

from oss_research.db import connect, migrate
from oss_research.evidence import EvidenceBundle, import_reviewed_evidence
from oss_research.public import _claims_and_sources
from scripts.generate_batch1152_page242_katz import (
    ARMY_CANDIDATE, DATE, DECISIONS, KATCHER, KATZ, KATZKI, OUT, P, build,
)


class Page242CareerTests(unittest.TestCase):
    def setUp(self):
        self.bundle = EvidenceBundle.model_validate(build())

    def test_katz_civilian_employer_distinct_from_concurrent_board_and_navy(self):
        self.assertEqual(build(), json.loads(OUT.read_text(encoding="utf-8")))
        rows = {a.key: a for a in self.bundle.affiliations if a.person_id == KATZ}
        last, = (a for a in rows.values() if a.last_civilian_pre_service)
        self.assertEqual(("War Production Board", "employment"), (last.organization_name_as_found, last.relationship_type))
        self.assertEqual("government_assignment", rows[P + "cprb"].relationship_type)
        immediate, = (a for a in rows.values() if a.immediate_pre_oss)
        self.assertEqual(("military_assignment", "probable_immediate"), (immediate.relationship_type, immediate.pre_oss_temporal_basis))
        self.assertEqual("employment", rows[P + "hls-faculty"].relationship_type)

    def test_katzki_last_civilian_employer_without_assumed_oss_transfer(self):
        rows = [a for a in self.bundle.affiliations if a.person_id == KATZKI]
        last, = (a for a in rows if a.last_civilian_pre_service)
        self.assertEqual("American Joint Distribution Committee", last.organization_name_as_found)
        org, = (o for o in self.bundle.organizations if o.key == last.organization_key)
        self.assertEqual("American Jewish Joint Distribution Committee", org.canonical_name)
        self.assertFalse(any(a.immediate_pre_oss for a in rows))
        entry, = (a for a in rows if a.relationship_type == "military_assignment")
        self.assertEqual("1943-12-31", entry.start_date)
        refugee_board, = (c for c in self.bundle.claims if c.key == P + "wrb-context-claim")
        self.assertIsNone(refugee_board.affiliation_key)
        self.assertEqual("publish_qualified", refugee_board.publication_status)
        with DECISIONS.open(newline="", encoding="utf-8") as stream:
            decision, = csv.DictReader(stream)
        self.assertEqual((ARMY_CANDIDATE, "accepted"), (decision["target_id"], decision["decision"]))

    def test_uncorroborated_katcher_lead_stays_out_of_public_claims_and_sources(self):
        self.assertFalse(any(a.person_id == KATCHER for a in self.bundle.affiliations))
        claim, = (c for c in self.bundle.claims if c.person_id == KATCHER)
        self.assertEqual(("low", "withheld_low_confidence"), (claim.claim_confidence, claim.publication_status))
        self.assertEqual({KATZ, KATZKI, KATCHER}, {a.person_id for a in self.bundle.research_attempts if a.attempt_number == 1})
        with closing(connect(Path(":memory:"))) as db:
            migrate(db)
            for pid in (KATZ, KATZKI, KATCHER):
                db.execute(
                    """
                    INSERT INTO person_entities(
                        person_id, display_name, normalized_name, identity_status, personnel_category,
                        difficulty_tier, research_status, created_at, updated_at
                    ) VALUES (?, 'Fixture', 'FIXTURE', 'unresolved', 'unknown_or_indeterminate', 1, 'not_started', ?, ?)
                    """,
                    (pid, DATE, DATE),
                )
            import_reviewed_evidence(db, OUT)
            public, sources = _claims_and_sources(db)
            self.assertIn(KATZ, public)
            self.assertIn(KATZKI, public)
            self.assertNotIn(KATCHER, public)
            private_urls = {s.stable_url for s in self.bundle.sources if s.key.startswith(P + "katcher-")}
            self.assertTrue(private_urls)
            self.assertTrue(private_urls.isdisjoint(s["stable_url"] for s in sources))
