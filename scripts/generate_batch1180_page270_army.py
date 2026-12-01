"""Adjudicate page 270 exact Army candidates, preserving different-middle records."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import RESERVE, Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT
from scripts.generate_batch1138_page228_army import DATE

P = "b1180-p270-army-"
OUT = ROOT / "research/evidence-page270-army_batch-1180_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1180_page270_army.csv"
REVIEWER = "Before OSS: page 270 exact-field review, literal names, record layout and occupational codebook"
CASES = {
    3: Case("Leon A Lebuffe",440,"030343","992",alignment="name_conflict",spacing_only=True,
            extra="The printed spelling remains unchanged. The folded surname alone cannot assign a school or confirm an occupation."),
    7: Case("Benjamin Lechner",440,"100642","149",
            occupation="Clerical or related work, not elsewhere classified",image=171,
            extra="The literal given and family name is distinctive in the Army census and the exact nonshared field agrees."),
    8: Case("Conrad W Lechner",440,"061042","136",layout=RESERVE,
            occupation="Statistical clerk or compiler (combined category)",image=171,
            extra="The dated Army Reserve classification gives no employing office and does not identify an earlier military role."),
    16: Case("Arthur J Ledoux",440,"260343","649"),
    21: Case("Bryan D Lee",440,"250842","699",
             occupation="Electrical machinery and accessory manufacturing work, not elsewhere classified",image=174,
             extra="This exact initialized name occurs once in the pinned name census. No factory or special trade follows from the historical code."),
    22: Case("Cecil R Lee",440,"290244","316"),
    23: Case("Chang H Lee",440,"140245","068",
             occupation="Semiprofessional work, not elsewhere classified",image=171,
             extra="The broad classification does not identify an institution, language work, nationality, or a specific profession."),
    24: Case("Charles Lee",440,"120145","557"),
    29: Case("Frank C Lee",441,"150245","068",alignment="surname_given_only",
             extra="There is a separate Frank M. index entry. Neither its field nor its job history can supply the missing middle in this comparison."),
    30: Case("Frank M Lee",441,"010643","999",
             extra="The unresolved code does not establish occupation or unemployment."),
    35: Case("Harry Lee",441,"100543","316"),
    37: Case("Jack D Lee",441,"040243","992",layout=RESERVE,alignment="middle_disagreement",
             extra="The initial D is visible in the original PDF. A different Army initial is not corroboration of enrollment, service, or an employer."),
    38: Case("James C Lee",441,"201245","499",
             extra="The December 1945 return also cannot establish a pre-OSS occupation from its date alone."),
    39: Case("John M Lee",441,"121242","992",layout=RESERVE),
    41: Case("Kwang L Lee",441,"150144","068",
             occupation="Semiprofessional work, not elsewhere classified",image=171,
             extra="The limited classification must not be upgraded to a specific interpreter occupation or employer."),
    42: Case("Kyung S Lee",441,"140245","008",occupation="Clergy (civilian occupational category)",image=170,
             extra="A coded clergy classification does not identify a congregation, denomination, start date, or military chaplain appointment."),
}
HELD = {
    16:(7,5,"Obtain written full J. and corroborate branch or locality before selecting an Army candidate; seek the signed work history."),
    22:(27,4,"Recover the full R., locality and dated assignment; the category does not identify the person or a farm."),
    24:(342,0,"Find the original complete name, locality and first duty in the signed dossier before selecting a namesake."),
    30:(144,7,"Confirm full M. and a second independent service or locality marker. Compare the separate Frank C. filing without merging."),
    35:(114,0,"Find full name and wartime grade and compare locality; a bare-name field and Army category cannot identify a prior employer."),
    38:(714,30,"Use signed full C., locality or unit history and wartime dates; a later Army date is not the date of earlier work."),
    39:(613,26,"Use the full M., a contemporary school record and dated first duty; do not assign school attendance from this candidate alone."),
}


def build(db,comparison,census,started,completed):
    b,decisions = build_exact_page(db,comparison=comparison,census=census,page=270,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed)
    rows = {r["row"]:r for r in comparison["rows"] if r["page"]==270}
    if db.execute("""
        SELECT COUNT(DISTINCT l.person_id) FROM source_records s JOIN person_source_links l USING(source_record_id)
        WHERE s.source_page=270 AND s.source_row_number IN (29,30)
    """).fetchone()[0] != 2:
        raise ValueError("Keep the two Frank Lee dossiers separate.")
    for row,(total,middle,follow) in HELD.items():
        counts = census["counts_by_printed_row"][str(row)]
        if (sum(counts.values()),counts.get("middle_agrees",0)) != (total,middle):
            raise ValueError(f"Recheck the name census at 270/{row}.")
        item = rows[row]
        pid = item["person_id"]
        hit, = item["matches"]
        candidate, = db.execute("""
            SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """,(pid,item["source_record_id"],hit["record_ordinal"])).fetchone()
        tally = (f"{middle} of {total} literal Army given-and-family names agree on the middle portion." if middle else
                 f"The index has no middle portion to select among {total} literal Army names.")
        reason = ("The exact field and recorded name are a lead. "+tally+
                  " The reviewed records do not supply a second independent identifying marker beyond the name and field for this case.")
        if CASES[row].extra:
            reason += " "+CASES[row].extra
        action = f"Box {CASES[row].box}: {follow}"
        person, = [u for u in b["person_updates"] if u["person_id"]==pid]
        attempt, = [a for a in b["research_attempts"] if a["person_id"]==pid]
        person.update(identity_status="ambiguous",identity_evidence=reason,research_status="needs_identity_review",
                      archival_review_priority="high",next_action=action)
        attempt.update(research_notes=reason,rejection_reasons=reason,next_action=action)
        decisions = [(cid,"plausible",reason) if cid==candidate else (cid,state,note) for cid,state,note in decisions]
    return b,decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                          args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as fh:
        writer=csv.writer(fh,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,b["bundle_version"])
                         for cid,decision,note in decisions)
