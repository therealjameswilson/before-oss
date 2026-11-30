"""Record George Kiss's earlier work and retain the separate Kirouac filings."""
import argparse
from contextlib import closing
import csv
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE
from scripts.generate_batch1160_page250_documentary import supplied_organization

P = "b1161-p251-doc-"
OUT = ROOT / "research/evidence-page251-documentary_batch-1161_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1161_page251_documentary.csv"
REVIEWER = "Before OSS evidence review: George Kiss and distinct Victor Kirouac filings"
KISS = "8e60dda0-b1f2-572d-b5e6-dfd5da30fe50"
UNNUMBERED = "d4361459-5c62-58f4-8ffd-90a117efbb12"
NUMBERED = "08e12159-33af-55f7-95e9-3495d025c082"
KITAKIS = "dfa53281-96f9-522e-a0a8-92f5a12e80be"
MICHIGAN = "4ee8a858-3cd1-5a2d-94a7-0d3c7a3fdb3a"
GROUP = "p251-victor-kirouac-b618"
SCHOLAR = "https://codrulcosminului.usv.ro/wp-content/uploads/2024/10/Article.8.Vol_.30-1.pdf#page=4"
ALA = "https://www.ala.org/sites/default/files/rt/content/publicationsab/Meridian/meridian_3.pdf#page=51"
MAP = "https://www.michigan.gov/-/media/Project/Websites/egle/Documents/Programs/GRMD/Catalog/06/GIMDL-MASALV28.PDF?rev=8e5fe0584c0147d1b38371a86752b6f2#page=7"
MICH_PAPERS = "https://findingaids.lib.umich.edu/catalog/umich-bhl-90123"
KIR_ORDER = "https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=4"
KIR_GAZ = "https://epe.lac-bac.gc.ca/100/201/300/tresors_kirouac-e/2017/Le_Tresor_123_english.pdf?nodisclaimer=1#page=27"
ELIA = ("https://www.elia.org.gr/userfiles/pdf_archieve/1944%209-1544%20Date%20Estimated%2C%20OSS%20Missions%2C%20SOE%2C"
        "%20Train%20Sabotage%2C%20Katerini%2C%20Tsirmulas%2C%20226-99-45-5%20%28Admin%29.pdf#page=16")
MEMORIAL = "https://uswarmemorials.org/html/people_details.php?PeopleID=24721"

CASES = {
    26: (UNNUMBERED,"Victor A Kirouac","in_progress",408,GROUP),
    27: (NUMBERED,"Victor E Kirouac","in_progress",408,GROUP),
    43: (KISS,"George Kiss","candidate_found",408,None),
    46: (KITAKIS,"Gust Kitakis","in_progress",409,None),
}


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pinned = (ARMY_BULK_SHA256, ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != pinned or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    ) != (*pinned,251):
        raise ValueError("Use the pinned page 251 comparisons.")
    rows = {r[0]:r[1:] for r in db.execute("""
       SELECT r.source_row_number,p.person_id,p.display_name,p.research_status,r.box_number,
              p.possible_duplicate_group,r.source_record_id,p.research_attempt_number
       FROM source_records r JOIN person_source_links l USING(source_record_id)
       JOIN person_entities p USING(person_id) WHERE r.source_page=251
    """)}
    if len(rows)!=46 or any(rows[row][:5]!=expected or rows[row][6]!=1 for row,expected in CASES.items()):
        raise ValueError("The source filings or previous discovery statuses changed.")
    items = {item["row"]:item for item in comparison["rows"] if item["page"]==251}
    counts = census["counts_by_printed_row"]
    if (counts["26"], counts["27"], counts["43"], counts["46"]) != (
        {"middle_differs":1}, {"middle_agrees":1}, {"index_lacks_middle":4}, {}
    ) or 26 in items or items[46]["matches"] or items[46]["comparison_basis"]!="exact_eight_digit":
        raise ValueError("Recheck the bounded comparison, distinct initials and negative exact hit.")
    item = items[27]
    hit, = item["matches"]
    if (item["person_id"],item["source_record_id"],item["comparison_basis"],item["shared_identifier"],
        hit["name_alignment"],hit["army_entry_date_code"],hit["civilian_occupation_code"]) != (
            NUMBERED,rows[27][5],"exact_eight_digit",False,"name_agrees","221245","000"):
        raise ValueError("Recheck the dated postwar Army card.")
    candidate, = db.execute("""
        SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
        AND json_extract(evidence_json,'$.source_record_id')=?
        AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
    """,(NUMBERED,rows[27][5],hit["record_ordinal"])).fetchone()
    index,army,tech,_ = official()
    sources = [
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=251",
             archival_identifier="RG 226, Entry A1-224, Boxes 408–409",locator="Printed p. 251, rows 26–27, 43 and 46"),
        dict(army,key=P+"army",locator="Pinned Army crosswalk and single postwar dated card; no protected field reproduced"),
        dict(tech,key=P+"tech",locator="PDF image 45, Army card layout and date field"),
        source(P+"tulus",SCHOLAR,"An American Project Proposed Around the Marshall Plan: Applying the Tennessee Valley Authority Model on the Danube",
               "Arthur Viorel Tuluș","Codrul Cosminului","2024-07-31",
               "Printed p. 174, PDF image 4; both surnames, earlier work in Hungary, first Michigan research role and OSS analyst service",C),
        source(P+"ala",ALA,"Milepost: George Kish",None,"Meridian, American Library Association Map and Geography Round Table",None,
               "Issue 3, PDF image 51; begins Michigan affiliation in 1940, names teaching fellowship and instructor role",C),
        source(P+"map",MAP,"Lipszky’s Map and the First General Land Survey of Hungary (1786–1806)",
               "George Kiss","Papers of the Michigan Academy of Science, Arts and Letters; University of Michigan Press",
               "1943-02","Volume XXVIII (1942 meeting), paper spans images 7–9; period name and University of Michigan affiliation",C),
        source(P+"order",KIR_ORDER,"Battle participation credit for OSS personnel serving with Headquarters, First U.S. Army",
               "Office of Strategic Services, Deputy Officer in Paris","National Archives, JFK Assassination Records Collection",
               "1945","NARA release document 104-10165-10120, PDF image 4; personnel listing matches rank and exact protected field",A),
        source(P+"namesake",KIR_GAZ,"Victor E. Kirouac Jr. notice",None,"Le Trésor des Kirouac, Library and Archives Canada collection",
               "2017","PDF image 27; postwar birth excludes the Junior namesake; no employer transferred",C),
        source(P+"elia",ELIA,"Roster of enlisted OSS Greek Operational Group personnel",
               "Office of Strategic Services","Hellenic Literary and Historical Archive (ELIA–MIET)",None,
               "RG 226, 226-99-45-5, PDF image 16 (printed p. 3); distinctive exact name and technician grade",A),
        source(P+"memorial",MEMORIAL,"Kitakis, Gust",None,"U.S. War Memorials Abroad",None,
               "Individual monument record; low-grade derivative earlier Army chronology does not establish a prior employer",
               "D_correlative_or_secondary"),
    ]
    orgs = [
        dict(supplied_organization(db,"michigan",MICHIGAN,"University of Michigan"),key=P+"michigan"),
        dict(key=P+"tariff",canonical_name="Hungarian Bureau of Tariff Policy",historical_name="Hungarian Bureau of Tariff Policy",
             organization_type="government bureau",sector="federal_government",country="Hungary",
             normalization_notes="English rendering as printed by Tuluș; original Hungarian legal name not yet checked."),
        dict(key=P+"textile",canonical_name="Association of Hungarian Textile Industries",historical_name="Association of Hungarian Textile Industries",
             organization_type="industry association",sector="business_and_industry",country="Hungary",
             normalization_notes="English rendering as printed by Tuluș; no consolidation with the cotton-spinners association."),
        dict(key=P+"spinners",canonical_name="Association of Hungarian Master Cotton Spinners and Manufacturers",
             historical_name="Association of Hungarian Master Cotton Spinners and Manufacturers",organization_type="industry association",
             sector="business_and_industry",country="Hungary",
             normalization_notes="English rendering as printed by Tuluș; not a named mill or manufacturer."),
        dict(key=P+"budapest",canonical_name="University of Budapest",historical_name="University of Budapest",
             organization_type="university",sector="academia_and_research",city="Budapest",country="Hungary",
             normalization_notes="Period English form used in the biographical sources; the affiliation is education, not employment."),
    ]
    identity = ("Tuluș explicitly cross-references George Kiss and George Kish, identifies the University of Michigan "
                "geographer, and reports OSS analytical service. The contemporary Michigan Academy paper uses the "
                "indexed Kiss spelling and places the Hungarian cartographic author at the same university. "
                "The scholarly biographical notice independently corroborates the Michigan/academic chronology. "
                "These markers distinguish the geographer from unlinked Army bare-name leads; no unique personnel number is printed.")
    jobs = [
        ("michigan","University of Michigan","Geography research or teaching appointment","employment","high",
         "Kiss held an early geography appointment at the University of Michigan by 1940, prior to his wartime OSS research.",
         "Tuluș dates Michigan work to 1940 and describes research assistant followed by instructor in 1943; Meridian "
         "uses teaching fellow/instructor for his early appointment. The 1942-paper affiliation independently confirms "
         "the university, not the exact payroll title or commencement day. No first OSS appointment date or end of employment is shown.",
         ("tulus","ala","map"),None,"By 1940; no exact start/end dates","Ann Arbor","Michigan","United States"),
        ("tariff","Hungarian Bureau of Tariff Policy","Assistant","government_assignment","medium",
         "Tuluș reports that before coming to the United States, Kiss worked as an assistant at the Hungarian Bureau of Tariff Policy.",
         "Placed before the U.S. move in the biographical chronology. Start/end dates and an original personnel record are not established.",
         ("tulus",),None,"Before relocation, exact dates unknown",None,None,"Hungary"),
        ("textile","Association of Hungarian Textile Industries","Assistant secretary","employment","medium",
         "Tuluș identifies Kiss as an assistant secretary of the Association of Hungarian Textile Industries before his U.S. career.",
         "The chronology places this after his tariff-bureau post and before the later Hungarian cotton association. "
         "The 1950 autobiographical note cited by the paper was not independently inspected; precise dates and pay are unverified.",
         ("tulus",),None,"Before relocation, exact dates unknown",None,None,"Hungary"),
        ("spinners","Association of Hungarian Master Cotton Spinners and Manufacturers","Secretary","employment","medium",
         "Tuluș identifies Kiss as secretary of the Hungarian cotton-spinners and manufacturers association before his U.S. career.",
         "Reported as his last documented role in Hungary before relocation, not his last civilian employer before OSS. "
         "No exact dates, original Hungarian wording or definite payroll relationship were independently checked.",
         ("tulus",),None,"Before relocation, exact dates unknown",None,None,"Hungary"),
        ("budapest","University of Budapest","Graduate student in economics and geography","student","high",
         "Kiss earned graduate degrees at the University of Budapest in 1938 and 1939 before moving to the United States.",
         "The year-level awards agree in Tuluș and Meridian. The degrees support student status, not a job at the university.",
         ("tulus","ala"),"1939","Degrees awarded in 1938 and 1939; start unknown","Budapest",None,"Hungary"),
    ]
    affiliations, claims = [], []
    for key,organization,title,relationship,confidence,statement,timing,docs,end,precision,city,region,country in jobs:
        publication = "published" if confidence=="high" else "publish_qualified"
        affiliations.append(dict(key=P+key,person_id=KISS,organization_key=P+key,organization_name_as_found=organization,
            role_title=title,relationship_type=relationship,immediate_pre_oss=False,last_civilian_pre_service=False,
            end_date=end,date_precision=precision,city=city,state_or_region=region,country=country,
            pre_oss_temporal_basis="documented_prewar",identity_confidence="high_confidence",
            claim_confidence=confidence,source_quality=C,publication_status=publication,research_notes=timing))
        claims.append(dict(key=P+key+"-claim",person_id=KISS,affiliation_key=P+key,claim_type="other_pre_oss_affiliation",
            claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=identity,match_notes=identity,
            temporal_assessment=timing,source_quality=C,claim_confidence=confidence,publication_status=publication,
            sources=[dict(source_key=P+"index",support_type="context_only"), *
                     [dict(source_key=P+doc,support_type="context_only" if doc=="map" else "supports") for doc in docs]]))
    kir_confirm = ("The direct OSS roster identifies Sgt. Victor E. Kirouac with the exact same printed service field. "
                   "The Army match is also exact, but dated December 1945, after dissolution; its zero civilian field is not work evidence.")
    notes = {
        26:("ambiguous","needs_identity_review", "The possible duplicate is kept separate. The A. initial and unnumbered index row "
            "do not match the detailed E. roster; the sole Army literal name result uses E.",
            "Compare the original signed names and file cross-references in Box 408; do not attach E.’s service or inferred earlier work.",
            "Victor A. Kirouac, Victor E. Kirouac, surname variants, official OSS roster and Army cross-check", 3),
        27:("confirmed","requires_archival_review",kir_confirm,
            "Request the first duty order and civilian application in Box 408. Do not backdate the postwar Army card.",
            "Victor E. Kirouac, official OSS orders, 1940–45 occupation discovery and separately excluded postwar namesake",5),
        43:("high_confidence","documented_prewar_employer_found",identity,
            "Compare Box 408 with Bentley papers and the 1950 Michigan Alumnus biography to date the first appointment, "
            "original Hungarian organization names, and wartime service. Do not infer an immediate departure or final civilian job.",
            "George Kiss, George Kish, Michigan Academy and faculty sources, Hungarian affiliations, OSS wartime evidence and Army census",5),
        46:("high_confidence","requires_archival_review","The direct OSS Greek-group roster names the distinctive Gust Kitakis and "
            "a technician grade; a memorial independently points to the same unit. No exact Army field hit or literal Army name record. "
            "The memorial’s derivative enlistment date is not a dated prior assignment or employer.",
            "Compare the original Box 409 file and entry orders and locate a signed prior job or Army posting.",
            "Gust Kitakis, OSS Greek group roster, military memorial, prior work discovery and exact field comparison",4),
    }
    updates, attempts = [], []
    for row,(confidence,status,note,action,query,inspected) in notes.items():
        pid,name,_,box,_,_,prior = rows[row]
        updates.append(dict(person_id=pid,identity_status=confidence,identity_evidence=note,
            name_variants=["George Kish"] if row==43 else None,
            research_status=status,manual_review_required=True,archival_review_priority="medium" if row==43 else "high",
            next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=prior+1,started_at=started,completed_at=completed,
            query_text=f"Printed p. 251/{row}, Box {box}; {query}.",query_variant_type="personnel_and_earlier_work_document_review",
            outcome="source_reviewed",sources_reviewed=inspected,research_notes=note,
            rejection_reasons=("Do not use the restricted-access Bentley result as an inspected source. "
                               "The 1940s later jobs do not establish the immediate predecessor." if row==43 else
                               "Do not treat a wartime OSS roster or a later military card as proof of an earlier workplace."),
            next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(d,access_date=DATE) for d in sources],
        organizations=orgs,affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts), [
            (candidate,"accepted",kir_confirm),
        ]


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("database","comparison","name-census"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                              args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,bundle["bundle_version"])
                         for cid,decision,note in decisions)
