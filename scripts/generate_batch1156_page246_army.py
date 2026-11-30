"""Adjudicate the page 246 Army comparisons and date four bounded occupations."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256, historical_entry_date
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1156-p246-army-"
OUT = ROOT / "research/evidence-page246-army_batch-1156_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1156_page246.csv"
REVIEWER = "Before OSS evidence review: page 246 Army and Italian archives"
KEMP_GROUP = "p246-william-g-kemp-b617"
HIGH = "high_confidence"
# Name, Army date/code if supported, census (same initial/total), specific
# review evidence and an original-record follow-up. No field value is logged.
CASES = {
    6: ("William G Kemp",None,None,4,84,
        "The shorter printed field yielded no hit under the leading-zero diagnostic. The nearby Jr. and Captain information is evidence for their own printed filing, not this one; a family relationship is not assumed.",
        "Inspect the two Box 398 originals separately, especially signed name and any cross-reference. Do not transfer the Junior’s occupation."),
    7: ("William G Kemp Jr.","140741","002",4,84,
        "Of four G. entries, only the exact nonshared field match also gives Jr. as printed; the less specific first Kemp line is preserved separately. Period theater discovery did not name an attributable company.",
        "Find a dated performance or signed employer statement in Box 398. Do not treat the indexed captain grade as his July 1941 entry grade."),
    9: ("James C Kemper","150542","097",1,14,
        "The exact nonshared field agrees, and all thirteen other given/surname Army hits have different initials. Namesake banking and retail-history discovery does not identify a workplace.",
        "Inspect the original civilian declaration in Box 398 for the actual organization and role; do not infer a banking or retail company."),
    13: ("Sidney S Kendall",None,None,0,2,
        "The seven-digit zero-prefix diagnostic has no hit; both Army names carry another middle initial. The generic lieutenant grade does not establish an Army branch or employer.",
        "Read the signed officer identifier and branch in Box 399; compare a dated appointment record."),
    22: ("Clyde Kennedy","300942","097",0,27,
        "Twenty-seven Army entries share the bare name. The exact field hit lacks independent corroboration. Same-name wartime Marine casualty discovery does not identify the filing or the civilian employer.",
        "Check a signed branch, birth year and unit in Box 399 before assigning any Army or Marine record."),
    25: ("Elton L Kennedy",None,None,1,3,
        "Independent Italian Resistance publications name Lieutenant Elton Kennedy in OSS, corroborating the distinctive given name, surname and rank. The shortened private field is unreconciled. The Italian records document OSS duty, not a preceding assignment.",
        "Pull Box 399 for the original full name, officer field, initial unit and civilian statement. Do not label the documented Italian OSS assignment pre-OSS."),
    27: ("Gordon A Kennedy","050243","175",3,14,
        "Three Army entries match A. and one omits an initial. Neither military nor civilian discovery independently identifies the dated field match.",
        "Find a unit and birth or service date from Box 399 before attaching any role or civilian category."),
    28: ("Herbert C Kennedy","281042","133",5,26,
        "Five Army entries match C. and four omit the initial. The exact match is an Enlisted Reserve Corps card; the shifted occupation is not attributed without a dated unit or second identifier.",
        "Check the original sergeant-grade record and Reserve-to-OSS chronology in Box 399; privately compare the correctly aligned fields."),
    29: ("Howard R Kennedy",None,None,1,33,
        "The printed eight-digit field has no exact hit. The lone R. Army entry is a name-only lead, not evidence of an employer.",
        "Review the original field, expanded middle name and branch or first unit in Box 399."),
    32: ("John W Kennedy",None,None,35,547,
        "The shortened-field diagnostic gives no hit. Thirty-five Army entries share W. and twenty-six lack a middle initial. Generic duty references cannot select this person.",
        "Find the original signed field and a wartime unit or birth year in Box 399 before linking a work record."),
    33: ("Leslie W Kennedy",None,None,0,7,
        "No exact field hit and the seven Army given/surname hits all use another initial. Modern and postwar namesakes do not document a pre-OSS role.",
        "Verify the original spelling, W., protected field and assignment in Box 399."),
    34: ("Malcolm G Kennedy","051242","992",1,4,
        "The exact nonshared field and only G. entry agree. The verified Reserve layout gives the student category. Differently initialized military authors are not used as identity evidence.",
        "Find contemporary enrollment evidence in Box 399 before naming a school; date his first OSS assignment separately."),
    40: ("Philip J Kennedy","300842","134",4,14,
        "Four Army entries share J. and one lacks an initial. No independent record resolves the field-matched clerical candidate to this indexed person.",
        "Check the signed original and dated prior unit or birthplace in Box 400 before attaching a civilian job or branch."),
    43: ("Robert P Kennedy",None,None,14,323,
        "The shortened-field diagnostic gave no hit. Fourteen Army entries share P. and eighteen lack an initial. Other Kennedy careers or general officer hits cannot identify this filing.",
        "Inspect the Box 400 cover sheet, signed number and branch. Corroborate another marker before attribution."),
    44: ("Temple R Kennedy","220243","175",1,1,
        "Only one Army entry has this distinctive given name and surname; it agrees on R. and the full nonshared printed field. The index gives Pfc, not necessarily the grade at Army entry.",
        "Find the signed civilian statement and precise workplace in Box 400. Check the first OSS orders rather than assuming the date."),
    46: ("William H Kennedy",None,None,41,437,
        "The exact printed field did not return an Army record. Forty-one Army entries share H. and seventeen lack an initial. The name and letter cannot distinguish careers.",
        "Use Box 400 to compare an independently documented birth year and unit or office before assigning an occupation."),
}
CATEGORIES={
    7:(170,"Actor","unknown"), 9:(171,"Manager or official, not elsewhere classified","unknown"),
    34:(304,"Student","student"), 44:(171,"Salesperson","unknown"),
}
ANPI="https://anpibologna.it/wp-content/uploads/2018/10/RESISTENZA_2011_4.pdf#page=8"
ITALY="https://e-review.it/sites/default/images/volumi/ereview2015.pdf#page=127"


def build(db, comparison, census):
    expected=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=expected or (
        census["payload_sha256"],census["army_records_audited"])!=expected or census["source_page"]!=246:
        raise ValueError("Use the pinned page 246 comparisons and name census.")
    rows={r["row"]:r for r in comparison["rows"] if r["page"]==246}
    if set(rows)!=set(CASES)|{1} or census["suffix_counts_by_printed_row"]["7"].get("both_agree")!=1:
        raise ValueError("The compared cohort or unique Junior spelling changed.")
    index,army,tech,codes=official()
    docs=[
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=246",locator="Printed p. 246, Boxes 398–400",
             archival_identifier="RG 226, Entry A1-224",rights_notes="Protected fields are not reproduced."),
        dict(army,key=P+"army",locator="Pinned Army Enlistment Records date and civilian occupation fields; protected fields omitted"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; date, civilian category and Reserve layout"),
        dict(codes,key=P+"codes",locator="PDF images 170–171 and 304, historical occupation and student categories"),
        source(P+"anpi",ANPI,"Resistenza, issue 4",None,"ANPI Provinciale di Bologna","2011",
               "PDF image 8, Elton Kennedy wartime identification; not a prior affiliation",B),
        source(P+"italy",ITALY,"E-Review, 2015 issue",None,"E-Review, Istituti Storici dell’Emilia-Romagna","2015",
               "PDF image 127 and discussion of wartime OSS liaison; not evidence of prior duty",C),
    ]
    updates,attempts,decisions,affiliations,claims=[],[],[],[],[]
    for number,(name,raw_date,code,initial,total,detail,action) in CASES.items():
        item=rows[number]
        source_id,person,display,box,rank,prior,group=db.execute("""
            SELECT r.source_record_id,p.person_id,p.display_name,r.box_number,r.rank_raw,p.research_status,p.possible_duplicate_group
            FROM source_records r JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE r.source_page=246 AND r.source_row_number=?
        """,(number,)).fetchone()
        tags={7:"Capt",13:"1st Lt",25:"1st Lt",28:"Sgt",44:"Pfc"}
        if (item["source_record_id"],item["person_id"],display,box,rank or "",prior,group,item["shared_identifier"]) != (
            source_id,person,name,398 if number<=9 else 399 if number<40 else 400,tags.get(number,""),
            "not_started",KEMP_GROUP if number in (6,7) else None,False
        ):
            raise ValueError(f"Indexed person or prior state changed on row {number}.")
        counts=census["counts_by_printed_row"][str(number)]
        if (counts.get("middle_agrees",0),sum(counts.values()))!=(initial,total):
            raise ValueError(f"Name census changed on row {number}.")
        identity=HIGH if number in CATEGORIES or number==25 else "probable" if raw_date else "ambiguous"
        status="occupation_only_found" if number in CATEGORIES else "requires_archival_review" if number==25 else "needs_identity_review"
        note=detail
        if raw_date:
            hit,=item["matches"]
            expected_layout="enlisted_reserve_corps" if number in (28,34) else "enlistment"
            if (item["comparison_basis"],hit["name_alignment"],hit["army_entry_date_code"],hit["civilian_occupation_code"],
                hit["private_card_context"]["layout"])!=("exact_eight_digit","name_agrees",raw_date,code,expected_layout):
                raise ValueError(f"Army evidence or layout changed on row {number}.")
            candidate,=db.execute("""
                SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
                AND json_extract(evidence_json,'$.source_record_id')=?
                AND json_extract(evidence_json,'$.bulk_record_ordinal')=?
                AND json_extract(evidence_json,'$.private_identifier_agreement')=1
            """,(person,source_id,hit["record_ordinal"])).fetchone()
            if number in CATEGORIES:
                note="The exact nonshared protected field agrees in both records. "+detail
            decisions.append((candidate,"accepted" if number in CATEGORIES else "probable",note))
        elif item["matches"] or item["comparison_basis"]!=(
            "seven_digit_zero_padded_lead" if number in (6,13,25,32,43) else "exact_eight_digit"
        ):
            raise ValueError(f"Negative comparison or its scope changed on row {number}.")
        if number in CATEGORIES:
            image,category,relation=CATEGORIES[number]
            day=historical_entry_date(raw_date)
            earlier=day<"1942-06-13"
            confidence="high" if earlier else "medium"
            publication="published" if earlier else "publish_qualified"
            timing=("The Army entry predates the formal creation of OSS." if earlier else
                    "The entry date follows the formation of OSS; the individual's first OSS date is not established.")
            timing+=" The category gives no named workplace or school and does not date the duration of the work or study."
            key=P+f"{number}-occupation"
            text=f"The Army entry dated {day} records the civilian category: {category.lower()}."
            affiliations.append(dict(key=key,person_id=person,role_title=category,occupation=category,
                relationship_type=relation,date_precision=f"Recorded on {day}; duration unknown",
                pre_oss_temporal_basis="documented_prewar" if earlier else "temporal_relation_uncertain",
                identity_confidence=identity,claim_confidence=confidence,source_quality=A,
                publication_status=publication,research_notes=timing))
            claims.append(dict(key=key+"-claim",person_id=person,affiliation_key=key,claim_type="occupation",
                claim_text=text,evidence_paraphrase=text,identity_match_assessment=note,match_notes=note,temporal_assessment=timing,
                claim_confidence=confidence,source_quality=A,publication_status=publication,sources=[
                    dict(source_key=P+"index",support_type="context_only",locator_override=f"Printed p. 246, row {number}, Box {box}"),
                    dict(source_key=P+"army",locator_override=f"Dated matched record, {day}"),
                    dict(source_key=P+"tech",support_type="context_only"),
                    dict(source_key=P+"codes",locator_override=f"PDF image {image}, category {code[0]}-{code[1:]}"),
                ]))
        updates.append(dict(person_id=person,identity_status=identity,identity_evidence=note,research_status=status,
            archival_review_priority="medium" if number in CATEGORIES else "high",manual_review_required=True,next_action=action))
        attempts.append(dict(key=P+f"attempt-{number}",person_id=person,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=DATE+"T13:57:50-05:00",completed_at=DATE+"T14:04:15-05:00",
            query_text=f"Printed p. 246/{number}, Box {box}: {name}; Army field and corrected name comparisons, wartime and occupation discovery."
                       +(" Italian Resistance journal and research volume." if number==25 else ""),
            query_variant_type="exact_field_role_and_identity_review",outcome="source_reviewed",
            sources_reviewed=4 if number in CATEGORIES or number==25 else 3 if number==28 else 2,
            research_notes=note+(f" Opened sources: {ANPI}; {ITALY}." if number==25 else ""),
            rejection_reasons="No exact employer or immediate assignment established." if number in CATEGORIES else note,
            next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(d,access_date=DATE) for d in docs],
                claims=claims,affiliations=affiliations,person_updates=updates,research_attempts=attempts),decisions


if __name__=="__main__":
    pa=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        pa.add_argument("--"+flag,type=Path,required=True)
    args=pa.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()))
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,detail,REVIEWER,bundle["bundle_version"]) for cid,decision,detail in decisions)
