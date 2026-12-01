"""Adjudicate all exact-field Army candidates on page 286 using dated evidence."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, RESERVE, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT

P="b1196-p286-army-"
OUT=ROOT/"research/evidence-page286-army_batch-1196_2026-12-01.json"
CSV=ROOT/"research/army_review_decisions_2026-12-01_batch1196_page286_army.csv"
REVIEWER="Before OSS: page 286 original spellings, Army comparisons, chronology, and dated occupational codes"
CASES={
    2: Case("Carmine G Lupero",467,"010442","736",occupation="Chauffeur or bus, taxi, truck, or tractor driver",image=174,
            extra="The initialized literal name is unique. This early combined category identifies neither the particular vehicle nor an employer."),
    4: Case("George S Lupo",467,"150941","118",occupation="General-industry clerk",image=171,
            extra="One of five literal names supplies S.; the exact field matches that card. The earlier clerical category names no company or sector."),
    7: Case("Edward D Lusey",467,"130343","061",occupation="Radio operator category",image=171,
            extra="The initialized literal name is unique. The card gives no transmitter, station, employer or exact first OSS duty."),
    10: Case("Edward B Lussier",467,"060143","736",occupation="Chauffeur or bus, taxi, truck, or tractor driver",image=174,
             extra="One of six literal names supplies B. and agrees on the exact field. No workplace or transfer is shared with the other Lussier filings."),
    13: Case("Emil A Lustica",468,"261042","480",alignment="middle_disagreement"),
    14: Case("Joseph J Lutchkus",468,"120246","480",
             extra="The literal initialized name is unique, but the Army card was made after OSS dissolved and cannot provide pre-OSS employment chronology."),
    16: Case("Warren N Luther",468,"141142","221",occupation="Bartender category",image=172,
             extra="Only one of two literal names supplies N.; the exact field and initial match. The category names no bar, location, or employer."),
    20: Case("Edward F Lutkiewicz",468,"171142","494",layout=RESERVE,
             occupation="Metal fabrication work, not elsewhere classified",image=174,
             extra="The initialized literal name is unique. Reserve entry is not a first active posting, and the group does not name a plant or individual job."),
    21: Case("Larue R Lutkins",468,"220844","095",alignment="name_conflict",spacing_only=True,
             preserve_status="occupation_only_found",prior_attempts=1,
             extra="The participant interview and two 1942 publications distinguish Foreign Service from Fort Belvoir training and confirm the independently documented spelling variant."),
    22: Case("Thayer E Lutz",468,"160541","044",occupation="Commercial artist category",image=171,
             extra="The initialized literal name is unique. No medium, employer or specific art contract is named."),
    23: Case("Eric W Lydon",468,"041242","636",occupation="Furniture manufacturing, not elsewhere classified",image=173,
             extra="The initialized literal name is unique. This historical category is not evidence of the employer or a narrower craft."),
    25: Case("Richard H Lyford",468,"051241","044",occupation="Commercial artist category",image=171,
             extra="The initialized literal name is unique. The recorded civilian category does not itself identify a film studio or employer."),
    26: Case("Angelo N Lygizos",468,"270443","226",preserve_status="documented_prewar_employer_found",prior_attempts=1,
             extra="The initialized name and Army entry corroborate the separately documented civilian restaurant and maritime chronology. Do not infer a specific job at either restaurant from this card."),
    27: Case("James T Lykins",468,"040243","760"),
    30: Case("Richard Lyman",468,"151242","992",layout=RESERVE,alignment="name_conflict"),
    33: Case("Arthur E Lynch",468,"100146","339"),
    37: Case("James P Lynch",468,"250343","789"),
    38: Case("James T Lynch",468,"180144","992"),
    40: Case("John F Lynch",468,"240241","105"),
    45: Case("William E Lynch",469,"150642","068"),
    46: Case("William J Lynch",469,"150642","798"),
}
COUNTS={2:(1,1),4:(5,1),7:(1,1),10:(6,1),13:(1,0),14:(1,1),16:(2,1),20:(1,1),21:(0,0),
        22:(1,1),23:(1,1),25:(1,1),26:(1,1),27:(13,2),30:(13,0),33:(46,6),37:(369,19),
        38:(369,16),40:(489,52),45:(286,16),46:(286,61)}
HOLDS={
    27:("LYKINS JAMES T","Two of thirteen literal Army names have T. The exact field is a useful lead, but no independent dated locality or signed posting identifies the ungraded filing. Do not assign the filling-station or parking-lot category."),
    33:("LYNCH ARTHUR E","Six of forty-six literal Army names have E. The candidate record is dated January 1946, after OSS dissolved. It cannot support a pre-OSS role and no distinct wartime identity has been independently linked."),
    37:("LYNCH JAMES P","Nineteen of 369 literal Army names have P. The exact field does not independently establish this earlier occupation or distinguish the candidate from same-initialed veterans. Keep the James T. filing separate."),
    38:("LYNCH JAMES T","Sixteen of 369 literal Army names have T. The exact field is a lead, not a second non-name identifier from an independent document. Do not transfer the student category or use the adjacent James P. filing."),
    40:("LYNCH JOHN F","Fifty-two of 489 literal Army names have F. The field is useful but no independent employer, locality, or posting corroborates the general-office group for this filing. John T. is separate."),
    45:("LYNCH WILLIAM E","Sixteen of 286 literal Army names have E. The William J. candidate has a different field but the same June 1942 entry date. Neither date nor initialized name alone identifies an earlier role or links the filings."),
    46:("LYNCH WILLIAM J","Sixty-one of 286 literal Army names have J. Keep this candidate separate from William E. despite a matching 1942 entry date. The exact field is not enough to transfer the printing-apprenticeship category without independent context."),
}
REJECTS={
    13:("LUSTICA EMIL M","Emil M. appears in the Army card whereas the separate facsimile gives Emil A. Do not correct the name or transfer the sheet-metal trade across the conflicting initial."),
    30:("LYMAN ROBERT","The exact field retrieves Robert Lyman, not Richard Lyman. Do not transfer student status or a date, and do not merge this filing with the separate Richard S. Lyman line."),
}


def build(db,comparison,census,started,completed):
    # The full census includes initial-only A. R. Lusey; the exact-name
    # review helper deliberately excludes this row from literal-name scope.
    if db.execute("SELECT last_name,first_name,middle_name_or_initial FROM source_records WHERE source_page=286 AND source_row_number=6").fetchall()!=[("Lusey","A","R")] or census["counts_by_printed_row"]["6"]:
        raise ValueError("Recheck the self-contained initial-only filing on 286/6.")
    literal_census=dict(census,counts_by_printed_row={k:v for k,v in census["counts_by_printed_row"].items() if k!="6"})
    bundle,decisions=build_exact_page(db,comparison=comparison,census=literal_census,page=286,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date="2026-12-01",started=started,completed=completed)
    rows={r["row"]:r for r in comparison["rows"] if r["page"]==286}
    for row,expected in COUNTS.items():
        c=census["counts_by_printed_row"][str(row)]
        if (sum(c.values()),c.get("middle_agrees",0))!=expected:
            raise ValueError(f"Recheck the literal name census at 286/{row}.")
    review={r:(name,"plausible","ambiguous","needs_identity_review",note) for r,(name,note) in HOLDS.items()}
    review.update({r:(name,"rejected","conflicting","conflicting_sources",note) for r,(name,note) in REJECTS.items()})
    review[21]=("LUTKINS LA RUE R","accepted",None,None,
                "This spacing-only difference is supported by the exact nonshared field, concordant 1944 induction and full name, and the independently documented oral history and Foreign Service records. Retain the explicit Fort Belvoir-to-OSS transfer and documented civilian chronology. No new occupation comes from the card.")
    for row,(name,decision,identity,status,note) in review.items():
        item=rows[row]
        hit,=item["matches"]
        key,actual=db.execute("""SELECT candidate_match_id,json_extract(evidence_json,'$.army_name') FROM candidate_matches
            WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=? AND
            json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'""",
            (item["person_id"],item["source_record_id"],hit["record_ordinal"])).fetchone()
        if actual!=name or any(a["person_id"]==item["person_id"] for a in bundle["affiliations"]):
            raise ValueError(f"Recheck name or unsupported occupation at 286/{row}.")
        attempt,=[a for a in bundle["research_attempts"] if a["person_id"]==item["person_id"]]
        updates=[u for u in bundle["person_updates"] if u["person_id"]==item["person_id"]]
        if status:
            update,=updates
            follow=f"Box {CASES[row].box}: verify the signed name, dated initial posting and independent prior work without carrying over the candidate's history."
            update.update(identity_status=identity,identity_evidence=note,research_status=status,
                          archival_review_priority="high",next_action=follow)
            attempt.update(research_notes=note,rejection_reasons=note,next_action=follow)
        else:
            if updates:
                raise ValueError("Lutkins's verified documentary chronology must not be replaced.")
            follow="Box 468: compare the exact transfer order and training unit while retaining the separately documented chronology."
            attempt.update(research_notes=note,rejection_reasons="No distinct workplace or pre-OSS role is established from the category.",next_action=follow)
        decisions=[(k,decision,note) if k==key else (k,d,n) for k,d,n in decisions]
    return bundle,decisions


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        p.add_argument("--"+flag,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(a.comparison.read_text()),json.loads(a.name_census.read_text()),a.started,a.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,decision,note,REVIEWER,bundle["bundle_version"]) for key,decision,note in decisions)
