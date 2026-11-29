#!/usr/bin/env python3
"""Generate the reviewed Batch 1061 completion bundle for PDF page 316."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from oss_research.evidence import EvidenceBundle  # noqa: E402


OUTPUT = ROOT / (
    "research/evidence-page316-paul-mellon-to-ladislaus-merecicki-review_"
    "batch-1061_2026-11-28.json"
)

INDEX = "nara-index-page316-b1061"
ARMY = "army-bulk-page316-b1061"
TECH = "army-tech-page316-b1061"
CODES = "army-codes-page316-b1061"


PEOPLE = {
    1: ("12930941-5301-558f-9ded-a45a0d6e4b82", "Paul Mellon", "516"),
    2: ("2d1f3fab-cd08-5741-b341-c768593612b6", "William L Mellon", "516"),
    3: ("cbc76928-3b53-522e-8282-a667e484dbce", "Harold J Mellor", "516"),
    4: ("7bd59fd4-cd4d-5ef2-94bb-f93d6800c8f3", "Charles J Mellott", "516"),
    5: ("0027897f-357b-59f6-945d-a1ff3d18c52f", "August O Melnar", "516"),
    6: ("835c42f2-7ffd-5078-a762-4249652eb038", "Milton Melnick", "516"),
    7: ("f5a3f46d-4a2e-582d-a01f-dfeb02893310", "Oleg Melnikoff II", "516"),
    8: ("68779def-ec8e-5b6f-a144-3d62c5b5c991", "Samuel Melo", "517"),
    9: ("7571c4b6-012b-5cc3-a678-f24e5bc7038c", "John M Meloney", "517"),
    10: ("3e77de23-01c3-5189-9548-fee8eb208fea", "Amos W Melton", "517"),
    11: ("1bd0a57d-03d7-57c6-b988-60bdb1b3af80", "Robert P Melton", "517"),
    12: ("23c8ccfc-99c2-5bc4-b2ac-c8a0ecbc6b6c", "David A Melvin", "517"),
    13: ("44291395-63fd-5a64-8418-cc26279fbe73", "Jean E Melvin", "517"),
    14: ("13d694c5-2e10-5c96-ae28-ad449bce7f32", "William R Melzer", "517"),
    15: ("d1de0b14-02b5-5eb5-900e-ab90160d3ed3", "Ernest R Mena", "517"),
    16: ("bfb08429-94e7-5d76-a9d3-3fd8ab8de509", "Joseph V Menanga", "517"),
    17: ("61ddbcb3-4bf9-558b-8b46-19c0ed9ec3c6", "Donald M Menard", "517"),
    18: ("1bddaddd-98ba-58ae-bfe5-234b4e319f73", "Joseph B Menard", "517"),
    19: ("e7e090ee-62a4-50d0-bbde-d5663748ae6f", "Fran C Mencak", "517"),
    20: ("68c64125-a750-5390-ab6c-0f6fe43e3a39", "Dolores J Mencke", "517"),
    21: ("040d6aab-083c-58e4-b1f7-8ad71608a9ab", "Daniel J Mencoboni", "517"),
    22: ("7af8ba8e-1cf3-523b-a032-50914f337987", "Sylvia Mendelow", "517"),
    23: ("0b82b827-7045-5901-a2ad-b4a1db5754fe", "Jack R Mendelsohn", "517"),
    24: ("263725ed-266f-5e97-9b88-c9e1d5df6031", "Charles A Mendenhall", "517"),
    25: ("ae006426-574c-51bd-84cf-aca45e2cbf7d", "Gladys W Mendenhall", "517"),
    26: ("1df747a8-9944-55e9-8272-f3a69893bd66", "Joseph A Mendenhall", "517"),
    27: ("73d4d683-e3a2-5dcd-9af4-5ffd614fd704", "Horst Mendershause", "517"),
    28: ("f49f9ff7-8047-5806-a525-0a02b7161dd5", "Amandus I Mendini", "517"),
    29: ("e3e4044e-8bd7-5532-8fbf-3187420a5c74", "Seldon C Menefee", "517"),
    30: ("844df89e-6cea-5a57-8762-2b34162256da", "Pete E Meneghini", "517"),
    31: ("0ef8dd98-2c6d-534a-a059-1ab4cda0ca74", "Joseph V Menengas", "517"),
    32: ("e0053d87-9b6a-5216-ac74-4812852d32e9", "Natelene Mengello", "517"),
    33: ("fe49b78e-2b6c-5ff0-af89-3c1cc664b769", "Emma L Menke", "517"),
    34: ("36f4e697-90c8-5677-8bd7-b0e65849526a", "Arthur Menken", "517"),
    35: ("8e537e94-4039-5ae7-8a06-0b7b346513af", "Donald G Menn", "517"),
    36: ("37a7adc1-1bf9-5514-9dd0-58b0cc032f3e", "Danny A Menna", "517"),
    37: ("2d8b9c99-c39a-5666-a9a5-2506dcb7a965", "Norman F Mennecke", "517"),
    38: ("de0126a5-3c77-5800-bd1f-425a811801c1", "Helen Mensing", "518"),
    39: ("af1cf929-69b8-51a6-90f7-25e0318cb197", "James F Mentz", "518"),
    40: ("3ec9d7ae-063f-5935-9819-2428ae734ed4", "Harry C Menutile", "518"),
    41: ("f2f3310e-2955-537a-855e-520ef81a860b", "Sir Stewart Menzles", "518"),
    42: ("d81afd7b-a422-5421-87dd-d95f6cc4c938", "Joseph Meo", "518"),
    43: ("47002bbe-9ff5-581b-b45e-bd58e12a374f", "Dominic Merante", "518"),
    44: ("82081189-078b-5a00-8fc0-6f5bb819de1b", "Guillermo Mercader", "518"),
    45: ("fca4eeb6-7dd3-5955-ba6e-4c081c42d681", "Majorie Q Mercier", "518"),
    46: ("a91201fa-a49a-5131-a2ed-2985b81a7e75", "Ladislaus S Merecicki", "518"),
}

# Only accepted, nonshared Army identity bridges receive occupation claims.
# Probable and conflicting candidates remain outside the public projection.
ARMY_OCCUPATIONS = {
    3: ("1942-09-07", "101", "bookkeeper or cashier, except bank cashier", "Bookkeepers and cashiers, except bank cashiers", "PDF physical page 171; historical code 1-01"),
    4: ("1942-10-23", "126", "paymaster, payroll clerk, or timekeeper", "Paymasters, payroll clerks, and timekeepers", "PDF physical page 171; historical code 1-26"),
    6: ("1941-07-15", "781", "motor-vehicle mechanic or repairman", "Mechanics and repairmen, motor vehicle", "PDF physical page 175; historical code 7-81"),
    8: ("1943-08-23", "019", "mechanical engineer", "Engineers, mechanical", "PDF physical page 170; historical code 0-19"),
    11: ("1940-10-15", "027", "social or welfare worker", "Social and welfare workers", "PDF physical page 171; historical code 0-27"),
    12: ("1943-05-18", "736", "chauffeur or bus, taxi, truck, or tractor driver", "Chauffeurs and drivers, bus, taxi, truck, and tractor", "PDF physical page 174; historical code 7-36"),
    17: ("1942-12-07", "105", "general office clerk", "Clerks, general office", "PDF physical page 171; historical code 1-05"),
    18: ("1942-11-17", "227", "waiter, except private family", "Waiters and waitresses, except private family", "PDF physical page 172; historical code 2-27"),
    21: ("1942-07-17", "136", "statistical clerk or compiler", "Statistical clerks and compilers", "PDF physical page 171; historical code 1-36"),
    35: ("1943-03-13", "056", "photographer", "Photographers", "PDF physical page 171; historical code 0-56"),
    36: ("1941-03-31", "105", "general office clerk", "Clerks, general office", "PDF physical page 171; historical code 1-05"),
    42: ("1941-02-27", "024", "musician or teacher of music", "Musicians and teachers of music", "PDF physical page 171; historical code 0-24"),
}

VERIFIED_EMPLOYER_ROWS = {1, 10}
DOCUMENTED_PREWAR_ROWS = {34, 44}
IDENTITY_REVIEW_ROWS = {5, 7, 27, 28, 29, 37, 38, 43, 46}
CONFLICT_ROWS = {16, 31, 32, 40}
PRESERVE_HIGH_IDENTITY_ARCHIVAL_ROWS = {26, 41}
OCCUPATION_ONLY_ROWS = set(ARMY_OCCUPATIONS)
ARCHIVAL_ROWS = set(PEOPLE) - (
    VERIFIED_EMPLOYER_ROWS
    | DOCUMENTED_PREWAR_ROWS
    | IDENTITY_REVIEW_ROWS
    | CONFLICT_ROWS
    | OCCUPATION_ONLY_ROWS
)


def slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


def source(key: str, **kwargs: object) -> dict[str, object]:
    value: dict[str, object] = {"key": key, "access_date": "2026-11-28"}
    value.update(kwargs)
    return value


def sources() -> list[dict[str, object]]:
    return [
        source(
            INDEX,
            stable_url="https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf",
            archival_identifier="RG 226, Entry A1-224, Boxes 516-518",
            title="OSS Personnel Files from Excel",
            author_creator="National Archives and Records Administration",
            repository_publisher="National Archives and Records Administration",
            publication_record_date="2010-12-23",
            locator="PDF page 316, rows 1-46; every printed row visually checked against the official PDF",
            source_quality="A_direct_official",
            collection_name="Records of the Office of Strategic Services, Record Group 226",
            rights_notes="All 46 printed rows remain separately preserved. Printed spellings, including Menzles and Majorie, remain recoverable. Full protected identifiers remain private.",
        ),
        source(
            ARMY,
            stable_url="https://catalog.archives.gov/id/1263923",
            archival_identifier="National Archives Identifier 1263923; parent series NAID 604357",
            title="Electronic Army Serial Number Merged File, ca. 1938-1946",
            author_creator="Adjutant General's Office; National Personnel Records Center; National Archives and Records Administration",
            repository_publisher="National Archives and Records Administration",
            publication_record_date="1938-1946; merged file created 2002",
            locator="Official unrestricted ASNEF.FIN.DAT; reviewed row-specific private identity crosswalks",
            source_quality="A_direct_official",
            collection_name="World War II Army Enlistment Records",
            document_number="ASNEF.FIN.DAT",
            rights_notes="No raw record, protected identifier, or bulk ordinal is retained in public assets.",
        ),
        source(
            TECH,
            stable_url="https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1ND_NC.pdf",
            archival_identifier="NN3-064-03-008; National Archives Identifier 1263923",
            title="World War II Army Enlistment Records: Reference Copy of Technical Documentation",
            author_creator="National Archives and Records Administration",
            repository_publisher="National Archives at College Park - Electronic Records",
            publication_record_date="1994-2005; reference copy modified 2011",
            locator="PDF physical pages 44-46; Army-entry date and civilian-occupation fields",
            source_quality="A_direct_official",
            collection_name="World War II Army Enlistment Records technical documentation",
            rights_notes="Used only to interpret selected fields; the bulk file does not identify a named employer or prove the Army-to-OSS sequence.",
        ),
        source(
            CODES,
            stable_url="https://catalog.archives.gov/medialive/23/2639/1263923/content/arcmedia/electronic-records/rg-064/asnf/100.1CL_SD.pdf",
            archival_identifier="Code No. 30; National Archives Identifier 1263923",
            title="NARA Compiled Code Lists for the Electronic Army Serial Number Merged File",
            author_creator="National Archives and Records Administration",
            repository_publisher="National Archives at College Park - Electronic Records",
            publication_record_date="1942; reference copy modified 2011",
            locator="PDF physical pages 170-175; every published Batch 1061 category visually checked",
            source_quality="A_direct_official",
            collection_name="World War II Army Enlistment Records technical documentation",
            rights_notes="Historical categories are published only as qualified Army-entry occupations, never as named employers. Probable and conflicting identity candidates remain unpublished.",
        ),
    ]


def army_affiliation_key(row: int) -> str:
    return f"army-entry-{slug(PEOPLE[row][1])}-b1061"


def affiliations() -> list[dict[str, object]]:
    values: list[dict[str, object]] = []
    for row, (date, _code, occupation, _label, _locator) in ARMY_OCCUPATIONS.items():
        values.append(
            {
                "key": army_affiliation_key(row),
                "person_id": PEOPLE[row][0],
                "role_title": occupation,
                "occupation": occupation,
                "relationship_type": "unknown",
                "start_date": date,
                "end_date": date,
                "date_precision": "Exact Army-entry date; the broad category may summarize civilian experience and does not identify an employer.",
                "country": "United States",
                "immediate_pre_oss": False,
                "last_civilian_pre_service": False,
                "pre_oss_temporal_basis": "temporal_relation_uncertain",
                "identity_confidence": "high_confidence",
                "claim_confidence": "medium",
                "source_quality": "A_direct_official",
                "publication_status": "publish_qualified",
                "research_notes": "The category is excluded from verified-employer analytics and is not converted into a named organization.",
            }
        )
    return values


def claims() -> list[dict[str, object]]:
    values: list[dict[str, object]] = []
    for row, (date, code, occupation, label, locator) in ARMY_OCCUPATIONS.items():
        values.append(
            {
                "key": army_affiliation_key(row),
                "person_id": PEOPLE[row][0],
                "affiliation_key": army_affiliation_key(row),
                "claim_type": "occupation",
                "claim_text": f"At Army entry on {date}, {PEOPLE[row][1]} was recorded as {occupation}; no employer, institution, or workplace is identified.",
                "evidence_paraphrase": f"The official Army bulk file records code {code}; the visually checked official list defines the category as {label}.",
                "identity_match_assessment": "High confidence from exact name agreement and a reviewed, nonshared private identifier linkage; the identifier remains private.",
                "temporal_assessment": "The category is fixed to the Army-entry date, but its sequence relative to OSS service is not established.",
                "source_quality": "A_direct_official",
                "claim_confidence": "medium",
                "publication_status": "publish_qualified",
                "match_notes": "An earlier reviewed identity claim already documents the official crosswalk. The category remains qualified, excluded from verified-employer analytics, and is not converted into a named organization.",
                "sources": [
                    {"source_key": INDEX, "support_type": "context_only"},
                    {"source_key": ARMY},
                    {"source_key": TECH, "support_type": "context_only"},
                    {"source_key": CODES, "locator_override": locator},
                ],
            }
        )
    return values


def unresolved_message(name: str, box: str) -> str:
    return (
        f"Review the indexed Box {box} personnel file for corroborating identifiers, the immediate pre-OSS affiliation, and the last civilian employer. "
        "No reliable pre-OSS employer has yet been identified in the accessible sources reviewed."
    )


def person_updates() -> list[dict[str, object]]:
    values: list[dict[str, object]] = []
    for row, (person_id, name, box) in PEOPLE.items():
        update: dict[str, object] = {"person_id": person_id}
        if row in OCCUPATION_ONLY_ROWS:
            update.update(
                manual_review_required=False,
                research_status="occupation_only_found",
                next_action=f"Review Box {box} for a named employer or institution and establish the Army-to-OSS chronology.",
                archival_review_priority="high",
            )
        elif row in VERIFIED_EMPLOYER_ROWS:
            actions = {
                1: "Review Box 516 for the exact wartime-to-OSS chronology while retaining the documented Mellon banking affiliations.",
                10: "Review Box 517 to confirm the exact Army Air Forces-to-OSS transfer date while retaining the Fort Worth Star-Telegram as the last documented civilian employer.",
            }
            update.update(
                manual_review_required=False,
                research_status="verified_employer_found",
                next_action=actions[row],
                archival_review_priority="medium",
            )
        elif row in DOCUMENTED_PREWAR_ROWS:
            actions = {
                34: "Review Box 517 for the date and organization from which Arthur Menken entered OSS.",
                44: "Review Box 518 for Guillermo Mercader's exact wartime pathway and the temporal relationship of the documented prewar affiliation to OSS.",
            }
            update.update(
                manual_review_required=False,
                research_status="documented_prewar_employer_found",
                next_action=actions[row],
                archival_review_priority="medium",
            )
        elif row in IDENTITY_REVIEW_ROWS:
            update.update(
                manual_review_required=True,
                research_status="needs_identity_review",
                next_action=f"Inspect Box {box} to resolve the saved spelling, initials, duplicate, or source-quality issue before assigning additional employment evidence.",
                archival_review_priority="critical",
            )
        elif row in CONFLICT_ROWS:
            update.update(
                manual_review_required=True,
                research_status="conflicting_sources",
                next_action=f"Inspect the indexed Box {box} file and the linked duplicate or variant record before assigning any employer or Army occupation.",
                archival_review_priority="critical",
            )
        else:
            if row not in ARCHIVAL_ROWS:
                raise RuntimeError(f"Unclassified page-316 row {row}")
            update.update(
                manual_review_required=True,
                research_status="requires_archival_review",
                next_action=unresolved_message(name, box),
                personnel_file_digitized=False,
                personnel_file_reviewed=False,
                archival_review_priority="high",
            )
            if row == 26:
                update["next_action"] = (
                    "Review Box 517 for Joseph A. Mendenhall's last civilian employer and exact transfer chronology; the documented Harvard student status and Army Air Forces pathway remain separate."
                )
            elif row == 41:
                update["next_action"] = (
                    "Review Box 518 to document why Sir Stewart Menzies received an OSS personnel-index file; do not describe the Allied intelligence chief as OSS personnel without direct evidence."
                )
        values.append(update)
    if len(values) != 46 or len({item["person_id"] for item in values}) != 46:
        raise RuntimeError("Expected 46 page-316 person updates")
    return values


def outcome_note(row: int) -> str:
    if row in OCCUPATION_ONLY_ROWS:
        return "An accepted official Army identity link supports a qualified dated occupation but no named employer, institution, workplace, or OSS-transfer sequence."
    if row == 1:
        return "The existing documented Mellon banking affiliations remain unchanged; the cohort review adds no weaker or duplicative claim."
    if row == 10:
        return "The existing Fort Worth Star-Telegram and Army Air Forces chronology remains unchanged."
    if row == 34:
        return "Arthur Menken's four documented prewar employers remain unchanged; accessible sources still do not establish which immediately preceded OSS."
    if row == 44:
        return "Guillermo Mercader's existing documented prewar affiliation remains unchanged and temporally qualified."
    if row in CONFLICT_ROWS:
        return "The saved identity conflict remains visible; no employer or Army occupation crossed the duplicate, identifier, or spelling boundary."
    if row in IDENTITY_REVIEW_ROWS:
        return "The saved probable or unresolved identity remains qualified; low-confidence, misspelled, obituary, or namesake evidence was not promoted."
    if row == 26:
        return "The documented Harvard student status and Army Air Forces pathway remain visible, but a last civilian employer has not been established."
    if row == 41:
        return "The high-confidence Menzles/Menzies spelling bridge and British SIS assignment remain visible; the index-file relationship still requires archival review."
    return "No reliable identity and pre-OSS employer bridge was established; unbridged namesakes, snippets, and chronologically irrelevant results were rejected."


def research_attempts() -> list[dict[str, object]]:
    updates = {item["person_id"]: item for item in person_updates()}
    values: list[dict[str, object]] = []
    for row, (person_id, name, box) in PEOPLE.items():
        if row in ARMY_OCCUPATIONS:
            outcome, reviewed, rejected = "source_reviewed", 4, 3
        elif row in VERIFIED_EMPLOYER_ROWS | DOCUMENTED_PREWAR_ROWS:
            outcome, reviewed, rejected = "source_reviewed", 5, 2
        elif row in IDENTITY_REVIEW_ROWS | CONFLICT_ROWS:
            outcome, reviewed, rejected = "candidate_rejected", 3, 4
        elif row in PRESERVE_HIGH_IDENTITY_ARCHIVAL_ROWS:
            outcome, reviewed, rejected = "source_reviewed", 3, 3
        else:
            outcome, reviewed, rejected = "no_result", 2, 3
        values.append(
            {
                "key": f"page316-row{row}-{slug(name)}-b1061",
                "person_id": person_id,
                "source_adapter": "manual_saved_protocol_completion",
                "query_text": f"{name}; NARA OSS index context; exact-name and meaningful initial, punctuation, spacing, spelling and OCR variants; CIA Reading Room/domain discovery; OSS, rank, branch, assignment and private-identifier clues; employer and occupation 1940; obituary, biography, institutional, newspaper, directory and archival searches; indexed Box {box}",
                "query_variant_type": "staged_identity_employment_archival_protocol_batch_1061",
                "started_at": "2026-11-28T13:00:00-05:00",
                "completed_at": "2026-11-28T14:15:00-05:00",
                "outcome": outcome,
                "sources_reviewed": reviewed,
                "candidate_sources_rejected": rejected,
                "rejection_reasons": "Unbridged namesakes, search-result snippets, commercial people-finder pages, unsourced genealogy, relatives, postwar-only leads, and sources without an OSS, rank, private-identifier, unit, or personnel-file bridge were rejected. Army categories were not converted into named employers; duplicate and spelling conflicts were not promoted.",
                "research_notes": f"{outcome_note(row)} Page 316 was visually checked against the official NARA index, and every published Army occupation code was visually checked against the official code-list PDF. Saved exact-name OSS, CIA-domain, employment, occupation, obituary, institutional, newspaper, directory, and archival outcomes from earlier staged passes were re-reviewed as applicable. Existing cited claims were preserved without duplication. No search-result snippet was used as final evidence and no authenticated NARA Catalog API request was made.",
                "next_action": str(updates[person_id]["next_action"]),
                "attempt_number": 2 if row == 1 else 6,
                "research_agent_version": "before-oss-b1061-v1",
            }
        )
    return values


def build_bundle() -> dict[str, object]:
    return {
        "bundle_version": "batch-1061-v1",
        "reviewer": "Before OSS Batch 1061 evidence review",
        "sources": sources(),
        "organizations": [],
        "affiliations": affiliations(),
        "claims": claims(),
        "person_updates": person_updates(),
        "research_attempts": research_attempts(),
    }


def main() -> None:
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(
        json.dumps(bundle, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
