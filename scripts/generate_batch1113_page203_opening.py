"""Opening p. 203 evidence: a verified Michigan appointment and two held leads."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1112_page202_opening import B, C, DATE, INDEX, NARA

P = "b1113-p203-opening-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page203-opening_batch-1113_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1113_page203_opening.csv"
PAUL = "230b37e6-76a3-5360-aedd-dc1bc2e04bcf"
CANDIDATE = "97fcac64-c9a1-55e5-a284-74c5eebcfaea"
IDENTITY = ("The distinctive name and a nonshared protected field agree across the OSS filing and the Army reserve entry. "
            "The reserve birth-year field is consistent with the published age in the philosopher's 1962 memorial, "
            "which identifies both the Michigan faculty member and his wartime Army service.")
TIMING = ("The University of Michigan history dates Henle's appointment to 1937 and lists him on its 1940 faculty. "
          "The 1941 academy volume corroborates his institutional affiliation. The known reserve entry is July 1942. "
          "The sources do not establish the final day of civilian employment, an uninterrupted interval, or his OSS detail date.")


def build():
    specs = (
        ("index", INDEX, "OSS Personnel Files from Excel", NARA, NARA, "2010-12-23", "Printed p. 203/33, 36–37, Box 327", A),
        ("army", "https://catalog.archives.gov/id/1263923", "Electronic Army Serial Number Merged File, ca. 1938–1946",
         "Adjutant General's Office", NARA, None, "July 14, 1942 reserve entry; protected-field comparison", A),
        ("mich", "https://quod.lib.umich.edu/cgi/p/pod/dod-idx/philosophy.pdf?c=bicentennial%3Bidno%3D13950886.0002.073%3Bformat%3Dpdf",
         "Philosophy", None, "University of Michigan, Encyclopedic Survey, Bicentennial Edition", "1942",
         "Printed p. 19, faculty of 1940 and 1937 appointments", B),
        ("academy", "https://www.michigan.gov/-/media/Project/Websites/egle/Documents/Programs/GRMD/Catalog/06/GIMDL-MASALV27.PDF?rev=caac5da490b3467c8d1345719a98930d",
         "Papers of the Michigan Academy of Science, Arts and Letters, Volume XXVII", None,
         "Michigan Academy of Science, Arts and Letters, digital copy via State of Michigan", "1941",
         "Editorial committee, philosophy, Paul Henle of the University of Michigan", C),
        ("memorial", "https://api.pageplace.de/preview/DT0400.9781315473246_A41210550/preview-9781315473246_A41210550.pdf",
         "Notes and News: Paul Henle", None, "Contemporary journal notice reproduced in Ancient Philosophy, Routledge Library Editions",
         "1962", "Printed p. 166 and continuation, memorial identifies Army wartime service", C),
        ("pma", "https://pmalibrary.libraryhost.com/repositories/3/archival_objects/171189",
         "Correspondence from Annemarie Henle to Walter Arensberg, 1943 May 3", "Annemarie Henle",
         "Philadelphia Museum of Art Archives", "1943-05-03",
         "WLA_B009_F003_008, Box 9, Folder 3; item description, not the correspondence text", B),
        ("si", "https://sirismm.si.edu/EADpdfs/AAA.pope81.pdf", "Oral history interview with Annemarie Pope: finding aid",
         "Estill Curtis Pennington and Annemarie Henle Pope", "Archives of American Art, Smithsonian Institution",
         "1981-04-21", "AAA.pope81, Creator and Scope and Contents; collection description", B),
        ("radio", "https://www.worldradiohistory.com/Archive-Radex/Radex%2091%2035%2009.pdf",
         "The Radio Index (RADEX), September 1935", None, "The Radio Index; digitized by World Radio History", "1935-09",
         "No. 91, reference to Wolff M. Henius and M.S. Tosari in shortwave observations", C),
        ("swiss", "https://zbcollections.ch/home/api/File/GetFile/?id=d71b011c1a3a4facb48be90f315f7f66-29057&rendition=Original&version=1",
         "Catalogue entry: Wolff M. Henius to Berta Geissmar", None, "Zentralbibliothek Zürich",
         "1923-06-11", "B M: 601, typed letter from Mannheim; description only", B),
    )
    src = [dict(source(P+k, u, t, c, p, d, loc, q), access_date=DATE) for k, u, t, c, p, d, loc, q in specs]
    org = dict(key=P+"mich", organization_id="4ee8a858-3cd1-5a2d-94a7-0d3c7a3fdb3a",
               canonical_name="University of Michigan", historical_name="University of Michigan", aliases=["U-M", "Michigan"],
               organization_type="university", sector="academia_and_research", city="Ann Arbor", state_or_region="Michigan",
               country="United States", normalization_notes="Existing heavily linked canonical organization reused.")

    def ref(k, kind="context_only"):
        return dict(source_key=P+k, support_type=kind)

    def claim(row, person, text, note, keys):
        high = row == 37
        return dict(key=P+f"claim-{row}", person_id=person,
                    claim_type="other_pre_oss_affiliation" if high else "identity",
                    affiliation_key=P+"teaching" if high else None,
                    claim_text=text, evidence_paraphrase=note,
                    identity_match_assessment=IDENTITY if high else note,
                    temporal_assessment=TIMING if high else "Earlier record is a lead; it does not establish a verified pre-OSS affiliation.",
                    source_quality=B, claim_confidence="high" if high else "low",
                    publication_status="published" if high else "withheld_low_confidence",
                    match_notes=IDENTITY if high else note,
                    sources=[dict(ref("index"), locator_override=f"Printed p. 203/{row}, Box 327"),
                             *(ref(k, "supports" if k in ("mich", "academy") else "context_only") for k in keys)])

    records = (
        (33, "b5aa79d5-9005-5a40-af23-864312f09152", "Wolff M. Henius", ["radio", "swiss"],
         "A 1923 archive entry and 1935 radio periodical give the exact name; neither supplies a wartime bridge. The ship association does not establish crew status, the named ship line as employer, or employment by the forwarding company.",
         "Compare Box 327 with crew or passenger lists and wartime records; do not infer paid radio work from the magazine contribution."),
        (36, "8249c54a-a161-5b80-9798-dbeabeb96eb9", "Annemarie Henle", ["pma", "si"],
         "The museum archive names Annemarie Henle in May 1943 and the Smithsonian identifies the art administrator by her birth and married name. The Oregon photo discovery result suggests a Portland role, but those records do not connect the wartime index filing or order employment relative to OSS.",
         "Compare Box 327 with the dated correspondence, Portland Art Museum personnel records and the Smithsonian interview; do not transfer a relative's wartime job."),
        (37, PAUL, "Paul Henle", ["army", "mich", "academy", "memorial"], TIMING,
         "Verify the period between faculty work and the OSS detail, including the independently reported Smith and Northwestern appointments."),
    )
    claims, updates, attempts = [], [], []
    for row, pid, name, keys, note, action in records:
        high = row == 37
        claims.append(claim(row, pid, "Paul Henle joined the University of Michigan philosophy faculty in 1937." if high
                            else "Identity and chronology require corroboration.", note, keys))
        updates.append(dict(person_id=pid, identity_status="high_confidence" if high else "probable",
                            identity_evidence=IDENTITY if high else note,
                            research_status="documented_prewar_employer_found" if high else "needs_identity_review",
                            manual_review_required=True, archival_review_priority="medium" if high else "high", next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 203/{row}: "{name}"; period work, wartime identity, and archive discovery.',
                             query_variant_type="page203_opening_career_and_identity", attempt_number=1,
                             started_at=DATE+"T19:09:00-05:00", completed_at=DATE+"T19:17:00-05:00",
                             outcome="source_reviewed", sources_reviewed=1+len(keys), candidate_sources_rejected=0 if high else 1,
                             rejection_reasons=None if high else note, research_notes=note,
                             next_action=action, research_agent_version=VERSION))
    job = dict(key=P+"teaching", person_id=PAUL, organization_key=P+"mich", organization_name_as_found="University of Michigan",
               relationship_type="employment", employer_name_status="named", role_title="Assistant professor of philosophy",
               occupation="Philosophy professor", start_date="1937", date_precision="Appointed in 1937 and listed on the 1940 faculty",
               city="Ann Arbor", state_or_region="Michigan", country="United States", pre_oss_temporal_basis="documented_prewar",
               identity_confidence="high_confidence", source_quality=B, claim_confidence="high",
               publication_status="published", research_notes=TIMING)
    return dict(bundle_version=VERSION, reviewer="Before OSS page 203 opening reviewer", sources=src, organizations=[org],
                affiliations=[job], claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerow(("candidate_match", CANDIDATE, "accepted", IDENTITY, bundle["reviewer"], VERSION))
