"""Save the scanned restaurant entry and three independently reviewed identity holds."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1108_page198_opening import DATE
from scripts.generate_batch1110_page200_army import EXACT, build as army_bundle

P = "b1110-p200-directory-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page200-directory_batch-1110_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1110_directory.csv"
ALBERT = "e1f57932-c9d2-5935-babd-13b2e9fe185e"
ARMY_ALBERT = "8af0137a-4000-56d1-8563-f1eb1dcdcf51"
C = "C_reputable_contemporary_or_scholarly"
IDENTITY = (EXACT + " The directory shortens the distinctive given name to Albt and agrees on the rare surname; "
            "the Army civilian group also describes kitchen work. A San Francisco National Cemetery transcription independently "
            "places a World War II Army veteran of the full name in the city.")
TIMING = ("The directory is dated only to 1942; the observation is not an employment interval. The July Army entry does not "
          "name the worksite. The sequence of the restaurant job, Army entry and individual OSS appointment is unconfirmed.")
HOLDS = (
    (35, "31dc761d-ed08-5cc2-ba71-c05b7c77586b", "John Andrew Heath", "navy33 navy41",
     "Exact three-part name in two official Navy registers; the index supplies neither a rank nor a protected field. "
     "The naval career cannot yet be attributed to this archive filing.",
     "Obtain a Navy-officer link or an OSS appointment record before assigning the Navy service."),
    (37, "3197e861-7506-55db-9521-f5ddd28a70d6", "Oliver W. Heatwole", "patent marshall",
     "A wartime patent names an inventor with the same name, but does not bridge him to the unranked filing or establish a "
     "pre-OSS employer. The Marshall finding aid identifies a 1953 folder, not a wartime assignment.",
     "Compare the Box 323 appointment or job history with the inventor's dated record."),
    (38, "126bb9f7-fd71-5e16-951e-be43423f5167", "Morgan Hebard Jr.", "hebard",
     "The memorial distinguishes Morgan Jr. from his father, the entomologist and First World War intelligence officer. "
     "It supplies neither the son's earlier job nor the matching protected field; do not transfer the father's career to the son.",
     "Match the junior filing's protected field to a commissioned register or personnel document before attributing a career."),
)


def build():
    base, _ = army_bundle()
    sources = [dict(s, key=P + k) for s, k in zip(base["sources"], ("index", "army", "tech", "codes"), strict=True)]
    sources[3]["locator"] = "Physical p. 172, printed XII, civilian code 2-29"
    extra = (
        ("directory", "https://archive.org/details/polkscrockerlang1942dire/page/637/mode/1up",
         "Polk's Crocker-Langley San Francisco City Directory, 1942", "R. L. Polk & Co.",
         "R. L. Polk & Co.; San Francisco Public Library scan via Internet Archive", "1942",
         "Printed p. 637, right text column, Heckenliable entry; Internet Archive scan leaf 639", C),
        ("cemetery", "https://www.interment.net/data/us/ca/sanfran/sfnat/san-francisco-national-cemetery-records-he-hl.htm",
         "San Francisco National Cemetery records, surnames He–Hl", None, "Interment.net",
         None, "Albert Heckenliable entry; Army veteran and cemetery location", "D_correlative_or_secondary"),
        ("navy33", "https://www.usmcu.edu/Portals/218/HD/Lineal%20Lists/1933.pdf",
         "Register of the Commissioned and Warrant Officers of the United States Navy and Marine Corps", "U.S. Navy",
         "U.S. Marine Corps University, History Division", "1933", "John Andrew Heath, Naval Academy list, entry 255", A),
        ("navy41", "https://www.ibiblio.org/hyperwar/USN/ref/BuPers/USN-USMC-1941.pdf",
         "Register of Commissioned and Warrant Officers of the United States Navy and Marine Corps, July 1, 1941", "U.S. Navy",
         "U.S. Navy register mirrored by HyperWar", "1941-07-01", "John Andrew Heath (V), name in commissioned roster", A),
        ("patent", "https://patents.google.com/patent/US2420450A/en", "Harmonica, U.S. Patent 2,420,450",
         "Oliver W. Heatwole", "U.S. Patent Office; scan indexed by Google Patents", "1947",
         "Patent specification, first page; wartime application and named inventor", A),
        ("marshall", "https://www.marshallfoundation.org/wp-content/uploads/2014/06/Van_Fleet_James_A.pdf",
         "James A. Van Fleet Papers finding aid", None, "George C. Marshall Foundation",
         None, "Personal papers, Box 12, folder 15 (1953)", "B_authoritative_institutional"),
        ("hebard", "https://beta.biodiversitylibrary.org/partpdf/1171", "Morgan Hebard (1887–1946)", "James A. G. Rehn",
         "Entomological News; Biodiversity Heritage Library scan", "1948", "Vol. 59, pp. 57–69; paragraph naming Morgan Jr.", C),
    )
    sources.extend(dict(source(P+k, url, title, who, repo, date, loc, quality), access_date=DATE)
                   for k, url, title, who, repo, date, loc, quality in extra)
    claims, affiliations, people, attempts = [], [], [], []
    org = P + "bunnys-waffle-shop"

    def ref(k, loc=None, support="context_only"):
        return dict(source_key=P+k, locator_override=loc, support_type=support)

    def index(row):
        return ref("index", f"Printed p. 200/{row}, Box 323")

    def save(row, pid, name, identity_status, status, note, queries, count, next_action, rejected=0):
        people.append(dict(person_id=pid, identity_status=identity_status, identity_evidence=note,
                           research_status=status, manual_review_required=True, archival_review_priority="high",
                           next_action=next_action))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 200/{row}: "{name}"; {queries}.',
                             query_variant_type="page200_period_record", attempt_number=1,
                             started_at=DATE+"T17:35:00-05:00", completed_at=DATE+"T17:49:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None, research_notes=note, next_action=next_action,
                             research_agent_version=VERSION))

    def record_claim(row, pid, k, statement, paraphrase, identity, timing, r, *, confidence="high",
                     publication="publish_qualified", quality=C, aff=None):
        claims.append(dict(key=P+f"claim-{row}-{k}", person_id=pid, affiliation_key=aff, claim_type=k, claim_text=statement,
                           evidence_paraphrase=paraphrase, identity_match_assessment=identity, temporal_assessment=timing,
                           source_quality=quality, claim_confidence=confidence, publication_status=publication, match_notes=identity,
                           sources=r))

    r = [index(45), ref("directory", support="supports"), ref("army", "Army entry of 1942-07-31; private identity crosswalk"),
         ref("tech", "Army-entry civilian field"), ref("codes"), ref("cemetery")]
    save(45, ALBERT, "Albert Heckenliable", "high_confidence", "needs_temporal_review", IDENTITY,
         "protected Army match, Albert and Albt name variants, 1942 San Francisco directory scan, cemetery identity corroboration",
         len(r), "Examine Box 323 and an earlier directory or entry-dated job record to establish chronology. Do not presume immediacy.")
    job = P + "restaurant"
    kitchen = P + "kitchen"
    common = dict(person_id=ALBERT, pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence="high_confidence",
                  claim_confidence="high", publication_status="publish_qualified")
    affiliations.extend([
        dict(common, key=job, organization_key=org, organization_name_as_found="Bunny's Waffle Shop",
             employer_name_status="named", relationship_type="employment", role_title="suppmn (directory abbreviation)",
             date_precision="1942 directory only; employment dates unstated", city="San Francisco", state_or_region="California",
             country="United States", source_quality=C, research_notes=TIMING),
        dict(common, key=kitchen, relationship_type="unknown", role_title="Kitchen worker", occupation="Kitchen work, general",
             start_date="1942-07-31", end_date="1942-07-31", date_precision="Single Army civilian-field observation",
             source_quality=A, research_notes="This civilian code is not proof of a named employer or when he joined OSS."),
    ])
    record_claim(45, ALBERT, "other_pre_oss_affiliation", "The 1942 directory lists Albert Heckenliable with Bunny's Waffle Shop.",
                 "The printed directory gives the role as “suppmn” and names Bunny's Waffle Shop.", IDENTITY, TIMING, r, aff=job)
    record_claim(45, ALBERT, "occupation", "The July 1942 Army entry records general kitchen work in its civilian field.",
                 "The Army field maps to civilian code 2-29, general kitchen work.", EXACT, TIMING,
                 [index(45), ref("army", "Army entry of 1942-07-31", "supports"), ref("tech"),
                  ref("codes", support="supports")], quality=A, aff=kitchen)

    for row, pid, name, keys, note, next_action in HOLDS:
        refs = [index(row)] + [ref(k) for k in keys.split()]
        save(row, pid, name, "probable", "needs_identity_review", note,
             "exact full name, period work or service, applicable dated institutional records", len(refs), next_action,
             rejected=int(row in (37, 38)))
        record_claim(row, pid, "identity", note, note, note, "No reliable pre-OSS employment chronology can be attached.",
                     refs, confidence="low", publication="withheld_low_confidence", quality=C if row == 38 else A)

    return dict(bundle_version=VERSION, reviewer="Before OSS page 200 period-record reviewer", sources=sources,
                organizations=[dict(key=org, canonical_name="Bunny's Waffle Shop", historical_name="Bunny's Waffle Shop",
                                    organization_type="Restaurant", sector="business_and_industry", city="San Francisco",
                                    state_or_region="California", country="United States",
                                    normalization_notes="Use the 1942 directory's restaurant name; no parent or successor is established.")],
                affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerow(("candidate_match", ARMY_ALBERT, "accepted", EXACT, bundle["reviewer"], VERSION))
