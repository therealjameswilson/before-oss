from __future__ import annotations

import importlib.util
import json
import sqlite3
from collections import Counter
from pathlib import Path

from oss_research.evidence import EvidenceBundle


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "generate_batch1061_bundle.py"


def load_generator():
    spec = importlib.util.spec_from_file_location("generate_batch1061_bundle", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_batch1061_is_complete_for_page_and_schema_valid() -> None:
    module = load_generator()
    payload = module.build_bundle()
    EvidenceBundle.model_validate(payload)
    assert len(module.PEOPLE) == 46
    assert len({value[0] for value in module.PEOPLE.values()}) == 46
    assert len(payload["sources"]) == 4
    assert payload["organizations"] == []
    assert len(payload["affiliations"]) == 12
    assert len(payload["claims"]) == 12
    assert len(payload["person_updates"]) == 46
    assert len(payload["research_attempts"]) == 46
    assert Counter(item["research_status"] for item in payload["person_updates"]) == {
        "requires_archival_review": 17,
        "occupation_only_found": 12,
        "needs_identity_review": 9,
        "conflicting_sources": 4,
        "verified_employer_found": 2,
        "documented_prewar_employer_found": 2,
    }
    assert all(
        item["research_status"] not in {"not_started", "in_progress", "candidate_found"}
        for item in payload["person_updates"]
    )


def test_batch1061_army_categories_are_qualified_not_employers() -> None:
    module = load_generator()
    affiliations = {item["key"]: item for item in module.affiliations()}
    assert set(module.ARMY_OCCUPATIONS) == {3, 4, 6, 8, 11, 12, 17, 18, 21, 35, 36, 42}
    for row in module.ARMY_OCCUPATIONS:
        affiliation = affiliations[module.army_affiliation_key(row)]
        assert "organization_key" not in affiliation
        assert "organization_name_as_found" not in affiliation
        assert affiliation["relationship_type"] == "unknown"
        assert affiliation["claim_confidence"] == "medium"
        assert affiliation["publication_status"] == "publish_qualified"
        assert affiliation["pre_oss_temporal_basis"] == "temporal_relation_uncertain"
        assert affiliation["immediate_pre_oss"] is False
        assert affiliation["last_civilian_pre_service"] is False
    assert module.ARMY_OCCUPATIONS[6][1:4] == (
        "781",
        "motor-vehicle mechanic or repairman",
        "Mechanics and repairmen, motor vehicle",
    )
    assert module.ARMY_OCCUPATIONS[8][1:4] == (
        "019",
        "mechanical engineer",
        "Engineers, mechanical",
    )


def test_batch1061_preserves_stronger_results_and_known_affiliations() -> None:
    module = load_generator()
    updates = {item["person_id"]: item for item in module.person_updates()}
    for row in module.VERIFIED_EMPLOYER_ROWS:
        update = updates[module.PEOPLE[row][0]]
        assert update["research_status"] == "verified_employer_found"
        assert "identity_status" not in update
        assert "identity_evidence" not in update
    for row in module.DOCUMENTED_PREWAR_ROWS:
        update = updates[module.PEOPLE[row][0]]
        assert update["research_status"] == "documented_prewar_employer_found"
        assert "identity_status" not in update
    for row in module.PRESERVE_HIGH_IDENTITY_ARCHIVAL_ROWS:
        update = updates[module.PEOPLE[row][0]]
        assert update["research_status"] == "requires_archival_review"
        assert "identity_status" not in update
        assert "identity_evidence" not in update


def test_batch1061_probable_and_conflicting_candidates_do_not_gain_occupations() -> None:
    module = load_generator()
    updates = {item["person_id"]: item for item in module.person_updates()}
    affiliation_people = {item["person_id"] for item in module.affiliations()}
    for row in module.IDENTITY_REVIEW_ROWS:
        assert updates[module.PEOPLE[row][0]]["research_status"] == "needs_identity_review"
        assert module.PEOPLE[row][0] not in affiliation_people
    for row in module.CONFLICT_ROWS:
        assert updates[module.PEOPLE[row][0]]["research_status"] == "conflicting_sources"
        assert module.PEOPLE[row][0] not in affiliation_people


def test_batch1061_adds_only_occupation_claims() -> None:
    module = load_generator()
    assert {item["claim_type"] for item in module.claims()} == {"occupation"}
    assert {item["key"] for item in module.affiliations()} == {
        item["affiliation_key"] for item in module.claims()
    }


def test_batch1061_attempts_continue_history_and_omit_private_values() -> None:
    module = load_generator()
    attempts = {item["person_id"]: item for item in module.research_attempts()}
    assert attempts[module.PEOPLE[1][0]]["attempt_number"] == 2
    assert {
        item["attempt_number"]
        for person_id, item in attempts.items()
        if person_id != module.PEOPLE[1][0]
    } == {6}
    assert len(attempts) == 46
    serialized = json.dumps(module.build_bundle())
    connection = sqlite3.connect(ROOT / "research" / "research.sqlite")
    forbidden_values = {
        str(row[0])
        for row in connection.execute(
            "SELECT serial_number_raw FROM source_records "
            "WHERE source_page = 316 AND serial_number_raw IS NOT NULL "
            "AND TRIM(serial_number_raw) <> ''"
        )
    }
    connection.close()
    assert forbidden_values
    for forbidden in forbidden_values:
        assert forbidden not in serialized
    assert "candidate_identifier" not in serialized
    assert "bulk_record_ordinal" not in serialized


def test_batch1061_matches_all_linked_page316_people() -> None:
    module = load_generator()
    connection = sqlite3.connect(ROOT / "research" / "research.sqlite")
    rows = connection.execute(
        "SELECT sr.source_row_number, psl.person_id, sr.display_name, sr.box_raw "
        "FROM source_records sr JOIN person_source_links psl "
        "ON psl.source_record_id = sr.source_record_id "
        "WHERE sr.source_page = 316 ORDER BY sr.source_row_number"
    ).fetchall()
    connection.close()
    assert len(rows) == 46
    assert {
        row_number: (person_id, display_name, box)
        for row_number, person_id, display_name, box in rows
    } == module.PEOPLE
