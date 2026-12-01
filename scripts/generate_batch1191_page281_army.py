"""Adjudicate exact-field Army candidates after page 281's library discoveries."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import RESERVE, Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT

P = "b1191-p281-army-"
OUT = ROOT / "research/evidence-page281-army_batch-1191_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1191_page281_army.csv"
REVIEWER = "Before OSS: p. 281 individual Army chronology and shared-field adjudication"
CASES = {
    3: Case("Patsy W Loconto",459,"140543","180",shared_field=True,alignment="name_conflict"),
    5: Case("Edward Lodzieski",459,"230742","403",occupation="Beverage production worker",image=173,
            extra="The category names no product, factory, or employer."),
    8: Case("Max Loeb",459,"140543","180",shared_field=True,
            extra="The literal Army name agrees with the private filing, but the same field is printed on Patsy W. Loconto and Robert D. Loeb. The lieutenant Max Loeb filing has a different field. No occupation transfers."),
    10: Case("Robert D Loeb",459,"140543","180",shared_field=True,alignment="name_conflict"),
    11: Case("Charles F Loeffler",459,"160244","992",occupation="Student (Army civilian category)",image=304,
             extra="One of eight literal names agrees on F. The dated card identifies no institution or duration of study."),
    15: Case("George L Loens",459,"241142","105",occupation="General office clerk",image=171),
    18: Case("Paul E Loeschner",459,"140543","992",occupation="Student (Army civilian category)",image=304,
             extra="No school, enrollment date or employer is named."),
    21: Case("Robert B Loftfield",459,"070345","007",preserve_status="occupation_only_found",prior_attempts=2,
             extra="The March 1945 card agrees on the exact field and name. His first-person account dates his draft to 1944 and describes OSS-related work beforehand. Do not overwrite either date or add the card's civilian category."),
    24: Case("Robert C Logan",460,"281242","693"),
    25: Case("Arthur A Logne",460,"011242","064",layout=RESERVE,alignment="name_conflict"),
    31: Case("Roland Lohse",460,"061042","069",layout=RESERVE,
             occupation="Semiprofessional occupation, not elsewhere classified",image=171,
             extra="The residual group names no occupation or hiring institution more specific than the source label."),
    35: Case("Joseph Lombardelli",460,"061042","101",layout=RESERVE,
             occupation="Bookkeeper or cashier, except bank cashier",image=171),
    37: Case("James A Lombardi",460,"020743","750"),
    38: Case("Vito A Lombardo",460,"201142","105",layout=RESERVE,occupation="General office clerk",image=171,
             extra="The exact field and A. support the printed Lombardo, not the nearby Lombardi."),
    40: Case("Joseph Lomicky",460,"050743","137",occupation="Stenographer or typist",image=171,
             extra="Two literal given and family names occur. Only the case examined agrees on the exact protected field; the category names no office or employer."),
    41: Case("Victor Lomoriello",460,"200943","736",occupation="Chauffeur or bus, taxi, truck, or tractor driver",image=174,
             extra="The exact comparison and distinctive given and family names agree; S. on the Army entry is not added to the printed index name."),
    43: Case("Paul London",460,"271042","175",layout=RESERVE),
    46: Case("David M Loney",460,"210142","736",
             occupation="Chauffeur or bus, taxi, truck, or tractor driver",image=174,
             extra="The January 1942 date precedes OSS. The code names neither a vehicle type nor an employer."),
}

REVIEWS = {
    3: ("LOEB MAX",(1,1),"rejected",
        "The exact field retrieves Max Loeb rather than Patsy W. Loconto. The identical field on separate originals does not transfer the Army career to Loconto.",
        "Compare signed Box 459 files for all linked leads. Verify full W. and the original protected field; retain Loconto's own profile."),
    10: ("LOEB MAX",(8,1),"rejected",
         "The card name Max Loeb does not match Robert D. Loeb. The shared field is evidence of a conflict, not a record of Robert's civilian occupation.",
         "Verify the full D., signed first record and a separate dated workplace or unit."),
    24: ("LOGAN ROBERT C",(129,5),"plausible",
         "Five of 129 literal Army names agree on C. An exact field is one strong marker but no independent wartime unit, date, or locality ties the code to this technician.",
         "Compare full C., first unit and an independently dated workplace before accepting an occupation."),
    25: ("LOGUE ARTHUR A",(0,0),"plausible",
         "The card has Logue rather than Logne. The identical field and matching A. warrant checking a spelling variation without adopting the card's date or career. The separately filed Arthur H. Logue Jr. is not this record.",
         "Compare complete initialized names, signed surname spellings and initial duty dates in Box 460."),
    37: ("LOMBARDI JAMES A",(15,2),"plausible",
         "Two of fifteen literal Army names match A. The exact field is a lead, but an independently dated unit, locality or job is still necessary to resolve the common name.",
         "Find full A., initial military posting and a separately dated work source."),
    43: ("LONDON PAUL",(6,0),"plausible",
         "Six literal Army names agree on the given and family names. The exact field alone does not identify the ungraded original's locality or career.",
         "Verify a second marker beyond the exact field before choosing a dated military or civilian record."),
}


def build(db, comparison, census, started, completed):
    bundle, decisions = build_exact_page(db,comparison=comparison,census=census,page=281,prefix=P,
        cases=CASES,reviewer=REVIEWER,access_date="2026-12-01",started=started,completed=completed,
        review_after_loc_discovery=True)
    originals = db.execute("""
        SELECT s.source_row_number,p.person_id,s.serial_number_normalized FROM source_records s
        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.source_page=281 AND p.possible_duplicate_group='p281-loconto-loeb-identifier-conflict-b621' ORDER BY 1
    """).fetchall()
    if [r[0] for r in originals] != [3,8,9,10] or len({r[1] for r in originals}) != 4 or (
        originals[0][2] != originals[1][2] or originals[0][2] != originals[3][2] or originals[2][2] == originals[0][2]
    ):
        raise ValueError("Preserve the four Loconto/Loeb originals and their distinct field states.")
    rows = {r["row"]:r for r in comparison["rows"] if r["page"]==281}
    for row,(literal,counts,decision,reason,action) in REVIEWS.items():
        values=census["counts_by_printed_row"][str(row)]
        if (sum(values.values()),values.get("middle_agrees",0)) != counts:
            raise ValueError(f"Recheck name-scope counts at 281/{row}.")
        r=rows[row]
        hit,=r["matches"]
        key,name=db.execute("""
            SELECT candidate_match_id,json_extract(evidence_json,'$.army_name') FROM candidate_matches
            WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """,(r["person_id"],r["source_record_id"],hit["record_ordinal"])).fetchone()
        if name != literal:
            raise ValueError(f"Recheck the literal Army name at 281/{row}.")
        u,=[u for u in bundle["person_updates"] if u["person_id"]==r["person_id"]]
        a,=[a for a in bundle["research_attempts"] if a["person_id"]==r["person_id"]]
        action=f"Box {CASES[row].box}: {action}"
        rejected = decision=="rejected"
        u.update(identity_status="conflicting" if rejected else "ambiguous",identity_evidence=reason,
                 research_status="conflicting_sources" if rejected else "needs_identity_review",
                 archival_review_priority="high",next_action=action)
        a.update(research_notes=reason,rejection_reasons=reason,next_action=action)
        decisions=[(k,decision,reason) if k==key else (k,d,n) for k,d,n in decisions]
    loft=rows[21]["person_id"]
    prior=db.execute("SELECT identity_evidence FROM person_entities WHERE person_id=?",(loft,)).fetchone()[0]
    action=("Box 459: compare the original 1944 draft or service papers against the March 1945 Army entry "
            "and signed OSS orders. Reconcile the research project, Army entry, and first formal appointment.")
    bundle["person_updates"].append(dict(person_id=loft,identity_status="high_confidence",
        identity_evidence=prior+" An exact-name and exact-field Army candidate adds identity corroboration, not a resolved chronology.",
        research_status="occupation_only_found",manual_review_required=True,archival_review_priority="high",next_action=action))
    event,=[a for a in bundle["research_attempts"] if a["person_id"]==loft]
    event.update(next_action=action,rejection_reasons="Different dates may reflect different events; neither the oral-history chronology nor the earlier affiliations are overwritten.")
    return bundle,decisions


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for label in ("database","comparison","name-census"):
        parser.add_argument("--"+label,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    a=parser.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,decisions=build(db,json.loads(a.comparison.read_text()),json.loads(a.name_census.read_text()),a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,status,note,REVIEWER,b["bundle_version"]) for key,status,note in decisions)
