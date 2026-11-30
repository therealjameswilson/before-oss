"""Replay the first two documentary reviews on index page 219."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1129-p219-opening-"
HRUBY = "ee967c4a-c532-57d1-a325-07cb49d01f09"
HRADECKY = "ce3f9815-391a-53e4-bdba-150c9f1534c5"
OUTPUT = ROOT / "research/evidence-page219-opening_batch-1129_2026-11-30.json"
IDS = {
    HRUBY: "The distinctive indexed name Blahoslav Hruby matches archival descriptions from Czechia and Slovakia. The latter explicitly identifies the Protestant minister as serving with OSS; the former connects him to wartime correspondence in France.",
    HRADECKY: "NARA's OSS glossary and a released CIA history use the same name for the Czech radio operator. The nationality clue in the printed index agrees. Wartime cooperation does not itself establish the terms or first date of his OSS attachment.",
}


def build():
    index = dict(official()[0], key=P+"index", access_date=DATE,
                 archival_identifier="RG 226, Entry A1-224, Box 354",
                 locator="Printed p. 219, rows 1 and 6; names and file locations")
    materials = (
        ("slovak", "https://www.nrsr.sk/web/Dynamic/Download.aspx?DocID=273223",
         "Annual report of the Nation's Memory Institute, 2007", "Ústav pamäti národa",
         "National Council of the Slovak Republic", "2007",
         "Printed p. 32, acquisition of the Hrubý archive; identifies him as a minister and wartime OSS officer", B),
        ("czech", "https://www.nacr.cz/wp-content/uploads/2025/01/PH_32_2_2024_Klockova-Ster.pdf",
         "Z pokladnice příběhů: archivní fondy a sbírky zahraničních Čechů",
         "Lenka Kločková and Roman Štěr", "Prague National Archives / Paginae Historiae", "2024",
         "Printed p. 318, Hrubý papers and the Marseille refugee committee correspondence", B),
        ("letter", "https://protestant.evangnet.cz/zapomenuty-svedek-blahoslav-hruby",
         "Zapomenutý svědek Blahoslav Hrubý", "Pavel Hlaváč", "Protestant", "2007",
         "Sections on the ordination request and wartime work; reproduces Hrubý's December 1939 letter and excerpts the 1941 Husův lid report", C),
        ("memorial", "https://policie.gov.cz/soubor/securitas-imperii-1-pdf.aspx",
         "Opožděný medailon", "Olga S. Hrubá", "Securitas Imperii / Police of the Czech Republic", "1994",
         "Printed pp. 140–145; notes 3–5 on the Czechoslovak Army in France, Protestant mission and later OSS recruitment", C),
        ("glossary", "https://www.archives.gov/research/military/ww2/oss/glossary.html",
         "OSS glossary of initialisms, abbreviations, and acronyms", "National Archives and Records Administration",
         "National Archives and Records Administration", None, "W, entry for Wally; identifies Hradecky as a Czech radio operator supporting OSS", A),
        ("cia", "https://www.cia.gov/readingroom/docs/CIA%20AND%20NAZI%20WAR%20CRIM.%20AND%20COL.%20CHAP.%201-10%2C%20DRAFT%20WORKING%20PAPER_0002.pdf",
         "CIA and Nazi War Criminals and Collaborators: draft working paper",
         "Central Intelligence Agency", "CIA FOIA Electronic Reading Room", None,
         "Printed p. 5, March 1945 section; identifies the wartime radio operator, not his prior employer", A),
        ("thesis", "https://dspace.jcu.cz/bitstream/handle/20.500.14390/26735/Bojova_cesta_Bohumila_Snizka._Z_Protektoratu_a_zpet_do_CSR_%285._kveten_1941_-_20._kveten_1945%29.pdf?isAllowed=y&sequence=1",
         "Bojová cesta Bohumila Snížka: Z Protektorátu a zpět do ČSR",
         None, "University of South Bohemia repository", "2008",
         "Swiss OSS overview and note 151; student descriptor is not accompanied by a named school or enrollment date", C),
    )
    sources = [index, *(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in materials)]
    roles = (
        ("mission", "Czechoslovak Protestant Mission in France", "československé evangelické misije",
         "religious mission", "labor_nonprofit_and_religion", "Paris", "France", "Pastoral work",
         "professional_affiliation", None, None, "high", C,
         "Hrubý described his pastoral work with the Czechoslovak Protestant mission in France in a December 1939 letter.",
         "The letter establishes his work by December 1939. It was a request for ordination, not proof of ordination, a paid appointment or an exact end date.",
         (("letter",True),("memorial",True))),
        ("marseille", "Czechoslovak Relief Committee for Refugees in Marseille",
         "Československý pomocný výbor pro uprchlíky v Marseille",
         "refugee-assistance committee", "labor_nonprofit_and_religion", "Marseille", "France",
         "Co-founder", "professional_affiliation", "1940", None, "high", B,
         "The Czech National Archives identifies Hrubý as a co-founder of the Czechoslovak refugee relief committee in Marseille in 1940.",
         "The archive describes the committee's surviving correspondence and dates the founding role to 1940. It does not report wages or an exact term. Do not conflate this committee with his later work in Lisbon.",
         (("czech",True),)),
        ("husuv-lid", "Husův lid", "Husův lid", "periodical", "journalism_and_media",
         None, "United States", "Editor", "professional_affiliation", None, None, "medium", C,
         "Pavel Hlaváč reports that Hrubý helped edit the Czech-language periodical Husův lid after arriving in the United States in 1941.",
         "The account recounts the editorial work and reproduces a May 1941 convention report praising Hrubý's relief work. It does not give an editorial contract, pay terms or when his editorial work ended.",
         (("letter",True),)),
        ("czech-army", "Czechoslovak Army in France", "československé armády v Francii",
         "Allied military force", "military", None, "France", "Volunteer",
         "military_assignment", "1939-09", None, "medium", C,
         "A published memorial reports that Hrubý volunteered for the Czechoslovak Army in France in September 1939.",
         "The retrospective source gives the month; the original service record has not been located. His later U.S. Army and OSS chronology needs separate evidence.",
         (("memorial",True),)),
    )
    orgs, affiliations, claims = [], [], []
    for k, org, found, org_type, sector, city, country, role, rel, start, end, confidence, quality, statement, timing, refs in roles:
        historical = {"mission": "Československá evangelická misie",
                      "czech-army": "Československá armáda ve Francii"}.get(k, found)
        orgs.append(dict(key=P+k, canonical_name=org, historical_name=historical, aliases=[found],
                         organization_type=org_type, sector=sector, city=city, country=country))
        status = "published" if confidence == "high" else "publish_qualified"
        affiliations.append(dict(key=P+k, person_id=HRUBY, organization_key=P+k,
                                 organization_name_as_found=found, relationship_type=rel,
                                 city=city, country=country, role_title=role, start_date=start, end_date=end,
                                 date_precision={"mission":"December 1939 letter; no tenure endpoints",
                                                 "husuv-lid":"Role reported in 1941; no tenure endpoints"}.get(
                                                     k, "Reported start; end not established"),
                                 pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                                 claim_confidence=confidence, source_quality=quality, publication_status=status,
                                 research_notes=timing))
        claims.append(dict(key=P+k+"-claim", person_id=HRUBY, affiliation_key=P+k,
                           claim_type="other_pre_oss_affiliation", claim_text=statement,
                           evidence_paraphrase=timing, identity_match_assessment=IDS[HRUBY],
                           temporal_assessment=timing, match_notes=IDS[HRUBY], source_quality=quality,
                           claim_confidence=confidence, publication_status=status,
                           sources=[*(dict(source_key=P+s,support_type="supports" if v else "context_only") for s,v in refs),
                                    dict(source_key=P+"slovak",support_type="context_only"),
                                    dict(source_key=P+"index",support_type="context_only")]))
    people, attempts = [], []
    for pid, row, variant, query, refs, notes, action in (
        (HRUBY, 6, "Blahoslav Hrubý", "Hruby/Hrubý; official Czech and Slovak holdings, pastoral work, refugee assistance, Army and OSS", 4,
         "The documents establish earlier roles. Hlaváč reports U.S. enlistment and assignment to OSS in 1942; the memorial offers a less definite account of initial recruitment. Neither establishes an immediate predecessor or pay terms for the documented affiliations.",
         "Compare the Czech archival diaries and committee correspondence with the OSS entry and any U.S. Army transfer record."),
        (HRADECKY, 1, "Václav Hradecký", "Hradecky/Hradecký; NARA glossary, CIA history, school and occupation research in Czech and English", 3,
         "A university thesis describes a Czech student but supplies no date of enrollment or school and does not place the enrollment before the first OSS attachment. A 1950s U.S. Army history does not establish earlier work. No organization is inferred.",
         "Find the first OSS attachment and corroborate the student lead from a contemporary school or military record."),
    ):
        action = "Review Box 354. " + action
        people.append(dict(person_id=pid, identity_status="high_confidence", identity_evidence=IDS[pid],
                           name_variants=[variant], research_status="needs_temporal_review",
                           archival_review_priority="medium", manual_review_required=True, next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f"Printed p. 219/{row}: {query}.",query_variant_type="page219_documentary_and_employer_sources",
                             attempt_number=1,started_at=DATE+"T02:26:00-05:00",completed_at=DATE+"T02:30:30-05:00",
                             outcome="source_reviewed",sources_reviewed=1+refs,research_notes=notes,next_action=action,
                             research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 219 documentary reviewer",
                sources=sources,organizations=orgs,person_updates=people,research_attempts=attempts,
                affiliations=affiliations,claims=claims)


if __name__ == "__main__":
    data = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
