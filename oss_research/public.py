from __future__ import annotations

import csv
import gzip
import hashlib
import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

from .config import Settings
from .analytics import (
    build_analytics,
    eligible_affiliation,
    identified_employer_affiliation,
)
from .constants import (
    NAMESPACE_GENERIC,
    PUBLIC_DATA_VERSION,
    SOURCE_PDF_URL,
)
from .private_identifiers import identifier_values, rank_identifier_candidate
from .research_coverage import research_log_counts

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SITE_ROOT = PROJECT_ROOT / "site"
PUBLIC_ROOT = SITE_ROOT / "public"
GENERATED_ROOT = SITE_ROOT / "src" / "data" / "generated"
FULL_SERIAL_RE = re.compile(r"^[A-Z]{0,3}\d{5,10}$")
PRIVATE_IDENTIFIER_TOKEN_RE = re.compile(
    r"(?<![A-Za-z0-9])[A-Za-z0-9]{5,13}(?![A-Za-z0-9])"
)
PRIVATE_IDENTIFIER_REDACTION = "[private identifier omitted]"
# These collection-level National Archives records are evidence or finding
# aids, not item descriptions for an individual's OSS personnel jacket.
NON_PERSONNEL_FILE_NAIDS = frozenset({"1263923", "1593270"})
SENSITIVE_INDEX_NOTE_RE = re.compile(
    r"\b(?:dental|medical|psychiatr\w*|health\s+records?)\b",
    re.IGNORECASE,
)
PUBLIC_TIMESTAMP_COLUMNS = {
    # These dates come from reviewed evidence bundles and research attempts.
    # Database bookkeeping timestamps such as created_at, updated_at, and
    # ingested_at are intentionally excluded because a clean replay assigns
    # them afresh even when the historical research content is unchanged.
    "sources": ("access_date",),
    "research_attempts": ("started_at", "completed_at"),
}


def mask_serial(value: str | None) -> str | None:
    if not value:
        return None
    suffix = value[-4:] if len(value) >= 4 else value
    return f"••••{suffix}"


def public_personnel_catalog_id(value: str | None) -> str | None:
    """Return a Catalog-shaped item pointer, never a known collection or legacy reference."""
    if value is None:
        return None
    naid = value.strip()
    if not re.fullmatch(r"[1-9][0-9]*", naid) or naid in NON_PERSONNEL_FILE_NAIDS:
        return None
    return naid


def _private_identifier_values(
    connection: sqlite3.Connection,
) -> tuple[set[str], set[str]]:
    """Return normalized and unusually formatted private identifiers."""
    return identifier_values(connection)


def _redact_private_identifiers(
    value: object,
    normalized: set[str],
    formatted: set[str],
) -> object:
    """Recursively remove complete private identifiers from public values."""
    formatted_pattern = (
        re.compile(
            r"(?<![A-Za-z0-9])(?:"
            + "|".join(
                re.escape(item)
                for item in sorted(formatted, key=lambda item: (-len(item), item))
            )
            + r")(?![A-Za-z0-9])",
            flags=re.IGNORECASE,
        )
        if formatted
        else None
    )

    def visit(item: object) -> object:
        if isinstance(item, str):
            if formatted_pattern is not None:
                item = formatted_pattern.sub(PRIVATE_IDENTIFIER_REDACTION, item)
            return PRIVATE_IDENTIFIER_TOKEN_RE.sub(
                lambda match: (
                    PRIVATE_IDENTIFIER_REDACTION
                    if match.group(0).upper() in normalized
                    else match.group(0)
                ),
                item,
            )
        if isinstance(item, list):
            return [visit(child) for child in item]
        if isinstance(item, dict):
            return {key: visit(child) for key, child in item.items()}
        return item

    return visit(value)


def public_rank_as_indexed(
    rank_raw: str | None,
    serial_number_normalized: str | None,
) -> str | None:
    """Preserve rank text without publishing a serial misplaced in that cell."""
    if candidate := rank_identifier_candidate(rank_raw):
        if candidate == serial_number_normalized:
            return "Numeric identifier printed in rank column (masked)"
        return "Number-like value printed in rank column (masked)"
    return rank_raw


def public_source_row(row: sqlite3.Row) -> dict[str, object]:
    try:
        visually_corrected = row["visual_review_status"] == "reviewed_corrected"
    except (IndexError, KeyError):
        visually_corrected = False
    return {
        "source_record_id": row["source_record_id"],
        # Raw embedded-text cells remain immutable in SQLite. When a rendered
        # page has been human-reviewed and corrected, the public "indexed"
        # fields use those guarded normalized cells so the site reflects the
        # visible PDF rather than a hidden text-layer error.
        "indexed_last_name": (
            row["last_name"] if visually_corrected else row["last_name_raw"]
        ),
        "indexed_first_name": (
            row["first_name"] if visually_corrected else row["first_name_raw"]
        ),
        "indexed_middle": (
            row["middle_name_or_initial"]
            if visually_corrected
            else row["middle_initial_raw"]
        ),
        "rank_as_indexed": public_rank_as_indexed(
            row["rank_raw"], row["serial_number_normalized"]
        ),
        "serial_masked": mask_serial(row["serial_number_normalized"]),
        "box": row["box_raw"],
        "notes_as_indexed": (
            "[note withheld]"
            if SENSITIVE_INDEX_NOTE_RE.search(row["notes_raw"] or "")
            else row["notes_raw"]
        ),
        "archive_location": row["archive_location"],
        "pdf_page": row["source_page"],
        "pdf_url": f"{SOURCE_PDF_URL}#page={row['source_page']}",
    }


def _initial(value: str) -> str:
    initial = value[:1].upper()
    return initial if "A" <= initial <= "Z" else "other"


def public_person_redirects(connection: sqlite3.Connection, active_ids: set[str]) -> dict[str, str]:
    """Keep reviewed, formerly published IDs addressable without double counting."""
    supersessions = dict(connection.execute(
        "SELECT superseded_person_id, canonical_person_id FROM entity_supersessions ORDER BY superseded_person_id"
    ))
    redirects: dict[str, str] = {}
    for retired_id in supersessions:
        target = retired_id
        seen: set[str] = set()
        while target in supersessions:
            if target in seen:
                raise ValueError("Cycle in reviewed person supersessions.")
            seen.add(target)
            target = supersessions[target]
        if target not in active_ids or retired_id in active_ids:
            raise ValueError("Reviewed person supersession disagrees with the active profile set.")
        redirects[retired_id] = target
    return redirects


def public_snapshot_timestamp(connection: sqlite3.Connection) -> str:
    """Return a reproducible timestamp derived from durable data changes."""
    latest: str | None = None
    for table, candidate_columns in PUBLIC_TIMESTAMP_COLUMNS.items():
        columns = {
            str(row[1])
            for row in connection.execute(f'PRAGMA table_info("{table}")')
        }
        for column in candidate_columns:
            if column not in columns:
                continue
            row = connection.execute(
                f"""
                SELECT MAX(
                    strftime(
                        '%Y-%m-%dT%H:%M:%SZ',
                        CASE WHEN substr("{column}", -5) GLOB '[+-][0-9][0-9][0-9][0-9]'
                            THEN substr("{column}", 1, length("{column}") - 2)
                                || ':' || substr("{column}", -2)
                            ELSE "{column}"
                        END
                    )
                )
                FROM "{table}"
                """
            ).fetchone()
            value = row[0] if row else None
            if value and (latest is None or value > latest):
                latest = str(value)
    return latest or "1970-01-01T00:00:00Z"


def verified_affiliation_person_count(
    profiles: list[dict[str, object]],
) -> int:
    """Count people with publishable confirmed/high affiliations.

    This intentionally includes non-employment relationships such as military
    assignments and student status. It is a broader measure than verified
    employer coverage.
    """
    count = 0
    for profile in profiles:
        affiliations = [
            *profile["immediate_pre_oss_affiliations"],
            *profile["last_civilian_pre_service"],
            *profile["other_pre_oss_affiliations"],
        ]
        if any(
            eligible_affiliation(profile, affiliation)
            for affiliation in affiliations
        ):
            count += 1
    return count


def verified_employer_person_count(
    profiles: list[dict[str, object]],
) -> int:
    """Count people with publishable confirmed/high employment relationships."""
    count = 0
    for profile in profiles:
        affiliations = [
            *profile["immediate_pre_oss_affiliations"],
            *profile["last_civilian_pre_service"],
            *profile["other_pre_oss_affiliations"],
        ]
        if any(
            eligible_affiliation(profile, affiliation)
            and identified_employer_affiliation(affiliation)
            for affiliation in affiliations
        ):
            count += 1
    return count


def organization_linked_people(
    profiles: list[dict[str, object]],
) -> dict[str, list[dict[str, object]]]:
    """Build the reviewed person-and-evidence projection for organization pages."""
    grouped: dict[str, dict[str, dict[str, object]]] = defaultdict(dict)
    for profile in profiles:
        person_affiliations = [
            *profile["immediate_pre_oss_affiliations"],
            *profile["last_civilian_pre_service"],
            *profile["other_pre_oss_affiliations"],
        ]
        claims_by_affiliation = defaultdict(list)
        for claim in profile["claims"]:
            affiliation_id = claim["affiliation_id"]
            if affiliation_id:
                claims_by_affiliation[affiliation_id].append(claim)

        for affiliation in person_affiliations:
            organization_id = affiliation["organization_id"]
            if not organization_id:
                continue
            person_id = str(profile["person_id"])
            linked_person = grouped[str(organization_id)].setdefault(
                person_id,
                {
                    "person_id": person_id,
                    "display_name": profile["display_name"],
                    "identity_status": profile["identity_status"],
                    "research_status": profile["research_status"],
                    "affiliations": [],
                    "claims": [],
                },
            )
            affiliation_id = affiliation["affiliation_id"]
            if not any(
                item["affiliation_id"] == affiliation_id
                for item in linked_person["affiliations"]
            ):
                linked_person["affiliations"].append(dict(affiliation))
            existing_claim_ids = {
                item["claim_id"] for item in linked_person["claims"]
            }
            linked_person["claims"].extend(
                claim
                for claim in claims_by_affiliation.get(affiliation_id, [])
                if claim["claim_id"] not in existing_claim_ids
            )

    result: dict[str, list[dict[str, object]]] = {}
    for organization_id, people in grouped.items():
        linked_people = list(people.values())
        for person in linked_people:
            person["affiliations"].sort(
                key=lambda item: (
                    not item["immediate_pre_oss"],
                    not item["last_civilian_pre_service"],
                    str(item["start_date"] or ""),
                    str(item["affiliation_id"]),
                )
            )
            person["claims"].sort(key=lambda item: str(item["claim_id"]))
        result[organization_id] = sorted(
            linked_people,
            key=lambda item: (
                str(item["display_name"]).casefold(),
                str(item["person_id"]),
            ),
        )
    return result


def _write_json(path: Path, value: object, *, compressed_only: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n"
    if not compressed_only:
        path.write_text(payload, encoding="utf-8")
    compressed_path = path.with_suffix(path.suffix + ".gz")
    with compressed_path.open("wb") as raw_handle:
        with gzip.GzipFile(
            filename="",
            mode="wb",
            compresslevel=9,
            fileobj=raw_handle,
            mtime=0,
        ) as handle:
            handle.write(payload.encode("utf-8"))


def _write_csv(path: Path, rows: list[dict[str, object]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=fields,
            extrasaction="ignore",
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)


def _write_jsonl(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(
                json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n"
            )


def _canonical_public_manifest_paths(
    data_root: Path,
    downloads_root: Path,
    shard_keys: list[str],
) -> list[Path]:
    """Return only assets produced by the current public-data build.

    The working tree can contain unrelated or user-owned files. A manifest
    must never absorb those merely because they happen to exist under the
    output directories. Enumerating the build contract also prevents stale
    copies and Finder-style duplicate filenames from becoming release assets.
    """
    json_names = (
        "analytics.json",
        "organizations.json",
        "search-index.json",
        "sources.json",
        "stats.json",
    )
    paths = [
        path
        for name in json_names
        for path in (
            data_root / name,
            data_root / f"{name}.gz",
        )
    ]
    for key in sorted(shard_keys):
        name = f"{key.lower()}.json"
        paths.extend(
            (
                data_root / "people" / name,
                data_root / "people" / f"{name}.gz",
            )
        )
    paths.extend(
        downloads_root / name
        for name in (
            "affiliations_public.csv",
            "organizations_public.csv",
            "personnel_public.csv",
            "personnel_public.jsonl",
            "sources_public.csv",
        )
    )
    return sorted(paths)


def _published_affiliations(
    connection: sqlite3.Connection,
) -> dict[str, list[dict[str, object]]]:
    result: dict[str, list[dict[str, object]]] = defaultdict(list)
    for row in connection.execute(
        """
        SELECT a.*, o.canonical_name, o.historical_name, o.sector,
               o.organization_type, o.country AS organization_country,
               d.basis AS civilian_employment_basis, d.claim_id AS civilian_employment_claim_id,
               d.source_id AS civilian_employment_source_id,
               d.evidence_paraphrase AS civilian_employment_evidence
        FROM affiliations a
        LEFT JOIN organizations o USING(organization_id)
        LEFT JOIN documented_civilian_government_employments d USING(affiliation_id)
        WHERE a.publication_status IN ('published', 'publish_qualified', 'conflicting')
          AND a.claim_confidence IN ('confirmed', 'high', 'medium', 'conflicting')
        ORDER BY a.person_id, a.immediate_pre_oss DESC,
                 a.last_civilian_pre_service DESC, a.start_date, a.affiliation_id
        """
    ):
        item = {
            "affiliation_id": row["affiliation_id"],
            "organization_id": row["organization_id"],
            "organization_name_as_found": row["organization_name_as_found"],
            "employer_name_status": row["employer_name_status"],
            "canonical_organization": row["canonical_name"],
            "historical_organization": row["historical_name"],
            "role_title": row["role_title"],
            "occupation": row["occupation"],
            "relationship_type": row["relationship_type"],
            "start_date": row["start_date"],
            "end_date": row["end_date"],
            "date_precision": row["date_precision"],
            "city": row["city"],
            "state_or_region": row["state_or_region"],
            "country": row["country"],
            "immediate_pre_oss": bool(row["immediate_pre_oss"]),
            "last_civilian_pre_service": bool(row["last_civilian_pre_service"]),
            "temporal_basis": row["pre_oss_temporal_basis"],
            "identity_confidence": row["identity_confidence"],
            "claim_confidence": row["claim_confidence"],
            "source_quality": row["source_quality"],
            "publication_status": row["publication_status"],
            "sector": row["sector"],
            "organization_country": row["organization_country"],
        }
        if row["civilian_employment_source_id"] is not None:
            for column in ("civilian_employment_basis", "civilian_employment_claim_id",
                           "civilian_employment_source_id", "civilian_employment_evidence"):
                item[column] = row[column]
        result[row["person_id"]].append(item)
    return result


def _claims_and_sources(
    connection: sqlite3.Connection,
) -> tuple[dict[str, list[dict[str, object]]], list[dict[str, object]]]:
    sources = {
        row["source_id"]: {
            "source_id": row["source_id"],
            "stable_url": row["stable_url"],
            "archival_identifier": row["archival_identifier"],
            "title": row["title"],
            "author_creator": row["author_creator"],
            "repository_publisher": row["repository_publisher"],
            "publication_record_date": row["publication_record_date"],
            "locator": row["locator"],
            "access_date": row["access_date"],
            "source_quality": row["source_quality"],
            "collection_name": row["collection_name"],
            "document_number": row["document_number"],
            "rights_notes": row["rights_notes"],
        }
        for row in connection.execute("SELECT * FROM sources ORDER BY source_id")
    }
    claims: dict[str, list[dict[str, object]]] = defaultdict(list)
    for row in connection.execute(
        """
        SELECT * FROM claims
        WHERE publication_status IN ('published', 'publish_qualified', 'conflicting')
          AND claim_confidence IN ('confirmed', 'high', 'medium', 'conflicting')
        ORDER BY person_id, claim_id
        """
    ):
        linked = [
            {
                "source_id": link["source_id"],
                "support_type": link["support_type"],
                "locator_override": link["locator_override"],
                "excerpt_override": link["excerpt_override"],
                "source": sources[link["source_id"]],
            }
            for link in connection.execute(
                "SELECT * FROM claim_sources WHERE claim_id = ? ORDER BY source_id",
                (row["claim_id"],),
            )
        ]
        claims[row["person_id"]].append(
            {
                "claim_id": row["claim_id"],
                "affiliation_id": row["affiliation_id"],
                "claim_type": row["claim_type"],
                "claim_text": row["claim_text"],
                "evidence_excerpt": row["evidence_excerpt"],
                "evidence_paraphrase": row["evidence_paraphrase"],
                "identity_match_assessment": row["identity_match_assessment"],
                "temporal_assessment": row["temporal_assessment"],
                "source_quality": row["source_quality"],
                "claim_confidence": row["claim_confidence"],
                "publication_status": row["publication_status"],
                "match_notes": row["match_notes"],
                "sources": linked,
            }
        )
    used_source_ids = {
        link["source_id"]
        for person_claims in claims.values()
        for claim in person_claims
        for link in claim["sources"]
    }
    return claims, [sources[source_id] for source_id in sorted(used_source_ids)]


def _public_duplicate_group_labels(connection: sqlite3.Connection) -> dict[str, str]:
    """Expose a peer-group label without deriving it from a service number."""
    members: dict[str, list[str]] = defaultdict(list)
    for private_label, person_id in connection.execute(
        """
        SELECT possible_duplicate_group, person_id FROM person_entities
        WHERE possible_duplicate_group IS NOT NULL AND possible_duplicate_group <> ''
          AND person_id NOT IN (SELECT superseded_person_id FROM entity_supersessions)
        ORDER BY person_id
        """
    ):
        members[private_label].append(person_id)
    return {
        private_label: "duplicate-" + hashlib.sha256(
            (
                ("before-oss:public-duplicate-members:v1\0" + "\0".join(person_ids))
                if private_label.startswith("serial-conflict:")
                else private_label
            ).encode("utf-8")
        ).hexdigest()[:12]
        for private_label, person_ids in members.items()
    }


def build_public_data(
    connection: sqlite3.Connection,
    settings: Settings,
) -> dict[str, object]:
    PUBLIC_ROOT.mkdir(parents=True, exist_ok=True)
    GENERATED_ROOT.mkdir(parents=True, exist_ok=True)
    affiliations = _published_affiliations(connection)
    claims, public_sources = _claims_and_sources(connection)
    duplicate_labels = _public_duplicate_group_labels(connection)
    source_rows: dict[str, list[dict[str, object]]] = defaultdict(list)
    for row in connection.execute(
        """
        SELECT sr.*, psl.person_id
        FROM source_records sr
        JOIN person_source_links psl USING(source_record_id)
        ORDER BY sr.source_page, sr.source_row_number
        """
    ):
        source_rows[row["person_id"]].append(public_source_row(row))

    profiles: list[dict[str, object]] = []
    search_index: list[dict[str, object]] = []
    download_people: list[dict[str, object]] = []
    status_counts: Counter[str] = Counter()
    category_counts: Counter[str] = Counter()
    identity_counts: Counter[str] = Counter()
    officer_counts: Counter[str] = Counter()
    archival_counts: Counter[str] = Counter()
    for person in connection.execute(
        """
        SELECT * FROM person_entities
        WHERE person_id NOT IN (SELECT superseded_person_id FROM entity_supersessions)
        ORDER BY normalized_name, person_id
        """
    ):
        person_affiliations = affiliations.get(person["person_id"], [])
        immediate = [
            item for item in person_affiliations if item["immediate_pre_oss"]
        ]
        last_civilian = [
            item for item in person_affiliations if item["last_civilian_pre_service"]
        ]
        earlier = [
            item
            for item in person_affiliations
            if not item["immediate_pre_oss"] and not item["last_civilian_pre_service"]
        ]
        rows = source_rows.get(person["person_id"], [])
        research_status = person["research_status"]
        if research_status == "not_started":
            status_message = (
                "The documented minimum research protocol has not yet been completed "
                "for this indexed person."
            )
        elif research_status == "no_reliable_result_after_protocol":
            status_message = (
                "No reliable pre-OSS employer has yet been identified in the "
                "accessible sources reviewed."
            )
        elif research_status in {"in_progress", "candidate_found"}:
            status_message = (
                "Research is in progress. Discovery candidates are not presented "
                "as established facts until identity and chronology are reviewed."
            )
        else:
            status_message = person["next_action"] or (
                "This profile remains under documented review."
            )
        profile = {
            "person_id": person["person_id"],
            "display_name": person["display_name"],
            "normalized_name": person["normalized_name"],
            "name_variants": json.loads(person["name_variants_json"] or "[]"),
            "identity_status": person["identity_status"],
            "identity_evidence": person["identity_evidence"],
            "personnel_category": person["personnel_category"],
            "commissioned_officer": (
                None
                if person["commissioned_officer"] is None
                else bool(person["commissioned_officer"])
            ),
            "allied_or_foreign_personnel": (
                None
                if person["allied_or_foreign_personnel"] is None
                else bool(person["allied_or_foreign_personnel"])
            ),
            "possible_duplicate_group": duplicate_labels.get(person["possible_duplicate_group"]),
            "manual_review_required": bool(person["manual_review_required"]),
            "research_status": research_status,
            "research_status_message": status_message,
            "research_attempt_count": person["research_attempt_number"],
            "next_action": person["next_action"],
            "source_records": rows,
            "immediate_pre_oss_affiliations": immediate,
            "last_civilian_pre_service": last_civilian,
            "other_pre_oss_affiliations": earlier,
            "claims": claims.get(person["person_id"], []),
            "archival_file": {
                "indexed": bool(person["personnel_file_indexed"]),
                "digitized": (
                    None
                    if person["personnel_file_digitized"] is None
                    else bool(person["personnel_file_digitized"])
                ),
                "reviewed": bool(person["personnel_file_reviewed"]),
                "box": person["archive_box"],
                "location": person["archive_location"],
                "nara_catalog_id": public_personnel_catalog_id(person["nara_catalog_id"]),
                "review_priority": person["archival_review_priority"],
            },
        }
        profiles.append(profile)
        employer_names = sorted(
            {
                str(
                    item["canonical_organization"]
                    or item["organization_name_as_found"]
                    or ""
                )
                for item in person_affiliations
                if item["canonical_organization"]
                or item["organization_name_as_found"]
            }
        )
        sectors = sorted(
            {str(item["sector"]) for item in person_affiliations if item["sector"]}
        )
        countries = sorted(
            {
                str(item["organization_country"] or item["country"])
                for item in person_affiliations
                if item["organization_country"] or item["country"]
            }
        )
        ranks = sorted(
            {
                str(row["rank_as_indexed"])
                for row in rows
                if row["rank_as_indexed"]
            }
        )
        search_index.append(
            {
                "id": person["person_id"],
                "n": person["display_name"],
                "nn": person["normalized_name"],
                "v": profile["name_variants"],
                "e": employer_names,
                "r": ranks,
                "c": person["personnel_category"],
                "o": profile["commissioned_officer"],
                "s": sectors,
                "g": countries,
                "i": person["identity_status"],
                "rs": research_status,
                "ar": person["archival_review_priority"],
                "b": sorted({str(row["box"]) for row in rows if row["box"]}),
            }
        )
        first_source = rows[0] if rows else {}
        download_people.append(
            {
                "person_id": person["person_id"],
                "display_name": person["display_name"],
                "indexed_last_name": first_source.get("indexed_last_name"),
                "indexed_first_name": first_source.get("indexed_first_name"),
                "identity_status": person["identity_status"],
                "personnel_category": person["personnel_category"],
                "commissioned_officer": profile["commissioned_officer"],
                "research_status": research_status,
                "source_record_count": len(rows),
                "source_pdf_page": first_source.get("pdf_page"),
                "box": first_source.get("box"),
                "archive_location": first_source.get("archive_location"),
                "serial_masked": first_source.get("serial_masked"),
            }
        )
        status_counts[research_status] += 1
        category_counts[person["personnel_category"]] += 1
        identity_counts[person["identity_status"]] += 1
        officer_key = (
            "unknown"
            if profile["commissioned_officer"] is None
            else ("commissioned" if profile["commissioned_officer"] else "not_commissioned")
        )
        officer_counts[officer_key] += 1
        archival_counts[person["archival_review_priority"]] += 1

    people_count = len(profiles)
    attempted_people, inspected_people = research_log_counts(connection)
    verified_affiliation_people = verified_affiliation_person_count(profiles)
    verified_employer_people = verified_employer_person_count(profiles)
    archival_assessed = sum(
        1
        for profile in profiles
        if profile["archival_file"]["review_priority"] != "unassessed"
        or profile["archival_file"]["digitized"] is not None
        or profile["archival_file"]["reviewed"]
    )
    source_row_count = sum(len(value) for value in source_rows.values())
    stats = {
        "data_version": PUBLIC_DATA_VERSION,
        "generated_at": public_snapshot_timestamp(connection),
        "title": settings.site_title,
        "subtitle": settings.site_subtitle,
        "source_rows": source_row_count,
        "person_entities": people_count,
        "possible_duplicate_groups": len(
            {
                profile["possible_duplicate_group"]
                for profile in profiles
                if profile["possible_duplicate_group"]
            }
        ),
        "research_attempted_people": attempted_people,
        "research_attempt_percent": round(
            100 * attempted_people / people_count, 4
        ) if people_count else 0,
        "source_inspected_people": inspected_people,
        "source_inspection_percent": round(
            100 * inspected_people / people_count, 4
        ) if people_count else 0,
        "verified_affiliation_people": verified_affiliation_people,
        "verified_affiliation_percent": round(
            100 * verified_affiliation_people / people_count, 4
        ) if people_count else 0,
        "verified_employer_people": verified_employer_people,
        "verified_employer_percent": round(
            100 * verified_employer_people / people_count, 4
        ) if people_count else 0,
        "archival_review_assessed_people": archival_assessed,
        "archival_review_percent": round(
            100 * archival_assessed / people_count, 4
        ) if people_count else 0,
        "research_status_counts": dict(sorted(status_counts.items())),
        "personnel_category_counts": dict(sorted(category_counts.items())),
        "identity_status_counts": dict(sorted(identity_counts.items())),
        "commissioned_status_counts": dict(sorted(officer_counts.items())),
        "archival_review_counts": dict(sorted(archival_counts.items())),
        "published_claims": sum(len(profile["claims"]) for profile in profiles),
        "public_sources": len(public_sources),
        "nara_api_attribution_required": bool(public_sources),
        "analytics_policy": (
            "Default employer analytics count unique person entities with "
            "confirmed or high-confidence published employment at a named "
            "organization, or self-employment affiliations, with confirmed/high-confidence "
            "person and claim identity matches. Conflicts and uncertain "
            "temporal relationships are excluded. Verified-affiliation coverage "
            "is reported separately and may include military, government, "
            "student, volunteer, or professional relationships."
        ),
    }

    private_identifiers, formatted_private_identifiers = _private_identifier_values(
        connection
    )
    profiles = _redact_private_identifiers(
        profiles, private_identifiers, formatted_private_identifiers
    )
    search_index = _redact_private_identifiers(
        search_index, private_identifiers, formatted_private_identifiers
    )
    download_people = _redact_private_identifiers(
        download_people, private_identifiers, formatted_private_identifiers
    )
    affiliations = _redact_private_identifiers(
        affiliations, private_identifiers, formatted_private_identifiers
    )
    public_sources = _redact_private_identifiers(
        public_sources, private_identifiers, formatted_private_identifiers
    )

    shards: dict[str, list[dict[str, object]]] = defaultdict(list)
    for profile in profiles:
        shards[_initial(str(profile["display_name"]))].append(profile)
    data_root = PUBLIC_ROOT / "data"
    people_root = data_root / "people"
    for key, shard in sorted(shards.items()):
        _write_json(people_root / f"{key.lower()}.json", shard)
    _write_json(data_root / "search-index.json", search_index)
    _write_json(data_root / "stats.json", stats)
    _write_json(data_root / "sources.json", public_sources)

    # Astro reads a single compressed, build-only snapshot. The separate
    # public shards and search index remain byte-compatible with prior builds.
    _write_json(GENERATED_ROOT / "people.json", profiles, compressed_only=True)
    _write_json(GENERATED_ROOT / "person-redirects.json", public_person_redirects(
        connection, {str(profile["person_id"]) for profile in profiles}
    ))
    _write_json(GENERATED_ROOT / "stats.json", stats)
    _write_json(GENERATED_ROOT / "sources.json", public_sources)

    linked_people_by_organization = organization_linked_people(profiles)
    organizations = [
        {
            **dict(row),
            "linked_people": linked_people_by_organization.get(
                str(row["organization_id"]), []
            ),
        }
        for row in connection.execute(
            """
            SELECT o.organization_id, o.canonical_name, o.historical_name,
                   o.aliases_json, o.organization_type, o.sector, o.city,
                   o.state_or_region, o.country, o.parent_organization_id,
                   o.successor_organization_id, o.active_dates,
                   o.normalization_notes,
                   COUNT(DISTINCT a.person_id) AS documented_person_count
            FROM organizations o
            JOIN affiliations a USING(organization_id)
            WHERE a.publication_status IN ('published', 'publish_qualified')
              AND a.claim_confidence IN ('confirmed', 'high', 'medium')
            GROUP BY o.organization_id
            ORDER BY o.canonical_name
            """
        )
    ]
    organizations = _redact_private_identifiers(
        organizations, private_identifiers, formatted_private_identifiers
    )
    _write_json(GENERATED_ROOT / "organizations.json", organizations)
    _write_json(data_root / "organizations.json", organizations)
    analytics = build_analytics(profiles, organizations, stats)
    _write_json(GENERATED_ROOT / "analytics.json", analytics)
    _write_json(data_root / "analytics.json", analytics)

    downloads = PUBLIC_ROOT / "downloads"
    personnel_fields = [
        "person_id", "display_name", "indexed_last_name", "indexed_first_name",
        "identity_status", "personnel_category", "commissioned_officer",
        "research_status", "source_record_count", "source_pdf_page", "box",
        "archive_location", "serial_masked",
    ]
    _write_csv(downloads / "personnel_public.csv", download_people, personnel_fields)
    _write_jsonl(downloads / "personnel_public.jsonl", download_people)
    public_org_rows = [
        {
            key: row.get(key)
            for key in (
                "organization_id", "canonical_name", "historical_name",
                "organization_type", "sector", "city", "state_or_region",
                "country", "active_dates", "normalization_notes",
                "documented_person_count",
            )
        }
        for row in organizations
    ]
    _write_csv(
        downloads / "organizations_public.csv",
        public_org_rows,
        [
            "organization_id", "canonical_name", "historical_name",
            "organization_type", "sector", "city", "state_or_region",
            "country", "active_dates", "normalization_notes",
            "documented_person_count",
        ],
    )
    public_affiliation_rows = [
        {"person_id": person_id, **item}
        for person_id, items in affiliations.items()
        for item in items
    ]
    _write_csv(
        downloads / "affiliations_public.csv",
        public_affiliation_rows,
        [
            "affiliation_id", "person_id", "organization_id",
            "organization_name_as_found", "canonical_organization", "employer_name_status",
            "role_title", "occupation", "relationship_type", "start_date",
            "end_date", "date_precision", "city", "state_or_region", "country",
            "immediate_pre_oss", "last_civilian_pre_service",
            "temporal_basis", "identity_confidence", "claim_confidence",
            "source_quality", "publication_status", "sector",
            "civilian_employment_basis", "civilian_employment_claim_id",
            "civilian_employment_source_id", "civilian_employment_evidence",
        ],
    )
    _write_csv(
        downloads / "sources_public.csv",
        public_sources,
        [
            "source_id", "stable_url", "archival_identifier", "title",
            "author_creator", "repository_publisher",
            "publication_record_date", "locator", "access_date",
            "source_quality", "collection_name", "document_number",
            "rights_notes",
        ],
    )

    # Scan the public projection, not the source database, for forbidden field
    # names and obvious unmasked service-number values.
    serialized = json.dumps(
        {
            "profiles": profiles,
            "search_index": search_index,
            "downloads": download_people,
        },
        ensure_ascii=False,
    )
    forbidden_tokens = [
        "serial_number_raw",
        "serial_number_normalized",
        "raw_row_text",
        "research_notes",
        "last_error",
        "NARA_API_KEY",
        "x-api-key",
    ]
    leaked_tokens = [token for token in forbidden_tokens if token in serialized]
    if leaked_tokens:
        raise ValueError(f"Forbidden public fields detected: {leaked_tokens}")

    manifest_paths = _canonical_public_manifest_paths(
        data_root,
        downloads,
        list(shards),
    )
    missing_manifest_paths = [path for path in manifest_paths if not path.is_file()]
    if missing_manifest_paths:
        missing = [str(path.relative_to(PUBLIC_ROOT)) for path in missing_manifest_paths]
        raise ValueError(f"Expected public build assets are missing: {missing}")
    manifest_entries = [
        {
            "path": str(path.relative_to(PUBLIC_ROOT)),
            "size_bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
        for path in manifest_paths
    ]
    manifest = {
        "data_version": PUBLIC_DATA_VERSION,
        "generated_at": stats["generated_at"],
        "source_of_truth": "research/research.sqlite",
        "files": manifest_entries,
        "redaction_checks": {
            "forbidden_field_tokens": leaked_tokens,
            "passed": not leaked_tokens,
        },
    }
    _write_json(data_root / "public_build_manifest.json", manifest)
    return {
        "source_rows": source_row_count,
        "person_entities": people_count,
        "profile_shards": len(shards),
        "search_index_rows": len(search_index),
        "organizations": len(organizations),
        "published_affiliations": len(public_affiliation_rows),
        "published_claims": stats["published_claims"],
        "public_sources": len(public_sources),
        "research_attempted_people": attempted_people,
        "source_inspected_people": inspected_people,
        "verified_affiliation_people": verified_affiliation_people,
        "verified_employer_people": verified_employer_people,
        "archival_review_assessed_people": archival_assessed,
        "redaction_checks_passed": not leaked_tokens,
    }
