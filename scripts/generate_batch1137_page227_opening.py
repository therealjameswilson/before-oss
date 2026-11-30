"""Replay three early Army observations and a separately held page 227 name lead."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

DATE = "2026-11-30"
P = "b1137-p227-opening-"
OUTPUT = ROOT / "research/evidence-page227-opening_batch-1137_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1137_page227_opening.csv"
REVIEWER = "Before OSS page 227 opening reviewer"
MATCH = "The exact nonshared protected field and available name elements in the index match one dated record in the pinned official Army file."
ROWS = (
    (1,366,"fb13dd65-d1a8-5a37-ae0f-9a3ca4033ec8","690924d8-87aa-5af3-8dbd-009b47cde5a2","1942-04-28","316",172,
     "General farm hand","No farm operator, employment interval or specific locality of the work is identified."),
    (2,366,"234c13a9-f9b9-5f1f-8eb7-ca7d11933222","ae2c61fe-ab86-5c43-81fa-99fe27fbcc36","1942-04-21","175",171,
     "Salesperson","The category gives no business name or indication of what he sold."),
    (27,367,"63d1d119-1800-5580-b872-9d4829a79372","4de6aa1d-4b6e-5db8-95d7-68e4d88c0e0f","1942-02-09","170",171,
     "Sales clerk","No specific business or product is identified."),
)
WILLIAM = "179d7906-7c1b-5fa7-baaa-251877dcca8a"
WILLIAM_NOTE = (
    "The printed index reads William Hardin Jackson. Georgetown's William Harding Jackson papers contain his "
    "Army colonel's commission and wartime intelligence correspondence, and the Army history captions him with the "
    "OSS director, circa 1945. Neither makes an exact protected-field link to the unranked index row or gives "
    "a dated OSS intake. The adjacent William C Jackson is not merged."
)


def build():
    index, army, _, codes = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 366–367",
             locator="Printed p. 227; rows 1, 2, 16 and 27"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; reviewed early 1942 protected-field matches"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical pp. 171–172, printed pp. XI and XIII"),
        dict(source(P+"georgetown","https://findingaids.library.georgetown.edu/repositories/15/archival_objects/1264642",
                    "William Harding Jackson Papers: World War II, 1945–1947","Booth Family Center for Special Collections",
                    "Georgetown University Libraries",None,"GTM-101014, Box 2 Folder 17; Army colonel's commission and correspondence",B),
             access_date=DATE),
        dict(source(P+"legions","https://www.govinfo.gov/content/pkg/GOVPUB-D114-PURL-gpo183492/pdf/GOVPUB-D114-PURL-gpo183492.pdf#page=48",
                    "Covert Legions: U.S. Army Intelligence in Germany, 1944–1949","Thomas Boghardt",
                    "U.S. Army Center of Military History","2022","Printed p. 22 (physical p. 48); Donovan and William Harding Jackson caption",B),
             access_date=DATE),
        dict(source(P+"intellectuals","https://doi.org/10.2307/jj.27300007.10",
                    "The Princeton Consultants, in The Intelligence Intellectuals","Peter C. Grace",
                    "Georgetown University Press","2025","Chapter 8 introduction; candidate's law-firm affiliations and military commission",
                    "C_reputable_contemporary_or_scholarly"),access_date=DATE),
    ]
    affiliations, claims, updates, attempts, decisions = [], [], [], [], []
    for row,box,pid,cid,day,code,page,role,limit in ROWS:
        key = P+f"row-{row}"
        timing = "The pre-OSS Army entry records a civilian occupation on one date, not an employment period. "+limit
        action = f"Review Box {box} for the named civilian workplace and the dated military or civilian predecessor to OSS."
        affiliations.append(dict(key=key,person_id=pid,relationship_type="unknown",occupation=role,role_title=role,
                                 start_date=day,date_precision="Army entry observation; not the start of employment",
                                 pre_oss_temporal_basis="documented_prewar",identity_confidence="high_confidence",
                                 claim_confidence="high",source_quality=A,publication_status="published",research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_type="occupation",
                           claim_text=f"The Army entry dated {day} records the civilian category: {role}.",
                           evidence_paraphrase=f"The protected Army entry carries code {code}; the period codebook gives the occupational category.",
                           identity_match_assessment=MATCH,match_notes=MATCH,temporal_assessment=timing,
                           claim_confidence="high",source_quality=A,publication_status="published",
                           sources=[dict(source_key=P+"index",support_type="context_only",locator_override=f"Printed p. 227/{row}, Box {box}"),
                                    dict(source_key=P+"army",locator_override=f"One matching Army entry dated {day}; identifying field withheld"),
                                    dict(source_key=P+"codes",locator_override=f"Physical p. {page}, category {code}")]))
        updates.append(dict(person_id=pid,identity_status="high_confidence",identity_evidence=MATCH,
                            research_status="occupation_only_found",next_action=action,manual_review_required=True,
                            archival_review_priority="medium"))
        attempts.append(dict(key=key+"-attempt",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T04:59:00-05:00",completed_at=DATE+"T05:01:00-05:00",
                             query_text=f"Printed p. 227/{row}; exact protected-field Army comparison and civilian codebook.",
                             query_variant_type="protected_field_and_dated_civilian_code",outcome="source_reviewed",sources_reviewed=3,
                             research_notes=timing,rejection_reasons=limit,next_action=action,research_agent_version=P+"v1"))
        decisions.append((cid,"accepted",MATCH+" "+limit))
    action = "Request Box 367 and compare the original full signature, protected field and dated assignment before claiming either law firm or military pathway."
    updates.append(dict(person_id=WILLIAM,identity_status="probable",identity_evidence=WILLIAM_NOTE,
                        research_status="needs_identity_review",next_action=action,manual_review_required=True,
                        archival_review_priority="high"))
    attempts.append(dict(key=P+"row-16-attempt",person_id=WILLIAM,source_adapter="manual_primary_source_review",
                         attempt_number=1,started_at=DATE+"T04:55:00-05:00",completed_at=DATE+"T05:01:00-05:00",
                         query_text="Printed p. 227/16: William Hardin and William Harding Jackson; Georgetown Army papers, official Army history, legal career and exact index bridge.",
                         query_variant_type="clipped_name_and_independent_institutional_records",outcome="source_reviewed",
                         sources_reviewed=4,research_notes=WILLIAM_NOTE+" Grace identifies two law firms for the documented colonel; they remain identity-dependent leads.",
                         rejection_reasons="A photo with Donovan is not a signed OSS appointment or field match. No employer is assigned to the unverified index identity.",
                         next_action=action,research_agent_version=P+"v1"))
    bundle = dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=sources,
                  affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts)
    return bundle, decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer = csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,P+"v1") for cid,decision,note in decisions)
