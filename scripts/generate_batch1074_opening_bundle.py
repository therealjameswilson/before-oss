"""Reviewed page 164 opening: Geis, Gelb and Gellert (Box 266)."""
from __future__ import annotations

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

OUTPUT = ROOT / "research/evidence-page164-geis-gelb-gellert-opening_batch-1074_2026-11-29.json"
P = "b1074-opening-"
C = "C_reputable_contemporary_or_scholarly"
GEIS = "259a0043-f48e-5ab8-a278-8f9f056fd74b"
GELB = "959296a8-5470-5b6d-8fbc-58de252c465c"
GELLERT = "b0be7ca0-aa78-5d3a-a07e-af36aabf1482"

MATCH = {
    GEIS: "The exact indexed name matches the artist whose colleague Richard Dickerson identifies as the OSS graphics chief. The Smithsonian oral history and PRINT identify the same illustrator's prewar chart and map work.",
    GELB: "Box 266 records Martin Gelb as a second lieutenant. The VA and Senator Shaheen independently identify Martin Gelb as an Army communications officer recruited into OSS. The VA's captain grade is at discharge, not the grade at all times.",
    GELLERT: "The index's exact given name and undiacritized surname correspond to Andor Gellért. The Hungarian institutional biography and the VERITAS study place him on the same dated Sweden assignment, and two archival histories explicitly identify his OSS work.",
}


def org(key, name, historical, kind, sector, country, notes, aliases=()):
    return dict(key=key, canonical_name=name, historical_name=historical, organization_type=kind,
                aliases=list(aliases), sector=sector, country=country, normalization_notes=notes)


def ref(key, context=False, locator=None):
    return dict(source_key=P + key, support_type="context_only" if context else "supports", locator_override=locator)


def build_bundle():
    sources = [dict(official_sources()[0], key=P + "index", access_date="2026-11-29",
                    archival_identifier="RG 226, Entry A1-224, Box 266",
                    locator="PDF p. 164, rows 34, 40 and 43; original name cells visually verified",
                    rights_notes="Protected identifiers withheld.")]
    citations = [
        ("egri", "https://www.aaa.si.edu/collections/interviews/oral-history-interview-ted-egri-12590",
         "Oral history interview with Ted Egri, 1965 March 22", "Ted Egri, interviewed by Sylvia Glidden Loomis",
         "Archives of American Art, Smithsonian Institution", "1965-03-22",
         "New Deal and the Arts Oral History Project, interview 12590; transcript pp. 9–10, around 00:19:57", B),
        ("print", "https://www.printmag.com/daily-heller/data-viz-pioneer-s-symbol-speak/",
         "Data Viz Pioneer’s Symbol Speak", "PRINT Magazine", "PRINT Magazine", "2013-03-12",
         "First body paragraph; Fortune maps and charts and a 1937 illustration", C),
        ("iucr", "https://www.iucr.org/news/newsletter/volume-6/number-1/irving-geis",
         "Irving Geis (1908–1997)", "Richard E. Dickerson", "International Union of Crystallography Newsletter", None,
         "Volume 6, no. 1, first three obituary paragraphs; 1933 New York move, freelance work and OSS role", B),
        ("va", "https://news.va.gov/91664/veteranoftheday-army-veteran-martin-gelb/",
         "#VeteranOfTheDay Army Veteran Martin Gelb", "VAntage Point Contributor", "U.S. Department of Veterans Affairs",
         "2021-07-26", "Article paragraphs 2 and 6; training and 1943 enlistment, rank at discharge", B),
        ("senate", "https://outreach.senate.gov/iqextranet/view_newsletter.aspx?c=SenShaheen&id=319140",
         "A hero among us", "Jeanne Shaheen", "Office of U.S. Senator Jeanne Shaheen", "2018-06-25",
         "First two paragraphs; OSS Gold Medal, Army entry and radio-officer recruitment", B),
        ("oszk", "https://szer.oszk.hu/szemelyek/gellert-andor", "Gellért Andor",
         "Országos Széchényi Könyvtár", "National Széchényi Library", None,
         "Biographical text, paragraphs 2–3; institute, 1941 MTI correspondence and 1942 Sweden assignment", B),
        ("veritas", "https://epa.oszk.hu/02300/02308/00008/pdf/EPA02308_veritas_2021_289-310.pdf",
         "Ullein-Reviczky Antal követ útja feleségével és lányával Budapestről Stockholmba 1943 szeptemberében, a második világháború viharos időszakában (forrásközlés)",
         "András Joó and Lovice Mária Ullein-Reviczky", "VERITAS Évkönyv 2021; National Széchényi Library digital archive", None,
         "Printed p. 292, editorial introduction and notes 7–11; newspaper job, Hungary assignment and October 1943 OSS contact", C),
        ("becker", "https://real-j.mtak.hu/29413/1/Yearbook%202025.pdf#page=24",
         "Talking to the Enemy: British–Hungarian Secret Peace Negotiations in 1942–1943",
         "András Becker", "Committee of National Remembrance; REAL-J, Library of the Hungarian Academy of Sciences", "2025",
         "Printed pp. 23–24, including notes 32 and 34; Pesti Hírlap correspondence and Stockholm in 1942", C),
        ("baron", "https://www.academia.edu/49353390/Stopping_the_Trains_to_Auschwitz_Budapest_1944_3rd_expanded_edition",
         "Stopping the Trains to Auschwitz, Budapest, 1944, third expanded edition", "Frank Baron",
         "Jayhawk Ink; author's accessible copy", "2021", "Printed pp. 50–52, dismissal and the later dating of OSS work", C),
    ]
    sources.extend(dict(source(P + key, *meta), access_date="2026-11-29") for key, *meta in citations)

    organizations = [
        org("fortune", "Fortune", "Fortune", "magazine", "journalism_and_media", "United States",
            "The periodical is the documented client or publication; the sources do not establish Fortune or Time, Inc. payroll employment."),
        org("signal", "Eastern Signal Corps School", "Eastern Signal Corps School", "military training school", "military",
            "United States", "Preserved as named by the VA. Attendance is not an employment relationship or evidence of a degree."),
        dict(org("army", "United States Army", "U.S. Army", "military service", "military", "United States",
                 "Existing primary Army organization reused; Army Airborne and paratrooper wording remains on the individual affiliations.",
                 ["Army", "Army Airborne"]), organization_id="28a26f92-78af-5a1a-9c09-a843eb5975b4"),
        org("institute", "Államtudományi Intézet", "Államtudományi Intézet", "political studies institute", "academia_and_research",
            "Hungary", "Historical Hungarian institutional name; no modern successor or payroll inferred."),
        org("pesti", "Pesti Hírlap", "Pesti Hírlap", "newspaper", "journalism_and_media", "Hungary",
            "Historical Budapest newspaper; no merger with other publications of the same name.", ["Pesti Hirlap"]),
        org("mti", "Magyar Távirati Iroda", "Magyar Távirati Iroda", "news agency", "journalism_and_media",
            "Hungary", "The historical agency abbreviated MTI; not combined with its later parent or successor.", ["MTI", "Hungarian Telegraphic Office"]),
        org("hungary", "Government of Hungary", "Hungarian government", "national government", "unknown",
            "Hungary", "Broad historical authority for the 1942 mission; the precise posting, title and payroll terms are not asserted."),
    ]
    affiliations, claims = [], []

    def record(person, slug, organization, as_found, role, relation, start, end, precision, city, region, country,
               quality, assertion, evidence, timing, *refs, confidence="high"):
        key = P + slug
        common = dict(person_id=person, source_quality=quality, claim_confidence=confidence,
                      publication_status="published" if confidence == "high" else "publish_qualified")
        affiliations.append(dict(common, key=key, organization_key=organization, organization_name_as_found=as_found,
                                 employer_name_status="named" if relation == "employment" else None,
                                 role_title=role, relationship_type=relation, start_date=start, end_date=end,
                                 date_precision=precision, city=city, state_or_region=region, country=country,
                                 pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                                 research_notes=timing))
        claims.append(dict(common, key=key, affiliation_key=key, claim_type="other_pre_oss_affiliation",
                           claim_text=assertion, evidence_paraphrase=evidence, temporal_assessment=timing,
                           identity_match_assessment=MATCH[person], match_notes=MATCH[person],
                           sources=[ref("index", True), *refs]))

    record(GEIS, "fortune", "fortune", "Fortune magazine", "illustrator and chart maker", "professional_affiliation",
           None, None, "Documented in 1937 and before U.S. entry into World War II; tenure unknown", None, None, "United States", B,
           "Irving Geis made illustrations, maps and statistical graphics for Fortune before his OSS service.",
           "Ted Egri recalled doing maps and renderings for Geis while Geis was making commercial graphics for Fortune. PRINT identifies a Fortune illustration in 1937.",
           "A dated contribution and first-person recollection establish prewar work, not a staff appointment, end date or direct move into OSS.",
           ref("egri"), ref("print"), ref("iucr", True))
    record(GEIS, "freelance", None, None, "freelance commercial illustrator", "self_employment",
           None, None, "Moved to New York in 1933; precise freelance dates unknown", "New York", "New York", "United States", B,
           "Before OSS, Geis worked independently as an illustrator in New York.",
           "Dickerson describes Geis moving to New York in 1933 to freelance. Egri recalls Geis bringing in commercial illustration projects and paying him hourly for help before Pearl Harbor.",
           "The work was underway before U.S. entry. The 1933 move is not assumed to be his first paid commission or the onset of uninterrupted freelance work.",
           ref("iucr"), ref("egri"))
    record(GELB, "school", "signal", "Eastern Signal Corps School", "communications training attendee", "student",
           None, None, "The VA places attendance before 26 May 1943; exact dates not established", "Fort Monmouth", "New Jersey", "United States", B,
           "A VA profile reports that Martin Gelb attended Eastern Signal Corps School before his Army enlistment.",
           "The VA identifies the school and location before stating the 26 May 1943 enlistment date.",
           "The exact attendance dates and status are not established by a school register. There is no evidence of a job at the school.",
           ref("va"), ref("senate", True), confidence="medium")
    record(GELB, "army", "army", "Army", "enlisted soldier before OSS recruitment", "military_assignment",
           "1943-05-26", None, "Reported enlistment date; no order or transfer date reviewed", None, None, "United States", B,
           "Gelb enlisted in the U.S. Army before OSS recruited him as a radio officer.",
           "The VA dates the Army enlistment; Senator Shaheen's presentation places OSS recruitment after joining the Army.",
           "The branch-to-OSS sequence is supported but the immediate predecessor unit or station is unknown. The VA's wording about enlistment as a tool inspector does not establish an earlier civilian job or employer.",
           ref("va"), ref("senate"))
    record(GELLERT, "institute", "institute", "Államtudományi Intézet", "associate working with Pál Teleki", "professional_affiliation",
           "1930", "1938", "Institutional biography gives years; appointment terms unknown", None, None, "Hungary", B,
           "Andor Gellért worked with Pál Teleki at the Államtudományi Intézet in 1930–38.",
           "The National Széchényi Library dates the work, and the VERITAS introduction names him as an associate of the institute.",
           "This establishes an earlier institutional relationship. The sources reviewed do not establish paid tenure or an exact title.",
           ref("oszk"), ref("veritas"))
    record(GELLERT, "pesti", "pesti", "Pesti Hirlap", "foreign correspondent", "employment",
           None, None, "Correspondence documented during Teleki's premiership; exact months unknown", "Berlin", None, "Germany", C,
           "Gellért was a correspondent for the Hungarian newspaper Pesti Hírlap, including in Berlin before OSS.",
           "Joó and Ullein-Reviczky describe him in Berlin as a member of the newspaper's staff. Becker identifies his correspondence from France and Germany.",
           "The Berlin assignment is documented before the 1942 Sweden mission. It cannot be ordered precisely against the 1941 MTI work.",
           ref("veritas"), ref("becker"))
    record(GELLERT, "mti", "mti", "MTI", "Berlin correspondent", "employment",
           None, None, "Attested in 1941; start and end dates not established", "Berlin", None, "Germany", B,
           "Gellért was the Hungarian news agency MTI's Berlin correspondent in 1941.",
           "The National Széchényi Library gives the agency, posting, role and year. The journal studies corroborate the same person's Berlin journalism and subsequent Stockholm work.",
           "The 1941 posting clearly predates his OSS work; there is no evidence it was his final civilian position.",
           ref("oszk"), ref("veritas", True), ref("becker", True))
    record(GELLERT, "stockholm", "hungary", "Hungarian government", "diplomatic emissary in Stockholm", "government_assignment",
           None, None, "Attested in summer 1942; posting and separation dates not fixed", "Stockholm", None, "Sweden", B,
           "In 1942 Gellért undertook a diplomatic assignment in Stockholm for the Hungarian government.",
           "The National Széchényi Library notes a 1942 assignment in Sweden. VERITAS identifies Kállay's approval and Becker gives evidence of his July 1942 Stockholm contacts.",
           "The assignment was underway before his OSS contact. The sources do not establish a direct transfer, and the start of OSS work is separately disputed.",
           ref("oszk"), ref("veritas"), ref("becker"))

    claims.append(dict(key=P + "stockholm-timing", person_id=GELLERT, claim_type="other_pre_oss_affiliation",
                       claim_text="Sources differ on when Gellért began work for OSS relative to his Hungarian diplomatic assignment.",
                       evidence_paraphrase="Joó and Ullein-Reviczky describe direct OSS work soon after an October 1943 introduction. Baron puts the beginning of OSS work after Gellért's dismissal following the March 1944 German occupation.",
                       temporal_assessment="Initial cooperation and formal appointment may have differed. No appointment or transfer date fixes the sequence with the diplomatic assignment.",
                       identity_match_assessment=MATCH[GELLERT], match_notes=MATCH[GELLERT], source_quality=C,
                       claim_confidence="conflicting", publication_status="conflicting",
                       sources=[ref("veritas"), ref("baron")]))

    reviewers = {
        GEIS: ([], "requires_archival_review", 4,
               '"Irving Geis" with OSS, Fortune, illustration, freelance and dated institutional archives.',
               "Review Box 266 for OSS recruitment and the Geis papers for the last precisely dated commission or employer.",
               "Printed name, OSS identity, independent illustration work and Fortune contributions reviewed. No staff post or direct OSS transfer established."),
        GELB: ([], "requires_archival_review", 3,
               '"Martin Gelb" with OSS, Army, 1943, Signal Corps School, occupation and veteran records.',
               "Review Box 266 and dated Army orders or personnel records for his exact pre-OSS posting and last civilian employer.",
               "Official sources link Army and OSS service. VA's wording on the tool-inspector label does not document a civilian workplace; the telephone company is postwar."),
        GELLERT: (["Andor Gellért", "Gellért Andor"], "documented_prewar_employer_found", 6,
                  '"Andor Gellert", "Andor Gellért" and "Gellért Andor" with OSS, MTI, Pesti Hírlap, Stockholm, 1942 and Cole.',
                  "Review Box 266, OSS assignment records and cited Hungarian and British files for the exact start and end of service and whether roles overlapped.",
                  "Earlier newspaper and news agency employers established; diplomatic duty and disputed OSS chronology are separately recorded. The last or immediate affiliation remains unassigned."),
    }
    return dict(bundle_version="batch-1074-opening-v1", reviewer="Before OSS page 164 records review",
                sources=sources, organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=[dict(person_id=pid, identity_status="high_confidence", identity_evidence=MATCH[pid],
                                     name_variants=variants, research_status=status, archival_review_priority="high",
                                     manual_review_required=False, next_action=action)
                                for pid, (variants, status, _, _, action, _) in reviewers.items()],
                research_attempts=[dict(key=P + pid, person_id=pid, source_adapter="manual_primary_source_review",
                                        query_text=queries, query_variant_type="dated_institutional_and_employer_research",
                                        started_at="2026-11-29T02:07:00-05:00", completed_at="2026-11-29T02:15:00-05:00",
                                        outcome="source_reviewed", sources_reviewed=count, candidate_sources_rejected=0,
                                        research_notes=notes, next_action=action, attempt_number=1,
                                        research_agent_version="before-oss-b1074-opening-v1")
                                   for pid, (_, _, count, queries, action, notes) in reviewers.items()])


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
