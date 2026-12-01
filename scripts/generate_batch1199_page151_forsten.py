"""Record the independently dated civilian postings without assuming an OSS handoff."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1199-p151-forsten-"
OUT = ROOT / "research/evidence-page151-forsten_batch-1199_2026-12-01.json"
MEMOIR = "https://afsa.org/sites/default/files/fsj-1995-09-september_0.pdf#page=29"
STATE = "https://2001-2009.state.gov/documents/organization/83418.pdf#page=47"


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx, *_ = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=151",
             archival_identifier="RG 226, Entry A1-224, Box 244", locator="Printed p. 151, row 34, Weikko A. Forsten"),
        source(P+"caracas", "https://afsa.org/sites/default/files/fsj-1940-10-october_0.pdf#page=62",
               "The American Foreign Service Journal, October 1940", None, "American Foreign Service Association",
               "1940-10", "Printed p. 596, October listing identifies Weikko A. Forsten in Caracas; location corroboration", C),
        source(P+"memoir", MEMOIR, "Wartime Foreign Service recollections: Caracas to Ankara",
               "Weikko Forsten", "The Foreign Service Journal / American Foreign Service Association",
               "1995-09", "Printed pp. 26–27, Forsten's account ends at his byline; departure June 21 and arrival July 28, 1942", C),
        source(P+"obit", "https://afsa.org/sites/default/files/fsj-1998-10-october_0.pdf#page=59",
               "Weikko A. Forsten: In Memory", None, "The Foreign Service Journal / American Foreign Service Association",
               "1998-10", "Printed p. 49; dates Caracas clerkship to 1940 and places the Ankara tour before Army Counter Intelligence Corps service", C),
        source(P+"state", STATE, "State Magazine, October 1998: Weikko A. Forsten career notice",
               None, "United States Department of State", "1998-10",
               "PDF image 47; identifies earlier Caracas clerk and Ankara code officer roles", B),
    ]
    orgs = [dict(supplied_organization(db, "state", "4d2fbb5f-218d-5445-b7b3-4c2fd22f0286",
                                      "United States Department of State"), key=P+"state")]
    case = {
        34: ("Weikko A Forsten", 244, "not_started", 0, "probable", "needs_identity_review", None,
             "The distinctive initialized name in the index agrees with the contemporary Caracas listing, State Department career notice, and separate participant account. The ungraded original has no protected field; the later mention of Army counterintelligence does not independently identify the OSS appointment.",
             "Box 244: compare original signed application and first OSS duty with dated State personnel and Army records; do not infer a direct transfer or publish the adjacent Basel account as his.",
             (), [
                 result("state", "Foreign Service", "Foreign Service clerk in Caracas (probable match)",
                        "employment", "medium", B, "Began in 1940; reports leaving Caracas June 21, 1942",
                        "documented_prewar",
                        "A State Department notice and the Foreign Service Journal identify Weikko A. Forsten as a clerk in Caracas. The October 1940 issue contemporaneously places him there, and his own account dates his 1942 departure.",
                        "This is an earlier dated civilian appointment for the probable match. It does not establish the last civilian role or how he entered OSS.",
                        ("obit", "state", "memoir"), ("caracas", "index"), start="1940", end="1942-06-21",
                        field="named", location=("Caracas", None, "Venezuela")),
                 result("state", "Foreign Service", "Foreign Service code officer in Ankara (probable match)",
                        "employment", "medium", B, "Arrived July 28, 1942; exact appointment and end dates unknown",
                        "temporal_relation_uncertain",
                        "Forsten dates his 1942 transfer from Caracas to Ankara. The State Department identifies him as a code officer there, and the Foreign Service Journal places the tour before his wartime Army service.",
                        "The Ankara tour is documented, but no inspected record dates his first OSS appointment or shows an immediate transfer. The adjacent 1942 Basel account is by Janice Plowman.",
                        ("memoir", "state", "obit"), ("index",), start="1942-07", field="named",
                        location=("Ankara", None, "Turkey")),
             ]),
    }
    bundle = assemble(db, started, completed, docs, orgs, case, prefix=P, page=151,
                      reviewer="Before OSS: contemporaneous Foreign Service listing, firsthand transfer chronology and official career notice")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    bundle["research_attempts"][0].update(
        query_text="Weikko A. Forsten / Weikko Forsten / Forsten, Weikko; 1940 Caracas, 1942 Ankara, State personnel, Army counterintelligence and OSS filing.",
        rejection_reasons="No separate OSS appointment or signed protected field links the biographies conclusively. The 1995 layout separates Forsten’s Ankara account from Janice Plowman’s Basel account.",
    )
    return bundle


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database", type=Path, required=True)
    p.add_argument("--started", required=True)
    p.add_argument("--completed", required=True)
    args = p.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        bundle = build(db, args.started, args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
