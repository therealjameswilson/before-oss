"""Replay the 33 remaining first reviews for NARA personnel index page 173."""
import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT
from scripts.generate_batch1078_gilboy_bundle import DATE
from scripts.generate_batch1083_opening_bundle import MATCH

P = "b1083-p173-close-"
REVIEWER = "Before OSS page 173 reviewer"
OUTPUT = ROOT / "research/evidence-page173-goldberg-through-goldsten_batch-1083_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1083.csv"
ARMY = (
    (6, "504f11bf-d933-5767-a241-21af229c63fc", "Max M. Goldberg", 279, "f5646baf-9201-52d4-9fe4-da570b423de5", "1944-02-26", "097", 171,
     "manager or official, not elsewhere classified", "This umbrella category supplies no type of management, agency or firm."),
    (7, "dbcac694-d808-5a4c-816a-712ed5bdaa2a", "Moe Goldberg", 279, "94283308-4058-5c25-98dd-2d115daf16ee", "1941-06-06", "853", 173,
     "chemical products production work, not elsewhere classified", "The Army group names neither a company nor the specific product. Several veteran notices use the same name; none is used to name an employer."),
    (21, "8a2108b9-2642-5e20-befd-4916cf14d316", "Jacob V. Golder", 280, "5737a702-8324-57e4-a001-258b93ebea03", "1943-07-16", "170", 171,
     "sales clerk", "The category names no store. The August 24, 1944 Newark Post search lead did not independently name this V-initial person or his employer."),
    (30, "250a9ee6-efd6-55a6-8dec-d7bf10655e7c", "Morris Goldman", 280, "9ef308b6-c4f9-558f-bd71-13edf382b48b", "1942-05-15", "022", 171,
     "lawyer or judge", "The category does not distinguish counsel from a judge or name a firm, court or private practice."),
    (35, "3e763c22-7d4c-599d-9cd0-c2008c2e6a62", "Alfred E. Goldschmidt", 280, "d5a73376-8811-5f66-8400-16ed6d9f8d84", "1943-05-17", "180", 171,
     "salesperson selling to consumers", "The Army code does not give an employer, product or shop. Other Alfred Goldschmidt archival names are not independently matched."),
    (38, "0a9fcdb2-d592-5115-8653-56881b9e6982", "James L. Goldsmith", 280, "90301606-b395-5066-9981-598fd2eb4dde", "1940-11-25", "002", 175,
     "actor", "The specialty listing gives no theater, studio or credited production. James Goldsmith service and civil results without the L initial do not establish a separate match."),
    (40, "72412e73-24cf-54af-91bf-1fcf30bd39ac", "Bernard Goldstein", 280, "5a6e4cd1-0641-5497-9dcb-e929d65c1126", "1942-08-12", "074", 171,
     "store buyer or store department head", "The Army group does not distinguish buying from department supervision or name a retailer. Do not transfer the biography of the Warsaw resistance figure."),
)

# Details from first reviews. Located items without an OSS crosswalk remain leads,
# and a failed retrieval or discovery-only result does not count as a reviewed document.
OPEN = """4|570acab4-83bd-5b3e-9ad8-db4e16c3f796|Irving Goldberg|280|1|Irving L. Goldberg; naval service and Dallas law|The LBJ Library interview records the federal judge's own account of Navy legal work, but does not show an OSS transfer. No independent identifier links that interview to Box 280. Do not ascribe his practice or Navy work to the filing, or confuse it with Irving Goldman.
5|db5f68dc-7e97-5ff9-b1c9-a5b535a83f2e|Isadore Goldberg|279|1|Isadore Goldberg; Army transcription; painter and wartime namesakes|An Army entry dated October 15, 1942 agrees on a protected field and the given name, but the damaged surname does not establish Goldberg independently. Separate painter and wartime namesakes do not repair that field. Withhold the Army occupation.
10|9843f674-ee57-563c-a4d1-96dbc03b9a2e|Robert Goldberg|280|0|Robert Goldberg; WWII service, trade, obituaries|Several civil and obituary leads are for later births or supply only a common name. There is no second independently corroborating wartime identifier or dated employment crosswalk for this filing.
12|f5df1825-9cc2-5457-9931-5b164350b032|Joseph Goldberger|280|1|Joseph Goldberger; Public Health Service, Smithsonian dates and wartime names|The Smithsonian's record dates the Public Health Service surgeon's death to 1929. The surgeon cannot be the wartime person on that evidence. No independent source reviewed establishes a job for the Box 280 filing.
14|19382386-085c-5089-ac0d-97df1fcbd554|Melvin L. Goldburg|280|0|Melvin Goldburg; Melvin Goldberg; early films and television trade almanacs|Film-trade almanac search leads returned inaccessible items. The exact indexed surname is Goldburg. Later trade results and a differently spelled obituary did not establish a pre-OSS job or wartime identity for the L-initial filing.
15|95e5cd9e-6872-56eb-a4d3-0ee6c4540f7f|Clear C. Golden|280|0|Clear Golden; Clair Golden; Clare Golden; WWII directories and veterans|The original prints Clear; Clair and Clare were search variants only. No separate dated document from those searches corroborates the C-initial wartime filing or identifies an employer.
16|971a7cd1-5a9b-5df5-9b96-6d292ef5affe|Donald A. Golden|280|0|Donald Golden; wartime aviation, cemetery and work records|Aviation publicity and cemetery leads do not cross-reference the A-initial OSS filing. Neither a wartime aviation unit nor a civilian employer is verified.
17|fca2b262-7961-5a4a-9955-dd839b4040f2|James Golden Jr.|280|0|James Golden Jr.; James Golden without suffix; military and period employment|The obituary leads include men born after the war or men with unsupported middle initials. A suffix alone does not identify this filing. No dated job or separate wartime roster cross-reference was found.
18|4c283df7-5efd-5a1f-b6ee-ed8de7bbccd6|Ira S. Goldenberg|280|0|Ira Goldenberg; legal directory, institutional, and WWII searches|Modern legal-directory and midcentury institutional leads do not cross-reference the S-initial OSS filing. A profession or affiliation cannot be assigned from surname and first initial.
20|5e629532-f22e-54e2-bb4a-49e3b755a6e4|Mary B. Goldenberg|280|0|Mary Goldenberg; directories, newspaper and wartime employment|Civil and obituary leads do not supply an independent wartime identifier and named job for Mary B. Goldenberg. Do not expand the B initial or infer a link from other Goldenberg listings.
22|4bbb8225-17e7-59e4-ba2e-5b29e0ab4bfa|Leonore Goldheir|280|0|Leonore Goldheir; Leonore Goldhair; Leonore Goldher; newspaper and finding aid|The exact spelling survives in the index. The surname variants and Federated Press finding-aid lead did not verify the same person in a dated employment entry. No press affiliation is assigned.
23|7b113bdc-2c81-5ec7-8a8d-7b550a07f837|Sylvia Goldin|280|0|Sylvia Goldin; cemetery, newspaper, and period work leads|Obituary and cemetery leads for Sylvia Goldin do not prove a wartime cross-reference or a dated job for this filing. Do not match on the uninitialed name alone.
24|4bff4164-579e-54ea-9d9c-9d71b5be7536|David Goldknopp|280|0|David Goldknopp; David Goldknop; lieutenant and 1940s roster|The original names a second lieutenant. A Goldknop variant search did not independently document this officer's branch, prior unit or civilian work. Grade alone is not a transfer record.
26|ad5b1dd0-f8b3-58e1-99c8-6428c14d5a61|Barney Goldman|280|0|Barney Goldman; FDNY medal books and prewar firefighting|FDNY medal-book references are leads for a same-name firefighter; no dated prewar appointment or link to the OSS file is established. Do not assign a firehouse or city payroll from the commemorative title.
27|5e5490ed-2500-5260-ba01-c5026b275fee|Elliott J. Goldman|280|0|Elliott Goldman; Elliot J. Goldman; wartime employers, civil and veteran indexes|The single-T civil-index lead and uninitialed cemetery results do not supply a wartime connection and dated occupation. Preserve the double T in the index.
28|951901b8-6f77-5732-bf18-1d71bfa33e55|Frans Goldman|280|0|Frans Goldman; Frans Goldmann; wartime Dutch and Belgian archival discovery|Goldmann and Dutch- and Belgian-archive surname hits did not resolve the exact Frans Goldman filing. Do not assign nationality or a resistance role on that basis.
32|a03f759e-3cab-5acd-ba4d-23d4ec29946b|Sheldon J. Goldman|280|0|Sheldon Goldman; 1940s institutional lists, periodicals and veteran leads|Periodical and veteran-result name leads do not independently verify the J-initial filing or a pre-OSS job. Do not use a similarly named later professional.
33|e3f756ef-b1a2-542a-b5c0-3b694aef8b36|Thomas W. Goldsboro|280|0|Thomas Goldsboro; Thomas Goldsborough; WWI and WWII state military archives|The World War I–era material does not establish an identity link to the W-initial OSS filing. Thomas W. Goldsboro and Laird Shields Goldsborough are separate rows; no employment is transferred from the latter.
36|84add377-ef8f-51f5-9e60-50d102eb6e3a|Bess Goldsmith|280|0|Bess Goldsmith; twentieth-century institutional, legal and obituary discovery|Later Bess Goldsmith indexes and trust-related mentions do not establish a wartime cross-reference or any pre-OSS work.
37|d42bc60f-fc39-5b53-adf1-8ee2a579fb98|Estelle Goldsmith|280|1|Estelle Goldsmith; Philadelphia schools, camp and WWII crosswalk|The community history describes a Philadelphia teacher and camp director of the same name but gives no wartime OSS connection. Do not assign either role or the possible mill affiliation to the Box 280 filing.
39|d88d7909-6306-5661-9f59-076c048e5720|Alvin H. Goldstein|280|1|Alvin Goldstein; Delaware Jewish veterans and wartime unit lists|The Jewish Historical Society of Delaware roster did not identify the H-initial filing. Other theater and cemetery results are not a crosswalk to the indexed private or an earlier occupation.
41|f06fdfe6-006f-5a61-b021-177c5bff34bd|Filmore C. Goldstein|281|1|Filmore Goldstein; Fillmore Goldstein; state medal cards, period notices|The New York State Military Museum medal-card check did not establish a match for the C-initial name. Fillmore was a search form, not a correction or confirmed alias.
43|2075ace2-3f85-5b3c-89d6-f6e667a33921|Herbert Goldstein|281|0|Herbert Goldstein; institutional listings, wartime physics and period occupation|Institutional leads for a later physicist and other same-name records do not cross-reference the OSS filing. Do not project a later Columbia or laboratory appointment back into the war.
44|74f9bfe2-433d-5486-905b-cc88db599625|Lloyd L. Goldstein|281|0|Lloyd Goldstein; aviation memorials, military and professional indexes|Civil and military discovery did not link the L-initial person to a named prior job or posting. Professional and cemetery results using a shorter name were not accepted.
45|076dcd50-9bb4-528f-a0eb-c0582d697056|William Goldstein|281|0|William Goldstein; second lieutenant; World War II roster and employment|The printed rank is second lieutenant. Multiple military leads use the same common name and lack other corroborating identifiers for this filing. Do not match to the later composer or infer a military branch.
46|ef9eec0d-3a3b-534d-af74-e9e8b9d02adb|Mabel S. Goldsten|281|0|Mabel Goldsten; Mabel Goldstein; directory, obituary and newspaper leads|The original prints Goldsten. Goldstein is a search spelling only; neither spelling yielded an independently corroborated wartime identity or earlier employment."""

LEADS = {
    4: "LBJ Library, Irving Goldberg interview I, p. 2, General Counsel of the Navy: https://lbj-discoverlbj-live.s3.amazonaws.com/2025-08/27500879-oh-goldbergi-19691102-1-95-6.pdf",
    12: "Smithsonian, NMAH object 1297154, biographical date: https://www.si.edu/object/joseph-goldberger%3Anmah_1297154",
    14: "Trade-almanac access unavailable during review; do not treat discovery as evidence.",
    26: "Discovery pointer only, official medal booklet: https://www.nyc.gov/assets/fdny/downloads/pdf/about/medal-day-book-2021.pdf",
    37: "Separate same-name identity, JDCC history: https://jdcc.org/estelle-goldsmith-woman-of-the-world/",
    39: "JHS Delaware veterans roster: https://jhsdelaware.org/veterans/",
    41: "New York State Military Museum medal card collection: https://museum.dmna.ny.gov/soldiers-and-sailors/service-records/20060160-dmna-medal-card-collection/G",
}
ACTION = {
    4: "Compare Box 280 with Navy appointment and separation papers before attaching the judge's biography.",
    5: "Compare Box 279 with the original Army card to resolve the damaged part of the name and confirm identity before using the occupational category.",
    12: "Request Box 280 to identify the wartime Joseph Goldberger independently of the prewar surgeon.",
    14: "Compare Box 280 with accessible trade volumes or digitized union, studio and wartime film records. Verify the spelling and original appointment dates.",
    24: "Request Box 280 and officer appointment or transfer orders to establish branch, prior unit and civilian work.",
    26: "Compare Box 280 with wartime service records and the original FDNY appointment rolls.",
    28: "Review Box 280 for language and nationality clues before an item-level search of the relevant national archives.",
    37: "Review Box 280 for identity particulars before checking original school and camp records.",
    45: "Compare Box 281 against officer appointment and transfer orders, using protected identifiers privately.",
}


def build_bundle():
    sources = [dict(item, key=P + slug, access_date=DATE) for item, slug in
               zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 279–281",
                      locator="Printed PDF p. 173, separately preserved index entries")
    sources[1].update(locator="ASNEF.FIN.DAT; date, nonshared protected field and name compared privately")
    sources[3].update(locator="Code No. 30, physical PDF pp. 171, 173, 175")
    updates, attempts, claims, affiliations = [], [], [], []

    def record(row, pid, name, box, identity, status, query, note, reviewed, rejected, action):
        next_action = action or f"Compare Box {box} with an independent period identifier and earlier dated work or service records."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=MATCH if identity == "high_confidence" else note,
                            research_status=status, manual_review_required=identity != "high_confidence",
                            archival_review_priority="high", next_action=next_action))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 173/{row}: "{name}" with OSS, 1940s service and prior work; {query}.',
                             query_variant_type="exact_name_variant_archival_and_period_employment_review",
                             started_at=DATE + "T05:27:00-05:00", completed_at=DATE + "T05:35:00-05:00",
                             outcome="source_reviewed", sources_reviewed=1 + reviewed, candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None, research_notes=" ".join(filter(None, (note, LEADS.get(row)))),
                             next_action=next_action, attempt_number=1, research_agent_version="before-oss-b1083-page173-close-v1"))

    for line in OPEN.splitlines():
        srow, pid, name, sbox, count, query, note = line.split("|")
        row, box = int(srow), int(sbox)
        having_candidate = row in {4, 5, 10, 12, 16, 17, 18, 23, 27, 33, 37, 39, 43, 45}
        status = "requires_archival_review" if row in {12, 14, 15, 20, 22, 24, 28, 36, 46} else "needs_identity_review"
        record(row, pid, name, box, "probable" if row == 5 else "ambiguous", status, query, note, int(count),
               int(having_candidate and row != 5), ACTION.get(row))

    for row, pid, name, box, _cid, day, code, page, role, note in ARMY:
        key = P + f"army-{row}"
        details = dict(key=key, person_id=pid, claim_confidence="medium", source_quality=A, publication_status="publish_qualified")
        timing = "This is a category on the dated Army entry, not a job interval or proof of the last job or unit before OSS."
        affiliations.append(dict(details, identity_confidence="high_confidence", relationship_type="unknown", role_title=role, occupation=role,
                                 start_date=day, end_date=day, date_precision="Army-entry observation only",
                                 pre_oss_temporal_basis="temporal_relation_uncertain", research_notes=timing))
        claims.append(dict(details, affiliation_key=key, claim_type="occupation",
                           claim_text=f"The {day} Army entry records the civilian category: {role}.",
                           evidence_paraphrase=f"The Army entry gives occupation category {code}. {note}",
                           identity_match_assessment=MATCH, match_notes=MATCH, temporal_assessment=timing,
                           sources=[
                               dict(source_key=P + "army", support_type="supports", locator_override=f"Army entry date {day}; protected field withheld"),
                               dict(source_key=P + "code", support_type="supports", locator_override=f"Physical PDF p. {page}, category {code}"),
                               dict(source_key=P + "tech", support_type="context_only"),
                               dict(source_key=P + "index", support_type="context_only", locator_override=f"Printed PDF p. 173 row {row}, Box {box}"),
                           ]))
        record(row, pid, name, box, "high_confidence", "occupation_only_found", f"{role}; private Army entry and codebook",
               note, 2, int(row in {7, 40}), f"Compare Box {box} with a dated employment record for a named employer and the transition to OSS.")

    return dict(bundle_version="batch-1083-page173-close-v1", reviewer=REVIEWER, sources=sources, affiliations=affiliations,
                claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row in ARMY:
            writer.writerow(("candidate_match", row[4], "accepted", MATCH, REVIEWER, "army-page173-close-v1"))
        writer.writerow(("candidate_match", "553b3351-c216-51fd-b966-3b2276530282", "plausible",
                         "Shared protected field and given name; damaged surname still needs comparison with the original card.",
                         REVIEWER, "army-page173-close-v1"))
