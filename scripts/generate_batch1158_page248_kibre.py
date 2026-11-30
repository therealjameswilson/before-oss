"""Record Adele Jeanne Kibre's prewar fellowship and freelance photography."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1158-p248-kibre-"
OUT = ROOT / "research/evidence-page248-kibre_batch-1158_2026-11-30.json"
PERSON = "95326b47-6591-5095-a99e-64b596647fe3"
AAA = "https://www.aarome.org/sites/default/files/files/page-section/finding-aid-american-academy-rome-records-archives-american-art.pdf#page=66"
ROME = "https://aarome.org/sites/default/files/files/page-section/rg03-operations.pdf#page=67"
PENN = "https://www.library.upenn.edu/news/interview-meg-phillips"
DHQ = "https://www.digitalhumanities.org/dhq/vol/18/1/000718/000718.html"


def build(db, started, completed):
    indexed, = db.execute("""
        SELECT p.person_id,p.display_name,p.research_status,r.box_number,r.first_name_raw,r.middle_initial_raw,r.last_name_raw
        FROM source_records r JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE r.source_page=248 AND r.source_row_number=23
    """).fetchall()
    if indexed != (PERSON,"Adele J Kibre","not_started",403,"Adele","J","Kibre"):
        raise ValueError("Check the rendered source row and its prior research status.")
    index, *_ = official()
    docs = [
        dict(index, key=P+"index", stable_url=index["stable_url"]+"#page=248", locator="Printed p. 248, row 23, Box 403"),
        source(P+"aaa", AAA, "American Academy in Rome records, 1855–2012", "American Academy in Rome",
               "Smithsonian Archives of American Art", None, "PDF image 66, series 3, Box 19, Folders 23–28, classical studies fellowship recipients", B),
        source(P+"rome", ROME, "Operations (RG.03)", "American Academy in Rome",
               "American Academy in Rome", None, "PDF image 67, Case 6, Adele Jeanne Kibre former fellow correspondence, 1930–1952", B),
        source(P+"penn", PENN, "A Conversation with Meg Phillips, the Penn Libraries Inaugural Elizabeth A. R. Brown Archivist",
               None, "Penn Libraries", None, "Question on the Kibre family papers, distinct sisters and Adele’s OSS work", B),
        source(P+"dhq", DHQ, "Fingerprints of British Book History: A Feminist Labor History of EEBO", "Ana Quiring",
               "Digital Humanities Quarterly", "2024", "Vol. 18, no. 1, paragraph beginning with Adele Kibre’s work in microfilm", C),
    ]
    identity = ("The distinct indexed name Adele J. Kibre matches the Academy's Adele Jeanne Kibre. "
                "The archivist who processed the Kibre family papers independently identifies medievalist Adele, "
                "not her sister Pearl, as the one who worked for OSS.")
    cases = [
        ("rome", "Classical studies fellow", "professional_affiliation", B, "high", "published",
         "1930 recipient correspondence; academy records class of 1932",
         "The Academy's records describe a classical studies fellowship for Adele Jeanne Kibre.",
         "The recipient correspondence is associated with 1930 and the Academy lists the class of 1932. "
         "These are archival markers before OSS, not employment dates or a payroll appointment.",
         ("aaa","rome")),
        ("photography", "Freelance manuscript photographer", "self_employment", C, "medium", "publish_qualified",
         "Prewar; exact dates unknown",
         "Ana Quiring documents prewar paid photography of rare manuscripts for University of Chicago scholars.",
         "The study explicitly places the photography before the war. It gives no contract dates, university payroll status or last civilian employer. "
         "Freelance translation and photography commissioned by Eugene Power are mentioned without a precise sequence.",
         ("dhq",)),
    ]
    affiliations, claims = [], []
    for tag, label, relation, quality, confidence, publication, precision, statement, timing, proof in cases:
        key = P+tag+"-role"
        org = dict(organization_key=P+"academy", organization_name_as_found="American Academy in Rome") if tag=="rome" else {}
        affiliations.append(dict(key=key, person_id=PERSON, role_title=label, occupation=label, relationship_type=relation,
            date_precision=precision, pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
            claim_confidence=confidence, source_quality=quality, publication_status=publication, research_notes=timing, **org))
        claims.append(dict(key=key+"-claim", person_id=PERSON, affiliation_key=key, claim_type="other_pre_oss_affiliation",
            claim_text=statement, evidence_paraphrase=statement, identity_match_assessment=identity, match_notes=identity,
            temporal_assessment=timing, claim_confidence=confidence, source_quality=quality, publication_status=publication,
            sources=[dict(source_key=P+tag) for tag in proof]+[
                dict(source_key=P+tag,support_type="context_only") for tag in ("index","penn")
            ]))
    action = ("Inspect Box 403 for Kibre's signed hiring or work statement. Compare contracts or payments in Penn's Kibre family papers "
              "(Ms. Coll. 1679), Power's account and the original project records before naming a last client, corporation, agency or employer.")
    return dict(bundle_version=P+"v1", reviewer="Before OSS evidence review: Kibre Academy and work chronology",
        sources=[dict(doc,access_date=DATE) for doc in docs], affiliations=affiliations, claims=claims,
        organizations=[dict(key=P+"academy", canonical_name="American Academy in Rome",
                            historical_name="American Academy in Rome", organization_type="independent research and arts institution",
                            sector="academia_and_research", city="Rome", country="Italy")],
        person_updates=[dict(person_id=PERSON, identity_status="high_confidence", identity_evidence=identity,
                             research_status="requires_archival_review", manual_review_required=True,
                             archival_review_priority="medium", next_action=action)],
        research_attempts=[dict(key=P+"attempt", person_id=PERSON, source_adapter="manual_primary_source_review",
            attempt_number=1, started_at=started, completed_at=completed,
            query_text="Adele J. Kibre, Adele Jeanne Kibre; NARA p. 248/23, official Academy and Smithsonian fellowship files, Penn archival context, dated prewar microfilm and employment scholarship.",
            query_variant_type="full_name_archival_and_employment_review", outcome="source_reviewed", sources_reviewed=5,
            research_notes=identity+" The Academy fellowship and freelance work are distinct. The Penn finding aid timed out; the archivist's interview was accessible.",
            rejection_reasons="Neither fellowship, degree, nor scholarly clients establish a salaried position. Postwar and wartime careers were not imported as pre-OSS work.",
            next_action=action, research_agent_version=P+"v1")])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",required=True,type=Path)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
