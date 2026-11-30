"""Adjudicate the pinned page 253 Army comparisons without publishing full identifiers."""
import argparse
from contextlib import closing
import csv
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256, historical_entry_date
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT
from scripts.generate_batch1138_page228_army import DATE

P = "b1163-p253-army-"
OUT = ROOT / "research/evidence-page253-army_batch-1163_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1163_page253_army.csv"
REVIEWER = "Before OSS evidence review: dated Army comparison for page 253"
ARMY, RESERVE = "enlistment", "enlisted_reserve_corps"
# Expected index name, literal date and civilian code, codebook image,
# Army format, initialized and overall name-census counts.
CASES = {
    4: ("Robert C Kling","150443","878","Machine-shop or related work, not elsewhere classified",174,ARMY,1,11),
    5: ("William B Klingensmith","091145","345",None,0,ARMY,1,7),
    6: ("Joseph E Klinger","310743","137","Stenographer or typist",171,ARMY,1,7),
    7: ("Walter Klinger","091043","006","Author, editor or reporter",170,ARMY,0,4),
    13: ("Frank S Kloss","150241","635","Upholsterer",173,ARMY,1,3),
    14: ("Boris H Klosson","030443","992","Student",304,ARMY,1,1),
    18: ("Walter Klubowicz","020839","456",None,0,ARMY,0,0),
    20: ("Ray N Kluesner","190743","736","Chauffeur or bus, taxi, truck, or tractor driver",174,ARMY,1,1),
    21: ("Chester F Kmack","290841","581","Motor-vehicle mechanic or repair worker",175,ARMY,1,2),
    29: ("Kenneth K Knarr","070743","819","Textile manufacturing work, not elsewhere classified",173,ARMY,1,1),
    32: ("William W Kneble","170743","513","Manufacture of miscellaneous products",174,ARMY,1,1),
    33: ("Robert E Knece","130343","736","Chauffeur or bus, taxi, truck, or tractor driver",174,ARMY,1,1),
    36: ("Chester Knell","130241","878","Machine-shop or related work, not elsewhere classified",174,ARMY,0,1),
    38: ("James T Knick","301242","932","Construction work, not elsewhere classified",174,ARMY,1,3),
    39: ("Alfred J Knieling","300942","992","Student",304,RESERVE,1,1),
    42: ("Harold W Knight","250945","480",None,0,ARMY,4,54),
    44: ("Jack R Knight","060542","175","Salesperson",171,ARMY,5,39),
}


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pinned=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pinned or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    ) != (*pinned,253):
        raise ValueError("Use the pinned page 253 comparisons.")
    items={item["row"]:item for item in comparison["rows"] if item["page"]==253}
    counts_by_row=census["counts_by_printed_row"]
    if {r for r,item in items.items() if item["matches"]}!=CASES.keys() or set(counts_by_row)!={str(r) for r in range(1,47)}:
        raise ValueError("The page census or hit set has changed.")
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=253",
             archival_identifier="RG 226, Entry A1-224, Boxes 411–412",locator="Printed p. 253; field withheld"),
        dict(army,key=P+"army",locator="Pinned Army name and field comparisons; civilian background and entry dates"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; distinguish an enlistment from a reserve entry"),
        dict(codes,key=P+"codes",locator="PDF images 170–171, 173–175 and 304; historical categories"),
    ]
    affiliations,claims,updates,attempts,decisions=[],[],[],[],[]
    for r,(expected,raw,code,role,code_page,layout,agree,total) in CASES.items():
        src,pid,name,box,status,prior=db.execute("""
            SELECT s.source_record_id,p.person_id,p.display_name,s.box_number,p.research_status,p.research_attempt_number
            FROM source_records s JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE s.source_page=253 AND s.source_row_number=?
        """,(r,)).fetchone()
        hit,=items[r]["matches"]
        counts=counts_by_row[str(r)]
        padded=r==18
        if (src,pid,name,box,status,prior,counts.get("middle_agrees",0),sum(counts.values())) != (
            items[r]["source_record_id"],items[r]["person_id"],expected,411 if r<=20 else 412,"not_started",0,agree,total
        ) or (items[r]["comparison_basis"],items[r]["shared_identifier"],hit["name_alignment"],
              hit["army_entry_date_code"],hit["civilian_occupation_code"],hit["private_card_context"]["layout"]) != (
            "seven_digit_zero_padded_lead" if padded else "exact_eight_digit",False,
            "name_conflict" if padded else "name_agrees",raw,code,layout
        ):
            raise ValueError(f"Recheck the name, date, category and layout at row {r}.")
        candidate=db.execute("""
            SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """,(pid,src,hit["record_ordinal"])).fetchone()
        if (candidate is None)!=padded:
            raise ValueError(f"Unexpected durable candidate state at {r}.")
        day=historical_entry_date(raw)
        source_keys=("index","army","tech")
        if padded:
            certainty,final_status="ambiguous","needs_identity_review"
            identity=("The zero-padding diagnostic points to a different name; it does not identify the Army card or any "
                      "occupation of this indexed person.")
            timing="No date or role transfers from the mismatched card."
            action="Verify the original printed field and compare the signed name to separately located Army or agency records."
        else:
            certainty="high_confidence"
            identity="The literal name and exact nonshared protected field match the dated Army entry."
            decisions.append((candidate[0],"accepted",identity))
            if role is None:
                if day<"1945-09-02":
                    raise ValueError("Unexpected exclusion of a wartime card.")
                final_status="requires_archival_review"
                timing=(f"The exact-name card was filed on {day}, after the Japanese surrender. "
                        "It does not substantiate a pre-OSS civilian status or an earlier employer.")
                action="Find the earlier service or signed work record rather than projecting backward from this late entry."
            else:
                final_status="occupation_only_found"
                bounded=day<"1942-06-13"
                card="Army Reserve entry" if layout==RESERVE else "Army entry"
                source_keys+=("codes",)
                confidence,pub=("high","published") if bounded else ("medium","publish_qualified")
                timing=f"The category was recorded at {card} on {day}. "
                timing+=("It predates OSS formation. " if bounded else
                         "The date falls after the formation of OSS; the card alone does not fix this person's first OSS day. ")
                timing+=("The category does not name a school or prove current enrollment." if code=="992" else
                         "The category does not identify a firm, employment dates, or the civilian-to-service sequence.")
                action="Check the signed original occupation history and dated first wartime assignment; identify any named workplace."
                if code=="992":
                    action="Check whether a transcript, degree, or signed application identifies the school and attendance dates."
                k=P+f"{r}-occupation"
                label=f"The {card} dated {day} records the civilian category: {role.lower()}."
                affiliations.append(dict(key=k,person_id=pid,role_title=role,occupation=role,
                    relationship_type="student" if code=="992" else "unknown",
                    date_precision=f"Recorded {day}; duration and exact work dates unknown",
                    pre_oss_temporal_basis="documented_prewar" if bounded else "temporal_relation_uncertain",
                    identity_confidence=certainty,claim_confidence=confidence,source_quality=A,publication_status=pub,research_notes=timing))
                claims.append(dict(key=k+"-claim",person_id=pid,affiliation_key=k,claim_type="occupation",
                    claim_text=label,evidence_paraphrase=label,identity_match_assessment=identity,match_notes=identity,
                    temporal_assessment=timing,claim_confidence=confidence,source_quality=A,publication_status=pub,
                    sources=[dict(source_key=P+"index",support_type="context_only",locator_override=f"PDF page 253, row {r}, Box {box}"),
                             dict(source_key=P+"army",locator_override=f"Dated {card}, {day}"),dict(source_key=P+"tech",support_type="context_only"),
                             dict(source_key=P+"codes",locator_override=f"PDF image {code_page}, category {code[0]}-{code[1:]}")]))
        action=f"Box {box}: {action}"
        updates.append(dict(person_id=pid,identity_status=certainty,identity_evidence=identity,
            research_status=final_status,manual_review_required=True,
            archival_review_priority="high" if padded else "medium",next_action=action))
        attempts.append(dict(key=P+f"attempt-{r}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=started,completed_at=completed,
            query_text=f"Printed p. 253/{r}, Box {box}: {name}; pinned Army field and name census, card format, date, and historical category.",
            query_variant_type="army_record_and_temporal_review",outcome="source_reviewed",sources_reviewed=len(source_keys),
            research_notes=identity+" "+timing,rejection_reasons="The card does not substantiate a named previous employer.",
            next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(d,access_date=DATE) for d in docs],
                affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts), decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("database","comparison","name-census"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,bundle["bundle_version"]) for cid,decision,note in decisions)
