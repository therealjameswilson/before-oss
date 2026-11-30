"""Adjudicate numbered page 245 Army comparisons without name-only attribution."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1064_opening_bundle import ROOT
from scripts.generate_batch1138_page228_army import DATE

P = "b1155-p245-army-"
OUT = ROOT / "research/evidence-page245-army_batch-1155_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1155_page245.csv"
REVIEWER = "Before OSS evidence review: printed page 245 Army comparisons"
PROBABLE, REJECTED, CONFLICTING = "probable", "rejected", "conflicting"
IDENTITY, CONFLICT = "needs_identity_review", "conflicting_sources"
JF_GROUP = "p244-p245-john-f-kelley-kelly-b617"
THOMAS_GROUP = "p245-thomas-kelly-b617"
DIGITAL = {
    "rochester": "https://www.lib.rochester.edu/IN/RBSCP/Databases/Attachments/Reviews/1943/22-2/1943_December.pdf#page=12",
    "ghost": "https://ghostarmy.org/roster/William-B-Kelly/",
    "prince": "https://www.pwcva.gov/assets/2021-07/PWR_4-2002.pdf#page=18",
    "holy-cross": "https://huniindy.org/sites/default/files/uploads/articles/Holy_Cross_Historic_Area_Plan.pdf#page=9",
    "lantern": "https://cbi-theater.com/lantern/lantern081545.html",
}
# Printed name, Army date and category if a hit exists, number of agreeing
# initials and total exact given/surname hits, candidate disposition, note,
# original-file next action, and identifiable external items actually opened.
CASES = {
    2: ("Joseph C Kelley","171142","316",4,129,PROBABLE,
        "Four same-name Army entries agree with C. The birth-year field in the exact-field candidate would make the registrant a child in 1942 if read literally. This is a data-quality conflict, not a birth-year finding.",
        "Compare an original birth year and enlistment form or unit in Box 397. Leave the Army civilian category unassigned.",()),
    7: ("Wilfrid D Kelley",None,None,1,1,None,
        "There is one Army D. entry, but the zero-prefix test on the shorter printed value returned no hit. The Indianapolis historical plan identifies a postwar Wilfrid Kelley commemoration, not this captain's duty or employer.",
        "Read the original officer field and branch in Box 397; check the corresponding officers' register and transfer orders.",("holy-cross",)),
    8: ("William Kelley","020643","992",0,321,PROBABLE,
        "There are 321 Army records with the exact given name and surname, and no indexed middle initial. The printed service field gives a lead, not two independent corroborating identifiers.",
        "Find a second identifier such as original birth year and unit in Box 397 before attaching student status or naming a school.",()),
    13: ("John F Kellogg","281142","992",4,23,PROBABLE,
        "Four Army records agree with F. The exact-field return has an apparent birth-year anomaly. Rochester's December 1943 roster names a Major John F. Kellogg, whereas the OSS index prints Cpl; no bridge establishes the same person.",
        "Compare the original birth and service fields and branch in Box 397. Do not assign the Rochester schooling or the Army student code.",("rochester",)),
    23: ("Jerrold T Kelly","120343","999",0,1,REJECTED,
        "The exact protected field returns a substantially different Army name. The only same given/surname Army record carries a different middle initial. Postwar architectural search leads do not repair the discrepancy.",
        "Check the original signed spelling, protected field and branch in Box 397. Do not transfer the Army result or attribute a postwar namesake's career.",()),
    24: ("John F Kelly","180241","337",105,979,CONFLICTING,
        "The protected field is shared with the separate John F. Kelley filing on printed p. 244. The Army return is recorded under Kelley, not Kelly; 105 separate John Kelly entries agree with F. The sharing is not an identity bridge.",
        "Inspect both original Box 397 files (pp. 244 and 245) for name variants, branch and signed identifiers. Keep separate profiles; attach no occupation.",()),
    27: ("Paul B Kelly","010443","056",2,125,PROBABLE,
        "Two Army records share B. and five lack a middle initial. A photographer category in the field-matched candidate and broader trade searches do not identify the same employer or independently link the person.",
        "Compare the unit, birth year and signed occupational statement in Box 397, then check the resulting location's studio or newspaper directories.",()),
    30: ("Robert J Kelly",None,None,69,432,None,
        "The printed eight-digit field produced no exact Army return. Sixty-nine Army entries agree with J.; the indexed sergeant grade alone cannot distinguish these same-name records.",
        "Find the original field and a branch and date in Box 398 before attaching military or civilian evidence.",()),
    34: ("Thomas Kelly",None,None,0,430,None,
        "This filing prints no middle initial or protected field. The other Thomas Kelly filing on the same page carries a shorter field. The two filings do not establish the same identity, and the nearby Thomas W. entry is distinct.",
        "Review this unnumbered Box 398 entry separately; compare the signed name and any cross-reference with row 36 before deciding about duplication.",()),
    35: ("Thomas W Kelly","050643","480",22,430,PROBABLE,
        "Twenty-two Army entries match W., and twenty-one omit an initial. Neither of the nearby Thomas Kelly rows supplies an independent cross-reference. The coded Army category is not assigned.",
        "Check birth year and service unit in the original Box 398 folder; do not transfer an affiliation to either filing without a middle initial.",()),
    36: ("Thomas Kelly",None,None,0,430,None,
        "A zero-prefix diagnostic for this row's short protected field produced no Army hit. The other Thomas Kelly entry omits the field. This does not support a merge or an employment attribution.",
        "Pull the shorter-field filing and the unnumbered Box 398 filing separately; compare the actual number label, signed name and service unit.",()),
    37: ("Tyrus R Kelly",None,None,0,0,None,
        "No exact Army field or printed-name hit. A Prince William County history lists a wartime E. Tyrus Kelly/Kelley; its initial and variant surname do not reconcile this record.",
        "Verify whether Tyrus is a first or middle name, check R. and compare the official unit or duty station in Box 398.",("prince",)),
    39: ("Vivian C Kelly","200842","503",2,2,PROBABLE,
        "Two Army entries agree with C. The field-matched return has Jr., which the OSS index does not print. No independent wartime document was found to resolve that distinction.",
        "Read the signed suffix, birth year and service unit in Box 398 before assigning the Army category or a workplace.",()),
    41: ("William F Kelly","160743","783",61,663,PROBABLE,
        "Sixty-one Army entries share F.; twenty-four omit an initial. The field match alone does not distinguish a common initialized name and does not justify assigning the civilian code.",
        "Find branch and service dates or birth year in Box 398; check original duty and civilian statements separately.",()),
    42: ("William V Kelly","020343","134",6,663,PROBABLE,
        "The corrected name census identifies six V. entries. A single trailing V is a middle initial here, not automatically a suffix. No independent OSS or military identifier disambiguates the field match.",
        "Confirm the expanded middle name plus unit or date of birth in Box 398. Withhold the clerical category until corroborated.",()),
    43: ("William B Kelly","100543","105",37,663,PROBABLE,
        "Thirty-seven Army entries agree with B. The Ghost Army roster's William B. Kelly has a different reported birth year from the field-matched Army entry. The roster does not independently corroborate the OSS person.",
        "Compare birth year and unit with the original Box 398 file before linking an Army or civilian record; do not attach the Ghost Army affiliation.",("ghost",)),
    45: ("Andrew R Kelso",None,None,1,1,None,
        "One Army name agrees with R., but it is not a hit on the zero-prefix diagnostic for the shorter printed field. The exact meaning of that field remains unknown.",
        "Read the original field and branch and cross-check a service date in Box 398 before using the lone Army namesake.",()),
    46: ("Robert G Kelso","101242","999",1,26,PROBABLE,
        "One Army name agrees with G. and the field agrees, but the reviewed Army entry yields no classifiable occupation. A contemporary China Lantern item about a fourteen-year-old Robert Kelso is not independently linked to this row.",
        "Find the signed civilian statement and corroborate the branch and service chronology in Box 398; code 999 does not mean unemployment.",("lantern",)),
}


def materialize(db, comparison, census):
    expected = (ARMY_BULK_SHA256, ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=expected or (
        census["payload_sha256"],census["army_records_audited"])!=expected or census["source_page"]!=245:
        raise ValueError("Use the pinned page 245 Army comparisons and corrected name census.")
    matches={r["row"]:r for r in comparison["rows"] if r["page"]==245}
    if set(matches)!=set(CASES)-{34}:
        raise ValueError("Unexpected page 245 comparison rows.")
    updates,attempts,decisions=[],[],[]
    for row,(name,date,code,initial,total,decision,note,action,docs) in CASES.items():
        source,person,actual_name,box,rank,prior,duplicate = db.execute("""
            SELECT r.source_record_id,p.person_id,p.display_name,r.box_number,r.rank_raw,p.research_status,p.possible_duplicate_group
            FROM source_records r JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE r.source_page=245 AND r.source_row_number=?
        """,(row,)).fetchone()
        if (actual_name,box,rank or "",prior,duplicate)!=(
            name,397 if row<28 else 398,{7:"Capt",13:"Cpl",30:"Sgt"}.get(row,""),"not_started",
            JF_GROUP if row==24 else THOMAS_GROUP if row in (34,36) else None
        ):
            raise ValueError(f"Printed row, group, or research state changed: {row}.")
        names=census["counts_by_printed_row"][str(row)]
        if (names.get("middle_agrees",0),sum(names.values()))!=(initial,total):
            raise ValueError(f"Army name census changed on row {row}.")
        if row in matches:
            item=matches[row]
            if (item["source_record_id"],item["person_id"],item["shared_identifier"],item["comparison_basis"]) != (
                source,person,row==24,"seven_digit_zero_padded_lead" if row in (7,36,45) else "exact_eight_digit"
            ):
                raise ValueError(f"Army comparison scope changed on row {row}.")
            if not date and item["matches"]:
                raise ValueError(f"A comparison previously without a hit changed on row {row}.")
        if date:
            entry,=matches[row]["matches"]
            alignment="name_conflict" if decision in (REJECTED,CONFLICTING) else "name_agrees"
            if (entry["army_entry_date_code"],entry["civilian_occupation_code"],entry["name_alignment"])!=(date,code,alignment):
                raise ValueError(f"Army evidence changed on row {row}.")
            durable=db.execute("""
                SELECT candidate_match_id,evidence_json FROM candidate_matches WHERE person_id=?
                AND json_extract(evidence_json,'$.source_record_id')=?
                AND json_extract(evidence_json,'$.bulk_record_ordinal')=?
            """,(person,source,entry["record_ordinal"])).fetchone()
            if durable is None or json.loads(durable[1])["name_alignment"]!=alignment:
                raise ValueError(f"Missing or mismatched durable Army candidate on row {row}.")
            decisions.append((durable[0],decision,note))
        identity="conflicting" if decision==CONFLICTING else "probable" if decision==PROBABLE else "ambiguous" if total else "unresolved"
        status=CONFLICT if decision==CONFLICTING else IDENTITY
        updates.append(dict(person_id=person,identity_status=identity,identity_evidence=note,research_status=status,
            manual_review_required=True,archival_review_priority="critical" if row==24 else "high",next_action=action))
        query="Army exact-field comparison and corrected given/surname census" if row not in (7,34,36,45) else (
            "Pinned Army given/surname census, no printed field" if row==34 else "Pinned Army name census and a comparison-only leading-zero diagnostic")
        query+=", exact-name OSS and occupation discovery" if row not in (34,36) else ", comparison of neighboring Thomas Kelly filings"
        pointers=tuple(DIGITAL[x] for x in docs)
        attempts.append(dict(key=P+f"attempt-{row}",person_id=person,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=DATE+"T13:35:45-05:00",completed_at=DATE+"T13:40:15-05:00",
            query_text=f"Printed p. 245/{row}, Box {box}: {name}; {query}.",
            query_variant_type="private_field_name_frequency_and_archival_checks",
            outcome="candidate_rejected" if decision==REJECTED else "source_reviewed",
            sources_reviewed=(3 if row in (2,13,43) else 2)+len(pointers),
            candidate_sources_rejected=int(decision==REJECTED)+int(row in (13,43)),
            research_notes=note+(" Reviewed item pointers: "+"; ".join(pointers) if pointers else ""),
            rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,person_updates=updates,research_attempts=attempts),decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=materialize(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()))
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,reason,REVIEWER,bundle["bundle_version"]) for cid,decision,reason in decisions)
