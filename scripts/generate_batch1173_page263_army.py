"""Review exact Army returns for p. 263 without transferring shared-field history."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, RESERVE, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT
from scripts.generate_batch1138_page228_army import DATE

P = "b1173-p263-army-"
OUT = ROOT / "research/evidence-page263-army_batch-1173_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1173_page263_army.csv"
REVIEWER = "Before OSS: page 263 Army review with explicit shared-field safeguards"
CASES = {
    1: Case("Paul E Laflamme",427,"051242","735",occupation="Route worker",image=174),
    2: Case("Joseph M. N. Lafleur",427,"160141","226",alignment="name_conflict"),
    5: Case("Arthur Laforge",427,"301042","020",layout=RESERVE,alignment="name_conflict"),
    9: Case("Vincent Lagatta",427,"290142","056",alignment="name_conflict",spacing_only=True),
    11: Case("Harry M Lageman",427,"140942","772",occupation="Stationary engineer",image=175),
    17: Case("Michael P Lahovary",427,"061142","993",
             extra="The source does not establish a securely interpretable civilian occupation label."),
    19: Case("Louis H Lahrman",428,"040242","781",occupation="Motor vehicle mechanic or repair worker",image=175),
    22: Case("Walter M Laign",428,"101042","586",occupation="Photographic process work",image=175),
    28: Case("Jay W Laird",428,"010441","002",occupation="Actor",image=179),
    30: Case("Leon Laitman",428,"070342","157",occupation="Insurance salesperson",image=171),
    31: Case("Lucien E Lajeunesse",428,"230940","677",occupation="Metal filing, grinding, buffing or polishing work",image=174),
    32: Case("Bernard J Lake",428,"270542","448",occupation="Pressman or plate printer",image=173),
    35: Case("Andrew E Lakovic",428,"090742","892",occupation="Ferrous or nonferrous metal production work, not elsewhere classified",image=174),
    37: Case("Nickolas S Lallas",428,"021142","992",layout=RESERVE,shared_field=True),
    38: Case("Dominic P Lalli",428,"190541","999",shared_field=True),
    41: Case("Howard F Lalonoe",428,"021142","992",layout=RESERVE,alignment="name_conflict",shared_field=True),
    42: Case("Alfred J Lalotte",428,"190541","999",alignment="name_conflict",shared_field=True),
    44: Case("Carmelo M Lamancusa",428,"050642","003",occupation="Architect",image=170),
    46: Case("Joffre A Lamarre",428,"140643","578",occupation="Millwright",image=175),
}

PAIRS = {
    37: ("p263-lallas-lalonoe-b619", "Howard F. Lalonoe"),
    38: ("p263-lalli-lalotte-b619", "Alfred J. Lalotte"),
    41: ("p263-lallas-lalonoe-b619", "Nickolas S. Lallas"),
    42: ("p263-lalli-lalotte-b619", "Dominic P. Lalli"),
}


def build(db, comparison, census, started, completed):
    b,d=build_exact_page(db,comparison=comparison,census=census,page=263,prefix=P,cases=CASES,
                         reviewer=REVIEWER,access_date=DATE,started=started,completed=completed)
    by_row = {row["row"]:row for row in comparison["rows"] if row["page"]==263}
    for r,(group,alternate) in PAIRS.items():
        row = by_row[r]
        person, name, actual_group, status = db.execute("""
            SELECT p.person_id,p.display_name,p.possible_duplicate_group,p.identity_status
            FROM source_records s JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE s.source_page=263 AND s.source_row_number=?
        """,(r,)).fetchone()
        if (person,name,actual_group,status)!=(row["person_id"],CASES[r].name,group,"conflicting"):
            raise ValueError(f"Recheck the original collision at 263/{r}.")
        hit,=row["matches"]
        same_name = CASES[r].alignment=="name_agrees"
        if hit["name_conflict_class"]!=("not_a_name_conflict" if same_name else "substantive_name_difference"):
            raise ValueError(f"Recheck literal name in the shared-field return at 263/{r}.")
        reason = (f"The shared index field has another printed filing, {alternate}. " +
                  ("The matching Army name is plausible for this filing, but the shared field prohibits assigning the role from that comparison alone."
                   if same_name else "The returned Army name disagrees substantively with this filing; it is not accepted here."))
        action=f"Box {CASES[r].box}: compare both signed dossiers; retain both printed entries and do not transfer earlier work or Army dates."
        update,=[u for u in b["person_updates"] if u["person_id"]==person]
        update.update(identity_status="conflicting",identity_evidence=reason,research_status="conflicting_sources",
                      next_action=action,archival_review_priority="high")
        attempt,=[a for a in b["research_attempts"] if a["person_id"]==person]
        attempt.update(research_notes=reason,rejection_reasons=reason,next_action=action)
        cid,=db.execute("""
            SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """,(person,hit["record_ordinal"])).fetchone()
        d=[(c,"plausible" if same_name else "rejected",reason) if c==cid else (c,decision,note)
           for c,decision,note in d]
    return b,d


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                               args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as fh:
        writer=csv.writer(fh,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,bundle["bundle_version"])
                         for cid,decision,note in decisions)
