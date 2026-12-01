"""Save two dated directory findings for Stanbrough Fernald on page 144."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1204-p144-fernald-"
OUT = ROOT / "research/evidence-page144-fernald_batch-1204_2026-12-01.json"


def build(db,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review end must follow its start.")
    pid,rank = db.execute("""
        SELECT p.person_id,s.rank_raw FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=144 AND s.source_row_number=10
    """).fetchone()
    if rank!="Major" or db.execute("""
        SELECT attempt_number,source_adapter,outcome,sources_reviewed FROM research_attempts WHERE person_id=?
    """,(pid,)).fetchall()!=[(1,"loc","no_result",0)]:
        raise ValueError("Recheck the literal Army grade and prior discovery attempt.")
    idx, *_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=144",
             archival_identifier="RG 226, Entry A1-224, Box 232",locator="Printed p. 144, row 10, Stanbrough Fernald, Major"),
        source(P+"newton","https://ldsgenealogy.com/MA/books/Newton-Middlesex-County-Mass-city-directory-1941-part-31.htm",
               "Newton (Middlesex County, Massachusetts) city directory, 1941", "R. L. Polk & Co.",
               "R. L. Polk & Co.; searchable transcription", "1941",
               "Part 31, Fernald heading; Stanbrough line gives investment broker and Smith Barney Co (B). Other personal fields omitted.", C),
        source(P+"springfield","https://ldsgenealogy.com/MA/books/Springfield-West-Springfield-Chicopee-and-Longmeadow-directory-1924-part-51.htm",
               "Springfield, West Springfield, Chicopee and Longmeadow directory, 1924", "The Price & Lee Company",
               "The Price & Lee Company; searchable transcription", "1924",
               "Part 51, Fernald heading; Stanbrough line and separate publishers’ employment-bureau entry; omit street and personal fields.", C),
        source(P+"roster","https://upload.wikimedia.org/wikipedia/commons/8/8e/Roster_of_attendants_at_federal_military_training_camps%2C_1913-1916%3B_%28IA_rosterofattendan00milirich%29.pdf#page=60",
               "Roster of attendants at federal military training camps, 1913–1916", None,
               "Historic roster; Internet Archive scan", None,
               "PDF image 60, list names Stanbrough Fernald; identity context, not a later Army commission or OSS appointment", C),
        source(P+"rand","https://fraser.stlouisfed.org/title/rand-mcnally-bankers-directory-105/final-1941-edition-604221/content/fulltext/rmbd_194109_12_investmentbankersassoc",
               "Rand McNally Bankers Directory, Final 1941 Edition", "Rand McNally & Company",
               "Rand McNally & Company / Federal Reserve Bank of St. Louis, FRASER", "1941",
               "Investment Bankers Association listing, Massachusetts, Boston; corroborates firm name and office, not employment", C),
    ]
    orgs = [
        dict(supplied_organization(db,"smith-barney","1d3e2905-a071-5da0-9098-f2b718f3c49a","Smith, Barney & Co."),
             key=P+"smith-barney"),
        dict(key=P+"exchange",canonical_name="Fernald’s Exchange Inc.",historical_name="Fernald's Exchange Inc",
             organization_type="publishers’ employment bureau",sector="business_and_industry",
             city="Springfield",state_or_region="Massachusetts",country="United States",
             normalization_notes="The 1924 directory identifies the business as a publishers’ employment bureau. Do not merge it with a newspaper or infer ownership or a named publisher."),
    ]
    cases = {10:("Stanbrough Fernald",232,"in_progress",1,"high_confidence","documented_prewar_employer_found",None,
        "The OSS index gives Major Stanbrough Fernald. The unusual complete name independently occurs in a federal military-training roster and in both dated Massachusetts directories. There is no signed OSS appointment in these sources, so the match is high rather than confirmed.",
        "Box 232: check the first OSS orders and the end date of Boston work. Compare dated Army appointments and any intervening employer before designating a last or immediate affiliation.",
        (),[
            result("smith-barney","Smith Barney Co","Investment broker","employment","high",C,
                   "Listed in the 1941 city directory; actual work dates unknown","documented_prewar",
                   "The 1941 Newton directory lists Stanbrough Fernald as an investment broker with Smith Barney Co in Boston.",
                   "This is a dated directory listing. The trade directory corroborates the Boston office, not his individual employment dates; the first OSS assignment and exact departure date are unknown.",
                   ("newton",),("index","roster","rand"),field="named",location=("Boston","Massachusetts","United States")),
            result("exchange","Fernald's Exchange Inc","Listed with publishers’ employment bureau; title not stated",
                   "professional_affiliation","high",C,"Listed in the 1924 city directory; duration unknown","documented_prewar",
                   "The 1924 Springfield directory lists Stanbrough Fernald with Fernald’s Exchange Inc, separately described as a publishers’ employment bureau.",
                   "The directory does not give his position, the legal nature of his work, or the length of the association. No ownership or student institution is inferred.",
                   ("springfield",),("index","roster"),location=("Springfield","Massachusetts","United States")),
        ])}
    bundle = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=144,
                      reviewer="Before OSS: period directories and military name corroboration")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
