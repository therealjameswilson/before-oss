"""Adjudicate page 278 Army cards while preserving near names and separate originals."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import RESERVE, Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT

P = "b1188-p278-army-"
OUT = ROOT / "research/evidence-page278-army_batch-1188_2026-12-01.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-12-01_batch1188_page278_army.csv"
REVIEWER = "Before OSS: original names, literal Army cards, and separate filing decisions"
CASES = {
    6: Case("Allen V Linde",454,"100741","018",occupation="Industrial engineer",image=170,
            extra="The industrial engineering code does not name a plant, consulting firm or individual employer."),
    8: Case("Robert A Lindemann",454,"110842","602",layout=RESERVE,alignment="name_conflict"),
    13: Case("Richard Linder",454,"140543","992"),
    15: Case("Pertti J. C. Lindfors",454,"011242","992",layout=RESERVE),
    19: Case("Jesse O Lindley",454,"071242","992",occupation="Student (Army civilian category)",image=304,
             extra="The card includes Jr., which the printed index omits. The checked full initialized name and field agree; no signed name change or particular school is asserted."),
    25: Case("George I Lindsey",454,"140943","619"),
    27: Case("Alvin Lindsten",454,"150143","251",alignment="name_conflict"),
    28: Case("James F Lindstrom",454,"190542","137",occupation="Stenographer or typist (combined category)",image=171,
             extra="The May 1942 card does not specify the business, legal or government office."),
    31: Case("Joseph Linek",454,"160141","830",occupation="Lumber, rafting or woodcutting work (combined category)",image=173,
             extra="The sole literal name also agrees with the checked field; no company or exact activity is provided."),
    33: Case("George Lingenfelter",455,"101041","736",
             occupation="Chauffeur or bus, taxi, truck or tractor driver (combined category)",image=174,
             extra="The card includes R.; the original omits the middle information. A combined code does not identify the vehicle, employer, or location."),
    34: Case("John O Lingor",455,"290742","999",alignment="name_conflict"),
    36: Case("William R Link",455,"090643","992"),
    37: Case("Everett L Linker",455,"250243","316",occupation="Farm hand on general farms",image=172,
             extra="The code does not name an owner, farm or locality and does not imply ownership."),
    40: Case("Douglas G. R. Linman",455,"110241","105",alignment="name_conflict"),
    43: Case("Harrison R Linnel",455,"160942","105",alignment="name_conflict"),
    44: Case("Charles N Linscott",455,"140442","073",occupation="Wholesale manager",image=171,
             extra="The category does not name the employer or type of wholesale goods."),
    45: Case("Gordon R Linscott",455,"091242","138",layout=RESERVE,occupation="Stock clerk",image=171,
             extra="No employer or trade is named. His work category is not transferred to another Linscott."),
    46: Case("Richard E Linscott",455,"180942","760",occupation="Filling-station or parking-lot attendant (combined category)",image=174,
             extra="Neither particular duties nor a company, including an oil company, are identified by the code."),
}
HOLDS = {
    8: ("LINDEMANN RO ERT A",(7,1),
        "The Army card prints a gap in the given name where B would occur. One of seven literal Army names agrees with A. The damaged-looking value is a plausible lead, not independent identification or a manufacturing occupation.",
        "Read the original signed name and dated locality or posting before adopting the described candidate."),
    13: ("LINDER RICHARD P",(11,0),
         "Eleven Richard Linder cards lack a middle for comparison with this original. The exact field points to one Richard P., but there is no independently corroborated first unit or locality, and the P. is not adopted.",
         "Compare complete signed name, field and wartime orders before attaching student status."),
    15: ("LINDFORS PERTTI J C",(1,1),
         "The literal Army card and field align with this ungraded Pertti J. C. Lindfors filing. A second, separately filed person with the identical initialized name is listed as second lieutenant. Neither signed chronology has established the relation between the two, so no student category or merge is adopted.",
         "Compare the signed identity, original numbers, commission and dated earlier education in both Box 454 files."),
    25: ("LINDSEY GEORGE I",(50,1),
         "One of fifty literal George Lindsey cards agrees on I. The exact field is meaningful but there is no separate wartime identifier beyond the common initialized name and field.",
         "Confirm complete I., first duty and locality with a separately dated source before applying a job code."),
    27: ("LINDSTEN ALVRM",(0,0),
         "The same protected field supplies the unusual surname but a different literal given name. The awkward spelling may reflect a card or transcription error; it is not corrected, and no work category is adopted.",
         "Check the original handwritten first name, service field, signed date and independent work document."),
    34: ("LINGOL JOHN O",(0,0),
         "The initialized name agrees but the Army surname ends in L while the index ends in R. Without corroboration this is a variant lead, not a confirmed match or interpretable occupation.",
         "Verify signed surname, full O. and initial duty, retaining the printed spelling."),
    36: ("LINK WILLIAM R",(59,4),
         "Four of fifty-nine literal names agree on R. The exact field is one strong marker, but the other candidate histories cannot be distinguished by a separate dated service or locality record.",
         "Read complete R., first duty, and a separately dated school or other identity source."),
    40: ("LINMAN DOUGLASS G R",(0,0),
         "The full initials align but the card spells the given name Douglass rather than Douglas. The exact field is meaningful; the extra letter is not treated as an established variant without independent evidence.",
         "Verify full given name and both middle initials against signed paperwork before copying work or dates."),
    43: ("LINNELL HARRISON R",(0,0),
         "The card uses a second terminal L in the surname; the initialized given name and exact field agree. This plausible spelling lead is not assigned an occupation without separate verification.",
         "Check the signed surname and full R., initial service and dated civilian work."),
}


def build(db,comparison,census,started,completed):
    b,decisions = build_exact_page(
        db,comparison=comparison,census=census,page=278,prefix=P,cases=CASES,reviewer=REVIEWER,
        access_date="2026-12-01",started=started,completed=completed)
    pair = db.execute("""
        SELECT s.source_row_number,p.person_id,p.possible_duplicate_group FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.source_page=278 AND s.source_row_number IN (14,15) ORDER BY 1
    """).fetchall()
    if len({r[1] for r in pair}) != 2 or {r[2] for r in pair} != {"p278-pertti-j-c-lindfors-b620"}:
        raise ValueError("Recheck the separate Pertti Lindfors original filings.")
    rows = {r["row"]:r for r in comparison["rows"] if r["page"] == 278}
    for row,(literal,count,reason,action) in HOLDS.items():
        v = census["counts_by_printed_row"][str(row)]
        if (sum(v.values()),v.get("middle_agrees",0)) != count:
            raise ValueError(f"Recheck same-name evidence at 278/{row}.")
        item = rows[row]
        hit, = item["matches"]
        cid,name = db.execute("""
            SELECT candidate_match_id,json_extract(evidence_json,'$.army_name') FROM candidate_matches
            WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """,(item["person_id"],item["source_record_id"],hit["record_ordinal"])).fetchone()
        if name != literal:
            raise ValueError(f"Recheck the plausible spelling or disambiguation at 278/{row}.")
        u, = [u for u in b["person_updates"] if u["person_id"] == item["person_id"]]
        a, = [a for a in b["research_attempts"] if a["person_id"] == item["person_id"]]
        action = f"Box {CASES[row].box}: {action}"
        u.update(identity_status="ambiguous",identity_evidence=reason,research_status="needs_identity_review",
                 archival_review_priority="high",next_action=action)
        a.update(research_notes=reason,rejection_reasons=reason,next_action=action)
        decisions = [(c,"plausible",reason) if cid == c else (c,d,r) for c,d,r in decisions]
    return b,decisions


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("database","comparison","name-census"):
        p.add_argument("--"+arg,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    args = p.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,decisions = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                            args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,status,note,REVIEWER,b["bundle_version"])
                         for key,status,note in decisions)
