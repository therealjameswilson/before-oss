"""Save the remaining page 202 decisions, including evidence that does not establish employment."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1112_page202_opening import B, C, DATE, INDEX, NARA

P = "b1112-p202-closing-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page202-closing_batch-1112_2026-11-29.json"
D = "D_correlative_or_secondary"
HEKKING = "256c15a9-670b-51fa-942c-c250ef4fa952"
HELDE = "bac0e9f1-8ba6-55a9-862e-9b18f983f05b"
HELLER = "8c3fb389-69d9-548d-9afe-3657d2a73a1a"
HEKKING_ID = ("The two period publications name Francis Hekking and agree on the distinctive state-manufactures "
              "engineering grade. The French national archives identify the French engineer as having been recruited "
              "by OSS, independently linking him to the distinctive indexed name. Henri Hekking, the Dutch physician, is a different person.")
HELDE_ID = ("The obituary uses the exact name Thomas T. Helde and specifically describes his wartime OSS work. "
            "The Army bulk name sweep yielded one exact match dated February 1946, which does not establish service before OSS.")
HELLER_ID = ("The complete name Charles Sylvester Heller, enlisted naval rating, reserve component and Chicago context "
             "agree across the Navy roster transcription and the scholarly account of the OSS member. The indexed "
             "Specialist Second Class and USNR match the naval roster. A different same-initial Army private is not assigned.")

# Printed row | entity ID | display name | identity | reviewed query focus | evidence disposition | citation keys
REVIEWS = """3|e53d2065-d802-58e2-ab0b-068fc98acfa7|Walter Hejna|probable|Walter or Walter G. Hejna, Sgt., wartime career and Army comparison|The only Army name lead is Walter G., a private in September 1942, with a different protected field. Czech airman Jan Hejna and the separately documented John Joseph Hejna do not establish the indexed identity or an occupation.|army
4|8d33db4e-9fa9-5129-a0d0-b47a005b2b1f|Nejid Hekimian|unresolved|Nejid, Nedjid and Nejib Hekimian; Armenian and French archive, wartime career variants|No corroborating individual result in the checked variants or the Army comparison. A younger American engineer with different given names is not a match; no transliteration or nationality is assigned.|army
5|256c15a9-670b-51fa-942c-c250ef4fa952|Francis Hekking|high_confidence|Francis or François Hekking; French fonds, period professional records and ministry chronology|The 1935 society record identifies a named French public-service employer; the 1944 review adds his ministry as a separate role. The exact recruitment date and last civilian role are still open.|fr-fonds fr-stat cairo
7|f513da4a-1074-5c7b-b5a8-5a1487a32e6a|John C. Helbling|unresolved|John C. Helbling and surname first; wartime registers and period directories|Four Army John Helbling candidates have other initials. No proof connects the shorter indexed field to any one military or civilian namesake. No field padding or branch inference.|army
8|b9a3be31-a10e-55b4-ae6a-2dd32bd0642a|Pete F. Held|unresolved|Pete and Peter F. Held; exact-name wartime and employment sources|The Army comparison found a Peter T. Held Jr., not the printed F. initial. The sparse original file does not support an employer or an expanded first name.|army
9|bac0e9f1-8ba6-55a9-862e-9b18f983f05b|Thomas T. Helde|high_confidence|Thomas T. Helde; OSS, Yale education, Army dates and teaching history|The obituary places his Yale degree in 1941 and identifies the OSS analyst. The dated 1946 Army lead, plus undated military service in the obituary, do not make an Army post immediate. Carnegie, Cornell and Georgetown teaching are later.|helde army
10|64bb916f-3e89-5364-ba9f-ca0e7134f06b|Ernest C. Helf|ambiguous|Ernest C. Helf, Helf Ernest and wartime resistance and job variants|A French military accession index records an Ernest Helf without a middle initial. It cannot distinguish this filing from the adjacent Ernest E. index record. No job or military affiliation is copied.|army shd
11|d1d744ec-6097-57ae-8928-214deac2e11a|Ernest E. Helf|ambiguous|Ernest E. Helf, Helf Ernest and wartime resistance and job variants|The same French record lacks the distinguishing initial. Neither the Army name sweep nor the source context establishes which filing, if either, belongs to that individual.|army shd
14|612b4a15-8494-5175-a9ca-f486ee6e4e4e|Edith M. Helgeson|unresolved|Edith M. Helgeson or Helgesen; civilian and service directories|Several regional search results concern Ediths or Helgesons with other given names and initials. No checked record connects a wartime identifier or dated job to this filing.|army
16|8eb09da9-e2c3-5f40-889a-dec9bdefa9aa|Caroline Heller|ambiguous|Caroline and Carolyn Heller; OSS document and WAC candidate comparison|The NARA document identifies a corporal, consistent with the separately ranked filing. Its occupation evidence is not transferable to this unranked filing. A modern author of the same name is not evidence about either wartime identity.|army oss-caroline
17|8c3fb389-69d9-548d-9afe-3657d2a73a1a|Charles S. Heller|high_confidence|Charles Sylvester Heller; naval reserve, OSS and radio-school chronology|The Navy rating and Chicago context distinguish him from a same-initial Army entry. The scholarly source discusses a school while he was already with OSS. It does not locate an earlier training station or civilian job.|navy-roster naval-item slovak nps-so army
18|4209021c-4ed0-5562-ac1a-9c9505b4a8ea|Francis J. Heller|ambiguous|Francis J. Heller; Army candidates, Wisconsin military biography and wartime work|The Army surname/given-name comparison gives other initials, including Francis G., not the indexed J. or protected field. A family military-record Francis has no verified identity bridge; no trade from the G. filing is carried over.|army wisconsin
21|969822ea-26cb-5a29-b8a8-0f3215b51c61|Jeanette Sylvi Heller|unresolved|Jeanette or Jeannette, Sylvi or Sylvie Heller; institutional and official record discovery|Distinctive full-name and variant searches did not yield an individual primary source with a wartime or employer bridge. The printed form is retained exactly; no alternative spelling is assumed.|army
23|e5e5c22f-8632-5099-9b5b-dbd47515aec3|Richard Heller|ambiguous|Richard Heller, OSS-specific searches and Army name comparison|The Army file has several distinct uninitialed Richard Heller entries as well as initialized ones. The indexed filing has no additional discriminator. Neither a military namesake nor a dated job is accepted.|army
24|2aae12e6-1e0a-5227-898e-3608dd130dda|Rudolph R. Heller|probable|Rudolph or Rudolf R. Heller; protected field and wartime source comparison|The only bounded Army name lead uses Jr. and lacks the indexed R. and protected-field agreement. Do not infer that the suffix replaces the initial or attach its civilian data.|army
25|be66846b-bbec-53db-9bf5-4029c6902d6c|Victor Karl Heller|probable|Victor or Viktor Karl Heller, Vienna directories and wartime archival candidates|A historical thesis cites the 1925 Vienna address directory for an exact-name ministry editor. No independent source links that Vienna individual to Box 326. The Army Victor L. is not the same printed name. The Vienna occupation is held.|army vienna
26|d5c4135f-0489-558c-8be0-2b69b095d192|Charles F. Hellgren|ambiguous|Charles or Carl F. Hellgren; Chicago directories, arts records and 1939 litigation|A 1907 directory names a Charles F. Hellgren as a painter; the 1939 case names a same-name party without an occupation. Neither bridges the index filing to that career. No painters’ shop or institutional job is attached.|army art directory court
30|9fe559e9-0d37-578d-8064-d63b784f8d76|Robert H. Helm|unresolved|Robert H. or R. H. Helm, major; officer and career searches|The Army candidates have other initials. More recent notices cannot establish the wartime officer's identity. No direct rank, appointment or short-field bridge was found.|army
31|fb0f428c-abdf-5d99-a9b3-38993a4e5cce|Arthur P. Helms|probable|Arthur P. Helms; exact name, wartime Army and civilian occupation variants|One exact initialized Army entry in June 1942 has no protected index field or independent service bridge. Other initials and Richard Helms' independently documented career are not attributable.|army
38|f8b5efc4-571a-5cd9-94e8-d19c0cb0023c|Bjorn Hemberg|probable|Bjorn or Björn Hemberg and Björn Olof; Swedish archival, civilian and OSS chronology|A scholarly review reports that Björn Hemberg of C-byrån appears in declassified personnel material. It does not date his individual appointment or prove an OSS payroll relationship. A 1936 student lead under a longer name is not attached.|army sweden
40|5e180b18-2ea2-59ab-a242-01249f5473e5|Frank Sweet Hemingway|ambiguous|Frank Sweet or Frank S. Hemingway; church records, Army comparison and wartime search|The period church archive places a Frank S. Hemingway in Michigan ministries and radio. The Army candidate bears only Frank S. and the OSS file has no other identifier. The church and Army leads are not combined or published as his career.|army church"""


def build():
    specs = (
        ("index", INDEX, "OSS Personnel Files from Excel", NARA, NARA, "2010-12-23", "Printed p. 202, Boxes 325–326", A),
        ("army", "https://catalog.archives.gov/id/1263923", "Electronic Army Serial Number Merged File, ca. 1938–1946",
         "Adjutant General's Office", NARA, None, "Official ASNEF.FIN.DAT; reviewed name sweep and separate private field checks", A),
        ("fr-fonds", "https://s3.fr-par.scw.cloud/an-p0-bucket/an-public/files/Footer/Mission%20et%20organisation/DOC/Registre_2024.pdf?VersionId=1762943726640449",
         "Registre des entrées, 2024", "Archives nationales", "Archives nationales de France", "2024-06-20",
         "FRAN_AN_20240456 / 72AJ/3730–72AJ/3733, accession line; not a digital copy of the personnel papers", A),
        ("fr-stat", "https://www.numdam.org/item/JSFS_1935__76__29_0.pdf#page=6", "Vie de la Société",
         "Société de statistique de Paris", "Journal de la Société de statistique de Paris / Numdam", "1935",
         "Volume 76, printed p. 33, original admission requests; physical p. 6", C),
        ("cairo", "https://pfe.cealex.org/diffusion/PFEWeb/pfe_002/PFE_002_038_w.pdf",
         "Chronique des livres: Réflexions sur la mécanique administrative, par Francis Hekking", None,
         "La Revue du Caire / Centre d’Études Alexandrines", "1944-07",
         "No. 68, printed pp. 315–316; notes authorship, education and French administrative roles", C),
        ("helde", "https://www.washingtonpost.com/archive/local/2003/12/12/gu-history-professor-thomas-helde-dies-at-83/b3cc7f83-4ef9-44ac-b126-4e3cc68c2245/",
         "GU History Professor Thomas Helde Dies at 83", None, "The Washington Post", "2003-12-12",
         "Education and wartime work paragraphs; Camp A. P. Hill assignment not individually dated", C),
        ("shd", "https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_H.pdf",
         "Dossiers individuels de Résistants, H", "Service historique de la Défense", "Musée de la Résistance en ligne",
         None, "GR 16 P 288710; Ernest Helf; no middle initial", A),
        ("oss-caroline", "https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf",
         "OSS personnel recommendations, SI Branch", None, "National Archives, JFK Assassination Records Collection",
         None, "104-10165-10120, continuation of SI Branch table, Cpl Caroline Heller", A),
        ("navy-roster", "https://www.naval-history.net/WW2UScasStateIllinois.htm",
         "United States Navy wartime casualty roll: Illinois (transcription)", "Bureau of Naval Personnel",
         "Naval-History.net (transcription of Navy state roll)", "1946",
         "Alphabetical entry: Charles Sylvester Heller, Specialist 2c, USNR; personal details not reproduced", C),
        ("naval-item", "https://www.archives.gov/research/military/ww2/navy-casualties/illinois.html",
         "State Summary of War Casualties from World War II: Illinois", "Bureau of Naval Personnel", NARA,
         "1946", "NAID 305198, RG 24, primary roster collection pointer", A),
        ("slovak", "https://www.upn.gov.sk/publikacie_web/pamat-naroda/pamat-naroda-01-2024.pdf",
         "Pamäť národa, 1/2024", None, "Ústav pamäti národa (Nation's Memory Institute)", "2024",
         "Footnote 19 and accompanying name/rating caption; Chicago and radio schooling during service", C),
        ("nps-so", "https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm",
         "OSS in Action: The Mediterranean and European Theaters", "John Whiteclay Chambers II",
         "U.S. National Park Service", None, "Historical narrative on the wartime OSS group in which a radio operator Heller is named", B),
        ("wisconsin", "https://worldwartwoveterans.org/wp-content/uploads/2023/12/Weiske-Wisconsin-WM.pdf",
         "Heller family military service records from Wisconsin", None, "World War II Veterans archive",
         None, "Francis Heller entry gives no link to the indexed J. initial", D),
        ("vienna", "https://personal.murrayhall.com/wp-content/uploads/2017/09/Fuchs_Hugo-Heller.pdf",
         "Diplomarbeit on Hugo Heller", "Fuchs", "Thesis mirror hosted by Murray G. Hall",
         None, "Early biographical section citing Lehmann's 1925 Vienna directory for Victor Karl Heller; not an index linkage", C),
        ("art", "https://aic-web-cms-uploads.s3.us-east-2.amazonaws.com/aa94558c-aa50-436b-9035-456e2683b692/N530_.A3_1920.pdf",
         "Forty-Second Annual Report of the Art Institute of Chicago", "Art Institute of Chicago",
         "Art Institute of Chicago Archives", "1920", "Membership list, Hellgren, Charles F.; membership is not employment", B),
        ("directory", "https://libsysdigi.library.illinois.edu/oca/Books2007-10/chicagobluebooko/chicagobluebooko1907chic/chicagobluebooko1907chic.pdf",
         "Chicago Blue Book, 1907", None, "Digitized by the University of Illinois Library", "1907",
         "Advertisers index, Charles F. Hellgren, painter; no wartime link", C),
        ("court", "https://law.justia.com/cases/illinois/supreme-court/1939/371-ill-452.html",
         "Dillenburg v. Hellgren, 371 Ill. 452", "Supreme Court of Illinois", "Illinois Reports, mirrored by Justia",
         "1939", "Same-name party, no occupation or OSS connection", A),
        ("sweden", "https://www.historisktidskrift.se/ht1/fulltext/2013-1/pdf/HT_2013_1_082-121_kortrecensioner.pdf",
         "Review of Tore Pryser, USAs hemmelige agenter", None, "Historisk tidskrift", "2013",
         "Volume 133, no. 1; review beginning on printed p. 111, discussion of C-byrån and released personnel material", C),
        ("church", "https://miumcarchives.org/files/original/be4e7023cc7daffceb06835dab4a3889513285c8.pdf",
         "Official Journal of the Detroit Annual Conference of the Methodist Church, 1942",
         "Detroit Annual Conference", "Michigan United Methodist Conference Archives", "1942",
         "Ministerial record for Frank S. Hemingway; initialed namesake only", B),
    )
    sources = [dict(source(P+k, url, title, creator, publisher, date, loc, q), access_date=DATE)
               for k, url, title, creator, publisher, date, loc, q in specs]
    for src in sources:
        if src["key"] == P+"fr-fonds":
            src["archival_identifier"] = "FRAN_AN_20240456; 72AJ/3730–72AJ/3733"
        if src["key"] == P+"naval-item":
            src["archival_identifier"] = "NAID 305198; Record Group 24"
    return assemble(sources)


def assemble(sources):
    orgs = [
        dict(key=P+"state-factories", canonical_name="Manufactures de l’État", historical_name="Manufactures de l’État",
             aliases=["Manufactures de l’Etat", "French State Manufactures"],
             organization_type="French state manufacturing service", sector="federal_government", country="France",
             normalization_notes="Retains the state service named in the period record; does not substitute a particular factory or the modern successor."),
        dict(key=P+"armement", canonical_name="Ministère de l’Armement", historical_name="Ministère de l’Armement",
             aliases=["Ministère de l'Armement", "French Ministry of Armaments"],
             organization_type="French ministry", sector="federal_government", country="France",
             normalization_notes="Historical French ministry as named in the contemporary review; not the U.S. Office of Production Management or an industrial employer."),
        dict(key=P+"yale", organization_id="373e2a1d-2ff1-53fa-98d9-128886465dd0",
             canonical_name="Yale University", historical_name="Yale College", aliases=["Yale College", "Yale"],
             organization_type="university", sector="academia_and_research", city="New Haven", state_or_region="Connecticut",
             country="United States", normalization_notes="The source names Yale College; the relationship is student status, not employment."),
    ]
    affiliations, attempts, claims, people = [], [], [], []
    stable_refs = {}

    def ref(k, kind="context_only", location=None):
        return dict(source_key=P+k, locator_override=location, support_type=kind)

    for line in REVIEWS.splitlines():
        row, pid, name, identity, search, note, keys = line.split("|")
        row = int(row)
        box = 325 if row <= 17 else 326
        refs = [ref("index", location=f"Printed p. 202/{row}, Box {box}")] + [ref(k) for k in keys.split()]
        stable_refs[row] = refs
        status = "needs_identity_review" if identity in ("probable", "ambiguous") else "requires_archival_review"
        status = {5: "documented_prewar_employer_found", 9: "needs_temporal_review", 17: "requires_archival_review"}.get(row, status)
        action = f"Compare Box {box}, printed p. 202/{row}, with independently dated appointment and career evidence."
        action += {
            5: " Obtain 72AJ/3730–72AJ/3733 and personnel appointments for the specific plant and immediate predecessor.",
            9: " Request Yale graduation and placement records and the earliest OSS or Army appointment.",
            10: " Compare both Ernest Helf jackets against GR 16 P 288710 without merging them.",
            11: " Compare both Ernest Helf jackets against GR 16 P 288710 without merging them.",
            16: " Compare the unranked and corporal personnel jackets without transferring any prior claim.",
            17: " Request the Navy personnel jacket or dated muster entries before OSS detail.",
            38: " Compare the file against the cited Swedish liaison chronology and dated C-byrån personnel records.",
        }.get(row, "")
        identity_note = {5: HEKKING_ID, 9: HELDE_ID, 17: HELLER_ID}.get(row, note)
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=identity_note,
                           research_status=status, next_action=action, manual_review_required=True,
                           archival_review_priority="medium" if identity == "unresolved" or row == 5 else "high"))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 202/{row}: "{name}"; {search}.',
                             query_variant_type="page202_closing_targeted_sources", attempt_number=1,
                             started_at=DATE+"T18:59:00-05:00", completed_at=DATE+"T19:05:00-05:00",
                             outcome="source_reviewed", sources_reviewed=len(refs),
                             candidate_sources_rejected=int(row not in (4, 5, 14, 21, 38)), rejection_reasons=note,
                             research_notes=note, next_action=action, research_agent_version=VERSION))
        if row in (3, 10, 11, 16, 18, 24, 25, 26, 31, 38, 40):
            claims.append(dict(key=P+f"hold-{row}", person_id=pid, claim_type="identity", claim_text="Candidate evidence needs corroboration.",
                               evidence_paraphrase=note, identity_match_assessment=identity_note,
                               temporal_assessment="No earlier affiliation is attributed to a name-only or unbridged candidate.",
                               source_quality=C, claim_confidence="low", publication_status="withheld_low_confidence",
                               match_notes=identity_note, sources=refs))

    def claim(key, row, person, kind, statement, identity, timing, quality, confidence, refs, affiliation=None):
        publication = "published" if confidence == "high" else "publish_qualified"
        if affiliation:
            affiliations.append(dict(key=P+key, person_id=person, identity_confidence="high_confidence",
                                     source_quality=quality, claim_confidence=confidence, publication_status=publication,
                                     research_notes=timing, **affiliation))
        claims.append(dict(key=P+key+"-claim", person_id=person, claim_type=kind,
                           affiliation_key=P+key if affiliation else None, claim_text=statement,
                           evidence_paraphrase=timing, identity_match_assessment=identity, temporal_assessment=timing,
                           source_quality=quality, claim_confidence=confidence, publication_status=publication,
                           match_notes=identity, sources=[stable_refs[row][0], *refs]))

    claim("manufactures", 5, HEKKING, "other_pre_oss_affiliation",
          "Francis Hekking was an engineer in the French state manufactures service in 1935.",
          HEKKING_ID, "The 1935 society minutes list the engineering grade; a 1944 review corroborates the state service. Exact tenure and the plant are not established by these sources.",
          C, "high", [ref("fr-stat", "supports"), ref("cairo", "supports"), ref("fr-fonds")],
          dict(organization_key=P+"state-factories", organization_name_as_found="Manufactures de l’État",
               relationship_type="employment", employer_name_status="named", role_title="State manufactures engineer",
               occupation="Engineer", country="France", date_precision="Listed in 1935; exact tenure unknown",
               pre_oss_temporal_basis="documented_prewar"))
    claim("french-armament", 5, HEKKING, "other_pre_oss_affiliation",
          "A 1944 review reports that Hekking served in the French Ministry of Armaments before leaving France.",
          HEKKING_ID, "The reviewer describes this as his last French administrative role before departure. The source does not establish his exact job title, departure date, or sequence into OSS.",
          C, "medium", [ref("cairo", "supports"), ref("fr-fonds")],
          dict(organization_key=P+"armement", organization_name_as_found="Ministère de l’Armement",
               relationship_type="government_assignment", country="France", date_precision="In service before leaving France, as reported in July 1944; exact dates unknown",
               pre_oss_temporal_basis="temporal_relation_uncertain"))
    claim("yale-studies", 9, HELDE, "other_pre_oss_affiliation",
          "Thomas T. Helde studied history at Yale and graduated in 1941.",
          HELDE_ID, "The obituary dates his undergraduate history degree to 1941, before it describes his OSS work. It gives no pre-OSS employer.",
          C, "high", [ref("helde", "supports"), ref("army")],
          dict(organization_key=P+"yale", organization_name_as_found="Yale University", relationship_type="student",
               role_title="History student", country="United States", city="New Haven", state_or_region="Connecticut",
               date_precision="Bachelor’s degree in 1941; attendance start unstated", pre_oss_temporal_basis="documented_prewar"))
    claim("navy-match", 17, HELLER, "identity",
          "The indexed Charles S. Heller matches the naval reservist Charles Sylvester Heller.",
          HELLER_ID, "The sources confirm the naval reserve connection and wartime OSS identity, not a dated pre-OSS assignment. The radio course mentioned in the scholarly article was during OSS service.",
          C, "high", [ref("navy-roster", "supports"), ref("naval-item"), ref("slovak", "supports"), ref("nps-so")])

    return dict(bundle_version=VERSION, reviewer="Before OSS page 202 closing researcher", sources=sources,
                organizations=orgs, affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
