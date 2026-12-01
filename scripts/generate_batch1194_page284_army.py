"""Review exact-field Army comparisons while preserving two earlier documentary outcomes."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, RESERVE, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT

P="b1194-p284-army-"
OUT=ROOT/"research/evidence-page284-army_batch-1194_2026-12-01.json"
CSV=ROOT/"research/army_review_decisions_2026-12-01_batch1194_page284_army.csv"
REVIEWER="Before OSS: page 284 original names, dated Army cards, and occupational table"
CASES={
    2: Case("James B Lovengood",464,"100842","992",layout=RESERVE,alignment="name_conflict"),
    3: Case("Nick Lovinsky",464,"070841","736",occupation="Chauffeur or bus, taxi, truck, or tractor driver",image=174,
            extra="The literal given and family names are unique in the census. The card predates OSS and does not identify a vehicle or employer."),
    4: Case("Walter Lovrich",464,"210143","103",occupation="Checker (category)",image=171,
            extra="The literal given and family names are unique in the census. The code does not identify the material checked or the employer."),
    6: Case("Dean M Lowdermilk",464,"060543","619",occupation="Textile manufacturing work, not elsewhere classified",image=173,
            extra="The one literal initialized name agrees. The group does not identify a textile mill, particular cloth or trade."),
    9: Case("Edgar A Lowe",464,"210541","753"),
    13: Case("Pardee Lowe",464,"240742","133",preserve_status="verified_employer_found",prior_attempts=1,
             extra="The unique literal name and date agree with the already reviewed Army and Hoover chronology. The card does not replace the employer evidence or establish the first OSS assignment."),
    14: Case("Robert I Lowe",464,"010842","127"),
    15: Case("Dyno Lowenstein",464,"051142","028",preserve_status="occupation_only_found",prior_attempts=1,
             extra="The unique literal name matches and the November 1942 date is separate from the May 1943 OSS application. The Army coding does not replace documentary evidence of earlier work and school."),
    19: Case("Milton J Lowenstein",464,"300843","097",alignment="surname_given_only"),
    24: Case("Thomas C Lowndes",465,"160343","989",
             extra="Two literal given and family names appear and just one agrees on C. The 9-89 miscellaneous category does not establish an occupation or employer; it does not mean unemployment."),
    25: Case("John A Lowry",465,"280742","138"),
    28: Case("Hong S Loy",465,"270743","137",occupation="Stenography or typing (combined category)",image=171,
             extra="The literal initialized name is unique in the census. The group specifies neither a job title nor an employer and is not assigned to Ying S. Loy."),
    29: Case("Ying S Loy",465,"101242","105",layout=RESERVE,occupation="General-office clerk",image=171,
             extra="The literal initialized name is unique. The card records a Reserve entry, not the date of active duty or OSS. Do not combine with Hong S. Loy."),
    30: Case("Harry Lubansky",465,"240843","992",occupation="Student category",image=304,
             extra="The literal name is unique in the census. The category names no school or dates of enrollment."),
    31: Case("Arthur Lubbers",465,"240343","316",alignment="name_conflict"),
    34: Case("George E Luboritch",465,"040441","072",alignment="name_conflict"),
    35: Case("Martin H Lubowsky",465,"010243","992",occupation="Student category",image=304,
             extra="The initialized literal name is unique in the census. No school, degree or period of study is identified."),
    41: Case("Robert L Lucas",465,"140543","999"),
    44: Case("Bennie P Lucchino",466,"171040","999",alignment="name_conflict"),
}
HOLDS={
    2: ("LOVINGOOD JAMES B",(0,0),"The Army card and OSS original differ on the internal vowel in Lovingood/Lovengood. The identical protected field and B. are a useful lead, but no independent signed identity establishes the spelling relationship or allows transfer of the student category."),
    9: ("LOWE EDGAR A",(11,1),"Eleven literal names occur; the exact protected field and one A. are useful, but an independent service or locality source is needed before attributing the combined utility-work category."),
    14: ("LOWE ROBERT I",(145,1),"The Army literal-name group has 145 entries, only one with I. The exact field is a strong lead; no corroborating local record or assignment establishes that the civilian code belongs to this original."),
    25: ("LOWRY JOHN A",(60,4),"Four of 60 literal Army names agree on A. The exact comparison alone does not identify a first locality or independently dated prior job for the original."),
    34: ("LUBOVITCH GEORGE E",(0,0),"The Army card reads Lubovitch and the facsimile reads Luboritch. The exact field and E. are encouraging, but no independent source corroborates the internal letter or links the earlier occupation. Preserve the two spellings."),
    41: ("LUCAS ROBERT L",(147,20),"Twenty of 147 literal Army names agree on L. A matching field is not independent evidence of the candidate's locality or early duty; the 999 designation does not establish a civilian role anyway."),
}
REJECTIONS={
    31: ("HALL CLIFFORD","The Army card names Clifford Hall rather than Arthur Lubbers. The exact field must not transfer the earlier occupation or service information across those names."),
    44: ("KLEINENDORST HENRY R","The protected field retrieves Henry R. Kleinendorst, not Bennie P. Lucchino. A separate literal Army name occurs, but it cannot be accepted on name alone and this card is rejected."),
}


def build(db,comparison,census,started,completed):
    b,decisions=build_exact_page(db,comparison=comparison,census=census,page=284,prefix=P,
        cases=CASES,reviewer=REVIEWER,access_date="2026-12-01",started=started,completed=completed)
    rows={r["row"]:r for r in comparison["rows"] if r["page"]==284}
    for row in (*HOLDS,*REJECTIONS):
        if row in HOLDS:
            name,counts,reason=HOLDS[row]
            r=census["counts_by_printed_row"][str(row)]
            if (sum(r.values()),r.get("middle_agrees",0))!=counts:
                raise ValueError(f"Recheck same-name counts at p. 284/{row}.")
            decision,identity,status="plausible","ambiguous","needs_identity_review"
        else:
            name,reason=REJECTIONS[row]
            decision,identity,status="rejected","conflicting","conflicting_sources"
        item=rows[row]
        hit,=item["matches"]
        key,actual=db.execute("""
            SELECT candidate_match_id,json_extract(evidence_json,'$.army_name') FROM candidate_matches
            WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=? AND
            json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """,(item["person_id"],item["source_record_id"],hit["record_ordinal"])).fetchone()
        if actual!=name:
            raise ValueError(f"Recheck the pinned name at p. 284/{row}.")
        u,=[u for u in b["person_updates"] if u["person_id"]==item["person_id"]]
        a,=[a for a in b["research_attempts"] if a["person_id"]==item["person_id"]]
        follow=(f"Box {CASES[row].box}: compare the exact signed name, complete field and earliest duty. "
                "Find an independent dated service or work source before accepting a candidate.")
        u.update(identity_status=identity,identity_evidence=reason,research_status=status,
                 archival_review_priority="high",next_action=follow)
        a.update(research_notes=reason,rejection_reasons=reason,next_action=follow)
        decisions=[(k,decision,reason) if k==key else (k,d,n) for k,d,n in decisions]
    return b,decisions


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        p.add_argument("--"+flag,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,decisions=build(db,json.loads(a.comparison.read_text()),json.loads(a.name_census.read_text()),a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        w.writerows(("candidate_match",key,status,note,REVIEWER,b["bundle_version"]) for key,status,note in decisions)
