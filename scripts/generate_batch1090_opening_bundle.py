"""Reproduce the first eleven source-reviewed cases on printed page 180."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1088_opening_bundle import DATE, MATCH
from scripts.generate_batch1078_gilboy_bundle import C

P = "b1090-p180-opening-"
REVIEWER = "Before OSS page 180 opening reviewer"
OUTPUT = ROOT / "research/evidence-page180-greenberg-greenbie-greendyk-opening_batch-1090_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1090_opening.csv"
GREENBIE = "8615fe7e-46ad-5f72-a609-386f021a988d"
GREENDYK = "fd4ab301-6f58-54d2-b3fc-f062262db856"
GREENBIE_ID = (
    "The unusually distinctive exact name agrees with the contemporary editor credited in 1914, the author and "
    "correspondent profiled in 1936, and the Maine State Library collection. The OSS index has no grade or protected "
    "identifier; the direct personnel-file crosswalk is pending."
)
GREENDYK_ID = (
    "The spring 1940 call book gives the exact distinctive name and middle initial, but no OSS service or earlier "
    "employment is indicated. The postwar namesake and radio discovery do not supply a wartime appointment crosswalk."
)

ARMY = (
    (1, "4b8c9880-90b7-5871-a7ab-6ec0340b1b5b", "George Greenberg", 290, "60821cb4-004a-5100-95bf-b33c2f9378e6",
     "1943-04-20", "710", 174, "manufacture of fabricated plastic products",
     "The match is to George, not Max or Marvin. No exact industrial employer or business is identified."),
    (3, "5061c43a-f68f-5b8e-8aba-b8d1dc877642", "Max Greenberg", 290, "d8c6f67f-4cc7-5262-a46e-dd8ae72d1aac",
     "1942-01-05", "768", 174, "packing, filling, labeling, marking, bottling or related work, not elsewhere classified",
     "The category does not identify a product or employer. Do not infer beverage work or an independent bottling firm."),
    (5, "ea68aa0c-e5b9-56b8-b396-9a5e13852577", "Selig Greenblatt", 290, "df0176db-6896-5118-8bc4-cd733e6fb27d",
     "1943-06-07", "992", 304, "student",
     "The entry identifies no school or employer. Do not attach the unrelated Michael Greenblatt music biography."),
    (10, "04f2d4f6-3160-5a9e-bdfd-2fcc6837e458", "Charles S. Greene", 290, "7c7d1b87-23a3-59f7-a203-c926fc2d63be",
     "1943-09-03", "097", 171, "manager or official, not elsewhere classified",
     "Neither the field nor the level of management is specified. The distinct Charles S. Green row is not merged."),
    (13, "d9c6c390-2506-5b0b-a051-71e7c66f4378", "Francis X. Greene", 290, "e3b30f41-72d9-5716-b132-6dd85b4e899f",
     "1942-11-23", "735", 174, "route worker",
     "The codebook groups route workers without a product or employer. The separate Francis X. Green has no such crosswalk."),
    (27, "8f834513-3a53-57e3-9469-7c10602670c9", "Joseph Greeno", 291, "c57156b1-cfc8-5ee3-80af-0b02bf89a933",
     "1942-10-01", "170", 171, "salesperson",
     "Civilian Conservation Corps and regional military search leads are unassigned; the category gives no product or firm."),
    (31, "a0254c7b-d65b-54e0-bbc5-171a21e7c059", "Robert L. Greenup", 291, "3d6e8b30-c16a-5e8c-bf06-dde2d8f23c11",
     "1942-02-13", "475", 173, "machinist",
     "The OSS Personnel Board's separate alphabetical roster gives a Pfc of this name, but no earlier firm is named. "
     "Keep the Army observation distinct from the wartime interview lead."),
    (36, "17cd0ebd-3dfc-5f58-a40c-220a17fdf5ca", "Thomas Greenwood", 291, "5a784f05-e51d-5695-a10a-7ec4b06a8305",
     "1943-10-06", "097", 171, "manager or official, not elsewhere classified",
     "A residual management category names no organization; don't attach a contemporary British or American namesake."),
    (46, "b54dc8e1-0faa-518a-a899-4027ec4fa7ba", "John A. Gregory", 292, "3a4a9844-33d3-524e-9fee-901c33de3543",
     "1942-11-19", "001", 170, "accountant or auditor",
     "The reported group names neither a specific occupation within the grouping nor an employer or firm."),
)


def build_bundle():
    sources = [dict(item, key=P + slug, access_date=DATE) for item, slug in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 290–292",
                      locator="Printed PDF p. 180", rights_notes="Printed names and grades visually checked; protected fields withheld.")
    sources[3].update(locator="Code No. 30, physical PDF pp. 170–171, 173–174 and 304")
    sources += [dict(source(P + slug, *metadata), access_date=DATE) for slug, *metadata in (
        ("dawn", "https://www.marxists.org/history/usa/pubs/westerncomrade/1403-westerncomrade-v1-n11.pdf#page=4",
         "The Western Comrade, March 1914: The Dawn prospectus", "The Dawn",
         "The Western Comrade; Marxists Internet Archive scan", "1914-03",
         "Vol. 1, no. 11, printed p. 360, physical PDF p. 4, editorial credit at upper right", C),
        ("mercury", "https://cdn.mises.org/american_mercury_march_1936_2.pdf",
         "The American Mercury, March 1936: Contributors", "The American Mercury",
         "The American Mercury; Mises Institute scan", "1936-03",
         "Contributors section, Sydney Greenbie entry; earlier correspondence and editing are described without firm names", C),
        ("maine", "https://digitalmaine.com/maine_writers_correspondence/70/",
         "Sydney Greenbie Correspondence", "Sydney Greenbie and Maine State Library",
         "Maine State Library, DigitalMaine", None,
         "Maine Writers Correspondence collection entry 70; checked public finding description, not the unavailable enclosed biography", A),
        ("radio", "https://leehite.org/callbooks/Spring_1940_Radio_Amateur_Callbook.pdf",
         "Radio Amateur Call Book Magazine, Spring 1940", "Radio Amateur Call Book Magazine",
         "Radio Amateur Call Book Magazine; digital scan", "1940",
         "Printed p. 46, W2KSR entry; address excluded", C),
        ("board-index", "https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=8",
         "Alphabetical roster, OSS Personnel Board interviews", "Office of Strategic Services Personnel Board",
         "Hoover Institution Library & Archives, Stanford University", "1944",
         "HIA-GOODFELLOW-4-A-9-10-7, physical p. 8, Pfc Robert L. Greenup", A),
    )]
    organizations = [dict(key="the-dawn-santa-barbara", canonical_name="The Dawn (Santa Barbara)",
                          historical_name="The Dawn", organization_type="magazine", sector="journalism_and_media",
                          city="Santa Barbara", state_or_region="California", country="United States",
                          normalization_notes="The Santa Barbara magazine devoted to education, sociology and art; "
                                              "not another publication named The Dawn.")]
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, *, context=False):
        return dict(source_key=P + slug, locator_override=locator,
                    support_type="context_only" if context else "supports")

    def index(row, box):
        return ref("index", f"Printed PDF p. 180 row {row}, Box {box}", context=True)

    def record(row, pid, name, box, status, identity, match, note, query, count, *, next_action=None):
        action = next_action or f"Compare the original Box {box} file with a dated employer or earlier assignment."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                            manual_review_required=identity != "high_confidence", archival_review_priority="high", next_action=action))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 180/{row}: "{name}" and earlier work; {query}.',
                             query_variant_type="exact_variant_period_archival_employment_review",
                             started_at=DATE + "T07:52:00-05:00", completed_at=DATE + "T07:57:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, research_notes=note, next_action=action,
                             attempt_number=1, research_agent_version="before-oss-b1090-p180-opening-v1"))

    for row, pid, name, box, _, date, code, page, role, note in ARMY:
        key = P + f"army-{row}"
        common = dict(key=key, person_id=pid, source_quality=A, claim_confidence="medium",
                      publication_status="publish_qualified")
        timing = "The Army entry dates the observation, not the duration of any employer, activity or assignment."
        affiliations.append(dict(common, identity_confidence="high_confidence", role_title=role, occupation=role if code != "992" else None,
                                 relationship_type="student" if code == "992" else "unknown", start_date=date, end_date=date,
                                 date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain",
                                 research_notes=timing))
        refs = [ref("army", f"Army entry {date}, protected fields withheld"),
                ref("code", f"Physical PDF p. {page}, code {code}"), ref("tech", context=True), index(row, box)]
        if row == 31:
            refs.append(ref("board-index", context=True))
        claims.append(dict(common, affiliation_key=key, claim_type="occupation",
                           claim_text=f"The {date} Army entry records the civilian category: {role}.",
                           evidence_paraphrase=f"Army occupation group {code}. {note}", identity_match_assessment=MATCH,
                           match_notes=MATCH, temporal_assessment=timing, sources=refs))
        record(row, pid, name, box, "occupation_only_found", "high_confidence", MATCH, note,
               f"exact and variant names, dated earlier work, Army concordance and code {code}", 5 if row == 31 else 4)

    common = dict(key=P + "greenbie-dawn", person_id=GREENBIE, source_quality=C,
                  claim_confidence="medium", publication_status="publish_qualified")
    timing = "Credit observed in March 1914. It is neither a wage record nor evidence of his last civilian employer."
    affiliations.append(dict(common, organization_key="the-dawn-santa-barbara", organization_name_as_found="The Dawn",
                             role_title="assistant editor", relationship_type="professional_affiliation",
                             city="Santa Barbara", state_or_region="California", country="United States", start_date="1914-03",
                             date_precision="Credited in March 1914; start and end dates unknown",
                             pre_oss_temporal_basis="documented_prewar", identity_confidence="probable", research_notes=timing))
    claims.append(dict(common, affiliation_key=common["key"], claim_type="other_pre_oss_affiliation",
                       claim_text="A March 1914 prospectus for The Dawn, a Santa Barbara magazine, credits Sydney Greenbie as assistant editor.",
                       evidence_paraphrase="The printed masthead in the advertisement credits Greenbie and separately names the editor and publisher.",
                       identity_match_assessment=GREENBIE_ID, match_notes=GREENBIE_ID, temporal_assessment=timing,
                       sources=[ref("dawn"), ref("mercury", context=True), ref("maine", context=True), index(4, 290)]))
    record(4, GREENBIE, "Sydney Greenbie", 290, "needs_temporal_review", "probable", GREENBIE_ID,
           "The 1914 prospectus is an observed editorial affiliation, not proof of pay. The 1936 American Mercury note supports "
           "earlier newspaper occupations, but names no employing papers. The reported wartime New Zealand appointment is a "
           "chronology lead, not established as before OSS. The Maine biography was inaccessible; only its finding aid was opened.",
           "State Library and publisher archives, earlier journalism, wartime Office of War Information and OSS crosswalk", 4,
           next_action="Compare original Box 290 and the Maine State Library biography with the New Zealand posting and earlier employment dates.")

    claims.append(dict(key=P + "greendyk-radio-lead", person_id=GREENDYK, source_quality=C, claim_confidence="low",
                       publication_status="withheld_low_confidence", claim_type="identity",
                       claim_text="A spring 1940 amateur radio call book carries a Nicholas L. Greendyk entry.",
                       evidence_paraphrase="The dated callbook lists the name and call sign, not a radio-company appointment.",
                       identity_match_assessment=GREENDYK_ID, match_notes=GREENDYK_ID,
                       temporal_assessment="A prewar directory entry is not a dated employer or a recruitment record.",
                       sources=[ref("radio"), index(6, 290)]))
    record(6, GREENDYK, "Nicholas L. Greendyk", 290, "requires_archival_review", "probable", GREENDYK_ID,
           "The callbook is an amateur listing. No employer is inferred from a technical interest or a later directory.",
           "amateur radio directory, dated wartime communications and earlier employment", 2,
           next_action="Compare original Box 290 with the radio callbook and archival period communications records for a dated employer or assignment.")

    return dict(bundle_version="batch-1090-page180-opening-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row in ARMY:
            writer.writerow(("candidate_match", row[4], "accepted", MATCH, REVIEWER, "army-page180-opening-v1"))
