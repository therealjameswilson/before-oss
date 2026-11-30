"""Review page 255 against the pinned Army records without exposing protected numbers."""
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

P = "b1165-p255-army-"
OUT = ROOT / "research/evidence-page255-army_batch-1165_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1165_page255_army.csv"
REVIEWER = "Before OSS evidence review: printed page 255 Army matches, alternative names and card dates"
ORDINARY, RESERVE = "enlistment", "enlisted_reserve_corps"
# Complete printed name; date and category as read in the Army data; codebook
# image and faithful category paraphrase, only where eligible for publication.
EXACT = {
    6: ("Otto J Koehn","280242","688",174,"Mechanical treatment of metals, not elsewhere classified",ORDINARY),
    7: ("Ellis J Koelling","250942","118",171,"General industry clerk",ORDINARY),
    9: ("John G Koenig","241042","649",173,"Printing and publishing work, not elsewhere classified",ORDINARY),
    10: ("Leonard R Koenig","100643","992",304,"Student category",ORDINARY),
    16: ("Henry Koerner","250843","044",171,"Commercial artist",ORDINARY),
    25: ("Francis J Kohler","241142","723",174,"Construction machinery operator, not elsewhere classified",ORDINARY),
    28: ("Louis H Kohn Jr.","140542","022",171,"Lawyer or judge",RESERVE),
    36: ("Kostas C Kokias","121042","226",172,"Cook, except in a private household",ORDINARY),
    38: ("Oliver T Kokkila","070742","902",174,"Automobile manufacturing occupation, not elsewhere classified",ORDINARY),
    40: ("Robert J Kolb","020343","074",171,"Store buyer or store department head",ORDINARY),
    42: ("William F Kolb","230443","644",173,"Compositor or typesetter",ORDINARY),
    44: ("Robert A Kolli","220842","032",171,"Teacher or instructor, not elsewhere classified",ORDINARY),
}
CONTRADICTIONS = {
    8: ("Frederick L Koelling","050343","078",0,0),
    14: ("Karl H Koepke","271042","001",0,1),
    21: ("John G Kofler","011242","583",0,1),
    39: ("Mike A Kolaitis","120743","478",1,1),
    45: ("Henry G Komlos","300642","768",1,1),
}
PADDED = {
    2: ("Edward J Kocis","090440","200",1,2),
    30: ("Joseph A Kohout","010344","031",1,4),
}
ALIAS = 27


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,255):
        raise ValueError("Use the pinned page 255 scans.")
    rows = {v["row"]:v for v in comparison["rows"] if v["page"]==255}
    if {r for r,v in rows.items() if v["matches"]} != EXACT.keys()|CONTRADICTIONS.keys()|PADDED.keys()|{ALIAS}:
        raise ValueError("Recheck the page 255 hit set.")
    idx, army, tech, codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=255",locator="Printed page 255; protected field withheld",
             archival_identifier="RG 226, Entry A1-224, Boxes 414–416"),
        dict(army,key=P+"army",locator="Pinned Army name and field comparison; entry type, date, and civilian category"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; ordinary and Enlisted Reserve Corps card layouts"),
        dict(codes,key=P+"codes",locator="PDF images 171–174 and 304; codebook and student category"),
    ]
    affiliations,claims,updates,attempts,decisions = [],[],[],[],[]
    for r in sorted(EXACT.keys()|CONTRADICTIONS.keys()|PADDED.keys()|{ALIAS}):
        src,pid,name,box,status,prior = db.execute("""
            SELECT s.source_record_id,p.person_id,p.display_name,s.box_number,p.research_status,p.research_attempt_number
            FROM source_records s JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE s.source_page=255 AND s.source_row_number=?
        """,(r,)).fetchone()
        item = rows[r]
        hit, = item["matches"]
        case = EXACT.get(r) or CONTRADICTIONS.get(r) or PADDED.get(r) or ("Jean Kohn","230343","992")
        expected, raw, code = case[:3]
        layout = case[5] if r in EXACT else ORDINARY
        padded = r in PADDED
        disagrees = r in CONTRADICTIONS or r==ALIAS
        expected_status = ("completed",1) if r==ALIAS else ("not_started",0)
        if (src,pid,name,box,status,prior)!=(
            item["source_record_id"],item["person_id"],expected,414 if r<=13 else 415,*expected_status
        ) or (item["comparison_basis"],item["shared_identifier"],hit["name_alignment"],hit["army_entry_date_code"],
              hit["civilian_occupation_code"],hit["private_card_context"]["layout"])!=(
            "seven_digit_zero_padded_lead" if padded else "exact_eight_digit",r==ALIAS,
            "name_conflict" if disagrees else "name_agrees",raw,code,layout
        ):
            raise ValueError(f"Recheck field, name, date and format at printed row {r}.")
        if disagrees and hit["name_conflict_class"]!="substantive_name_difference":
            raise ValueError(f"Recheck the different name at printed row {r}.")
        candidate = db.execute("""
            SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """,(pid,src,hit["record_ordinal"])).fetchone()
        if (candidate is None)!=padded:
            raise ValueError(f"Unexpected durable candidate at row {r}.")
        counts = census["counts_by_printed_row"][str(r)]
        if (padded or r in CONTRADICTIONS) and (counts.get("middle_agrees",0),sum(counts.values()))!=tuple(case[3:5]):
            raise ValueError(f"Recheck the name alternatives at printed row {r}.")
        if r==ALIAS:
            # The field points to the publicly cited John Knox alias. Keep this
            # card as corroborative rather than adopting a second student claim.
            previous = db.execute("""
                SELECT identity_status,possible_duplicate_group FROM person_entities WHERE person_id=?
            """,(pid,)).fetchone()
            if previous!=("high_confidence","b1164-knox-kohn-wartime-name"):
                raise ValueError("Recheck the already documented Knox/Kohn alias.")
            decisions.append((candidate[0],"probable","Shared exact field points to the independently documented wartime Knox alias. "
                "Original signed files are still wanted. Do not add a second student claim or replace the documentary review."))
            continue
        keys = ("index","army","tech")
        reason = "A civilian category is not the name of an employer, a job start date or an OSS transfer."
        if padded:
            identity = (f"The literal name agrees only after adding a leading zero to the seven-digit protected field. "
                        f"The name census also has {sum(counts.values())-1} other result(s); no independent marker verifies the diagnostic.")
            status, certainty = "needs_identity_review","ambiguous"
            timing = "No dated status or work is assigned from zero-padding alone."
            action = "Confirm field format and earlier enlistment in the original dossier; look for a dated signed employment or school entry."
        elif disagrees:
            identity = "An exact protected field retrieves a substantively different name in the Army data."
            if case[3]:
                identity += " Another Army name agrees on the initial but does not share the protected field."
            status, certainty = "conflicting_sources","conflicting"
            timing = "Do not give either candidate’s work or date to the indexed person."
            action = "Check the original protected field, signed name, locality and assigned unit before accepting a card."
            reason = identity
            decisions.append((candidate[0],"rejected",identity))
        else:
            identity = "The literal name and exact nonshared protected field agree on a separate Army record."
            if r==28:
                identity += " The index’s Jr. remains recorded as printed; firm or courtroom is not inferred from the category."
            decisions.append((candidate[0],"accepted",identity))
            status, certainty = "occupation_only_found","high_confidence"
            day = historical_entry_date(raw)
            image, role = case[3:5]
            keys += ("codes",)
            bounded = day<"1942-06-13"
            confidence, visibility = ("high","published") if bounded else ("medium","publish_qualified")
            card = "Army Reserve entry" if layout==RESERVE else "Army entry"
            timing = (f"The civilian category was recorded at {card} on {day}. "+
                      ("It predates OSS formation. " if bounded else "It does not establish the first OSS date. ")+
                      ("The broad student label does not give a school or prove enrollment." if code=="992" else
                       "It gives no workplace or dates for specific civilian duties."))
            action = ("Find a contemporaneous school or transcript and first posting." if code=="992" else
                      "Read the signed work history to identify the establishment, actual duties, dates, and first wartime assignment.")
            key = P+str(r)+"-category"
            statement = f"The {card} dated {day} records the civilian category: {role.lower()}."
            affiliations.append(dict(key=key,person_id=pid,role_title=role,occupation=role,
                relationship_type="student" if code=="992" else "unknown",date_precision=f"Recorded {day}; work dates unknown",
                pre_oss_temporal_basis="documented_prewar" if bounded else "temporal_relation_uncertain",
                identity_confidence=certainty,claim_confidence=confidence,source_quality=A,publication_status=visibility,research_notes=timing))
            claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_type="occupation",claim_text=statement,
                evidence_paraphrase=statement,identity_match_assessment=identity,match_notes=identity,temporal_assessment=timing,
                source_quality=A,claim_confidence=confidence,publication_status=visibility,
                sources=[
                    dict(source_key=P+"index",support_type="context_only",locator_override=f"Printed p. 255, row {r}, Box {box}"),
                    dict(source_key=P+"army",locator_override=f"Dated {card}, {day}"),
                    dict(source_key=P+"tech",support_type="context_only"),
                    dict(source_key=P+"codes",locator_override=f"PDF image {image}; category {code[0]}-{code[1:]}"),
                ]))
        action = f"Box {box}: {action}"
        updates.append(dict(person_id=pid,identity_status=certainty,identity_evidence=identity,research_status=status,
            manual_review_required=True,archival_review_priority="high" if padded or disagrees else "medium",next_action=action))
        attempts.append(dict(key=P+f"attempt-{r}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
            started_at=started,completed_at=completed,query_text=f"Printed p. 255/{r}: {name}; name census, protected field, Army date and type.",
            query_variant_type="army_record_and_temporal_review",outcome="source_reviewed",sources_reviewed=len(keys),
            research_notes=identity+" "+timing,rejection_reasons=reason,next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(d,access_date=DATE) for d in docs],
                affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts),decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ("database","comparison","name-census"):
        parser.add_argument("--"+k,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                               args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,bundle["bundle_version"])
                         for cid,decision,note in decisions)
