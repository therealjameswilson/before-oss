"""Reconstruct the Box 719 evidence bundle from its audited SQLite checkpoint.

The research checkpoint survived a restart that cleared the temporary release
checkout. Read only the audited records named here, preserving their stable
keys. Do not read or export private fields from the source rows.
"""

import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import (
    AffiliationInput, ClaimInput, ClaimSourceInput, EvidenceBundle, OrganizationInput,
    PersonUpdateInput, ResearchAttemptInput, SourceInput, _stable_id,
)
from scripts.generate_batch1280_box541_recheck import ARMY_ID


P = "b1455-box719-p432-"
SOURCES = ("index", "army", "tech", "code171", "code174", "hunter", "islip",
           "islip-catalog", "officer", "memorial", "un", "congress", "ocs-dates", "ocs-name")
ORGANIZATIONS = {
    "army": ARMY_ID,
    "market": "90ca76ec-4743-5439-9c34-6629829607a6",
    "hunter": "fc04f358-9736-5194-ba5d-03ed2b44ef5d",
    "ocs": "f65c1423-2504-5c02-aa98-8ea079fa7711",
    "unrra": _stable_id("organization", P+"unrra"),
    "mp": _stable_id("organization", P+"mp"),
}
LEGACY_AFFILIATIONS = ("sluchan-hunter-b884", "sluiter-meat-market-affiliation-b884",
                       "sluiter-army-affiliation-b884", "sluzevich-army-affiliation-b884")
LEGACY_CLAIMS = ("identity-miriam-sluchan-b884", "student-miriam-sluchan-b884",
                 "identity-peter-sluiter-b884", "last-civilian-peter-sluiter-b884",
                 "immediate-army-peter-sluiter-b884", "identity-john-sluzevich-b884",
                 "army-john-sluzevich-b884")


def build(db):
    db.row_factory = sqlite3.Row

    def record(table, column, key):
        row, = db.execute(f"SELECT * FROM {table} WHERE {column}=?", (key,))
        return dict(row)

    def fields(model, row, **overrides):
        values = dict(row, **overrides)
        return {k: values[k] for k in model.model_fields if k in values}

    by_source = {_stable_id("source", P+k): P+k for k in SOURCES}
    sources = [fields(SourceInput, record("sources", "source_id", key), key=value)
               for key, value in by_source.items()]
    by_org = {v: P+k for k, v in ORGANIZATIONS.items()}
    orgs = []
    for oid, key in by_org.items():
        row = record("organizations", "organization_id", oid)
        orgs.append(fields(OrganizationInput, row, key=key, aliases=json.loads(row["aliases_json"])))
    new_keys = tuple(P+f"{r}-{i}" for r, length in ((14,1),(15,2),(16,2),(17,1),(18,2),(19,2))
                     for i in range(1, length+1))
    by_affiliation = {_stable_id("affiliation", k): k for k in new_keys+LEGACY_AFFILIATIONS}
    affiliations = []
    for aid, key in by_affiliation.items():
        row = record("affiliations", "affiliation_id", aid)
        org = by_org[row["organization_id"]] if row["organization_id"] else None
        affiliations.append(fields(AffiliationInput, row, key=key, organization_key=org,
                                   immediate_pre_oss=bool(row["immediate_pre_oss"]),
                                   last_civilian_pre_service=bool(row["last_civilian_pre_service"])))
    claims = []
    for key in tuple(k+"-claim" for k in new_keys)+LEGACY_CLAIMS:
        cid = _stable_id("claim", key)
        row = record("claims", "claim_id", cid)
        links = [fields(ClaimSourceInput, dict(link), source_key=by_source[link["source_id"]])
                 for link in db.execute("SELECT * FROM claim_sources WHERE claim_id=? ORDER BY source_id", (cid,))]
        aid = row["affiliation_id"]
        claims.append(fields(ClaimInput, row, key=key, affiliation_key=by_affiliation[aid] if aid else None, sources=links))

    # Only the exact seven logged attempts and their explicitly reviewed person
    # fields are exported. Never pull raw index fields or candidate records.
    attempts, updates = [], []
    for r in range(13, 20):
        key = P+f"attempt-{r}"
        row = record("research_attempts", "research_attempt_id", _stable_id("research-attempt", key))
        attempts.append(fields(ResearchAttemptInput, row, key=key))
        selected, = db.execute("""
            SELECT p.person_id, p.identity_status, p.identity_evidence, p.research_status,
                   p.manual_review_required, p.next_action, p.archival_review_priority
            FROM person_entities p JOIN person_source_links l USING(person_id)
            JOIN source_records s USING(source_record_id)
            WHERE s.box_number=719 AND s.source_page=432 AND s.source_row_number=?
        """, (r,))
        if selected["person_id"] != row["person_id"]:
            raise ValueError(f"Box 719 row {r} does not match its reviewed attempt.")
        updates.append(fields(PersonUpdateInput, dict(selected)))
    return EvidenceBundle.model_validate(dict(
        bundle_version=P+"v1", reviewer="Before OSS: Box 719 documentary review", sources=sources,
        organizations=orgs, affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.checkpoint.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle = build(db)
    with args.out.open("x", encoding="utf-8") as f:
        # The importer distinguishes an omitted flag (leave unchanged) from
        # an explicit null (clear the classification, for example).
        f.write(bundle.model_dump_json(indent=2, exclude_unset=True)+"\n")
