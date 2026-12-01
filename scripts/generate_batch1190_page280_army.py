"""Review the eleven exact-field hits on page 280, preserving ambiguous originals."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import RESERVE, Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT

P = "b1190-p280-army-"
OUT = ROOT / "research/evidence-page280-army_batch-1190_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1190_page280_army.csv"
REVIEWER = "Before OSS: page 280 printed names, shared-field pairs and Army categories"
CASES = {
    3: Case("Narcizus J Litwinas",457,"081041","849",shared_field=True,
            extra="The field appears in the separately preserved page 279 Marcizus J. Litivinos filing. The Army spelling agrees with this original only; no occupation or variant is assigned."),
    4: Case("Lee W Liukko",457,"241143","736",occupation="Chauffeur or bus, taxi, truck, or tractor driver",image=174,
            extra="One exact literal name; this broad category identifies no particular vehicle or business."),
    10: Case("Carl B Livingston",458,"290244","592"),
    23: Case("Stacey Lloyd",458,"181242","001",shared_field=True,alignment="name_conflict",
             extra="The exact field retrieves Kwong W. Lo, not Stacey Lloyd. No acting category or military date is transferred to this original."),
    26: Case("Kwong W Lo",458,"181242","001",shared_field=True,
             extra="This is the matching literal Army name, but the field also appears on the distinct Stacey Lloyd original. The shared field does not warrant their merger or a particular civilian job."),
    29: Case("Donald J Lobsinger",458,"180144","992",alignment="name_conflict"),
    30: Case("Julius Lobuono",458,"090943","649",alignment="name_conflict",spacing_only=True,
             extra="The original prints Lobuono while the Army card has Lo Buono. The printing/publishing code is not evidence of a particular earlier job."),
    36: Case("Jack E Lockard",458,"220942","138",layout=RESERVE,alignment="name_conflict",
             extra="The Army name is materially incomplete and does not establish Jack Lockard as a variant. No occupation transfers."),
    37: Case("Charles A Locke",458,"130445","446"),
    41: Case("Zebie J Lockhart",458,"160343","581",occupation="Motor-vehicle mechanic or repair worker",image=175,
             extra="The dated matching record gives no employer, trade specialty, or employment date range."),
    45: Case("Alexander S Lockwood",459,"250242","175",occupation="Salesperson",image=171,
             extra="The code does not name a company, product, or shop."),
}
HOLDS = {
    10: ("LIVINGSTON CARL B JR",(12,1),
         "One of twelve literal Army names agrees on B.; the Army card includes a suffix not in this original. The exact field is a good lead but independent evidence does not resolve the suffix or first wartime locality.",
         "Seek the signed complete name and suffix, unit, and independent dated employer before adopting the category."),
    29: ("LOBSINGER DONN J",(0,0),
         "The Army card prints Donn while the OSS index prints Donald. The exact field, middle initial and surname warrant testing a short given-name variant, but the available sources do not establish it or dated enrollment.",
         "Compare signed first-name forms and a separate dated personnel or student record. Do not assign the student code."),
    37: ("LOCKE CHARLES A",(34,3),
         "Three of 34 literal Army names corroborate A. The protected field matches once, but no second marker establishes this private's locality, first unit or prior work. The April 1945 category cannot be treated as pre-OSS on chronology alone.",
         "Check complete A., locality and first unit against an independent dated source before adopting the category."),
}


def build(db, comparison, census, started, completed):
    bundle, decisions = build_exact_page(db,comparison=comparison,census=census,page=280,prefix=P,
        cases=CASES,reviewer=REVIEWER,access_date="2026-12-01",started=started,completed=completed)
    for group,wanted in (
        ("p279-280-marcizus-narcizus-litivinos-litwinas-b620",[(279,34),(280,3)]),
        ("p280-stacey-lloyd-kwong-w-lo-conflict-b620",[(280,23),(280,26)]),
    ):
        originals = db.execute("""
            SELECT s.source_page,s.source_row_number,p.person_id FROM source_records s
            JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
            WHERE p.possible_duplicate_group=? ORDER BY 1,2
        """,(group,)).fetchall()
        if [r[:2] for r in originals] != wanted or len({r[2] for r in originals}) != 2:
            raise ValueError("Resolve a changed cluster without joining original filings.")
    rows = {r["row"]:r for r in comparison["rows"] if r["page"]==280}
    for row,(literal,counts,reason,action) in HOLDS.items():
        values=census["counts_by_printed_row"][str(row)]
        if (sum(values.values()),values.get("middle_agrees",0)) != counts:
            raise ValueError(f"Recheck name-scope counts at 280/{row}.")
        r=rows[row]
        hit,=r["matches"]
        key,name=db.execute("""
            SELECT candidate_match_id,json_extract(evidence_json,'$.army_name') FROM candidate_matches
            WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """,(r["person_id"],r["source_record_id"],hit["record_ordinal"])).fetchone()
        if name != literal:
            raise ValueError(f"Recheck the literal Army name at 280/{row}.")
        u,=[u for u in bundle["person_updates"] if u["person_id"]==r["person_id"]]
        a,=[a for a in bundle["research_attempts"] if a["person_id"]==r["person_id"]]
        action=f"Box {CASES[row].box}: {action}"
        u.update(identity_status="ambiguous",identity_evidence=reason,research_status="needs_identity_review",
                 archival_review_priority="high",next_action=action)
        a.update(research_notes=reason,rejection_reasons=reason,next_action=action)
        decisions=[(k,"plausible",reason) if k==key else (k,d,n) for k,d,n in decisions]
    return bundle,decisions


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for label in ("database","comparison","name-census"):
        parser.add_argument("--"+label,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    a=parser.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(a.comparison.read_text()),json.loads(a.name_census.read_text()),
                               a.started,a.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,status,note,REVIEWER,bundle["bundle_version"])
                         for key,status,note in decisions)
