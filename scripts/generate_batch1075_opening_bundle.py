"""Page 165: UCLA faculty evidence and the distinct Gengerelli conflict."""
from __future__ import annotations

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, ROOT, source

OUTPUT = ROOT / "research/evidence-page165-gengerelli-opening_batch-1075_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1075_opening.csv"
P = "b1075-opening-"
ROW11 = "de4ca1be-0206-5922-a608-1e74cf87048d"
ROW12 = "a6d24135-edc0-5027-87c3-878d82f8cf71"
MATCH = ("The distinctive indexed name including the A initial agrees with both contemporary University of California faculty lists and the OSS staff's account. "
         "The OSS source independently gives the Los Angeles campus affiliation and doctorate. The adjacent technician row has a conflicting protected linkage and inherits no occupation.")
DISAGREEMENT = ("This row shows the same printed name and middle initial as the neighboring entry but a technician rank. "
                "Its protected Army field links to a different given name and surname, with no evidence of an alias or a folder-level match.")


def ref(key, locator=None, context=False):
    return dict(source_key=P + key, locator_override=locator, support_type="context_only" if context else "supports")


def build_bundle():
    official = official_sources()
    sources = [dict(official[0], key=P + "index", access_date="2026-11-29",
                    archival_identifier="RG 226, Entry A1-224, Boxes 266–267",
                    locator="PDF p. 165, rows 11–12; the name and rank cells were visually checked",
                    rights_notes="Protected identifiers withheld."),
               dict(official[1], key=P + "army", access_date="2026-11-29",
                    locator="ASNEF.FIN.DAT; controlled comparison for PDF p. 165 row 12 only")]
    cited = (
        ("staff", "https://wellcomecollection.org/works/z9va5p3c",
         "Assessment of Men: Selection of Personnel for the Office of Strategic Services", "OSS Assessment Staff",
         "Rinehart; scan held by Wellcome Collection", "1948",
         "Unnumbered assessment staff list, scan image 0012, and printed p. 4, scan image 0026; Wellcome K41420", A),
        ("uc31", "https://registrar.ucla.edu/file/8b7f9df3-d37f-451c-979d-4647b85425b5",
         "University of California Bulletin, General Catalogue, 1931–1932", "University of California",
         "UCLA Registrar archives", "1931", "Faculty, printed p. 19; Joseph A. Gengerelli, Instructor in Psychology", A),
        ("uc34", "https://registrar.ucla.edu/file/94b71248-24b0-48f3-83bb-5a56bfa2a4a6",
         "University of California Bulletin, General Catalogue, 1934–1935", "University of California",
         "UCLA Registrar archives", "1934", "Psychology, printed p. 198; Joseph A. Gengerelli, Assistant Professor of Psychology", A),
    )
    sources.extend(dict(source(P + key, *params), access_date="2026-11-29") for key, *params in cited)
    organizations = [dict(key="ucla", organization_id="bc75e59c-1f1e-5523-a553-f33cc0e88e44",
                          canonical_name="University of California, Los Angeles", historical_name="University of California at Los Angeles",
                          aliases=["UCLA", "University of California at Los Angeles"], organization_type="university", sector="academia_and_research",
                          city="Los Angeles", state_or_region="California", country="United States",
                          normalization_notes="Student and employment relationships are modeled separately; the historical University of California at Los Angeles wording is preserved in the affiliation.")]
    roles = (
        ("instructor", "instructor in psychology", "1931", "1932", "1931–32", "uc31"),
        ("assistant-professor", "assistant professor of psychology", "1934", "1935", "1934–35", "uc34"),
    )
    affiliations, claims = [], []
    for slug, role, start, end, term, citation in roles:
        key = P + slug
        earliest = f"The {term} catalogue dates the listed appointment, not the exact start or end of tenure."
        timing = earliest + " The OSS staff account places him in OSS work by late 1943, not necessarily on the date of a transfer from academia."
        common = dict(key=key, person_id=ROW11, source_quality=A, claim_confidence="high", publication_status="published")
        affiliations.append(dict(common, organization_key="ucla", organization_name_as_found="University of California at Los Angeles",
                                 employer_name_status="named", role_title=role, relationship_type="employment", start_date=start, end_date=end,
                                 date_precision=f"Appointment attested in the {term} academic catalogue; exact tenure dates unknown",
                                 city="Los Angeles", state_or_region="California", country="United States", pre_oss_temporal_basis="documented_prewar",
                                 identity_confidence="high_confidence", research_notes=timing))
        claims.append(dict(common, affiliation_key=key, claim_type="other_pre_oss_affiliation",
                           claim_text=f"The University of California listed Joseph A. Gengerelli as {role} at Los Angeles in {term}.",
                           evidence_paraphrase=f"The contemporary {term} campus catalogue gives his exact name and faculty appointment. The OSS staff list independently identifies him as a PhD affiliated with the same campus.",
                           identity_match_assessment=MATCH, match_notes=MATCH, temporal_assessment=timing,
                           sources=[ref("index", "PDF p. 165, row 11, Box 267", True), ref(citation), ref("staff")]))
    claims.append(dict(key=P + "army-conflict", person_id=ROW12, claim_type="identity",
                       claim_text="The protected identifier in this Joseph A. Gengerelli row matches a different name in the Army file.",
                       evidence_paraphrase="The Army entry links the field to a different person on its face. The UCLA and OSS material on the adjacent person lacks a shared folder identifier.",
                       identity_match_assessment=DISAGREEMENT, match_notes=DISAGREEMENT,
                       temporal_assessment="The conflicting Army data do not establish pre-OSS employment. The earlier UCLA career is not transferred to this row.",
                       source_quality=A, claim_confidence="conflicting", publication_status="conflicting",
                       sources=[ref("index", "PDF p. 165 row 12, Box 266; name and T-3", True), ref("army")]))
    actions = {
        ROW11: ("high_confidence", MATCH, "documented_prewar_employer_found", False, "high", 4,
                "Examine Box 267 and UCLA's appointment files to date the last civilian post and the start of OSS work."),
        ROW12: ("conflicting", DISAGREEMENT, "conflicting_sources", True, "critical", 5,
                "Compare the Box 266 technician folder with the Box 267 folder and the original Army record. Keep the two separate and do not assign either career until the conflicting field is resolved."),
    }
    return dict(bundle_version="batch-1075-opening-v1", reviewer="Before OSS page 165 records review",
                sources=sources, organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=[dict(person_id=pid, identity_status=confidence, identity_evidence=evidence, research_status=status,
                                     manual_review_required=manual, archival_review_priority=priority, next_action=action)
                                for pid, (confidence, evidence, status, manual, priority, _, action) in actions.items()],
                research_attempts=[dict(key=P + pid, person_id=pid, source_adapter="manual_primary_source_review",
                                        query_text='"Joseph A. Gengerelli", "Joseph Gengerelli" with OSS Planning Staff, Army, University of California, early faculty catalogues and Wellcome K41420; compare the two index entries and the private Army candidate.',
                                        query_variant_type="dated_institutional_and_employer_research", started_at="2026-11-29T02:29:00-05:00",
                                        completed_at="2026-11-29T02:34:35-05:00", outcome="source_reviewed", sources_reviewed=count,
                                        candidate_sources_rejected=int(manual), rejection_reasons=DISAGREEMENT if manual else None,
                                        research_notes=evidence, next_action=action, attempt_number=1,
                                        research_agent_version="before-oss-b1075-opening-v1")
                                   for pid, (_, evidence, _, manual, _, count, action) in actions.items()])


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerow(("candidate_match", "4bff095e-274f-5cc7-bf51-c61814aae562", "conflicting", DISAGREEMENT,
                         "Before OSS page 165 reviewer", "army-page165-opening-v1"))
