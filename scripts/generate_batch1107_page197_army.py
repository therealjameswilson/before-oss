"""Save reviewed Army and original separation-form findings from page 197."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1107_page197_opening import DATE

P = "b1107-p197-army-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page197-army_batch-1107_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1107_page197.csv"
HASENEI = "56b17967-16dc-5faf-82c6-ad0011d4f432"
EXACT = "The indexed name and a nonshared protected field agree with the official Army entry."
UNCERTAIN = "The date is the Army record's observation of civilian occupation. It does not establish when OSS service started."

# Rows, reviewed stable IDs, and dated Army observations; no private number.
OCCUPATIONS = """6|5b0039f0-bc9e-55a5-a043-6a854ac55850|Wayne M. Hartwell|c4a3804f-4d0e-52f5-b5f0-c2983e7bcb99|1942-12-02|0-23|171|Librarian|A postwar Wayne Hartwell in the Bombay press does not identify his earlier library or employer.
8|369b56a4-ba30-5a3e-8964-2277f1cb88e5|Fred B. Hartzell|9ea96358-41de-5f9b-8c55-46f8916ca0fb|1942-04-02|1-70|171|Sales clerk|A wartime railway record for a Frederick Hartzell lacks matching identifiers. The Army group does not name a shop.
12|9e9c372d-8934-54a7-a972-ed83d20674ba|Edward S. Harvey|1831de04-ed2b-5825-8949-92d5ad26b4ef|1941-07-10|7-36|174, printed XVII|Driving or chauffeuring|The code covers several types of driving and names no employer. The record predates OSS but is not its recruitment record.
36|b18ebaec-914e-5a5a-b06b-1566e96e14ba|Harold F. Hassinger|6357267c-95dd-503a-8bba-b1a0d2407934|1942-08-07|0-01|170, printed IX|Accounting or auditing|A regional wartime newspaper supplies a possible military lead but does not establish an accounting employer.
37|746db154-d347-5d02-afd9-968b50b3904c|John S. Hassis|be375ac1-1306-5d45-a5eb-50c4522d30af|1942-11-21|5-97|175, printed XVIII|Foreman in services or amusement|A different Hassis record uses the middle initial A, and another person's employer cannot be transferred. The Army group does not name a business.
45|4e07ba85-be25-5ef5-a946-3daddb4c44b9|George W. Hatch|755d700b-262e-59ea-9ad2-f449eaf8b29f|1943-04-29|5-02|174 and 175|Automobile manufacturing, not elsewhere classified|The code is for automobiles, not aircraft or a specific plant or employer."""

HELD = """7|8b832263-4040-5936-a068-87f1f1b2efb8|Roland T. Hartwig||unresolved|The eight-digit Army comparison found no match. Different and modern Roland Hartwig biographies do not supply an earlier role for this filing.
9|b96af6cb-158e-5478-8de1-45d90eb9c3f6|Charles K. Hartzer|bf0e68fc-afea-5db6-b33f-a57a292ad4f9|high_confidence|The Army entry agrees on the name and protected field. The civilian code 999 is not treated as proof of unemployment or of a named occupation without a verified definition for this record.
19|5f864103-c3d8-5304-8f6d-f67c9126e293|Robert W. Harvie|74e73898-7cad-55f2-ae47-af11b6750756|high_confidence|The Army entry agrees on the name and protected field. Code 992 does not establish an attributable civilian occupation here; variant searches for Harvey and Harvie do not establish an employer.
24|a3118ad8-b0b2-532f-91b3-f52585447209|Donald J. Haselfeld|ac7d796e-46ab-5a2a-9ff6-33e0102abf95|probable|The Army name matches this spelling, but the two adjacent index filings share the protected field. The later namesake's work does not establish the wartime record. Keep both original filings pending file comparison.
25|02475cda-7139-5ce2-be5f-7ff54290f7e5|Donald J. Haselfield|15826953-cd87-56b8-9b65-c80f73c16520|probable|The original index prints Haselfield while the Army entry prints Haselfeld. The shared protected field makes a variant filing plausible, not proven. Do not combine the profiles or assign an employer.
29|2993b49b-b218-5eee-8f00-613ebcbbe1bf|George W. Hash|6b6c1e93-ed11-5a09-8735-a170b3dce505|high_confidence|The compared Army entry is dated October 24, 1945, after OSS was abolished. The protected field and name can support identity, not a pre-OSS occupation, even though the matched row contains a civilian code.
42|c628dc5a-f7d5-5eab-a76e-b64df64d180a|Melvin L. Hastings||unresolved|The eight-digit Army comparison found no match. A negative finding neither disproves military service nor selects a similar civilian name and occupation.
43|fc2879b9-c66e-5134-a323-79ba6167751e|Ruth L. Hastings||unresolved|The index prints WAC, but a checked six-digit comparison against the documented WAAC prefix and name pattern does not produce a match. No Army date or earlier workplace is established."""


def build():
    sources = [dict(s, key=P + k, access_date=DATE) for s, k in zip(official(), ("index", "army", "tech", "codes"), strict=True)]
    sources[0].update(locator="Printed p. 197, Boxes 318–319", archival_identifier="RG 226, Entry A1-224, Boxes 318–319")
    sources[3].update(locator="Code No. 30, physical pages 170–175; civilian occupations and alphabetical table")
    work_url = "https://fromthepage.com/lva/world-war-ii-separation-notices-army-iii/work-1149139-003-107"
    sources.append(dict(source(P + "form", work_url, "Army Separation Qualification Record — James J. A. Hasenei Jr.",
                               "U.S. War Department", "Library of Virginia, World War II Separation Notices: Army III",
                               "1946-01", "WD AGO Form 100, sheets 1–2, original scans; Army assignments and civilian work", A),
                        access_date=DATE, archival_identifier="Library of Virginia, item 1149139_003_107",
                        rights_notes="Original public record inspected; unrelated personal fields and protected identifier omitted."))
    sources.append(dict(source(P + "oss", "https://www.archives.gov/research/guide-fed-records/groups/226.html",
                               "Records of the Office of Strategic Services", "National Archives and Records Administration",
                               "National Archives and Records Administration", None, "RG 226.1, September 1945 abolition order", A),
                        access_date=DATE))
    organizations = [
        dict(key=P + "printer", canonical_name="Service Offset Printing Co.",
             historical_name="Service Offset Printing Co.", organization_type="commercial printer",
             sector="business_and_industry", city="Baltimore", state_or_region="Maryland", country="United States",
             normalization_notes="Preserved as named by the separation form; no modern successor or corporate date inferred."),
        dict(key=P + "army-org", organization_id="24cec6d5-c3cc-5dc4-b8c9-10ef805535e9", canonical_name="United States Army",
             historical_name="United States Army", aliases=["U.S. Army", "Army of the United States"], organization_type="military branch",
             sector="military", country="United States", normalization_notes="Military assignment remains distinct from civilian employment."),
    ]
    people, attempts, claims, affiliations, decisions = [], [], [], [], []

    def ref(k, loc=None, support="context_only"):
        return dict(source_key=P + k, locator_override=loc, support_type=support)

    def index(row):
        return ref("index", f"Printed p. 197/{row}, Box {318 if row <= 31 else 319}")

    def person(row, pid, name, status, confidence, public, note, refs, *, topic="Army entry and occupation", rejected=0, **extra):
        task = (f"Compare Box {318 if row <= 31 else 319} with original service or civilian records for earlier work and the dated OSS transition.")
        if row in (24, 25):
            task = "Compare both distinct Box 318 filings and the original Army record before merging or assigning civilian work."
        people.append(dict(person_id=pid, identity_status=confidence, identity_evidence=public, research_status=status,
                           manual_review_required=True, archival_review_priority="high", next_action=task, **extra))
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 197/{row}: "{name}"; {topic}.',
                             query_variant_type="page197_army_name_chronology", attempt_number=1,
                             started_at=DATE + "T16:30:00-05:00", completed_at=DATE + "T16:36:00-05:00",
                             outcome="source_reviewed", sources_reviewed=len(refs), candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None, research_notes=note, next_action=task,
                             research_agent_version=VERSION))

    def claim(pid, key, text, identity, timing, references, *, aff=None, kind="occupation", confidence="high",
              publication="published", paraphrase=None):
        claims.append(dict(key=P + key, person_id=pid, affiliation_key=P + aff if aff else None, claim_type=kind,
                           claim_text=text, evidence_paraphrase=paraphrase or text,
                           identity_match_assessment=identity, temporal_assessment=timing, source_quality=A,
                           claim_confidence=confidence, publication_status=publication, match_notes=identity, sources=references))

    for line in OCCUPATIONS.splitlines():
        row, pid, name, candidate, date, code, page, role, note = line.split("|")
        row = int(row)
        references = [index(row), ref("army", f"Army entry dated {date}; protected field verified privately", "supports"),
                      ref("tech", "Army-entry record fields"), ref("codes", f"Physical page {page}; code {code}", "supports")]
        before_agency = date < "1942-06-13"
        timing = ("This Army observation predates the formation of OSS; it does not establish the immediate role before joining."
                  if before_agency else UNCERTAIN)
        basis = "documented_prewar" if before_agency else "temporal_relation_uncertain"
        visibility = "published" if before_agency else "publish_qualified"
        key = f"occupation-{row}"
        person(row, pid, name, "occupation_only_found", "high_confidence", EXACT, note, references,
               topic="name and protected-field check against the full Army archive, codebook alignment, period occupation discovery")
        affiliations.append(dict(key=P + key, person_id=pid, role_title=role, occupation=role, relationship_type="unknown",
                                 start_date=date, end_date=date, date_precision="Single dated record; not an employment interval",
                                 pre_oss_temporal_basis=basis, identity_confidence="high_confidence", source_quality=A,
                                 claim_confidence="high", publication_status=visibility, research_notes=timing))
        claim(pid, key + "-claim", f"The {date} Army entry gives a civilian occupation group: {role.lower()}.",
              EXACT, timing, references, aff=key, publication=visibility,
              paraphrase=f"The historical occupation table defines group {code} as {role.lower()}. No employer is named.")
        decisions.append((candidate, "accepted", EXACT + " The code does not identify an employer."))

    for line in HELD.splitlines():
        row, pid, name, candidate, confidence, note = line.split("|")
        row = int(row)
        refs = [index(row), ref("army", "Private Army comparison; earlier occupation not established")]
        if row == 29:
            refs.append(ref("oss"))
        status = "needs_identity_review" if confidence == "probable" else "requires_archival_review"
        public = (EXACT if confidence == "high_confidence" else "The neighboring variant filing may represent the same person; both are kept separate."
                  if confidence == "probable" else "The checked Army data do not establish this filing's earlier role.")
        person(row, pid, name, status, confidence, public, note, refs,
               topic="full Army comparison and wartime occupation discovery; spelling and rank considered")
        if candidate:
            accepted = confidence == "high_confidence"
            claim(pid, f"identity-{row}", public, public, "No pre-OSS civilian work or military sequence is established.",
                  refs, kind="identity", confidence="high" if accepted else "low",
                  publication="published" if accepted else "withheld_low_confidence",
                  paraphrase=note if accepted else public)
            decisions.append((candidate, "accepted" if accepted else "probable", note))

    linked = ("The original Army qualification form and the OSS index agree on the distinctive surname, given name, suffix, "
              "and nonshared protected number. The Army form and bulk record give J. A.; the index prints A. "
              "The form explicitly identifies his OSS service.")
    military = ("He entered the U.S. Army June 7, 1944. The qualification form records basic infantry work before the "
                "lithographic pressman assignment it identifies as OSS service. It does not give an individual OSS transfer date.")
    civilian = ("The civilian field records Service Offset Printing Co. in Baltimore from February 1936 to June 1944. "
                "The same form dates his Army entry to June 1944 and separately lists his military work.")
    refs = [index(28), ref("army", "Matching protected field; two middle initials in the Army name"),
            ref("form", "Sheet 1, numbered fields 1, 8, 12 and 13; identity, entry, sequence and OSS service", "supports"),
            ref("form", "Sheet 2, numbered field 22; civilian occupation and exact employer", "supports")]
    person(28, HASENEI, "James A. Hasenei Jr.", "verified_employer_found", "confirmed", linked, civilian + " " + military,
           [index(28), refs[1], ref("form")],
           topic="indexed spelling plus J. A. and Jr. variants, Army bulk codes, original qualification scans and employer-name discovery",
           name_variants=["James J. A. Hasenei Jr."], personnel_category="enlisted_army_personnel", commissioned_officer=False)
    decisions.append(("acd64d9a-e4c9-5b22-b6ca-9bf1b7cf906a", "accepted", linked))
    for key, org, role, relationship, start, end, note, typ, message, extra in (
        ("hasenei-civilian", "printer", "Lithographic pressman", "employment", "1936-02", "1944-06", civilian,
         "last_civilian_pre_service", "James Hasenei Jr. worked as a lithographic pressman for Service Offset Printing Co.",
         dict(organization_name_as_found="Service Offset Printing Co.", employer_name_status="named",
              last_civilian_pre_service=True, date_precision="Employment start and end months", city="Baltimore", state_or_region="Maryland")),
        ("hasenei-army", "army-org", "Basic infantry training", "military_assignment", "1944-06-07", None, military,
         "immediate_pre_oss_affiliation", "His Army basic assignment preceded his recorded lithographic press work with OSS.",
         dict(organization_name_as_found="U.S. Army", immediate_pre_oss=True,
              date_precision="Army entry day and training sequence; exact OSS transfer date not recorded")),
    ):
        affiliations.append(dict(key=P + key, person_id=HASENEI, organization_key=P + org, role_title=role, occupation=role,
                                 relationship_type=relationship, start_date=start, end_date=end, country="United States",
                                 pre_oss_temporal_basis="strongly_date_bounded", identity_confidence="confirmed",
                                 source_quality=A, claim_confidence="confirmed", publication_status="published", research_notes=note, **extra))
        claim(HASENEI, key + "-claim", message, linked, note, refs[:2] + [refs[3] if org == "printer" else refs[2]],
              aff=key, kind=typ, confidence="confirmed", paraphrase=note)

    return dict(bundle_version=VERSION, reviewer="Before OSS page 197 Army and separation-record reviewer", sources=sources,
                organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=people, research_attempts=attempts), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, decision, rationale, bundle["reviewer"], VERSION)
                         for cid, decision, rationale in decisions)
