"""Record the ten unresolved exact-field matches remaining on page 234."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1144-p234-army-"
OUT = ROOT / "research/evidence-page234-army_batch-1144_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1144_page234_army.csv"
REV = "Before OSS page 234 Army candidate reviewer"
ROWS = (
    (3,378,"1eaeeec8-2642-5af7-bd6c-f76e9bb2331d","e3065ff1-c6ed-5b3c-a98d-611d735ca1b9",
     "Paul J Johnson","1944-07-21","992",28,
     "The New Jersey and wartime enrollment discovery supplied no independent link to the matched record. A more recent military namesake is not the wartime subject. No school or student status is assigned.",
     "Check a dated school roster or intake document after confirming the signed middle name, recruiting locality and protected field.",()),
    (10,378,"e79988d4-64ba-58a5-a2e0-47cde4c3a3bd","b25fa7c3-04d8-5f17-84b0-53e9eeca492c",
     "Robert N Johnson","1942-05-20","401",33,
     "A dated Illinois entry would predate OSS, but other records do not independently tie that Robert N. Johnson to this filing. No baking occupation or employer is assigned.",
     "Verify the full middle name and wartime locality against a dated employment record and original Army card.",()),
    (13,378,"e07be304-dcc6-58e0-8ca3-099a423dd32b","dcae0a49-635a-51a1-8376-2ce3a90ad448",
     "Robert E Johnson","1942-12-15","126",256,
     "Shorter-name aviation and Indiana records are not sufficient to distinguish an Army entry under this full name. No payroll or clerical work is assigned.",
     "Check the signed middle name, independent locality and a dated recruiting or workplace record.",()),
    (15,378,"cc9ac82c-3257-59d5-8aac-38213d5b54ff","4e038345-b461-5dd5-b1fc-c7fe82761177",
     "Robert B Johnson","1942-10-15","992",80,
     "Same-name veteran and regional records do not corroborate the matched full middle name and official field for this filing. No student status or institution is assigned.",
     "Find the full signed B. name and a dated school or wartime assignment document tied to this person's field.",()),
    (17,378,"70f5fe76-882b-5a46-ba0d-748e8d3a3cfb","70aeb0f9-27a8-59c4-9538-169dccade021",
     "Robert J Johnson","1942-10-22","105",115,
     "The Army row's two-digit birth-year field is implausible for the recorded WWII entry date. The card image and an independent identifier are necessary. No clerical role is assigned.",
     "Read the original card and signed OSS cover to resolve the date field and distinguish namesakes before using the occupation.",()),
    (23,378,"8a6c6774-87c0-559b-8b4b-ef89bb053376","00d34acb-da65-56b0-ab45-ebaa11bd6b7c",
     "Thomas H Johnson","1945-08-22","992",44,
     "The Army comparison gives a private grade late in the war; this printed filing reads Technician Fourth Grade. Neither an individual grade sequence nor the relationship of the Army observation to OSS intake is documented.",
     "Find dated grade and appointment records, then check separately for earlier studies or work.",()),
    (26,379,"452d75fb-df15-5bc2-8731-09a41c57a12a","8081bb07-5a4a-5615-8b83-975e42830db3",
     "Vernon L Johnson","1943-09-15","401",38,
     "Wartime military and California earlier-work discovery does not independently establish this L. name and field. The nearby Vernon A. Johnson record cannot supply an affiliation.",
     "Confirm the signed L. expansion, locality and dated service or employer in the original record.",()),
    (29,379,"47d86a90-3b3a-5fef-9e0c-02b158dc22e9","61df6531-0524-5c3d-b621-8785a99818ce",
     "Wayne E Johnson","1942-11-04","016",19,
     "The Army locality and historical sources do not verify the same full identity in an independent document. No coded occupation, named institution or service grade is inferred.",
     "Compare the original intake field and full middle name with a dated occupational or military record.",()),
    (30,379,"87885b82-9729-5c9f-b09f-09e1dc4d74b7","d8fa3eac-e88e-5bc8-992e-05a5c1fe0f14",
     "William H Johnson","1944-03-19","316",302,
     "The common full name spans many Army entries. North Carolina workplace and military namesakes do not independently link the printed field. The occupation is not assigned.",
     "Require a full signed middle name and independently dated locality and duty or work evidence before using the field.",()),
    (32,379,"68a752fc-0cdd-5255-97c9-2c59b598b7b6","8d79858b-60f2-5d6e-80e7-0528f9305274",
     "William W Johnson","1943-01-06","678",68,
     "The 509th Infantry association transcription gives a different field and an August 1942 New Jersey entry, not the January 1943 matched Army observation. Neither the 509th unit nor the Army civilian category transfers to this filing.",
     "Verify the full signed middle name, dated recruiting locality and original field before selecting any Army comparator.",("509ww",)),
)


def build():
    index,army,tech,_=official()
    sources=[
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 378–379",
             locator="Printed p. 234, case-specific row and box"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; exact field and full Army name comparison"),
        dict(tech,key=P+"tech",access_date=DATE,locator="Physical pp. 44–46; Army entry and civilian fields"),
        dict(source(P+"509ww","https://www.509thgeronimo.org/soldierjohnsonww/soldierjohnsonww.html",
                    "William W. Johnson",None,"509th Parachute Infantry Association site",None,
                    "Enlistment transcription and dated general order; different field and enlistment date",C),access_date=DATE),
    ]
    updates,attempts,decisions=[],[],[]
    for row,box,pid,cid,name,date,code,count,context,step,refs in ROWS:
        match=f"The indexed field and full name agree with one Army entry; the same full name occurs {count} times in that file."
        note=match+" "+context
        action=f"Review Box {box}. {step}"
        updates.append(dict(person_id=pid,identity_status="probable",identity_evidence=note,research_status="needs_identity_review",
                            next_action=action,manual_review_required=True,archival_review_priority="high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T07:11:55-05:00",completed_at=DATE+"T07:15:00-05:00",
                             query_text=f"Printed p. 234/{row}: {name}; exact Army field, complete name comparator count, targeted regional, wartime and earlier-work searches.",
                             query_variant_type="army_occupation_adjudication",outcome="source_reviewed",
                             sources_reviewed=3+len(refs),
                             research_notes=f"{match} Army observation {date}, civilian category {code} held."
                             +(" Consulted: "+", ".join(P+r for r in refs)+"." if refs else ""),
                             rejection_reasons=context,next_action=action,research_agent_version=P+"v1"))
        decisions.append((cid,note))
    return dict(bundle_version=P+"v1",reviewer=REV,sources=sources,person_updates=updates,research_attempts=attempts),decisions


if __name__=="__main__":
    bundle,decisions=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        for cid,note in decisions:
            writer.writerow(("candidate_match",cid,"probable",note,REV,P+"v1"))
