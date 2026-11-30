"""Replay the first documented reviews on printed page 233."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P="b1143-p233-opening-"
REV="Before OSS p. 233 opening documentary reviewer"
BASE="https://archive.dartmouthalumnimagazine.com/article/"
OUTPUT=ROOT/"research/evidence-page233-opening_batch-1143_2026-11-30.json"
DECISIONS=ROOT/"research/army_review_decisions_2026-11-30_batch1143_page233_opening.csv"
LARRABEE="1c5086e4-7e96-5470-a19a-cb50fa37b64d"
HARRY="b039445f-c260-5993-b7ad-b13bd8a4620f"
GEORGE="1c6f03e7-766d-57bc-8e92-7a6ac11befbd"
GERALD="0e4e59de-4b93-5c7f-ad75-43a154c96c40"
HOWARD="4dba4bed-fe09-5e5e-9bdc-e8b433734e85"


def build():
    idx,army,_,codes=official()
    sources=[
        dict(idx,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 376–377",
             locator="Printed p. 233, rows 7, 9, 14, 19, 33; cross-check p. 230/37"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; candidate-specific identity and date comparisons"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical p. 304, civilian occupation 9-92 (students)"),
    ]
    campus=(
        ("bing","1941/5/1/binghamton","Binghamton","Richard W. Stowell","1941-05",
         "April 1, 1941 gathering; lists Larry Johnson in the Class of 1943"),
        ("winter","1946/1/1/1943","1943",None,"1946-01",
         "Class notes; reports Larry Johnson serving with OSS in Burma"),
        ("full","2015/1/1/1943","1943",None,"2015-01",
         "Class notes; names Larrabee M. Johnson among the Class of 1943"),
        ("retired","1992/4/1/1943","1943",None,"1992-04",
         "Class notes; retrospective describes the OSS theater and subsequent law practice in New York"),
        ("armycamp","1944/6/1/1943","1943",None,"1944-06",
         "Class notes; places Larry Johnson at Fort Benning without a branch transfer date"),
    )
    sources.extend(dict(source(P+k,BASE+path,title,creator,"Dartmouth Alumni Magazine",date,loc,B),access_date=DATE)
                   for k,path,title,creator,date,loc in campus)
    sources.append(dict(source(P+"del","https://delawarewwiifallen.com/2021/09/21/2nd-lieutenant-george-m-johnson/",
                               "2nd Lieutenant George M. Johnson (1920–1944)",None,"Delaware's World War II Fallen","2021-09-21",
                               "Individual biography and documented second lieutenant grade; namesake only",C),access_date=DATE))
    larrabee=("The distinctive full name, exact nonshared protected field and Private grade agree across the original index "
              "and the only Army entry for Larrabee Johnson. Dartmouth's Class of 1943 names Larrabee M. Johnson in full in "
              "its later notes; the contemporary notes in the same class use Larry and document OSS service. The Binghamton association "
              "agrees with the Army's New York residency evidence, and the later account repeats the same OSS theater.")
    harry=("The exact protected field, Harry F. Johnson name, and Technical Sergeant grade all agree. The matching Army "
           "entry is dated November 2, 1945, after OSS was dissolved; the date is not proof of employment before the war or recruitment. "
           "No pre-OSS job is supported by this entry alone.")
    george=("No candidate appeared after the optional padding of the seven-character field. A same-name WWII second "
            "lieutenant and a differently ranked Junior are not verified matches for the indexed Major. No employer or unit is transferred.")
    gerald=("The exact protected field returns James B. Scofield in the Army data, a different given name, middle initial "
            "and surname. The exact-name Naval discovery does not connect either individual to this field. No Army role transfers to this profile.")
    howard=("The protected field also appears on Elmer C. Jensen's filing (printed p. 230/37, Box 372). The Army entry "
            "carries the Jensen name, not Howard E. Johnson. Neither an alias nor a duplication is established; no civilian role transfers.")
    subjects=(
        (33,377,LARRABEE,"high_confidence","requires_archival_review",larrabee,
         "Larrabee M Johnson, Larry Johnson; Army exact field, grade and student category; Dartmouth class and OSS coverage.",
         "Dartmouth is an earlier student affiliation, not an employer. The August 1943 Army record does not identify the school, "
         "and a Fort Benning mention does not establish the date of the OSS transition. The law practice is not earlier employment.",
         "Review Box 377 or Dartmouth records for enrollment dates and dated pre-OSS assignment or release orders.",8),
        (14,376,HARRY,"high_confidence","needs_temporal_review",harry,
         "Harry F Johnson, Technical Sergeant Harry Johnson; exact Army field, grade, WWII archives and occupational discovery.",
         "The Army entry is too late to establish the time of civilian work. Period directories do not corroborate a dated earlier employer.",
         "Check Box 376 and the original Army entry image for a pre-1945 prior work record and the earlier duty date.",2),
        (7,376,GEORGE,"ambiguous","needs_identity_review",george,
         "Major George M Johnson and suffix variants; official casualty, optional padded Army comparison and period news.",
         "Neither the Junior nor the Delaware namesake independently joins the grade and original field to the OSS listing.",
         "Verify the signed middle name, field type and dates of the commission and Major grade in Box 376.",3),
        (9,376,GERALD,"conflicting","conflicting_sources",gerald,
         "Gerald A Johnson; exact field, official Army, military and Naval discovery; compare James B Scofield.",
         "The same-name Naval lead is not an alternate identity or a verified job for this filing.",
         "Compare the original Box 376 signature, field type and appointment papers with the independent Army entry image.",2),
        (19,376,HOWARD,"conflicting","conflicting_sources",howard,
         "Howard E Johnson; exact field, same-name Army and wartime records; compare Elmer C Jensen in Box 372.",
         "The printed field is shared. Independent searches do not connect the two signed identities.",
         "Pull both Box 376 and Box 372 folders. Compare signed covers, field labels and dated transfer papers.",2),
    )
    people,attempts=[],[]
    for row,box,pid,ident,status,note,query,limit,action,count in subjects:
        extras=(
            dict(name_variants=["Larry Johnson"],personnel_category="enlisted_army_personnel",commissioned_officer=False)
            if pid==LARRABEE else dict(personnel_category="enlisted_army_personnel",commissioned_officer=False) if pid==HARRY else {}
        )
        people.append(dict(person_id=pid,identity_status=ident,identity_evidence=note,research_status=status,
                           next_action=action,manual_review_required=True,
                           archival_review_priority="high" if pid in (GEORGE,GERALD,HOWARD) else "medium",**extras))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
                             started_at=DATE+"T06:45:00-05:00",completed_at=DATE+("T06:53:00-05:00" if pid in (GERALD,HOWARD) else "T06:51:00-05:00"),
                             query_text=f"Printed p. 233/{row}, Box {box}: {query}",query_variant_type="documentary_predecessor_review",
                             outcome="source_reviewed",sources_reviewed=count,research_notes=note,rejection_reasons=limit,
                             next_action=action,research_agent_version=P+"v1"))
    org=P+"dartmouth"
    organizations=[dict(key=org,organization_id="876621b2-b018-55a7-800e-242fe98b2deb",
                        canonical_name="Dartmouth College",historical_name="Dartmouth College",
                        organization_type="college",sector="academia_and_research",city="Hanover",state_or_region="New Hampshire",
                        country="United States",normalization_notes="The published claim is student affiliation, not employment.")]
    key=P+"study"
    timing=("The 1941 Binghamton note already identifies Johnson with the Dartmouth Class of 1943 before OSS existed. "
            "The exact enrollment period and graduation are not stated. The August 1943 student code is a separate Army observation "
            "and names no school; later law practice is outside this claim.")
    affiliation=dict(key=key,person_id=LARRABEE,organization_key=org,organization_name_as_found="Dartmouth",
                     role_title="Student, Class of 1943",relationship_type="student",start_date="1941-04-01",
                     date_precision="Contemporary class affiliation observation; not an enrollment start",
                     pre_oss_temporal_basis="documented_prewar",identity_confidence="high_confidence",
                     claim_confidence="high",source_quality=B,publication_status="published",research_notes=timing)
    claim=dict(key=key+"-claim",person_id=LARRABEE,affiliation_key=key,claim_type="other_pre_oss_affiliation",
               claim_text="Larrabee M. Johnson was associated with the Dartmouth College Class of 1943 by April 1941.",
               evidence_paraphrase="Class notes identify him by his full name and by nickname; the 1941 note records his class year.",
               identity_match_assessment=larrabee,temporal_assessment=timing,match_notes=larrabee,
               claim_confidence="high",source_quality=B,publication_status="published",
               sources=[dict(source_key=P+k,support_type="supports" if k in ("bing","full") else "context_only")
                        for k in ("index","army","codes","bing","full","winter","retired")])
    return dict(bundle_version=P+"v1",reviewer=REV,sources=sources,organizations=organizations,affiliations=[affiliation],
                claims=[claim],person_updates=people,research_attempts=attempts),[
        ("b698c108-7397-5f14-8a89-c0c4d3a6fdc3","accepted",larrabee),
        ("e108bf6b-6847-555d-8ad1-e7197f1a7016","accepted",harry),
        ("36124f55-c1a0-554f-ab49-5fc53bb5ff3f","conflicting",gerald),
        ("6dab582b-5475-5621-bfb7-755f59f87b90","conflicting",howard),
    ]


if __name__=="__main__":
    bundle,decisions=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        for cid,decision,reason in decisions:
            writer.writerow(("candidate_match",cid,decision,reason,REV,P+"v1"))
