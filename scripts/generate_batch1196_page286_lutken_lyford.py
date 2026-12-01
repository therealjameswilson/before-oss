"""Document the British V Force sequence and Richard Lyford's earlier studio work."""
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

P="b1196-p286-doc2-"
OUT=ROOT/"research/evidence-page286-lutken-lyford_batch-1196_2026-12-01.json"


def build(db,comparison,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS):
        raise ValueError("Use the pinned comparison.")
    a,b=(next(x for x in comparison["rows"] if (x["page"],x["row"])==(286,r)) for r in (19,25))
    h,=b["matches"]
    if (a["comparison_basis"],len(a["matches"]),b["comparison_basis"],b["shared_identifier"],h["name_alignment"],h["army_entry_date_code"])!=(
            "seven_digit_zero_padded_lead",0,"exact_eight_digit",False,"name_agrees","051241"):
        raise ValueError("Recheck Lutken's nonhit and Lyford's exact match.")
    index,army,*_=official()
    docs=[
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=286",
             archival_identifier="RG 226, Entry A1-224, Box 468",locator="Printed p. 286, rows 19 and 25; protected fields withheld"),
        dict(army,key=P+"lyford-army",locator="Army card for Richard H. Lyford, 5 December 1941; protected fields withheld"),
        source(P+"lutken-book","https://www.ubcpress.ca/a-thousand-places-left-behind","A Thousand Places Left Behind: publisher’s description",
               "Peter K. Lutken Jr., edited by E. R. Lutken","University Press of Mississippi; distributed by UBC Press","2023",
               "Publisher's overview of the memoir based on the subject's recorded interviews; 1941 Army, Coast Artillery, British V Force and OSS sequence",B),
        source(P+"lutken-armyhist","https://arsof-history.org/articles/pdf/v4n3_myitkyina_part_2.pdf#page=10",
               "A Special Forces Model: Detachment 101 in the Myitkyina Campaign, Part II","Troy J. Sacquety",
               "U.S. Army Special Operations Command History Office",None,"PDF image 10, photograph and report identify Capt. Peter K. Lutken's OSS role; identity and rank context only",A),
        source(P+"sae","https://saearchives.net/wp-content/uploads/2023/10/1942_Aug_the_record_Vol62_No3__.pdf#page=13",
               "The Record of Sigma Alpha Epsilon, August 1942","Sigma Alpha Epsilon","Sigma Alpha Epsilon Archives","1942-08",
               "PDF image 13, right column, Mississippi Theta: Lt. Peter K. Lutken Jr., ’41, at Fort Sheridan, Illinois",B),
        source(P+"sae-campus","https://www.greeks.msstate.edu/ifc-chapters","IFC Chapters",
               "Mississippi State University","Mississippi State University Fraternity & Sorority Life",None,
               "Sigma Alpha Epsilon chapter context; not a transcript or graduation roll",B),
        source(P+"asc","https://upload.wikimedia.org/wikipedia/commons/a/a8/American_cinematographer._%28Vol._24%2C_1943%29_%28IA_americancinemato24unse%29.pdf#page=158",
               "American Cinematographer, April 1943","American Society of Cinematographers","American Society of Cinematographers; archive scan","1943-04",
               "Printed p. 152, middle column: Richard Lyford Jr. moved from amateur filmmaking to Disney Studio and then Army photography",C),
        source(P+"amdb","https://www.amateurcinema.org/index.php/filmmaker/richard-h.-lyford","Richard H. Lyford",
               "Amateur Movie Database","Amateur Movie Database",None,
               "Full middle initial, Amateur Cinema League affiliation, 1930s films, and animation work at Walt Disney",B),
    ]
    orgs=[dict(supplied_organization(db,key,identifier,name),key=P+key) for key,identifier,name in (
         ("artillery","991cf5cd-e4da-5c68-8028-f4f57adb2086","United States Army Coast Artillery Corps"),
         ("vforce","b6a7166d-9e98-5448-adc0-a6015356676c","V Force"),
         ("disney","2ea94105-71c7-5971-9d2e-23dfe8097e3f","Walt Disney Studios"),
    )]
    orgs.extend([
        dict(key=P+"sae-org",canonical_name="Sigma Alpha Epsilon, Mississippi Theta",historical_name="Mississippi Theta",
             organization_type="collegiate fraternity chapter",sector="labor_nonprofit_and_religion",city="Starkville",
             state_or_region="Mississippi",country="United States",
             normalization_notes="Historical chapter at Mississippi State College. A fraternity class marker is not independent proof of graduation or employment."),
        dict(key=P+"acl",canonical_name="Amateur Cinema League",historical_name="Amateur Cinema League",
             organization_type="filmmaker association",sector="arts_and_culture",
             normalization_notes="Club affiliation, separate from paid animation or a studio employer."),
    ])
    cases={
        19:("Peter K Lutken Jr.",468,"not_started",0,"high_confidence","occupation_only_found",None,
            "The distinctive given name, K., and Junior suffix in the index agree with the memoir and 1942 fraternity register. The Army's independent official history names Peter K. Lutken with wartime OSS Detachment 101. Captain is a dated wartime rank, not a correction to the indexed major. The padded Army comparison returned no corroborating card.",
            "Box 468 and Detachment 101 records: verify the effective V Force departure, OSS appointment and its rank, and seek any pre-Army paid work. Later Harvard and business records do not belong to the pre-OSS period.",(),[
                result("vforce","British V Force","U.S. Army officer detailed to British V Force","military_assignment","high",B,
                       "After U.S. Coast Artillery and before transfer to OSS; effective dates not established","explicit_immediate",
                       "The publisher's account of Lutken's memoir explicitly sequences his British V Force assignment immediately before his U.S. OSS service.",
                       "The earlier and latter organizations are distinguished, but no transfer order establishes the exact date or payroll status. V Force was an Allied military assignment, not a private employer.",
                       ("lutken-book",),("index","lutken-armyhist"),immediate=True),
                result("artillery","Coast Artillery","U.S. Army Coast Artillery officer","military_assignment","high",B,
                       "U.S. Army entry in 1941; Coast Artillery before V Force","documented_prewar",
                       "The memoir synopsis states that Lutken joined the U.S. Army in 1941 and was assigned to Coast Artillery before the overseas V Force posting.",
                       "The contemporary fraternity register separately lists him as a lieutenant at Fort Sheridan in August 1942; it does not prove the date of transfer from Coast Artillery.",
                       ("lutken-book",),("sae",)),
                result("sae-org","Mississippi Theta","Fraternity member, class marker ’41","professional_affiliation","high",B,
                       "Class marker ’41 recorded in a 1942 roster","documented_prewar",
                       "Sigma Alpha Epsilon identifies Peter K. Lutken Jr. under its Mississippi Theta chapter with the class marker ’41.",
                       "This records a college-linked fraternity affiliation, not commencement, a degree, a paid role or the chapter initiation date.",
                       ("sae",),("sae-campus",),location=("Starkville","Mississippi","United States")),
            ]),
        25:("Richard H Lyford",468,"occupation_only_found",1,"high_confidence","verified_employer_found",["Richard Lyford Jr."],
            "The exact nonshared Army field matches the distinctive full literal name and initial printed by OSS. The film archive gives the same exact name, while the contemporary trade journal independently links the filmmaker and Disney employee to the U.S. Army's photographic service. The journal's Junior is an attested variant, not a correction to the index.",
            "Box 468 and Disney personnel records: verify exact dates and job title at the studio, first Army photography unit, and OSS transfer. The 1943 article does not date the first OSS assignment.",(),[
                result("disney","Disney Studio","Animator","employment","high",C,
                       "Before Army entry in December 1941; exact tenure unknown","documented_prewar",
                       "The April 1943 American Cinematographer places Lyford's professional work at Disney Studio after his amateur films and before Army photographic service. The film archive identifies him as an animator.",
                       "Disney is the last identifiable civilian employer before his Army work, not the immediate predecessor to OSS. The article sequences employers but does not date first or last studio pay.",
                       ("asc","amdb"),("lyford-army","index"),field="named",last=True),
                result("acl","Amateur Cinema League","Amateur filmmaker and club affiliate","professional_affiliation","high",B,
                       "Documented amateur film activity in the late 1930s","documented_prewar",
                       "The Amateur Movie Database identifies Richard H. Lyford with the Amateur Cinema League and documents his 1930s amateur films.",
                       "Amateur production and club affiliation are not salaried employment; no private studio or earlier employer is inferred.",
                       ("amdb",),("asc",)),
            ]),
    }
    bundle=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=286,
                    reviewer="Before OSS: institutional memoir and Army corroboration; contemporary film-industry chronology")
    for document in bundle["sources"]:
        document["access_date"]="2026-12-01"
    return bundle


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison"):
        p.add_argument("--"+flag,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(a.comparison.read_text()),a.started,a.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
