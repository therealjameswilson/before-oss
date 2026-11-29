"""Checkpoint the first eleven row-specific reviews for personnel index page 175."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT
from scripts.generate_batch1078_gilboy_bundle import DATE
from scripts.generate_batch1083_opening_bundle import MATCH

P = "b1085-p175-opening-"
REVIEWER = "Before OSS page 175 opening reviewer"
OUTPUT = ROOT / "research/evidence-page175-goodwin-gore-opening_batch-1085_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1085_opening.csv"
ARMY = (
    (4, "86abfc41-1fec-593d-9b5a-948559ceab5f", "George G. Goodwin", 282, "d4606325-beee-5f88-b32e-eafe9973d491", "1942-03-10", "736", 174,
     "chauffeur or bus, taxi, truck or tractor driver", "The Army group does not identify the vehicle, company, or fleet. Same-name local and military leads did not supply a dated employer."),
    (16, "d18c2d79-0242-59c3-bd5d-fc62d110a8cf", "Nicholas Gordan", 283, "b60c3503-8187-5f2a-8f2a-ed8742049d6b", "1942-07-13", "094", 171,
     "public official, not elsewhere classified", "No agency or office is named. Nicholas Gordon is a surname search variant only, not a correction or an identity match."),
    (17, "cd0bcca2-ee23-5eb7-a31f-752ac2b654e3", "Allan R. Gordon", 283, "956e2b9e-41b2-5f30-a680-82dac55335da", "1942-07-14", "118", 171,
     "general industry clerk", "Civil index leads for Allan or Alan Gordon did not establish the R-initial identity independently. No workplace is named by the code."),
    (23, "330ec414-2fb2-5d84-84e9-12eb1298ab9e", "Emanuel Gordon", 283, "fa92db8b-c721-55fb-b004-edae5e42503d", "1942-12-19", "098", 171,
     "manager or official, not elsewhere classified", "The umbrella occupation does not name a firm or agency. Other modern, military and memorial leads supplied no independently corroborated workplace."),
    (36, "d99ed955-be49-508f-a044-81280754ce1d", "William I. Gordon", 283, "339f1fea-76ac-58ee-8159-8569bcc3a57d", "1942-08-13", "141", 171,
     "telegraph operator", "The group does not identify a telegraph company, railroad or other employer. The I-initial filing is distinct from the nearby William S. Gordon Jr."),
    (42, "0febb4d7-531f-55f4-ad46-e6b3a37cf965", "Russell R. Gore", 284, "38d6419e-75f7-569a-b178-1181e687cb5b", "1942-07-15", "105", 171,
     "general office clerk", "No office or named firm appears in the Army code. Other similarly named roster leads do not establish his earlier work."),
)
ARCHIBALD = ("6e510e5a-9ee4-5a20-96ad-4fe9cecb5efa", "508e7f18-7281-52b8-8981-18c057c7ae6a")
KERMITS = ((27, "ee056f55-5e60-55f2-b30c-a3e049fd737c"), (28, "059dfc56-b7ca-54e7-8f02-f72aa352925c"))
HELD = (
    (8, "b56bcb59-c01d-57c2-9855-2e8e4c6684ba", "Thomas E. Goodwin", 283, "fff2ad4f-ffa2-5829-9ac1-4b9e39bfa801",
     "A protected field agrees but the Army name lacks the indexed E initial. Open service and name searches did not establish a second independent crosswalk for this common name. Do not attach the occupation from the shorter form."),
    (15, "fe2d06da-7aca-5fa2-a9b2-0135bfb3fce4", "Anthony E. Gorcyca", 283, "d5b6b711-7531-5aee-a630-38c4c78c519e",
     "The protected field and first name and initial agree, but the Army file spells the surname Gorczyca. A plausible variant is not a verified alias. Other military and civil leads did not resolve it independently; hold the civilian category."),
)
K_NOTE = ("The LBJ Library interview documents the economist's June 1941 OPACS start, OPA service, spring 1943 Army entry, Lincoln Air Base basic training, "
          "and OSS assignment. The official 1943 OPA manual corroborates his Chemicals and Drugs Branch work; Brookings confirms OSS service. "
          "The index has two identically named rows in Box 283 with different protected fields. A verified-copy scan of all 9,200,232 rows of the Army bulk file "
          "found three names beginning Gordon Kermit, but none matched either protected index field. Do not attach the economist's career to this row or merge the two entries.")
K_REFS = ("LBJ Library, Kermit Gordon interview I, 1968-12-16: https://lbj-discoverlbj-live.s3.amazonaws.com/2025-08/27500879-oh-gordonk-19681216-1-81-11.pdf ; "
          "OPA training manual, preface: https://www.govinfo.gov/content/pkg/GOVPUB-PR32_4200-5087daba61fc6778f6d53e736b2fe882/html/GOVPUB-PR32_4200-5087daba61fc6778f6d53e736b2fe882.htm ; "
          "Brookings presidents: https://www.brookings.edu/articles/profiles-of-brookings-leaders-since-1927/")


def build_bundle():
    sources = [dict(item, key=P + slug, access_date=DATE) for item, slug in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 282–284", locator="Printed PDF p. 175")
    sources[1].update(locator="ASNEF.FIN.DAT; private identity and date comparison")
    sources[3].update(locator="Code No. 30, physical PDF pp. 171 and 174")
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def record(row, pid, status, identity, note, query, action, checked, extra=None):
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=MATCH if identity == "high_confidence" else note,
                            research_status=status, manual_review_required=identity != "high_confidence",
                            archival_review_priority="high", next_action=action))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f"Index p. 175/{row}; {query}", query_variant_type="named_period_and_archival_employment_review",
                             started_at=DATE + "T05:56:25-05:00", completed_at=DATE + "T06:01:40-05:00",
                             outcome="source_reviewed", sources_reviewed=checked, research_notes=" ".join(filter(None, (note, extra))),
                             next_action=action, attempt_number=1, research_agent_version="before-oss-b1085-page175-opening-v1"))

    for row, pid, name, box, _cid, day, code, page, role, note in ARMY:
        key = P + f"army-{row}"
        common = dict(key=key, person_id=pid, source_quality=A, claim_confidence="medium", publication_status="publish_qualified")
        timing = "The Army entry observes a civilian category only. It does not date the work or report the person's immediate predecessor before OSS."
        affiliations.append(dict(common, identity_confidence="high_confidence", relationship_type="unknown",
                                 role_title=role, occupation=role, start_date=day, end_date=day, date_precision="Army-entry observation only",
                                 pre_oss_temporal_basis="temporal_relation_uncertain", research_notes=timing))
        claims.append(dict(common, affiliation_key=key, claim_type="occupation", claim_text=f"The {day} Army entry records the civilian category: {role}.",
                           evidence_paraphrase=f"Army occupation category {code}. {note}", identity_match_assessment=MATCH, match_notes=MATCH,
                           temporal_assessment=timing, sources=[
                               ref("army", f"Entry dated {day}; protected field withheld"), ref("code", f"Physical PDF p. {page}, category {code}"),
                               ref("tech", context=True), ref("index", f"Printed PDF p. 175 row {row}, Box {box}", context=True)]))
        record(row, pid, "occupation_only_found", "high_confidence", note,
               f'"{name}" with wartime OSS and {role}; review of unofficial leads, Army entry, and official codebook.',
               f"Review Box {box} for a named employer, dates, and an OSS entry or transfer record.", 3)

    note = ("A protected field and full name match an October 10, 1941 Army entry, but the undifferentiated code does not substantiate an occupation. "
            "Same-name Commonwealth and First World War memorial leads are not assigned to this person.")
    record(19, ARCHIBALD[0], "requires_archival_review", "high_confidence", note,
           '"Archibald Gordon" with 1941 Army, WWII OSS and prewar work; Army-name and code comparison.',
           "Review Box 283 for documented work and a prior assignment. Do not label the indeterminate entry unemployed.", 3)
    claims.append(dict(key=P + "archibald-identity", person_id=ARCHIBALD[0], claim_type="identity", claim_confidence="high", source_quality=A,
                       publication_status="published", claim_text="The October 10, 1941 Army entry corroborates the Archibald Gordon filing.",
                       evidence_paraphrase="The full name and a protected field agree privately. No civilian role is documented by the code.",
                       identity_match_assessment=MATCH, match_notes=MATCH, temporal_assessment="The date is the Army observation, not an OSS start date.",
                       sources=[ref("army", "October 10, 1941 entry"), ref("index", "Printed PDF p. 175 row 19, Box 283", context=True)]))
    for row, pid, name, box, _cid, note in HELD:
        query = f'"{name}" with 1942 Army, wartime OSS and occupation; shorter or surname-variant results compared with the indexed name.'
        record(row, pid, "needs_identity_review", "probable", note, query,
               f"Compare Box {box} with the original Army card and independent dated work records before publishing a code or name variant.", 2)
    for row, pid in KERMITS:
        record(row, pid, "needs_identity_review", "ambiguous", K_NOTE,
               '"Kermit Gordon" with Army 1943, Lincoln Air Base, OSS, OPACS and OPA; exact-name Army bulk comparison and two separate index rows.',
               "Request the original Box 283 records and a contemporary Lincoln Air Base or OSS assignment record. Verify which filing belongs to the economist before publishing his appointments.", 5, K_REFS)

    return dict(bundle_version="batch-1085-page175-opening-v1", reviewer=REVIEWER, sources=sources, affiliations=affiliations,
                claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for cid in [row[4] for row in ARMY] + [ARCHIBALD[1]]:
            writer.writerow(("candidate_match", cid, "accepted", MATCH, REVIEWER, "army-page175-opening-v1"))
        for _row, _pid, _name, _box, cid, note in HELD:
            writer.writerow(("candidate_match", cid, "plausible", note, REVIEWER, "army-page175-opening-v1"))
