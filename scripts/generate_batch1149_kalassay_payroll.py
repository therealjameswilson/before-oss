"""Karl W. Kalassay's dated civil-service payroll, not an inferred transfer."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1149-kalassay-"
PID = "dab03523-f9f0-5c1f-948f-8c211e624991"
OUT = ROOT / "research/evidence-karl-kalassay_batch-1149_2026-11-30.json"
MATCH = ("The uncommon indexed name Karl Kalassay agrees with Karl W. Kalassay on the contemporary federal payroll and in a later official personnel-context dispatch. "
         "The 2010 death notice gives Karl Wilhelm Kalassay and specifically says he served in both OSS and CIA, connecting the payroll's W. and the wartime context independently. "
         "The printed OSS row itself supplies neither rank nor protected field.")
TIME = ("The register is a December 31, 1940 snapshot, printed in May 1941; it gives no hiring or separation dates. The 1942 transfer of OGR's functions does not show "
        "that Karl transferred with them or establish which agency immediately preceded his OSS service.")
NEXT = ("Compare Box 388 intake and appointment dates with the civilian personnel jacket and Press Intelligence Division office files in RG 44. "
        "Look for the separation notice from OGR and avoid treating the bulk agency transfer as a person-level appointment.")


def build():
    sources = [
        dict(official()[0],key=P+"index",archival_identifier="RG 226, Entry A1-224, Box 388",
             locator="Printed p. 239/12, Karl Kalassay"),
        dict(source(P+"payroll","https://www.govinfo.gov/content/pkg/GPO-CRECB-1941-pt4/pdf/GPO-CRECB-1941-pt4-13.pdf#page=15",
                    "Employees on pay roll of the Office of Government Reports as of Dec. 31, 1940",
                    "Office of Government Reports; included in Senate proceedings","Congressional Record, Government Publishing Office",
                    "1941-05-20","Vol. 87, pt. 4, printed p. 4249 / PDF image 15, Press Intelligence, right-hand column; ditto under Assistant clerk",A),
             archival_identifier="GPO-CRECB-1941-pt4-13, printed p. 4249"),
        source(P+"obituary","https://content.yudu.com/A1o4yu/WP100621/resources/23.htm",
               "Karl Wilhelm Kalassay death notice",None,"The Washington Post (edition image)", "2010-06-21",
               "Death Notices, Kalassay; expanded middle name and reported OSS/CIA service only",C),
        dict(source(P+"dispatch","https://www.archives.gov/files/research/jfk/releases/2025/0318/104-10217-10223.pdf",
                    "August 1965 dispatch, originating-officer box","Central Intelligence Agency",
                    "National Archives, JFK Assassination Records Collection","1965-08-20",
                    "Originating-officer box: Karl W. Kalassay. Name corroboration only; no pre-OSS chronology from this item",A),
             archival_identifier="104-10217-10223"),
        source(P+"ogr","https://www.archives.gov/research/guide-fed-records/groups/044.html",
               "Records of the Office of Government Reports (OGR)","National Archives","Guide to Federal Records",
               None,"RG 44: functions and recording history; 1942 organizational transition is not an individual's transfer",A),
    ]
    statement = "Karl W. Kalassay was on the Office of Government Reports payroll as an assistant clerk in the Press Intelligence Division on December 31, 1940."
    org = dict(key=P+"ogr-employer",canonical_name="Office of Government Reports",historical_name="Office of Government Reports",
               aliases=["OGR"],organization_type="federal agency",sector="federal_government",country="United States",
               normalization_notes="The federal payroll names OGR as the agency and Press Intelligence as the division. The later Office of War Information is not substituted.")
    employment = dict(key=P+"clerk",person_id=PID,organization_key=org["key"],organization_name_as_found="Office of Government Reports",
                      role_title="Assistant clerk, Press Intelligence Division",occupation="Assistant clerk",
                      relationship_type="employment",employer_name_status="named",
                      date_precision="Observed on December 31, 1940; employment dates unknown",
                      pre_oss_temporal_basis="documented_prewar",identity_confidence="high_confidence",claim_confidence="high",
                      source_quality=A,publication_status="published",research_notes=TIME)
    claim = dict(key=P+"clerk-claim",person_id=PID,affiliation_key=employment["key"],claim_type="other_pre_oss_affiliation",
                 claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=MATCH,match_notes=MATCH,
                 temporal_assessment=TIME,claim_confidence="high",source_quality=A,publication_status="published",
                 sources=[dict(source_key=P+s,support_type="supports" if s=="payroll" else "context_only")
                          for s in ("payroll","index","obituary","dispatch","ogr")])
    return dict(bundle_version=P+"v1",reviewer="Before OSS federal payroll reviewer",
                sources=[dict(s,access_date=DATE) for s in sources],organizations=[org],affiliations=[employment],claims=[claim],
                person_updates=[dict(person_id=PID,identity_status="high_confidence",identity_evidence=MATCH,
                                     name_variants=["Karl W. Kalassay","Karl Wilhelm Kalassay"],research_status="documented_prewar_employer_found",
                                     manual_review_required=True,archival_review_priority="high",next_action=NEXT)],
                research_attempts=[dict(key=P+"first-review",person_id=PID,source_adapter="manual_primary_source_review",attempt_number=1,
                                        started_at=DATE+"T10:02:00-05:00",completed_at=DATE+"T10:06:00-05:00",
                                        query_text="p. 239/12, Box 388: Karl Kalassay, Karl W. Kalassay, Karl Wilhelm Kalassay; NARA, contemporary payroll and federal appointments, and dated OSS linkage.",
                                        query_variant_type="exact_name_federal_payroll",outcome="source_reviewed",sources_reviewed=len(sources),
                                        rejection_reasons="A later dispatch and obituary support identity, not an earlier assignment. Neither a parent's profession nor the successor agency is attributed to him.",
                                        research_notes=MATCH+" "+TIME,next_action=NEXT,research_agent_version=P+"v1")])


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
