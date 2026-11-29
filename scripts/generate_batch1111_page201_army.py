"""Record p. 201 Army dispositions and Heintzelman's documented earlier roles."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1108_page198_opening import DATE
from scripts.generate_batch1110_page200_army import build as prior_army

P = "b1111-p201-army-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page201-army_batch-1111_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1111_page201.csv"
HUBER = "1a2a284a-2446-5e7e-8f26-8a98e9d5f9fe"
HUBER_CANDIDATE = "de0eade7-8c9a-594d-a913-3de330266cc4"
B = "B_authoritative_institutional"
C = "C_reputable_contemporary_or_scholarly"
EXACT = "The full indexed name and a nonshared protected field agree with the Army record."
TEACHER = "Secondary-school teacher or principal"
TIMING = "The Army form dates this civilian classification but does not supply an individual OSS appointment date."
HUBER_ID = ("The indexed form Heintzleman and the Army form Heintzelman differ by an adjacent letter "
            "transposition and agree on the distinctive given name, initial and nonshared protected field. "
            "The period Dartmouth roster confirms Huber H. Heintzelman in the Army, and two biographical "
            "sources give the full name Huber Henry Heintzelman and explicitly identify his subsequent OSS service.")

TEACHERS = (
    (31, "13b40b8a-5bf7-5bb3-96db-edc939de0e7b", "Bert M. Heideman",
     "8313bb25-1f58-5358-a12e-1aa7977aed1f", "1944-01-22",
     "The Michigan Manual documents a same-named 1961–62 delegate, not an earlier school. An obituary for a person born in 1940 cannot identify the 1944 Army entrant."),
    (38, "8f19b985-79ff-5171-a972-1aac02cb8744", "George M. Hein",
     "f27f13d7-5a62-59e5-9ffb-7e704d524067", "1942-07-18",
     "The matching reserve card identifies the occupation group but neither an institution nor the teacher/principal distinction. Institutional and period-directory discovery did not establish a named school."),
)

HELD = (
    (3, "0b6f8c1b-b17f-59f1-979c-ae9cd147f884", "Richard C. Hecker",
     "high_confidence", "requires_archival_review", "accepted",
     ("792fbd2e-2083-5b25-9475-258dd3938f68", "f3fe6670-3cfd-58cc-b438-2e780af0de56"),
     "The two printed rows agree on name and protected field; one includes Pfc. The two crosswalk candidates refer to the same September 1942 Army entry. Code 992 predates the applicable 1943 instruction checked here, so a student or employment claim is withheld."),
    (20, "442e4a14-95ea-5164-86ff-16883683d7ca", "Herman A. Heesmath",
     "probable", "needs_identity_review", "probable", ("077ea1d4-36df-573d-8692-e947736df671",),
     "The Army spells the surname Heemsath. The given name, initial and protected field agree, but no independent filing bridge confirms the hypothesized transposition. No coded occupation is assigned."),
    (28, "59c5bac3-8a8e-51e3-ae96-cc5a911511f9", "Charles L. Heichlinger",
     "high_confidence", "requires_archival_review", "accepted", ("5919165c-87da-506c-ae07-04bc187e43dd",),
     "The December 1942 reserve card gives code 478. The nearby machine-shop class in the verified table uses 6-78 and 8-78, not 4-78. The Columbia lab roster puts a Charles Heichlinger there in 1946–55 only; it does not establish a prior job."),
    (33, "8abc77f6-c95d-568e-a208-fe98f06b824c", "Edward W. Heil",
     "conflicting", "conflicting_sources", "rejected", ("aebabb69-85ec-5e2b-96c7-526f756ecdd9",),
     "The Army record under the same protected field has a substantively different name. Do not assign that entry's civilian code or substitute a similarly named casualty or veteran."),
)

NONHITS = (
    (2, "c350512b-36c2-5fd5-8bcc-e3f3a6b7af62", "Melvin L. Hecker",
     "The exact protected comparison produced no candidate. The adjacent blank-identifier Melvin L. Hecker filing remains a possible variant, not a confirmed duplicate."),
    (23, "471c68f4-f7c1-58c7-ba11-1619c4bfa40b", "Walter E. Hegel",
     "The protected comparison yielded no Army candidate. Exact-name and Walter Ernst/Earnst Hegel variants did not identify a prior job or connect a genealogy lead to this filing."),
    (25, "68056bfa-6226-5649-9716-6d0da729b532", "Grant M. Hegranes",
     "The protected comparison yielded no Army candidate. Search variants with or without the middle initial produced local and military leads without a verified wartime identifier and prior role."),
    (30, "13eb2c97-605c-5092-9353-ce26ae4f1385", "Frank F. Heide Jr.",
     "The protected comparison yielded no Army candidate. The suffix and full initials do not securely agree with the military or newspaper namesakes. Keep the Jr. suffix as printed."),
    (41, "f12eb329-09eb-51cc-91dc-a2fcb56353a8", "Ralph W. Heine",
     "The protected comparison yielded no Army candidate. Same-surname press and veterans listings lack another identifier and an attributable pre-OSS role."),
)


def build():
    base, _ = prior_army()
    sources = [dict(s, key=P+k) for s, k in zip(base["sources"], ("index", "army", "tech", "codes"), strict=True)]
    sources[0].update(locator="Printed p. 201, Boxes 323–325", archival_identifier="RG 226, Entry A1-224, Boxes 323–325",
                      rights_notes="Original spellings and the two Richard C. Hecker filings are separately preserved.")
    sources[3].update(locator="Physical p. 171, printed X (0-31), and p. 174, printed XVI (industrial prefixes)")
    extra = (
        ("war", "https://archive.dartmouthalumnimagazine.com/article/1943/10/1/dartmouth-war-directory",
         "Dartmouth War Directory", None, "Dartmouth Alumni Magazine", "1943-10",
         "Class of 1945, Heintzelman, Huber H., AUS designation", C),
        ("memorial", "https://archive.dartmouthalumnimagazine.com/article/1999/11/1/deaths",
         "Deaths", None, "Dartmouth Alumni Magazine", "1999-11",
         "Class of 1945, Huber Henry Heintzelman, college–Army–OSS chronology", B),
        ("post", "https://www.washingtonpost.com/archive/local/1999/05/07/obituaries/81f09872-da0b-4387-92be-a4a7f1efdada/",
         "Obituaries: Huber Henry Heintzelman", None, "The Washington Post", "1999-05",
         "Huber Henry Heintzelman entry, earlier student and Army service", C),
        ("michigan", "https://www.legislature.mi.gov/documents/2003-2004/michiganmanual/2003-MM-P0029-P0038.pdf",
         "Michigan Manual: Constitutional Conventions", None, "Michigan Legislature", "2003–2004",
         "Printed p. 35, 1961–62 delegate Bert M. Heideman; later observation", A),
        ("columbia", "https://www.columbia.edu/~fdc/brennan/index.html",
         "The IBM Watson Laboratory at Columbia University", None, "Columbia University, hosted historical roster",
         None, "Personnel roster, Charles Heichlinger (1946–55); later lead only", B),
    )
    sources.extend(dict(source(P+k, url, title, who, publisher, date, loc, quality), access_date=DATE)
                   for k, url, title, who, publisher, date, loc, quality in extra)
    people, attempts, affiliations, claims, decisions = [], [], [], [], []

    def ref(key, loc=None, support="context_only"):
        return dict(source_key=P+key, locator_override=loc, support_type=support)

    def box(row):
        return 323 if row < 7 else 324 if row < 36 else 325

    def index(row):
        return ref("index", f"Printed p. 201/{'3–4' if row == 3 else row}, Box {box(row)}")

    def review(row, pid, name, identity, status, summary, note, refs, rejected=0, **extra):
        action = f"Examine Box {box(row)} for a dated employment, service, or onboarding record."
        if row == 44:
            action = "Compare Box 325 with Dartmouth and Army records for the exact field artillery unit and OSS detail date."
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=summary, research_status=status,
                           manual_review_required=True, archival_review_priority="high" if status != "occupation_only_found" else "medium",
                           next_action=action, **extra))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 201/{row}: "{name}"; exact or variant Army and period career search.',
                             query_variant_type="page201_army_and_period_comparison", attempt_number=1,
                             started_at=DATE+"T18:10:00-05:00", completed_at=DATE+"T18:14:00-05:00",
                             outcome="source_reviewed", sources_reviewed=len(refs), candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None, research_notes=note, next_action=action,
                             research_agent_version=VERSION))

    def claim(key, pid, kind, text, note, identity, timing, refs, *, aff=None, quality=A,
              confidence="high", publication="published"):
        claims.append(dict(key=P+key, person_id=pid, affiliation_key=aff, claim_type=kind, claim_text=text,
                           evidence_paraphrase=note, identity_match_assessment=identity, temporal_assessment=timing,
                           source_quality=quality, claim_confidence=confidence, publication_status=publication,
                           match_notes=identity, sources=refs))

    for row, pid, name, cid, date, note in TEACHERS:
        refs = [index(row), ref("army", f"Army entry {date}, protected-field comparison", "supports"),
                ref("tech", "Army and reserve card layouts, civilian classification field"),
                ref("codes", "Physical p. 171, printed X; code 0-31", "supports")]
        if row == 31:
            refs.append(ref("michigan"))
        review(row, pid, name, "high_confidence", "occupation_only_found", EXACT, note, refs, int(row == 31))
        key = P+f"occupation-{row}"
        affiliations.append(dict(key=key, person_id=pid, relationship_type="unknown", role_title=TEACHER,
                                 occupation=TEACHER, start_date=date, end_date=date,
                                 date_precision="Civilian group recorded on one dated Army form; not an employment interval",
                                 pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence="high_confidence",
                                 source_quality=A, claim_confidence="high", publication_status="publish_qualified",
                                 research_notes=TIMING))
        claim(f"claim-{row}", pid, "occupation", f"The {date} Army entry classifies the civilian occupation as secondary-school teaching or school principal.",
              "The written category names no institution and does not distinguish the two roles.", EXACT, TIMING, refs,
              aff=key, publication="publish_qualified")
        decisions.append((cid, "accepted", EXACT))

    for row, pid, name, identity, status, disposition, candidates, note in HELD:
        refs = [index(row), ref("army", "Private protected-field comparison", "contradicts" if row == 33 else "context_only")]
        if row == 3:
            refs.append(ref("tech", "Physical pp. 44–46 and 65; dated student-code guidance"))
        if row == 28:
            refs += [ref("codes", "Physical p. 174, printed XVI, adjacent industrial groups"), ref("columbia")]
        summary = EXACT if disposition == "accepted" else note
        conf, pub = {"accepted": ("high", "published"), "probable": ("low", "withheld_low_confidence"),
                     "rejected": ("conflicting", "conflicting")}[disposition]
        review(row, pid, name, identity, status, summary, note, refs, int(row in (28, 33)))
        claim(f"hold-{row}", pid, "identity", summary, note, summary, "No attributable earlier work established.", refs,
              confidence=conf, publication=pub)
        decisions.extend((cid, disposition, note) for cid in candidates)

    for row, pid, name, note in NONHITS:
        review(row, pid, name, "ambiguous" if row == 2 else "unresolved",
               "needs_identity_review" if row == 2 else "requires_archival_review",
               "No candidate was returned by the exact Army protected-field comparison. This is not proof of nonservice.",
               note, [index(row), ref("army", "Exact comparison; no matching candidate")])

    refs = [index(44), ref("army", "1943 record and private identifier comparison"), ref("war", support="supports"),
            ref("memorial", support="supports"), ref("post", support="supports")]
    student_note = ("Both biographies describe him as a Dartmouth student when he entered the Army. The 1943 war "
                    "directory confirms wartime Army service for the same student cohort. The class year is not used as a graduation date.")
    army_note = ("The 1943 directory identifies Army service, and both later sources place field artillery before OSS. "
                 "They do not identify the artillery unit or explicitly exclude an intervening assignment.")
    review(44, HUBER, "Huber H. Heintzleman / Huber Henry Heintzelman", "high_confidence", "needs_temporal_review",
           HUBER_ID, student_note+" "+army_note, refs,
           name_variants=["Huber H. Heintzelman", "Huber Henry Heintzelman", "H. Henry Heintzelman"])
    for label, role, org, name, relation, note, location in (
        ("college", "Student", "dartmouth", "Dartmouth College", "student", student_note,
         dict(city="Hanover", state_or_region="New Hampshire")),
        ("army", "Field artillery servicemember; unit not named", "army-org", "Army", "military_assignment", army_note, {}),
    ):
        key = P+f"huber-{label}"
        affiliations.append(dict(key=key, person_id=HUBER, organization_key=P+org, organization_name_as_found=name,
                                 role_title=role, relationship_type=relation, date_precision=(
                                     "Before 1943 Army entry; exact enrollment dates unstated" if label == "college"
                                     else "Army service documented by October 1943; artillery interval unstated"),
                                 country="United States" if label == "college" else None,
                                 pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                                 source_quality=B, claim_confidence="high", publication_status="published", research_notes=note,
                                 **location))
        claim(f"huber-{label}-claim", HUBER, "other_pre_oss_affiliation",
              "Huber Henry Heintzelman was studying at Dartmouth when he entered the Army."
              if label == "college" else "Huber Henry Heintzelman served in Army field artillery before OSS.",
              note, HUBER_ID, note, refs, aff=key, quality=B)
    decisions.append((HUBER_CANDIDATE, "accepted", HUBER_ID))
    organizations = [
        dict(key=P+"dartmouth", organization_id="1eeeba17-5aa9-51b5-bc38-bc3430cae0ef", canonical_name="Dartmouth College",
             historical_name="Dartmouth College", aliases=["Dartmouth"], organization_type="university",
             sector="academia_and_research", city="Hanover", state_or_region="New Hampshire", country="United States",
             normalization_notes="Student status is modeled separately from employment."),
        dict(key=P+"army-org", organization_id="24cec6d5-c3cc-5dc4-b8c9-10ef805535e9", canonical_name="United States Army",
             historical_name="United States Army", aliases=["U.S. Army", "Army of the United States"],
             organization_type="military branch", sector="military", country="United States",
             normalization_notes="Military assignment remains distinct from civilian employment."),
    ]
    return dict(bundle_version=VERSION, reviewer="Before OSS page 201 crosswalk reviewer", sources=sources,
                organizations=organizations, affiliations=affiliations, claims=claims, person_updates=people,
                research_attempts=attempts), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, verdict, rationale, bundle["reviewer"], VERSION)
                         for cid, verdict, rationale in decisions)
