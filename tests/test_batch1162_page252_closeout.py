import csv
from pathlib import Path
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1162_page252_army import DECISIONS, OUT as ARMY
from scripts.generate_batch1162_page252_closeout import OUT as CLOSE
from scripts.generate_batch1162_page252_documentary import OUT as DOC
from scripts.generate_batch1162_page252_klay import OUT as KLAY
from scripts.generate_batch1162_page252_klieforth import OUT as KLIEFORTH


def read(path: Path):
    return EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8"))


class Page252CloseoutTests(unittest.TestCase):
    def test_one_review_for_every_filing(self):
        bundles = [read(p) for p in (KLIEFORTH, KLAY, ARMY, DOC, CLOSE)]
        attempts = [attempt for b in bundles for attempt in b.research_attempts]
        self.assertEqual(46, len(attempts))
        self.assertEqual(46, len({a.person_id for a in attempts}))
        self.assertTrue(all(a.attempt_number == 1 and a.completed_at and a.next_action for a in attempts))
        self.assertEqual(25, len(bundles[-1].research_attempts))
        self.assertFalse(bundles[-1].claims)

    def test_army_fields_do_not_publish_mismatches_or_postwar_work(self):
        bundle = read(ARMY)
        petroleum = next(a for a in bundle.affiliations if a.role_title == "Petroleum production work")
        self.assertIsNone(petroleum.organization_key)
        self.assertEqual(("unknown","temporal_relation_uncertain","medium"),
                         (petroleum.relationship_type,petroleum.pre_oss_temporal_basis,petroleum.claim_confidence))
        self.assertFalse(any(a.immediate_pre_oss or a.last_civilian_pre_service for a in bundle.affiliations))
        positives = {a.person_id for a in bundle.affiliations}
        self.assertFalse(any(p.person_id in positives for p in bundle.person_updates if p.identity_status in ("ambiguous","conflicting")))
        self.assertFalse(any(a.date_precision and ("1945" in a.date_precision or "1946" in a.date_precision) for a in bundle.affiliations))
        with DECISIONS.open(encoding="utf-8", newline="") as f:
            decisions = [r["decision"] for r in csv.DictReader(f)]
        self.assertEqual((11,4), (decisions.count("accepted"),decisions.count("rejected")))

    def test_earlier_school_employment_separate_from_wartime_disagreement(self):
        bundle = read(DOC)
        school = next(a for a in bundle.affiliations if a.organization_name_as_found == "Miss Fine’s School")
        self.assertEqual(("employment","high","documented_prewar"),
                         (school.relationship_type,school.claim_confidence,school.pre_oss_temporal_basis))
        k = next(c for c in bundle.claims if c.publication_status=="conflicting")
        self.assertEqual(school.person_id,k.person_id)
        self.assertTrue(any(s.support_type=="contradicts" for s in k.sources))
        self.assertEqual("documented_prewar_employer_found",
                         next(p.research_status for p in bundle.person_updates if p.person_id==school.person_id))
        for a in bundle.affiliations:
            self.assertFalse(a.immediate_pre_oss or a.last_civilian_pre_service)
            if a.organization_name_as_found in ("N.Y.K.","Kamerman & Witkin"):
                self.assertEqual(("professional_affiliation","medium","probable"),
                                 (a.relationship_type,a.claim_confidence,a.identity_confidence))
