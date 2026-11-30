"""Replay two page 206 reviews, separating academic work from an employer."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE

P = "b1116-p206-opening-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page206-opening_batch-1116_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1116_page206_opening.csv"
HEWES = "d2ab6b93-a7ed-50a6-ae71-07c339ef98d0"
MATCH = "bf57edd4-2ea9-5509-88b3-e2e1b34e3f0f"
HEURICH = "659cb1b7-505f-5eca-bebb-a5509bf8ecc6"
HEWES_ID = ("The index and Army entry agree on the full name and a nonshared protected field. "
            "The 1957 contributor profile explicitly connects Gordon W. Hewes's university work and OSS service.")
HEURICH_ID = ("The uncommon full name and Technician Third Grade in the OSS index agree with the War Department "
              "order. The order's protected field is shorter and not treated as an exact or verified match.")
HEURICH_TIME = ("General Orders No. 9 records Heurich on the Detached Enlisted Men's List and an award period in "
                "August 1944 to October 1945. This does not give a preceding Army unit, enlistment date or civilian workplace.")


def build():
    index, army, *_ = official()
    sources = [
        dict(index, key=P+"index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Box 331",
             locator="Printed p. 206, Box 331; protected fields omitted"),
        dict(army, key=P+"army", access_date=DATE,
             locator="ASNEF.FIN.DAT, page 206 exact and unmatched protected comparisons"),
    ]
    materials = (
        ("field", "https://hearstmuseum.berkeley.edu/wp-content/uploads/Museum-Manuscripts.pdf", "Hearst Museum Archaeological Archives: Manuscripts",
         "University of California, Berkeley", "Phoebe A. Hearst Museum of Anthropology", None, "ARF MS 113, Hewes's 1938 Tranquillity Site field notes", B),
        ("fish", "https://www.waterboards.ca.gov/water_issues/programs/tmdl/records/region_1/2003/ref1147.pdf", "Economic and Geographical Relations of Aboriginal Fishing in Northern California",
         "Gordon W. Hewes", "California Fish and Game; scan via California State Water Resources Control Board", "1942",
         "Printed p. 102, author and university byline, 1940 field investigations", A),
        ("authors", "https://wkbpic.com/wkbx/SA/1957/1957-02-01.pdf", "The Authors: Gordon W. Hewes",
         "Scientific American", "Scientific American", "1957-02", "Vol. 196 no. 2, author profile; university and wartime mapping chronology", C),
        ("bgn", "https://www.archives.gov/research/guide-fed-records/groups/324.html", "Records of the Board on Geographic Names",
         "National Archives and Records Administration", "National Archives and Records Administration", None, "RG 324.2, 1935 board and 1947 reorganization", A),
        ("orders", "https://www.6thinfantry.com/wp-content/uploads/2020/06/medal-of-honor-awards-posthumously-WWII_Part1.pdf",
         "War Department General Orders No. 9", "War Department", "Reproduction via the 6th Infantry Regiment site", None,
         "GO 9, printed p. 4, grade and award period August 1944–October 1945", A),
    )
    sources.extend(dict(source(P+k, url, title, author, repo, day, loc, quality), access_date=DATE)
                   for k, url, title, author, repo, day, loc, quality in materials)
    orgs = [
        dict(key=P+"uc", organization_id="dd5d0a44-0368-5e91-a5d3-074de36840ed",
             canonical_name="University of California, Berkeley", historical_name="University of California",
             organization_type="university", sector="academia_and_research", city="Berkeley", state_or_region="California", country="United States"),
        dict(key=P+"board", canonical_name="U.S. Board on Geographic Names (1935–1947)",
             historical_name="U.S. Board on Geographic Names", organization_type="federal geographic names board",
             sector="federal_government", country="United States", active_dates="1935–1947",
             normalization_notes="The wartime body predates the reorganized Board established in 1947; see NARA RG 324.2."),
    ]
    people, attempts, claims, affiliations = [], [], [], []

    def ref(key, loc=None, support="context_only"):
        return dict(source_key=P+key, locator_override=loc, support_type=support)

    def idx(row):
        return ref("index", f"Printed p. 206/{row}, Box 331")

    for row,pid,name,identity,note,number,followup in (
        (18, HEWES, "Gordon W. Hewes / Gordon Winant Hewes", HEWES_ID,
         "Field research is not proof of a paid job; wartime mapping for both bodies does not establish their order.", 6,
         "Compare Box 331 and NARA RG 324.2 to establish appointment dates and payroll agency."),
        (13, HEURICH, "Rudolph A. Heurich / Rudolph Heurich", HEURICH_ID, HEURICH_TIME, 3,
         "Compare Box 331 with earlier military records. Do not assign the brewery of the same surname."),
    ):
        people.append(dict(person_id=pid, identity_status="high_confidence", identity_evidence=identity,
                           research_status="needs_temporal_review", manual_review_required=True,
                           archival_review_priority="high", next_action=followup))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 206/{row}: "{name}"; official records, occupation and dated institutional sources.',
                             query_variant_type="page206_opening_chronology", attempt_number=1, started_at=DATE+"T20:49:00-05:00",
                             completed_at=DATE+"T20:55:00-05:00", outcome="source_reviewed", sources_reviewed=number,
                             candidate_sources_rejected=0, research_notes=note, next_action=followup, research_agent_version=VERSION))

    def claim(key,pid,kind,text,identity,note,refs,quality,pub,linked=None):
        claims.append(dict(key=P+key, person_id=pid, affiliation_key=linked, claim_type=kind, claim_text=text,
                           evidence_paraphrase=note, identity_match_assessment=identity, temporal_assessment=note,
                           source_quality=quality, claim_confidence="high", publication_status=pub, match_notes=identity, sources=refs))

    claim("heurich-id", HEURICH, "identity", "A War Department order corroborates Rudolph A. Heurich's wartime identity.",
          HEURICH_ID, HEURICH_TIME, [idx(13), ref("orders", support="supports"), ref("army")], A, "publish_qualified")

    for k, org, found, relation, role, basis, pub, quality, text, note, cites, dates in (
        ("berkeley-field", "uc", "Department of Anthropology, University of California", "professional_affiliation",
         "Anthropology field researcher", "documented_prewar", "published", B,
         "Hewes conducted anthropological field research in 1938 and 1940 associated with the University of California.",
         "The museum holds his 1938 field notes. His 1942 publication documents 1940 field research and gives a university byline. Neither establishes a paid appointment.",
         [ref("field", support="supports"), ref("fish", support="supports"), ref("authors")],
         dict(start_date="1938", date_precision="Observations in 1938 and 1940, not a continuous tenure",
              city="Berkeley", state_or_region="California", country="United States")),
        ("board-work", "board", "U. S. Board on Geographic Names", "government_assignment",
         "Wartime mapping work; precise dates unknown", "temporal_relation_uncertain", "publish_qualified", C,
         "A 1957 contributor profile reports wartime mapping work for the U.S. Board on Geographic Names and OSS.",
         "The source names both bodies but does not establish their order, whether the work overlapped, or who employed him. NARA establishes the period name, not individual assignment dates.",
         [ref("authors", support="supports"), ref("bgn")], dict(date_precision="World War II; assignment dates and sequence unknown")),
    ):
        linked = P+k
        affiliations.append(dict(key=linked, person_id=HEWES, organization_key=P+org, organization_name_as_found=found,
                                 relationship_type=relation, role_title=role, pre_oss_temporal_basis=basis,
                                 identity_confidence="high_confidence", source_quality=quality, claim_confidence="high",
                                 publication_status=pub, research_notes=note, **dates))
        claim(k+"-claim", HEWES, "other_pre_oss_affiliation", text, HEWES_ID, note, [idx(18), ref("army"), *cites],
              quality, pub, linked)
    return dict(bundle_version=VERSION, reviewer="Before OSS page 206 opening reviewer", sources=sources, organizations=orgs,
                person_updates=people, research_attempts=attempts, claims=claims, affiliations=affiliations)


if __name__ == "__main__":
    payload = build()
    EvidenceBundle.model_validate(payload)
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerow(("candidate_match", MATCH, "accepted", HEWES_ID, payload["reviewer"], VERSION))
