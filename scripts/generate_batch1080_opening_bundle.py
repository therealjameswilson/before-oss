"""Opening evidence for three people on the next printed page."""
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1078_gilboy_bundle import C, DATE

P = "b1080-p170-opening-"
OUTPUT = ROOT / "research/evidence-page170-girosi-gjesdal-glamack-opening_batch-1080_2026-11-29.json"
DIRECTOR = "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/directors-microfilm-roll-list.pdf"
PEOPLE = {
    23: ("f773bcf2-4f1f-58f4-ab38-fb0084f62653", "Marcello Girosi", "high_confidence",
         "The rare exact name in the index agrees with Willmetts's account of wartime OSS and the archival roll list naming M. Girosi. Two radio histories connect nearly identical name forms to the same Italian broadcast.",
         "Compare Box 275 and the original Radio City/NBC program files with the contemporary Italian radio guide. Look for an actual hiring, contract or departure date."),
    35: ("a4e02f74-bed3-5d33-b3a8-e8f835a04a1d", "Tor Gjesdal", "probable",
         "The unusual name agrees with the Norwegian government history and U.S. Justice Department registration list. Neither proves that his American personnel folder tracks an OSS assignment rather than Allied contact.",
         "Review Box 275 and Norwegian information-service and foreign-ministry records. Establish the relation to OSS independently before setting any immediate predecessor."),
    39: ("778fc7f9-6da2-5e73-8988-7d7505d1fbe1", "George G Glamack", "high_confidence",
         "NARA's separate OSS roll list gives the exact distinctive first name, G initial and last name. Sports sources give the full George Gregory Glamack and independent dated athletic records.",
         "Compare Box 275, Navy orders and contemporary league contracts. Do not infer a Goodyear factory job or precise Navy-to-OSS transition from athletic rosters."),
}


def build_bundle():
    sources = [dict(official_sources()[0], key=P + "index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Box 275",
                    locator="Printed PDF p. 170, rows 23, 35 and 39; preserve names as indexed",
                    rights_notes="All 46 printed rows remain separately preserved. Original spellings remain recoverable. Full protected identifiers remain private.")]
    sources.extend(dict(source(P + k, *v), access_date=DATE) for k, *v in (
        ("directors", DIRECTOR, "Selected OSS Documents, 1941–1945: Microfilm Roll List and Index",
         "National Archives and Records Administration", "National Archives and Records Administration", None,
         "RG 226, Entry 180: roll 114, McGregor Project, M. Girosi; roll 136(2), personnel, 174–223, George G. Glamack", A),
        ("willmetts", "https://edinburghuniversitypress.com/book-in-secrecy-s-shadow.html",
         "In Secrecy's Shadow: The OSS and CIA in Hollywood Cinema 1941–1979", "Simon Willmetts", "Edinburgh University Press",
         "2016", "Chapter 2, McGregor Project discussion; identifies the New York journalist Marcello Girosi by full name", C),
        ("radio", "https://www.italradio.org/portale/index.php?func=display&module=Pages&pageid=11",
         "Le radio italofone nel 1939", None, "Portale Italradio", None,
         "Programmi in onde corte in italiano; New York Italian hour and Girosi's listener-correspondence contribution", C),
        ("guide", "https://www.radioascolto.com/gars/Radio%20Notizie%202012.pdf",
         "Il radioamatore sulle vie del mondo", None, "Radio Notizie", None,
         "Discussion of M. Pacci's contemporary guide, pp. 178–181; Italian-language program hosted from Radio City", C),
        ("norway", "https://www.regjeringen.no/no/dep/smk/ansvarsomrader/forloperne/1946--nyere-tid/1948-Statsministeren-far-pressesjef/id759089/",
         "1948: Statsministeren får pressesjef", "Statsministerens kontor", "Government of Norway", "2014-08-21",
         "Paragraphs on April 1940 reporting for Arbeiderbladet, the Washington posting, and the move to London in February 1941", A),
        ("nbl", "https://nbl.snl.no/Tor_Gjesdal", "Tor Gjesdal", None, "Norsk biografisk leksikon; Store norske leksikon",
         None, "Biographical chronology: 1ste Mai from 1929, Arbeiderbladet from 1936, and Washington Norwegian legation", B),
        ("fara", "https://www.justice.gov/nsd-fara/page/file/991971/dl?inline=", "Report on the Administration of the Foreign Agents Registration Act",
         "U.S. Department of Justice", "United States Department of Justice", None,
         "Printed p. 95, Appendix II-19; Tor Gjesdal and the Norwegian Government; corroborates wartime name and national affiliation only", A),
        ("unc", "https://goheels.com/sports/football/roster/george-glamack/21082", "George Glamack — 1940 Football Roster",
         "University of North Carolina Athletics", "University of North Carolina Athletics", None,
         "Institutional roster for 1940; prior athletic participation, not an employment record", B),
        ("stats", "https://www.basketball-reference.com/nbl/teams/AGW/1942.html", "1941–42 Akron Goodyear Wingfoots Stats",
         None, "Basketball-Reference", None, "Season player table, George Glamack and the Akron Wingfoots", C),
        ("pbe", "https://probasketballencyclopedia.com/player/george-glamack/", "George Glamack",
         None, "Pro Basketball Encyclopedia", None, "Early career paragraph and season table; North Carolina and the 1941–42 Akron Goodyears", C),
        ("iowan", "https://dailyiowan.lib.uiowa.edu/DI/1943/di1943-01-05.pdf", "The Daily Iowan, January 5, 1943",
         None, "The Daily Iowan; University of Iowa Libraries", "1943-01-05",
         "Sports score table, Great Lakes vs. Purdue; Glamack appears on Great Lakes roster, not evidence of timing relative to OSS", C),
    ))
    orgs = [
        dict(key="radio", canonical_name="Radio City Italian-language broadcast", historical_name="Radio City – Ora italiana",
             organization_type="radio program", sector="journalism_and_media", city="New York", state_or_region="New York", country="United States",
             normalization_notes="A program-level name only. The sources give differing call signs; neither a legal owner nor a Radio City Music Hall connection is asserted."),
        dict(key="arbeiderbladet", canonical_name="Arbeiderbladet", historical_name="Arbeiderbladet",
             organization_type="newspaper", sector="journalism_and_media", city="Oslo", country="Norway",
             normalization_notes="The contemporary name of the Oslo newspaper is retained."),
        dict(key="legation", canonical_name="Norwegian Legation in Washington", historical_name="den norske legasjon i Washington",
             organization_type="diplomatic legation", sector="federal_government", city="Washington",
             state_or_region="District of Columbia", country="United States",
             normalization_notes="The period diplomatic posting is kept separate from the London office of the Norwegian government-in-exile."),
        dict(key="unc", organization_id="9cc015ac-3491-56a3-aa28-f56963885d3c",
             canonical_name="University of North Carolina at Chapel Hill", historical_name="University of North Carolina",
             aliases=["University of North Carolina", "UNC", "UNC-Chapel Hill"], organization_type="university",
             sector="academia_and_research", city="Chapel Hill", state_or_region="North Carolina", country="United States",
             normalization_notes="Existing canonical organization reused; the 1948 staff list establishes affiliation but not the relationship type."),
        dict(key="team", canonical_name="Akron Goodyear Wingfoots", historical_name="Akron Goodyear Wingfoots",
             aliases=["Akron Goodyears"], organization_type="professional basketball team", sector="arts_and_culture", city="Akron",
             state_or_region="Ohio", country="United States",
             normalization_notes="The team is a distinct entity from its sponsor. A player listing is not an employment claim about the tire company."),
    ]
    claims, affiliations = [], []

    def add(n, org, as_found, relation, role, precision, text, paraphrase, timing, quality, conf, refs, context=()):
        pid, _name, ident, evidence, _action = PEOPLE[n]
        pub = "published" if conf == "high" else "publish_qualified"
        key = P + org
        affiliations.append(dict(key=key, person_id=pid, organization_key=org, organization_name_as_found=as_found, relationship_type=relation,
                                 employer_name_status="named" if relation == "employment" else None, role_title=role, date_precision=precision,
                                 pre_oss_temporal_basis="documented_prewar", identity_confidence=ident, claim_confidence=conf,
                                 source_quality=quality, publication_status=pub, research_notes=timing))
        claims.append(dict(key=key, person_id=pid, affiliation_key=key, claim_type="other_pre_oss_affiliation", claim_text=text,
                           evidence_paraphrase=paraphrase, identity_match_assessment=evidence, match_notes=evidence, temporal_assessment=timing,
                           source_quality=quality, claim_confidence=conf, publication_status=pub,
                           sources=[dict(source_key=P + s, support_type="context_only") for s in ("index", *context)] +
                                   [dict(source_key=P + s) for s in refs]))

    add(23, "radio", "Radio City – Ora italiana", "professional_affiliation", "Italian-language broadcast contributor",
        "Reported for 1939; start and end dates unknown", "Radio histories identify Marcello Girosi as a contributor to an Italian-language broadcast from Radio City in 1939.",
        "The histories draw on period radio guides and name Girosi among the people answering listener letters. The OSS roll list and archival scholarship corroborate the wartime identity.",
        "This is an earlier program credit; the station attribution and employment arrangement are not resolved. A later film career is not imported.",
        C, "medium", ("radio", "guide"), ("directors", "willmetts"))
    add(35, "arbeiderbladet", "Arbeiderbladet", "employment", "foreign reporter", "Joined in 1936; documented in April 1940; exact departure not known",
        "A probable match to the index filing worked for the Norwegian newspaper Arbeiderbladet from 1936.",
        "The biographical dictionary dates his joining. The Norwegian government history independently identifies him as its foreign correspondent in April 1940.",
        "The newspaper work is documented before OSS existed. The exact tie between the Norwegian reporter and the American OSS filing remains provisional.",
        B, "medium", ("norway", "nbl"), ("fara",))
    add(35, "legation", "den norske legasjon i Washington", "government_assignment", "press attaché", "1940 until the move to London in February 1941",
        "The probable Gjesdal match served as press attaché at the Norwegian Legation in Washington before moving to London in 1941.",
        "The government history gives the posting and the move to London. The biographical dictionary gives the historical legation name.",
        "The Washington posting predates OSS, but no source shows an immediate transfer to OSS. The later London work could overlap OSS.",
        A, "medium", ("norway", "nbl"), ("fara",))
    add(39, "unc", "University of North Carolina", "student", "college athlete and student", "Attested 1940; graduated in 1941 according to the sports biography",
        "George G. Glamack attended the University of North Carolina and played on its teams before wartime service.",
        "The university's 1940 roster documents participation. The sports biography gives a 1941 graduation and the later professional career.",
        "The college period predates OSS; education and varsity participation do not establish employment.",
        B, "high", ("unc", "pbe"), ("directors",))
    add(39, "team", "Akron Goodyear Wingfoots", "professional_affiliation", "professional basketball player",
        "1941–42 NBL season; contract dates unknown", "Glamack played professional basketball for the Akron Goodyear Wingfoots in 1941–42.",
        "The season player table and professional basketball history place him on the Akron team; later reporting places him on the Great Lakes team in January 1943.",
        "The Akron season is earlier than the documented Navy team participation. The date of OSS attachment and terms of any civilian contract are unknown.",
        C, "high", ("stats", "pbe"), ("directors", "iowan"))

    notes = {
        23: "The director's index and Willmetts's study anchor the name. The 1939 radio literature provides a contributor credit, but no appointment or contract.",
        35: "The Norwegian sources corroborate early journalism and government service, not the status or date of an OSS relationship.",
        39: "The official roll list links the name. Early student and professional team affiliations are documented; the tire company is not confirmed as a payroll employer.",
    }
    updates, attempts = [], []
    for n, (pid, name, ident, evidence, action) in PEOPLE.items():
        updates.append(dict(person_id=pid, identity_status=ident, identity_evidence=evidence, research_status="needs_identity_review" if n == 35 else "requires_archival_review",
                            manual_review_required=ident != "high_confidence", archival_review_priority="high", next_action=action))
        attempts.append(dict(key=P + f"review-{n}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'"{name}" with OSS, 1939–1942 civilian work, wartime government, period reports and the director\'s roll list.',
                             query_variant_type="documented_earlier_work_and_independent_identity_review",
                             started_at=DATE + "T04:19:59-05:00", completed_at=DATE + "T04:23:20-05:00",
                             outcome="source_reviewed", sources_reviewed={23: 5, 35: 4, 39: 6}[n],
                             candidate_sources_rejected=1, rejection_reasons=notes[n], research_notes=notes[n], next_action=action, attempt_number=1,
                             research_agent_version="before-oss-b1080-p170-opening-v1"))
    return dict(bundle_version="batch-1080-page170-opening-v1", reviewer="Before OSS page 170 opening reviewer",
                sources=sources, organizations=orgs, affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    result = build_bundle()
    EvidenceBundle.model_validate(result)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
