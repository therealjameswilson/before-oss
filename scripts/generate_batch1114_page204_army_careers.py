"""Review the page 204 Army occupations, conflicted identities, and civilian leads."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE

P = "b1114-p204-army-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page204-army-careers_batch-1114_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1114_page204_army.csv"
D = "D_correlative_or_secondary"
DOROTHY = "abc2d276-b2bd-5e82-bb0f-afc4f82600b6"
HERBERICK = "5d30a22c-2c4a-58f6-b357-fd736bd3c3a5"
RAFFORD = "ba35b5ba-0874-5255-b140-bd83d9d3f166"
HERBST = "461e3f46-e5c6-5f4f-9b23-fe1254cd73be"
HENSCHEL_A = "463fe436-1242-54ea-8414-3153e88d72d3"
HENSCHEL_B = "4d30e653-411a-500c-aef2-ec86ed30d062"
EXACT = "The indexed name and a nonshared protected field agree with the official Army entry."
OBSERVATION = "This is a dated Army-entry observation, not a job interval or an OSS appointment date."
DOROTHY_ID = ("The obituary identifies Dorothy Herchenroeder by her rare surname and documented wartime OSS service. "
              "The 1946 official report confirms the middle initial C and the longer surname spelling, while the "
              "original OSS index spelling Herchenroede is retained. Assimilated grade in the obituary is not proof of a commission.")
DOROTHY_TIME = ("The obituary reports Washington stenography and OSS work between 1939 and 1946. It combines the "
                "Social Security Board and the War Manpower Commission in its agency description. Federal records "
                "show that the commission was created in April 1942 and that the Employment Service moved from "
                "the board to the commission in September 1942. That administrative sequence does not prove her "
                "individual transfer, exact office, employer dates, or the order of her assignments.")
HERBERICK_ID = ("The OSS Morale Operations liquidation memo and a 1954 trade report both identify Bernard F. "
                "Herberick in connection with OSS. The 1940 Oranges directory's street-section entry gives the "
                "same name but no employer. The later television research article does not place that work before OSS.")
HERBST_ID = ("The distinctive printed name matches the author identified in the Iowa institutional studies and "
             "the biography of Josephine Frey Herbst. Both connect her to the Office of the Coordinator of Information, "
             "the wartime predecessor represented in OSS records. The filing alone does not prove that she later served in OSS.")
HERBST_TIME = ("The Iowa study places the federal work in 1942. The biographical chronology places the end in May "
               "1942, before the June 13 establishment of OSS. That is evidence of an earlier job, not an "
               "immediate OSS transfer, service record, or employment starting in December 1941.")

# Printed row, person ID, indexed name, candidate ID, observed date, physical table locator, role, limitation.
ARMY_ROWS = """1|1cdeeef6-cbce-5d31-a8be-a08257a99c39|Robert A. Henning Jr.|8475c317-3c4b-57c0-99ae-56eff870804d|1942-01-13|p. 173, 4,6-35 and skill key|Semiskilled upholsterer|The distinct suffix is present on the Army entry. The code does not identify an upholstery shop or product.
10|2c28e2c6-136f-5eef-b2d8-7a3a6cfc90db|Alfred B. Henry|3336b988-376b-54b2-ace2-547ed04d9bd6|1942-09-24|p. 171, 0-48|Draftsman|The civilian field does not name a drafting specialty, office, or employer.
15|73b92a3c-662c-514c-8824-c4f771ac7574|Nolan P. Henry|681007a0-dbbf-5a92-89c1-81d500d525be|1941-03-22|p. 172, 3-16|Farm hand on a general farm|No specific farm, legal employer, or evidence of farm ownership appears.
16|0ed4dfdf-0c82-5852-910f-6c800294c490|Roscoe L. Henry|81cb67d5-c6da-5be8-8340-f0ad2e7aabf0|1942-09-16|p. 171, 1-25|Office machine operator|No machine type, office, corporation or government department is named.
20|c9c76fd9-8c20-56c8-8993-700ddf00e541|Arthur G. Hensley|d51dc4f3-647e-5f98-abb1-5073bd46f3af|1942-12-11|p. 173, 4,6,8-19 and skill key|Unskilled textile manufacturing occupation, not elsewhere classified|The code identifies a residual manufacturing group rather than a specific mill, task, or named employer.
29|75729104-e0ac-5953-b477-6bc953e5081c|Robert L. Heppner|da7eefb4-3503-5238-ae58-5e149383e664|1942-10-05|p. 174, 5,7,9-03 and p. 173 skill key|Semiskilled aircraft-building occupation, not elsewhere classified|There is no plant or employer name. Local aircraft-manufacturing activity does not identify his workplace; do not copy the adjacent Richard Heppner finding.
33|201b8e8b-3fb6-571a-82e1-1537f18c4198|Clifford W. Herbert|20ed85a5-141a-5f98-8cd0-2c00a83546e9|1942-10-30|p. 174, 4-80|Tinsmith, coppersmith or sheet-metal worker|The category does not distinguish the three trades, specify a shop or prove employment by a factory.
43|002565ae-af84-57b4-9ee6-b76e92519d4d|John J. Herbst|cdff607d-27f3-505b-b341-5ac38ea46f9e|1942-06-18|p. 171, 1-34|Shipping or receiving clerk|The Army does not name a shipping line, warehouse, other company or an OSS appointment date."""


def build():
    sources = [dict(s, key=P+k, access_date=DATE) for s, k in zip(official(), ("index", "army", "tech", "codes"), strict=True)]
    sources[0].update(locator="Printed p. 204, Boxes 328–329", archival_identifier="RG 226, Entry A1-224, Boxes 328–329",
                      rights_notes="Protect service numbers; retain the printed spelling and separate Henschel filings.")
    sources[2]["locator"] = "Physical pp. 44–46, standard and enlisted-reserve field layouts"
    sources[3]["locator"] = "Physical pp. 171–174, applicable period civilian classifications and skill-level key"
    specs = (
        ("dorothy", "https://www.valleyreporter.com/index.php/news/obit/2495-",
         "Dorothy Herchenroeder Rood", "The Valley Reporter", "2009-04-22",
         "Biographical paragraph, federal stenography and wartime OSS work", C),
        ("aac", "https://israeled.org/wp-content/uploads/2025/04/Anglo_American_Committee_Report_1946.pdf",
         "Report of the Anglo-American Committee of Enquiry", "Anglo-American Committee of Enquiry; scan via Center for Israel Education",
         "1946", "Appendix VII, Secretarial Staff, Miss Dorothy C. Herchenroeder", A),
        ("wmc", "https://www.archives.gov/research/guide-fed-records/groups/211.html",
         "Records of the War Manpower Commission", "National Archives and Records Administration", None,
         "RG 211, administrative history and U.S. Employment Service predecessor agencies", A),
        ("eo", "https://www.govinfo.gov/content/pkg/FR-1942-04-21/pdf/FR-1942-04-21.pdf",
         "Federal Register, April 21, 1942", "Office of the Federal Register", "1942-04-21",
         "Executive Order 9139, establishing a separate War Manpower Commission on April 18", A),
        ("herberick-mo", "https://wartimearchive.com/document/oss-liquidation-files-oss-liquidation-mo-branch",
         "MO Personnel, OSS liquidation files", "Morale Operations Branch; historical document via The Wartime Archive", None,
         "Personnel list citing the November 25, 1945 liquidation order; Bernard F. Herberick", A),
        ("herberick-tv", "https://www.worldradiohistory.com/Archive-TV-Index/1954/TV-Index-1954-03-22-54.pdf",
         "TV Index, March 22, 1954", "TV Index; scan via World Radio History", "1954-03-22",
         "Local Station Activity, researcher Bernard F. Herberick identified as formerly OSS", C),
        ("oranges", "https://www.digifind-it.com/maplewood/data/city-directories/1940/1940_p13.pdf",
         "Oranges Directory, 1940", "Maplewood Memorial Library Digital Archive", "1940",
         "Street section, entry for Bernard F. Herberick; no employer is shown", C),
        ("rafford", "https://documents3.theblackvault.com/documents/jfkfiles/jfk2022/104-10177-10121.pdf",
         "Released archival document 104-10177-10121", "National Archives JFK collection; later public scan via The Black Vault",
         None, "Physical pp. 27–28; Rafford W. Herbert entry and pseudonym footnote", A),
        ("hentz", "https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_H.pdf",
         "Dossiers individuels de résistance, H", "Service historique de la Défense; scan via Musée de la Résistance en ligne",
         None, "GR 16 P 290613, Louis Marie Hentz; catalogue entry", A),
        ("percin", "https://www.servicehistorique.sga.defense.gouv.fr/ark/249684",
         "Dossier individuel de personnel de Percin de Frédéric Henry", "Service historique de la Défense", None,
         "Archival item 249684; Frédéric Henry is part of a different filed name", A),
        ("manhes", "https://bibliotheques-numeriques.defense.gouv.fr/cdem/document/0a9006a1-8565-4b66-9eae-0f7381b7fa1f",
         "Buchenwald: l’organisation et l’action clandestines des déportés français, 1944–1945",
         "Centre de documentation de l’École militaire", None,
         "Associated person: Frédéric-Henry Manhès; different surname", B),
        ("herbst-iowa", "https://www.lib.uiowa.edu/scua/bai/bevilacq.htm",
         "An Introduction to Josephine Herbst, Novelist", "Books at Iowa, University of Iowa Libraries", "1976",
         "Winifred Farrant Bevilacqua, 1942 Coordinator of Information passage", B),
        ("herbst-bio", "https://www.ebsco.com/research-starters/history/josephine-frey-herbst",
         "Josephine Frey Herbst", "EBSCO Research Starters", None,
         "Life's Work; Coordinator of Information position, German-language radio scripts and May 1942 end", C),
        ("herbst-papers", "https://aspace.lib.uiowa.edu/repositories/2/resources/733",
         "Josephine Herbst Papers", "University of Iowa Special Collections", None,
         "Biographical section, 1935 articles for the New York Post", B),
        ("coi", "https://www.archives.gov/research/guide-fed-records/groups/226.html",
         "Records of the Office of Strategic Services", "National Archives and Records Administration", None,
         "RG 226 administrative history, Office of the Coordinator of Information predecessor and June 13, 1942 OSS establishment", A),
    )
    for k, url, title, publisher, date, locator, quality in specs:
        sources.append(dict(source(P+k, url, title, None, publisher, date, locator, quality), access_date=DATE))

    people, attempts, claims, affiliations, decisions = [], [], [], [], []
    wmc = dict(key=P+"commission", canonical_name="War Manpower Commission", historical_name="War Manpower Commission",
               organization_type="federal agency", sector="federal_government", city="Washington", state_or_region="District of Columbia",
               country="United States", active_dates="1942–1945",
               normalization_notes="The commission was established separately from the Social Security Board. The obituary's wording is preserved on the qualified person claim; the institutions are not merged.")
    coi = dict(key=P+"coi", organization_id="70915c6a-2d7e-51e7-b1c5-55de6a714851",
               canonical_name="Office of the Coordinator of Information", historical_name="Coordinator of Information",
               aliases=["COI"], organization_type="federal intelligence and information office", sector="federal_government",
               active_dates="1941-07-11 to 1942-06-13",
               normalization_notes="A separate predecessor whose functions were divided between OSS and OWI; no individual transfer follows from institutional succession.")
    post = dict(key=P+"post", organization_id="cfcc273d-e922-5a7a-9b47-7cefd2b11b8c",
                canonical_name="New York Post", historical_name="New York Post", aliases=["The New York Post"],
                organization_type="newspaper", sector="journalism_and_media", city="New York", state_or_region="New York",
                country="United States", normalization_notes="Historical newspaper title preserved.")

    def ref(k, loc=None, kind="context_only"):
        return dict(source_key=P+k, locator_override=loc, support_type=kind)

    def refs(row, *rest):
        return [ref("index", f"Printed p. 204/{row}, Box {328 if row < 25 else 329}"), *rest]

    def review(row, pid, name, identity, status, note, references, *, reject=0, followup="", identity_note=None, variants=None):
        nxt = f"Review Box {328 if row < 25 else 329} for the employment application and earliest OSS assignment."
        if followup:
            nxt += " " + followup
        record = dict(person_id=pid, identity_status=identity, identity_evidence=identity_note or note,
                      research_status=status, manual_review_required=True, archival_review_priority="high", next_action=nxt)
        if variants:
            record["name_variants"] = variants
        if row in (18, 19):
            record["possible_duplicate_group"] = "p204-walter-henschel-b613"
        people.append(record)
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 204/{row}: "{name}"; Army index or career evidence, wartime identity and chronology.',
                             query_variant_type="page204_reviewed_army_and_career_sources", attempt_number=1,
                             started_at=DATE+"T19:52:00-05:00", completed_at=DATE+("T20:02:00-05:00" if row == 44 else "T19:58:00-05:00"),
                             outcome="source_reviewed", sources_reviewed=len(references), candidate_sources_rejected=reject,
                             rejection_reasons=note if reject else None, research_notes=note, next_action=nxt, research_agent_version=VERSION))

    def claim(row, pid, kind, stat, note, references, *, linked=None, identity=EXACT, timing=OBSERVATION,
              quality=A, confidence="high", publication="published"):
        claims.append(dict(key=P+f"claim-{row}", person_id=pid, affiliation_key=linked, claim_type=kind,
                           claim_text=stat, evidence_paraphrase=note, identity_match_assessment=identity,
                           temporal_assessment=timing, source_quality=quality, claim_confidence=confidence,
                           publication_status=publication, match_notes=identity, sources=references))

    for line in ARMY_ROWS.splitlines():
        row, pid, name, cid, day, loc, role, note = line.split("|")
        row = int(row)
        pub = "published" if day < "1942-06-13" else "publish_qualified"
        r = refs(row, ref("army", f"Entry dated {day}; exact private crosswalk", "supports"),
                 ref("tech", "Format and civilian occupation field"), ref("codes", "Physical " + loc, "supports"))
        review(row, pid, name, "high_confidence", "occupation_only_found", note, r, identity_note=EXACT)
        key = P+f"occupation-{row}"
        affiliations.append(dict(key=key, person_id=pid, relationship_type="unknown", role_title=role, occupation=role,
                                 start_date=day, end_date=day, date_precision="Single Army observation; not an employment interval",
                                 pre_oss_temporal_basis="documented_prewar" if pub == "published" else "temporal_relation_uncertain",
                                 identity_confidence="high_confidence", source_quality=A, claim_confidence="high",
                                 publication_status=pub, research_notes=OBSERVATION))
        claim(row, pid, "occupation", f"The Army entry dated {day} records {role.lower()}.", note, r, linked=key, publication=pub)
        decisions.append((cid, "accepted", EXACT))

    for row, pid, name, identity, note in (
        (18, HENSCHEL_A, "Walter R. Henschel", "conflicting",
         "The compared protected field retrieves an Army entry with entirely different given name and surname. The adjacent index filing adds a second middle initial. Neither filing inherits the Army occupation or resolves the other."),
        (19, HENSCHEL_B, "Walter R.B. Henschel", "ambiguous",
         "The second middle initial and independently printed filing must be compared against the original jacket. The Army result for the adjacent Walter R. filing supplies no positive identity evidence for this person."),
    ):
        r = refs(row, ref("army", "April 1942 protected comparison, inconsistent with indexed name", "contradicts"))
        review(row, pid, name, identity, "needs_identity_review", note, r, reject=1,
               followup="Compare both Box 328 Henschel jackets and do not transfer occupational codes.")
        claim(row, pid, "identity", "These Walter Henschel filings remain separate and the Army comparison is unresolved.",
              note, r, identity=note, timing="No earlier assignment or job is attributed.", confidence="medium", publication="publish_qualified")
        if row == 18:
            decisions.append(("533d21ea-e6bc-5e2f-b843-3956b621c125", "rejected", note))

    pid = "9004c46a-bf55-5d79-9c7d-fd2aad89d597"
    r = refs(25, ref("army", "January 1941 entry, initial and field agree, forename differs"), ref("tech"))
    note = ("The Army spells the forename Vergil rather than Virgil. A matching private field and initial support "
            "a possible variant, not a correction; no independent bridge was located. The coded field does not "
            "identify an actual trade or earlier employer.")
    review(25, pid, "Virgil C. Henson / Vergil C. Henson", "probable", "needs_identity_review", note, r,
           followup="Compare the printed spelling and both grade records in the original file.")
    claim(25, pid, "identity", "Vergil is a possible Army spelling, not an established identity.",
          note, r, identity=note, timing="No earlier role is established.", confidence="low", publication="withheld_low_confidence")
    decisions.append(("f6adb8d8-1728-50d5-a610-b74e0b2c6e24", "probable", note))

    r = refs(46, ref("dorothy", kind="supports"), ref("aac"), ref("wmc"), ref("eo"))
    review(46, DOROTHY, "Dorothy C. Herchenroede / Dorothy C. Herchenroeder", "high_confidence", "needs_temporal_review",
           DOROTHY_TIME, r, identity_note=DOROTHY_ID, variants=["Dorothy C. Herchenroeder", "Dorothy Herchenroeder Rood"],
           followup="Locate a dated personnel register or payroll appointment establishing the exact federal agency and sequence.")
    key = P+"stenography"
    affiliations.append(dict(key=key, person_id=DOROTHY, organization_key=P+"commission",
                             organization_name_as_found="Social Security Board's War Manpower Commission",
                             relationship_type="government_assignment", role_title="Stenographer (reported)",
                             occupation="Stenographer", date_precision="Reported federal career spans 1939–46; position dates unknown",
                             city="Washington", state_or_region="District of Columbia", country="United States",
                             pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence="high_confidence",
                             source_quality=C, claim_confidence="medium", publication_status="publish_qualified",
                             research_notes=DOROTHY_TIME))
    claim(46, DOROTHY, "other_pre_oss_affiliation",
          "An obituary reports federal stenography in Washington; the agency and sequence into OSS remain uncertain.",
          DOROTHY_TIME, r, linked=key, identity=DOROTHY_ID, timing=DOROTHY_TIME,
          quality=C, confidence="medium", publication="publish_qualified")

    r = refs(44, ref("herbst-iowa", kind="supports"), ref("herbst-bio", kind="supports"),
             ref("herbst-papers"), ref("coi"))
    review(44, HERBST, "Josephine Herbst / Josephine Frey Herbst", "high_confidence",
           "documented_prewar_employer_found", HERBST_TIME, r, identity_note=HERBST_ID,
           variants=["Josephine Frey Herbst"],
           followup="Check the physical jacket for appointment history and whether it documents service or a predecessor-office filing.")
    key = P+"herbst-coi"
    affiliations.append(dict(key=key, person_id=HERBST, organization_key=P+"coi",
                             organization_name_as_found="Office of the Coordinator of Information",
                             relationship_type="employment", employer_name_status="named", role_title="German-language radio scriptwriter",
                             occupation="Writer", end_date="1942-05", date_precision="Work in 1942; ended in May according to biographical chronology",
                             city="Washington", state_or_region="District of Columbia", country="United States",
                             pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence",
                             source_quality=B, claim_confidence="high", publication_status="published", research_notes=HERBST_TIME))
    claim(44, HERBST, "other_pre_oss_affiliation",
          "Josephine Herbst wrote radio scripts for the Office of the Coordinator of Information in 1942.",
          HERBST_TIME, r, linked=key, identity=HERBST_ID, timing=HERBST_TIME, quality=B)
    post_time = ("The Iowa finding aid and biographical account document a 1935 article assignment on Germany. "
                 "These sources do not establish a staff contract, exact tenure, or that the paper was her last civilian employer.")
    key = P+"herbst-post"
    affiliations.append(dict(key=key, person_id=HERBST, organization_key=P+"post",
                             organization_name_as_found="New York Post", relationship_type="professional_affiliation",
                             role_title="Reporting assignment", occupation="Journalist", date_precision="Published series in 1935, not a tenure interval",
                             pre_oss_temporal_basis="documented_prewar", identity_confidence="high_confidence", source_quality=B,
                             claim_confidence="high", publication_status="published", research_notes=post_time))
    claims.append(dict(key=P+"claim-44-reporting", person_id=HERBST, affiliation_key=key,
                       claim_type="other_pre_oss_affiliation",
                       claim_text="Herbst reported on Germany for the New York Post in 1935.",
                       evidence_paraphrase=post_time, identity_match_assessment=HERBST_ID,
                       temporal_assessment=post_time, source_quality=B, claim_confidence="high", publication_status="published",
                       match_notes=HERBST_ID, sources=refs(44, ref("herbst-papers", kind="supports"), ref("herbst-bio", kind="supports"))))

    r = refs(32, ref("herberick-mo", kind="supports"), ref("herberick-tv", kind="supports"), ref("oranges"))
    review(32, HERBERICK, "Bernard F. Herberick", "high_confidence", "requires_archival_review", HERBERICK_ID, r, reject=1,
           followup="Seek an occupational directory entry or an appointment date; leave the 1954 role out of pre-OSS evidence.")
    claim(32, HERBERICK, "identity", "Two documents identify Bernard F. Herberick as OSS personnel.",
          HERBERICK_ID, r, identity=HERBERICK_ID, timing="The 1940 directory does not supply a job and the television work is postwar.")

    for row, pid, name, keyset, note, followup in (
        (11, "e9258a6e-8175-5ed8-ab4d-f911a2f4cd14", "Frederic Henry / Frédéric Henry", ("percin", "manhes"),
         "French archive leads use one or both strings as given names in differently filed identities; neither demonstrates that the surname Henry on this OSS filing is an alias. No French military or resistance position is attributed.",
         "Compare the indexed surname, private field and any documented alias with the original jacket."),
        (26, "7c1a1de3-e79e-53b3-b31c-786acad77c6f", "Louis Hentz / Louis Marie Hentz", ("hentz",),
         "The French resistance catalogue has a Louis Marie Hentz and the OSS index notes French status for Louis Hentz. Neither finding aid bridges the individual files or dates an earlier assignment. No occupation is attributed.",
         "Check the OSS jacket against GR 16 P 290613 and any cross-referenced personnel record."),
        (38, RAFFORD, "Rafford W. Herbert", ("rafford",),
         "A released record prints the exact name but labels that occurrence as a pseudonym used in the field correspondence; it does not establish the legal identity or link the use of a pseudonym to the OSS index. No earlier role is assigned.",
         "Compare the jacket with the archival file; do not assume the printed OSS filing itself was a pseudonym."),
    ):
        r = refs(row, *(ref(k) for k in keyset))
        review(row, pid, name, "probable" if row != 11 else "unresolved", "needs_identity_review", note, r, reject=1, followup=followup)
        claim(row, pid, "identity", "The archive lead requires corroboration and does not establish earlier work.",
              note, r, identity=note, timing="No dated pre-OSS role is established.", confidence="low", publication="withheld_low_confidence")

    return dict(bundle_version=VERSION, reviewer="Before OSS page 204 Army and career reviewer", sources=sources,
                organizations=[wmc, coi, post], affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, decision, note, bundle["reviewer"], VERSION)
                         for cid, decision, note in decisions)
