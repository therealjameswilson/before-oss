"""Replay George Iwatsubo's school and two named jobs before OSS."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, organization, source

DATE = "2026-11-30"
P = "b1136-p226-iwatsubo-"
OUTPUT = ROOT / "research/evidence-page226-iwatsubo_batch-1136_2026-11-30.json"
PERSON = "837f9fca-2007-5504-9f60-f7fc0dd189b7"
C = "C_reputable_contemporary_or_scholarly"
MATCH = (
    "Shibusawa reports that George Iwatsubo moved to Chicago before his August 1944 OSS hire and cites his named RG 226 "
    "personal history statement and dated security memorandum. The contemporary resettler card independently "
    "agrees on full name and the Gila River-to-Chicago sequence. His full name and Selma connection also agree "
    "between the resettler card and the senior yearbook."
)
ACTION = (
    "Review Box 365 for the end of his shipping-clerk job, any intervening affiliation and the exact OSS "
    "appointment date. Verify the original personnel documents cited by the historian."
)


def build():
    index, _, _, _ = official()
    sources = [dict(index, key=P+"index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Box 365",
                    locator="Printed p. 226, row 27")]
    material = (
        ("card", "https://digicoll.lib.berkeley.edu/record/176513/files/cubanc_35_1_01277506ta_part_5.pdf#page=18",
         "Individual Resettler—Chicago: George Iwatsubo", None, "The Bancroft Library, University of California, Berkeley",
         "1944-03-16", "Digital object 176513, part 5, physical pp. 17–18; employment table on p. 18", B),
        ("article", "https://doi.org/10.1353/jaas.2005.0053",
         "The Artist Belongs to the People: The Odyssey of Taro Yashima", "Naoko Shibusawa",
         "Journal of Asian American Studies; Johns Hopkins University Press", "2005-10",
         "Vol. 8, no. 3, p. 266 and n. 34; George Iwatsubo's named OSS file and 19 August 1944 memorandum", C),
        ("yearbook", "https://digicoll.lib.berkeley.edu/record/174579/files/cubanc_35_1_00260437ta.pdf#page=22",
         "Rivulet (1943)", "Students of Canal High School", "The Bancroft Library, University of California, Berkeley",
         "1943", "Digital object 174579, physical pp. 22 and 29; senior roster and Selma connection", B),
        ("edition", "https://digital.denverlibrary.org/nodes/view/2029490",
         "Rivulet yearbook (1943)", "Students of Canal High School", "Denver Public Library Special Collections",
         "1943", "C373.79175 C16ri 1943; catalog record identifies school, place and edition", B),
    )
    sources.extend(dict(source(P+k, u, t, c, r, d, l, q), access_date=DATE)
                   for k, u, t, c, r, d, l, q in material)
    orgs = [
        organization(P+"farm", "F. Yoshida", "farm employer", "business_and_industry", city="Alamosa",
                     state_or_region="Colorado",
                     normalization_notes="The card records the employer and city in one cell. The farm's formal name is unknown."),
        organization(P+"shipping", "Stern McGivney & Co.", "company", "business_and_industry", city="Chicago",
                     state_or_region="Illinois",
                     normalization_notes="Historical spelling from the shipping-clerk entry; no industry or successor is inferred."),
        organization(P+"school", "Canal High School", "high school", city="Rivers", state_or_region="Arizona",
                     normalization_notes="School at the Gila River incarceration camp; attendance is not employment."),
    ]
    entries = (
        ("farm", "F. Yoshida-Alamosa, Colo.", "Seasonal farm worker", "employment", "1943-06", "1943-11",
         "Month", "Alamosa", "Colorado",
         "George Iwatsubo did seasonal farm work for F. Yoshida in Alamosa, Colorado, from June to November 1943.",
         "The resettler card gives F. Yoshida, Alamosa, in its employer column and records June and November 1943.",
         "The card dates both months before his August 1944 OSS hire. The later shipping-clerk job is documented separately.",
         "card"),
        ("shipping", "Stern McGivney & Co.", "Shipping clerk", "employment", "1943-12-08", None,
         "Start day; end unknown", "Chicago", "Illinois",
         "George Iwatsubo started work as a shipping clerk for Stern McGivney & Co. on December 8, 1943.",
         "The employment table records a shipping clerk at Stern McGivney & Co., starting December 8, with no leaving date.",
         "The start precedes his reported August 1944 OSS hire. The card gives no leaving date and cannot establish "
         "that he was recruited from this job.",
         "card"),
        ("school", "Canal High School", "High-school student", "student", "1943", None,
         "Yearbook observation; school term dates not established", "Rivers", "Arizona",
         "Canal High School's 1943 yearbook lists George Iwatsubo among its seniors.",
         "The yearbook includes him as a senior and lists Selma beside his name; its 1943 edition is separately cataloged.",
         "The contemporary school record predates his August 1944 OSS hire. It establishes attendance, not an employer.",
         "yearbook"),
    )
    affiliations, claims = [], []
    for tag, printed, role, kind, start, end, precision, place, region, statement, paraphrase, timing, evidence in entries:
        key = P+"role-"+tag
        affiliation = dict(key=key, person_id=PERSON, organization_key=P+tag, organization_name_as_found=printed,
                           role_title=role, relationship_type=kind, start_date=start, end_date=end, date_precision=precision,
                           city=place, state_or_region=region, country="United States",
                           pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                           claim_confidence="high", source_quality=B, publication_status="published", research_notes=timing)
        if kind == "employment":
            affiliation.update(occupation=role, employer_name_status="named")
        affiliations.append(affiliation)
        refs = [dict(source_key=P+evidence)]
        if tag == "school":
            refs.append(dict(source_key=P+"edition", support_type="context_only"))
        refs.extend(dict(source_key=P+s, support_type="context_only") for s in ("index", "article"))
        claims.append(dict(key=key+"-claim", person_id=PERSON, affiliation_key=key, claim_type="other_pre_oss_affiliation",
                           claim_text=statement, evidence_paraphrase=paraphrase, temporal_assessment=timing,
                           identity_match_assessment=MATCH, match_notes=MATCH, claim_confidence="high",
                           source_quality=B, publication_status="published", sources=refs))
    update = dict(person_id=PERSON, identity_status="high_confidence", identity_evidence=MATCH,
                  research_status="documented_prewar_employer_found", next_action=ACTION, manual_review_required=True,
                  archival_review_priority="medium")
    attempt = dict(key=P+"attempt", person_id=PERSON, source_adapter="manual_primary_source_review", attempt_number=1,
                   started_at=DATE+"T04:37:00-05:00", completed_at=DATE+"T04:40:00-05:00",
                   query_text="Printed p. 226/27: George Iwatsubo; OSS appointment, Gila River school, Chicago resettlement and occupations.",
                   query_variant_type="personnel_file_citation_and_contemporary_school_employment_records",
                   outcome="source_reviewed", sources_reviewed=5,
                   research_notes="Two jobs and attendance predate OSS. Named file pointers corroborate identity without independently proving an immediate predecessor.",
                   rejection_reasons="The shipping-clerk end date is blank. Do not infer direct recruitment, graduation or the employer's modern successor.",
                   next_action=ACTION, research_agent_version=P+"v1")
    return dict(bundle_version=P+"v1", reviewer="Before OSS page 226 documentary reviewer", sources=sources,
                organizations=orgs, affiliations=affiliations, claims=claims, person_updates=[update],
                research_attempts=[attempt])


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
