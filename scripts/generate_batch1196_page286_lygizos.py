"""Keep Angelo Lygizos's first U.S. employer distinct from unnamed later work."""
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

P = "b1196-p286-lygizos-"
OUT = ROOT / "research/evidence-page286-lygizos_batch-1196_2026-12-01.json"


def build(db, comparison, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != (ARMY_BULK_SHA256,ARMY_BULK_RECORDS):
        raise ValueError("Use the verified, protected Army comparison.")
    row, = [r for r in comparison["rows"] if (r["page"],r["row"]) == (286,26)]
    hit, = row["matches"]
    name, = db.execute("""SELECT json_extract(evidence_json,'$.army_name') FROM candidate_matches
        WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=?
        AND json_extract(evidence_json,'$.bulk_record_ordinal')=?""",
        (row["person_id"],row["source_record_id"],hit["record_ordinal"])).fetchone()
    if (row["comparison_basis"],row["shared_identifier"],hit["name_alignment"],hit["army_entry_date_code"],
        hit["private_card_context"]["birth_year_code"],name) != (
            "exact_eight_digit",False,"name_agrees","270443","21","LYGIZOS ANGELO N"):
        raise ValueError("Recheck exact Army comparison, spelling, and date.")
    index,army,*_=official()
    docs=[
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=286",
             archival_identifier="RG 226, Entry A1-224, Box 468",locator="Printed p. 286, row 26; Angelo N. Lygizos, T 5"),
        dict(army,key=P+"army",locator="Army entry, 27 April 1943; protected fields withheld"),
        source(P+"life","https://www.dignitymemorial.com/obituaries/san-jose-ca/angelo-lygizos-5551324",
               "Angelo N. Lygizos obituary",None,"Lima Family Santa Clara Mortuary", "2013-05",
               "Biographical paragraphs on maritime work, first New York employer, later Holyoke job, and 1943 induction",C),
        source(P+"roster","https://ossog.info/balkans/greek_05.html","Greek Operational Group 5 roster",None,
               "Office of Strategic Services Operational Groups historical site",None,
               "Roster entry for T/5 Angelo N. Lygizos; independent identity evidence, not a first assignment date",C),
        dict(source(P+"ship","https://catalogs.marinersmuseum.org/object/CL10228","T.S.S. New York; Greek Line",
               "The Mariners’ Museum and Park","The Mariners’ Museum and Park",None,
               "Vessel history: name Nea Hellas from 1939 to 1954; lists the General Steam Navigation Co., Ltd. of Greece as owner",B),
             archival_identifier="The Mariners’ Museum, CL10228"),
        source(P+"oss-date","https://www.archives.gov/research/military/ww2/oss","Office of Strategic Services records overview",
               "National Archives and Records Administration","National Archives and Records Administration",None,
               "Agency history: OSS formed in June 1942, before the subject's documented 1943 induction",A),
    ]
    orgs=[dict(supplied_organization(db,"army-org","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),key=P+"army-org"),
          dict(key=P+"gavallas",canonical_name="Gavallas restaurant (New York City)",historical_name="Gavallas restaurant",
               organization_type="restaurant",sector="business_and_industry",city="New York",state_or_region="New York",
               country="United States",normalization_notes="Name as found in the obituary; legal entity, owner and address not established."),
          dict(key=P+"nea",canonical_name="Nea Hellas (passenger liner)",historical_name="Nea Hellas",
               organization_type="passenger vessel",sector="business_and_industry",
               normalization_notes="Vessel, not automatically a payroll employer. Museum identifies the operator/ownership context and period ship name separately from later New York.")]
    cases={26:("Angelo N Lygizos",468,"not_started",0,"high_confidence","documented_prewar_employer_found",None,
         "The exact nonshared protected field and initialized name accord with the Army record. Its birth year and 1943 entry agree with the obituary. The Greek operational group roster independently gives the same distinctive name, middle initial and technician grade as the printed OSS index.",
         "Box 468: recover the name of the Holyoke restaurant, first Camp Carson orders and effective OSS assignment. Check original maritime crew records for the employer of record and dates, and verify the historical spelling of the New York restaurant.",(),[
            result("gavallas","Gavallas restaurant","Restaurant employee; specific duties unknown","employment","high",C,
                   "After coming to New York at about age 18, before later Holyoke work","documented_prewar",
                   "The obituary identifies the Gavallas restaurant in New York City as Lygizos's first U.S. employer.",
                   "It explicitly names a later Holyoke restaurant job before Army entry, so Gavallas is not the last civilian employer or immediate pre-OSS role.",
                   ("life",),("army","roster"),field="named",location=("New York","New York","United States")),
            result(None,None,"Restaurant employee; specific duties unknown","employment","high",C,
                   "Until Army entry in April 1943","documented_prewar",
                   "The obituary records work at an unnamed restaurant in Holyoke until Lygizos was drafted in 1943.",
                   "Latest documented civilian work before induction, but the employer name, exact last day and restaurant position are not established.",
                   ("life",),("army","roster"),field="unnamed",last=True,location=("Holyoke","Massachusetts","United States")),
            result("nea","Nea Hellas","Deck boy","employment","high",C,
                   "At age 18, around 1939–40, before arrival and New York work","documented_prewar",
                   "Lygizos signed on as a deck boy aboard the Nea Hellas before arriving in New York, according to the obituary.",
                   "The maritime catalog confirms the vessel name and ownership context. It does not establish the specific employing entity on the individual's crew contract; this is a named vessel and an unnamed employer.",
                   ("life",),("ship","roster"),field="unnamed"),
            result("army-org","U.S. Army at Camp Carson","Basic trainee","military_assignment","medium",C,
                   "After entry in April 1943; before his documented 1944 OSS role","documented_prewar",
                   "The obituary reports Army basic training at Camp Carson and volunteering for OSS during training.",
                   "The source incorrectly puts OSS formation in that training period; it already existed in 1942. The Army card dates entry but does not corroborate the training base or prove a direct transfer. The camp is a qualified earlier assignment, not immediate pre-OSS.",
                   ("life",),("army","oss-date","roster"),location=(None,"Colorado","United States")),
        ])}
    bundle=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=286,
                   reviewer="Before OSS: independent rank and Army match with pre-service merchant and restaurant chronology")
    for document in bundle["sources"]:
        document["access_date"]="2026-12-01"
    bundle["research_attempts"][0]["query_text"]=("Angelo N. Lygizos; exact Army comparison, 1939-era Greek merchant vessel, "
        "pre-induction New York and Holyoke restaurant work, and Greek OSS roster.")
    bundle["research_attempts"][0]["rejection_reasons"]=("The obituary's recollection of OSS formation after Army entry contradicts the official 1942 date. "
        "Do not infer a direct transfer, the Holyoke restaurant's name, or whom the crew contract named from the shipowner alone. Later restaurants are postwar.")
    return bundle


if __name__ == "__main__":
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
