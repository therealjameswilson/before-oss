from contextlib import closing
import sqlite3
import unittest

from scripts.export_employer_status_review import mismatches


class EmployerStatusReviewTests(unittest.TestCase):
    def test_matches_policy_and_excludes_superseded_and_unreviewed_profiles(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript("""
                CREATE TABLE person_entities(person_id, display_name, archive_location, archive_box,
                                             identity_status, research_status);
                CREATE TABLE affiliations(affiliation_id INTEGER PRIMARY KEY, person_id, organization_id, publication_status,
                    claim_confidence, identity_confidence, pre_oss_temporal_basis, relationship_type,
                    employer_name_status, organization_name_as_found);
                CREATE TABLE entity_supersessions(superseded_person_id);
                CREATE TABLE documented_civilian_government_employments(affiliation_id);
            """)
            states = [
                ("named","confirmed","verified_employer_found"),
                ("unnamed","confirmed","verified_employer_found"),
                ("low","confirmed","verified_employer_found"),
                ("unclear-id","probable","verified_employer_found"),
                ("military","confirmed","verified_employer_found"),
                ("civilian-agency","confirmed","verified_employer_found"),
                ("agency-unclear","confirmed","verified_employer_found"),
                ("own","confirmed","verified_employer_found"),
                ("superseded","confirmed","verified_employer_found"),
                ("open","confirmed","needs_temporal_review"),
            ]
            db.executemany("INSERT INTO person_entities VALUES (?, 'Name', 'Archives', 1, ?, ?)", states)
            for person, rel, org, mark, confidence in (
                ("named", "employment", None, "named", "high"),
                ("unnamed", "employment", "generic-utility", "unnamed", "high"),
                ("low", "employment", "some-org", "named", "medium"),
                ("unclear-id", "employment", "some-org", "named", "high"),
                ("military", "military_assignment", "army", None, "confirmed"),
                ("civilian-agency", "government_assignment", "some-agency", None, "high"),
                ("agency-unclear", "government_assignment", "some-agency", None, "high"),
                ("own", "self_employment", None, None, "high"),
            ):
                db.execute("INSERT INTO affiliations VALUES (NULL,?,?, 'published',?, 'confirmed',"
                           "'documented_prewar',?,?, 'Name as found')",
                           (person, org, confidence, rel, mark))
            db.execute("INSERT INTO entity_supersessions VALUES ('superseded')")
            db.execute("INSERT INTO documented_civilian_government_employments SELECT affiliation_id "
                       "FROM affiliations WHERE person_id='civilian-agency'")
            self.assertEqual({row[0]: row[-1] for row in mismatches(db)}, {
                "unnamed": "verified_unnamed_employment",
                "low": "named_evidence_below_policy",
                "unclear-id": "identity_not_verified",
                "military": "no_named_employer_affiliation",
                "agency-unclear": "no_named_employer_affiliation",
            })
