"""Open page 195 with three separately supported Harris identities and timelines."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE

P = "b1105-p195-open-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page195-opening_batch-1105_2026-11-29.json"
WHITNEY = "0d1bda83-f9d1-5fa0-ac2b-93a16f6f9be4"
HUNTINGTON = "a829c27b-0162-5656-a3bd-fcf77646015e"
GARRARD = "bb709a28-fc52-530b-a26f-125baa3a93e4"
MATCH = ("The exact indexed Whitney R. Harris matches the university memorial, which directly identifies his OSS assignment. "
         "The earlier Washington University account corroborates his Pacific Navy service and transfer, and his alma mater corroborates his dated legal education and civilian practice.")


def build():
    sources = [dict(official()[0], key=P + "index", access_date=DATE, locator="Printed p. 195, Boxes 315–316",
                    archival_identifier="RG 226, Entry A1-224, Boxes 315 and 316")]

    def src(k, url, title, author, publisher, date, locator, quality=B, **extra):
        sources.append(dict(source(P + k, url, title, author, publisher, date, locator, quality), access_date=DATE, **extra))

    src("memorial", "https://law.wustl.edu/wp-content/uploads/2018/10/Whitney-R-Harris-memorial-program.pdf", "Whitney R. Harris memorial program",
        None, "Washington University School of Law", "2010", "Biographical section; names the law partnership and dates practice to 1936–1942")
    src("washington-u", "https://becker.wustl.edu/static-files/arb/007-RG031-S25-WUmagazine/RG031-S25-V77-N02-Summer-2007.pdf",
        "Creating Peace Through Justice", None, "Washington University in St. Louis Magazine", "2007",
        "Vol. 77, no. 2, Summer 2007, printed p. 34, The road to Nuremberg; reports Navy line service and assignment to OSS in 1945")
    src("uw", "https://magazine.washington.edu/60-years-after-prosecuting-nazis-at-nuremberg-whitney-harris-is-ready-to-revisit-the-past/",
        "60 years after prosecuting Nazis at Nuremberg, Whitney Harris is ready to revisit the past", "Eric McHenry",
        "University of Washington Magazine", "2006-09-01", "Biography; University of Washington, Berkeley, Los Angeles practice and Navy sequence")
    src("field", "https://www.cia.gov/readingroom/docs/CIA-RDP13X00001R000100410007-2.pdf",
        "Field Report by Mr. Huntington Harris, with Secretariat forwarding memorandum", "OSS Secretariat and Huntington Harris",
        "CIA Reading Room, OSS Collection", "1944-12-20", "Memorandum to William J. Donovan and first pages of the attached report; wartime OSS identity",
        A, document_number="CIA-RDP13X00001R000100410007-2")
    src("entry216", "https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-216.html",
        "Records of the Office of Strategic Services (RG 226): Entry 216", "National Archives and Records Administration",
        "National Archives", None, "Finding aid items WN 24941, 24942 and 24950; the last item describes an April 8, 1943 letter",
        A, archival_identifier="RG 226, Entry 216, WN 24950")
    src("virginia", "https://legacylis.virginia.gov/cgi-bin/legp604.exe?941+ful+SJ68+pdf=", "Virginia Senate Joint Resolution No. 68: On the death of Huntington Harris",
        "General Assembly of Virginia", "Virginia Legislative Information System", "1994",
        "Preamble, wartime service and postwar civic and business accounts; dates and chronology of civilian employers not stated", A)
    src("fbi", "https://documents.theblackvault.com/documents/fbifiles/Society_of_Former_Special_Agents_of_FBI-HQ-11_text.pdf",
        "Society of Former Special Agents of the FBI, Headquarters file 11", "Society of Former Special Agents of the FBI",
        "FBI-released records, via The Black Vault", None, "Retrospective Puerto Rico item lists Garrard Harris and 1940–48; sequence relative to OSS not stated")
    src("cemetery", "https://www.interment.net/data/us/pr/puerto-rico/veterans-burials/records.php?page=308",
        "Puerto Rico veterans burials, page 308", None, "Interment.net transcription", None,
        "Garrard Harris record, exact name, Navy lieutenant, World War II; independent identity association still needed",
        "D_correlative_or_secondary")
    organizations = [
        dict(key=P + "firm", canonical_name="Goodspeed, McGuire, Harris, and Pfaff", historical_name="Goodspeed, McGuire, Harris, and Pfaff",
             organization_type="law partnership", sector="law", city="Los Angeles", state_or_region="California", country="United States",
             normalization_notes="The Washington University memorial names the partnership. No successor firm or employment at a similarly named firm is inferred."),
        dict(key=P + "navy", organization_id="72039334-3be1-5674-b788-41418310030a", canonical_name="United States Navy",
             historical_name="United States Navy", aliases=["U.S. Navy"], organization_type="military branch", sector="military", country="United States",
             normalization_notes="Military service is separate from civilian employment."),
    ]
    affiliations, claims, people, attempts = [], [], [], []

    def ref(k, loc=None, relation="context_only"):
        return dict(source_key=P + k, locator_override=loc, support_type=relation)

    indexed_whitney = ref("index", "Printed p. 195/40, Box 316")
    for slug, org, original, role, relationship, claim_type, text, basis, timing, citations, extra in (
        ("civilian", "firm", "Goodspeed, McGuire, Harris, and Pfaff", "Attorney and partner", "employment", "last_civilian_pre_service",
         "Harris practiced with Goodspeed, McGuire, Harris, and Pfaff in Los Angeles from 1936 to 1942, before entering the Navy.",
         "strongly_date_bounded", "The institutional accounts date the civilian practice from 1936 to Navy entry in 1942. No departure day is stated.",
         [ref("memorial", relation="supports"), ref("washington-u", relation="supports"), ref("uw")],
         dict(start_date="1936", end_date="1942", city="Los Angeles", state_or_region="California", date_precision="Years only")),
        ("navy-to-oss", "navy", "U.S. Navy", "Naval line officer, Pacific theater", "military_assignment", "immediate_pre_oss_affiliation",
         "The Navy assigned Harris to OSS in 1945 after service as a line officer in the Pacific theater.",
         "explicit_immediate", "The Navy preceded and made the OSS assignment. The records do not specify its exact date or the final ship or unit. His naval status did not necessarily end with assignment to OSS.",
         [ref("washington-u", relation="supports"), ref("memorial", relation="supports")],
         dict(start_date="1942", date_precision="Year entered Navy; 1945 transfer dated by year in the university account")),
    ):
        affiliations.append(dict(key=P + slug, person_id=WHITNEY, organization_key=P + org, organization_name_as_found=original,
                                 role_title=role, relationship_type=relationship, country="United States" if slug == "civilian" else None,
                                 employer_name_status="named" if slug == "civilian" else None, immediate_pre_oss=slug != "civilian",
                                 last_civilian_pre_service=slug == "civilian", pre_oss_temporal_basis=basis, identity_confidence="high_confidence",
                                 claim_confidence="high", source_quality=B, publication_status="published", research_notes=timing, **extra))
        claims.append(dict(key=P + slug + "-claim", person_id=WHITNEY, affiliation_key=P + slug, claim_type=claim_type,
                           claim_text=text, evidence_paraphrase=text, identity_match_assessment=MATCH, match_notes=MATCH,
                           temporal_assessment=timing, source_quality=B, claim_confidence="high", publication_status="published",
                           sources=[indexed_whitney, *citations]))

    def outcome(row, pid, name, box, status, identity, public, private, query, citations, next_action, priority="high", **extras):
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=public, research_status=status,
                           archival_review_priority=priority, manual_review_required=priority != "low", next_action=next_action, **extras))
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 195/{row}, Box {box}: "{name}". {query}',
                             query_variant_type="page195_archival_and_civilian_chronology", attempt_number=1,
                             started_at=DATE + "T15:01:00-05:00", completed_at=DATE + "T15:04:00-05:00", outcome="source_reviewed",
                             sources_reviewed=1 + len(citations), research_notes=private, next_action=next_action, research_agent_version=VERSION))
        if pid != WHITNEY:
            claims.append(dict(key=P + f"identity-{row}", person_id=pid, claim_type="identity", claim_text=public,
                               evidence_paraphrase=private, identity_match_assessment=private, match_notes=private,
                               temporal_assessment="An immediate predecessor and named civilian employer are not established.",
                               source_quality=A if pid == HUNTINGTON else B, claim_confidence="high" if pid == HUNTINGTON else "low",
                               publication_status="published" if pid == HUNTINGTON else "withheld_low_confidence",
                               sources=[ref("index", f"Printed p. 195/{row}, Box {box}"), *citations]))

    outcome(40, WHITNEY, "Whitney R. Harris", 316, "verified_employer_found", "high_confidence", MATCH, MATCH,
            '"Whitney R Harris" and "Whitney Robson Harris"; OSS, Navy chronology, period law firm and institutional sources.',
            [ref("memorial"), ref("washington-u"), ref("uw")],
            "Check Box 316 and Navy orders for the exact date of the transfer and the last ship or unit.", "low",
            personnel_category="commissioned_naval_officer", commissioned_officer=True)
    hunt_note = "The original OSS memorandum and archival finding aid name Huntington Harris during OSS service; neither establishes his preceding affiliation."
    outcome(21, HUNTINGTON, "Huntington Harris", 315, "requires_archival_review", "high_confidence", hunt_note,
            "The rare name matches the field report and the Entry 216 inventory cites missions and signed correspondence. The Virginia resolution's civilian ventures and family-banking references in later histories do not date an earlier job. A shipping-administration cover role during OSS is not evidence of pre-OSS employment.",
            '"Huntington Harris" and "Hunt Harris"; official OSS sources, contemporary business records, archival and institutional leads.',
            [ref("field", relation="supports"), ref("entry216"), ref("virginia")],
            "Read the Box 315 personnel file and the earliest letters in Entry 216 to establish the recruitment date and preceding work, if documented.")
    outcome(14, GARRARD, "Garrard Harris", 315, "needs_identity_review", "ambiguous",
            "The lieutenant grade has a plausible wartime comparison, but the identity and sequence of earlier roles are not established.",
            "The wartime Navy lieutenant comparison has the exact distinctive name and compatible grade but no protected crosswalk. A retired FBI association account lists 1940–48 beside a person of the same name but does not date an OSS transfer or establish whether FBI work was immediate. Possible earlier and older namesakes stay separate.",
            '"Garrard Harris" and Junior variant; WWII Navy, FBI, OSS and earlier professional or directory records.',
            [ref("fbi"), ref("cemetery")], "Compare Box 315 against Navy commission and official FBI personnel chronology before attributing the leads.")
    return dict(bundle_version=VERSION, reviewer="Before OSS page 195 military and civilian chronology reviewer", sources=sources,
                organizations=organizations, affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
