"""Record three early career investigations without inferring a transfer."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1112_page202_opening import B, C, DATE, INDEX, NARA

P = "b1112-p202-careers-"
VERSION = P + "v1"
D = "D_correlative_or_secondary"
OUTPUT = ROOT / "research/evidence-page202-careers_batch-1112_2026-11-29.json"
HELFRICH = "43eed4df-966b-5f4d-ba9e-2df983684b0c"
HELGESEN = "032e24ff-8281-5ef4-a3ff-4573d3f851cd"
HELLIWELL = "b8660c7a-489f-5f68-a29f-2d1efddefe3b"
FRICH_ID = ("The indexed Baird V. Helfrich, with a major's grade, matches the exact name and grade in the "
            "Goshen College finding aid. The National Archives independently names Baird V. Helfrich in wartime OSS records.")
FRICH_TIME = ("The telegram description identifies the Selective Service role on October 14, 1943. The "
              "April 1945 NARA record establishes later OSS activity, not when he joined OSS. Overlap or an intervening "
              "appointment cannot be excluded; the legal adviser role is withheld from the pre-OSS pathway.")
GESEN_ID = ("The national encyclopedia names Herbert Helgesen as a Norwegian military liaison to the OSS "
            "operation and identifies his Norwegian unit. The historical society and Norwegian reporting agree "
            "on the distinctive name, career and locality. The unexplained truncated index note is retained, not translated into a nationality.")
GESEN_TIME = ("The local history places Helgesen's work in the named family business at the April 1940 invasion "
              "of Norway, before the first documented OSS liaison in these sources. A press report corroborates his "
              "management of the same business. Neither establishes his last day or an unbroken employment interval.")
WELL_ID = ("The index identifies Paul L.E. Helliwell as a colonel. The wartime association is corroborated by "
           "a later press clipping in the CIA Reading Room that calls the same Paul Helliwell "
           "an OSS colonel; the university yearbook and his fraternity biography agree on the Florida student.")
WELL_TIME = ("The fraternity profile describes legal practice after the 1939 law degree and before being called "
             "into military service. The account supplies neither a dated employer nor enough detail to establish "
             "whether he was already practicing independently.")


def build():
    specs = (
        ("index", INDEX, "OSS Personnel Files from Excel", NARA, NARA, "2010-12-23",
         "Printed p. 202/12–13, 27, Boxes 325–326", A),
        ("telegram", "https://archives.mhsc.ca/index.php/copy-of-telegram-john-m-stager-appeal-agent-springfield-illinois-to-major-baird-v-helfrich-legal-adviser-of-illinois-state-selective-service-system-october-14-1943",
         "Copy of telegram from John M. Stager to Major Baird V. Helfrich", "John M. Stager",
         "Goshen College Archives, via Mennonite Archival Information Database", "1943-10-14",
         "Harold Stauffer Bender papers, Box 17, Folder 7, item 3; role from the item description", B),
        ("oss", "https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-214.html",
         "Records of the Office of Strategic Services (RG 226): Entry 214", NARA, NARA, None,
         "WN 24773, report authored by Baird V. Helfrich, ca. April 1, 1945", A),
        ("school", "https://archive.org/details/seminole1939univ/page/n298/mode/1up",
         "The Seminole, 1939", "University of Florida", "University of Florida; Internet Archive scan",
         "1939", "Printed p. 295, class of 1939, central list", B),
        ("fraternity", "https://chiphi.org/wp-content/uploads/2023/03/1976-April.pdf",
         "The Chi Phi Chakett", None, "Chi Phi Fraternity", "1976-04",
         "Printed p. 4, Paul Helliwell profile, education and practice before service", B),
        ("clipping", "https://www.cia.gov/readingroom/docs/CIA-RDP90-01208R000100100061-5.pdf",
         "Newspaper clipping on Paul Helliwell", None, "CIA Freedom of Information Act Electronic Reading Room",
         None, "Clipping names Colonel Helliwell in OSS; newspaper reporting, not an agency finding", C),
        ("society", "https://www.strindahistorielag.no/wiki/index.php/Herbert_Helgesen",
         "Herbert Helgesen", None, "Strinda historielag", None,
         "Biographical opening paragraphs, company as of April 1940 and April 1944 unit enrollment", D),
        ("press", "https://www.klikk.no/historie/herbert-helgesen-agentheltens-mystiske-skireiser-7379282",
         "Herbert Helgesen: Agentheltens mystiske skireiser", None, "Klikk Historie", None,
         "Lynkarriere som spion and caption identifying the business manager", C),
        ("national", "https://snl.no/Operasjon_Rype", "Operasjon Rype", "Frode Færøy and Lars Bugge Aarset",
         "Store norske leksikon", "2025-12-26", "Ledelse og organisering, identification of the Norwegian liaison and prior unit", C),
    )
    docs = [dict(source(P+k, u, t, c, p, d, loc, q), access_date=DATE) for k, u, t, c, p, d, loc, q in specs]
    docs[1]["archival_identifier"] = "US GCA HM1/278-Box 17-Folder 7-3"
    docs[2]["archival_identifier"] = "RG 226, Entry 214, WN 24773"
    docs[5]["document_number"] = "CIA-RDP90-01208R000100100061-5"
    orgs = [dict(key=P+"florida", organization_id="98611e35-25c3-58c4-b4e2-ce2dee665563",
                 canonical_name="University of Florida", historical_name="University of Florida", organization_type="public university",
                 sector="academia_and_research", city="Gainesville", state_or_region="Florida", country="United States",
                 normalization_notes="The contemporary 1933 source places Diettrich in the College of Commerce; the archival finding aid says College of Commerce and Journalism. Do not substitute Clark University, where he earned a degree, as an employer."),
            dict(key=P+"johan", canonical_name="Johan O. Helgesen", historical_name="Johan O. Helgesen",
                 organization_type="Meat business", sector="business_and_industry", city="Trondheim", country="Norway",
                 normalization_notes="The historical trading name is preserved; no modern successor is substituted.")]
    affiliations, claims, people, attempts = [], [], [], []

    def ref(k, support="context_only", loc=None):
        return dict(source_key=P+k, support_type=support, locator_override=loc)

    def add(k, pid, body, statement, identity, timing, quality, confidence, refs, *, claim_type="other_pre_oss_affiliation", publication=None):
        pub = publication or ("published" if confidence == "high" else "publish_qualified")
        link = None
        if body:
            link = P+k
            affiliations.append(dict(key=link, person_id=pid, pre_oss_temporal_basis="documented_prewar",
                                     identity_confidence="high_confidence", claim_confidence=confidence,
                                     source_quality=quality, publication_status=pub, research_notes=timing, **body))
        claims.append(dict(key=P+k+"-claim", person_id=pid, affiliation_key=link, claim_type=claim_type,
                           claim_text=statement, evidence_paraphrase=timing, identity_match_assessment=identity,
                           temporal_assessment=timing, source_quality=quality, claim_confidence=confidence,
                           publication_status=pub, match_notes=identity, sources=refs))

    add("selective-service", HELFRICH, None, "The 1943 Selective Service role is documented; its relation to OSS entry is not.",
        FRICH_ID, FRICH_TIME, B, "low", [ref("index", loc="Printed p. 202/12, Box 325"), ref("telegram", "supports"), ref("oss")],
        publication="withheld_low_confidence")
    add("trondheim", HELGESEN, dict(organization_key=P+"johan", organization_name_as_found="Johan O. Helgesen",
                                   relationship_type="employment", employer_name_status="named", role_title="Meat business worker and manager",
                                   date_precision="Worked there by April 1940; start and end dates not established", city="Trondheim", country="Norway"),
        "Herbert Helgesen was working in the Trondheim meat business Johan O. Helgesen in 1940.",
        GESEN_ID, GESEN_TIME, C, "high", [ref("index", loc="Printed p. 202/13, Box 325"), ref("society", "supports"),
                                          ref("press", "supports"), ref("national")])
    add("student", HELLIWELL, dict(organization_key=P+"florida", organization_name_as_found="University of Florida",
                                  relationship_type="student", role_title="Law student",
                                  date_precision="Listed with the class of 1939; law degree reported in 1939",
                                  city="Gainesville", state_or_region="Florida", country="United States"),
        "Paul Helliwell studied law at the University of Florida before military service.",
        WELL_ID, "The period yearbook places him in the class of 1939, and the fraternity profile identifies a 1939 law degree.",
        B, "high", [ref("index", loc="Printed p. 202/27, Box 326"), ref("school", "supports"),
                     ref("fraternity", "supports"), ref("clipping")])
    add("law-occupation", HELLIWELL, dict(relationship_type="unknown", role_title="Attorney", occupation="Attorney",
                                         date_precision="After law school and before wartime military service; dates unstated"),
        "A fraternity profile reports that Helliwell practiced law before being called into military service.",
        WELL_ID, WELL_TIME, B, "medium", [ref("index", loc="Printed p. 202/27, Box 326"), ref("fraternity", "supports"),
                                           ref("school"), ref("clipping")], claim_type="occupation")

    updates = (
        (12, HELFRICH, "Baird V. Helfrich", FRICH_ID, "needs_temporal_review", 3,
         "The 1947 Illinois legal record and later Asia appointment do not establish wartime onboarding.",
         "Compare Box 325 and the Illinois Selective Service appointment record with the date of his OSS detail."),
        (13, HELGESEN, "Herbert Helgesen", GESEN_ID, "documented_prewar_employer_found", 4,
         "The 1950s outdoor association role is not prior employment; do not convert the later liaison into a U.S. appointment.",
         "Compare Box 325 and Norwegian military records for the exact liaison date, filing note and any intervening civilian role."),
        (27, HELLIWELL, "Paul L.E. Helliwell", WELL_ID, "occupation_only_found", 4,
         "The 1934 Tampa company appears only in a discovery lead without an accessible primary directory page. The named postwar Florida firm is not evidence of a prewar employer.",
         "Find the 1934 Tampa directory at the city archives and check Florida bar admission, prewar directories and Box 326 for the law practice and service chronology."),
    )
    for row, pid, name, identity, status, count, notes, action in updates:
        update = dict(person_id=pid, identity_status="high_confidence", identity_evidence=identity,
                      research_status=status, archival_review_priority="high" if row != 13 else "medium",
                      manual_review_required=True, next_action=action)
        if row == 13:
            update.update(personnel_category="foreign_or_allied_military_personnel", allied_or_foreign_personnel=True)
        people.append(update)
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 202/{row}: "{name}"; original or institutional wartime records and dated prewar career search.',
                             query_variant_type="page202_career_and_oss_sequence", attempt_number=1,
                             started_at=DATE+"T18:47:00-05:00", completed_at=DATE+"T18:56:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, candidate_sources_rejected=1,
                             rejection_reasons=notes, research_notes=notes, next_action=action, research_agent_version=VERSION))
    return dict(bundle_version=VERSION, reviewer="Before OSS page 202 career reviewer", sources=docs, organizations=orgs,
                affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
