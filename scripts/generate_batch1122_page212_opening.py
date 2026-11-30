"""Save three sourced first reviews on printed index page 212."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE

P = "b1122-p212-opening-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page212-opening_batch-1122_2026-11-29.json"
ANNEMARIE = "57b8cf30-0550-55a1-a63e-0b0494066ee6"
LOUISE = "019dcb77-a488-51ad-9ada-6b6380314129"
HOLLAND = "a9869059-b4c2-5994-bd94-87c396a7d7fe"

MATERIALS = (
    ("erasmus", "https://www.dbnl.org/tekst/_gid001193301_01/_gid001193301_01_0088.php",
     "Nieuwe Erasmiana", "Johan Huizinga", "De Gids; Digitale Bibliotheek voor de Nederlandse Letteren",
     "1933", "Title and review of the 1933 selected works of Erasmus", C),
    ("chicago", "https://www.lib.uchicago.edu/e/scrc/findingaids/view.php?eadid=ICU.SPCL.GRAYFAMILY",
     "Preliminary Inventory to the Hanna Holborn Gray and Charles Gray Family Collection",
     "University of Chicago Library", "University of Chicago Library Special Collections Research Center",
     None, "Box 2; titled correspondence under Anne-Marie Bettmann and Annemarie Holborn", B),
    ("katz", "https://dokumen.pub/foreign-intelligence-research-and-analysis-in-the-office-of-strategic-services-1942-1945-reprint-2014nbsped-9780674181519-9780674181502.html",
     "Foreign Intelligence: Research and Analysis in the Office of Strategic Services, 1942–1945",
     "Barry M. Katz", "Harvard University Press; online book transcription", "1989",
     "Chapter 2, Central European Section discussion; names Annemarie Holborn in the Biographical Records Section", C),
    ("wellesley", "https://files.core.ac.uk/download/pdf/217002995.pdf",
     "Report of the President 1942", "Wellesley College", "Wellesley College Digital Scholarship and Archive; CORE mirror",
     "1942", "Resignations and Expired Appointments, June 1942; also Publications of the Faculty", A),
    ("bulletin", "https://core.ac.uk/download/pdf/217025401.pdf",
     "1942 Record Number of the Wellesley College Bulletin", "Wellesley College",
     "Wellesley College Digital Scholarship and Archive; CORE mirror", "1942-09",
     "Officers of Instruction and Administration; Louise Wilhelmine Holborn, instructor in history from 1939", A),
    ("reinisch", "https://eprints.bbk.ac.uk/23692/3/23692.pdf",
     "Old Wine in New Bottles? UNRRA and the Mid-Century World of Refugees", "Jessica Reinisch",
     "Birkbeck Institutional Research Online; chapter from Bloomsbury Academic", "2017",
     "Refugee planning discussion and note 23; names Louise W. Holborn in OSS in 1942", C),
    ("ascsa", "https://www.ascsa.edu.gr/index.php/archives/leicester-b.-holland-papers",
     "Leicester B. Holland Papers", "American School of Classical Studies at Athens",
     "American School of Classical Studies at Athens Archives", None, "Biographical Note and Scope and Content", B),
    ("loc", "https://tile.loc.gov/storage-services/service/gdc/scd0002/0014/00142142041/00142142041.pdf",
     "Annual Report of the Librarian of Congress for the Fiscal Year Ending June 30, 1944",
     "Library of Congress", "Library of Congress", "1944",
     "Principal Officers and Staff Committees; Prints and Photographs Division officer entry", A),
    ("memo", "https://www.loc.gov/item/mff000106/",
     "Memorandum from Archibald MacLeish, February 10, 1943", "Archibald MacLeish",
     "Library of Congress", "1943-02-10",
     "Item description; names Leicester Bodine Holland in committee for photographic collections", A),
)
IDENTITIES = {
    ANNEMARIE: ("The wartime institutional history explicitly names Annemarie Holborn in the OSS Biographical Records Section. "
                "The earlier publication credits the distinctive name and the archival correspondence inventory attests Bettmann, "
                "consistent with the printed middle initial. Her professional work is documented independently of her spouse's employment."),
    LOUISE: ("The college bulletin expands Louise W. Holborn to Louise Wilhelmine Holborn and identifies the instructor's discipline. "
             "Reinisch independently uses the same distinctive name, education and relevant field and identifies her OSS service. "
             "This is the Louise W. Holborn line, not either of the adjacent Holborn entries."),
    HOLLAND: ("The personal papers finding aid gives Leicester Bodine Holland's full name, Library of Congress career, "
              "and 1944 OSS work. The 1943 memorandum gives the same expanded name and Library of Congress context. "
              "The distinctive name and matching career support the Box 342 identification."),
}


def org(key, oid, name, kind, city, state=None, country="United States", historical=None, aliases=(), notes=None, sector="academia_and_research"):
    return dict(key=P+key, organization_id=oid, canonical_name=name, historical_name=historical or name,
                organization_type=kind, city=city, state_or_region=state, country=country,
                aliases=list(aliases), normalization_notes=notes, sector=sector)


def build():
    sources = [dict(official()[0], key=P+"index", access_date=DATE, locator="Printed p. 212/6, 8 and 36",
                    archival_identifier="RG 226, Entry A1-224, Boxes 341–342", rights_notes="Protected fields withheld.")]
    sources.extend(dict(source(P+k, url, title, author, repo, day, loc, quality), access_date=DATE)
                   for k, url, title, author, repo, day, loc, quality in MATERIALS)
    organizations = [
        org("wc", "4d27bf23-407b-52dc-8d4a-5862f301b835", "Wellesley College", "college", "Wellesley", "Massachusetts",
            aliases=["Wellesley"], notes="Student attendance is kept separate from employment and does not make the college an employer."),
        org("lc", "11a2ad2b-e917-5a2a-abe3-9c391b43a51a", "Library of Congress", "federal library", "Washington", "District of Columbia",
            aliases=["Library of Congress Photoduplication Service"], sector="federal_government",
            notes="Individual divisions are recorded in historical name and role fields, not treated as separate employing agencies."),
        org("vassar", "7e20f55b-66aa-5e95-968d-39c338c86193", "Vassar College", "college", "Poughkeepsie", "New York",
            notes="Existing canonical organization reused. Teaching appointments and student attendance remain distinct."),
        org("penn", "bcdeff1b-eed3-546e-9cb6-3cc58f6e1e4c", "University of Pennsylvania", "university", "Philadelphia", "Pennsylvania",
            aliases=["Penn"], notes="The historical and canonical names coincide. Teaching appointments and student attendance remain distinct."),
        org("as", "29abce5d-fe96-5ed8-beb4-93560d4604cb", "American School of Classical Studies at Athens",
            "archaeological research and educational institution", "Athens", country="Greece", historical="American School of Classical Studies",
            aliases=["American School of Classical Studies in Greece"], notes="A faculty appointment is separate from fellowship, attendance and excavation participation."),
    ]
    people, attempts, affiliations, claims = [], [], [], []

    def review(row, pid, variants, query, refs, status, note, action):
        people.append(dict(person_id=pid, identity_status="high_confidence", identity_evidence=IDENTITIES[pid],
                           research_status=status, name_variants=variants, manual_review_required=True,
                           archival_review_priority="high" if pid == ANNEMARIE else "medium", next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f"Printed p. 212/{row}; {query}",
                             query_variant_type="page212_dated_institutional_evidence", attempt_number=1,
                             started_at=DATE+"T23:44:00-05:00",completed_at=DATE+"T23:49:00-05:00",
                             outcome="source_reviewed", sources_reviewed=1+len(refs), research_notes=note,
                             next_action=action,research_agent_version=VERSION))

    def affiliation(pid, slug, role, kind, sentence, timing, supporting, context, quality,
                    start, end=None, org_key=None, as_found=None, precision="Years as stated"):
        aff = dict(key=P+slug, person_id=pid, role_title=role, relationship_type=kind, start_date=start,
                   end_date=end, date_precision=precision, pre_oss_temporal_basis="documented_prewar",
                   identity_confidence="high_confidence", claim_confidence="high", publication_status="published",
                   source_quality=quality, research_notes=timing)
        if org_key:
            aff.update(organization_key=P+org_key, organization_name_as_found=as_found)
        if kind == "employment":
            aff["employer_name_status"] = "named"
        affiliations.append(aff)
        claims.append(dict(key=P+slug+"-claim", affiliation_key=P+slug, person_id=pid,
                           claim_type="other_pre_oss_affiliation", claim_text=sentence,
                           evidence_paraphrase=timing, identity_match_assessment=IDENTITIES[pid],
                           temporal_assessment=timing, source_quality=quality, claim_confidence="high",
                           publication_status="published", match_notes=IDENTITIES[pid],
                           sources=[dict(source_key=P+k, support_type="supports") for k in supporting]
                           +[dict(source_key=P+k, support_type="context_only") for k in ("index",*context)]))

    review(6, ANNEMARIE, ["Annemarie Bettmann", "Anne-Marie Bettmann"],
           '"Annemarie B. Holborn", "Annemarie Holborn", "Annemarie Bettmann"; wartime branch history, correspondence finding aid and contemporary review',
           ("erasmus","chicago","katz"), "occupation_only_found",
           "Contemporary review credits co-editing in 1933; the publisher is not necessarily her employer.",
           "Seek Box 341 appointment papers and independent evidence of paid work; do not infer employment with the publisher.")
    affiliation(ANNEMARIE, "erasmus-editor", "Collaborating editor of selected works of Erasmus", "professional_affiliation",
                "Annemarie Holborn collaborated on a 1933 edition of selected works of Erasmus.",
                "The contemporary review names her as a collaborator on the 1933 edition. This documents a scholarly credit, not an employment contract or OSS recruitment date.",
                ("erasmus",), ("chicago","katz"), C, "1933", precision="Publication year only")
    review(8, LOUISE, ["Louise Wilhelmine Holborn"],
           '"Louise W. Holborn", "Louise Wilhelmine Holborn"; Wellesley faculty publications and academic OSS history',
           ("bulletin","wellesley","reinisch"), "documented_prewar_employer_found",
           "Wellesley dates a history instructor appointment from 1939 and includes her in its 1941–42 termination list. The OSS assignment is dated only by year.",
           "Check Box 341 for exact appointment and any intervening or overlapping institution; do not infer direct recruitment from shared year.")
    affiliation(LOUISE, "wellesley-history", "Instructor in history", "employment",
                "Louise W. Holborn taught history at Wellesley College beginning in 1939.",
                "The college bulletin gives 1939 as the start. The annual report lists her under resignations and expired appointments for 1941–42. "
                "Reinisch dates OSS service to 1942 without a more precise transition or a statement of direct recruitment.",
                ("bulletin","wellesley"), ("reinisch",), A, "1939", "1942", "wc", "Wellesley College",
                "Start year; appointment ended during reporting year 1941–42")
    review(36, HOLLAND, ["Leicester Bodine Holland"],
           '"Leicester B. Holland", "Leicester Bodine Holland"; personal papers, 1943 Library memorandum and 1944 staff report',
           ("ascsa","loc","memo"), "documented_prewar_employer_found",
           "The earlier academic jobs and the Library of Congress role are supported. The first appointment date within OSS is not established.",
           "Check Box 342 for the first OSS assignment, possible interim chronology, and an explicit transfer record.")
    affiliation(HOLLAND, "library", "Library of Congress division chief", "employment",
                "Leicester B. Holland held chief roles at the Library of Congress before his documented OSS work.",
                "The personal papers place him with the Library from 1929. The Library's annual report dates the end of his term "
                "as chief of Prints and Photographs to September 30, 1943; the finding aid documents OSS work in 1944 without an exact transition.",
                ("ascsa","loc","memo"), (), A, "1929", "1943-09-30", "lc", "Library of Congress",
                "Library career start by year; exact last day as Prints and Photographs chief")
    for slug, role, start, end, label in (
        ("vassar", "Professor of fine arts", "1925", "1927", "Vassar"),
        ("penn", "Instructor in architectural design and history of architecture", "1913", "1918", "University of Pennsylvania"),
        ("as", "Associate professor of architecture", "1921", "1923", "American School of Classical Studies at Athens"),
    ):
        affiliation(HOLLAND, slug, role, "employment",
                    f"Leicester B. Holland taught at {label} ({start}–{end}).",
                    "Holland's personal papers finding aid dates the teaching work decades before his documented OSS assignment. "
                    "The role is separate from his studies and fellowship.", ("ascsa",), ("memo",), B, start, end, slug, label)

    return dict(bundle_version=VERSION, reviewer="Before OSS page 212 institutional-record reviewer",
                sources=sources, organizations=organizations, person_updates=people,
                research_attempts=attempts, affiliations=affiliations, claims=claims)


if __name__=="__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
