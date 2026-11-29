"""Focused page 187 checkpoint: the Hadary chronology and seven distinct filings."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE, MATCH
from scripts.generate_batch1097_page187_opening import C

P = "b1097-p187-focus-"
REVIEWER = "Before OSS page 187 focused reviewer"
OUTPUT = ROOT / "research/evidence-page187-focused_batch-1097_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1097_focused.csv"
D = "D_correlative_or_secondary"
PEOPLE = {
    2: ("2d2d9a40-df0e-5f5b-bac6-aee8222fb4f6", "Richard Mayer Haber", 302),
    10: ("8dde95c9-5df4-5198-9865-55fa1c8e9691", "Gideon Hadary", 302),
    16: ("31e4a264-5978-5506-9b6c-6f75d073f708", "Julius Hader", 302),
    32: ("988c0d3a-8c5b-540e-97e2-f95b31c79dd1", "Harold R. Hagan", 303),
    37: ("9cd4d7d7-6da6-5b49-999b-82b5db345998", "Karl Victor Hagen", 303),
    41: ("62932b14-8faa-54e7-a637-b250ac075cad", "Nicu T. Hagigogu", 304),
    44: ("da0265e5-8698-5281-b909-8340c87117e5", "Hagop T. Hagopian", 304),
}
HADARY = ("The exact distinctive name and nonshared protected field agree in two Army entries dated November 1944. "
          "The Senate staff chronology independently names the same person, profession, month of Army entry and OSS attachment in Cairo. "
          "The Army entries match on identity and date but encode grade differently; no grade or sequence is inferred from them.")
HAGIGOGU = ("The exact name and nonshared protected field agree across the personnel index, November 1942 Army entry and "
            "the 1 July 1944 OSS order. This identifies him without assigning a second identifier from the index note or setting an OSS entry date.")
HADER = ("The Army bulk candidate agrees on the protected field but transcribes the name as Mader, Juliuso rather than Hader, Julius. "
         "No independent document connects those spellings or justifies attributing a civilian code.")
HAGOPIAN = ("The protected comparison field maps to more than one index identity, and the Army comparator names Jack Torosky. "
             "A separate same-name lead does not establish the necessary bridge. No occupation or alias is adopted.")
CANDIDATES = (
    ("9ab8a138-7271-5b25-817b-3030567cfeee", "accepted", HADARY),
    ("3f12b473-91a1-5b6e-b831-4b777a7c54e9", "accepted", HADARY),
    ("575ec99c-1f5d-5e6a-a13e-5869c888572b", "conflicting", HADER),
    ("c31f072c-e175-5321-9fc7-b7a2fa8af398", "accepted", MATCH),
    ("ecc555c8-5e8c-548d-a2ac-3ec783111d0f", "accepted", HAGIGOGU),
    ("fd33cb3a-919e-5535-abe6-8bf7a9b4400f", "conflicting", HAGOPIAN),
)


def build_bundle():
    sources = [dict(item, key=P + k, access_date=DATE) for item, k in zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 302–304", locator="Printed PDF p. 187")
    sources[3].update(locator="Three-digit civilian occupation groups, physical PDF p. 171, categories 0-48 and 0-97")
    sources.extend(dict(item, access_date=DATE) for item in (
        source(P + "senate", "https://www.govinfo.gov/content/pkg/GPO-CRECB-1948-pt2/pdf/GPO-CRECB-1948-pt2-16.pdf#page=70",
               "Congressional Record, Senate, March 12, 1948", "United States Senate", "U.S. Government Printing Office",
               "1948-03-12", "Printed p. 2677, physical PDF p. 70, middle column, Gideon Hadary staff experience", A),
        source(P + "marketing", "https://journals.sagepub.com/doi/10.1177/002224294501000204",
               "The Use of Taste Response Tests in Market Research", "Gideon Hadary; Journal of Marketing editors for the note",
               "American Marketing Association; SAGE", "1945-10", "Vol. 10, no. 2, pp. 152–155; openly visible editor’s note", C),
        dict(source(P + "order", "https://www.cia.gov/readingroom/docs/BISHOP%2C%20ROBERT_0060.pdf#page=1",
                    "Assignment of Qualified Personnel to OSS-ME Parachute Unit", "Office of Strategic Services, U.S. Army Forces in the Middle East",
                    "CIA Reading Room", "1944-07-01", "Physical PDF p. 1, Nicu T. Hagigogu entry; OCR compared privately against the index and Army entry", A),
             archival_identifier="CIA Reading Room, BISHOP, ROBERT_0060"),
        dict(source(P + "oak", "https://files.eric.ed.gov/fulltext/ED015321.pdf", "Oak Glen, a Training Camp for Unemployed Youth",
                    "Jane R. Chapman", "U.S. Department of Labor; ERIC digital copy", "1966-05",
                    "Printed p. 31, bibliography: Richard Mayer Haber thesis, Harvard College, March 1941", B),
             archival_identifier="ERIC ED015321"),
        source(P + "hagen-oss", "https://www.steel-toys.com/Div/USMVC_support%20for%20Berlin_Airlift%20Association_memorial.pdf",
               "Memorial account of Karl-Victor Hagen", "USMVC (Germany)", "Steel Toys research copy", None,
               "Karl-Victor Hagen biographical entry; OSS service and prewar financial background, does not state a banking employer", D),
        source(P + "hagen-brokerage", "https://josefjakobs.info/2019/09/black-market-passport-louis-georg-hagen.html",
               "Louis Georg Hagen — Client of Ziebell’s Black Market Passport Business", "Giselle K. Jakobs", "Josef Jakobs historical research site",
               "2019-09", "Karl Victor Hagen subsection; describes work as a brokerage clerk but does not name a firm or give a work interval", D),
    ))
    organizations = [
        dict(key=P + "army", organization_id="28a26f92-78af-5a1a-9c09-a843eb5975b4",
             canonical_name="United States Army", historical_name="U.S. Army", aliases=["US Army"],
             organization_type="military service", sector="military", country="United States"),
        dict(key=P + "usda", organization_id="fe92f024-a09d-5899-b6ad-5f3edc910924",
             canonical_name="United States Department of Agriculture", historical_name="U.S. Department of Agriculture",
             aliases=["USDA"], organization_type="federal department", sector="federal_government",
             city="Washington", state_or_region="District of Columbia", country="United States"),
        dict(key=P + "council", canonical_name="National Affairs Council", historical_name="National Affairs Council",
             organization_type="organization described in Senate staff record", sector="unknown",
             city="Chicago", state_or_region="Illinois", country="United States",
             normalization_notes="Indexed here under the exact 1948 Senate wording. No merger with similarly named councils or payroll status is inferred."),
    ]
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, *, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def record(row, status, identity, match, query, note, refs, *, action, rejected=None, **extra):
        pid, name, box = PEOPLE[row]
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                            archival_review_priority="high", next_action=action,
                            manual_review_required=status in {"needs_identity_review", "conflicting_sources"} or identity == "probable", **extra))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 187/{row}, Box {box}: "{name}"; {query}.',
                             query_variant_type="institutional_period_archive_earlier_work_review", attempt_number=1,
                             started_at=DATE + "T11:00:00-05:00", completed_at=DATE + "T11:05:00-05:00",
                             outcome="source_reviewed", sources_reviewed=refs, research_notes=note, next_action=action,
                             candidate_sources_rejected=int(bool(rejected)), rejection_reasons=rejected,
                             research_agent_version="before-oss-b1097-p187-focus-v1"))

    def claim(row, slug, match, statement, evidence, timing, refs, *, quality=A, conf="high", policy="published", kind="identity", aff=None):
        pid, _, box = PEOPLE[row]
        claims.append(dict(key=P + slug, affiliation_key=aff, person_id=pid, claim_type=kind, claim_text=statement,
                           evidence_paraphrase=evidence, identity_match_assessment=match, temporal_assessment=timing,
                           match_notes=match, source_quality=quality, claim_confidence=conf, publication_status=policy,
                           sources=[*refs, ref("index", f"Printed PDF p. 187, row {row}, Box {box}", context=True)]))

    def affiliation(row, slug, match, role, rel, statement, evidence, timing, refs, *, basis, org=None, found=None,
                    start=None, end=None, precision=None, immediate=False, last=False, identity="high_confidence",
                    quality=A, conf="high", policy="published", city=None, country=None):
        key = P + slug
        affiliations.append(dict(key=key, person_id=PEOPLE[row][0], organization_key=P + org if org else None,
                                 organization_name_as_found=found, employer_name_status="named" if rel == "employment" else None,
                                 role_title=role, occupation=role, relationship_type=rel, start_date=start, end_date=end,
                                 date_precision=precision, city=city, country=country, immediate_pre_oss=immediate,
                                 last_civilian_pre_service=last, pre_oss_temporal_basis=basis, identity_confidence=identity,
                                 source_quality=quality, claim_confidence=conf, publication_status=policy, research_notes=timing))
        kind = "immediate_pre_oss_affiliation" if immediate else "last_civilian_pre_service" if last else "occupation" if rel == "unknown" else "other_pre_oss_affiliation"
        claim(row, slug, match, statement, evidence, timing, refs, quality=quality, conf=conf, policy=policy, kind=kind, aff=key)

    affiliation(10, "hadary-usda", HADARY, "agricultural economist", "employment",
                "Gideon Hadary was an agricultural economist with the U.S. Department of Agriculture before entering the Army in November 1944.",
                "The Senate career summary names the Department of Agriculture. The openly accessible 1945 journal editor’s note identifies the Office of Distribution, War Food Administration, as his former office.",
                "The USDA job ends and Army service starts in the same month. The journal corroborates the job without establishing that the narrower office designation covered his entire 1943–1944 interval.",
                [ref("senate"), ref("marketing")], basis="strongly_date_bounded", org="usda", found="Department of Agriculture",
                start="1943-06", end="1944-11", precision="Month; duties in Chicago and Washington, D.C.", last=True, country="United States")
    affiliation(10, "hadary-council", HADARY, "research consultant", "professional_affiliation",
                "Gideon Hadary worked as a research consultant with the National Affairs Council in Chicago in 1940–1943.",
                "The Senate lists the title, institution, location and months. It does not specify payroll or contract terms.",
                "Dated earlier consultancy, before the documented USDA role and Army attachment; not the last civilian employer.",
                [ref("senate")], basis="documented_prewar", org="council", found="National Affairs Council",
                start="1940-05", end="1943-06", precision="Month", city="Chicago", country="United States")
    affiliation(10, "hadary-army", HADARY, "Army service; attached to OSS in Cairo from November 1944", "military_assignment",
                "The U.S. Army was Gideon Hadary’s institutional pathway into the OSS.",
                "The Senate chronology dates the beginning of Army service with OSS attachment to November 1944. The comparator confirms Army entry in that month, not its grade or the exact attachment day.",
                "The Army and OSS start months coincide in the Senate chronology. The Army entry date is not adopted as an exact OSS transfer date.",
                [ref("senate"), ref("army", "18 November 1944 Army entries; protected field withheld", context=True)],
                basis="explicit_immediate", org="army", found="United States Army", start="1944-11", precision="Month of service and OSS attachment",
                immediate=True)
    record(10, "verified_employer_found", "confirmed", HADARY, "full name and OSS; Senate staff biography, period agricultural journals, university and Army records",
           "Saves the last civilian employer, distinct Army pathway and earlier consultancy separately. Both grade encodings remain in the private comparators.", 6,
           action="Review Box 302 for formal Army assignment orders, USDA appointment details and possible overlap with a University of Wisconsin fellowship.")

    code_records = (
        (32, "hagan-draftsman", MATCH, "1942-11-14", "0-48", "draftsman", "high_confidence"),
        (41, "hagigogu-management", HAGIGOGU, "1942-11-27", "0-97", "manager or official, not elsewhere classified", "confirmed"),
    )
    for row, slug, match, date, code, role, identity in code_records:
        affiliation(row, slug, match, role, "unknown", f"The Army entry dated {date} records the civilian category {role}.",
                    f"The official classification lists category {code}. No employer or workplace is named.",
                    "The date applies to the Army entry and its civilian classification, not a dated work interval or proof of the last employer.",
                    [ref("army", f"Army entry {date}; protected field withheld"), ref("code", f"Physical PDF p. 171, group {code}"), ref("tech", context=True)],
                    basis="temporal_relation_uncertain", start=date, end=date, precision="Army-entry observation only", identity=identity,
                    conf="medium", policy="publish_qualified")
    record(32, "occupation_only_found", "high_confidence", MATCH, "initial and dropped-initial variants; WWII, Army entry, draftsman and earlier employer",
           "No matched period source identifies the drafting employer or specialty.", 4,
           action="Consult Box 303 and period employment directories once the city or draftsman specialty is corroborated.")
    record(41, "occupation_only_found", "confirmed", HAGIGOGU, "OSS order and Army entry; Nicu T., Nicu and Nicholas search variants and period Romanian material",
           "Official sources confirm Army and OSS identity, and the entry classifies civilian work broadly. Similar Romanian names do not establish a civil employer.", 5,
           action="Check Box 304 for civilian employment and Army-to-OSS orders; the 1944 roster does not identify a first transfer.", commissioned_officer=False,
           personnel_category="enlisted_army_personnel")
    claim(41, "hagigogu-oss-identity", HAGIGOGU, "A July 1944 OSS order independently confirms the Hagigogu filing.",
          "The order lists the same person in Cairo at sergeant grade. It documents service already underway, not a civilian employer or the date he joined OSS.",
          "The date securely anchors wartime identity; the November 1942 Army entry is earlier, but the exact OSS start and previous Army assignment are not established.",
          [ref("order"), ref("army", "November 1942 Army entry; protected field withheld", context=True)], conf="confirmed")

    hb = ("The 1960s training report cites a March 1941 Harvard College thesis by the exact full name Richard Mayer Haber. "
          "The bare OSS filing has no date or identifier tying it to the thesis author; the later bar records do not supply this bridge.")
    claim(2, "haber-thesis-lead", hb, "A 1941 Harvard thesis is a possible identity lead, not a published affiliation.", hb,
          "The bibliography dates the thesis, not the OSS entrant’s attendance or prior employment.", [ref("oak")],
          quality=B, conf="low", policy="withheld_low_confidence")
    record(2, "needs_identity_review", "probable", hb, "exact full name, OSS and WWII; period Harvard work and later law registration",
           "Thesis evidence is not employment, and the later Ohio listing does not verify an earlier employer.", 3,
           action="Review Box 302 for a verified education or early-career detail that can be compared against Harvard archival records.",
           rejected="Later Ohio bar listing has no wartime linkage or earlier employment detail.")

    hk = ("A memorial account explicitly identifies the distinctive full name as an OSS veteran, and separate historical research "
          "describes the same person as a brokerage clerk before his wartime service. Neither account connects him to a named firm.")
    affiliation(37, "hagen-brokerage-role", hk, "brokerage clerk", "unknown",
                "Historical research describes Karl Victor Hagen as a brokerage clerk before wartime service.",
                "The historical account identifies this occupation but does not reproduce a payroll record or name the firm. The separate memorial says his family had a banking business; it does not say that business employed him.",
                "Earlier civilian work is reported, but its exact dates, his last employer, and the disputed migration chronology are not established.",
                [ref("hagen-brokerage"), ref("hagen-oss", context=True)], basis="documented_prewar", identity="high_confidence", quality=D,
                conf="medium", policy="publish_qualified")
    record(37, "occupation_only_found", "high_confidence", hk, "Karl Victor and Karl-Victor Hagen; OSS veteran, prewar brokerage, banking and period sources",
           "No bank or brokerage house is assigned. The sources differ on migration year; no date from that disagreement is adopted.", 3,
           action="Review Box 303 and an original prewar draft or directory record for a named brokerage firm and employment dates.")

    for row, slug, match, compare, note, query, action in (
        (16, "hader-mader", HADER, "3 June 1943 Army comparison; no occupation accepted",
         "The variant is not assumed; the much later German author is not a corroborating Army or OSS record.",
         "exact Julius Hader, Hader/Mader variants, WWII and earlier occupation; dated Army and OSS comparison",
         "Inspect Box 302 and original Army application or typescript to resolve the displaced surname without adopting the comparator’s code."),
        (44, "hagopian-torosky", HAGOPIAN, "10 March 1943 Army comparison and shared protected field",
         "No Army code or candidate job is attributed.",
         "Hagop T. and Hagopian spelling variants; WWII and earlier work, Army identity and protected-field collision",
         "Compare the original Box 304 papers with the other index filing and independently documented biographical facts."),
    ):
        claim(row, slug, match, note, match, "Identity must be resolved before civilian work or transfer chronology can be assigned.",
              [ref("army", compare)], conf="conflicting", policy="conflicting")
        record(row, "conflicting_sources", "conflicting", match, query, note, 2, action=action, rejected=match)

    return dict(bundle_version="batch-1097-p187-focus-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", candidate, decision, rationale, REVIEWER, 1) for candidate, decision, rationale in CANDIDATES)
