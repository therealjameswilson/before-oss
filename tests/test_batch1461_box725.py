import json
import unittest

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1461_box725_closeout import OUT, P, ROWS, roles


class Box725ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle=EvidenceBundle.model_validate(json.loads(OUT.read_text(encoding="utf-8")))

    def test_no_filings_dropped_or_merged(self):
        attempts=self.bundle.research_attempts
        self.assertEqual(len({a.person_id for a in attempts}),35)
        self.assertEqual({a.key for a in attempts},{f"{P}p{g}-attempt-{r}" for g,r in ROWS})

    def test_two_roster_identities_not_a_pre_oss_unit(self):
        claims={c.key:c for c in self.bundle.claims}
        for g,r,key in ((435,46,"identity-sunday-b-smith-row46-b891"),(436,17,"identity-warren-j-smith-row17-b892")):
            claim=claims[key]
            self.assertEqual(claim.claim_confidence,"confirmed")
            self.assertIn(f"{P}p{g}-order",{s.source_key for s in claim.sources})
            self.assertIn("internal OSS assignment",claim.temporal_assessment)
            event,=roles((g,r))
            self.assertFalse(event["immediate"] or event["last"])
            self.assertIn("order",event["context"])
        self.assertIn("Reserve Corps",roles((436,17))[0]["role"])

    def test_thomas_r_name_disagreement_withholds_photoengraving(self):
        claims={c.key:c for c in self.bundle.claims}
        self.assertEqual(claims["identity-thomas-r-smith-row4-b892"].publication_status,"conflicting")
        self.assertEqual(claims["occupation-thomas-r-smith-row4-b892"].publication_status,"withheld_low_confidence")
        self.assertEqual(roles((436,4)),[])
        self.assertEqual(roles((436,8)),[])
        self.assertEqual(roles((436,3))[0]["start"],"1943-07-26")

    def test_occupation_categories_do_not_count_as_named_employers(self):
        affs={a.key:a for a in self.bundle.affiliations}
        self.assertIsNone(affs["sunday-b-smith-row46-occupation-b891"].organization_key)
        for k in ("sands-smith-row39-occupation-b891","thomas-f-smith-row6-occupation-b892","warren-j-smith-row17-occupation-b892"):
            self.assertEqual(affs[k].relationship_type,"student")
            self.assertIsNone(affs[k].organization_key)
            self.assertFalse(affs[k].last_civilian_pre_service)
