from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, ZipFile

from oss_research.checkpoints import export_adapter_checkpoints
from oss_research.db import connect, migrate
from oss_research.identity import build_identities
from oss_research.sources import army_bulk


def _record(identifier: str, name: str, occupation: str = "098") -> bytes:
    row = bytearray(b" " * 89 + b"\r\n")
    row[0:8] = identifier.encode("ascii")
    row[8 : 8 + len(name)] = name.encode("ascii")
    row[41:47] = b"420630"
    row[47:51] = b"PVT "
    row[69:72] = occupation.encode("ascii")
    return bytes(row)


class ArmyBulkTests(unittest.TestCase):
    def test_zip_and_dat_have_identical_candidates_and_no_extraction(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            payload = _record("12345678", "SMITH JOHN B")
            archive_path = root / "ASNEF.FIN.zip"
            raw_path = root / "private.dat"
            with ZipFile(archive_path, "w", ZIP_DEFLATED) as archive:
                archive.writestr(army_bulk.ARMY_BULK_MEMBER, payload)
            raw_path.write_bytes(payload)
            digest = hashlib.sha256(payload).hexdigest()
            row = army_bulk.IndexedRow("person", "row", 1, 1, "Smith", "John", "B", b"12345678", False)
            with patch.object(army_bulk, "ARMY_BULK_ARCHIVE_BYTES", archive_path.stat().st_size), patch.object(
                army_bulk, "ARMY_BULK_ARCHIVE_SHA256", hashlib.sha256(archive_path.read_bytes()).hexdigest()
            ), patch.object(army_bulk, "ARMY_BULK_BYTES", len(payload)), patch.object(army_bulk, "ARMY_BULK_RECORDS", 1):
                raw = army_bulk._verified_scan(raw_path, {row.identifier: [row]}, digest)
                zipped = army_bulk._verified_scan(archive_path, {row.identifier: [row]}, digest)
                self.assertEqual(raw[:3], zipped[:3])
                self.assertEqual(zipped[0][0].alignment, "name_agrees")
                self.assertEqual(zipped[3]["input_format"], "official_zip")
                self.assertFalse((root / army_bulk.ARMY_BULK_MEMBER).exists())

    def test_zip_rejects_changed_archive_and_invalid_payload_before_writing(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            conn = connect(root / "research.sqlite")
            self.addCleanup(conn.close)
            migrate(conn)
            payload = _record("12345678", "SMITH JOHN B")
            for filename in (army_bulk.ARMY_BULK_MEMBER, "../unexpected.dat"):
                with self.subTest(filename=filename):
                    archive_path = root / "ASNEF.FIN.zip"
                    with ZipFile(archive_path, "w", ZIP_DEFLATED) as archive:
                        archive.writestr(filename, payload)
                    with patch.object(army_bulk, "ARMY_BULK_ARCHIVE_BYTES", archive_path.stat().st_size), patch.object(
                        army_bulk, "ARMY_BULK_BYTES", len(payload)
                    ):
                        with self.assertRaisesRegex(ValueError, "archive SHA-256 mismatch"):
                            army_bulk.match_army_bulk(conn, archive_path)
                        archive_hash = hashlib.sha256(archive_path.read_bytes()).hexdigest()
                        with patch.object(army_bulk, "ARMY_BULK_ARCHIVE_SHA256", archive_hash):
                            error = "file SHA-256 mismatch" if filename == army_bulk.ARMY_BULK_MEMBER else "unexpected member"
                            with self.assertRaisesRegex(ValueError, error):
                                army_bulk.match_army_bulk(conn, archive_path, expected_sha256="0" * 64)
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM candidate_matches").fetchone()[0], 0)

    def test_waac_prefix_leads_need_compatible_name_and_auxiliary_code(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            connection = connect(root / "research.sqlite")
            try:
                migrate(connection)
                for pos, given, identifier in [(1, "Mae Alice", "123456"), (2, "Mae Amy", "123456"),
                                               (3, "Mae Joan", "223456"), (4, "Mae Rose", "323456")]:
                    with connection:
                        connection.execute(
                            """
                            INSERT INTO source_records(
                                source_record_id, source_pdf, source_pdf_sha256,
                                source_page, source_row_number, raw_row_text,
                                last_name_raw, first_name_raw, serial_number_raw,
                                display_name, normalized_name, last_name, first_name,
                                serial_number_normalized, personnel_category, parser_confidence,
                                ingested_at, parser_version
                            ) VALUES (?, 'fixture.pdf', 'fixture-sha256', 1, ?, ?, 'Smith', ?,
                                ?, ?, ?, 'Smith', ?, ?, 'unknown_or_indeterminate',
                                1.0, '2026-11-29T00:00:00Z', 'fixture')
                            """,
                            (f"row-{pos}", pos, f"Smith {given}", given, identifier,
                             f"{given} Smith", f"SMITH {given.upper()}", given, identifier),
                        )
                build_identities(connection)

                def auxiliary(serial, name, branch=b"8W"):
                    row = bytearray(_record(serial, name, "137"))
                    row[47:51] = b"AUX "
                    row[51:53] = branch
                    return bytes(row)

                payload = (auxiliary("A-123456", "SMITH MAE ALICE")
                           + auxiliary("A-223456", "SMITH MAE JUNE")
                           + auxiliary("A-323456", "SMITH MAE R", b"08"))
                path = root / "ASNEF.FIN.DAT"
                path.write_bytes(payload)
                expected = hashlib.sha256(payload).hexdigest()
                with patch.object(army_bulk, "ARMY_BULK_BYTES", len(payload)), patch.object(army_bulk, "ARMY_BULK_RECORDS", 3):
                    default = army_bulk.match_army_bulk(connection, path, expected_sha256=expected)
                    self.assertEqual(default["identity_candidates_total"], 0)
                    result = army_bulk.match_army_bulk(connection, path, expected_sha256=expected, include_waac_prefix=True)
                    self.assertEqual(result["waac_prefix_variants_considered"], 3)
                    self.assertEqual(result["waac_prefix_name_agreements"], 1)
                    self.assertEqual(result["shared_index_identifier_candidates"], 1)
                    self.assertEqual(result["matched_private_identifiers"], 0)
                    self.assertEqual(result["candidates_checkpointed_this_run"], 1)
                    rerun = army_bulk.match_army_bulk(connection, path, expected_sha256=expected, include_waac_prefix=True)
                    self.assertEqual(rerun["candidates_checkpointed_this_run"], 0)
                candidate, = connection.execute(
                    "SELECT candidate_label, evidence_json, match_assessment FROM candidate_matches WHERE candidate_url = ?",
                    (army_bulk.ARMY_BULK_URL,),
                ).fetchall()
                evidence = json.loads(candidate["evidence_json"])
                self.assertEqual(candidate["match_assessment"], "unreviewed")
                self.assertEqual(evidence["identifier_comparison_basis"], "waac_prefix_restored")
                self.assertFalse(evidence["private_identifier_agreement"])
                self.assertIn("archival review required", candidate["candidate_label"])
                self.assertNotIn("123456", candidate["evidence_json"])
                self.assertEqual(connection.execute("SELECT count(*) FROM research_attempts").fetchone()[0], 0)
                self.assertEqual(connection.execute("SELECT count(*) FROM claims").fetchone()[0], 0)
                checkpoint = root / "adapter.json"
                export_adapter_checkpoints(connection, checkpoint)
                self.assertIn(army_bulk.WAAC_PREFIX_VERSION, checkpoint.read_text(encoding="utf-8"))
                self.assertNotIn("123456", checkpoint.read_text(encoding="utf-8"))
            finally:
                connection.close()

    def test_conflict_triage_distinguishes_spacing_from_substantive_differences(self) -> None:
        self.assertEqual(
            army_bulk.conflict_triage("DeVico Ronnie A", "DE VICO RONNIE A", "name_conflict"),
            "spacing_or_punctuation_only",
        )
        self.assertEqual(
            army_bulk.conflict_triage("De-Weese Robert C Jr", "DE WEESE ROBERT C JR", "name_conflict"),
            "spacing_or_punctuation_only",
        )
        self.assertEqual(
            army_bulk.conflict_triage("Deveraux Joseph M Jr", "DEVEREAUX JOSEPH M JR", "name_conflict"),
            "substantive_name_difference",
        )
        self.assertEqual(
            army_bulk.conflict_triage("Devivi Peter P", "DELAMARTER GEORGE W", "name_conflict"),
            "substantive_name_difference",
        )
        self.assertEqual(
            army_bulk.conflict_triage("DeVico Ronnie A", "DE VICO RONNIE A", "name_agrees"),
            "not_a_name_conflict",
        )

    def test_printed_waac_prefix_is_not_counted_as_a_restored_prefix(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            conn = connect(root / "research.sqlite")
            try:
                migrate(conn)
                fixtures = [
                    ("r1", 1, 1, "Hannah", "A123456"),
                    ("r2", 1, 2, "Helena", "A-223456"),
                    ("r3", 2, 1, "Hazel", "123456"),  # Same comparison key, different name.
                    ("r4", 1, 3, "Harriet", "A323456"),  # Branch does not qualify.
                    ("r5", 1, 4, "Hester", "A423456"),  # Missing exact given name.
                ]
                conn.executemany(
                    """INSERT INTO source_records(
                         source_record_id, source_pdf, source_pdf_sha256, source_page,
                         source_row_number, raw_row_text, last_name_raw, first_name_raw,
                         serial_number_raw, display_name, normalized_name, last_name,
                         first_name, serial_number_normalized, personnel_category, parser_confidence,
                         ingested_at, parser_version
                       ) VALUES (?, 'fixture.pdf', 'fixture', ?, ?, 'fixture', 'Smith', ?,
                          ?, ?, ?, 'Smith', ?, ?, 'unknown_or_indeterminate', 1.0, '2026-11-30', 'fixture')""",
                    [(rid, page, row, first, field, f"{first} Smith", f"SMITH {first.upper()}", first, field)
                     for rid, page, row, first, field in fixtures],
                )
                conn.commit()
                build_identities(conn)

                def auxiliary(serial, name, branch=b"8W"):
                    raw = bytearray(_record(serial, name))
                    raw[47:51] = b"AUX "
                    raw[51:53] = branch
                    return bytes(raw)

                payload = (auxiliary("A-123456", "SMITH HANNAH")
                           + auxiliary("A-223456", "SMITH HELENA")
                           + auxiliary("A-323456", "SMITH HARRIET", b"08")
                           + auxiliary("A-423456", "SMITH HEATHER"))
                path = root / "ASNEF.FIN.DAT"
                path.write_bytes(payload)
                options = dict(expected_sha256=hashlib.sha256(payload).hexdigest())
                with patch.object(army_bulk, "ARMY_BULK_BYTES", len(payload)), patch.object(army_bulk, "ARMY_BULK_RECORDS", 4):
                    self.assertEqual(army_bulk.match_army_bulk(conn, path, **options)["identity_candidates_total"], 0)
                    opts = dict(options, include_waac_prefix=True)
                    result = army_bulk.match_army_bulk(conn, path, source_page=1, **opts)
                    self.assertEqual(result["waac_printed_prefix_fields_considered"], 4)
                    self.assertEqual(result["waac_printed_prefix_name_agreements"], 2)
                    self.assertEqual(result["shared_index_identifier_candidates"], 1)
                    self.assertEqual(result["candidates_checkpointed_this_run"], 2)
                    repeat = army_bulk.match_army_bulk(conn, path, **opts)
                    self.assertEqual(repeat["waac_prefix_variants_considered"], 1)
                    self.assertEqual(repeat["waac_prefix_name_agreements"], 0)
                    self.assertEqual(repeat["candidates_checkpointed_this_run"], 0)
                for row in conn.execute("SELECT evidence_json, match_assessment FROM candidate_matches"):
                    evidence = json.loads(row["evidence_json"])
                    self.assertEqual(evidence["identifier_comparison_basis"], "waac_prefix_as_printed")
                    self.assertTrue(evidence["private_identifier_agreement"])
                    self.assertEqual(row["match_assessment"], "unreviewed")
                    self.assertNotRegex(row["evidence_json"], r"[1-4]23456")
                checkpoint = root / "checkpoint.json"
                export_adapter_checkpoints(conn, checkpoint)
                self.assertIn(army_bulk.WAAC_PRINTED_PREFIX_VERSION, checkpoint.read_text(encoding="utf-8"))
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM research_attempts").fetchone()[0], 0)
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM claims").fetchone()[0], 0)
                self.assertEqual(conn.execute("SELECT serial_number_normalized FROM source_records WHERE source_record_id='r1'").fetchone()[0], "A123456")
            finally:
                conn.close()

    def test_bounded_checkpoint_keeps_name_conflicts_private_and_status_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            connection = connect(root / "research.sqlite")
            try:
                migrate(connection)
                names = [
                    ("row-john", 1, "Deull", "John", "B", "12345678"),
                    ("row-sol", 2, "Deull", "Sol", "NMI", "12345678"),
                    ("row-jane", 3, "Smith", "Jane", "", "87654321"),
                ]
                with connection:
                    for source_id, row_number, surname, given, middle, identifier in names:
                        connection.execute(
                            """
                            INSERT INTO source_records(
                                source_record_id, source_pdf, source_pdf_sha256,
                                source_page, source_row_number, raw_row_text,
                                last_name_raw, first_name_raw, middle_initial_raw,
                                serial_number_raw, display_name, normalized_name,
                                last_name, first_name, middle_name_or_initial,
                                serial_number_normalized, personnel_category,
                                parser_confidence, ingested_at, parser_version
                            ) VALUES (?, 'fixture.pdf', 'fixture-sha256', 1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                                      'unknown_or_indeterminate', 1.0, '2026-09-19T00:00:00Z', 'fixture')
                            """,
                            (
                                source_id,
                                row_number,
                                f"{surname} {given} {middle}",
                                surname,
                                given,
                                middle,
                                identifier,
                                f"{given} {middle} {surname}".replace("  ", " ").strip(),
                                f"{surname} {given} {middle}".strip().upper(),
                                surname,
                                given,
                                middle,
                                identifier,
                            ),
                        )
                build_identities(connection)
                payload = _record("12345678", "DEULL JOHN B") + _record("87654321", "SMITH JANE")
                path = root / "ASNEF.FIN.DAT"
                path.write_bytes(payload)
                expected_hash = hashlib.sha256(payload).hexdigest()
                with patch.object(army_bulk, "ARMY_BULK_BYTES", len(payload)), patch.object(
                    army_bulk, "ARMY_BULK_RECORDS", 2
                ):
                    preview = army_bulk.match_army_bulk(
                        connection, path, max_candidates=1, dry_run=True,
                        expected_sha256=expected_hash,
                    )
                    self.assertEqual(preview["identity_candidates_total"], 3)
                    self.assertEqual(preview["name_agreement_candidates"], 2)
                    self.assertEqual(preview["name_conflict_candidates"], 1)
                    self.assertEqual(preview["candidates_checkpointed_this_run"], 0)
                    self.assertEqual(connection.execute("SELECT COUNT(*) FROM candidate_matches WHERE candidate_url = ?", (army_bulk.ARMY_BULK_URL,)).fetchone()[0], 0)

                    for remaining in (2, 1, 0):
                        result = army_bulk.match_army_bulk(
                            connection, path, max_candidates=1,
                            expected_sha256=expected_hash,
                        )
                        self.assertEqual(result["candidates_remaining"], remaining)
                        self.assertEqual(result["candidates_checkpointed_this_run"], 1)

                    rows = list(connection.execute(
                        "SELECT evidence_json, candidate_identifier FROM candidate_matches WHERE candidate_url = ?",
                        (army_bulk.ARMY_BULK_URL,),
                    ))
                    self.assertEqual(len(rows), 3)
                    self.assertTrue(any(json.loads(row[0])["name_alignment"] == "name_conflict" for row in rows))
                    for row in rows:
                        self.assertNotIn("12345678", row[0] + row[1])
                        self.assertNotIn("87654321", row[0] + row[1])
                        self.assertIn("neither a named employer", row[0])

                    candidate_id = connection.execute(
                        "SELECT candidate_match_id FROM candidate_matches WHERE candidate_url = ? LIMIT 1",
                        (army_bulk.ARMY_BULK_URL,),
                    ).fetchone()[0]
                    with connection:
                        connection.execute(
                            "UPDATE candidate_matches SET match_assessment = 'rejected' WHERE candidate_match_id = ?",
                            (candidate_id,),
                        )
                    rerun = army_bulk.match_army_bulk(
                        connection, path, expected_sha256=expected_hash,
                    )
                    self.assertEqual(rerun["candidates_checkpointed_this_run"], 0)
                    self.assertEqual(connection.execute(
                        "SELECT match_assessment FROM candidate_matches WHERE candidate_match_id = ?",
                        (candidate_id,),
                    ).fetchone()[0], "rejected")

                self.assertEqual(connection.execute(
                    "SELECT COUNT(*) FROM person_entities WHERE research_status = 'not_started'"
                ).fetchone()[0], 3)
                self.assertEqual(connection.execute("SELECT COUNT(*) FROM affiliations").fetchone()[0], 0)
                self.assertEqual(connection.execute("SELECT COUNT(*) FROM research_attempts").fetchone()[0], 0)
            finally:
                connection.close()

    def test_wrong_checksum_fails_before_any_candidate_write(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            connection = connect(root / "research.sqlite")
            try:
                migrate(connection)
                payload = _record("12345678", "DEULL JOHN B")
                path = root / "ASNEF.FIN.DAT"
                path.write_bytes(payload)
                with patch.object(army_bulk, "ARMY_BULK_BYTES", len(payload)):
                    with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                        army_bulk.match_army_bulk(connection, path, expected_sha256="0" * 64)
                self.assertEqual(connection.execute("SELECT COUNT(*) FROM candidate_matches").fetchone()[0], 0)
            finally:
                connection.close()

    def test_page_scope_checkpoints_only_selected_rows_and_keeps_global_shared_flag(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            connection = connect(root / "research.sqlite")
            try:
                migrate(connection)
                rows = [
                    ("row-page-one", 1, 1, "Stewart", "Joseph", "E", "12345678"),
                    ("row-page-two", 2, 1, "Stewart", "John", "E", "12345678"),
                    ("row-other", 2, 2, "Stewart", "William", "D", "87654321"),
                ]
                with connection:
                    for source_id, page, row_number, surname, given, middle, identifier in rows:
                        connection.execute(
                            """
                            INSERT INTO source_records(
                                source_record_id, source_pdf, source_pdf_sha256,
                                source_page, source_row_number, raw_row_text,
                                last_name_raw, first_name_raw, middle_initial_raw,
                                serial_number_raw, display_name, normalized_name,
                                last_name, first_name, middle_name_or_initial,
                                serial_number_normalized, personnel_category,
                                parser_confidence, ingested_at, parser_version
                            ) VALUES (?, 'fixture.pdf', 'fixture-sha256', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                                      'unknown_or_indeterminate', 1.0, '2026-09-19T00:00:00Z', 'fixture')
                            """,
                            (
                                source_id,
                                page,
                                row_number,
                                f"{surname} {given} {middle}",
                                surname,
                                given,
                                middle,
                                identifier,
                                f"{given} {middle} {surname}",
                                f"{surname} {given} {middle}".upper(),
                                surname,
                                given,
                                middle,
                                identifier,
                            ),
                        )
                build_identities(connection)
                payload = _record("12345678", "STEWART JOSEPH E") + _record(
                    "87654321", "STEWART WILLIAM D"
                )
                path = root / "ASNEF.FIN.DAT"
                path.write_bytes(payload)
                expected_hash = hashlib.sha256(payload).hexdigest()
                with patch.object(army_bulk, "ARMY_BULK_BYTES", len(payload)), patch.object(
                    army_bulk, "ARMY_BULK_RECORDS", 2
                ):
                    result = army_bulk.match_army_bulk(
                        connection,
                        path,
                        source_page=1,
                        row_start=1,
                        row_end=1,
                        expected_sha256=expected_hash,
                    )
                self.assertEqual(result["eligible_index_rows"], 1)
                self.assertEqual(result["identity_candidates_total"], 1)
                self.assertEqual(result["shared_index_identifier_candidates"], 1)
                evidence = json.loads(
                    connection.execute(
                        "SELECT evidence_json FROM candidate_matches WHERE candidate_url = ?",
                        (army_bulk.ARMY_BULK_URL,),
                    ).fetchone()[0]
                )
                self.assertTrue(evidence["identifier_shared_by_multiple_index_people"])
                self.assertEqual(evidence["source_record_id"], "row-page-one")
            finally:
                connection.close()


if __name__ == "__main__":
    unittest.main()
