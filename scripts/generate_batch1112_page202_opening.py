"""Page 202 opening: distinguish documented jobs from uncertain OSS entry."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1108_page198_opening import DATE

P = "b1112-p202-opening-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page202-opening_batch-1112_2026-11-29.json"
HELBERG = "63d8e05c-a38e-5047-844c-1dee8d76ff88"
HELLMAN = "b300e6a6-c919-5ea2-930c-fdf36bee8818"
B = "B_authoritative_institutional"
C = "C_reputable_contemporary_or_scholarly"
INDEX = "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf"
NARA = "National Archives and Records Administration"
H_ID = ("The index's Geoffrey T Hellman matches the complete byline on a 1933 story. NYU's papers "
        "match that writer to earlier reporting and editing and to the wartime OSS history; "
        "Kermit Roosevelt independently names the New Yorker writer on the OSS history staff.")
N_ID = ("The relatively distinctive exact name Claus Helberg and the indexed 2nd Lt. grade are consistent "
        "with the Norwegian wartime serviceman identified by his museum and national biographical entry. "
        "The latter identifies him as a Norwegian fenrik by late 1944. Neither source documents the authority, "
        "date or purpose of his OSS filing; an American Army commission is not assumed.")


def build():
    specs = (
        ("index-325", INDEX, "OSS Personnel Files from Excel", NARA, NARA, "2010-12-23",
         "Printed p. 202/6, Box 325; Claus Helberg, indexed grade 2nd Lt.", A),
        ("index-326", INDEX, "OSS Personnel Files from Excel", NARA, NARA, "2010-12-23",
         "Printed p. 202/28, Box 326; Geoffrey T Hellman", A),
        ("nyu", "https://findingaids.library.nyu.edu/fales/mss_050/", "Geoffrey T. Hellman Papers", None,
         "NYU Special Collections, Fales Library", None, "MSS.050, Biographical Note; Series VII (World War II) and X (Other Publications)", B),
        ("new-yorker", "https://www.newyorker.com/magazine/1933/04/29/hair-scientist", "Hair Scientist",
         "Geoffrey T. Hellman", "The New Yorker", "1933",
         "Online article byline and date; URL issue date differs from displayed date", C),
        ("war-report", "https://www.governmentattic.org/58docs/WarRptOSSvolI_1947_1976.pdf",
         "War Report of the OSS, Volume I", "Kermit Roosevelt (1976 introduction)",
         "War Department (original report); digital copy via Government Attic", "1976",
         "Introduction to the 1976 edition, printed p. vii; mentions Hellman on Conyers Read's history staff", A),
        ("snl", "https://snl.no/Claus_Helberg", "Claus Helberg", "Per Roger Lauritzen",
         "Norsk biografisk leksikon / Store norske leksikon", None, "Bakgrunn and Andre verdenskrig", C),
        ("nia", "https://www.nia.no/menneskene/", "Heltene fra Telemark", None,
         "Norsk Industriarbeidermuseum", None,
         "Claus Helberg subsection; early employment and Norwegian wartime identity", B),
    )
    sources = [dict(source(P+k, u, t, c, p, d, loc, q), access_date=DATE) for k, u, t, c, p, d, loc, q in specs]
    for row, box in zip(sources[:2], (325, 326), strict=True):
        row["archival_identifier"] = f"RG 226, Entry A1-224, Box {box}"

    organizations = [
        dict(key=P+"new-yorker-org", organization_id="d952a5bf-420f-5b7e-8c11-2bfa39fccfed",
             canonical_name="The New Yorker", historical_name="The New Yorker", aliases=["New Yorker"],
             organization_type="magazine", sector="journalism_and_media", city="New York",
             state_or_region="New York", country="United States",
             normalization_notes="Professional publishing affiliation is not silently converted into salaried employment."),
        dict(key=P+"life-org", organization_id="a58586f9-0385-5884-a099-13e5ae58167a",
             canonical_name="Life magazine", historical_name="Life magazine", aliases=["Life"],
             organization_type="magazine", sector="journalism_and_media", city="New York",
             state_or_region="New York", country="United States",
             normalization_notes="The magazine is retained as the employer named by the sources; no parent-company employment is substituted."),
        dict(key=P+"dnt-org", canonical_name="Den Norske Turistforening", historical_name="Den Norske Turistforening",
             aliases=["DNT", "Norwegian Trekking Association"], organization_type="Outdoor recreation association",
             sector="labor_nonprofit_and_religion", country="Norway",
             normalization_notes="The national association is named; no local chapter is substituted."),
        dict(key=P+"geilo-org", canonical_name="Geilo Hotel", historical_name="Geilo Hotel",
             organization_type="Hotel", sector="business_and_industry", city="Geilo", country="Norway",
             normalization_notes="Name as recorded in the biographical entry; no modern operator is assigned."),
    ]
    records = (
        ("new-yorker", HELLMAN, "The New Yorker", "Talk of the Town reporter", "Journalist",
         None, None, "Reporter position reported by 1929; no final date established",
         "New York", "New York", "United States", B, "high", H_ID,
         "NYU places the start of his reporter role by 1929. The 1933 original byline corroborates prewar work, "
         "not a salary or his last day. Neither fixes a direct move from the magazine to OSS.",
         ("nyu", "new-yorker"), ("index-326", "war-report")),
        ("life", HELLMAN, "Life Magazine", "Associate editor", "Magazine editor",
         "1936", "1938", "Years only; exact dates not given",
         "New York", "New York", "United States", B, "high", H_ID,
         "The NYU finding aid explicitly dates his associate editorship to 1936–1938, before OSS. "
         "It does not place the editorship immediately before his wartime work.",
         ("nyu",), ("index-326", "war-report")),
        ("dnt", HELBERG, "Den norske turistforening", "Assistant", "Office and hut administration",
         "1938", None, "Hired in 1938; the source reports an interruption in 1940",
         None, None, "Norway", B, "high", N_ID,
         "The biographical entry dates his hiring as an assistant to 1938 and records a return after an "
         "interruption during military service; the museum separately dates the start to 1938. "
         "Neither establishes an exact final prewar employment date or a transfer to OSS.",
         ("snl", "nia"), ("index-325",)),
        ("geilo", HELBERG, "Geilo Hotel", None, None,
         None, None, "Before the 1938 association appointment; exact dates and duties not given",
         "Geilo", None, "Norway", C, "medium", N_ID,
         "The national biography reports that he worked at Geilo Hotel before the 1938 hire. "
         "No independent period record or job title has been located.",
         ("snl",), ("index-325", "nia")),
    )
    affiliations, claims = [], []
    for key, pid, org, role, occupation, start, end, precision, city, region, country, quality, confidence, identity, timing, supporting, contextual in records:
        publication = "published" if confidence == "high" else "publish_qualified"
        claim_text = {
            "new-yorker": "Geoffrey T. Hellman had a reporting position at The New Yorker by 1929.",
            "life": "Geoffrey T. Hellman was a Life magazine associate editor from 1936 to 1938.",
            "dnt": "Claus Helberg began working as an assistant for Den Norske Turistforening in 1938.",
            "geilo": "A Norwegian biographical entry reports that Claus Helberg previously worked at Geilo Hotel.",
        }[key]
        affiliations.append(dict(key=P+key, person_id=pid, organization_key=P+key+"-org",
                                 organization_name_as_found=org, employer_name_status="named",
                                 relationship_type="employment", role_title=role, occupation=occupation,
                                 start_date=start, end_date=end, date_precision=precision, city=city,
                                 state_or_region=region, country=country, pre_oss_temporal_basis="documented_prewar",
                                 identity_confidence="high_confidence", source_quality=quality,
                                 claim_confidence=confidence, publication_status=publication, research_notes=timing))
        claims.append(dict(key=P+key+"-claim", person_id=pid, affiliation_key=P+key,
                           claim_type="other_pre_oss_affiliation", claim_text=claim_text,
                           evidence_paraphrase=timing, identity_match_assessment=identity,
                           temporal_assessment=timing, source_quality=quality, claim_confidence=confidence,
                           publication_status=publication, match_notes=identity,
                           sources=[dict(source_key=P+k, support_type=support)
                                    for keys, support in ((supporting, "supports"), (contextual, "context_only"))
                                    for k in keys]))
    actions = {
        HELLMAN: "Check Box 326 and Fales MSS.050 Series VII for employment dates and the sequence of civilian and wartime roles.",
        HELBERG: "Check Box 325 and Norwegian service records to establish filing authority, dated status and any direct OSS connection.",
    }
    people = [
        dict(person_id=HELLMAN, identity_status="high_confidence", identity_evidence=H_ID),
        dict(person_id=HELBERG, identity_status="high_confidence", identity_evidence=N_ID,
             name_variants=["Claus Urbye Helberg"], personnel_category="foreign_or_allied_military_personnel",
             commissioned_officer=None, allied_or_foreign_personnel=True),
    ]
    for p in people:
        p.update(research_status="documented_prewar_employer_found", manual_review_required=True,
                 archival_review_priority="medium", next_action=actions[p["person_id"]])
    searches = (
        (HELLMAN, 'Printed p. 202/28: "Geoffrey T. Hellman", "Geoffrey Hellman"; OSS history and dated Life and New Yorker roles.',
         "The Herald Tribune contribution does not establish employment; the wartime agency sequence is not dated adequately.", 4),
        (HELBERG, 'Printed p. 202/6: "Claus Helberg", "Claus Urbye Helberg"; OSS and Norwegian museum, Geilo Hotel and DNT 1938.',
         "Local-history retelling uses the national biography and does not independently confirm Geilo. Wartime sources do not prove an OSS appointment.", 3),
    )
    attempts = [dict(key=P+"attempt-"+pid, person_id=pid, source_adapter="manual_primary_source_review",
                     query_text=q, query_variant_type="page202_dated_work_and_wartime_identity", attempt_number=1,
                     started_at=DATE+"T18:36:00-05:00", completed_at=DATE+"T18:45:00-05:00",
                     outcome="source_reviewed", sources_reviewed=n, candidate_sources_rejected=1,
                     rejection_reasons=notes, research_notes=notes, next_action=actions[pid],
                     research_agent_version=VERSION) for pid, q, notes, n in searches]
    return dict(bundle_version=VERSION, reviewer="Before OSS page 202 opening research reviewer",
                sources=sources, organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
