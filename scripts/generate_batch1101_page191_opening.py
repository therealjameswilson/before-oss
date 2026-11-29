"""Build first dispositions for the official Army comparisons on printed page 191."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE

P = "b1101-p191-open-"
VERSION = "before-oss-b1101-p191-open-v1"
REVIEWER = "Before OSS page 191 Army and archival comparison reviewer"
OUTPUT = ROOT / "research/evidence-page191-army-opening_batch-1101_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1101_opening.csv"

ROWS = """1|35cf9754-6448-52ab-a8fa-da0b553ff544|Watt Hamilton|309|f431b4ad-0cf4-55ee-9af0-f57ff564e585|1943-12-21|736|174|chauffeur or driver|The Army source supplies the L initial omitted from the OSS index. The driver's category does not identify the kind of vehicle or company.
4|e4112dda-28a4-508a-b095-8af164f6bdbb|Homer H. Hamlin Jr.|309|35c03ca0-59f9-5020-beed-734d64ad8495|1942-11-24|992|304|student|The Army agrees on the H initial and Junior suffix. The code does not identify a school, course, or prior employer.
13|d90270e3-5e5e-5a54-93dd-6a1bc6cfc33a|Donald Ray Hammerli|309|7e9bb25f-1145-58b5-94f7-d8af5771c6aa|1942-12-03|105|171|general office clerk|The Army gives the compatible R initial. The code does not name a business, office or civilian worksite.
18|2e98c485-0a6e-5565-a014-8f8d566cab0a|Frederic P. Hammill|309|18f2d7fe-3404-5743-9055-14a70af9132e|1943-02-26|175|171|salesperson|The category does not specify a product, shop, or employer. A Frederick spelling in unrelated directory returns is not a verified correction.
23|b60a5ded-88b8-5a36-afbe-9287a595d639|Isaac H. Hammond|309|48d7bce2-bd03-59c8-b818-76d6525231a8|1943-06-21|760|174|filling station or parking lot attendant|The combined code cannot distinguish a filling station from a parking lot. No company or petroleum industry is established. The separately printed Hammand row has no comparison field and does not inherit this claim.
24|ee71fa6a-e92c-5a36-9a4c-1c2b30c0e7bd|Jack N. Hammond|309|051357f5-ca6c-5c80-809d-b820d750da0e|1941-01-17|002|170|actor|The code does not identify a studio, company, performance or film. Do not link an entertainment namesake without separate corroborators.
26|7178c722-6586-5d47-a598-b5bd7bead6ce|James W. Hampton|310|3579969a-f007-5d22-9a3e-683c61a3f7e3|1944-04-11|064|171|surveyor|No independent employer or survey specialty is recorded. Other James Hampton service entries lack the matching field.
27|fa38933e-52ad-5b19-b63e-f08c53cf83e5|Robert W. Hampton|310|d0f0d131-5bb3-5d32-b220-3d27f7579f80|1944-12-23|649|173|printing or publishing occupation, not elsewhere classified|The grouped category includes 6–49; it does not specify a publication, printing shop, or exact job.
31|8ff61d54-a328-58ab-808f-6552f7a29af9|James A. Hanahan|310|ac5ee896-b53e-583d-863e-5d99f6f1b536|1941-02-25|105|171|general office clerk|No office is named. Similar period Hanahan references do not tie a particular employer to this individual.
32|5a2d75d8-040d-599d-8618-de62f8b573a8|Jacob Hananel|310|57948632-39a5-5b63-8062-6704a4a1453a|1942-10-03|992|304|student|No educational institution or employment is named. Do not expand Jacob to Jacques or infer nationality from other archival namesakes.
33|5c12e9fc-2d78-5d99-ae66-76041b48722b|George J. Hanania|310|ed7fd660-0a5d-53fb-9315-ac8f0afd8294|1942-11-07|001|170|accounting or auditing|The combined code cannot identify an employer, specialty, or organization. Similarly named people do not establish his nationality.
34|dcd874dd-a4cc-5705-ba74-c47683d99aa1|Raymond Hanchulak|310|408512f3-aee9-5920-91a0-fc6e4fd0cb92|1942-07-15|105|171|general office clerk|A 1945 mission report independently identifies the same distinctive name with the N initial used by the Army. This later medic assignment does not prove a pre-OSS medical occupation, a named clerical employer or an exact transfer date.
39|d0991d30-68a2-52c9-8610-1a6434e3fba9|Keith D. Hancock|310|a1ecc16c-0fad-5555-ba1f-37b1d6dfef7e|1942-11-02|695|174|inter-industry metalworking, not elsewhere classified|The printed group includes 6–95. No metal, company, machine shop, or specific task can be assigned."""

OPEN = (
    (9, "d92f2fac-0a50-5fed-8c19-bc52dd1268b1", "Isaac H. Hammand", None,
     "The printed Hammand and Hammond share given name, middle initial and Box 309. The Hammand row has no protected comparison field; the Army candidate attaches to Hammond only. Preserve both rows and people until direct corroboration."),
    (11, "2e11057c-cb58-58b8-ba88-fb79ef05597d", "Fred Hammer", "54b5f66d-477c-554a-8233-6c47f20d3dcd",
     "The printed given name is Fred. The Army candidate has Red on the nonshared comparison field. A lost F or a nickname are both plausible, but neither is proved. Do not transfer the Army occupation."),
    (17, "4dac28cc-2fdb-511b-aada-a03b33dc9c10", "James T. Hammet", "ecc5bf1b-e3cd-52ab-a240-d2ceaf889c64",
     "The official Army candidate uses Hammett, whereas the printed index uses Hammet. Given name, initial and protected field agree, but other James T. results furnish no independent wartime bridge. Do not transfer the clerical code yet."),
)


def build():
    sources = [dict(item, key=P + slug, access_date=DATE)
               for item, slug in zip(official(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(locator="Printed PDF p. 191; visually checked name, rank and box columns",
                      archival_identifier="RG 226, Entry A1-224, Boxes 309–310")
    sources[3].update(locator="Physical PDF pp. 170–171, 173–174 and 304; civilian occupation classifications")
    sources.append(dict(source(
        P + "hanchulak-roster",
        "https://www.weihsien-paintings.org/NormanCliff/history/DOCUMENTS/NormanCliffDocuments%28WEB%29.pdf#page=64",
        "Chronological Report on Duck Mission", "Office of Strategic Services, China Theatre",
        "National Archives reproduction in the Norman Cliff wartime document compilation", "1945-09-07",
        "Physical PDF p. 64, personnel item 7, Raymond N. Hanchulak; 1945 mission role only", A), access_date=DATE))
    people, affiliations, claims, attempts, decisions = [], [], [], [], []

    def ref(slug, locator, supporting=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="supports" if supporting else "context_only")

    def index(row, box):
        return ref("index", f"Printed p. 191 row {row}, Box {box}; protected field withheld")

    def record(row, pid, name, box, status, identity, match, search, note, count, *, reject=False, **attrs):
        action = f"Consult RG 226 Entry A1-224 Box {box} for independently dated earlier work and the first OSS assignment."
        people.append(dict(person_id=pid, research_status=status, identity_status=identity, identity_evidence=match,
                           archival_review_priority="high", manual_review_required=status != "occupation_only_found",
                           next_action=action, **attrs))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 191/{row}, Box {box}: "{name}"; {search}.',
                             query_variant_type="official_army_entry_period_occupation_review", attempt_number=1,
                             started_at=DATE + "T12:53:00-05:00", completed_at=DATE + "T12:57:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, research_notes=note,
                             candidate_sources_rejected=int(reject), rejection_reasons=note if reject else None,
                             next_action=action, research_agent_version=VERSION))

    timing = ("The Army entry date is an occupational observation, not a work interval or an OSS transfer date. "
              "The exact temporal relationship to OSS remains unverified.")
    for line in ROWS.splitlines():
        row, pid, name, box, cid, stamp, code, page, work, note = line.split("|")
        match = ("The given name and surname agree with a single dated official Army record on the nonshared protected field. "
                 "The Army adds compatible middle-name evidence where the OSS index omits it.")
        refs = [index(row, box), ref("army", f"{stamp} entry; protected field withheld", True),
                ref("tech", "Army entry and civilian occupation fields"),
                ref("code", f"Physical PDF p. {page}; civilian occupation category {code}", True)]
        attrs = {}
        if row == "1":
            attrs["name_variants"] = ["Watt L. Hamilton"]
        if row == "34":
            match = ("The given name, surname and nonshared protected field match the Army entry, which supplies N. "
                     "The 1945 OSS mission roster independently confirms the distinctive full name and Army service.")
            refs.append(ref("hanchulak-roster", "Physical p. 64, item 7; later wartime identity context"))
            attrs["name_variants"] = ["Raymond N. Hanchulak"]
        decisions.append((cid, "accepted", match))
        aid = P + f"army-{row}"
        relationship = "student" if work == "student" else "unknown"
        affiliations.append(dict(key=aid, person_id=pid, relationship_type=relationship, role_title=work,
                                 occupation=None if relationship == "student" else work,
                                 start_date=stamp, end_date=stamp, date_precision="Army-entry observation only",
                                 immediate_pre_oss=False, last_civilian_pre_service=False,
                                 pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence="high_confidence",
                                 source_quality=A, claim_confidence="medium", publication_status="publish_qualified",
                                 research_notes=timing))
        claims.append(dict(key=aid, affiliation_key=aid, person_id=pid,
                           claim_type="other_pre_oss_affiliation" if relationship == "student" else "occupation",
                           claim_text=f"The {stamp} Army entry records {work} as the civilian category.",
                           evidence_paraphrase=f"The Army record gives code {code}. {note}", temporal_assessment=timing,
                           identity_match_assessment=match, match_notes=match, source_quality=A,
                           claim_confidence="medium", publication_status="publish_qualified", sources=refs))
        record(row, pid, name, box, "occupation_only_found", "high_confidence", match,
               f"dated Army entry and codebook, period exact-name work search ({work})", note, len(refs), **attrs)
    for row, pid, name, cid, note in OPEN:
        assessment = "probable" if row == 17 else "ambiguous"
        if cid:
            decisions.append((cid, "probable" if row == 17 else "plausible", note))
        refs = ([ref("index", "Printed p. 191 rows 9 and 23, Box 309; compared as separate filings")] if row == 9
                else [index(row, 309), ref("army", "Candidate comparison; protected field withheld")])
        claims.append(dict(key=P + f"variant-{row}", person_id=pid, claim_type="identity",
                           claim_text="Similar filings or spellings require independent confirmation.",
                           evidence_paraphrase=note, temporal_assessment="No earlier work is established for this filing.",
                           identity_match_assessment=note, match_notes=note, source_quality=A,
                           claim_confidence="medium", publication_status="publish_qualified", sources=refs))
        record(row, pid, name, 309, "needs_identity_review", assessment, note,
               "original index and Army spelling comparison alongside period name and occupation discovery",
               note, len(refs))
    return dict(bundle_version=VERSION, reviewer=REVIEWER, sources=sources, organizations=[], affiliations=affiliations,
                claims=claims, person_updates=people, research_attempts=attempts), decisions


if __name__ == "__main__":
    data, decisions = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, decision, note, REVIEWER, 1) for cid, decision, note in decisions)
