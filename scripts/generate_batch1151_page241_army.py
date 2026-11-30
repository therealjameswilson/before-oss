"""Individually reviewed Army identity and civilian observations for page 241."""
import argparse
import csv
import json
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT
from scripts.generate_batch1138_page228_army import DATE

P = "b1151-p241-army-"
OUT = ROOT / "research/evidence-page241-army_batch-1151_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1151_page241.csv"
REVIEWER = "Before OSS archival reviewer"
# Printed row: box, active person, exact candidate, and initials/names as filed.
PEOPLE = {
    2: (391,"e7cbfd92-bbe4-5721-b483-cea766b7121e","2f82c3ca-e4a4-5c50-bc89-18840b8cf9ea","Cyril V. Karadjoff"),
    4: (391,"bff9e3ac-da93-591c-8494-113fb927482f","0a2ff8e7-a5b5-5663-a87e-364cb33616f0","George C. Karakitsos"),
    9: (391,"1e8c5a23-1bf8-578a-97ee-46aa8199228d","3a623af9-a013-5707-b8c6-66950838fd08","Monroe Karasik"),
    10: (391,"37fc6999-455f-587e-9b7e-82352ff9958e","fe2a630c-f8d0-58ff-863d-5a41d12d95a8","Albert Karasz"),
    11: (391,"ddabce5a-5e5c-54db-8e65-a99a61de43ee","b7990fe4-a336-5b9f-a9e9-143bbc67718d","John Karasz"),
    13: (391,"fa7a7572-2cf1-5cd2-8df1-b08c41fbcb83","9c1c4462-3762-5f90-8567-3f9350a71f27","Arthur L. Karavoulias"),
    15: (391,"74619146-c52a-5b40-9ef0-3b3bdd3d62a6","ec2feba6-ec62-5655-a203-22c175411448","Edmund J. Karchesky"),
    18: (391,"066c2e71-7d03-588b-a904-b8dcd36dc08b","e77100a8-5c5f-5291-a26d-003f0bd4d386","William J. Karges"),
    20: (391,"85a6882d-6a4d-5c98-ac3b-6c1aee84d1e8","fc914f33-8887-557b-8666-70e17d8c4245","Charles E. Karins"),
    22: (391,"9f4390cc-fc77-5ae4-bb95-f0fa219f7cee","bd35ea2e-9f60-5dc0-85c6-3ba2e268a1d1","Jacob A. Karl"),
    28: (392,"24d25c8d-afe8-5e73-b3d6-e0366342dbd6","f7934dfc-b35d-5b49-a707-17f672fb82bb","George Karney"),
    29: (392,"beb880b6-bdca-5f57-a754-5c8a60eee714","32225649-7354-5885-8723-ceb048b9cae3","William J. Karp"),
    30: (392,"41ab4738-9978-5ad5-bd10-b984b970687c","b081c263-882f-5e5a-9599-4e50a87979db","Michael Karpach"),
    35: (392,"8e8455b4-4e0a-5f6c-b83a-56bdfaa33dfc","a528609f-d8ae-50dd-9c25-ea12f5c0846f","John C. Karsen"),
    36: (392,"002939b9-e43b-5afb-bfd5-ef9611185fef","b75edd22-5403-5631-bcc2-5487aa8a6eb2","William E. Karslo"),
    43: (392,"c4622cb2-675a-5f54-acb1-f70f43e0fac3","ee47c363-cbd1-5506-82e0-6022e2c024e2","Charles R. Kary"),
    44: (392,"cd39a52b-63be-53f8-a9f2-f480e98b035f","d458871d-5cb2-546b-8658-05490a8a410d","James T. Karzes"),
    45: (392,"7cec2886-bd7e-53a2-8744-68c966fc05d3",None,"Leonard A. Kasabucki"),
}
# Date of observation, three-digit category, PDF image, normalized group,
# and the next evidence that might narrow it to a named affiliation.
OBSERVATIONS = {
    2: ("1941-04-18","580",175,"Airplane mechanic or repairer","Check a pre-service work statement and period aviation payrolls; no airport, employer or license is named."),
    10: ("1943-02-18","048",171,"Draftsman","Check the work statement for the kind of drafting, the employer and the date of first OSS duty."),
    11: ("1943-02-12","992",304,"Student","Confirm the school and student dates; the Army entry does not establish that a memorial with an added middle initial records this person."),
    13: ("1943-05-24","992",304,"Student","Look for a school record corroborated by the personnel file rather than assuming enrollment from the category."),
    15: ("1942-01-23","170",171,"Sales clerk","Seek the store or other sales employer. A later directory entry cannot date a 1942 job."),
    20: ("1943-03-04","105",171,"General office clerk","Check the file for the name of the office, duties and dates; the code does not identify a government or private office."),
    22: ("1943-07-08","992",304,"Student","Locate the school and date of first OSS duty. The differently initialed Army entry is not used."),
    28: ("1943-04-22","677",174,"Metal filer, grinder, buffer, or polisher","Compare the employer and particular craft in the file. The code does not identify a plant or manufacturer."),
    35: ("1942-09-26","221",172,"Bartender","Find the original employer or venue declaration; the category does not establish ownership of a business."),
    36: ("1943-04-07","776",175,"Inspector, not elsewhere classified","Seek the type of inspection and the employer. Do not infer a factory, agency or industry from the residual category."),
    43: ("1943-07-26","016",170,"Civil engineer","Find the employer or firm and date the OSS assignment. The other middle initial is not adopted; no entry grade is inferred from the damaged grade field."),
}
# Census tuple: compatible middle initial, different initial, absent initial,
# or total when no middle initial appears in the printed row.
CENSUS = {
    2:(1,0,0,0), 4:(1,0,0,0), 9:(0,0,0,1), 10:(0,0,0,1), 11:(0,0,0,1),
    13:(1,0,0,0), 15:(1,0,0,0), 18:(3,2,0,0), 20:(1,0,0,0), 22:(1,1,0,0),
    28:(0,0,0,1), 29:(2,4,11,0), 30:(0,0,0,2), 35:(1,0,0,0), 36:(1,0,0,0),
    43:(1,1,0,0), 44:(0,0,1,0), 45:(0,0,0,0),
}
OTHER = {
    18: ("needs_identity_review","probable","probable",
         "One exact-field candidate agrees with the name, but three Army entries share the initials and two carry a different middle initial. "
         "The exact candidate's date field is not a valid calendar date. No civilian history is transferred.",
         "Compare the signed name, location, service date and work declaration in Box 391 before attributing the occupation."),
    29: ("needs_identity_review","probable","probable",
         "An exact-field candidate matches the initialized name, but 17 Army entries share the first and last names, two with J. "
         "No independent identifying facts tie a civilian record to the OSS filing.",
         "Compare the original signed identifier and civilian work form. Do not substitute a directory namesake."),
    30: ("needs_identity_review","probable","probable",
         "The exact field reaches Michael Karpach, but the Army file has two entries under that uninitialed name. "
         "No dated civilian document or additional OSS identifier distinguishes them.",
         "Check the signed name, location and original work statement; keep the regimental namesake lead separate."),
    44: ("needs_identity_review","probable","probable",
         "The exact-field candidate agrees on James Karzes but omits the indexed T. The bulk file contains one entry for that first and last name; "
         "its omitted initial has not been independently resolved.",
         "Confirm the middle initial or full name with the original Box 392 filing before treating the Army entry as this person's."),
    45: ("requires_archival_review","unresolved",None,
         "The printed field is short. An exploratory comparison after adding a leading zero reached a substantively different name. "
         "No compatible name entry was found in the pinned Army file. The printed information remains unchanged.",
         "Check the original field and Army duty orders in Box 392. A no-hit or a different name in this bulk file does not establish that he did not serve."),
}
PRIOR = {
    4: "Exact nonshared field, matching name and middle initial, and independent contemporaneous OSS Group VI roster already reviewed in the page 241 careers bundle.",
    9: "Exact nonshared field, unique full name and independent Justice Department, Dartmouth and congressional chronology already reviewed in the Karasik bundle.",
}


def validate_inputs(db, comparison, census):
    if (comparison["payload_sha256"],comparison["source_records_scanned"],census["payload_sha256"],
        census["army_records_audited"],census["source_page"]) != (ARMY_BULK_SHA256,ARMY_BULK_RECORDS,ARMY_BULK_SHA256,ARMY_BULK_RECORDS,241):
        raise ValueError("Pin the correct NARA source and page 241 name scan")
    keys = ("middle_agrees","middle_differs","middle_absent","middle_not_required")
    comparisons = {r["row"]:r for r in comparison["rows"] if r["page"] == 241}
    for row, (box,pid,cid,name) in PEOPLE.items():
        match_row = comparisons[row]
        primary = match_row["matches"]
        if (len(primary)!=1 or match_row["shared_identifier"] or match_row["person_id"]!=pid
                or tuple(census["counts_by_printed_row"][str(row)].get(k,0) for k in keys)!=CENSUS[row]):
            raise ValueError(f"Ambiguous comparison source for page 241 row {row}")
        entry = primary[0]
        person = db.execute("""
            SELECT r.box_number, l.person_id, p.research_attempt_number
            FROM source_records r JOIN person_source_links l USING (source_record_id)
            JOIN person_entities p USING (person_id)
            WHERE r.source_page=241 AND r.source_row_number=? AND r.source_record_id=?
        """, (row,match_row["source_record_id"])).fetchall()
        if len(person)!=1 or (int(person[0][0]),person[0][1])!=(box,pid):
            raise ValueError(f"Wrong immutable row target for page 241 row {row}")
        if row == 45:
            if (match_row["comparison_basis"]!="seven_digit_zero_padded_lead"
                    or entry["name_conflict_class"]!="substantive_name_difference"):
                raise ValueError("Row 45 is a rejected padded diagnostic, never a candidate to accept")
            continue
        found = db.execute("SELECT person_id,evidence_json FROM candidate_matches WHERE candidate_match_id=?", (cid,)).fetchall()
        if len(found)!=1 or found[0][0]!=pid or match_row["comparison_basis"]!="exact_eight_digit":
            raise ValueError(f"Exact candidate target mismatch at page 241 row {row}")
        private = json.loads(found[0][1])
        if (private["source_record_id"] != match_row["source_record_id"]
                or private["bulk_record_ordinal"] != entry["record_ordinal"]
                or private["name_alignment"] != entry["name_alignment"]
                or private["civilian_occupation_code"] != entry["civilian_occupation_code"]):
            raise ValueError(f"Stored Army candidate no longer agrees at page 241 row {row}")
        if row in OBSERVATIONS:
            day,code,_,_,_ = OBSERVATIONS[row]
            if (entry["army_entry_date_code"],entry["civilian_occupation_code"],entry["name_alignment"]) != (
                date.fromisoformat(day).strftime("%d%m%y"),code,"name_agrees"):
                raise ValueError(f"Wrong code or chronology for page 241 row {row}")
        if row==44 and entry["name_alignment"]!="surname_given_only":
            raise ValueError("Row 44 has no middle-initial corroboration")
        if row==18 and entry["army_entry_date_code"]!="505445":
            raise ValueError("Row 18 date corruption must be reviewed before use")


def build():
    index,army,tech,codes = official()
    docs = [
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=241",locator="Printed p. 241, rows identified per claim",
             archival_identifier="RG 226, Entry A1-224, Boxes 391–392",rights_notes="Printed spelling preserved; full service identifiers are private."),
        dict(army,key=P+"army",locator="Pinned ASNEF.FIN.DAT; row-specific dated observations and exact identity comparisons"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; enlistment date, grade, and enlisted reserve card fields"),
        dict(codes,key=P+"codes",locator="PDF images 170–175 and 304; historical civilian occupation categories and student code"),
    ]
    claims,aff,updates,attempts,decisions = [],[],[],[],[]
    for row,(box,pid,cid,name) in PEOPLE.items():
        if row in PRIOR:
            decisions.append((cid,"accepted",PRIOR[row]))
            continue
        role = None
        if row in OBSERVATIONS:
            day,code,page,role,action = OBSERVATIONS[row]
            student = code=="992"
            early = day<"1942-06-13"
            status,identity,decision = ("needs_temporal_review" if student else "occupation_only_found","high_confidence","accepted")
            extra = " The differently initialed Army name entry is separate." if row in {22,43} else ""
            note = ("The Army file's only compatible name entry and the OSS index agree on the exact nonshared field, "
                    "first and last names, and any indexed middle initial."+extra)
            time = ("This Army observation predates formal OSS establishment. It does not date the first OSS duty or length of civilian work." if early
                    else "OSS already existed when this Army record was dated. The individual's first OSS date is not established.")
            time += (" The category gives no school or paid employment." if student else " It is a civilian category, not a named employer or payroll record.")
            statement = f"The Army entry dated {day} records " + ("student status." if student else f"the civilian occupation category: {role.lower()}.")
            tag,conf,visibility = P+f"observation-{row}",("high" if early else "medium"),("published" if early else "publish_qualified")
            aff.append(dict(key=tag,person_id=pid,relationship_type="student" if student else "unknown",
                            role_title=role,occupation=None if student else role,date_precision=f"Reported at Army entry, {day}; duration unknown",
                            pre_oss_temporal_basis="documented_prewar" if early else "temporal_relation_uncertain",
                            identity_confidence=identity,claim_confidence=conf,publication_status=visibility,source_quality=A,research_notes=time))
            claims.append(dict(key=tag+"-claim",person_id=pid,affiliation_key=tag,claim_type="other_pre_oss_affiliation" if student else "occupation",
                               claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=note,match_notes=note,
                               temporal_assessment=time,claim_confidence=conf,publication_status=visibility,source_quality=A,
                               sources=[dict(source_key=P+"index",support_type="context_only",locator_override=f"Printed p. 241/{row}, Box {box}"),
                                        dict(source_key=P+"army",locator_override=f"Unique compatible entry dated {day}; protected fields omitted"),
                                        dict(source_key=P+"tech",support_type="context_only"),
                                        dict(source_key=P+"codes",locator_override=f"PDF image {page}; civilian category {code[0]}-{code[1:]}")]))
        else:
            status,identity,decision,note,action = OTHER[row]
        if cid:
            decisions.append((cid,decision,note))
        updates.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,research_status=status,next_action=action,
                            manual_review_required=True,archival_review_priority="medium" if role else "high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=2,
                             started_at=DATE+"T11:12:00-05:00",completed_at=DATE+"T11:15:00-05:00",
                             query_text=f"Printed p. 241/{row}, Box {box}: {name}; exact-field or expressly exploratory match, number-free Army name census and date/occupation review.",
                             outcome="candidate_rejected" if row==45 else "source_reviewed",query_variant_type="exact_field_plus_independent_name_census",
                             sources_reviewed=4 if role else 3,candidate_sources_rejected=1 if row==45 else 0,
                             research_notes=note,rejection_reasons=(note if not role else "No employer or first OSS date follows from the category."),
                             next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(s,access_date=DATE) for s in docs],
                affiliations=aff,claims=claims,person_updates=updates,research_attempts=attempts), decisions


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--database",type=Path,required=True)
    ap.add_argument("--comparison",type=Path,required=True)
    ap.add_argument("--name-census",type=Path,required=True)
    args = ap.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        validate_inputs(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()))
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as handle:
        writer = csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,reason,REVIEWER,bundle["bundle_version"])
                         for cid,decision,reason in decisions)
