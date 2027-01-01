"""Build a reviewed, fixed-cohort bundle without importing raw archival text or identifiers."""
from contextlib import closing
from pathlib import Path
import json
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1064_opening_bundle import A, source
from scripts.generate_batch1276_box527_recheck import existing_org

BOARD = "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full"
INDEX = "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf"


def build_board_bundle(db, started, completed, *, prefix, date, cases, roles, docs, existing, new):
    sources, updates, affiliations, claims, attempts = [], [], [], [], []
    ids = {}

    def add(key, *args):
        sources.append(dict(source(prefix+key, *args), access_date=date))

    board = {c.board for c in cases.values()}
    board |= {r for c in cases.values() for r in c.more if r.startswith("board")}
    for key in sorted(board):
        page = int(key.removeprefix("board"))
        add(key, f"{BOARD}#page={page}", "1944 OSS personnel review-board interviews",
            "Office of Strategic Services review board", "Hoover Institution Library & Archives",
            "1944", f"PDF p. {page}; wartime interview entries reviewed in searchable text.", A)
    for key, args in docs.items():
        add(key, *args)
    for key, c in cases.items():
        page, row = c.position
        got = list(db.execute(
            """SELECT r.display_name,coalesce(r.rank_raw,''),r.box_number,p.identity_status,
               p.research_status,p.research_attempt_number,p.person_id
               FROM source_records r JOIN person_source_links l USING(source_record_id)
               JOIN person_entities p USING(person_id)
               WHERE r.source_page=? AND r.source_row_number=?""", c.position))
        if len(got) != 1 or got[0][:-1] != (c.name, c.rank, c.box, *c.previous):
            raise ValueError(f"Printed filing or previously reviewed state changed for {key}.")
        pid = got[0][-1]
        if list(db.execute(
                "SELECT source_page,source_row_number FROM source_records JOIN person_source_links USING(source_record_id) WHERE person_id=?",
                (pid,))) != [c.position]:
            raise ValueError(f"Unexpected additional filing for {key}.")
        ids[key] = pid
        idx = f"index-{page}-{row}"
        add(idx, f"{INDEX}#page={page}", "National Archives OSS personnel index",
            "National Archives", "National Archives", None, f"PDF p. {page}, row {row}, box {c.box}; original filing.", A)
        person = dict(person_id=pid, identity_status=c.result[0], identity_evidence=c.note,
                      name_variants=list(c.variants) or None, research_status=c.result[1],
                      manual_review_required=True, next_action=c.follow,
                      archival_review_priority="high" if c.result[1] in {
                          "requires_archival_review","needs_identity_review","conflicting_sources",
                      } else "medium")
        if c.category:
            person.update(personnel_category=c.category[0], commissioned_officer=c.category[1])
        updates.append(person)
        attempts.append(dict(key=prefix+key+"-review", person_id=pid, attempt_number=c.previous[2]+1,
                             source_adapter="manual_primary_source_review", query_variant_type="documentary_pre_oss_pathway",
                             outcome="source_reviewed", started_at=started, completed_at=completed,
                             query_text=f"{c.name}: printed index {page}:{row}; wartime review-board entry and independent source checks where available.",
                             sources_reviewed=len({idx, c.board, *c.more}), candidate_sources_rejected=c.rejected,
                             rejection_reasons=c.note if c.rejected else None, research_notes=c.note, next_action=c.follow,
                             research_agent_version=prefix+"v1"))

    if len(set(ids.values())) != len(cases):
        raise ValueError("More than one case resolves to the same entity.")
    for role in roles:
        c, pid = cases[role.person], ids[role.person]
        page, row = c.position
        key = prefix+role.person+"-"+role.key
        support = {c.board: "supports", **dict.fromkeys(role.support,"supports")}
        for ref in (*role.context, f"index-{page}-{row}"):
            support.setdefault(ref, "context_only")
        visibility = "publish_qualified" if role.grade == "medium" else "published"
        affiliations.append(dict(
            key=key, person_id=pid, organization_key=prefix+role.org if role.org else None,
            organization_name_as_found=role.as_found, relationship_type=role.relationship,
            role_title=role.title, occupation=role.title, country=role.country, start_date=role.start,
            date_precision=role.timing, immediate_pre_oss=role.immediate, last_civilian_pre_service=False,
            employer_name_status=("named" if role.org else "unnamed") if role.relationship=="employment" else None,
            pre_oss_temporal_basis="explicit_immediate" if role.immediate else "documented_prewar",
            identity_confidence=c.result[0], claim_confidence=role.grade, source_quality=A,
            publication_status=visibility, research_notes=role.timing,
        ))
        claims.append(dict(
            key=key+"-claim", person_id=pid, affiliation_key=key,
            claim_type="immediate_pre_oss_affiliation" if role.immediate else "other_pre_oss_affiliation",
            claim_text=role.evidence, evidence_paraphrase=role.evidence,
            identity_match_assessment=c.note, temporal_assessment=role.timing, match_notes=c.note,
            source_quality=A, claim_confidence=role.grade, publication_status=visibility,
            sources=[dict(source_key=prefix+ref,support_type=kind) for ref,kind in support.items()],
        ))
    return dict(bundle_version=prefix+"v1", reviewer="Before OSS interview-led review", sources=sources,
                organizations=[existing_org(db, prefix+k, oid) for k,oid in existing.items()]+list(new),
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


def write_board_bundle(db_path: Path, out: Path, started: str, completed: str, **review):
    with closing(sqlite3.connect(db_path.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build_board_bundle(db,started,completed,**review)
    EvidenceBundle.model_validate(bundle)
    out.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
