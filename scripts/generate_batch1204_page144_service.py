"""Check dated service and institutional histories for three page 144 filings."""
import argparse
from contextlib import closing
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, _card_context,
)
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1204-p144-service-"
OUT = ROOT / "research/evidence-page144-service_batch-1204_2026-12-01.json"
NASA = "https://www.nasa.gov/wp-content/uploads/2023/03/sp-4305.pdf#page=348"


def verify_feun(army_zip):
    """Inspect the literal name and entry date without returning a protected field."""
    digest, rows, count = hashlib.sha256(), [], 0
    with ZipFile(army_zip) as archive, archive.open(ARMY_BULK_MEMBER) as stream:
        for count, line in enumerate(stream, 1):
            digest.update(line)
            name = line[8:32]
            if name[:4] == b"FEUN" and b"SETO" in name:
                rows.append((name.rstrip(), line[41:47], _card_context(line)[0]))
    if (count,digest.hexdigest(),rows) != (
        ARMY_BULK_RECORDS,ARMY_BULK_SHA256,[(b"FEUN SETO G",b"250441","enlistment")]
    ):
        raise ValueError("Recheck the single initialized Feun entry, date and pinned payload.")


def build(db,army_zip,comparison,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review end must follow its beginning.")
    verify_feun(army_zip)
    feun, = [r for r in comparison["rows"] if r["page"]==144 and r["row"]==46]
    if (comparison["payload_sha256"],comparison["source_records_scanned"],feun["comparison_basis"],feun["matches"]) != (
        ARMY_BULK_SHA256,ARMY_BULK_RECORDS,"seven_digit_zero_padded_lead",[]
    ):
        raise ValueError("Recheck the protected field comparison. The current linkage is name and chronology only.")
    checked = db.execute("""
        SELECT s.source_row_number,s.rank_raw,a.source_adapter,a.outcome,a.sources_reviewed FROM source_records s
        JOIN person_source_links USING(source_record_id) JOIN research_attempts a USING(person_id)
        WHERE s.source_page=144 AND s.source_row_number IN (30,38,46) ORDER BY s.source_row_number
    """).fetchall()
    if checked!=[(30,None,"loc","no_result",0),(38,"Sgt.","loc","no_result",0),(46,None,"loc","no_result",0)]:
        raise ValueError("Recheck printed grade and previous discovery status.")
    index,army,*_ = official()
    documents = [
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=144",
             archival_identifier="RG 226, Entry A1-224, Box 233",
             locator="Printed p. 144, rows 30, 38 and 46"),
        dict(army,key=P+"army",locator="Unique literal name Seto G. Feun, 25 April 1941 Army entry; no exact field linkage asserted"),
        dict(source(P+"hansen",NASA,"Engineer in Charge: A History of the Langley Aeronautical Laboratory, 1917–1958",
                    "James R. Hansen","National Aeronautics and Space Administration","1987",
                    "Digital image 348 and footnote: Guidonia position, partisan command, July 1944 OSS contact and subsequent U.S. research assignment",C),
             archival_identifier="NASA SP-4305"),
        dict(source(P+"haer","https://tile.loc.gov/storage-services/master/pnp/habshaer/va/va1700/va1795/data/va1795data.pdf#page=12",
                    "NASA Langley Research Center, 8-Foot High Speed Wind Tunnel",
                    "Historic American Engineering Record","Library of Congress",None,
                    "Digital image 12, Ferri note; cites Hansen, not an independent identity link",A),
             archival_identifier="HAER VA-118"),
        source(P+"feun","https://www.caww2.org/profile16","Feun / Lem / Lem",
               None,"Chinese American WWII Veterans Recognition Project",None,
               "Seto G. Feun section only, Canton school and April 1941 Army entry; do not apply details from the other biographies",B),
        source(P+"fessler","https://smokejumpers.com/wp-content/uploads/2023/04/068_Smokejumper_Issue_069_July_2010.pdf#page=26",
               "Smokejumper, July 2010",None,"National Smokejumper Association","2010-07",
               "Digital image 26, Loren W. Fessler discussion and sergeant listing; firefighting dates require separate verification",C),
    ]
    organizations = [
        dict(supplied_organization(db,"us-army","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),key=P+"us-army"),
        dict(key=P+"guidonia",canonical_name="Italian aeronautical research center at Guidonia",
             historical_name="Italian aeronautical research center at Guidonia",aliases=["Galleria Ultrasuona, Guidonia"],
             organization_type="government aeronautical research facility",sector="academia_and_research",
             city="Guidonia",country="Italy",
             normalization_notes="Historical facility and tunnel identified by Hansen; keep separate from NASA, NACA, and any modern installation."),
        dict(key=P+"spartaco",canonical_name="Spartaco partisan brigade",historical_name="Spartaco",
             organization_type="Italian resistance formation",sector="military",country="Italy",
             normalization_notes="Brigade name from Hansen’s chronology. This is a wartime formation, not a civilian employer."),
        dict(key=P+"pui-ying",canonical_name="Pui Ying High School (Canton)",
             historical_name="Pui Ying High School",organization_type="secondary school",sector="academia_and_research",
             city="Canton (Guangzhou)",country="China",
             normalization_notes="Canton site named in the veterans’ profile. Do not merge with similarly named schools elsewhere."),
    ]
    cases = {
        30: ("Antonio Ferri",233,"in_progress",1,"probable","needs_identity_review",None,
             "NASA's history explicitly identifies an Antonio Ferri with OSS and details his Italian scientific work and rank. The original filing has no grade or comparable field and the Army literal census finds one same-name person. The HAER account repeats Hansen. The match to this exact filing, while strong as a candidate, is not independently confirmed.",
             "Box 233: verify the first signed Ferri order and grade, then compare the Italian career and dates. NACA was later and must not be counted as pre-OSS.",
             (),[
                 result("guidonia","Italian aeronautical research center at Guidonia",
                        "Aeronautical researcher in charge of Galleria Ultrasuona (probable identity match)",
                        "government_assignment","medium",C,"In charge before the 1943 change of government; start date unknown",
                        "documented_prewar",
                        "Hansen places the candidate Antonio Ferri in charge of the supersonic research facility at Guidonia before his 1943 entry into the Resistance.",
                        "The site is an earlier research institution, not evidence of a civilian employment contract or exact departure date.",
                        ("hansen",),("index","haer"),end="1943",location=("Guidonia",None,"Italy")),
                 result("spartaco","Spartaco","Partisan brigade organizer and commander (probable identity match)",
                        "military_assignment","medium",C,"Organized after the 1943 political and military upheaval; active at July 1944 OSS contact",
                        "strongly_date_bounded",
                        "Hansen reports that OSS contacted Ferri in July 1944 while the brigade he led was active in the Macerata area, followed by an agreement to work for the United States.",
                        "This is the closest documented preceding affiliation for the candidate; it is not a civilian employer and the formal OSS effective date is unknown.",
                        ("hansen",),("index","haer"),immediate=True,location=(None,"Macerata","Italy")),
             ]),
        38: ("Loren W Fessler",233,"in_progress",1,"high_confidence","requires_archival_review",None,
             "The National Smokejumper Association discussion gives the exact initialized name and sergeant’s OSS role, consistent with the index. The public Army exact-field and literal-name searches do not corroborate a prior employer. The article discusses later smokejumping; that career is not assumed to be pre-OSS.",
             "Box 233: request the Army entry and education/work history. Inspect the contemporary Thompson Falls newspaper before assigning a reported part-time instructor lead.",
             ("fessler",),[]),
        46: ("Seto G Feun",233,"in_progress",1,"high_confidence","requires_archival_review",None,
             "The distinctive complete initialized name occurs once in the pinned Army records. The veteran project independently gives April 25, 1941 as the Army entry, matching the named Army record. The seven-digit padded index comparison did not match, and the adjacent veterans’ biographies are not Feun’s account.",
             "Box 233: find signed first OSS records and earlier civilian affairs. Use the training and commission dates only after locating specific orders.",
             (),[
                 result("us-army","United States Army","Army service member","military_assignment","high",A,
                        "Army entry recorded 25 April 1941", "documented_prewar",
                        "The named Army record gives April 25, 1941; the veterans’ account independently reports the same day for Army active duty.",
                        "This supports pre-formation Army entry, not the last Army unit before OSS or an immediate handoff.",
                        ("army","feun"),("index",),start="1941-04-25"),
                 result("pui-ying","Pui Ying High School","Student","student","medium",B,
                        "Before later Michigan education and Army entry in 1941; enrollment dates unknown","documented_prewar",
                        "Feun’s veterans’ profile names Pui Ying High School in Canton as his earlier school, before education in Michigan.",
                        "The school is not a civilian employer. The Michigan institution and exact dates are not stated.",
                        ("feun",),("index","army"),location=("Canton (Guangzhou)",None,"China")),
             ]),
    }
    bundle = assemble(db,started,completed,documents,organizations,cases,prefix=P,page=144,
                      reviewer="Before OSS: dated military entry, education and documented chronology")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","army-zip","comparison"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,json.loads(args.comparison.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
