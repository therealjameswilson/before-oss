"""Two first reviews from page 244: an OSS interview and a dated Army record."""
import argparse
import csv
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import DATE

P = "b1154-p244-opening-"
OUT = ROOT / "research/evidence-page244-opening_batch-1154_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1154_page244_opening.csv"
KEEP = "378fdc5a-9033-52a8-b997-ac222735226e"
KEFALOS = "21e72f5b-1e71-5d02-ba07-36e4bddef354"
REVIEWER = "Before OSS evidence review: page 244 opening"
MATCH = {
    KEEP: ("The rare Champness T. Keep name and indexed major grade match the full-name Cairo board entry. "
           "The near-contemporary fraternity history independently agrees on Williams, Oxford, civilian OSS entry in September 1942 "
           "and the subsequent Army major commission."),
    KEFALOS: ("The only compatible given-name/surname entry in the pinned Army file agrees with the nonshared protected field. "
              "The OSS Greece personnel roster independently names Isidore Kefalos and agrees on the indexed T-4 grade."),
}
ACTION = {
    KEEP: "Request the Box 395 appointment papers and the company's 1942 director or payroll records to date the end of the Previews role and the first OSS appointment.",
    KEFALOS: "Request the Box 396 application and transfer orders; identify the hotel or restaurant and date the exact transition into OSS.",
}


def scope(db):
    rows = db.execute("""
        SELECT r.source_row_number,p.person_id,r.box_number,p.display_name,r.rank_raw,p.research_status
        FROM source_records r JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE r.source_page=244 AND r.source_row_number IN (5,8)
    """).fetchall()
    if set(rows) != {(5,KEEP,395,"Champness T Keep","Maj","not_started"),(8,KEFALOS,396,"Isidore Kefalos","T-4","not_started")}:
        raise ValueError("Review the immutable page 244 links first.")
    candidate, = db.execute("""
        SELECT c.candidate_match_id
        FROM candidate_matches c JOIN source_records r
          ON r.source_record_id=json_extract(c.evidence_json,'$.source_record_id')
        WHERE c.person_id=? AND r.source_page=244 AND r.source_row_number=8
          AND json_extract(c.evidence_json,'$.name_alignment')='name_agrees'
          AND json_extract(c.evidence_json,'$.private_identifier_agreement')=1
          AND json_extract(c.evidence_json,'$.identifier_shared_by_multiple_index_people')=0
          AND json_extract(c.evidence_json,'$.army_entry_date_code')='240442'
          AND json_extract(c.evidence_json,'$.civilian_occupation_code')='071'
    """,(KEFALOS,)).fetchall()
    return candidate[0]


def build():
    idx, army, tech, codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=244",locator="Printed p. 244, rows 5 and 8",
             archival_identifier="RG 226, Entry A1-224, Boxes 395–396",rights_notes="Full identifiers omitted."),
        dict(army,key=P+"army",locator="April 24, 1942 Kefalos entry in pinned ASNEF.FIN.DAT; no protected fields reproduced."),
        dict(tech,key=P+"tech",locator="PDF images 44–46, civilian occupation and entry date fields."),
        dict(codes,key=P+"codes",locator="PDF image 171, printed p. X; category 0-71 for hotel and restaurant managers."),
        source(P+"board","https://digitalcollections.hoover.org/internal/media/dispatcher/331585/full#page=99",
            "OSS examination board interviews, Cairo","Office of Strategic Services","Hoover Institution Library & Archives",
            "1944","PDF images 99–100, printed pp. 96–97, paragraph XCIV; former Previews president and civilian OSS entry",A),
        source(P+"diamond","https://psiu.org/wp-content/uploads/2023/05/Diamond-of-Psi-Upsilon-1946-1.-Vol032-Num2-Jan.pdf",
            "The Diamond of Psi Upsilon, January 1946","Psi Upsilon","Psi Upsilon historical archive",
            "1946-01","Vol. XXXII, no. 2, printed pp. 39–40; Scudder, Previews, and civilian OSS before Army commission",B),
        source(P+"liaison","https://www.elia.org.gr/userfiles/pdf_archieve/1945%201-1845%20OSS%20Base%2C%20OSS%20Agents%2C%20%5B7%20pgs%5D%20226-211%20WN22856%20%28Admin%29.pdf",
            "OSS Base Greece personnel list","Office of Strategic Services","Hellenic Literary and Historical Archive (ELIA)",
            "1945","Printed p. 2, Kefalos row, T/4 and staff service; filename archival designation 226-211 WN22856",A),
    ]
    orgs = [
        dict(key=P+"previews",canonical_name="Previews, Inc.",historical_name="Previews, Inc.",
             aliases=["National Real Estate Clearing House"],organization_type="real estate clearinghouse",
             sector="business_and_industry",city="New York",country="United States",
             normalization_notes="Historical company as named in the wartime interview; no founding year or modern successor asserted."),
        dict(key=P+"scudder",canonical_name="Scudder, Stevens & Clark",historical_name="Scudder, Stevens and Clark",
             organization_type="investment counsel firm",sector="finance_and_banking",city="New York",country="United States",
             normalization_notes="Original firm, not a later successor. The surviving account does not name Keep’s title at the firm."),
        dict(key=P+"williams",organization_id="894f5b03-776a-591f-bdf0-5b85e8c4f8db",canonical_name="Williams College",
             historical_name="Williams College",organization_type="college",sector="academia_and_research",city="Williamstown",
             state_or_region="Massachusetts",country="United States",
             normalization_notes="Employment is modeled only where teaching is explicitly documented; attendance at other institutions remains distinct."),
        dict(key=P+"oxford",organization_id="2541747c-7e73-57f7-9369-83da5b0abfac",canonical_name="University of Oxford",
             historical_name="Oxford University",aliases=["Oxford"],organization_type="university",sector="academia_and_research",
             city="Oxford",country="United Kingdom",normalization_notes="Student status is not employment."),
    ]
    facts = [
        (KEEP,"previews","Previews, Inc.","President","employment",True,
         "Keep identified himself as the president of Previews, Inc., a real-estate clearinghouse in New York, in his civilian career before OSS.",
         "Keep reports entering OSS as a civilian in September 1942. The 1946 history records his return to the presidency in early 1945. The exact separation date is not documented; this is his last identified civilian employer outside OSS before wartime service.",
         "Before September 1942 OSS entry; hire and leave dates not established",None,A,("board","diamond")),
        (KEEP,"scudder","Scudder, Stevens and Clark",None,"employment",False,
         "After attending Oxford, Keep accepted a position with the New York investment counsel firm Scudder, Stevens & Clark.",
         "The 1946 history puts the position after Oxford and before his Previews work. It does not establish job title or continuous employment dates.",
         "Earlier than the Previews role; exact dates unknown",None,B,("diamond",)),
        (KEEP,"williams","Williams","Undergraduate","student",False,
         "Keep reported attending Williams College; the fraternity history places him in its class of 1928 and reports graduation before Oxford.",
         "Education precedes his investment firm work and is not classified as a job.",
         "Class of 1928; no exact attendance dates",None,A,("board","diamond")),
        (KEEP,"oxford","Oxford","Rhodes Scholar and student","student",False,
         "Keep attended Oxford as a Rhodes Scholar after Williams, before taking the New York investment firm position.",
         "The interview and fraternity history establish attendance. No Oxford degree or salary is asserted.",
         "After Williams and before Scudder; exact term dates unknown",None,A,("board","diamond")),
        (KEFALOS,None,None,"Hotel or restaurant manager","unknown",False,
         "The April 24, 1942 Army entry records a civilian category of hotel or restaurant manager.",
         "The entry predates formal OSS establishment. The later roster corroborates identity and staff duty, not the employer, precise workplace or first OSS assignment.",
         "Recorded April 24, 1942; duration unknown",None,A,("army","codes")),
    ]
    affs, claims, updates, attempts = [], [], [], []
    for person,org,name,role,rel,last,statement,timing,precision,end,quality,refs in facts:
        key = P+(org or "kefalos-category")
        affs.append(dict(key=key,person_id=person,organization_key=P+org if org else None,organization_name_as_found=name,
            relationship_type=rel,role_title=role,occupation=role if rel=="unknown" else None,
            employer_name_status="named" if rel=="employment" else None,date_precision=precision,end_date=end,
            immediate_pre_oss=False,last_civilian_pre_service=last,pre_oss_temporal_basis="documented_prewar",
            identity_confidence="high_confidence",claim_confidence="high",publication_status="published",
            source_quality=quality,research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=person,affiliation_key=key,
           claim_type="last_civilian_pre_service" if last else "occupation" if person==KEFALOS else "other_pre_oss_affiliation",
           claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=MATCH[person],match_notes=MATCH[person],
           temporal_assessment=timing,source_quality=quality,claim_confidence="high",publication_status="published",
           sources=[dict(source_key=P+s) for s in refs]+[dict(source_key=P+"index",support_type="context_only")]+
           ([dict(source_key=P+s,support_type="context_only") for s in ("liaison","tech")] if person==KEFALOS else [])))
    for person,status,query,count in (
        (KEEP,"verified_employer_found","Box 395 Champness Keep; exact full Cairo personnel interview, January 1946 fraternity history; trade and corporate-name comparison",3),
        (KEFALOS,"occupation_only_found","Box 396 Isidore Kefalos; Army exact nonshared field, complete compatible-name census, ELIA roster and civilian codebook",5),
    ):
        updates.append(dict(person_id=person,identity_status="high_confidence",identity_evidence=MATCH[person],
            research_status=status,manual_review_required=True,archival_review_priority="medium",next_action=ACTION[person]))
        attempts.append(dict(key=P+"review-"+person,person_id=person,source_adapter="manual_primary_source_review",attempt_number=1,
            query_text=query,query_variant_type="exact_name_grade_and_documentary_career",outcome="source_reviewed",sources_reviewed=count,
            research_notes=MATCH[person],rejection_reasons="Educational affiliations and coded occupations are not employers; exact first duties remain open.",
            next_action=ACTION[person],research_agent_version=P+"v1",
            started_at=DATE+"T13:04:14-05:00",completed_at=DATE+"T13:08:00-05:00"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(s,access_date=DATE) for s in docs],
        organizations=orgs,affiliations=affs,claims=claims,person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    args = cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        candidate = scope(db)
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as handle:
        writer = csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerow(("candidate_match",candidate,"accepted",MATCH[KEFALOS],REVIEWER,P+"v1"))
