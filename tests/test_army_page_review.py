from dataclasses import replace
import json
import sqlite3
from unittest import TestCase

from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.army_page_review import ARMY, Case, MultipleConflict, build_exact_page


class ArmyPageReviewTests(TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript("""
            CREATE TABLE source_records (source_page INT, source_row_number INT, source_record_id TEXT, box_number INT,
                                         last_name TEXT, first_name TEXT);
            CREATE TABLE person_source_links (source_record_id TEXT, person_id TEXT);
            CREATE TABLE person_entities (person_id TEXT, display_name TEXT, research_status TEXT, research_attempt_number INT);
            CREATE TABLE candidate_matches (candidate_match_id TEXT, person_id TEXT, evidence_json TEXT, match_assessment TEXT);
            INSERT INTO source_records VALUES (7, 1, 'r', 6, 'Person', 'Test');
            INSERT INTO person_source_links VALUES ('r', 'p');
            INSERT INTO person_entities VALUES ('p', 'Test A Person', 'not_started', 0);
        """)
        self.db.execute("INSERT INTO candidate_matches VALUES ('candidate','p',?,'unreviewed')",
                        (json.dumps(dict(source_record_id="r",bulk_record_ordinal=17)),))
        self.item = dict(page=7,row=1,comparison_basis="exact_eight_digit",source_record_id="r",
                         person_id="p",shared_identifier=False,matches=[
                             dict(name_alignment="name_agrees",army_entry_date_code="020441",civilian_occupation_code="475",
                                  private_card_context=dict(layout=ARMY),record_ordinal=17)])
        self.cmp=dict(payload_sha256=ARMY_BULK_SHA256,source_records_scanned=ARMY_BULK_RECORDS,rows=[self.item])
        self.census=dict(payload_sha256=ARMY_BULK_SHA256,army_records_audited=ARMY_BULK_RECORDS,
                         source_page=7,counts_by_printed_row={"1":{"middle_agrees":1}})

    def build(self, **kwargs):
        case=Case("Test A Person",6,"020441","475",**kwargs)
        return build_exact_page(self.db,comparison=self.cmp,census=self.census,page=7,prefix="fixture-",
            cases={1:case},reviewer="test",access_date="2026-11-30",
            started="2026-11-30T08:00:00-05:00",completed="2026-11-30T08:01:00-05:00")

    def test_shared_field_never_transfers_occupation(self):
        self.item["shared_identifier"]=True
        with self.assertRaisesRegex(ValueError,"Review context separately"):
            self.build(shared_field=True,occupation="Machinist",image=173)
        bundle,decisions=self.build(shared_field=True)
        self.assertFalse(bundle["claims"])
        self.assertEqual(bundle["person_updates"][0]["identity_status"],"ambiguous")
        self.assertEqual(decisions[0][1],"plausible")

    def test_unacknowledged_shared_field_fails_closed(self):
        self.item["shared_identifier"]=True
        with self.assertRaisesRegex(ValueError,"prior status"):
            self.build()

    def test_middle_disagreement_is_a_conflict_not_an_accepted_match(self):
        self.item["matches"][0]["name_alignment"] = "middle_disagreement"
        bundle, decisions = self.build(alignment="middle_disagreement")
        self.assertFalse(bundle["claims"])
        self.assertEqual(bundle["person_updates"][0]["identity_status"],"conflicting")
        self.assertEqual(bundle["person_updates"][0]["research_status"],"conflicting_sources")
        self.assertEqual(decisions[0][1],"rejected")
        with self.assertRaisesRegex(ValueError,"occupation requires"):
            self.build(alignment="middle_disagreement",occupation="Machinist",image=173)

    def test_unknown_name_alignment_fails_closed(self):
        self.item["matches"][0]["name_alignment"] = "unexpected"
        with self.assertRaisesRegex(ValueError,"Unknown name alignment"):
            self.build(alignment="unexpected")

    def test_documentary_followup_preserves_the_existing_profile(self):
        self.db.execute("UPDATE person_entities SET research_status='completed', research_attempt_number=1")
        bundle,decisions=self.build(preserve_status="completed",prior_attempts=1,extra="This entry follows the original assignment.")
        self.assertEqual(decisions[0][1],"accepted")
        self.assertFalse(bundle["claims"])
        self.assertFalse(bundle["person_updates"])
        self.assertEqual(bundle["research_attempts"][0]["attempt_number"],2)

    def test_verified_nonshared_field_can_support_a_category(self):
        bundle,decisions=self.build(occupation="Machinist",image=173)
        self.assertEqual(decisions[0][1],"accepted")
        self.assertEqual(bundle["affiliations"][0]["role_title"],"Machinist")
        self.assertNotIn("organization_key",bundle["affiliations"][0])
        self.assertEqual(bundle["claims"][0]["claim_confidence"],"high")

    def test_review_requires_the_exact_prior_candidate_assessment(self):
        self.db.execute("UPDATE candidate_matches SET match_assessment='accepted'")
        with self.assertRaisesRegex(ValueError,"saved candidate assessment"):
            self.build()
        bundle, decisions = self.build(prior_candidate_assessment="accepted",occupation="Machinist",image=173)
        self.assertEqual(bundle["claims"][0]["claim_confidence"],"high")
        self.assertEqual(decisions[0][1],"accepted")
        self.assertEqual(self.db.execute("SELECT match_assessment FROM candidate_matches").fetchone(),("accepted",))

    def test_ineligible_printed_names_are_not_mistaken_for_missing_census_data(self):
        self.db.execute("INSERT INTO source_records VALUES (7, 2, 'multigiven', 6, 'Person', 'Jane Marie')")
        bundle, _ = self.build(occupation="Machinist", image=173)
        self.assertEqual(len(bundle["claims"]), 1)
        self.census["counts_by_printed_row"]["2"] = {}
        with self.assertRaisesRegex(ValueError, "name census"):
            self.build()
        del self.census["counts_by_printed_row"]["2"]
        del self.census["counts_by_printed_row"]["1"]
        with self.assertRaisesRegex(ValueError, "name census"):
            self.build()

    def test_spacing_variant_is_reviewed_not_rejected_or_published(self):
        hit=self.item["matches"][0]
        hit["name_alignment"]="name_conflict"
        hit["name_conflict_class"]="spacing_or_punctuation_only"
        with self.assertRaisesRegex(ValueError,"conflicting name"):
            self.build(alignment="name_conflict")
        bundle, decisions=self.build(alignment="name_conflict",spacing_only=True)
        self.assertFalse(bundle["claims"])
        self.assertEqual(bundle["person_updates"][0]["identity_status"],"ambiguous")
        self.assertEqual(decisions[0][1],"plausible")

    def build_two_conflicts(self):
        self.db.execute("INSERT INTO candidate_matches VALUES ('second','p',?,'unreviewed')",
                        (json.dumps(dict(source_record_id="r",bulk_record_ordinal=18)),))
        first = self.item["matches"][0]
        first.update(name_alignment="name_conflict", name_conflict_class="substantive_name_difference")
        self.item["matches"].append(dict(first,record_ordinal=18,army_entry_date_code="020442"))
        return dict(db=self.db,comparison=self.cmp,census=self.census,page=7,prefix="fixture-",
                    cases={},reviewer="test",access_date="2026-11-30",
                    started="2026-11-30T08:00:00-05:00",completed="2026-11-30T08:01:00-05:00",
                    multiple_conflicts={1: MultipleConflict("Test A Person",6,
                        (("020441","475",ARMY),("020442","475",ARMY)),"Request the signed form.")})

    def test_both_conflicting_candidates_retained_without_a_claim(self):
        kwargs = self.build_two_conflicts()
        bundle, decisions = build_exact_page(**kwargs)
        self.assertEqual(len(bundle["research_attempts"]),1)
        self.assertEqual(bundle["person_updates"][0]["research_status"],"conflicting_sources")
        self.assertFalse(bundle["affiliations"])
        self.assertFalse(bundle["claims"])
        self.assertEqual({(cid, decision) for cid,decision,_ in decisions},
                         {("candidate","rejected"),("second","rejected")})

    def test_multiple_conflicts_require_all_expected_matches(self):
        kwargs = self.build_two_conflicts()
        self.item["matches"][1]["name_alignment"] = "name_agrees"
        with self.assertRaisesRegex(ValueError,"multiple candidate records"):
            build_exact_page(**kwargs)
        self.item["matches"].pop()
        with self.assertRaisesRegex(ValueError,"multiple candidate records"):
            build_exact_page(**kwargs)

    def test_mixed_collision_keeps_only_the_declared_agreeing_card_as_plausible(self):
        kwargs = self.build_two_conflicts()
        first = self.item["matches"][0]
        first.update(name_alignment="name_agrees", name_conflict_class="not_a_name_conflict")
        conflict = kwargs["multiple_conflicts"][1]
        kwargs["multiple_conflicts"][1] = replace(conflict, agreeing_records=(("020442","475",ARMY),))
        with self.assertRaisesRegex(ValueError, "multiple candidate records"):
            build_exact_page(**kwargs)
        kwargs["multiple_conflicts"][1] = replace(conflict, agreeing_records=(("020441","475",ARMY),))
        bundle, decisions = build_exact_page(**kwargs)
        self.assertFalse(bundle["claims"])
        self.assertEqual(bundle["person_updates"][0]["research_status"],"conflicting_sources")
        self.assertEqual({cid: decision for cid,decision,_ in decisions},
                         {"candidate":"plausible","second":"rejected"})

    def test_multiple_conflicts_can_follow_discovery_only_without_replacing_reviewed_claims(self):
        kwargs = self.build_two_conflicts()
        kwargs["review_after_loc_discovery"] = True
        self.db.executescript("""
            UPDATE person_entities SET research_status='in_progress', research_attempt_number=1;
            CREATE TABLE claims(person_id);
            CREATE TABLE research_attempts(person_id,attempt_number,source_adapter,outcome,sources_reviewed);
            INSERT INTO research_attempts VALUES ('p',1,'loc','no_result',0);
        """)
        bundle, decisions = build_exact_page(**kwargs)
        self.assertEqual(bundle["research_attempts"][0]["attempt_number"], 2)
        self.assertEqual(len(decisions), 2)
        self.db.execute("DELETE FROM research_attempts")
        self.db.execute("INSERT INTO research_attempts VALUES ('p',1,'loc','no_result',1)")
        with self.assertRaisesRegex(ValueError, "not an unreviewed LoC discovery record"):
            build_exact_page(**kwargs)

    def test_first_inspection_can_follow_two_exactly_declared_discovery_entries(self):
        kwargs = self.build_two_conflicts()
        kwargs["review_after_loc_discovery"] = True
        self.db.executescript("""
            UPDATE person_entities SET research_status='candidate_found', research_attempt_number=2;
            CREATE TABLE claims(person_id);
            CREATE TABLE research_attempts(person_id,attempt_number,source_adapter,outcome,sources_reviewed);
            INSERT INTO research_attempts VALUES ('p',1,'loc','candidate_found',0), ('p',2,'loc','planned',0);
        """)
        with self.assertRaisesRegex(ValueError,"not an unreviewed LoC discovery record"):
            build_exact_page(**kwargs)
        kwargs["prior_loc_discovery"] = {1:("candidate_found","planned")}
        bundle,decisions = build_exact_page(**kwargs)
        self.assertEqual(bundle["research_attempts"][0]["attempt_number"],3)
        self.assertEqual(len(decisions),2)
        self.db.execute("UPDATE research_attempts SET sources_reviewed=1 WHERE attempt_number=2")
        with self.assertRaisesRegex(ValueError,"not an unreviewed LoC discovery record"):
            build_exact_page(**kwargs)
