"""Reproduce six first research dispositions on printed OSS index page 187."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE, MATCH

P = "b1097-p187-open-"
REVIEWER = "Before OSS page 187 opening reviewer"
OUTPUT = ROOT / "research/evidence-page187-hackbarth-through-hahm-opening_batch-1097_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1097_opening.csv"
C = "C_reputable_contemporary_or_scholarly"
HAHM = "5dcdaeaa-9d5e-5111-a30c-3068ff7f541b"
HAGA = "52c4d91a-8d72-5ae6-8d87-2d876eccf736"
HACK = "f23de7b7-1bcd-5eb3-a422-a0b5eb513a10"
HAHM_CANDIDATE = "479de840-9a6b-5b32-a5cc-cb597a016e37"
HAHM_ARMY = ("The December 1944 Army entry spells the surname Hahn and gives private, while the index and two accounts of the wartime officer use Hahm. "
             "The protected field agrees, but the available evidence does not justify adopting the Army spelling, grade chronology or occupational code for this filing.")

ARMY = (
    (4, "8ba68637-2c55-5010-953e-c505cbd05a73", "Elroy L. Hackbarth", 302, "fb426b68-b60a-59ea-9586-df485580b8f5", "1942-10-19", "768", 174,
     "packing, filling, labeling, or related work", "A different-middle-initial namesake does not identify a workplace. The official code does not specify a product, manufacturing employer, or job title."),
    (6, HACK, "Henry C. Hackett", 302, "04d0b480-c4d1-509c-ad2e-4daebf909bba", "1943-04-19", "920", 174,
     "petroleum production", "An initial-free Texas newspaper mention does not show this person's employer. The Army category does not name an oil company, job, location, or particular excavation site."),
    (21, "c97f3fc1-bece-516a-b91d-2b2517211292", "Leo M. Hadley", 303, "35cf32f3-c5dd-58bc-9919-6c73170d8b96", "1943-03-06", "530", 174,
     "plumbing, gas fitting, or steam fitting", "An initial-free, different-conflict military discovery is not evidence of a prior job. The dated Army category names no business or specialty."),
    (26, "c01b06cb-25e8-5c8a-baf9-16d4abdfbb92", "Leroy W. Haertel", 303, "e62b5549-7b3e-5e14-bf78-2cfe329c73a2", "1942-08-06", "306", 172,
     "general farming", "The occupation category does not identify land ownership, a farm, an employer, or a crop. No inference is adopted from the later obituaries or rank difference."),
)


def build_bundle():
    sources = [dict(item, key=P + k, access_date=DATE) for item, k in zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 302–304", locator="Printed PDF p. 187", rights_notes="Original name and index grade observed; protected fields withheld.")
    sources[3].update(locator="Three-digit civilian occupation groups, physical pp. 172 and 174")
    sources.extend(dict(item, access_date=DATE) for item in (
        source(P + "kim", "https://providencemag.com/2016/10/lost-cause-the-american-christians-of-north-korea-in-the-second-world-war/",
               "Lost Cause: The American Christians of North Korea in the Second World War", "Robert S. Kim", "Providence", "2016-10-11",
               "Hahm career paragraph and historical photograph caption; pre-emigration occupations and wartime name/rank", C),
        source(P + "streifer", "https://weihsien-paintings.org/The7Magnificent/BIRD/AIJ_Military_Operation_Eagle.pdf#page=2", "The OSS in Korea: Operation Eagle",
               "Bill Streifer", "American Intelligence Journal; public research copy", None,
               "Physical pp. 2–3; exact Ryong C. Hahm name and captain rank; wartime identity context", C),
        source(P + "pc", "https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.015_%2304_Jun_25_1942.pdf#page=8", "Pacific Citizen, June 25, 1942",
               "Pacific Citizen", "Pacific Citizen newspaper archive", "1942-06-25", "Physical p. 8; New York USO fundraising subcommittee; no evidence of payroll or OSS link", C),
        source(P + "densho", "https://encyclopedia.densho.org/Paul_S._Kochi/", "Paul S. Kochi", None, "Densho Encyclopedia", None,
               "Later relief work; names a Takeshi Haga linked to the Japanese American Committee for Democracy, not proof of the indexed identity", B),
        source(P + "echo", "https://texashistory.unt.edu/ark:/67531/metapth637636/m1/3/", "The Humble Echo, March 12, 1943",
               "The Humble Echo", "Portal to Texas History, University of North Texas Libraries", "1943-03-12", "Printed p. 3; initial-free Henry Hackett, no corroborated employer", C),
    ))
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def idx(row, box):
        return ref("index", f"Printed PDF p. 187, row {row}, Box {box}", True)

    def record(row, pid, name, box, status, identity, match, query, note, count, *, action=None, rejection=None, **values):
        action = action or f"Consult original Box {box} papers for a dated employer and verified pre-OSS chronology."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status, archival_review_priority="high",
                            manual_review_required=identity not in {"confirmed", "high_confidence"} or status == "conflicting_sources", next_action=action, **values))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 187/{row}: "{name}"; {query}.', query_variant_type="institutional_period_archive_earlier_work_review",
                             attempt_number=1, started_at=DATE + "T10:52:00-05:00", completed_at=DATE + "T10:56:00-05:00", outcome="source_reviewed", sources_reviewed=count,
                             candidate_sources_rejected=int(bool(rejection)), rejection_reasons=rejection, research_notes=note, next_action=action,
                             research_agent_version="before-oss-b1097-p187-open-v1"))

    def claim(slug, pid, match, title, evidence, timing, refs, *, confidence="medium", publication="publish_qualified", quality=A, kind="identity", aff=None):
        claims.append(dict(key=P + slug, affiliation_key=aff, person_id=pid, claim_type=kind, claim_text=title, evidence_paraphrase=evidence,
                           identity_match_assessment=match, match_notes=match, temporal_assessment=timing, sources=refs,
                           claim_confidence=confidence, publication_status=publication, source_quality=quality))

    def occupation(slug, pid, match, role, statement, evidence, timing, refs, *, quality=A, **values):
        key = P + slug
        affiliations.append(dict(key=key, person_id=pid, relationship_type="unknown", role_title=role, occupation=role, identity_confidence="high_confidence",
                                 claim_confidence="medium", publication_status="publish_qualified", source_quality=quality, research_notes=timing, **values))
        claim(slug, pid, match, statement, evidence, timing, refs, quality=quality, kind="occupation", aff=key)

    for row, pid, name, box, _, date, code, page, role, note in ARMY:
        refs = [ref("army", f"Army entry {date}; protected field withheld"), ref("code", f"Physical PDF p. {page}, civilian group {code}"),
                ref("tech", context=True), idx(row, box)]
        if pid == HACK:
            refs.append(ref("echo", context=True))
        timing = "The date identifies the Army-entry civilian observation, not the full work interval or an OSS start date."
        occupation(f"army-{row}", pid, MATCH, role, f"The {date} Army entry records the civilian category: {role}.", f"Army code {code}. {note}",
                   timing, refs, start_date=date, end_date=date, date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain")
        record(row, pid, name, box, "occupation_only_found", "high_confidence", MATCH,
               f"exact name and variants, military and earlier work, Army comparison, and {role} employer searches", note, len(refs))

    hg = ("The Pacific Citizen records the exact name Takeshi Haga in 1942 on a New York fundraising subcommittee. A later institutional biography names a "
          "Takeshi Haga in New York organizational work, but neither establishes an independent bridge to the OSS personnel filing.")
    claim("haga-candidate", HAGA, hg, "A 1942 community fundraising listing is a possible identity lead, not an assigned job.",
          "The period notice records a committee listing, not paid employment. The later committee reference does not establish pre-OSS dates.",
          "The 1942 notice is dated; its relation to any OSS assignment is not established.", [ref("pc"), ref("densho", context=True), idx(31, 303)],
          confidence="low", publication="withheld_low_confidence", quality=C)
    record(31, HAGA, "Takeshi Haga", 303, "needs_identity_review", "probable", hg,
           "exact and Japanese name-order variants, wartime community organizations and earlier work; institutional and period evidence",
           "Neither the USO fundraising role, later committee work nor a subsequent literary employer is adopted for the indexed person without an independent bridge.", 3)

    hm = ("Two accounts of the wartime officer give the rare Ryong C. or Ryong Chyun Hahm name and the index's captain grade. "
          "Their published chronology and photo caption distinguish that wartime identity from the unresolved spelling on the separate coded Army entry.")
    refs = [ref("kim"), ref("streifer", context=True), idx(46, 304)]
    for slug, role, city, detail in (("hahm-law", "defense attorney", "Seoul", "practiced law before the Methodist appointment"),
                                     ("hahm-clergy", "Methodist clergyman", "Kaesong", "worked as a Methodist clergyman before emigration")):
        occupation(slug, HAHM, hm, role, f"A published historical account identifies Ryong Chyun Hahm as a {role} in {city} before emigrating.",
                   f"The account says he {detail}. It names no legal employer, specific court office or employing congregation.",
                   "The reported role precedes early-1930s emigration and wartime OSS duty. Exact job dates and his last civilian employer are unknown.",
                   refs, quality=C, city=city, country="Korea", date_precision="Prior to early-1930s emigration; exact work dates unverified", pre_oss_temporal_basis="documented_prewar")
    claim("hahm-army-conflict", HAHM, HAHM_ARMY, "The Army comparison has an unresolved Hahn/Hahm name and grade discrepancy.",
          HAHM_ARMY, "Do not assign the Army occupational code or infer a dated promotion from the two different records.",
          [ref("army", "December 1944 Army entry; protected field withheld"), ref("streifer", context=True), idx(46, 304)],
          confidence="conflicting", publication="conflicting")
    record(46, HAHM, "Ryong C. Hahm", 304, "conflicting_sources", "high_confidence", hm,
           "Ryong C., Ryong Chyun and Korean romanization discovery; wartime officer identity, civilian profession and Army comparison",
           "Legal and Methodist roles are qualified separately from the unresolved name and grade on one candidate. No employer, congregation or service-entry chronology is inferred.",
           4, rejection=HAHM_ARMY, name_variants=["Ryong Chyun Hahm"],
           action="Check Box 304, earlier Korean professional records and original Army orders for appointments, employing institution and the surname discrepancy.")
    return dict(bundle_version="batch-1097-p187-open-v1", reviewer=REVIEWER, sources=sources, organizations=[], affiliations=affiliations,
                claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", candidate, "accepted", MATCH, REVIEWER, 1) for _, _, _, _, candidate, *_ in ARMY)
        writer.writerow(("candidate_match", HAHM_CANDIDATE, "conflicting", HAHM_ARMY, REVIEWER, 1))
