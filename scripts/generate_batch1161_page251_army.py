"""Resolve the dated, exact-field civilian categories on page 251."""
import argparse
from contextlib import closing
import csv
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256, historical_entry_date
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import DATE
from scripts.generate_batch1161_page251_kishinami import UCLA

P = "b1161-p251-army-"
OUT = ROOT / "research/evidence-page251-army_batch-1161_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1161_page251_army.csv"
REVIEWER = "Before OSS evidence review: page 251 dated Army occupations and students"
RESERVE, ORDINARY = "enlisted_reserve_corps", "enlistment"

# Printed name, raw date, civilian category, codebook image, role, card layout,
# agreeing-initial count and total name results. Never store the protected field.
ROLES = {
    8: ("Charles J Kirk","050443","878",174,"Machine-shop or related work, not elsewhere classified",ORDINARY,2,53),
    9: ("Doyle F Kirk","061244","992",304,"Student",ORDINARY,1,4),
    10: ("Elmer L Kirk","091142","137",171,"Stenographer or typist",RESERVE,3,14),
    14: ("Karl F Kirk","271142","992",304,"Student",RESERVE,1,3),
    15: ("William D Kirkland","081141","736",174,"Chauffeur or bus, taxi, truck, or tractor driver",ORDINARY,1,50),
    22: ("Robert C Kirkpatrick","091242","118",171,"General industry clerk",ORDINARY,4,58),
    23: ("William R Kirkpatrick","060743","074",171,"Store buyer or store department head",ORDINARY,5,57),
    25: ("William M Kirn","090342","727",174,"Construction or maintenance painter",ORDINARY,2,4),
    28: ("John R Kirsch","040643","992",304,"Student",RESERVE,2,13),
    33: ("George Kirtson","130443","797",175,"Apprentice in other construction or hand trades",ORDINARY,0,1),
    35: ("Johnnie Kiser","220442","831",173,"Sawmill work, not elsewhere classified",ORDINARY,0,1),
    37: ("James L Kish","200443","543",174,"Streetcar, subway, or elevated railway motorman",ORDINARY,2,10),
    39: ("John M Kishel","211242","922",174,"Mineral extraction work, not elsewhere classified",ORDINARY,1,6),
    40: ("Wilbert H Kishinami","230343","105",171,"General office clerk",ORDINARY,1,1),
    42: ("Ray M Kisner","150443","591",175,"Manufacturing foreman",ORDINARY,1,2),
    44: ("John J Kissell","140743","992",304,"Student",ORDINARY,3,8),
}


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pinned = (ARMY_BULK_SHA256, ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != pinned or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    ) != (*pinned,251):
        raise ValueError("Use the pinned page 251 comparisons.")
    items={v["row"]:v for v in comparison["rows"] if v["page"]==251}
    if {r for r,item in items.items() if item["matches"]} != set(ROLES)|{27}:
        raise ValueError("Unaccounted Army crosswalk result.")
    index,army,tech,codes=official()
    docs=[
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=251",
             archival_identifier="RG 226, Entry A1-224, Boxes 407–409",locator="Printed p. 251; name, rank and box visually checked"),
        dict(army,key=P+"army",locator="Exact nonshared field with agreeing name, dated Army cards"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; distinguish Army Reserve from ordinary enlistment"),
        dict(codes,key=P+"codes",locator="PDF images 171, 173–175, 304; historical category definitions"),
        source(P+"kishinami-memo",UCLA,"Holding of American-born Japanese troops now at Camp Shelby, Miss. pending further investigation",
               "E. P. Connelly, OSS Personnel Procurement Branch","UCLA Asian American Studies Center, Kochiyama Digital Archive",
               "1943-11-11","Cover and attached roll, image 2: exact match and release of no transfer on this date",A),
    ]
    affiliations,claims,updates,attempts,decisions=[],[],[],[],[]
    for r,(expected,raw,code,image,role,layout,agree,total) in ROLES.items():
        src,pid,name,box,status,confidence,prior=db.execute("""
           SELECT s.source_record_id,p.person_id,p.display_name,s.box_number,p.research_status,
                  p.identity_status,p.research_attempt_number
           FROM source_records s JOIN person_source_links l USING(source_record_id)
           JOIN person_entities p USING(person_id) WHERE s.source_page=251 AND s.source_row_number=?
        """,(r,)).fetchone()
        item=items[r]
        hit,=item["matches"]
        counts=census["counts_by_printed_row"][str(r)]
        if (src,pid,name,box,counts.get("middle_agrees",0),sum(counts.values())) != (
            item["source_record_id"],item["person_id"],expected,407 if r<=9 else 408 if r<=43 else 409,agree,total
        ) or (item["comparison_basis"],item["shared_identifier"],hit["name_alignment"],hit["army_entry_date_code"],
            hit["civilian_occupation_code"],hit["private_card_context"]["layout"]) != (
            "exact_eight_digit",False,"name_agrees",raw,code,layout
        ):
            raise ValueError(f"Recheck original row, category and card type at {r}.")
        if r==40:
            if (status,confidence,prior)!=("requires_archival_review","confirmed",2):
                raise ValueError("Preserve Kishinami’s reviewed Camp Shelby posting.")
        elif status not in ("in_progress","candidate_found") or prior!=1:
            raise ValueError(f"Use the already-discovered, not yet reviewed cohort at {r}.")
        candidate,=db.execute("""
            SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.source_record_id')=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
        """,(pid,src,hit["record_ordinal"])).fetchone()
        note="The nonshared protected field and name agree with the dated Army card."
        if r==14:
            note+=" The Karl E. filing is a different initialized name and receives no copied claim."
        if r==40:
            note+=" The matching November 1943 recruitment memorandum independently confirms the identity."
        decisions.append((candidate,"accepted",note))
        day=historical_entry_date(raw)
        chronologically_preoss=day<"1942-06-13" or r==40
        card="Army Reserve entry" if layout==RESERVE else "Army entry"
        timing=f"Category recorded at {card} on {day}. "
        if r==40:
            timing+="This predates his documented pending OSS recruitment in November 1943. "
        elif chronologically_preoss:
            timing+="The card predates formal OSS establishment. "
        else:
            timing+="The card postdates OSS formation, and the person's first OSS date is unknown. "
        if code=="992":
            timing+="No school, degree, or paid employment is recorded."
        elif code=="922":
            timing+="The broad mineral category is not a named employer, mine, or specific resource; it does not establish oil-company employment."
        else:
            timing+="No employer, job duration, or last civilian role is recorded."
        key=P+f"{r}-civilian"
        certainty="confirmed" if r==40 else "high_confidence"
        grade="high" if chronologically_preoss else "medium"
        publish="published" if chronologically_preoss else "publish_qualified"
        affiliations.append(dict(key=key,person_id=pid,role_title=role,occupation=role,
            relationship_type="student" if code=="992" else "unknown",date_precision=f"Recorded {day}; duration unknown",
            immediate_pre_oss=False,last_civilian_pre_service=False,
            pre_oss_temporal_basis="documented_prewar" if chronologically_preoss else "temporal_relation_uncertain",
            identity_confidence=certainty,claim_confidence=grade,source_quality=A,publication_status=publish,research_notes=timing))
        statement=f"The {card} dated {day} records the civilian category: {role.lower()}."
        citations=[
            dict(source_key=P+"index",support_type="context_only",locator_override=f"Printed p. 251, row {r}, Box {box}"),
            dict(source_key=P+"army",locator_override=f"Dated {card}, {day}"),
            dict(source_key=P+"tech",support_type="context_only"),
            dict(source_key=P+"codes",locator_override=f"PDF image {image}, category {code[0]}-{code[1:]}"),
        ]
        if r==40:
            citations.append(dict(source_key=P+"kishinami-memo",support_type="context_only"))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_type="occupation",
            claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=note,match_notes=note,
            temporal_assessment=timing,claim_confidence=grade,source_quality=A,publication_status=publish,sources=citations))
        field="school" if code=="992" else "employer"
        action=f"Box {box}: find the signed prior statement, specific {field} and original entry or transfer dates."
        if r==40:
            action=("Box 408: compare the Camp Shelby files for first OSS assignment, confirm the 1937 charter signatories, "
                    "and locate the civilian employer or full 1940 Waialua census entry.")
        updates.append(dict(person_id=pid,identity_status=certainty,
            identity_evidence=note if r!=40 else None,
            research_status="requires_archival_review" if r==40 else "occupation_only_found",
            manual_review_required=True,archival_review_priority="medium",next_action=action))
        attempts.append(dict(key=P+f"attempt-{r}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=prior+1,started_at=started,completed_at=completed,
            query_text=f"Printed p. 251/{r}, Box {box}: {name}; exact Army name/field comparison, dated card, layout and civilian code.",
            query_variant_type="army_record_and_temporal_review",outcome="source_reviewed",sources_reviewed=len(citations),
            research_notes=note+" "+timing,rejection_reasons="A dated civilian category is not a named employer or transfer order.",
            next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(doc,access_date=DATE) for doc in docs],
                affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts),decisions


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
