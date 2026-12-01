"""Review the exact-field leads on p. 123 and Edward O. Downes's civilian work."""
import argparse
from contextlib import closing
import csv
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.army_page_review import Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1213-p123-army-"
DATE = "2026-12-01"
REVIEWER = "Before OSS: page 123 originals, Army layouts and Downes's media chronology"
OUT = ROOT / "research/evidence-page123-army-and-downes_batch-1213_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1213_page123_army.csv"

CASES = {
    9: Case("Robert E Doughty",196,"110942","999",alignment="name_conflict"),
    11: Case("Francis N Douglas",196,"070143","678"),
    13: Case("Gilbert W Douglas",196,"040643","448",alignment="surname_given_only"),
    21: Case("Jack H Douglass",196,"120543","152"),
    23: Case("William T Douglass",196,"120243","753"),
    24: Case("Photios C Doukas",196,"040742","688",occupation="Occupations in mechanical treatment of metals, not elsewhere classified",
             image=174,extra="One literal Army given-and-family name records C. The legacy category describes a group of metalworking jobs, not a specific occupation, workplace or firm."),
    25: Case("Spyridon Doukatas",196,"150543","993",alignment="name_conflict",shared_field=True),
    27: Case("George J Doundoulakis",196,"160943","992",preserve_status="requires_archival_review",prior_attempts=2,
             prior_candidate_assessment="accepted",extra="Retain the previous file review; no new finding."),
    28: Case("Helias J Doundoulakis",196,"160943","992",preserve_status="requires_archival_review",prior_attempts=2,
             prior_candidate_assessment="accepted",extra="Retain the previous file review; no new finding."),
    36: Case("Dave C Dowd",197,"230742","781",occupation="Mechanics and repairmen, motor vehicle",image=175,
             extra="The single literal Army name agrees with the printed C.; the codebook group does not name a repair shop or employer."),
    39: Case("Walter G Dowell",197,"030643","316",occupation="Farm hands, general farms",image=172,
             extra="Of five literal Army given-and-family names, only one gives G.; the other four have differing middle markers. The group gives neither farm name nor type of ownership."),
    40: Case("Michael E Dowgwill",197,"280143","935",alignment="name_conflict"),
    45: Case("Edward O Downes",197,"081242","097"),
}

LITERAL = {
    9:("HILLEN RUSSELL L",17,4,0), 11:("DOUGLAS FRANCIS N",11,1,0), 13:("DOUGLAS GILBERT",6,0,2),
    21:("DOUGLASS JACK H",10,5,0), 23:("DOUGLASS WILLIAM T",41,3,6), 24:("DOUKAS PHOTIOS C",1,1,0),
    25:("DUKSON STEVENS",0,0,0), 27:("DOUNDOULAKIS GEORGE J",1,1,0), 28:("DOUNDOULAKIS HELIAS J",1,1,0),
    36:("DOWD DAVE C",1,1,0), 39:("DOWELL WALTER G",5,1,0), 40:("DOWGWIL MICHAEL E",0,0,0),
    45:("DOWNES EDWARD O",5,1,0),
}

HOLDS = {
    9:("conflicting_sources","conflicting","rejected",
       "The nonshared protected field retrieves Russell L. Hillen, not Robert E. Doughty. Four of 17 literal Army Robert Doughty entries give E.; none of those alternatives is specifically linked to this filing.",
       "Compare the signed Doughty and Hillen records separately; seek another dated service or work record before moving evidence between them."),
    11:("needs_identity_review","ambiguous","plausible",
        "One of 11 literal Army Francis Douglas names gives N. The protected field is useful, but the review did not establish an independent link through a separately dated assignment or locality.",
        "Confirm the signed N. and find independently dated service, locality and work evidence before assigning a category."),
    13:("needs_identity_review","ambiguous","plausible",
        "The Army comparison omits the indexed W. Two of six literal Gilbert Douglas entries omit middle information, and none gives W. The exact protected field does not settle the missing detail.",
        "Compare the full middle name and a dated unit or locality from another record before attaching any civilian work history."),
    21:("needs_identity_review","ambiguous","plausible",
        "Five of ten literal Army Jack Douglass records give H. The nonshared exact field identifies a candidate but does not independently distinguish the work history from those alternatives.",
        "Confirm the full H. and an independent posting and locality; do not infer an employer from the Army category."),
    23:("needs_identity_review","ambiguous","plausible",
        "Three of 41 literal Army William Douglass records give T.; six omit a middle marker. The exact candidate has no independently corroborated earlier unit, occupation or locality in this review.",
        "Check full T., signed assignment and dated locality separately from same-name records."),
    25:("needs_identity_review","ambiguous","plausible",
        "The protected field occurs on three separate index lines. The Army entry names Stevens Dukson, also indexed separately, and does not name Spyridon Doukatas. Neither a spelling equivalence nor a person merge is established.",
        "Compare the three signed files and separately dated unit records before assigning any work or military history; do not combine the profiles."),
    40:("needs_identity_review","probable","probable",
        "The printed surname is Dowgwill; the Army record spells it Dowgwil with one final l. The initialized names and nonshared field suggest a match, but this is not punctuation-only and no signed spelling or independent work or unit record corroborates it.",
        "Check signed spelling and entry against an independent dated unit or employer record before assigning the Army category."),
}


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Review end must follow its start.")
    pending = select_gaps(db,page=123,limit=50)
    if pending["people_matching"] != 40 or not CASES.keys() - {27,28} <= {p["row_in_page"] for p in pending["people"]}:
        raise ValueError("Recheck the page 123 cohort.")
    bundle, decisions = build_exact_page(db,comparison=comparison,census=census,page=123,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True)
    rows = {r["row"]:r for r in comparison["rows"] if r["page"]==123 and r["row"] in CASES}
    companion = db.execute("""
        SELECT b.source_page,b.source_row_number,b.box_number,p.display_name
        FROM source_records a JOIN source_records b USING(serial_number_normalized)
        JOIN person_source_links l ON l.source_record_id=b.source_record_id JOIN person_entities p USING(person_id)
        WHERE a.source_page=123 AND a.source_row_number=25 AND b.source_record_id!=a.source_record_id
        ORDER BY b.source_page,b.source_row_number
    """).fetchall()
    if companion != [(126,46,203,"Stevens Dukson"),(234,33,379,"William Johnson")]:
        raise ValueError("Recheck the scope of the shared-field collision without exposing the field.")
    for row,(name,full,initial,omitted) in LITERAL.items():
        item = rows[row]
        hit, = item["matches"]
        counts = census["counts_by_printed_row"][str(row)]
        key, stored = db.execute("""SELECT candidate_match_id,json_extract(evidence_json,'$.army_name')
            FROM candidate_matches WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment=?
        """,(item["person_id"],item["source_record_id"],hit["record_ordinal"],CASES[row].prior_candidate_assessment)).fetchone()
        if (stored,sum(counts.values()),counts.get("middle_agrees",0),counts.get("middle_absent",0)) != (name,full,initial,omitted):
            raise ValueError(f"Recheck literal comparison at 123/{row}.")
        if row in (27,28):
            if not db.execute("SELECT 1 FROM research_attempts WHERE person_id=? AND sources_reviewed>0",
                              (item["person_id"],)).fetchone():
                raise ValueError("Check the earlier Doundoulakis source review.")
            decisions = [(k,d,n) for k,d,n in decisions if k != key]
        if row not in HOLDS:
            continue
        status, identity, assessment, reason, follow = HOLDS[row]
        pid = item["person_id"]
        update, = (u for u in bundle["person_updates"] if u["person_id"]==pid)
        attempt, = (u for u in bundle["research_attempts"] if u["person_id"]==pid)
        if any(a["person_id"]==pid for a in bundle["affiliations"]):
            raise ValueError("Do not assign an affiliation from a held match.")
        action = f"Box {CASES[row].box}: {follow}"
        update.update(identity_status=identity,research_status=status,identity_evidence=reason,
                      manual_review_required=True,archival_review_priority="high",next_action=action)
        attempt.update(research_notes=reason,rejection_reasons="No date, employer, or occupation transfers from the candidate alone.",
                       next_action=action)
        decisions = [(k,assessment,reason) if k==key else (k,d,msg) for k,d,msg in decisions]

    docs = [
        source(P+"purdy","https://etd.ohiolink.edu/acprod/odb_etd/ws/send_file/send?accession=osu1204660078&disposition=inline#page=75",
               "Edward Downes: A Life in Music and the Media","Christopher C. Purdy","The Ohio State University / OhioLINK", "2008",
               "Printed pp. 61–64; reprints the Transcript's Sept. 30, 1939 career introduction and preserves Downes's own account of the Boston job",C),
        dict(source(P+"met","https://archives.metopera.org/MetOperaSearch/record.jsp?dockey=0367718",
               "Isolde's Farewell? Young American Conductor's Debut; Flagstad's Art Continues to Grow","Edward Downes",
               "Boston Evening Transcript, transcribed by the Metropolitan Opera Archives","1940-04",
               "CID 128590, Review 1 for the April 1, 1940 performance; newspaper byline and review, exact issue date not supplied",C),
             archival_identifier="Metropolitan Opera Archives CID 128590, Review 1"),
        source(P+"cbc","https://www.worldradiohistory.com/CANADA/CBC-Times/1958/CBC-Times-1958-12-14.pdf#page=21",
               "CBC Times, December 14–20, 1958: Edward Downes's Metropolitan Opera broadcast appointment",None,
               "Canadian Broadcasting Corporation / World Radio History","1958-12",
               "Printed p. 21; program notice directly names his earlier New York Post, Boston Transcript and CBS-W67NY roles",B),
        source(P+"lat","https://www.latimes.com/archives/la-xpm-2001-dec-29-me-18897-story.html",
               "Edward Downes, 90; Musicologist, Critic, Opera Quizmaster",None,"Los Angeles Times","2001-12-29",
               "Career paragraphs corroborate Army service and the OSS briefing work; cited for identity, not earlier appointments",C),
    ]
    orgs = [
        dict(supplied_organization(db,"post","cfcc273d-e922-5a7a-9b47-7cefd2b11b8c","New York Post"),key=P+"post"),
        dict(key=P+"transcript",canonical_name="Boston Evening Transcript",historical_name="Boston Evening Transcript",
             organization_type="newspaper",sector="journalism_and_media",city="Boston",state_or_region="Massachusetts",
             country="United States",normalization_notes="The CBC guide shortens the newspaper name to Boston Transcript; distinct from the Boston Post."),
        dict(key=P+"w67ny",canonical_name="W67NY (Columbia Broadcasting System)",historical_name="W67NY",
             organization_type="FM radio station",sector="journalism_and_media",city="New York",state_or_region="New York",
             country="United States",normalization_notes="The CBC notice calls it CBS-W67NY. Preserve the station-level attribution; do not substitute a modern station."),
    ]
    cases = {45:("Edward O Downes",197,"candidate_found",1,"high_confidence","verified_employer_found",[],
        "The indexed Edward O. Downes is a sergeant, and the same initialized name and nonshared field agree with the separate Army entry. The Los Angeles Times identifies the former Boston and New York music journalist as an Army veteran who prepared OSS briefing books. The contemporary byline and the CBC notice align with Purdy's documented history. Donald C. Downes on the preceding line is a separate indexed person.",
        "Box 197: verify the date Downes left W67NY, any intervening civilian work or military posting, and the first dated OSS assignment. Do not treat the latest documented employer as necessarily the last.",
        ("army","tech","lat"),[
            result("post","The New York Post","Assistant in the music department","employment","high",C,
                   "Before autumn 1939; exact dates not established","documented_prewar",
                   "Downes worked under Samuel Chotzinoff in the New York Post music department before taking the Boston post in 1939.",
                   "The September 1939 newspaper introduction, transcribed by Purdy, describes this as an earlier job. The CBC account independently recalls it; the exact year of appointment is not established.",
                   ("purdy","cbc"),("index","lat"),location=("New York","New York","United States")),
            result("transcript","Boston Evening Transcript","Music critic","employment","high",B,
                   "Calendar years; a surviving review independently dates the work to April 1940","documented_prewar",
                   "The Boston Evening Transcript appointed Downes as its music critic in 1939. His signed coverage of the Metropolitan Opera's 1940 Boston visit survives.",
                   "CBC dates the appointment to 1939–1941. The interview, Downes's account and the surviving review establish the earlier role, not his final civilian job.",
                   ("purdy","met","cbc"),("index","lat"),start="1939",end="1941",location=("Boston","Massachusetts","United States")),
            result("w67ny","CBS-W67NY","Music commentator and assistant program manager","employment","high",B,
                   "Calendar years only; exact hiring and separation dates unknown","documented_prewar",
                   "The CBC program guide identifies Downes as a music commentator and assistant program manager at CBS station W67NY in 1941 and 1942.",
                   "The Army entry is dated December 1942. The broadcaster's year range establishes earlier work but not the final day at the station, any intervening employer, or the immediate OSS predecessor.",
                   ("cbc",),("army","index","lat"),start="1941",end="1942",location=("New York","New York","United States")),
        ])}
    documentary = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=123,reviewer=REVIEWER)
    for doc in documentary["sources"]:
        doc["access_date"] = DATE
    ignored = {rows[r]["person_id"] for r in (27,28,45)}
    for key in ("person_updates","research_attempts"):
        bundle[key] = [u for u in bundle[key] if u["person_id"] not in ignored]
    for key in ("sources","affiliations","claims","person_updates","research_attempts"):
        bundle[key] += documentary[key]
    bundle["organizations"] = documentary["organizations"]
    if len(decisions)!=11 or len(bundle["research_attempts"])!=11 or len(bundle["claims"])!=6:
        raise ValueError("Unexpected batch coverage.")
    return bundle, decisions


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer = csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,d,n,REVIEWER,bundle["bundle_version"]) for key,d,n in decisions)
