"""Reproduce the first reviewed cases on printed index page 179."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1088_opening_bundle import DATE, MATCH

P = "b1089-p179-opening-"
REVIEWER = "Before OSS page 179 opening reviewer"
OUTPUT = ROOT / "research/evidence-page179-gray-graze-greaser-green-opening_batch-1089_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1089_opening.csv"
GRAZE = "70461f4f-6ee5-58eb-b1ac-d75bbc341edf"
GREASER = "2d90eb5d-b54e-59c1-8194-2f938aaff837"
GREEN = "cbb472ac-03f5-5452-8fc6-eab43df4879f"
GREASER_MATCH = (
    "The OSS index and contemporary OSS interview agree in name, initial and second-lieutenant grade. "
    "The protected identity field was compared privately, allowing only a leading zero. "
    "The 1938 roster independently lists the distinctive full indexed name in the West Virginia National Guard."
)
GREEN_MATCH = (
    "The original OSS Personnel Board names Edward J. Green, a lieutenant commander assigned to OSS in "
    "June 1943 and commanding its Bari station in May 1944; the independently compiled OSS filing index "
    "agrees on full indexed name and lieutenant-commander grade. The published Marine casualty of the same "
    "name was a private with a different branch, rank, date of entry and wartime assignment."
)
GRAZE_MATCH = (
    "The distinctive indexed name agrees with the published research transcription of a contemporary "
    "career chronology. The Senate subcommittee report names Stanley Graze in the same War Production Board "
    "and Army officer context. The wartime dates and appointments are not an original personnel-file crosswalk."
)

ARMY = (
    (1, "e0dc144f-f47c-50b4-82fd-64841da4c36c", "Millard L. Gray", 288, "9f8848ed-da26-5a92-a2e2-f3aaff68c175",
     "1945-02-13", "105", 171, None, "The 1945 Army entry is retained as identity evidence only until the OSS entry date is known."),
    (2, "24476ff0-cb4f-5fa2-97ef-99079d68bd5f", "Robert A. Gray", 289, "89c8f9fc-c619-5ce8-80a2-a2277b62c061",
     "1942-04-30", "678", 174, "machine shop and related occupations, not elsewhere classified",
     "Same-name Army or regional leads do not add an independent employer; the residual category does not specify a machine or trade."),
    (14, "914b9ee6-0e0b-5f47-ae13-102f10d78ae6", "Peter Greco", 289, "704d4782-ad69-5c25-83fb-328ccf74d90a",
     "1942-08-04", "678", 174, "machine shop and related occupations, not elsewhere classified",
     "No exact-name press or wartime archival lead independently identifies an employer; do not transfer the finding to the separate Greco listings."),
    (16, "01feab81-7473-5a04-8c91-ac18e668def0", "Albert W. Green", 289, "35ff6dde-a238-52c8-a8ad-4478bc98de0d",
     "1944-04-10", "118", 171, "general industry clerk",
     "Military, trade and name-variant searches did not give an independently corroborated firm or OSS appointment date."),
    (19, "ba497c87-fd65-5d3a-a9c9-44b7ac6aac77", "Carl P. Green", 289, "17509386-260d-5d25-853f-9b0639457e99",
     "1943-12-13", "097", 171, "manager or official, not elsewhere classified",
     "The residual code does not indicate a government employer, specific company, or seniority; no exact-name workplace lead was corroborated."),
    (21, "482dd806-fdf1-5bef-9c03-698ebd3dff3f", "David Green", 289, "446eb55c-7acc-5886-b897-4e89429535d3",
     "1941-03-18", "105", 171, "general office clerk",
     "The protected match distinguishes this common-name filing. No independently dated workplace was identified in name and entry-date discovery."),
    (29, "f6e750ff-2c25-5340-a4cc-265fbd5a5187", "Jack K. Green", 289, "25661bca-0bac-58f0-b1f7-447abf1f244a",
     "1941-12-01", "525", 174, "carpenter",
     "Genealogical leads with this name lack an independent wartime crosswalk and are not used. Code 525 names no firm or employment arrangement."),
    (30, "a7973447-7345-522a-b110-b7813156e061", "James C. Green", 290, "e7fb70ed-2ccb-5b1d-b809-e815b74fd7e1",
     "1942-12-28", "126", 171, "paymaster, payroll clerk or timekeeper",
     "The official category cannot distinguish the three roles; common-name leads lacked matching wartime evidence or an independently dated employer."),
)


def build_bundle():
    sources = [dict(item, key=P + slug, access_date=DATE) for item, slug in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 288–290",
                      locator="Printed PDF p. 179", rights_notes="Protected fields withheld.")
    sources[3].update(locator="Code No. 30, physical PDF pp. 171 and 174")
    sources += [dict(source(P + slug, *metadata), access_date=DATE) for slug, *metadata in (
        ("board", "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full",
         "OSS Personnel Board proceedings: Italy, May 1944", "Office of Strategic Services Personnel Board",
         "Hoover Institution Library & Archives, Stanford University", "1944-05",
         "Millard Preston Goodfellow papers, digital asset 331573; Bari proceedings, printed pp. 44 and 49",
         A),
        ("guard", "https://worldwartwoveterans.org/wp-content/uploads/2020/10/National-Guard-of-the-State-of-West-Virginia-1938-PDF-Book.pdf",
         "Historical Annual, National Guard of the State of West Virginia, 1938", "West Virginia National Guard",
         "Historical roster scan, World War Two Veterans", "1938",
         "Printed pp. 67–68; 201st Infantry, Regimental Headquarters Company, Terra Alta", A),
        ("yellow", "https://www.wilsoncenter.org/sites/default/files/media/documents/publication/Yellow_Notebook_No.2_Translated1.pdf#page=45",
         "Alexander Vassiliev's Yellow Notebook No. 2, translated transcription",
         "Alexander Vassiliev; translation published by the Wilson Center", "Wilson Center Digital Archive",
         None, "Notebook p. 48; translation PDF physical p. 45, named career chronology only", B),
        ("senate", "https://www.scribd.com/document/694985923/1953-Interlocking-Subversion-in-Government-Departments",
         "Interlocking Subversion in Government Departments, Senate subcommittee report",
         "United States Senate Committee on the Judiciary, Subcommittee to Investigate the Administration of the Internal Security Act",
         "United States Government Printing Office; digital reproduction", "1953-07-30",
         "Part 13 summary, printed p. 38; list of wartime posts includes Graze at the War Production Board and in the Army",
         A),
    )]
    organizations = []
    for slug, oid, name, category, sector, notes in (
        ("army-org", "0c4e35ec-7297-5e38-a871-3742b6eac546", "United States Army", "military service", "military",
         "Branch-level record does not assume a specific intervening unit."),
        ("navy", "3960fa8e-a551-56cf-8305-b2b9e4961b9d", "United States Navy", "military service", "military",
         "Regional public relations is a military assignment, not civilian employment."),
        ("guard-org", None, "West Virginia National Guard, 201st Infantry", "state National Guard regiment", "military",
         "The historical roster identifies the Regimental Headquarters Company. The role preserves that unit detail."),
        ("brookings", "e2ef9b04-bb92-5209-8318-ed7ff5b7b067", "Brookings Institution", "research institution",
         "academia_and_research", "Research work is separate from study and concurrent employment reported elsewhere."),
        ("bankers", None, "New York Bankers Association", "banking trade association", "finance_and_banking",
         "The supplied historical organizational name is preserved; no successor or separate banking institution is substituted."),
        ("treasury", "d2e4efe8-b2f7-557b-b653-d3f32d265c2c", "United States Department of the Treasury",
         "federal department", "federal_government", "No bureau or appointment grade is inferred."),
        ("wpb", "92be7d87-ebc8-5b56-b469-380867bdafe1", "War Production Board", "wartime federal agency",
         "federal_government", "Do not merge with the Office of Production Management or infer a transfer date."),
    ):
        organizations.append(dict(key=slug, organization_id=oid, canonical_name=name, historical_name=name,
                                  organization_type=category, sector=sector, country="United States",
                                  normalization_notes=notes))
    # The evidence importer upserts full organization rows. Keep the existing
    # verified metadata when linking these five organizations to new evidence.
    existing_metadata = {
        "army-org": dict(aliases=["U.S. Army"],
                         normalization_notes="Army service is modeled as a military assignment, never as civilian employment."),
        "navy": dict(aliases=["U.S. Navy", "Navy"], active_dates="1794-present",
                     normalization_notes="Existing canonical organization reused; the source wording Navy is preserved on the affiliation."),
        "brookings": dict(city="Washington", state_or_region="District of Columbia", active_dates="1927-present",
                          normalization_notes="Existing organization reused. The contemporary source says Rohrlich was formerly of Brookings "
                                              "but does not state whether the relationship was employment or a fellowship."),
        "treasury": dict(historical_name="Treasury Department", organization_type="federal executive department",
                         aliases=["U.S. Treasury Department", "Office of the General Counsel, Treasury Department"],
                         city="Washington", state_or_region="District of Columbia",
                         normalization_notes="The department and its General Counsel's Office are preserved in the source wording; "
                                             "the assignment is government service, not private employment."),
        "wpb": dict(aliases=["WPB"], organization_type="federal wartime production agency", active_dates="1942-1945",
                    normalization_notes="Government assignment remains separate from private employment."),
    }
    for organization in organizations:
        organization.update(existing_metadata.get(organization["key"], {}))
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, *, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def index(row, box):
        return ref("index", f"Printed PDF p. 179 row {row}, Box {box}", context=True)

    def record(row, pid, name, box, status, match, note, query, count, *, identity="high_confidence", next_action=None, rejected=None):
        action = next_action or f"Compare the original Box {box} folder for a dated employer, earlier posting and OSS entry chronology."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match,
                            research_status=status, manual_review_required=status == "needs_temporal_review" or identity == "probable",
                            archival_review_priority="high", next_action=action))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 179/{row}: "{name}" with OSS and prior employment; {query}.',
                             query_variant_type="exact_variant_period_archival_employment_review",
                             started_at=DATE + "T07:19:00-05:00", completed_at=DATE + "T07:31:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, attempt_number=1,
                             candidate_sources_rejected=int(rejected is not None), rejection_reasons=rejected,
                             research_notes=note, next_action=action, research_agent_version="before-oss-b1089-p179-opening-v1"))

    def add(slug, pid, org, as_found, role, relation, precision, statement, evidence, match, timing, refs,
            *, quality=A, confidence="medium", identity="high_confidence", start=None, end=None,
            basis="temporal_relation_uncertain", immediate=False):
        common = dict(key=P + slug, person_id=pid, source_quality=quality, claim_confidence=confidence,
                      publication_status="published" if confidence in ("high", "confirmed") else "publish_qualified")
        affiliations.append(dict(common, organization_key=org, organization_name_as_found=as_found, role_title=role,
                                 occupation=role if relation == "unknown" else None, relationship_type=relation,
                                 employer_name_status="named" if relation == "employment" else None,
                                 identity_confidence=identity, date_precision=precision, start_date=start, end_date=end,
                                 immediate_pre_oss=immediate, pre_oss_temporal_basis=basis, research_notes=timing))
        claims.append(dict(common, affiliation_key=common["key"],
                           claim_type="immediate_pre_oss_affiliation" if immediate else "occupation" if relation == "unknown" else "other_pre_oss_affiliation",
                           claim_text=statement, evidence_paraphrase=evidence, identity_match_assessment=match,
                           temporal_assessment=timing, match_notes=match, sources=refs))

    for row, pid, name, box, cid, day, code, page, role, note in ARMY:
        if role is not None:
            add(f"army-{row}", pid, None, None, role, "unknown", "Army-entry observation only",
                f"The {day} Army entry records the civilian category: {role}.", f"Army occupation group {code}. {note}",
                MATCH, "The Army entry dates the observation, not an employment interval or the transition to OSS.",
                [ref("army", f"Army entry {day}; protected field withheld"), ref("code", f"Physical PDF p. {page}, group {code}"),
                 ref("tech", context=True), index(row, box)], start=day, end=day)
        record(row, pid, name, box, "occupation_only_found" if role else "needs_temporal_review", MATCH, note,
               f"name and initial variants, military and dated work discovery, Army protected crosswalk and code {code}", 4)

    add("greaser-guard", GREASER, "guard-org", "Headquarters Company, Two Hundred and First Infantry",
        "private first class, Regimental Headquarters Company", "military_assignment", "Observed in 1938 annual",
        "The 1938 West Virginia National Guard annual lists Everett M. Greaser as a private first class in the 201st Infantry's Headquarters Company.",
        "The roster and photograph identify him in the Terra Alta company; the later OSS personnel interview records entry into the Army through the National Guard.",
        GREASER_MATCH, "The annual records one observation; no National Guard enlistment or end date is inferred.",
        [ref("guard"), ref("board", "Printed p. 49, section XX", context=True), index(9, 289)],
        confidence="confirmed", start="1938", basis="documented_prewar")
    add("greaser-army", GREASER, "army-org", "Army", "commissioned Army service", "military_assignment",
        "Commissioned December 1942; OSS assignment dated August 1943",
        "The OSS Personnel Board records Everett M. Greaser's Army commission in December 1942 and assignment to OSS in August 1943.",
        "The entry dates Army service from January 1941 through the National Guard, a commission in December 1942 and OSS assignment in August 1943.",
        GREASER_MATCH, "The official chronology supports the Army as the immediately prior branch, not a specific unit or a break in Army service.",
        [ref("board", "Printed p. 49, section XX"), index(9, 289)],
        confidence="confirmed", start="1942-12", basis="strongly_date_bounded", immediate=True)
    record(9, GREASER, "Everett M. Greaser", 289, "needs_temporal_review", GREASER_MATCH,
           "The 1938 roster and 1944 board establish earlier military affiliations. Later Navy agency notices are outside scope.",
           "protected crosswalk, OSS board at Bari, West Virginia National Guard roster and civilian occupation discovery", 3,
           next_action="Check the Box 289 folder for any pre-mobilization civilian employment and orders specifying the final Army unit.")

    add("green-navy", GREEN, "navy", "Navy", "public relations executive for the Midwestern states",
        "military_assignment", "OSS assignment on June 7, 1943; regional posting dates not given",
        "The OSS Personnel Board says Edward J. Green was the Navy's public relations executive for the Midwestern states before his June 1943 OSS assignment.",
        "The board records a 1940 Naval Reserve commission, active duty from April 1941, and the regional publicity role immediately before OSS.",
        GREEN_MATCH, "The source explicitly identifies the prior role. It gives no date for the start of the public-relations posting.",
        [ref("board", "Printed p. 44, May 16, 1944, section I"), index(22, 289)],
        confidence="high", basis="explicit_immediate", immediate=True)
    add("green-consultant", GREEN, None, None, "industrial relations consultant", "unknown",
        "Civilian life before April 1941; dates not supplied",
        "The OSS Personnel Board describes Edward J. Green's prior civilian work as industrial relations consulting.",
        "The board says his work involved preparing industrial retirement programs; it names no employer or client.",
        GREEN_MATCH, "The activity predates active naval service. The record does not establish self-employment or an employer.",
        [ref("board", "Printed p. 44, section I; civilian work"), index(22, 289)],
        confidence="high", basis="documented_prewar")
    record(22, GREEN, "Edward J. Green", 289, "occupation_only_found", GREEN_MATCH,
           "The board supports a naval predecessor and civilian consulting occupation but no named employer. No service number was present in the OSS index for comparison.",
           "OSS Bari board, Navy public relations and consulting records, naval and casualty namesake checks", 3,
           rejected=("The Moberly Monitor-Index, May 23, 1945, p. 1, lists a Marine private, not the indexed Navy lieutenant commander. "
                     "https://newspaperarchive.com/moberly-monitor-index-may-23-1945-p-1/"),
           next_action="Check Box 289, the naval reserve commission and contemporary professional directories for the civilian employer or business registration.")

    for slug, org, as_found, title, start, end, relation, extra in (
        ("brookings", "brookings", "Brookings Institution", "research assistant", "1938", "1941", "employment", ()),
        ("bankers", "bankers", "New York Bankers Association", "director of research", "1940", "1941", "employment", ()),
        ("treasury", "treasury", "treasury department", None, "1941", "1942", "government_assignment", ()),
        ("wpb", "wpb", "War Production Board", "economist", "1942", "1943", "government_assignment",
         (ref("senate", "Printed p. 38 names the War Production Board and Army service, not the exact dates or role"),)),
    ):
        role_text = f" as {title}" if title else ""
        add(f"graze-{slug}", GRAZE, org, as_found, title, relation, "Years reported by the notebook; concurrent roles",
            f"A wartime career chronology preserved in Vassiliev's notebooks places Stanley Graze at the {as_found}{role_text} in {start}–{end}.",
            "The translated notes give year ranges and distinguish the concurrent institutions. The original appointment record has not been checked.",
            GRAZE_MATCH, "An earlier documented lead; overlaps do not establish which affiliation was last or when an OSS attachment began.",
            [ref("yellow"), *extra, index(7, 289)], quality=B, identity="probable", start=start, end=end,
            basis="temporal_relation_uncertain" if slug == "wpb" else "documented_prewar")
    record(7, GRAZE, "Stanley Graze", 289, "needs_temporal_review", GRAZE_MATCH,
           "Retain four qualified findings; do not infer that overlapping institutions were sequential. The translation's 'NY College' teaching lead lacks precise institutional identification.",
           "named archival notebooks, Senate government report, Brookings, banking association, Treasury and War Production Board searches", 4,
           identity="probable", next_action="Check the Box 289 dossier and each named institution's original personnel records. Confirm exact OSS entry and the full name of the reported teaching institution.")
    return dict(bundle_version="batch-1089-page179-opening-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row in ARMY:
            writer.writerow(("candidate_match", row[4], "accepted", MATCH, REVIEWER, "army-page179-opening-v1"))
