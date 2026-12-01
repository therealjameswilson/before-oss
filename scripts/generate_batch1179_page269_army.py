"""Review page 269's exact Army cross-references without transferring namesake histories."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import ARMY, RESERVE, Case, MultipleConflict, build_exact_page
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1179-p269-army-"
OUT = ROOT / "research/evidence-page269-army_batch-1179_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1179_page269_army.csv"
REVIEWER = "Before OSS: exact, shared and conflicting Army fields; dated categories checked against the codebook"
CASES = {
    1: Case("John G Lawton",437,"100443","006",alignment="name_conflict",shared_field=True,
            extra="This printed field is shared with Oscar J. Lax. The Army name matches Lax, not Lawton; retain both index dossiers."),
    2: Case("Oscar J Lax",438,"100443","006",shared_field=True,
            extra="The Army name agrees with Lax, but the adjacent John G. Lawton dossier uses the same field. Do not publish the occupational category without an independent check."),
    4: Case("Willard E Lay",438,"271141","003",occupation="Architect",image=170,
            extra="The record predates OSS formation; it does not identify a firm or establish the last civilian job."),
    7: Case("Henry L Layton",438,"070342","525",occupation="Carpenter",image=174,
            extra="Two literal Army names share the printed L.; the quoted category is from the exact nonshared field, not either name search alone."),
    9: Case("Robert E Layton",438,"250942","992",layout=RESERVE),
    11: Case("Albert A Lazar",438,"041242","163",occupation="Real estate salesperson",image=171,
             extra="The entry contains a category, not a real estate firm or independently corroborated license."),
    14: Case("Aaron Lazarus",438,"150942","592",layout=RESERVE,occupation="Manufacturing foreman",image=175,
             extra="The separate British namesake lead in the Gazette does not identify the Army filer or name an earlier U.S. workplace."),
    16: Case("Leo Lazarus",438,"131142","101",layout=RESERVE),
    23: Case("Robert R Leach Jr.",438,"310743","134"),
    26: Case("Darwin E Lear",439,"281142","105",occupation="General office clerk",image=171,
             extra="Later geographic or property clues are not earlier employment; the exact comparison identifies no named office."),
    31: Case("William D Leath",439,"060743","736",occupation="Chauffeur or bus, taxi, truck, or tractor driver (combined category)",image=174,
             extra="Do not specify a vehicle, carrier, company, or exact first OSS date from the combined category."),
    37: Case("Robert W Leavitt",439,"061244","039"),
    42: Case("Frank M Lebar",439,"300143","993",alignment="name_conflict",
             extra="The name difference is substantive, not simply the capitalization of Lebar or LeBar."),
    43: Case("George H Leber",439,"240144","983",occupation="Mechanic or repair worker, not elsewhere classified",image=175,
             extra="Do not attach a postwar same-name author or a particular trade, employer or state from the broad category."),
}
MULTIPLE = {
    44: MultipleConflict("Julius Leblanc",439,(("090741","760",ARMY),("090642","306",ARMY)),
        "Request the signed dossier, first assignment and verified earlier employment. The printed PFC sits in the middle column; "
        "treat it as a layout point to confirm, not a literal middle name or identity corroborator."),
}
AMBIGUOUS = {
    9: (34,6,"Verify the full E., school and dated pre-OSS service before attributing the student category; no school is named."),
    16: (5,0,"Check the signed full name, locality, and earliest duty. A given and family name with no middle information does not reconcile the alternative biographies."),
    23: (82,2,"Check the written suffix and full R., branch and locality; do not assign a shipping employer from the record."),
    37: (22,3,"Look for the full W. and the first appointment. Keep the nearby Richard B. Leavitt and Ruthe M. Leavitt entries separate."),
}
GAZETTE = "https://www.thegazette.co.uk/London/issue/35829/page/5544/data.pdf#page=1"
STOCKBRIDGE = "https://archive.cadl.org/SBS-Nov-4-1943.pdf#page=2"


def build(db, comparison, census, started, completed):
    bundle, decisions = build_exact_page(db, comparison=comparison, census=census, page=269, prefix=P, cases=CASES,
        reviewer=REVIEWER, access_date=DATE, started=started, completed=completed, multiple_conflicts=MULTIPLE)
    rows = {r["row"]:r for r in comparison["rows"] if r["page"] == 269}
    if sum(1 for item in rows.values() if item["shared_identifier"]) != 2 or not all(
        rows[row]["shared_identifier"] for row in (1,2)
    ) or rows[1]["matches"][0]["record_ordinal"] != rows[2]["matches"][0]["record_ordinal"]:
        raise ValueError("Recheck the Lawton/Lax shared field without deduplicating the index.")
    if db.execute("""
        SELECT COUNT(DISTINCT l.person_id) FROM source_records s JOIN person_source_links l USING(source_record_id)
        WHERE s.source_page=269 AND s.source_row_number IN (1,2,36,37,38)
    """).fetchone()[0] != 5:
        raise ValueError("Keep the Lawton, Lax and similarly named Leavitt dossiers separate.")
    docs = [
        source(P+"lazarus-gazette",GAZETTE,"The London Gazette, issue 35829: change-of-name notice",
               None,"The London Gazette","1942-12-18","Printed p. 5544; Aaron Lazarus notice, namesake context only",C),
        source(P+"lazarus-stockbridge",STOCKBRIDGE,"Stockbridge Brief-Sun, November 4, 1943: name-change petition",
               None,"Stockbridge Brief-Sun / Capital Area District Libraries","1943-11-04",
               "Printed p. 2, different fuller name Hans Leo Lazarus, no link to the OSS file",C),
    ]
    bundle["sources"].extend(dict(d,access_date=DATE) for d in docs)
    for r, (total, middle, follow) in AMBIGUOUS.items():
        counts = census["counts_by_printed_row"][str(r)]
        if (sum(counts.values()), counts.get("middle_agrees",0)) != (total,middle):
            raise ValueError(f"Recheck the literal name alternatives at 269/{r}.")
        item = rows[r]
        pid = item["person_id"]
        hit, = item["matches"]
        candidate, = db.execute("""
            SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """,(pid,item["source_record_id"],hit["record_ordinal"])).fetchone()
        tally = (f"{middle} of {total} Army literal names agree on the middle portion." if middle else
                 f"There are {total} literal Army names and the index gives no middle portion to distinguish them.")
        reason = ("The agreeing name and exact protected field are a strong lead. "+tally+
                  " No second corroborating identifier beyond the name and field was found for this case. The work category is withheld.")
        action = f"Box {CASES[r].box}: {follow}"
        u, = [u for u in bundle["person_updates"] if u["person_id"]==pid]
        a, = [a for a in bundle["research_attempts"] if a["person_id"]==pid]
        u.update(identity_status="ambiguous",identity_evidence=reason,research_status="needs_identity_review",
                 archival_review_priority="high",next_action=action)
        a.update(research_notes=reason,rejection_reasons=reason,next_action=action)
        decisions = [(cid,"plausible",reason) if cid==candidate else (cid,status,note) for cid,status,note in decisions]
    for row, url, note in (
        (14,GAZETTE,"A December 1942 British change-of-name notice is not an independent link to the U.S. Army candidate."),
        (16,STOCKBRIDGE,"The newspaper names Hans Leo Lazarus in a 1943 legal notice; it does not supply a link to the indexed Leo Lazarus."),
    ):
        a, = [a for a in bundle["research_attempts"] if a["key"].endswith(f"-attempt-{row}")]
        a["query_text"] += " Alternate spellings and dated namesake notices also searched."
        a["research_notes"] += f" {note} Reviewed: {url}."
        a["rejection_reasons"] += " "+note
        a["sources_reviewed"] += 1
    return bundle, decisions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle, decisions = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                                  args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as fh:
        writer = csv.writer(fh,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,bundle["bundle_version"])
                         for cid,decision,note in decisions)
