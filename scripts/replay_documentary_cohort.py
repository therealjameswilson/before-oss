"""Assemble and independently replay a bounded, source-reviewed cohort."""

import argparse
from contextlib import closing
import importlib
import json
from pathlib import Path
import sqlite3

from oss_research.constants import SOURCE_PDF_URL
from oss_research.evidence import EvidenceBundle
from oss_research.exports import coverage_report
from scripts.replay_scoped_evidence import fingerprint, replay, snapshot


def source(key, url, title, author, publisher, date, locator, quality):
    return dict(key=key, stable_url=url, title=title, author_creator=author,
                repository_publisher=publisher, publication_record_date=date,
                locator=locator, source_quality=quality)


def open_ro(path):
    db = sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA temp_store=MEMORY")
    return db


def organization(db, key, definition):
    if isinstance(definition, dict):
        return dict(key=key, **definition)
    oid, name = definition
    row = db.execute("SELECT * FROM organizations WHERE organization_id=?", (oid,)).fetchone()
    if row is None or row["canonical_name"] != name:
        raise ValueError(f"Unexpected existing organization {name!r}")
    fields = (
        "organization_id", "canonical_name", "historical_name", "organization_type",
        "sector", "city", "state_or_region", "country", "parent_organization_id",
        "successor_organization_id", "active_dates", "normalization_notes",
    )
    return dict(key=key, aliases=json.loads(row["aliases_json"] or "[]"),
                **{k: row[k] for k in fields})


def assemble(db, cfg, started, completed):
    prefix = cfg.P
    pids, attempts, updates, claims, affiliations = {}, [], [], [], []
    docs = [dict(source(prefix+k, *v), access_date=cfg.DATE) for k, v in cfg.DOCS.items()]
    orgs = [organization(db, prefix+k, v) for k, v in cfg.ORGS.items()]
    for key, (filing, old, new, refs, rejected, assessment, next_action) in cfg.CASES.items():
        page, row, name, rank, box = filing
        matches = db.execute("""SELECT s.display_name,coalesce(s.rank_raw,''),s.box_number,
                     p.research_attempt_number,p.research_status,p.identity_status,p.person_id
                FROM source_records s JOIN person_source_links l USING(source_record_id)
                JOIN person_entities p USING(person_id)
                WHERE s.source_page=? AND s.source_row_number=?""", (page, row)).fetchall()
        if len(matches) != 1 or tuple(matches[0][:6]) != (name, rank, box, *old):
            raise ValueError(f"Unexpected index row or baseline for {key}")
        pid = matches[0][6]
        pids[key] = pid
        docs.append(dict(source(prefix+"index-"+key, SOURCE_PDF_URL+f"#page={page}",
            "National Archives OSS personnel index", "National Archives", "National Archives",
            None, f"PDF p. {page}, row {row}, box {box}", "A_direct_official"),
            access_date=cfg.DATE))
        status, identity = new
        update = dict(person_id=pid, research_status=status, next_action=next_action)
        if identity != old[2]:
            update.update(identity_status=identity, identity_evidence=assessment)
        if key in cfg.VARIANTS:
            update["name_variants"] = cfg.VARIANTS[key]
        updates.append(update)
        attempts.append(dict(
            key=prefix+key+"-review", person_id=pid, attempt_number=old[0]+1,
            source_adapter="manual_primary_source_review",
            query_variant_type="cohort_appointments_and_identity", outcome="source_reviewed",
            started_at=started, completed_at=completed,
            query_text=f"{name}; checked index {page}:{row}; "+ "; ".join(cfg.DOCS[d][0] for d in refs),
            sources_reviewed=1+len({cfg.DOCS[d][0].split("#")[0] for d in refs}),
            candidate_sources_rejected=rejected, rejection_reasons=assessment if rejected else None,
            research_notes=assessment, next_action=next_action, research_agent_version=prefix+"v1"))
    for key, role in cfg.ROLES.items():
        person, org, as_found, relation, title, start, end, statement, timing, refs, context, last, basis, immediate = role
        case = cfg.CASES[person]
        pid, quality = pids[person], cfg.DOCS[refs[0]][-1]
        if not set(refs+context) <= set(case[3]) or case[2][1] not in {"confirmed", "high_confidence"}:
            raise ValueError(f"Missing reviewed evidence or high-confidence identity for {key}")
        affiliations.append(dict(key=prefix+key, person_id=pid, organization_key=prefix+org,
            organization_name_as_found=as_found, relationship_type=relation, role_title=title,
            employer_name_status="named" if relation == "employment" else None,
            start_date=start, end_date=end, date_precision=timing, pre_oss_temporal_basis=basis,
            immediate_pre_oss=immediate, last_civilian_pre_service=last, identity_confidence=case[2][1],
            claim_confidence="high", source_quality=quality, publication_status="published", research_notes=timing))
        links = [dict(source_key=prefix+d, support_type="supports") for d in refs]
        links.extend(dict(source_key=prefix+d, support_type="context_only") for d in context+("index-"+person,))
        kind = ("immediate_pre_oss_affiliation" if immediate else
                "last_civilian_pre_service" if last else "other_pre_oss_affiliation")
        claims.append(dict(key=prefix+key+"-claim", person_id=pid, affiliation_key=prefix+key,
            claim_type=kind, claim_text=statement, evidence_paraphrase=statement,
            identity_match_assessment=case[5], match_notes=case[5], temporal_assessment=timing,
            claim_confidence="high", source_quality=quality, publication_status="published", sources=links))
    return EvidenceBundle.model_validate(dict(
        bundle_version=prefix+"v1", reviewer=cfg.TITLE, sources=docs, organizations=orgs,
        affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts))


def run(cfg, base, first, second, bundle_file, started, completed):
    with closing(open_ro(base)) as old:
        payload = assemble(old, cfg, started, completed)
        bundle_file.write_text(payload.model_dump_json(indent=2, exclude_unset=True)+"\n", encoding="utf-8")
        result = replay(base, first, second, bundle_file, positions=sorted(c[0][:2] for c in cfg.CASES.values()))
        flags = """SELECT person_id,personnel_category,commissioned_officer,allied_or_foreign_personnel
                   FROM person_entities ORDER BY person_id"""
        staff = list(map(tuple, old.execute(flags)))
        links = {tuple(r) for r in old.execute("SELECT * FROM claim_sources")}
        with closing(sqlite3.connect(first)) as db, closing(sqlite3.connect(second)) as other:
            for conn in (db, other):
                conn.execute("PRAGMA foreign_keys=ON")
                conn.execute("PRAGMA temp_store=MEMORY")
                if conn.execute("PRAGMA foreign_key_check").fetchone() or conn.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                    raise ValueError("SQLite integrity audit failed")
                if staff != list(map(tuple, conn.execute(flags))):
                    raise ValueError("Personnel classifications changed during employment review")
                if not links <= {tuple(r) for r in conn.execute("SELECT * FROM claim_sources")}:
                    raise ValueError("Existing citation lost")
                for table in ("civilian_employment_reviews", "archival_catalog_file_locator_reviews", "entity_supersessions"):
                    if fingerprint(old, table) != fingerprint(conn, table):
                        raise ValueError(f"Protected adjudications changed: {table}")
                conn.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
            if snapshot(db) != snapshot(other):
                raise ValueError("Independent copies disagree")
            db.row_factory = sqlite3.Row
            coverage = coverage_report(db)
    return dict(result, preserved_personnel_classifications=True, coverage=coverage)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cohort", required=True)
    for name in ("baseline", "first-copy", "second-copy", "bundle"):
        parser.add_argument("--"+name, type=Path, required=True)
    for name in ("started", "completed"):
        parser.add_argument("--"+name, required=True)
    args = parser.parse_args()
    paths = args.baseline, args.first_copy, args.second_copy
    if not all(p.is_file() for p in paths) or any(p.samefile(q) for i, p in enumerate(paths) for q in paths[i+1:]):
        parser.error("Three distinct files are required")
    print(json.dumps(run(importlib.import_module(args.cohort), *paths, args.bundle, args.started,
                         args.completed), ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
