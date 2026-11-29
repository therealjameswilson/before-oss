"""Reproduce 13 initial research dispositions on printed index page 183."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE, MATCH

P = "b1093-p183-open-"
REVIEWER = "Before OSS page 183 opening reviewer"
OUTPUT = ROOT / "research/evidence-page183-gro-through-grothe-opening_batch-1093_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1093_opening.csv"
HARRY = "847a7fa2-8d00-5967-a71e-9f331d0a365b"
GRODEK = "d3a6ebbe-32f5-54c3-9ef6-21f71893d798"
KURT = "a22ad106-7eea-50ec-bb74-2d39516263d3"
SUFFIX_MATCH = ("The nonshared protected field and the given name, middle initial and surname agree in the Army entry. "
                "The military rendering does not give the indexed Jr. suffix; the original filed suffix is not dropped or generalized to other records.")
HARRY_MATCH = ("The Army entry matches the given name, surname and W initial plus the nonshared protected field. "
               "It does not match the separately printed A-initial Grossglaus filing. The later public court record is context only.")

ARMY = (
    (1, "6c6d52cc-f26a-5da4-ad26-7ae612809403", "Joseph Gro", 295, "f8125c20-025d-53a6-92ec-529d1e450edf", "1942-11-09", "653", 173, "chemical products production, not elsewhere classified", "chemical industry and prior jobs"),
    (3, "fe40c617-ee4e-567e-8450-5630af26d72c", "Pasquale P. Groccia", 295, "10897788-4941-54f8-b178-f8d1e5e71060", "1942-10-23", "732", 174, "construction occupations, not elsewhere classified", "construction work and military personnel board"),
    (5, GRODEK, "Alexander A. Grodek Jr.", 295, "ccdbce84-040d-590c-8047-5ef4fbdd8eb3", "1942-02-10", "768", 174, "packing, labeling, bottling, or related work", "suffix variant, packing and earlier workplaces"),
    (11, "463e4646-3dad-5143-bd02-32997ed406c9", "Charles H. Groff", 295, "e439aa59-e8ea-547d-beda-f7d2a65b1ecf", "1942-08-04", "677", 174, "metal filing, grinding, buffing, or polishing", "metal trades and wartime employment"),
    (14, "9e937bf6-af85-528d-8e79-d0c88c367a0d", "Seymour Gromer", 296, "515fa336-7685-5079-8fb8-1d751b5b3d2d", "1943-09-07", "992", 304, "student", "school, college and earlier roles"),
    (19, "cbec547d-0849-507c-b2ea-6518931681f7", "Harold C. Groseclose", 296, "800ccfa3-2a5a-59b1-890d-c9ddd46d39d3", "1942-12-15", "098", 171, "managerial or official occupations, not elsewhere classified", "management and wartime earlier civilian work"),
    (21, "7adba476-c1ff-5e70-be8c-c22627824b82", "Champlin W. Gross", 296, "e07e73d8-2e1d-5a6d-95bd-ebe4fc05df2f", "1942-05-08", "006", 170, "author, editor, or reporter", "journalism, writing and period publications"),
    (25, "064e3059-f6ee-5443-8283-edea3f142679", "Milton D. Gross", 296, "0132e4d9-2dfc-5115-b76a-44893341c7b2", "1942-08-31", "992", 304, "student", "student status and school or college directories"),
    (27, "e2202f3e-cdc8-56b8-acd1-8f5a66d71d7f", "William B. Gross", 296, "1fef2891-6d25-5096-bb56-083dfdb0e1e9", "1942-08-14", "549", 174, "transportation occupations, not elsewhere classified", "transport employment and wartime rosters"),
    (28, HARRY, "Harry W. Grossglaus", 296, "b701a63d-3a46-5b5e-89d8-71e169eb567f", "1943-10-11", "266", 172, "police officer or detective in public service", "police, period elections and earlier posting"),
    (35, "a8b79a1f-1efc-5ce4-8005-b92828a927ae", "Louis J. Grosso", 297, "b0bd7894-7b5b-5c24-aad2-261975ebfc59", "1942-12-14", "776", 175, "inspector, not elsewhere classified", "inspection work and official wartime Army context"),
    (37, "a4076c7b-2608-5109-aadf-54e118d8a06d", "Harry Grothe", 297, "95158306-c27f-571e-ab58-da5adde87bea", "1941-10-24", "118", 171, "general industry clerk", "clerical, industrial and earlier employment"),
)


def build_bundle():
    sources = [dict(item, key=P + key, access_date=DATE) for item, key in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 295–297", locator="Printed PDF p. 183",
                      rights_notes="Indexed fields visually inspected; protected service fields withheld.")
    sources[3].update(locator="Code No. 30, physical PDF pp. 170–175 and 304")
    sources.extend(dict(item, access_date=DATE) for item in (
        source(P + "ohio", "https://law.counselstack.com/opinion/grossglaus-v-board-of-elections-ohioctapp-1949",
               "Grossglaus v. Board of Elections, 85 Ohio App. 134", "Court of Appeals of Ohio", "Ohio Appellate Reports; public reproduction",
               "1949", "Appellee identification and Stark County election; postwar context only", A),
        source(P + "db", "https://www.deutsche-biographie.de/dbo058178.html", "Grossmann, Kurt Richard",
               None, "Deutsche Biographie", None, "Name variants and biography; April 1943 World Jewish Congress position and older work", B),
    ))
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, *, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def index(row, box):
        return ref("index", f"Printed PDF p. 183 row {row}, Box {box}", context=True)

    def record(row, pid, name, box, identity, status, match, query, note, count, action=None):
        action = action or f"Compare the Box {box} folder with original earlier applications, workplace details and appointment dates."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                            archival_review_priority="high", manual_review_required=identity != "high_confidence", next_action=action))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 183/{row}: "{name}"; {query}.', query_variant_type="institutional_period_archive_earlier_work_review",
                             attempt_number=1, started_at=DATE + "T09:24:00-05:00", completed_at=DATE + "T09:34:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, research_notes=note, next_action=action,
                             research_agent_version="before-oss-b1093-p183-open-v1"))

    for row, pid, name, box, _, date, code, page, role, detail in ARMY:
        identity = SUFFIX_MATCH if pid == GRODEK else HARRY_MATCH if pid == HARRY else MATCH
        student = code == "992"
        wording = "No school, degree, or dates of study are established." if student else "The record gives a category, not an employing organization or exact job duties."
        if pid == HARRY:
            wording += " A 1949 Stark County case cannot supply a department for the 1943 Army observation. The adjacent A-initial filing remains separate."
        if row == 21:
            wording += " No newspaper, publisher or salaried role is named."
        timing = "This date identifies the Army-entry observation, not the duration of civilian work or study or the OSS appointment."
        key = P + f"army-{row}"
        common = dict(key=key, person_id=pid, source_quality=A, claim_confidence="medium", publication_status="publish_qualified")
        affiliations.append(dict(common, identity_confidence="high_confidence", role_title=role, occupation=None if student else role,
                                 relationship_type="student" if student else "unknown", start_date=date, end_date=date,
                                 date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain", research_notes=timing))
        refs = [ref("army", f"Army entry {date}; protected field withheld"), ref("code", f"Physical PDF p. {page}, group {code}"),
                ref("tech", context=True), index(row, box)]
        if pid == HARRY:
            refs.append(ref("ohio", context=True))
        claims.append(dict(common, affiliation_key=key, claim_type="occupation", claim_text=f"The {date} Army entry records the civilian category: {role}.",
                           evidence_paraphrase=f"Army occupation group {code}. {wording}", identity_match_assessment=identity, match_notes=identity,
                           temporal_assessment=timing, sources=refs))
        record(row, pid, name, box, "high_confidence", "occupation_only_found", identity,
               f"exact or initial/suffix variants, WWII and OSS records, {detail}, and private Army concordance", wording, len(refs))

    kurt_match = ("The scholarly biography documents a plausible Kurt Richard Grossmann lead, but the OSS index has one final n, "
                  "supplies no middle name or protected number, and lacks another link to that person's wartime file.")
    claims.append(dict(key=P + "grossmann-lead", person_id=KURT, source_quality=B, claim_confidence="low", publication_status="withheld_low_confidence",
                       claim_type="identity", claim_text="The writer Kurt Richard Grossmann is an identity candidate, not a settled match.",
                       evidence_paraphrase="The scholarly biography documents his journalism, earlier banking, and 1943 work for the World Jewish Congress. That chronology does not prove the identity of the loosely matching OSS filing.",
                       identity_match_assessment=kurt_match, match_notes=kurt_match,
                       temporal_assessment="No direct evidence dates an OSS affiliation or establishes a sequence for the indexed person.", sources=[ref("db"), index(32, 296)]))
    record(32, KURT, "Kurt Grossman", 296, "ambiguous", "needs_identity_review", kurt_match,
           "Grossman/Grossmann and Großmann variants; wartime U.S., émigré archives, press, and wartime roles",
           "Retain the scholarly archival biography as a private lead. Do not assign its jobs, dates, or name variants to the indexed person yet.", 2,
           "Compare the Box 296 file and dated World Jewish Congress or émigré correspondence for an independent name/identity and OSS bridge.")

    return dict(bundle_version="batch-1093-p183-open-v1", reviewer=REVIEWER, sources=sources, organizations=[], affiliations=affiliations,
                claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", candidate, "accepted", SUFFIX_MATCH if pid == GRODEK else HARRY_MATCH if pid == HARRY else MATCH, REVIEWER, 1)
                         for _, pid, _, _, candidate, *_ in ARMY)
