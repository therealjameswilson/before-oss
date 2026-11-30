"""Replay nine protected Army comparisons and the Bari board's Hobson finding."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE
from scripts.generate_batch1115_page205_army import EXACT, OBSERVATION

PREFIX = "b1120-p210-army-"
VERSION = PREFIX + "v1"
REVIEWER = "Before OSS page 210 Army and archival reviewer"
OUTPUT = ROOT / "research/evidence-page210-army-and-hobson_batch-1120_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1120_page210_army.csv"

ROWS = """2|3019cfb6-9ce8-551b-bced-d038b83d99ba|George Hlodash|47146452-d984-5f24-bf36-9129d9798ed1|1942-12-22|134|171, 1-34|Shipping and receiving clerk
7|f9ccb087-4964-53a9-aca7-f28a95a7a001|Bern T. Hoagland|29471e9b-97e7-58ab-bfc0-a5a24dfdc975|1942-10-08|227|172, 2-27|Waiter or waitress, except private-family work
17|396a2789-8fc4-5508-81c3-af893823998e|Joseph M. Hoberg|e162e709-c2c9-5e5f-ad56-52f94201cfe4|1943-03-05|105||
19|abcf7254-f630-5009-87e3-be4921be5fa8|Carl L. Hobson|bc343c19-6e11-57a9-822d-e9efaf389f0e|1943-06-09|992||Student (institution not named)
21|f79ae054-e2f2-5728-b5fe-8d2500435683|George H. Hobson|d1446ba7-67aa-5310-a91e-4485989cfb18|1941-01-27|061|171, 0-61|Radio operator
39|ceb221d9-923b-59be-89d3-a41c14964e43|Thomas J. Hodson|b1d02c10-85b8-5735-819e-e666cd6e723e|1941-06-07|242||
40|41afda18-ecd9-5c7f-926c-3915d17f7368|Frederick A. Hoefer|041f4a54-2e2b-5521-85d7-77d073b1ff70|1942-08-31|027|171, 0-27|Social or welfare worker
42|336e6384-4c89-588a-97ff-ff56cf397e53|Donald J. Hoeller|d8317d81-9b7d-56fe-871f-ccf95f356a52|1943-04-27|992||
43|5d368854-1bbf-5738-a2d0-0a2d0c84cdba|Raymond J. Hoelter|6df85682-46b1-54a9-93d6-e47eb87b8a9c|1942-02-12|138|171, 1-38|Stock clerk"""

HOBSON_ID = ("The OSS board's entry LXXIX agrees with the full indexed name, enlisted grade and protected field. "
             "Its Army-entry date independently agrees with the Army record. No protected value is reproduced.")
HOBSON_TIMING = ("The 1944 board recorded the company role under civilian life, Army entry on 27 January 1941, "
                 "and OSS assignment on 15 June 1943. It does not specify the firm's dates, establish that this was "
                 "his final civilian job, or identify his last Army unit before OSS.")
HOLDS = {
    17: ("The protected comparison retrieves the distinct name Michael Pokotylo. Without independent proof of a "
         "filing error or alternate identity, none of that Army record is attributed to Joseph M. Hoberg."),
    39: ("The Army comparison adds a letter in Hodsdon. Given name, middle initial, and protected field agree, "
         "but a second source does not independently bridge Hodson and Hodsdon. The candidate's occupation is withheld."),
    42: ("Name and protected field agree. The April 1943 entry precedes the May instruction relied on for student "
         "code 992, so no school, occupation, or student status is assigned from the code."),
}


def build():
    sources = [dict(s, key=PREFIX+k, access_date=DATE)
               for s, k in zip(official(), ("index", "army", "tech", "codes"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 338–339",
                      locator="Printed p. 210; protected fields omitted",
                      rights_notes="Original names and separate source rows are preserved; protected identifiers remain private.")
    sources[1].update(locator="ASNEF.FIN.DAT; protected comparison and dated civilian observations")
    sources[3].update(locator="Physical pp. 171–172; civilian occupation code descriptions")
    sources.extend(dict(source(PREFIX+k, url, title, author, repository, day, loc, quality), access_date=DATE)
                   for k, url, title, author, repository, day, loc, quality in (
                       ("bari", "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=60",
                        "OSS field board interviews, Allied Armies in Italy", "Office of Strategic Services",
                        "Hoover Institution Library & Archives", "1944",
                        "HIA-GOODFELLOW-4-A-9-9-9, PDF image 60, interview LXXIX, Master Sergeant George H. Hobson", A),
                       ("parole", "https://scholarlycommons.law.northwestern.edu/jclc/vol40/iss2/3/",
                        "Army Parole System", "Herman L. Goldberg and Frederick A. C. Hoefer",
                        "Journal of Criminal Law and Criminology; Northwestern University",
                        "1949", "Printed p. 158, editor's separate biographical notes on the two authors", B),
                       ("hoelter-obituary", "https://www.granitecitygossip.com/Obituaries4.html",
                        "Raymond Joseph Hoelter obituary", None, "Granite City Gossip",
                        "2016-04", "Raymond Joseph Hoelter entry; wartime Army service and undated start of steel employment", C),
                   ))
    sources[-3]["archival_identifier"] = "HIA-GOODFELLOW-4-A-9-9-9"
    people, attempts, affiliations, claims, decisions = [], [], [], [], []

    def ref(tag, loc=None, support="context_only"):
        return dict(source_key=PREFIX+tag, locator_override=loc, support_type=support)

    def claim(key, pid, statement, note, identity, timing, refs, *,
              kind="identity", confidence="high", publication="publish_qualified", link=None):
        claims.append(dict(key=PREFIX+key, person_id=pid, affiliation_key=link, claim_type=kind,
                           claim_text=statement, evidence_paraphrase=note, identity_match_assessment=identity,
                           temporal_assessment=timing, source_quality=A, claim_confidence=confidence,
                           publication_status=publication, match_notes=identity, sources=refs))

    for line in ROWS.splitlines():
        row, pid, name, candidate, day, code, loc, occupation = line.split("|")
        row = int(row)
        box = 338 if row < 40 else 339
        disputed = row in (17, 39)
        identity_status = {17: "conflicting", 21: "confirmed", 39: "probable"}.get(row, "high_confidence")
        identity = {17: HOLDS[17], 39: HOLDS[39], 21: HOBSON_ID}.get(row, EXACT)
        note = HOLDS.get(row, "The civilian category does not name a workplace or employer. " + OBSERVATION)
        refs = [ref("index", f"Printed p. 210/{row}, Box {box}"),
                ref("army", f"Army entry dated {day}; protected comparison", "context_only" if disputed else "supports"),
                ref("tech")]
        if loc:
            refs.append(ref("codes", f"Physical p. {loc}; Army category {code}", "supports"))
        if row == 19:
            refs[2] = ref("tech", "Physical p. 65; TM 12-305 (May 1, 1943), §11(b)(3)", "supports")
            note = ("The entry is later than the May 1943 instruction defining aggregate student code 992. "
                    "This is dated student status, not an identified school or employer. The OSS start date is unknown.")
        if row == 21:
            refs.append(ref("bari", support="supports"))
            note = ("The Army's radio-operator category and the board's company management description are "
                    "separate observations; the Army code alone would not establish a radio-employment claim. " + HOBSON_TIMING)
        if row == 40:
            refs.append(ref("parole"))
            identity = ("The protected field, given name and first middle initial match. The Army file adds C; "
                        "the postwar article names Frederick A. C. Hoefer and gives the same 1942 Army-entry year.")
            note += (" The 1949 editor attributes the 1940–45 juvenile-court work to Herman L. Goldberg, not Hoefer; "
                     "Hoefer's current 1949 Army job is not backdated.")
        if row == 43:
            refs.append(ref("hoelter-obituary"))
            note += (" An obituary with the matching name and wartime branch describes retirement from Granite City "
                     "Steel without stating when that job began. It cannot establish pre-OSS steel-company employment.")
        status = {17: "conflicting_sources", 19: "needs_temporal_review",
                  21: "documented_prewar_employer_found", 39: "needs_identity_review",
                  42: "requires_archival_review"}.get(row, "occupation_only_found")
        action = {
            17: "Resolve whether the protected number was misfiled; require independent identity evidence.",
            19: "Determine first OSS appointment and look for a dated school or civilian-employment record.",
            21: "Look for employer start/end dates and the last unit before the June 1943 OSS assignment.",
            39: "Check original jacket and dated orders for a documented Hodson/Hodsdon spelling bridge.",
            40: "Check dated law or social-work directories for a named civilian employer and consult the jacket.",
            43: "Check a dated 1940 census or the original personnel jacket for workplace and chronology.",
        }.get(row, "Check dated appointment and pre-service records for employer and last pre-OSS affiliation.")
        action = f"Review Box {box}. {action}"
        extra = {21: dict(personnel_category="enlisted_army_personnel", commissioned_officer=False),
                 40: dict(name_variants=["Frederick A. C. Hoefer"])}.get(row, {})
        people.append(dict(person_id=pid, identity_status=identity_status, identity_evidence=identity,
                           research_status=status, manual_review_required=True, next_action=action,
                           archival_review_priority="high" if disputed else "medium", **extra))
        labels = ", ".join(dict.fromkeys(r["source_key"].removeprefix(PREFIX) for r in refs))
        rejected = int(row in (17, 40, 43))
        attempts.append(dict(key=PREFIX+f"attempt-{row}", person_id=pid,
                             source_adapter="manual_primary_source_review", query_variant_type="page210_army_and_civilian_life",
                             query_text=f'Printed p. 210/{row}: "{name}"; reviewed {labels}.',
                             attempt_number=1, started_at=DATE+"T22:50:00-05:00", completed_at=DATE+"T22:55:22-05:00",
                             outcome="source_reviewed", sources_reviewed=len(set(labels.split(", "))),
                             candidate_sources_rejected=rejected, rejection_reasons=note if rejected else None,
                             research_notes=note, next_action=action, research_agent_version=VERSION))
        decision = {17: "rejected", 39: "probable"}.get(row, "accepted")
        decisions.append((candidate, decision, f"{identity} {note}" if identity != note else note))
        if not occupation:
            statement = {17: "The Army comparison conflicts with the indexed name.",
                         39: "Hodsdon is a possible surname variant; attribution is pending.",
                         42: "The April 1943 Army record does not establish student status."}[row]
            claim(f"hold-{row}", pid, statement, note, identity, "No earlier employment documented.", refs,
                  confidence="medium" if disputed else "high")
            continue
        link = PREFIX+f"civilian-{row}"
        affiliations.append(dict(key=link, person_id=pid, role_title=occupation,
                                 occupation=None if row == 19 else occupation,
                                 relationship_type="student" if row == 19 else "unknown",
                                 start_date=day, end_date=day, date_precision="One dated Army-entry observation only",
                                 pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence=identity_status,
                                 claim_confidence="high", publication_status="publish_qualified", source_quality=A,
                                 research_notes=note))
        claim(f"civilian-claim-{row}", pid, f"The Army entry of {day} records the civilian category: {occupation}.",
              note, identity, note if row in (19, 21) else OBSERVATION, refs,
              kind="other_pre_oss_affiliation" if row == 19 else "occupation", link=link)
        if row == 21:
            link = PREFIX+"hobson-company"
            affiliations.append(dict(key=link, person_id=pid, organization_key=PREFIX+"television",
                                     organization_name_as_found="United States Television Manufacturing Corporation",
                                     role_title="Director and sales manager of a section", relationship_type="employment",
                                     date_precision="Civilian role before Army entry in January 1941; exact dates unstated",
                                     pre_oss_temporal_basis="documented_prewar", identity_confidence="confirmed",
                                     claim_confidence="confirmed", publication_status="published", source_quality=A,
                                     research_notes=HOBSON_TIMING))
            claim("hobson-company-claim", pid,
                  "The OSS field board records George H. Hobson as a section director and sales manager at the United States Television Manufacturing Corporation in civilian life.",
                  HOBSON_TIMING, HOBSON_ID, HOBSON_TIMING, [refs[0], refs[1], ref("bari", support="supports")],
                  kind="other_pre_oss_affiliation", confidence="confirmed", publication="published", link=link)

    organizations = [dict(key=PREFIX+"television", canonical_name="United States Television Manufacturing Corporation",
                          historical_name="United States Television Manufacturing Corporation",
                          organization_type="television manufacturer", sector="business_and_industry",
                          normalization_notes="Name transcribed from the wartime OSS field board; do not equate it with similarly named manufacturers without independent documentation.")]
    return dict(bundle_version=VERSION, reviewer=REVIEWER, sources=sources, organizations=organizations,
                person_updates=people, research_attempts=attempts, affiliations=affiliations, claims=claims), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, state, note, REVIEWER, VERSION) for cid, state, note in decisions)
