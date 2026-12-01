"""Keep contemporary Scout employment separate from an earlier military assignment."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1189-p279-doc-"
OUT = ROOT / "research/evidence-page279-documentary_batch-1189_2026-12-01.json"
SCOUT = "https://texashistory.unt.edu/ark:/67531/metapth1519616/m1/478/"
MEMORIAL = "https://www.asanet.org/wp-content/uploads/asa.01.1987.pdf#page=14"
AIR = ("https://tile.loc.gov/storage-services/master/gdc/gdcebookspublic/"
       "20/19/66/73/05/2019667305/2019667305.pdf")


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx, *_ = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=279",
             archival_identifier="RG 226, Entry A1-224, Box 456", locator="Printed p. 279, rows 17 and 29"),
        source(P+"scouts", SCOUT, "Annual Report of the Boy Scouts of America: 1941",
               "Boy Scouts of America", "University of North Texas Libraries, Portal to Texas History",
               "1942-03-30", "Printed p. 472; Research and Statistical Service staff list, assistant director", A),
        source(P+"memorial", MEMORIAL, "Ronald Lippitt (1914–1986)", None,
               "American Sociological Association, Footnotes", "1987-01",
               "Printed p. 14; biographical memorial, Scouts research and subsequent wartime service", B),
        source(P+"handbook", "https://link.springer.com/rwe/10.1007/978-3-319-49820-1_15-1",
               "Ronald Lippitt: The Master of Planned Change", "David B. Szabla",
               "Palgrave Handbook of Organizational Change Thinkers", "2017-03-20",
               "Career narrative; corroborates Scout research and names subsequent OSS service, but differs on exact Scout job title", C),
        source(P+"air-orders", AIR+"#page=112",
               "Circling the Earth: United States Plans for a Postwar Overseas Military Base System, 1942–1948",
               "Elliott V. Converse III", "Air University Press; Library of Congress digital copy", "2005-08",
               "Printed pp. 17, 75 and 96, especially notes 83 and 85: Air Transport Command planning, dated 1944 orders and report", C),
        source(P+"air-sequence", AIR+"#page=156",
               "Circling the Earth: United States Plans for a Postwar Overseas Military Base System, 1942–1948",
               "Elliott V. Converse III", "Air University Press; Library of Congress digital copy", "2005-08",
               "Printed pp. 106 and 140, note 23; cites 21 May 1945 Moffat memorandum for Alaska planning followed by assignment to OSS", C),
    ]
    known = {
        "bsa": ("af1e0ab7-21f4-51be-8a80-09dcf3121bc4", "Boy Scouts of America"),
        "atc": ("26be30f9-53da-550a-a044-1081e14d0d00", "U.S. Army Air Forces Air Transport Command"),
    }
    orgs = [dict(supplied_organization(db, key, *pair), key=P+key) for key, pair in known.items()]
    cases = {
        17: (
            "Ronald Lippitt", 456, "not_started", 0, "high_confidence", "documented_prewar_employer_found", None,
            "The 1941 Scout staff list and the American Sociological Association memorial independently identify Ronald Lippitt in the same organization's research service. The memorial follows that work with his wartime training service, consistent with the exact distinctive name in the OSS index. A later handbook independently names his OSS assignment. The personnel dossier remains unexamined.",
            "Box 456: obtain signed start and release orders; date any intervening federal service and compare the title on the original Scout appointment. Do not mark or date an immediate or last civilian employer from the 1941 list alone.",
            (), [result(
                "bsa", "Boy Scouts of America", "Assistant director, Research and Statistical Service",
                "employment", "high", A, "Named in the 1941 staff list; appointment and departure dates unverified",
                "documented_prewar",
                "The Boy Scouts of America's 1941 annual report lists Dr. Ronald Lippitt as an assistant director in its Research and Statistical Service.",
                "The 1987 memorial uses a more general research-director description. It corroborates the organization, not a promotion, exact entry date, or final role before OSS.",
                ("scouts",), ("memorial", "handbook", "index"), field="named")],
        ),
        29: (
            "Oliver J Lissitzyn", 456, "not_started", 0, "high_confidence", "occupation_only_found", None,
            "The Air University history matches the distinctive initialized name and captain rank and explicitly documents the OSS attachment. Its archival citations identify the same officer in dated Air Transport Command planning records.",
            "Box 456: seek the effective transfer order and check whether additional duty intervened. Review earlier personnel or professional records for a named civilian employer; publication and a law degree alone are not employment.",
            (), [result(
                "atc", "Air Transport Command", "Air Transport Command planning officer", "military_assignment",
                "high", C, "Dated 1944 planning records; then on OSS duty by 21 May 1945",
                "documented_prewar",
                "Air University historian Elliott V. Converse III identifies Captain Oliver J. Lissitzyn as an Air Transport Command planning officer and places that work before his assignment to OSS.",
                "The dated orders and memorandum fix the sequence but do not provide the OSS effective date or exclude intervening duty. This is a military assignment, not civilian employment.",
                ("air-orders", "air-sequence"), ("index",))],
        ),
    }
    bundle = assemble(db, started, completed, docs, orgs, cases, prefix=P,
                      reviewer="Before OSS: contemporary staff list and military archival citations", page=279)
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--started", required=True)
    parser.add_argument("--completed", required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle = build(db, args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
