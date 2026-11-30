"""Case-level Army comparisons on page 238, including the linked-looking variant on page 254."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import DATE

P = "b1148-p238-army-"
REV = "Before OSS page 238 Army records reviewer"
OUT = ROOT / "research/evidence-page238-army_batch-1148_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1148_page238.csv"
H = "high_confidence"
I = "needs_identity_review"
T = "needs_temporal_review"
X = "conflicting_sources"

# Each row has an individually observed result. Protected identifiers remain
# in SQLite; the public replay uses stable project IDs and archival pointers.
ROWS = (
    (238,1,385,"ca4a96b2-63cd-5dad-9fcc-7f180e9de4db",None,"ambiguous",I,
     "Edward J. Judels; Edward Judels; Edward H. Judels separately; seven-digit comparison and workplace discovery",
     "The original images give J. here and H. on the preceding page. The index fields differ; the optional padded comparison produces no result here. "
     "The authenticated accountant or auditor category belongs to Edward H. only and is not reused.",
     "Read both original signed names and verify the field definitions before assuming the initial is an error.",()),
    (238,7,385,"e2c35de8-6dee-5ccf-a6e8-2e2a662d6815","58f3190b-e0de-557a-8082-0130f031c3b3",H,"occupation_only_found",
     "Raymond J. Julian; Raymond Julian; Army, mechanic and period military/workplace discovery",
     "The exact nonshared field and Raymond J. Julian agree with one exact-name Army row on October 23, 1941. Code 5-83 is the general mechanics "
     "and repair category, not the distinct automobile, aircraft or railroad codes. Same-name postwar or memorial leads do not identify a workshop.",
     "Find the exact trade and workplace in the application, then verify any separately dated OSS intake.",("codes",)),
    (238,8,385,"2c2fe69c-ecfe-56d6-94ea-2a73f1be72a2","13e175a3-bbc9-5f97-a41c-4e01cf6bab17",H,T,
     "Gene W. Juliano; Gene Juliano; Army entry, civilian painting, contractor and period locality discovery",
     "The exact nonshared field and distinctive initialed name agree with one exact-name Army row on July 14, 1943. Code 5-27 is for construction "
     "or maintenance painters, not painting in the fine arts; the Army entry names no contractor or firm.",
     "Find the former employer and a dated OSS intake record before describing the observation as the final civilian job.",("codes",)),
    (238,27,387,"54172707-24cf-5f81-afd2-4c578046ec38","ed976a72-2698-58ec-b06b-9f9248d8adba",H,T,
     "Dagfinn Kaarby; Dagfinn Kårby as search variant; Army, Nordic maritime and local archival discovery",
     "The exact nonshared field and uncommon full name agree with one Army row dated October 27, 1942, with Private as the recorded grade. "
     "The civilian value 993 is not safely defined in the sources reviewed. Later vessel indexes and Nordic surname results do not document this person's work.",
     "Use his original induction and OSS intake to date the sequence and corroborate any civilian workplace; do not infer nationality or unemployment.",()),
    (238,30,387,"33520c32-2a78-570f-bad1-8ea5e1cb55de","e3080bb8-d8f2-5169-84d5-0c14d43a3b4c","conflicting",X,
     "Solomon Kabocow; Solomon Kobocow and Solomon B. Kobocow separately; exact shared field and original pages 238 and 254",
     "This row prints Kabocow. The field is also printed for Solomon B. Kobocow in another box. The single Army row on July 15, 1942 uses "
     "Solomon Kobocow without B. That could be a variant or a misplaced field; neither conclusion is established. No Army code is assigned.",
     "Read both Box 387 and Box 414 applications and the original Army image to decide if the two filings belong to one person.",("other-index",)),
    (238,35,387,"0c9a5b1e-0527-54b9-9efb-2749308314f0","7c28b2c1-5d43-5c7d-86b0-6dc7cb9b9ec4",H,T,
     "William J. Kadlubowski; William Kadlubowski; Army and contemporary mining/mineral-extraction employment",
     "The distinctive initialed name and exact nonshared field agree with one Army row on April 21, 1943. The grade value 7VT is not silently repaired. "
     "Civilian code 9-22 is mineral extraction not elsewhere classified, separate from the manual's petroleum production and miner/operator categories.",
     "Read the Army source image and the OSS work declaration; identify the industry and workplace before any named-employer claim.",("codes",)),
    (238,37,387,"ddd83bd8-2f0e-56b5-9374-48f38dacaf94","a012a9c4-7783-5fbb-9750-03d569955d2d","probable",I,
     "George J. Kafka; George Kafka; Army comparison, period theater and film credits",
     "One protected field agrees with a January 22, 1942 Army observation, but three Army rows have this initialed name. Searches did not provide a "
     "separate link from a dated theater record to the indexed person. The acting code on the candidate is not assigned to this profile.",
     "Check the signed J. expansion, recruiting place and dated credits before publishing an acting affiliation.",("codes",)),
    (238,43,387,"a42923d1-e6f8-5756-ae1e-4260610a5513","2760fbc8-1ad5-5a40-9208-ecba3943f425",H,T,
     "Harry Kahn Jr.; Harry Kahn, Junior; exact field, Army and wartime federal clerical/discovery records",
     "The nonshared field, exact name and Junior suffix agree with one Army row dated December 15, 1942. Code 1-05 is general office clerk. "
     "Records in the OSS microfilm finding aid mentioning Harry Kahn Jr. under Treasury-related controls are dated 1946 and do not establish prior employment.",
     "Verify the workplace and dated OSS intake in Box 387. Do not use 1946 State Department correspondence as pre-OSS employment.",("codes","m1934")),
    (238,44,387,"c0e8bcdf-48c0-5bde-8ac4-bb6229acbdef","a2b6a8a5-25fb-5b2e-949d-cf2ddcf336ca",H,T,
     "Manfred Kahn; Kahn, Manfred; exact Army comparison and wartime employment discovery",
     "The distinctive exact name and nonshared field agree with one Army row dated June 18, 1942. Code 1-87 records sales work not directed "
     "to consumers; it does not identify a commodity, whether he was a broker, or the employer. The June Army date alone does not settle the OSS sequence.",
     "Find a signed work declaration, the employer and dated OSS appointment; do not import biographical details of namesakes.",("codes",)),
    (254,37,414,"173b01f9-64df-5bfc-8e79-a4247fc74371","7ee42b2f-e393-512d-a955-fe413b7e2721","conflicting",X,
     "Solomon B. Kobocow; Solomon Kobocow; Solomon Kabocow separately; original index image and shared-field comparison",
     "This original row prints Kobocow and B.; the Army row agrees on first name and surname but does not record B. The same field is printed for "
     "Solomon Kabocow at page 238/30 in Box 387. A surname-only correction or merge would erase the open cross-file question. No occupation is assigned.",
     "Compare signed names, commission or employment dates and the original field labels in both personnel folders.",("other-index",)),
)

OBSERVATIONS = {
    7: ("1941-10-23","5-83",175,"Mechanic or repairer, not elsewhere classified","unknown","high","documented_prewar"),
    8: ("1943-07-14","5-27",174,"Construction or maintenance painter","unknown","medium","temporal_relation_uncertain"),
    27: ("1942-10-27",None,None,"Army entry as Private","military_assignment","medium","temporal_relation_uncertain"),
    35: ("1943-04-21","9-22",174,"Mineral extraction work, not elsewhere classified","unknown","medium","temporal_relation_uncertain"),
    43: ("1942-12-15","1-05",171,"General office clerk","unknown","medium","temporal_relation_uncertain"),
    44: ("1942-06-18","1-87",172,"Sales work other than direct sales to consumers","unknown","medium","temporal_relation_uncertain"),
}


def ref(tag, **extra):
    return dict(source_key=P+tag, **extra)


def build():
    idx,army,tech,codes=official()
    documents=[
        dict(idx,key=P+"index",archival_identifier="RG 226, Entry A1-224, Boxes 385–387",locator="Printed p. 238, individual rows"),
        dict(idx,key=P+"other-index",stable_url=idx["stable_url"].split("#")[0]+"#page=254",
             archival_identifier="RG 226, Entry A1-224, Box 414",locator="Printed p. 254/37, Solomon B. Kobocow"),
        dict(army,key=P+"army",locator="Pinned Army merged file; local exact-field and separately labeled optional comparisons"),
        dict(tech,key=P+"tech",locator="PDF images 44–46, Army field definitions"),
        dict(codes,key=P+"codes",locator="PDF images 170–175, historical three-digit civilian occupation groups"),
        dict(source(P+"m1934","https://www.archives.gov/files/research/holocaust/microfilm-publications/m1934-subject-list.pdf#page=158",
                    "Subject Listing of Numbered Documents in M1934","National Archives and Records Administration",
                    "National Archives and Records Administration",None,"PDF pp. 157–158, April 1946 State Department correspondence; not an earlier-employment source",A),
             archival_identifier="NARA Microfilm Publication M1934"),
    ]
    org=dict(key=P+"army-org",organization_id="d302194c-74c0-5a52-9835-94c9b414540c",
             canonical_name="United States Army",historical_name="U.S. Army",aliases=["United States Army"],
             organization_type="military service",sector="military",country="United States",
             normalization_notes="A branch-level organization only; no unit or command is inferred from the source.")
    people,attempts,decisions,affiliations,claims=[],[],[],[],[]
    for page,row,box,pid,cid,identity,status,query,note,step,refs in ROWS:
        anchor="index" if page==238 else "other-index"
        action=f"Inspect Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,research_status=status,
                           manual_review_required=True,archival_review_priority="medium" if identity==H else "high",next_action=action))
        pointers=list(dict.fromkeys((anchor,"army",*(("tech",) if cid else ()),*refs)))
        attempts.append(dict(key=P+f"attempt-{page}-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T09:27:00-05:00",completed_at=DATE+"T09:33:30-05:00",
                             query_text=f"Printed p. {page}/{row}, Box {box}: {query}.",query_variant_type="bounded_army_record_review",
                             outcome="source_reviewed",sources_reviewed=len(pointers),
                             research_notes=note+" Consulted: "+", ".join(P+k for k in pointers)+".",
                             rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
        if cid:
            decisions.append((cid,"accepted" if identity==H else identity,note))
        if page!=238 or row not in OBSERVATIONS:
            continue
        date,code,code_page,role,rel,conf,basis=OBSERVATIONS[row]
        military=rel=="military_assignment"
        pstatus="published" if conf=="high" else "publish_qualified"
        date_notes=("This dated civilian category predates OSS but does not identify a job start, named employer or the final civilian role."
                    if conf=="high" else "OSS existed on this observation date. The entry does not date the person's OSS recruitment or show an immediate transfer.")
        if military:
            date_notes+=" No earlier Army posting, civilian occupation or named employer is established."
        else:
            date_notes+=" This is not a military duty or dated employment start; no firm is named."
        key=P+f"observation-{row}"
        text=f"The Army record dated {date} records "+("entry as Private." if military else f"civilian work in the category: {role}.")
        affiliations.append(dict(key=key,person_id=pid,organization_key=P+"army-org" if military else None,
                                 organization_name_as_found="Army" if military else None,occupation=None if military else role,
                                 role_title=role,relationship_type=rel,start_date=date,date_precision="Single Army-entry observation",
                                 pre_oss_temporal_basis=basis,identity_confidence=H,claim_confidence=conf,source_quality=A,
                                 publication_status=pstatus,research_notes=date_notes))
        links=[ref(anchor,support_type="context_only",locator_override=f"Printed p. {page}/{row}, Box {box}"),
               ref("army",locator_override=f"Army row dated {date}; protected field withheld"),ref("tech",support_type="context_only")]
        if code:
            links.append(ref("codes",locator_override=f"PDF image {code_page}; civilian occupation code {code}"))
        if row==43:
            links.append(ref("m1934",support_type="context_only"))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_type="other_pre_oss_affiliation" if military else "occupation",
                           claim_text=text,evidence_paraphrase=text,identity_match_assessment=note,temporal_assessment=date_notes,
                           match_notes=note,claim_confidence=conf,source_quality=A,publication_status=pstatus,sources=links))
    return dict(bundle_version=P+"v1",reviewer=REV,sources=[dict(s,access_date=DATE) for s in documents],
                person_updates=people,research_attempts=attempts,organizations=[org],affiliations=affiliations,claims=claims),decisions


if __name__ == "__main__":
    bundle,decisions=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        for cid,decision,note in decisions:
            writer.writerow(("candidate_match",cid,decision,note,REV,P+"v1"))
