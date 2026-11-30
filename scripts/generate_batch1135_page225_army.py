"""Replay twelve protected-field reviews from the official Army comparison."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

DATE = "2026-11-30"
P = "b1135-p225-army-"
OUTPUT = ROOT / "research/evidence-page225-army_batch-1135_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1135_page225_army.csv"
REVIEWER = "Before OSS page 225 Army comparison reviewer"
EXACT = "The available name elements and nonshared protected field agree with the dated official Army entry."
LEONARD = "3209db7b-b524-5c5b-bd1f-5df21873b822"
LEONARD_ID = (
    "The National Park Service account and CIA-hosted study both identify Leonard Iron Moccasin in OSS. "
    "The Army row agrees with the nonshared protected field and the distinctive name elements but has an extra letter "
    "where the two surname words join. The printed index name is preserved."
)
CASES = (
    (3,363,"9431a7a4-5e61-5c58-9492-c699f84e2130","3582e7b1-e785-5c45-91d3-9136fe769d7d","1942-09-20","045",None,None,
     "The Army surname is shortened to IRG. The forename, S. initial and field agree, but abbreviation and the likely name are not a signed bridge. The performance code is withheld."),
    (5,364,LEONARD,"e8061503-e37f-5a41-a02f-99c7452181a1","1942-11-23","497",174,"Electrician",
     "The field is a civilian occupation observed on the Army entry day, not a work period. No electrical firm, school or last civilian employer is named."),
    (10,364,"12b08c7a-be25-5fdc-ab5f-e9f50e129f24","661e153f-776e-559e-9ef4-312f50a47c35","1942-03-11","401",173,"Skilled baker",
     "The occupational group does not identify a bakery or establish ownership. A clipped alternate-field note is not an independent match."),
    (12,364,"8fbb986e-5bf2-5ecb-aaf0-b356ed56199a","8699a5c6-8c6a-528d-997e-654d2b7dce2a","1943-01-30","227",None,None,
     "This entry dates to 1943 and no reviewed intake dates the indexed individual's OSS start against it. The food-service code names no workplace and is held."),
    (16,364,"b61e5aef-ac20-5bb9-b9cf-fde7e11dfce2","7c3ddaa8-5b05-5b87-a330-65c816650c4c","1946-03-25","093",None,None,
     "The available Army entry is after OSS ended; it cannot establish earlier work, grade or predecessor. No civilian category is assigned."),
    (27,364,"b6e5411e-6ff4-5868-9c92-d2084d6ef2fd","825f6737-bdce-516d-afd1-203ce4dbde8c","1942-02-12","716",174,
     "Semiskilled painting work outside construction and maintenance",
     "The occupational group explicitly excludes construction and maintenance painting; no paint employer or location is identified."),
    (28,364,"35de719a-f3ef-5438-8ba3-8305f5181f0f","3b7592b3-e274-5129-826d-b3261eddb67d","1942-11-12","485",None,None,
     "The protected field and surname/given name agree; the Army row omits the indexed E. initial. No signed bridge, employer or clear OSS chronology is established."),
    (30,364,"a5af4805-7adf-5b4d-aadd-4061caa8831e","eab88a24-51d5-5659-ad5c-97ea1707209a","1942-06-24","736",174,
     "Semiskilled chauffeur or driver",
     "The category includes drivers of several vehicle types. It names no workplace or specific vehicle, and the June entry's relation to OSS is not established."),
    (36,364,"234118d0-4969-5406-b0cc-8cf92916148c","37c5a788-76b7-54cb-8738-80eb8db0dfa4","1942-08-18","001",170,
     "Accountant or auditor",
     "There is no named firm, no distinction between the two occupations in the group, and no confirmed OSS intake date."),
    (37,364,"bca2f49d-c5ba-51cd-afab-a3c1a5d5b502","b9ace492-7829-5f2b-8e11-c2300c65d5c5","1943-04-13","170",None,None,
     "The 1943 sales-clerk field lacks a predecessor link or named retailer; it is withheld."),
    (38,365,"b5d74bcc-cf9b-5109-8d40-ef6c81fad6f0","343aeadd-a316-545b-84df-6fcf192dea3d","1943-07-16","736",None,None,
     "The printed Glen differs from Glenn in the matching-field Army row. The final name and middle initial alone do not prove a signed variant or dated predecessor."),
    (46,362,"5224cc28-a125-53a8-85f0-5ab73c67152b","ea5b138f-97ac-56c0-831f-5c045e1a46ba","1942-07-22","105",None,None,
     "The PDF prints Isles, Box 362; the matching-field Army row prints Iles. The later indexed grade does not independently bridge those spellings. The occupation is withheld."),
)


def build():
    index, army, _, codes = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 362–365",
             locator="Printed p. 225; row and box supplied with claim"),
        dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT; pinned page-225 exact field comparisons"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical pp. 170–174; period civilian occupation codes"),
        dict(source(P+"nps","https://www.nps.gov/articles/instructing-for-dangerous-missions.htm",
                    "Instructing for Dangerous Missions","John Whiteclay Chambers II","National Park Service",None,
                    "Kenney's recollection of Leonard Iron Moccasin, note 94; former teaching occupation, not a named school",B),
             access_date=DATE),
        dict(source(P+"cia","https://www.cia.gov/resources/csi/static/Louis-Ojibway.pdf",
                    "Remembering Louis Austin O’Jibway","John Whiteclay Chambers II","CIA Center for the Study of Intelligence",None,
                    "Physical p. 15, endnote 1 identifies Leonard Iron Moccasin; corroborating wartime service only",B),
             access_date=DATE),
    ]
    updates, attempts, affiliations, claims, decisions = [], [], [], [], []
    for row,box,pid,cid,day,code,page,role,limit in CASES:
        probable = row in {3,28,38,46}
        identity = "probable" if probable else "high_confidence"
        ident = LEONARD_ID if pid==LEONARD else limit if probable else EXACT
        status = ("occupation_only_found" if role else "needs_identity_review" if probable else
                  "requires_archival_review" if row==16 else "needs_temporal_review")
        action = (f"Review Box {box} for a signed name, corroborating field and dated service or work."
                  if probable else f"Review Box {box} for the exact OSS intake, predecessor and named workplace.")
        updates.append(dict(person_id=pid,identity_status=identity,identity_evidence=ident,research_status=status,
                            next_action=action,manual_review_required=True,archival_review_priority="medium" if role else "high"))
        attempts.append(dict(
            key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
            started_at=DATE+"T04:23:00-05:00",completed_at=DATE+"T04:26:00-05:00",
            query_text=f"Printed p. 225/{row}, Box {box}; verified Army protected field and occupational code.",
            query_variant_type="protected_field_and_dated_civilian_code",outcome="source_reviewed",
            sources_reviewed=5 if pid==LEONARD else 3 if page else 2,
            research_notes=f"Army observation {day} with civilian code {code}. {limit}"+(" "+LEONARD_ID if pid==LEONARD else ""),
            rejection_reasons=limit,next_action=action,research_agent_version=P+"v1"))
        decisions.append((cid,"probable" if probable else "accepted",ident if ident==limit else ident+" "+limit))
        if not role:
            continue
        earlier = day < "1942-06-13"
        confidence = "high" if earlier else "medium"
        pub = "published" if earlier else "publish_qualified"
        timing = "This is the civilian occupation field at Army entry, not an employment interval. "+limit
        key=P+f"coded-{row}"
        affiliations.append(dict(
            key=key,person_id=pid,occupation=role,role_title=role,relationship_type="unknown",start_date=day,
            date_precision="Army entry day only; not a start date of employment",
            pre_oss_temporal_basis="documented_prewar" if earlier else "temporal_relation_uncertain",
            identity_confidence=identity,claim_confidence=confidence,source_quality=A,publication_status=pub,research_notes=timing))
        refs=[dict(source_key=P+"index",locator_override=f"Printed p. 225/{row}, Box {box}",support_type="context_only"),
              dict(source_key=P+"army",locator_override=f"Army entry dated {day}; protected field omitted"),
              dict(source_key=P+"codes",locator_override=f"Physical p. {page}, code {code}")]
        if pid==LEONARD:
            refs.extend(dict(source_key=P+s,support_type="context_only") for s in ("nps","cia"))
        claims.append(dict(
            key=key+"-claim",person_id=pid,affiliation_key=key,claim_type="occupation",
            claim_text=f"The Army entry dated {day} records the civilian category: {role}.",
            evidence_paraphrase=f"The official Army entry gives code {code}; the period codebook defines this category.",
            identity_match_assessment=ident,temporal_assessment=timing,match_notes=ident,claim_confidence=confidence,
            source_quality=A,publication_status=pub,sources=refs))
    teaching_timing = ("The wartime acquaintance recalled an earlier teaching role, but did not date it or name the school. "
                       "It may have preceded OSS; neither a last civilian employer nor an order relative to the electrician field is established.")
    affiliations.append(dict(
        key=P+"teacher",person_id=LEONARD,occupation="High school teacher",role_title="High school teacher",
        relationship_type="unknown",date_precision="Undated recollection of earlier work",
        pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence="high_confidence",
        claim_confidence="medium",source_quality=B,publication_status="publish_qualified",research_notes=teaching_timing))
    claims.append(dict(
        key=P+"teacher-claim",person_id=LEONARD,affiliation_key=P+"teacher",claim_type="occupation",
        claim_text="A wartime colleague recalled that Leonard Iron Moccasin had taught high school. The date and school are not established.",
        evidence_paraphrase="Kenney recalled Leonard Iron Moccasin as a high-school teacher on a reservation; he did not know the subject.",
        identity_match_assessment=LEONARD_ID,temporal_assessment=teaching_timing,match_notes=LEONARD_ID,
        claim_confidence="medium",source_quality=B,publication_status="publish_qualified",
        sources=[dict(source_key=P+"nps"),dict(source_key=P+"cia",support_type="context_only"),
                 dict(source_key=P+"index",support_type="context_only",locator_override="Printed p. 225/5, Box 364")]))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=sources,affiliations=affiliations,claims=claims,
                person_updates=updates,research_attempts=attempts),decisions


if __name__ == "__main__":
    data, decisions = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,reason,REVIEWER,P+"v1") for cid,decision,reason in decisions)
