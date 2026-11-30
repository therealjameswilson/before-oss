"""Reproduce dated Army observations and unresolved comparisons on printed p. 203."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1113_page203_opening import DATE

P = "b1113-p203-army-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page203-army_batch-1113_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1113_page203_army.csv"
EXACT = "The indexed name and a nonshared protected field agree with the official Army entry."
TIMING = "The date is that of the Army observation, not a job interval or an OSS appointment date."
C = "C_reputable_contemporary_or_scholarly"
D = "D_correlative_or_secondary"
DEWEY_GROUP = "p203-dewey-hendrix-b613"

# Printed row, entity, indexed name, candidate, Army date, reference locator, role, limitation.
OCCUPATIONS = """1|8e22da81-9971-521f-81a5-6b439fd02035|Maurice F. Hemond|0e038334-c322-561a-9618-946409642876|1942-08-03|p. 171, 1-38|Stock clerk|The clerk classification does not name a store. The later regional scholarship in the same name does not identify a wartime employer.
4|065ef91c-cbe3-5eb0-b54e-4f150a267d61|Alexander Hemple|b51ab95b-01ab-59a4-a1e5-90945a098438|1941-03-13|p. 172, 3-16|Farm hand on a general farm|No farm or employer is identified; do not infer farm ownership.
5|c80c3a5f-50a4-5cba-8698-ef5cb69313fb|Melvin T. Hempstead|626b2748-f130-591c-b43b-cd30ae4d014b|1943-05-29|p. 175, 5,7-81|Motor vehicle mechanic or repairer|No garage or employer is named. The reversed initials in a same-surname lead are not a sound bridge.
9|b8f09838-f9ec-5cc1-ad6b-d633a0d04b5c|Arthur H. Henderson|d001ee24-873b-5f80-8590-10dc029aaccd|1942-07-14|p. 171, 1-12|Clerk in trade, not elsewhere classified|The residual trade-clerk group does not identify a specific kind of store or an employer.
17|1c926a6f-6dde-52a4-ad30-81d0f125c748|Roscoe R. Henderson|11c79323-2cca-5ac3-a112-e9542c5a2826|1944-03-21|p. 175, 5,7,9-86|Photographic process occupation|The group names neither a firm nor a specific photography job; it does not establish self-employment.
22|e50f4ff6-923b-5665-8942-c7fc99ff1743|Thomas A. Hendrickson|07a2b238-caf1-542d-a88b-9c40b4fb8f0f|1944-02-25|p. 65, TM 12-305 §11(b)(3), 992|Student (institution not named)|The May 1943 instructions apply to this later observation. No school, attendance interval, or OSS appointment date is named.
28|c4babf9b-3a58-5d5d-882d-ea106e441272|Michael F. Henely|faee1e59-2e7a-5a99-9ab4-0b9cde040ac0|1943-01-28|p. 175, 7-99|Apprentice, specific trade unstated|The residual apprentice group does not establish a trade, school, or employer.
30|4215efd1-2251-5b1a-bc66-25282082d9df|Charles R. Hengemihle|85cd5ed9-dd66-53a6-a4be-4394207c71e8|1943-01-02|p. 173, 4,6,8-39 and skill key|Semiskilled manufacture of miscellaneous finished lumber products, not elsewhere classified|The specific product, plant and employer are not stated. A Maryland land record pertaining to August Hengemihle does not identify Charles's employer.
31|994b63a8-a5e9-56ca-bdf3-980d8c1750ae|Carlton F. Hengerer|776653de-dc8c-5a54-b59f-a516e2b064cd|1943-02-20|p. 174, 7,9-35|Routeman (route worker)|The entry does not identify the route or business. A 1961 Federal Register notice names a same-name attorney, not a wartime employer.
40|5c9074c1-65cc-5f84-a5db-df5a1d3679a2|Roy E. Hennen|444013be-1959-54eb-bdc9-45753dff7715|1942-10-16|p. 171, 0-48|Draftsman|No office, technical specialty or named employer appears in this field."""

VARIANTS = """18|c2a6585c-ac22-58f1-ac3f-38eea4ca5099|Charles L. Hendix / Charles L. Hendrix|d66e43ad-0fff-5f5f-8b95-1a33569e0f6c|1945-11-18|The Army adds an R to the surname. The private field and initials agree, but the entry also postdates the OSS abolition. Its occupation is not assigned to this profile.
29|ea1a6dfb-408b-5f3b-93bb-3bfc1ac3a8c0|James M. Hengeley / James M. Hingeley|7459d022-3b5c-5b47-b53e-07d0ab94069a|1944-06-29|The Army uses Hingeley. The private field and initials support follow-up, not an automatic spelling correction or occupation transfer.
41|827668f5-33c2-5bb0-8684-c1ec747915af|Harold M. Hennessey / Harold M. Hennesey|df30966b-ea98-54aa-b210-f46c69ea2539|1943-06-17|The Army uses one S. A retrieved Omaha same-name obituary lead has a birth cohort far earlier than that of the Army entry. No school or occupation is transferred.
46|3fbfa64b-49af-563e-9101-a95935656046|Albert W. Hennig / Albert W. Henig|83e3eef9-3bc4-535a-a77a-ffc4d8c54746|1945-03-26|The Army prints HE NIG; removing the space still leaves one N rather than two. The Washington Post identifies a same-name wartime OSS veteran in China and reports earlier FBI work. It does not give FBI dates or verify the relationship of the Army entry to that chronology. Keep the Army occupation separate and check the personnel file and a State Department register."""


def build():
    specs = (
        ("scholarship", "https://francoamericanfdn.org/wp-content/uploads/2021/01/FAEF_Scholarship_Application_2021.pdf",
         "Memorial Scholarships", "Franco-American Education Foundation", None, "Benefactor list", D),
        ("md", "https://msa.maryland.gov/msa/speccol/sc4400/sc4405/html/sc440514.html",
         "Baltimore and Ohio Railroad Right of Way", "Maryland State Archives", None, "Index reference for August Hengemihle", A),
        ("fr", "https://www.govinfo.gov/content/pkg/FR-1961-05-04/pdf/FR-1961-05-04.pdf",
         "Federal Register, May 4, 1961", "Office of the Federal Register", "1961-05-04", "Motor carrier applications; representative Carlton F. Hengerer", A),
        ("wp", "https://www.washingtonpost.com/archive/local/2004/02/26/obituaries/2106ec4c-c332-46ec-b187-315db55d4d86/",
         "Obituaries: Albert William Hennig", "The Washington Post", "2004-02-26", "Albert William Hennig subsection, prewar and wartime career paragraphs", C),
        ("ar", "https://www.sos.arkansas.gov/uploads/elections/historical_report1210.pdf",
         "Historical Report of the Arkansas Secretary of State", "Arkansas Secretary of State", None, "Dewey Hendrix, 1939–1940 listing", A),
        ("tx", "https://worldwartwoveterans.org/wp-content/uploads/2020/08/Hall-County-TX-1947-PDF-Book-WM.pdf",
         "Hall County, Texas, World War II veterans", "Hall County veterans volume; digital copy at World War Two Veterans", "1947", "H surname section, entry headed Hendrix, Dewey", C),
        ("ny", "https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-h",
         "27th Infantry Division Men Federalized in 1940: H", "New York State Military Museum and Veterans Research Center", None, "Hennessey entries; different given name or initial", A),
        ("og", "https://ossog.info/personnel.html", "Office of Strategic Services Operational Groups: Personnel",
         "Office of Strategic Services Operational Groups history website", None, "French Operational Group, Algiers-to-France, Emily roster; Norwegian Operations roster", D),
    )
    sources = [dict(s, key=P+k, access_date=DATE) for s, k in zip(official(), ("index", "army", "tech", "codes"), strict=True)]
    sources[0].update(locator="Printed p. 203, Boxes 326–328", archival_identifier="RG 226, Entry A1-224, Boxes 326–328",
                      rights_notes="Adjacent same-name filings are not merged. Protected fields remain private.")
    sources[2]["locator"] = "Physical pp. 44–46 and 65; forms and TM 12-305 §11(b)(3)"
    sources[3]["locator"] = "Physical pp. 171–175; civilian occupation groups and skill-level key"
    sources.extend(dict(source(P+k, url, title, None, repo, date, locator, quality), access_date=DATE)
                   for k, url, title, repo, date, locator, quality in specs)
    attempts, people, affiliations, claims, decisions = [], [], [], [], []

    def box(row):
        return 326 if row <= 6 else 328 if row == 46 else 327

    def ref(key, loc=None, support="context_only"):
        return dict(source_key=P+key, locator_override=loc, support_type=support)

    def refs(row, day=None):
        return [ref("index", f"Printed p. 203/{row}, Box {box(row)}"),
                ref("army", f"Entry dated {day}; private identity comparison" if day else "ASNEF.FIN.DAT, comparison searched")]

    def reviewed(row, pid, query, identity, status, note, evidence, rejected=0, followup=None):
        nxt = f"Examine Box {box(row)} for the employment application and OSS appointment chronology."
        if followup:
            nxt += " " + followup
        assessment = EXACT if identity == "high_confidence" else note
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=assessment,
                           research_status=status, manual_review_required=True, archival_review_priority="high", next_action=nxt,
                           **({"possible_duplicate_group": DEWEY_GROUP} if row in (23, 24) else {})))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 203/{row}: "{query}"; Army entry or nonhit, civilian occupation and wartime identity.',
                             query_variant_type="page203_reviewed_army_civilian_field", attempt_number=1,
                             started_at=DATE+"T19:18:00-05:00", completed_at=DATE+"T19:25:00-05:00", outcome="source_reviewed",
                             sources_reviewed=len(evidence), candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None, research_notes=note, next_action=nxt,
                             research_agent_version=VERSION))

    def claim(row, pid, kind, statement, note, refs_, *, key=None, quality=A, confidence="high",
              publication="published", identity=EXACT, temporal=TIMING):
        claims.append(dict(key=P+f"claim-{row}", person_id=pid, affiliation_key=key, claim_type=kind,
                           claim_text=statement, evidence_paraphrase=note, identity_match_assessment=identity,
                           temporal_assessment=temporal, source_quality=quality, claim_confidence=confidence,
                           publication_status=publication, match_notes=identity, sources=refs_))

    for record in OCCUPATIONS.splitlines():
        row, pid, name, cid, day, loc, role, note = record.split("|")
        row = int(row)
        student = row == 22
        earlier = day < "1942-06-13"
        pub = "published" if earlier else "publish_qualified"
        r = refs(row, day) + [ref("tech" if student else "codes", "Physical " + loc, "supports")]
        if not student:
            r.append(ref("tech", "Civilian occupation field instructions"))
        supplementary = {1: "scholarship", 30: "md", 31: "fr"}.get(row)
        r_review = r + [ref(supplementary)] if supplementary else r
        reviewed(row, pid, name, "high_confidence", "needs_temporal_review" if student else "occupation_only_found",
                 note, r_review, rejected=int(row in (1, 5, 30, 31)))
        key = P+f"observation-{row}"
        affiliations.append(dict(key=key, person_id=pid, relationship_type="student" if student else "unknown",
                                 role_title=role, occupation=None if student else role, start_date=day, end_date=day,
                                 date_precision="Single Army observation; not an employment or attendance interval",
                                 pre_oss_temporal_basis="documented_prewar" if earlier else "temporal_relation_uncertain",
                                 identity_confidence="high_confidence", source_quality=A, claim_confidence="high",
                                 publication_status=pub, research_notes=TIMING))
        claim(row, pid, "other_pre_oss_affiliation" if student else "occupation",
              f"The Army entry dated {day} records {role.lower()}.", note, r, key=key, publication=pub)
        decisions.append((cid, "accepted", EXACT))

    pid, cid, day = "2a200092-ab2c-5658-828c-f2a52efe6623", "3c0ee298-b263-5b30-ac94-bca548291e03", "1946-09-23"
    r = refs(21, day)
    note = "The Army identity crosswalk is strong, but the September 1946 entry postdates the abolition of OSS and supplies no usable earlier occupation."
    reviewed(21, pid, "Richard P. Hendricks", "high_confidence", "requires_archival_review", note, r)
    claim(21, pid, "identity", EXACT, note, r, temporal="The Army observation postdates the OSS; no earlier role is attributed.")
    decisions.append((cid, "accepted", note))

    for record in VARIANTS.splitlines():
        row, pid, name, cid, day, note = record.split("|")
        row = int(row)
        r = refs(row, day) + ([ref("wp")] if row == 46 else [])
        reviewed(row, pid, name, "probable", "needs_identity_review", note, r, rejected=int(row == 41))
        claim(row, pid, "identity", "The Army surname differs from the printed OSS filing and requires corroboration.",
              note, r, identity=note, confidence="low", publication="withheld_low_confidence",
              temporal="The Army or obituary lead has not established an immediately preceding affiliation.")
        decisions.append((cid, "probable", note))

    for row, pid in ((23, "ee77d5ea-78ae-5a2e-8dda-23b1073c713d"), (24, "dcd8eba7-3b81-538e-8737-76739154593b")):
        r = (refs(row) if row == 23 else [ref("index", "Printed p. 203/24, Box 327")]) + [ref("ar"), ref("tx")]
        comparison = ("The printed protected value produces no exact standard Army match in the bulk file. " if row == 23 else
                      "This separately printed filing gives no value for an exact Army field comparison. ")
        note = (comparison + "An Arkansas official and a Texas Navy Seabee appear under this name. "
                "Neither reviewed source links to this OSS filing or justifies a merger with the other filing.")
        reviewed(row, pid, "Dewey Hendrix", "ambiguous", "needs_identity_review", note, r, 2,
                 "Compare both Box 327 filings before testing the Arkansas and Texas leads.")
        claim(row, pid, "identity", "Two adjacent Dewey Hendrix filings remain separate.", note, r, identity=note,
              confidence="medium", publication="publish_qualified", temporal="No pre-OSS position attributed.")

    pid = "4e967329-9b21-5cdf-b9f4-1c72266d05d8"
    note = ("The protected field yields no exact bulk-Army non-officer entry. The New York 1940 federalization list's "
            "differently initialed John Hennessey is not assigned to this profile; no civilian work is documented.")
    reviewed(43, pid, "John W. Hennessey", "unresolved", "requires_archival_review", note, refs(43)+[ref("ny")], 1)

    pid = "1d2f4ed7-1442-53b6-ba51-ce0ec07ee431"
    r = refs(45) + [ref("og", support="supports")]
    note = ("A specialist OSS transcription lists A. P. Hennette at the same Technician Fifth Grade as the distinctive indexed name. "
            "It corroborates wartime OSS service; it does not date his original Army assignment, show civilian occupation, or supply an exact bulk-Army field match.")
    reviewed(45, pid, "Arthur P. Hennette Jr. / A. P. Hennette", "probable", "requires_archival_review", note, r,
             followup="Obtain the underlying Emily roster and check the individual jacket for the earlier Army posting.")
    claim(45, pid, "identity", "An OSS operational roster transcription lists A. P. Hennette at the indexed grade.",
          note, r, quality=D, confidence="medium", publication="publish_qualified", identity=note,
          temporal="The listed assignment is during OSS, not evidence of an earlier assignment or employer.")

    return dict(bundle_version=VERSION, reviewer="Before OSS page 203 Army and career-source reviewer",
                sources=sources, organizations=[], affiliations=affiliations, claims=claims,
                person_updates=people, research_attempts=attempts), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, decision, note, bundle["reviewer"], VERSION)
                         for cid, decision, note in decisions)
