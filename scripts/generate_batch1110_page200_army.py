"""Reproduce p. 200 Army crosswalk assessments without publishing identifiers."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT
from scripts.generate_batch1108_page198_opening import DATE

P = "b1110-p200-army-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page200-army_batch-1110_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1110_page200.csv"
EXACT = "The indexed name and a nonshared protected field agree with the official Army entry."
TIMING = "The Army entry dates the observation, not the individual's OSS appointment."

# Printed row, entity, indexed name, candidate, Army entry date, code, locator, decoded group, caveat.
OCCUPATIONS = """1|568d32de-192c-5eb7-b581-420a81a23bf2|Alfred Hays|bd6122e9-baef-55bd-83ed-f5cd629f1edf|1943-04-10|1-70|171, printed XI|Sales clerk|A June 1942 death list names an air-service Alfred Hays too early for this 1943 Army entry.
4|066537b6-10c1-5233-a3ea-f87c3dd53770|Earl M. Hays|ce5151ae-26d6-51b8-bde5-38e6145a016c|1941-11-25|7-36|174, printed XVII|Chauffeur or vehicle driver|No particular vehicle, employer, or later transfer is recorded by this pre-OSS observation.
9|8cd78c94-bc3a-5cdf-aac6-2684bc35ea51|Philip Haza|cf181424-5333-50f3-9338-792ad6591953|1942-12-16|4-01|173, printed XIV|Baker|Press hits and Haza/Hazai variants do not identify a bakery.
18|a4805e34-811f-50e5-ad4e-30c96c018b71|Bayard M. Head|73ce5e13-0e57-5281-b207-43f096b3f2cf|1942-11-30|1-06|171, printed XI|Financial-institution clerk|The code does not name a bank or other financial institution.
40|e5ebbafa-2f05-5771-93b2-3131c7c66fbd|Earl R. Hebert|f3701b33-a5be-58cf-a892-31deea103157|1942-10-06|1-33|171, printed XI|Secretary|The group does not establish OSS grade, gender, or employer."""

# Probable candidates remain reviewable rather than becoming public occupations.
HELD = """20|868c6f6f-b9f6-5667-a0ec-da100c26905b|George W. Head|3a3a8430-911a-54c4-9399-2d29d1aa7cf2|accepted|1942-11-12|The November 1942 reserve entry predates the verified 1943 instruction on code 992. A 1931 Guard lead lacks corroboration. No student status or employer is established.
21|66c14716-ab54-5f15-9681-c279031c3ec3|Joseph L. Head|3651e515-fe81-5c91-a6c1-5f567dbaac00|accepted|1942-12-14|The December 1942 reserve entry predates the verified 1943 instruction on code 992. No earlier status can be inferred from it alone.
22|3b84b7a3-66f0-5a44-921d-d9d49fb1fe33|Blaine O. Headrick|16b12fcf-77d2-5960-ab6e-d05dfc651cda|probable|1941-07-18|The original name agrees with the July 1941 entry, but the same protected field identifies a different name in December 1945. Do not assign a civilian occupation without independent confirmation.
23|0b411a83-a0b1-5d99-8d7a-63d2fe879c8e|James E. Healey|d11f8e03-ce7b-5654-abd3-c297c140e924|probable||The Army gives the Healey spelling, but both OSS corporal filings share the protected field and box. The variant remains possible, not a merged identity.
26|eaca2a1a-7c7a-5b76-81b8-739284109724|James E. Healy|be700784-7320-59c5-87d1-e5493ba0ab6a|probable||The Army gives Healey with an extra E. Both indexed corporal filings share a protected field and box. Keep both spellings and filings visible pending personnel-file evidence.
33|e17c186c-d1fe-5a73-be1b-0dcf65453e58|John J. Hearon|eefeb667-1da4-5752-bb01-0f6fb94375a1|accepted|1943-11-17|No applicable contemporary definition was established for civilian code 590. Do not infer any job from nearby code groups.
41|0456e637-85c3-58c5-8682-416b6fec6a2a|Wilfred J. Hebert|52f377c8-f5e5-5b82-b824-82832f8467f4|probable||First name and surname agree, but the middle initial differs despite the common protected field. A younger memorial namesake offers no corroboration.
46|ad54572b-bbf3-5444-bbeb-6dd5b752fd21|George S. Hecker|5a837676-8234-5b9b-8f60-ae0af049f69f|accepted|1943-02-15|The February 1943 entry predates the verified instruction on code 992. A postwar oral-history lead does not independently establish wartime status."""


def build():
    sources = [dict(s, key=P + key, access_date=DATE)
               for s, key in zip(official(), ("index", "army", "tech", "codes"), strict=True)]
    sources[0].update(locator="Printed p. 200, Boxes 322–323",
                      archival_identifier="RG 226, Entry A1-224, Boxes 322–323",
                      rights_notes="Both printed Healey and Healy filings remain preserved. Protected fields remain private.")
    sources[2].update(locator="Physical pp. 44–46 and 65; forms and TM 12-305 §11(b)(3)")
    sources[3].update(locator="Physical pp. 171–174; wartime civilian groups",
                      rights_notes="Civilian classifications are not evidence of a named employer or transfer into OSS.")
    people, attempts, affiliations, claims, decisions = [], [], [], [], []

    def ref(key, loc=None, support="context_only"):
        return dict(source_key=P + key, locator_override=loc, support_type=support)

    def refs(row, date=""):
        box = 322 if row <= 17 else 323
        entry = f"Entry dated {date}; private comparison" if date else "Private protected-field and name comparison"
        return [ref("index", f"Printed p. 200/{row}, Box {box}"), ref("army", entry, "supports")]

    def review(row, pid, name, status, identity, note, citations, *, rejected=0, variants=False):
        action = (f"Examine Box {322 if row <= 17 else 323} for corroborating records, "
                  "a dated affiliation, and the individual's OSS sequence.")
        update = dict(person_id=pid, identity_status=identity, identity_evidence=EXACT if identity == "high_confidence" else note,
                      research_status=status, next_action=action, manual_review_required=True, archival_review_priority="high")
        if variants:
            update["possible_duplicate_group"] = "p200-james-e-healey-healy-b612"
        people.append(update)
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
            query_text=f'Printed p. 200/{row}: "{name}"; compare protected Army crosswalk, applicable period coding and namesake leads.',
            query_variant_type="page200_army_comparison", attempt_number=1, started_at=DATE + "T17:35:00-05:00",
            completed_at=DATE + "T17:43:00-05:00", outcome="source_reviewed", sources_reviewed=len(citations),
            candidate_sources_rejected=rejected, rejection_reasons=note if rejected else None, research_notes=note,
            next_action=action, research_agent_version=VERSION))

    def add_claim(row, pid, kind, statement, note, r, *, linked=None, confidence="high", publication="published",
                  identity=EXACT, timing=TIMING):
        claims.append(dict(key=P + f"claim-{row}", person_id=pid, claim_type=kind, claim_text=statement,
            affiliation_key=linked, evidence_paraphrase=note, identity_match_assessment=identity,
            temporal_assessment=timing, source_quality=A, claim_confidence=confidence, publication_status=publication,
            match_notes=identity, sources=r))

    def observation(row, pid, date, role, basis, publication, *, student=False):
        key = P + f"observation-{row}"
        affiliations.append(dict(key=key, person_id=pid, relationship_type="student" if student else "unknown",
            role_title=role, occupation=None if student else role, start_date=date, end_date=date,
            date_precision="Single Army observation, not an employment or attendance interval",
            pre_oss_temporal_basis=basis, identity_confidence="high_confidence", source_quality=A,
            claim_confidence="high", publication_status=publication, research_notes=TIMING))
        return key

    for line in OCCUPATIONS.splitlines():
        row, pid, name, cid, date, code, page, role, note = line.split("|")
        row = int(row)
        r = refs(row, date) + [ref("tech", "Army-entry civilian field"), ref("codes", f"Physical p. {page}; code {code}", "supports")]
        earlier = date < "1942-06-13"
        pub = "published" if earlier else "publish_qualified"
        key = observation(row, pid, date, role, "documented_prewar" if earlier else "temporal_relation_uncertain", pub)
        review(row, pid, name, "occupation_only_found", "high_confidence", note, r, rejected=int(row in (1, 9)))
        add_claim(row, pid, "occupation", f"The Army entry dated {date} lists the civilian group {role.lower()}.",
                  f"The Army code {code} identifies a civilian group, not a named employer. {note}", r, linked=key, publication=pub)
        decisions.append((cid, "accepted", EXACT))

    for line in HELD.splitlines():
        row, pid, name, cid, decision, date, note = line.split("|")
        row = int(row)
        accepted = decision == "accepted"
        r = refs(row, date)
        if row in (20, 21, 46):
            r.append(ref("tech", "Physical pp. 44–46 and 65"))
        if row == 22:
            r[1] = ref("army", "Compare entries dated 1941-07-18 and 1945-12-21 under the protected field", "contradicts")
        review(row, pid, name, "requires_archival_review" if accepted else "needs_identity_review",
               "high_confidence" if accepted else "probable", note, r,
               rejected=int(row in (20, 22, 41)), variants=row in (23, 26))
        add_claim(row, pid, "identity", EXACT if accepted else note, note, r,
                  identity=EXACT if accepted else note, confidence="high" if accepted else "low",
                  publication="published" if accepted else "withheld_low_confidence")
        decisions.append((cid, decision, note))

    pid = "997d023c-db56-51e9-9535-4c825dac20a1"
    date = "1943-06-18"
    r = refs(27, date) + [ref("tech", "Physical p. 65; TM 12-305 §11(b)(3)", "supports")]
    note = ("The standard-layout June 1943 entry uses civilian code 992, defined as an aggregate for students in the applicable "
            "1943 instruction. No school, attendance dates, named employer, or direct transition into OSS is established.")
    review(27, pid, "Robert E. Healy", "needs_temporal_review", "high_confidence", note, r)
    key = observation(27, pid, date, "Student (institution not named)", "temporal_relation_uncertain",
                      "publish_qualified", student=True)
    add_claim(27, pid, "other_pre_oss_affiliation", "The June 1943 Army entry records civilian student status.", note, r,
              linked=key, publication="publish_qualified")
    decisions.extend([
        ("63e20c80-86c4-5d04-bc91-116791357779", "accepted", EXACT),
        ("4ed0a82e-eb4a-5405-87e1-1b37e6d1ead3", "rejected", "The 1945 entry gives a substantively different name."),
        ("c5462139-cfb8-556f-ad96-db007f1cc92b", "accepted", EXACT + " This was researched in the opening batch."),
    ])
    return dict(bundle_version=VERSION, reviewer="Before OSS page 200 Army crosswalk reviewer",
                sources=sources, organizations=[], affiliations=affiliations, claims=claims,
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
