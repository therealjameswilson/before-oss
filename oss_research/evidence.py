from __future__ import annotations

import json
import sqlite3
import uuid
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .constants import NAMESPACE_GENERIC
from .db import utc_now

GENERIC_NAMESPACE = uuid.UUID(NAMESPACE_GENERIC)


def _stable_id(kind: str, key: str) -> str:
    return str(uuid.uuid5(GENERIC_NAMESPACE, f"reviewed-evidence:{kind}:{key}"))


def _word_count(value: str | None) -> int:
    return len((value or "").split())


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SourceInput(StrictModel):
    key: str = Field(min_length=1)
    source_id: str | None = Field(
        default=None,
        pattern=r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
    )
    stable_url: str | None = None
    archival_identifier: str | None = None
    title: str = Field(min_length=1)
    author_creator: str | None = None
    repository_publisher: str = Field(min_length=1)
    publication_record_date: str | None = None
    locator: str | None = None
    access_date: str = Field(min_length=1)
    source_quality: Literal[
        "A_direct_official",
        "B_authoritative_institutional",
        "C_reputable_contemporary_or_scholarly",
        "D_correlative_or_secondary",
        "E_discovery_only",
    ]
    collection_name: str | None = None
    document_number: str | None = None
    rights_notes: str | None = None

    @model_validator(mode="after")
    def require_pointer(self) -> SourceInput:
        if not self.stable_url and not self.archival_identifier:
            raise ValueError("A source needs a stable URL or archival identifier.")
        return self


class OrganizationInput(StrictModel):
    key: str = Field(min_length=1)
    organization_id: str | None = Field(
        default=None,
        pattern=r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
    )
    canonical_name: str = Field(min_length=1)
    historical_name: str | None = None
    aliases: list[str] = Field(default_factory=list)
    organization_type: str | None = None
    sector: Literal[
        "academia_and_research",
        "federal_government",
        "state_or_local_government",
        "military",
        "law",
        "journalism_and_media",
        "finance_and_banking",
        "business_and_industry",
        "advertising_and_public_relations",
        "medicine_and_public_health",
        "engineering_science_and_technology",
        "arts_and_culture",
        "labor_nonprofit_and_religion",
        "self_employed",
        "student",
        "unemployed_or_retired",
        "unknown",
    ]
    city: str | None = None
    state_or_region: str | None = None
    country: str | None = None
    parent_organization_id: str | None = Field(
        default=None,
        pattern=r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
    )
    successor_organization_id: str | None = Field(
        default=None,
        pattern=r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
    )
    active_dates: str | None = None
    normalization_notes: str | None = None


class AffiliationInput(StrictModel):
    key: str = Field(min_length=1)
    person_id: str = Field(min_length=1)
    organization_key: str | None = None
    organization_name_as_found: str | None = None
    employer_name_status: Literal["named", "unnamed"] | None = None
    role_title: str | None = None
    occupation: str | None = None
    relationship_type: Literal[
        "employment",
        "self_employment",
        "military_assignment",
        "government_assignment",
        "student",
        "unemployed",
        "retired",
        "volunteer",
        "professional_affiliation",
        "unknown",
    ]
    start_date: str | None = None
    end_date: str | None = None
    date_precision: str | None = None
    city: str | None = None
    state_or_region: str | None = None
    country: str | None = None
    immediate_pre_oss: bool = False
    last_civilian_pre_service: bool = False
    pre_oss_temporal_basis: Literal[
        "explicit_immediate",
        "strongly_date_bounded",
        "probable_immediate",
        "documented_prewar",
        "temporal_relation_uncertain",
    ]
    identity_confidence: Literal[
        "confirmed",
        "high_confidence",
        "probable",
        "ambiguous",
        "conflicting",
        "unresolved",
    ]
    claim_confidence: Literal[
        "confirmed", "high", "medium", "low", "unresolved", "conflicting"
    ]
    source_quality: Literal[
        "A_direct_official",
        "B_authoritative_institutional",
        "C_reputable_contemporary_or_scholarly",
        "D_correlative_or_secondary",
        "E_discovery_only",
    ]
    publication_status: Literal[
        "draft",
        "needs_review",
        "publish_qualified",
        "published",
        "withheld_low_confidence",
        "conflicting",
        "rejected",
    ]
    research_notes: str | None = None

    @model_validator(mode="after")
    def check_employer_name_status(self) -> AffiliationInput:
        if self.employer_name_status is not None and self.relationship_type != "employment":
            raise ValueError("Employer name status is applicable to employment only.")
        if self.employer_name_status == "named" and not (
            self.organization_key or (self.organization_name_as_found or "").strip()
        ):
            raise ValueError("A named employer requires a name or organization.")
        return self


class ClaimSourceInput(StrictModel):
    source_key: str = Field(min_length=1)
    support_type: Literal["supports", "contradicts", "context_only"] = "supports"
    locator_override: str | None = None
    excerpt_override: str | None = None

    @model_validator(mode="after")
    def limit_excerpt(self) -> ClaimSourceInput:
        if _word_count(self.excerpt_override) > 25:
            raise ValueError("Public source excerpts may not exceed 25 words.")
        return self


class ClaimInput(StrictModel):
    key: str = Field(min_length=1)
    person_id: str = Field(min_length=1)
    affiliation_key: str | None = None
    claim_type: Literal[
        "identity",
        "immediate_pre_oss_affiliation",
        "last_civilian_pre_service",
        "other_pre_oss_affiliation",
        "occupation",
        "archival_file_status",
        "organization_normalization",
    ]
    claim_text: str = Field(min_length=1)
    evidence_excerpt: str | None = None
    evidence_paraphrase: str = Field(min_length=1)
    identity_match_assessment: str = Field(min_length=1)
    temporal_assessment: str = Field(min_length=1)
    source_quality: Literal[
        "A_direct_official",
        "B_authoritative_institutional",
        "C_reputable_contemporary_or_scholarly",
        "D_correlative_or_secondary",
        "E_discovery_only",
    ]
    claim_confidence: Literal[
        "confirmed", "high", "medium", "low", "unresolved", "conflicting"
    ]
    publication_status: Literal[
        "draft",
        "needs_review",
        "publish_qualified",
        "published",
        "withheld_low_confidence",
        "conflicting",
        "rejected",
    ]
    match_notes: str = Field(min_length=1)
    sources: list[ClaimSourceInput] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_public_claim(self) -> ClaimInput:
        if _word_count(self.evidence_excerpt) > 25:
            raise ValueError("Public evidence excerpts may not exceed 25 words.")
        source_keys = [source.source_key for source in self.sources]
        if len(source_keys) != len(set(source_keys)):
            raise ValueError("A claim cannot cite the same source key twice; combine the locators.")
        if self.publication_status in {"published", "publish_qualified"}:
            if not self.sources:
                raise ValueError("A public claim must link to at least one source.")
            if self.claim_confidence not in {"confirmed", "high", "medium"}:
                raise ValueError("Low or unresolved claims cannot be public facts.")
        return self


class PersonUpdateInput(StrictModel):
    person_id: str = Field(min_length=1)
    identity_status: Literal[
        "confirmed",
        "high_confidence",
        "probable",
        "ambiguous",
        "conflicting",
        "unresolved",
    ] | None = None
    identity_evidence: str | None = None
    name_variants: list[str] | None = None
    replace_name_variants: bool = False
    personnel_category: Literal[
        "commissioned_army_officer",
        "commissioned_coast_guard_officer",
        "commissioned_marine_corps_officer",
        "commissioned_naval_officer",
        "warrant_officer",
        "enlisted_army_personnel",
        "enlisted_coast_guard_personnel",
        "enlisted_marine_corps_personnel",
        "enlisted_naval_personnel",
        "civilian_professional_or_administrative_grade",
        "foreign_or_allied_military_personnel",
        "temporary_contract_or_special_personnel",
        "unknown_or_indeterminate",
    ] | None = None
    commissioned_officer: bool | None = None
    allied_or_foreign_personnel: bool | None = None
    manual_review_required: bool | None = None
    possible_duplicate_group: str | None = None
    research_status: Literal[
        "not_started",
        "in_progress",
        "candidate_found",
        "needs_identity_review",
        "needs_temporal_review",
        "verified_employer_found",
        "documented_prewar_employer_found",
        "occupation_only_found",
        "conflicting_sources",
        "no_reliable_result_after_protocol",
        "blocked_by_source_access",
        "requires_archival_review",
        "completed",
    ] | None = None
    next_action: str | None = None
    personnel_file_digitized: bool | None = None
    personnel_file_reviewed: bool | None = None
    nara_catalog_id: str | None = None
    archival_review_priority: Literal[
        "unassessed", "low", "medium", "high", "critical", "not_required"
    ] | None = None


class ResearchAttemptInput(StrictModel):
    key: str = Field(min_length=1)
    research_attempt_id: str | None = None
    person_id: str = Field(min_length=1)
    source_adapter: str = Field(min_length=1)
    query_text: str | None = None
    query_variant_type: str | None = None
    request_fingerprint: str | None = None
    started_at: str = Field(min_length=1)
    completed_at: str | None = None
    outcome: Literal[
        "planned",
        "searched",
        "candidate_found",
        "source_reviewed",
        "candidate_rejected",
        "no_result",
        "blocked",
        "error",
        "skipped_budget",
    ]
    sources_reviewed: int = Field(default=0, ge=0)
    candidate_sources_rejected: int = Field(default=0, ge=0)
    rejection_reasons: str | None = None
    research_notes: str | None = None
    next_action: str | None = None
    last_error_redacted: str | None = None
    attempt_number: int = Field(gt=0)
    research_agent_version: str = Field(min_length=1)


class EvidenceBundle(StrictModel):
    bundle_version: str = Field(min_length=1)
    reviewer: str = Field(min_length=1)
    sources: list[SourceInput] = Field(default_factory=list)
    organizations: list[OrganizationInput] = Field(default_factory=list)
    affiliations: list[AffiliationInput] = Field(default_factory=list)
    claims: list[ClaimInput] = Field(default_factory=list)
    person_updates: list[PersonUpdateInput] = Field(default_factory=list)
    research_attempts: list[ResearchAttemptInput] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_keys(self) -> EvidenceBundle:
        for label, values in (
            ("source", self.sources),
            ("organization", self.organizations),
            ("affiliation", self.affiliations),
            ("claim", self.claims),
            ("research attempt", self.research_attempts),
        ):
            keys = [value.key for value in values]
            if len(keys) != len(set(keys)):
                raise ValueError(f"Duplicate {label} keys in evidence bundle.")
        source_keys = {value.key for value in self.sources}
        organization_keys = {value.key for value in self.organizations}
        affiliation_keys = {value.key for value in self.affiliations}
        for affiliation in self.affiliations:
            if (
                affiliation.organization_key
                and affiliation.organization_key not in organization_keys
            ):
                raise ValueError("Affiliation references an unknown organization key.")
        for claim in self.claims:
            if claim.affiliation_key and claim.affiliation_key not in affiliation_keys:
                raise ValueError("Claim references an unknown affiliation key.")
            if any(link.source_key not in source_keys for link in claim.sources):
                raise ValueError("Claim references an unknown source key.")
        return self


def import_reviewed_evidence(
    connection: sqlite3.Connection,
    path: Path,
) -> dict[str, int]:
    bundle = EvidenceBundle.model_validate_json(path.read_text(encoding="utf-8"))
    now = utc_now()
    first_attempt: dict[str, ResearchAttemptInput] = {}
    last_completed_attempt: dict[str, ResearchAttemptInput] = {}
    # Research dates describe the documented work, not when a reviewer
    # happened to import a copy of the evidence. Do not assign dates from
    # planned/skipped requests or from metadata-only updates.
    for attempt in sorted(bundle.research_attempts, key=lambda item: (item.attempt_number, item.key)):
        if attempt.outcome in {"planned", "skipped_budget"}:
            continue
        first_attempt.setdefault(attempt.person_id, attempt)
        if attempt.completed_at is not None:
            last_completed_attempt[attempt.person_id] = attempt
    source_ids = {
        value.key: value.source_id or _stable_id("source", value.key)
        for value in bundle.sources
    }
    superseded_generated_source_ids = {
        _stable_id("source", value.key)
        for value in bundle.sources
        if value.source_id and value.source_id != _stable_id("source", value.key)
    }
    organization_ids = {
        value.key: value.organization_id or _stable_id("organization", value.key)
        for value in bundle.organizations
    }
    superseded_generated_organization_ids = {
        _stable_id("organization", value.key)
        for value in bundle.organizations
        if value.organization_id
        and value.organization_id != _stable_id("organization", value.key)
    }
    affiliation_ids = {
        value.key: _stable_id("affiliation", value.key)
        for value in bundle.affiliations
    }
    claim_ids = {value.key: _stable_id("claim", value.key) for value in bundle.claims}

    referenced_people = {
        *(value.person_id for value in bundle.affiliations),
        *(value.person_id for value in bundle.claims),
        *(value.person_id for value in bundle.person_updates),
        *(value.person_id for value in bundle.research_attempts),
    }
    referenced_people_params = tuple(sorted(referenced_people))
    people = {
        row["person_id"]
        for row in connection.execute(
            "SELECT person_id FROM person_entities WHERE person_id IN ({})".format(
                ",".join("?" for _ in referenced_people_params)
                or "NULL"
            ),
            referenced_people_params,
        )
    }
    missing_people = referenced_people - people
    if missing_people:
        raise ValueError(f"Unknown person IDs: {sorted(missing_people)}")

    with connection:
        for source in bundle.sources:
            connection.execute(
                """
                INSERT INTO sources(
                    source_id, stable_url, archival_identifier, title,
                    author_creator, repository_publisher, publication_record_date,
                    locator, access_date, source_quality, collection_name,
                    document_number, rights_notes, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(source_id) DO UPDATE SET
                    stable_url=excluded.stable_url,
                    archival_identifier=excluded.archival_identifier,
                    title=excluded.title,
                    author_creator=excluded.author_creator,
                    repository_publisher=excluded.repository_publisher,
                    publication_record_date=excluded.publication_record_date,
                    locator=excluded.locator,
                    access_date=excluded.access_date,
                    source_quality=excluded.source_quality,
                    collection_name=excluded.collection_name,
                    document_number=excluded.document_number,
                    rights_notes=excluded.rights_notes
                """,
                (
                    source_ids[source.key],
                    source.stable_url,
                    source.archival_identifier,
                    source.title,
                    source.author_creator,
                    source.repository_publisher,
                    source.publication_record_date,
                    source.locator,
                    source.access_date,
                    source.source_quality,
                    source.collection_name,
                    source.document_number,
                    source.rights_notes,
                    now,
                ),
            )
        for organization in bundle.organizations:
            connection.execute(
                """
                INSERT INTO organizations(
                    organization_id, canonical_name, historical_name, aliases_json,
                    organization_type, sector, city, state_or_region, country,
                    active_dates, normalization_notes, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(organization_id) DO UPDATE SET
                    canonical_name=excluded.canonical_name,
                    historical_name=excluded.historical_name,
                    aliases_json=excluded.aliases_json,
                    organization_type=excluded.organization_type,
                    sector=excluded.sector,
                    city=excluded.city,
                    state_or_region=excluded.state_or_region,
                    country=excluded.country,
                    active_dates=excluded.active_dates,
                    normalization_notes=excluded.normalization_notes,
                    updated_at=excluded.updated_at
                """,
                (
                    organization_ids[organization.key],
                    organization.canonical_name,
                    organization.historical_name,
                    json.dumps(organization.aliases, ensure_ascii=False),
                    organization.organization_type,
                    organization.sector,
                    organization.city,
                    organization.state_or_region,
                    organization.country,
                    organization.active_dates,
                    organization.normalization_notes,
                    now,
                    now,
                ),
            )
        # Resolve organization relationships after all bundle organizations
        # exist, so the parent or successor can be declared in either order.
        for organization in bundle.organizations:
            parent = organization.parent_organization_id
            successor = organization.successor_organization_id
            if parent is None and successor is None:
                continue
            organization_id = organization_ids[organization.key]
            if organization_id in (parent, successor):
                raise ValueError("An organization cannot be its own parent or successor.")
            for related_id in {parent, successor} - {None}:
                if connection.execute(
                    "SELECT 1 FROM organizations WHERE organization_id=?", (related_id,)
                ).fetchone() is None:
                    raise ValueError("An organization relationship refers to an unknown organization.")
            connection.execute(
                """
                UPDATE organizations SET
                    parent_organization_id = COALESCE(?, parent_organization_id),
                    successor_organization_id = COALESCE(?, successor_organization_id)
                WHERE organization_id = ?
                """,
                (parent, successor, organization_id),
            )
        for affiliation in bundle.affiliations:
            connection.execute(
                """
                INSERT INTO affiliations(
                    affiliation_id, person_id, organization_id,
                    organization_name_as_found, employer_name_status, role_title, occupation,
                    relationship_type, start_date, end_date, date_precision,
                    city, state_or_region, country, immediate_pre_oss,
                    last_civilian_pre_service, pre_oss_temporal_basis,
                    identity_confidence, claim_confidence, source_quality,
                    publication_status, research_notes, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(affiliation_id) DO UPDATE SET
                    organization_id=excluded.organization_id,
                    organization_name_as_found=excluded.organization_name_as_found,
                    employer_name_status=CASE WHEN excluded.relationship_type = 'employment'
                        THEN COALESCE(excluded.employer_name_status, affiliations.employer_name_status)
                        ELSE NULL END,
                    role_title=excluded.role_title,
                    occupation=excluded.occupation,
                    relationship_type=excluded.relationship_type,
                    start_date=excluded.start_date,
                    end_date=excluded.end_date,
                    date_precision=excluded.date_precision,
                    city=excluded.city,
                    state_or_region=excluded.state_or_region,
                    country=excluded.country,
                    immediate_pre_oss=excluded.immediate_pre_oss,
                    last_civilian_pre_service=excluded.last_civilian_pre_service,
                    pre_oss_temporal_basis=excluded.pre_oss_temporal_basis,
                    identity_confidence=excluded.identity_confidence,
                    claim_confidence=excluded.claim_confidence,
                    source_quality=excluded.source_quality,
                    publication_status=excluded.publication_status,
                    research_notes=excluded.research_notes,
                    updated_at=excluded.updated_at
                """,
                (
                    affiliation_ids[affiliation.key],
                    affiliation.person_id,
                    (
                        organization_ids[affiliation.organization_key]
                        if affiliation.organization_key
                        else None
                    ),
                    affiliation.organization_name_as_found,
                    affiliation.employer_name_status,
                    affiliation.role_title,
                    affiliation.occupation,
                    affiliation.relationship_type,
                    affiliation.start_date,
                    affiliation.end_date,
                    affiliation.date_precision,
                    affiliation.city,
                    affiliation.state_or_region,
                    affiliation.country,
                    int(affiliation.immediate_pre_oss),
                    int(affiliation.last_civilian_pre_service),
                    affiliation.pre_oss_temporal_basis,
                    affiliation.identity_confidence,
                    affiliation.claim_confidence,
                    affiliation.source_quality,
                    affiliation.publication_status,
                    affiliation.research_notes,
                    now,
                    now,
                ),
            )
        # A reviewed bundle can redirect a formerly bundle-generated
        # organization to an existing canonical organization. Remove only the
        # old deterministic row and only when no affiliation still references
        # it; no broader name-based merge is attempted here.
        for organization_id in superseded_generated_organization_ids:
            connection.execute(
                """
                DELETE FROM organizations
                WHERE organization_id = ?
                  AND NOT EXISTS (
                    SELECT 1 FROM affiliations
                    WHERE affiliations.organization_id = organizations.organization_id
                  )
                """,
                (organization_id,),
            )
        for claim in bundle.claims:
            connection.execute(
                """
                INSERT INTO claims(
                    claim_id, person_id, affiliation_id, claim_type, claim_text,
                    evidence_excerpt, evidence_paraphrase,
                    identity_match_assessment, temporal_assessment,
                    source_quality, claim_confidence, publication_status,
                    match_notes, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(claim_id) DO UPDATE SET
                    affiliation_id=excluded.affiliation_id,
                    claim_type=excluded.claim_type,
                    claim_text=excluded.claim_text,
                    evidence_excerpt=excluded.evidence_excerpt,
                    evidence_paraphrase=excluded.evidence_paraphrase,
                    identity_match_assessment=excluded.identity_match_assessment,
                    temporal_assessment=excluded.temporal_assessment,
                    source_quality=excluded.source_quality,
                    claim_confidence=excluded.claim_confidence,
                    publication_status=excluded.publication_status,
                    match_notes=excluded.match_notes,
                    updated_at=excluded.updated_at
                """,
                (
                    claim_ids[claim.key],
                    claim.person_id,
                    affiliation_ids[claim.affiliation_key]
                    if claim.affiliation_key
                    else None,
                    claim.claim_type,
                    claim.claim_text,
                    claim.evidence_excerpt,
                    claim.evidence_paraphrase,
                    claim.identity_match_assessment,
                    claim.temporal_assessment,
                    claim.source_quality,
                    claim.claim_confidence,
                    claim.publication_status,
                    claim.match_notes,
                    now,
                    now,
                ),
            )
            connection.execute(
                "DELETE FROM claim_sources WHERE claim_id = ?",
                (claim_ids[claim.key],),
            )
            for link in claim.sources:
                connection.execute(
                    """
                    INSERT INTO claim_sources(
                        claim_id, source_id, support_type,
                        locator_override, excerpt_override
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        claim_ids[claim.key],
                        source_ids[link.source_key],
                        link.support_type,
                        link.locator_override,
                        link.excerpt_override,
                    ),
                )
        # A reviewed bundle can redirect a formerly bundle-generated source
        # to an existing canonical citation row. Remove only the old
        # deterministic row and only after every claim link has been moved.
        for source_id in superseded_generated_source_ids:
            connection.execute(
                """
                DELETE FROM sources
                WHERE source_id = ?
                  AND NOT EXISTS (
                    SELECT 1 FROM claim_sources
                    WHERE claim_sources.source_id = sources.source_id
                  )
                """,
                (source_id,),
            )
        for attempt in bundle.research_attempts:
            attempt_id = attempt.research_attempt_id or _stable_id(
                "research-attempt", attempt.key
            )
            request_fingerprint = attempt.request_fingerprint or _stable_id(
                "research-attempt-fingerprint", attempt.key
            )
            connection.execute(
                """
                INSERT INTO research_attempts(
                    research_attempt_id, person_id, pipeline_run_id,
                    source_adapter, query_text, query_variant_type,
                    request_fingerprint, started_at, completed_at, outcome,
                    sources_reviewed, candidate_sources_rejected,
                    rejection_reasons, research_notes, next_action,
                    last_error_redacted, attempt_number, research_agent_version
                ) VALUES (?, ?, NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(research_attempt_id) DO UPDATE SET
                    source_adapter=excluded.source_adapter,
                    query_text=COALESCE(
                        excluded.query_text, research_attempts.query_text
                    ),
                    query_variant_type=COALESCE(
                        excluded.query_variant_type,
                        research_attempts.query_variant_type
                    ),
                    request_fingerprint=COALESCE(
                        excluded.request_fingerprint,
                        research_attempts.request_fingerprint
                    ),
                    started_at=excluded.started_at,
                    completed_at=excluded.completed_at,
                    outcome=excluded.outcome,
                    sources_reviewed=excluded.sources_reviewed,
                    candidate_sources_rejected=excluded.candidate_sources_rejected,
                    rejection_reasons=COALESCE(
                        excluded.rejection_reasons,
                        research_attempts.rejection_reasons
                    ),
                    research_notes=COALESCE(
                        excluded.research_notes, research_attempts.research_notes
                    ),
                    next_action=COALESCE(
                        excluded.next_action, research_attempts.next_action
                    ),
                    last_error_redacted=COALESCE(
                        excluded.last_error_redacted,
                        research_attempts.last_error_redacted
                    ),
                    attempt_number=excluded.attempt_number,
                    research_agent_version=excluded.research_agent_version
                """,
                (
                    attempt_id,
                    attempt.person_id,
                    attempt.source_adapter,
                    attempt.query_text,
                    attempt.query_variant_type,
                    request_fingerprint,
                    attempt.started_at,
                    attempt.completed_at,
                    attempt.outcome,
                    attempt.sources_reviewed,
                    attempt.candidate_sources_rejected,
                    attempt.rejection_reasons,
                    attempt.research_notes,
                    attempt.next_action,
                    attempt.last_error_redacted,
                    attempt.attempt_number,
                    attempt.research_agent_version,
                ),
            )
        for update in bundle.person_updates:
            current = connection.execute(
                """
                SELECT identity_status, identity_evidence, name_variants_json,
                       personnel_category, commissioned_officer,
                       allied_or_foreign_personnel, manual_review_required,
                       possible_duplicate_group,
                       research_status, research_started_at, research_completed_at,
                       next_action, personnel_file_digitized,
                       personnel_file_reviewed, nara_catalog_id,
                       archival_review_priority
                FROM person_entities WHERE person_id = ?
                """,
                (update.person_id,),
            ).fetchone()
            research_status = update.research_status or current["research_status"]
            first = first_attempt.get(update.person_id)
            last_completed = last_completed_attempt.get(update.person_id)
            terminal_statuses = {
                "verified_employer_found",
                "documented_prewar_employer_found",
                "occupation_only_found",
                "conflicting_sources",
                "no_reliable_result_after_protocol",
                "blocked_by_source_access",
                "requires_archival_review",
                "completed",
            }
            current_variants = json.loads(current["name_variants_json"] or "[]")
            if update.name_variants is None:
                name_variants = current_variants
            else:
                variant_values = (
                    update.name_variants
                    if update.replace_name_variants
                    else [*current_variants, *update.name_variants]
                )
                name_variants = sorted(
                    {str(value) for value in variant_values},
                    key=lambda value: (value.casefold(), value),
                )
            possible_duplicate_group = (
                update.possible_duplicate_group
                if update.possible_duplicate_group is not None
                else current["possible_duplicate_group"]
            )
            manual_review_required = (
                1
                if possible_duplicate_group is not None
                else (
                    int(update.manual_review_required)
                    if update.manual_review_required is not None
                    else current["manual_review_required"]
                )
            )
            connection.execute(
                """
                UPDATE person_entities
                SET identity_status=?, identity_evidence=?, name_variants_json=?,
                    personnel_category=?, commissioned_officer=?,
                    allied_or_foreign_personnel=?, manual_review_required=?,
                    possible_duplicate_group=?,
                    research_status=?, research_started_at=?,
                    research_completed_at=?, next_action=?,
                    personnel_file_digitized=?, personnel_file_reviewed=?,
                    nara_catalog_id=?, archival_review_priority=?, updated_at=?
                WHERE person_id=?
                """,
                (
                    update.identity_status or current["identity_status"],
                    (
                        update.identity_evidence
                        if update.identity_evidence is not None
                        else current["identity_evidence"]
                    ),
                    json.dumps(name_variants, ensure_ascii=False),
                    update.personnel_category or current["personnel_category"],
                    (
                        (
                            int(update.commissioned_officer)
                            if update.commissioned_officer is not None
                            else None
                        )
                        if "commissioned_officer" in update.model_fields_set
                        else current["commissioned_officer"]
                    ),
                    (
                        (
                            int(update.allied_or_foreign_personnel)
                            if update.allied_or_foreign_personnel is not None
                            else None
                        )
                        if "allied_or_foreign_personnel" in update.model_fields_set
                        else current["allied_or_foreign_personnel"]
                    ),
                    manual_review_required,
                    possible_duplicate_group,
                    research_status,
                    current["research_started_at"] or (first.started_at if first else None),
                    (
                        current["research_completed_at"]
                        or (last_completed.completed_at if last_completed and research_status in terminal_statuses else None)
                    ),
                    (
                        update.next_action
                        if update.next_action is not None
                        else current["next_action"]
                    ),
                    (
                        int(update.personnel_file_digitized)
                        if update.personnel_file_digitized is not None
                        else current["personnel_file_digitized"]
                    ),
                    (
                        int(update.personnel_file_reviewed)
                        if update.personnel_file_reviewed is not None
                        else current["personnel_file_reviewed"]
                    ),
                    (
                        update.nara_catalog_id
                        if "nara_catalog_id" in update.model_fields_set
                        else current["nara_catalog_id"]
                    ),
                    (
                        update.archival_review_priority
                        or current["archival_review_priority"]
                    ),
                    now,
                    update.person_id,
                ),
            )
            if update.identity_status in {"confirmed", "high_confidence"}:
                connection.execute(
                    """
                    UPDATE person_source_links
                    SET link_status=?, evidence=?, manual_review_required=?
                    WHERE person_id=?
                    """,
                    (
                        update.identity_status,
                        (
                            update.identity_evidence
                            if update.identity_evidence is not None
                            else current["identity_evidence"]
                        ),
                        manual_review_required,
                        update.person_id,
                    ),
                )
                connection.execute(
                    """
                    UPDATE source_records
                    SET entity_resolution_status='linked',
                        entity_resolution_evidence=?
                    WHERE source_record_id IN (
                        SELECT source_record_id
                        FROM person_source_links
                        WHERE person_id=?
                    )
                    """,
                    (
                        (
                            update.identity_evidence
                            if update.identity_evidence is not None
                            else current["identity_evidence"]
                        ),
                        update.person_id,
                    ),
                )
            connection.execute(
                """
                UPDATE research_queue
                SET research_status=?, next_action=?, updated_at=?
                WHERE person_id=?
                """,
                (
                    research_status,
                    (
                        update.next_action
                        if update.next_action is not None
                        else current["next_action"]
                    ),
                    now,
                    update.person_id,
                ),
            )
        for person_id in sorted(
            {attempt.person_id for attempt in bundle.research_attempts}
        ):
            attempt_count = connection.execute(
                "SELECT COUNT(*) FROM research_attempts WHERE person_id=?",
                (person_id,),
            ).fetchone()[0]
            connection.execute(
                """
                UPDATE person_entities
                SET research_attempt_number=?, updated_at=?
                WHERE person_id=?
                """,
                (attempt_count, now, person_id),
            )
            connection.execute(
                """
                UPDATE research_queue
                SET attempts=?, updated_at=?
                WHERE person_id=?
                """,
                (attempt_count, now, person_id),
            )
    return {
        "sources": len(bundle.sources),
        "organizations": len(bundle.organizations),
        "affiliations": len(bundle.affiliations),
        "claims": len(bundle.claims),
        "claim_source_links": sum(len(value.sources) for value in bundle.claims),
        "person_updates": len(bundle.person_updates),
        "research_attempts": len(bundle.research_attempts),
    }
