"""Reproduce seven opening dispositions for printed index page 182."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1091_page181_opening import DATE, MATCH

P = "b1092-p182-open-"
REVIEWER = "Before OSS page 182 opening reviewer"
OUTPUT = ROOT / "research/evidence-page182-griffis-griswold-army-opening_batch-1092_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1092_opening.csv"
C = "C_reputable_contemporary_or_scholarly"
STANTON = "81e799d3-c585-523c-b577-2f9c04ea17a3"
ROGER = "bd3e84ff-a924-540e-8b3b-72ae20989791"
ARMY = (
    (18, "b13fcc38-54a0-5bb5-8d87-15377c8d39f9", "Monroe L. Grigg", 294, "20f7a803-2dc4-5ba7-8375-29be7897d654", "1942-04-20", "056", 171, "photographer"),
    (22, "5420bea2-9f2b-511e-8681-5a7bc03bb3f3", "James H. Griggs", 294, "7772e025-2dae-5f71-b25a-a6beed915aeb", "1942-09-22", "787", 175, "surveying chain, rod, or ax worker"),
    (25, "63c8693a-d7ec-57fa-97d5-73f76917867b", "Stanley Griggs", 294, "15f9b308-3b71-53a4-9f32-0179bb510b74", "1942-04-27", "732", 174, "construction occupations, not elsewhere classified"),
    (26, "29c7fb62-1122-50ab-a4e6-ec639b5f61a4", "Jack Grill", 294, "74ed2913-6580-555f-bc12-2bbdaae4f2ee", "1942-05-27", "001", 170, "accountant or auditor"),
    (41, "8ea23d01-ee36-5ead-bb30-e7fce58591ea", "Orin E. Grindrod Jr.", 295, "734498d9-8613-513c-a7bb-b744207326c9", "1942-10-20", "992", 304, "student"),
)


def build_bundle():
    sources = [dict(item, key=P + key, access_date=DATE) for item, key in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 294–295", locator="Printed PDF p. 182",
                      rights_notes="Original names and grade checked. Protected fields withheld.")
    sources[3].update(locator="Code No. 30, physical PDF pp. 170, 171, 174, 175 and 304")
    sources.extend(dict(item, access_date=DATE) for item in (
        source(P + "truman", "https://www.trumanlibrary.gov/library/personal-papers/stanton-griffis-papers", "Stanton Griffis Papers",
               "Harry S. Truman Presidential Library & Museum", "National Archives and Records Administration", None,
               "Biographical chronology and wartime correspondence; particularly Paramount, 1935–1942 and special-envoy appointments", B),
        source(P + "aha", "https://www.historians.org/wp-content/uploads/2024/08/1939-Annual-Report.pdf#page=15",
               "Annual Report of the American Historical Association for 1939", "American Historical Association",
               "American Historical Association / United States Government Printing Office", "1939 (report year)",
               "Physical PDF p. 15; board of trustees entry pairing Griffis with Hemphill, Noyes & Co.", C),
        source(P + "cornell", "https://ecommons.cornell.edu/server/api/core/bitstreams/dc3b5b9b-bf1f-40fc-bc45-c56cb4d020a0/content#page=15",
               "Cornell Alumni News, November 5, 1942", "Cornell Alumni News", "Cornell University Library, eCommons",
               "1942-11-05", "Physical PDF p. 15; named advertisement for Hemphill, Noyes & Co.", C),
        source(P + "newyorker", "https://www.newyorker.com/magazine/1950/04/29/new-broom", "New Broom", None, "The New Yorker",
               "1950-04-29", "Paragraph identifying Stanton Griffis as an earlier Hemphill Noyes partner", C),
        source(P + "ayer", "https://www.revistasmarcialpons.es/revistaayer/article/download/factor-religioso-e-intervencion-norteamericana-en-la-espana-de-l/990?inline=1",
               "Factor religioso e intervención norteamericana en la España de la Segunda Guerra Mundial", "José Ramón Rodríguez Lago",
               "Ayer", "2022", "Note 65, 9 February 1943 report by Griffis to William Donovan; retrospective archival reference", C),
        source(P + "frus", "https://history.state.gov/historicaldocuments/frus1944v04/d490", "Foreign Relations of the United States, 1944, Europe, Volume IV, Document 490",
               "U.S. Department of State", "Office of the Historian", "1944", "Document 490; Griffis's 1944 appointment and footnote 3, identity and chronology only", A),
        source(P + "afs", "https://the-afs-archive.org/people-in-afs/article/griswold-roger-1-0922", "Roger Griswold",
               "AFS Archives", "American Field Service Archives", None,
               "Further details; career account adapted from Harvard University Archives' Roger Griswold scrapbook description", B),
        source(P + "oct1940", "https://www.usmodernist.org/AJ/AJ-1940-10.pdf#page=53", "The Octagon, October 1940",
               "American Institute of Architects", "American Institute of Architects; USModernist Library scan", "1940-10",
               "Physical PDF p. 53; membership roster listing Roger Griswold with Griswold and Gulick, Inc.", C),
        source(P + "oct1942", "https://www.usmodernist.org/AJ/AJ-1942-10.pdf#page=37", "The Octagon, October 1942",
               "American Institute of Architects", "American Institute of Architects; USModernist Library scan", "1942-10",
               "Physical PDF p. 37; same Boston architect and incorporated firm", C),
    ))
    organizations = [
        organization("hemphill", "Hemphill, Noyes & Co.", "investment securities partnership", "finance_and_banking",
                     city="New York", state_or_region="New York", aliases=["Hemphill Noyes"],
                     normalization_notes="Historical partnership name; no successor substitution or salary implied by the partnership description."),
        dict(key="paramount", organization_id="95fa3b54-ac96-548a-95a4-f85449c459f4", canonical_name="Paramount Pictures",
             historical_name="Paramount", aliases=["Paramount Studios"], organization_type="motion picture studio",
             sector="arts_and_culture", country="United States",
             normalization_notes="The historical studio name as found is preserved; no modern successor substitution is made."),
        dict(key="river", canonical_name="River Plate Trading Company", historical_name="River Plate Trading Company",
             organization_type="trading company", sector="business_and_industry", city="Buenos Aires", country="Argentina",
             normalization_notes="Location of the documented work in the AFS record; incorporation or head office not inferred."),
        organization("little", "Little and Russell", "architecture firm", "engineering_science_and_technology",
                     normalization_notes="The architecture firm's historical name in the AFS account."),
        organization("gulick", "Griswold and Gulick, Inc.", "architecture firm", "engineering_science_and_technology",
                     city="Boston", state_or_region="Massachusetts", aliases=["Griswold & Gulick"],
                     normalization_notes="The incorporated Boston firm in the AIA membership directory; not merged with later architectural partnerships."),
        dict(key="air", organization_id="27378252-f855-504f-b916-d3fb6fb40fd0", canonical_name="United States Army Air Corps",
             historical_name="U.S. Army Air Corps", aliases=["Army Air Corps"], organization_type="military air arm", sector="military",
             country="United States", normalization_notes="The biography's historical wording is preserved."),
    ]
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, *, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def index(row, box):
        return ref("index", f"Printed PDF p. 182 row {row}, Box {box}", context=True)

    def record(row, pid, name, box, status, identity, query, note, action, count):
        updates.append(dict(person_id=pid, identity_status="high_confidence", identity_evidence=identity, research_status=status,
                            manual_review_required=False, archival_review_priority="high", next_action=action))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 182/{row}, Box {box}: "{name}"; {query}',
                             query_variant_type="institutional_period_archive_earlier_work_review", attempt_number=1,
                             started_at=DATE + "T09:03:00-05:00", completed_at=DATE + "T09:11:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, research_notes=note, next_action=action,
                             research_agent_version="before-oss-b1092-p182-open-v1"))

    def add(pid, slug, identity, statement, evidence, timing, refs, *, confidence="high", quality=B,
            claim_type="other_pre_oss_affiliation", **values):
        key = P + slug
        common = dict(key=key, person_id=pid, claim_confidence=confidence, source_quality=quality,
                      publication_status="published" if confidence == "high" else "publish_qualified")
        affiliations.append(dict(common, identity_confidence="high_confidence", research_notes=timing, **values))
        claims.append(dict(common, affiliation_key=key, claim_type=claim_type, claim_text=statement, evidence_paraphrase=evidence,
                           identity_match_assessment=identity, match_notes=identity, temporal_assessment=timing, sources=refs))

    for row, pid, name, box, _, date, code, page, role in ARMY:
        student = code == "992"
        note = "No named school, campus or graduation is given." if student else "The Army category gives no named workplace or employer."
        timing = "The recorded Army-entry date bounds the observation, not the dates of work or the OSS appointment."
        add(pid, f"army-{row}", MATCH, f"The {date} Army entry records the civilian category: {role}.", f"Army group {code}. {note}",
            timing, [ref("army", f"Army entry {date}; protected field withheld"), ref("code", f"Physical PDF p. {page}; group {code}"),
                     ref("tech", context=True), index(row, box)], confidence="medium", quality=A, claim_type="occupation",
            relationship_type="student" if student else "unknown", role_title=role, occupation=None if student else role,
            start_date=date, end_date=date, date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain")
        record(row, pid, name, box, "occupation_only_found", MATCH, "exact or initial variants; wartime sources and earlier work; protected Army comparison",
               note, f"Check Box {box} for dates, earlier applications and any named employer or school.", 4)

    gf = ("The distinctive full name appears identically in the OSS index, presidential-library career account, and professional records. "
          "A dated wartime report addressed to William Donovan and the official 1944 economic-assignment record corroborate the wartime identity. "
          "They do not by themselves prove an OSS payroll appointment or its start.")
    gf_context = [ref("truman", context=True), ref("ayer", context=True), ref("frus", context=True), index(4, 294)]
    add(STANTON, "banker", gf, "Stanton Griffis was a partner in the investment-securities firm Hemphill, Noyes & Co.",
        "The 1939 AHA report pairs him with the firm; Cornell still lists him in a 1942 advertisement. A later reported interview explicitly identifies Stanton as an earlier partner.",
        "The named brokerage tie is documented in 1939 and advertised in 1942. Neither item proves continuous service, pay arrangements, or a departure to OSS.",
        [ref("aha"), ref("cornell"), ref("newyorker"), *gf_context], quality=C, organization_key="hemphill",
        organization_name_as_found="Hemphill, Noyes & Co.", role_title="investment-securities partner", relationship_type="self_employment",
        city="New York", state_or_region="New York", country="United States", date_precision="Observed in 1939 report and 1942 advertisement",
        pre_oss_temporal_basis="documented_prewar")
    add(STANTON, "paramount", gf, "The Truman Library documents Griffis's Paramount Pictures directorship from 1935 to 1942.",
        "The archive chronology lists him as a director and records his selection as executive committee chairman in 1936.",
        "The chronology supplies the directorship years, not a salary, an end to his other business interests, or a Paramount-to-OSS transfer.",
        [ref("truman"), ref("ayer", context=True), index(4, 294)], organization_key="paramount", organization_name_as_found="Paramount Pictures",
        role_title="director and executive committee chairman", relationship_type="professional_affiliation", start_date="1935", end_date="1942",
        date_precision="Directorship years only; chairmanship observed in 1936", pre_oss_temporal_basis="documented_prewar")
    record(4, STANTON, "Stanton Griffis", 294, "documented_prewar_employer_found", gf,
           "exact name; OSS and Donovan; professional finance records, Paramount role and official wartime diplomatic chronology",
           "Named private partnership and separate corporate governance role; formal OSS appointment and immediate predecessor unconfirmed.",
           "Compare Box 294 with the dated envoy and OWI orders, direct Donovan correspondence, and 1942 brokerage or Paramount records.", 7)

    rg = ("The AFS archival profile names Roger Griswold, lists his OSS service on specific wartime dates, and gives the lieutenant-colonel grade printed in the index. "
          "Its architecture chronology and the two contemporary AIA directory entries identify the same Boston practice.")
    rctx = index(46, 295)
    add(ROGER, "river", rg, "Roger Griswold worked for the River Plate Trading Company in Buenos Aires before his First World War service.",
        "The AFS biography gives the company, location and an approximate end in 1915 before his French ambulance service.",
        "The earlier employer is named. No exact start or job title is supplied; the account's conflicting education-year labels are not used to date the employment.",
        [ref("afs"), rctx], organization_key="river", organization_name_as_found="River Plate Trading Company", relationship_type="employment",
        city="Buenos Aires", country="Argentina", date_precision="Reported through 1915; start date unknown", pre_oss_temporal_basis="documented_prewar")
    add(ROGER, "little", rg, "Griswold joined the architectural firm Little and Russell in 1926 and became a partner in 1929.",
        "The AFS archival account names the earlier firm and separates his joining from partnership and later practice.",
        "The source gives two changes by year only, not the final day at the firm or the next assignment.",
        [ref("afs"), rctx], organization_key="little", organization_name_as_found="Little and Russell", relationship_type="employment",
        role_title="architectural work; later partner", start_date="1926", date_precision="Joined 1926; became partner 1929; end date unknown",
        pre_oss_temporal_basis="documented_prewar")
    add(ROGER, "gulick", rg, "Roger Griswold co-founded Griswold and Gulick, Inc., his named Boston architectural practice.",
        "The AFS account credits him with co-founding the firm. The 1940 and 1942 AIA directories list both principals with the incorporated practice.",
        "The 1940 listing predates OSS; the later directory entry does not establish the date he stopped work or exclude overlap with service.",
        [ref("afs"), ref("oct1940"), ref("oct1942"), rctx], organization_key="gulick", organization_name_as_found="Griswold and Gulick, Inc.",
        role_title="architect and co-founder", relationship_type="professional_affiliation", city="Boston", state_or_region="Massachusetts",
        country="United States", date_precision="Attested October 1940 and October 1942; start and end unknown", pre_oss_temporal_basis="documented_prewar")
    add(ROGER, "air", rg, "The AFS archival biography records wartime Air Corps service as a ground officer.",
        "The career account names Air Corps service and separately dates OSS service to 1944–1945; it does not give transfer orders.",
        "It does not establish the date the Air Corps assignment ended or whether the roles overlapped. No immediate predecessor is asserted.",
        [ref("afs"), rctx], confidence="medium", organization_key="air", organization_name_as_found="Air Corps", relationship_type="military_assignment",
        role_title="ground officer", date_precision="Wartime; dates of this posting not established", pre_oss_temporal_basis="temporal_relation_uncertain")
    record(46, ROGER, "Roger Griswold", 295, "documented_prewar_employer_found", rg,
           "exact name, lieutenant colonel, OSS, AFS and Harvard records, AIA directories and civilian firm history",
           "Earlier trade and architecture employers are named; latest documented architecture firm and wartime Air Corps assignment do not establish handover dates.",
           "Compare Box 295 and original transfer orders against architecture business records, to establish the final civilian role and immediate wartime predecessor.", 4)

    return dict(bundle_version="batch-1092-p182-open-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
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
