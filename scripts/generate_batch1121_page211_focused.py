"""Replay film work, a documented wartime spelling, and one unresolved Navy lead."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE

P = "b1121-p211-focused-"
V = P+"v1"
OUTPUT = ROOT/"research/evidence-page211-film-and-identity_batch-1121_2026-11-29.json"
RALPH = "29506321-e4ab-59e9-98bf-1402c919ad26"
VILO = "373e6cc1-543b-58cf-b02f-1c64e3a6ffca"
PETER = "c907eb34-d7b2-5d25-922d-f3bd93078b9f"
RALPH_ID = ("The Korean National Institute of History roster identifies Lieutenant Ralph O. Hoge as an OSS field photographer; "
            "the 1944 Brazilian report names Lieutenant Ralph Hoge on the Navy film crew with Gregg Toland. "
            "The film credits and 1952 camera patent independently establish the same unusual name and specialized work.")
RALPH_FILM = ("The film catalogs identify the grip role and date principal photography to 1940. "
              "RKO is identified as the production company, not necessarily as the grip's payroll employer. "
              "No last civilian employer or hiring contract has been located.")
RALPH_NAVY = ("The March 1944 report describes a U.S. Navy motion-picture assignment in Brazil, under the auspices "
              "of the Coordinator of Inter-American Affairs. The source does not distinguish his full service sequence "
              "from his OSS duties or name the date of his first OSS appointment.")
VILO_ID = ("The wartime report credits 2nd Lt. Vilo L. Hoffmann of X-2/OSS. The distinctive first name and "
           "middle initial, near-exact surname, OSS context and officer grade support the index link. The index "
           "prints Hoffman and 1st Lt.; the exact dates for these grades remain unverified.")
PETER_ID = ("The U.S. Naval Institute oral history index names Lt. Peter W. Hoguet, USNR, in its postwar account. "
            "The unusual name and naval context support a lead, but the indexed filing has no second protected identifier. "
            "The ship history headed Joseph Lynch Hoguet is a different person.")


def build():
    sources = [dict(official()[0], key=P+"index", access_date=DATE,
                    locator="Printed p. 211/23, 35, 44; original names and grade",
                    archival_identifier="RG 226, Entry A1-224, Box 340",
                    rights_notes="Original indexed names preserved; protected fields omitted.")]
    materials = (
        ("korean", "https://db.history.go.kr/modern/level.do?levelId=ij_013_%241exp",
         "Documents on the Provisional Government of the Republic of Korea: OSS cooperation, introduction",
         "National Institute of Korean History", "Korean Modern History Database", None,
         "Introductory organization roster, Field photographic section, Lt. Ralph O. Hoge", B),
        ("afi", "https://catalog.afi.com/Film/27624-", "Citizen Kane", "American Film Institute",
         "AFI Catalog of Feature Films", None, "Production dates; crew lists Ralph Hoge as grip", B),
        ("bfi", "https://bfidatadigipres.github.io/big%20screen%20classics/2022/08/07/citizen-kane/",
         "Citizen Kane: BFI Southbank programme notes", "British Film Institute", "BFI", "2022-08-07",
         "Production company and crew credits; RKO Radio Pictures and Ralph Hoge, grip", B),
        ("patent", "https://patentimages.storage.googleapis.com/77/1b/25/3a09f7eb15614c/US2582779.pdf",
         "U.S. patent 2,582,779, Camera Head", "U.S. Patent Office", "U.S. Patent Office", "1952-01-15",
         "Title page, Ralph O. Hoge; later specialist work, not pre-OSS Thomas Rental employment", A),
        ("brazil", "https://hemeroteca-pdf.bn.gov.br/092932/per092932_1944_06308.pdf", "O Dia, March 5, 1944",
         "O Dia", "Biblioteca Nacional, Hemeroteca Digital Brasileira", "1944-03-05",
         "No. 6308, report on the United States film mission in Brazil; Lt. Ralph Hoge and Gregg Toland", C),
        ("x2", "https://www.cia.gov/readingroom/docs/BISHOP%2C%20ROBERT%20%20%20VOL.%202_0008.pdf",
         "Robert Bishop files, volume 2: wartime X-2 reports", "Office of Strategic Services", "CIA Reading Room", None,
         "Interrogation report, printed p. 7, closing credit to 2nd Lt. Vilo L. Hoffmann, X-2/OSS", A),
        ("usni", "https://www.usni.org/sites/default/files/2018-05/MacDonald%20Donald%20J%20-%20Index.pdf",
         "Reminiscences of Rear Admiral Donald J. MacDonald: index", "U.S. Naval Institute",
         "U.S. Naval Institute Oral History Program", None,
         "Index to pp. 358–359, Lt. Peter W. Hoguet, USNR; postwar work", B),
        ("hearing", "https://www.jec.senate.gov/reports/86th%20Congress/Hearings/The%20Effect%20of%20Increases%20in%20Wages%2C%20Salaries%2C%20and%20the%20PRices%20of%20Personal%20Services%2C%20Together%20With%20Union%20and%20Professional%20Practices%20%28129%29.pdf",
         "Employment, Growth, and Price Levels: testimony of Peter W. Hoguet", "U.S. Congress",
         "Joint Economic Committee", "1959-09-28", "Hoguet's statement gives undated education and entry to a firm in 1957", A),
        ("ship", "https://www.ssarkansan.com/american-hawaiian-in-wwii/cape-san-juan/uss-sc-1048",
         "USS SC-1048", None, "SS Arkansan historical site", None,
         "Biographical section identifies the vessel's officer as Joseph Lynch Hoguet, not Peter W.", C),
    )
    sources.extend(dict(source(P+k,url,title,author,publisher,day,loc,q),access_date=DATE)
                   for k,url,title,author,publisher,day,loc,q in materials)
    organizations = [
        dict(key=P+"rko",organization_id="f6d29d24-522a-579d-9392-6c424f791ff6",
             canonical_name="RKO Radio Pictures, Inc.",historical_name="RKO Radio Pictures, Inc.",
             aliases=["RKO","RKO Radio Pictures"],organization_type="motion picture studio",
             sector="arts_and_culture",country="United States",
             normalization_notes="Existing canonical organization reused. The source's shorter RKO wording remains in the affiliation."),
        dict(key=P+"navy",organization_id="72039334-3be1-5674-b788-41418310030a",
             canonical_name="United States Navy",historical_name="United States Navy",aliases=["U.S. Navy"],
             organization_type="military branch",sector="military",country="United States",
             normalization_notes="Military service is separate from civilian employment."),
    ]
    people, attempts, affiliations, claims = [], [], [], []

    def ref(key, locator=None, support="context_only"):
        return dict(source_key=P+key, locator_override=locator, support_type=support)

    def review(row, pid, name, status, identity, evidence, note, refs, action, **fields):
        action = "Review Box 340. "+action
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=evidence,
                           research_status=status, manual_review_required=True, archival_review_priority="high",
                           next_action=action, **fields))
        labels = ", ".join(r["source_key"].removeprefix(P) for r in refs)
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 211/{row}: "{name}"; reviewed {labels}.',
                             query_variant_type="page211_role_and_identity", attempt_number=1,
                             started_at=DATE+"T23:22:20-05:00", completed_at=DATE+"T23:29:25-05:00",
                             outcome="source_reviewed", sources_reviewed=len(refs),
                             candidate_sources_rejected=int(row==44), rejection_reasons=note if row==44 else None,
                             research_notes=note, next_action=action, research_agent_version=V))

    def claim(key, pid, link, kind, statement, note, identity, refs, quality=B, pub="published"):
        claims.append(dict(key=P+key, affiliation_key=link, person_id=pid, claim_type=kind, claim_text=statement,
                           evidence_paraphrase=note, identity_match_assessment=identity, temporal_assessment=note,
                           source_quality=quality, claim_confidence="high", publication_status=pub,
                           match_notes=identity, sources=refs))

    rrefs = [ref("index","Printed p. 211/35, Lt. Ralph Hoge"), ref("korean"), ref("afi","Crew and production dates","supports"),
             ref("bfi","Credits and production company","supports"),ref("patent"),ref("brazil")]
    review(35,RALPH,"Ralph Hoge / Ralph O. Hoge","occupation_only_found","high_confidence",RALPH_ID,
           RALPH_FILM+" "+RALPH_NAVY,rrefs,
           "Find the employer or loan-out contract and first OSS appointment; check if the Brazil assignment preceded OSS.",
           name_variants=["Ralph O. Hoge"],personnel_category="commissioned_naval_officer",commissioned_officer=True)
    film = P+"film-role"
    affiliations.append(dict(key=film, person_id=RALPH, organization_key=P+"rko",
                             organization_name_as_found="RKO Radio Pictures", role_title="Grip, Citizen Kane",
                             occupation="Motion picture grip",relationship_type="professional_affiliation",
                             start_date="1940",date_precision="Year of principal photography; individual contract dates unknown",
                             pre_oss_temporal_basis="documented_prewar",identity_confidence="high_confidence",
                             claim_confidence="high",publication_status="published",source_quality=B,research_notes=RALPH_FILM))
    claim("film-claim", RALPH, film, "other_pre_oss_affiliation",
          "Ralph Hoge worked as a grip on Citizen Kane, an RKO Radio Pictures production filmed in 1940.",
          RALPH_FILM, RALPH_ID, rrefs)
    navy = P+"navy-role"
    affiliations.append(dict(key=navy, person_id=RALPH, organization_key=P+"navy",
                             organization_name_as_found="Marinha Norte-Americana",role_title="Lieutenant; film mission in Brazil",
                             relationship_type="military_assignment",start_date="1944-03-05",end_date="1944-03-05",
                             date_precision="Newspaper coverage date only; no beginning or ending dates are stated",
                             pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence="high_confidence",
                             claim_confidence="high",publication_status="publish_qualified",source_quality=C,
                             country="Brazil",research_notes=RALPH_NAVY))
    nrefs = [ref("index","Printed p. 211/35"),ref("brazil","Film-mission account describing the Navy lieutenant","supports"),
             ref("korean"),ref("afi"),ref("patent")]
    claim("navy-claim", RALPH, navy, "other_pre_oss_affiliation",
          "A March 1944 article identifies Ralph Hoge as a U.S. Navy lieutenant leading motion-picture work in Brazil.",
          RALPH_NAVY, RALPH_ID, nrefs, C, "publish_qualified")

    vrefs = [ref("index","Printed p. 211/23"),ref("x2",support="supports")]
    vnote = ("The wartime credit is evidence of work during OSS, not civilian occupation or a documented earlier employer.")
    review(23,VILO,"Vilo L. Hoffman / Vilo L. Hoffmann","requires_archival_review","high_confidence",VILO_ID,
           vnote,vrefs,"Find the original commissioning orders, first OSS assignment date and civilian employment.",
           name_variants=["Vilo L. Hoffmann"])
    claim("vilo-identity", VILO, None, "identity", "A wartime OSS report gives the spelling Vilo L. Hoffmann.",
          vnote, VILO_ID, vrefs, A, "publish_qualified")

    prefs = [ref("index","Printed p. 211/44"),ref("usni"),ref("hearing"),ref("ship")]
    review(44,PETER,"Peter W. Hoguet","needs_identity_review","probable",PETER_ID,
           "The congressional testimony does not date Harvard or NYU Law attendance. It places Institute employment in 1957; none of these leads establishes a pre-OSS role.",
           prefs,"Find a wartime naval reserve commission or direct OSS assignment before attaching employment or earlier education.")
    return dict(bundle_version=V,reviewer="Before OSS page 211 institutional and chronology reviewer",
                sources=sources,organizations=organizations,affiliations=affiliations,claims=claims,
                person_updates=people,research_attempts=attempts)


if __name__=="__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
