"""Two documented civilian careers on printed page 243."""
import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1153-p243-opening-"
OUT = ROOT / "research/evidence-page243-opening_batch-1153_2026-11-30.json"
KAVEN = "74545002-e8c2-5880-bca3-0294b3971e1a"
KEARNY = "879d41ac-b1dd-578c-aea0-ab13cce62e95"
ROWS = {KAVEN: (3, 394, "Severin Kaven", None), KEARNY: (32, 395, "Cresson H Kearny", "Maj")}
MATCH = {
    KAVEN: ("OSS Order No. 23 names civilian Severin Kaven. Frank R. Latino Jr., drawing on 1945 occupation records, connects "
            "that name to Kavenoki; Slim independently makes the same name link while documenting his concert-management work. "
            "The Army Historical Foundation directly connects wartime OSS civilian service and his former work as a concert manager."),
    KEARNY: ("The indexed distinctive initialized name and major grade agree with the career account by his Oak Ridge colleague "
             "Eugene P. Wigner, which explicitly places his promotion to major before voluntary OSS service in 1944. "
             "The Los Angeles Times independently reports Kearny's wartime OSS service."),
}
ACTION = {
    KAVEN: "Review Box 394 for appointment dates and civilian employment after the documented 1937 concert work. The June 1945 transfer does not establish initial OSS entry.",
    KEARNY: "Review Box 395 and Army orders to identify the exact assignment and date immediately before his 1944 OSS transfer.",
}


def validate_scope(db):
    rows = db.execute("""
        SELECT p.person_id,r.source_row_number,r.box_number,p.display_name,r.rank_raw,p.research_status
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE r.source_page=243 AND r.source_row_number IN (3,32)
    """).fetchall()
    if set(rows) != {(pid, *row, "not_started") for pid, row in ROWS.items()}:
        raise ValueError("Page 243 source pointers or prior research status differ from the reviewed checkpoint.")


def build():
    def doc(key, *args, **extra):
        return dict(source(P+key, *args), **extra)

    index, _, _, _ = official()
    docs = [
        dict(index, key=P+"index", stable_url=index["stable_url"]+"#page=243", locator="Printed p. 243, rows 3 and 32",
             archival_identifier="RG 226, Entry A1-224, boxes 394–395", rights_notes="Protected identifiers not reproduced."),
        doc("oss-order", "https://documents2.theblackvault.com/documents-5/OSS/Hayden_Sterling_Hamilton_John_Capt.pdf",
            "OSS European Theater personnel assignment order no. 23", "HQ & HQ Detachment, Office of Strategic Services, European Theater of Operations",
            "The Black Vault, digital copy of OSS personnel records", "1945-06-07",
            "Order 23, paragraph 1; civilian roster, Severin Kaven", A, document_number="Personnel Assignment Order 23"),
        doc("latino", "https://api.drum.lib.umd.edu/server/api/core/bitstreams/70438658-1d98-4787-8abd-b55f24355a9f/content",
            "Piano and Politics: Walter Gieseking’s Career During the Third Reich and Postwar Period",
            "Frank R. Latino Jr.", "Digital Repository at the University of Maryland", "2013",
            "Printed p. 13 and notes 23–24, Kaven and former surname Kavenoki", C),
        doc("sommaripa", "https://armyhistory.org/3978-2/",
            "The Mad Russian: The Life and U.S. Army Service of Alexis Ureyvitch Sommaripa", "Paul Roberts",
            "Army Historical Foundation", None, "Normandy section, former concert manager and civilian OSS colleague", B),
        doc("slim-1935", "https://www.jstor.org/stable/j.ctv9hvt23.9", "Stravinsky in the Americas: Tour II (1935)",
            "H. Colin Slim", "University of California Press", "2019",
            "Printed pp. 37–38 and 50–51; Merovitch’s assistant, tour and publication correspondence", C),
        doc("slim-1936", "https://www.jstor.org/stable/j.ctv9hvt23.10", "Stravinsky in the Americas: Tour III (1936)",
            "H. Colin Slim", "University of California Press", "2019",
            "Printed p. 71, Merovitch and the name Musical Art Management Corporation", C),
        doc("slim-1937", "https://www.jstor.org/stable/j.ctv9hvt23.11", "Stravinsky in the Americas: Tour IV (1937)",
            "H. Colin Slim", "University of California Press", "2019",
            "Printed pp. 80–81; Copley’s agency, full-time assistant, and surname link to Kaven", C),
        doc("carnegie", "https://data.carnegiehall.org/events/6645/about", "New York Women’s Symphony Orchestra, March 30, 1937",
            "Carnegie Hall", "Carnegie Hall Archives", "1937-03-30", "Event 6645, Richard Copley identified as organizer", B),
        doc("wigner", "https://info.ornl.gov/sites/publications/Files/Pub57110.pdf", "Foreword to Nuclear War Survival Skills",
            "Eugene P. Wigner", "Oak Ridge National Laboratory Publications", "1979-09",
            "Printed p. vii; Venezuelan employer, active Army service, promotion to major and 1944 OSS chronology", B,
            document_number="ORNL-5037"),
        doc("leiter", "https://brushbeater.org/wp-content/uploads/2020/04/the-soldier-must-be-trained-not-to-fight-the-jungle.pdf",
            "The Soldier Must Be Trained Not to Fight the Jungle: Preparing the U.S. Army for Future Operations in a Jungle Environment",
            "Jonathan C. Leiter", "U.S. Army Command and General Staff College", "2017",
            "Printed pp. 1–3; geological employment and return from Venezuela to active Army service", C),
        doc("lat", "https://www.latimes.com/archives/la-xpm-2004-jan-07-me-passings7-story.html",
            "Cresson Kearny, 89; Wrote Manual on Nuclear War Survival", None, "Los Angeles Times", "2004-01-07",
            "Biographical paragraphs on geological work and OSS service", C),
        doc("gsa", "https://rock.geosociety.org/net/documents/gsa/memorials/v25/Zuloaga-G.pdf",
            "Memorial to Guillermo Zuloaga", "Guillermo Rodriguez Eraso", "Geological Society of America", None,
            "Printed p. 106; naming and 1943 consolidation of Standard Oil Company of Venezuela", B),
    ]
    orgs = [
        dict(key=P+"merovitch", canonical_name="Musical Art Management Corporation", historical_name="Musical Art Management",
             organization_type="concert management agency", sector="arts_and_culture", city="New York", country="United States",
             normalization_notes="Slim identifies Alexander Merovitch’s firm separately from his earlier employer, Concert Management."),
        dict(key=P+"copley", canonical_name="Richard Copley’s concert agency", historical_name="Richard Copley",
             organization_type="concert management agency", sector="arts_and_culture", city="New York", country="United States",
             normalization_notes="Descriptive agency label; no separate incorporated name is asserted."),
        dict(key=P+"oil", canonical_name="Standard Oil Company of Venezuela", historical_name="Standard Oil Company of Venezuela",
             organization_type="petroleum company", sector="business_and_industry", country="Venezuela",
             normalization_notes="Wigner names the Venezuelan company directly. The Geological Society of America identifies it as a separate Jersey Standard subsidiary consolidated into Creole Petroleum Corporation in 1943."),
    ]
    employment = [
        (KAVEN, "merovitch", "Musical Art Management", "Assistant to Alexander Merovitch", "1935", "1935", False, C, "United States",
         "In 1935, Severin Kavenoki assisted concert agent Alexander Merovitch at Musical Art Management.",
         "Slim documents his work on the concert tour and publishing correspondence. This is an earlier role; exact first and last days are unknown.",
         ("slim-1935", "slim-1936"), ("slim-1937", "latino", "sommaripa", "oss-order")),
        (KAVEN, "copley", "Richard Copley’s concert agency", "Full-time concert agency assistant", "1935", None, False, C, "United States",
         "Kavenoki joined Richard Copley’s New York concert agency in late 1935 and was his full-time assistant in 1937.",
         "Slim documents the move and employment in 1937. Neither the end of this role nor the last civilian employer before OSS is established.",
         ("slim-1937",), ("carnegie", "latino", "sommaripa", "oss-order")),
        (KEARNY, "oil", "Standard Oil Company of Venezuela", "Exploration geologist", None, "1940", True, B, "Venezuela",
         "Cresson H. Kearny worked for Standard Oil Company of Venezuela as an exploration geologist before going on active Army duty in 1940.",
         "The Oak Ridge account names this employer immediately before returning for active Army service. Leiter describes a possible gap after employment ended; the exact separation date and reason are not asserted. His 1944 OSS service followed Army duty, not the oil job directly.",
         ("wigner", "leiter"), ("lat", "gsa")),
    ]
    affiliations, claims = [], []
    for pid, tag, name, role, start, end, last, quality, country, claim, timing, supports, context in employment:
        key = P+tag+"-job"
        row, box, _, _ = ROWS[pid]
        affiliations.append(dict(key=key, person_id=pid, organization_key=P+tag, organization_name_as_found=name,
                                 employer_name_status="named", relationship_type="employment", role_title=role, occupation=role,
                                 start_date=start, end_date=end, date_precision="Documented years only; no exact start or end day",
                                 country=country, immediate_pre_oss=False, last_civilian_pre_service=last,
                                 pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                                 claim_confidence="high", source_quality=quality, publication_status="published", research_notes=timing))
        claims.append(dict(key=key+"-claim", person_id=pid, affiliation_key=key,
                           claim_type="last_civilian_pre_service" if last else "other_pre_oss_affiliation",
                           claim_text=claim, evidence_paraphrase=claim, identity_match_assessment=MATCH[pid], match_notes=MATCH[pid],
                           temporal_assessment=timing, claim_confidence="high", source_quality=quality, publication_status="published",
                           sources=[dict(source_key=P+s, support_type="supports") for s in supports]+
                                   [dict(source_key=P+s, support_type="context_only") for s in context]+
                                   [dict(source_key=P+"index", support_type="context_only", locator_override=f"Printed p. 243, row {row}, Box {box}")]))
    profiles = {
        KAVEN: ("documented_prewar_employer_found", ["Severin Kavenoki", "Severin E. Kavenoki"], 8,
                "Severin Kaven and Kavenoki; OSS assignment roster and Army Historical Foundation; university dissertation; 1935–37 concert agencies and Carnegie Hall records",
                "Do not substitute the artist or his publisher as employer or infer military grade from an institutional history. Do not treat the 1945 assignment order as initial transfer."),
        KEARNY: ("verified_employer_found", ["Cresson Henry Kearny"], 5,
                 "Cresson H. Kearny and Cresson Henry Kearny; named Standard Oil and geology employment; Oak Ridge publication, Army historical thesis, contemporary company name and obituary",
                 "Peru expedition not documented as paid work. Do not substitute the parent or post-1943 successor for the named Venezuelan employer; the last Army unit before OSS is not yet certain."),
    }
    updates, attempts = [], []
    for pid, (status, variants, count, search, rejected) in profiles.items():
        row, box, name, _ = ROWS[pid]
        updates.append(dict(person_id=pid, identity_status="high_confidence", identity_evidence=MATCH[pid], name_variants=variants,
                            research_status=status, archival_review_priority="medium", manual_review_required=True, next_action=ACTION[pid]))
        attempts.append(dict(key=P+f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review", attempt_number=1,
                             started_at=DATE+"T12:24:00-05:00", completed_at=DATE+"T12:32:00-05:00",
                             query_text=f"Printed p. 243/{row}, Box {box}, {name}; {search}.", query_variant_type="exact_name_and_historical_career",
                             outcome="source_reviewed", sources_reviewed=count, research_notes=MATCH[pid], rejection_reasons=rejected,
                             next_action=ACTION[pid], research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1", reviewer="Before OSS evidence review: page 243 opening",
                sources=[dict(s, access_date=DATE) for s in docs], organizations=orgs, affiliations=affiliations,
                claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database", type=Path, required=True)
    args = cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        validate_scope(db)
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
