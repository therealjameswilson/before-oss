"""Reproduce page 205 opening reviews for named work and earlier institutional roles."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE

P = "b1115-p205-opening-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page205-opening_batch-1115_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1115_page205_opening.csv"
HERMAN = "33ad6b83-27ec-5def-9360-e7153d946168"
PHILIP = "1a6d70a4-ac15-5227-9419-dd6757c25743"
HERSTAD = "2cda98a2-60ae-5043-8c58-a47b9f667c08"
HERSTAD_MATCH = "34bdfbf6-6781-5a06-b97a-ccfb4428ada5"
HERMAN_ID = ("The distinctive full name agrees with Gettysburg College's collection for Stewart Herman Jr. "
             "His dated letter on American Church in Berlin letterhead addresses the OSS executive officer and "
             "ties the pastor and his government service to OSS.")
HERMAN_CHURCH_TIME = ("A 1947 notice dates his Berlin pastorate from 1936, and the April 1941 newspaper "
                      "still identifies him in that role. The reviewed sources describe the wartime transition "
                      "in different ways; no single date of final church employment or uninterrupted service is asserted.")
HERMAN_EMBASSY_TIME = ("Herman's 1945 letter specifically describes earlier work with the American Embassy in Berlin. "
                       "A historical study places embassy work in 1939–41, while contemporary reporting separately "
                       "identifies him as a pastor in 1941. The sources do not establish a formal embassy job title, "
                       "exclusive succession between the two roles, or a direct transfer from Berlin to OSS.")
PHILIP_ID = ("The Field Museum biographical study identifies Philip Hershkovitz both by his exact name and by his "
             "1943 departure for wartime service and assignment to OSS. His own Smithsonian publication "
             "corroborates his preceding scholarship and fieldwork.")
PHILIP_MICH_TIME = ("The Field Museum biographical chapter documents the 1931–32 paid undergraduate assistantship, "
                    "distinguishing the position's earnings from his additional taxidermy work. This was an "
                    "earlier job, not his later Field Museum appointment, and does not establish his final civilian employer.")
PHILIP_PITT_TIME = ("The Field Museum study documents work as a zoology undergraduate assistant in 1930–31. "
                    "The reviewed passage does not establish compensation for this particular position.")
PHILIP_BACON_TIME = ("Hershkovitz describes holding the Smithsonian traveling scholarship from 1941 to 1943; "
                     "the institutional archive confirms the award and the Field Museum study dates his wartime "
                     "interruption to 1943. A scholarship is not evidence of salaried employment.")
HERSTAD_ID = ("The indexed name and a unique protected field match the Army entry. The National Park Service "
              "history independently reproduces an August 1943 source identifying Arne I. Herstad in OSS.")
HERSTAD_TIME = ("The October 1942 Army form supplies a single civilian-occupation observation. Neither the form "
                "nor the later OSS correspondence names the earlier firm, dates his OSS appointment, or "
                "independently places him in the 99th Infantry Battalion.")


def build():
    sources = [dict(s, key=P+k, access_date=DATE) for s, k in zip(official(), ("index", "army", "tech", "codes"), strict=True)]
    sources[0].update(locator="Printed p. 205, Box 330", archival_identifier="RG 226, Entry A1-224, Box 330",
                      rights_notes="Retains all printed name and rank fields; full identifiers remain private.")
    sources[1]["locator"] = "ASNEF.FIN.DAT; October 29, 1942 Army entry for Arne I. Herstad"
    sources[3]["locator"] = "Physical pp. 173–174; skill-level key and construction occupation group 5,7,9-32"
    specs = (
        ("getty", "https://archives.gettysburg.edu/repositories/4/resources/241", "MS-255: Papers of Stewart Herman, Jr.",
         "Gettysburg College, Special Collections and College Archives", "Gettysburg College",
         None, "Biographical note and American Church in Berlin manuscript", B),
        ("letter", "https://www.cia.gov/readingroom/docs/CIA-RDP13X00001R000100200004-8.pdf",
         "Stewart W. Herman to Charles S. Cheston, March 1, 1945", "Stewart W. Herman", "Central Intelligence Agency Reading Room",
         "1945-03-01", "CIA-RDP13X00001R000100200004-8; signed American Church in Berlin letter to OSS", A),
        ("oregon", "https://oregonnews.uoregon.edu/lccn/sn85042470/1941-04-04/ed-1/seq-1.pdf",
         "The Oregon Statesman, April 4, 1941", None, "The Oregon Statesman; scan via Historic Oregon Newspapers",
         "1941-04-04", "Printed p. 1, Berlin report identifies Stewart Herman as pastor", C),
        ("witness", "https://tbs.edu/wp-content/uploads/2023/06/1947-01-16_VOL.-25_NO.-38.pdf",
         "The Gospel Witness, January 16, 1947", None, "The Gospel Witness and Protestant Advocate; scan via Toronto Baptist Seminary",
         "1947-01-16", "Stewart Herman's American Church pastorate described as beginning in 1936", C),
        ("woltering", "https://academicworks.cuny.edu/gc_etds/2589/",
         "A Christian World Order: Protestants, Democracy and Christian Aid to Germany, 1945–1961",
         "Ky N. Woltering", "CUNY Graduate Center, Academic Works", "2018",
         "Section Stewart Herman and the World Council of Churches; embassy and church roles discussed separately", C),
        ("patterson", "https://libsysdigi.library.uiuc.edu/OCA/Books2008-11/studiesinneotrop/studiesinneotrop39fiel/studiesinneotrop39fiel.pdf",
         "A Biographical Sketch of Philip Hershkovitz, with a Complete Scientific Bibliography", "Bruce D. Patterson",
         "Field Museum of Natural History, Fieldiana: Zoology, New Series 39; scan via University of Illinois", "1987",
         "Printed pp. 1–3; Pittsburgh, paid Michigan assistantship, Bacon scholarship and wartime interruption", B),
        ("smithsonian", "https://siarchives.si.edu/collections/auth_per_fbr_eacp393", "Hershkovitz, Philip",
         "Smithsonian Institution Archives", "Smithsonian Institution", None,
         "Biographical authority entry, award and 1941–43 Colombia fieldwork", B),
        ("bacon", "https://repository.si.edu/server/api/core/bitstreams/526c48b1-1a1f-43ff-8839-fb665338f0c4/content",
         "Mammals of Northern Colombia, scholarship acknowledgment", "Philip Hershkovitz",
         "Proceedings of the United States National Museum; Smithsonian Research Online", None,
         "Opening paragraph before printed p. 51; author dates Bacon scholarship tenure to 1941–43", A),
        ("fieldpost", "https://libsysdigi.library.illinois.edu/oca/Books2008-08/bulletin1/bulletin18chic/bulletin18chic.pdf",
         "Chicago Natural History Museum Bulletin, April 1947", None, "Chicago Natural History Museum; scan via University of Illinois",
         "1947-04", "Printed p. 7, staff notice dates the separate assistant curator appointment to the postwar period", A),
        ("nps", "https://www.nps.gov/parkhistory/online_books/oss/chap7.pdf",
         "Daily Life in Camp, Park and Town", "John Whiteclay Chambers II", "National Park Service",
         None, "OSS Training in the National Parks and Service Abroad, chap. 7, note 69; August 1, 1943 letter by Arne I. Herstad", B),
        ("nps-europe", "https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm",
         "OSS in Action: The Mediterranean and European Theaters", "John Whiteclay Chambers II", "National Park Service",
         None, "Norwegian Operational Group; group recruitment is not proof of every member's earlier unit", B),
    )
    sources.extend(dict(source(P+k, url, title, author, repo, date, loc, q), access_date=DATE)
                   for k, url, title, author, repo, date, loc, q in specs)
    orgs = [
        dict(key=P+"church", canonical_name="American Church in Berlin", historical_name="The American Church in Berlin",
             organization_type="interdenominational church", sector="labor_nonprofit_and_religion", city="Berlin", country="Germany",
             normalization_notes="The pastor's letterhead identifies the historical interdenominational congregation."),
        dict(key=P+"embassy", canonical_name="U.S. Embassy in Berlin", historical_name="American Embassy in Berlin",
             organization_type="diplomatic mission", sector="federal_government", city="Berlin", country="Germany",
             normalization_notes="Historical diplomatic post, distinct from a later government reassignment or the American Church."),
        dict(key=P+"mich", canonical_name="University of Michigan Museum of Zoology", historical_name="Museum of Zoology, University of Michigan",
             organization_type="university museum", sector="academia_and_research", city="Ann Arbor", state_or_region="Michigan", country="United States",
             normalization_notes="Named employing unit of the University of Michigan; distinct from the Field Museum in Chicago."),
        dict(key=P+"pitt", canonical_name="University of Pittsburgh Department of Zoology", historical_name="Department of Zoology, University of Pittsburgh",
             organization_type="university department", sector="academia_and_research", city="Pittsburgh", state_or_region="Pennsylvania", country="United States",
             normalization_notes="Retains the specific academic department. The assistantship is not independently shown to be paid."),
        dict(key=P+"smith", canonical_name="Smithsonian Institution", historical_name="Smithsonian Institution",
             organization_type="research and museum institution", sector="academia_and_research", city="Washington", state_or_region="District of Columbia",
             country="United States", normalization_notes="Scholarship sponsor; not attributed as Philip Hershkovitz's employer."),
    ]

    def ref(k, support="context_only", loc=None):
        return dict(source_key=P+k, support_type=support, locator_override=loc)

    rows = (
        (13, HERMAN, "Stewart W. Herman Jr.", HERMAN_ID, "documented_prewar_employer_found",
         "Berlin pastorate and embassy work are documented separately; the final civilian and OSS transition dates remain open.",
         ("getty", "letter", "oregon", "witness", "woltering"), "Compare Box 330 with the embassy appointment and the earliest OSS assignment."),
        (31, PHILIP, "Philip I. Hershkovitz / Philip Hershkovitz", PHILIP_ID, "documented_prewar_employer_found",
         "Paid Michigan assistantship, Pittsburgh academic role and the Smithsonian scholarship are separate.",
         ("patterson", "smithsonian", "bacon", "fieldpost"), "Compare Box 330 for the 1943 service entry and a possible final civilian employer."),
        (32, HERSTAD, "Arne I. Herstad", HERSTAD_ID, "occupation_only_found",
         HERSTAD_TIME, ("army", "tech", "codes", "nps", "nps-europe"),
         "Compare Box 330 and the 99th Infantry Battalion roster for an actual assignment and a named civilian workplace."),
    )
    people, attempts, claims, affs, index_refs = [], [], [], [], {}
    for row, pid, name, identity, status, note, ks, next_action in rows:
        index_refs[pid] = ref("index", loc=f"Printed p. 205/{row}, Box 330")
        people.append(dict(person_id=pid, identity_status="high_confidence", identity_evidence=identity, research_status=status,
                           manual_review_required=True, archival_review_priority="high" if pid == HERSTAD else "medium",
                           next_action=next_action))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 205/{row}: "{name}"; wartime identity and dated work records; ' + ", ".join(ks),
                             query_variant_type="page205_opening_career_and_identity", attempt_number=1,
                             started_at=DATE+"T20:14:00-05:00", completed_at=DATE+"T20:23:00-05:00",
                             outcome="source_reviewed", sources_reviewed=1+len(ks),
                             candidate_sources_rejected=int(pid in (PHILIP, HERSTAD)),
                             rejection_reasons=("Do not project postwar museum employment backward." if pid == PHILIP else
                                                "Group recruiting history does not establish an individual prior unit." if pid == HERSTAD else None),
                             research_notes=note, next_action=next_action, research_agent_version=VERSION))

    def work(k, pid, org, name_found, role, relationship, text, identity, timing, quality, rs, *, earlier=True, **data):
        key = P+k
        pub = "published" if earlier else "publish_qualified"
        affs.append(dict(key=key, person_id=pid, organization_key=P+org if org else None,
                         organization_name_as_found=name_found, role_title=role, relationship_type=relationship,
                         employer_name_status="named" if relationship == "employment" else None,
                         pre_oss_temporal_basis="documented_prewar" if earlier else "temporal_relation_uncertain",
                         identity_confidence="high_confidence", source_quality=quality, claim_confidence="high",
                         publication_status=pub, research_notes=timing, **data))
        claims.append(dict(key=key+"-claim", person_id=pid, affiliation_key=key,
                           claim_type="occupation" if pid == HERSTAD else "other_pre_oss_affiliation",
                           claim_text=text, evidence_paraphrase=timing, identity_match_assessment=identity,
                           temporal_assessment=timing, source_quality=quality, claim_confidence="high",
                           publication_status=pub, match_notes=identity, sources=[index_refs[pid], *rs]))

    work("berlin-pastorate", HERMAN, "church", "The American Church in Berlin", "Pastor", "employment",
         "Stewart Herman Jr. was pastor of the American Church in Berlin beginning in 1936.",
         HERMAN_ID, HERMAN_CHURCH_TIME, B, [ref("letter", "supports"), ref("oregon", "supports"), ref("witness", "supports"), ref("getty")],
         start_date="1936", date_precision="Reported start in 1936; attested as pastor in April 1941", city="Berlin", country="Germany")
    work("berlin-embassy", HERMAN, "embassy", "American Embassy in Berlin", "Embassy work (formal title not established)", "government_assignment",
         "Herman described earlier work with the American Embassy in Berlin.",
         HERMAN_ID, HERMAN_EMBASSY_TIME, A, [ref("letter", "supports"), ref("woltering")],
         date_precision="Earlier embassy work documented; specific appointment dates not established", city="Berlin", country="Germany")
    work("michigan-assistant", PHILIP, "mich", "Museum of Zoology, University of Michigan", "Undergraduate assistant", "employment",
         "Philip Hershkovitz held a paid assistantship at the University of Michigan Museum of Zoology in 1931–32.",
         PHILIP_ID, PHILIP_MICH_TIME, B, [ref("patterson", "supports"), ref("fieldpost"), ref("smithsonian")],
         start_date="1931", end_date="1932", date_precision="Calendar years reported, not exact appointment dates", city="Ann Arbor",
         state_or_region="Michigan", country="United States")
    work("pittsburgh-assistant", PHILIP, "pitt", "Department of Zoology, University of Pittsburgh", "Undergraduate assistant", "professional_affiliation",
         "Hershkovitz was an undergraduate assistant in zoology at the University of Pittsburgh in 1930–31.",
         PHILIP_ID, PHILIP_PITT_TIME, B, [ref("patterson", "supports"), ref("smithsonian")],
         start_date="1930", end_date="1931", date_precision="Years reported; payment and exact tenure unestablished",
         city="Pittsburgh", state_or_region="Pennsylvania", country="United States")
    work("bacon-scholarship", PHILIP, "smith", "Smithsonian Institution", "Walter Rathbone Bacon traveling scholar", "professional_affiliation",
         "A Smithsonian traveling scholarship supported Hershkovitz's research in Colombia in 1941–43.",
         PHILIP_ID, PHILIP_BACON_TIME, A, [ref("bacon", "supports"), ref("smithsonian", "supports"), ref("patterson")],
         start_date="1941", end_date="1943", date_precision="Award tenure as reported by the author; research was in Colombia",
         country="Colombia")
    work("herstad-construction", HERSTAD, None, None, "Semiskilled construction occupation, not elsewhere classified", "unknown",
         "The October 29, 1942 Army entry records a semiskilled construction occupation.",
         HERSTAD_ID, HERSTAD_TIME, A, [ref("army", "supports"), ref("tech"), ref("codes", "supports"), ref("nps"), ref("nps-europe")],
         earlier=False, occupation="Semiskilled construction work", start_date="1942-10-29", end_date="1942-10-29",
         date_precision="Dated Army observation, not an employment interval")

    return dict(bundle_version=VERSION, reviewer="Before OSS page 205 opening reviewer", sources=sources,
                organizations=orgs, affiliations=affs, claims=claims, person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerow(("candidate_match", HERSTAD_MATCH, "accepted", HERSTAD_ID, bundle["reviewer"], VERSION))
