import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1120_page210_closing import OUTPUT as HOLD_OUTPUT, REVIEWS, build as build_holds
from scripts.generate_batch1120_page210_hodet import HODET, OUTPUT as HODET_OUTPUT, build as build_hodet
from scripts.generate_batch1120_page210_context import build as build_context
from scripts.generate_batch1120_page210_army import build as build_army
from scripts.generate_batch1120_page210_hjelvik import build as build_hjelvik
from scripts.generate_batch1120_page210_hockmeyer import build as build_hockmeyer


class Page210ClosureChecks(unittest.TestCase):
    def test_hodet_preserves_prior_civilian_employers_without_backdating_oss(self):
        data = build_hodet()
        EvidenceBundle.model_validate(data)
        self.assertEqual(json.loads(HODET_OUTPUT.read_text()), data)
        self.assertEqual({p["person_id"] for p in data["person_updates"]}, {HODET})
        self.assertEqual([a["employer_name_status"] for a in data["affiliations"]], ["unnamed", "named", "named"])
        self.assertEqual([a["end_date"] for a in data["affiliations"]], ["1939", "1940", "1941"])
        for a in data["affiliations"]:
            self.assertEqual(a["pre_oss_temporal_basis"], "documented_prewar")
            self.assertFalse(a.get("immediate_pre_oss"))
            self.assertFalse(a.get("last_civilian_pre_service"))
        self.assertIn("June 13, 1942", data["claims"][-1]["temporal_assessment"])

    def test_closing_does_not_assign_candidates_or_claim_exhaustion(self):
        data = build_holds()
        EvidenceBundle.model_validate(data)
        self.assertEqual(json.loads(HOLD_OUTPUT.read_text()), data)
        self.assertEqual(len(data["research_attempts"]), 30)
        self.assertEqual(sum(int(line.split("|")[3]) > 0 for line in REVIEWS.splitlines()), 13)
        self.assertNotIn("claims", data)
        self.assertNotIn("affiliations", data)
        self.assertEqual({p["research_status"] for p in data["person_updates"]},
                         {"requires_archival_review", "needs_identity_review"})
        self.assertTrue(all(p["manual_review_required"] for p in data["person_updates"]))

    def test_all_replay_stages_cover_46_distinct_people(self):
        data = (build_holds(), build_hodet(), build_context(),
                build_army()[0], build_hjelvik(), build_hockmeyer())
        people = [a["person_id"] for stage in data for a in stage["research_attempts"]]
        self.assertEqual(len(people), 46)
        self.assertEqual(len(set(people)), 46)
