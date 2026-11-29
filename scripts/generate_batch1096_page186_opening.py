"""Reproduce six first research dispositions on printed page 186."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE, MATCH

P = "b1096-p186-open-"
REVIEWER = "Before OSS page 186 opening reviewer"
OUTPUT = ROOT / "research/evidence-page186-gustavson-through-gwiazdowski-opening_batch-1096_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1096_opening.csv"
C = "C_reputable_contemporary_or_scholarly"
GUTHRIE = "880adfbd-d4f5-5073-9c0c-3b1f1c157aa6"
GUYOMARD = "ec509719-4b6a-5cbb-9d93-a898151ed35b"
GUYOT = "d41b695f-506f-5496-8674-b5fd7358bb0a"

ARMY = (
    (1, "b19239f9-3e93-5985-b286-a0567bd6a7c8", "Roy A. Gustavson", 300, "ae2f12e1-3156-57c3-9c0a-c5a5ce15029b", "1943-01-22", "583", 175, "mechanic or repairman, not elsewhere classified", "The occupation is broad. Roy C. and other Gustavson records do not establish his specialty or an earlier workplace."),
    (17, "eda28f67-0c38-5ca8-854d-18f76cc15b8a", "Samuel Gutride", 301, "a805ecb5-9feb-5244-955a-f54f6e1916f6", "1943-07-31", "048", 171, "draftsman", "No employer or branch of drafting is given; Gutridge is a discovery spelling, not an adopted variant."),
    (31, "da12bb2f-67b7-5b99-bb55-eec88b90abdf", "Joseph A. Gwiazdowski", 301, "1767c4f3-156c-5fb7-b673-1b8af2964f4e", "1941-02-07", "149", 171, "clerk or related occupation, not elsewhere classified", "The name and initial match. No office, line of business, or city was substantiated by the parallel directory and wartime searches."),
)


def build_bundle():
    sources = [dict(item, key=P + k, access_date=DATE) for item, k in zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 300–302", locator="Printed PDF p. 186", rights_notes="Original name and notes columns retained; protected fields omitted.")
    sources[3].update(locator="Three-digit civilian occupation groups, physical pp. 171 and 175")
    sources.extend(dict(item, access_date=DATE) for item in (
        source(P + "dart", "https://archive.dartmouthalumnimagazine.com/article/1930/11/1/new-faculty-members", "New Faculty Members", "Dartmouth College",
               "Dartmouth Alumni Magazine", "1930-11", "Named faculty appointment and earlier positions; not an OSS identity link", B),
        source(P + "awm", "https://www.awm.gov.au/visit/exhibitions/stella/detail-p4-i27", "Stella Bowen: Ramon Guthrie", "Australian War Memorial",
               "Australian War Memorial", None, "Biographical note; teaching in the United States and France; not a formal OSS affiliation", B),
        source(P + "sussex", "https://www.plan-sussex-1944.net/en/biographies/guyomard_louis.htm", "Louis Guyomard — Biography", "Plan Sussex association",
               "Plan Sussex 1943–1944", None, "Early wartime biography; French Army service in Morocco before Allied collaboration", C),
        dict(source(P + "shd", "https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/229.pdf#page=93", "Dossiers des agents du Bureau central de renseignements et d'action",
                    "Service historique de la Défense", "Service historique de la Défense; museum-hosted inventory", None,
                    "Physical p. 93; concordant exact name and French file reference for Louis Guyomard", A), archival_identifier="GR 28 P 11 / 48, dossier 2554"),
        source(P + "allies", "https://www.cnd-castille.org/wp-content/uploads/2021/10/infiltrations_into_france.pdf", "History of WWII Infiltrations into France, rev. 103",
               "Marcel Treville", "CND-Castille association", "2021-07-31", "Physical pp. 114 and 155; Allied personnel and French archival citations, identity context only", C),
        source(P + "phratrie", "https://mvr.asso.fr/reseau-phratrie-centrale-phratrie/", "Le réseau Phratrie", "Mémoire Vive de la Résistance",
               "Mémoire Vive de la Résistance", None, "Named chronology of Guyot's earlier French network affiliations", C),
        source(P + "monde", "https://www.lemonde.fr/disparitions/article/2016/05/12/mort-de-la-resistante-jeannette-guyot_4918560_3382.html", "Mort de la résistante Jeannette Guyot", None,
               "Le Monde", "2016-05-12", "Biographical notice; wartime identity, not evidence of civilian employment", C),
    ))
    orgs = [
        dict(key="french-army", organization_id="71c2f723-69fe-5c79-b66a-35a03577d91d", canonical_name="French Army", historical_name="French Army",
             organization_type="armed service", sector="military", country="France", aliases=["Armée de terre"],
             normalization_notes="NARA explicitly describes Bessony as detached from the French Army to OSS. This is a military assignment, not civilian employment."),
        dict(key=P + "cnd", canonical_name="Confrérie Notre-Dame", historical_name="Confrérie Notre-Dame", organization_type="French resistance network",
             sector="unknown", country="France", aliases=["Confrérie Notre Dame", "C.N.D."], normalization_notes="Documented organizational affiliation, not a payroll or private employer."),
        dict(key=P + "phratrie", canonical_name="Phratrie", historical_name="Réseau Phratrie", organization_type="French resistance network", sector="unknown",
             country="France", aliases=["Réseau Phratrie", "Centrale Phratrie"], normalization_notes="Keep Phratrie separate from Confrérie Notre-Dame and from U.S. OSS."),
    ]
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def idx(row, box):
        return ref("index", f"Printed PDF p. 186, row {row}, Box {box}", True)

    def record(row, pid, name, box, status, identity, match, query, note, count, *, action=None, rejection=None, **values):
        action = action or f"Review the original Box {box} papers for an earlier named employer and dated appointment history."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                            archival_review_priority="high", manual_review_required=identity != "high_confidence", next_action=action, **values))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 186/{row}: "{name}"; {query}.', query_variant_type="institutional_period_archive_earlier_work_review",
                             attempt_number=1, started_at=DATE + "T10:34:00-05:00", completed_at=DATE + "T10:38:00-05:00", outcome="source_reviewed",
                             sources_reviewed=count, candidate_sources_rejected=int(bool(rejection)), rejection_reasons=rejection, research_notes=note,
                             next_action=action, research_agent_version="before-oss-b1096-p186-open-v1"))

    def aff(slug, pid, match, statement, evidence, timing, refs, *, confidence="medium", quality=A, kind="other_pre_oss_affiliation", **values):
        common = dict(key=P + slug, person_id=pid, source_quality=quality, claim_confidence=confidence,
                      publication_status="published" if confidence == "high" else "publish_qualified")
        affiliations.append(dict(common, identity_confidence="high_confidence", research_notes=timing, **values))
        claims.append(dict(common, affiliation_key=P + slug, claim_type=kind, claim_text=statement, evidence_paraphrase=evidence,
                           identity_match_assessment=match, match_notes=match, temporal_assessment=timing, sources=refs))

    for row, pid, name, box, _, date, code, physical, role, note in ARMY:
        refs = [ref("army", f"Army entry {date}; protected field withheld"), ref("code", f"Physical PDF p. {physical}, group {code}"),
                ref("tech", context=True), idx(row, box)]
        aff(f"army-{row}", pid, MATCH, f"The {date} Army entry records the civilian category: {role}.", f"Army code {code}. {note}",
            "The observation dates the Army entry, not the full earlier employment interval or an OSS appointment.", refs, kind="occupation",
            role_title=role, occupation=role, relationship_type="unknown", start_date=date, end_date=date,
            date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain")
        record(row, pid, name, box, "occupation_only_found", "high_confidence", MATCH,
               f"exact and variant name, military and earlier work; Army comparison, period sources, and {role} directories", note, 4)

    gh = ("The Dartmouth appointment and museum biography identify the same academic. Their distinctive name matches the index, "
          "but the filing has no grade or protected number and no source examined bridges the academic to the OSS appointment.")
    claims.append(dict(key=P + "guthrie-lead", person_id=GUTHRIE, claim_type="identity", claim_text="The professor Ramon Guthrie is an identity candidate.",
                       evidence_paraphrase="A 1930 faculty notice identifies named prior teaching appointments and work at Dartmouth for the candidate.",
                       identity_match_assessment=gh, match_notes=gh, temporal_assessment="The earlier positions are dated for the professor, not yet linked to this wartime filing.",
                       source_quality=B, claim_confidence="low", publication_status="withheld_low_confidence", sources=[ref("dart"), ref("awm"), idx(9, 300)]))
    record(9, GUTHRIE, "Ramon Guthrie", 300, "needs_identity_review", "probable", gh,
           "exact and separately spaced name; Dartmouth, earlier jobs, OSS and government wartime evidence", "The earlier academic roles are retained as leads but not assigned to this filing on name alone.",
           3, action="Compare the Box 300 personnel file with Dartmouth's contemporaneous staff records before assigning its Arizona, Toulouse or Dartmouth posts.")

    lg = ("The exact Louis Guyomard name and French index note agree with the specialist biography, BCRA inventory and Allied roster. "
          "The latter two share the corroborating archival name form and distinguish the 1944 participant from other French files.")
    aff("guyomard-morocco", GUYOMARD, lg, "Louis Guyomard served with the French Army in Morocco before his 1944 Allied assignment.",
        "The specialist biography places him in the French Army after 1941 and documents a 1942 return to Morocco. Neither a numbered unit nor a civilian employer is specified.",
        "The documented Army affiliation precedes later Allied collaboration. No individual accession date into U.S. OSS, or immediate assignment as such, is established.",
        [ref("sussex"), ref("shd", context=True), ref("allies", "Physical p. 155; exact wartime roster name and documentary references", True), idx(27, 301)],
        quality=C, confidence="high", organization_key="french-army", organization_name_as_found="French army in Morocco", role_title="military service", country="Morocco",
        relationship_type="military_assignment", date_precision="After March 1941; in service by November 1942; exact duty dates unknown",
        pre_oss_temporal_basis="documented_prewar")
    record(27, GUYOMARD, "Louis Guyomard", 301, "needs_temporal_review", "high_confidence", lg,
           "exact name, French BCRA finding aid, Allied personnel roster and earlier civilian or military work", "The wartime affiliation is separate from the later professions in the biography. No named earlier civilian employer or immediate OSS transfer is asserted.", 4)

    jg = ("The French lieutenant entry prints Jeannete; the historical association and the Allied roster compilation give Jeannette Guyot, "
          "a distinctive French participant whose named resistance and Allied affiliations agree. The original clipped spelling is retained.")
    jg_refs = [ref("phratrie"), ref("monde", context=True), ref("allies", "Physical p. 114; filed French wartime identity reference", True), idx(28, 301)]
    for slug, org, text, place, timing in (
        ("guyot-cnd", "cnd", "Confrérie Notre-Dame", None, "Before joining Phratrie, reported by 1942; precise dates unverified"),
        ("guyot-phratrie", "phratrie", "Phratrie", "Lyon", "Reported work in Lyon from 1942 until departure for Britain in 1943; exact dates unknown"),
    ):
        aff(slug, GUYOT, jg, f"Jeannette Guyot was affiliated with the French resistance network {text} before her later Allied work.",
            "The historical association's chronology places Confrérie Notre-Dame first and Phratrie after it. Neither affiliation is recorded as civilian employment.",
            timing + ". Later OSS-linked collaboration does not establish an immediate transfer date.", jg_refs, quality=C, confidence="high",
            organization_key=P + org, organization_name_as_found=text, role_title="resistance network affiliation", relationship_type="professional_affiliation",
            city=place, country="France", date_precision=timing, pre_oss_temporal_basis="documented_prewar")
    record(28, GUYOT, "Jeannete Guyot", 301, "needs_temporal_review", "high_confidence", jg,
           "literal and usual Jeannette spellings, French network history and Allied roster; prewar work and study",
           "Earlier French resistance networks are separated from later Allied collaboration. No formal immediate predecessor, paid civilian job, or unverified prewar profession is assigned.", 4,
           name_variants=["Jeannette Guyot"])

    return dict(bundle_version="batch-1096-p186-open-v1", reviewer=REVIEWER, sources=sources, organizations=orgs,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", candidate, "accepted", MATCH, REVIEWER, 1) for _, _, _, _, candidate, *_ in ARMY)
