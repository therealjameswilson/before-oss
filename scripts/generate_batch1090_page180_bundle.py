"""Reproduce the 34 closing research dispositions for printed index page 180."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1088_opening_bundle import DATE, MATCH

P = "b1090-p180-close-"
REVIEWER = "Before OSS page 180 closing reviewer"
OUTPUT = ROOT / "research/evidence-page180-greenberg-through-gregory_batch-1090_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1090.csv"
GREEK_MATCH = (
    "The protected identity field is nonshared and concordant. The Army rendering has an internal space in place "
    "of the first e in Gregely; the rest of the surname and George M. agree. This alignment supports the specific "
    "enlistment comparison, not an expansion or a general equivalence with Gergely."
)
GREER = "81a5074b-ec0a-501d-9f48-caa3175e7a4b"
ARMY = (
    (22, "3c301073-7a05-5bb2-8026-079f698b80a9", "Raymond M. Greenfield", 291,
     "fcd443cf-c193-59ab-b74b-22f65af5a6ee", "1942-09-08", "185", 172,
     "salesperson or sales agent, except sales to consumers", MATCH,
     "The group supplies neither a trade or product nor a named employer. Do not adopt a Greenfield company from the surname."),
    (38, GREER, "Kenneth E. Greer", 292, "5c468684-42ed-5856-97b7-2ecf7f16bf65", "1946-09-21", "010", None,
     None, MATCH, "The matched entry is dated after OSS was dissolved. It helps identify the file, but it is not a pre-OSS observation."),
    (40, "cf26a673-f678-59e1-ae36-f23e34dbef6c", "George M. Gregely", 292,
     "328405a4-9113-5e7f-9f6b-857f02ef7df8", "1942-01-23", "702", 174,
     "automobile manufacturing, not elsewhere classified", GREEK_MATCH,
     "The code specifies neither a named automaker nor a specific trade. Alternate forms remain discovery queries, not adopted names."),
)

ROSTER = (
    (16, "a252baea-5e18-5aa9-9c0d-f49435907028", "Justin L. Greene", "probable",
     "The alphabetical interview register names a Captain Justin L. Greene, agreeing with the printed name and grade.",
     "The separate interview and its protected identifier could not be checked. The register does not identify pre-OSS employment or his preceding unit."),
    (17, "fc6c04c8-8aeb-551b-86e3-129946288f97", "Mary J. Greene", "probable",
     "The alphabetical interview register appears to name a Mary Jane Greene, listed as a Women's Army Corps private.",
     "The OSS filing prints only the initial J and no grade. The underlying interview and protected field were not compared; no full given name or WAC predecessor is assigned to the indexed profile."),
    (19, "ee252dba-5dee-5c90-8d86-5be34998e4f3", "Robert Greene", "unresolved",
     "The alphabetical interview register includes a Robert Greene with a Technician Fifth Grade designation.",
     "The personnel-index entry has no matching printed grade. The common name alone cannot establish that this is the same individual or that a military role preceded OSS."),
)

# Counts include the national index; unopened discoveries do not count as
# sources reviewed. These are saved research dispositions, not findings of no work.
CASES = """2|f4ac9984-1a56-56d2-a057-3eddc4d871ba|Marvin Greenberg|290|1|identity|Marvin Greenberg, M. Greenberg, wartime U.S. Army or OSS and 1940 employment|No independent wartime record connects the protected identifier to a job or appointment. No role is assigned from better-known people with the same name.
7|ba6d9df6-7578-5292-930b-428c5e4835ad|Agnes D. Greene|290|1|archive|Agnes D. Greene, Agnes Greene, wartime civilian appointments, directories and employer searches|The indexed civilian grade provides no employing agency or earlier profession. Initial-free and modern results are not the source of an appointment.
8|57a1411d-58d9-5c90-8c98-603d8cf32969|Barbara M. Greene|290|1|archive|Barbara M. Greene and Barbara Greene, wartime offices and period work|No dated civilian appointment corroborates the middle initial and the wartime identity. Postwar education and directory matches are not evidence of a predecessor.
9|200fb638-b889-506a-8eef-14fb693ce5e7|Bernard L. Greene|290|2|identity|Bernard L. Greene, Bernard Greene, technical sergeant, official histories and wartime prior employment|The checked division roll did not corroborate this L-initial technical sergeant. Same-name service references without the original protected field and matching context are not assigned.
11|07a322eb-529b-5b9e-ac5a-34ae11671545|E. Virginia Greene|290|1|archive|E. Virginia Greene, Virginia Greene and reversed-name discovery, period directories and wartime civilian work|The original form begins E. Virginia. A shorter or expanded given name from a different record is not a documented alias; no affiliation is assigned.
12|18b243dc-e3c4-5be9-8b2c-9f0e3a096737|Elizabeth R. Greene|290|1|identity|Elizabeth R. Greene, Elizabeth Greene, wartime civilian records and earlier occupation|The R initial is needed to distinguish common name matches. The location-free index and directory discovery do not establish an employer.
14|6e7205c4-7d14-5e89-b656-549f25020f58|George Greene|291|1|identity|George Greene, technical representative, technical rep, Army and period engineering or other work|The printed Tec. Rep grade is a wartime clue, not a prior occupation or company. No candidate links a wartime posting to a named employer rather than merely sharing the name.
15|8f6ca89b-4ea5-5784-86bd-21717d764564|Jane Greene|291|1|identity|Jane Greene, Jane Green, WWII civilian service, contemporary directories and earlier work|Alternative spellings and imprecise civilian leads do not match this index identity. No appointment, employer or documented spelling change is inferred.
18|bc692c8c-67c3-5d2b-bbda-50953fbf7f53|Ralph Greene|291|2|identity|Ralph Greene, Ralph K. Greene search candidate, Army Air Forces rosters and civil occupations|The 449th Bombardment Group's entry is explicitly for Ralph K. Greene. It lacks a public protected crosswalk to the uninitialed index entry. Do not assign the unit or an employer.
20|be456295-3879-549d-8e83-ca43fb144164|Betty Greenfield|291|1|archive|Betty and Elizabeth as query variants, Greenfield, wartime OSS and period civilian records|Betty is the source form; Elizabeth is only a search variant. No earlier employment is corroborated in the accessible sources.
21|cd87a7c3-53c5-5a0f-b76a-883033d358cd|George A. Greenfield|291|1|identity|George A. Greenfield and George Greenfield, wartime government and named employers|No separate record agrees on the protected identifier and a wartime or civil appointment. The same surname does not identify a Greenfield business or another filing.
23|e2506b82-c353-5de2-bad4-13061a3cbcd7|Robert W. Greenfield|291|1|identity|Robert W. Greenfield, Robert Greenfield, wartime rosters, trade and public service|The W-initial filing is not linked by accessible earlier work records. An uninitialed person, a family name elsewhere in the index or a period article alone is not a match.
24|8a3f46b5-4841-5d77-b990-8c6fc7055658|Mortimer Greenhouse|291|2|archive|Mortimer and Morty Greenhouse, wartime service, civilian employment and institutional discovery|A later memorial notice identifies a possible exact-name contemporary but gives no documented OSS bridge or prior employer. Do not use family references as identity evidence.
25|6dbbed47-c477-5189-8600-722bb7d98745|Audrey E. Greenlaw|291|1|archive|Audrey E. Greenlaw, Audrey Greenlaw, civil-service and wartime employment records|No checked workplace or military record identifies the indexed E-initial filing. Do not assign a role or location from a surname directory.
26|db862e9f-edc6-5a76-a8b5-d26d0e62c09d|Richard S. Greenlee|291|1|identity|Richard S. Greenlee, Richard Greenlee and major, wartime officer rosters and occupation|The index gives Major but not a branch. Search results with different initials, grades or periods do not corroborate the recorded protected field or employer.
28|a544abba-c5fc-5f65-9313-f286c8ed0517|Matthew A. Greenough|291|1|archive|Matthew A. Greenough, Matthew Greenough, wartime rosters and earlier employment|The Navy, earlier British service and directory searches did not supply a corroborated A-initial appointment or employer. Do not infer a branch or adopt a shortened name.
29|1eda1203-308e-5e13-a7da-a566ec1b4eab|Bianca B. Greenspan|291|1|archive|Bianca B. Greenspan, Bianca Greenspan and Blanca search variants, wartime civilian records and translation leads|The printed Bianca and B initial are preserved. Similar names and modern institutional results do not document earlier work. No work in translation is inferred.
30|c094c8c7-c48f-5e9a-a0e2-666be9d9fc0b|Jacqueline Greenspon|291|2|archive|Jacqueline Greenspon and Greenspan variants, wartime employment and institutional finding aids|The distinctly spelled surname is preserved. Later same-name records and the checked newspaper company finding aid do not link this wartime filing to the company or a civilian appointment.
32|e301d1aa-df52-5c6d-8fa1-54befc166a4c|Bernice A. Greenwald|291|1|identity|Bernice A. Greenwald, Bernice Greenwald, period directory and civilian employer checks|Other middle names and late civic or obituary matches do not establish the wartime A-initial identity. No civilian workplace is assigned.
33|5255122f-d576-5d98-b392-5de9c0d60373|Robert Greenwald|291|1|identity|Robert Greenwald and R. Greenwald, wartime services and prewar work|The uninitialed name is common and not independently corroborated by an assignment or employer. Postwar namesakes and variant spellings are unassigned.
34|ba0e2698-af41-5dc3-8620-33ea83cc6318|Thomas Greenwald|291|1|identity|Thomas Greenwald and T. Greenwald, service and named work discovery|No checked earlier role can be tied to the originally indexed protected field. Do not merge with Greenwalt or rely on a surname similarity for an occupation.
37|84f3e05f-93ca-56f9-b1f4-febd4bcd8dc2|Donald M. Greer|291|1|identity|Donald M. Greer and Donald Greer, 1940s agencies, war rosters and civilian work|The M-initial filing was not linked to a dated position with independent wartime corroboration. Uninitialed and later records do not resolve it.
39|c1790a3b-56f5-5614-98ab-6eea1a690342|Pierre Greffi|292|1|archive|Pierre Greffi and Greffi Pierre, Corsican or Corse, French archival and OSS theater discovery|The printed entry says Civilian and Corsican. The descriptor is preserved without inferring legal nationality, affiliation with a Resistance unit or a French civilian employer.
41|02dd9ae2-1969-54c1-9856-bf963349d568|Harry Arthur Gregg|292|1|identity|Harry Arthur Gregg, Harry A. Gregg, U.S. or Commonwealth wartime work|The original prints both given names; partial or earlier-conflict newspaper leads do not establish a WWII association or workplace. Keep distinct from Harry O. Gregg Jr.
42|66ca1c2b-0a5a-5143-8e05-4840b9d01008|Harry O. Gregg Jr.|292|2|archive|Harry O. Gregg Jr., Harry Gregg Jr., wartime civilian agencies and prior employer|The printed civilian grade, middle initial and suffix are retained. The inspected historical finding aid names other Greggs. A given-name match or surname directory does not establish a workplace.
43|529da8de-bee0-5080-8bde-2d86a532fda1|John D. Greggos|292|1|archive|John D. Greggos, John Greggos and Gregos query variant, wartime official searches and prior occupation|No dated institution or job was tied to the exact indexed person. The Greek-looking surname does not establish nationality, and Gregos remains only a query variant.
44|94683080-1f02-580c-a7c4-34923970698f|Delwin L. Gregory|292|1|archive|Delwin L. Gregory, Delwin Gregory, wartime civilian and earlier employment records|The civilian designation gives no former agency. Other given names, younger discovery matches and irrelevant biographies are not assigned.
45|ade72cc1-821e-58ba-94f3-d58984d342af|Donald M. Gregory|292|1|identity|Donald M. Gregory, Donald Gregory, lieutenant colonel, military rosters and earlier work|No independently linked wartime appointment or earlier employer was located for this grade and initial. Uncorroborated air-service or other service leads are not used."""

LEADS = {
    9: "Checked 7th Armored Division list; no concordant entry: https://7tharmddiv.org/7adeaths-loc.htm",
    18: "Inspected 449th Bombardment Group profile for Ralph K. Greene: https://www.449bg.org/greene-ralph-g4668-449bg.cfm",
    24: "Later namesake memorial notice only: https://www.onthewilderside.com/2011/06/06/tribute-to-morty-greenhouse-1922-2011/",
    30: "Checked NYPL company finding aid, no match: https://nyplorg-data-archives.s3.amazonaws.com/uploads/collection/pdf_finding_aid/mss17802.pdf",
    42: "Checked Oklahoma Historical Society finding aid; no linked entry: https://www.okhistory.org/research/findingaid?id=001cnc",
}


def build_bundle():
    sources = [dict(item, key=P + slug, access_date=DATE) for item, slug in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 290–292",
                      locator="Printed PDF p. 180", rights_notes="Printed names, ranks and notes checked; protected fields withheld.")
    sources[3].update(locator="Code No. 30, physical PDF pp. 172 and 174")
    sources.append(dict(source(P + "board-index", "https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=8",
                               "Alphabetical roster, OSS Personnel Board interviews", "Office of Strategic Services Personnel Board",
                               "Hoover Institution Library & Archives, Stanford University", "1944",
                               "HIA-GOODFELLOW-4-A-9-10-7, physical p. 8; Greene entries. Individual reports not checked.", A),
                        access_date=DATE))
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, *, context=False):
        return dict(source_key=P + slug, locator_override=locator,
                    support_type="context_only" if context else "supports")

    def index(row, box):
        return ref("index", f"Printed PDF p. 180 row {row}, Box {box}", context=True)

    def record(row, pid, name, box, status, identity, match, note, query, count, *, rejected=None, next_action=None):
        action = next_action or f"Compare original Box {box} documents with dated earlier assignments and named civilian work."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match,
                            research_status=status, manual_review_required=identity != "high_confidence" or status == "needs_temporal_review",
                            archival_review_priority="high", next_action=action))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 180/{row}: "{name}" and earlier work; {query}.',
                             query_variant_type="exact_variant_period_archival_employment_review",
                             started_at=DATE + "T08:21:00-05:00", completed_at=DATE + "T08:25:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, candidate_sources_rejected=int(bool(rejected)),
                             rejection_reasons=rejected, research_notes=" ".join(filter(None, (note, LEADS.get(row)))),
                             next_action=action, attempt_number=1, research_agent_version="before-oss-b1090-p180-close-v1"))

    for row, pid, name, box, _, date, code, page, role, match, note in ARMY:
        if role is not None:
            key = P + f"army-{row}"
            common = dict(key=key, person_id=pid, source_quality=A, claim_confidence="medium",
                          publication_status="publish_qualified")
            timing = "The Army-entry date bounds the observation, not the duration of a job or the OSS appointment."
            affiliations.append(dict(common, identity_confidence="high_confidence", role_title=role, occupation=role,
                                     relationship_type="unknown", start_date=date, end_date=date, date_precision="Army-entry observation only",
                                     pre_oss_temporal_basis="temporal_relation_uncertain", research_notes=timing))
            claims.append(dict(common, affiliation_key=key, claim_type="occupation",
                               claim_text=f"The {date} Army entry records the civilian category: {role}.",
                               evidence_paraphrase=f"Army occupation group {code}. {note}", identity_match_assessment=match,
                               match_notes=match, temporal_assessment=timing,
                               sources=[ref("army", f"Army entry {date}; protected fields withheld"),
                                        ref("code", f"Physical PDF p. {page}, group {code}"), ref("tech", context=True), index(row, box)]))
        record(row, pid, name, box, "occupation_only_found" if role else "needs_temporal_review", "high_confidence", match, note,
               "war and earlier work discovery; private comparison with official Army entry and dating review",
               4 if role else 3, next_action=(
                   "Request the Box 292 file and earlier service orders for dates before OSS. The September 1946 entry is not pre-OSS evidence."
                   if pid == GREER else None))

    for row, pid, name, identity, finding, limitation in ROSTER:
        claims.append(dict(key=P + f"lead-{row}", person_id=pid, source_quality=A, claim_confidence="low",
                           publication_status="withheld_low_confidence", claim_type="identity",
                           claim_text=finding, evidence_paraphrase=finding,
                           identity_match_assessment=limitation, match_notes=limitation,
                           temporal_assessment="An interview index alone does not document a job or assignment before OSS.",
                           sources=[ref("board-index"), index(row, 291)]))
        record(row, pid, name, 291, "requires_archival_review" if identity == "probable" else "needs_identity_review",
               identity, limitation, finding + " " + limitation,
               "exact and variant names, wartime personnel board register and civilian employer discovery", 2,
               next_action="Retrieve the original named interview and Box 291 folder. Compare protected fields privately and check the earlier employment and assignment chronology.")

    for case in CASES.splitlines():
        row, pid, name, box, count, status, query, note = case.split("|", 7)
        row = int(row)
        record(row, pid, name, int(box), "requires_archival_review" if status == "archive" else "needs_identity_review",
               "unresolved", "The checked sources do not independently identify a prior position for this indexed person.",
               note, query, int(count), rejected=note if row in (18, 24, 30, 42) else None,
               next_action=("Check Box 292 and Corsica mission, civilian contracting and local resistance records for a dated identity and earlier livelihood."
                            if row == 39 else None))
    return dict(bundle_version="batch-1090-p180-close-v1", reviewer=REVIEWER, sources=sources,
                organizations=[], affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row in ARMY:
            writer.writerow(("candidate_match", row[4], "accepted", row[9], REVIEWER, "army-page180-close-v1"))
