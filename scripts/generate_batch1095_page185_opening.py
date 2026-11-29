"""Reproduce eight first reviews of printed OSS index page 185."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1091_page181_opening import DATE, MATCH

P = "b1095-p185-open-"
REVIEWER = "Before OSS page 185 opening reviewer"
OUTPUT = ROOT / "research/evidence-page185-guidarelli-through-gurian-opening_batch-1095_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1095_opening.csv"
C = "C_reputable_contemporary_or_scholarly"
LOUIS = "13cd560f-9f53-5453-b69d-fd9966476a4f"
JEAN = "eb60c59d-f43c-5a9b-a302-2938aa658d46"
PIERRE = "c90d16e5-63d0-584a-b64a-33cd531b456c"
MURRAY = "18d298b1-5163-5e27-8ee6-c2a9f30f570f"

ARMY = (
    (3, JEAN, "Jean C. Guiet", 298, "d2644c6b-b15d-5f1b-803a-8d8f57547290", "1943-05-26", "992", 304, "student", "The 1943 student group does not name Harvard; the published chronology supplies the university separately."),
    (4, PIERRE, "Pierre Guiet", 299, "4f0bfa82-9261-5985-8785-1171ebaf7cba", "1943-03-11", "002", 170, "actor", "Searches with théâtre, actors' records and the Guiet memoir did not identify a troupe or employer. A later university catalogue is not pre-OSS evidence."),
    (6, "133edb40-622d-594d-9d27-eb0792d2fd63", "Nelson W. Guilbault", 299, "edd6b678-68dc-5871-b6e1-0f7007e62d70", "1942-04-01", "007", 170, "chemist, assayer, or metallurgist", "Exact and initial-free searches did not identify a corroborating firm, laboratory, or occupational specialty."),
    (12, "065e1c9c-380e-5931-8d82-9961c2c0dba0", "Gilbert L. Guinard", 299, "83fbab8b-ea9b-53ff-8574-950f29945fcd", "1941-01-16", "340", 172, "gardener or groundskeeper", "Period and variant searches supplied no named park, cemetery, or private employer. The group alone does not choose among them."),
    (31, "58dada30-17ba-5981-818e-2b2b290b1c76", "Harry Gump", 299, "e640ee2d-f025-5dda-8fef-4c166f330a74", "1943-01-02", "072", 171, "retail manager", "Same-surname liquor retailers are not corroborated for this indexed person. No shop or merchandise is inferred."),
    (40, "c9fee87e-23bd-52a0-a947-0e21b313220f", "Raymond Gurian", 300, "65f2d3c4-d00a-58f2-8230-23bbf08de556", "1942-11-25", "137", 171, "stenographer or typist", "Exact and Ray variant employment searches did not establish a specific office, company or wartime employer."),
)


def build_bundle():
    sources = [dict(item, key=P + k, access_date=DATE) for item, k in zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 298–300", locator="Printed PDF p. 185", rights_notes="Original spellings checked; protected fields omitted.")
    sources[3].update(locator="Three-digit civilian occupation groups, physical pp. 170–172 and 304")
    sources.extend(dict(item, access_date=DATE) for item in (
        source(P + "historynet", "https://historynet.com/daniel-guiet-a-fathers-secret-war/", "Daniel Guiet: A Father's Secret War", "Stephen Harding",
               "HistoryNet", "2019-04-24", "First interview answer: Jean's Harvard and Army chronology; brother Pierre encountered in OSS", C),
        source(P + "memoir", "https://www.perlego.com/book/1530295/dead-on-time-the-memoir-of-an-soe-and-oss-agent-in-occupied-france-pdf", "Dead on Time: The Memoir of an SOE and OSS Agent in Occupied France",
               "Jean Claude Guiet", "The History Press; public preview via Perlego", None, "Publisher description and chapter one preview; earlier schooling and Army, distinct Guiet brothers", B),
        source(P + "fjc", "https://www.fjc.gov/history/judges/gurfein-murray-irwin", "Gurfein, Murray Irwin", "Federal Judicial Center", "Federal Judicial Center", None,
               "Professional Career: federal and county prosecutorial work, civilian practice, and Army OSS service", A),
        source(P + "time", "https://time.com/archive/6779540/crime-fight-against-fear/", "Crime: Fight Against Fear", "TIME", "TIME", "1937-02-01",
               "Big-Game Hunt: names Murray Irwin Gurfein in the contemporary prosecution staff and describes his prior U.S. Attorney office connection", C),
        source(P + "uvm", "https://www.uvm.edu/~rgweb/zoo/archive/catalogue/5758cat_ug.pdf#page=181", "University of Vermont Catalogue, 1957–1958", "University of Vermont", "University of Vermont", "1957",
               "Physical p. 181; a later Pierre Guiet entry, not verified as the indexed wartime person", B),
    ))
    orgs = [
        organization("harvard", "Harvard University", "university", organization_id="45ddf347-21c6-59f5-a8ae-517418adf941", city="Cambridge", state_or_region="Massachusetts",
                     normalization_notes="Existing canonical organization reused; student and employment relationships remain separate."),
        organization("nyda", "New York County District Attorney's Office", "county prosecutor's office", "state_or_local_government",
                     organization_id="9c396f0e-f44b-51b6-bda3-bea8c292236c", city="New York", state_or_region="New York", aliases=["New York County District Attorney's Office"],
                     normalization_notes="The Rackets Bureau role is preserved as a civilian government assignment."),
        organization("sdny", "United States Attorney's Office for the Southern District of New York", "federal prosecutorial office", "federal_government",
                     organization_id="7163d2c9-6110-5479-8631-fb0af35011c2", city="New York", state_or_region="New York",
                     aliases=["U.S. Attorney's Office, Southern District of New York", "Naturalization Control Unit"],
                     normalization_notes="Existing canonical organization reused. Naturalization Control Unit is retained as the unit named in the reviewed personnel evidence."),
        organization("usarmy", "United States Army", "military service", "military", organization_id="28a26f92-78af-5a1a-9c09-a843eb5975b4",
                     aliases=["Army", "Army Airborne"], normalization_notes="Existing primary Army organization reused; Army Airborne and paratrooper wording remains on the individual affiliations."),
    ]
    orgs[1]["historical_name"] = "Office of the District Attorney, New York County"
    orgs[2]["historical_name"] = "U. S. Attorney, Southern District of New York"
    orgs[3]["historical_name"] = "U.S. Army"
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def idx(row, box):
        return ref("index", f"Printed PDF p. 185, row {row}, Box {box}", True)

    def record(row, pid, name, box, status, identity, match, query, note, n, *, rejection=None, action=None, **values):
        action = action or f"Review Box {box} for a dated appointment and any named earlier civilian workplace."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                            archival_review_priority="high", manual_review_required=identity not in {"confirmed", "high_confidence"}, next_action=action, **values))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 185/{row}: "{name}"; {query}.', query_variant_type="institutional_period_archive_earlier_work_review",
                             attempt_number=1, started_at=DATE + "T10:14:00-05:00", completed_at=DATE + "T10:19:00-05:00", outcome="source_reviewed", sources_reviewed=n,
                             candidate_sources_rejected=int(bool(rejection)), rejection_reasons=rejection, research_notes=note,
                             next_action=action, research_agent_version="before-oss-b1095-p185-open-v1"))

    def aff(slug, pid, match, statement, summary, timing, refs, *, confidence="medium", quality=A, kind="other_pre_oss_affiliation", **values):
        common = dict(key=P + slug, person_id=pid, source_quality=quality, claim_confidence=confidence,
                      publication_status="published" if confidence in {"high", "confirmed"} else "publish_qualified")
        affiliations.append(dict(common, identity_confidence="high_confidence", research_notes=timing, **values))
        claims.append(dict(common, affiliation_key=P + slug, claim_type=kind, claim_text=statement, evidence_paraphrase=summary, match_notes=match,
                           identity_match_assessment=match, temporal_assessment=timing, sources=refs))

    for row, pid, name, box, _, date, code, physical, role, note in ARMY:
        if pid == JEAN:
            continue  # The Harvard claim below also cites the dated student observation without duplicating it.
        timing = "The relative dates of civilian work and OSS appointment are not established by an Army-entry code."
        refs = [ref("army", f"Army entry {date}; protected field withheld"), ref("code", f"Physical PDF p. {physical}, group {code}"),
                ref("tech", context=True), idx(row, box)]
        if pid == PIERRE:
            refs += [ref("historynet", context=True), ref("memoir", context=True), ref("uvm", context=True)]
        aff(f"army-{row}", pid, MATCH, f"The {date} Army entry records the civilian category: {role}.", f"Army code {code}. {note}", timing,
            refs, kind="occupation", role_title=role, occupation=role, relationship_type="unknown", start_date=date, end_date=date,
            date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain")
        record(row, pid, name, box, "occupation_only_found", "high_confidence", MATCH,
               f"exact and variant names, earlier employers and wartime sources, Army comparison and {role} directories", note, len(refs),
               rejection="The 1950s academic job is not dated earlier or independently linked to this wartime record." if pid == PIERRE else None)

    return finish(sources, orgs, affiliations, claims, updates, attempts, ref, idx, record, aff)


def finish(sources, orgs, affiliations, claims, updates, attempts, ref, idx, record, aff):
    j = ("The uncommon Jean C. Guiet name and nonshared protected Army field match the indexed filing. His memoir summary and the published interview identify "
         "Jean Claude Guiet with Army and OSS service, independently contextualized by the concordant 1943 student record.")
    common = [ref("memoir"), ref("historynet"), ref("army", "Army entry May 26, 1943; protected field withheld", True), idx(3, 298)]
    aff("jean-harvard", JEAN, j, "Jean Claude Guiet attended Harvard as an undergraduate before Army service in 1943.",
        "The publisher's summary and the interview identify Harvard. The contemporary Army record independently says student, not which school.",
        "The sources place study before Army and OSS service; no degree, paid Harvard role or precise enrollment dates are established.",
        common + [ref("code", "Physical PDF p. 304, student group 992", True)], confidence="high", quality=B,
        organization_key="harvard", organization_name_as_found="Harvard", role_title="undergraduate student", relationship_type="student",
        end_date="1943", date_precision="Study reported up to 1943 Army entry; no degree date", pre_oss_temporal_basis="documented_prewar")
    aff("jean-army", JEAN, j, "Guiet was serving in the U.S. Army when he was sent to join OSS.",
        "The family interview describes withdrawal from Army training for OSS. The published memoir summary corroborates the Army-to-OSS sequence.",
        "The retrospective account explicitly links Army training to departure for OSS. A specific numbered unit or exact transfer date was not established.",
        common, confidence="high", quality=B, kind="immediate_pre_oss_affiliation", organization_key="usarmy", organization_name_as_found="U.S. Army",
        role_title="soldier in training", relationship_type="military_assignment", start_date="1943-05-26",
        date_precision="Army entry day; exact transfer date not verified", immediate_pre_oss=True, pre_oss_temporal_basis="explicit_immediate")
    record(3, JEAN, "Jean C. Guiet", 298, "completed", "high_confidence", j,
           "exact names with or without hyphen, military chronology and civilian role; memoir and interview, Army and codebook",
           "Retain Harvard as student, Army as predecessor, and the later SOE attachment separately. No Smith College job or civilian employer is proved.",
           6, name_variants=["Jean Claude Guiet", "Jean-Claude Guiet"])

    m = ("The FJC chronology agrees with the indexed full name Murray Irwin Gurfein and independently documents Army OSS service. "
         "The 1937 contemporary report spells the full name identically and describes earlier service on the prosecution team and in federal practice.")
    citations = [ref("fjc"), ref("time", context=True), idx(39, 300)]
    aff("gurfein-county", MURRAY, m, "Murray Irwin Gurfein served as a New York County assistant district attorney from 1938 to 1942.",
        "The official judicial career history lists this paid civilian public office before wartime Army OSS service. The earlier 1937 report independently identifies him on the prosecution staff.",
        "This is the last civilian post named before Army service. Both changes appear at year precision only; an immediate OSS transfer from the office is not established.",
        citations, confidence="high", kind="last_civilian_pre_service", organization_key="nyda", organization_name_as_found="Assistant district attorney, New York County, New York",
        role_title="assistant district attorney", occupation="prosecutor", relationship_type="employment", city="New York", state_or_region="New York",
        country="United States", start_date="1938", end_date="1942", date_precision="Career chronology years only",
        last_civilian_pre_service=True, pre_oss_temporal_basis="strongly_date_bounded")
    aff("gurfein-deputy", MURRAY, m, "Gurfein was deputy assistant district attorney in New York County from 1935 to 1938.",
        "The Federal Judicial Center separates the deputy role from his later assistant district attorney appointment; a contemporary article names him on the same era's prosecution staff.",
        "The role is securely earlier than wartime service, not its immediate predecessor.",
        [ref("fjc"), ref("time"), idx(39, 300)], confidence="high", organization_key="nyda", organization_name_as_found="Deputy assistant district attorney, New York County, New York",
        role_title="deputy assistant district attorney", relationship_type="employment", start_date="1935", end_date="1938", city="New York",
        country="United States", date_precision="Career chronology years only", pre_oss_temporal_basis="documented_prewar")
    aff("gurfein-federal", MURRAY, m, "Gurfein was an assistant U.S. attorney in the Southern District of New York from 1931 to 1933.",
        "The Federal Judicial Center names the federal prosecutorial office, distinct from his later county role. A contemporary article confirms he had been in the U.S. Attorney's office.",
        "This is an earlier civilian post, not the last civilian employer or immediate OSS affiliation.",
        [ref("fjc"), ref("time"), idx(39, 300)], confidence="high", organization_key="sdny", organization_name_as_found="Assistant U.S. attorney, Southern District of New York",
        role_title="assistant U.S. attorney", relationship_type="employment", start_date="1931", end_date="1933", city="New York",
        country="United States", date_precision="Career chronology years only", pre_oss_temporal_basis="documented_prewar")
    record(39, MURRAY, "Murray Irwin Gurfein", 300, "verified_employer_found", "high_confidence", m,
           "exact and initial variants, government career official biography, period prosecution staff and wartime assignment",
           "County and federal prosecutorial appointments are named civilian work. Private practice and clerkship are not needed to determine the final dated civilian role; no particular private firm or immediate OSS predecessor is asserted.",
           3, action="Use Box 300 to verify the specific Army-to-OSS appointment date and look for any short intervening assignment.")

    l = ("This page's Guidarelli and page 184's Guadarelli agree on given name, middle initial, box, location and the privately compared field. "
         "A credible spelling variant still does not resolve the original files; both rows remain grouped and separate.")
    record(1, LOUIS, "Louis W. Guidarelli", 298, "needs_identity_review", "ambiguous", l,
           "both spellings with and without W, wartime records, earlier work and the adjacent index page comparison",
           "No dated job is attached. The filed spelling remains unchanged and neither indexed row is merged.",
           1, action="Review both Box 298 files for the authoritative spelling, formal date, and pre-OSS employment history.")

    return dict(bundle_version="batch-1095-p185-open-v1", reviewer=REVIEWER, sources=sources, organizations=orgs,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", candidate, "accepted", MATCH, REVIEWER, 1) for _, _, _, _, candidate, *_ in ARMY)
