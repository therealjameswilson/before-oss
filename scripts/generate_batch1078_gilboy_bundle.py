"""Page 168 opening: documented college work and student status for Elizabeth Gilboy."""
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

P = "b1078-gilboy-"
C = "C_reputable_contemporary_or_scholarly"
DATE = "2026-11-29"
PERSON = "d265dc05-01a3-5695-9170-49a7882cb058"
OUTPUT = ROOT / "research/evidence-page168-gilboy-opening_batch-1078_2026-11-29.json"
MATCH = ("The index's Elizabeth W. Gilboy matches Elizabeth Waterman Gilboy in the archival economic history. "
         "Barnard's inventory explicitly cross-references the Waterman and Gilboy names. The historical account identifies her as a wartime OSS economist, "
         "and the 1930 Harvard account and archival scholarship independently corroborate the Harvard committee position.")
ACTION = ("Examine Box 272 and Harvard and Radcliffe employment records to date the transition, establish the last civilian post, "
          "and distinguish concurrent graduate advising from a documented appointment.")


def ref(slug, context=False):
    return dict(source_key=P + slug, support_type="context_only" if context else "supports")


def build_bundle():
    sources = [dict(official_sources()[0], key=P + "index", access_date=DATE,
                    archival_identifier="RG 226, Entry A1-224, Box 272", locator="PDF p. 168 row 44, indexed Elizabeth W. Gilboy",
                    rights_notes="Protected identifier withheld.")]
    sources.extend(dict(source(P + slug, *args), access_date=DATE) for slug, *args in (
        ("crimson", "https://www.thecrimson.com/article/1930/1/28/economic-research-at-harvard-recently-aided/",
         "Economic Research at Harvard Recently Aided by $150,000 Grant from the Rockefeller Foundation", None,
         "The Harvard Crimson", "1930-01-28", "Paragraph on the Harvard committee offices, Elizabeth Lane Waterman and earlier Wellesley instruction", C),
        ("bjerkholt", "https://www.econstor.eu/bitstream/10419/165961/1/877412162.pdf",
         "Wassily Leontief and the Discovery of the Input-Output Approach", "Olav Bjerkholt",
         "University of Oslo, Department of Economics; EconStor", "2016-11-13",
         "Section The Harvard Committee on Research in the Social Sciences; archival correspondence and grant records", C),
        ("collier", "https://www.irwincollier.com/harvard-nine-radcliffe-graduate-students-petition-to-attend-economics-seminary-1926/",
         "Harvard. Nine Radcliffe graduate students petition to attend Economics Seminary, 1926", "Irwin Collier",
         "Economics in the Rear-View Mirror", "2017", "Elizabeth Lane Waterman biographical sketch; degrees, committee work and wartime OSS", C),
        ("barnard", "https://archives.barnard.edu/sites/default/files/inline-files/alumnae_biographical_files_inventory_0.pdf",
         "Alumnae biographical files inventory", "Barnard Archives and Special Collections",
         "Barnard College", None, "Item 135, Elizabeth (Waterman) Gilboy, class of 1924, transcript reference", A),
    ))
    organizations = [dict(key=key, organization_id=oid, canonical_name=name, historical_name=name, aliases=aliases,
                          organization_type=kind, sector="academia_and_research", city=city, state_or_region=state,
                          country="United States", normalization_notes=note)
                     for key, oid, name, aliases, kind, city, state, note in (
        ("harvard", "45ddf347-21c6-59f5-a8ae-517418adf941", "Harvard University", [], "university", "Cambridge", "Massachusetts",
         "Existing canonical organization reused; student and employment relationships remain separate."),
        ("wellesley", "4d27bf23-407b-52dc-8d4a-5862f301b835", "Wellesley College", ["Wellesley"], "college", "Wellesley", "Massachusetts",
         "Student attendance is kept separate from employment and does not make the college an employer."),
        ("barnard", "2fccdad1-6dea-523a-9ba5-4a9c954dda43", "Barnard College", ["Barnard College of Columbia University"], "college",
         "New York", "New York", "Barnard is preserved as the employing college and is not silently collapsed into Columbia University."),
    )]
    records = [
        ("harvard", "Harvard Committee on Research in the Social Sciences", "committee secretary", "employment", "1930", None,
         "Attested January 1930; a retrospective chronology gives 1930–41 as her executive-secretary tenure. No source reviewed establishes an immediate transfer to OSS.",
         "Elizabeth Waterman Gilboy was secretary of Harvard's Committee on Research in the Social Sciences before OSS.",
         "The 1930 campus newspaper names Elizabeth Lane Waterman as the new committee secretary. Bjerkholt documents the same position under the later Gilboy name.",
         [ref("crimson"), ref("bjerkholt"), ref("collier")], C),
        ("wellesley", "Wellesley College", "instructor", "employment", None, None,
         "Attested as an earlier job in January 1930; exact appointment dates and department are not given.",
         "Elizabeth Waterman Gilboy was an instructor at Wellesley College before her Harvard committee appointment.",
         "The contemporary campus newspaper identifies the incoming secretary as a former Wellesley instructor. It does not give her appointment dates or department.",
         [ref("crimson"), ref("bjerkholt", True), ref("collier", True)], C),
        ("barnard", "Barnard College", "student in economics and sociology", "student", None, "1924",
         "The archives attest to the 1924 class and transcript; the biographical source identifies the degree field. Enrollment start is not stated.",
         "Elizabeth Waterman Gilboy graduated from Barnard College in 1924, a student affiliation rather than employment.",
         "Barnard's archival inventory associates the Waterman and Gilboy names with the 1924 transcript. Collier's sketch gives the fields of study.",
         [ref("barnard"), ref("collier")], B),
    ]
    affiliations, claims = [], []
    for slug, wording, title, kind, start, end, timing, text, para, refs, quality in records:
        common = dict(key=P + slug, person_id=PERSON, source_quality=quality, claim_confidence="high", publication_status="published")
        affiliations.append(dict(common, organization_key=slug, organization_name_as_found=wording, role_title=title,
                                 relationship_type=kind, employer_name_status="named" if kind == "employment" else None,
                                 start_date=start, end_date=end, date_precision=timing, pre_oss_temporal_basis="documented_prewar",
                                 identity_confidence="high_confidence", research_notes=timing))
        claims.append(dict(common, affiliation_key=P + slug, claim_type="other_pre_oss_affiliation",
                           claim_text=text, evidence_paraphrase=para, temporal_assessment=timing,
                           identity_match_assessment=MATCH, match_notes=MATCH, sources=[ref("index", True), *refs]))
    return dict(bundle_version="batch-1078-gilboy-v1", reviewer="Before OSS page 168 opening review", sources=sources,
                organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=[dict(person_id=PERSON, identity_status="high_confidence", identity_evidence=MATCH,
                                     name_variants=["Elizabeth Lane Waterman", "Elizabeth Waterman Gilboy"],
                                     research_status="documented_prewar_employer_found", archival_review_priority="high",
                                     manual_review_required=False, next_action=ACTION)],
                research_attempts=[dict(key=P + "review", person_id=PERSON, source_adapter="manual_primary_source_review",
                                        query_text='"Elizabeth W. Gilboy", "Elizabeth Waterman Gilboy" and "Elizabeth Lane Waterman" with Harvard committee, prewar Wellesley employment, Barnard archives and wartime OSS.',
                                        query_variant_type="contemporary_employer_and_institutional_review",
                                        started_at=DATE + "T03:34:49-05:00", completed_at=DATE + "T03:41:00-05:00",
                                        outcome="source_reviewed", sources_reviewed=6, candidate_sources_rejected=1,
                                        rejection_reasons="Later Harvard research directorship does not date the preceding role. The contemporary evidence supports earlier employment but not an immediate transfer or unverified concurrent appointment.",
                                        research_notes=MATCH, next_action=ACTION, attempt_number=1,
                                        research_agent_version="before-oss-b1078-gilboy-v1")])


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
