"""Save the twelve remaining case-level Army crosswalk decisions on page 227."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

DATE = "2026-11-30"
P = "b1137-p227-army-"
OUTPUT = ROOT / "research/evidence-page227-army_batch-1137_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1137_page227_army.csv"
REVIEWER = "Before OSS page 227 Army comparison reviewer"
MATCH = "The exact nonshared protected field and available name elements match one dated official Army record."
JACOT = "1af9f907-8880-58b8-bf11-5c315680dd0b"
JACOT_ID = (
    MATCH+" The official Army history also identifies Nestor (Ed) Jacot at the indexed Technician Fifth Grade rank. "
    "The veterans' account corroborates the full name and 1945 OSS team but gives a different rank; the printed index is preserved."
)
# Printed row, box, stable identity IDs, Army date, code, codebook page, role, and review note.
ROWS = (
    (5,366,"7143e372-bec4-5990-bf9f-a63ed28ee4b6","a16f6645-a2f7-579d-9760-865beff2dcda","1943-07-02","068",171,None,
     "The exact protected field and Joseph Jackson agree, but several indexed Joseph Jackson records and the absence of a middle name or second detail prevent a confident linkage. The broad semiprofessional category is withheld."),
    (6,366,"dcbfca43-d17c-513e-99a7-17f163ae4b43","f517801a-0c79-5e43-a3e8-0faffb282b43","1943-01-21","721",None,None,
     "The protected field returns an entirely different first name, surname and middle initial. Do not transfer this Army entry or its occupation to Sergeant Junior C Jackson."),
    (14,367,"a3267306-95f7-5942-bea0-76f8a379145d","9504f95a-dc09-5ec4-a9a3-809492f7c7e6","1942-10-06","061",171,"Radio operator",
     "The Army name also retains the Junior suffix. The civilian radio category gives no station, employer or independently dated OSS start."),
    (22,367,"c1c20dda-0964-58f2-a942-2cc9c4ba2e0e","911dfb74-b4e5-528e-8ca5-3dd902d083fb","1943-01-16","138",171,"Stock clerk",
     "The exact protected-field and name match supports the recorded category. No stockroom, firm, or interval relative to OSS is established."),
    (28,367,"d201d63e-4df3-5872-b2aa-5e86dd0e64c1","b88cc121-ee99-5900-bd4e-fa9d4061286d","1943-02-26","098",171,"Other managerial or official occupation",
     "The broad group does not distinguish a manager from an official or specify a government agency, business or job title."),
    (32,367,"3218aa68-5178-54c1-8369-34fae291489c","6dd63007-32f0-5a54-aa0e-fad25a108e0e","1942-11-02","136",171,"Statistical clerk or compiler",
     "The code supplies a broad category, not an employer or a finding that he worked as a professional statistician."),
    (36,367,"86d09d35-ed7f-544e-9315-829affee5c50","4d85bae6-93a2-506e-ac0f-fbd0793b1f46","1943-06-04","760",None,None,
     "The matched field is filed as Harold B Jacobson in the Army source. The nearby unnumbered Harold B Jacobsen, in another box, does not corroborate that spelling or justify merging them. The occupation is withheld."),
    (37,368,"5d1b70d8-dc9d-5d17-9f77-83811bbbd9b2","882fe05c-3556-514c-ad07-4f8816146383","1946-07-12","301",None,None,
     "The Army row says Jacobson, not Jacobsen, and dates after OSS closed. It cannot be used to establish an earlier occupation even if a future signature resolves the spelling."),
    (38,367,"784428c7-9832-536c-94dc-0236ad0b7240","dea555fe-997a-5113-ba6f-b6b94983351a","1942-12-11","992",304,"Student",
     "The amended code reports student status without naming a school, degree, employer or the relation to OSS entry."),
    (40,368,"a1e4273c-dff1-5e47-a33d-86d778af6451","1998dcf1-a683-5e92-b01b-3a85a3001982","1942-03-19","948",None,None,
     "The protected field and given names agree, but the Army source spells the surname Jacobson rather than Jacobsen. No independent alias or signed record bridges the two forms; the occupation is withheld."),
    (41,368,"0c0a3315-9c2c-540a-bf4b-2f365440c06d","deb57da1-8716-5911-be5e-2cf66b96a6cd","1943-05-17","073",171,"Wholesale manager",
     "The code gives no company or line of trade. The date cannot be placed relative to his specific OSS intake."),
    (46,368,JACOT,"e6afd4d5-366e-55bc-a577-334150da9d81","1942-11-27","133",171,"Secretary",
     "The civilian category names no office or employer. It predates his documented OSS service in 1945, but the exact intake date and continuity are unknown."),
)


def build():
    index, army, _, codes = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 366–368",
             locator="Printed p. 227; row and box supplied with the claim"),
        dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT; pinned p. 227 protected-field comparisons"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical pp. 171 and 304; civilian categories"),
        dict(source(P+"dvids","https://www.dvidshub.net/news/451316/operation-magpie-liberates-allied-prisoners-china-17-aug-1945",
                    "Operation MAGPIE Liberates Allied Prisoners in China","Lori Stewart, U.S. Army Intelligence Center of Excellence",
                    "Defense Visual Information Distribution Service","2023-08-14",
                    "Team roster paragraph identifies Nestor (Ed) Jacot and Tech5 rank; OSS identity context",A),access_date=DATE),
        dict(source(P+"vets","https://442sd.org/learn/soldier/shigeru-hamada/","Shigeru Hamada",
                    "Sons and Daughters of the 442nd Regimental Combat Team","Sons and Daughters of the 442nd",
                    None,"August 1945 roster includes Nestor E. Jacot; this account gives a different grade",B),access_date=DATE),
    ]
    people, attempts, affiliations, claims, decisions = [], [], [], [], []
    for row,box,pid,cid,day,code,page,role,limit in ROWS:
        student = code == "992"
        ident_status = "conflicting" if row==6 else "probable" if not role else "high_confidence"
        ident = JACOT_ID if pid==JACOT else (MATCH+(" Junior is corroborated in the Army name." if row==14 else "")) if role else limit
        status = ("conflicting_sources" if row==6 else "needs_identity_review" if not role else
                  "needs_temporal_review" if student else "occupation_only_found")
        action = (f"Review Box {box} for the signed name and a corroborating record before assigning the Army entry." if not role else
                  f"Review Box {box} for a named {'school' if student else 'workplace'} and the exact OSS intake and predecessor.")
        extra = {"name_variants":["Nestor Ed Jacot"]} if pid==JACOT else {}
        people.append(dict(person_id=pid,identity_status=ident_status,identity_evidence=ident,research_status=status,
                           next_action=action,manual_review_required=True,archival_review_priority="medium" if role else "high",**extra))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
                             started_at=DATE+"T05:03:00-05:00",completed_at=DATE+"T05:06:00-05:00",
                             query_text=f"Printed p. 227/{row}, Box {box}; date, name elements, protected field and occupational category.",
                             query_variant_type="protected_field_and_dated_civilian_code",outcome="source_reviewed",
                             sources_reviewed=5 if pid==JACOT else 3 if page else 2,
                             research_notes=f"Army record dated {day}; civilian code {code}. {limit}",
                             rejection_reasons=limit,next_action=action,research_agent_version=P+"v1"))
        decision = "accepted" if role else "probable" if row==5 else "conflicting"
        decisions.append((cid,decision,limit if not role else ident+" "+limit))
        if not role:
            continue
        key=P+f"coded-{row}"
        timing = ("The date records the civilian category at Army entry, not the beginning of the role. "+
                  limit+" No exact OSS entry date has been established.")
        aff = dict(key=key,person_id=pid,role_title=role,relationship_type="student" if student else "unknown",
                   start_date=day,date_precision="Army entry observation; not the role's start",
                   pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence=ident_status,
                   claim_confidence="medium",source_quality=A,publication_status="publish_qualified",research_notes=timing)
        if not student:
            aff["occupation"] = role
        affiliations.append(aff)
        refs = [dict(source_key=P+"index",support_type="context_only",locator_override=f"Printed p. 227/{row}, Box {box}"),
                dict(source_key=P+"army",locator_override=f"Army entry dated {day}; protected field omitted"),
                dict(source_key=P+"codes",locator_override=f"Physical p. {page}, civilian category {code}")]
        if pid==JACOT:
            refs.extend(dict(source_key=P+s,support_type="context_only") for s in ("dvids","vets"))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,
                           claim_type="other_pre_oss_affiliation" if student else "occupation",
                           claim_text=f"The Army entry dated {day} records the civilian category: {role}.",
                           evidence_paraphrase=f"The dated Army entry gives code {code}; the period codebook defines this group.",
                           identity_match_assessment=ident,temporal_assessment=timing,match_notes=ident,claim_confidence="medium",
                           source_quality=A,publication_status="publish_qualified",sources=refs))
    bundle=dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=sources,affiliations=affiliations,claims=claims,
                person_updates=people,research_attempts=attempts)
    return bundle, decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,note,REVIEWER,P+"v1") for cid,decision,note in decisions)
