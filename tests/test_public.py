from __future__ import annotations

import gzip
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from oss_research.public import (
    _canonical_public_manifest_paths,
    _public_duplicate_group_labels,
    _redact_private_identifiers,
    _write_json,
    mask_serial,
    organization_linked_people,
    public_personnel_catalog_id,
    public_person_redirects,
    public_rank_as_indexed,
    public_snapshot_timestamp,
    public_source_row,
    verified_affiliation_person_count,
    verified_employer_person_count,
)


class FakeRow(dict):
    def __getitem__(self, key: str) -> object:
        return super().__getitem__(key)


class PublicProjectionTests(unittest.TestCase):
    def test_individual_jacket_link_excludes_datasets_and_noncatalog_references(self) -> None:
        for value in (None, "", "1263923", " 1263923 ", "1593270", "104-10165-10121", "WN#13386"):
            with self.subTest(value=value):
                self.assertIsNone(public_personnel_catalog_id(value))
        self.assertEqual(public_personnel_catalog_id("203233675"), "203233675")

    def test_serial_conflict_group_labels_depend_on_public_members_only(self) -> None:
        connection = sqlite3.connect(":memory:")
        self.addCleanup(connection.close)
        connection.executescript("""
            CREATE TABLE person_entities (person_id TEXT, possible_duplicate_group TEXT);
            CREATE TABLE entity_supersessions (superseded_person_id TEXT);
            INSERT INTO person_entities VALUES
                ('public-b', 'serial-conflict:12345678'),
                ('public-a', 'serial-conflict:12345678'),
                ('retired', 'serial-conflict:12345678'),
                ('another', 'serial-conflict:87654321'),
                ('manual', 'manual-candidate-group');
            INSERT INTO entity_supersessions VALUES ('retired');
        """)
        before = _public_duplicate_group_labels(connection)
        label = before["serial-conflict:12345678"]
        self.assertRegex(label, r"^duplicate-[0-9a-f]{12}$")
        self.assertNotEqual(label, before["serial-conflict:87654321"])
        connection.execute("""
            UPDATE person_entities SET possible_duplicate_group='serial-conflict:47125386'
            WHERE possible_duplicate_group='serial-conflict:12345678'
        """)
        connection.execute("DELETE FROM person_entities WHERE person_id='retired'")
        after = _public_duplicate_group_labels(connection)
        self.assertEqual(label, after["serial-conflict:47125386"])
        self.assertEqual(before["manual-candidate-group"], after["manual-candidate-group"])

    def test_person_redirects_collapse_chains_and_reject_inconsistent_targets(self) -> None:
        connection = sqlite3.connect(":memory:")
        self.addCleanup(connection.close)
        connection.executescript("""
            CREATE TABLE entity_supersessions (superseded_person_id TEXT, canonical_person_id TEXT);
            INSERT INTO entity_supersessions VALUES ('earliest', 'earlier'), ('earlier', 'canonical');
        """)
        self.assertEqual(public_person_redirects(connection, {"canonical", "another"}),
                         {"earliest": "canonical", "earlier": "canonical"})
        with self.assertRaisesRegex(ValueError, "active profile"):
            public_person_redirects(connection, {"another"})
        connection.execute("INSERT INTO entity_supersessions VALUES ('canonical', 'earliest')")
        with self.assertRaisesRegex(ValueError, "Cycle"):
            public_person_redirects(connection, set())

    def _add_verified_assessments(self, profiles: list[dict]) -> None:
        for profile in profiles:
            profile['identity_status'] = 'confirmed'
            profile['research_status'] = 'completed'
            for field in ('immediate_pre_oss_affiliations',
                          'last_civilian_pre_service', 'other_pre_oss_affiliations'):
                for item in profile[field]:
                    item['identity_confidence'] = 'confirmed'
                    item['temporal_basis'] = 'documented_prewar'

    def test_public_snapshot_timestamp_is_data_derived(self) -> None:
        connection = sqlite3.connect(":memory:")
        connection.executescript(
            """
            CREATE TABLE person_entities (
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE sources (
                access_date TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE research_attempts (
                started_at TEXT NOT NULL,
                completed_at TEXT
            );
            INSERT INTO person_entities VALUES (
                '2026-01-02T03:04:05+00:00',
                '2026-02-03T03:04:05+00:00'
            );
            INSERT INTO sources VALUES (
                '2026-01-04',
                '2026-02-04T03:04:05+00:00'
            );
            INSERT INTO research_attempts VALUES (
                '2026-01-04T03:04:05Z',
                '2026-01-05T03:04:05Z'
            );
            """
        )
        first = public_snapshot_timestamp(connection)
        second = public_snapshot_timestamp(connection)
        self.assertEqual(first, "2026-01-05T03:04:05Z")
        self.assertEqual(first, second)

    def test_public_snapshot_timestamp_accepts_compact_timezone_offsets(self) -> None:
        with closing(sqlite3.connect(":memory:")) as connection:
            connection.executescript("""
                CREATE TABLE research_attempts (started_at TEXT NOT NULL, completed_at TEXT);
                INSERT INTO research_attempts VALUES
                    ('2026-12-06T19:30:00-0500', '2026-12-06T22:45:15-0500'),
                    ('2026-12-07T08:00:00+0545', '2026-12-07T09:15:00+0545'),
                    ('2026-12-07T03:00:00Z', NULL);
            """)
            self.assertEqual(public_snapshot_timestamp(connection), "2026-12-07T03:45:15Z")

    def test_json_gzip_is_deterministic(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "example.json"
            _write_json(path, {"example": "value"})
            first = path.with_suffix(".json.gz").read_bytes()
            _write_json(path, {"example": "value"})
            second = path.with_suffix(".json.gz").read_bytes()
            self.assertEqual(first, second)
            self.assertEqual(first[4:8], b"\x00\x00\x00\x00")

    def test_compressed_only_snapshot_is_identical_without_plain_copy(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            public = Path(directory) / "shard.json"
            snapshot = Path(directory) / "people.json"
            value = [{"name": "René", "claims": []}]
            _write_json(public, value)
            _write_json(snapshot, value, compressed_only=True)
            self.assertFalse(snapshot.exists())
            self.assertEqual(snapshot.with_suffix(".json.gz").read_bytes(),
                             public.with_suffix(".json.gz").read_bytes())
            self.assertEqual(gzip.decompress(snapshot.with_suffix(".json.gz").read_bytes()),
                             public.read_bytes())

    def test_manifest_contract_ignores_unrelated_duplicate_files(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paths = _canonical_public_manifest_paths(
                root / "data",
                root / "downloads",
                ["A", "other"],
            )
            relative = {str(path.relative_to(root)) for path in paths}
            self.assertIn("data/analytics.json", relative)
            self.assertIn("data/people/a.json.gz", relative)
            self.assertIn("data/people/other.json", relative)
            self.assertIn("downloads/personnel_public.jsonl", relative)
            self.assertNotIn("data/analytics 2.json", relative)
            self.assertNotIn("data/public_build_manifest 2.json", relative)
            self.assertNotIn("downloads/personnel_public 2.csv", relative)

    def test_masks_service_number(self) -> None:
        self.assertEqual(mask_serial("RA3389449"), "••••9449")
        self.assertIsNone(mask_serial(None))

    def test_recursively_redacts_private_identifiers_from_public_text(self) -> None:
        public = _redact_private_identifiers(
            {
                "note": "Exact 12345678 match.",
                "nested": ["Formatted AB 12-3456 match.", "X12345678Y is not exact."],
            },
            {"12345678", "AB123456"},
            {"AB 12-3456"},
        )
        self.assertEqual(public["note"], "Exact [private identifier omitted] match.")
        self.assertEqual(
            public["nested"],
            [
                "Formatted [private identifier omitted] match.",
                "X12345678Y is not exact.",
            ],
        )

    def test_masks_serial_number_printed_in_rank_column(self) -> None:
        self.assertEqual(
            public_rank_as_indexed("4302568", "4302568"),
            "Numeric identifier printed in rank column (masked)",
        )
        self.assertEqual(public_rank_as_indexed("2nd Lt", "1017696"), "2nd Lt")

    def test_masks_number_like_rank_without_normalized_serial(self) -> None:
        self.assertEqual(
            public_rank_as_indexed("123-45-6", None),
            "Number-like value printed in rank column (masked)",
        )
        self.assertEqual(
            public_rank_as_indexed("A-987654", "A987654"),
            "Numeric identifier printed in rank column (masked)",
        )
        self.assertEqual(public_rank_as_indexed("CAF-12", None), "CAF-12")

    def test_redacts_formatted_identifier_before_overlapping_component(self) -> None:
        public = _redact_private_identifiers(
            "Rank field: AA-12345678901.", {"AA12345678901", "12345678901"}, {"AA-12345678901"}
        )
        self.assertEqual(public, "Rank field: [private identifier omitted].")

    def test_source_projection_excludes_raw_serial_and_raw_line(self) -> None:
        row = FakeRow(
            source_record_id="row-1",
            last_name_raw="Example",
            first_name_raw="Jane",
            middle_initial_raw="A",
            rank_raw="Capt",
            serial_number_normalized="12345678",
            box_raw="1",
            notes_raw=None,
            archive_location="230/86/26/03",
            source_page=1,
            raw_row_text="Example Jane A Capt 12345678",
        )
        public = public_source_row(row)
        self.assertEqual(public["serial_masked"], "••••5678")
        self.assertNotIn("serial_number_normalized", public)
        self.assertNotIn("raw_row_text", public)
        self.assertNotIn("12345678", str(public))

    def test_source_projection_masks_serial_misplaced_in_rank_cell(self) -> None:
        row = FakeRow(
            source_record_id="row-2",
            last_name_raw="Berg",
            first_name_raw="John W",
            middle_initial_raw=None,
            rank_raw="4302568",
            serial_number_normalized="4302568",
            box_raw="51",
            notes_raw=None,
            archive_location="230/86/27/03",
            source_page=33,
        )
        public = public_source_row(row)
        self.assertEqual(
            public["rank_as_indexed"],
            "Numeric identifier printed in rank column (masked)",
        )
        self.assertEqual(public["serial_masked"], "••••2568")
        self.assertNotIn("4302568", str(public))

    def test_source_projection_withholds_sensitive_index_notes_only_in_public(self) -> None:
        row = FakeRow(
            source_record_id="row-4",
            last_name_raw="Example",
            first_name_raw="Jane",
            middle_initial_raw=None,
            rank_raw=None,
            serial_number_normalized=None,
            box_raw="1",
            archive_location="230/86/26/03",
            source_page=1,
        )
        for note in ("Dental", "MEDICAL file", "see health record"):
            row["notes_raw"] = note
            self.assertEqual(public_source_row(row)["notes_as_indexed"], "[note withheld]")
            self.assertEqual(row["notes_raw"], note)
        row["notes_raw"] = "photogra"
        self.assertEqual(public_source_row(row)["notes_as_indexed"], "photogra")

    def test_source_projection_uses_guarded_visual_name_correction(self) -> None:
        row = FakeRow(
            source_record_id="row-3",
            last_name_raw="Meegan",
            first_name_raw="Jospeh",
            middle_initial_raw=None,
            last_name="Meegan",
            first_name="Joseph",
            middle_name_or_initial=None,
            visual_review_status="reviewed_corrected",
            rank_raw="Caf-9",
            serial_number_normalized=None,
            box_raw="515",
            notes_raw=None,
            archive_location="230/86/36/06",
            source_page=315,
        )

        public = public_source_row(row)

        self.assertEqual(public["indexed_last_name"], "Meegan")
        self.assertEqual(public["indexed_first_name"], "Joseph")
        self.assertNotIn("Jospeh", str(public))

    def test_medium_affiliation_does_not_count_as_verified(self) -> None:
        profiles = [
            {
                "immediate_pre_oss_affiliations": [
                    {
                        "claim_confidence": "medium",
                        "publication_status": "publish_qualified",
                        "relationship_type": "student",
                    }
                ],
                "last_civilian_pre_service": [],
                "other_pre_oss_affiliations": [],
            },
            {
                "immediate_pre_oss_affiliations": [],
                "last_civilian_pre_service": [
                    {
                        "claim_confidence": "high",
                        "publication_status": "publish_qualified",
                        "relationship_type": "military_assignment",
                    }
                ],
                "other_pre_oss_affiliations": [],
            },
        ]
        self._add_verified_assessments(profiles)
        self.assertEqual(verified_affiliation_person_count(profiles), 1)

    def test_nonemployment_affiliation_does_not_count_as_verified_employer(
        self,
    ) -> None:
        profiles = [
            {
                "immediate_pre_oss_affiliations": [
                    {
                        "claim_confidence": "high",
                        "publication_status": "published",
                        "relationship_type": "student",
                    }
                ],
                "last_civilian_pre_service": [],
                "other_pre_oss_affiliations": [],
            },
            {
                "immediate_pre_oss_affiliations": [],
                "last_civilian_pre_service": [
                    {
                        "claim_confidence": "confirmed",
                        "publication_status": "published",
                        "relationship_type": "employment",
                        "organization_name_as_found": "Named Company",
                        "employer_name_status": "named",
                    }
                ],
                "other_pre_oss_affiliations": [],
            },
            {
                "immediate_pre_oss_affiliations": [],
                "last_civilian_pre_service": [],
                "other_pre_oss_affiliations": [
                    {
                        "claim_confidence": "high",
                        "publication_status": "publish_qualified",
                        "relationship_type": "self_employment",
                    }
                ],
            },
            {
                "immediate_pre_oss_affiliations": [],
                "last_civilian_pre_service": [],
                "other_pre_oss_affiliations": [
                    {
                        "claim_confidence": "high",
                        "publication_status": "publish_qualified",
                        "relationship_type": "employment",
                        "organization_name_as_found": None,
                    }
                ],
            },
        ]
        self._add_verified_assessments(profiles)
        self.assertEqual(verified_affiliation_person_count(profiles), 4)
        self.assertEqual(verified_employer_person_count(profiles), 2)

        unresolved = profiles[-1]["other_pre_oss_affiliations"][0]
        unresolved["organization_name_as_found"] = "a small newspaper"
        self.assertEqual(verified_employer_person_count(profiles), 2)
        unresolved["employer_name_status"] = "unnamed"
        unresolved["organization_id"] = "descriptive-placeholder"
        self.assertEqual(verified_employer_person_count(profiles), 2)

    def test_organization_projection_links_people_and_affiliation_citations(
        self,
    ) -> None:
        affiliation = {
            "affiliation_id": "affiliation-1",
            "organization_id": "organization-1",
            "immediate_pre_oss": True,
            "last_civilian_pre_service": False,
            "start_date": "1941",
        }
        claim = {
            "claim_id": "claim-1",
            "affiliation_id": "affiliation-1",
            "sources": [{"source_id": "source-1"}],
        }
        profiles = [
            {
                "person_id": "person-1",
                "display_name": "Example Person",
                "identity_status": "high_confidence",
                "research_status": "completed",
                "immediate_pre_oss_affiliations": [affiliation],
                "last_civilian_pre_service": [affiliation],
                "other_pre_oss_affiliations": [],
                "claims": [claim],
            }
        ]

        organizations = organization_linked_people(profiles)

        self.assertEqual(
            organizations["organization-1"][0]["display_name"],
            "Example Person",
        )
        self.assertEqual(
            organizations["organization-1"][0]["affiliations"],
            [affiliation],
        )
        self.assertEqual(
            organizations["organization-1"][0]["claims"][0]["sources"][0][
                "source_id"
            ],
            "source-1",
        )
        self.assertEqual(
            len(organizations["organization-1"][0]["affiliations"]), 1
        )
        self.assertEqual(len(organizations["organization-1"][0]["claims"]), 1)


if __name__ == "__main__":
    unittest.main()
