"""Correct the Box 805 Vinette review note without rewriting the prior research attempt."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT
from scripts.generate_batch1433_box697_closeout import load_old
from scripts.generate_batch1464_box728_closeout import prior_item

OUT = ROOT / "research/evidence-box805-vinette-correction_batch-1542_2026-12-07.json"
PERSON = "438e4aaf-2eb4-5250-84d3-8f89e7df6d6d"
AFFILIATION = "noel-e-vinette-army-category-b986-row15"
ORIGINAL = "evidence-page483-joseph-viggiani-to-edward-virant-review_batch-986_2026-10-30.json"
EVIDENCE = (
    "The protected field and exact initialized name agree with the January 1944 Army entry. "
    "The historical category is students (occupations not classified elsewhere), not an unspecified "
    "civilian category. The Army intake date is not a school departure date. No school, paid job "
    "or immediate pre-OSS assignment is established."
)
TIMING = "The 1944-01-18 date is the Army intake date, not a confirmed student attendance or departure date."


def build(db):
    current = db.execute(
        """SELECT p.person_id,p.display_name,p.identity_status,p.research_status,p.research_attempt_number
           FROM person_entities p JOIN person_source_links USING(person_id) JOIN source_records r USING(source_record_id)
           WHERE r.box_number=805 AND r.source_page=483 AND r.source_row_number=38"""
    ).fetchall()
    if current != [(PERSON,"Noel E Vinette","high_confidence","requires_archival_review",2)]:
        raise ValueError("Box 805/483/38 changed; re-review the correction against the current checkpoint.")
    _, army, tech, codes = official()
    new_sources = {
        "army": dict(army,key="b1542-vinette-army",locator="Box 805 protected comparison, January 1944."),
        "tech": dict(tech,key="b1542-vinette-tech",locator="Army intake date, not school departure."),
        "codes":dict(codes,key="b1542-vinette-codes",locator="Civilian occupation: students (occupations not classified elsewhere)."),
    }
    old = [load_old(ORIGINAL)]
    aff = dict(prior_item(old,"affiliations",AFFILIATION),end_date=None,start_date=None,
               date_precision=TIMING,pre_oss_temporal_basis="temporal_relation_uncertain",research_notes=EVIDENCE)
    claim = dict(prior_item(old,"claims","occupation-noel-e-vinette-b986-row15"),
                 claim_text="The January 1944 Army card records the historical civilian category: students.",
                 evidence_paraphrase="The Army intake records student status but names no school.",
                 evidence_excerpt=None,temporal_assessment=TIMING,identity_match_assessment=EVIDENCE,match_notes=EVIDENCE,
                 sources=[dict(source_key=new_sources[k]["key"]) for k in ("army","codes")]+
                         [dict(source_key=new_sources["tech"]["key"],support_type="context_only")])
    bundle = dict(bundle_version="b1542-box805-vinette-correction-v1",
                  reviewer="Before OSS: correction to previously inspected Army intake code",
                  sources=[dict(v,access_date="2026-12-07") for v in new_sources.values()],
                  affiliations=[aff],claims=[claim],
                  person_updates=[dict(person_id=PERSON,identity_evidence=EVIDENCE,
                                       next_action="Identify the school and attendance dates, plus any pre-OSS duty or paid work.")])
    EvidenceBundle.model_validate(bundle)
    return bundle


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",required=True,type=Path)
    cli.add_argument("--output",default=OUT,type=Path)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
