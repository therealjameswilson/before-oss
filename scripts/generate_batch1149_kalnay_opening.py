"""Document Francis Kalnay's radio, map-publishing and editorial work."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1149-kalnay-"
PID = "4a6610b8-7010-5a2b-9d48-9e895bebcde3"
OUT = ROOT / "research/evidence-francis-kalnay_batch-1149_2026-11-30.json"
MATCH = ("The original OSS index gives Francis Kalnay, with no middle initial or protected field, and the June 18, 1943 official OSS memo names "
         "Francis Kalnay as its sender and refers to records received from the Survey of Foreign Experts. Fennelly's archival research identifies the "
         "same work and named survey along with his earlier civilian activities. The dated trade-book bibliography independently identifies his 1941 editorial work.")
ACTION = ("Review Box 388 for the original appointment and last employer declaration. Compare FLIS/Common Council employment files and 1940–42 payroll "
          "at the University of Minnesota and Columbia grant records. Establish whether he joined the COI, OSS or another office first; check radio "
          "staff directories and map-company records for service dates.")


def build():
    sources = [
        dict(official()[0], key=P+"index", archival_identifier="RG 226, Entry A1-224, Box 388",
             locator="Printed p. 239, row 34: Kalnay, Francis"),
        dict(source(P+"oss", "https://www.elia.org.gr/userfiles/pdf_archieve/1942%205-742%20Dimitratos%2C%20Kotzias%2C%20Merchant%20Seamen%2C%20Spartacus%2C%20Maritime%20Union%2C%20Constantinides%2C%20%5B26%20pgs%5D%20226-211-WN14150%20%28Admin%29.pdf",
                    "OSS interoffice memorandum: Aristides Dimitratos", "Francis Kalnay, Office of Strategic Services",
                    "National Archives RG 226, scan hosted by the Hellenic Literary and Historical Archive", "1943-06-18",
                    "Memo no. 56; sender Francis Kalnay and reference to the Survey of Foreign Experts", A),
             archival_identifier="RG 226, Entry 211, WN 14150"),
        source(P+"fennelly", "https://www.sfbajgs.org/ZichronNote/ZichronNote-2024-No.4.pdf",
               "How a Jewish Hungarian sailor became a high-ranking spy for the Allies in WWII", "Katherine Fennelly",
               "ZichronNote, San Francisco Bay Area Jewish Genealogical Society", "2025-04",
               "Volume XLIV, no. 4, printed pp. 4–5; early New York career, part-time FLIS work and quoted description of duties", C),
        source(P+"umn", "https://umra.umn.edu/news/2024-pdgr-abstracts", "2024 PDGR Abstracts",
               "Katherine Fennelly, abstract 4", "University of Minnesota Retirees Association", "2024",
               "Abstract 4, explicitly links Kalnay's FLIS and Common Council work to his later government service; same researcher as ZichronNote", B),
        source(P+"author", "https://booksbywomen.org/family-declassified-uncovering-my-grandfathers-journey-from-spy-to-childrens-book-author/",
               "Family Declassified: Uncovering My Grandfather’s Journey from Spy to Children’s Book Author", "Katherine Fennelly",
               "Women Writers, Women's Books", None, "Author's account of archival work, New York-area radio, and FLIS before OSS; not independent of the article", C),
        dict(source(P+"columbia", "https://findingaids.library.columbia.edu/pdf/cul-16647888.pdf",
                    "Carnegie Corporation of New York: Series III, Grant Records", "Rare Book & Manuscript Library",
                    "Columbia University Libraries", None, "Box III.A 120, folder 2; identifies the Common Council as formerly FLIS; not a person-level payroll reference", B),
             archival_identifier="16647888, Series III, Box III.A 120, folder 2"),
        source(P+"ukr", "https://archive.ukrweekly.com/wp-content/uploads/The_Ukrainian_Weekly_1940-41.pdf",
               "The Ukrainian Weekly, October 11, 1940", None, "The Ukrainian Weekly", "1940-10-11",
               "Printed p. 3; contemporary identification of the Common Council as formerly FLIS", C),
        source(P+"editor", "https://www.bjpa.org/content/upload/bjpa/the_/THE%20JEWISH%20REFUGEE%2C%20ARIEH%20TARTAKOWER%20AND%20KURT%20R%20GROSSMAN%201944.pdf",
               "The Jewish Refugee", "Arieh Tartakower and Kurt R. Grossmann", "Institute of Jewish Affairs; digitized by BJPA", "1944",
               "Printed p. 656, bibliography entry 849; editor and publisher of The New American, 1941", C),
        source(P+"iowan", "https://dailyiowan.lib.uiowa.edu/DI/1941/di1941-09-27.pdf",
               "Daily Iowan, September 27, 1941", None, "The Daily Iowan, University of Iowa Libraries", "1941-09-27",
               "Contemporary list of university library loans names The New American and Kalnay", C),
        source(P+"nara-history", "https://www.archives.gov/research/military/ww2/oss", "OSS Records: About the Records",
               "National Archives", "National Archives", None, "Explains transition from COI to OSS on June 13, 1942", A),
    ]
    organizations = [
        dict(key=P+"flis", canonical_name="Foreign Language Information Service / Common Council for American Unity",
             historical_name="Foreign Language Information Service", organization_type="immigrant service organization",
             sector="labor_nonprofit_and_religion", country="United States", city="New York",
             aliases=["Foreign Language Information Service","Common Council for American Unity","FLIS","CCAU"],
             normalization_notes="Columbia grant files and contemporary October 1940 press document continuity and both historical names. This does not identify his employer through a modern successor or establish the precise name-change date."),
        dict(key=P+"radio", canonical_name="WWRL", historical_name="WWRL", organization_type="radio station",
             sector="journalism_and_media", city="Woodside, Queens", state_or_region="New York", country="United States",
             normalization_notes="Historical station and initials; do not infer the licensee, corporate employer or modern ownership."),
        dict(key=P+"map", canonical_name="Hagstrom map company", historical_name="Hagstrom map company",
             organization_type="map publisher", sector="business_and_industry", country="United States",
             normalization_notes="Uses the source wording; legal name and period-specific corporate lineage have not been verified."),
    ]
    aff, claims = [], []
    specs = [
        ("flis", "Foreign Language Information Service", "employment", "Part-time editorial adviser", "high",
         "probable_immediate", None, "Interwar years; last payroll and exact intake dates not established",
         "Before OSS, Kalnay worked part-time as an editorial adviser for the Foreign Language Information Service, whose work continued under the Common Council for American Unity name.",
         "Fennelly's archival research identifies the role and specific duties, and her later research statement puts both institutional names in the pre-intelligence sequence. Columbia and the 1940 newspaper corroborate institutional continuity, not dates for an individual employee. A retrospective 1941 reference uses OSS before its formal creation, so neither final employer nor date of direct transfer is settled.",
         ("fennelly","umn"),("columbia","ukr","author","nara-history")),
        ("radio", "WWRL", "employment", "Director of Hungarian-language programming", "medium",
         "documented_prewar", None, "Interwar years; exact start and end unknown",
         "Fennelly's archival account identifies WWRL in Queens as the station where Kalnay directed Hungarian-language programming before OSS.",
         "The archival case study names both station and job and places it in the early New York career. Her other account places the radio work in the 1920s and 1930s without assigning station dates. Those are two accounts by the same researcher, not independent confirmations.",
         ("fennelly",),("author",)),
        ("map", "Hagstrom map company", "employment", "Role not specified", "medium",
         "documented_prewar", None, "Early New York years; exact dates and role unknown",
         "Fennelly reports that Kalnay worked for the Hagstrom map company in his early New York years.",
         "The single account names the employer without a position or precise dates; do not infer mapmaking or later work there.",
         ("fennelly",),()),
        ("gallery", None, "employment", "Salesperson in an unnamed Hungarian art gallery", "medium",
         "documented_prewar", None, "Early New York years; exact dates unknown",
         "Fennelly reports that Kalnay sold art for an unnamed Hungarian gallery early in his New York career.",
         "The gallery is not named and the role is supported by a single early-career account. No address, ownership or self-employment is inferred.",
         ("fennelly",),()),
        ("handbook", None, "professional_affiliation", "Editor of The New American", "high",
         "documented_prewar", "1941", "Year of publication; not an employment interval",
         "A 1941 handbook, The New American, names Francis Kalnay as editor; contemporary records corroborate the title and year.",
         "The printed bibliography attributes the editorial role and names Greenberg as publisher; a separate 1941 library announcement corroborates authorship. This is editorial credit, not evidence that the publisher employed him.",
         ("editor","iowan"),("fennelly",)),
        ("maritime-study", "Royal Hungarian Maritime Academy", "student", "Maritime student", "medium",
         "documented_prewar", None, "World War I period; dates not independently established",
         "Fennelly's account reports that Kalnay entered the Royal Hungarian Maritime Academy around the start of World War I.",
         "The account describes study before his emigration but provides no school register or employment evidence.",
         ("fennelly",),()),
        ("merchant-service", "Imperial Merchant Marines", "professional_affiliation", "Merchant mariner (reported)", "medium",
         "documented_prewar", None, "World War I period; sequence before emigration",
         "Fennelly reports that Kalnay went into merchant marine service after completing his maritime studies.",
         "No ship operator, contract, naval commission or precise dates of service are established. This is a qualified seafaring affiliation, not a named employer.",
         ("fennelly",),()),
    ]
    for tag, wording, kind, role, conf, basis, date, precision, statement, timing, support, context in specs:
        key = P+tag
        status = "published" if conf == "high" else "publish_qualified"
        aff.append(dict(key=key, person_id=PID, organization_key=key if tag in {"flis","radio","map"} else None,
                        organization_name_as_found=wording, relationship_type=kind, role_title=role,
                        employer_name_status=("named" if wording else "unnamed") if kind == "employment" else None,
                        start_date=date, end_date=date, date_precision=precision, pre_oss_temporal_basis=basis,
                        identity_confidence="high_confidence", claim_confidence=conf, source_quality=C,
                        publication_status=status, research_notes=timing))
        claims.append(dict(key=key+"-claim", person_id=PID, affiliation_key=key,
                           claim_type="other_pre_oss_affiliation", claim_text=statement, evidence_paraphrase=statement,
                           identity_match_assessment=MATCH, temporal_assessment=timing, match_notes=MATCH,
                           claim_confidence=conf, source_quality=C, publication_status=status,
                           sources=[dict(source_key=P+s,support_type="supports") for s in support]
                           + [dict(source_key=P+s,support_type="context_only") for s in ("index","oss",*context)]))
    return dict(bundle_version=P+"v1", reviewer="Before OSS early radio and editorial work reviewer",
                sources=[dict(s,access_date=DATE) for s in sources], organizations=organizations,
                affiliations=aff, claims=claims,
                person_updates=[dict(person_id=PID,identity_status="high_confidence",identity_evidence=MATCH,
                                     name_variants=["Ferenc Kálnay","Ferko Kalnay"],research_status="documented_prewar_employer_found",
                                     manual_review_required=True,archival_review_priority="high",next_action=ACTION)],
                research_attempts=[dict(key=P+"first-review",person_id=PID,source_adapter="manual_primary_source_review",
                                        attempt_number=1,started_at=DATE+"T09:54:00-05:00",completed_at=DATE+"T09:59:00-05:00",
                                        query_text="p. 239/34, Box 388: Francis Kalnay, Ferenc Kálnay, Ferko; OSS and CIA declassified records, WWRL, Hagstrom, FLIS, Common Council, and 1941 handbook.",
                                        query_variant_type="first_review_period_and_archival",outcome="source_reviewed",
                                        sources_reviewed=len(sources),research_notes=MATCH+" Exact direct appointment and final payroll still unknown.",
                                        rejection_reasons="Do not transfer later architecture, later children's books, or a 1943 OSS survey job into pre-OSS employment; do not assume the book publisher was his employer.",
                                        next_action=ACTION,research_agent_version=P+"v1")])


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
