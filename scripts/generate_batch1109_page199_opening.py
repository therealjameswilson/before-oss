"""Record the separately inspected paragraph for Floyd J. Haycox."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1108_page198_opening import DATE

P = "b1109-p199-opening-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page199-opening_batch-1109_2026-11-29.json"
HAYCOX = "47589e8e-da6e-5ded-aa76-6e3daa8f0a0d"
IDENTITY = ("The exact name and protected field agree across the OSS index, contemporaneous OSS "
            "interview and official Army data. The wartime interview explicitly records his OSS reassignment.")
TRANSFER = ("Paragraph CIV says Fifth Army Headquarters in Italy was the direct source of his OSS "
            "assignment on March 22, 1944. It does not say when his headquarters assignment began or what he did there.")
SCHOOL = ("Paragraph CIV reports entering the Army in September 1940 upon graduating high school. "
          "It does not identify the school, exact graduation day, or attendance interval.")
OCCUPATION = ("The September 11, 1940 Army entry gives code 760. The historical table covers both filling "
              "station and parking lot attendants. No employer, specific workplace, or oil-company employment is stated.")


def build():
    sources = [dict(s, key=P + k, access_date=DATE) for s, k in zip(official(), ("index", "army", "tech", "codes"), strict=True)]
    sources[0].update(locator="Printed p. 199/9, Box 320", archival_identifier="RG 226, Entry A1-224, Box 320")
    sources.append(dict(source(P + "minutes", "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full",
        "OSS personnel examination board minutes, Allied Armies in Italy", "Office of Strategic Services",
        "Hoover Institution Library & Archives, Millard Preston Goodfellow papers", "1944-05",
        "HIA-GOODFELLOW-4-A-9-9-9, printed p. 25, paragraph CIV (PDF physical page 25)", A),
        archival_identifier="HIA-GOODFELLOW-4-A-9-9-9", access_date=DATE,
        rights_notes="Cited only for the dated career evidence in Haycox's own paragraph; protected and unrelated data omitted."))

    def ref(key, locator, support="supports"):
        return dict(source_key=P + key, locator_override=locator, support_type=support)

    idx = ref("index", "Printed p. 199/9, Box 320", "context_only")
    minutes = ref("minutes", "Printed p. 25, paragraph CIV only; Army entry and OSS transfer")
    entry = ref("army", "Army entry dated September 11, 1940, protected field compared in private")
    next_action = ("Check the Box 320 file for the high school's name and any independently named civilian employer. "
                   "Do not infer a fuel company from the dated Army code.")
    organizations = [dict(key=P + "fifth-army-hq", canonical_name="U.S. Fifth Army Headquarters",
        historical_name="Fifth Army Headquarters", aliases=["Vth Army Headquarters", "Fifth Army Headquarters"],
        organization_type="Army headquarters", sector="military", country="United States",
        normalization_notes="The 1944 document identifies headquarters in Italy; the United States is the national affiliation, not the assignment location.")]
    affiliations, claims = [], []
    for key, organization, kind, relationship, role, start, end, precision, confidence, country, immediate, note, refs in (
        ("transfer", "fifth-army-hq", "immediate_pre_oss_affiliation", "military_assignment",
         "Headquarters assignment (specific duty not stated)", None, "1944-03-22", "Exact transfer date; start unknown",
         "confirmed", "Italy", True, TRANSFER, [idx, minutes]),
        ("school", None, "other_pre_oss_affiliation", "student", "High-school student (school not named)",
         None, None, "Graduated before Army entry in September 1940; exact date unknown", "confirmed", None, False, SCHOOL, [idx, minutes, entry]),
        ("occupation", None, "occupation", "unknown", "Filling station or parking lot attendant",
         "1940-09-11", "1940-09-11", "Single Army observation; no employment interval",
         "high", None, False, OCCUPATION, [idx, entry, ref("tech", "Civilian occupation field in Army record"),
                                          ref("codes", "Physical p. 174, printed XVII, group 7-60")]),
    ):
        affiliations.append(dict(key=P + key, person_id=HAYCOX, organization_key=P + organization if organization else None,
            organization_name_as_found="Vth Army Headquarters" if organization else None,
            relationship_type=relationship, role_title=role, occupation=role if key == "occupation" else None,
            start_date=start, end_date=end, date_precision=precision, country=country, immediate_pre_oss=immediate,
            pre_oss_temporal_basis="explicit_immediate" if immediate else "documented_prewar", identity_confidence="confirmed",
            source_quality=A, claim_confidence=confidence, publication_status="published", research_notes=note))
        claims.append(dict(key=P + "claim-" + key, person_id=HAYCOX, affiliation_key=P + key, claim_type=kind,
            claim_text=note, evidence_paraphrase=note, identity_match_assessment=IDENTITY,
            temporal_assessment=note, source_quality=A, claim_confidence=confidence, publication_status="published",
            match_notes=IDENTITY, sources=refs))
    updates = [dict(person_id=HAYCOX, identity_status="confirmed", identity_evidence=IDENTITY,
        personnel_category="enlisted_army_personnel", commissioned_officer=False, research_status="occupation_only_found",
        archival_review_priority="high", manual_review_required=True, next_action=next_action)]
    attempts = [dict(key=P + "attempt-9", person_id=HAYCOX, source_adapter="manual_primary_source_review",
        query_text='Printed p. 199/9: "Floyd J. Haycox"; Army entry and code 760; OSS personnel board minutes, paragraph CIV; exact name and variants.',
        query_variant_type="page199_exact_hoover_and_army_corroboration", started_at=DATE + "T17:07:00-05:00",
        completed_at=DATE + "T17:10:00-05:00", attempt_number=1, outcome="source_reviewed", sources_reviewed=5,
        candidate_sources_rejected=2, rejection_reasons=("The Oran transfer and meat-packing role occur in Barker's next "
            "paragraph. The steel-mill work appears in Dillon's separate paragraph. Neither belongs to Haycox."),
        research_notes=TRANSFER + " " + SCHOOL + " " + OCCUPATION, next_action=next_action, research_agent_version=VERSION)]
    return dict(bundle_version=VERSION, reviewer="Before OSS page 199 archival reviewer", sources=sources,
                organizations=organizations, affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    package = build()
    EvidenceBundle.model_validate(package)
    OUTPUT.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
