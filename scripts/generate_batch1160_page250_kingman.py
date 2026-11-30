"""Record Eugene Kingman's earlier work without merging duplicate filings."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P="b1160-p250-kingman-"
OUT=ROOT/"research/evidence-page250-kingman_batch-1160_2026-11-30.json"
DECISIONS=ROOT/"research/army_review_decisions_2026-11-30_batch1160_page250_kingman.csv"
REVIEWER="Before OSS evidence review: separate Eugene Kingman filings"
GROUP="p250-eugene-kingman-b617"
NUMBERED="b04939ae-1e2e-5ded-833e-3d7db85bbf85"
UNNUMBERED="42c9ee77-befc-56ef-b56f-4a1bf42d5dd6"
OHS="https://www.okhistory.org/publications/enc/entry?entry=PH002"
TULSA="https://chapman.utulsa.edu/donor/margaret-a-and-martin-wiesendanger/"
BROCHURE="https://eugenekingman.com/wp-content/uploads/2016/10/Brochure-Kingman-NYTimesMural-Joslyn-Castle-2016.pdf#page=2"
COLLECTION="https://www.artworkarchive.com/profile/eugene-kingman/about"
PARKS="46c9e5c6-dd04-5ab8-ba4d-b4c9f4aa6165"


def build(db, comparison, census, started, completed):
    expected=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=expected or (
        census["payload_sha256"],census["army_records_audited"])!=expected or census["source_page"]!=250:
        raise ValueError("Use pinned page 250 comparisons.")
    rows={v["row"]:v for v in comparison["rows"] if v["page"]==250}
    item=rows[32]
    hit,=item["matches"]
    if (item["person_id"],item["comparison_basis"],item["shared_identifier"],hit["name_alignment"],
        hit["army_entry_date_code"],hit["private_card_context"]["layout"],hit["private_card_context"]["birth_year_code"]) != (
        NUMBERED,"exact_eight_digit",False,"name_agrees","200443","enlistment","09"):
        raise ValueError("Recheck dated identity corroboration.")
    if 33 in rows or any(census["counts_by_printed_row"][str(n)]!={"index_lacks_middle":2} for n in (32,33)):
        raise ValueError("Do not fold the unnumbered row into the supported filing.")
    originals=db.execute("""
        SELECT r.source_row_number,p.person_id,p.display_name,p.research_status,p.possible_duplicate_group,
               coalesce(r.rank_raw,''),coalesce(r.notes_raw,''),r.box_number,r.source_record_id
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE r.source_page=250 AND r.source_row_number IN (32,33) ORDER BY r.source_row_number
    """).fetchall()
    if [v[:8] for v in originals]!=[
        (32,NUMBERED,"Eugene Kingman","not_started",GROUP,"2nd Lt","",407),
        (33,UNNUMBERED,"Eugene Kingman","not_started",GROUP,"","also AS",407),
    ] or originals[0][8]!=item["source_record_id"]:
        raise ValueError("Check rank, original note and existing possible-duplicate group.")
    candidate,=db.execute("""
       SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
       AND json_extract(evidence_json,'$.source_record_id')=?
       AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
    """,(NUMBERED,originals[0][8],hit["record_ordinal"])).fetchone()
    index,army,tech,_=official()
    sources=[
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=250",locator="Printed p. 250, rows 32–33, Box 407"),
        dict(army,key=P+"army",locator="20 April 1943 Army card, nonshared protected field and birth-year agreement; numbers withheld"),
        dict(tech,key=P+"tech",locator="PDF image 45, ordinary Army enlistment date and birth-year fields"),
        source(P+"ohs",OHS,"Philbrook Museum of Art",None,"Oklahoma Historical Society",None,
               "Museum opening, 25 October 1939, with Eugene Kingman as first director",B),
        source(P+"tulsa",TULSA,"Margaret A. and Martin Wiesendanger",None,"University of Tulsa Chapman Legacy Society",None,
               "Biographical paragraph names Eugene Kingman as director and gives period institutional wording",B),
        source(P+"exhibit",BROCHURE,"Eugene Kingman and the New York Times mural exhibition brochure",None,"Joslyn Castle, exhibition brochure","2016",
               "PDF image 2, Kingman biography: named work, commissions, birth year, Army and OSS",B),
        source(P+"collection",COLLECTION,"About Eugene Kingman Collection, LLC",None,"Eugene Kingman Collection (Artwork Archive)",None,
               "Artist’s pre-1939 teaching and exhibition commissions; different Army-entry year in biography",C),
    ]
    orgs=[
        dict(key=P+"philbrook",canonical_name="Philbrook Art Center",historical_name="Philbrook Art Center",
             aliases=["Philbrook Art Museum","Philbrook Museum of Art"],organization_type="art museum",sector="arts_and_culture",
             city="Tulsa",state_or_region="Oklahoma",country="United States",
             normalization_notes="University of Tulsa gives Philbrook Art Center as the contemporary name. Oklahoma Historical Society and the Joslyn Castle exhibition use the later museum name."),
        dict(key=P+"risd",canonical_name="Rhode Island School of Design",historical_name="Rhode Island School of Design",
             organization_type="art and design college",sector="academia_and_research",city="Providence",state_or_region="Rhode Island",country="United States"),
    ]
    fields=("organization_id","canonical_name","historical_name","aliases_json","organization_type",
            "sector","city","state_or_region","country","active_dates","normalization_notes")
    old,=db.execute(f"SELECT {','.join(fields)} FROM organizations WHERE organization_id=?",(PARKS,)).fetchall()
    org=dict(zip(fields,old))
    org["aliases"]=json.loads(org.pop("aliases_json"))
    orgs.append(dict(key=P+"parks",**org))
    identity=("The full nonshared field and literal name agree on the numbered filing. The Army birth year matches the Joslyn Castle exhibition’s artist biography, which independently names him in OSS. Two Army records share the bare name; neither source extends that corroboration to the unnumbered filing.")
    ambiguous=("The unnumbered row and the adjacent second lieutenant row have the same printed name and Box 407. ‘also AS’ is preserved as printed, not interpreted as a merger instruction or a separate identity. No protected field or original cross-reference independently links this filing to the museum director.")
    roles=[
        ("museum","Museum director","employment","philbrook","Philbrook Art Center","Documented as director at the 25 October 1939 opening",
         "Eugene Kingman was the first director of Philbrook Art Center when it opened in October 1939.",
         "The 1939 opening dates the job, not the appointment date. The artist chronology places it before Army and OSS work, but gives 1942 for entering the Army while the matched Army observation is dated April 1943. The last civilian job and exact transfer remain open.",
         ("ohs","tulsa","exhibit")),
        ("risd","Instructor in lithography and mural painting","employment","risd","Rhode Island School of Design","After Yale; before Tulsa move in 1939 per artist chronology",
         "Kingman taught lithography and mural painting at the Rhode Island School of Design before directing Philbrook.",
         "The exhibition and artist collection document teaching; the collection gives a three-year span without precise appointment dates. This is earlier work, not an immediate transfer.",
         ("exhibit","collection")),
        ("parks","Commissioned landscape painter","professional_affiliation","parks","National Park Service","Project exhibited in 1931; commission dates unknown",
         "Kingman painted landscapes on commission for the National Park Service while studying at Yale.",
         "The artist chronology dates exhibition of the work to 1931 and the exhibition brochure supports the commissioned project. That credit does not establish an agency staff job or payroll status.",
         ("exhibit","collection")),
    ]
    affiliations,claims=[],[]
    for tag,title,relation,orgname,found,precision,statement,timing,proof in roles:
        key=P+tag+"-role"
        affiliations.append(dict(key=key,person_id=NUMBERED,organization_key=P+orgname,organization_name_as_found=found,
            role_title=title,occupation=title,relationship_type=relation,date_precision=precision,
            pre_oss_temporal_basis="documented_prewar",identity_confidence="high_confidence",claim_confidence="high",
            source_quality=B,publication_status="published",research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=NUMBERED,affiliation_key=key,claim_type="other_pre_oss_affiliation",
            claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=identity,match_notes=identity,
            temporal_assessment=timing,claim_confidence="high",source_quality=B,publication_status="published",sources=[
                *[dict(source_key=P+t) for t in proof],dict(source_key=P+"index",support_type="context_only",locator_override="Printed p. 250, row 32, Box 407"),
                dict(source_key=P+"army",support_type="context_only"),dict(source_key=P+"tech",support_type="context_only")]))
    updates,attempts=[],[]
    for row,pid,confidence,status,note,action,read in (
        (32,NUMBERED,"high_confidence","documented_prewar_employer_found",identity,
         "Request the actual Philbrook departure date and the first Army and OSS orders in Box 407; do not assume the second filing is the same person.",7),
        (33,UNNUMBERED,"ambiguous","needs_identity_review",ambiguous,
         "Compare Box 407 original signed names and any reference that expands ‘also AS’. Keep both records and do not copy the museum career to this unresolved profile.",3),
    ):
        updates.append(dict(person_id=pid,identity_status=confidence,identity_evidence=note,research_status=status,
            manual_review_required=True,archival_review_priority="medium" if row==32 else "high",next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
            started_at=started,completed_at=completed,query_text=f"Eugene Kingman; printed p. 250/{row}; compare the two originals, Army evidence, Philbrook, Joslyn Castle exhibition and earlier work.",
            query_variant_type="historical_work_and_duplicate_review",outcome="source_reviewed",sources_reviewed=read,
            research_notes=note,rejection_reasons="Do not infer the immediate predecessor or copy an employer into an unlinked filing.",
            next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(d,access_date=DATE) for d in sources],organizations=orgs,
                affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts),(candidate,identity)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,required=True,type=Path)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,(cid,reason)=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerow(("candidate_match",cid,"accepted",reason,REVIEWER,bundle["bundle_version"]))
