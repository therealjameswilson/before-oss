"""Adjudicate the page 277 Army comparison without silently correcting names."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import RESERVE, Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT

P = "b1187-p277-army-"
OUT = ROOT / "research/evidence-page277-army_batch-1187_2026-12-01.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-12-01_batch1187_page277_army.csv"
REVIEWER = "Before OSS: page 277 exact Army candidates, literal names and dated occupational codebooks"
CASES = {
    2: Case("Richard Lichtenstein",452,"091042","068",layout=RESERVE,
            occupation="Semiprofessional occupation, not elsewhere classified",image=171,
            extra="The literal name is distinctive in the pinned data; no specific profession is named by the residual code."),
    8: Case("Gerald L Liebenau",452,"050644","992",occupation="Student (Army civilian category)",image=304,
            extra="The record does not name a school or certify enrollment."),
    14: Case("Sam Lieberman",452,"080443","050"),
    16: Case("Harold Liebman",452,"290942","992",layout=RESERVE,alignment="name_conflict"),
    22: Case("Charles M Lightbown",453,"211042","525",occupation="Carpenter",image=174,
             extra="The category does not name a firm, job site, or employer."),
    23: Case("Judson H Lightsey",453,"090545","039",occupation="Professional occupation, not elsewhere classified",image=171,
             extra="The May 1945 entry cannot date his first OSS duty or establish a specific earlier profession."),
    24: Case("Harry A Lightstone",453,"101142","016",layout=RESERVE,occupation="Civil engineer",image=170,
             extra="The reserve record does not say who employed him or in what place."),
    27: Case("Joseph Likens",453,"200943","803",occupation="Beverage production work",image=173,
             extra="The category does not identify a drink, product or manufacturer."),
    28: Case("Alfred N Lilenthal",453,"130943","097",alignment="name_conflict"),
    37: Case("Donald J Lilly",453,"110943","736",occupation="Chauffeur or bus, taxi, truck or tractor driver (combined category)",image=174,
             extra="The combined group does not distinguish the vehicle, exact role, or employer."),
    38: Case("Soo W Lim",453,"100942","992",layout=RESERVE,occupation="Student (Army civilian category)",image=304,
             extra="No school or enrollment date is known from this entry."),
    40: Case("Joseph G Limandri",453,"140742","768",occupation="Packing, filling, labeling, marking, bottling or related work",image=174,
             extra="Multiple duties share this code; no individual factory is named."),
    41: Case("James R Limer",453,"110243","678",occupation="Machine shop or related work, not elsewhere classified",image=174),
    42: Case("Tek Y Lin",453,"220143","992",occupation="Student (Army civilian category)",image=304,
             extra="The code establishes neither a particular school nor any salary."),
    46: Case("Kenneth A Lindamood",453,"080943","922",occupation="Mineral extraction work, not elsewhere classified",image=174,
             extra="The record does not name a mine, company, location or exact job."),
}
HOLDS = {
    14: ((9,0),"Nine literal Sam Lieberman records lack printed middle information; Samuel is also a search variant. The exact field is one marker, not an independently verified duty or locality. No laboratory job or employer is adopted.",
         "Find the complete signed name, initial service and separate locality evidence."),
    16: ((2,0),"The exact field points to an Army Reserve card ending the given name at HAROL. A missing terminal letter is a plausible transcription or card lead, not a confirmed identity. No student status is transferred.",
         "Compare the signed full given name, field and independently dated Reserve or school evidence."),
    28: ((0,0),"The exact field is associated with Alfred M. Lilienthal, whereas the index visibly prints Alfred N. Lilenthal. Both the surname spelling and middle initial differ; the field is a lead, not proof of an alias or career.",
         "Compare the signed dossier to independent military or civilian records before adopting the different name, dates or work."),
}


def build(db,comparison,census,started,completed):
    b,decisions = build_exact_page(
        db,comparison=comparison,census=census,page=277,prefix=P,cases=CASES,reviewer=REVIEWER,
        access_date="2026-12-01",started=started,completed=completed)
    rows = {r["row"]:r for r in comparison["rows"] if r["page"] == 277}
    for row,(count,reason,action) in HOLDS.items():
        cell = census["counts_by_printed_row"][str(row)]
        if (sum(cell.values()),cell.get("middle_agrees",0)) != count:
            raise ValueError(f"Recheck literal-name census at 277/{row}.")
        item = rows[row]
        hit, = item["matches"]
        cid,nm = db.execute("""
            SELECT candidate_match_id,json_extract(evidence_json,'$.army_name') FROM candidate_matches
            WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """,(item["person_id"],item["source_record_id"],hit["record_ordinal"])).fetchone()
        if nm != {14:"LIEBERMAN SAM",16:"LIEBMAN HAROL",28:"LILIENTHAL ALFRED M"}[row]:
            raise ValueError(f"Recheck substantive differences in Army name at 277/{row}.")
        u, = [u for u in b["person_updates"] if u["person_id"] == item["person_id"]]
        a, = [a for a in b["research_attempts"] if a["person_id"] == item["person_id"]]
        action = f"Box {CASES[row].box}: {action}"
        u.update(identity_status="ambiguous",identity_evidence=reason,research_status="needs_identity_review",
                 archival_review_priority="high",next_action=action)
        a.update(research_notes=reason,rejection_reasons=reason,next_action=action)
        decisions = [(c,"plausible",reason) if c == cid else (c,d,r) for c,d,r in decisions]
    return b,decisions


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("database","comparison","name-census"):
        p.add_argument("--"+arg,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    args = p.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,d = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                    args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,state,note,REVIEWER,b["bundle_version"]) for cid,state,note in d)
