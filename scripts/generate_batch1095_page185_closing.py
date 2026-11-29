"""Reproduce 38 first research dispositions on printed index page 185."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1091_page181_opening import DATE, MATCH

P = "b1095-p185-close-"
REVIEWER = "Before OSS page 185 closing reviewer"
OUTPUT = ROOT / "research/evidence-page185-guidroz-through-gustavson-closing_batch-1095_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1095_closing.csv"
C = "C_reputable_contemporary_or_scholarly"
D = "D_correlative_or_secondary"
ANDRE = "515720dc-a686-5eaf-b438-46e9879a155e"
ALAIN = "1abc0ce2-0d69-578d-a5ad-bde9eb3a0558"
RENE = "e7b3eeae-ad60-51f7-bc68-4820f36623ae"
RICHARD = "897ef9c5-d57d-5551-916e-f6ce3a042473"
LEEDS = "a68f4026-bdac-5a87-819e-bf98d3ae9c20"
GUMM = "381a4ad6-28b6-50ea-981b-8557de1fa54f"
GUMMERS = "67a1a282-7425-5994-b333-4decf44fbd25"
GUMM_MATCH = ("The Army text for the matching protected field reads John W. Carson, not Robert John Gumm. "
              "The common John component does not support an alias or connect those identities.")
GUMMERS_MATCH = ("The Army text for the matching protected field reads Hans E. Gummersheimer. The index reads Erwin Gummers. "
                 "The spelling resemblance and E initial are not proof of a name change, alternate name, or shared employment history.")

ARMY = (
    (14, "8395064d-4ae7-5841-834e-d3d2da736d74", "John P. Guion", 299, "a81ce18e-7f2e-5389-8317-81bd0ecf9d59", "1945-12-24", "303", None, "needs_temporal_review", MATCH,
     "The December 1945 observation postdates OSS dissolution. It does not establish any earlier farm occupation or employer; initial-free namesakes were not linked."),
    (27, "1f933e2d-35f9-52af-bb4c-fd4ad84e33f9", "John E. Gum", 299, "e79693df-6d1b-5cf9-b18e-bf387caa9f52", "1943-10-29", "594", "construction foreman", "occupation_only_found", MATCH,
     "The historical category names no contractor, construction project, department, or location. Gum and Gumm are not interchangeable."),
    (29, GUMM, "Robert John Gumm", 299, "d1caf4e9-7d58-555b-b4e2-2873514721e6", "1942-09-15", "136", None, "conflicting_sources", GUMM_MATCH,
     "The civilian code is withheld. No reviewed military or employment record links the two names as an alias; same-surname veterans from a different war are not evidence."),
    (30, GUMMERS, "Erwin Gummers", 299, "90d86137-f694-5398-af2e-5fcf0cdea3fd", "1942-09-29", "097", None, "conflicting_sources", GUMMERS_MATCH,
     "The occupational group and any proposed alias remain unassigned pending a named, independent bridge, such as an original service record or period name-change document."),
    (34, "de5121b6-bc01-513a-ab71-377d08657792", "Charles E. Gunn Jr.", 300, "8f635924-746c-5b3c-a10d-50eb402c50c6", "1942-10-02", "597", "foreman in services or amusements", "occupation_only_found", MATCH,
     "The suffix agrees. Other Charles Gunn military entries do not supply an earlier employer. The Army category identifies neither a line of business nor an organization."),
    (43, "a1c3255f-a273-57d4-b9ce-22ef2f6a1435", "Kenneth L. Gushard", 300, "e84d6764-ea07-5596-b9a4-e9f617f1b743", "1946-10-01", "480", None, "needs_temporal_review", MATCH,
     "The October 1946 observation cannot date a pre-OSS job. Different given names and later family notices do not establish this filing's earlier work."),
    (46, "2315d2a8-d661-51f1-8e34-6a101d709491", "Evald C. Gustavson", 300, "a01926b8-41d2-5cda-8c21-5a7ac8996456", "1945-05-16", "017", None, "needs_temporal_review", MATCH,
     "The late wartime Army date cannot place the code before this person's OSS assignment. Later policy and biographical leads do not establish an earlier firm or validate a chronology."),
)

CASES = """2|b9d1bbea-e5c0-5626-a379-192395cefee9|Harris J. Guidroz|298|identity|Harris J. and Harris Guidroz; Louisiana rosters, period directories and wartime work|No independent dated evidence connects the J initial and filing to an earlier job. Other Guidroz military and memorial names do not establish a workplace.
5|0c246032-ad95-5053-b1e8-8269076c3d9d|Jean Guigues|299|identity|Jean Guigues and Giraud-Guigues discovery terms; French officer and resistance inventories, prewar work|The printed captain grade is retained. Neither similar French resistance entries nor historical family names link the exact wartime filing to a dated employer or unit.
7|893a2cd2-fb0f-548f-b838-b0f51dc2c403|Louis J. Guili|299|archive|Louis J. and Louis Guili; alternate Guili/Guilli spellings, service and period work|The unusual spelling is unchanged. No dated corroboration supports a variant surname or names a workplace.
9|8cc592bc-24f7-5d1c-a950-7be16dd3f4a3|William W. Guillebeau Jr.|299|identity|Exact W initial and Jr. plus suffix-free variants, earlier job and military sources|No independently corroborated candidate supplies both the suffix and a date-bounded earlier position. The other Guillebeau and Guillebaud filings remain distinct.
10|0e4d531f-9833-5ea3-bf20-27d779f69f5d|Nelson E. Guillot|299|identity|Nelson E. and Nelson Guillot; armed service, Louisiana directories and prior occupations|Same-surname directory and period military results do not establish the E initial or a linked earlier job. No place or employer is adopted.
13|2cf34a8b-d7b2-5a57-8c7f-1f36005b2154|Bonnie L. Guinee|299|archive|Bonnie L. and Bonnie Guinee, literal name and wartime civilian sources|The more recent Bonnie nickname result uses a different full name. It does not establish an expansion of the printed name or wartime employment.
15|a3f24699-c8a9-5f1f-9f17-a5444017a0b6|Henri Guirand|299|identity|Henri/Henry Guirand and Guirande variants, French archives and prior work|The French resistance index includes near spellings but no concordant Henri with a documented OSS link. Do not borrow an affiliation from Guiraud or Guirande.
18|5c8f14f7-59e3-59f2-93a3-9fbd5221c529|Frank Guitierrez|299|identity|Guitierrez and Gutiérrez variants with Frank, WWII and period work|Do not normalize the original spelling to the common surname before identity is proven. No two corroborating identifiers or earlier employer were found.
19|f85eb4b7-b02f-517f-b67c-84e806ee64d4|Frances A. Gulick|299|identity|Frances A. and Frances Gulick; civilian and earlier institutional work|A prominent earlier wartime Gulick namesake does not give the indexed middle initial and a WWII OSS bridge. No family member's work or same-name affiliation is attached.
21|1e47eb10-c949-5f90-9d13-187d5eb2bb37|Vernon A. Gulick|299|identity|Vernon A. and Vernon Gulick; service, wartime literature and earlier jobs|Neither the A-initial person nor an employment period was independently matched. Other Gulick families do not supply a career history.
22|1884698d-aefb-5d74-9f5b-4dc1ac2c3872|John G. Gulley|299|identity|John G., John Gulley and Gully variants; exact military and jobs|Initial-free or differently initialed namesakes cannot establish this index identity. The accessible candidates do not supply two matching markers or a dated workplace.
23|20142861-23ff-5d07-97fb-9e22ccdd797c|Richard D. Gulliford|299|identity|Richard D. and Richard Gulliford; plant publications, WWII and period directories|The plant-news lead lacks an independently linked D-initial wartime person. No factory job or location is assigned.
24|c369bef3-4881-55db-90ba-89154a9e18a3|Harold R. Gullixson|299|identity|Harold R. and Harold Gullixson; school, military and civilian sources|Regional notices for different Gullixson given names do not bridge this file. No employer, educational institution or grade is inferred.
25|1394701f-121a-5a18-b89b-53a848862952|Margaret C. Gully|299|archive|Margaret C. and Margaret Gully; period work, civilian government and Gully/Gulley variants|No M/C-name combination was independently matched to an earlier workplace. No public position or spelling correction is assigned.
26|9a667f72-efb8-558f-b393-e376176bd3a1|Maria Gulowics|299|archive|Maria Gulowics; Polish-language and Gulowicz spellings, wartime and earlier civilian roles|Transliteration variants are discovery only. Neither citizenship nor an earlier occupation is documented for the indexed spelling.
28|9f73aa8c-36b6-5dde-a7c5-75f90c377693|Charles E. Gumley|299|identity|Charles E. and Charles Gumley, Commonwealth and U.S. records, earlier employment|Commonwealth and other Army results did not corroborate the indexed E initial, an OSS record or earlier work. Retain the bare printed identity.
32|c6ad8605-07f3-5f1c-a168-77f6abbbf140|Dorothy C. Gumpper|299|archive|Dorothy C. Gumpper and surname variants; directories and WWII civilian work|A different-initial Dorothy result does not identify this filing. No dated civilian role or married name is linked.
33|77ff1ea3-fb96-5b8d-ade5-a120244c6451|George Gunderman Jr.|300|identity|George Gunderman Jr. and suffix-free forms; period census discovery, service and previous jobs|The original Jr. is material. The results did not link it to this person's dated wartime service and earlier workplace.
35|2733e9d7-c0a5-5868-a896-388a63d0ba68|William M. Gunn|300|identity|William M. and William Gunn; WWII American and Commonwealth rosters and prior work|Neither branch nor nationality is verified independently. Do not copy careers from common-name candidates or the separate Charles Gunn entry.
36|929c1b72-12e8-538b-814b-788f029cbfe2|John W. Gunter|300|identity|John W. and John Gunter; military, prior employment and period directories|An initial-free infantry listing does not identify the W-initial filing without corroboration. No civilian role or Army unit is assigned.
37|6c156a27-3922-5edb-b97f-e7c1ec45dd03|Julia Guraskovich|300|archive|Julia and surname variants in period civilian work and federal records|The unusual surname occurs elsewhere in the index, but no dated workplace or personal linkage was verified. No relationship to the adjacent filing is assumed.
38|6410fb52-7db5-5398-a1ab-41f12a0679de|Philip Donal Guraskovich|300|archive|Exact clipped Donal, Donald only for discovery, wartime and civilian employment|The literal given-name field is retained. No earlier job or alternate expansion is established, and the two Guraskovich records are not merged.
41|0a5a6d88-2a42-565c-b01c-02ce27db62c0|Avis Medford Gurley|300|archive|Avis Medford, Avis M. and Avis Gurley; military and civilian period employment|Shorter and similarly spelled candidates do not corroborate both printed given-name components or a dated earlier workplace.
42|850261e3-a78f-5b34-be58-c1dfb9804d65|Joseph G. Gurnaby|300|identity|Joseph G. and Joseph Gurnaby; near-surname, wartime and jobs|No exact match links the G initial and unusual surname to an earlier assignment. No normalized replacement surname adopted.
44|544900cf-2398-5d77-a646-4b1d5ee9d155|Rose Anne Guson|300|archive|Rose Anne Guson, Rose Guson and punctuation variants; civilian work and wartime files|No verified candidate with the full given name supplies prior work. A similarly spelled wartime or later name is insufficient.
45|1babea08-133d-5f75-9857-25ddfb9825a0|John J. Gussak|300|identity|John J. and John Gussak, maritime and other WWII sources, earlier civilian work|The seafarers periodical lead was not verified at item level. The name alone does not establish maritime service or an employer."""


def build_bundle():
    sources = [dict(item, key=P + k, access_date=DATE) for item, k in zip(official_sources(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 298–300", locator="Printed PDF p. 185", rights_notes="Printed names, suffixes and group marks checked; protected fields withheld.")
    sources[3].update(locator="Three-digit civilian occupation categories; physical p. 175 (594 and 597)")
    sources.extend(dict(item, access_date=DATE) for item in (
        dict(source(P + "museum", "https://www.musee-armee.fr/collections/documentation-et-bibliotheque/fonds-darchives-privees/seconde-guerre-mondiale.html",
                    "Seconde Guerre mondiale — AP2022.9 Fonds André Guillebaud", "Musée de l'Armée", "Musée de l'Armée, Paris", None,
                    "AP2022.9 finding aid; first paragraph, engineering, signals and BCRA assignments", A), archival_identifier="AP2022.9"),
        source(P + "ordre", "https://www.ordredelaliberation.fr/fr/compagnons/jacques-voyer", "Jacques Voyer", "Ordre de la Libération", "Musée de l'Ordre de la Libération", None,
               "Biographie; 1944 collaboration identifies Guillebaud by exact name and wartime role", B),
        dict(source(P + "bcra", "https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/229.pdf#page=93",
                    "Dossiers des agents du Bureau central de renseignements et d'action", "Service historique de la Défense", "Service historique de la Défense; museum-hosted inventory", None,
                    "Physical p. 93; name and alias concordance for André Guillebaud", A), archival_identifier="GR 28 P 11 / 47, dossier 1005"),
        source(P + "shd-index", "https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_G.pdf",
               "Dossiers administratifs de résistantes et résistants: lettre G", "Service historique de la Défense", "Service historique de la Défense; museum-hosted inventory", None,
               "Physical pp. 824–825, 852 and 871; wartime names, candidate separation and identity context", A),
        dict(source(P + "oss-files-fr", "https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/137b.pdf#page=171",
                    "GR 28 P 4: dossiers des agents des réseaux", "Service historique de la Défense", "Service historique de la Défense; museum-hosted inventory", None,
                    "Physical p. 171; entry 172-105; explicit SHD cross-reference to one person record", A), archival_identifier="GR 28 P 4 172-105; GR 16 P 279666"),
        source(P + "treville", "https://www.cnd-castille.org/wp-content/uploads/2021/10/infiltrations_into_france.pdf",
               "History of WWII Infiltrations into France, rev. 103", "Marcel Treville", "CND-Castille association", "2021-07-31",
               "Physical pp. 129, 139 and 150; names and archival references; used for identity context only", C),
        source(P + "alumni-fr", "https://www.anciens-sfx.fr/xavier_entraide/XE2016.pdf#page=14", "Xavier Entraide: Alain Guillou", "Philippe Billaud and Jean-Louis Châtel",
               "Association des anciens de Saint-François-Xavier", "2016", "Physical p. 14; undated earlier study and employment for a same-name person", C),
        source(P + "guiraud-bio", "https://memoires52.blogspot.com/2025/09/rene-j-guiraud-un-americain-bien.html", "Rene J. Guiraud, un Américain bien Français", None,
               "Pages d'histoire de l'Est", "2025-09", "Early-life paragraphs and cited civil and military records; employment not independently dated", D),
        source(P + "guiraud-res", "https://mvr.asso.fr/le-reseau-andre-glover/", "Le Réseau André-GLOVER", "Mémoire Vive de la Résistance", "Mémoire Vive de la Résistance", None,
               "French Section institutional context only", D),
        source(P + "iron", "https://union.wisc.edu/get-involved/iron-shield-society", "Iron Shield Society", "Wisconsin Union", "University of Wisconsin–Madison", None,
               "Society history and 1940 roster, Richard L. Guiterman", B),
        source(P + "aloha", "https://vermonthistory.org/documents/findaid/sleeper.pdf", "Harriet F. Gulick Sleeper papers: finding aid", None, "Vermont Historical Society", None,
               "Physical pp. 2 and 6; Edward Leeds Gulick and Aloha Camps; not a verified match to the index", B),
        source(P + "dartmouth", "https://archive.dartmouthalumnimagazine.com/article/1944/4/1/deaths", "Deaths", "Dartmouth Alumni Magazine", "Dartmouth College", "1944-04",
               "Gulick family chronology in obituary; Edward Leeds named with Aloha Camps", B),
        source(P + "oss-end", "https://www.archives.gov/research/military/ww2/oss", "Records of the Office of Strategic Services (OSS)", "National Archives and Records Administration",
               "National Archives", None, "Agency history and dissolution date, for late Army comparators", A),
    ))
    organizations = [
        dict(key="french-army", organization_id="71c2f723-69fe-5c79-b66a-35a03577d91d", canonical_name="French Army", historical_name="French Army",
             organization_type="armed service", sector="military", country="France", aliases=["Armée de terre"],
             normalization_notes="NARA explicitly describes Bessony as detached from the French Army to OSS. This is a military assignment, not civilian employment."),
        dict(key=P + "bcra-algiers", canonical_name="BCRA (Algiers)", historical_name="BCRA d'Alger", organization_type="wartime intelligence service",
             sector="federal_government", city="Algiers", country="Algeria", aliases=["BCRA d'Alger"],
             normalization_notes="Algiers assignment named by the Army Museum finding aid; not merged with the later London assignment or with OSS."),
        organization("northwestern", "Northwestern University", "university", organization_id="010d3e98-f501-58c2-a2ad-ba0dc45aaf81", city="Evanston", state_or_region="Illinois",
                     normalization_notes="Existing canonical organization reused."),
        organization("wisconsin", "University of Wisconsin", "university", organization_id="8ee65218-102f-5434-96d1-b015ab60f5b2", city="Madison", state_or_region="Wisconsin",
                     aliases=["UW-Madison"], normalization_notes="The 1943 institutional name is preserved; employment and student status remain distinct."),
    ]
    affiliations, claims, updates, attempts = [], [], [], []

    def ref(slug, locator=None, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def idx(row, box):
        return ref("index", f"Printed PDF p. 185, row {row}, Box {box}", True)

    def record(row, pid, name, box, status, identity, match, query, note, count, *, action=None, rejection=None, **values):
        action = action or f"Compare the original Box {box} file for dates, identities and named earlier work."
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status,
                            archival_review_priority="high", manual_review_required=identity not in {"confirmed", "high_confidence"}, next_action=action, **values))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 185/{row}: "{name}"; {query}.', query_variant_type="institutional_period_archive_earlier_work_review",
                             attempt_number=1, started_at=DATE + "T10:24:00-05:00", completed_at=DATE + "T10:30:00-05:00", outcome="source_reviewed",
                             sources_reviewed=count, candidate_sources_rejected=int(bool(rejection)), rejection_reasons=rejection, research_notes=note,
                             next_action=action, research_agent_version="before-oss-b1095-p185-close-v1"))

    def claim(slug, pid, match, statement, evidence, timing, refs, *, kind="identity", affiliation_key=None, confidence="medium", publication="publish_qualified", quality=A):
        claims.append(dict(key=P + slug, person_id=pid, affiliation_key=affiliation_key, claim_type=kind, claim_text=statement, evidence_paraphrase=evidence,
                           identity_match_assessment=match, match_notes=match, temporal_assessment=timing, sources=refs,
                           claim_confidence=confidence, publication_status=publication, source_quality=quality))

    def aff(slug, pid, identity, match, statement, evidence, timing, refs, *, confidence="medium", quality=A, kind="other_pre_oss_affiliation", **values):
        publication = "published" if confidence in {"confirmed", "high"} else "publish_qualified"
        affiliations.append(dict(key=P + slug, person_id=pid, identity_confidence=identity, source_quality=quality, claim_confidence=confidence,
                                 publication_status=publication, research_notes=timing, **values))
        claim(slug, pid, match, statement, evidence, timing, refs, kind=kind, confidence=confidence, publication=publication, quality=quality, affiliation_key=P + slug)

    for row, pid, name, box, _, date, code, role, status, match, note in ARMY:
        entry = ref("army", f"Army entry {date}; protected field withheld")
        if role:
            aff(f"army-{row}", pid, "high_confidence", match, f"The {date} Army entry records the civilian category: {role}.",
                f"Army group {code}. {note}", "The entry does not date the full civilian work interval or a subsequent OSS transfer.",
                [entry, ref("code", f"Physical PDF p. 175, code {code}"), ref("tech", context=True), idx(row, box)], kind="occupation",
                role_title=role, occupation=role, relationship_type="unknown", start_date=date, end_date=date, date_precision="Army-entry observation only",
                pre_oss_temporal_basis="temporal_relation_uncertain")
        elif status == "conflicting_sources":
            claim(f"army-conflict-{row}", pid, match, "The matched protected Army field has a different recorded name.", match,
                  "The unresolved name difference prevents assigning the Army occupation to this OSS filing.", [entry, idx(row, box)],
                  confidence="conflicting", publication="conflicting")
        record(row, pid, name, box, status, "conflicting" if status == "conflicting_sources" else "high_confidence", match,
               "Exact and variant names, military and earlier civilian work, and private Army-entry comparison", note, 4 if role else 3,
               rejection=note if status == "conflicting_sources" else None)

    for case in CASES.splitlines():
        row, pid, name, box, group, query, note = case.split("|", 6)
        row, box = int(row), int(box)
        record(row, pid, name, box, "requires_archival_review" if group == "archive" else "needs_identity_review", "unresolved",
               "The accessible evidence did not independently connect this indexed person to an earlier role.", query, note, 2 if row in {5, 15} else 1,
               rejection=note if row in {13, 19, 32, 36} else None)

    finish(ref, idx, record, claim, aff)
    return dict(bundle_version="batch-1095-p185-close-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


def finish(ref, idx, record, claim, aff):
    ag = ("The French-marked OSS index and French Army Museum give the exact distinctive name. The BCRA inventory matches the museum's identity, "
          "and the Order of the Liberation and dated Allied roster name the same man in the 1944 collaboration. Distinct French resistance namesakes were checked.")
    ag_refs = [ref("museum"), ref("bcra", context=True), ref("ordre", context=True),
               ref("treville", "Physical p. 129; April 1944 Allied roster", True), idx(8, 299)]
    aff("guillebaud-army", ANDRE, "high_confidence", ag, "André Guillebaud served in French Army engineering and then signals in Algeria before October 1943.",
        "The museum's finding aid sequences both military branches before the October assignment to the BCRA. No precise engineering or signals unit is named.",
        "This military service predates his BCRA posting and documented 1944 Allied collaboration. This does not establish an individual U.S. OSS transfer.",
        ag_refs, confidence="high", organization_key="french-army", organization_name_as_found="génie puis transmissions", role_title="military engineering and signals service",
        relationship_type="military_assignment", country="Algeria", date_precision="Before October 20, 1943; precise duty periods unknown", pre_oss_temporal_basis="documented_prewar")
    aff("guillebaud-algiers", ANDRE, "high_confidence", ag, "The French Army Museum dates André Guillebaud's assignment to the BCRA in Algiers to October 20, 1943.",
        "The finding aid distinguishes the Algiers appointment from a subsequent assignment in London. The cited French BCRA inventory associates the record with the same person.",
        "This dated earlier French assignment is not U.S. employment; the documented collaboration in 1944 does not establish an immediate OSS accession.",
        ag_refs, confidence="high", organization_key=P + "bcra-algiers", organization_name_as_found="BCRA d'Alger", role_title="military assignee",
        relationship_type="military_assignment", city="Algiers", country="Algeria", start_date="1943-10-20", date_precision="Algiers appointment day; exit not given",
        pre_oss_temporal_basis="documented_prewar")
    record(8, ANDRE, "Andre Guillebaud", 299, "needs_temporal_review", "high_confidence", ag,
           "Andre/André Guillebaud and Lebaud discovery; French BCRA and national museum, Allied wartime roster and occupation searches",
           "Earlier French assignments are documented; the particular original unit, civilian work and details of Allied service were not established.", 6,
           action="Compare Box 299, AP2022.9 and the BCRA dossier for specific earlier units, civilian work, and nature and date of the OSS relationship.",
           name_variants=["André Guillebaud"])

    al = ("The French network inventory cross-references the Alain Guillou wartime file to GR 16 P 279666; it does not identify the other Alain Guillou entry. "
          "The Allied roster links the same exact name and French file to a 1944 OSS-related collaboration.")
    claim("guillou-wartime", ALAIN, al, "An Allied wartime roster and French file inventory identify the Alain Guillou filing's wartime counterpart.",
          "The French finding aid explicitly points to one of the two same-name dossiers. The record here does not assign that person a civilian employer or infer U.S. service.",
          "The documents support wartime identity and file linkage only. No date or nature of an earlier assignment or civilian role is established.",
          [ref("oss-files-fr"), ref("shd-index", "Physical p. 852; distinguish GR 16 P 279665 and 279666"),
           ref("treville", "Physical p. 150; Alain Guillou and the corresponding French file", True), idx(11, 299)],
          confidence="high", publication="published")
    record(11, ALAIN, "Alain Guillou", 299, "needs_temporal_review", "high_confidence", al,
           "French officer and OSS-associated roster; SHD cross-reference; exact names and earlier employer and school searches",
           "A posthumous alumni notice names another or possibly the same Alain Guillou but does not date the law study or bank post before the war or supply a firm linkage. Both are withheld.",
           5, rejection="The undated alumni chronology plus name alone does not establish earlier work for this wartime identity.",
           action="Compare Box 299 and French GR 28 P 4 172-105 / GR 16 P 279666 for prior civilian and service chronology.")

    rg = ("The full René Jean André Guiraud form in the historian's account matches the indexed Rene J.A. and surname. "
          "The dated Allied roster corroborates wartime rank context and person, but organization attributions in available accounts are not consistent.")
    refs = [ref("guiraud-bio"), ref("treville", "Physical p. 139; wartime name and military grade", True), ref("guiraud-res", context=True), idx(16, 299)]
    aff("guiraud-student", RENE, "high_confidence", rg, "A historical account reports that René J.A. Guiraud studied at Northwestern University before his wartime service.",
        "A local history with archival references places university study in the early biography. The institutional register and precise dates have not yet been verified.",
        "The account places study before the wartime chronology, but does not establish a degree or an immediate OSS predecessor.", refs, quality=D,
        organization_key="northwestern", organization_name_as_found="Northwestern University", role_title="student", relationship_type="student",
        date_precision="Earlier study reported; calendar dates unverified", pre_oss_temporal_basis="documented_prewar")
    aff("guiraud-army", RENE, "high_confidence", rg, "The same account dates Guiraud's U.S. Army entry to March 1943.",
        "The account gives an Army-entry date and a later commission; the 1944 roster corroborates military context, not his precise previous unit.",
        "Wartime descriptions variously label the later relationship as British SOE or OSS. An Army entry does not by itself settle the date or nature of any transfer.", refs, quality=D,
        organization_name_as_found="armée américaine", role_title="U.S. Army service", relationship_type="military_assignment", start_date="1943-03",
        date_precision="Reported entry month; exact transfer not established", pre_oss_temporal_basis="temporal_relation_uncertain")
    record(16, RENE, "Rene J.A. Guiraud", 299, "needs_temporal_review", "high_confidence", rg,
           "exact initials and expanded French form, Northwestern and earlier work, archival and local histories, wartime chronology",
           "Student and Army observations remain qualified. British SOE and U.S. OSS labels are not silently equated. No civilian employer or transfer dates are verified.",
           4, action="Compare Box 299 with the underlying Allied records and Northwestern's historical registers for the precise sequence and earlier work.",
           name_variants=["René Jean André Guiraud", "René J. A. Guiraud"])

    ri = ("The Wisconsin Union lists the same distinctive Richard L. Guiterman spelling in its 1940 student-leadership society roster. "
          "No independent military or protected-field cross-reference verifies that the roster member and index filing are identical.")
    aff("guiterman-student", RICHARD, "probable", ri, "A likely match for Richard L. Guiterman appears on Wisconsin's 1940 Iron Shield Society roster.",
        "The university unit's history describes a student-leadership society and names a 1940 member. It gives no salary, assigned degree or job.",
        "The 1940 list predates OSS, if the identity is correct. No immediate predecessor or precise study interval is shown.", [ref("iron"), idx(17, 299)], quality=B,
        organization_key="wisconsin", organization_name_as_found="Iron Shield Society, Wisconsin Union", role_title="listed student society member",
        relationship_type="student", date_precision="Roster year only", pre_oss_temporal_basis="documented_prewar")
    record(17, RICHARD, "Richard L. Guiterman", 299, "needs_identity_review", "probable", ri,
           "Richard L. and Richard Guiterman; Wisconsin institutional records, wartime and civilian occupations",
           "The university roster is not evidence of employment or degree. Unrelated Columbia surname entries and a larger alumni publication without item verification were excluded.",
           3, action="Compare Box 299 with the University of Wisconsin's original enrollment record and independent wartime markers.")

    le = ("The Vermont finding aid and Dartmouth publication refer to Edward Leeds Gulick. The index reads only Leeds Gulick; a name-order or family relationship is not a reliable bridge.")
    claim("gulick-lead", LEEDS, le, "Edward Leeds Gulick is a discovery candidate, not a resolved identity.",
          "The institutional sources associate Edward Leeds Gulick with Aloha Camps; they do not link that job to the indexed filing.",
          "Do not borrow a dated earlier affiliation across the two name forms without an original file or independent corroboration.",
          [ref("aloha"), ref("dartmouth"), idx(20, 299)], quality=B, confidence="low", publication="withheld_low_confidence")
    record(20, LEEDS, "Leeds Gulick", 299, "needs_identity_review", "ambiguous", le,
           "Leeds Gulick and Edward Leeds Gulick; institutional archives, WWII OSS and named employment",
           "No employment at Aloha Camps, given-name expansion, or family relationship is assigned to the index entity.", 3,
           rejection="Name alone does not establish the Aloha Camps connection.")


if __name__ == "__main__":
    data = build_bundle()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", candidate, "conflicting" if status == "conflicting_sources" else "accepted", match, REVIEWER, 1)
                         for _, _, _, _, candidate, _, _, _, status, match, _ in ARMY)
