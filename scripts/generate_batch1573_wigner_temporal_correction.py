"""Reject a post-OSS intake category as pre-OSS evidence without deleting it."""
import argparse
from contextlib import closing
from datetime import datetime
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _verified_scan, historical_entry_date_for_review
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1433_box697_closeout import load_old
from scripts.generate_batch1464_box728_closeout import prior_item

DATE, P = "2026-12-12", "b1573-wigner-"
OUT = ROOT / f"research/evidence-wigner-temporal-correction_batch-1573_{DATE}.json"
OLD = "evidence-page503-wiener-to-wiley-review_batch-1013_2026-11-04.json"
IDENTITY = ("The privately compared field is unique and the indexed name agrees with the Army record. "
            "The card is dated October 1946, after the OSS was dissolved; it supports identification, "
            "but does not establish a wartime occupation or an earlier employer.")
TIMING = "Army intake on October 3, 1946 is after the October 1, 1945 abolition of the OSS."
NEXT = "Locate a signed OSS recruitment or assignment record and dated work history from before OSS."


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    match=db.execute("""
        SELECT source_record_id,person_id
        FROM source_records JOIN person_source_links USING(source_record_id)
        WHERE box_number=836 AND source_page=503 AND source_row_number=20
          AND display_name='Robert J Wigner' AND archive_location='230/86/43/03'
    """).fetchone()
    if match is None:
        raise ValueError("Original locator or filing changed.")
    all_targets, details=plan(db,503,503,False)
    info=details.get(match)
    if not info or (info["comparison_basis"],info["shared_identifier"])!=("exact_eight_digit",False):
        raise ValueError("The Army comparison no longer has an unshared exact field.")
    targets={k:[r for r in rows if (r.source_record_id,r.person_id)==match] for k,rows in all_targets.items()}
    cards=_verified_scan(archive,{k:v for k,v in targets.items() if v},ARMY_BULK_SHA256)[0]
    if [(c.alignment,historical_entry_date_for_review(c.entry_date_code),c.occupation_code,c.card_layout)
        for c in cards] != [("name_agrees","1946-10-03","137","enlistment")]:
        raise ValueError("The pinned post-OSS observation changed.")

    idx,army,tech,codes=official()
    documents=[
        dict(idx,key=P+"index",archival_identifier="RG 226, Entry A1-224, Box 836",
             locator="Printed p. 503 row 20; protected field withheld."),
        dict(army,key=P+"army",locator="October 3, 1946 Army card; protected field withheld."),
        dict(tech,key=P+"tech",locator="Army enlistment record layout for event date."),
        dict(codes,key=P+"codes",locator="Historical civilian occupation, code 1-37."),
        source(P+"timeline","https://www.archives.gov/research/military/ww2/oss/timeline",
            "OSS Timeline",None,"National Archives and Records Administration",None,
            "October 1, 1945: effective date of abolition of OSS.",A),
    ]
    b=assemble(db,started,completed,documents,[],{
        20:("Robert J Wigner",836,"occupation_only_found",1,"confirmed","requires_archival_review",
            None,IDENTITY,NEXT,("army","tech","codes","timeline"),[]),
    },page=503,prefix=P,access_date=DATE,reviewer="Before OSS: targeted post-OSS date correction")
    b["person_updates"][0]["archival_review_priority"]="high"
    b["research_attempts"][0].update(query_variant_type="post_oss_temporal_recheck",
        query_text="Robert J Wigner: printed p. 503 row 20; exact protected comparison and OSS abolition date.",
        candidate_sources_rejected=1,rejection_reasons=IDENTITY)
    old=[load_old(OLD)]
    legacy=prior_item(old,"affiliations","robert-j-wigner-army-occupation-b1013")
    b["affiliations"].append(dict(legacy,end_date=None,publication_status="rejected",
        pre_oss_temporal_basis="temporal_relation_uncertain",date_precision=TIMING,research_notes=IDENTITY))
    for key,statement,status in (
        ("robert-j-wigner-army-identity-b1013",
         "The indexed Robert J. Wigner matches a postwar Army enlistment record; it does not document pre-OSS work.","published"),
        ("robert-j-wigner-army-occupation-claim-b1013",
         "The stenographer or typist code appears on a post-OSS card and is rejected as evidence of earlier civilian work.","rejected"),
    ):
        old_claim=prior_item(old,"claims",key)
        b["claims"].append(dict(old_claim,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
            identity_match_assessment=IDENTITY,match_notes=IDENTITY,temporal_assessment=TIMING,
            publication_status=status,sources=[dict(source_key=P+k)
                for k in ("index","army","timeline")+(("codes",) if status=="rejected" else ())]))
    return EvidenceBundle.model_validate(b)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    args.output.write_text(bundle.model_dump_json(exclude_none=True,indent=2)+"\n",encoding="utf-8")
