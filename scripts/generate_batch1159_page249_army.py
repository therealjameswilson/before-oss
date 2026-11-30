"""Adjudicate page 249 Army leads and distinguish occupation, identity and dates."""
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

P = "b1159-p249-army-"
OUT = ROOT / "research/evidence-page249-army_batch-1159_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1159_page249_army.csv"
REVIEWER = "Before OSS evidence review: page 249 Army occupations and alternate identities"
PETER = "https://www.marshallfoundation.org/wp-content/uploads/2014/06/Kim_Peter.pdf#page=2"
PETER_BIO = "https://www.marshallfoundation.org/articles-and-features/peter-kims-forgotten-mission/"
MCCUNE = "https://manoa.hawaii.edu/koreanstudies/wp-content/uploads/2024/11/008.2-GM-McCune-Paper-Finding-aid_2023.pdf#page=44"
I,R,O = "needs_identity_review","requires_archival_review","occupation_only_found"
CASES = {
 # printed name, agreeing initials, given/surname total, disposition, identity, search families, finding, action
 1: ("Albion L Kilbreth",1,1,I,"conflicting","Albion L. Kilbreth / Albion Kilbreth; historical press and Army",
     "An eight-character field matches a substantively different Army name. The single initialized name result does not have that corroborating field. Neither result identifies a workplace.",
     "Check the original field, full L. and dated first assignment in Box 403; keep the two Army leads separate."),
 3: ("Joseph M Kilcourse",1,1,O,"high_confidence","Joseph M. Kilcourse / Joseph Kilcourse; Reserve records and sales work",
     "The distinctive initialized name and nonshared field agree in the sole given/surname entry. The correct Reserve layout dates the reported category, not the beginning of the job.",
     "Look for the specific salesperson employer, scope and first OSS dates in Box 403."),
 6: ("Kale K Kilfoy",1,1,O,"high_confidence","Kale K. Kilfoy / Kale Kilfoy; wartime newspapers, sales and Army",
     "The precise initialized name and nonshared field agree with the sole Army given/surname result. The code distinguishes sales clerks from the more general salesperson category.",
     "Locate the employer or shop on the signed civilian statement and first OSS date in Box 403."),
 7: ("William F Kilgore",2,34,I,"conflicting","William F. Kilgore; wartime service and historical employment",
     "The eight-character comparison matches a substantively different Army name. Two of 34 given/surname entries have F.; neither is corroborated by the field match.",
     "Read the signed full F., original field label and first assignment in Box 404 before attributing an Army or civilian career."),
 9: ("George A Kilkenny Jr.",1,1,O,"high_confidence","George A. Kilkenny Jr. / George Kilkenny; dated sales and wartime records",
     "The nonshared field, initial and Junior suffix all agree. The date recorded by the Army is before OSS formation; no business is named by the civilian code.",
     "Find the signed employer and specific work in Box 404; do not treat general sales as an industry or employer."),
 15: ("Anna Kim",0,0,R,"unresolved","Anna Kim; women's military and wartime occupational discovery; a bounded A-prefix eligibility check",
      "The shorter printed A-prefixed field is outside the tested format; it did not receive an ordinary field comparison. The name alone does not establish an Army component or a civilian job.",
      "Read the full original field, first duty office and alternate name where documented in Box 404."),
 16: ("Chester H Kim",1,2,O,"high_confidence","Chester H. Kim / Chester Kim; wartime archives and occupation",
      "The exact nonshared field matches the sole H. in the Army given/surname results. The broad February 1945 category is not a specific profession, shared career or OSS work title.",
      "Confirm the civilian declaration and first assignment of this individual in Box 404."),
 18: ("David C Kim",1,2,O,"high_confidence","David C. Kim / David Kim; wartime records and occupational discovery",
      "Nonshared field and C. agree; the other given/surname Army entry has a different initial. The February 1945 field is not evidence of a specific profession or joint OSS assignment.",
      "Check the actual civilian role, employer and first OSS assignment in Box 404."),
 19: ("Jacob S Kim",0,0,I,"ambiguous","Jacob S. Kim; George McCune correspondence finding aid, historical employment and wartime discovery",
      "The University of Hawaiʻi finding aid lists a letter dated June 25, 1942, from Jacob S. Kim. The catalog entry itself does not link its writer to the unnumbered index or establish what he did for work.",
      "Read the letter in the McCune papers, then compare an independent marker such as full name, prior institution or assignment in Box 404."),
 22: ("Peter Kim",0,8,I,"ambiguous","Peter Kim; Marshall Library personnel chronology, contemporary China work and Army comparison",
      "No seven-digit Army diagnostic hit; eight Army records match the bare name. Marshall Library records and a separate institutional article identify relief and Swiss consular work for an Army Peter Kim in China. They do not link that career to the printed field or an actual OSS posting for this index row.",
      "Check the original field and wartime unit in Box 404 against the Marshall collection before attributing the Swiss consulate or any Shanghai work."),
 23: ("Shoon K Kim",1,1,O,"high_confidence","Shoon K. Kim / Shoon Kim; wartime Army, academic namesakes and professional discovery",
      "The exact nonshared field and only initialized Army given/surname result agree. The paper category does not support attaching the later namesake chemistry publications or picking a profession.",
      "Verify the full K., civilian work declaration and actual first OSS dates in Box 404."),
 24: ("John Kimar",0,1,O,"high_confidence","John Kimar; wartime records and mechanic or repair work discovery",
      "The sole literal given/surname result agrees with the nonshared field. The broad mechanic or repair field does not identify a trade specialization, shop or industry.",
      "Consult the original signed locale, employer and first OSS assignment in Box 404."),
 26: ("Edward N Kimball",1,15,I,"ambiguous","Edward N. Kimball / Edward Kimball; captain, wartime officer rolls and period work",
      "No bounded padded field result. One of 15 given/surname Army records uses N. This is not a branch or appointment match to the captain.",
      "Inspect the original branch, commission, field type and prior assignment in Box 404."),
 34: ("John L Kimney",0,0,I,"conflicting","John L. Kimney / John Kimney; military and period work discovery; variant spellings not substituted",
      "A substantially different Army name shares the printed field; there is no matching literal given/surname record. Neither is grounds for correcting the index or choosing a civilian category.",
      "Compare the signature and field in Box 404 before deciding whether there is a transcription or filing issue."),
 38: ("Reginald S Kincheloe",1,1,O,"high_confidence","Reginald S. Kincheloe / Reginald Kincheloe; period locality, directories and Army",
      "The unique initialized name and nonshared field agree. The Army date precedes OSS formation. The civilian category lists multiple establishment types and does not specify a restaurant.",
      "Use Box 405 to check the signed employer and workplace type rather than picking one from the code."),
 40: ("Florend E Kindell",1,1,I,"ambiguous","Florend E. Kindell / Florend Kindell; wartime rosters, technical sergeant and employment",
      "The sole initialized Army name leads to a possible namesake, but the index does not give a field and the grade alone is not corroboration of military or civilian chronology.",
      "Check the signed full E., branch and service details in Box 405 before attaching a civilian record."),
 41: ("Jacob F Kinder",1,1,I,"probable","Jacob F. Kinder / Jacob Frederick Kinder; Master Sergeant, period military archive and employment",
      "The seven-digit diagnostic yields one same-name and initial lead, not an exact printed field. Its November 1945 record date is after formal OSS dissolution, so the coded civilian role is not pre-OSS evidence.",
      "Verify the original field and earlier orders, and find genuinely pre-OSS occupation evidence in Box 405."),
 42: ("Margaret Kinderman",0,0,R,"unresolved","Margaret Kinderman; women's military service and historical occupation; literal A-prefix diagnostic",
      "The targeted printed-prefix diagnostic returned no qualified candidate and there is no exact Army given/surname record. Neither is a conclusion about her service or prior work.",
      "Check the original prefix and branch and request the signed prior employment statement in Box 405."),
 44: ("Austin F King",0,8,I,"ambiguous","Austin F. King; WWII Army, archives and dated work discovery",
      "The exact field returned no match. Five given/surname results differ in initial and three omit it; general namesake war and employment records cannot establish the F. identity.",
      "Find the full F., branch and original field type in Box 405 before attributing a unit or prior employer."),
 46: ("David W King",8,118,I,"ambiguous","David W. King; lieutenant colonel, Army/OSS and period work discovery",
      "Eight Army given/surname entries agree with W., and 17 lack an initial. The six-character field was not coerced into an exact Army identifier. A grade, initials and surname do not distinguish these careers.",
      "Verify original commission and field label, full W., and previous assignment or civilian employer in Box 405."),
}
ROLES = {
 3: ("010842","175",171,"Salesperson","enlisted_reserve_corps"),
 6: ("060143","170",171,"Sales clerk","enlistment"),
 9: ("280241","175",171,"Salesperson","enlistment"),
 16: ("140245","068",171,"Semiprofessional occupation, not elsewhere classified","enlistment"),
 18: ("150245","068",171,"Semiprofessional occupation, not elsewhere classified","enlistment"),
 23: ("150245","068",171,"Semiprofessional occupation, not elsewhere classified","enlistment"),
 24: ("020643","983",177,"Mechanic or repair work, not elsewhere classified","enlistment"),
 38: ("280542","229",172,"Kitchen worker in a hotel, restaurant, railroad, steamship or related establishment, not elsewhere classified","enlistment"),
}
CONFLICTS = {1,7,34}
NO_HIT = {22:"seven_digit_zero_padded_lead",26:"seven_digit_zero_padded_lead",44:"exact_eight_digit"}
CONTEXT={19:[MCCUNE],22:[PETER,PETER_BIO]}


def build(db, comparison, census, waac, started, completed):
    expected=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=expected or (
        census["payload_sha256"],census["army_records_audited"])!=expected or census["source_page"]!=249:
        raise ValueError("Use pinned page 249 evidence.")
    for number, check in zip((15,42),waac):
        if (check["bulk_file_sha256"],check["bulk_records_scanned"],check["source_page"],check["row_start"],check["row_end"],
            check["eligible_index_rows"],check["waac_printed_prefix_fields_considered"],check["identity_candidates_total"]) != (
            *expected,249,number,number,int(number==42),int(number==42),0):
            raise ValueError(f"Recheck A-prefix eligibility on row {number}.")
    if census["suffix_counts_by_printed_row"]["9"].get("both_agree")!=1:
        raise ValueError("Check the documented Junior suffix.")
    items={v["row"]:v for v in comparison["rows"] if v["page"]==249}
    index,army,tech,codebook=official()
    docs=[
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=249",locator="Printed p. 249, Boxes 403–405"),
        dict(army,key=P+"army",locator="Pinned Army bulk civilian occupation entries and dated identity comparisons"),
        dict(tech,key=P+"tech",locator="PDF images 44–46, ordinary and Reserve card layouts"),
        dict(codebook,key=P+"codes",locator="PDF images 171, 172 and 177, period civilian categories"),
        source(P+"mccune",MCCUNE,"Inventory of the George M. McCune Papers",None,"University of Hawaiʻi at Mānoa Center for Korean Studies",None,
               "PDF image 44, Jacob S. Kim to George M. McCune, 25 June 1942, finding aid only",B),
        source(P+"peter",PETER,"Papers of Peter Kim",None,"George C. Marshall Library",None,
               "PDF image 2, biographical chronology; not linked to this index row",B),
        source(P+"peter-bio",PETER_BIO,"Peter Kim’s Forgotten Mission",None,"George C. Marshall Foundation",None,
               "Early career section: relief work, consulate, and enlistment; not attributed to the indexed person",C),
    ]
    affiliations,claims,updates,attempts,decisions=[],[],[],[],[]
    for row,(name,init,total,status,identity,query,note,action) in CASES.items():
        src,pid,shown,box,prior=db.execute("""
            SELECT r.source_record_id,p.person_id,p.display_name,r.box_number,p.research_status
            FROM source_records r JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE r.source_page=249 AND r.source_row_number=?
        """,(row,)).fetchone()
        counts=census["counts_by_printed_row"][str(row)]
        if (shown,box,prior,counts.get("middle_agrees",0),sum(counts.values()))!=(
            name,403 if row<=6 else 404 if row<=34 else 405,"not_started",init,total):
            raise ValueError(f"Printed or census evidence changed on row {row}.")
        item=items.get(row)
        if row in NO_HIT and (item["comparison_basis"]!=NO_HIT[row] or item["matches"]):
            raise ValueError(f"Recheck negative comparison on row {row}.")
        if row==41:
            only,=item["matches"]
            if (item["comparison_basis"],only["name_alignment"],only["army_entry_date_code"])!=(
                "seven_digit_zero_padded_lead","name_agrees","161145"):
                raise ValueError("Check the dated short-field lead for Kinder.")
        if row in CONFLICTS or row in ROLES:
            hit,=item["matches"]
            if (item["source_record_id"],item["person_id"],item["comparison_basis"],item["shared_identifier"],
                hit["name_alignment"],hit["name_conflict_class"])!=(
                src,pid,"exact_eight_digit",False,
                "name_conflict" if row in CONFLICTS else "name_agrees",
                "substantive_name_difference" if row in CONFLICTS else "not_a_name_conflict"):
                raise ValueError(f"Identity comparison changed on row {row}.")
            cid,=db.execute("""
                SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
                AND json_extract(evidence_json,'$.source_record_id')=?
                AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'
            """,(pid,src,hit["record_ordinal"])).fetchone()
            decisions.append((cid,"conflicting" if row in CONFLICTS else "accepted",note))
        if row in ROLES:
            raw,code,image,label,layout=ROLES[row]
            if (raw,code,layout)!=(hit["army_entry_date_code"],hit["civilian_occupation_code"],hit["private_card_context"]["layout"]):
                raise ValueError(f"Army date, category or layout changed on row {row}.")
            day=historical_entry_date(raw)
            before=day<"1942-06-13"
            grade,publish=("high","published") if before else ("medium","publish_qualified")
            card="Army Reserve entry" if layout=="enlisted_reserve_corps" else "Army entry"
            timing=("This Army entry predates formal OSS formation." if before else
                    "This entry postdates OSS formation; first individual OSS service is not established by the record.")
            timing+=" The category gives no employer, job duration, or last civilian role."
            key=P+f"{row}-occupation"
            statement=f"The {card} dated {day} records the civilian category: {label.lower()}."
            affiliations.append(dict(key=key,person_id=pid,role_title=label,occupation=label,relationship_type="unknown",
                 date_precision=f"Recorded {day}; duration unknown",pre_oss_temporal_basis="documented_prewar" if before else "temporal_relation_uncertain",
                 identity_confidence=identity,claim_confidence=grade,source_quality=A,publication_status=publish,research_notes=timing))
            claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_type="occupation",claim_text=statement,
                evidence_paraphrase=statement,identity_match_assessment=note,match_notes=note,temporal_assessment=timing,
                claim_confidence=grade,source_quality=A,publication_status=publish,sources=[
                   dict(source_key=P+"index",support_type="context_only",locator_override=f"Printed p. 249, row {row}, Box {box}"),
                   dict(source_key=P+"army",locator_override=f"Dated {card}, {day}"),
                   dict(source_key=P+"tech",support_type="context_only"),
                   dict(source_key=P+"codes",locator_override=f"PDF image {image}, civilian category {code[0]}-{code[1:]}"),
                ]))
        context=CONTEXT.get(row,[])
        inspected=" Inspected context: "+"; ".join(context)+"." if context else ""
        updates.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,research_status=status,
            archival_review_priority="medium" if row in ROLES else "high",manual_review_required=True,next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
            started_at=started,completed_at=completed,query_text=f"Printed p. 249/{row}, Box {box}: {query}; pinned name comparison.",
            query_variant_type="dated_record_and_identity_review",outcome="source_reviewed",sources_reviewed=(4 if row in ROLES else 2)+len(context),
            research_notes=note+inspected,rejection_reasons="No reliably named pre-OSS employer identified; preserve the comparison's limitations.",
            next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(d,access_date=DATE) for d in docs],
                affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts),decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census","anna-prefix","margaret-prefix"):
        parser.add_argument("--"+flag,required=True,type=Path)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                               [json.loads(p.read_text()) for p in (args.anna_prefix,args.margaret_prefix)],args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",newline="",encoding="utf-8") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,value,note,REVIEWER,bundle["bundle_version"]) for cid,value,note in decisions)
