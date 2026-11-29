"""Reproduce twelve independently reviewed dispositions for index page 181."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1088_opening_bundle import MATCH

DATE = "2026-11-29"
P = "b1091-p181-open-"
REVIEWER = "Before OSS page 181 opening reviewer"
OUTPUT = ROOT / "research/evidence-page181-grell-gresselin-opening_batch-1091_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1091_opening.csv"
USMC = "https://www.govinfo.gov/content/pkg/GOVPUB-D214-PURL-gpo66817/pdf/GOVPUB-D214-PURL-gpo66817.pdf"
LEON = "2c08836d-1539-52e6-820b-ce845212fed0"
WILLIAM = "9c48faa3-677e-5ec6-824a-02b10ef41692"
YVES = "b657f9cb-11be-54b5-bc9e-87ccc39f22fa"

ARMY = (
    (1, "0b1afc72-b860-5808-aeee-5a90cd5d2b2e", "Raymond A. Gregory", 292, "2aee03d2-7bfc-5072-99f3-a9171575d01f", "1942-03-19", "475", 173, "machinist"),
    (3, "7b8abcaa-ed19-54a4-b4f7-f1c0824ac92c", "William C. Gregory", 292, "a3f24384-c9b4-575b-86bc-e1bca09d1f94", "1943-02-26", "954", 174, "utility occupations, not elsewhere classified"),
    (10, "f4b0e671-f62c-58d3-afa6-0417149eadd6", "Anthony F. Grenci", 292, "63ea90ef-d8c5-5182-9a0c-563dae4112b9", "1942-05-23", "073", 171, "wholesale manager"),
    (12, "5215cafc-7564-5147-ab32-f0b5da22ce45", "Joseph L. Grenci", 292, "fc201640-bcd6-54ec-afce-e58f8dd86445", "1941-02-17", "460", 173, "shoemaker or shoe repairer outside a factory"),
    (13, "db50a2ff-e1f1-5681-a953-af4530a7f23c", "John J. Grennan", 292, "5d09d21f-3509-5be7-8380-e09a2e6943d3", "1943-07-20", "221", 172, "bartender"),
    (16, "ebcb8f94-7268-55a7-b19a-31633733389a", "Homer J. Gresham", 292, "d15c52f3-7866-545b-9ef4-6e4860692cfb", "1942-04-20", "316", 172, "general farm hand"),
    (23, "1c837b42-9e45-55b4-b6e3-ca25e2a6bb26", "Andrew G. Grevis", 293, "434ae920-e560-5d06-b5d9-fc0eb35a3da2", "1943-07-10", "992", 304, "student"),
    (25, "dd07fa14-d0a6-5cd6-93e6-d4893cd44a91", "Herbert H. Grey", 293, "30e24709-5e23-501b-aea0-5f2bfe757395", "1943-09-04", "478", 174, "machine shop and related occupations, not elsewhere classified"),
    (40, "e60bd344-be52-55a0-b841-9f5176cf93ee", "John R. Griffin", 293, "db903e66-b435-50bc-900c-d04a3dff728b", "1942-10-26", "992", 304, "student"),
)


def build_bundle():
    sources = [dict(item, key=P + key, access_date=DATE) for item, key in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 292–293",
                      locator="Printed PDF p. 181", rights_notes="Original spelling, grades and notes checked. Protected fields withheld.")
    sources[3].update(locator="Code No. 30, physical PDF pp. 171–174 and 304")
    sources.extend(dict(item, access_date=DATE) for item in (
        source(P + "mattingly", USMC + "#page=172", "Herringbone Cloak—GI Dagger: Marines of the OSS",
               "Robert E. Mattingly", "History and Museums Division, Headquarters, U.S. Marine Corps; GovInfo",
               "1989", "Chapter XI, printed pp. 147–148 (physical pp. 172–173); Chapter XIII, physical p. 221", B),
        source(P + "manche", "https://francelibre.net/hommage-resistance-manche-32/",
               "Hommage et reconnaissance aux Français Libres et aux Résistants de l’Intérieur de la Manche",
               None, "Fondation de la France Libre", None, "Section I, internal Resistance, Centurie and Cotentin paragraphs", B),
        dict(source(P + "shd", "https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_G.pdf#page=662",
                    "Dossiers administratifs de résistantes et résistants: lettre G", "Service historique de la Défense",
                    "Centre historique des archives, Vincennes; Musée de la Résistance en ligne", None,
                    "Subseries GR 16 P, physical p. 662, Yves Auguste Gresselin entry; inventory only", A),
             archival_identifier="GR 16 P 270195"),
    ))
    organizations = [
        organization("drake", "Drake Hotel", "hotel", "business_and_industry", city="New York",
                     state_or_region="New York", normalization_notes="The New York hotel named by Mattingly; not merged with same-name hotels elsewhere."),
        organization("moritz", "Hotel St. Moritz", "hotel", "business_and_industry", city="New York",
                     state_or_region="New York", normalization_notes="The historical New York hotel; no modern successor or chain is substituted."),
        organization("usmc", "United States Marine Corps", "military service", "military",
                     organization_id="48217a0d-8af9-5502-b0ed-f24d49f634f9", aliases=["U.S. Marine Corps", "USMC"],
                     normalization_notes="Marine Corps commission is modeled separately from civilian employment."),
        dict(key="centurie", canonical_name="Réseau Centurie", historical_name="Centurie", aliases=["Centurie"],
             organization_type="wartime resistance network", sector="unknown", country="France",
             normalization_notes="The resistance network, not an employer or a French military branch. The cited role is specific to Cotentin."),
    ]
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, *, context=False):
        return dict(source_key=P + slug, locator_override=locator,
                    support_type="context_only" if context else "supports")

    def index(row, box):
        return ref("index", f"Printed PDF p. 181 row {row}, Box {box}", context=True)

    def record(row, pid, name, box, status, identity, match, query, note, action, count):
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match,
                            research_status=status, manual_review_required=identity != "high_confidence",
                            archival_review_priority="high", next_action=action))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 181/{row}: "{name}"; {query}',
                             query_variant_type="institutional_period_archive_earlier_work_review",
                             started_at=DATE + "T08:30:00-05:00", completed_at=DATE + "T08:41:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, research_notes=note,
                             next_action=action, attempt_number=1, research_agent_version="before-oss-b1091-p181-open-v1"))

    def add(pid, slug, identity, match, statement, paraphrase, timing, refs, *, claim_type,
            confidence="high", quality=B, **aff_values):
        key = P + slug
        common = dict(key=key, person_id=pid, claim_confidence=confidence, source_quality=quality,
                      publication_status="published" if confidence == "high" else "publish_qualified")
        affiliations.append(dict(common, identity_confidence=identity, research_notes=timing, **aff_values))
        claims.append(dict(common, affiliation_key=key, claim_type=claim_type, claim_text=statement,
                           evidence_paraphrase=paraphrase, identity_match_assessment=match, match_notes=match,
                           temporal_assessment=timing, sources=refs))

    for row, pid, name, box, _, date, code, page, role in ARMY:
        student = code == "992"
        note = ("The entry does not name a school, establish enrollment dates, or describe paid work." if student else
                "The Army category does not name a workplace, employing organization or length of employment.")
        timing = "The date identifies the Army observation, not the OSS appointment or dates of civilian work or study."
        add(pid, f"army-{row}", "high_confidence", MATCH, f"The {date} Army entry records the civilian category: {role}.",
            f"Army civilian category {code}. {note}", timing,
            [ref("army", f"Army entry {date}; protected fields withheld"), ref("code", f"Physical PDF p. {page}, group {code}"),
             ref("tech", context=True), index(row, box)], claim_type="occupation", confidence="medium", quality=A,
            relationship_type="student" if student else "unknown", role_title=role, occupation=None if student else role,
            start_date=date, end_date=date, date_precision="Army-entry observation only",
            pre_oss_temporal_basis="temporal_relation_uncertain")
        record(row, pid, name, box, "occupation_only_found", "high_confidence", MATCH,
               "exact and initial variants, OSS and earlier work; named candidate discovery; protected Army comparison and occupation guide",
               note, f"Check Box {box} for earlier applications, named organizations and the OSS appointment date.", 4)

    grell_match = ("The Marine Corps history explicitly names William F. Grell (full middle name begins with F), calls him a Marine captain, "
                   "and recounts his OSS transfer. The index agrees on the name and captain's grade; the history also separately identifies Leon Grell.")
    william_refs = [ref("mattingly", "Chapter XI, printed pp. 147–148; physical PDF pp. 172–173"), index(8, 292)]
    add(WILLIAM, "drake", "high_confidence", grell_match,
        "William F. Grell managed New York's Drake Hotel when he applied to the Marine Corps in December 1942.",
        "Mattingly names the hotel and the job and places it at Grell's application for a commission.",
        "December 1942 is the dated observation immediately before his U.S. wartime service; exact hotel employment dates are not given.",
        william_refs, claim_type="last_civilian_pre_service", organization_key="drake", organization_name_as_found="Drake Hotel",
        role_title="hotel manager", relationship_type="employment", city="New York", state_or_region="New York", country="United States",
        date_precision="Observed December 1942; employment dates unknown", last_civilian_pre_service=True,
        pre_oss_temporal_basis="strongly_date_bounded")
    add(WILLIAM, "elliott", "high_confidence", grell_match,
        "Grell served as assistant officer-in-charge of the officers' club at Marine Corps Camp Elliott before joining OSS.",
        "Mattingly places the club assignment before a May 1943 meeting with an OSS representative, and next describes Grell reporting for OSS work.",
        "The assignment and recruitment are close in the documented sequence. The club release date and formal OSS transfer order are not known.",
        william_refs, claim_type="immediate_pre_oss_affiliation", organization_key="usmc", organization_name_as_found="Marine Corps",
        role_title="assistant officer-in-charge, officers' club at Camp Elliott", relationship_type="military_assignment", country="United States",
        date_precision="Between Marine application in December 1942 and OSS recruitment in 1943; exact dates unknown",
        immediate_pre_oss=True, pre_oss_temporal_basis="strongly_date_bounded")
    add(WILLIAM, "moritz", "high_confidence", grell_match,
        "Grell worked at New York's Hotel St. Moritz before moving into the brewing-malt trade in 1934.",
        "The Marine Corps history names the hotel as a job after his arrival in the United States in 1930 and before he joined the import firm.",
        "The chronology bounds the earlier employment between the 1930 arrival and the 1934 change of work; the hotel job title is not stated.",
        william_refs, claim_type="other_pre_oss_affiliation", organization_key="moritz", organization_name_as_found="Hotel St. Moritz",
        relationship_type="employment", city="New York", state_or_region="New York", country="United States",
        date_precision="Between 1930 arrival and 1934 move; exact dates unknown", pre_oss_temporal_basis="documented_prewar")
    add(WILLIAM, "malt", "high_confidence", grell_match,
        "Grell took a position with brewing-malt importer Arthur Herssens's firm in 1934; the employer's formal name is not established.",
        "The history describes Grell joining the importer's firm and returning to hotel work after the war disrupted supplies.",
        "The account places the beginning in 1934 and the return to hotels after the wartime disruption; it supplies no precise ending date or job title.",
        william_refs, claim_type="other_pre_oss_affiliation", confidence="medium", employer_name_status="unnamed",
        relationship_type="employment", start_date="1934", date_precision="Start year only; end date uncertain",
        pre_oss_temporal_basis="documented_prewar")
    record(8, WILLIAM, "William F. Grell", 292, "verified_employer_found", "high_confidence", grell_match,
           "Grell and USMCR, OSS, hotel and brewing-malt employment; primary Marine Corps institutional history",
           "The Drake Hotel is the last documented civilian employer before his U.S. wartime service. Camp Elliott is a separate military predecessor to OSS.",
           "Check Box 292 for the Camp Elliott transfer order and a dated application or work history naming the malt importer.", 2)

    leon_match = ("The Marine Corps history independently names Leon Grell in wartime OSS service and describes his Marine commission. "
                  "The rare name, service and adjacent separate William Grell filing are consistent with the indexed captain and USMCR note.")
    add(LEON, "antwerp", "high_confidence", leon_match,
        "Leon Grell worked in the grain trade in Antwerp after World War I.",
        "Mattingly places Leon and William in the Antwerp grain business after the war and separately describes Leon's wartime Marine and OSS identity.",
        "It is an earlier livelihood. The source does not specify a firm, employee or proprietor status, when Leon left the trade, or his immediate OSS predecessor.",
        [ref("mattingly", "Printed p. 147 (physical p. 172); wartime identity in chapter XIII (physical p. 221)"), index(7, 292)],
        claim_type="occupation", role_title="grain trade", occupation="grain trade", relationship_type="unknown",
        city="Antwerp", country="Belgium", date_precision="After World War I; Leon's exact dates unknown", pre_oss_temporal_basis="documented_prewar")
    record(7, LEON, "Leon M.F. Grell", 292, "occupation_only_found", "high_confidence", leon_match,
           "Leon and Léon Grell, both initials, USMCR, OSS and grain trade; official Marine Corps publication",
           "Earlier trade, firm unknown. The wartime Marine commission is not modeled as a separate pre-OSS assignment.",
           "Check Box 292 for earlier jobs, immigration and commission chronology; compare period Antwerp business directories.", 2)

    yves_match = ("The distinctive name and printed French descriptor agree with a French resistance figure named by the Fondation and indexed by the "
                  "Service historique de la Défense. Neither French source cross-references the OSS personnel file, so the identification remains probable.")
    yves_refs = [ref("manche"), ref("shd", context=True), index(19, 293)]
    yves_timing = "The Fondation places the role in wartime Centurie organization after March 1942; no OSS appointment date or sequence is established."
    add(YVES, "grocer", "probable", yves_match,
        "A history published by the Fondation de la France Libre identifies a likely match, Yves Gresselin, as a wholesale grocer.",
        "The Fondation names the occupation when describing the Cotentin network. It does not provide the grocery firm or distinguish employment from ownership.",
        yves_timing, yves_refs, claim_type="occupation", confidence="medium", role_title="wholesale grocer", occupation="wholesale grocer",
        relationship_type="unknown", country="France", pre_oss_temporal_basis="temporal_relation_uncertain")
    add(YVES, "centurie", "probable", yves_match,
        "The likely match, Yves Gresselin, coordinated the Centurie resistance network's Cotentin sectors.",
        "The Fondation describes the geographic coordination role. The French military archive's inventory lists a resistance dossier under the distinctive name.",
        yves_timing, yves_refs, claim_type="other_pre_oss_affiliation", confidence="medium", role_title="Cotentin sector coordinator",
        organization_key="centurie", organization_name_as_found="Centurie", relationship_type="professional_affiliation",
        country="France", pre_oss_temporal_basis="temporal_relation_uncertain")
    record(19, YVES, "Yves Gresselin", 293, "needs_identity_review", "probable", yves_match,
           "exact French and English queries for OSS, Résistance, Centurie and earlier work; SHD resistance inventory and Fondation account",
           "Occupation and resistance role are qualified. No civilian employer, OSS appointment or intervening chronology is established.",
           "Compare Box 293 with the SHD resistance dossier and Centurie records before promoting the identification or dating the OSS connection.", 3)

    return dict(bundle_version="batch-1091-p181-open-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", candidate, "accepted", MATCH, REVIEWER, 1)
                         for _, _, _, _, candidate, *_ in ARMY)
