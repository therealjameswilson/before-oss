"""Record the younger Goodhue Livingston's municipal and film work."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1190-p280-livingston-"
OUT = ROOT / "research/evidence-page280-livingston_batch-1190_2026-12-01.json"
INTERVIEW = "https://www.newyorker.com/magazine/1944/02/12/livingston"
RECORD = "https://www.govinfo.gov/content/pkg/GPO-CRECB-1987-pt6/pdf/GPO-CRECB-1987-pt6-2.pdf#page=110"


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx, *_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=280",
             archival_identifier="RG 226, Entry A1-224, Box 458",
             locator="Printed p. 280, row 13: Goodhue Livingston Jr., CIV"),
        source(P+"interview",INTERVIEW,"Livingston",None,"The New Yorker","1944-02-12",
               "Print p. 18; interview with the younger Livingston, Pathé job and 1937–42 Board of Health secretaryship",C),
        dict(source(P+"record",RECORD,"Goodhue Livingston: 90 Years of Achievement","Rep. George J. Hochbrueckner",
                    "Congressional Record, U.S. Government Publishing Office","1987-03-30",
                    "Printed p. 7327, PDF image 110; appointment in 1937, OSS entry in 1942, return to City Hall after service",C),
             archival_identifier="Congressional Record, vol. 133, p. 7327"),
    ]
    orgs = [
        dict(key=P+"board",canonical_name="New York City Board of Health",historical_name="Board of Health",
             organization_type="municipal health board",sector="state_or_local_government",
             city="New York",state_or_region="New York",country="United States",
             normalization_notes="The contemporary interview specifies the Board of Health; a later Congressional tribute describes the office using the wider City Health Department name."),
        dict(key=P+"pathe",canonical_name="Pathé (U.S. film operation, division unverified)",historical_name="Pathé",
             organization_type="film company",sector="journalism_and_media",country="United States",
             normalization_notes="The interview identifies the employing Pathé operation but not a specific legal entity or newsreel division. Do not merge into Pathé News or a modern successor without a period source."),
    ]
    cases = {13:(
        "Goodhue Livingston Jr.",458,"not_started",0,"high_confidence","verified_employer_found",None,
        "The contemporary interview names Goodhue Livingston Jr., distinguishing him from his architect father. The interview and Congressional tribute corroborate his 1937 municipal appointment, wartime service in South Africa and later City Hall return; the tribute explicitly dates his OSS entry to 1942.",
        "Box 458: check the signed 1942 effective transfer date, whether any separate federal assignment intervened, and the exact Pathé employing division. Do not attach the elder Livingston’s architectural work or the later executive secretary role to the pre-OSS period.",
        (),[
            result("board","Board of Health","Secretary to the Board of Health","government_assignment","high",C,
                   "1937–1942; the separate OSS entry is dated to 1942, without precise effective dates",
                   "strongly_date_bounded",
                   "A contemporary interview dates the New York City Board of Health secretaryship to 1937–1942. The Congressional tribute independently places the city appointment before Livingston's 1942 OSS service.",
                   "The accounts support the municipal role as the last documented affiliation. The mayoral appointment reported in the 1944 interview was after his return; no month of transition or intervening assignment is established.",
                   ("interview","record"),("index",),start="1937",end="1942",immediate=True,
                   location=("New York","New York","United States")),
            result("pathe","Pathé","Associate editor","employment","high",C,
                   "After the 1927 film expedition and before entering politics; exact dates unstated",
                   "documented_prewar",
                   "In the contemporary interview, Livingston credits his film work with leading to an associate-editor job at Pathé, which he left for politics.",
                   "The Congressional tribute corroborates earlier film and journalism work without naming Pathé. The employing division and exact contract dates are not established.",
                   ("interview",),("record","index"),field="named"),
        ]
    )}
    bundle = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=280,
                      reviewer="Before OSS: contemporary interview and congressional chronology")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
