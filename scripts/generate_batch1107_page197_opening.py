"""Record page 197's opening chronology correction and evidence holds."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1106_page196_opening import C

DATE = "2026-11-29"
P = "b1107-p197-open-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page197-opening_batch-1107_2026-11-29.json"
RICHARD = "2ed25b69-80d3-5c7b-91cd-d70bca18cd2a"
GORDON = "bb6aac10-eaea-546b-82b3-b97fefbcc39e"
KAMEO = "879556b7-6051-5986-897a-199b749aeb4a"
TSURU = "4823f777-0938-5b86-9db9-d024b561b78a"
HASKELL = "3aaa55af-c172-55e7-9423-0c6adf55f15d"
WISCONSIN = "hartshorne-university-wisconsin"


def build():
    index, *_ = official()
    sources = [dict(index, key=P + "index", access_date=DATE, locator="Printed p. 197, Boxes 317–318",
                    archival_identifier="RG 226, Entry A1-224, Boxes 317–318")]

    def src(key, url, title, author, publisher, date, locator, quality, **kwargs):
        sources.append(dict(source(P + key, url, title, author, publisher, date, locator, quality),
                            access_date=DATE, **kwargs))

    src("wi", "https://wisconsingeography.wordpress.com/wp-content/uploads/2013/05/1978-cover-pg.pdf",
        "Wisconsin Geographer, volume 16", "Department of Geography, University of Wisconsin–Madison",
        "University of Wisconsin–Madison", "1978", "Career Faculty Members, Richard Hartshorne entry", B)
    src("hartshorne", "https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1467-8306.1979.tb01231.x",
        "Notes Toward a Bibliobibliography of The Nature of Geography", "Richard Hartshorne",
        "Annals of the Association of American Geographers", "1979",
        "Note 72: the author's recollection of accepting the Wisconsin appointment alongside dated 1940 correspondence", C)
    src("mn", "https://conservancy.umn.edu/bitstreams/221031ad-2da2-4a86-9ec9-3ea75653cd05/download",
        "History of the Department and Brown Day", "University of Minnesota, Department of Geography",
        "University of Minnesota Digital Conservancy", None, "Opening department history; the 1924 appointment", B)
    src("barnes", "https://blogs.ubc.ca/trevorbarnes/files/2015/09/proofs.pdf",
        "Mapping Intelligence: American Geographers and the Office of Strategic Services and GHQ/SCAP (Tokyo)",
        "Trevor Barnes and Jeremy W. Crampton", "Ashgate; author proof hosted by the University of British Columbia",
        "2011", "Printed pp. 228–233, COI appointment and November 1942 OSS committee minutes", C,
        archival_identifier="OSS Projects Committee Minutes, November 18, 1942, NARA RG 226, Entry 59, Box 1 (cited in note 8)")
    src("guide", "https://www.archives.gov/research/guide-fed-records/groups/226.html",
        "Records of the Office of Strategic Services (OSS), Record Group 226", "National Archives and Records Administration",
        "National Archives and Records Administration", None, "Sections 226.1 and 226.2; COI and June 13, 1942 redesignation", A)
    src("bradsher", "https://text-message.blogs.archives.gov/2014/07/15/ardelia-hall-part-i/",
        "Before She Became The Ardelia Hall of the Department of State, Part I", "Greg Bradsher",
        "National Archives and Records Administration", "2014-07-15", "OSS Research and Analysis Branch staff list", B)
    src("mcmaster", "https://geography.wisc.edu/geods/wp-content/uploads/sites/15/2017/04/13mcmaster.pdf",
        "A History of Twentieth-Century American Academic Cartography", "Robert McMaster and Susanna McMaster",
        "Cartography and Geographic Information Science", "2002", "Printed p. 311, alternative account of university leave and appointment", C)
    src("nps", "https://www.nps.gov/articles/instructing-for-dangerous-missions.htm",
        "Instructing for Dangerous Missions", "John Whiteclay Chambers II", "National Park Service", None,
        "Note 117, exact name in the OSS branch history, winter 1943–44", B,
        archival_identifier="NARA RG 226, Entry 136, Box 158, Folder 1723 (cited in note 117)")
    src("record", "https://digicoll.lib.berkeley.edu/record/182058/files/cubanc_35_2_01242038ta.pdf",
        "Native Japanese Woman Teaches Language to Pendle Hill Students", None, "Philadelphia Record; Bancroft Library digital collections",
        "1944-03-05", "Philadelphia clipping, F.C. 37, p. 1; school roles and account of earlier work", C)
    src("sentinel", "https://downloads.densho.org/ddr-densho-97/ddr-densho-97-178-mezzanine-0a2e94efed.pdf",
        "Heart Mountain Sentinel, April 22, 1944", None, "Heart Mountain Sentinel; Densho Digital Repository",
        "1944-04-22", "Printed p. 8, Tsuru Hasegawa teaching at Pendle Hill", C,
        archival_identifier="Densho item ddr-densho-97-178")
    src("army-staff", "https://www.archives.gov/research/guide-fed-records/groups/319.html",
        "Records of the Army Staff, Record Group 319", "National Archives and Records Administration",
        "National Archives and Records Administration", None, "Section 319.5; Civil Affairs Division and Haskell's appointment", A,
        archival_identifier="War Department memorandum AG 014.1 (2-27-43), OB-S-E, March 1, 1943")
    src("governors", "https://webdoc.sub.gwdg.de/ebook/p/2005/CMH_2/www.army.mil/cmh-pg/books/wwii/civaff/ch03.htm",
        "Civil Affairs: Soldiers Become Governors", "Harry L. Coles and Albert K. Weinberg",
        "U.S. Army Center of Military History; historical transcription hosted by the University of Göttingen", "1964",
        "Chapter III, printed pp. 67–68, the March 1 order to Haskell and March 5 record naming him Acting Director", A,
        archival_identifier="CAD files, 321 (1-1-43) (1), sec. 1")
    src("harriman", "https://history.state.gov/historicaldocuments/frus1944v01/d340",
        "The Ambassador in the Soviet Union (Harriman) to the Secretary of State", "W. Averell Harriman",
        "U.S. Department of State, Office of the Historian", "1944-01-06",
        "Foreign Relations of the United States, 1944, General, Vol. I, doc. 340, printed p. 580; selection of Colonel John Haskell", A,
        archival_identifier="Telegram 43; 740.0011 European War 1939/32572")
    src("donovan", "https://www.cia.gov/resources/csi/static/Memoranda-OSS-NVKD-Liaison.pdf",
        "Memoranda for the President: OSS–NKVD Liaison", "William J. Donovan and others",
        "Central Intelligence Agency, Center for the Study of Intelligence", None,
        "Discussion of the proposed OSS representative and editorial note 6 identifying Col. John H. F. Haskell", A)

    organizations = [
        dict(key="university-of-wisconsin-madison", organization_id="4a1a13c4-1aee-5ab1-ac44-16b7a037b7d4",
             canonical_name="University of Wisconsin-Madison", historical_name="University of Wisconsin",
             aliases=["University of Wisconsin", "UW-Madison"], organization_type="university", sector="academia_and_research",
             city="Madison", state_or_region="Wisconsin", country="United States",
             normalization_notes="The historical employer wording is preserved separately from the modern canonical name."),
        dict(key=P + "coi", organization_id="7717ee63-f94b-59b6-a06e-5b0f44350338", canonical_name="Coordinator of Information",
             historical_name="Office of the Coordinator of Information", organization_type="federal intelligence organization",
             sector="federal_government", city="Washington", state_or_region="District of Columbia", country="United States"),
        dict(key=P + "mn", organization_id="a7d41a87-9f88-51a4-9eb3-fb8de0ce10a1", canonical_name="University of Minnesota",
             historical_name="University of Minnesota", organization_type="public university", sector="academia_and_research",
             city="Minneapolis and Saint Paul", state_or_region="Minnesota", country="United States",
             normalization_notes="Existing canonical organization reused. Employment and student status remain distinct."),
        dict(key=P + "cad", canonical_name="United States War Department, Civil Affairs Division",
             historical_name="Civil Affairs Division of the War Department", organization_type="military staff division",
             sector="military", city="Washington", state_or_region="District of Columbia", country="United States",
             normalization_notes="Separate staff division of the wartime U.S. War Department, established March 1, 1943."),
    ]
    affiliations, claims, people, attempts = [], [], [], []

    def ref(k, support="supports", locator=None):
        return dict(source_key=P + k, support_type=support, locator_override=locator)

    def idx(row, box):
        return ref("index", "context_only", f"Printed p. 197/{row}, Box {box}")

    def attempt(row, pid, number, status, ident, note, query, task, refs, quality, rejected=0):
        people.append(dict(person_id=pid, identity_status=status, identity_evidence=ident, research_status=(
            "verified_employer_found" if pid == RICHARD else "requires_archival_review" if pid == GORDON
            else "needs_identity_review"), manual_review_required=True, archival_review_priority="high", next_action=task))
        attempts.append(dict(key=P + f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=query, query_variant_type="page197_opening_identity_and_chronology", attempt_number=number,
                             started_at=DATE + "T16:20:00-05:00", completed_at=DATE + "T16:25:00-05:00",
                             outcome="source_reviewed", sources_reviewed=len(refs), candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None, research_notes=note, next_action=task,
                             research_agent_version=VERSION))
        if pid != RICHARD:
            claims.append(dict(key=P + f"identity-{row}", person_id=pid, claim_type="identity",
                               claim_text=ident, evidence_paraphrase=ident if pid == GORDON else note,
                               identity_match_assessment=ident, match_notes=ident,
                               temporal_assessment="The sources do not establish a pre-OSS work sequence for this filing.",
                               source_quality=quality, claim_confidence="high" if pid == GORDON else "low",
                               publication_status="published" if pid == GORDON else "withheld_low_confidence", sources=refs))

    ident = ("The exact indexed name matches the geographer named in the National Archives' OSS staff history, the Wisconsin "
             "department history, and records cited by Barnes and Crampton.")
    wisconsin_timing = ("Wisconsin's faculty history dates his appointment to 1940, consistent with Hartshorne's own account. "
                        "A 2002 study instead puts him on leave from Minnesota in 1941 and places the Wisconsin appointment in "
                        "1945. Wisconsin is the better-supported last known faculty appointment before COI; formal leave, payroll, "
                        "and end dates remain unverified.")
    coi_timing = ("Hartshorne joined COI's Geography Division as chief in September 1941. NARA dates the redesignation of "
                  "COI's Research and Analysis Branch to June 13, 1942, and the OSS records document his later work in the "
                  "same branch. The month bounds the agency transition, not a separately verified personal transfer date.")
    mn_timing = ("The Minnesota department history dates the appointment to 1924. Wisconsin's faculty history gives "
                 "1924–1940 for teaching there. A later account of Minnesota leave in 1941 does not establish teaching past 1940.")
    common = dict(person_id=RICHARD, identity_confidence="high_confidence", claim_confidence="high",
                  source_quality=B, publication_status="published", occupation="Geographer")
    wi_refs = [idx(3, 317), ref("wi"), ref("hartshorne"), ref("mcmaster", "contradicts"), ref("barnes", "context_only")]
    coi_refs = [idx(3, 317), ref("barnes"), ref("guide"), ref("bradsher")]
    mn_refs = [idx(3, 317), ref("wi"), ref("mn"), ref("mcmaster", "context_only")]
    for key, claim_key, typ, message, timing, refs, fields in (
        (WISCONSIN, "immediate-richard-hartshorne-wisconsin", "last_civilian_pre_service",
         "The University of Wisconsin geography faculty was Hartshorne's last documented civilian appointment before COI.",
         wisconsin_timing, wi_refs,
         dict(organization_key="university-of-wisconsin-madison", organization_name_as_found="University of Wisconsin",
              role_title="Geography faculty", relationship_type="employment", employer_name_status="named",
              start_date="1940", date_precision="Appointment year; wartime interruption began in 1941; leave or end date unverified",
              city="Madison", state_or_region="Wisconsin", country="United States",
              last_civilian_pre_service=True, pre_oss_temporal_basis="strongly_date_bounded")),
        (P + "coi-affiliation", P + "coi-claim", "immediate_pre_oss_affiliation",
         "Immediately before the OSS reorganization, Hartshorne served at the Office of the Coordinator of Information.",
         coi_timing, coi_refs,
         dict(organization_key=P + "coi", organization_name_as_found="Office of the Coordinator of Information",
              role_title="Chief of the Geography Division", relationship_type="government_assignment",
              start_date="1941-09", end_date="1942-06", date_precision="Appointment month and agency redesignation month",
              city="Washington", state_or_region="District of Columbia", country="United States",
              immediate_pre_oss=True, pre_oss_temporal_basis="strongly_date_bounded")),
        (P + "mn-affiliation", P + "mn-claim", "other_pre_oss_affiliation",
         "Richard Hartshorne taught geography at the University of Minnesota from 1924 to 1940.",
         mn_timing, mn_refs,
         dict(organization_key=P + "mn", organization_name_as_found="University of Minnesota",
              role_title="Geography faculty", relationship_type="employment", employer_name_status="named",
              start_date="1924", end_date="1940", date_precision="Teaching years; formal separation date unverified",
              state_or_region="Minnesota", country="United States", pre_oss_temporal_basis="documented_prewar")),
    ):
        affiliations.append(dict(key=key, research_notes=timing, **common, **fields))
        claims.append(dict(key=claim_key, person_id=RICHARD, affiliation_key=key, claim_type=typ, claim_text=message,
                           evidence_paraphrase=timing, identity_match_assessment=ident, match_notes=ident,
                           temporal_assessment=timing, source_quality=B, claim_confidence="high",
                           publication_status="published", sources=refs))

    attempt(3, RICHARD, 15, "high_confidence", ident, wisconsin_timing + " " + coi_timing,
            "\"Richard Hartshorne\" with Wisconsin, Minnesota, and Coordinator of Information; author's account, faculty histories, "
            "NARA guide and OSS staff list, historical scholarship and a competing academic chronology.",
            "Compare Box 317 and the university personnel or correspondence files for formal leave dates and the individual OSS appointment.",
            [idx(3, 317), *[ref(k) for k in ("wi", "mn", "hartshorne", "barnes", "guide", "bradsher", "mcmaster")]], B)
    gident = ("A National Park Service history cites the original OSS branch history under the exact name Gordon B. Hartzfeld. "
              "It calls him a lieutenant in 1943–44; the index files him as a captain. The promotion date and earlier role are not established.")
    attempt(10, GORDON, 1, "high_confidence", gident,
            "The OSS role postdates the agency's founding and is not stated to precede his appointment. An older military-list "
            "search hit did not provide matching identifiers for the earlier Army service hypothesis.",
            '"Gordon B. Hartzfeld", "Gordon Hartzfeld", captain and lieutenant variants; OSS branch history, period military and occupation discovery.',
            "Compare Box 318 with the Entry 136 personnel listing for branch, preceding orders, and recruitment date.",
            [idx(10, 318), ref("nps")], B)
    for row, pid, name, note in (
        (21, KAMEO, "Kameo Hasegawa",
         "The March 1944 newspaper describes his appointment as superintendent of buildings and grounds at Pendle Hill and "
         "reports earlier railroad work and a California garden-maintenance occupation. It does not tie any role to an OSS appointment."),
        (22, TSURU, "Tsuru Hasegawa",
         "The 1944 newspaper coverage documents Japanese-language instruction at Pendle Hill and describes earlier direction of "
         "a school in California. It does not tie those positions to an OSS appointment. The Sentinel is a newspaper recap, "
         "not an independently verified second source for the recruitment chronology."),
    ):
        attempt(row, pid, 1, "probable",
                "Contemporary employment records provide a distinctive name lead, but do not explain the indexed OSS filing or establish its dates.",
                note, f'"{name}", surname-first and OSS/Office of Strategic Services variants; Pendle Hill, vocational, period newspaper, and archival searches.',
                "Compare the separate Box 318 filing with original Pendle Hill staff records to establish why the OSS file exists and its relevant dates.",
                [idx(row, 318), ref("record"), ref("sentinel", "context_only")], C)

    h_ident = ("The War Department appointment and the OSS memorandum name the same distinctive initials and colonel's grade "
               "as the index. Harriman's contemporary telegram independently names Colonel John Haskell for an OSS assignment.")
    h_when = ("The March 1, 1943 order makes Haskell Acting Director. The January 6, 1944 telegram describes his selection "
              "for an OSS assignment. No reviewed record dates his first OSS appointment or proves a direct transfer from Civil Affairs.")
    h_task = ("Request Box 318 and compare the March 1943 appointment, subsequent Army orders, and late-1943 OSS records "
              "for the first date of OSS service and any intervening unit.")
    h_refs = [idx(30, 318), ref("army-staff"), ref("governors"), ref("harriman", "context_only"), ref("donovan", "context_only")]
    people.append(dict(person_id=HASKELL, identity_status="confirmed", identity_evidence=h_ident,
                       personnel_category="commissioned_army_officer", commissioned_officer=True,
                       research_status="needs_temporal_review", manual_review_required=True, archival_review_priority="high",
                       next_action=h_task))
    attempts.append(dict(key=P + "attempt-30", person_id=HASKELL, source_adapter="manual_primary_source_review",
                         query_text='"John H. F. Haskell", "J.H.F. Haskell", and "Col. John Haskell"; Army Staff, March 1943 War '
                         "Department orders, OSS liaison records, early occupation and National City Company business-directory leads.",
                         query_variant_type="page197_opening_identity_and_chronology", attempt_number=1,
                         started_at=DATE + "T16:26:00-05:00", completed_at=DATE + "T16:29:00-05:00",
                         outcome="source_reviewed", sources_reviewed=len(h_refs), candidate_sources_rejected=1,
                         rejection_reasons="The attributed National City Company work is not supported by a period document naming him.",
                         research_notes=h_when, next_action=h_task, research_agent_version=VERSION))
    affiliations.append(dict(key=P + "cad-affiliation", person_id=HASKELL, organization_key=P + "cad",
                             organization_name_as_found="Civil Affairs Division of the War Department",
                             role_title="Acting Director", relationship_type="military_assignment", occupation="Army officer",
                             start_date="1943-03-01", date_precision="Day of appointment; OSS entry and succession not established",
                             city="Washington", state_or_region="District of Columbia", country="United States",
                             pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence="confirmed",
                             source_quality=A, claim_confidence="medium", publication_status="publish_qualified",
                             research_notes=h_when))
    claims.append(dict(key=P + "cad-claim", person_id=HASKELL, affiliation_key=P + "cad-affiliation",
                       claim_type="other_pre_oss_affiliation",
                       claim_text="Haskell was appointed acting director of War Department Civil Affairs in March 1943, before "
                       "the earliest OSS assignment found so far. The beginning of his OSS service is not verified.",
                       evidence_paraphrase=h_when, identity_match_assessment=h_ident, temporal_assessment=h_when,
                       source_quality=A, claim_confidence="medium", publication_status="publish_qualified",
                       match_notes=h_ident, sources=h_refs))

    return dict(bundle_version=VERSION, reviewer="Before OSS page 197 opening archival reviewer", sources=sources,
                organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
