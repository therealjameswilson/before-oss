"""Document Louis J. Hector's earlier education, not a presumed law employer."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1108_page198_opening import DATE

P = "b1111-p201-hector-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page201-hector_batch-1111_2026-11-29.json"
PERSON = "a27e3490-db51-57c2-9ace-009eeeadffb7"
C = "C_reputable_contemporary_or_scholarly"
B = "B_authoritative_institutional"
D = "D_correlative_or_secondary"
IDENTITY = ("The filed name Louis J. Hector agrees with Louis Julius Hector, whom a biographical register "
            "specifically identifies with OSS, Williams College and Yale Law. The March 1942 publication "
            "confirms the same distinctive education sequence and the National Archives separately names "
            "Louis Hector in Strategic Services Unit correspondence. A separate finding aid uses the middle name James, not Julius.")
TIMING = ("A period publication places the Williams and Yale Law studies before March 1942, before OSS "
          "was established. The Miami law practice is described as an expectation, not an actual job.")
HOLD = ("The November 1943 Morgenthau diary mentions Hector in a manuscript discussion. Thorsheim's history "
        "cites Stettinius Papers, Box 199, on Hector's role drafting a Lend-Lease book. Neither dates his "
        "appointment relative to his OSS entry; the November 1945 SSU letter is later context only.")


def build():
    rows = (
        ("index", "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf",
         "OSS Personnel Files from Excel", "National Archives and Records Administration",
         "National Archives and Records Administration", "2010-12-23", "Printed p. 201/12, Box 324", A),
        ("period", "https://psiu.org/wp-content/uploads/2023/05/Diamond-of-Psi-Upsilon-1942-2.-Vol028-Num3-Mar.pdf",
         "The Diamond of Psi Upsilon", None, "Psi Upsilon Fraternity", "1942-03",
         "Vol. 28, no. 3, printed p. 159, Nu Chapter, Louis Hector, class of 1938", C),
        ("bio", "https://prabook.com/web/louis_julius.hector/60741",
         "Louis Julius Hector", None, "World Biographical Encyclopedia",
         None, "Education and the short summary naming OSS; later law firm not prewar evidence", D),
        ("academy", "https://www.amacad.org/sites/default/files/academy/multimedia/pdfs/publications/bookofmembers/ChapterH.pdf",
         "Members of the American Academy of Arts and Sciences: 1780–2017", "American Academy of Arts and Sciences",
         "American Academy of Arts and Sciences", "2017", "Printed p. 263, full name; election affiliation dates to 1989", B),
        ("ssu", "https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-214.html",
         "Records of the Office of Strategic Services (RG 226): Entry 214", "National Archives and Records Administration",
         "National Archives and Records Administration", None,
         "WN#24716, November 6, 1945 correspondence to Louis Hector, Secretariat, SSU", A),
        ("fdr", "https://nara-media.s3.amazonaws.com/presidential-libraries/roosevelt/FDR-MORGEN/589213/md0955.pdf",
         "Morgenthau Diaries, Book 676", "Henry Morgenthau, Jr.", "Franklin D. Roosevelt Presidential Library",
         "1943-11", "Printed document p. 175, conversation mentioning Louis Hector", A),
        ("thorsheim", "https://www.cambridge.org/core/books/abs/waste-into-weapons/lendlease/FBCC624518BC6EBE9D7A14B37896E7B1",
         "Waste into Weapons: Recycling in Britain during the Second World War", "Peter Thorsheim",
         "Cambridge University Press", None, "Printed p. 137, note 19 cites Stettinius Papers, Box 199, for Hector's drafting role", C),
    )
    sources = [dict(source(P+k, u, t, c, p, d, loc, q), access_date=DATE) for k, u, t, c, p, d, loc, q in rows]
    sources[0]["archival_identifier"] = "RG 226, Entry A1-224, Box 324"
    sources[4]["archival_identifier"] = "RG 226, Entry 214, WN 24716"

    def ref(k, kind="context_only"):
        return dict(source_key=P+k, support_type=kind)

    orgs = [
        dict(key=P+"williams-org", organization_id="894f5b03-776a-591f-bdf0-5b85e8c4f8db",
             canonical_name="Williams College", historical_name="Williams College", organization_type="college",
             sector="academia_and_research", city="Williamstown", state_or_region="Massachusetts", country="United States",
             normalization_notes="Employment is modeled only where teaching is explicitly documented; attendance at other institutions remains distinct."),
        dict(key=P+"yale-law-org", organization_id="779938ea-1d26-5c1f-81a8-9155c71c0a64",
             canonical_name="Yale Law School", historical_name="Yale University Law School",
             aliases=["Yale law faculty", "Yale Law"], organization_type="university law school",
             sector="academia_and_research", city="New Haven", state_or_region="Connecticut", country="United States",
             normalization_notes="Existing organization reused. Student status is not employment."),
    ]
    affiliations, claims = [], []
    for key, org, precision, role, city, region, statement in (
        ("williams", "Williams College", "Class of 1938; dates of attendance unstated", "Student; class of 1938",
         "Williamstown", "Massachusetts", "The wartime issue names Louis Hector as a Williams valedictorian, class of 1938."),
        ("yale-law", "Yale Law School", "Graduation reported by March 1942; attendance dates unstated", "Law student",
         "New Haven", "Connecticut", "A March 1942 publication reports that Louis Hector had graduated from Yale Law School."),
    ):
        affiliations.append(dict(key=P+key, person_id=PERSON, organization_key=P+key+"-org",
                                 organization_name_as_found=org, relationship_type="student", role_title=role,
                                 date_precision=precision, city=city, state_or_region=region, country="United States",
                                 pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                                 source_quality=C, claim_confidence="high", publication_status="published", research_notes=TIMING))
        claims.append(dict(key=P+key+"-claim", person_id=PERSON, affiliation_key=P+key,
                           claim_type="other_pre_oss_affiliation", claim_text=statement, evidence_paraphrase=TIMING,
                           identity_match_assessment=IDENTITY, temporal_assessment=TIMING, source_quality=C,
                           claim_confidence="high", publication_status="published", match_notes=IDENTITY,
                           sources=[ref("index"), ref("period", "supports"), ref("bio"), ref("academy"), ref("ssu")]))
    claims.append(dict(key=P+"lend-lease-chronology", person_id=PERSON,
                       claim_type="other_pre_oss_affiliation", claim_text="Lend-Lease chronology needs archival review.",
                       evidence_paraphrase=HOLD, identity_match_assessment=IDENTITY, temporal_assessment=HOLD,
                       source_quality=C, claim_confidence="low", publication_status="withheld_low_confidence",
                       match_notes=IDENTITY, sources=[ref("index"), ref("fdr"), ref("thorsheim"), ref("ssu")]))
    action = ("Examine Box 324 and Edward R. Stettinius Jr. Papers, Box 199, for the Lend-Lease appointment date "
              "relative to OSS entry; do not substitute the later Miami law firm.")
    return dict(bundle_version=VERSION, reviewer="Before OSS page 201 institutional and wartime records reviewer",
                sources=sources, organizations=orgs, affiliations=affiliations, claims=claims,
                person_updates=[dict(person_id=PERSON, identity_status="high_confidence", identity_evidence=IDENTITY,
                                     name_variants=["Louis Julius Hector"], research_status="needs_temporal_review",
                                     manual_review_required=True, archival_review_priority="high", next_action=action)],
                research_attempts=[dict(key=P+"attempt", person_id=PERSON, source_adapter="manual_primary_source_review",
                                        query_text='Printed p. 201/12: "Louis J. Hector", "Louis Julius Hector"; OSS/SSU archive, wartime law study and Lend-Lease chronology.',
                                        query_variant_type="page201_education_and_lend_lease", attempt_number=1,
                                        started_at=DATE+"T18:16:00-05:00", completed_at=DATE+"T18:21:00-05:00",
                                        outcome="source_reviewed", sources_reviewed=len(sources), candidate_sources_rejected=1,
                                        rejection_reasons="The San Diego Air & Space Museum finding aid expands a different middle name, James; it provides no secure identity bridge.",
                                        research_notes=TIMING+" "+HOLD, next_action=action, research_agent_version=VERSION)])


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
