"""Review mixed Army-field collisions without transferring either candidate's work."""
import argparse
from contextlib import closing
import csv
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1206-p146-collision-"
OUT = ROOT / "research/evidence-page146-collisions_batch-1206_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1206_page146_collisions.csv"
REVIEWER = "Before OSS: distinct printed dossiers, unreconciled Army-field collisions"
CASES = {
    26: ("William W Firman",235,"conflicting","conflicting_sources",
         "The exact protected field retrieves an initialized William W. Firman and another Army entry bearing a different given and family name. Only one of five literal Firman names gives W. Agreement on one record does not explain the other, so neither date, branch nor civilian category is assigned.",
         "Check both Army originals against the signed dossier and a dated service or locality marker."),
    31: ("James Fischer",236,"conflicting","conflicting_sources",
         "This exact field retrieves one James Fischer and another Army name entirely. There are 31 literal James Fischer Army entries; the uninitialed original and conflicting field are insufficient to choose an occupational or education category.",
         "Compare the two Army candidates and the signed original with an independent dated posting. Keep the next printed James Fischer dossier separate."),
    32: ("James Fischer",236,"ambiguous","needs_identity_review",
         "This separate original's exact protected field has no hit. The adjacent identical name has two conflicting Army candidates tied to its different original; neither candidate can be transferred across filings.",
         "Inspect this signed dossier independently and require full name plus a dated assignment or locality before using any earlier work."),
}
EXPECTED = {
    26: {
        ("name_agrees","FIRMAN WILLIAM W","120842","069","enlisted_reserve_corps"),
        ("name_conflict","BAIRD JRFO F","110146","345","enlistment"),
    },
    31: {
        ("name_agrees","FISCHER JAMES","260743","992","enlistment"),
        ("name_conflict","CLAYTOR ELLZS O","041143","310","enlistment"),
    },
    32: set(),
}
LITERAL = {26:{"middle_agrees":1,"middle_differs":4},31:{"middle_not_required":31},32:{"middle_not_required":31}}


def build(db,comparison,census,started,completed):
    pin = ARMY_BULK_SHA256,ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,146) or datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Use the pinned comparison, name census and ordered review times.")
    gaps = {r["row_in_page"]:r["person_id"] for r in select_gaps(db,page=146,limit=500)["people"]}
    rows = {r["row"]:r for r in comparison["rows"] if r["page"]==146 and r["row"] in CASES and
            r["comparison_basis"]=="exact_eight_digit"}
    if rows.keys()!=CASES.keys() or len({r["person_id"] for r in rows.values()})!=len(CASES):
        raise ValueError("Preserve three distinct cited originals, including both James Fischer filings.")
    decisions, outcomes = [],{}
    for row,(name,box,identity,status,note,follow) in CASES.items():
        r = rows[row]
        if r["shared_identifier"] or r["person_id"]!=gaps.get(row) or census["counts_by_printed_row"][str(row)]!=LITERAL[row]:
            raise ValueError(f"Recheck page 146/{row}; do not overwrite a later review.")
        previous = db.execute("""
            SELECT attempt_number,source_adapter,outcome,sources_reviewed FROM research_attempts WHERE person_id=?
        """,(r["person_id"],)).fetchall()
        if previous!=[(1,"loc","no_result",0)]:
            raise ValueError(f"Recheck the discovery-only attempt at 146/{row}.")
        observed = set()
        for hit in r["matches"]:
            candidate, = db.execute("""
                SELECT candidate_match_id,json_extract(evidence_json,'$.army_name')
                FROM candidate_matches WHERE person_id=? AND match_assessment='unreviewed'
                  AND json_extract(evidence_json,'$.source_record_id')=?
                  AND json_extract(evidence_json,'$.bulk_record_ordinal')=?
            """,(r["person_id"],r["source_record_id"],hit["record_ordinal"])).fetchall()
            alignment = hit["name_alignment"]
            if alignment=="name_conflict" and hit["name_conflict_class"]!="substantive_name_difference":
                raise ValueError(f"Recheck the non-name-matching candidate at 146/{row}.")
            observed.add((alignment,candidate[1],hit["army_entry_date_code"],hit["civilian_occupation_code"],
                          hit["private_card_context"]["layout"]))
            decisions.append((candidate[0],"plausible" if alignment=="name_agrees" else "rejected",note))
        if len(r["matches"])!=len(EXPECTED[row]) or observed!=EXPECTED[row]:
            raise ValueError(f"Recheck the complete comparison at 146/{row}.")
        outcomes[row] = (name,box,"in_progress",1,identity,status,None,note,f"Box {box}: {follow}",("army","tech"),[])
    idx,army,tech,_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=146",archival_identifier="RG 226, Entry A1-224, Boxes 235–236",
             locator="Printed p. 146, rows 26, 31, 32; protected fields withheld"),
        dict(army,key=P+"army",locator="Four individually checked exact-field Army candidates and one no-hit original; protected fields withheld"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; enlistment and reserve formats"),
    ]
    bundle = assemble(db,started,completed,docs,[],outcomes,prefix=P,page=146,reviewer=REVIEWER)
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    for update,attempt in zip(bundle["person_updates"],bundle["research_attempts"],strict=True):
        row = int(attempt["key"].rsplit("-",1)[1])
        update["archival_review_priority"] = "high"
        attempt.update(query_text=f"Printed p. 146/{row}: {CASES[row][0]}, exact field, literal cohort and all archived card layouts.",
                       query_variant_type="protected_field_conflict_review",rejection_reasons=CASES[row][4])
    return bundle,decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                               args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,decision,note,REVIEWER,bundle["bundle_version"]) for key,decision,note in decisions)
