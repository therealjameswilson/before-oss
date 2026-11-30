"""Source-reviewed chronologies that distinguish work, study, and OSS stints."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1148-p238-chronology-"
OUT = ROOT / "research/evidence-page238-chronologies_batch-1148_2026-11-30.json"
JUNCKER = "761a9a43-2e0a-5dcb-8e08-50d140bcff41"
JUNKER = "b2c01c58-475a-59f5-862c-6760b8fdbfa5"
KACHIROUBAS = "940449c0-876b-5a86-b918-c3fa2c7a3e26"
KAHN = "78dd811c-df8a-596f-b91e-e12518aa3ca8"

CASES = {
    JUNCKER: (12, 385, "Gunnar F. Juncker; Gunnar Flemming Juncker; Flemming Juncker; British Army/SOE, forestry, business and farm",
              "The Danish Forestry Society biography gives the full Gunnar Flemming Juncker name and records a British Army captaincy in London, matching both the index grade and British A note. The Aarhus historian independently places him in the Danish SOE staff.",
              "Pull Box 385 for the nature and date of any OSS appointment or Allied liaison and check British service papers; do not infer a bilateral transfer.",
              ("forestry", "company", "estate", "farm", "soe"), "documented_prewar_employer_found", ["Gunnar Flemming Juncker", "Flemming Juncker"]),
    JUNKER: (15, 386, "Buford H. Junker; Buford Helmholz Junker; 1930s studies, fellowships, OSS and Army; project sponsor versus employer",
             "The university archive gives the exact initialized name, expanded middle name and a detailed OSS staff and Army/OSS assignment history. Its inventory locates the person's academic papers and dated prewar project drafts. The printed field is not independently matched.",
             "Pull Box 386 for the 1941–42 transition and exact organization. Check the fellowship letter and project contracts for dates, payroll, and any gap or overlap.",
             ("junker",), "needs_temporal_review", ["Buford Helmholz Junker"]),
    KACHIROUBAS: (31, 387, "John Kachiroubas; John W. Kachiroubas; Kachirubas; Athens OSS personnel, Navy wartime and period employment",
                  "The original OSS Athens List A gives the distinctive exact first and surname plus W. and the rating Sp(x) 3/c. It identifies John with a specific date, assignment and OSS office. The index has no initial, number or grade; the rating is source context, not inferred intake rank.",
                  "Pull Box 387 to verify the full name, the underlying service record, original rating and civilian occupation and to date entry or transfer.",
                  ("athens",), "needs_temporal_review", ["John W. Kachiroubas"]),
    KAHN: (45, 387, "Mark L. Kahn; Mark Leo Kahn; Columbia College; OSS Enemy Objectives Unit, Army and other wartime employer",
           "The National Academy of Arbitrators gives the expanded middle name and OSS London work and later Captain grade, matching the index. His own interview distinguishes both stints. Rodman's 1944 OSS memorandum independently documents the EOU posting at the earlier second-lieutenant grade.",
           "Pull Box 387 for the first OSS appointment and second-entry transfer. No separately named civilian employer before the first appointment is documented in these sources.",
           ("kahn-oral", "kahn-archive", "kahn-naa", "kahn-oss", "kahn-roster"), "needs_temporal_review", ["Mark Leo Kahn"]),
}


def citations():
    return [
        dict(official()[0], key=P+"index", archival_identifier="RG 226, Entry A1-224, Boxes 385–387",
             locator="Printed p. 238; person, grade and Allied notes as printed; protected fields omitted"),
        source(P+"forestry", "https://www.skovbrugsviden.dk/wp-content/uploads/2019/04/DST-3-1994.pdf",
               "Kortfattet biografi: Gunnar Flemming Juncker", None, "Dansk Skovbrugs Tidsskrift", "1994",
               "Printed p. 234, full name, British captaincy, forests, sawmill and estate (PDF image 11)", C),
        source(P+"company", "https://www.junckers.com/about/about-junckers", "The History about Junckers Industrier",
               "Junckers Industrier A/S", "Junckers Industrier A/S", None, "Company history, 1930 Køge sawmill founder and railway-sleeper order", B),
        dict(source(P+"estate", "https://arkiv.dk/vis/2583345", "Overgaard", "Havndal Egnsarkiv",
                    "Havndal Egnsarkiv via arkiv.dk", None, "A15, item 3: 1941 labor agreement naming Flemming Juncker", B),
             archival_identifier="Havndal Egnsarkiv A15, item 3"),
        source(P+"farm", "https://slaegtsbibliotek.dk/2024/904575.pdf", "Overgaards landbrugsmaskineforhold 1938–81",
               "Flemming Juncker", "Bol og By: Landbohistorisk Tidsskrift; digitized by Danskernes Historie Online", "1985",
               "Printed p. 147, first-person account of 1938 takeover and initial cultivation", C),
        source(P+"soe", "https://danmarkshistorien.lex.dk/Flemming_Juncker%2C_1904-2002", "Flemming Juncker, 1904–2002",
               "Niels Wium Olesen, Aarhus University", "Danmarkshistorien / Lex", "2025-11-10",
               "Organisering af våbennedkastninger and Officer i London; Danish SOE staff and May 1944 attachment described", B),
        dict(source(P+"junker", "https://www.lib.uchicago.edu/e/scrc/findingaids/view.php?eadid=ICU.SPCL.JUNKERB",
                    "Guide to the Buford Junker Papers 1930–1975", "Special Collections Research Center",
                    "University of Chicago Library", None, "Biographical Note; Series III, Box 16 folder 4, 1939–40 Hometown drafts", B),
             archival_identifier="ICU.SPCL.JUNKERB"),
        dict(source(P+"athens", "https://www.elia.org.gr/userfiles/pdf_archieve/1945%201-1845%20OSS%20Base%2C%20OSS%20Agents%2C%20%5B7%20pgs%5D%20226-211%20WN22856%20%28Admin%29.pdf#page=3",
                    "Athens personnel list of 1 January 1945", "Office of Strategic Services, SI (Lewis Leary and Gerald F. Else)",
                    "National Archives RG 226, scan hosted by the Hellenic Literary and Historical Archive", "1945-01-18",
                    "Enclosure List A, image 3; effective January 1, Kachiroubas with rating and Greece posting", A),
             archival_identifier="RG 226, Entry 211, WN 22856; OSS GA-005-118"),
        source(P+"kahn-oral", "https://www.naarb.org/interviews/MarkKahn.pdf", "History Committee Interview: Mark Kahn",
               "Mark Kahn, interviewed by Dennis Nolan", "National Academy of Arbitrators", "1989-05-29",
               "Printed pp. 1–3; Columbia, initial OSS work, Army draft and navigation commission, and return to OSS", B),
        dict(source(P+"kahn-archive", "https://archives.wayne.edu/repositories/2/resources/586", "Mark L. Kahn Papers",
                    "Walter P. Reuther Library", "Wayne State University", None, "Biographical note; Columbia B.A. 1942, military service, later Harvard and Wayne", B),
             archival_identifier="LP000605"),
        source(P+"kahn-naa", "https://naarb.org/wp-content/uploads/2021/08/FALL-CHRONICLE-2021-FINAL.pdf",
               "Remembrance of Mark Kahn", "Barry Goldman", "National Academy of Arbitrators", "2021",
               "Mark Leo Kahn, Columbia and Army, wartime OSS London work and ultimate rank; arrival year differs from wartime record", B),
        dict(source(P+"kahn-oss", "https://www.cia.gov/readingroom/docs/CIA-RDP13X00001R000100470001-2.pdf",
                    "Report #3 to Crane Brinton", "Violet Rodman, Office of Strategic Services", "CIA FOIA Electronic Reading Room",
                    "1944-01-29", "I. Transportation: second lieutenant Mark Kahn listed with EOU for movement to the port", A),
             archival_identifier="CIA-RDP13X00001R000100470001-2"),
        source(P+"kahn-roster", "https://znaci.org/00001/294.pdf", "The London Operation: Recollections of an Economist",
               "Walt W. Rostow", "The Secrets War, National Archives conference proceedings (digitized copy)", "1992",
               "Printed p. 59, Appendix B: Enemy Objectives Unit, Air Corps, OSS and February 1944 arrival", C),
    ]


def build():
    docs = citations()
    orgs, aff, claims, people, attempts = [], [], [], [], []

    def org(tag, name, kind, sector, country="United States", **fields):
        orgs.append(dict(key=P+tag, canonical_name=name, historical_name=name, organization_type=kind,
                         sector=sector, country=country, **fields))

    org("sawmill", "A/S Junckers Savværk", "sawmill", "business_and_industry", "Denmark", city="Køge",
        normalization_notes="Use the sawmill's documented historical corporate name, not the present company name; the company's own history identifies the origin in the 1930 sawmill and the railway as a customer.")
    org("overgaard", "Overgård", "agricultural estate", "business_and_industry", "Denmark",
        aliases=["Overgaard"], normalization_notes="Historical estate at Mariager Fjord; Juncker's account documents ownership and operation, not third-party employment.")
    org("forest-district", "Nørlund–Thorstedlund Forest District", "forest district", "business_and_industry", "Denmark",
        normalization_notes="English rendering of the Danish forestry district, not a claim about the ultimate owner or modern successor.")
    org("soe", "Special Operations Executive", "British wartime organization", "military", "United Kingdom",
        organization_id="15cd00a2-f691-5c45-8ae4-b1a9b3cf1a2e")
    org("chicago", "University of Chicago", "university", "academia_and_research",
        organization_id="f2c878b0-ee44-573d-ab30-7e4282bc85e5")
    org("harvard", "Harvard University", "university", "academia_and_research",
        organization_id="45ddf347-21c6-59f5-a8ae-517418adf941")
    org("rockefeller", "Rockefeller Foundation", "foundation", "labor_nonprofit_and_religion",
        organization_id="b2c36be0-194c-5445-8faa-eed79a13e6eb")
    org("berkeley", "University of California, Berkeley", "university", "academia_and_research",
        organization_id="dd5d0a44-0368-5e91-a5d3-074de36840ed")
    org("geb", "General Education Board", "foundation", "labor_nonprofit_and_religion",
        normalization_notes="Fellowship sponsor, distinct here from the host institution and from the Rockefeller Foundation project.")
    org("columbia-college", "Columbia College (Columbia University)", "undergraduate college", "academia_and_research",
        city="New York", state_or_region="New York", normalization_notes="The speaker names Columbia College, Columbia University's undergraduate college; do not use the name for other Columbia Colleges.")

    def add(pid, tag, known_org, wording, relationship, role, start, end, quality, text, timing, supports,
            *, confidence="high", basis="documented_prewar", timing_label="Year only",
            context=(), employer=None):
        key = P+tag
        visibility = "published" if confidence == "high" else "publish_qualified"
        aff.append(dict(key=key, person_id=pid, organization_key=P+known_org if known_org else None,
                        organization_name_as_found=wording, relationship_type=relationship, role_title=role,
                        start_date=start, end_date=end, date_precision=timing_label,
                        pre_oss_temporal_basis=basis, identity_confidence="high_confidence",
                        claim_confidence=confidence, source_quality=quality, publication_status=visibility,
                        research_notes=timing, employer_name_status=employer))
        claims.append(dict(key=key+"-claim", person_id=pid, affiliation_key=key, claim_type="other_pre_oss_affiliation",
                           claim_text=text, evidence_paraphrase=text, temporal_assessment=timing,
                           identity_match_assessment=CASES[pid][3], match_notes=CASES[pid][3],
                           claim_confidence=confidence, source_quality=quality, publication_status=visibility,
                           sources=[dict(source_key=P+s, support_type="supports") for s in supports]
                           + [dict(source_key=P+s, support_type="context_only") for s in ("index", *context)]))

    add(JUNCKER, "forester", "forest-district", "Nørlund-Thorstedlund skovdistrikt", "employment",
        "District forester", "1929", "1930", C,
        "The forestry journal records Juncker as district forester for Nørlund–Thorstedlund in 1929–1930.",
        "The source describes a separate oversight relationship continuing into 1937. No ultimate payroll entity beyond the district nor an immediate OSS transition is established.",
        ("forestry",), context=("company",), employer="named")
    add(JUNCKER, "sawmill-director", "sawmill", "A/S Junckers Savværk i Køge", "employment",
        "Founder and director (directorship 1932–1938)", "1932", "1938", C,
        "Gunnar Flemming Juncker founded the Køge sawmill in 1930 and was director of A/S Junckers Savværk from 1932 to 1938.",
        "The industry biography dates the directorship separately from the 1930 founding. The maker was supplying the railway, not hired by it. Not established as the final civilian job.",
        ("forestry",), context=("company",), employer="named")
    add(JUNCKER, "farm-owner", "overgaard", "Overgaard", "self_employment", "Owner and operator of agricultural estate",
        "1938", None, C, "Juncker acquired and began operating the Overgård estate in 1938.",
        "Juncker gives the date and describes farming at takeover; the local archive lists his 1941 agreement. Ownership continued after the war, so the end of active work before his departure is undated.",
        ("farm", "forestry"), context=("estate",))
    add(JUNCKER, "british-soe", "soe", "SOE", "military_assignment", "Officer, Danish section, London", "1944", None, B,
        "Juncker served on the Danish section staff of the British Special Operations Executive in London in 1944.",
        "The British grade and SOE work are documented. No start date for any distinct OSS role or transfer order was found, so this is not a verified predecessor.",
        ("soe",), context=("forestry",), confidence="medium", basis="temporal_relation_uncertain")
    add(JUNKER, "harvard-study", "harvard", "Harvard College; Harvard", "student", "Anthropology student",
        None, "1934", B, "Junker completed his undergraduate anthropology degree at Harvard College in 1933 and continued graduate research there until 1934.",
        "The finding aid gives a degree year and subsequent study, not a teaching or payroll appointment.",
        ("junker",))
    add(JUNKER, "chicago-study", "chicago", "University of Chicago", "student", "Graduate student in sociology",
        "1937", "1938", B, "Buford H. Junker attended the University of Chicago as a sociology graduate student during quarters in 1937 and 1938.",
        "The finding aid dates particular attendance before wartime staff work; it puts his Chicago instructor appointment after the war.",
        ("junker",))
    add(JUNKER, "youth-study", None, "Negro Youth Study", "professional_affiliation", "Executive director of research staff",
        "1938", "1939", B, "The university archive records Junker as executive director of staff for the Chicago youth study in 1938–1939.",
        "The finding aid identifies the project and his role, not the employing institution or payroll contract. The project's historical name is kept as found.",
        ("junker",))
    add(JUNKER, "hometown-study", "rockefeller", "Rockefeller Foundation", "professional_affiliation", "Researcher on foundation-commissioned project",
        "1939", "1940", B, "Junker researched how opinions formed in a Michigan community on a 1939–1940 project commissioned by the Rockefeller Foundation.",
        "Biographical note and the dated drafts in the same papers fix the project period; the Foundation commissioned the study, but the source does not identify it as the payroll employer.",
        ("junker",))
    add(JUNKER, "berkeley-study", "berkeley", "Institute of Child Welfare, University of California, Berkeley", "student", "Fellowship-supported study",
        "1940", "1941", B, "He studied at the University of California, Berkeley's Institute of Child Welfare as a fellowship recipient in 1940–1941.",
        "The dates are academic years. The finding aid uses OSS for a period beginning in 1941, before its formal creation in June 1942; precise transition and predecessor affiliation need the personnel papers.",
        ("junker",), basis="probable_immediate", timing_label="Academic years; transition unresolved")
    add(JUNKER, "fellowship", "geb", "General Education Board", "professional_affiliation", "Fellowship recipient",
        "1940", "1941", B, "The General Education Board awarded Junker a fellowship for study at Berkeley in 1940–1941.",
        "The award source and institution are distinct. No employer or direct transfer is stated.",
        ("junker",))
    add(KAHN, "columbia", "columbia-college", "Columbia College", "student", "Undergraduate in economics and political science",
        None, "1942", B, "Mark L. Kahn completed his undergraduate degree at Columbia College in 1942, before his first OSS work.",
        "His interview gives the graduation year and then places civilian OSS work in 1942 and early 1943. Neither the exact start date nor any intervening paid work is known.",
        ("kahn-oral", "kahn-archive"), context=("kahn-naa",), basis="probable_immediate")

    def identity_context(pid, tag, text, timing, quality, refs):
        claims.append(dict(key=P+tag, person_id=pid, claim_type="identity",
                           claim_text=text, evidence_paraphrase=text, temporal_assessment=timing,
                           identity_match_assessment=CASES[pid][3], match_notes=CASES[pid][3],
                           claim_confidence="high", publication_status="published", source_quality=quality,
                           sources=[dict(source_key=P+"index", support_type="context_only")]
                           + [dict(source_key=P+r[0], support_type=r[1]) for r in refs]))

    identity_context(KAHN, "army-interlude", "Kahn recalled being drafted after his first OSS stint, qualifying as an aerial navigator, and being brought back to OSS after his commission.",
                     "This is between two OSS stints, not before initial entry. The January 1944 notice and February EOU roster corroborate the return; a later memorial gives 1943 for London and is not used to date arrival.",
                     B, (("kahn-oral","supports"), ("kahn-oss","supports"), ("kahn-roster","supports"), ("kahn-naa","context_only")))
    identity_context(KACHIROUBAS, "athens-roster", "The January 1945 OSS Athens roster records John W. Kachiroubas at the rating Sp(X) 3/c in Greece.",
                     "The list establishes a wartime assignment at the snapshot date, not employment or a military posting before OSS.",
                     A, (("athens","supports"),))

    for pid, (row, box, query, match, action, refs, status, variants) in CASES.items():
        action = f"Review Box {box}. {action}"
        people.append(dict(person_id=pid, identity_status="high_confidence", identity_evidence=match,
                           research_status=status, manual_review_required=True, archival_review_priority="high",
                           next_action=action, name_variants=variants))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             attempt_number=1, started_at=DATE+"T09:40:00-05:00", completed_at=DATE+"T09:46:00-05:00",
                             query_text=f"p. 238/{row}, Box {box}: {query}; NARA index, federal archive discovery, and individual source review.",
                             outcome="source_reviewed", query_variant_type="dated_source_and_chronology",
                             sources_reviewed=1+len(refs), next_action=action, research_agent_version=P+"v1",
                             research_notes=match+" Consulted: "+", ".join(P+s for s in ("index", *refs))+".",
                             rejection_reasons="No unsupported transfer dates or civilian employer were copied from military titles, later appointments, funding relationships, or schooling."))
    return dict(bundle_version=P+"v1", reviewer="Before OSS page 238 institutional and wartime reviewer",
                sources=[dict(s, access_date=DATE) for s in docs], organizations=orgs, affiliations=aff,
                claims=claims, person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
