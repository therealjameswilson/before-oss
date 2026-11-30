"""Replay the first page 207 review without changing the original printed name."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE

P = "b1117-p207-hoshide-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page207-hoshide_batch-1117_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1117_page207_hoshide.csv"
PERSON = "562ce43a-5894-5fce-816c-857a19ab5677"
CANDIDATE = "8ec68f5d-1097-5b2b-8a42-7d036eaf67db"
IDENTITY = ("The rendered index places Hideo in the last-name column and Hoshicle in the first-name column. "
            "Its nonshared protected field agrees exactly with the Army entry under Hoshide, Hideo. "
            "Hideo Hoshide identifies his OSS service in his oral history; both contemporary newspapers agree on that name.")
NEXT = ("Review Box 332 for the precise OSS appointment date and recruitment sequence, and the Minidoka newspaper's "
        "administrative records for appointment or pay terms. Keep the indexed name in the source fields.")
PAPERS = (
    ("courier40", "https://downloads.densho.org/ddr-densho-96/ddr-densho-96-698-mezzanine-d2cf279e2e.pdf",
     "The Japanese American Courier, September 28, 1940", "The Japanese American Courier", "1940-09-28",
     "Sports page masthead, Hideo Hoshide credited as sports editor, Densho item ddr-densho-96-698", C),
    ("courier41", "https://downloads.densho.org/ddr-densho-96/ddr-densho-96-720-mezzanine-1317f9bf79.pdf",
     "The Japanese American Courier, March 1, 1941", "The Japanese American Courier", "1941-03-01",
     "Sports page masthead, Hideo Hoshide credited as sports editor, Densho item ddr-densho-96-720", C),
    ("minidoka-may", "https://downloads.densho.org/ddr-densho-119/ddr-densho-119-86-mezzanine-7d661c2a1b.pdf",
     "The Minidoka Irrigator, May 6, 1944", "The Minidoka Irrigator", "1944-05-06",
     "p. 2, credits Hideo Hoshide as guest editor, Densho item ddr-densho-119-86", C),
    ("minidoka-sept", "https://downloads.densho.org/ddr-densho-119/ddr-densho-119-102-mezzanine-fdfc95d4f4.pdf",
     "The Minidoka Irrigator, September 16, 1944", "The Minidoka Irrigator", "1944-09-16",
     "p. 6, credits Hideo Hoshide as editor-in-chief, Densho item ddr-densho-119-102", C),
    ("oral", "https://ddr.densho.org/media/ddr-densho-1000/ddr-densho-1000-185-6-transcript-6b3818fc83.htm",
     "Hideo Hoshide Interview II, segment 6", "Hideo Hoshide, interviewed by Tom Ikeda", "2006-02",
     "Densho Visual History Collection, ddr-densho-1000-185-6, first-person recollection of OSS service", B),
    ("narrator", "https://ddr.densho.org/narrators/209/", "Hideo Hoshide, narrator profile",
     "Densho", None, "Prewar Courier work, Minidoka incarceration and recruitment chronology", B),
)


def build():
    index, army, *_ = official()
    sources = [dict(index, key=P+"index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Box 332",
                    locator="Printed p. 207/2, Box 332; original column values retained"),
               dict(army, key=P+"army", access_date=DATE,
                    locator="ASNEF.FIN.DAT, entry dated December 2, 1944; nonshared private match")]
    sources.extend(dict(source(P+k, url, title, author, "Densho Digital Repository", day, loc, q), access_date=DATE)
                   for k, url, title, author, day, loc, q in PAPERS)
    orgs = [
        dict(key=P+"courier", canonical_name="The Japanese American Courier", historical_name="The Japanese American Courier",
             organization_type="community newspaper", sector="journalism_and_media", city="Seattle",
             state_or_region="Washington", country="United States"),
        dict(key=P+"irrigator", canonical_name="The Minidoka Irrigator", historical_name="The Minidoka Irrigator",
             organization_type="incarceration-center newspaper", sector="journalism_and_media", city="Hunt",
             state_or_region="Idaho", country="United States",
             normalization_notes="Newspaper at the Minidoka incarceration camp. Not a statement about federal employment or pay."),
    ]
    people = [dict(person_id=PERSON, identity_status="high_confidence", identity_evidence=IDENTITY,
                   name_variants=["Hideo Hoshide"], research_status="documented_prewar_employer_found",
                   manual_review_required=True, archival_review_priority="high", next_action=NEXT)]
    attempts = [dict(key=P+"attempt", person_id=PERSON, source_adapter="manual_primary_source_review",
                     query_text='Printed p. 207/2: "Hoshicle Hideo", "Hideo Hoshide"; OSS and Army; Densho interview; Courier and Irrigator mastheads.',
                     query_variant_type="protected_field_and_contemporary_editorial_mastheads", attempt_number=1,
                     started_at=DATE+"T21:25:40-05:00", completed_at=DATE+"T21:30:00-05:00",
                     outcome="source_reviewed", sources_reviewed=len(sources),
                     research_notes="Two dated editorial roles are supported. Neither is marked last civilian or immediately prior to OSS. "
                     "The Army entry does not date first OSS service.", next_action=NEXT, research_agent_version=VERSION)]
    claims, affiliations = [], []

    def ref(k, kind="supports"):
        return dict(source_key=P+k, support_type=kind)

    def claim(k, kind, statement, note, q, refs, linked=None):
        claims.append(dict(key=P+k, person_id=PERSON, affiliation_key=linked, claim_type=kind,
                           claim_text=statement, evidence_paraphrase=note, identity_match_assessment=IDENTITY,
                           temporal_assessment=note, source_quality=q, claim_confidence="high",
                           publication_status="published", match_notes=IDENTITY, sources=refs))

    claim("identity", "identity", "The printed index variant is linked to the documented name Hideo Hoshide.",
          "The printed Hoshicle Hideo filing remains intact. The identity crosswalk does not set an OSS appointment date.",
          A, [ref("index"), ref("army"), ref("oral"), ref("courier40")])
    for k, org, found, relation, role, date, city, state, sentence, timing, refs in (
        ("sports-editor", "courier", "The Japanese American Courier", "employment", "Sports editor", "1940-09-28",
         "Seattle", "Washington", "Hideo Hoshide worked as a sports editor for The Japanese American Courier.",
         "The newspaper mastheads attest his role in September 1940 and March 1941. Densho describes prewar work. "
         "The beginning, end and final civilian employer are not established.",
         [ref("courier40"), ref("courier41"), ref("narrator")]),
        ("camp-editorial", "irrigator", "The Minidoka Irrigator", "professional_affiliation", "Guest editor; later editor-in-chief",
         "1944-05-06", "Hunt", "Idaho", "The Minidoka Irrigator credits Hoshide as guest editor in May and editor-in-chief in September 1944.",
         "Two mastheads document roles during his incarceration at Minidoka, preceding the recruitment described by Densho. "
         "These observations do not establish continuous tenure, an employer of record, pay, or his immediately prior role.",
         [ref("minidoka-may"), ref("minidoka-sept"), ref("narrator")]),
    ):
        key = P+k
        affiliations.append(dict(key=key, person_id=PERSON, organization_key=P+org,
                                 organization_name_as_found=found, relationship_type=relation, role_title=role,
                                 start_date=date, date_precision="Earliest checked masthead; tenure dates unknown",
                                 city=city, state_or_region=state, country="United States", pre_oss_temporal_basis="documented_prewar",
                                 identity_confidence="high_confidence", source_quality=C, claim_confidence="high",
                                 publication_status="published", research_notes=timing))
        claim(k+"-claim", "other_pre_oss_affiliation", sentence, timing, C, [ref("index", "context_only"), *refs], key)
    return dict(bundle_version=VERSION, reviewer="Before OSS page 207 opening reviewer", sources=sources,
                organizations=orgs, affiliations=affiliations, claims=claims,
                person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerow(("candidate_match", CANDIDATE, "accepted", IDENTITY, bundle["reviewer"], VERSION))
