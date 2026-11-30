import json
import sqlite3
import unittest
from contextlib import closing

from oss_research.evidence import EvidenceBundle
from scripts.count_army_name_candidates import count_names
from scripts.generate_batch1150_page240_army import CASES, OBSERVATIONS, OUT, P, build, validate_candidate_targets


class Page240ArmyTests(unittest.TestCase):
    def test_name_census_counts_middle_initial_ambiguity_without_identifiers(self):
        def record(name, serial):
            return serial + name.ljust(24, b" ") + b" " * 57 + b"\r\n"

        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE source_records(source_row_number,source_page,last_name,first_name,middle_name_or_initial)")
            db.executemany("INSERT INTO source_records VALUES (?,?,?,?,?)", [
                (1, 240, "Scott", "John", "K"), (2, 240, "Scott", "John", None), (3, 241, "Scott", "John", "L"),
                (4, 240, "De Vico", "James", "G"), (5, 240, "Smith", "J.", None), (6, 240, "-", "John", None),
            ])
            counted, total, _ = count_names(db, [
                record(b"SCOTT JOHN KEITH", b"10000001"), record(b"SCOTT JOHN", b"10000002"),
                record(b"SCOTT JOHN L", b"10000003"), record(b"DE VICO JAMES G", b"10000004"),
                record(b"SCOTT JOHNSON K", b"10000005"),
            ], 240)
        self.assertEqual(5, total)
        self.assertEqual({1: {"middle_agrees": 1, "middle_absent": 1, "middle_differs": 1},
                          2: {"middle_not_required": 3}, 4: {"middle_agrees": 1}}, counted)

    def setUp(self):
        self.raw, self.decisions = build()
        self.bundle = EvidenceBundle.model_validate(self.raw)

    def test_rejects_an_unmatched_candidate_target(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript("""
                CREATE TABLE source_records(source_record_id,source_page,source_row_number,box_number);
                CREATE TABLE person_source_links(source_record_id,person_id);
                CREATE TABLE candidate_matches(candidate_match_id,person_id,candidate_label);
                INSERT INTO source_records VALUES ('row240-4',240,4,'389');
                INSERT INTO person_source_links VALUES ('row240-4','demo');
                INSERT INTO candidate_matches VALUES ('demo-army','demo','Army bulk identity lead');
            """)
            validate_candidate_targets(db, ((4, 389, "demo", "demo-army"),))
            with self.assertRaisesRegex(ValueError, "row 4"):
                validate_candidate_targets(db, ((4, 389, "demo", "incorrect"),))

    def test_all_15_candidates_resolved_or_held_without_inferred_claims(self):
        self.assertEqual(self.raw, json.loads(OUT.read_text(encoding="utf-8")))
        self.assertEqual(15, len(self.decisions))
        self.assertEqual(11, sum(d[1] == "accepted" for d in self.decisions))
        holds = {c[2] for c in CASES if c[0] in {1, 13, 33, 35}}
        self.assertFalse(holds.intersection(a.person_id for a in self.bundle.affiliations))
        self.assertEqual(11, len(OBSERVATIONS))
        self.assertEqual(14, sum(a.attempt_number == 1 for a in self.bundle.research_attempts))

    def test_student_and_unresolved_roles_are_not_civilian_employers(self):
        grouped = {a.key: a for a in self.bundle.affiliations}
        self.assertFalse(any(a.relationship_type == "employment" or a.last_civilian_pre_service
                             or a.immediate_pre_oss for a in self.bundle.affiliations))
        self.assertEqual(3, sum(a.relationship_type == "student" for a in grouped.values()))
        self.assertTrue(all(a.organization_key is None for a in grouped.values() if a.key.startswith(P+"observation")))
        r = grouped[P+"observation-24"]
        self.assertIn("Automobile", r.role_title)
        self.assertEqual("publish_qualified", r.publication_status)

    def test_kanazawa_representation_does_not_establish_compensation_or_oss_transfer_date(self):
        p = CASES[3][2]
        self.assertEqual({"professional_affiliation", "military_assignment", "unknown"},
                         {a.relationship_type for a in self.bundle.affiliations if a.person_id == p})
        amache = next(a for a in self.bundle.affiliations if a.key == P+"amache")
        self.assertEqual("1942-12", amache.end_date)
        self.assertIn("does not establish", amache.research_notes)
        self.assertEqual(["Amache"], next(o.aliases for o in self.bundle.organizations if o.key == P+"amache"))
