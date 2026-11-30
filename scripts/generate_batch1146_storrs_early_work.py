"""Link Cleveland H. Storrs to three dated earlier roles, with explicit source limits."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1146-storrs-early-"
PID = "255b1730-c44c-5917-99b4-a2e0040dcc88"
OUT = ROOT / "research/evidence-storrs-early-work_batch-1146_2026-11-30.json"
MATCH = ("The OSS index has the distinctive Cleveland H. Storrs. Yale's alumni bulletin expands the middle name to Hitchcock and explicitly identifies his OSS intelligence service as an Army major. The Medford paper independently matches the full name, Army major grade, intelligence service and veteran status. The newspaper does not corroborate the individual business appointments.")
NEXT = ("Review Box 751 for the exact wartime recall and OSS orders. Verify the dated corporate positions against the Yale Bulletin scan and contemporary company or brokerage records. Do not designate an immediate predecessor or final civilian employer without the personnel chronology.")
ROWS = (
    ("oil", "Oil Reclamation Company of Oklahoma", "petroleum company", "business_and_industry", "President", "employment", "1923", "1927",
     "The Yale alumni bulletin reports Storrs as president of the Oil Reclamation Company of Oklahoma from 1923 through 1927.",
     "This entirely predates OSS. The bulletin places later investment work between this company and WWII. Exact appointment dates, payroll terms and the company's operations are not established here."),
    ("investments", "Campbell, Peterson & Company, Inc.", "investment firm", "finance_and_banking", "Vice president", "employment", "1927", "1931",
     "The Yale alumni bulletin reports that Storrs was vice president of the investment firm Campbell, Peterson & Company, Inc., from 1927 through 1931.",
     "The dated years predate OSS. The bulletin describes later partnership and brokerage work; this is not his immediate assignment or final civilian role."),
    ("board", "Industro-Matic Corporation of America", "corporation", "business_and_industry", "Chair of the board", "professional_affiliation", "1941", "1950",
     "The Yale alumni bulletin reports that Storrs chaired the board of Industro-Matic Corporation of America beginning in 1941 and lists the position through 1950.",
     "The board role began before OSS and is reported across the wartime years; the evidence does not specify leave, pay, exclusivity or a transfer. A board title is not treated as civilian payroll employment."),
)


def ref(tag, **options):
    return dict(source_key=P+tag, **options)


def build():
    index = dict(official()[0],key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Box 751",
                 locator="Printed p. 451, row 31; Cleveland H. Storrs")
    bulletin_title = "Obituary Record of Graduates of the Undergraduate Schools Deceased During the Year Ending July 1, 1950"
    sources = [
        index,
        dict(source(P+"bulletin","https://doczz.net/doc/4300983/1949-1950-obituary-record-of-graduates-of-yale-university",
                    bulletin_title,"Yale University","Bulletin of Yale University; online transcription hosted by Doczz","1951-01-01",
                    "Series 47, no. 1, obituary record no. 109, printed pp. 111–112, Cleveland Hitchcock Storrs",B),access_date=DATE,
             archival_identifier="Bulletin of Yale University, Series 47, no. 1; Obituary Record no. 109",
             rights_notes="The named roles and years were read in the accessible transcription; the scan was located but its pages have not yet been compared. Project paraphrases only."),
        dict(source(P+"yale-catalog","https://guides.library.yale.edu/yalehistory/alumni",
                    "Resources on Yale History: Alumni Information","Yale University Library","Yale University Library",None,
                    "Sources for Biographical Information on Yale Alumni; Obituary Record of Graduates and official link to archived scans",B),access_date=DATE),
        dict(source(P+"press","https://oregonnews.uoregon.edu/lccn/sn97071090/1950-02-01/ed-1/seq-1/",
                    "Medford Mail Tribune, February 1, 1950",None,"Medford Mail Tribune; Historic Oregon Newspapers, University of Oregon",
                    "1950-02-01","Image 1; notice paragraphs giving Storrs's full name and Army intelligence service as a major",C),access_date=DATE),
    ]
    organizations, affiliations, claims = [], [], []
    for slug,name,kind,sector,role,relationship,start,end,sentence,timing in ROWS:
        key=P+slug
        organizations.append(dict(key=key,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
                                  normalization_notes="Name from the Yale alumni bulletin transcription. No successor, subsidiary, or legal relationship is inferred."))
        affiliations.append(dict(key=key+"-aff",person_id=PID,organization_key=key,organization_name_as_found=name,
                                 role_title=role,relationship_type=relationship,
                                 employer_name_status="named" if relationship=="employment" else None,
                                 start_date=start,end_date=end,date_precision="Year precision in the alumni bulletin",
                                 pre_oss_temporal_basis="documented_prewar",identity_confidence="high_confidence",
                                 claim_confidence="medium",source_quality=B,publication_status="publish_qualified",research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=PID,affiliation_key=key+"-aff",claim_type="other_pre_oss_affiliation",
                           claim_text=sentence,evidence_paraphrase=sentence,identity_match_assessment=MATCH,
                           temporal_assessment=timing,match_notes=("Business titles and dates are attested by the Yale bulletin transcription; the period paper independently corroborates identity and wartime intelligence service, not employment."),
                           claim_confidence="medium",source_quality=B,publication_status="publish_qualified",
                           sources=[ref("bulletin",locator_override="Printed p. 112, Cleveland Hitchcock Storrs, career paragraph"),
                                    ref("index",support_type="context_only"),ref("press",support_type="context_only"),
                                    ref("yale-catalog",support_type="context_only")]))
    return dict(bundle_version=P+"v1",reviewer="Before OSS Storrs source review",sources=sources,organizations=organizations,
                affiliations=affiliations,claims=claims,
                person_updates=[dict(person_id=PID,identity_status="high_confidence",identity_evidence=MATCH,
                                     name_variants=["Cleveland Hitchcock Storrs"],research_status="documented_prewar_employer_found",
                                     manual_review_required=True,archival_review_priority="high",next_action=NEXT)],
                research_attempts=[dict(key=P+"career-attempt",person_id=PID,source_adapter="manual_primary_source_review",
                                        attempt_number=2,started_at=DATE+"T08:17:30-05:00",completed_at=DATE+"T08:22:00-05:00",
                                        query_text="Cleveland H Storrs, Cleveland Hitchcock Storrs; named petroleum and investing roles, Yale bulletin and Library guide, period Oregon newspaper, official OSS index, and firm-level checks.",
                                        query_variant_type="independent_employer_follow_up",outcome="source_reviewed",sources_reviewed=4,
                                        research_notes="Read the entire relevant career paragraph in the Yale bulletin transcription. The academic guide points to the scans; original page comparison and contemporary corporate records remain follow-ups.",
                                        rejection_reasons="The later ranch is postwar. Non-comparable standard name results and the bulletin's undated corporate positions are not adopted. The stated board period is not an inferred last civilian employer or OSS transfer.",
                                        next_action=NEXT,research_agent_version=P+"v1")])


if __name__ == "__main__":
    evidence=build()
    EvidenceBundle.model_validate(evidence)
    OUT.write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
