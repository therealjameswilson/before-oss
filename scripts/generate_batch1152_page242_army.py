"""Save explicitly adjudicated Army evidence for the remaining exact hits on page 242."""
import argparse
import csv
import json
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT
from scripts.generate_batch1138_page228_army import DATE
from scripts.generate_batch1152_page242_katz import REVIEWER

P = "b1152-p242-army-"
OUT = ROOT / "research/evidence-page242-army_batch-1152_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1152_page242.csv"
HIGH = "high_confidence"
OBSERVATIONS = {
    # Civilian codebook image and role are visually checked, not military specialty codes.
    16: ("Athanasios C Katsaounis", "1943-02-05", "226", 172, "Cook, except in a private household", "Seek the kitchen or employer; the group does not uniquely identify restaurant work."),
    22: ("Klearchos Katsoudas", "1942-11-27", "227", 172, "Waiter, except in a private household", "Check the employment statement for an employer or venue and date first OSS duty."),
    24: ("Cornelius G Katwyk", "1940-10-08", "101", 171, "Bookkeeper or cashier, except bank cashier", "Find the office or employer and separate bookkeeping from cashier duties if supported."),
    31: ("Jesse J Katzin", "1941-03-20", "530", 174, "Plumber, gas fitter, or steam fitter", "Check the particular trade and whether he worked for a firm or himself; the civilian code does not distinguish them."),
    46: ("Harry C Kaurish", "1943-08-25", "781", 175, "Motor-vehicle mechanic or repairer", "Find the employer and trade setting; the field does not establish an automobile manufacturer or garage."),
}
# Printed name, total first/last name hits, determination, and independently reviewed reason.
CONTEXT = {
    6: ("Theodore S Kastanes", 1, "accepted", HIGH, "requires_archival_review",
        "The exact nonshared field and unique initialized name agree, but the dated Army entry is April 9, 1946, after OSS closed. An undated occupation from that row cannot be backdated.",
        "Find a dated wartime service record and the prior work statement. Do not use the 1946 entry as first military service."),
    11: ("Vincent. Katilius Jr.", 1, "probable", "probable", "needs_identity_review",
         "The exact nonshared field reaches one compatible first and last name, but the comparison canonicalizes away the printed suffix. No independent source reviewed distinguishes Junior.",
         "Verify the suffix and dated work statement in Box 393 before attributing the civilian occupation."),
    15: ("Constantinos Katsafanas", 0, "rejected", "unresolved", "needs_identity_review",
         "The exact printed field returns an Army entry with a substantively different name. The name census has no exact given/surname entry; no alternate transliteration is independently corroborated.",
         "Check the original signed name and field in Box 393; retain the printed spelling until a variant is documented."),
    17: ("George Katsaros", 5, "probable", "probable", "needs_identity_review",
         "One exact field agrees with the printed name, but the Army census contains five George Katsaros entries and the index gives no middle initial. The field is one lead, not two independent identifiers.",
         "Confirm the original field and an independent service detail in Box 393 before attributing an occupation."),
    19: ("Constantinos Katsikis", 0, "rejected", "unresolved", "needs_identity_review",
         "The exact printed field reaches a substantially different name, and the name census has no exact-name result. A surname alone cannot resolve the discrepancy.",
         "Compare signed name, surname variants and assignment paperwork in Box 393; do not transfer the Army occupation."),
    25: ("Ernest Katz Jr.", 5, "probable", "probable", "needs_identity_review",
         "The exact field reaches a compatible name, but the census counts five Ernest Katz entries and the printed Junior suffix is not independently corroborated.",
         "Check the suffix and a second identifying detail in Box 393; do not assign the candidate's student status."),
    26: ("Irving Katz", 63, "probable", "probable", "needs_identity_review",
         "One exact field matches, but the index has no initial and the name census contains 63 Irving Katz entries. Neither a civilian radio job nor a particular military assignment can be attributed from that alone.",
         "Compare the signed field and a second service or civilian identifier in Box 393 before accepting an occupation."),
    33: ("Abraham Katzman", 4, "probable", "probable", "needs_identity_review",
         "The exact field matches one compatible Army entry, but four entries share the name. No independently dated employer record distinguishes the indexed person.",
         "Confirm the original signed name, work declaration and an independent identifier in Box 394."),
    36: ("Max Kauffman", 4, "probable", "probable", "needs_identity_review",
         "The exact field matches one of four same-name entries. No second corroborator distinguishes a civilian work history or connects this person to a differently spelled Kaufman.",
         "Verify the historical spelling, second identifier and work statement in Box 394."),
    40: ("Theodore A Kaufman", 12, "probable", "probable", "needs_identity_review",
         "The exact field reaches the only Army entry with Theodore A under Kaufman; five more omit a middle initial and six have a different one. The adjacent Theodore A Kauffman index entry does not have an independent bridge to this filing.",
         "Keep both index profiles separate. Compare original folders and signed names; do not assign the Army student field as a resolved affiliation."),
    42: ("William B Kaufman", 55, "probable", "probable", "needs_identity_review",
         "The exact field agrees with the printed name, but four entries share B, sixteen omit an initial and thirty-five have other initials. No second independent identifier was established.",
         "Compare the signed field and a second distinctive detail in Box 394; do not attach the Army student category yet."),
    43: ("Charles B Kaufmann", 10, "rejected", "unresolved", "needs_identity_review",
         "The exact field reaches a substantially different name. Nine Army names with this first and last name have other initials and one lacks an initial. The neighboring Charles B Kauffman is not merged or used to repair this field.",
         "Check the two spellings and original folders separately before determining identity or attributing work."),
}
PRIOR_ROW = 23  # Kattenburg; full Army training history already reviewed in the opening bundle.
TARGETS = {PRIOR_ROW, *OBSERVATIONS, *CONTEXT}


def materialize(db, comparison, census):
    if (comparison["payload_sha256"], comparison["source_records_scanned"], census["payload_sha256"],
        census["army_records_audited"], census["source_page"]) != (
            ARMY_BULK_SHA256, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, ARMY_BULK_RECORDS, 242):
        raise ValueError("Use the pinned Army corpus and page 242 census")
    covered = {r["row"]: r for r in comparison["rows"] if r["page"] == 242 and r["matches"]}
    if set(covered) != TARGETS | {32}:
        raise ValueError("Exact comparison coverage has changed")
    index, army, technical, codes = official()
    docs = [
        dict(index, key=P+"index", stable_url=index["stable_url"]+"#page=242", locator="Printed p. 242; boxes 393–394",
             archival_identifier="RG 226, Entry A1-224", rights_notes="Full protected fields not reproduced."),
        dict(army, key=P+"army", locator="Pinned Army Enlistment Records ASNEF.FIN.DAT; dated observations, protected fields omitted"),
        dict(technical, key=P+"technical", locator="PDF images 44–46; calendar and civilian occupation fields"),
        dict(codes, key=P+"codes", locator="PDF images 171–175; contemporary civilian occupation table"),
    ]
    aff, claims, updates, attempts, decisions = [], [], [], [], []
    for row in sorted(TARGETS):
        item = covered[row]
        entry, = item["matches"]
        pid = item["person_id"]
        if item["shared_identifier"] or item["comparison_basis"] != "exact_eight_digit":
            raise ValueError(f"Not an exact nonshared match on row {row}")
        name, box, status = db.execute("""
            SELECT p.display_name, r.box_number, p.research_status
            FROM source_records r JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id)
            WHERE r.source_page=242 AND r.source_row_number=? AND r.source_record_id=? AND p.person_id=?
        """, (row, item["source_record_id"], pid)).fetchone()
        candidate, private = db.execute("""
            SELECT candidate_match_id, evidence_json FROM candidate_matches
            WHERE person_id=? AND json_extract(evidence_json, '$.source_record_id')=?
              AND json_extract(evidence_json, '$.bulk_record_ordinal')=?
        """, (pid, item["source_record_id"], entry["record_ordinal"])).fetchone()
        if json.loads(private)["name_alignment"] != entry["name_alignment"]:
            raise ValueError(f"Candidate evidence changed on row {row}")
        hits = census["counts_by_printed_row"][str(row)]
        if row == PRIOR_ROW:
            if name != "Paul M Kattenburg" or status != "requires_archival_review" or hits != {"middle_agrees": 1} or (
                entry["name_alignment"],entry["civilian_occupation_code"],entry["army_entry_date_code"]) != ("name_agrees","992","190443"):
                raise ValueError("Kattenburg's corroborating candidate changed")
            decisions.append((candidate, "accepted", "Unique initialized name and exact nonshared field agree. The Army entry corroborates wartime Army service already documented by Kattenburg's interview and university finding aid; it does not identify a school or OSS transfer date."))
            continue
        if status != "not_started":
            raise ValueError(f"Previously reviewed profile on row {row}")
        if row in OBSERVATIONS:
            expected, day, code, page, title, action = OBSERVATIONS[row]
            if hits not in ({"middle_agrees":1}, {"middle_not_required":1}) or (
                entry["name_alignment"], entry["civilian_occupation_code"], entry["army_entry_date_code"]
            ) != ("name_agrees", code, date.fromisoformat(day).strftime("%d%m%y")):
                raise ValueError(f"Occupation or historic date changed on row {row}")
            decision, identity, disposition = "accepted", HIGH, "occupation_only_found"
            note = "The exact nonshared field and the only compatible Army name agree with the OSS index. The category does not identify an employer."
            early = day < "1942-06-13"
            conf, vis = ("high", "published") if early else ("medium", "publish_qualified")
            chronology = ("The Army observation predates the formal creation of OSS." if early
                          else "OSS already existed when the Army observation was recorded; the individual's first OSS duty date is unestablished.")
            time = chronology+" This is a dated observation, not proof of how long the work lasted or who employed the person."
            key = P+f"observation-{row}"
            statement = f"The Army entry dated {day} records the civilian occupation category: {title.lower()}."
            aff.append(dict(key=key, person_id=pid, relationship_type="unknown", occupation=title, role_title=title,
                            date_precision=f"Reported at Army entry on {day}; duration unknown", identity_confidence=identity,
                            pre_oss_temporal_basis="documented_prewar" if early else "temporal_relation_uncertain",
                            claim_confidence=conf, publication_status=vis, source_quality=A, research_notes=time))
            claims.append(dict(key=key+"-claim", person_id=pid, affiliation_key=key, claim_type="occupation",
                               claim_text=statement, evidence_paraphrase=statement, identity_match_assessment=note, match_notes=note,
                               temporal_assessment=time, claim_confidence=conf, publication_status=vis, source_quality=A,
                               sources=[dict(source_key=P+"index", support_type="context_only", locator_override=f"Printed p. 242/{row}, Box {box}"),
                                        dict(source_key=P+"army", locator_override=f"Exact corroborated entry dated {day}"),
                                        dict(source_key=P+"technical", support_type="context_only"),
                                        dict(source_key=P+"codes", locator_override=f"PDF image {page}, civilian category {code[0]}-{code[1:]}")]))
        else:
            expected, total, decision, identity, disposition, note, action = CONTEXT[row]
            if sum(hits.values()) != total or (entry["name_conflict_class"] == "substantive_name_difference") != (decision == "rejected"):
                raise ValueError(f"Identity incongruity changed for row {row}")
            if row == 6 and (entry["army_entry_date_code"], entry["name_alignment"]) != ("090446", "name_agrees"):
                raise ValueError("Recheck Kastanes's chronology")
        if name != expected or box != (393 if row < 32 else 394):
            raise ValueError(f"Index row mismatch {row}: check original spelling and box")
        decisions.append((candidate, decision, note))
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=note, research_status=disposition,
                            next_action=action, manual_review_required=True, archival_review_priority="medium" if row in OBSERVATIONS else "high"))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review", attempt_number=1,
                             started_at=DATE+"T11:52:00-05:00", completed_at=DATE+"T11:54:29-05:00",
                             query_text=f"Printed p. 242/{row}, Box {box}: {name}; exact independent-field comparison, Army full-name census and historic chronology.",
                             query_variant_type="exact_field_plus_independent_name_census",
                             outcome="candidate_rejected" if decision=="rejected" else "source_reviewed",
                             sources_reviewed=4 if row in OBSERVATIONS else 3,
                             candidate_sources_rejected=int(decision=="rejected"), research_notes=note,
                             rejection_reasons="No named employer or established OSS transfer date." if row in OBSERVATIONS else note,
                             next_action=action, research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1", reviewer=REVIEWER, sources=[dict(s,access_date=DATE) for s in docs],
                affiliations=aff, claims=claims, person_updates=updates, research_attempts=attempts), decisions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--comparison", type=Path, required=True)
    parser.add_argument("--name-census", type=Path, required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle, decisions = materialize(db, json.loads(args.comparison.read_text()), json.loads(args.name_census.read_text()))
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,reason,REVIEWER,bundle["bundle_version"])
                         for cid,decision,reason in decisions)
