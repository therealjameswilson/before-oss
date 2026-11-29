"""Reviewed Army-date and civilian-role comparisons for page 193."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE
from scripts.generate_batch1097_page187_opening import C

P = "b1103-p193-army-"
VERSION = "before-oss-b1103-p193-army-v1"
REVIEWER = "Before OSS page 193 Army comparisons reviewer"
OUTPUT = ROOT / "research/evidence-page193-army_batch-1103_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1103_page193.csv"

ROWS = """1|64a3ba40-871c-57e1-a6f0-890fc07759cf|Lewis W. Hanson|312|2b5a725b-aa58-5a2a-ab09-49766365dac4|1942-07-20|702|174|automobile manufacturing occupation, not elsewhere classified|The general category does not identify a manufacturer, plant, vehicle model or individual job.
2|08e89c71-5fa5-51d9-878e-86cfd0f00487|Ellery M. Hanst|312|ff390c8d-d569-5f20-b596-8a147d9f316d|1942-09-02|735|174|route worker|The 7–35 group identifies route work, not a particular route, product, city or employer.
4|aaca52a2-3164-5e18-a45d-6f2907f2a51d|Robert J. Hanville|312|348ac113-daff-58a3-9f0d-c0ca6482dcf8|1941-03-17|017|170|electrical engineer|The pre-OSS-dated observation does not name the firm, employer or technical specialty. A different middle initial in civilian material is not treated as a correction.
9|9c27a266-4b9b-5953-a57e-ece22b58eae0|Noordin Harahap|312|5ca259c8-37ad-57ef-ac20-a341de45c2ef|1942-09-01|993|||The identity bridge is strong. Code 993 was not safely interpreted; do not infer no employment, interpreter duties, nationality or another affiliation from it.
16|27c6e86c-7d7e-54d8-beb1-ac38caedd19e|George W. Harden|312|e4101ad3-fe1f-53e3-964a-024b27bfcd82|1943-04-20|737|174|teamster|The group includes 7–37. It neither identifies a carrier nor proves membership in a union or a vehicle type.
17|ce62ded8-e71b-5147-b5f7-8ce762ec1155|Onus J. Harden|312|8d65eb5d-c741-53c1-bebb-4b089bc38d1e|1942-04-14|226|172|cook, except private household|The group excludes private-family work; it names no restaurant, institution, contractor or prior military duty.
21|7fe876c3-32cb-5da0-9597-aebbb54d5aee|Donald W. Hardesty|313|87e6193e-bed7-539c-90b4-cd925ea59b04|1943-03-12|957|174|laundering, cleaning, dyeing or pressing occupation|The grouped classification does not distinguish tasks or name a laundry, dry cleaner, or workplace.
22|2535dc4e-0ada-5d54-b68d-4a86d3577edd|Allan R. Hardie|313|de73985b-3dc8-5029-9f45-f5c70b74719c|1943-02-01|002|170|actor|No production, medium, theatre, studio or employer is identified. Other Hardie theatre references do not supply identity corroboration.
36|1329821e-089c-52ef-a37f-ec28d5d3a764|George D. Hardy|313|0c71d6b6-daeb-590a-bcdb-d5675414538a|1943-10-26|064|171|surveyor|The record does not identify a public agency, survey firm, worksite or specialty.
43|ae84276c-9f73-5ba0-85a3-31b5befd8a6d|Arthur M. Haried|313|17a31207-28e9-513c-9ae3-d34f6731acf3|1943-07-12|002|170|actor|No production, company or theatre is named. The code does not establish a link to other Harieds or to a particular arts institution.
45|3c3f03c2-228b-59a4-914e-bf6b3e1a8212|Alexander Haritakis|313|fee03208-7044-57d2-ae0b-b1982ade0eb5,f47e3164-a634-55f4-8d7b-e3f9cddb5972|1942-06-25|306|172|general farmer|Both Army entries agree on the comparison fields, date and classification; they are not independent observations. Neither identifies a farm, a crop, ownership, or an employer."""

CARL = "9501b71c-33dc-53e5-ae6d-2df7df520f2e"
PHILIP = "c4fb6233-73f2-5c2e-b3c3-9be220813ac0"
HARBURG = "340b6df5-36cf-53fe-a932-8b6e2a689a0c"
HARE = "1ba6dfcf-025f-5cb3-b2af-d85d8c0f0b8e"
CARL_MATCH = (
    "The indexed Carl H. Happersberge omits the final r found in Carl H. Happersberger's Army record on the same "
    "nonshared protected field. The rare name and 1943 military entry are corroborated by the trade proceedings; "
    "the published obituary independently uses the H initial and identifies WWII Army service."
)
CARL_TIME = (
    "The proceedings date the hire to July 1936, describe entry into the armed forces in 1943, and report a return "
    "to Von Duprin in December 1945. This supports the last identified civilian employer before military service. "
    "It does not give an exact departure date or establish the immediate predecessor to OSS."
)
PHILIP_MATCH = (
    "The index gives Phillip N. Hardinger. The protected field agrees with Philip N. Hardinger's Army entry. "
    "The February 1943 newspaper matches Philip N. Hardinger to Army service in the month of the dated entry, "
    "and an OSS roster compilation separately corroborates his initials and surname."
)
PHILIP_STUDY_TIME = (
    "A February 23, 1943 article already describes this schooling as prior attendance while he was in the Army. "
    "The exact dates of enrollment, degree status, and date of OSS entry are not established."
)
ARMY_TIME = (
    "The occupation is an observation from the dated Army record, not an employer or a documented job interval. "
    "It does not by itself establish what immediately preceded OSS."
)


def build():
    sources = [dict(item, key=P + slug, access_date=DATE)
               for item, slug in zip(official(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(locator="Printed p. 193; visually checked originals, names, ranks and boxes",
                      archival_identifier="RG 226, Entry A1-224, Boxes 312–313")
    sources[3].update(locator="Physical PDF pp. 170–172 and 174; visually checked civilian occupation categories")

    def src(slug, url, title, maker, repo, date, locus, quality, **attrs):
        return dict(source(P + slug, url, title, maker, repo, date, locus, quality), access_date=DATE, **attrs)

    sources.extend((
        src("plant", "https://files.eric.ed.gov/fulltext/ED073560.pdf#page=166",
            "Minutes 1972, Association of Physical Plant Administrators Annual Meeting",
            "Association of Physical Plant Administrators", "ERIC, U.S. Department of Education", "1972",
            "ED073560, physical PDF p. 166, session 8, Carl Happersberger's biographical note", B),
        src("trade-ad", "https://www.usmodernist.org/AM/AM-1934-11.pdf",
            "Von Duprin advertisement, Architecture, November 1934", "Vonnegut Hardware Company",
            "Architecture, via USModernist", "1934-11", "Printed p. 22; period company and product name", C),
        src("indy-obit", "https://www.legacy.com/us/obituaries/indystar/name/carl-happersberger-obituary?id=48623125",
            "Carl Happersberger obituary", "The Indianapolis Star", "The Indianapolis Star, via Legacy", "2007-12-13",
            "Opening career notice; Army and employment corroboration, not a precise separation date", C),
        src("iowan", "https://dailyiowan.lib.uiowa.edu/DI/1943/di1943-02-23.pdf#page=3",
            "The Daily Iowan, February 23, 1943", "The Daily Iowan", "University of Iowa Libraries",
            "1943-02-23", "Printed p. 3, Hardinger social notice; Army and university attendance only", C),
        src("og", "https://ossog.info/personnel.html", "OSS Operational Groups: Personnel",
            "Office of Strategic Services Operational Groups memorial website", "OSS Operational Groups",
            None, "Personnel roll; Alexander Haritakis and P. N. Hardinger; wartime identity context",
            "D_correlative_or_secondary"),
    ))
    orgs = [
        dict(key=P + "vonduprin", canonical_name="Vonnegut Hardware Company (Von Duprin Division)",
             historical_name="Von Duprin Division of Vonnegut Hardware Company", organization_type="division",
             sector="business_and_industry", city="Indianapolis", state_or_region="Indiana", country="United States",
             aliases=["Von Duprin Division", "Von Duprin Division of Vannegut Hardware Company"],
             normalization_notes="Period trade material gives Vonnegut. The 1972 proceedings print Vannegut. Keep the historical division distinct from later Von Duprin, Inc. and modern successors."),
        dict(key=P + "iowa", organization_id="bf2c3129-5b48-5074-a238-6a7ba46502e4",
             canonical_name="University of Iowa", historical_name="State University of Iowa",
             aliases=["University of Iowa", "University of Iowa Dental School"], organization_type="university",
             sector="academia_and_research", city="Iowa City", state_or_region="Iowa", country="United States",
             normalization_notes="The historical institutional name and the dental-school name are retained; student status is not employment."),
        dict(key=P + "pitt", organization_id="5122f792-21b7-5a1f-9aee-db92c58f1dc7",
             canonical_name="University of Pittsburgh", historical_name="University of Pittsburgh",
             aliases=["University of Pittsburg", "Pitt"], organization_type="university",
             sector="academia_and_research", city="Pittsburgh", state_or_region="Pennsylvania", country="United States",
             normalization_notes="The contemporary sources use Pitt and University of Pittsburgh. Student and dental-fraternity status are not counted as employment."),
    ]
    people, affiliations, claims, attempts, decisions = [], [], [], [], []

    def ref(slug, locator=None, support="supports"):
        return dict(source_key=P + slug, locator_override=locator, support_type=support)

    def filing(row, box):
        return ref("index", f"Printed p. 193, row {row}, Box {box}; protected field withheld", "context_only")

    def links(row, box, date):
        return [filing(row, box), ref("army", f"{date} Army entry; protected field withheld"),
                ref("tech", "Army entry date and civilian occupation field definitions", "context_only")]

    def claim(pid, slug, kind, sentence, evidence, match, timing, quality, confidence, status, refs, aff=None):
        claims.append(dict(key=P + slug, person_id=pid, affiliation_key=aff, claim_type=kind,
                           claim_text=sentence, evidence_paraphrase=evidence, match_notes=match,
                           identity_match_assessment=match, temporal_assessment=timing, source_quality=quality,
                           claim_confidence=confidence, publication_status=status, sources=refs))

    def role(pid, slug, relationship, title, sentence, evidence, match, timing, refs, *,
             precision, confidence="medium", quality=A, basis="temporal_relation_uncertain",
             start=None, end=None, employer=None, org=None, occupation=None, last=False):
        k = P + slug
        status = "published" if confidence == "high" else "publish_qualified"
        affiliations.append(dict(key=k, person_id=pid, organization_key=P + org if org else None,
                                 organization_name_as_found=employer, relationship_type=relationship,
                                 employer_name_status="named" if relationship == "employment" else None,
                                 role_title=title, occupation=occupation, start_date=start, end_date=end, date_precision=precision,
                                 immediate_pre_oss=False, last_civilian_pre_service=last,
                                 pre_oss_temporal_basis=basis, identity_confidence="high_confidence", claim_confidence=confidence,
                                 source_quality=quality, publication_status=status, research_notes=timing))
        kind = "last_civilian_pre_service" if last else "occupation" if relationship == "unknown" else "other_pre_oss_affiliation"
        claim(pid, slug, kind, sentence, evidence, match, timing, quality, confidence, status, refs, k)

    def record(row, pid, name, box, status, identity, match, query, reviewed, note, action=None, **extra):
        action = action or f"Review Box {box} for dated prior roles, employer records and the first OSS assignment."
        people.append(dict(person_id=pid, research_status=status, identity_status=identity, identity_evidence=match,
                           manual_review_required=status != "occupation_only_found",
                           archival_review_priority="high", next_action=action, **extra))
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 193/{row}, Box {box}, "{name}": {query}.',
                             query_variant_type="official_army_and_civilian_role_comparison",
                             started_at=DATE + "T13:55:00-05:00", completed_at=DATE + "T13:59:00-05:00",
                             outcome="source_reviewed", sources_reviewed=reviewed, research_notes=note, next_action=action,
                             candidate_sources_rejected=int(pid == HARE), rejection_reasons=note if pid == HARE else None,
                             attempt_number=1, research_agent_version=VERSION))

    for line in ROWS.splitlines():
        row, pid, name, box, candidate_ids, date, code, page, occupation, note = line.split("|")
        match = "The printed name agrees with an official Army entry on the nonshared protected field."
        refs = links(row, box, date)
        if row == "45":
            match = (
                "The unusual full name and nonshared protected field agree. Two Army entries agree on date, grade "
                "and civilian code. An OSS roster independently names Alexander Haritakis."
            )
            refs.append(ref("og", "Personnel roll; Alexander Haritakis, wartime context only", "context_only"))
        decisions.extend((cid, "accepted", match) for cid in candidate_ids.split(","))
        if occupation:
            refs.append(ref("code", f"Physical PDF p. {page}, civilian category {code}"))
            role(pid, f"code-{row}", "unknown", occupation,
                 f"The {date} Army entry records the civilian category {occupation}.", note,
                 match, ARMY_TIME, refs, occupation=occupation, start=date, end=date, precision="Army-entry observation only")
        else:
            claim(pid, f"army-identity-{row}", "identity", f"The filing matches an Army record dated {date}.",
                  note, match, "Identity-only comparison; no pre-OSS employer or occupation established.",
                  A, "high", "published", refs)
        record(row, pid, name, box, "occupation_only_found" if occupation else "requires_archival_review",
               "high_confidence", match, "protected-field Army comparison, civilian code reading and period employment discovery",
               len(refs), note)

    decisions.append(("775c42cc-e725-5fcd-9b9a-517aacad0f8a", "accepted", CARL_MATCH))
    refs = [*links(6, 312, "1943-05-22"), ref("plant"), ref("trade-ad", support="context_only"), ref("indy-obit")]
    role(CARL, "carl-vonduprin", "employment", "Assembly department inspector and assembler",
         "Carl H. Happersberger joined the Von Duprin Division of Vonnegut Hardware Company in July 1936.",
         "The proceedings name his division and assembly work, followed by armed service in 1943. The obituary corroborates the employer and military service.",
         CARL_MATCH, CARL_TIME, refs, employer="Von Duprin Division of Vannegut Hardware Company", org="vonduprin",
         occupation="Hardware inspection and assembly", start="1936-07", end="1943",
         precision="Hiring month documented; military-entry year bounds the job, with exact separation date unknown",
         confidence="high", quality=B, basis="documented_prewar", last=True)
    record(6, CARL, "Carl H. Happersberge", 312, "documented_prewar_employer_found",
           "high_confidence", CARL_MATCH, "indexed and restored last-letter variant, Army year, proceedings and period firm name",
           len(refs), CARL_TIME, "Review Box 312 to date OSS affiliation and any intervening military assignment.",
           name_variants=["Carl H. Happersberger", "Carl Happersberger"])

    decisions.append(("d925c435-d2a9-5aaa-9280-5017cf9e717d", "accepted", PHILIP_MATCH))
    refs = [*links(31, 313, "1943-02-15"), ref("iowan"), ref("og", support="context_only")]
    for org, school in (("iowa", "University of Iowa"), ("pitt", "University of Pittsburgh")):
        role(PHILIP, "philip-" + org, "student", "Student",
             f"A February 1943 notice records earlier attendance at the {school}.",
             "The contemporary newspaper describes attendance, not a degree or an employment appointment.",
             PHILIP_MATCH, PHILIP_STUDY_TIME, refs, employer=school, org=org,
             precision="Prior attendance recorded by February 23, 1943; enrollment dates unknown",
             confidence="high", quality=C, basis="documented_prewar")
    role(PHILIP, "philip-army-occupation", "unknown", "teacher or instructor, not elsewhere classified",
         "The February 15, 1943 Army entry gives a civilian teaching or instruction category.",
         "The code does not name a school at which he taught. The newspaper's two universities are attendance only.",
         PHILIP_MATCH, ARMY_TIME, [*links(31, 313, "1943-02-15"), ref("iowan", support="context_only"),
                                  ref("code", "Physical PDF p. 171, category 032")],
         occupation="Teacher or instructor, not elsewhere classified", start="1943-02-15", end="1943-02-15",
         precision="Army-entry observation only")
    record(31, PHILIP, "Phillip N. Hardinger", 313, "occupation_only_found", "high_confidence",
           PHILIP_MATCH, "single- and double-l name variants, dated campus notice, Army category and wartime identity roster",
           6, "The teaching category and two student affiliations are independent pieces of evidence, not named teaching jobs.",
           "Review Box 313 and archival school records for the named institution, if any, where Hardinger taught before service.",
           name_variants=["Philip N. Hardinger"])

    harburg = (
        "The protected comparison agrees, but the Army surname is recorded with a missing internal character. "
        "The indexed spelling Harburg is preserved, and the Army occupation is not transferred without a separate identity bridge."
    )
    hare = (
        "The candidate Army entry has an entirely different given name and surname on the comparison number. "
        "No wartime alias or correction links them. The candidate is rejected and its civilian code is not assigned to Russell I. Hare."
    )
    decisions.extend((
        ("6f7e046e-c0e7-5fe5-a529-f31c49589f9a", "probable", harburg),
        ("fe8d11da-c957-547e-8221-f6045aced20b", "rejected", hare),
    ))
    for row, pid, name, box, identity, message in (
        (12, HARBURG, "James P. Harburg", 312, "probable", harburg),
        (41, HARE, "Russell I. Hare", 313, "ambiguous", hare),
    ):
        refs = [filing(row, box), ref("army", "Unassigned private comparison; identifiers masked", "context_only")]
        claim(pid, f"compare-{row}", "identity", "The Army comparison does not establish a civilian occupation.",
              message, message, "No dated role from the candidate is assigned to the filing.",
              A, "low", "withheld_low_confidence", refs)
        record(row, pid, name, box, "needs_identity_review", identity, message,
               "printed name, Army field comparison, plausible spelling variants and period work discovery",
               len(refs), message)
    return dict(bundle_version=VERSION, reviewer=REVIEWER, sources=sources, organizations=orgs,
                affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts), decisions


if __name__ == "__main__":
    result, decisions = build()
    EvidenceBundle.model_validate(result)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, verdict, reason, REVIEWER, 1) for cid, verdict, reason in decisions)
