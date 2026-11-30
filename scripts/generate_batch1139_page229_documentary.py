"""Replay two Project Eagle identifications and two index-label reviews."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1139-p229-docs-"
OUTPUT = ROOT / "research/evidence-page229-documentary_batch-1139_2026-11-30.json"
JANKOWSKI = "95eae130-9c0c-5e24-90eb-695fe6340574"
JASIAK = "e71ec317-3b57-5924-bfb7-b5fc1b2d6aa1"
JAVAMAN = "5be97b11-323b-5008-918f-5c96ef45eba6"
JEDBURG = "dfec0fab-cfc9-511a-9ae0-29010e7bfa0b"
MATCH = (
    "Micgiel's archival study names the person under this exact OSS index spelling, apart from Polish diacritics, "
    "in Project Eagle records. Its footnote gives the name used before OSS and points to the contemporary nominal entry "
    "in RG 226, Entry 210. The same-named unrelated biographies do not match that documented alias and context."
)


def ref(tag, **extra):
    return dict(source_key=P+tag, **extra)


def build():
    index, _, _, _ = official()
    sources = [
        dict(index,key=P+"index",archival_identifier="RG 226, Entry A1-224, Boxes 370–371",
             access_date=DATE,locator="Printed p. 229; visual review of exact spelling, notes and row context"),
        dict(source(P+"eagle",
                    "https://www.universitas.com.pl/pl/ksiazki/1167-2123-project-eagle-polscy-wywiadowcy-w-raportach-i-dokumentach-wojennych-amerykanskiego-biura-sluzb-strategicznych.html",
                    "Project Eagle: Polish Intelligence Officers in Reports and Wartime Documents of the Office of Strategic Services",
                    "John S. Micgiel","Universitas","2019",
                    "Printed pp. 143–144, notes 196–197; personnel background from NARA RG 226, Entry 210, Box 5, Folder 29",C),
             access_date=DATE,archival_identifier="ISBN 978-83-242-3549-0; cites NARA RG 226, Entry 210, Box 5, Folder 29"),
        dict(source(P+"schedule",
                    "https://www.archives.gov/files/records-mgmt/rcs/schedules/independent-agencies/rg-0226/nc1-226-80-01_sf115.pdf#page=11",
                    "Records disposition inventory for Record Group 226, continuation of NC1-226-79-1",
                    "National Archives and Records Service","National Archives and Records Administration",None,
                    "Physical p. 11, item 66.A: Javaman and Simmons project records",A),
             access_date=DATE,archival_identifier="NC1-226-80-01, item 66.A"),
        dict(source(P+"rg",
                    "https://www.archives.gov/research/guide-fed-records/groups/226.html",
                    "Records of the Office of Strategic Services (OSS)",
                    "National Archives and Records Administration","National Archives and Records Administration",None,
                    "Textual records, description of 1944 Jedburgh Teams correspondence and reports",A),access_date=DATE),
    ]
    org = dict(key=P+"german-force",canonical_name="German armed forces (Wehrmacht)",historical_name="Wehrmacht",
               aliases=["German armed forces"],organization_type="armed forces",sector="military",country="Germany",
               active_dates="1935–1945",normalization_notes="The Polish study says German military without naming a service branch. "
               "This broader organization is distinct from the canonical German Army (Heer) record.")
    people, attempts, affiliations, claims = [], [], [], []
    for row, box, pid, original, birth, label, resolution, status, query, result, limit, date_started, action in (
        (10,370,JANKOWSKI,"Józef Jankowski","Józef Parlich","eagle","high_confidence","occupation_only_found",
         "Jozef/Józef Jankowski; Polish wartime and OSS project records; alias Parlich and mine and military chronology",
         "Micgiel's archival footnote identifies Józef Parlich, his mining work and two German call-ups.",
         "No mine owner, exact work dates or immediate OSS predecessor identified. Other Jankowski wartime biographies were not used.",
         "T05:42:00-05:00",
         "Review Box 370 and Entry 210, Box 5, Folder 29 for the mine or employer, work terms and the sequence between Allied custody and OSS."),
        (29,371,JASIAK,"Józef Jasiak","Józef Kowalski","eagle","high_confidence","requires_archival_review",
         "Jozef/Józef Jasiak; Polish military archives, aliases, Project Eagle nominal entry and earlier occupation",
         "Micgiel's archival footnote identifies Józef Kowalski and dates his German military conscription before Project Eagle.",
         "The study describes his radio role for Project Eagle, not at an earlier civilian employer. Earlier schooling is unnamed.",
         "T05:42:00-05:00",
         "Review Box 371 and Entry 210, Box 5, Folder 29 for earlier civilian work, school and the post-surrender sequence into Project Eagle."),
        (33,371,JAVAMAN,None,None,"schedule","unresolved","requires_archival_review",
         "Exact printed Javaman, Proj and star; RG 226 records disposition inventory and project title variants",
         "The printed project label agrees with the official NARA inventory for OSS project records. No person is named by this row.",
         "The inventory establishes project usage, but does not establish the full contents of Box 371 or name anyone from it.",
         "T05:42:00-05:00",
         "Request the Box 371 folder list or cover for this project label. Preserve the index row; do not assign a personal employment history."),
        (37,371,JEDBURG,None,None,"rg","unresolved","requires_archival_review",
         "Exact printed Jedburg, Pers and star; NARA RG 226 series search for Jedburgh teams and personnel",
         "The printed text reads like a collective personnel label. NARA independently documents Jedburgh team records.",
         "The series guide does not identify the Box 371 folder contents, a team roster or any individual from this row.",
         "T05:42:00-05:00",
         "Request the Box 371 folder cover or roster. Keep the printed spelling and avoid duplicating people already indexed elsewhere."),
    ):
        evidence = MATCH if label=="eagle" else result+" "+limit
        if row==10:
            evidence += " The index itself notes Polish Ar."
        options = dict(name_variants=[original,birth]) if label=="eagle" else {}
        people.append(dict(person_id=pid,identity_status=resolution,identity_evidence=evidence,research_status=status,
                           manual_review_required=True,archival_review_priority="medium",next_action=action,**options))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
                             started_at=DATE+date_started,completed_at=DATE+"T05:48:00-05:00",
                             query_text=f"Printed p. 229/{row}, Box {box}: {query}.",query_variant_type="official_index_and_dated_documentary_review",
                             outcome="source_reviewed",sources_reviewed=2,research_notes=result,rejection_reasons=limit,
                             next_action=action,research_agent_version=P+"v1"))
        if label!="eagle":
            confidence = "high" if label=="schedule" else "medium"
            claims.append(dict(key=P+f"index-label-{row}",person_id=pid,claim_type="archival_file_status",
                               claim_text=("This appears to be the index label for an OSS project, not an individual's name."
                                           if label=="schedule" else "This appears to be a collective personnel label, not an individual's name."),
                               evidence_paraphrase=result,identity_match_assessment=evidence,
                               temporal_assessment="The index label does not establish the dates or individual contents of the physical folder.",
                               source_quality=A,claim_confidence=confidence,
                               publication_status="published" if confidence=="high" else "publish_qualified",
                               match_notes=limit,sources=[ref("index",locator_override=f"Printed p. 229/{row}, Box {box}"),ref(label)]))
    roles = (
        (JANKOWSKI,10,370,"mining",None,"Miner","unknown",None,"Documented before 1943 call-up; dates of work unknown",
         "Before Project Eagle, Józef Parlich, indexed as Józef Jankowski, worked as a miner.",
         "Micgiel's personnel summary describes mining and says he was sent to mine work after a May 1941 call-up.",
         "Earlier civilian occupation; the record does not name a mine, operator, duration or verified last civilian employer.",
         "Printed pp. 143–144, note 196; Parlich's mine work"),
        (JANKOWSKI,10,370,"service",P+"german-force","Conscripted serviceman","military_assignment","1943-03",
         "Second call-up in March 1943; surrendered to Allies on June 30, 1944",
         "Parlich was called up for German military service in March 1943 and surrendered to the Allies in June 1944.",
         "The personnel summary distinguishes the first call-up and mine work from the second call-up and service in France.",
         "This was compulsory service before Project Eagle. The branch and the interval between surrender and OSS-linked recruitment are not established.",
         "Printed pp. 143–144, note 196; Parlich's second call-up and surrender"),
        (JASIAK,29,371,"service",P+"german-force","Conscripted serviceman","military_assignment","1943-06-24",
         "Call-up June 24, 1943; surrendered to Allies on June 25, 1944",
         "Józef Kowalski, indexed as Józef Jasiak, was conscripted into the German military in June 1943 and surrendered to the Allies in June 1944.",
         "Micgiel's personnel summary dates the call-up, deployment to France and surrender.",
         "This was compulsory service before Project Eagle, not civilian employment. Neither the earlier unit nor exact OSS intake is established.",
         "Printed pp. 143–144, note 197; Kowalski's call-up and surrender"),
    )
    for pid,row,box,tag,organization,role,relationship,start,precision,statement,paraphrase,timing,locator in roles:
        key = P+f"{row}-{tag}"
        extra = dict(occupation="Miner") if tag=="mining" else dict(organization_key=organization,organization_name_as_found="wojsko niemieckie")
        affiliations.append(dict(key=key,person_id=pid,relationship_type=relationship,start_date=start,
                                 date_precision=precision,role_title=role,pre_oss_temporal_basis="documented_prewar",
                                 immediate_pre_oss=False,last_civilian_pre_service=False,identity_confidence="high_confidence",
                                 claim_confidence="high",source_quality=C,publication_status="published",research_notes=timing,**extra))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,
                           claim_type="occupation" if tag=="mining" else "other_pre_oss_affiliation",
                           claim_text=statement,evidence_paraphrase=paraphrase,identity_match_assessment=MATCH,
                           temporal_assessment=timing,match_notes=MATCH,source_quality=C,claim_confidence="high",
                           publication_status="published",sources=[ref("eagle",locator_override=locator),
                           ref("index",support_type="context_only",locator_override=f"Printed p. 229/{row}, Box {box}")]))
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 229 documentary reviewer",sources=sources,
                organizations=[org],affiliations=affiliations,claims=claims,person_updates=people,research_attempts=attempts)


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
