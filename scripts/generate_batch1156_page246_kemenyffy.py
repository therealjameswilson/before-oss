"""Document a corroborated 1936 cinematography credit, not a payroll employer."""
import argparse
from contextlib import closing
import csv
import json
from itertools import islice
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1156-p246-kemenyffy-"
OUT = ROOT / "research/evidence-page246-kemenyffy-opening_batch-1156_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1156_page246_kemenyffy.csv"
PERSON = "13090334-f4ab-5942-9f04-25edb3479841"
REVIEWER = "Before OSS evidence review: Kemenyffy cinematography"
JOURNAL = "https://epa.oszk.hu/03600/03605/00014/pdf/EPA03605_a_film_1936_06-07.pdf#page=17"
LAJTA = "https://mtda.hu/books/lajta_andor_a_tizeves_magyar_hangosfilm.pdf#page=61"
IDENTITY = ("Thomas E. Kemenyffy is the sole same given-name and surname Army entry and the nonshared "
            "protected field agrees exactly. The Army entry independently records Hungarian nativity and "
            "photography. The 1936 trade journal calls the distinctive matching Hungarian name Keményffy "
            "Tamás a Hungarian cinematographer. Tamás is the Hungarian given-name counterpart to Thomas; "
            "the trade sources do not expand the E. or independently give the protected field.")
TIMING = ("The June–July 1936 project credit predates OSS. The August 1943 Army entry corroborates the "
          "occupational field but does not date the individual's first OSS duty. The evidence does not name "
          "a payroll employer or establish his last job before military service.")
ACTION = ("Read Box 398 for the signed work statement and first OSS orders. Seek production contracts or "
          "civilian payroll records before classifying Focusfilm, the studio or other credited projects as employment.")


def build(db, comparison, census, archive):
    expected = (ARMY_BULK_SHA256, ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != expected or (
        census["payload_sha256"],census["army_records_audited"]) != expected or (
            census["source_page"],census["counts_by_printed_row"]["1"]) != (246,{"middle_agrees":1}):
        raise ValueError("Use validated page 246 checks from the pinned Army corpus.")
    comparison_row, = [r for r in comparison["rows"] if (r["page"],r["row"])==(246,1)]
    m, = comparison_row["matches"]
    if (comparison_row["person_id"],comparison_row["comparison_basis"],comparison_row["shared_identifier"],
        m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"]) != (
            PERSON,"exact_eight_digit",False,"name_agrees","270843","056"):
        raise ValueError("Army comparison changed; review the candidate again.")
    src, pid, name, box, state, identifier = db.execute("""
        SELECT r.source_record_id,p.person_id,p.display_name,r.box_number,p.research_status,r.serial_number_normalized
        FROM source_records r JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE r.source_page=246 AND r.source_row_number=1
    """).fetchone()
    if (src,pid,name,box,state) != (comparison_row["source_record_id"],PERSON,"Thomas E Kemenyffy",398,"not_started"):
        raise ValueError("The original row, person link, or review state changed.")
    ordinal=m["record_ordinal"]
    with ZipFile(archive) as source_zip, source_zip.open(ARMY_BULK_MEMBER) as records:
        row=next(islice(records,ordinal-1,ordinal))
    if (len(row),row[:8],row[8:32].strip(),row[63:65],row[41:47]) != (
        91,identifier.encode("ascii"),b"KEMENYFFY THOMAS E",b"N3",b"270843"
    ):
        raise ValueError("Private identity or historical nativity comparison failed.")
    candidate, = db.execute("""
        SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
        AND json_extract(evidence_json,'$.source_record_id')=?
        AND json_extract(evidence_json,'$.bulk_record_ordinal')=?
        AND json_extract(evidence_json,'$.name_alignment')='name_agrees'
        AND json_extract(evidence_json,'$.private_identifier_agreement')=1
    """,(PERSON,src,ordinal)).fetchone()
    index,army,technical,codebook=official()
    docs=[
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=246",archival_identifier="RG 226, Entry A1-224",
             locator="Printed p. 246, row 1, Box 398",rights_notes="Protected field omitted."),
        dict(army,key=P+"army",locator="August 27, 1943 civilian category and nativity; protected field omitted."),
        dict(technical,key=P+"technical",locator="PDF images 44–46; historical field positions"),
        dict(codebook,key=P+"codebook",locator="PDF image 159, N3 Hungary; image 171, category 0-56 photographers"),
        source(P+"journal",JOURNAL,"Tisztelet a kivételnek! A fiatalok filmje – mindenki számára",None,
               "A Film; Országos Széchényi Könyvtár digital periodicals archive","1936-06",
               "June–July 1936 issue, printed pp. 15–16 (PDF images 17–18); Focusfilm production, credit and interview",C),
        source(P+"lajta",LAJTA,"A tízéves magyar hangosfilm, 1931–1941","Andor Lajta",
               "Magyar Társadalomtudományok Digitális Archívuma",None,
               "PDF image 61, entry 14; Focus film company, cinematographer and studio",C),
    ]
    org=dict(key=P+"focus",canonical_name="Focusfilm Kft.",historical_name="Focusfilm kft.",
             aliases=["Focus filmvállalat"],organization_type="film production company",sector="arts_and_culture",
             country="Hungary",normalization_notes="The film credit documents a project with Focusfilm. Filmiroda was the studio facility and Kino the distributor; no payroll or contractor status is inferred.")
    statement=("Using the name Tamás Keményffy, he was credited with the cinematography of the 1936 "
               "Focusfilm production Tisztelet a kivételnek.")
    affiliation=dict(key=P+"film",person_id=PERSON,organization_key=org["key"],organization_name_as_found="Focusfilm kft.",
        role_title="Cinematographer",occupation="Cinematographer",relationship_type="professional_affiliation",
        start_date="1936",date_precision="Credit reported in June–July 1936; engagement dates unknown",country="Hungary",
        pre_oss_temporal_basis="documented_prewar",identity_confidence="high_confidence",claim_confidence="high",
        source_quality=C,publication_status="published",research_notes=TIMING)
    claim=dict(key=P+"film-claim",person_id=PERSON,affiliation_key=affiliation["key"],claim_type="other_pre_oss_affiliation",
        claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=IDENTITY,match_notes=IDENTITY,
        temporal_assessment=TIMING,claim_confidence="high",source_quality=C,publication_status="published",
        sources=[dict(source_key=P+k,support_type="supports" if k in ("journal","lajta") else "context_only")
                 for k in ("journal","lajta","index","army","technical","codebook")])
    attempted=dict(key=P+"attempt",person_id=PERSON,source_adapter="manual_primary_source_review",attempt_number=1,
        started_at=DATE+"T13:50:30-05:00",completed_at=DATE+"T13:55:00-05:00",
        query_text="Printed p. 246/1, Box 398: Thomas E. Kemenyffy; Tamás Keményffy, period Hungarian cinematography, pinned Army occupation and nativity comparison.",
        query_variant_type="exact_field_international_profession_and_dated_press",outcome="source_reviewed",sources_reviewed=len(docs),
        rejection_reasons="Credits and project context do not establish a payroll employer, exact wartime transfer or final civilian job.",
        research_notes=IDENTITY+" "+TIMING,next_action=ACTION,research_agent_version=P+"v1")
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(s,access_date=DATE) for s in docs],
                organizations=[org],affiliations=[affiliation],claims=[claim],
                person_updates=[dict(person_id=PERSON,identity_status="high_confidence",identity_evidence=IDENTITY,
                    research_status="occupation_only_found",archival_review_priority="medium",
                    manual_review_required=True,next_action=ACTION)],
                research_attempts=[attempted]),candidate


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","archive","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,candidate=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.archive)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerow(("candidate_match",candidate,"accepted",IDENTITY,REVIEWER,bundle["bundle_version"]))
