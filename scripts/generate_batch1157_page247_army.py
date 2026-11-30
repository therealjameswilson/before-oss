"""Review page 247 Army matches, and keep tempting postwar leads separate."""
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

P = "b1157-p247-army-"
OUT = ROOT / "research/evidence-page247-army_batch-1157_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1157_page247_army.csv"
REVIEWER = "Before OSS evidence review: page 247 Army comparisons and institutional leads"
HAGERSTOWN = "https://www.hagerstowncc.edu/college-history-timeline"
MICHIGAN = "https://onthebanks.lib.msu.edu/recordFiles/157-544-746/JANUARY161947.pdf#page=4"
TIME = "https://time.com/archive/6793496/the-press-the-squeeze/"

# Name, box, match type, name census (same initial and total), query family,
# assessment and an independently actionable original-file request.
# A field match is not a decision; the same value can be on divergent records.
CASES = {
    1: ("Thomas J Kennely", 400, "conflict", 0, 0, "Kennely/Kennelly, first sergeant, wartime rosters",
        "The exact nonshared field leads to a Reserve card with a substantively different name. No exact Army name hit. The alternate Kennelly spelling is a search hypothesis, not an index correction.",
        "Compare the signed surname, first sergeant grade and original field in Box 400; seek dated assignment or work records only after resolving the name."),
    2: ("David A Kenney", 400, "enlistment", 1, 10, "David A. Kenney, wartime school records; keep Kenney distinct from Kenny and Kennedy",
        "The same initialized name and exact nonshared field agree; all nine other given/surname matches use a different initial. No attributable school was found.",
        "Look for the original enrollment statement and first OSS date in Box 400. A student code is not an employer."),
    9: ("John E Kenton", 400, "enlisted_reserve_corps", 1, 1, "John E. Kenton/John Kenton, contemporary press and author records",
        "The only matching given/surname record agrees on the initial and exact nonshared field. The original Reserve layout, rather than the ordinary card layout, supplies the date and civilian category.",
        "Read the civilian-work statement in Box 400 and find a dated masthead, byline or publisher with corroborating identifiers before selecting any one occupation."),
    10: ("Peter F Kenton", 400, "enlistment", 1, 1, "Peter F. Kenton/Peter Kenton, 1940–1944 educational and wartime discovery",
        "The sole given/surname hit agrees on the initial and exact nonshared field. School-catalog discovery does not identify an institution.",
        "Find the original school and first OSS date in Box 400; do not attach later exact-name education-directory hits."),
    12: ("Alexander Kenyhercz", 400, "conflict", 0, 0, "Alexander Kenyhercz/Kenyherc/Kényhercz and Sándor as an unverified search alias",
        "The exact field hit has a substantively different name and there is no verbatim given/surname Army hit. Modern same-surname work results are outside the period.",
        "Transcribe the signed name and any documented alias in Box 400, then compare branch or prior work. Do not change the index spelling."),
    14: ("Robert F Keough", 400, "enlisted_reserve_corps", 4, 10, "Robert F. Keough/Robert Keough, 1940–1942 directory and press discovery",
        "Four Army names agree with F.; the exact field match is one Reserve record. No independent corroborator separates these comparable names.",
        "Check the full F., birth year or prior unit in Box 400 before attaching the Reserve card’s coded occupation."),
    15: ("Atlee C Kepler", 400, "enlistment", 1, 1, "Atlee C. Kepler/Atlee Kepler, wartime enrollment and Hagerstown institutional chronology",
        "The distinctive initialized name and exact nonshared field agree. Hagerstown’s official chronology opens the institution in 1946 and records an Atlee C. Kepler dean appointment in 1953; neither date supplies his wartime school or an employer before OSS.",
        "Look for the school named at Army entry and the first OSS orders in Box 400. Keep Hagerstown out of the pre-OSS employer field."),
    16: ("Ross J Kepler", 400, "enlistment", 1, 2, "Ross J. Kepler/Ross Kepler, wartime author, reporter, editor and newspaper discovery",
        "The exact nonshared field agrees with the initialized name and the only other given/surname Army entry has a different initial. Discovery did not identify a period publisher.",
        "Seek the signed workplace and dates in Box 400. The category does not select writing, editing or reporting individually."),
    20: ("Gabriel T Kerekes", 401, "enlistment", 1, 2, "Gabriel T. Kerekes/Gabriel Kerekes/Kerekeš, institutional and professional record discovery",
        "Only one Army entry agrees with T. and the exact nonshared field. The other omits the initial and lacks the field match. Foreign and modern name hits are not this identity.",
        "Find the specific occupation, location and first OSS date in Box 401. The code describes a residual professional category, not a named profession."),
    24: ("Glenn W Kermode", 401, "short", 1, 1, "Glenn W. Kermode/Glen Kermode, Army lieutenant and historical archival discovery",
        "The official name and second lieutenant grade are clear. The shorter printed field has no zero-prefix diagnostic hit; the lone W. Army name is not independently linked to this officer.",
        "Read the original branch, officer-field label and first orders in Box 401. Do not infer a civilian employer or fill the field from a name-only record."),
    25: ("Arthur S Kern", 401, "conflict", 1, 12, "Arthur S. Kern, colonel, pre-1945 Army appointment and archival discovery",
        "The exact nonshared field points to a substantively different Army name. A separate Army name has the printed initial but no private-field match. Neither establishes this indexed colonel’s earlier career.",
        "Compare the signed full name, officer designation and commission in Box 401; check whether the number is attached to the colonel or a different filing."),
    26: ("Harry R Kern Jr.", 401, "short", 2, 16, "Harry R. Kern Jr./Harry Kern, wartime newsroom and Newsweek discovery",
        "The zero-prefix diagnostic returns no match. Two Army entries agree with R. without independently identifying the indexed Junior. Time’s coverage of a Harry Kern working for Newsweek during the occupation of Japan is postwar and does not establish either the indexed identity or a pre-OSS job.",
        "Check the signed suffix, branch or first assignment and civilian employer in Box 401 before attaching a journalist’s career."),
    29: ("William Kerner", 401, "enlistment", 0, 7, "William Kerner, wartime education and archive discovery",
        "The exact field is a lead, but the index gives no middle initial and seven Army entries have this given name and surname. A common uninitialized name is insufficient to credit a student status.",
        "Check the signed middle name and enrollment or unit from the Box 401 original before accepting the Army match."),
    31: ("Fred K Kerpen", 401, "enlistment", 1, 1, "Fred K. Kerpen/Frederick Kerpen, historical athletic and employment discovery",
        "The sole Army given/surname record agrees on the initial and exact nonshared field. No dated sports appointment shows which role or organization this category refers to.",
        "Check Box 401 for a named club, employer, school or specific sport and establish the first OSS date separately."),
    33: ("Yveline Kerr", 401, "no_field", 0, 0, "Yveline Kerr, education, language work and 1947 Michigan State College minutes",
        "The Michigan State College minutes name an English instructor in January 1947. This is a dated postwar identity lead, not evidence of employment before OSS; the index has no corroborating identifier.",
        "Read the signed name, first hiring office and prior work in Box 401, then cross-check institutional personnel records only if the timeline overlaps."),
    38: ("Robert W Kerwin", 401, "enlisted_reserve_corps", 1, 4, "Robert W. Kerwin/Robert Kerwin, Army Reserve and historical education discovery",
        "The only W. Army entry matches the protected field, but no separate document verifies the person behind the Reserve card or dates first OSS service.",
        "Compare the original civilian declaration, full middle name and entry chronology in Box 401 before crediting the Reserve category."),
    39: ("John T Kesler", 401, "enlistment", 1, 11, "John T. Kesler/John Kesler, wartime Army and trade records",
        "The exact nonshared field and T. agree; the ten other Army entries use a different initial. Indexed Army sergeant grade supports the branch but is not necessarily the grade on the earlier record.",
        "Look in Box 401 for the sales employer or field and keep the civilian work separate from his Army grade."),
    40: ("Robert L Kessel", 401, "enlisted_reserve_corps", 1, 6, "Robert L. Kessel/Robert Kessel, wartime Army and period work discovery",
        "The Reserve hit is the sole L. in the Army census, but no independent work or service record corroborates its attribution. The category is not used as a job without that check.",
        "Compare the signed L., first unit and civilian-work declaration in Box 401."),
    45: ("Victor Kessler", 402, "enlisted_reserve_corps", 0, 4, "Victor Kessler, WWII Yiddish theater, New York employment and Army discovery",
        "Four Army given/surname records and no printed initial leave unresolved alternatives. Cultural and theatrical mentions cannot substantiate the field-matched Reserve card or a workplace.",
        "Pull Box 402 for the signed full name and first OSS office. Keep any theater or Army occupation claim separate until corroborated."),
}

# Raw dates and codes are pinned to the reviewed extract; dates are the
# recording dates, not necessarily start/end dates or the last job held.
ROLES = {
    2: ("090643", "992", 304, "Student", "student"),
    9: ("090942", "006", 170, "Author, editor, or reporter", "unknown"),
    10: ("290344", "992", 304, "Student", "student"),
    15: ("110942", "992", 304, "Student", "student"),
    16: ("060443", "006", 170, "Author, editor, or reporter", "unknown"),
    20: ("240443", "039", 171, "Professional occupation, not elsewhere classified", "unknown"),
    31: ("110343", "057", 171, "Athlete, sports instructor, or sports official", "unknown"),
    39: ("080442", "175", 171, "Salesperson", "unknown"),
}
SUPPLEMENTARY = {15:("hagerstown", HAGERSTOWN), 26:("time", TIME), 33:("michigan", MICHIGAN)}


def build(db, comparison, census, started, completed):
    expected = (ARMY_BULK_SHA256, ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"], comparison["source_records_scanned"]) != expected or (
        census["payload_sha256"], census["army_records_audited"]) != expected or census["source_page"] != 247:
        raise ValueError("Use the pinned page 247 comparisons and name census.")
    compared = {r["row"]:r for r in comparison["rows"] if r["page"] == 247}
    index, army, tech, codes = official()
    docs = [
        dict(index, key=P+"index", stable_url=index["stable_url"]+"#page=247", locator="Printed p. 247, Boxes 400–402"),
        dict(army, key=P+"army", locator="Pinned World War II Army date and civilian occupation fields; no protected fields reproduced"),
        dict(tech, key=P+"tech", locator="PDF images 44–46, ordinary enlistment and Reserve layouts"),
        dict(codes, key=P+"codes", locator="PDF images 170, 171 and 304, occupation and student categories"),
        source(P+"hagerstown", HAGERSTOWN, "College History Timeline", None, "Hagerstown Community College", None,
               "1946 opening and January 1953 appointment; postwar context only", B),
        source(P+"time", TIME, "The Press: The Squeeze", None, "Time", None,
               "Article body after site insert, postwar occupation of Japan; not a pre-OSS claim", C),
        source(P+"michigan", MICHIGAN, "Minutes of the Meeting of the State Board of Agriculture", None, "Michigan State University Archives", "1947-01-16",
               "PDF image 4, item 23; postwar context only", B),
    ]
    affiliations, claims, updates, attempts, decisions = [], [], [], [], []
    for row, (name, box, basis, initials, total, queries, detail, action) in CASES.items():
        src, pid, display, actual_box, prior = db.execute("""
            SELECT r.source_record_id,p.person_id,p.display_name,r.box_number,p.research_status
            FROM source_records r JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id)
            WHERE r.source_page=247 AND r.source_row_number=?
        """, (row,)).fetchone()
        counts = census["counts_by_printed_row"][str(row)]
        if (display, actual_box, prior, counts.get("middle_agrees", 0), sum(counts.values())) != (
            name, box, "not_started", initials, total
        ):
            raise ValueError(f"Indexed person, status, or name census changed on row {row}.")
        item = compared.get(row)
        if basis == "no_field":
            if item is not None:
                raise ValueError(f"Unexpected field match on row {row}.")
        elif (item["source_record_id"], item["person_id"], item["shared_identifier"], item["comparison_basis"]) != (
            src, pid, False, "seven_digit_zero_padded_lead" if basis == "short" else "exact_eight_digit"
        ):
            raise ValueError(f"Private comparison changed on row {row}.")
        hit = None
        if basis == "short" and item["matches"]:
            raise ValueError(f"Expected no padded match on row {row}.")
        if basis not in ("short", "no_field"):
            hit, = item["matches"]
            if basis == "conflict":
                if (hit["name_alignment"], hit["name_conflict_class"]) != ("name_conflict", "substantive_name_difference"):
                    raise ValueError(f"Expected a substantive name conflict on row {row}.")
            elif (hit["name_alignment"], hit["private_card_context"]["layout"]) != ("name_agrees", basis):
                raise ValueError(f"Matched name or card layout changed on row {row}.")
            cid, = db.execute("""
                SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
                AND json_extract(evidence_json,'$.source_record_id')=?
                AND json_extract(evidence_json,'$.bulk_record_ordinal')=?
                AND match_assessment='unreviewed'
            """, (pid, src, hit["record_ordinal"])).fetchone()
            decisions.append((cid, "accepted" if row in ROLES else "conflicting" if basis=="conflict" else "probable", detail))
        identity = ("high_confidence" if row in ROLES else "conflicting" if basis == "conflict"
                    else "probable" if hit or basis == "no_field" else "ambiguous")
        status = "occupation_only_found" if row in ROLES else "needs_identity_review"
        if row in ROLES:
            raw, code, image, label, relation = ROLES[row]
            if (hit["army_entry_date_code"], hit["civilian_occupation_code"]) != (raw, code):
                raise ValueError(f"Contemporaneous role changed on row {row}.")
            day = historical_entry_date(raw)
            earlier = day < "1942-06-13"
            confidence, publication = ("high", "published") if earlier else ("medium", "publish_qualified")
            layout = "Army Reserve entry" if basis == "enlisted_reserve_corps" else "Army entry"
            timing = ("The Army entry predates the formal creation of OSS." if earlier else
                      "The Army entry postdates OSS formation; the individual’s first OSS date remains unverified.")
            timing += " The code does not identify a named employer or school, a job duration, or a last civilian role."
            key = P+f"{row}-occupation"
            statement = f"The {layout} dated {day} records the civilian category: {label.lower()}."
            affiliations.append(dict(key=key, person_id=pid, occupation=label, role_title=label,
                relationship_type=relation, date_precision=f"Recorded {day}; duration unknown",
                pre_oss_temporal_basis="documented_prewar" if earlier else "temporal_relation_uncertain",
                identity_confidence=identity, claim_confidence=confidence, source_quality=A,
                publication_status=publication, research_notes=timing))
            claims.append(dict(key=key+"-claim", person_id=pid, affiliation_key=key, claim_type="occupation",
                claim_text=statement, evidence_paraphrase=statement, identity_match_assessment=detail, match_notes=detail,
                temporal_assessment=timing, claim_confidence=confidence, source_quality=A, publication_status=publication,
                sources=[dict(source_key=P+"index", support_type="context_only", locator_override=f"Printed p. 247, row {row}, Box {box}"),
                         dict(source_key=P+"army", locator_override=f"Dated {layout}, {day}"),
                         dict(source_key=P+"tech", support_type="context_only"),
                         dict(source_key=P+"codes", locator_override=f"PDF image {image}, category {code[0]}-{code[1:]}")]))
        else:
            timing = "No sufficiently corroborated, dated pre-OSS workplace was identified."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=detail,
            research_status=status, manual_review_required=True, archival_review_priority="medium" if row in ROLES else "high",
            next_action=action))
        inspection = " Opened context: "+SUPPLEMENTARY[row][1]+"." if row in SUPPLEMENTARY else ""
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
            attempt_number=1, started_at=started, completed_at=completed,
            query_text=f"Printed p. 247/{row}, Box {box}: {queries}; pinned Army record/name comparison when applicable.",
            query_variant_type="rank_field_or_dated_occupation_review", outcome="source_reviewed",
            sources_reviewed=(4 if row in ROLES else 2)+int(row in SUPPLEMENTARY),
            research_notes=detail+" "+timing+inspection,
            rejection_reasons="No employer, institution of study, or final pre-OSS role established." if row in ROLES else detail,
            next_action=action, research_agent_version=P+"v1"))
    return (dict(bundle_version=P+"v1", reviewer=REVIEWER, sources=[dict(d,access_date=DATE) for d in docs],
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts), decisions)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("database", "comparison", "name-census"):
        parser.add_argument("--"+option, type=Path, required=True)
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
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,bundle["bundle_version"]) for cid,decision,note in decisions)
