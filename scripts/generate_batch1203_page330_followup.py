"""Review the five remaining search-only dispositions on printed page 330."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1203-p330-"
OUT = ROOT / "research/evidence-page330-followup_batch-1203_2026-12-01.json"
I, R = "needs_identity_review", "requires_archival_review"
CASES = {
    24: ("Charlotte Morrill", "SP-5", {}, I, "Charlotte Morrill / Charlotte Holbrook Morrill; prewar occupational discovery and institutional issues",
         "The official index gives an SP-5 grade, not a specific job. UW–Stevens Point names a Charlotte (Holbrook) Morrill as a later educational administrator; its dates do not connect that career to the wartime filer. The literal Army name search has no hit.",
         "Check the signed full name and earliest civilian appointment; require a separate locale or prior employer before applying the Wisconsin lead.", ("grades","uw")),
    26: ("Ethel V Morris", None, {}, R, "Ethel V. Morris / Ethel Morris; city directories, exact OSS and civil appointment searches",
         "The original gives no branch, grade or comparable Army field. No literal Army name or directly linked wartime appointment was found. Similar-name family and regional listings do not establish work, identity or wartime dates.",
         "Read the signed full V. and first appointment; find a matching locality before attributing a directory occupation.", ()),
    27: ("Jacquelyn P Morris", "Caf-5", {}, R, "Jacquelyn P. Morris / Jacqueline P. Morris / Jacquelyn Morris; wartime civilian appointments and historical newspaper discovery",
         "No literal Army match. The contemporary civilian grade framework identifies CAF as a classification family, not a named position or employer. Different first-name spellings in search discovery are not signed variants.",
         "Verify the initial and spelling against the signed appointment, document the unit and locality, and seek a dated preceding workplace.", ("grades",)),
    40: ("Elbie E Morrison", "Sgt", {}, R, "Elbie E. Morrison / Elbie Morrison / Elby Morrison; Army and period-publication discovery",
         "The printed sergeant grade is legible. Neither the exact protected field nor the literal Army name returns a match in the pinned file. Neighboring OCR terms and alternate given names do not justify correcting the name or assigning service dates.",
         "Compare the original service paperwork to the printed field, signed given name and complete E.; identify branch, initial unit and earlier occupation.", ()),
    41: ("Frances C Morrison", "Caf-3", {"middle_absent":1,"middle_differs":1}, I,
         "Frances C. Morrison / Frances Morrison; wartime office and historical directory discovery",
         "Two literal Army results omit or disagree on C. A 1956–57 Statesville directory lists a same-initialed student; it is more than a decade after OSS and has no independent wartime bridge. The printed CAF-3 is a grade, not a person-specific occupation.",
         "Recover the signed middle name, hiring office and a corroborated early locality before using either a directory or an Army lead.", ("grades","statesville")),
}


def build(db, comparison, census, started, completed):
    pin = (ARMY_BULK_SHA256, ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    ) != (*pin,330) or datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Use the pinned page 330 comparison and census.")
    cohort = select_gaps(db, page=330, limit=10)
    if {p["row_in_page"] for p in cohort["people"]} != CASES.keys() or cohort["people_matching"] != len(CASES):
        raise ValueError("Recheck the five page 330 source-inspection gaps.")
    printed = dict(db.execute("""
        SELECT source_row_number,rank_raw FROM source_records WHERE source_page=330
    """))
    fields = [r for r in comparison["rows"] if r["page"] == 330 and r["row"] in CASES]
    item, = fields
    if item["row"] != 40 or item["comparison_basis"] != "exact_eight_digit" or item["matches"]:
        raise ValueError("Recheck the printed protected-field coverage on page 330.")
    index, army, *_ = official()
    docs = [
        dict(index, key=P+"index", stable_url=index["stable_url"]+"#page=330",
             archival_identifier="RG 226, Entry A1-224, Box 539", locator="Printed p.330, rows 24, 26, 27, 40, 41"),
        dict(army, key=P+"army", locator="Pinned full literal-name census; one applicable exact-field comparison returned no match"),
        source(P+"grades", "https://www.govinfo.gov/content/pkg/FR-1942-05-27/pdf/FR-1942-05-27.pdf#page=4",
               "Federal Register, May 27, 1942", "Division of the Federal Register",
               "Government Publishing Office", "1942-05-27",
               "Printed page 3916, grade table and Classification Act reference; grade framework only, not OSS appointments", A),
        source(P+"uw", "https://epapers.uwsp.edu/Archives/Optimized/Alumni%20Publications/1987%20Fall%20Pointer%20Alumnus.pdf#page=17",
               "UW-SP honors outstanding practitioners", None, "University of Wisconsin–Stevens Point, Pointer Alumnus",
               "1987", "PDF image 17: names Charlotte (Holbrook) Morrill and postwar school career; candidate exclusion only", B),
        source(P+"statesville", "https://ldsgenealogy.com/NC/books/Millers-Statesville-NC-City-Directory-1956-1957-part-24.htm",
               "Miller’s Statesville city directory, 1956–1957", None, "Miller directory; scanned directory transcription",
               "1956", "Part 24, Frances C. Morrison listing; postwar student lead only; omit residential fields", C),
    ]
    outcomes = {}
    for row,(name,rank,literal,status,_,match,action,refs) in CASES.items():
        if printed[row] != rank or census["counts_by_printed_row"][str(row)] != literal:
            raise ValueError(f"Recheck the literal name census and rank at 330/{row}.")
        outcomes[row] = (name,539,"no_reliable_result_after_protocol",2,"ambiguous" if status==I else "unresolved",
                         status,None,match,"Box 539: "+action,("army",)+refs,[])
    bundle = assemble(db,started,completed,docs,[],outcomes,prefix=P,page=330,
        reviewer="Before OSS: five page 330 search-only cases reopened with direct source checks")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    for update, attempt in zip(bundle["person_updates"],bundle["research_attempts"],strict=True):
        row = int(attempt["key"].rsplit("-",1)[1])
        attempt.update(query_text=f"Printed p. 330/{row}: {CASES[row][4]}; original and pinned Army comparison.",
                       rejection_reasons=CASES[row][5],query_variant_type="archival_and_identity_followup")
        update["archival_review_priority"] = "high"
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag, type=Path, required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag, required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                       args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
