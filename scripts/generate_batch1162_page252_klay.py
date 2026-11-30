"""Review Andor C. Klay's prewar newspaper work without merging periodicals."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE
from scripts.generate_batch1160_page250_documentary import supplied_organization

P = "b1162-p252-klay-"
OUT = ROOT / "research/evidence-page252-klay_batch-1162_2026-11-30.json"
ID = "3f96ad0d-50c8-5c72-8397-fc0ba0610d2a"
BUDAPEST = "82b2bd5f-c4f3-5bee-bed8-c068323140f7"
CONTEMP = "https://misc.bibl.u-szeged.hu/63122/1/magyar_banyaszlap_1939_014_004.pdf#page=1"
LEXICON = "https://www.mek.oszk.hu/04000/04038/04038.pdf#page=256"
POST = "https://www.washingtonpost.com/archive/local/1996/10/17/gen-robert-montague-jr-dies/3295c7dc-7c0c-42bc-96f0-8a40d3127f37/"
PAPER = "https://www.loc.gov/item/sn83030413/"
AHF = "https://www.americanhungarianfederation.org/news_AHFHistory_TihamerKohanyi.htm"
ALIAS = "https://regio.tk.hu/wp-content/uploads/KURTI_2017_2_146_185.pdf#page=37"


def build(db,comparison,census,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion predates start.")
    pinned=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pinned or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pinned,252):
        raise ValueError("Use pinned page 252 evidence.")
    row,=db.execute("""
        SELECT p.person_id,p.display_name,p.research_status,p.research_attempt_number,r.box_number,r.source_record_id
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE r.source_page=252 AND r.source_row_number=18
    """).fetchall()
    item,=(r for r in comparison["rows"] if r["page"]==252 and r["row"]==18)
    if row[:5]!=(ID,"Andor C Klay","not_started",0,409) or (
        item["source_record_id"],item["person_id"],item["comparison_basis"],item["shared_identifier"],item["matches"],census["counts_by_printed_row"]["18"]
    )!=(row[5],ID,"exact_eight_digit",False,[],{}):
        raise ValueError("Reconfirm original row, spelling and negative Army comparison.")
    index,army,*_=official()
    sources=[
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=252",
             archival_identifier="RG 226, Entry A1-224, Box 409",locator="Printed p. 252, row 18"),
        dict(army,key=P+"army",locator="No exact nonshared-field hit or given/surname census candidate"),
        source(P+"contemp",CONTEMP,"Magyar Bányászlap, 25th Anniversary Edition, section four",None,
               "Magyar Bányászlap / University of Szeged Library","1939-04-06",
               "PDF image 1, caption identifying Sziklay Andor as a Szabadság staff member (project translation)",C),
        source(P+"lexicon",LEXICON,"Nyugati magyar irodalmi lexikon és bibliográfia","Gyula Borbándi",
               "Hungarian Electronic Library, National Széchényi Library",None,
               "PDF image 256, entry Sziklay Andor; 1935–1941 Szabadság staff, law degree in 1935, and OSS service",B),
        source(P+"post",POST,"Andor C. Klay, Foreign Service Officer",None,"The Washington Post","1996-10-17",
               "Andor C. Klay subsection after Montague; press jobs, Andor Sziklay pen name and wartime Army/OSS service",C),
        source(P+"paper",PAPER,"Szabadság = Liberty (Cleveland, Ohio) 1910–199?",None,"Library of Congress",
               None,"LCCN sn83030413; period Cleveland title and merger with Amerikai Magyar Népszava",B),
        source(P+"ahf",AHF,"History of the American Hungarian Federation: Tihamér Kohányi",None,
               "American Hungarian Federation",None,"Klay speech and cross-reference to Andor Sziklay and OSS; identifies Szabadság as Liberty",B),
        source(P+"alias",ALIAS,"Himlerville","László Kürti","Regio","2017",
               "Printed p. 180, PDF image 37; Andrew C. Klay explicitly equated to Sziklay Andor",C),
    ]
    orgs=[
        dict(key=P+"liberty",canonical_name="Szabadság (Liberty)",historical_name="Szabadság",aliases=["Szabadság = Liberty"],
             organization_type="Hungarian-language newspaper",sector="journalism_and_media",city="Cleveland",state_or_region="Ohio",
             country="United States",normalization_notes="Period name checked against Library of Congress sn83030413. "
             "The separately cataloged Amerikai Magyar Népszava and their later merged title are not treated as 1930s aliases."),
        dict(key=P+"press",canonical_name="Consolidated Press",historical_name="Consolidated Press",
             organization_type="press organization",sector="journalism_and_media",country="United States",
             normalization_notes="Name as reported in the Washington Post. No exact corporate identity or headquarters independently verified."),
        dict(supplied_organization(db,"budapest",BUDAPEST,"University of Budapest"),key=P+"budapest"),
    ]
    identity=("The Washington Post identifies Andor C. Klay by the full indexed spelling, Andor Sziklay pen name, and OSS service. "
              "The Hungarian lexicon and the American Hungarian Federation independently reconcile the names and wartime service. "
              "The 1939 press caption identifies the period work under Sziklay; the printed Army field was not matched.")
    action=("Compare Box 409 with wartime orders to date Army/OSS assignments and identify the final civilian employer. "
            "Check contemporary staff directories for Consolidated Press and distinguish the two pre-merger newspapers.")
    roles=[
        ("liberty","Szabadság","Newspaper staff member and editor","employment","high",C,"1935","1941",
         "1935–1941 in the lexicon; independently attested 6 April 1939","Cleveland","Ohio","United States",
         "A 1939 trade-paper caption places Sziklay Andor on the staff of Szabadság, the Cleveland Hungarian-language newspaper.",
         "The lexicon supplies the 1935–1941 span. The later Post obituary calls him an editor. The paper’s period identity is "
         "contemporary; the Post’s composite newspaper wording does not prove employment at both pre-merger publications.",
         ("contemp","lexicon","post","paper","ahf","alias")),
        ("press","Consolidated Press","Writer","employment","medium",C,None,None,
         "Prewar in obituary; start, end and exact sequence unknown",None,None,"United States",
         "The Washington Post obituary identifies prewar writing for an organization called Consolidated Press.",
         "The prewar sequence is retrospective. No contemporary staff list or precise choice among similarly named organizations was found.",
         ("post","lexicon")),
        ("budapest","Royal Hungarian University in Budapest","Law student","student","high",B,None,"1935",
         "Law doctorate reported in 1935; earlier dates unknown","Budapest",None,"Hungary",
         "The Hungarian lexicon reports a law doctorate at the Budapest university in 1935; the Post independently identifies law study there.",
         "The law degree is education, not a job. The lexicon’s separate 1939 history doctorate is not assigned to an institution without verification.",
         ("lexicon","post")),
    ]
    affs,claims=[],[]
    for key,name,role,relationship,grade,quality,start,end,precision,city,region,country,statement,timing,refs in roles:
        publish="published" if grade=="high" else "publish_qualified"
        affs.append(dict(key=P+key,person_id=ID,organization_key=P+key,organization_name_as_found=name,role_title=role,
            relationship_type=relationship,start_date=start,end_date=end,date_precision=precision,city=city,state_or_region=region,
            country=country,pre_oss_temporal_basis="documented_prewar",immediate_pre_oss=False,last_civilian_pre_service=False,
            identity_confidence="high_confidence",claim_confidence=grade,source_quality=quality,publication_status=publish,research_notes=timing))
        claims.append(dict(key=P+key+"-claim",person_id=ID,affiliation_key=P+key,claim_confidence=grade,
            source_quality=quality,publication_status=publish,claim_type="other_pre_oss_affiliation",claim_text=statement,
            evidence_paraphrase=statement,identity_match_assessment=identity,temporal_assessment=timing,match_notes=identity,
            sources=[dict(source_key=P+"index",support_type="context_only"),
                *[dict(source_key=P+ref,support_type="context_only" if ref in ("paper","ahf","alias") or (key=="press" and ref=="lexicon")
                  else "supports") for ref in refs]]))
    return dict(bundle_version=P+"v1",reviewer="Before OSS evidence review: Klay’s prewar press work",
        sources=[dict(d,access_date=DATE) for d in sources],organizations=orgs,affiliations=affs,claims=claims,
        person_updates=[dict(person_id=ID,identity_status="high_confidence",identity_evidence=identity,
            name_variants=["Andor Sziklay","Sziklay Andor","Andrew C. Klay"],research_status="documented_prewar_employer_found",
            manual_review_required=True,archival_review_priority="medium",next_action=action)],
        research_attempts=[dict(key=P+"attempt",person_id=ID,source_adapter="manual_primary_source_review",attempt_number=1,
            started_at=started,completed_at=completed,outcome="source_reviewed",query_variant_type="press_staff_and_name_disambiguation",
            query_text="Andor C. Klay, Andrew C. Klay, Sziklay Andor; NARA index and Army comparison, Hungarian lexicon, Library of Congress newspaper authority, 1939 press and obituary.",
            sources_reviewed=len(sources),research_notes=identity,
            rejection_reasons="Separate the prewar Szabadság job from a later merged masthead. No first OSS order or final civilian employer was verified.",
            next_action=action,research_agent_version=P+"v1")])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("database","comparison","name-census"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                     args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
