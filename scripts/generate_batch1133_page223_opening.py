"""Replay four page 223 opening reviews without publishing unlinked careers."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1133-p223-opening-"
OUTPUT = ROOT / "research/evidence-page223-opening_batch-1133_2026-11-30.json"
IKEDA = "43975eea-6bd0-5bb6-9843-d0e25af9f74c"
IMAZU = "b00fd529-de95-54f6-bb9f-5f77f7f98025"
IDLAND = "7f41cbd9-718e-5f12-8be6-daf42bc37e83"
HYDE = "80237bbd-26a9-5cb3-a5e2-14548f393361"
REVIEWER = "Before OSS page 223 opening reviewer"


def build():
    index, _, _, _ = official()
    sources = [
        dict(index, key=P + "index", access_date=DATE, locator="Printed p. 223, row 37",
             archival_identifier="RG 226, Entry A1-224, Box 362")
    ]
    materials = (
        ("cia", "https://www.cia.gov/legacy/honoring-heroes/heroes/chiyoki-ikeda", "Chiyoki Ikeda",
         "Central Intelligence Agency", "Central Intelligence Agency", None,
         "From Star Student to True Patriot; opening of World War II through the Cold War", A),
        ("roster", "https://www.javadc.org/MISLS%20Registry%2002-02-03.pdf",
         "Military Intelligence Service Language School Registry 1941–46",
         "Japanese American Veterans Association", "Japanese American Veterans Association", None,
         "Registry entry 1518; protected identifier referenced but not reproduced", B),
        ("nps", "https://www.nps.gov/articles/oss-in-action-the-pacific-and-the-far-east.htm",
         "OSS in Action: The Pacific and the Far East", "John Whiteclay Chambers II",
         "National Park Service", None, "Wartime OSS account; Captain Chiyoki Ikeda and note 236", A),
        ("tenet", "https://www.cia.gov/resources/csi/static/Review-Nisei-Linguists.pdf",
         "Nisei Linguists: Japanese Americans in the Military Intelligence Service during World War II",
         "Studies in Intelligence", "Central Intelligence Agency, Center for the Study of Intelligence",
         "2008-12", "p. 26, boxed remarks by DCI George Tenet, 14 May 1998", A),
    )
    sources.extend(dict(source(P + k, u, t, c, h, d, l, q), access_date=DATE)
                   for k, u, t, c, h, d, l, q in materials)
    organizations = [
        organization(P + "university", "University of Hawaii", "university",
                     organization_id="54616c70-7882-5b9f-8aa5-877d670cb0d3",
                     city="Honolulu", state_or_region="Hawaii",
                     normalization_notes="Historical institutional name from the Army Museum biography."),
        dict(organization(P + "army", "United States Army", "military service", "military",
                          organization_id="28a26f92-78af-5a1a-9c09-a843eb5975b4"),
             historical_name="U.S. Army"),
        dict(organization(P + "442nd", "442nd Regimental Combat Team", "United States Army regimental combat team",
                          "military", organization_id="1807a46f-a3a3-56fc-bfac-cbcefafd3a32",
                          normalization_notes="The historical 442d spelling is preserved in the affiliation."),
             historical_name="442d Regimental Combat Team"),
    ]
    match = (
        "The printed name and protected officer identifier independently match the language-school registry, "
        "which identifies OSS. The National Park Service names Captain Chiyoki Ikeda, matching the printed grade, "
        "and the CIA biography independently traces his Army and OSS chronology."
    )
    affiliations, claims = [], []
    for key, found, role, kind, start, end, precision, immediate, statement, evidence, temporal, support in (
        ("university", "University of Hawaii", "Engineering student", "student", "1941", None,
         "Start year reported; last term undetermined", False,
         "Ikeda studied engineering at the University of Hawaii before joining the Army.",
         "The CIA biography dates the start of his engineering studies to 1941 and Army entry to March 1943.",
         "This was enrollment, not employment. The biography does not date his last term or name a civilian employer.",
         ("cia",)),
        ("army", "US Army", "Army second lieutenant in training", "military_assignment", "1943-03", "1944-01",
         "Months of Army entry and reassignment to OSS; not military discharge", True,
         "The U.S. Army assigned Ikeda to OSS in January 1944, following his entry as a second lieutenant.",
         "The CIA biography records Army entry in March 1943, several months of military training, "
         "and Army assignment to OSS in January 1944.",
         "The CIA explicitly connects the Army to the OSS assignment. The date marks reassignment, not an end "
         "to military service; the precise final unit or course before OSS is not established.",
         ("cia",)),
        ("442nd", "442nd", "Army officer with the 442nd Regimental Combat Team", "military_assignment",
         "1943", None, "Joining year reported; last day with the unit undetermined", False,
         "Ikeda served with the 442nd Regimental Combat Team before his OSS assignment.",
         "The CIA-hosted memorial remarks record Ikeda joining the 442nd in 1943, before selection for OSS service.",
         "Unit membership is established as earlier Army service; no order establishing a direct transfer from "
         "the 442nd or the exact terminal unit has been reviewed.",
         ("tenet", "cia")),
    ):
        affiliations.append(dict(
            key=P + key, person_id=IKEDA, organization_key=P + key, organization_name_as_found=found,
            role_title=role, relationship_type=kind, start_date=start, end_date=end, date_precision=precision,
            immediate_pre_oss=immediate, last_civilian_pre_service=False,
            pre_oss_temporal_basis="explicit_immediate" if immediate else "documented_prewar",
            identity_confidence="confirmed", claim_confidence="high", source_quality=A,
            publication_status="published", research_notes=temporal,
        ))
        claims.append(dict(
            key=P + key + "-claim", person_id=IKEDA, affiliation_key=P + key,
            claim_type="immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
            claim_text=statement, evidence_paraphrase=evidence, identity_match_assessment=match,
            temporal_assessment=temporal, match_notes=match, claim_confidence="high", source_quality=A,
            publication_status="published",
            sources=[*(dict(source_key=P + s) for s in support),
                     *(dict(source_key=P + s, support_type="context_only") for s in ("index", "roster", "nps"))],
        ))
    updates, attempts = [], []
    cases = (
        ("ikeda", IKEDA, "confirmed", "needs_temporal_review", "medium", match,
         ["Chiyoki “Chick” Ikeda"],
         "Request Box 362 to check the final predecessor unit, precise January 1944 detail date, and any civilian employment.",
         "Printed p. 223/37; CIA memorial biography, official OSS history, and language-school registry under Chiyoki Ikeda.",
         "The Army was the documented immediate affiliation. The 442nd and university enrollment are earlier roles.",
         "Engineering study does not imply university employment. The later OSS captain grade does not describe his March 1943 entry.",
         5, "source_reviewed"),
        ("imazu", IMAZU, "probable", "needs_identity_review", "high",
         "The rare full name Eddie Yasuhei Imazu matches the printed unranked listing and the Pacific Citizen obituary. "
         "No OSS assignment, personnel document, or shared official identifier was found; linkage remains probable.",
         None,
         "Compare Box 362 with the studio and archival records. Establish whether the file records OSS service or another contact.",
         "Printed p. 223/46; name variants Eddie Y. Imazu and Eddie Yasuhei Imazu, MGM, 1937 Academy Awards, and OSS.",
         "Densho's https://encyclopedia.densho.org/Eddie_Y._Imazu/ and the June 8, 1979 Pacific Citizen obituary "
         "(https://downloads.densho.org/ddr-pc-51/ddr-pc-51-22-mezzanine-3ddd95b95e.pdf) establish a 1930s MGM art director. "
         "The Academy independently lists Eddie Imazu in the art direction nomination at "
         "https://www.oscars.org/oscars/ceremonies/1937. Studio history retained as a candidate only.",
         "Densho's linked 1947 scan was inaccessible; no claim based on it. The adjacent name is not used as identity proof, "
         "and no date can be assigned for an OSS affiliation.", 4, "candidate_found"),
        ("idland", IDLAND, "probable", "needs_identity_review", "high",
         "The distinctive exact name and Allied junior-officer grade fit the Norwegian historical records, but the index's "
         "truncated location or nationality annotation is unexplained and no linked OSS assignment has been located.",
         None,
         "Compare the Box 362 folder with Norwegian or British service records; determine whether the note describes nationality, "
         "a file grouping, or another relationship before publishing an employer.",
         "Printed p. 223/33; Kasper Idland, Norwegian Postverket, Kompani Linge, OSS, NARA, and British archives.",
         "Norsk Industriarbeidermuseum at https://www.nia.no/menneskene/ and the Sandnes municipal historical guide at "
         "https://www.sandnes.kommune.no/globalassets/kulturfritid/friluftsliv/tur-og-bydelskart/folder_figgjo_bydel.pdf "
         "identify a Norwegian postal employee in April 1940 and subsequent Allied military service. Kept as a candidate.",
         "The military context explains why a liaison reference might exist but does not itself prove the printed row or OSS service.",
         3, "candidate_found"),
        ("hyde", HYDE, "probable", "needs_temporal_review", "medium",
         "The exact forename and middle initial, and the obituary's explicit OSS service, point to Henry Baldwin Hyde. "
         "The finding aid excludes his much older namesake by dates; no matching personnel identifier has been located.",
         ["Henry Baldwin Hyde"],
         "Request Box 360 for a dated intake or assignment record and search contemporary professional directories rather than "
         "projecting the postwar firm back.",
         "Printed p. 223/11; Henry B. / Henry Baldwin Hyde, civilian OSS, lawyer, 1940–1943, schooling and initial employer.",
         "The Los Angeles Times obituary at https://www.latimes.com/archives/la-xpm-1997-04-11-mn-47768-story.html "
         "identifies Henry Baldwin Hyde with OSS but explicitly describes his later legal practice. "
         "The NYU-hosted New-York Historical Society finding aid at "
         "https://findingaids.library.nyu.edu/nyhs/ms319_james_hazen_hyde/all/ corroborates his full name and period.",
         "A postwar firm and the family papers do not establish that he practiced law before the wartime assignment.",
         3, "source_reviewed"),
    )
    for key, pid, identity, status, priority, link, variants, action, query, notes, reject, count, outcome in cases:
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=link,
                            name_variants=variants, research_status=status, next_action=action,
                            manual_review_required=True, archival_review_priority=priority))
        attempts.append(dict(
            key=P + key + "-attempt", person_id=pid, source_adapter="manual_primary_source_review",
            query_text=query, query_variant_type="exact_index_and_pre_oss_chronology", attempt_number=1,
            started_at=DATE + "T03:43:00-05:00", completed_at=DATE + "T03:47:00-05:00",
            outcome=outcome, sources_reviewed=count, research_notes=notes, rejection_reasons=reject,
            next_action=action, research_agent_version=P + "v1",
        ))
    return dict(bundle_version=P + "v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
