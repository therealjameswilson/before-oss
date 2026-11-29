"""Review three page 198 filings with Norwegian, French and U.S. evidence."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1106_page196_opening import C, D
from scripts.generate_batch1107_page197_opening import DATE

P = "b1108-p198-open-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page198-opening_batch-1108_2026-11-29.json"
HAUGE = "4ed0ceb7-943e-597d-8262-08a002733359"
HAUKELID = "9e275b6d-0a21-518e-9dd0-209b2abdd4bc"
HAVILAND = "33da631f-4206-5e10-abba-29fd1a4d36cc"


def build():
    index, *_ = official()
    sources = [dict(index, key=P + "index", access_date=DATE, locator="Printed p. 198, Boxes 319–320",
                    archival_identifier="RG 226, Entry A1-224, Boxes 319–320")]

    def src(k, url, title, author, publisher, date, locator, quality, **extra):
        sources.append(dict(source(P + k, url, title, author, publisher, date, locator, quality), access_date=DATE, **extra))

    src("parliament", "https://stortinget.no/no/Representanter-og-komiteer/Representantene/Representant/?perid=JEHA",
        "Biografi: Hauge, Jens Christian", "Stortinget", "Parliament of Norway", None,
        "Utdanning og yrke; exam tutoring at the University of Oslo and later wartime roles", A)
    src("hauge-bio", "https://snl.no/Jens_Christian_Hauge", "Jens Christian Hauge", "Even Lange",
        "Norsk biografisk leksikon / Store norske leksikon", None,
        "Biographical discussion of legal education and wartime resistance leadership", C)
    src("ntb", "https://www.dagbladet.no/nyheter/jens-chr-hauge-jobbet-for-usas-etterretning/66511054",
        "Jens Chr. Hauge jobbet for USAs etterretning", "NTB", "Dagbladet", "2008-08-18",
        "Reports the indexed folder; does not document an appointment, assignment, or salary", C)
    src("archive", "https://www.nasjonalarkivet.no/content/uploads/2025/12/Arkivmagasinet-1_09-Fjell-og-vidde.pdf",
        "Arkivmateriale etter Jens Christian Hauge", None, "Arkivmagasinet, National Archives of Norway",
        "2009", "Notiser; identifies the historical person's deposited papers; access conditions may apply", A,
        archival_identifier="Riksarkivet PA 1299")
    src("haukelid-bio", "https://snl.no/Knut_Haukelid", "Knut Haukelid", "Ivar Kraglund",
        "Norsk biografisk leksikon / Store norske leksikon", None,
        "Utdanning og tidleg karriere, 1938 business appointment before Norwegian military service", C)
    src("kongsberg", "https://kongsberg-historielag.no/lokalhistorie/personer/knut_haukelid/", "Knut Haukelid",
        "Kongsberg Historielag", "Kongsberg Historielag", None,
        "Account of the historical-society talk; company appointment and work travel in April 1940", B)
    src("nia", "https://www.nia.no/en/the-saboteurs/", "The Heroes of Telemark", "Norwegian Industrial Workers Museum",
        "Norwegian Industrial Workers Museum", None, "Knut Haukelid entry and roster; corroborates wartime officer grade", B)
    src("court", "https://law.justia.com/cases/federal/district-courts/FSupp/269/928/1800843/",
        "Haviland & Co. v. Johann Haviland China Corporation", "U.S. District Court, S.D. New York",
        "Federal Supplement, via Justia", "1967", "269 F. Supp. 928, findings 48–49; 1941–47 business participation, not a payroll record", A)
    src("france", "https://pop.culture.gouv.fr/notice/merimee/IA87000184", "Usine de porcelaine Théodore Haviland, Limoges",
        "Inventaire général du patrimoine culturel", "French Ministry of Culture, POP", None,
        "Historique; 1941 corporate change and Harold's much later management", A, archival_identifier="IA87000184")
    src("ambulance", "https://www.academia.edu/169480000/Database_for_Volunteer_Ambulance_Units_in_the_Battle_of_France_1940",
        "Database for Volunteer Ambulance Units in the Battle of France 1940", None, "Author research database", "2026",
        "Entry 232, a Limoges biographical candidate under Havilland/Haviland with wartime service", D)
    src("iowa", "https://www.lib.uiowa.edu/scua/msc/tomsc300/msc299/msc299.htm",
        "Papers of the Haviland Collectors Internationale Foundation", "University of Iowa Libraries",
        "University of Iowa, Special Collections", None, "MSC 299, lists interview with Harold Haviland; item not reviewed", B)

    organizations = [
        dict(key=P + "oslo", canonical_name="University of Oslo", historical_name="Universitetet i Oslo",
             aliases=["Universitetet i Oslo"], organization_type="university", sector="academia_and_research",
             city="Oslo", country="Norway", normalization_notes="The source names the university in connection with examination tutoring, not a professorship."),
        dict(key=P + "five", canonical_name="Haukelid og Five A/S", historical_name="Haukelid og Five A/S",
             aliases=["Haukelid og Five AS"], organization_type="engineering and import firm", sector="business_and_industry",
             country="Norway", normalization_notes="The historical corporate name is retained; no successor firm is inferred."),
    ]
    people, attempts, claims, affiliations = [], [], [], []

    def ref(k, loc=None, support="context_only"):
        return dict(source_key=P + k, locator_override=loc, support_type=support)

    def idx(row):
        return ref("index", f"Printed p. 198/{row}, Box {319 if row <= 20 else 320}")

    def record(row, pid, name, identity, status, message, note, task, query, refs, **extra):
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=message,
                           research_status=status, manual_review_required=True, archival_review_priority="high",
                           next_action=task, **extra))
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, attempt_number=1,
                             source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 198/{row}: "{name}"; {query}.',
                             query_variant_type="page198_allied_and_institutional_chronology",
                             started_at=DATE + "T16:45:00-05:00", completed_at=DATE + "T16:50:00-05:00",
                             outcome="source_reviewed", sources_reviewed=len(refs), research_notes=note,
                             next_action=task, research_agent_version=VERSION))

    def published(pid, key, org, role, relation, dates, precision, text, evidence, notes, refs, quality, **extra):
        affiliations.append(dict(key=P + key, person_id=pid, organization_key=P + org if org else None,
                                 role_title=role, occupation=role, relationship_type=relation,
                                 start_date=dates[0], end_date=dates[1], date_precision=precision, country="Norway",
                                 pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                                 claim_confidence="high", source_quality=quality, publication_status="published",
                                 research_notes=notes, **extra))
        claims.append(dict(key=P + key + "-claim", person_id=pid, affiliation_key=P + key,
                           claim_type="occupation" if org is None else "other_pre_oss_affiliation",
                           claim_text=text, evidence_paraphrase=notes, identity_match_assessment=evidence,
                           temporal_assessment=precision, match_notes=evidence, claim_confidence="high",
                           source_quality=quality, publication_status="published", sources=refs))

    h_ident = ("The indexed abbreviated surname, given name and initial and the Norwegian indication match Jens Christian Hauge. "
               "Norwegian parliamentary records and archival history identify his wartime roles, and press coverage specifically "
               "connects that person to the NARA filing without proving OSS employment.")
    h_note = ("The Norwegian Parliament lists law examination tutoring at the University of Oslo in 1939–40 and "
              "a price-control officer post in 1940–41. The exact onset and nature of any link to OSS are unproved.")
    h_refs = [idx(17), ref("parliament", support="supports"), ref("hauge-bio"), ref("ntb"), ref("archive")]
    record(17, HAUGE, "Jens C. Hauge", "high_confidence", "needs_temporal_review", h_ident, h_note,
           "Compare Box 319 with available pages of Riksarkivet PA 1299 for date and type of contact, and university appointment records for the terms of the tutoring role.",
           "Jens C. and Jens Christian variants; parliamentary career list, Norwegian personal-papers context and published discussion of the NARA index",
           h_refs, name_variants=["Jens Christian Hauge"], allied_or_foreign_personnel=True)
    published(HAUGE, "tutor", "oslo", "Law examination tutor", "professional_affiliation", ("1939", "1940"),
              "Years recorded by the Norwegian Parliament; payment and appointment form unknown",
              "Hauge tutored law students for examinations at the University of Oslo in 1939–40.", h_ident,
              "The parliamentary chronology names this educational role, but does not establish a faculty post or payroll employer.",
              h_refs, A, city="Oslo", organization_name_as_found="Universitetet i Oslo")
    published(HAUGE, "price-control", None, "Price-control officer", "government_assignment", ("1940", "1941"),
              "Years of the recorded government role; not an OSS entry date",
              "The parliamentary biography lists Hauge as a price-control officer in 1940–41.", h_ident,
              "The official chronology lists prispolitifullmektig. The specific office location and the terms of the appointment are not named here.",
              h_refs, A)

    k_ident = ("The distinctive index name Knut Haukelid and second-lieutenant grade agree with the Norwegian museum roster. "
               "The printed note Netherla is incomplete and unexplained; it is not evidence of Dutch nationality or a transfer.")
    k_note = ("The scholarly Norwegian biography dates Haukelid's managing and import role at Haukelid og Five A/S to 1938. "
              "The local history corroborates the firm and reports that he was on company business in April 1940. "
              "His documented Norwegian wartime service is distinct from any OSS assignment.")
    k_refs = [idx(21), ref("haukelid-bio", support="supports"), ref("kongsberg", support="supports"), ref("nia")]
    record(21, HAUKELID, "Knut Haukelid", "high_confidence", "documented_prewar_employer_found", k_ident, k_note,
           "Compare Box 320 with Norwegian service files for the meaning of the truncated note and the nature and dates of any American affiliation.",
           "exact name, Knut Anders variant, Norway officer roster, occupational history and company appointment",
           k_refs, name_variants=["Knut Anders Haukelid"], personnel_category="foreign_or_allied_military_personnel",
           allied_or_foreign_personnel=True, commissioned_officer=True)
    published(HAUKELID, "company", "five", "Manager and importer", "employment", ("1938", None),
              "Appointment year; company activity documented in April 1940; departure date unverified",
              "Knut Haukelid became a manager and importer at Haukelid og Five A/S in 1938.", k_ident, k_note, k_refs, B,
              organization_name_as_found="Haukelid og Five A/S", employer_name_status="named")

    f_ident = ("A Limoges porcelain-industry candidate matches the indexed name, but the sources do not establish this filing's "
               "identity, civilian employer, and relevant dates together. Other contemporary Harold Haviland names are distinct leads.")
    f_note = ("The 1967 U.S. court findings describe business participation from 1941 to 1947, not a specific employment contract. "
              "The French heritage chronology places his documented management of the Limoges factory after the war. "
              "A separate compiled wartime biography links a like-named Limoges man to volunteer work and OSS; "
              "the original personnel link and a precise pre-OSS interval are not established.")
    refs = [idx(32), ref("court"), ref("france"), ref("ambulance"), ref("iowa")]
    record(32, HAVILAND, "Harold Haviland", "probable", "needs_identity_review", f_ident, f_note,
           "Compare Box 320 with independently dated Limoges business or wartime records and the MSC 299 interview; do not equate participation with a salaried post.",
           "Haviland and Havilland variants, Limoges institutional biography, Army namesakes and wartime vocational sources", refs)
    claims.append(dict(key=P + "haviland-hold", person_id=HAVILAND, claim_type="identity", claim_text=f_ident,
                       evidence_paraphrase=f_note, temporal_assessment="No earlier employer or start date established.",
                       identity_match_assessment=f_ident, match_notes=f_ident, source_quality=C, claim_confidence="low",
                       publication_status="withheld_low_confidence", sources=refs))

    return dict(bundle_version=VERSION, reviewer="Before OSS page 198 Allied and institutional records reviewer", sources=sources,
                organizations=organizations, affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    result = build()
    EvidenceBundle.model_validate(result)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
