"""Keep independently reviewed Army observations separate from pre-OSS claims."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE

P = "b1105-p195-army-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page195-army_batch-1105_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1105_page195.csv"
SHARED = "05eb008a-5478-5d07-a3eb-ce158db68d62"
LATE = "19e39820-783d-5131-ba73-07b4f14146d2"
DOCUMENTED = "b0a4f0fd-f50c-5d91-9b93-80978eb80348"
UNIQUE = "The indexed name and a nonshared protected comparison field agree with the official Army entry."

OBSERVATIONS = """17|6da18b80-0679-58e3-90da-32280f58eb92|Gust J. Harris|315|6ff582d5-8135-57c1-9f8b-de269a9be42c|1943-01-16|460|173, 304|Shoemaking or shoe repair, not in a factory|The group does not name a shop or distinguish employment from self-employment.
32|97770df9-b0fa-5fae-bccb-af458c285414|Michael H. Harris|315|94aa01c1-2a39-515f-bd9d-38ced1ccfdf3|1942-11-19|992|304|Student|The Enlisted Reserve Corps layout uses the amended student code. No school, degree, or job is stated.
34|528d1eaa-e09a-58dc-bddb-0af0a74c8498|Robert L. Harris|316|928e394f-7459-5336-8228-20cc1f74939b|1943-03-26|736|174, 176|Chauffeur or bus, taxi, truck, or tractor driver|The group does not choose a vehicle, carrier, employer, or work arrangement.
43|b0a4f0fd-f50c-5d91-9b93-80978eb80348|Homer A. Harrison|316|45c16e31-8350-5de9-94de-0b90552c6e74|1942-03-12|678|174, 177|Machine-shop or related work, not elsewhere classified|The group does not name an employer, location, specialty, or exact job title."""


def build():
    sources = [dict(s, key=P + slug, access_date=DATE) for s, slug in zip(official(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(locator="Printed p. 195, Boxes 315–316; names checked without exposing protected fields",
                      archival_identifier="RG 226, Entry A1-224, Boxes 315–316",
                      rights_notes="Every printed filing remains separately preserved; protected fields are omitted here.")
    sources[3].update(locator="Physical pp. 170, 173–174, 176–177 and amended p. 304; civilian occupational headings",
                      rights_notes="Code groups do not establish a named employer or date an OSS transfer.")
    sources.append(dict(source(P + "mnhs", "https://storage.googleapis.com/mnhs-finding-aids-public/library/findaids/01329.html",
                               "Stephen Harris Harrington: An Inventory of His Papers", "Minnesota Historical Society",
                               "Minnesota Historical Society Manuscripts Collection", None,
                               "Biographical note and War Production Board materials; identity comparison only", B), access_date=DATE))
    sources.append(dict(source(P + "oss-date", "https://www.archives.gov/research/guide-fed-records/groups/226.html",
                               "Records of the Office of Strategic Services (OSS)", "National Archives and Records Administration",
                               "National Archives, Guide to Federal Records", None,
                               "RG 226.1, administrative history; OSS established June 13, 1942", A), access_date=DATE))
    attempts, claims, people, affiliations, decisions = [], [], [], [], []

    def ref(k, locus=None, relation="context_only"):
        return dict(source_key=P + k, locator_override=locus, support_type=relation)

    def result(row, person, name, box, status, identity, public, private, citations, action):
        people.append(dict(person_id=person, identity_status=identity, identity_evidence=public, research_status=status,
                           archival_review_priority="high", manual_review_required=True, next_action=action))
        attempts.append(dict(key=P + f"attempt-{row}", person_id=person, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 195/{row}, Box {box}, "{name}": official Army comparator, exact public-name variants and period discovery.',
                             query_variant_type="page195_army_temporal_and_identity_review", attempt_number=1,
                             started_at=DATE + "T15:08:00-05:00", completed_at=DATE + "T15:14:00-05:00", outcome="source_reviewed",
                             sources_reviewed=len(citations), research_notes=private, next_action=action, research_agent_version=VERSION))

    def code_refs(row, box, date, code, pages):
        return [ref("index", f"Printed p. 195/{row}, Box {box}"), ref("army", f"Army record dated {date}", "supports"),
                ref("tech", "Physical pp. 45–46; Army-entry and civilian-field layout"),
                ref("code", f"Physical PDF page(s) {pages}, group {code}", "supports")]

    for line in OBSERVATIONS.splitlines():
        row, person, name, box, candidate, date, code, pages, role, limit = line.split("|")
        early = person == DOCUMENTED
        timing = ("The March 1942 observation predates the creation of OSS. It does not establish an employment interval or the last civilian job."
                  if early else "The civilian category is recorded at Army entry. The order of this record and OSS entry is not independently established.")
        basis, visibility = ("documented_prewar", "published") if early else ("temporal_relation_uncertain", "publish_qualified")
        key = P + "observation-" + row
        refs = code_refs(row, box, date, code, pages)
        if early:
            refs.append(ref("oss-date"))
        affiliations.append(dict(key=key, person_id=person, relationship_type="student" if code == "992" else "unknown",
                                 role_title=role, occupation=None if code == "992" else role, start_date=date, end_date=date,
                                 date_precision="Single dated Army observation; no tenure dates", immediate_pre_oss=False,
                                 last_civilian_pre_service=False, pre_oss_temporal_basis=basis, identity_confidence="high_confidence",
                                 claim_confidence="high", source_quality=A, publication_status=visibility, research_notes=timing))
        claims.append(dict(key=P + "claim-" + row, person_id=person, affiliation_key=key, claim_type="occupation",
                           claim_text=f"The Army record dated {date} reports the civilian category: {role.lower()}.",
                           evidence_paraphrase=limit, identity_match_assessment=UNIQUE, match_notes=UNIQUE, temporal_assessment=timing,
                           source_quality=A, claim_confidence="high", publication_status=visibility, sources=refs))
        result(row, person, name, box, "occupation_only_found", "high_confidence", UNIQUE, timing + " " + limit, refs,
               f"Check Box {box} for the named employer or school and for the independently dated transition to OSS.")
        decisions.append((candidate, "accepted", UNIQUE + " This is a category, not an employer or proof of an OSS transfer."))

    held = (
        (1, SHARED, "Stephen H. Harrington", "63e92825-3f9a-5db6-8ac9-3ac8857674d6", "probable", "needs_identity_review",
         "An Army record agrees with the name but shares a protected field with a different filing. Its civilian category cannot be safely attributed.",
         "The September 1945 Army record reports an acting category but shares a protected field with a Simon C. Harrington filing. The Minnesota Historical Society papers describe a printing career and wartime War Production Board work for a similarly named person. Neither record independently ties its civil role to the OSS filing or establishes a pre-OSS sequence.",
         [*code_refs(1, 315, "1945-09-14", "002", "170"), ref("mnhs")],
         "Compare the three separate Box 315 Harrington filings before attributing an earlier role."),
        (16, LATE, "Glen Harris", "d3388d30-8e58-5e58-b15a-a3cbca7c6d4d", "high_confidence", "needs_temporal_review",
         UNIQUE + " The September 1945 record does not establish a pre-OSS role.",
         "The accepted nonshared match points to a September 1945 Army record with a student code. The record is not established to precede OSS, and it names neither a school nor an employer.",
         code_refs(16, 315, "1945-09-14", "992", "304"),
         "Read Box 315 for OSS dates and an earlier role; do not backdate the late Army observation."),
        (18, "a4e18633-7124-5740-8a17-f42b17d73014", "Harold R. Harris", None, "ambiguous", "needs_identity_review",
         "The indexed field returned no hit in the official Army bulk file; it does not rule out service.",
         "The complete official scan yielded no match for this field. Exact-name and wartime occupation discovery did not link a separate source to the filing.",
         [ref("index", "Printed p. 195/18, Box 315"), ref("army", "Complete bulk comparison returned no hit")],
         "Compare Box 315 and other service records for an independent link to an earlier civilian or military role."),
    )
    for row, person, name, cid, identity, status, public, private, refs, action in held:
        result(row, person, name, 315, status, identity, public, private, refs, action)
        claims.append(dict(person_id=person, key=P + f"held-{row}", claim_type="identity" if row != 16 else "occupation",
                           claim_text="The comparison does not establish a pre-OSS role.", evidence_paraphrase=private,
                           identity_match_assessment=public, match_notes=private, temporal_assessment="No pre-OSS sequence is established.",
                           source_quality=A, claim_confidence="low", publication_status="withheld_low_confidence", sources=refs))
        if cid:
            decisions.append((cid, "probable" if row == 1 else "accepted", public))
    return dict(bundle_version=VERSION, reviewer="Before OSS page 195 Army chronology reviewer", sources=sources,
                affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, decision, rationale, bundle["reviewer"], VERSION)
                         for cid, decision, rationale in decisions)
