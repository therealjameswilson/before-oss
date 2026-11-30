"""Correct two historical comparisons using the verified Reserve-card layout."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT

P = "b1156-reserve-card-recheck-v1"
REVIEWER = "Before OSS evidence review: Reserve card correction"
ORIGINAL = ROOT / "research/evidence-page245-army_batch-1155_2026-11-30.json"
OUT = ROOT / "research/evidence-page245-reserve-correction_batch-1156_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1156_reserve_correction.csv"
NOTES = {
    2: ("21","316",
        "Four Army entries agree with C. The exact-field return is an Enlisted Reserve Corps card. "
        "Its correctly aligned birth-year code does not conflict with a 1942 entry, but no independent "
        "birth-year, unit, or original form yet separates the candidates."),
    13: ("24","992",
         "Four Army entries agree with F. This exact-field return is an Enlisted Reserve Corps card. "
         "Its properly aligned birth-year code is compatible with a wartime entry. Rochester's December "
         "1943 roster identifies a Major John F. Kellogg, while the OSS index prints Cpl; no documented "
         "link establishes that the roster refers to the indexed person."),
}
TECHNICAL = official()[2]["stable_url"]+"#page=46"


def build(db, comparisons):
    if (comparisons["payload_sha256"],comparisons["source_records_scanned"]) != (ARMY_BULK_SHA256,ARMY_BULK_RECORDS):
        raise ValueError("Use a verified pinned comparison with private card context.")
    original = EvidenceBundle.model_validate_json(ORIGINAL.read_text(encoding="utf-8"))
    rows = {r["row"]:r for r in comparisons["rows"] if r["page"]==245 and r["row"] in NOTES}
    updates,attempts,decisions=[],[],[]
    for number,(birth,occupation,note) in NOTES.items():
        row=rows[number]
        hit,=row["matches"]
        if (hit["private_card_context"]["layout"],hit["private_card_context"]["birth_year_code"],
            hit["civilian_occupation_code"],hit["name_alignment"],row["shared_identifier"]) != (
                "enlisted_reserve_corps",birth,occupation,"name_agrees",False
        ):
            raise ValueError(f"Reserve comparison changed at row {number}.")
        original_attempt,=(a for a in original.research_attempts if a.key==f"b1155-p245-army-attempt-{number}")
        original_update,=(u for u in original.person_updates if u.person_id==original_attempt.person_id)
        attempt_id=_stable_id("research-attempt",original_attempt.key)
        before,=db.execute("SELECT person_id,attempt_number FROM research_attempts WHERE research_attempt_id=?",
                            (attempt_id,)).fetchall()
        if before!=(row["person_id"],1) or row["person_id"]!=original_attempt.person_id:
            raise ValueError("The original attempt is missing or does not match the printed row.")
        candidate,=db.execute("""
            SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=?
        """,(original_attempt.person_id,row["source_record_id"],hit["record_ordinal"])).fetchone()
        decisions.append((candidate,note))
        references=(" Source: "+TECHNICAL+".")
        if number==13:
            references+=" Rochester military roster: https://www.lib.rochester.edu/IN/RBSCP/Databases/Attachments/Reviews/1943/22-2/1943_December.pdf#page=12."
        # Same keys preserve attempt/fingerprint identity and avoid inflating
        # coverage. The previous bundle remains as an immutable audit trail.
        attempts.append(dict(original_attempt.model_dump(exclude_none=True),research_notes=note+references,
                             rejection_reasons=note,research_agent_version=P))
        updates.append(dict(original_update.model_dump(exclude_none=True),identity_evidence=note))
    return dict(bundle_version=P,reviewer=REVIEWER,person_updates=updates,research_attempts=attempts),decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison"):
        parser.add_argument("--"+flag,type=Path,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(args.comparison.read_text()))
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,"probable",reason,REVIEWER,P) for cid,reason in decisions)
