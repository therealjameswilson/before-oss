import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1151_page241_careers import OUT, P, PEOPLE, build


class Page241CareersTests(unittest.TestCase):
    def test_prior_employer_and_military_dates_are_not_conflated(self):
        raw = build()
        self.assertEqual(raw, json.loads(OUT.read_text(encoding="utf-8")))
        bundle = EvidenceBundle.model_validate(raw)
        aff = {a.key.removeprefix(P): a for a in bundle.affiliations}
        self.assertEqual(["power"], [key for key, a in aff.items() if a.relationship_type == "employment"])
        self.assertTrue(aff["power"].last_civilian_pre_service)
        self.assertEqual("named", aff["power"].employer_name_status)
        self.assertIsNone(aff["power"].end_date)
        self.assertFalse(any(a.immediate_pre_oss for a in aff.values()))
        self.assertEqual("student", aff["student"].relationship_type)
        for key in ("signal-rel", "navy-entry"):
            self.assertEqual("military_assignment", aff[key].relationship_type)
            self.assertEqual("publish_qualified", aff[key].publication_status)
        self.assertIsNone(aff["hospitality-code"].organization_key)
        self.assertIsNone(aff["hospitality-code"].employer_name_status)
        self.assertEqual("unknown", aff["hospitality-code"].relationship_type)

    def test_unlinked_artist_and_minister_do_not_become_public_affiliations(self):
        bundle = EvidenceBundle.model_validate(build())
        candidates = {PEOPLE[key][2] for key in ("karsakov", "kashitani")}
        self.assertEqual(2, sum(c.person_id in candidates for c in bundle.claims))
        self.assertTrue(all(c.claim_confidence == "low" and c.publication_status == "withheld_low_confidence"
                            for c in bundle.claims if c.person_id in candidates))
        self.assertFalse(any(a.person_id in candidates for a in bundle.affiliations))
        self.assertTrue(all(u.research_status == "needs_identity_review" for u in bundle.person_updates if u.person_id in candidates))
        for update in bundle.person_updates:
            if update.person_id in candidates:
                public_text = f"{update.identity_evidence} {update.next_action}".lower()
                for term in ("poster", "artist", "minister", "pastor", "phoenix", "manzanar"):
                    self.assertNotIn(term, public_text)
        self.assertEqual(5, len({a.person_id for a in bundle.research_attempts if a.attempt_number == 2}))
