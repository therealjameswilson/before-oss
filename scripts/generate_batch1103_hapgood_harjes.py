"""First page 193 reviews: the Provincetown director and the Harjes namesakes."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE
from scripts.generate_batch1097_page187_opening import C

P = "b1103-hh-"
VERSION = "before-oss-b1103-hapgood-harjes-v1"
OUTPUT = ROOT / "research/evidence-hapgood-harjes_batch-1103_2026-11-29.json"
HAPGOOD = "b17c3beb-90c0-5cb3-bee3-0e5f72653587"
HARJES = "be64cf3e-0ef3-5e9e-9574-910aecedc924"
HAPGOOD_MATCH = (
    "The original gives Charles Hutchi Hapgood, with the middle name visibly truncated. Yale's finding aid "
    "names Charles Hutchins Hapgood and explicitly records his wartime OSS work. The Keene profile identifies "
    "the same academic and wartime affiliation; the local archive independently identifies his directorship."
)
HAPGOOD_TIME = (
    "Yale places the administrative job before his wartime positions, and accounts place the center's "
    "organization in the late 1930s. No dated hire, resignation or OSS entry document makes this immediate."
)
HARJES_MATCH = (
    "The printed index gives Henry Herman Harjes without a suffix. The elder banker of that name died "
    "in 1926. A later auction provenance account explicitly mentions a Henry Herman Harjes Jr. with "
    "wartime OSS service, so he is the stronger candidate; the relationship still requires an archival match."
)
HARJES_TIME = (
    "The auction account describes the younger man as a deputy director at Morgan & Cie in Paris in its narrative "
    "of a prewar car, but gives no independently documented job interval or transfer date. Do not attribute the "
    "elder man's earlier Morgan, Harjes & Co. partnership to the indexed person."
)


def build():
    index = dict(official()[0], key=P + "index", access_date=DATE, locator="Printed p. 193; rows 5 and 46",
                 archival_identifier="RG 226, Entry A1-224, Boxes 312–313")

    def src(slug, url, title, creator, repository, date, locus, quality):
        return dict(source(P + slug, url, title, creator, repository, date, locus, quality), access_date=DATE)

    sources = [
        index,
        src("yale", "https://ead-pdfs.library.yale.edu/1500.pdf",
            "Guide to the Charles H. Hapgood Papers", "Sandra Markham", "Beinecke Library, Yale University",
            "2008", "YCAL MSS 283, p. 4 (biography) and p. 31, Box 35, folder 664 (American Handcrafts)", B),
        src("town", "https://provincetownhistoryproject.org/PDF/mun_000_1174b-scrapbook-1-name-index.pdf",
            "Scrapbook 1 name index", "Provincetown History Project", "Provincetown History Project",
            None, "MUN0001174B, Hapgood entry points to scrapbook item 1-10", B),
        src("keene", "https://commons.keene.edu/files/original/d6ec209b9d24b8355e47dbdbb258d80f9c471451.pdf",
            "Prof Profile: Charles Hapgood", "Mary Graeme", "The Monadnock, Keene State College",
            "1963-09-26", "Faculty profile; calls the center's directorship four years and describes later OSS work", C),
        src("building", "https://galleryschoolhouse.com/about",
            "About: Schoolhouse Gallery", "Schoolhouse Gallery", "Schoolhouse Gallery",
            None, "Historic building section; dates the community center campaign to 1936", "D_correlative_or_secondary"),
        src("west", "https://fraser.stlouisfed.org/files/docs/publications/nfr/commercialwest/commercialwest_19270101.pdf",
            "Morgan’s Paris Branch to Change Name", "Commercial West", "FRASER, Federal Reserve Bank of St. Louis",
            "1927-01-01", "Printed p. 22, the 1926 death of the elder Herman Harjes and Paris firm's renaming", C),
        src("bonhams", "https://electronicsandbooks.com/edt/manual/Art/Magazine/Bonhams%20Magazine%20UK/2016%2046%20B-21305-0-2%20201603.pdf",
            "Bonhams Magazine, issue 46", "Bonhams Magazine", "Bonhams, digitized magazine copy",
            "2016", "Printed p. 20: prewar Bugatti provenance, Henry Herman Harjes Jr.; role and service need independent confirmation",
            "D_correlative_or_secondary"),
    ]

    def ref(slug, locus=None, relation="supports"):
        return dict(source_key=P + slug, locator_override=locus, support_type=relation)

    def filing(row, box):
        return ref("index", f"Printed p. 193, row {row}, Box {box}", "context_only")

    org = dict(key=P + "center", canonical_name="Provincetown Community Center",
               historical_name="Provincetown Community Center", organization_type="community center",
               sector="labor_nonprofit_and_religion", city="Provincetown", state_or_region="Massachusetts",
               country="United States", normalization_notes="Historic community center; not merged with later occupants of the building.")
    aff = dict(key=P + "director", person_id=HAPGOOD, organization_key=org["key"],
               organization_name_as_found="Provincetown Community Center", role_title="Director",
               occupation="Community center director", relationship_type="employment", employer_name_status="named",
               date_precision="Late 1930s; approximate interval, first and last employment dates not established",
               city="Provincetown", state_or_region="Massachusetts", country="United States",
               immediate_pre_oss=False, last_civilian_pre_service=False, pre_oss_temporal_basis="documented_prewar",
               identity_confidence="high_confidence", claim_confidence="high", source_quality=B,
               publication_status="published", research_notes=HAPGOOD_TIME)
    claims = [
        dict(key=aff["key"], person_id=HAPGOOD, affiliation_key=aff["key"], claim_type="other_pre_oss_affiliation",
             claim_text="Charles Hutchins Hapgood directed the Provincetown Community Center before his wartime OSS work.",
             evidence_paraphrase="Yale records a prior administrative job at the center. The town's scrapbook index names him as director.",
             identity_match_assessment=HAPGOOD_MATCH, match_notes=HAPGOOD_MATCH, temporal_assessment=HAPGOOD_TIME,
             source_quality=B, claim_confidence="high", publication_status="published",
             sources=[filing(5, 312), ref("yale"), ref("town"), ref("keene", relation="context_only"),
                      ref("building", relation="context_only")]),
        dict(key=P + "handcraft-lead", person_id=HAPGOOD, claim_type="occupation",
             claim_text="A reported handcraft commission role remains a separate lead.",
             evidence_paraphrase="The campus profile reports service on a handcraft commission in 1940. Yale lists correspondence "
                                 "with Eleanor Roosevelt on American Handcrafts, which is not itself an appointment.",
             identity_match_assessment=HAPGOOD_MATCH, match_notes=HAPGOOD_MATCH,
             temporal_assessment="A 1940 program is reported, without a verified official title, dated appointment, or immediate-transfer record.",
             source_quality=C, claim_confidence="low", publication_status="withheld_low_confidence",
             sources=[filing(5, 312), ref("keene"), ref("yale", "p. 31, Box 35 folder 664", "context_only")]),
        dict(key=P + "harjes-lead", person_id=HARJES, claim_type="identity",
             claim_text="The elder banker is excluded; the younger namesake has a wartime lead.",
             evidence_paraphrase="Commercial West dates the elder partner's death and the post-death bank renaming. A much later "
                                 "provenance article names the younger Harjes in both a Paris banking role and wartime OSS.",
             identity_match_assessment=HARJES_MATCH, match_notes=HARJES_MATCH, temporal_assessment=HARJES_TIME,
             source_quality="D_correlative_or_secondary", claim_confidence="low",
             publication_status="withheld_low_confidence",
             sources=[filing(46, 313), ref("west", relation="contradicts"), ref("bonhams")]),
    ]
    notes = [
        (HAPGOOD, 5, 312, "Charles Hutchi Hapgood", "documented_prewar_employer_found", "high_confidence",
         HAPGOOD_MATCH, "Yale, town scrapbook index, college newspaper, and building history", 5,
         HAPGOOD_TIME + " Keep the reported Putney teaching and handcraft appointment as follow-ups pending records.",
         "Consult Box 312 and YCAL MSS 283 Box 35 to date the center appointment and identify any intervening handcraft or federal role.",
         {"name_variants": ["Charles Hutchins Hapgood", "Charles H. Hapgood"]}),
        (HARJES, 46, 313, "Henry Herman Harjes", "needs_identity_review", "probable",
         HARJES_MATCH, "exact name and Junior variant, contemporary trade press and later provenance item", 3,
         HARJES_TIME,
         "Consult Box 313 and the Paris firm's staff records for the younger man's role and service dates.",
         {}),
    ]
    people, attempts = [], []
    for pid, row, box, name, status, identity, match, inquiry, reviewed, result, action, extra in notes:
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                           manual_review_required=True, archival_review_priority="high", next_action=action, **extra))
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 193/{row}, Box {box}, "{name}": {inquiry}.',
                             query_variant_type="page193_archival_and_period_context",
                             started_at=DATE + "T13:47:00-05:00", completed_at=DATE + "T13:52:00-05:00",
                             attempt_number=1, outcome="source_reviewed", sources_reviewed=reviewed,
                             candidate_sources_rejected=int(pid == HARJES), rejection_reasons=result if pid == HARJES else None,
                             research_notes=result, next_action=action, research_agent_version=VERSION))
    return dict(bundle_version=VERSION, reviewer="Before OSS page 193 archival reviewer",
                sources=sources, organizations=[org], affiliations=[aff], claims=claims,
                person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    result = build()
    EvidenceBundle.model_validate(result)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
