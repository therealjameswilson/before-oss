"""Reproduce the remaining 40 first research dispositions on printed index page 186."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE, MATCH

P = "b1096-p186-close-"
REVIEWER = "Before OSS page 186 closing reviewer"
OUTPUT = ROOT / "research/evidence-page186-gustin-through-haber-closing_batch-1096_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1096_closing.csv"
C = "C_reputable_contemporary_or_scholarly"
GERALD = "f14acd7f-56b2-5f66-9e2d-66a3aea0e382"
OTTO = "507ab14e-f7ae-513a-9e9c-95183f7f9d3b"
GUTTMAN = "badaf6ec-5385-59eb-b108-2815b0b43ea4"
HERBERT = "f0911f05-ce18-5180-8b60-05376d7e06e1"
GUY = "d5189b3b-7a71-5a1b-8440-64f5769c49ef"
GUYNUP = "11ae0117-c4e8-59e7-b7d0-dd63a100f81a"
JULIUS = "681dc98d-d715-5f73-addb-99747b33fecf"
WALTER = "402fdd18-4af0-54ed-bdd4-1824ac026f22"

POLLARD_MATCH = ("The Army entry with the same protected field gives Leo Pollard, not Gerald A. Gutman. No original record ties those names. "
                 "A protected-field agreement alone is not evidence of an alias or employment.")
OTTO_MATCH = ("The given name, E initial, one-t surname and nonshared protected field match this exact filing. The separate two-t Guttman filing "
              "has no such field and is not linked by this Army entry.")
GUY_MATCH = ("The exact Norbert C. Guy Army name is accompanied by a protected field also found in the separate Guy E Norbert filing. "
             "The index boxes and initials differ, and no original cross-reference establishes a shared person.")
GUYNUP_MATCH = ("The individual Personnel Board interview and Army entry match the same name and nonshared protected field as the OSS index. "
                "The Army entry also agrees with his recalled February entry day and month. The transcript and Army code record different civilian observations.")
JULIUS_MATCH = ("The original index says Julius Haas and the linked protected Army field reads Julius Hass. There is no middle initial or "
                "other independent marker to resolve the surname discrepancy; Czech and Allied namesakes are not merged.")
WALTER_MATCH = ("The Army entry agrees on Walter, all three initials, private grade and the nonshared protected field. The Army surname Haass "
                "adds a letter to the filed Haas spelling; the concordance supports this specific identity without replacing either record.")

ARMY = (
    (13, GERALD, "Gerald A. Gutman", 300, "bd9be270-e7c1-5a98-bc5a-2ff8743bb867", "1941-06-06", "242", None, None, "conflicting_sources", POLLARD_MATCH,
     "The unbridged Leo Pollard candidate cannot supply any of Gutman's civilian information."),
    (14, OTTO, "Otto E. Gutman", 300, "81357a5b-fcff-5c09-99b2-0dd955c6cb74", "1941-05-12", "878", 177, "machine shop or related work, not elsewhere classified", "occupation_only_found", OTTO_MATCH,
     "The exact one-t record does not supply a named shop, company, locality or pre-OSS assignment. The two-t filing remains separate."),
    (15, "093034fa-37db-589b-a9f8-c139f2528500", "Thomas E. Gutman", 300, "ef4769e9-0d64-5d52-b0c1-c8b184a69650", "1943-03-10", "556", 174, "amusement, recreation, or motion-picture work, not elsewhere classified", "occupation_only_found", MATCH,
     "The group does not identify an actor, studio, theater, or occupation specialty. A different-branch initial-free candidate did not establish prior employment."),
    (22, GUY, "Norbert C. Guy", 301, "a1e65eb1-c055-5aba-97a2-8a34e16cb66f", "1942-12-15", "530", None, None, "conflicting_sources", GUY_MATCH,
     "Do not apply the Army civilian code or change the rank based on the unresolved shared-field records."),
    (26, GUYNUP, "Harold H. Guynup", 301, "b10642c0-fd5c-5fc6-98ca-bc2474765911", "1942-02-12", "242", 172, "attendant in a hospital or other institution, not elsewhere classified", "occupation_only_found", GUYNUP_MATCH,
     "The institutional-attendant code does not give names or dates of a workplace. The Personnel Board separately records truck driving. These accounts need not refer to the same civilian role."),
    (29, "6ddd43f0-2d01-59f5-824a-a55a7c3c4247", "Anthony J. Guzzardo", 301, "b006af53-9151-58e0-b8a6-2152fb515544", "1946-06-14", "416", None, None, "needs_temporal_review", MATCH,
     "This June 1946 Army observation is after OSS dissolution. Same-name obituaries do not establish a prior employer or show that the code predates his OSS affiliation."),
    (40, JULIUS, "Julius Haas", 302, "0ab89575-3922-544a-ba8e-ded2813ba60d", "1940-09-16", "677", None, None, "conflicting_sources", JULIUS_MATCH,
     "No original service record pairs these surname spellings for the indexed person. The Army civilian code remains unassigned."),
    (43, WALTER, "Walter M.P. Haas", 302, "c3295c24-962e-575d-8fa4-1b9000a5fb90", "1943-07-13", "478", 177, "machine shop or related work, not elsewhere classified", "occupation_only_found", WALTER_MATCH,
     "The code establishes a broad category only, no shop, product, precise job or employer. The review retains the corroborated Army spelling as a documented variant only."),
)

CASES = """2|4ccb7de5-bf4d-5f5b-988f-d09af74efab5|Gosta Birger Gustin|300|archive|Gosta, Gösta and Gösta Birger Gustin; Swedish and U.S. wartime registers and earlier occupations|The Swedish-language and later government results did not establish prior employment or a wartime bridge to both given names. No nationality or alternate spelling is adopted.
3|b78742a7-c093-57db-8320-260f0b65d22b|Joseph L. Gustin|300|identity|Joseph L., Joseph Gustin and initial-free variants; general service and period work|A Belgian same-name record and uninitialed hits do not establish the L-initial identity or an earlier job. No substitution is made.
4|540cdc30-5b58-52dc-bfe1-6d6f42f9e87e|Randolph Moh Gusus|300|archive|Literal and split given-name forms; British and OSS records and civilian work|The original prints Gusus, Randolph Moh and British civilian. Neither an expansion of Moh nor a named earlier occupation is verified.
5|e574e16e-64a5-50e9-87cd-2aaef306c88b|Ruth E. Guterman|300|identity|Ruth E., Ruth Guterman and spelling variants; period directories and civilian institutions|The results did not connect the E-initial person to an OSS filing and dated earlier work. Do not combine records based on surname or an uninitialed first name.
6|5fc06f58-2978-5a34-94b1-bb3d289c088e|William W. Guth|300|identity|William W., William Guth, ranks and U.S. wartime and prewar employers|The captain grade is retained. No separately corroborated W-initial role or service chronology ties the filing to earlier work.
7|ef3ec17a-7d0c-500e-8ce7-ce05d31b11b1|Frank M. Guthrie Jr.|300|identity|Exact M and Jr., suffix-free variants, wartime files and civilian employment|The original suffix is material. Different Frank Guthrie records do not link both the indexed initial and suffix to a dated early employer.
8|642f335c-4096-5ed1-ab86-d8f029461338|Leslie G. Guthrie|300|identity|Leslie G. and Leslie Guthrie; wartime personnel lists and earlier jobs|Initial-free or non-G records are insufficient. No earlier affiliation for the exact index identity was corroborated.
10|290f049f-686d-562c-b6b5-6f5585b4c9b1|Emeterio Gutierrez Jr.|300|identity|Emeterio Gutiérrez/Gutierrez and suffix variants; military, occupations and Spanish-language sources|The emigrant and period notices do not link the required junior identity to the OSS file or name a verified earlier employer. Do not assign nationality from spelling.
11|449e9581-03d1-5e7c-8a0e-d4bd012d2d28|Frank Gutierrez|300|identity|Frank, Gutiérrez and Gutierrez; earlier jobs and wartime regional and service searches|Other conflicts and later veterans' records do not identify this OSS filing. The index alone lacks two independent identifiers for a common name.
12|20eb46a1-8f08-587a-ad8a-8ea737214b94|Devora Gutman|300|archive|Devora, Deborah and Devorah as discovery variants; WWII civilian and earlier institutional work|The accessible sources do not establish an earlier employer or an alternate given-name identity. No occupation or citizenship is inferred from spelling.
16|1a47bd69-9b46-5847-8d91-734f2b818a05|Clarence D. Gutowsky|301|identity|Clarence D. and Clarence Gutowsky; WWII and earlier civilian occupations|The printed private grade is not enough to distinguish the military namesakes. The scientific and other Gutowsky references do not establish his prior work.
18|d179b043-a32c-5bc8-ac98-5c765e1730c1|Colleen Gutterson|301|archive|Exact name and spelling variants, period civilian employment, regional sources and WWII files|No dated civilian job was independently tied to her filing. Nearby index entries, later household material, and marriage leads are not employment evidence.
21|7e214ed3-02ec-5dc7-945d-73a22eae9a1d|Edward G. Guy|301|identity|Edward G. and Edward Guy; wartime officer rosters and prewar work|An uninitialed oral-history veteran is not a reliable match to the lieutenant filing. No second independent marker or early workplace is verified.
23|21b95619-5668-50fe-8245-a6c2b8e81263|Robert C. Guy|301|identity|Robert C. and Robert Guy; WWII aviation, Army and period directories|The uninitialed military namesake cannot establish this C-initial identity. No common-name employer or unit was adopted.
24|c911261a-b6ca-5190-9693-2a9b47d3d4a9|Elmer Hanson Guyer|301|archive|Both given names and Elmer H. Guyer, WWII and earlier work|The exact compound name was not matched to an independent dated earlier assignment. Similar surname results do not identify the filing.
25|6dfae2d7-f043-5575-ad0b-96743c0b0985|Otis E. Guymon|301|identity|Otis E. and Otis Guymon; period employers, directories and Army sources|Search results often refer to Guymon as a place. Initial-free results and later public records did not prove an earlier affiliation for this indexed person.
30|0af82283-1e5f-5d63-954d-6eb4a4336e6d|John Guzzi|301|identity|John Guzzi and Giovanni as discovery variants; OSS Personnel Board and earlier military and civilian work|No concordant wartime person with two independent markers was found in the checked board context and earlier job searches. No common-name job is assigned.
32|3fe8f457-5d0f-5b48-854a-e6ba13380a01|John W. Haag|302|identity|John W. and John Haag; WWII military branches, prior work and directories|Later same-name records and uninitialed wartime rosters do not supply two matching identifiers. No branch, workplace or employment date is assigned.
33|c7a5a809-826e-52eb-b6cc-0cb32232586f|Edith R. Haage|302|archive|Edith R., Edith Haage and Haag discovery spellings; WWII administrative and earlier civilian records|Neither a spelling correction nor the prior employment of the R-initial filing is corroborated. Similar surnames are kept distinct.
34|de31694f-b81e-5a9b-a5fd-6dea56a23e90|Erwin L. Haan|302|identity|Erwin L. and Erwin Haan; German, Dutch and U.S. wartime records, earlier occupation|Similar European spelling and unrelated surnames did not link this exact identity to any earlier assignment. No nationality or employer is assigned.
35|02f519be-fb67-5e34-9916-394bac0a87e8|* Haas|302|archive|Literal asterisk, surname and Box 302 index context; compare full-name Haas filings and archival context|The printed given name is an asterisk. It is not an initial or a wildcard authorization to assign any neighboring record. Review the original filing for a usable identity before external matching.
36|3cea3c95-254e-5d4f-bf51-e65763b53c00|Eugene Herbe Haas|302|identity|Literal Eugene Herbe and Herbert for discovery; WWII and period work|Herbe is retained as printed; no independent field ties an expanded Herbert or an earlier job to this filing.
37|1bb7b9cd-da07-5f5a-b6af-14f5b48a7041|Frank Haas|302|identity|Frank Haas, Hass and Haass variants; wartime rosters, period directories and occupations|The common name is not resolved. No two matching independent identifiers support any of the earlier jobs or geographic leads.
38|0fcfce97-0fa8-592c-ae50-e2cd14f3ddf2|Hugh H. Haas|302|identity|Hugh H. and Hugh Haas; WWII, institutional directories and earlier employment|Other Haas names in service and archival sources do not corroborate Hugh H. No dated earlier employer was safely established.
39|42dcde5d-b873-5de9-9bd9-47937aedf630|John Hans Haas|302|identity|Both given names, Hans Haas and Haass only for discovery; wartime and earlier employers|No external link corroborates both indexed given names and the filing. Do not translate or reduce the name to apply a common-name job.
41|67275247-b054-58a5-9ef9-07bd1db21e56|Otto R. Haas|302|identity|Otto R., Otto Haas and Haass spellings; WWII rosters and earlier jobs|No candidate with the R initial and a second independent marker links this filing to an earlier role. Neither European nationality nor branch is inferred.
42|c9e5ea85-bac5-50b8-818b-763081220bcd|Pierre A. Haas|302|identity|Pierre A. and Pierre Haas; French and European military sources, earlier work|The French/Luxembourg Pierre Haas archival leads do not yet link the A initial and OSS filing to the same identity. No foreign grade, earlier affiliation or employer is assigned.
44|470203ea-1ba2-5c55-8bbe-bd1b24ea12ed|Elsie E. Haba|302|archive|Elsie E. Haba and Haba/Habba discovery variants; wartime civilian work and period sources|Later or alternate-surname records do not establish the E-initial identity and a dated earlier employer. No spelling or name change is assumed.
45|fdc474a8-3fda-5012-a7d7-6319e600128e|Joseph J. Habeeb|302|identity|Joseph J. and Joseph Habeeb; wartime personnel, civil work and period directories|Neither Coast Guard sources nor civilian leads supplied a verified J-initial match. Do not adopt the job of another Habeeb from a given-name resemblance.
46|2f1a15aa-2974-56a6-b54c-9ef9b351f90a|George A. Haber|302|identity|George A. and George Haber; WWII, government lists and civilian employment|The A-initial person was not tied to a date-bounded earlier employer. Later company and uninitialed references are not used."""


def build_bundle():
    sources = [dict(item, key=P + k, access_date=DATE) for item, k in zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 300–302", locator="Printed PDF p. 186; cross-reference p. 344",
                      rights_notes="Printed records kept separately; protected fields omitted.")
    sources[3].update(locator="Three-digit civilian occupation classification: physical pp. 172, 174 and 177")
    sources.extend(dict(item, access_date=DATE) for item in (
        dict(source(P + "board", "https://digitalcollections.hoover.org/internal/media/dispatcher/331585/full#page=159",
                    "Office of Strategic Services: Report of Board of Officers", "Office of Strategic Services, Board of Officers",
                    "Millard Preston Goodfellow papers, Hoover Institution Library & Archives", "1944",
                    "Physical PDF p. 159, section CLV; civilian work and earlier military training in the individual interview; protected field compared privately", A),
             archival_identifier="Millard Preston Goodfellow papers; OSS Board of Officers interview report, section CLV"),
        source(P + "lowell", "https://archives.kdl.org/The%20Lowell%20Ledger/1942/08_August/08-06-1942.pdf#page=1",
               "The Lowell Ledger, August 6, 1942", "The Lowell Ledger", "Kent District Library newspaper archive", "1942-08-06",
               "Physical p. 1; Herbert L. Gutterson named as General Salvage Section chief; no OSS reference", C),
        source(P + "hoover-docs", "https://hoover.archives.gov/sites/default/files/research/collections/hooverpapers/05-com-web-1.0.pdf#page=82",
               "Herbert Hoover papers: Commerce Department series finding aid", "Herbert Hoover Presidential Library", "National Archives and Records Administration",
               None, "Physical p. 82; Box 245; Herbert L. Gutterson correspondence, 1921–1928 and undated", A),
        source(P + "oss-records", "https://www.archives.gov/research/military/ww2/oss", "OSS Records", "National Archives", "National Archives",
               None, "Collection and chronology overview, for the late Army observation", A),
    ))
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def idx(row, box):
        return ref("index", f"Printed PDF p. 186, row {row}, Box {box}", True)

    def record(row, pid, name, box, status, identity, match, query, note, count, *, action=None, rejection=None, manual=None, **values):
        action = action or f"Compare the original Box {box} papers for the names, dated earlier workplace and service sequence."
        manual = identity not in {"confirmed", "high_confidence"} if manual is None else manual
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                            archival_review_priority="high", manual_review_required=manual, next_action=action, **values))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 186/{row}: "{name}"; {query}.', query_variant_type="institutional_period_archive_earlier_work_review",
                             attempt_number=1, started_at=DATE + "T10:43:00-05:00", completed_at=DATE + "T10:48:00-05:00", outcome="source_reviewed",
                             sources_reviewed=count, candidate_sources_rejected=int(bool(rejection)), rejection_reasons=rejection,
                             research_notes=note, next_action=action, research_agent_version="before-oss-b1096-p186-close-v1"))

    def claim(slug, pid, match, statement, evidence, timing, refs, *, confidence="medium", quality=A, kind="identity", affiliation_key=None, publication=None):
        publication = publication or ("published" if confidence in {"confirmed", "high"} else "publish_qualified")
        claims.append(dict(key=P + slug, affiliation_key=affiliation_key, person_id=pid, claim_type=kind, claim_text=statement, evidence_paraphrase=evidence,
                           identity_match_assessment=match, match_notes=match, temporal_assessment=timing, sources=refs,
                           claim_confidence=confidence, publication_status=publication, source_quality=quality))

    def aff(slug, pid, identity, match, statement, evidence, timing, refs, *, quality=A, confidence="medium", kind="occupation", **values):
        publication = "published" if confidence in {"confirmed", "high"} else "publish_qualified"
        affiliations.append(dict(key=P + slug, person_id=pid, identity_confidence=identity, source_quality=quality, claim_confidence=confidence,
                                 publication_status=publication, research_notes=timing, **values))
        claim(slug, pid, match, statement, evidence, timing, refs, kind=kind, confidence=confidence, quality=quality, affiliation_key=P + slug)

    for row, pid, name, box, _, date, code, physical, role, status, match, note in ARMY:
        army = ref("army", f"Army entry {date}; protected field withheld")
        identity = "confirmed" if pid == GUYNUP else "high_confidence"
        action = None
        variants = {}
        if role:
            refs = [army, ref("code", f"Physical p. {physical}, code {code}"), ref("tech", context=True), idx(row, box)]
            if pid == GUYNUP:
                refs.append(ref("board", context=True))
            aff(f"army-{row}", pid, identity, match, f"The {date} Army entry records the civilian category: {role}.",
                f"Army occupation group {code}. {note}", "The dated observation does not establish the whole civilian work period or when OSS assignment began.", refs,
                role_title=role, occupation=role, relationship_type="unknown", start_date=date, end_date=date,
                date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain")
        if status == "conflicting_sources":
            identity = "conflicting"
            row_ref = ref("index", "Printed p. 186 row 22, Box 301 and p. 344 row 24, Box 562") if pid == GUY else idx(row, box)
            claim(f"army-conflict-{row}", pid, match, "The protected-field comparison does not resolve two different filed name forms.", match,
                  "Do not assign an earlier occupation or adopt an alias until the exact person is corroborated.", [army, row_ref],
                  confidence="conflicting", publication="conflicting")
        if pid == OTTO:
            action = "Compare Boxes 300 and 301 before resolving the separate Gutman/Guttman filings; look for an original employment record."
        if pid == WALTER:
            variants["name_variants"] = ["Walter M. P. Haass"]
        if pid == GUY:
            action = "Compare both original filings in Boxes 301 and 562. Do not copy the Army occupation across the index rows."
        if pid == GUYNUP:
            action = "Check Box 301 for any named trucking or institutional employer, date the sequence of the two civilian observations, and verify what immediately preceded OSS."
        query = "exact and alternate names, earlier work and military sources, and private Army-entry comparison"
        if pid == GUYNUP:
            query += "; original Personnel Board interview and first-person account"
        record(row, pid, name, box, status, identity, match, query, note, 5 if pid == GUYNUP else 4 if role else 3,
               action=action, rejection=note if status == "conflicting_sources" else None,
               manual=True if pid == OTTO else None, **variants)

    refs = [ref("board"), ref("army", "Army entry February 12, 1942; identity and dates only", True), idx(26, 301)]
    aff("guynup-truck", GUYNUP, "confirmed", GUYNUP_MATCH, "Harold H. Guynup reported driving a truck in civilian life.",
        "In his Personnel Board interview, Guynup gave truck driving as civilian work without naming a truck owner, line of business or employer. His Army code records a different civilian observation.",
        "Civilian work is directly attested, but its relationship to the institutional-attendant observation and the last civilian job cannot be resolved.", refs,
        confidence="confirmed", role_title="truck driver", occupation="truck driver", relationship_type="unknown",
        date_precision="Civilian experience recalled in wartime interview; dates unspecified", pre_oss_temporal_basis="documented_prewar")
    aff("guynup-camp-lee", GUYNUP, "confirmed", GUYNUP_MATCH, "Guynup reported taking Army basic training at Camp Lee, Virginia.",
        "The Personnel Board specifically names Camp Lee as the basic-training site. The Army entry and his recalled entry day and month agree.",
        "The initial Army training follows the 1942 entry and precedes his later OSS interview. The immediate predecessor unit and exact training dates are not established.", refs,
        confidence="high", kind="other_pre_oss_affiliation", organization_name_as_found="Camp Lee", role_title="Army basic trainee",
        relationship_type="military_assignment", country="United States", state_or_region="Virginia", date_precision="Military training reported; full dates unknown",
        pre_oss_temporal_basis="documented_prewar")

    ot = ("The two-t Otto E. Guttman index entry has no protected field. The separate one-t Otto E. Gutman filing agrees with a dated Army entry, "
          "but that entry cannot resolve whether the two-t filing describes the same person.")
    record(20, GUTTMAN, "Otto E. Guttman", 301, "needs_identity_review", "ambiguous", ot,
           "both spellings and the E initial, civilian work and dated wartime records, comparison of both index rows", "No occupation is copied from the singly spelled filing.",
           2, action="Keep the possible-duplicate group intact and compare original Boxes 300 and 301 before assigning work to this filing.")

    hg = ("A 1942 newspaper names Herbert L. Gutterson in federal civilian work, and an earlier finding aid gives the same initials. "
          "The bare index filing still has no independently corroborated OSS connection. A same-initial namesake is not ruled out by the filing alone.")
    claim("gutterson-lead", HERBERT, hg, "A 1942 War Production Board namesake is a candidate, not an assigned employer.",
          "The August 1942 newspaper names a General Salvage Section chief. This is not a dated appointment to OSS or proof the indexed and newspaper names refer to the same person.",
          "The newspaper reports a wartime role; its relationship to the indexed man's OSS dates is unknown.", [ref("lowell"), ref("hoover-docs", context=True), idx(19, 301)],
          quality=C, confidence="low", publication="withheld_low_confidence")
    record(19, HERBERT, "Herbert L. Gutterson", 301, "needs_identity_review", "probable", hg,
           "exact and full-name variants, period War Production Board and earlier commercial material, OSS files and archival cross-check",
           "No earlier title is assigned from a wartime same-name source or the nearby Gutterson entry. Preserve both the private period lead and chronology uncertainty.", 3,
           action="Compare Box 301 with the original Commerce Department correspondence and dated War Production Board personnel documents before assigning the affiliation.")

    for case in CASES.splitlines():
        row, pid, name, box, group, query, note = case.split("|", 6)
        row, box = int(row), int(box)
        record(row, pid, name, box, "requires_archival_review" if group == "archive" else "needs_identity_review", "unresolved",
               "No independently corroborated earlier role for the printed filing was established in the accessible sources reviewed.", query, note,
               2 if row in {30, 45} else 1, rejection=note if row in {3, 11, 21, 23} else None)

    return dict(bundle_version="batch-1096-p186-close-v1", reviewer=REVIEWER, sources=sources, organizations=[], affiliations=affiliations,
                claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", candidate, "conflicting" if status == "conflicting_sources" else "accepted", match, REVIEWER, 1)
                         for _, _, _, _, candidate, _, _, _, _, status, match, _ in ARMY)
