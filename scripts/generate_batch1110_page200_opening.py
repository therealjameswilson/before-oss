"""Page 200 opening reviews and a sourced Gulf Oil follow-up."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1108_page198_opening import DATE

P = "b1110-p200-opening-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page200-opening_batch-1110_2026-11-29.json"
CHRISTIANSEN = "3847bf8c-3f23-53db-9336-0acf281168cb"
HECHT = "0d1856d4-7a73-5c2f-956f-60718ef5aa05"
HAYS = "54a0a22c-cae8-5801-81e9-e91100dab860"
C = "C_reputable_contemporary_or_scholarly"
GULF_MATCH = ("The distinct surname, given name and P initial in Box 123 match the full name in the Dartmouth "
              "memorial, which explicitly identifies his OSS service. The 1941 class note names the same classmate "
              "using his given-name variant and extra initials, and the period war directory confirms his Army context. "
              "This does not reconcile the six-digit index field with any separate Army enlistment record.")
GULF_TIMING = ("The April 1941 class note places Christiansen at Gulf Oil in the Boston area. The later memorial "
               "places Gulf employment after Dartmouth and before wartime OSS service; the December 1942 directory "
               "already lists him in the Army. Neither the exact Gulf start and end nor the direct OSS predecessor is established.")
HECHT_MATCH = ("The exact indexed name and a nonshared protected field agree with the Army record. The Judge "
               "Advocate General’s School program gives the same name and a legal training context consistent with "
               "the Army entry's civilian legal category. It does not provide a separate protected identifier.")
HECHT_TIMING = ("The Army entry is dated October 23, 1943 and the law school graduation program July 11, 1944. "
                "Neither document dates his OSS appointment; the roster does not establish his unit, employer, or military specialty.")


def build():
    sources = [dict(s, key=P + k, access_date=DATE) for s, k in zip(official(), ("index", "army", "tech", "codes"), strict=True)]
    sources[0].update(locator="Printed p. 80/34 and p. 200/3,42, Boxes 123, 322 and 323", archival_identifier="RG 226, Entry A1-224")
    sources[2].update(locator="Physical pp. 44–46, Army date and civilian occupation fields")
    sources[3].update(locator="Physical p. 171, printed X: 0-22")
    for k, url, title, publisher, date, loc, quality in (
        ("gulf-1941", "https://archive.dartmouthalumnimagazine.com/article/1941/4/1/1938",
         "Dartmouth Alumni Magazine, Class of 1938 notes", "Dartmouth Alumni Magazine", "1941-04",
         "April 1941 class notes, H. Pete W. Christiansen doing field work for Gulf in or around Boston", C),
        ("war-directory", "https://archive.dartmouthalumnimagazine.com/article/1942/12/1/dartmouth-war-directory",
         "Dartmouth War Directory", "Dartmouth Alumni Magazine", "1942-12",
         "December 1942, Class of 1938 entry, Herbert P. W. Christiansen, AUS", B),
        ("gulf-1946", "https://archive.dartmouthalumnimagazine.com/article/1946/10/1/1938",
         "Dartmouth Alumni Magazine, Class of 1938 notes", "Dartmouth Alumni Magazine", "1946-10",
         "October 1946 section, return to Gulf Oil", C),
        ("memorial", "https://archive.dartmouthalumnimagazine.com/article/1987/4/1/deaths",
         "Deaths: Herbert Peter William Christiansen", "Dartmouth Alumni Magazine", "1987-04",
         "Class of 1938 memorial, paragraphs 1–2, college, Gulf and OSS chronology", B),
        ("jag-roster", "https://tile.loc.gov/storage-services/service/ll/llmlp/2P-19-booklet/2P-19-booklet.pdf",
         "Graduation Exercises: Seventeenth Officer Class, Sixth Officer Candidate Class", "Library of Congress",
         "1944-07-11", "Cover and Sixth Officer Candidate Class list, Donald C Hays and David S Hecht", A),
    ):
        creator = "Army Service Forces, The Judge Advocate General’s School" if k == "jag-roster" else None
        sources.append(dict(source(P + k, url, title, creator, publisher, date, loc, quality), access_date=DATE))

    def ref(k, locator=None, support="context_only"):
        return dict(source_key=P + k, locator_override=locator, support_type=support)

    organizations = [
        dict(key=P + "gulf", organization_id="76347498-a3a5-5a75-9135-36dec8456237",
             canonical_name="Gulf Oil Corporation", historical_name="Gulf Oil Corp.", aliases=["Gulf Oil"],
             organization_type="oil and gas company", sector="business_and_industry", city="Pittsburgh",
             state_or_region="Pennsylvania", country="United States",
             normalization_notes="The contemporary company name is preserved. No modern successor is substituted, and no relationship to another Gulf-branded organization is inferred."),
        dict(key=P + "jag-school", canonical_name="The Judge Advocate General’s School",
             historical_name="The Judge Advocate General’s School", aliases=["JAG School"],
             organization_type="U.S. Army military law school", sector="military", country="United States",
             normalization_notes="The 1944 program identifies Army Service Forces and the Ann Arbor venue. It is not a University of Michigan employment or academic-degree claim."),
    ]
    affiliations = [
        dict(key=P + "gulf-employment", person_id=CHRISTIANSEN, organization_key=P + "gulf",
             organization_name_as_found="Gulf Oil", employer_name_status="named", relationship_type="employment",
             role_title="Field work; formal title not established", date_precision="Documented in April 1941; hire and departure dates unknown",
             state_or_region="Massachusetts", country="United States", pre_oss_temporal_basis="documented_prewar",
             identity_confidence="high_confidence", source_quality=B, claim_confidence="high",
             publication_status="published", research_notes=GULF_TIMING),
        dict(key=P + "hecht-law", person_id=HECHT, relationship_type="unknown", role_title="Legal occupation (lawyer or judge group)",
             occupation="Legal work", start_date="1943-10-23", end_date="1943-10-23",
             date_precision="Single dated occupation observation, not an employment interval",
             pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence="high_confidence",
             source_quality=A, claim_confidence="high", publication_status="publish_qualified", research_notes=HECHT_TIMING),
        dict(key=P + "hecht-jag", person_id=HECHT, organization_key=P + "jag-school",
             organization_name_as_found="The Judge Advocate General’s School", relationship_type="student",
             role_title="Officer candidate course participant", end_date="1944-07-11",
             date_precision="Graduation program date only", city="Ann Arbor", state_or_region="Michigan",
             country="United States", pre_oss_temporal_basis="temporal_relation_uncertain",
             identity_confidence="high_confidence", source_quality=A, claim_confidence="high",
             publication_status="publish_qualified", research_notes=HECHT_TIMING),
    ]
    claims = []

    def claim(person, key, aff, kind, message, match, timing, refs, quality=A, confidence="high", pub="published"):
        claims.append(dict(key=P + key, person_id=person, affiliation_key=P + aff if aff else None,
                           claim_type=kind, claim_text=message, evidence_paraphrase=timing, identity_match_assessment=match,
                           temporal_assessment=timing, source_quality=quality, claim_confidence=confidence,
                           publication_status=pub, match_notes=match, sources=refs))

    grefs = [ref("index", "Printed p. 80/34, Box 123"), ref("gulf-1941", support="supports"),
             ref("memorial", support="supports"), ref("war-directory"), ref("gulf-1946")]
    cref = ref("index", "Printed p. 200/42, Box 323")
    aref = ref("army", "October 23, 1943, civilian field and protected crosswalk", "supports")
    jref = ref("jag-roster", "Sixth Officer Candidate Class, middle right column", "supports")
    hrefs = [cref, aref, ref("codes", "Physical p. 171, printed X; group 0-22", "supports"),
             ref("tech"), jref]
    claim(CHRISTIANSEN, "gulf-claim", "gulf-employment", "other_pre_oss_affiliation",
          "Herbert Christiansen was doing field work for Gulf Oil in the Boston area by April 1941.",
          GULF_MATCH, GULF_TIMING, grefs, B)
    claim(HECHT, "hecht-law-claim", "hecht-law", "occupation",
          "The October 1943 Army entry records civilian work in its lawyer or judge group, without naming an employer.",
          HECHT_MATCH, HECHT_TIMING, hrefs[:4], pub="publish_qualified")
    claim(HECHT, "hecht-student-claim", "hecht-jag", "other_pre_oss_affiliation",
          "A July 1944 program lists David S. Hecht in the Sixth Officer Candidate Class at the Army’s Judge Advocate General’s School.",
          HECHT_MATCH, HECHT_TIMING, [cref, aref, jref], pub="publish_qualified")
    hays = ("The exact name Donald C. Hays appears in a July 1944 Army law graduation program. The program supplies no "
            "matching protected field, OSS context or evidence of a named civilian employer. Do not attach the course yet.")
    claim(HAYS, "hays-candidate", None, "identity", "Army law school candidate for further identity research",
          "The exact-name roster is a lead but needs a second historical identifier.", hays,
          [ref("index", "Printed p. 200/3, Box 322"), jref],
          confidence="low", pub="withheld_low_confidence")
    people, attempts = [], []
    for row, pid, name, n, identity, finding, match, note, reviewed, task in (
        ("80/34", CHRISTIANSEN, "Herbert P. Christiansen", 2, "high_confidence",
         "documented_prewar_employer_found", GULF_MATCH, GULF_TIMING, len(grefs),
         "Retain the Gulf finding; compare Box 123 and wartime orders for a confirmed Army-to-OSS transition and the original protected field."),
        ("200/42", HECHT, "David S. Hecht", 1, "high_confidence", "needs_temporal_review",
         HECHT_MATCH, HECHT_TIMING, len(hrefs),
         "Review Box 323 to date his OSS appointment, confirm the course roster linkage and identify the civilian practice or employer."),
        ("200/3", HAYS, "Donald C. Hays", 1, "probable", "needs_identity_review",
         "The wartime legal training roster has an exact name but no corroborating identifier for this filing.", hays, 2,
         "Compare Box 322 and another Army record before assigning legal training or an earlier occupation."),
    ):
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=match,
            research_status=finding, manual_review_required=True, archival_review_priority="high", next_action=task))
        if pid == CHRISTIANSEN:
            people[-1]["name_variants"] = ["Herbert Peter William Christiansen", "Herbert P. W. Christiansen", "H. Pete W. Christiansen"]
        attempts.append(dict(key=P + "attempt-" + row.replace("/", "-"), person_id=pid, source_adapter="manual_primary_source_review",
            query_text=f'Printed p. {row}: "{name}"; original index, exact surname-first and period variant, institution and Army comparison.',
            query_variant_type="page200_period_and_named_employer_followup", attempt_number=n,
            started_at=DATE + "T17:27:00-05:00", completed_at=DATE + "T17:33:00-05:00",
            outcome="source_reviewed", sources_reviewed=reviewed, research_notes=note,
            next_action=task, research_agent_version=VERSION))
    return dict(bundle_version=VERSION, reviewer="Before OSS period documentation reviewer", sources=sources,
                organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    package = build()
    EvidenceBundle.model_validate(package)
    OUTPUT.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
