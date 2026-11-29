"""Save the named Gloucester employer, preserving the second indexed filing."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1108_page198_opening import DATE
from scripts.generate_batch1111_page201_closing import build as closing

P = "b1111-p201-heckman-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page201-heckman_batch-1111_2026-11-29.json"
PERSON = "0e5885d6-e311-5dc8-9bc9-8aafa58f467f"
OTHER = "185f5d8b-7324-513a-b4dd-53bc334bddf7"
C = "C_reputable_contemporary_or_scholarly"
IDENTITY = ("Two contemporary Gloucester directory scans give the complete indexed form Katherine E. Heckman. "
            "The State Department memorial identifies Gloucester as the hometown of the wartime OSS aide and "
            "supports a consistent secretarial career. The other Box 324 entry lacks a middle initial; no merge or "
            "employment attribution is made for that filing.")
TIMING = ("The two directory editions list her mayoral secretarial role separately. The 1937–38 edition is "
          "clearly earlier than OSS. Directory observations do not establish continuous tenure, an exact leave date, "
          "or whether another job intervened before her OSS service.")


def build():
    context = {s["key"].rsplit("-", 1)[-1]: s for s in closing()["sources"]}
    sources = [dict(context[k], key=P+k) for k in ("index", "state", "dispatch")]
    for edition, leaf, page, side, year in (
        ("1937–1938", 155, 161, "right", 1937),
        ("1941–1942", 92, 94, "left", 1941),
    ):
        sources.append(dict(source(
            P+str(year), f"https://archive.org/details/gloucesteressexc{year}unse/page/n{leaf}/mode/1up",
            f"Gloucester (Essex County, Mass.) City Directory, {edition}", None,
            "Digitized by Sawyer Free Library / NOBLE, via Internet Archive", edition,
            f"Printed p. {page}, {side} column, Katherine E. Heckman; archive scan leaf {leaf}", C), access_date=DATE))
    key = P+"gloucester"
    action = "Review Box 324 and Gloucester municipal personnel records for her last day in office and the separate OSS onboarding date."
    refs = [
        dict(source_key=P+"index", locator_override="Printed p. 201/8, Box 324; middle initial E", support_type="context_only"),
        dict(source_key=P+"1937", support_type="supports"), dict(source_key=P+"1941", support_type="supports"),
        dict(source_key=P+"state", support_type="context_only"), dict(source_key=P+"dispatch", support_type="context_only"),
    ]
    return dict(bundle_version=VERSION, reviewer="Before OSS Gloucester directory reviewer",
        sources=sources,
        organizations=[dict(key=P+"city", canonical_name="City of Gloucester", historical_name="City of Gloucester, Massachusetts",
                            aliases=["Gloucester City Hall", "Gloucester mayor's office"], organization_type="Municipal government",
                            sector="state_or_local_government", city="Gloucester", state_or_region="Massachusetts",
                            country="United States", normalization_notes="Normalize the named Gloucester City Hall office to the municipal employer; do not assign a particular mayor.")],
        affiliations=[dict(key=key, person_id=PERSON, organization_key=P+"city", organization_name_as_found="City Hall",
                          relationship_type="employment", employer_name_status="named", role_title="Secretary to the mayor",
                          occupation="Municipal secretary", date_precision="Listed in the 1937–38 and 1941–42 directory editions; exact tenure unknown",
                          city="Gloucester", state_or_region="Massachusetts", country="United States",
                          pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                          source_quality=C, claim_confidence="high", publication_status="published", research_notes=TIMING)],
        claims=[dict(key=key+"-claim", person_id=PERSON, affiliation_key=key,
                     claim_type="other_pre_oss_affiliation",
                     claim_text="Katherine E. Heckman worked as secretary to the mayor of Gloucester, Massachusetts.",
                     evidence_paraphrase="The 1937–38 and 1941–42 Gloucester directories list Katherine E. Heckman as the mayor’s secretary at City Hall.",
                     identity_match_assessment=IDENTITY, temporal_assessment=TIMING,
                     source_quality=C, claim_confidence="high", publication_status="published",
                     match_notes=IDENTITY, sources=refs)],
        person_updates=[dict(person_id=PERSON, identity_status="high_confidence", identity_evidence=IDENTITY,
                             research_status="documented_prewar_employer_found", manual_review_required=True,
                             archival_review_priority="medium", next_action=action)],
        research_attempts=[dict(key=P+"follow-up", person_id=PERSON, source_adapter="manual_primary_source_review",
                                query_text='Printed p. 201/8: "Katherine E. Heckman"; Gloucester prewar city directories, exact initial and named City Hall role.',
                                query_variant_type="page201_heckman_municipal_directory", attempt_number=2,
                                started_at=DATE+"T18:31:00-05:00", completed_at=DATE+"T18:35:00-05:00",
                                outcome="source_reviewed", sources_reviewed=len(refs),
                                research_notes=IDENTITY+" "+TIMING, next_action=action, research_agent_version=VERSION)])


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
