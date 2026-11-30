"""Review remaining protected Army comparisons on printed page 216."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT
from scripts.generate_batch1115_page205_army import EXACT, OBSERVATION

DATE = "2026-11-30"
P = "b1126-p216-army-"
VERSION = P+"v1"
REVIEWER = "Before OSS page 216 Army comparison reviewer"
OUTPUT = ROOT/"research/evidence-page216-army_batch-1126_2026-11-30.json"
DECISIONS = ROOT/"research/army_review_decisions_2026-11-30_batch1126_page216_army.csv"
ROWS = """1|347|46145ef5-8289-5bbe-89fd-d0dd26b18841|Vance E. Hoppes|5a2c3d8d-72b2-5aee-83f8-18d680d01127|1943-04-13|530|174|Skilled plumber, gas fitter, or steam fitter
7|348|b6f08c92-b28d-54a0-b658-0af3cc20b484|Timothy J. Horan Jr.|bc0361b4-c67b-5582-9f84-431f83e31044|1942-08-29|187|172|Salesman or sales agent, except sales to consumers
8|348|64a12ece-525a-502f-adcf-b0f8b87dc886|Theodore L. Hordosi|51cc075b-fc8b-5290-88da-2b72e44e343d|1942-11-07|499|174|Skilled work in manufacture of radios and phonographs
11|348|5073e32d-af9b-545c-8308-428adcd3b6b6|Angelos Horiates|a5cd1204-1a9a-557b-af5e-b75ff620f0a3|1943-02-05|226|172|Cook, except in a private household
12|348|18956006-4bf2-5ca9-b20b-77829b19f832|Alfred A. Hormel Jr.|adb5b64d-74c6-5b96-9421-7a465c05454a|1942-10-01|992||
15|348|99c30e50-b379-5c00-9897-9f48f06e82a2|Jessie J. Horn|cd7b40fd-e341-5758-a97b-371d746b3c27|1942-09-03|316|172|Farm hand on general farms
17|348|5b5a58df-5dda-5a8e-85b5-dde6ad54f7d6|Henry 2nd L Hornblower II|379eff44-7e3d-58af-ad16-f73e51ed6a51|1943-04-27|039||
19|348|a74b81ba-d9e2-547f-a4b6-3536bf74216c|Fletcher L. Horne|62e2ceb3-08c1-51f3-97bd-18322f924df0|1941-09-22|105|171|General office clerk
21|348|2b8b85db-3682-5720-ad4e-7e54585756f4|Douglas H. Horner|ade6b5bd-c8ec-56d1-8d21-2f2e8f6be6c1|1942-11-02|695|174|Semiskilled cross-industry metalworking, not elsewhere classified
26|349|a8e0d82c-dedb-5445-9615-693079fa00aa|Edward J. Hornyak|cc7b5c90-5953-5b4a-a6a6-7628c073aaef|1946-01-04|590||
32|349|5c74afde-59da-5938-ad0f-2c34146b2641|Eugene Horton|fc4d0e50-8778-5734-89bc-e919a1e61e21|1940-09-24|602|173|Semiskilled bakery-product production, not elsewhere classified
35|349|2bc26bcd-8106-5ce8-9f14-27e203d8b2d5|Ivy A. Horton|974ce7ed-688e-5aa3-8999-7c698d875597|1942-10-27|157|171|Insurance salesperson
40|349|72673ef4-9416-5db3-8d4a-068175d52ad6|Robert L. Horton|43de90e2-44b2-5376-91d9-91d30f0ab16a|1943-04-20|316|172|Farm hand on general farms
44|350|3ab22c7d-67dc-52ef-8b44-104409bd0841|Joseph J. Horvath|4daefdb4-ba5b-59dc-96da-eb641d3aa1ed|1943-05-06|475|173|Skilled machinist"""
HOLDS = {
    12: ("The Army comparator does not reproduce the Junior suffix. Code 992 occurs before the May 1943 "
         "student-code instruction used here. Neither enrollment nor employment with a same-name company is inferred."),
    17: ("The index prints the suffix II and the middle field 2nd L; the protected Army comparator encodes "
         "the name differently. The leading field is not reassigned as military grade. No earlier work is assigned."),
    26: ("The Army name includes Junior, absent from the index, and its entry is in January 1946. No code or "
         "industry is backdated to pre-OSS work."),
}


def build():
    idx, army, tech, codes = official()
    sources = [
        dict(idx,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 347–350",
             locator="Printed p. 216; protected identifiers omitted"),
        dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT; protected checks for p. 216"),
        dict(tech,key=P+"tech",access_date=DATE,locator="Physical p. 65; May 1943 student-code instruction"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical pp. 171–174, civilian categories and skill levels"),
    ]
    people, attempts, affiliations, claims, decisions = [], [], [], [], []

    def ref(key, locator, support=False):
        return dict(source_key=P+key,locator_override=locator,support_type="supports" if support else "context_only")

    for line in ROWS.splitlines():
        row,box,pid,name,candidate,day,code,page,role = line.split("|")
        row = int(row)
        hold = row in HOLDS
        identity = "probable" if hold else "high_confidence"
        ident_note = HOLDS.get(row,EXACT)
        if row == 11:
            ident_note += " The Army row adds a middle initial G., which the OSS index leaves blank."
        note = ident_note if hold else OBSERVATION
        action = (f"Review Box {box}. " + ("Corroborate the signed full name and dates before transferring any Army category."
                  if hold else "Identify the earlier employer and the actual date of first OSS assignment."))
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=ident_note,
                           research_status="needs_identity_review" if hold else "occupation_only_found",
                           manual_review_required=True,next_action=action,archival_review_priority="high" if hold else "medium",
                           **({"name_variants":["Angelos G. Horiates"]} if row==11 else {})))
        refs = [ref("index",f"Printed p. 216/{row}, Box {box}"),ref("army",f"Entry dated {day}; protected value omitted",not hold)]
        if page:
            refs.append(ref("codes",f"Physical p. {page}, civilian category {code}; skill key where applicable",True))
        if row==12:
            refs.append(ref("tech","Physical p. 65; instruction postdates this entry"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 216/{row}: "{name}"; compare protected Army record and historical category.',
                             query_variant_type="page216_protected_comparison",attempt_number=1,
                             started_at=DATE+"T01:16:45-05:00",completed_at=DATE+"T01:20:50-05:00",
                             outcome="source_reviewed",sources_reviewed=len(refs),research_notes=note,
                             next_action=action,research_agent_version=VERSION))
        decisions.append((candidate,"probable" if hold else "accepted",note))
        if not role:
            continue
        key=P+f"affiliation-{row}"
        affiliations.append(dict(key=key,person_id=pid,relationship_type="unknown",role_title=role,occupation=role,
                                 start_date=day,end_date=day,date_precision="One dated Army-entry observation only",
                                 pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence=identity,
                                 publication_status="publish_qualified",claim_confidence="high",source_quality=A,
                                 research_notes=OBSERVATION))
        claims.append(dict(key=key+"-claim",affiliation_key=key,person_id=pid,claim_type="occupation",
                           claim_text=f"The Army entry dated {day} records the civilian category: {role}.",
                           evidence_paraphrase=OBSERVATION,identity_match_assessment=ident_note,temporal_assessment=OBSERVATION,
                           publication_status="publish_qualified",claim_confidence="high",source_quality=A,
                           match_notes=ident_note,sources=refs))
    return dict(bundle_version=VERSION,reviewer=REVIEWER,sources=sources,person_updates=people,
                research_attempts=attempts,affiliations=affiliations,claims=claims),decisions


if __name__=="__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,status,note,REVIEWER,VERSION) for key,status,note in decisions)
