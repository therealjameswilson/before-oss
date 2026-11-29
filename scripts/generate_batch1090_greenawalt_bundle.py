"""Recreate Norman Greenawalt's linked page 180 prehistory."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1078_gilboy_bundle import C
from scripts.generate_batch1088_opening_bundle import DATE

P = "b1090-p180-greenawalt-"
PERSON = "c3b7ea70-32bc-597d-95e1-fb0746e3bc28"
ARMY = "be9113b3-8579-5f27-83f7-31c3a2598959"
REVIEWER = "Before OSS page 180 Greenawalt reviewer"
OUTPUT = ROOT / "research/evidence-page180-norman-greenawalt_batch-1090_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1090_greenawalt.csv"
MATCH = (
    "The nonshared protected field links the printed Norman E. Greenwalt with the Army's Norman E. Greenawalt. "
    "The Clark University graduate index uses Greenwalt for a 1939 geography M.A.; the Norman Earl Greenawalt obituary "
    "independently gives the same Clark geography degree, Army service and OSS assignment. Both surname forms are preserved."
)


def build_bundle():
    sources = [dict(item, key=P + slug, access_date=DATE) for item, slug in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Box 290", locator="Printed PDF p. 180, row 35",
                      rights_notes="Protected fields withheld; the index preserves the Greenwalt spelling.")
    sources[3].update(locator="Code No. 30, physical PDF p. 171, group 031")
    sources += [dict(source(P + slug, *metadata), access_date=DATE) for slug, *metadata in (
        ("post", "https://www.washingtonpost.com/archive/local/2001/06/27/obituaries/9c3c7c48-340d-4b36-a7bc-aa7ecda10480/",
         "Obituaries: Norman Earl Greenawalt", None, "The Washington Post", "2001-06-27",
         "Norman Earl Greenawalt entry; Lower Providence, Clark, COI and Army-to-OSS chronology", C),
        ("clark", "https://www.clarku.edu/departments/geography/www-content/blogs.dir/5/files/sites/44/2018/10/burnhamindex.pdf",
         "Graduate School of Geography thesis and dissertation index", "Clark University Graduate School of Geography",
         "Clark University", None, "1939 M.A. section; Norman E. Greenwalt thesis in human geography. Residential details excluded.", B),
        ("agency", "https://www.archives.gov/research/holocaust/finding-aid/military/rg-226.html",
         "Records of the Office of Strategic Services, Record Group 226", "National Archives and Records Administration",
         "National Archives and Records Administration", None,
         "Introductory institutional history: COI established July 1941; OSS established June 13, 1942", A),
    )]
    organizations = [
        dict(key="coi", organization_id="70915c6a-2d7e-51e7-b1c5-55de6a714851",
             canonical_name="Office of the Coordinator of Information", historical_name="Coordinator of Information",
             aliases=["COI", "Office of Coordinator of Information"], organization_type="federal intelligence and information office",
             sector="federal_government", country="United States", active_dates="1941-07-11 to 1942-06-13",
             normalization_notes="NARA records COI as the predecessor whose functions were divided between OSS and OWI in June 1942. No individual transfer is inferred from agency succession alone."),
        dict(key="clark", organization_id="340698d7-b22b-5bc1-9bb7-c76f949fa36e",
             canonical_name="Clark University", historical_name="Clark University", aliases=["Clark University Graduate School of Geography"],
             organization_type="university", sector="academia_and_research", city="Worcester",
             state_or_region="Massachusetts", country="United States", active_dates="1887-present",
             normalization_notes="The Graduate School of Geography is retained as a historical unit of Clark University rather than a separate employer."),
    ]
    affiliations, claims = [], []

    def ref(slug, *, context=False):
        return dict(source_key=P + slug, support_type="context_only" if context else "supports")

    def add(slug, org, as_found, title, kind, day, precision, timing, statement, evidence, refs, quality, **place):
        common = dict(key=P + slug, person_id=PERSON, claim_confidence="high", source_quality=quality,
                      publication_status="published")
        affiliations.append(dict(common, organization_key=org, organization_name_as_found=as_found, role_title=title,
                                 occupation=title if kind == "unknown" else None, relationship_type=kind,
                                 start_date=day, date_precision=precision, identity_confidence="high_confidence",
                                 pre_oss_temporal_basis="documented_prewar", research_notes=timing, **place))
        claims.append(dict(common, affiliation_key=common["key"], claim_type="occupation" if kind == "unknown" else "other_pre_oss_affiliation",
                           claim_text=statement, evidence_paraphrase=evidence, identity_match_assessment=MATCH,
                           temporal_assessment=timing, match_notes=MATCH,
                           sources=[*refs, ref("index", context=True)]))

    add("coi", "coi", "Office of Coordination of Information", None, "government_assignment", "1942",
        "1942 reported; appointment date and duties unspecified",
        "The office predated OSS. Neither automatic transfer nor a gap-free sequence to his later Army OSS attachment is documented.",
        "Greenawalt's obituary places the beginning of his Washington career at the Office of the Coordinator of Information in 1942.",
        "The obituary identifies the predecessor office; NARA independently documents the June 1942 organizational change.",
        [ref("post"), ref("agency", context=True), ref("army", context=True)], C, country="United States")
    add("teaching", None, None, "high school principal and geography teacher", "unknown", None,
        "Before wartime service; exact dates not stated",
        "The obituary places the school work before the war. The Army category was observed in May 1943 and does not date or identify the school.",
        "Before wartime service, Greenawalt was a high school principal and taught geography in Lower Providence, Pennsylvania.",
        "The obituary gives the roles and locality. Army group 031 independently matches the secondary-school teacher or principal grouping.",
        [ref("post"), ref("army"), ref("code"), ref("tech", context=True)], C,
        city="Lower Providence", state_or_region="Pennsylvania", country="United States")
    add("clark", "clark", "Clark University", "geography master's degree student", "student", "1939",
        "Degree listed under 1939; enrollment dates unknown",
        "The 1939 M.A. precedes his wartime duties; student status is not paid employment.",
        "Clark University records Norman E. Greenwalt's 1939 master's thesis in geography.",
        "The university listing and obituary agree on the degree and field under the two surname spellings.",
        [ref("clark"), ref("post", context=True)], B, city="Worcester", state_or_region="Massachusetts", country="United States")
    action = "Request the Box 290 file for his COI appointment, the transition into Army OSS service, and the named Lower Providence school."
    return dict(bundle_version="batch-1090-p180-greenawalt-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims,
                person_updates=[dict(person_id=PERSON, identity_status="high_confidence", identity_evidence=MATCH,
                                     research_status="needs_temporal_review", manual_review_required=True, archival_review_priority="high",
                                     name_variants=["Norman E. Greenawalt", "Norman Earl Greenawalt"], next_action=action)],
                research_attempts=[dict(key=P + "review-35", person_id=PERSON, source_adapter="manual_primary_source_review",
                                        query_text='"Norman E. Greenwalt"/"Norman E. Greenawalt", OSS, teaching, Clark geography and federal assignment; private Army crosswalk.',
                                        query_variant_type="exact_variant_period_archival_employment_review",
                                        started_at=DATE + "T08:01:00-05:00", completed_at=DATE + "T08:04:45-05:00",
                                        outcome="source_reviewed", sources_reviewed=7, next_action=action, attempt_number=1,
                                        research_notes="The two spellings are corroborated by the 1939 institutional degree and wartime service. "
                                                       "No payment, school name or immediate transfer was established. The first Washington duty could predate his 1943 Army entry.",
                                        research_agent_version="before-oss-b1090-p180-greenawalt-v1")])


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerow(("candidate_match", ARMY, "accepted", MATCH, REVIEWER, "army-page180-greenawalt-v1"))
