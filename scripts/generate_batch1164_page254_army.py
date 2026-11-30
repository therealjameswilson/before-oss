"""Adjudicate name and date against the privately pinned Army bulk data, page 254."""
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

P = "b1164-p254-army-"
OUT = ROOT / "research/evidence-page254-army_batch-1164_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1164_page254_army.csv"
REVIEWER = "Before OSS evidence review: Army entry-date, civilian codes and contradictory names on printed page 254"
ARMY, RESERVE = "enlistment", "enlisted_reserve_corps"
# Printed name, date and code on the separate card, historical category, PDF image, and Army card layout.
CASES = {
    4: ("Royal J Knight", "140743", "316", None, None, ARMY),
    9: ("Charles Knoedler", "170444", "992", "Student category", 304, ARMY),
    10: ("Jack Knoll", "131242", "992", "Student category", 304, RESERVE),
    12: ("Robert H Knollin", "051042", "097", "Managers and officials, not elsewhere classified", 171, ARMY),
    14: ("Melvin M Knouse", "071042", "134", "Shipping and receiving clerks", 171, ARMY),
    17: ("Earl S Knowlton", "021142", "061", "Radio operators", 171, ARMY),
    19: ("Clinton E Knox", "140943", "031", "Secondary-school teachers and principals", 171, ARMY),
    20: ("John J Knox", "230343", "992", None, None, ARMY),
    22: ("Hans A Knudsen", "101241", "316", None, None, ARMY),
    23: ("Phillip A Knudtson", "130546", "055", None, None, ARMY),
    33: ("Max W Kober", "250342", "736", "Chauffeurs and drivers (bus, taxi, truck and tractor)", 174, ARMY),
    39: ("Marcus S Koch", "170842", "471", "Jewelers, watchmakers, goldsmiths and silversmiths", 173, ARMY),
    42: ("Wallace L Koch", "290543", "776", "Inspectors, not elsewhere classified", 175, ARMY),
    46: ("John M Kochian", "281142", "474", "Electroplating, galvanizing and related processes", 173, RESERVE),
}


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pinned = (ARMY_BULK_SHA256, ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"], comparison["source_records_scanned"]) != pinned or (
        census["payload_sha256"], census["army_records_audited"], census["source_page"]
    ) != (*pinned, 254):
        raise ValueError("Use the pinned page 254 comparisons.")
    items = {v["row"]: v for v in comparison["rows"] if v["page"] == 254}
    if {r for r, item in items.items() if item["matches"]} != CASES.keys() | {37}:
        raise ValueError("Recheck the protected field comparisons.")
    idx, army, tech, codes = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=254",
             archival_identifier="RG 226, Entry A1-224, Boxes 413–414", locator="Printed p. 254; protected fields withheld"),
        dict(army, key=P+"army", locator="Pinned Army name/field comparison and dated civilian category"),
        dict(tech, key=P+"tech", locator="PDF images 44–46; Army enlistment and reserve-entry layouts"),
        dict(codes, key=P+"codes", locator="PDF images 171, 173–175 and 304; historical civilian categories"),
    ]
    affiliations, claims, updates, attempts, decisions = [], [], [], [], []
    for r, (expected, raw, code, role, code_image, layout) in CASES.items():
        src, pid, name, box, status, prior = db.execute("""
            SELECT s.source_record_id,p.person_id,p.display_name,s.box_number,p.research_status,p.research_attempt_number
            FROM source_records s JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE s.source_page=254 AND s.source_row_number=?
        """, (r,)).fetchone()
        item = items[r]
        hit, = item["matches"]
        conflict = r in (4, 22)
        if (src, pid, name, box, status, prior) != (
            item["source_record_id"], item["person_id"], expected, 413 if r<=26 else 414, "not_started", 0
        ) or (item["comparison_basis"], item["shared_identifier"], hit["name_alignment"], hit["army_entry_date_code"],
              hit["civilian_occupation_code"], hit["private_card_context"]["layout"]
        ) != ("seven_digit_zero_padded_lead" if r==22 else "exact_eight_digit", r==20,
              "name_conflict" if conflict else "name_agrees", raw, code, layout):
            raise ValueError(f"Recheck the name, date, category and layout at row {r}.")
        candidate = db.execute("""
            SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=? AND json_extract(evidence_json,'$.bulk_record_ordinal')=?
            AND match_assessment='unreviewed'
        """, (pid, src, hit["record_ordinal"])).fetchone()
        if (candidate is None) != (r==22):
            raise ValueError(f"Recheck durable candidate at row {r}.")
        keys = ("index", "army", "tech")
        day = historical_entry_date(raw)
        reason = "The record does not name a civilian employer, give work dates or fix the transition to OSS."
        if conflict:
            if hit["name_conflict_class"] != "substantive_name_difference":
                raise ValueError(f"Recheck the contradictory name at row {r}.")
            certainty, status = ("conflicting", "conflicting_sources") if r==4 else ("ambiguous", "needs_identity_review")
            identity = ("An exact protected field retrieves a substantively different name." if r==4 else
                        "The zero-padded diagnostic retrieves a substantively different name; it is not an exact match.")
            timing = "No date or occupation is transferred from the discrepant record."
            action = "Verify the original field type and signed name; seek a separate unit or personnel record before attributing work."
            reason = identity+" Comparable name searches do not provide independent corroboration."
            if candidate:
                decisions.append((candidate[0], "rejected", reason))
        elif r==20:
            linked = db.execute("""
                SELECT source_page,source_row_number,rank_raw,box_number FROM source_records
                WHERE serial_number_normalized=(SELECT serial_number_normalized FROM source_records WHERE source_record_id=?)
                ORDER BY source_page,source_row_number
            """, (src,)).fetchall()
            if linked != [(254,20,"T-5",413), (255,27,"T-5",415)]:
                raise ValueError("Recheck the cross-page duplication before making a claim.")
            certainty, status = "conflicting", "conflicting_sources"
            identity = ("The Army name agrees, but the index repeats the protected field and T-5 grade for the distinct "
                        "Jean Kohn filing at page 255, row 27, Box 415. Eight Army names agree on John J. Knox.")
            timing = "No work, education or first agency day is assigned from the shared field alone."
            action = "Compare the signed personnel histories from Boxes 413 and 415 and the original field; retain both filings separately."
            reason = "Conflicting adjacent-page identity evidence; the Army card is not independent confirmation of the shared field."
            decisions.append((candidate[0], "conflicting", identity))
        else:
            certainty = "high_confidence"
            identity = "The indexed name and exact nonshared protected field agree with the separate dated Army entry."
            decisions.append((candidate[0], "accepted", identity))
            if role is None:
                if day < "1945-09-02":
                    raise ValueError(f"Recheck the reason for withholding row {r}.")
                status = "requires_archival_review"
                timing = f"The Army card is dated {day}, after the Japanese surrender, and does not date earlier work or service."
                action = "Find the initial wartime duty and dated signed work history; do not extrapolate backward from the 1946 card."
                reason = timing
            else:
                status = "occupation_only_found"
                keys += ("codes",)
                bounded = day < "1942-06-13"
                card = "Army Reserve entry" if layout==RESERVE else "Army entry"
                confidence, public = ("high", "published") if bounded else ("medium", "publish_qualified")
                timing = (f"The civilian category was recorded at {card} on {day}. " +
                          ("It predates OSS formation. " if bounded else "It does not establish that person’s first OSS day. ") +
                          ("The student category supplies neither a school nor proof of current enrollment." if code=="992" else
                           "It gives neither an employer nor dates of civilian work."))
                action = ("Find a signed application or transcript naming the school and dates, and check first duty." if code=="992" else
                          "Request signed occupation history with the actual employer, work dates and first wartime assignment.")
                key = P+f"{r}-occupation"
                statement = f"The {card} dated {day} records the civilian category: {role.lower()}."
                affiliations.append(dict(key=key, person_id=pid, role_title=role, occupation=role,
                    relationship_type="student" if code=="992" else "unknown",
                    date_precision=f"Recorded {day}; work or school dates unknown",
                    pre_oss_temporal_basis="documented_prewar" if bounded else "temporal_relation_uncertain",
                    identity_confidence=certainty, claim_confidence=confidence, source_quality=A,
                    publication_status=public, research_notes=timing))
                claims.append(dict(key=key+"-claim", person_id=pid, affiliation_key=key, claim_type="occupation",
                    claim_text=statement, evidence_paraphrase=statement, identity_match_assessment=identity, match_notes=identity,
                    temporal_assessment=timing, claim_confidence=confidence, source_quality=A, publication_status=public,
                    sources=[
                        dict(source_key=P+"index", support_type="context_only", locator_override=f"Printed p. 254, row {r}, Box {box}"),
                        dict(source_key=P+"army", locator_override=f"Dated {card}, {day}"),
                        dict(source_key=P+"tech", support_type="context_only"),
                        dict(source_key=P+"codes", locator_override=f"PDF image {code_image}, category {code[0]}-{code[1:]}"),
                    ]))
        action = f"Box {box}: {action}"
        updates.append(dict(person_id=pid, identity_status=certainty, identity_evidence=identity, research_status=status,
            manual_review_required=True, archival_review_priority="high" if conflict or r==20 else "medium", next_action=action))
        attempts.append(dict(key=P+f"attempt-{r}", person_id=pid, source_adapter="manual_primary_source_review",
            attempt_number=1, started_at=started, completed_at=completed,
            query_text=f"Printed p. 254/{r}, Box {box}: {name}; Army field, name census, entry date and historical occupational classification.",
            query_variant_type="army_record_and_temporal_review", outcome="source_reviewed", sources_reviewed=len(keys),
            research_notes=identity+" "+timing, rejection_reasons=reason, next_action=action, research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1", reviewer=REVIEWER, sources=[dict(d, access_date=DATE) for d in docs],
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts), decisions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("database", "comparison", "name-census"):
        parser.add_argument("--"+name, type=Path, required=True)
    parser.add_argument("--started", required=True)
    parser.add_argument("--completed", required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle, decisions = build(db, json.loads(args.comparison.read_text()), json.loads(args.name_census.read_text()),
                                  args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    with DECISIONS.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, decision, note, REVIEWER, bundle["bundle_version"]) for cid, decision, note in decisions)
