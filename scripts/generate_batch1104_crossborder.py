"""Separate overseas business appointments, a project assignment, and an elected civic role."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE
from scripts.generate_batch1097_page187_opening import C

P = "b1104-crossborder-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-crossborder_batch-1104_2026-11-29.json"
HARKSON = "c84c7036-a4bf-518a-801d-380621755e70"
HENNINGSEN = "3e1c3c20-dc67-55b4-9fa0-7251a3220497"
HARR = "6ae947a8-609c-5e48-867e-c8ea637664c4"

HARKSON_MATCH = (
    "The unusual OSS index name Ulysses S. Harkson agrees with the U.S. patent and the 1943 passenger list, "
    "which expand the middle name to Severin. The period Oregon newspaper ties the same initials and Oregon–Shanghai "
    "business connection to Henningsen Produce. A federal court and Brazilian sources independently identify his corporate roles. "
    "The exact date and form of his later OSS connection are not established."
)
HENNINGSEN_MATCH = (
    "The Tax Court caption names both Robert A. Henningsen and R. A. Henningsen in the same matter, expressly identifying "
    "him as the person who entered OSS in February 1943. The unusual initials and surname match the Box 328 filing. "
    "The appellate opinion corroborates the employment and OSS chronology, drawing on the same judicial record."
)
HARR_MATCH = (
    "The Korean Ministry of Patriots and Veterans Affairs gives both the form Moon Duck Harr and the characters 河文德, "
    "and documents wartime OSS service. Those characters match the Korean National Association's dated New York election report. "
    "The ministry's fuller biography says New York, which the original branch report supports over the summary's Chicago label."
)


def build():
    def src(key, url, title, creator, repo, date, locator, quality, **attrs):
        return dict(source(P + key, url, title, creator, repo, date, locator, quality), access_date=DATE, **attrs)

    sources = [
        dict(official()[0], key=P + "index", access_date=DATE,
             locator="Printed p. 194 rows 5 and 33 (Box 314); p. 204 row 2 (Box 328)",
             archival_identifier="RG 226, Entry A1-224, Boxes 314 and 328"),
        src("tax", "https://www.casemine.com/judgement/us/5c25f41e342cca13166a85cf",
            "Henningsen v. Commissioner of Internal Revenue, 26 T.C. 528", "Judge Van Fossan, U.S. Tax Court",
            "U.S. Tax Court, via CaseMine", "1956-06-13", "Findings of fact: Shanghai dates, corporate officers, Brazil project and OSS entry", A,
            archival_identifier="26 T.C. 528, dockets 52544 and 52545"),
        src("appeal", "https://law.justia.com/cases/federal/appellate-courts/F2/243/954/6661/",
            "Henningsen v. Commissioner of Internal Revenue, 243 F.2d 954", "Judge Morris A. Soper, Fourth Circuit",
            "U.S. Court of Appeals for the Fourth Circuit, via Justia", "1957-04-27", "Factual chronology; related judicial record, not independent testimony", A,
            archival_identifier="243 F.2d 954"),
        src("ashland", "https://oregonnews.uoregon.edu/lccn/sn96088003/1927-03-26/ed-1/seq-1.pdf",
            "Ashland Daily Tidings, March 26, 1927", "Ashland Daily Tidings", "Historic Oregon Newspapers, University of Oregon",
            "1927-03-26", "Printed p. 1, Oregonians in China, Shanghai branch manager", C),
        src("patent", "https://patentimages.storage.googleapis.com/6f/1b/9a/3e5041ce249d2f/US1595778.pdf",
            "Apparatus for drying eggs", "Ulysses Severin Harkson", "United States Patent Office",
            "1926-08-10", "U.S. patent 1,595,778, named inventor; corroborates the spelling and specialty, not employer by itself", A,
            archival_identifier="US1595778A"),
        src("ship", "https://philippineinternment.com/content/documents/Gripsholm-NewYork-Passenger-List-1943-Dec-1-revised.pdf",
            "Gripsholm passenger manifest, New York arrival, December 1, 1943", "U.S. immigration authorities",
            "U.S. immigration passenger records, via Philippine Internment archival scans", "1943-12-01",
            "List of U.S. citizens, Harkson, Ulysses Severin; name corroboration only; no personal contact details reproduced", A),
        src("decree", "https://legis.senado.gov.br/norma/413944/publicacao/15766491",
            "Decreto nº 8.371, de 11 de dezembro de 1941", "Presidency of Brazil", "Senado Federal, Coleção de Leis do Brasil",
            "1941-12-11", "Coleção de Leis, vol. 008, p. 436, col. 1; authorizes the named corporation to operate", A,
            archival_identifier="Decreto 8.371/1941"),
        src("usda", "https://apps.fas.usda.gov/newgainapi/api/Report/DownloadReportByFileName?fileName=The+ice-cream+industry+in+Brazil_Sao+Paulo+ATO_Brazil_06-28-2007.pdf",
            "The ice-cream industry in Brazil, GAIN Report BR6020", "Fabiana Fonseca", "USDA Foreign Agricultural Service",
            "2006-10-10", "Printed p. 2, market overview; attributes the 1941 founding in Rio to Ulisses Harkson", B),
        src("brazil-trade", "https://zebu.org.br/PortalUploads/Revistas/A_Lavoura/1942_Maio-Julho/revista.pdf",
            "A Lavoura, May–July 1942", "Sociedade Nacional de Agricultura", "A Lavoura, digitized institutional periodical",
            "1942", "Conselho Federal do Comércio Exterior; period context for the Brazilian company's egg project", C),
        src("korea", "https://e-gonghun.mpva.go.kr/user/ContribuReportDetail.do?goTocode=20001&mngNo=955719&pageTitle=Report",
            "Independent merit register: 河文德 (Moon Duck Harr)", "Ministry of Patriots and Veterans Affairs (Republic of Korea)",
            "Korean government merit archive", "2016", "Record 955719, volume 22; exact Roman and Korean names, New York in full biography, OSS entry in May 1945", A,
            archival_identifier="Merit record 955719"),
        src("ny-election", "https://search.i815.or.kr/contents/daehanin/daehaninDetail.do?daehaninId=2-K03560-000",
            "1943년도 대한인국민회 뉴욕지방회 임원 선출 보고 — New York branch election report for 1943",
            "Korean National Association, New York branch", "Independence Hall of Korea", "1942-12",
            "KNA collection item 2-K03560-000 (inventory row 825); names 河文德 as secretary", A,
            archival_identifier="2-K03560-000"),
        src("chicago-list", "https://search.i815.or.kr/contents/daehanin/daehaninList.do?pageIndex=76",
            "Korean National Association, Chicago branch reports", "Korean National Association, Chicago branch",
            "Independence Hall of Korea", "1942-03-02", "Inventory rows 751–752; March 1 commemoration speech and selection as correspondent", A),
        src("local-history", "https://hs-culture.or.kr/data/site3/ebook/hbook40.pdf",
            "횡성인 장석윤 미국에서의 독립운동과 삶", None, "Hoengseong Culture archive", None,
            "Printed p. 164; retrospective account of schooling and mail censorship, with chronology requiring original confirmation", C),
    ]

    def org(key, name, kind, sector, country, notes, **extra):
        return dict(key=P + key, canonical_name=name, historical_name=name, organization_type=kind, sector=sector,
                    country=country, normalization_notes=notes, **extra)

    organizations = [
        org("produce", "Henningsen Produce Company", "food processing company", "business_and_industry", "China",
            "The court identifies this as a China Trade Act corporation with operations around Shanghai. Keep distinct from the Brazilian affiliate and later similarly named firms.",
            aliases=["Henningsen Produce Co."], city="Shanghai"),
        org("brazil", "Cia. U.S. Harkson do Brasil (Indústrias Alimentícias)", "food processing company", "business_and_industry", "Brazil",
            "Brazilian corporation authorized in 1941. The Tax Court names Henningsen Produce as holder of a controlling interest; do not collapse the corporations or substitute the later brand Kibon.",
            aliases=["U.S. Harkson do Brasil", "U. S. Harkson do Brazil"], city="Rio de Janeiro"),
        org("ny", "Korean National Association (New York branch)", "civic association branch", "labor_nonprofit_and_religion", "United States",
            "Distinguish the New York branch from the Chicago branch and national organization. The title secretary is an elected civic office; no wage or hiring was established.",
            aliases=["대한인국민회 뉴욕지방회"], city="New York", state_or_region="New York"),
        org("chicago", "Korean National Association (Chicago branch)", "civic association branch", "labor_nonprofit_and_religion", "United States",
            "Branch correspondence and organized meetings are not evidence of a paid job.",
            aliases=["대한인국민회 시카고지방회"], city="Chicago", state_or_region="Illinois"),
    ]
    affiliations, claims, people, attempts = [], [], [], []

    def ref(key, relationship="supports", locus=None):
        return dict(source_key=P + key, support_type=relationship, locator_override=locus)

    locations = {HARKSON: "p. 194/5, Box 314", HENNINGSEN: "p. 204/2, Box 328", HARR: "p. 194/33, Box 314"}
    matches = {HARKSON: HARKSON_MATCH, HENNINGSEN: HENNINGSEN_MATCH, HARR: HARR_MATCH}

    def item(person, key, name, org_key, role, relation, title, proof, timing, citations, source_quality=A,
             confidence="high", visibility="published", basis="documented_prewar", immediate=False, **dated):
        affiliations.append(dict(key=P + key, person_id=person, organization_key=P + org_key, organization_name_as_found=name,
                                 role_title=role, relationship_type=relation, employer_name_status="named" if relation == "employment" else None,
                                 pre_oss_temporal_basis=basis, immediate_pre_oss=immediate, last_civilian_pre_service=False,
                                 identity_confidence="high_confidence", claim_confidence=confidence, source_quality=source_quality,
                                 publication_status=visibility, research_notes=timing, **dated))
        claims.append(dict(person_id=person, key=P + key + "-claim", affiliation_key=P + key,
                           claim_type="immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
                           claim_text=title, evidence_paraphrase=proof, identity_match_assessment=matches[person],
                           match_notes=matches[person], temporal_assessment=timing, claim_confidence=confidence,
                           source_quality=source_quality, publication_status=visibility,
                           sources=[ref("index", "context_only", locations[person]), *citations]))

    item(HARKSON, "manager", "Henningsen Produce company", "produce", "Shanghai branch manager", "employment",
         "Ulysses S. Harkson was identified as the Shanghai branch manager of Henningsen Produce Company in March 1927.",
         "A contemporary Oregon newspaper names U. S. Harkson and the Shanghai branch job. A patent and passenger record expand his name.",
         "This is a single observation in March 1927, before OSS existed; not the beginning or end of the job.",
         [ref("ashland"), ref("patent", "context_only"), ref("ship", "context_only")], source_quality=C,
         date_precision="Observed March 1927; tenure dates not established", city="Shanghai", country="China")
    item(HARKSON, "president", "Henningsen Produce Company", "produce", "President", "employment",
         "Ulysses S. Harkson was president of Henningsen Produce Company by August 1940.",
         "The court's findings identify U. S. Harkson as president in 1941 and before it; the appeal places him in that office at the August 1940 wartime business meeting.",
         "The office is observed in 1940 and 1941. No end date, sequence after 1941 or exact OSS entry date is established.",
         [ref("tax"), ref("appeal"), ref("ashland", "context_only")],
         date_precision="Documented by August 1940 and in 1941; appointment and departure dates unknown", country="China")
    item(HARKSON, "founder", "Cia. U. S. Harkson do Brasil (Industrias Alimenticias)", "brazil", "Founder", "professional_affiliation",
         "Ulysses S. Harkson founded a Brazilian food-processing company in 1941.",
         "The USDA report identifies him as the founder. Brazil's December decree authorizes the corporation to operate; it is not a payroll or transfer record.",
         "The incorporation/operating evidence is from 1941. Founding, authorization and first operations are distinct dates, and no move from the company to OSS is established.",
         [ref("usda"), ref("decree", "context_only"), ref("tax", "context_only")],
         source_quality=B, start_date="1941", date_precision="Founding year; not employment start", city="Rio de Janeiro", country="Brazil")
    item(HENNINGSEN, "shanghai", "Henningsen Produce Company", "produce", "Corporate secretary, treasurer and assistant manager", "employment",
         "Robert A. Henningsen worked for Henningsen Produce Company in Shanghai from October 1929 to November 1941.",
         "The court records full-time Shanghai work and the secretary, treasurer and assistant manager posts by the early 1940s. It separately dates his subsequent Brazil assignment.",
         "The interval is the documented Shanghai employment, not necessarily the period he held all the titles. The 1942 affiliate work intervened before OSS.",
         [ref("tax"), ref("appeal")], start_date="1929-10", end_date="1941-11",
         date_precision="Shanghai employment bounded by month; titles dated later in the interval", city="Shanghai", country="China")
    item(HENNINGSEN, "brazil-assignment", "U. S. Harkson do Brazil", "brazil", "Start-up assignment at a dried-egg plant", "professional_affiliation",
         "Robert A. Henningsen's last documented civilian assignment before OSS was starting a dried-egg plant for U. S. Harkson do Brazil.",
         "The Tax Court names the Brazilian affiliate and dates the assignment to approximately April–November 1942. A 1942 trade periodical independently supports the company's project, not the identity of its managers.",
         "He returned to the U.S. in November 1942 and entered OSS in February 1943. No intervening role is documented, but the gap and lack of a transfer or payroll record make immediacy probable only.",
         [ref("tax"), ref("appeal"), ref("brazil-trade", "context_only")], confidence="medium", visibility="publish_qualified",
         basis="probable_immediate", immediate=True, start_date="1942-04", end_date="1942-11",
         date_precision="Approximate start month; November return and February OSS entry documented", country="Brazil")
    item(HARR, "ny-secretary", "대한인국민회 뉴욕지방회", "ny", "Elected branch secretary", "professional_affiliation",
         "Moon Duck Harr was elected secretary of the Korean National Association's New York branch for 1943.",
         "The New York branch's December 1942 election report lists him as secretary. The Korean government's full biography identifies the same New York office.",
         "The election is dated December 1942 for 1943, before his documented May 1945 OSS assignment. There is no evidence of pay, an employment contract, or direct recruitment from the branch.",
         [ref("ny-election"), ref("korea")], date_precision="Elected December 1942 for 1943; duration not established",
         city="New York", state_or_region="New York", country="United States")
    item(HARR, "chicago-correspondent", "대한인국민회 시카고지방회", "chicago", "Selected correspondent and community speaker", "professional_affiliation",
         "Korean National Association records report that Harr was selected as a correspondent in Chicago in early 1942.",
         "Chicago branch reports identify his selection as a correspondent and give a separate March commemoration speech.",
         "The Chicago roles are dated early in 1942 and do not make him the Chicago branch secretary in 1943. No pay or direct OSS transition is established.",
         [ref("chicago-list"), ref("korea", "context_only")], date_precision="Selected January 1942; documented again in the March reports",
         city="Chicago", state_or_region="Illinois", country="United States")
    claims.append(dict(person_id=HARR, key=P + "postal-lead", claim_type="identity",
                       claim_text="A reported postal censorship role needs original evidence.",
                       evidence_paraphrase="A retrospective Korean local history reports mail censorship in New York but does not reliably establish the employing agency or start date.",
                       identity_match_assessment=HARR_MATCH, match_notes=HARR_MATCH,
                       temporal_assessment="The local chronology contains a conflicting or ambiguous 1942 wording; the official biography documents entry in May 1945. No employer verified.",
                       claim_confidence="low", source_quality=C, publication_status="withheld_low_confidence",
                       sources=[ref("local-history"), ref("korea", "context_only")]))

    for pid, status, alias, inquiry, notes, action, reviewed in (
        (HARKSON, "documented_prewar_employer_found", ["Ulysses Severin Harkson", "U. S. Harkson", "Ulisses Harkson"],
         "Exact full name and initial variants; Oregon contemporary press, patent, passenger record, Brazilian decree and U.S. court findings",
         "Earlier corporate posts and founding are documented. The 1918 naval candidate does not establish the wartime rank or OSS start date.",
         "Review the Box 314 personnel file and wartime appointment records for any intervening duties and the effective OSS entry date.", 9),
        (HENNINGSEN, "documented_prewar_employer_found", ["Robert A. Henningsen", "R. A. Henningsen"],
         "R.A. and Robert A. variants, tax and appeal opinions, period Brazilian project evidence and exact-name OSS discovery",
         "The April–November 1942 affiliate assignment is clear; no separate payer or exact immediate predecessor is proved. The Shanghai parent-company work is a distinct earlier employer.",
         "Review Box 328 and Brazilian personnel or corporate records for the 1942 pay relationship and any work between November 1942 and February 1943.", 4),
        (HARR, "needs_temporal_review", ["하문덕", "河文德", "Ha Mun-deok", "Moon Duck Harr"],
         "Romanized, Hangul and Hanja records; government merit archive, KNA branch election and correspondence, OSS personnel evidence",
         "Civic offices are documented. A reported mail-censorship job and college attendance need original confirmation; neither is inferred from the elective affiliation.",
         "Read the Box 314 personnel records and wartime appointment material to date the final civilian role and establish any actual employing agency.", 5),
    ):
        people.append(dict(person_id=pid, identity_status="high_confidence", identity_evidence=matches[pid], name_variants=alias,
                           manual_review_required=True, archival_review_priority="high", research_status=status, next_action=action))
        attempts.append(dict(person_id=pid, key=P + "attempt-" + pid, source_adapter="manual_primary_source_review",
                             query_text=f'{locations[pid]}: {inquiry}.', query_variant_type="dated_crossborder_employment_and_affiliation_review",
                             attempt_number=1, started_at=DATE + "T14:27:00-05:00", completed_at=DATE + "T14:34:00-05:00",
                             outcome="source_reviewed", sources_reviewed=reviewed, research_notes=notes, next_action=action,
                             research_agent_version=VERSION))
    return dict(bundle_version=VERSION, reviewer="Before OSS cross-border records reviewer", sources=sources,
                organizations=organizations, affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
