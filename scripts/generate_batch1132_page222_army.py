"""Replay bounded Army reviews for fifteen index entries on page 222."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1132-p222-army-"
REVIEWER = "Before OSS page 222 documentary comparison reviewer"
OUTPUT = ROOT / "research/evidence-page222-army_batch-1132_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1132_page222_army.csv"
HUUS = "5f46776e-f4d4-59b4-8f4a-095d8b663018"
HUUS_ID = ("The index visibly prints Wils Huus. The Army entry and the OSS selection roster name Nels Huus "
           "and both agree with the index's protected field. The Denver Public Library roster separately places "
           "Nels in 99th Infantry headquarters. The likely linkage is shown without replacing the printed name "
           "or treating Wils as a verified used alias.")
EXACT = "The uncommon indexed name and nonshared protected comparison field agree with the dated official Army entry."
ROWS = """5|357|d81f3768-8dfa-5f5a-8b9d-121739f31a19|William C. Hurley|0f3445bf-ee93-594d-a037-ac4979e42bba|1942-12-09|306||
7|359|e9d48e16-df34-55da-a671-8f02a9c8125f|Herbert S. Hurr|8bbef061-2935-5056-bdc1-f383b7ebfdac|1942-11-05|703|174|Semiskilled occupation in aircraft construction
8|359|8fecaf6a-a698-5617-b4cd-5b2c510c247e|Alfred G. Hurst|5251996a-b67b-52bc-bb67-a5134a763217|1943-01-16|072||
9|359|f2116733-ea2d-5a82-b4a2-88a78eae0891|John E. Hurt|61feb5ea-02dd-59cd-882d-a88eb9728ba5|1943-09-29|521||
10|359|7d860255-66ba-5f3c-8b60-ac78132420b7|Louis D. Huse|5bcfb076-533b-54b5-95ef-345784930acc|1941-01-27|316|172|Farm hand on a general farm
14|359|5d0ecafb-856b-5c65-b129-2f87d5510de3|William H. Hussey|fb2a1d54-3ac3-5c65-b129-2f87d5510de3|1942-07-21|002||
16|359|f464acba-b04c-5ba8-af15-fd133b56c833|Warren Husslein|eede5bb9-5ed2-522b-997d-2fbfdd900081|1942-08-14|105|171|General office clerk
25|359|8566e925-ec1e-51e2-beeb-364065bf1b0e|Leevi Hutcheson|7869f820-c102-5401-86f3-709be7308685|1941-03-12|316|172|Farm hand on a general farm
28|359|dbe7903e-7cd1-5159-9d5d-0a36bd9567bd|Oscar M. Hutcheson|875be368-7f6a-5430-b6cd-95895da8541c|1942-12-13|736||
30|359|84ae5d87-b517-5086-b57f-e7f2433f76a1|Enoth G. Hutchins|d69cdee9-5a9f-526d-85d5-8339b75808e8|1946-05-16|000||
31|359|00a28278-1696-5f37-a06a-b2e62b0c9804|Frank M. Hutchins|a6ebc6d4-0090-59ff-816b-5c98730b865c|1942-08-22|002||
34|359|2acdb789-1dda-5755-95b4-5f1d9c87303a|John T. Hutchinson Jr.|b1b55071-d5b9-5456-96dc-7ba6c8da6833|1942-07-16|185||
38|360|44f9194f-e3d2-5bb1-aec1-b07d1c21185d|Marvin Lee Hutson|fbd8228a-1660-5bf1-9293-fc763c595d67|1942-09-29|316|172|Farm hand on a general farm
44|360|25f50a27-db63-5217-8517-5a24994df302|William I. Hutton|d49102dc-526e-57b2-93fa-a80dc57700ce|1942-11-09|048|171|Draftsman
45|360|5f46776e-f4d4-59b4-8f4a-095d8b663018|Wils Huus|87eb44ac-5c77-59cc-9e60-849376ed65e1|1942-03-16|830||"""
HOLDS = {
    5: ("conflicting","rejected","conflicting_sources",
        "The protected field belongs to a different given name and surname in the Army record. No original document establishes a relation to the indexed William C. Hurley; no military or civilian work is attributed."),
    8: ("probable","probable","needs_identity_review",
        "The protected field and normalized full name agree. Reviewed results do not corroborate the common name with a second war-era fact; the broad retail category names no store and is withheld."),
    9: ("probable","probable","needs_identity_review",
        "The protected field matches a John E. Hurt Army entry. Variant-name searches do not supply another identity clue. The mining category neither identifies an employer nor supports oil-industry work."),
    14: ("probable","probable","needs_identity_review",
         "The protected field agrees. Several wartime William Hussey results differ by initial or lack another identifier; the Army code alone does not establish a performance career or employer for this filing."),
    28: ("probable","probable","needs_identity_review",
         "The protected field agrees, but the Army row prints Jr. and the index does not. The driving category and any suffix remain provisional pending an original signature or unit record."),
    30: ("high_confidence","accepted","requires_archival_review",
         "The unusual name and exact protected field agree. The surviving May 16, 1946 row postdates OSS; an all-zero occupation field is not evidence of unemployment."),
    31: ("probable","probable","needs_identity_review",
         "The protected field agrees, and private appears in both documents. Neither states a unit or establishes a separate person-specific clue; the actor category is not published for this common name."),
    34: ("probable","probable","needs_identity_review",
         "The name, suffix and protected field agree. Results bearing a similar wartime name do not independently distinguish this filing; do not treat a broad sales category as a named employer."),
    45: ("high_confidence","accepted","needs_temporal_review",HUUS_ID),
}
LIMITS = {
    7: "The broad skill code does not specify an aircraft manufacturer, trade or workplace. The rendered codebook distinguishes it from the automobile code on the preceding line.",
    10: "The category does not identify the farm, its owner, or whether he worked for wages.",
    16: "The office is not named. The separate Warren Hunlein filing on page 221 has no matching field or signed spelling.",
    25: "No farm, landowner or employer is named; keep Leevi as printed.",
    38: "A later college athletics list names a Marvin Lee Hutson but does not date attendance or substantiate civilian employment.",
    44: "The code does not identify a drafting specialty, industry, or employing firm.",
}


def build():
    idx, army, _, codes = official()
    sources = [
        dict(idx,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 357–360",
             locator="Printed p. 222; also p. 221/8 for the separately printed Hunlein surname"),
        dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT; targeted page 222 exact field comparisons"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical pp. 170–174, contemporary civilian occupational codes"),
        dict(source(P+"denver","https://history.denverlibrary.org/sites/history/files/10th_mountain_index_0.pdf",
                    "Members of the 10th Mountain Division: 99th Infantry listing",
                    "Denver Public Library","Denver Public Library, Western History and Genealogy",None,
                    "Alphabetical headquarter company entry under Nels Huus, unit abbreviated HQ 99TH INF.",B),access_date=DATE),
        dict(source(P+"bolland","https://www.casematepublishers.com/9781636241210/among-the-firsts-lieutenant-colonel-gerhard-l-bollands-unconventional-war/",
                    "Among the Firsts: Lieutenant Colonel Gerhard L. Bolland's Unconventional War",
                    "Matthew T. Bolland","Casemate Publishers","2022",
                    "Printed pp. 105–107; battalion recruitment context and p. 107 roster entry for Nels Huus. ISBN 9781636241210.",C),access_date=DATE),
        dict(source(P+"colin","https://www.colin.edu/wp-content/uploads/2024/11/Co-Lin-SHOF-Year-list-for-website-and-sharing1.pdf",
                    "Co-Lin Sports Hall of Fame year list","Copiah–Lincoln Community College",
                    "Copiah–Lincoln Community College",None,
                    "Marvin Lee Hutson appears in an undated career context; honors list does not establish attendance or employment before OSS.",B),access_date=DATE),
    ]
    battalion = organization(P+"99th","United States Army, 99th Infantry Battalion (Separate)",
                             "U.S. Army infantry battalion","military",
                             organization_id="a520c0e7-81d8-5aea-90d7-ddb0b2ce5eff",
                             aliases=["99th Infantry","Viking Battalion"],active_dates="1942-1945",
                             normalization_notes="Existing canonical organization reused; the roster abbreviation HQ 99TH INF is preserved in evidence.")
    people, attempts, decisions, affiliations, claims = [], [], [], [], []
    for line in ROWS.splitlines():
        row,box,pid,name,cid,date,code,page,role = line.split("|")
        row = int(row)
        identity,decision,status,ident = HOLDS.get(row,("high_confidence","accepted","occupation_only_found",EXACT))
        step = (
            "Verify an original signed name and OSS assignment date; the roster documents the unit but not exact transfer."
            if row==45 else "Find the earlier service or employment record; the matched Army entry is after OSS."
            if row==30 else "Verify the original field and locate a second identity clue before assigning work."
            if not role else "Identify the named workplace and exact OSS sequence in an independent record.")
        action = f"Review Box {box}. {step}"
        note = ident
        extra_refs = ()
        if role:
            note += " The recorded code is a dated observation, not an employer or an OSS transfer date. " + LIMITS[row]
        if row==38:
            extra_refs = ("colin",)
        if row==45:
            extra_refs = ("denver","bolland")
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=ident,research_status=status,
                           manual_review_required=True,archival_review_priority="medium" if role or row==45 else "high",
                           next_action=action,**({"name_variants":["Nels Huus"]} if row==45 else {})))
        refs = [dict(source_key=P+"index",locator_override=f"Printed p. 222/{row}, Box {box}",support_type="context_only"),
                dict(source_key=P+"army",locator_override=f"Army entry {date}; protected fields omitted",
                     support_type="supports" if role else "context_only")]
        refs.extend(dict(source_key=P+x,support_type="supports" if row==45 else "context_only") for x in extra_refs)
        if role:
            refs.append(dict(source_key=P+"codes",locator_override=f"Physical p. {page}; three-digit civilian code {code}"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T03:31:00-05:00",completed_at=DATE+"T03:35:00-05:00",
                             query_text=f"Printed p. 222/{row}: {name}; protected Army comparison and documentary career follow-up.",
                             query_variant_type="page222_protected_comparison",outcome="source_reviewed",sources_reviewed=len(refs),
                             research_notes=note,rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
        decisions.append((cid,decision,ident))
        if not (role or row==45):
            continue
        key = P+f"observation-{row}"
        if row==45:
            wording = "The U.S. Army's 99th Infantry Battalion (Separate) headquarters roster lists Nels Huus before his appearance in an OSS selection roster."
            timing = "The book documents the unit-to-OSS recruitment context but does not give a dated individual transfer or exclude intervening assignments. No civilian employer is identified."
            a = dict(organization_key=P+"99th",organization_name_as_found="HQ 99TH INF",relationship_type="military_assignment",
                     role_title="Enlisted member, headquarters",date_precision="Wartime sequence; individual dates unknown",
                     pre_oss_temporal_basis="documented_prewar",source_quality=B,publication_status="published")
        else:
            wording = f"The Army entry dated {date} records the civilian category: {role}."
            timing = note
            a = dict(relationship_type="unknown",role_title=role,occupation=role,start_date=date,end_date=date,
                     date_precision="Single dated Army observation",pre_oss_temporal_basis="temporal_relation_uncertain",
                     source_quality=A,publication_status="publish_qualified")
        affiliations.append(dict(key=key,person_id=pid,identity_confidence=identity,claim_confidence="high",research_notes=timing,**a))
        claims.append(dict(key=key+"-claim",affiliation_key=key,person_id=pid,
                           claim_type="occupation" if role else "other_pre_oss_affiliation",claim_text=wording,
                           evidence_paraphrase=timing,identity_match_assessment=ident,temporal_assessment=timing,match_notes=ident,
                           publication_status=a["publication_status"],claim_confidence="high",source_quality=a["source_quality"],sources=refs))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=sources,organizations=[battalion],person_updates=people,
                research_attempts=attempts,affiliations=affiliations,claims=claims),decisions


if __name__ == "__main__":
    data, decisions = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer = csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,state,note,REVIEWER,P+"v1") for cid,state,note in decisions)
