"""Reproduce the reviewed page 205 Army crosswalk and career dispositions."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE

P = "b1115-p205-army-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page205-army_batch-1115_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1115_page205_army.csv"
HERDER = "fe43c2d9-d3b5-57b9-bb79-8fb4a25ad45c"
HERCZEG = "cfe55798-b1fa-5a5c-be60-2485a7dbcff4"
STANLEY = "0a0a8f99-50a9-5f32-83d8-33de7b8d45e3"
EARL = "53c1a930-3fa7-507b-a580-d07ca047fb85"
HERRES = "89853197-80cc-58b1-b5fc-ead24930406e"
HERRON_PAIR = ("6642bd41-df05-53c3-bed3-2bf0f3fd5d36", "a9fd6e5e-b717-54ae-94fc-e4c9b92e340d")
ARMY_ID = "28a26f92-78af-5a1a-9c09-a843eb5975b4"
EXACT = "The indexed name and a nonshared protected field agree with the official Army entry."
OBSERVATION = "A dated Army-entry observation is not an employment interval or an OSS appointment date."
HERDER_ID = ("The uncommon full name and middle initial match the released CIA history. That history explicitly "
             "identifies Bengt C. Herder's wartime Army commission and his May 1945 entry into OSS in London.")
HERDER_TIME = ("The CIA history records Army entry in 1942, commissioning in 1943, and the May 1945 OSS appointment "
               "after Army officer service. The document names the immediately prior branch, not the final unit "
               "or the formal transfer mechanism. The Army G-2 headquarters posting follows the OSS assignment.")
HERCZEG_ID = (EXACT + " Duncan Bare's archival study independently identifies Béla Herczeg by that distinctive name "
              "in the Hungarian section of the OSS-related SICE organization and identifies him as a corporal.")
HERCZEG_TIME = ("The Army entry dates to October 1942. Bare puts Corporal Herczeg's arrival with the Hungarian "
                "section in the summer of 1944. That sequence does not establish the last prior Army unit "
                "or the exact date of his first OSS assignment.")
HERRES_NOTE = ("The 1947 War Department order names Captain Harry L. Herres in the Army Signal Corps for a 1946 period. "
               "That official record does not repeat the index's protected field; the 1949 Senate record lists a later "
               "officer identifier. Neither establishes that the 1946 Signal Corps assignment preceded OSS.")
HERRON_NOTE = ("The index separately files Cathryn U. Herron and Captain Kathryn U. Herron in Box 330. "
               "A declassified biography mentions the exact Cathryn spelling but gives no appointments for her. "
               "It does not resolve the separately filed Kathryn or identify an employer for either person.")

# The official file stores compact date/codes; locators below refer to physical PDF pages.
ROWS = """1|cfe55798-b1fa-5a5c-be60-2485a7dbcff4|Bela Herczeg|a6ce6c1a-cd6a-5943-9813-9a29e9b9f541|1942-10-13|171, 1-33|Secretary|No secretarial employer, office, or actual job title appears.
6|cf57f7c3-cc69-588a-89b5-e99d3d05b905|Harold R. Herheim|ce8b5496-6324-58ac-b5ab-f5d7cb65836c|1942-07-22|172, 2-42|Hospital or other institutional attendant, not elsewhere classified|The code cannot resolve the institution or show a nursing appointment.
14|787c4332-2260-5abc-ad9c-f7373206eb03|Ernest A. Hermann|22d6908c-f17f-5ae5-8e70-3efb6289b148|1943-06-09|173, 4-48|Printing pressman or plate printer|The code does not distinguish the two printing roles or name a shop.
22|7b327c3c-11ee-5103-aa6b-ca06c43f00af|Henry J. Herrlich|fcca748d-5910-5a6f-bd14-9491285e65fe|1944-03-28|171, 1-34|Shipping or receiving clerk|The duties may concern either part of the broad code; no shipping line, plant or employer is identified.
37|53c1a930-3fa7-507b-a580-d07ca047fb85|Earl C. Hertzog|8312485a-08f5-585e-8422-35e76823cf5f|1942-10-01|175, 5,7-88 and 173, skill key|Semiskilled warehousing, storekeeping, or materials handling work|This residual category does not identify a firm or narrowly distinguish its constituent jobs.
39|afeee835-8e03-5071-8cad-dd0339093d3c|Ginter L. Herz|41413bfb-ff49-5b45-89eb-6fa9c385e731|1943-06-14|174, 5-08|Optician, lens grinder, or lens polisher|The printed Ginter is retained. Similar German-language given names do not establish an alias, employer, or a medical qualification.
44|1b5661e7-4d01-55ad-8b8c-466c92b68a20|Hugh H. Heslep|eeabec6c-63eb-5b6d-a4ea-a4ff0e600e24|1942-03-02|174, 7,9-47 and 173, skill key|Semiskilled longshore or stevedoring work|No port, shipping operator, terminal, or ultimate civilian employer is named.
45|0a0a8f99-50a9-5f32-83d8-33de7b8d45e3|Stanley R. Heslington|7fc91428-0ef4-5679-a6b4-74c217acb8b4|1940-07-23|175, 5,7-81 and 173, skill key|Semiskilled motor-vehicle mechanic or repairer|The separate 1945 official Army loss list does not name the 1940 workshop or an earlier OSS transfer."""

HOLDS = """11|76256fd3-5893-5088-bed9-c561907fa464|Francis J. Herman|d53cefbc-df42-5efb-8675-aef5a1156333|rejected|conflicting|1942-11-07|The protected comparison retrieves a different given name and surname. Neither the other person's Army occupation nor a same-surname candidate is attributed to Francis.
12|09a49516-b030-55c6-86e5-8d9ef420717d|Gunter F. Herman|ebc6e020-8813-56b4-a95e-dca5950e3080|plausible|ambiguous|1942-11-19|The Army row joins an extra character to the forename/initial field. The protected match supports a possible variant, not a spelling correction or a sufficient identity link.
17|4f2c7282-3c19-5f7c-9443-88e7749e3cbf|Theron B. Herndon Jr.|169197ac-a4e2-5c18-acf4-741b62a9547a|rejected|conflicting|1946-08-07|The Army comparison gives a different given name and surname and is dated after OSS ended. A matching suffix on its own does not resolve the discrepancy.
19|0da15652-c5b9-5e2f-b0de-ff2b0632456d|Clarence W. Herrel Jr.|affc622e-78e1-5040-9eef-8ef416e5292e|plausible|ambiguous|1942-08-13|The official Army file gives Herrell with an extra L. A matching private field, full given name, middle initial and suffix make the candidate plausible but do not resolve the discrepancy independently."""


def build():
    sources = [dict(s, key=P+k, access_date=DATE) for s, k in zip(official(), ("index", "army", "tech", "codes"), strict=True)]
    sources[0].update(locator="Printed p. 205, Boxes 329–331", archival_identifier="RG 226, Entry A1-224, Boxes 329–331",
                      rights_notes="Public notes preserve spellings and do not reproduce protected fields.")
    sources[1]["locator"] = "ASNEF.FIN.DAT; private page 205 entry comparisons"
    sources[2]["locator"] = "Physical pp. 44–46, enlistment and reserve layouts; dates, grade and civilian occupation"
    sources[3]["locator"] = "Physical pp. 171–175, civilian occupation groups and skill-level key"
    specs = (
        ("herder", "https://www.cia.gov/readingroom/docs/CIA%20AND%20NAZI%20WAR%20CRIM.%20AND%20COL.%20CHAP.%201-10%2C%20DRAFT%20WORKING%20PAPER_0004.pdf",
         "CIA and Nazi War Criminals and Collaborators, draft working paper", "CIA History Staff",
         "Central Intelligence Agency Reading Room", None, "Printed p. 21, paragraph on Bengt C. Herder's Army and OSS chronology", B),
        ("bare", "https://www.betekinto.hu/sites/default/files/betekinto-szamok/2016_2_bare.pdf", "Angleton magyarjai",
         "Duncan Bare", "Betekintő, Historical Archives of the Hungarian State Security", "2016",
         "2016/2, printed pp. 4–5 and 8; 1944 arrivals and archival photograph caption, NARA RG 226, Entry 108B, Box 75", C),
        ("dpaa", "https://www.dpaa.mil/Portals/85/WWIIAccounting/wwii_una_ARMY_20200619.pdf",
         "Unaccounted For, World War II, U.S. Army", "Defense POW/MIA Accounting Agency", "Defense POW/MIA Accounting Agency",
         None, "Alphabetical H section; Stanley R. Heslington; August 1945 military entry", A),
        ("signal", "https://mcoecbamcoepwprd01.blob.core.usgovcloudapi.net/library/GeneralOrders/GO%201947-1950%20-%20War%20Department.pdf",
         "War Department General Orders", "War Department", "U.S. Marine Corps library", "1947",
         "General Orders No. 34, printed p. 7, Harry L. Herres's March–September 1946 Signal Corps entry", A),
        ("senate", "https://www.govinfo.gov/content/pkg/GPO-CRECB-1949-pt1/pdf/GPO-CRECB-1949-pt1-10-1.pdf",
         "Congressional Record, Senate", "U.S. Congress", "Government Printing Office", "1949",
         "Printed p. 507; officer nomination list entry for Harry Leo Herres", A),
        ("herron", "https://documents.theblackvault.com/documents/helms/special_study_group.pdf",
         "Special Study Group, biography of S. Paul Johnston", None, "Released government document; scan via The Black Vault", None,
         "Biographical paragraph with the exact Cathryn U. Herron spelling; no work-history attribution", A),
    )
    sources.extend(dict(source(P+k, url, title, author, repo, date, loc, q), access_date=DATE)
                   for k, url, title, author, repo, date, loc, q in specs)
    orgs = [dict(key=P+"army-branch", organization_id=ARMY_ID, canonical_name="United States Army",
                 historical_name="U.S. Army", organization_type="military service", sector="military", country="United States")]
    people, attempts, claims, affs, decisions = [], [], [], [], []

    def ref(k, loc=None, kind="context_only"):
        return dict(source_key=P+k, locator_override=loc, support_type=kind)

    def box(row):
        return 329 if row < 8 else 330 if row < 42 else 331

    def refs(row, *rest):
        return [ref("index", f"Printed p. 205/{row}, Box {box(row)}"), *rest]

    def review(row, pid, name, status, identity, note, references, followup, *, attempt=1, rejected=0, **extra):
        nxt = f"Review the indexed Box {box(row)} file. {followup}"
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=extra.pop("identity_evidence", note),
                           research_status=status, manual_review_required=True,
                           archival_review_priority="medium" if identity == "high_confidence" else "high",
                           next_action=nxt, **extra))
        labels = ", ".join(r["source_key"].removeprefix(P) for r in references)
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 205/{row}: "{name}"; dated work and war-service evidence; {labels}.',
                             query_variant_type="page205_army_crosswalk_or_context", attempt_number=attempt,
                             started_at=DATE+"T20:27:00-05:00", completed_at=DATE+"T20:32:00-05:00",
                             outcome="source_reviewed", sources_reviewed=len(references), candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None, research_notes=note, next_action=nxt,
                             research_agent_version=VERSION))

    def claim(k, pid, kind, statement, note, identity, timing, references, *, linked=None,
              quality=A, confidence="high", publication="published"):
        claims.append(dict(key=P+k, person_id=pid, affiliation_key=linked, claim_type=kind, claim_text=statement,
                           evidence_paraphrase=note, identity_match_assessment=identity, temporal_assessment=timing,
                           source_quality=quality, claim_confidence=confidence, publication_status=publication,
                           match_notes=identity, sources=references))

    def army_role(key, pid, role, start, end, precision, basis, note, quality, *, immediate=False):
        affs.append(dict(key=P+key, person_id=pid, organization_key=P+"army-branch",
                         organization_name_as_found="US Army", role_title=role, relationship_type="military_assignment",
                         start_date=start, end_date=end, date_precision=precision,
                         pre_oss_temporal_basis=basis, immediate_pre_oss=immediate,
                         identity_confidence="high_confidence", source_quality=quality, claim_confidence="high",
                         publication_status="published", research_notes=note))

    for line in ROWS.splitlines():
        row, pid, name, cid, day, loc, role, limitation = line.split("|")
        row = int(row)
        r = refs(row, ref("army", f"Entry dated {day}; exact private crosswalk", "supports"),
                 ref("tech"), ref("codes", "Physical " + loc, "supports"))
        identity, timing = EXACT, OBSERVATION
        if pid == HERCZEG:
            r.append(ref("bare"))
            identity, timing = HERCZEG_ID, HERCZEG_TIME
        if pid == STANLEY:
            r.append(ref("dpaa"))
            identity += " The Defense Department list independently repeats the distinctive name in a wartime Army context."
        known_pre_oss = day < "1942-06-13" or pid == HERCZEG
        publication = "published" if known_pre_oss else "publish_qualified"
        status = "requires_archival_review" if pid == HERCZEG else "occupation_only_found"
        extra = dict(name_variants=["Béla Herczeg"]) if pid == HERCZEG else {}
        review(row, pid, name, status, "high_confidence", limitation + " " + timing, r,
               "Seek a named civilian employer and separately date any intervening military assignment.",
               identity_evidence=identity, attempt=16 if pid == EARL else 1, **extra)
        key = P+f"occupation-{row}"
        affs.append(dict(key=key, person_id=pid, relationship_type="unknown", role_title=role, occupation=role,
                         start_date=day, end_date=day, date_precision="Single Army observation, not a tenure interval",
                         pre_oss_temporal_basis="documented_prewar" if known_pre_oss else "temporal_relation_uncertain",
                         identity_confidence="high_confidence", source_quality=A, claim_confidence="high",
                         publication_status=publication, research_notes=timing))
        claim(f"occupation-claim-{row}", pid, "occupation", f"The Army entry dated {day} records the civilian category: {role}.",
              limitation, identity, timing, r, linked=key, publication=publication)
        decisions.append((cid, "accepted", identity))
        if pid == HERCZEG:
            k = "herczeg-earlier-army"
            army_role(k, pid, "Army service, unit not established", day, None,
                      "Army-entry observation on 1942-10-13; end and unit not established", "documented_prewar", timing, A)
            claim(k+"-claim", pid, "other_pre_oss_affiliation", "Béla Herczeg entered the U.S. Army in October 1942.",
                  timing, identity, timing,
                  refs(row, ref("army", f"Army entry dated {day}", "supports"), ref("tech"), ref("bare", kind="supports")),
                  linked=P+k)

    r = refs(3, ref("herder", kind="supports"))
    review(3, HERDER, "Bengt C. Herder", "requires_archival_review", "high_confidence", HERDER_TIME, r,
           "Identify his last Army unit or office and the last civilian employer, if the file supplies them.",
           identity_evidence=HERDER_ID, commissioned_officer=True, personnel_category="commissioned_army_officer")
    k = "herder-army"
    army_role(k, HERDER, "Army officer; assigned unit not established", "1943", None,
              "Commissioned in 1943; entered OSS in May 1945; end of service not asserted",
              "explicit_immediate", HERDER_TIME, B, immediate=True)
    # The draft expressly sequences the prior branch. It does not date discharge or name the final unit.
    claim(k+"-claim", HERDER, "immediate_pre_oss_affiliation",
          "Bengt C. Herder served as a U.S. Army officer before joining OSS in London in May 1945.",
          HERDER_TIME, HERDER_ID, HERDER_TIME, r, linked=P+k, quality=B)

    for line in HOLDS.splitlines():
        row, pid, name, cid, dec, identity, day, why = line.split("|")
        row = int(row)
        r = refs(row, ref("army", f"Entry dated {day}; name discrepancy", "contradicts"), ref("tech"))
        review(row, pid, name, "needs_identity_review", identity, why, r,
               "Check alternate spellings and correct Army identifiers against the original jacket before assigning a role.",
               rejected=int(dec == "rejected"))
        claim(f"identity-{row}", pid, "identity", "The protected Army comparison has a name discrepancy; no occupation is attributed.",
              why, why, "No work chronology is established for the indexed person.", r,
              confidence="medium", publication="publish_qualified")
        decisions.append((cid, dec, why))

    r = refs(20, ref("signal"), ref("senate"))
    review(20, HERRES, "Harry L. Herres", "needs_temporal_review", "probable", HERRES_NOTE, r,
           "Match the forms of the identifier and identify any assignment before OSS.")
    claim("identity-20", HERRES, "identity", "Later military records are a lead, not evidence of a pre-OSS Signal Corps assignment.",
          HERRES_NOTE, HERRES_NOTE, "The specific Army period described is in 1946.", r,
          confidence="medium", publication="publish_qualified")
    for row, pid, name in zip((26, 28), HERRON_PAIR, ("Cathryn U. Herron", "Kathryn U. Herron"), strict=True):
        r = [ref("index", f"Printed p. 205/{row} with comparison to separate p. 205/{28 if row == 26 else 26}; Box 330"),
             ref("herron")]
        review(row, pid, name, "needs_identity_review", "ambiguous", HERRON_NOTE, r,
               "Compare both Herron jackets for identifying data, rank history and employment.",
               possible_duplicate_group="p205-cathryn-kathryn-u-herron-b613")
        claim(f"identity-{row}", pid, "identity", "These Herron filings remain separate; their possible relationship is unresolved.",
              HERRON_NOTE, HERRON_NOTE, "No role or occupation is established by this comparison.", r,
              confidence="medium", publication="publish_qualified")

    return dict(bundle_version=VERSION, reviewer="Before OSS page 205 Army and career reviewer", sources=sources,
                organizations=orgs, affiliations=affs, claims=claims, person_updates=people,
                research_attempts=attempts), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, decision, why, bundle["reviewer"], VERSION)
                         for cid, decision, why in decisions)
