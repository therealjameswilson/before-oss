"""Reproduce ten item-level first reviews of printed OSS index page 184."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1091_page181_opening import DATE, MATCH

P = "b1094-p184-open-"
REVIEWER = "Before OSS page 184 opening reviewer"
OUTPUT = ROOT / "research/evidence-page184-gruber-through-gubman-opening_batch-1094_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1094_opening.csv"
C = "C_reputable_contemporary_or_scholarly"
D = "D_correlative_or_secondary"

GRUBER = "8f5ddab1-ddd1-5aeb-b34d-78a3f912d54f"
GRUNSETH = "12b961ad-6acb-5793-b60e-56b74e5f7c3c"
GUATTARY = "c0859840-1886-537a-9c59-9e959cd39420"
GUBBINS = "a0cf1304-868a-5a26-adee-6c076614b034"

ARMY = (
    (9, "ece1f040-e490-539a-ae8f-27efc2b82465", "Arthur Gruen", 297, "c331e430-4803-5530-859d-14792b408cd9", "1942-09-10", "097", 171, "manager or official, not elsewhere classified", "Checked manager and period-directory variants; later memorial and clinical-literature names are not matched to the protected field or occupation."),
    (12, "bd32b278-e6f7-53ba-b36b-23143168f62d", "Horst C. Gruner", 297, "3dd36ed9-22d6-5e5b-8e7d-f36bf2271dc4", "1943-02-06", "175", 171, "salesperson", "Checked Gruner, Grüner and Gruener discovery with the C initial and wartime sales. Modern German authors, business listings, and notices do not identify the wartime salesperson."),
    (16, "a98f029a-d7ac-52b6-85c0-691c0e1a0d37", "Ray E. Grunzinger", 297, "eabb3c7d-f8ee-5136-b91d-8a21bf8ed3a8", "1943-03-02", "118", 171, "general industry clerk", "Exact and initial-free searches with clerical work and period newspapers did not establish a specific concern or industry. Modern listings are not evidence."),
    (23, "78444a25-9169-528b-8cd8-99185d495f5b", "John L. Guatelli", 298, "2869f060-50d3-5533-ad5a-999950649254", "1942-12-11", "992", 304, "student", "Checked John L. Guatelli and John Guatelli with schools, directories, and wartime terms. Later directory and family names cannot establish his school at Army entry."),
    (29, "13ab24f7-8d60-550a-933a-898dfee5a416", "Milton Guber", 298, "a13b84d6-b678-533b-8f83-ae70597c10fe", "1942-10-16", "992", 304, "student", "Checked the exact indexed name, college and period military rosters. Other Guber spellings and near-name school hits do not identify a campus for this person."),
    (30, "a9e915cb-3a69-5e6a-91d2-1fcfcc31aa2b", "Lester Gubman", 298, "63f12d96-d391-55cb-b371-a86204a7db15", "1942-10-29", "175", 171, "salesperson", "Checked the exact name and surname combined with sales, wartime rosters and directories. No corroborated company, department or merchandise is named."),
)


def build_bundle():
    sources = [dict(item, key=P + k, access_date=DATE) for item, k in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 297–298", locator="Printed PDF p. 184",
                      rights_notes="Original names and marks visually checked; protected fields withheld.")
    sources[3].update(locator="Civilian Occupational Classification, physical PDF pp. 171 and 304")
    sources.extend(dict(item, access_date=DATE) for item in (
        source(P + "gould", "https://www.cia.gov/resources/csi/static/OSS-and-London-Germans.pdf#page=7",
               "The OSS and the London ‘Free Germans’", "Jonathan S. Gould", "CIA Center for the Study of Intelligence",
               None, "Physical p. 7; first recruitment meeting and named civilian occupations", B),
        source(P + "fes", "https://library.fes.de/jbzg/jbzg2009_1.pdf#page=40",
               "Jahrbuch für Forschungen zur Geschichte der Arbeiterbewegung, 2009/I", None,
               "Friedrich-Ebert-Stiftung library; Jahrbuch für Forschungen zur Geschichte der Arbeiterbewegung", "2009-01",
               "Physical p. 40 note 34 and p. 47; wartime OSS link and independent German labor-exile context", C),
        source(P + "museum", "https://vesterheim.org/norwegian-special-operations-group-percy-red/",
               "Rieder Grunseth and the Norwegian Special Operations Group – Operation Percy Red", "Jon Grunseth",
               "Vesterheim Norwegian-American Museum", "2025", "Opening chronology: law school, Army entry, battalion and recruitment", B),
        source(P + "emmer", "https://www.govinfo.gov/content/pkg/CREC-2025-12-23/html/CREC-2025-12-23-pt1-PgE1244-3.htm",
               "Honoring Rieder Grunseth and the Norwegian Special Operations Group", "Tom Emmer",
               "Congressional Record; U.S. Government Publishing Office", "2025-12-23",
               "Extensions of Remarks, p. E1244; credits Jon Grunseth's family history", A),
        source(P + "key", "https://wiki.kkg.org/images/2/28/THE_KEY_VOL_60_NO_4_DEC_1943.pdf",
               "The Key of Kappa Kappa Gamma, volume 60, number 4", "Kappa Kappa Gamma",
               "Kappa Kappa Gamma", "1943-12", "Chi Chapter notices; identifies Lieutenant Rieder J. Grunseth in April 1943", C),
        source(P + "gazette", "https://www.thegazette.co.uk/London/issue/35133/supplement/2089/data.pdf",
               "The London Gazette, second supplement to issue of 8 April 1941", "British War Office", "The London Gazette",
               "1941-04-11", "Printed p. 2089; War Office notice naming Colin McVean Gubbins and Royal Regiment of Artillery", A),
        source(P + "gazette40", "https://www.thegazette.co.uk/London/issue/34914/supplement/4789/data.pdf",
               "Supplement to The London Gazette of 2 August 1940", "British War Office", "The London Gazette",
               "1940-08-06", "Printed p. 4789; War Office notice naming Colin McVean Gubbins and Royal Artillery", A),
        source(P + "nam", "https://www.nam.ac.uk/explore/special-operations-executive", "Special Operations Executive",
               "National Army Museum", "National Army Museum", None, "‘Setting Europe ablaze’: creation of SOE and its director of operations", B),
        source(P + "mvr", "https://mvr.asso.fr/guattary/", "Guattary", "Mémoire Vive de la Résistance",
               "Mémoire Vive de la Résistance", None, "Prewar and Free French chronology; French captain in later Allied cooperation", D),
        source(P + "freefrench", "https://www.francaislibres.net/liste/fiche.php?index=72371",
               "Roger Charles Félix Guattari – Les Français Libres", None, "Les Français Libres", None,
               "Dated Free French accession in London and air service; main entry and alternate spelling in cited records", D),
    ))
    organizations = [
        organization("battalion", "United States Army, 99th Infantry Battalion (Separate)", "U.S. Army infantry battalion", "military",
                     organization_id="a520c0e7-81d8-5aea-90d7-ddb0b2ce5eff", aliases=["99th Infantry", "Viking Battalion"], active_dates="1942-1945",
                     normalization_notes="Existing canonical organization reused; the roster abbreviation HQ 99TH INF is preserved in evidence."),
        organization("minnesota", "University of Minnesota", "public university", organization_id="a7d41a87-9f88-51a4-9eb3-fb8de0ce10a1",
                     city="Minneapolis and Saint Paul", state_or_region="Minnesota",
                     normalization_notes="Existing canonical organization reused. Employment and student status remain distinct."),
        dict(key="soe", organization_id="b917eced-da73-5c67-8579-3fdacb16a31a", canonical_name="Special Operations Executive",
             historical_name="Special Operations Executive", aliases=["SOE"], organization_type="British wartime government organization",
             sector="federal_government", country="United Kingdom", active_dates="1940-1946",
             normalization_notes="Existing canonical wartime organization reused; not conflated with OSS."),
        dict(key=P + "artillery", canonical_name="Royal Regiment of Artillery", historical_name="Royal Regiment of Artillery",
             aliases=["Royal Artillery"], organization_type="British Army regiment", sector="military", country="United Kingdom"),
        dict(key=P + "fafl", canonical_name="Forces aériennes françaises libres", historical_name="Forces aériennes françaises libres",
             aliases=["FAFL", "Free French Air Forces"], organization_type="Free French military air service", sector="military", country="France",
             normalization_notes="The wartime Free French organization, not the modern French Air and Space Force; some staff were based in Britain."),
    ]
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def idx(row, box):
        return ref("index", f"Printed PDF p. 184, row {row}, Box {box}", True)

    def record(row, pid, name, box, match, status, query, note, count, *, identity="high_confidence", rejection=None, **values):
        action = f"Check Box {box} for dated personnel papers and earlier work; retain the indexed filing separately."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                            archival_review_priority="high", manual_review_required=identity != "high_confidence", next_action=action, **values))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 184/{row}: "{name}"; {query}.', query_variant_type="institutional_period_archive_earlier_work_review",
                             attempt_number=1, started_at=DATE + "T09:49:00-05:00", completed_at=DATE + "T09:57:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, candidate_sources_rejected=int(bool(rejection)),
                             rejection_reasons=rejection, research_notes=note, next_action=action, research_agent_version="before-oss-b1094-p184-open-v1"))

    def add(slug, pid, match, statement, evidence, timing, refs, *, identity="high_confidence", confidence="medium", quality=B,
            kind="other_pre_oss_affiliation", **values):
        key = P + slug
        publication = "published" if confidence in {"high", "confirmed"} else "publish_qualified"
        public = dict(key=key, person_id=pid, source_quality=quality, claim_confidence=confidence, publication_status=publication)
        affiliations.append(dict(public, identity_confidence=identity, research_notes=timing, **values))
        claims.append(dict(public, affiliation_key=key, claim_type=kind, claim_text=statement, evidence_paraphrase=evidence,
                           identity_match_assessment=match, match_notes=match, temporal_assessment=timing, sources=refs))

    for row, pid, name, box, _, date, code, page, role, note in ARMY:
        student = code == "992"
        timing = "The date establishes an Army-entry observation, not an interval of civilian work or education, or a date of OSS appointment."
        detail = "The group does not name a school, course, or degree." if student else "The group does not name an employer or specific duties."
        refs = [ref("army", f"Army entry {date}; protected field withheld"), ref("code", f"Physical PDF p. {page}, group {code}"),
                ref("tech", context=True), idx(row, box)]
        add(f"army-{row}", pid, MATCH, f"The {date} Army entry records the civilian category: {role}.",
            f"Civilian occupation group {code}. {detail}", timing, refs, quality=A, kind="occupation",
            role_title=role, occupation=None if student else role, relationship_type="student" if student else "unknown",
            start_date=date, end_date=date, date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain")
        record(row, pid, name, box, MATCH, "occupation_only_found", f"official index and Army concordance, exact and variant name, OSS and {role} searches",
               f"{detail} {note}", len(refs))

    kg = ("The exact name and German description in the personnel index agree with the CIA historian's identification of the Ruhr miner recruited by OSS. "
          "An independently published German labor-history study documents the same named exile and his wartime OSS link.")
    add("coal", GRUBER, kg, "Kurt Gruber worked as a coal miner in Germany's Ruhr region before OSS recruitment.",
        "The CIA historical monograph identifies his civilian occupation at the account of the August 1944 recruitment meeting. No employing mine is named.",
        "The occupation predates the OSS recruitment, but the record does not date Gruber's employment interval or show it was his last job in exile.",
        [ref("gould"), ref("fes", context=True), idx(6, 297)], confidence="high", kind="occupation", relationship_type="unknown",
        occupation="coal miner", role_title="coal miner", state_or_region="Ruhr", country="Germany", date_precision="Before August 1944 recruitment; job dates unknown",
        pre_oss_temporal_basis="documented_prewar")
    record(6, GRUBER, "Kurt Gruber", 297, kg, "occupation_only_found",
           "exact name with OSS, coal work, Bergmann, Ruhr and Radbod; CIA historical study and German labor literature",
           "No independent source reviewed identifies the employing mine or his last work in exile. The OSS file scan's occupational pages were not accessible in the sources examined.",
           3, rejection="A namesake's East Prussian business registration and the specific mine inference are not supported by the Ruhr exile evidence.")

    rg = ("A December 1943 period notice independently supplies the exact distinctive name with middle initial and lieutenant grade. "
          "The museum biography identifies the same officer, gives his Army path and explicitly connects him to OSS; the index separately records captain.")
    add("battalion", GRUNSETH, rg, "Rieder J. Grunseth was a U.S. Army second lieutenant in the 99th Infantry Battalion (Separate) before OSS recruitment.",
        "The museum account puts Grunseth with the battalion at Camp Hale when it supplied volunteers for the OSS-affiliated Norwegian group in July 1943.",
        "The account explicitly sequences the battalion and July recruitment; the formal transfer day was not found.",
        [ref("museum"), ref("emmer", context=True), ref("key", context=True), idx(14, 297)], confidence="high", kind="immediate_pre_oss_affiliation",
        organization_key="battalion", organization_name_as_found="99th Infantry Battalion (Separate)", role_title="second lieutenant",
        relationship_type="military_assignment", state_or_region="Colorado", country="United States", immediate_pre_oss=True,
        date_precision="July 1943 recruitment reported; no formal transfer day", pre_oss_temporal_basis="explicit_immediate")
    add("law-school", GRUNSETH, rg, "Grunseth studied law at the University of Minnesota before enlisting in the U.S. Army in 1942.",
        "The museum account says he left law school to enlist; it does not name a civilian job or show a law degree.",
        "Departure is tied to the 1942 enlistment; the start of study and any final salaried workplace are unknown.",
        [ref("museum"), ref("emmer", context=True), ref("key", context=True), idx(14, 297)], confidence="high",
        organization_key="minnesota", organization_name_as_found="Law School at the University of Minnesota", role_title="law student",
        relationship_type="student", end_date="1942", date_precision="Year he left to enlist; study start unknown", country="United States",
        pre_oss_temporal_basis="documented_prewar")
    record(14, GRUNSETH, "Rieder J. Grunseth", 297, rg, "completed", "exact and initial-free name, battalion, law school, prewar work, museum, Congressional Record and period journal",
           "Military predecessor and earlier schooling are separately documented. The Congressional remarks acknowledge the museum account's family source and are not independent for chronology. No paid civilian workplace was established.",
           4, personnel_category="commissioned_army_officer", commissioned_officer=True)

    gu = ("The French-marked index and resistance history both give the uncommon Roger Guattary spelling and captain grade. "
          "The reported alternate main entry uses Guattari; the original Free French personnel register has not been compared.")
    add("fafl", GUATTARY, gu, "French resistance researchers report that Capt. Roger Guattary joined the Free French Air Forces in London in 1941.",
        "The association traces the date and branch to a contributor-maintained Free French record, which is not an independent second source.",
        "The reported September 1941 accession precedes the documented Allied cooperation in 1944; it does not establish an immediate transfer or U.S. OSS enlistment.",
        [ref("mvr"), ref("freefrench", context=True), idx(24, 298)], identity="probable", quality=D,
        organization_key=P + "fafl", organization_name_as_found="Forces aériennes françaises libres", role_title="military air service",
        relationship_type="military_assignment", start_date="1941-09", date_precision="Reported month of enlistment; end unknown",
        city="London", country="United Kingdom", pre_oss_temporal_basis="documented_prewar")
    record(24, GUATTARY, "Roger Guattary", 298, gu, "needs_identity_review", "Guattary/Guattari, French and Allied archives, aviation service and earlier work",
           "The reported air-force accession is qualified; earlier career descriptions are imprecise and no earlier named employer is established. Allied cooperation is not U.S. employment.",
           3, identity="probable")

    cg = ("The exact surname and unusual Colin McV. name, British note and general-officer grade strongly identify the British officer Colin McVean Gubbins. "
          "War Office notices give his full name, and the National Army Museum identifies his British SOE role.")
    add("artillery", GUBBINS, cg, "British War Office notices identify Colin McVean Gubbins with the Royal Regiment of Artillery in 1940 and 1941.",
        "Both notices name the regiment, describing military affiliation rather than civilian employment.",
        "Both documented observations predate the creation of OSS. They do not establish an uninterrupted artillery duty posting or an OSS transfer.",
        [ref("gazette40"), ref("gazette"), idx(28, 298)], confidence="high", quality=A,
        organization_key=P + "artillery", organization_name_as_found="Royal Regiment of Artillery", role_title="British Army officer",
        relationship_type="military_assignment", date_precision="War Office notices in August 1940 and April 1941; full assignment dates unknown",
        country="United Kingdom", pre_oss_temporal_basis="documented_prewar")
    add("soe", GUBBINS, cg, "Gubbins served as director of operations in Britain's Special Operations Executive.",
        "The British military museum identifies his role separately from his regimental affiliation; this was a British organization.",
        "SOE was established in 1940. This source does not date his precise appointment or establish entry into U.S. OSS service.",
        [ref("nam"), ref("gazette", context=True), idx(28, 298)], confidence="high",
        organization_key="soe", organization_name_as_found="Special Operations Executive", role_title="director of operations",
        relationship_type="government_assignment", date_precision="Wartime British role; appointment date not established here", country="United Kingdom",
        pre_oss_temporal_basis="temporal_relation_uncertain")
    record(28, GUBBINS, "Colin McV. Gubbins", 298, cg, "needs_temporal_review", "full and abbreviated name, War Office notices, British SOE and OSS cooperation, earlier military and civilian work",
           "British military and government affiliations are distinguished. No reviewed source establishes personal U.S. OSS employment, an immediate OSS predecessor, or an earlier civilian employer.",
           4, name_variants=["Colin McVean Gubbins"])

    return dict(bundle_version="batch-1094-p184-open-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", candidate, "accepted", MATCH, REVIEWER, 1) for _, _, _, _, candidate, *_ in ARMY)
