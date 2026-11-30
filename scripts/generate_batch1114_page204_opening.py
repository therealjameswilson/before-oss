"""Replay two earlier named employers and three separate page 204 dispositions."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1113_page203_opening import DATE

P = "b1114-p204-opening-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page204-opening_batch-1114_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1114_page204_opening.csv"
B = "B_authoritative_institutional"
C = "C_reputable_contemporary_or_scholarly"
HENQUET = "1469f03e-3f92-56c6-843a-1e9fead7e79a"
HEPPNER = "0b1b68e8-fe5b-5add-857a-09689ef1dbaf"
HERANT = "0bd1a90f-c496-5dc1-bedd-79363ef99426"
HENRIKSEN = "039df0b3-4832-56fb-85da-d45a42df2f20"
HENRIOTT = "b764df08-0821-52f4-b3e9-a10ad6cd19ac"
HENRIOTT_MATCH = "602285c7-1f7d-5051-bffd-b9f687772921"
HENQUET_ID = ("The NARA director's file list uses Roger R. Henquet for OSS work in France; the released CIA record "
              "supplies his full name and OSS employment from 1943 to 1945. The Army history's middle initial B "
              "differs, but its distinctive surname, wartime team and the independently corroborated Houston "
              "Schlumberger association identify the same person. The printed French lieutenant-grade entry is retained.")
HENQUET_TIME = ("The Army history describes prior Schlumberger work and subsequent civilian volunteering for OSS. "
                "The released CIA record separately identifies his later executive title and confirms the employer tie "
                "but does not date the earlier job. Neither exact tenure nor immediate transfer is established. "
                "The 1949 Houston newspaper search lead was not used to assign a start date because the scan "
                "was not accessible for direct inspection.")
HEPPNER_ID = ("The National Park Service history identifies Colonel Richard P. Heppner as an OSS chief in China "
              "and associates him with Donovan's law practice. McIntosh's firsthand interview identifies the same "
              "wartime officer and explicitly places his membership in that firm before the war.")
HEPPNER_TIME = ("McIntosh places the law work before the war; the National Park Service corroborates the practice tie. "
                 "The New York courts' historical biography and a 1943 Dartmouth notice establish the period firm "
                 "name but do not date Heppner's time there. No final civilian departure date or intervening "
                 "appointment has been established.")
HERANT_ID = ("The released wartime report uses the distinctive given name and surname and the same French "
             "sous-lieutenant grade. The French defence archive identifies an individual file and its companion "
             "resistance dossier. Neither inspected source names a pre-OSS assignment or employer.")
HENRIOTT_ID = ("The named Army entry agrees with the distinctive indexed given name, middle initial and surname "
                "and an unshared protected field. The comparison supplies an Army entry observation without dating the OSS appointment.")
HENRIOTT_TIME = ("The June 1942 Army entry records the motor-vehicle mechanic or repairer category. The field does "
                  "not name a shop, define an employment period, or establish that the entry preceded the OSS appointment.")
HENRIKSEN_NOTE = ("The Danish mission periodical gives the full distinctive name in 1939 on release from missionary "
                  "service. A 1938 report also names Philo E. Henriksen in mission activities. Neither identifies "
                  "the later OSS individual independently, and missionary activity does not prove paid employment.")


def build():
    index, army, tech, codes = official()
    sources = [dict(s, key=P+k, access_date=DATE) for s, k in zip((index, army, tech, codes), ("index", "army", "tech", "codes"), strict=True)]
    sources[0].update(locator="Printed p. 204, Boxes 328–329",
                      archival_identifier="RG 226, Entry A1-224, Boxes 328–329",
                      rights_notes="The original spelling and rank are preserved; full identifiers remain private.")
    sources[1]["locator"] = "ASNEF.FIN.DAT, entry dated June 29, 1942"
    sources[3]["locator"] = "Physical p. 175, civilian occupation group 5,7-81"
    specs = (
        ("briscoe", "https://arsof-history.org/articles/v3n1_brucker_pt3_page_1.html",
         "Major Herbert R. Brucker, SF Pioneer, Part III: SOE Training and Team HERMIT into France",
         "Charles H. Briscoe", "U.S. Army Special Operations Command History Office, Veritas", "2007",
         "Vol. 3, No. 1, Henquet's prior Schlumberger work and civilian OSS volunteering; notes 60–61", B),
        ("memo", "https://www.archives.gov/files/research/jfk/releases/2018/104-10106-10716.pdf",
         "CIA record on Schlumberger Well Surveying Corporation", "Central Intelligence Agency", "National Archives JFK Assassination Records Collection",
         None, "104-10106-10716; paragraph identifying Roger Robert Henri Henquet and 1943–45 OSS employment", A),
        ("directors", "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/directors-microfilm-roll-list.pdf",
         "OSS Director's Files microfilm roll list", "National Archives and Records Administration", "National Archives and Records Administration",
         None, "February 22, 1944, Personnel for Undercover Activities in France and Low Countries, Roger R. Henquet", A),
        ("slb", "https://www.slb.com/about/who-we-are/our-history/1930s",
         "Schlumberger history: 1930s", "SLB", "SLB", None,
         "Formation of Schlumberger Well Surveying Corporation in Houston in 1934; corporate naming context", B),
        ("nps", "https://home.nps.gov/articles/oss-in-action-the-pacific-and-the-far-east.htm",
         "OSS in Action: The Pacific and the Far East", "John Whiteclay Chambers II", "National Park Service", None,
         "China theater policy section, Colonel Richard P. Heppner and Donovan's law partnership", B),
        ("interview", "https://warfarehistorynetwork.com/article/an-interview-with-elizabeth-p-mcintosh/",
         "Inside the OSS: An Interview With Elizabeth P. McIntosh", "Elizabeth P. McIntosh, interviewee",
         "WWII History, Warfare History Network", "2007-07", "Answer about knowing Donovan after the war, identifying Heppner's prewar law work", C),
        ("court", "https://www.nycourts.gov/courts/ad1/centennial/Bios/omcgivern2.shtml",
         "First Judicial Department: Owen McGivern biography", None, "New York State Unified Court System", None,
         "1937 appointment under the Lumbard firm name; distinguishes later Irvine form", B),
        ("dart", "https://archive.dartmouthalumnimagazine.com/article/1943/2/1/letters",
         "Letters, February 1943", None, "Dartmouth Alumni Magazine", "1943-02",
         "Carl E. Newton entry, name of firm with Lumbard rather than the later Irvine form", C),
        ("shd", "https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf",
         "Dossiers individuels des agents des réseaux de la Résistance, GR 28 P 4",
         "Service historique de la Défense", "Service historique de la Défense", None,
         "GR 28 P 4 168 / 14, Gilbert Herant; linked GR 16 P 290688, finding aid only", A),
        ("herant", "https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf",
         "OSS wartime service and awards material", "Office of Strategic Services", "National Archives JFK Assassination Records Collection",
         None, "104-10165-10120, row for S/Lt Gilbert Herant; wartime activity, not earlier employment", A),
        ("stjerne38", "https://lafeuilledolivier.com/Stjerne/1938/Stjerne_1938_03a.pdf",
         "Skandinaviens Stjerne, March 1938", None, "Danish mission periodical; digital scan hosted by La Feuille d’Olivier",
         "1938-03", "Mission gathering caption identifies Elder Philo E. Henriksen", C),
        ("stjerne39", "https://lafeuilledolivier.com/Stjerne/1939/Stjerne_1939_05b.pdf",
         "Skandinaviens Stjerne, May 1939", None, "Danish mission periodical; digital scan hosted by La Feuille d’Olivier",
         "1939-05", "Printed p. 159, Fra Missionsmarken, Afløsninger; full name on release from mission service", C),
    )
    for key, url, title, author, repo, date, locator, tier in specs:
        sources.append(dict(source(P+key, url, title, author, repo, date, locator, tier), access_date=DATE))
    orgs = [
        dict(key=P+"slb", canonical_name="Schlumberger (U.S. well-logging operations)", historical_name="Schlumberger Oil in Texas",
             aliases=["Schlumberger Oil"], organization_type="oilfield services company",
             sector="engineering_science_and_technology", city="Houston", state_or_region="Texas", country="United States",
             normalization_notes="The North American Schlumberger Well Surveying Corporation was incorporated in 1934. The earlier legal entity at each date of Henquet's tenure is not established; the historical operations are not renamed SLB."),
        dict(key=P+"firm", organization_id="4c180026-8a07-5d3a-807e-b7cd548ef418",
             canonical_name="Donovan, Leisure, Newton and Lumbard", historical_name="Donovan, Leisure, Newton and Lumbard",
             aliases=["Donovan, Leisure, Newton & Lumbard"], organization_type="law firm", sector="law",
             city="New York", state_or_region="New York", country="United States",
             normalization_notes="The period name in the Harvard Law School, court and Dartmouth sources is preserved. No later firm name is substituted."),
    ]
    records = (
        (3, HENQUET, "Roger R. Henquet", "high_confidence", "documented_prewar_employer_found", HENQUET_ID, HENQUET_TIME,
         ("directors", "memo", "briscoe", "slb"), "Box 328; request the pertinent personnel file and dated Schlumberger personnel records.", 1),
        (7, HENRIKSEN, "Philo Enoch Henriksen", "probable", "needs_identity_review", HENRIKSEN_NOTE, HENRIKSEN_NOTE,
         ("stjerne38", "stjerne39"), "Box 328; compare the full name and Utah association against the original jacket, then request the mission assignment record.", 0),
        (9, HENRIOTT, "Jack Avis Henriott", "high_confidence", "occupation_only_found", HENRIOTT_ID, HENRIOTT_TIME,
         ("army", "tech", "codes"), "Box 328; seek the civilian employer and chronological relation of the Army entry to the OSS detail.", 0),
        (28, HEPPNER, "Richard P. Heppner", "high_confidence", "documented_prewar_employer_found", HEPPNER_ID, HEPPNER_TIME,
         ("nps", "interview", "court", "dart"), "Box 329; seek a dated firm directory, application or first government appointment to check his last civilian job.", 0),
        (30, HERANT, "Gilbert Herant", "high_confidence", "requires_archival_review", HERANT_ID, HERANT_ID,
         ("shd", "herant"), "Compare Box 329 with the actual French dossiers GR 28 P 4 168 / 14 and GR 16 P 290688, not just their catalogue descriptions.", 0),
    )

    def ref(k, support="context_only", locator=None):
        return dict(source_key=P+k, support_type=support, locator_override=locator)

    people, attempts, claims, affiliations, index_refs = [], [], [], [], {}
    for row, pid, name, identity, status, assessment, note, keys, action, rejected in records:
        index_refs[pid] = ref("index", locator=f"Printed p. 204/{row}, Box {328 if row < 26 else 329}")
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=assessment, research_status=status,
                           manual_review_required=True, archival_review_priority="medium" if row in (3, 28) else "high",
                           next_action=action, **({"name_variants": ["Roger Robert Henri Henquet"]} if row == 3 else {})))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 204/{row}: "{name}"; NARA, military, wartime identity and career sources: ' + ", ".join(keys),
                             query_variant_type="page204_opening_career_and_identity", attempt_number=1,
                             started_at=DATE+"T19:38:00-05:00", completed_at=DATE+"T19:48:00-05:00",
                             outcome="source_reviewed", sources_reviewed=1+len(keys), candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None, research_notes=note, next_action=action,
                             research_agent_version=VERSION))

    def claim(k, pid, typ, text, evidence, identity, timing, quality, confidence, publication, refs, link=None):
        claims.append(dict(key=P+k, person_id=pid, affiliation_key=link, claim_type=typ, claim_text=text,
                           evidence_paraphrase=evidence, identity_match_assessment=identity,
                           temporal_assessment=timing, source_quality=quality, claim_confidence=confidence,
                           publication_status=publication, match_notes=identity, sources=[index_refs[pid], *refs]))

    for k, pid, org, name_found, role, city, region, identity, timing, tier, statement, refs in (
        ("oil", HENQUET, "slb", "Schlumberger Oil in Texas", "Oilfield services work", None, "Texas",
         HENQUET_ID, HENQUET_TIME, B, "Roger Henquet worked at Schlumberger's oilfield services business before volunteering for OSS.",
         [ref("briscoe", "supports"), ref("memo"), ref("directors"), ref("slb")]),
        ("law", HEPPNER, "firm", "Donovan's law firm", "Lawyer", None, None,
         HEPPNER_ID, HEPPNER_TIME, C, "Richard P. Heppner practiced at William J. Donovan's law firm before the war.",
         [ref("interview", "supports"), ref("nps", "supports"), ref("court"), ref("dart")]),
    ):
        key = P+k
        affiliations.append(dict(key=key, person_id=pid, organization_key=P+org, organization_name_as_found=name_found,
                                 relationship_type="employment", employer_name_status="named", role_title=role, occupation=role,
                                 date_precision="Earlier role; exact tenure unknown", city=city, state_or_region=region,
                                 country="United States", pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                                 source_quality=tier, claim_confidence="high", publication_status="published", research_notes=timing))
        claim(k+"-claim", pid, "other_pre_oss_affiliation", statement, timing, identity, timing, tier, "high", "published", refs, key)

    key = P+"henriott-trade"
    affiliations.append(dict(key=key, person_id=HENRIOTT, relationship_type="unknown",
                             role_title="Motor vehicle mechanic or repairer", occupation="Motor vehicle mechanic or repairer",
                             start_date="1942-06-29", end_date="1942-06-29", date_precision="Single Army observation, not an interval",
                             pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence="high_confidence",
                             source_quality=A, claim_confidence="high", publication_status="publish_qualified", research_notes=HENRIOTT_TIME))
    claim("henriott-claim", HENRIOTT, "occupation", "The Army record dated June 29, 1942 lists a motor-vehicle repair occupation.",
          HENRIOTT_TIME, HENRIOTT_ID, HENRIOTT_TIME, A, "high", "publish_qualified",
          [ref("army", "supports"), ref("tech"), ref("codes", "supports")], key)
    claim("herant-identity", HERANT, "identity", "A wartime OSS report identifies Gilbert Herant at the printed French grade.",
          HERANT_ID, HERANT_ID, "This is wartime identity evidence, not an earlier assignment.",
          A, "high", "published", [ref("herant", "supports"), ref("shd", "supports")])
    claim("henriksen-lead", HENRIKSEN, "identity", "An exact-name Danish mission lead requires wartime corroboration.",
          HENRIKSEN_NOTE, HENRIKSEN_NOTE, "Dates concern the mission record, not the unresolved link to the later OSS filing.",
          C, "low", "withheld_low_confidence", [ref("stjerne38"), ref("stjerne39")])
    return dict(bundle_version=VERSION, reviewer="Before OSS page 204 opening reviewer", sources=sources,
                organizations=orgs, affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerow(("candidate_match", HENRIOTT_MATCH, "accepted", HENRIOTT_ID, bundle["reviewer"], VERSION))
