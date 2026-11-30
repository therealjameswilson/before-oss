"""Replay case-level page 228 Army and documentary reviews."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source

DATE = "2026-11-30"
P = "b1138-p228-army-"
C = "C_reputable_contemporary_or_scholarly"
OUTPUT = ROOT / "research/evidence-page228-army_batch-1138_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1138_page228_army.csv"
REVIEWER = "Before OSS page 228 Army and documentary reviewer"
MATCH = "The exact nonshared protected field and available name elements agree in the official Army and OSS index records."
THEODORE = "735c30f9-9995-526e-835c-6a595811c7a6"
BALLARD = "e699e78d-a786-559a-807a-38072c6a0740"

# Page row, box, person/candidate identifiers, dated observation and coding locator.
ROWS = (
    (1,368,"e3fd938a-cc67-5a13-935d-bdc5e927d421","688770ae-fb68-5ea1-938e-daa97064a0d1","1942-12-14","170",None,None,
     "The Army entry lists a different first name, middle initial and surname. No occupation is transferred to Amadeo C. Jacovino."),
    (7,368,"47833234-d0c3-50b7-b841-b633c95859b8","1e49be98-434e-5780-bbee-bd6522d3782b","1942-10-26","804",173,"Canning or preserving foods (unskilled category)",
     "The broad code identifies neither a processing plant nor an employer."),
    (11,368,"889ab9aa-8812-5fcf-a40b-3ca7d7d53afe","280a7546-20a0-5a6a-aa83-c05108dcc7cd","1944-02-24","227",None,None,
     "The nonshared field and R. initial agree, but the Army lists Cassie R. Jake rather than Casimir R. Jagieniak. The apparent alternate name is not established. The civilian category is withheld."),
    (13,368,"088f7a5d-2258-5b1f-90a4-1dd7a9bb2ae1","dc81173f-8550-5de3-8d48-f6d503539578","1942-11-04","101",171,"Bookkeeper or cashier, except bank cashier",
     "The Army gives only the A. initial; the spelling Adalph remains as printed in the index. The code does not specify a firm or distinguish bookkeeping from cashier duties."),
    (16,369,"54d9c7e6-018c-5e72-bfdb-54e2ba3c7c51","3c6b5109-82d8-5e66-90a4-853adaf496a1","1943-02-12","240",172,"Recreation or amusement attendant, not elsewhere classified",
     "The Army entry adds an A. initial absent from the printed OSS row. No individual venue or role is identified."),
    (25,369,"63676b47-14f4-5dbd-be05-2808766f75d8","0882c282-10cd-5367-b21d-128cbb7d95ad","1942-08-26","105",None,None,
     "The Army gives Henry A. James rather than Helen A. James. Shared initial, surname and field do not authorize substituting the given name or transferring the occupation."),
    (26,369,"257b4554-c146-5c46-a0ac-7feabb9b3ff2","f03a22ef-956d-5a5e-afeb-c01e3c2efe33","1946-01-18","499",None,None,
     "The Army observation is dated after OSS closed. The identity bridge cannot be used to backdate this civilian category."),
    (27,369,"2c6e5711-fb5e-536f-a776-a5ac5e8dd4ba","c6de3c81-a29a-5c0b-8f7e-3b8348d17174","1943-01-16","732",174,"Construction work, semiskilled, not elsewhere classified",
     "This is not a specific trade, firm, or site."),
    (31,369,"0ba30545-6b93-52bf-923a-2a41ed8c7a7b","c85ec813-6eac-5099-aa51-6735f3507b11","1944-05-12","015",170,"Chemical engineer",
     "The Army retains the Junior suffix. Its category does not name a refinery, laboratory or any other employer."),
    (32,369,"e6a49531-2531-5f10-8d65-f93ef21b320b","5ad2a742-68fe-57d2-95a4-486ddceb74be","1943-12-06","580",175,"Aircraft mechanic or repairer",
     "The code gives no airline, aircraft company or military assignment."),
    (33,369,"98f1f696-9566-517c-af49-982abe016d1f","bf623175-d576-59f6-a343-f8c53edf21c0","1942-01-23","999",None,None,
     "The Army entry corroborates the distinctive surname and F. initial, but its occupational field does not identify usable civilian work. It is not evidence of unemployment."),
    (35,369,"6c01f362-122b-5b72-bb8a-ec0357285f5b","2fec6789-42f9-538b-aa69-26c18754cbf8","1942-09-17","691",174,None,
     "The name and protected field agree, but neither entry supplies a middle name and independent corroboration of this common-name identity is lacking. The civilian category remains a candidate."),
    (37,369,BALLARD,"fdb7af76-65de-50af-9bcf-91edf8838c49","1942-09-19","056",171,"Photographer",
     "The Army code concerns civilian photography. The obituary's reference to photography as a later hobby is not the source of the occupation. Neither names a pre-OSS employer."),
    (41,370,"baabfe78-8efe-5bed-9f8a-c4eac81a425c","901c6910-7aba-57fe-90ac-37267dec5bdc","1943-06-08","992",304,"Student",
     "The Army name includes the Junior suffix. The amended civilian code supplies no school, degree, or employer."),
    (43,370,"c8c125b0-5f10-597b-9a3d-ce6d61317c43","2c171c26-ebcf-52dd-95ec-17f0cf3cbbc4","1942-07-10","175",171,"Salesperson",
     "The code does not identify an employer, merchandise, or location."),
    (44,370,"ee9ec981-de93-5157-a66c-712fbb922863","52c8dfe2-5897-5282-a3c5-2c8c32fad5ab","1943-06-14","227",172,"Waiter or waitress, except private family",
     "The code identifies no restaurant, hotel or other employer."),
    (46,370,"144b4372-6527-5cc3-9fe9-dd18506b7a79","c32b824e-056a-59b6-9290-1f9dd5e1d58d","1943-04-02","913",174,"Miscellaneous product manufacturing (unskilled category)",
     "The code identifies neither a product line nor a named factory."),
)


def material(key, url, title, creator, publisher, date, locator, quality):
    return dict(source(P+key,url,title,creator,publisher,date,locator,quality),access_date=DATE)


def ref(tag, **extra):
    return dict(source_key=P+tag, **extra)


def assess(row, box, pid, ident, evidence, status, action, query, outcome, limit, reviewed):
    person = dict(person_id=pid,identity_status=ident,identity_evidence=evidence,research_status=status,
                  next_action=action,manual_review_required=True,
                  archival_review_priority="high" if ident != "high_confidence" else "medium")
    attempt = dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                   attempt_number=1,started_at=DATE+"T05:21:00-05:00",completed_at=DATE+"T05:27:00-05:00",
                   query_text=f"Printed p. 228/{row}, Box {box}; {query}",query_variant_type="case_level_authority_and_chronology",
                   outcome="source_reviewed",sources_reviewed=reviewed,research_notes=outcome,
                   rejection_reasons=limit,next_action=action,research_agent_version=P+"v1")
    return person, attempt


def build():
    index, army, _, codes = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 368–370",
             locator="Printed p. 228; indexed row and box specified per finding"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; exact protected-field comparison"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical pp. 170–175 and 304; civilian categories"),
        material("ballard","https://www.washingtonpost.com/archive/local/1982/05/11/ballard-jamieson-64/11a981a8-c4fe-4d49-ab07-29e18810d7d9/",
                 "Ballard Jamieson, 64",None,"The Washington Post","1982-05-11",
                 "Biographical paragraph identifying European wartime OSS service as an Army officer and Central High School",C),
        material("paw","https://www.princeton.edu/~paw/archive_new/PAW02-03/06-1204/memorials.html",
                 "Memorials: Theodore Ridgway Jaeckel ’38","The Class of 1938","Princeton Alumni Weekly","2002-12-04",
                 "Memorial entry, lines on Princeton graduation, publishing before OSS and the post-1971 work chronology",B),
        material("herald","https://www.legacy.com/us/obituaries/heraldtribune/name/theodore-jaeckel-obituary?id=50391757",
                 "Theodore Jaeckel obituary",None,"Herald-Tribune, via Legacy.com","2002-05-30",
                 "Biographical paragraphs confirming full name, Princeton graduation and wartime OSS service",C),
    ]
    organizations, people, attempts, affiliations, claims, decisions = [], [], [], [], [], []
    for row,box,pid,cid,day,code,page,role,limit in ROWS:
        student = code == "992"
        ident = "conflicting" if row in (1,25) else "probable" if row in (11,35) else "high_confidence"
        evidence = MATCH if ident=="high_confidence" else limit
        if pid == BALLARD:
            evidence += " His published obituary independently states that Ballard Jamieson served in the OSS in Europe as an Army officer, agreeing with the index's grade."
        status = ("conflicting_sources" if ident=="conflicting" else "needs_identity_review" if ident=="probable"
                  else "requires_archival_review" if not role else "needs_temporal_review" if student else "occupation_only_found")
        action = (f"Review Box {box} for a signed name and independent identifiers before linking the Army entry."
                  if ident!="high_confidence" else
                  f"Review Box {box} for {'a named school' if student else 'the civilian employer or workplace'} "
                  "and the exact OSS entry and predecessor.")
        u, a = assess(row,box,pid,ident,evidence,status,action,"Army name elements, exact protected field, dated observation and occupational coding"
                      +("; wartime service in the obituary" if pid==BALLARD else ""),
                      f"The linked or candidate Army record bears date {day} and civilian code {code}.",
                      limit,4 if pid==BALLARD else 3 if page else 2)
        people.append(u)
        attempts.append(a)
        decision = ("accepted" if ident=="high_confidence" else "probable" if ident=="probable" else "conflicting")
        decisions.append((cid,decision,evidence+" "+limit if ident=="high_confidence" else evidence))
        if not role:
            continue
        key=P+f"coded-{row}"
        timing = ("This is the civilian category recorded at Army entry, not a start date for the occupation. "
                  "The person's exact OSS intake date is not established. "+limit)
        affiliates = dict(key=key,person_id=pid,role_title=role,relationship_type="student" if student else "unknown",
                          start_date=day,date_precision="Army entry observation; not the role's start",
                          pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence=ident,
                          claim_confidence="medium",source_quality=A,publication_status="publish_qualified",research_notes=timing)
        if not student:
            affiliates["occupation"] = role
        affiliations.append(affiliates)
        refs = [ref("index",support_type="context_only",locator_override=f"Printed p. 228/{row}, Box {box}"),
                ref("army",locator_override=f"Army entry dated {day}; protected field omitted"),
                ref("codes",locator_override=f"Physical p. {page}, civilian code {code}")]
        if pid==BALLARD:
            refs.append(ref("ballard",support_type="context_only"))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,
                           claim_type="other_pre_oss_affiliation" if student else "occupation",
                           claim_text=f"The Army entry dated {day} records the civilian category: {role}.",
                           evidence_paraphrase=f"The dated entry gives code {code}; the historical codebook defines its civilian category.",
                           identity_match_assessment=evidence,temporal_assessment=timing,match_notes=evidence,
                           claim_confidence="medium",source_quality=A,publication_status="publish_qualified",sources=refs))
    jt = ("Princeton's Class of 1938 memorial expands the indexed R. to Ridgway and explicitly identifies "
          "his wartime OSS service. The independent newspaper obituary corroborates that full name, graduation year and OSS service.")
    action = "Review Box 368 for the name of the publishing employer, exact employment dates and the recruitment or transfer sequence."
    limit = "The Princeton memorial places the named Princeton University Press and Field Enterprises jobs after his 1971 retirement. Neither is assigned as a pre-OSS employer."
    u,a = assess(4,368,THEODORE,"high_confidence",jt,"occupation_only_found",action,
                 "Theodore R. Jaeckel and Theodore Ridgway Jaeckel; scholarly institutional memorial, newspaper obituary, publisher and OSS chronology",
                 "The Princeton memorial reports publishing work after 1938 graduation and before wartime OSS service.",limit,3)
    u["name_variants"] = ["Theodore Ridgway Jaeckel"]
    people.append(u)
    attempts.append(a)
    org = P+"princeton"
    organizations.append(organization(org,"Princeton University","university",city="Princeton",state_or_region="New Jersey",
                                      organization_id="ad6bb38c-850a-50e4-b092-d33163c93875"))
    for tag,role,relation,start,end,basis,precision,statement,paraphrase,timing in (
        ("jaeckel-student","Undergraduate student in English","student",None,"1938","documented_prewar",
         "Graduation year only","Theodore Ridgway Jaeckel graduated from Princeton University in 1938.",
         "The class memorial names Princeton, his English major and the class year. The newspaper obituary confirms the graduation year.",
         "The 1938 graduation is dated; his matriculation year and any campus employment are not established."),
        ("jaeckel-work","Publishing work","employment",None,None,"explicit_immediate",
         "After graduation in 1938 and before wartime OSS; exact dates unknown",
         "Jaeckel worked in publishing before joining OSS; his employer is not named.",
         "The Princeton memorial places his publishing work after graduation and before wartime OSS service, but does not identify the employer.",
         "The memorial directly states the sequence, but gives no dated handoff or proof that there was no intervening role. "+limit),
    ):
        key = P+tag
        extra = (dict(organization_key=org,organization_name_as_found="Princeton") if relation=="student" else
                 dict(employer_name_status="unnamed",occupation=role))
        affiliations.append(dict(key=key,person_id=THEODORE,role_title=role,relationship_type=relation,
                                 start_date=start,end_date=end,date_precision=precision,pre_oss_temporal_basis=basis,
                                 immediate_pre_oss=False,last_civilian_pre_service=False,identity_confidence="high_confidence",
                                 claim_confidence="high",source_quality=B,publication_status="published",research_notes=timing,**extra))
        claims.append(dict(key=key+"-claim",person_id=THEODORE,affiliation_key=key,
                           claim_type="other_pre_oss_affiliation" if relation=="student" else "occupation",claim_text=statement,
                           evidence_paraphrase=paraphrase,identity_match_assessment=jt,temporal_assessment=timing,match_notes=jt,
                           claim_confidence="high",source_quality=B,publication_status="published",
                           sources=[ref("paw"),ref("herald",**({} if relation=="student" else {"support_type":"context_only"})),
                                    ref("index",support_type="context_only",locator_override="Printed p. 228/4, Box 368")]))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=sources,organizations=organizations,
                affiliations=affiliations,claims=claims,person_updates=people,research_attempts=attempts), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,P+"v1") for cid,decision,note in decisions)
