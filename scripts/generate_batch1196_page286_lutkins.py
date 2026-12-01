"""Record LaRue Lutkins's explicit Army-to-OSS transfer and earlier Foreign Service posting."""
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
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1196-p286-lutkins-"
OUT = ROOT / "research/evidence-page286-lutkins_batch-1196_2026-12-01.json"
TRANSCRIPT = "https://tile.loc.gov/storage-services/service/mss/mfdip/2004/2004lut01/2004lut01.pdf"


def build(db, comparison, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    if (comparison["payload_sha256"], comparison["source_records_scanned"]) != (ARMY_BULK_SHA256, ARMY_BULK_RECORDS):
        raise ValueError("Use the pinned, protected Army comparison.")
    row, = [r for r in comparison["rows"] if (r["page"],r["row"]) == (286,21)]
    hit, = row["matches"]
    name, state = db.execute("""SELECT json_extract(evidence_json,'$.army_name'),match_assessment FROM candidate_matches
        WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=?
        AND json_extract(evidence_json,'$.bulk_record_ordinal')=?""",
        (row["person_id"],row["source_record_id"],hit["record_ordinal"])).fetchone()
    if (row["comparison_basis"],row["shared_identifier"],hit["name_conflict_class"],hit["army_entry_date_code"],
        hit["private_card_context"]["birth_year_code"],name,state) != (
            "exact_eight_digit", False, "spacing_or_punctuation_only", "220844", "19", "LUTKINS LA RUE R", "unreviewed"):
        raise ValueError("Recheck the exact field, literal spelling, date, and documentation.")

    index, army, *_ = official()
    docs = [
        dict(index, key=P+"index", stable_url=index["stable_url"]+"#page=286",
             archival_identifier="RG 226, Entry A1-224, Box 468", locator="Printed p. 286, row 21, Larue R. Lutkins (PFC)"),
        dict(army, key=P+"army", locator="Army entry, 22 August 1944; protected fields withheld. Literal spelling La Rue R."),
        dict(source(P+"interview", TRANSCRIPT+"#page=8", "Interview with LaRue R. Lutkins", "LaRue R. Lutkins, interviewed by Charles Stuart Kennedy",
                    "Association for Diplomatic Studies and Training; Library of Congress", "1990-10-18",
                    "PDF images 1–3 (education and Foreign Service), 7–9 (Army induction, Fort Belvoir and immediate OSS transfer)", B),
             archival_identifier="mfdipbib000726"),
        source(P+"journal", "https://afsa.org/sites/default/files/fsj-1942-03-march_0.pdf#page=39",
               "The Foreign Service Journal, March 1942", "American Foreign Service Association", "American Foreign Service Association",
               "1942-03", "Printed p. 157, new unclassified Foreign Service officers and career vice consuls, LaRue R. Lutkins", C),
        source(P+"labor", "https://fraser.stlouisfed.org/files/docs/publications/bls_mlr/bls_mlr_194208.pdf#page=33",
               "Monthly Labor Review, August 1942", "Bureau of Labor Statistics", "U.S. Department of Labor; FRASER",
               "1942-08", "Footnote credits a report by LaRue R. Lutkins, U.S. vice consul at Havana", A),
        source(P+"obit", "https://www.legacy.com/us/obituaries/washingtonpost/name/larue-lutkins-obituary?id=5976503",
               "LaRue Robbins Lutkins obituary", None, "The Washington Post", "2011-08",
               "Career paragraphs: full name, degrees, the 1942 Foreign Service, and 1944 military leave", C),
    ]
    orgs = [dict(supplied_organization(db, k, oid, name), key=P+k) for k,oid,name in (
        ("army-org","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
        ("state","c314d5ea-9204-56c2-99d7-97e3270e9b73","United States Department of State"),
        ("yale","918dedde-f9d1-5db1-8304-5c218a06b9b5","Yale University"),
    )]
    orgs.append(dict(key=P+"stmark",canonical_name="St. Mark’s School (Southborough)",historical_name="Saint Marks School",
                     organization_type="preparatory school",sector="academia_and_research",city="Southborough",
                     state_or_region="Massachusetts",country="United States",normalization_notes="The preparatory school in the interview, not an employing institution."))
    cases = {
        21: ("Larue R Lutkins",468,"not_started",0,"confirmed","occupation_only_found",["LaRue R. Lutkins","LaRue Robbins Lutkins","La Rue R. Lutkins"],
             "The exact nonshared protected field, distinctive name and initial, recollected 1944 induction and independently documented year agree. The Army spaces La Rue; the oral history uses LaRue and identifies his transfer to OSS in the first person. The early postings and full name are independently corroborated; the printed Larue is preserved.",
             "Box 468: compare the effective date and training unit with the direct transfer order. Preserve November or December 1944 as the narrator’s approximation; do not backdate his later Yale language training or infer an earlier private employer.",
             (), [
                 result("army-org","Army, Fort Belvoir","Army basic trainee","military_assignment","confirmed",B,
                        "Army entry in August 1944; transferred during training, recalled as November or December 1944","explicit_immediate",
                        "Lutkins recalled that OSS pulled him from Army basic training at Fort Belvoir after he applied, probably in November or December 1944.",
                        "He explicitly names the assignment from which he was selected. The Army card corroborates August 1944 induction, not the start day of basic training or the exact OSS transfer date.",
                        ("interview",),("army","index","obit"),location=("Fort Belvoir","Virginia","United States"),immediate=True),
                 result("state","State Department, Foreign Service","Foreign Service officer and vice consul","government_assignment","high",A,
                        "March 1942 to military leave in summer 1944","documented_prewar",
                        "Lutkins entered the Foreign Service in March 1942 and served in Havana and on the Isle of Pines before going on military leave in 1944. A 1942 federal publication credits him as vice consul at Havana.",
                        "Government assignment, distinct from the immediate military predecessor. Military leave is not treated as termination, and no separate private employer is asserted.",
                        ("interview","journal","labor","obit"),start="1942-03",end="1944",location=(None,None,"Cuba")),
                 result("yale","Yale","Undergraduate student","student","high",B,"Graduated in 1941","documented_prewar",
                        "Lutkins recalled that he graduated from Yale in 1941, before Foreign Service entry.",
                        "This is his earlier degree, not the later State Department language instruction and not university employment.",
                        ("interview","obit"),end="1941",location=("New Haven","Connecticut","United States")),
                 result("stmark","Saint Marks School","Preparatory-school student","student","high",B,"Graduated in 1937","documented_prewar",
                        "Lutkins recalled attending Saint Marks School in Southborough before Yale. His obituary records graduation in 1937.",
                        "Student attendance, not employment.",("interview","obit"),end="1937",location=("Southborough","Massachusetts","United States")),
             ]),
    }
    bundle = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=286,
                      reviewer="Before OSS: participant oral history, 1942 Foreign Service sources and protected Army comparison")
    for document in bundle["sources"]:
        document["access_date"] = "2026-12-01"
    bundle["research_attempts"][0]["query_text"] = ("LaRue R. Lutkins / La Rue R. Lutkins; OSS and exact protected Army comparison; "
        "Havana vice consul, 1942 Foreign Service, Fort Belvoir and pre-OSS duty chronology.")
    return bundle


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison"):
        p.add_argument("--"+flag,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a = p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,json.loads(a.comparison.read_text()),a.started,a.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
