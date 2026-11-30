"""Record the 24 remaining first reviews of printed OSS index page 211."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import C, DATE

P = "b1121-p211-closing-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page211-closing_batch-1121_2026-11-29.json"
HOFF = "c00d0f55-c8dd-5834-bc41-55df5542d19e"
HOFFMASTER = "cbae9f7e-bde8-5fbc-9d62-f52d46de3228"
HOFF_IDENTITY = (
    "A wartime OSS board interview names Robert J. Hoff and describes his Army commission. "
    "The protected numeric body agrees with the Box 339 index entry after accounting for "
    "differences in prefix and leading-zero conventions. The identifier is withheld."
)
HOFF_TIMING = (
    "The board interview describes bus-company work as civilian employment and separately dates "
    "his Army entry to April 1941. It gives neither the company name nor dates for the job, "
    "and does not establish that it was his last civilian job or his immediate pre-OSS affiliation."
)
HOFFMASTER_IDENTITY = (
    "The obituary names Paul Richard Hoffmaster and describes wartime Army service. "
    "One Army namesake's 1942 entry is consistent with the commercial-art career, but "
    "two Army name matches remain and no independent evidence links the illustrator to Box 340."
)
HOFFMASTER_TIMING = (
    "The obituary describes his work as an illustrator for the Kaufman Advertising Agency "
    "after moving to Washington in 1937 and before describing wartime Army service. "
    "Exact hiring and departure dates and immediate pre-OSS employment are not established."
)

# Bounded discovery plus index/Army comparison does not establish a negative
# after full protocol or substitute for reviewing an original personnel file.
HOLDS = """1|339|c9d9be24-4bfe-507d-a2c6-5af1fea4ab17|Arne M. Hoff / Arne Hoff|0|unresolved|Norwegian wartime and maritime searches did not connect the exact indexed name to service or employment. The surname and a Norwegian discovery hit cannot establish nationality.|-|Find attested expanded name, locality and service or civilian appointment.
3|339|76821157-d5cd-5e17-8d83-7edb1d13a4f0|Hans H. Hoff / Hans Hoff|0|unresolved|Maritime and archival discovery yielded no corroborated exact identity. Finn Hoff is a separately indexed person; the nearby name is not a substitute biography.|-|Check full middle name and wartime posting or occupation.
9|339|dc5f8cc8-021d-5fa8-b93b-2222f2742720|Anne E. Hoffman / Anne Hoffman / Anne E. Hoffmann|0|ambiguous|A same-name interment lead does not link the woman's wartime work to this filing. Similar surnames and a spouse's service are not corroboration of her identity or employer.|-|Establish a wartime locality and second distinguishing identifier.
10|339|4694d746-3554-5878-b339-f049a2ac3874|Bernice T. Hoffman / Bernice Hoffman / Bernice T. Hoffmann|0|unresolved|Estate and newspaper discovery did not independently associate the exact middle initial with an OSS appointment or dated work; Hoffmann remains only a search spelling.|-|Find wartime locality and an attested name or appointment.
11|339|9613cadc-9ee9-531c-9e52-cd8eed6c773b|Lt. Col. Carl O. Hoffman / Carl Hoffman|1|ambiguous|One exact Army name candidate is a 1946 entry and does not corroborate the indexed field or lieutenant-colonel rank. The entry and its civilian code are not assigned.|-|Find wartime commissioning and assignment orders with a protected-field bridge.
15|339|63d2a1c1-9c9b-5b96-9c38-c90a9c699c9f|John D. Hoffman / John Hoffman|11|ambiguous|Eleven Army name comparisons do not link the protected index field. Same-name military results cover different service eras and supply no tie to this filing.|-|Require two independent wartime identifiers, preferably original assignment and protected-field corroboration.
17|339|bf52d524-564f-5921-b302-43c78dbdeaec|Sgt. Mary A. Hoffman / Mary Hoffman|1|ambiguous|One Army exact-name lead does not corroborate the indexed field. A Pennsylvania same-name legal notice does not identify an OSS sergeant or her earlier job.|-|Find branch, wartime locality or dated promotion before assigning an Army record.
18|339|ec87870b-7953-5e61-a524-ee0adf056338|Phillip A. Hoffman / Philip A. Hoffman / Phillip Hoffman|1|ambiguous|One exact Army name candidate is unlinked. Results using the single-l spelling do not document it as this person's alternate spelling or corroborate the exact indexed line.|-|Check branch, attested spelling and protected field in original paperwork.
19|339|1601692c-130e-5d1d-9ba4-7a36b547823d|R. H. Hoffman / R H Hoffman / R. H. Hoffmann|0|unresolved|An initials-only search and similar wartime Hoffman names did not identify the indexed initials; different initials are not evidence for a name expansion.|-|Find a signed full name, branch and dated appointment.
20|340|cba72799-c515-5430-b6c8-a359300d077e|Ralph Hoffman / Ralph Hoffmann / Ralph Hoffman military|4|ambiguous|Four unlinked Army comparisons and similarly named art-history or command records do not identify the indexed man. Ralph Hoge is a separate index entry.|-|Find a middle name, wartime locality and independent appointment.
21|340|85dbbcc3-c8d9-58b7-908c-8abf9fd0ef80|Ruth F. Hoffman / Ruth Hoffman / Ruth F. Hoffmann|0|unresolved|Directory and wartime-name results do not connect the exact initial to OSS work. Uninitialed or differently initialed entries supply no corroboration.|-|Obtain full wartime name and location before further directory comparisons.
22|340|d4a85f37-8afb-5fc8-afe3-0451b22663e9|Sylvia K. Hoffman / Sylvia Hoffman / Sylvia K. Hoffmann|0|unresolved|A similar wartime name, Sylvia B. Hoffnung, has both a different initial and surname. There is no documented alias or exact employment link.|-|Find wartime locality and attested name spelling.
24|340|fc24a851-46fc-589d-87e1-66b19147e989|Viola S. Hoffman / Viola Hoffman / Viola S. Hoffmann|0|ambiguous|A later court-index namesake does not identify the wartime person or document a job. Differently initialed or uninitialed leads do not corroborate the filing.|-|Verify wartime locality, complete name and employment chronology.
29|340|58b302cd-92e4-56c7-9180-3c800fe60308|Caroline M. Hogan / Caroline Hogan|0|unresolved|Wartime government and name searches found no corroborated connection to the indexed person. Hogan findings with other given names do not identify her as a government employee.|-|Find original civilian or military appointment and wartime locality.
31|340|2b73313e-f62f-54c0-b2b7-14f5fc5f6a3d|James J. Hogan / James Hogan / J. J. Hogan|20|ambiguous|Twenty Army name matches are unlinked. A same-name Coast Artillery roster lead has no independent corroboration in the unnumbered OSS entry.|-|Require two distinguishing wartime identifiers before assigning a unit or civilian job.
32|340|6e4728fb-26e6-5ba1-b972-16aef797cfc6|Ralph M. Hogan / Ralph Hogan|1|ambiguous|An exact-name Army candidate is unlinked; military roster results with the same name do not independently connect the filing or supply a civilian employer.|-|Find a locality and dated service appointment, not just a name match.
34|340|d166c8f8-ecda-5d23-9991-422a4657dad0|Oliver Z. Hoge Jr. / Oliver Hoge Jr. / Oliver Z. Hoge|0|unresolved|Suffix and name searches did not identify a dated civilian or OSS record for Oliver. Ralph Hoge's documented film work belongs to a separate person, and a search expansion of Z is not attested.|-|Find a signed full name and contemporaneous service or civilian record.
36|340|26e88d99-e386-512f-b45c-b34ec19ed094|Elaine V. Hogeland / Elaine Hogeland|0|ambiguous|The other same-name unnumbered filing is in Box 355. An obituary for Marjorie Elaine and a college-register result do not connect either entry or support a merge.|-|Compare both original jackets for the same dated identifiers before merging.
37|355|d8a0b8aa-29dc-52b3-9255-815d7220f214|Elaine V. Hogeland / Elaine Hogeland|0|ambiguous|The other same-name unnumbered filing is in Box 340. Name discovery did not establish a relationship between the two filings or allow borrowing a namesake's biography.|-|Compare both original jackets for the same dated identifiers before merging.
41|340|ae29d01f-ccb1-5aae-b486-345d4f17c257|Pfc. Merle W. Hogue / Merle Hogue|0|unresolved|No exact Army comparator or corroborated employer emerged. Wartime Army and Marine Hogue hits with different given names do not establish this private first class's service history.|-|Confirm branch and spelling against the original record and locate earlier assignment.
42|340|1143c749-b67b-557c-a4c0-6dd28d713477|2nd Lt. Joseph P. Hoguet Jr. / J. Peter Hoguet Jr. / Joseph Hoguet Jr.|1|ambiguous|A suffix-bearing enlisted comparison has no protected bridge to the indexed officer. A later judicial opinion names J. Peter Hoguet Jr. as a director in 1947, not as a pre-OSS employee. The wartime physician without Junior and the sailor Joseph Lynch are not used as career evidence.|hoguet|Find a commissioning order and original jacket before attaching any Army record or civilian work.
46|340|b4f81b25-571c-5eb2-a762-398e181331d3|Joann E. Hohenstine / Jo Ann E. Hohenstine / Joann Hohenstein|0|unresolved|Spacing and surname variants uncovered later or unlinked names, not an independently identified wartime employer. Hohenstein is a discovery spelling only.|-|Find the original signed name and dated locality before expanding the spelling."""


def build():
    index, army, *_ = official()
    sources = [
        dict(index, key=P+"index", access_date=DATE, locator="Printed p. 211, index names, ranks and boxes",
             archival_identifier="RG 226, Entry A1-224, Boxes 339, 340 and 355",
             rights_notes="Protected fields withheld."),
        dict(army, key=P+"army", access_date=DATE, locator="ASNEF.FIN.DAT; page 211 exact-name and protected comparisons"),
        dict(source(P+"board", "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=14",
                    "Office of Strategic Services board interviews", "Office of Strategic Services",
                    "Hoover Institution Library & Archives", None, "PDF image 14, paragraph XLIX, Robert J. Hoff", A),
             document_number="HIA-GOODFELLOW-4-A-9-9-9", access_date=DATE,
             rights_notes="Protected and unrelated details omitted; brief evidence paraphrase only."),
        dict(source(P+"post", "https://www.washingtonpost.com/archive/local/1999/03/27/paul-r-hoffmaster-art-instructor-dies/0a1f1c7c-139d-4fd6-9f84-943822b0c94d/",
                    "Paul R. Hoffmaster, Art Instructor, Dies", None, "The Washington Post", "1999-03-27",
                    "Obituary; move to Washington, advertising work and Army service", C), access_date=DATE),
        dict(source(P+"hoguet", "https://hallapproved.com/us/cases/tax/1958/4700149/",
                    "30 T.C. 580, United States Tax Court", "United States Tax Court", "Hall Approved", "1958",
                    "Printed p. 592; describes a directorship in 1947, after OSS", A), access_date=DATE),
    ]
    people, attempts, affiliations, claims = [], [], [], []
    organizations = [
        dict(key=P+"us-army", organization_id="24cec6d5-c3cc-5dc4-b8c9-10ef805535e9",
             canonical_name="United States Army", historical_name="United States Army",
             aliases=["U.S. Army", "Army of the United States"], organization_type="military branch",
             sector="military", country="United States",
             normalization_notes="Military assignment remains distinct from civilian employment."),
        dict(key=P+"kaufman", canonical_name="Kaufman Advertising Agency", historical_name="Kaufman Advertising Agency",
             organization_type="advertising agency", sector="advertising_and_public_relations",
             city="Washington", state_or_region="District of Columbia", country="United States"),
    ]

    def follow(row, box, pid, name, hits, identity, identity_note, note, citations, step,
               status=None, outcome="source_reviewed", rejected=0):
        action = f"Review Box {box}. {step}"
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=identity_note,
                           research_status=status or ("requires_archival_review" if identity == "unresolved"
                                                      else "needs_identity_review"),
                           manual_review_required=True,
                           archival_review_priority="medium" if identity == "unresolved" else "high",
                           next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=(f'Printed p. 211/{row}, Box {box}: {name}; wartime service and earlier work '
                                         f'discovery; {hits} unlinked exact Army name comparisons.'),
                             query_variant_type="page211_targeted_online_and_bulk_comparison", attempt_number=1,
                             started_at=DATE+"T23:33:00-05:00", completed_at=DATE+"T23:40:00-05:00",
                             outcome=outcome, sources_reviewed=2+len(citations),
                             candidate_sources_rejected=rejected, rejection_reasons=note if rejected else None,
                             research_notes=note, next_action=action, research_agent_version=VERSION))

    def claim(pid, key, identity, assessment, sentence, timing, citation, quality, confidence, publication,
              kind="other_pre_oss_affiliation", **details):
        affiliations.append(dict(key=P+key, person_id=pid, identity_confidence=identity, claim_confidence=confidence,
                                 publication_status=publication, source_quality=quality, research_notes=timing,
                                 pre_oss_temporal_basis="documented_prewar", **details))
        claims.append(dict(key=P+key+"-claim", affiliation_key=P+key, person_id=pid, claim_type=kind,
                           claim_text=sentence, evidence_paraphrase=timing, identity_match_assessment=assessment,
                           temporal_assessment=timing, source_quality=quality, claim_confidence=confidence,
                           publication_status=publication, match_notes=assessment,
                           sources=[dict(source_key=P+k, support_type="supports" if k == citation else "context_only")
                                    for k in (citation, "index", "army")]))

    for line in HOLDS.splitlines():
        row, box, pid, name, hits, identity, note, reviewed, step = line.split("|")
        citations = () if reviewed == "-" else (reviewed,)
        follow(row, box, pid, name, hits, identity, note, note, citations, step, rejected=len(citations))
    follow(4, 339, HOFF, "Robert J. Hoff / Capt. Robert Hoff", 1, "confirmed", HOFF_IDENTITY,
           HOFF_TIMING+" The separate enlisted entry is a name-only candidate and is not assigned.",
           ("board",), "Seek the name of the bus company and verify chronology from the original appointment papers.",
           "occupation_only_found", rejected=1)
    claim(HOFF, "bus", "confirmed", HOFF_IDENTITY,
          "Robert J. Hoff worked as a transportation officer for a bus company that the OSS interview does not name.",
          HOFF_TIMING, "board", A, "confirmed", "published", kind="occupation",
          organization_name_as_found="a bus company", role_title="Transportation officer",
          occupation="Transportation officer", relationship_type="employment", employer_name_status="unnamed",
          date_precision="Civilian work before Army entry; work dates unstated")
    claim(HOFF, "service", "confirmed", HOFF_IDENTITY,
          "The OSS board interview records Robert J. Hoff entering the Army in April 1941.",
          "The wartime interview dates Army entry to April 1941 and recounts his later commission; "
          "it does not date the beginning of his OSS assignment or identify his immediate predecessor assignment.",
          "board", A, "confirmed", "published", organization_key=P+"us-army", organization_name_as_found="Army",
          role_title="Entry into Army service", relationship_type="military_assignment",
          start_date="1941-04", date_precision="Month of Army entry only", country="United States")
    follow(26, 340, HOFFMASTER, "Paul R. Hoffmaster / Paul Richard Hoffmaster", 2, "probable",
           HOFFMASTER_IDENTITY, HOFFMASTER_IDENTITY+" "+HOFFMASTER_TIMING, ("post",),
           "Check the original jacket for identity, wartime rank or posting, and advertising work.",
           "needs_identity_review", "candidate_found")
    claim(HOFFMASTER, "illustrator", "probable", HOFFMASTER_IDENTITY,
          "Paul Richard Hoffmaster worked as an illustrator for the Kaufman Advertising Agency; identification with the index entry is unverified.",
          HOFFMASTER_TIMING, "post", C, "medium", "needs_review", organization_key=P+"kaufman",
          organization_name_as_found="Kaufman Advertising Agency", role_title="Illustrator",
          relationship_type="employment", employer_name_status="named", city="Washington",
          state_or_region="District of Columbia", country="United States",
          date_precision="After move in 1937 and before wartime service in obituary narrative; work dates unstated")
    return dict(bundle_version=VERSION, reviewer="Before OSS page 211 closing reviewer",
                sources=sources, organizations=organizations, person_updates=people,
                research_attempts=attempts, affiliations=affiliations, claims=claims)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
