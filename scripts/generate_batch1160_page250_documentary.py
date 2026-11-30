"""Build a pinned page 250 evidence checkpoint for Kinkead and Army-record matches."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256, historical_entry_date
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1160-p250-doc-"
OUT = ROOT / "research/evidence-page250-documentary_batch-1160_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1160_page250_documentary.csv"
REVIEWER = "Before OSS evidence review: press, agency provenance and Army cards"
ROBIN = "c661e074-6db9-547a-8cb2-671c875fc919"
CBS = "8ca1ac9d-d2bb-52be-8317-b871153e531f"
COI = "70915c6a-2d7e-51e7-b1c5-55de6a714851"
NYT = "9904e836-9d45-5ba0-ba26-035a375d8d6f"
FEB = "https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1941/1941-02-24-BC.pdf#page=33"
JUL = "https://www.worldradiohistory.com/Archive-Heinl-Letter/40s/HEINL-REPORT-1941-07.pdf#page=35"
SEP = "https://www.worldradiohistory.com/Archive-Heinl-Letter/40s/HEINL-REPORT-1941-09.pdf#page=35"
STANFORD = "https://creees.stanford.edu/sites/creees/files/media/file/1988_89_w.pdf#page=9"
OWI = "https://www.archives.gov/files/research/foreign-policy/related-records/rg-208-owi-preliminary-inventory.pdf#page=134"
AGENCIES = "https://www.archives.gov/research/guide-fed-records/groups/263.html"
NEWYORKER = "https://www.newyorker.com/magazine/1932/01/30/household-note-u-s-s-r"
AHC = "https://www.uwyo.edu/ahc/_files/collection_guides/us-latinamerican-relations_guide_2014_ed2016.pdf#page=64"
KINGAS = "https://www.legacy.com/us/obituaries/sfgate/name/peter-kingas-obituary?id=1966582"

# Name, Army entry, civilian category, codebook image and card layout. The
# three-digit civilian codes are not service identifiers.
ROLES = {
    17: ("John E King", "020841", "448", 173, "Pressman or plate printer", "enlistment", 70, 852),
    18: ("John J King", "260443", "170", 171, "Sales clerk", "enlistment", 54, 852),
    21: ("Lawrence C King", "050242", "170", 171, "Sales clerk", "enlistment", 6, 82),
    22: ("Marvin R King", "130842", "583", 177, "Mechanic or repair worker, not elsewhere classified", "enlistment", 2, 43),
    29: ("Victor H King", "071042", "448", 173, "Pressman or plate printer", "enlisted_reserve_corps", 1, 20),
    31: ("Peter Kingas", "250942", "684", 177, "Structural or ornamental metal worker", "enlistment", 0, 1),
    35: ("Eugene A Kingsford", "010343", "992", 304, "Student", "enlistment", 1, 1),
    37: ("John W Kinnaird", "141242", "992", 304, "Student", "enlisted_reserve_corps", 2, 6),
}
CONFLICTS = {
    13: ("James King", "exact_eight_digit", "270343", 885),
    26: ("Silas King", "seven_digit_zero_padded_lead", "240640", 5),
}


def supplied_organization(db, key, oid, name):
    fields = ("organization_id", "canonical_name", "historical_name", "aliases_json",
              "organization_type", "sector", "city", "state_or_region", "country",
              "active_dates", "normalization_notes")
    row, = db.execute(f"SELECT {','.join(fields)} FROM organizations WHERE organization_id=?", (oid,)).fetchall()
    if row[1] != name:
        raise ValueError(f"Recheck canonical organization {key}.")
    result = dict(zip(fields, row))
    result["aliases"] = json.loads(result.pop("aliases_json"))
    return dict(result, key=P+key)


def link(key, context=False, **kw):
    return dict(source_key=P+key, support_type="context_only" if context else "supports", **kw)


def build(db, comparison, census, started, completed):
    pinned = (ARMY_BULK_SHA256, ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"], comparison["source_records_scanned"]) != pinned or (
        census["payload_sha256"], census["army_records_audited"], census["source_page"]
    ) != (*pinned, 250):
        raise ValueError("Use the pinned page 250 comparisons.")
    items = {item["row"]: item for item in comparison["rows"] if item["page"] == 250}
    records = {row[0]: row[1:] for row in db.execute("""
        SELECT r.source_row_number, r.source_record_id, p.person_id, p.display_name,
               r.box_number, p.research_status
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE r.source_page=250
    """)}
    if len(records) != 46 or records[36][1:] != (ROBIN, "Robin Kinkead", 407, "not_started"):
        raise ValueError("Printed page or Kinkead filing changed.")
    index, army, tech, codes = official()
    docs = [
        dict(index, key=P+"index", stable_url=index["stable_url"]+"#page=250",
             archival_identifier="RG 226, Entry A1-224, Boxes 405–407", locator="Printed p. 250, visually checked"),
        dict(army, key=P+"army", locator="Dated civilian-category comparisons; protected fields not reproduced"),
        dict(tech, key=P+"tech", locator="PDF images 44–46; distinguish Army Reserve from ordinary enlistment"),
        dict(codes, key=P+"codes", locator="PDF images 171, 173, 177 and 304, civilian categories"),
        source(P+"feb", FEB, "Robin Kinkead joins the CBS publicity department", None, "Broadcasting", "1941-02-24",
               "PDF image 33, personnel news; names CBS and recalls Moscow correspondence", C),
        source(P+"jul", JUL, "CBS publicity reassignment", None, "Heinl Radio Business Letter", "1941-07-31",
               "PDF image 35; CBS publicity director announces news, shortwave and engineering remit", C),
        source(P+"sep", SEP, "CBS publicity writer takes leave for COI", None, "Heinl Radio Business Letter", "1941-09-11",
               "PDF image 35, Trade Notes; planned start with Sherwood's New York bureau", C),
        source(P+"stanford", STANFORD, "Alumni/Alumnae", None, "Stanford University, Center for Russian and East European Studies",
               "1988–1989", "PDF image 9; identifies New York Times Moscow correspondent in the early 1930s", B),
        source(P+"owi", OWI, "Preliminary Inventory of the Records of the Office of War Information",
               "National Archives and Records Administration", "National Archives and Records Administration", None,
               "PDF image 134, entries 499–501; Robin Kinkead, Chief of the Editorial Division", A),
        source(P+"agencies", AGENCIES, "Records of the Central Intelligence Agency", "National Archives and Records Administration",
               "National Archives and Records Administration", None,
               "Section 263.2, History; June 13, 1942 division of COI functions between OWI and OSS", A),
        source(P+"newyorker", NEWYORKER, "Household Note, U.S.S.R.", "Robin Kinkead", "The New Yorker", "1932-01-30",
               "Printed byline and Moscow dateline; not evidence of staff employment there", C),
        source(P+"ahc", AHC, "Subject Guide to United States/Latin American Relations",
               "American Heritage Center", "University of Wyoming", None, "PDF image 64, Robin Kinkead Papers, Accession 05920", B),
        source(P+"kingas", KINGAS, "Peter Kingas obituary", None, "San Francisco Chronicle via Legacy", "2019-02-09",
               "Distinguishes Peter A. Kingas, 1921 birth year, wartime U.S. Army and OSS service; no civilian employer", C),
    ]
    orgs = [
        supplied_organization(db, "cbs", CBS, "Columbia Broadcasting System"),
        supplied_organization(db, "coi", COI, "Office of the Coordinator of Information"),
        supplied_organization(db, "nyt", NYT, "The New York Times"),
    ]
    affiliations, claims, decisions, updates, attempts = [], [], [], [], []

    def claim(pid, key, title, note, timing, cites, category, statement, grade="high", quality=A, **job):
        publish = "published" if grade == "high" else "publish_qualified"
        affiliations.append(dict(key=P+key, person_id=pid, role_title=title, claim_confidence=grade,
            identity_confidence="high_confidence", source_quality=quality, publication_status=publish,
            immediate_pre_oss=False, last_civilian_pre_service=False, research_notes=timing, **job))
        claims.append(dict(key=P+key+"-claim", person_id=pid, affiliation_key=P+key, claim_type=category,
            claim_text=statement, evidence_paraphrase=statement, identity_match_assessment=note,
            temporal_assessment=timing, source_quality=quality, claim_confidence=grade,
            publication_status=publish, match_notes=note, sources=cites))

    def save(row, pid, name, box, status, identity, note, action, inspected, rejected, query):
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=note,
            research_status=status, manual_review_required=True,
            archival_review_priority="high" if status=="needs_identity_review" else "medium", next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
            attempt_number=1, started_at=started, completed_at=completed,
            query_text=f"Printed p. 250/{row}, Box {box}: {name}; {query}.",
            query_variant_type="wartime_identity_and_pre_oss_work_review", outcome="source_reviewed",
            sources_reviewed=inspected, research_notes=note, rejection_reasons=rejected,
            next_action=action, research_agent_version=P+"v1"))

    identity = ("Distinctive exact name in the wartime filing, 1941 accounts of Kinkead's move from CBS to Donovan's COI, "
                "and an official wartime OWI records series. The earlier Moscow work also appears in the CBS appointment "
                "notice, Stanford alumni account, and a dated byline. The index alone does not prove formal OSS service.")
    split = ("Robustly before formal OSS establishment in June 1942. The surviving documentation does not establish "
             "an individual OSS appointment, transfer date, or immediate predecessor.")
    claim(ROBIN, "cbs-employment", "Publicity staff writer", identity,
          "CBS appointment announced February 1941; September report documents leave to join COI. "
          "This is the last civilian employer documented before COI, not a demonstrated last civilian employer before OSS. "+split,
          [link("index", True), link("feb"), link("jul"), link("sep"), link("owi", True)],
          "other_pre_oss_affiliation", "Robin Kinkead joined CBS publicity in 1941 and took leave to join COI in September.",
          quality=C, relationship_type="employment",
          organization_key=P+"cbs", organization_name_as_found="Columbia Broadcasting System",
          start_date="1941-02", end_date=None, date_precision="Appointment reported in February; leave reported in September 1941",
          pre_oss_temporal_basis="documented_prewar", occupation="Publicity staff writer")
    claim(ROBIN, "nyt-employment", "Moscow correspondent", identity,
          "Stanford dates the New York Times work to the early 1930s; the 1941 trade notice independently refers to his earlier "
          "Moscow work with Walter Duranty. Exact contract terms and employment dates are not established. "+split,
          [link("index", True), link("stanford"), link("feb"), link("newyorker", True), link("sep", True)],
          "other_pre_oss_affiliation", "Kinkead was a New York Times correspondent in Moscow in the early 1930s.",
          quality=B, relationship_type="employment",
          organization_key=P+"nyt", organization_name_as_found="The New York Times",
          date_precision="Early 1930s; no exact dates", city="Moscow", country="Soviet Union",
          pre_oss_temporal_basis="documented_prewar", occupation="Foreign correspondent")
    claim(ROBIN, "coi-assignment", "News analyst", identity,
          "September 1941 trade reporting announced an expected September 15 start in Sherwood's New York bureau. Subsequent "
          "NARA material places Kinkead in OWI. The archives document the institutional division but do not prove his own path through it. "+split,
          [link("index", True), link("sep"), link("feb", True), link("owi", True), link("agencies", True)],
          "other_pre_oss_affiliation", "A contemporary trade notice announced Kinkead as a news analyst for the Coordinator of Information in 1941.",
          quality=C, relationship_type="government_assignment",
          organization_key=P+"coi", organization_name_as_found="Office of the Coordinator of Information",
          start_date="1941-09", date_precision="September 15 announced; first attendance not verified", city="New York",
          country="United States", pre_oss_temporal_basis="documented_prewar", occupation="News analyst (shortwave unit)")
    save(36, ROBIN, "Robin Kinkead", 407, "documented_prewar_employer_found", "high_confidence",
         identity+" September trade report documents CBS leave for COI; RG 208 establishes later OWI links.",
         "Request Box 407 original appointment and transfer papers; compare RG 208 entries 499–501 and Wyoming Accession 05920.",
         9, "The New Yorker byline does not prove employment. The OWI record is not relabeled OSS. No individual formal OSS transfer established.",
         "contemporary broadcasting trade press, Stanford and Wyoming institutional sources, NARA OWI and OSS context, January 1932 byline")

    for row in sorted(ROLES.keys() | CONFLICTS.keys()):
        src, pid, name, box, prior = records[row]
        item = items[row]
        hit, = item["matches"]
        counts = census["counts_by_printed_row"][str(row)]
        if (item["source_record_id"], item["person_id"], item["shared_identifier"], prior) != (src, pid, False, "not_started"):
            raise ValueError(f"Recheck linkage and prior status on {row}.")
        if row in CONFLICTS:
            expected, basis, code, total = CONFLICTS[row]
            if (name, item["comparison_basis"], hit["name_alignment"], hit["name_conflict_class"],
                    hit["army_entry_date_code"], sum(counts.values())) != (
                    expected, basis, "name_conflict", "substantive_name_difference", code, total):
                raise ValueError(f"Recheck conflicting comparison on {row}.")
            note = (f"The {'nonshared exact' if row==13 else 'padded diagnostic'} field returns a different Army name. "
                    f"The {total} bare-name Army results do not identify the correct person or an employer.")
            if row==13:  # Padded leads were never imported as exact candidates.
                candidate, = db.execute("""
                    SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
                    AND json_extract(evidence_json,'$.source_record_id')=?
                    AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
                """, (pid, src, hit["record_ordinal"])).fetchone()
                decisions.append((candidate, "conflicting", note))
            save(row, pid, name, box, "needs_identity_review", "conflicting" if row==13 else "ambiguous", note,
                 f"Inspect the signed name and original field, then check work and branch or unit in Box {box}.",
                 2, "Do not attach the different-name Army card or pick among bare-name results.",
                 "exact-name wartime and work discovery, pinned Army census and bounded field comparison")
            continue

        expected, date, code, image, title, layout, initial_count, total = ROLES[row]
        if (name, item["comparison_basis"], hit["name_alignment"], hit["army_entry_date_code"],
                hit["civilian_occupation_code"], hit["private_card_context"]["layout"],
                counts.get("middle_agrees",0), sum(counts.values())) != (
                expected, "exact_eight_digit", "name_agrees", date, code, layout, initial_count, total):
            raise ValueError(f"Recheck Army occupation, layout and identity on {row}.")
        note = "The Army name agrees and an exact nonshared field links this dated card to the printed index."
        if row==31:
            if hit["private_card_context"]["birth_year_code"] != "21":
                raise ValueError("Recheck Peter Kingas's corroborating birth year.")
            note += " A San Francisco Chronicle death notice uses Peter A. Kingas and independently agrees on birth year, U.S. Army and named OSS service."
        candidate, = db.execute("""
            SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """, (pid, src, hit["record_ordinal"])).fetchone()
        decisions.append((candidate, "accepted", note))
        day = historical_entry_date(date)
        before = day < "1942-06-13"
        wording = "Army Reserve entry" if layout == "enlisted_reserve_corps" else "Army entry"
        timing = f"Recorded at {wording} on {day}. " + (
            "Before formal OSS formation. " if before else "After formal OSS formation; the first individual OSS date is not established. "
        ) + ("No school or duration is recorded." if code == "992" else "No employer or occupation duration is recorded.")
        cites = [link("index", True, locator_override=f"Printed p. 250, row {row}, Box {box}"),
                 link("army", locator_override=f"Dated {wording}, {day}"),
                 link("tech", True), link("codes", locator_override=f"PDF image {image}, category {code[0]}-{code[1:]}")]
        if row==31:
            cites.append(link("kingas", True))
        claim(pid, f"{row}-civilian", title, note, timing, cites, "occupation",
              f"The {wording} dated {day} records the civilian category: {title.lower()}.",
              grade="high" if before else "medium", relationship_type="student" if code == "992" else "unknown",
              date_precision=f"Recorded {day}; duration unknown", occupation=title,
              pre_oss_temporal_basis="documented_prewar" if before else "temporal_relation_uncertain")
        save(row, pid, name, box, "occupation_only_found", "high_confidence", note,
             f"Use Box {box} for the signed civilian statement, named {'school' if code=='992' else 'employer'}, and first OSS date.",
             len(cites), "Do not infer a named employer, institution, or individual transfer from the category or the Army entry.",
             "wartime names, occupation or student discovery, Army bulk field, historical layout and civilian codebook" +
             (", Chronicle obituary under Peter A. Kingas" if row==31 else ""))

    return dict(bundle_version=P+"v1", reviewer=REVIEWER, sources=[dict(doc, access_date=DATE) for doc in docs],
                organizations=orgs, affiliations=affiliations, claims=claims, person_updates=updates,
                research_attempts=attempts), decisions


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
    with DECISIONS.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match", cid, action, note, REVIEWER, bundle["bundle_version"])
                         for cid, action, note in decisions)
