"""Recheck page 122 Army leads and document James B. Donovan’s civilian-to-OSS path."""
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

P = "b1211-p122-army-"
OUT = ROOT / "research/evidence-page122-army-and-donovan_batch-1211_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1211_page122_army.csv"
REVIEWER = "Before OSS: page 122 originals, Army layouts, and documentary chronology"
ACCEPTED = "accepted"

CASES = {
    1: Case("Henry R Donovan",193,"081242","475",prior_candidate_assessment=ACCEPTED),
    3: Case("James E Donovan",193,"081245","480",prior_candidate_assessment=ACCEPTED),
    4: Case("James R Donovan",193,"191142","594",prior_candidate_assessment=ACCEPTED),
    9: Case("John P Donovan Jr.",194,"220142","002",prior_candidate_assessment=ACCEPTED),
    12: Case("John E Dooley",194,"130445","097",alignment="name_conflict",prior_candidate_assessment="conflicting"),
    15: Case("Henry P Doran",194,"190743","992",occupation="Student",image=304,prior_candidate_assessment=ACCEPTED,
             extra="Of five literal Army given-and-family names, this is the only P. and none omits a middle marker. The July 1943 entry follows the verified May student-code instruction; no school is named."),
    17: Case("Guido D'Orazio",194,"071041","678",alignment="name_conflict",spacing_only=True,prior_candidate_assessment=ACCEPTED),
    20: Case("Phillip Dorfman",194,"300142","295",prior_candidate_assessment=ACCEPTED),
    21: Case("Frank Dorian",194,"121042","226",occupation="Cooks, except private family",image=172,prior_candidate_assessment=ACCEPTED,
             extra="One literal Army name and the nonshared field agree. The occupational group does not establish food service for a particular institution."),
    24: Case("William J Dorko",195,"310343","804",occupation="Occupations in canning and preserving of foods",image=173,
             prior_candidate_assessment=ACCEPTED,extra="Only one literal Army name, agreeing on J.; no cannery, plant or product is named."),
    31: Case("James L Dorr",195,"111041","700",prior_candidate_assessment=ACCEPTED),
    38: Case("George H Dorval",195,"280842","619",occupation="Occupations in manufacture of textiles, not elsewhere classified",image=173,
             prior_candidate_assessment=ACCEPTED,extra="One of four literal Army names gives H.; the other three have different middle markers. The group supplies no mill, specialty or exact employment dates."),
    40: Case("Gillman H Doss Jr.",195,"300643","992",occupation="Student",image=304,prior_candidate_assessment=ACCEPTED,
             extra="One literal Army name, with H. and Jr.; the June 1943 record follows the May instruction. Do not infer a school or actual enrollment from the code."),
    43: Case("Phillip G Dotzauer III",196,"130143","105",alignment="name_conflict",prior_candidate_assessment="probable"),
    45: Case("Victor I Doucet",196,"010741","819",occupation="Occupations in manufacture of textiles, not elsewhere classified",image=173,
             prior_candidate_assessment=ACCEPTED,extra="The sole initialized Army match is Victor I.; the neighboring Joseph E. Doucet original is separate. The category names no manufacturer."),
    46: Case("Ernest H Doucette",196,"021042","861",occupation="Occupations in manufacture of boots and shoes",image=173,
             prior_candidate_assessment=ACCEPTED,extra="Of seven literal Army names, one gives H.; the six alternatives have a different middle marker. No footwear employer is named."),
}

LITERAL = {
    1:("DONOVAN HENRY R",10,1), 3:("DONOVAN JAMES E",131,10), 4:("DONOVAN JAMES R",131,8), 9:("DONOVAN JOHN P JR",191,12),
    12:("DO LEY JOHN E",88,9), 15:("DORAN HENRY P",5,1), 17:("DORAZIO GUIDO",0,0), 20:("DORFMAN PHILLIP",2,0),
    21:("DORIAN FRANK",1,0), 24:("DORKO WILLIAM J",1,1), 31:("DORR JAMES L",9,3), 38:("DORVAL GEORGE H",4,1),
    40:("DOSS GILLMAN H JR",1,1), 43:("DOTZAUER PHILIP G TRD",0,0), 45:("DOUCET VICTOR I",1,1), 46:("DOUCETTE ERNEST H",7,1),
}

# Reassess the occupational inference without erasing the previous decision.
HOLDS = {
    1:("plausible","One of ten literal Army names records R. The exact nonshared field is a useful lead, but no inspected employer, locality, or dated assignment independently corroborates this Donovan.",
       "Check signed full R., earliest duty and a second dated locality or workplace before adopting a category."),
    3:("plausible","Ten of 131 literal James Donovan Army names give E. The applicable December 1945 entry is after OSS dissolution; its category cannot establish wartime or civilian work before OSS.",
       "Find signed full E. and independently corroborated duty before October 1945; do not transfer the later category."),
    4:("plausible","Eight of 131 literal Army James Donovan names give R. The Aquinas veteran list names a 1936 James R. Donovan, but no verified second identifier links that school name to this filing.",
       "Check full R., separate service and locality evidence, and a contemporary student register before attributing school or work."),
    9:("plausible","Twelve of 191 literal Army names give P.; six omit a middle marker. The junior suffix and common-name exact field are a lead but do not independently identify the locality or service history for this staff sergeant.",
       "Confirm signed full P. and the junior suffix together with a separate dated work, unit, or locality record."),
    12:("conflicting","The exact field retrieves Do Ley, not the indexed Dooley. Removing the space does not remove the spelling difference. Nine of 88 literal Dooley entries give E.; no independently corroborated signed spelling or work record was identified.",
       "Compare the signed surname and separate unit or locality against both records before accepting an assignment or employer."),
    17:("accepted","The Army form omits the index apostrophe and the nonshared field agrees. Retain that prior linkage as a punctuation variant, but without independently verified service or locality do not assign a pre-OSS occupation or alter the original.",
       "Find the signed name and first dated assignment, plus a separate workplace or locality, before adopting the work category."),
    20:("plausible","Two literal Army records give the same given and family names. The nonshared exact field is a lead but without a separate dated locality or unit do not attach a civilian work category. Isaiah S. Dorfman is separately documented.",
       "Find signed full name, a separate location or service record, and dated earlier work; keep the Isaiah and Phillip profiles separate."),
    31:("plausible","Three of nine literal Army names give L. The exact field supports follow-up, not the attribution of a specific aircraft employer or a broad work category without independent identification.",
       "Confirm the signed full L. and a dated earlier locality, role or unit from another source."),
    43:("probable","The index gives Phillip and the suffix III; the exact-field Army form gives Philip and TRD. The similar spellings and possible suffix expansion are compatible, but no signed spelling or independent earlier affiliation confirms it.",
       "Verify both spellings and suffix from a signed earlier or wartime record; obtain a separate dated locality or transcribed employer."),
}


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Review end must follow its start.")
    pending = select_gaps(db,page=122,limit=50)
    if pending["people_matching"] != 40 or not CASES.keys() | {2} <= {p["row_in_page"] for p in pending["people"]}:
        raise ValueError("Recheck the page 122 cohort; another record may have been reviewed.")
    bundle, decisions = build_exact_page(db,comparison=comparison,census=census,page=122,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date="2026-12-01",started=started,completed=completed,review_after_loc_discovery=True)
    rows = {r["row"]:r for r in comparison["rows"] if r["page"]==122 and r["row"] in CASES}
    for row,(name,full,initial) in LITERAL.items():
        item = rows[row]
        hit, = item["matches"]
        counts = census["counts_by_printed_row"][str(row)]
        key, stored = db.execute("""SELECT c.candidate_match_id,json_extract(c.evidence_json,'$.army_name')
            FROM candidate_matches c JOIN review_decisions d ON d.target_id=c.candidate_match_id
            WHERE c.person_id=? AND json_extract(c.evidence_json,'$.source_record_id')=?
            AND json_extract(c.evidence_json,'$.bulk_record_ordinal')=? AND c.match_assessment=?
            AND d.decision_version='batch-594-v1' AND d.decision=c.match_assessment
        """,(item["person_id"],item["source_record_id"],hit["record_ordinal"],CASES[row].prior_candidate_assessment)).fetchone()
        if (stored,sum(counts.values()),counts.get("middle_agrees",0)) != (name,full,initial):
            raise ValueError(f"Recheck the preserved original, counts and decision at 122/{row}.")
        if row not in HOLDS:
            continue
        assessment, reason, follow = HOLDS[row]
        pid = item["person_id"]
        update, = (u for u in bundle["person_updates"] if u["person_id"]==pid)
        attempt, = (u for u in bundle["research_attempts"] if u["person_id"]==pid)
        if any(a["person_id"]==pid for a in bundle["affiliations"]):
            raise ValueError("A held or conflicting match cannot transfer a role.")
        action = f"Box {CASES[row].box}: {follow}"
        update.update(identity_status="conflicting" if row==12 else "probable" if row==43 else "ambiguous",
                      research_status="conflicting_sources" if row==12 else "needs_identity_review",identity_evidence=reason,
                      manual_review_required=True,archival_review_priority="high",next_action=action)
        attempt.update(research_notes=reason,rejection_reasons=reason,next_action=action,
                       sources_reviewed=4 if row==4 else attempt["sources_reviewed"])
        decisions = [(k,assessment,reason) if k==key else (k,d,msg) for k,d,msg in decisions]

    current, = db.execute("SELECT rank_raw FROM source_records WHERE source_page=122 AND source_row_number=2").fetchone()
    prior = db.execute("""SELECT a.source_adapter,a.outcome,a.sources_reviewed FROM source_records s
        JOIN person_source_links USING(source_record_id) JOIN research_attempts a USING(person_id)
        WHERE s.source_page=122 AND s.source_row_number=2""").fetchall()
    if current!="Cmdr" or prior!=[("loc","candidate_found",0)]:
        raise ValueError("Recheck James B. Donovan’s indexed grade and prior discovery.")
    docs = [
        source(P+"aquinas","https://www.aquinasinstitute.com/apps/pages/our-veterans","In Memoriam: Our Veterans",
               "Aquinas Institute of Rochester","Aquinas Institute of Rochester",None,
               "Alumni veterans roster, James R. Donovan, class of 1936; unmatched context only",B),
        dict(source(P+"hoover","https://digitalcollections.hoover.org/objects/63369/james-b-donovan-papers",
               "James B. Donovan papers", "James B. Donovan", "Hoover Institution Library & Archives",None,
               "Collection overview dates associate general counsel, OSRD, 1942–1943, and general counsel, OSS, 1943–1945",B),
             archival_identifier="Hoover James B. Donovan papers; OAC ark:/13030/tf8s2006kw"),
        source(P+"hls","https://hls.harvard.edu/today/star-negotiator-law-school-event-highlights-james-b-donovan-alum-center-cold-war-drama/",
               "Star Negotiator: Law School event highlights James B. Donovan",None,"Harvard Law School", "2016-03",
               "Opening profile: class of 1940 and Navy commander. Interview describes civilian science office work followed by OSS legal duties",B),
        dict(source(P+"barrett","https://blackstonetoday.blogspot.com/2015/11/?version=19.1.0.28",
               "James B. Donovan, Before the ‘Bridge of Spies’", "John Q. Barrett", "The Jackson List / St. John’s University Legal Studies Research Paper, reproduced by Otherwise",
               "2015-11", "Early-career passages: Townley, Updike and Carter; 1942 civilian OSRD job; Navy commission and leave from OSRD to OSS in 1943",C),
             archival_identifier="St. John's Legal Studies Research Paper 15-0034, DOI 10.2139/ssrn.2702505"),
    ]
    orgs = [
        dict(supplied_organization(db,"hls","3d1888ab-d78e-5a6c-a6f9-b517448ae986","Harvard Law School"),key=P+"hls"),
        dict(key=P+"osrd",canonical_name="Office of Scientific Research and Development",historical_name="Office of Scientific Research and Development",
             organization_type="federal wartime research agency",sector="federal_government",city="Washington",state_or_region="District of Columbia",
             country="United States",normalization_notes="Historical U.S. agency in the Donovan papers; no modern successor assigned."),
        dict(key=P+"townley",canonical_name="Townley, Updike and Carter",historical_name="Townley, Updike and Carter",
             organization_type="law firm",sector="law",city="New York",state_or_region="New York",country="United States",
             normalization_notes="Name as reported for the early practice; do not silently merge the later firm or infer a successor."),
    ]
    cases = {2:("James B Donovan",193,"candidate_found",1,"high_confidence","verified_employer_found",["James Britt Donovan"],
        "The index prints James B. Donovan, Cmdr. Harvard Law School’s account independently gives that wartime Navy grade and the sequence of civilian OSRD followed by OSS counsel. Hoover preserves James B. Donovan’s records from both institutions. The separately indexed James E., James R. and William J. are not the same person.",
        "Box 193: verify the exact OSS appointment and Navy commission dates, first title and pay basis; corroborate the earlier private-law firm with a contemporary personnel or court record.",(),[
        result("osrd","Office of Scientific Research and Development","Associate general counsel (title in Hoover collection guide)","employment","high",B,
               "Civilian role 1942–1943; exact leave and commissioning dates unknown","explicit_immediate",
               "Hoover dates Donovan’s OSRD legal role to 1942–1943 and his OSS tenure from 1943; Barrett describes leaving the civilian agency for the OSS assignment on Navy commission.",
               "This is the last documented civilian government employer before the commissioned OSS assignment. Hoover uses associate general counsel and the Harvard interview says assistant; do not convert that difference into a dated promotion or imply termination instead of leave.",
               ("hoover","barrett","hls"),("index",),start="1942",end="1943",location=("Washington","District of Columbia","United States"),
               immediate=True,last=True,field="named"),
        result("townley","Townley, Updike and Carter","Lawyer in private practice","employment","medium",C,
               "Reported after law school and before the 1942 OSRD appointment; exact dates unknown","documented_prewar",
               "Barrett identifies Townley, Updike and Carter as Donovan’s early New York law firm before he moved to the civilian OSRD role.",
               "This is a scholarly career account, not an inspected payroll or contemporary directory. It is earlier private-sector work, not the agency from which he went to OSS.",
               ("barrett",),("index","hls","hoover"),field="named",location=("New York","New York","United States")),
        result("hls","Harvard Law School","Law student; class of 1940","student","high",B,
               "Graduated in 1940; exact attendance start unknown","documented_prewar",
               "Harvard Law School identifies James B. Donovan as a 1940 graduate.",
               "This education predates OSS formation. It does not identify a civilian employer or provide the dates of Donovan’s law practice.",
               ("hls",),("index",),end="1940",location=("Cambridge","Massachusetts","United States")),
    ])}
    documentary = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=122,reviewer=REVIEWER)
    for doc in documentary["sources"]:
        doc["access_date"] = "2026-12-01"
    for key in ("sources","affiliations","claims","person_updates","research_attempts"):
        bundle[key] += documentary[key]
    bundle["organizations"] = documentary["organizations"]
    return bundle, decisions


if __name__ == "__main__":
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
