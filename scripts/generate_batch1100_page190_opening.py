"""Rebuild the two evidence-led initial reviews for printed OSS index page 190."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE
from scripts.generate_batch1097_page187_opening import C

P = "b1100-p190-open-"
VERSION = "before-oss-b1100-p190-open-v1"
REVIEWER = "Before OSS page 190 opening evidence reviewer"
OUTPUT = ROOT / "research/evidence-page190-hamada-hambro-opening_batch-1100_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1100_opening.csv"
HAMADA = "fc52c9d8-3590-5e01-8b01-155285a05513"
HAMBRO = "c0cbb887-2bac-5cf0-8e53-a046f55247da"
HAMADA_ARMY = "5774f4f6-9fa2-5917-98c0-bae58de81dd4"
COHORT = {15: HAMADA, 21: HAMBRO}
HAMADA_MATCH = ("The name and nonshared protected identifier agree with the 24 March 1943 Army entry. The Military Intelligence "
                "Corps and the 442nd biographical project independently connect the same Sgt. Dick S. Hamada to the 442nd and OSS.")
HAMBRO_MATCH = ("The NARA finding aid names Sir Charles Hambro in 1942–43 OSS–SOE liaison with Donovan. The official history "
                "identifies this Sir Charles as the former Coldstream Guards officer and banker who headed SOE, matching the Bank of England "
                "archive’s full-name identity record. The other bankers of similar names are not substituted.")


def build():
    parts = [dict(item, key=P + slug, access_date=DATE)
             for item, slug in zip(official(), ("index", "army", "tech", "code"), strict=True)]
    parts[0].update(archival_identifier="RG 226, Entry A1-224, Box 308", locator="Printed PDF p. 190, rows 15 and 21",
                    rights_notes="Original index spellings preserved. Protected identifiers remain private.")
    parts[3].update(locator="Physical PDF p. 174, printed p. XVII, groups 5 and 7–36")

    def src(key, url, title, creator, holder, date, locator, quality, **attrs):
        return dict(source(P + key, url, title, creator, holder, date, locator, quality), access_date=DATE, **attrs)

    parts.extend((
        src("army-hof", "https://www.ikn.army.mil/apps/MIHOF/biographies/Hamada%2C%20Dick.pdf", "Staff Sergeant Dick S. Hamada",
            "U.S. Army Military Intelligence Corps", "Military Intelligence Hall of Fame", None,
            "Opening biography: volunteering, 442nd training and selection for OSS", A),
        src("hamada-442", "https://442sd.org/learn/soldier/dick-shigemi-hamada/", "Dick Shigemi Hamada",
            "Sons and Daughters of the 442nd Regimental Combat Team", "Sons and Daughters of the 442nd", None,
            "Civilian employment paragraphs, 30 June 1942 registration summary, and 442nd-to-OSS chronology", B),
        src("hamada-java", "https://ufdcimages.uflib.ufl.edu/AA/00/04/07/75/00029/Summer-2013.pdf",
            "Honolulu OSS soldier served in team that rescued Doolittle Raiders", None,
            "Japanese American Veterans Association Advocate, University of Florida digital copy", "2013",
            "Vol. XXI, no. 2; entry on barracks construction by December 1941", C),
        src("navy-bases", "https://www.history.navy.mil/content/history/nhhc/research/library/online-reading-room/title-list-alphabetically/b/building-the-navys-bases/building-the-navys-bases-vol-1.html",
            "Building the Navy’s Bases in World War II, vol. I", "Bureau of Yards and Docks",
            "Naval History and Heritage Command", "1947",
            "Pacific air-base contracts; history and full name of Contractors, Pacific Naval Air Bases", A),
        src("soe-liaison", "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf",
            "Records of the Office of Strategic Services, 1940–1946, chapter 10", "National Archives",
            "National Archives and Records Administration", None,
            "Printed pp. 403–404, Entry 210, SI and SOE liaison, WN#15309; finding aid only", A,
            archival_identifier="RG 226, Entry 210, WN#15309"),
        src("soe-history", "https://www.generalstaff.org/WW2/Hist_UK/SOE-in-France_1940-44.pdf",
            "SOE in France", "M. R. D. Foot", "H.M. Stationery Office official history, public scan", "1966",
            "Printed p. 18, leadership succession and former Coldstream Guards and banking background", C),
        src("boe", "https://www.bankofengland.co.uk/CalmView/Record.aspx?id=DS%2FUK%2F123&pos=2&src=CalmView.Persons",
            "Hambro, Sir Charles Jocelyn", "Bank of England Archive", "Bank of England", None,
            "Authority record DS/UK/123; executive and non-executive posts distinguished", B,
            archival_identifier="Bank of England Archive DS/UK/123"),
        src("boe-annual", "https://www.bankofengland.co.uk/-/media/boe/files/archive/directors-annual-lists/1898-1950.pdf",
            "Directors’ annual lists, 1898–1950", "Bank of England Archive", "Bank of England", None,
            "1930s annual lists, Charles Jocelyn Hambro, first elected 1928; board service context", A),
    ))
    def org(key, name, original, type_, sector, country, **values):
        return dict(key=P + key, canonical_name=name, historical_name=original, organization_type=type_,
                    sector=sector, country=country, **values)

    organizations = [
        org("pnab", "Contractors, Pacific Naval Air Bases", "Contractors, Pacific Naval Air Bases", "civil construction consortium",
            "engineering_science_and_technology", "United States", aliases=["Contractors P.N.A.B.", "Pacific Naval Air Base Contractors"],
            normalization_notes="Consortium on a U.S. Navy contract, not the Navy or an inferred member firm."),
        org("442", "442nd Regimental Combat Team", "442d Regimental Combat Team", "United States Army regimental combat team",
            "military", "United States", organization_id="1807a46f-a3a3-56fc-bfac-cbcefafd3a32", aliases=["442d RCT", "442nd RCT"],
            normalization_notes="The historical 442d spelling is preserved in the affiliation."),
        org("soe", "Special Operations Executive", "Special Operations Executive", "British wartime government organization",
            "federal_government", "United Kingdom", organization_id="15cd00a2-f691-5c45-8ae4-b1a9b3cf1a2e", aliases=["SOE"],
            active_dates="1940-1946", normalization_notes="Reuses an existing canonical organization; retained separately from OSS."),
        org("boe", "Bank of England", "Bank of England", "central bank", "finance_and_banking", "United Kingdom", city="London",
            normalization_notes="Separate from Hambros Bank. Executive appointment and outside directorships are not interchangeable."),
    ]
    people, claims, affiliations, attempts = [], [], [], []

    def ref(slug, locator=None, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def claim(row, key, match, statement, evidence, timing, links, *, quality=B, conf="high", pub="published", kind="identity", aff_key=None):
        claims.append(dict(key=P + key, person_id=COHORT[row], affiliation_key=aff_key, claim_type=kind, claim_text=statement,
                           evidence_paraphrase=evidence, identity_match_assessment=match, temporal_assessment=timing, match_notes=match,
                           source_quality=quality, claim_confidence=conf, publication_status=pub,
                           sources=[*links, ref("index", f"Printed PDF p. 190, row {row}, Box 308", True)]))

    def aff(row, key, match, role, relationship, statement, evidence, timing, links, *, org_key=None, original=None,
            start=None, end=None, precision=None, basis="documented_prewar", immediate=False, quality=B, conf="high", pub="published",
            city=None, region=None, country=None):
        aff_key = P + key
        affiliations.append(dict(key=aff_key, person_id=COHORT[row], organization_key=P + org_key if org_key else None,
                                 relationship_type=relationship, organization_name_as_found=original, role_title=role,
                                 employer_name_status="named" if relationship == "employment" else None,
                                 occupation=role if relationship in {"employment", "unknown"} else None,
                                 start_date=start, end_date=end, date_precision=precision, city=city, state_or_region=region, country=country,
                                 immediate_pre_oss=immediate, last_civilian_pre_service=False, pre_oss_temporal_basis=basis,
                                 identity_confidence="high_confidence", claim_confidence=conf, source_quality=quality,
                                 publication_status=pub, research_notes=timing))
        kind = "immediate_pre_oss_affiliation" if immediate else "occupation" if relationship == "unknown" else "other_pre_oss_affiliation"
        claim(row, key, match, statement, evidence, timing, links, quality=quality, conf=conf, pub=pub, kind=kind, aff_key=aff_key)

    def record(row, name, match, queries, count, notes, next_action, variants, **details):
        people.append(dict(person_id=COHORT[row], identity_status="high_confidence", identity_evidence=match, name_variants=variants,
                           research_status="verified_employer_found", archival_review_priority="high", manual_review_required=True,
                           next_action=next_action, **details))
        attempts.append(dict(key=P + f"review-{row}", person_id=COHORT[row], source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 190/{row}, Box 308: "{name}"; {queries}.',
                             query_variant_type="institutional_archive_precise_employer_and_pathway", attempt_number=1,
                             started_at=DATE + "T12:13:00-05:00", completed_at=DATE + "T12:20:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, research_notes=notes, next_action=next_action,
                             research_agent_version=VERSION))

    aff(15, "hamada-carpenter", HAMADA_MATCH, "construction carpentry", "unknown",
        "Dick Shigemi Hamada did construction work before entering the Army.",
        "The 442nd biographical project describes civilian carpentry for a building contractor, and a veterans’ account identifies barracks construction by December 1941.",
        "The accounts describe earlier work, but do not identify the contractor for that earlier period. Do not backdate his later employer.",
        [ref("hamada-442", "Early Honolulu work paragraph"), ref("hamada-java")], precision="Earlier construction work documented by December 1941",
        region="Hawaii", country="United States", conf="medium", pub="publish_qualified")
    aff(15, "hamada-pnab", HAMADA_MATCH, "civilian construction project worker", "employment",
        "Dick Shigemi Hamada was an employee of Contractors, Pacific Naval Air Bases on its Barbers Point project in June 1942.",
        "The 442nd biography gives the dated draft registration employer as Contractors P.N.A.B. on the Barbers Point project. Navy history supplies the name of the consortium.",
        "This is a documented 30 June 1942 employment observation. No direct Navy employment, payroll member firm, start/end period or last civilian job is established.",
        [ref("hamada-442", "30 June 1942 registration summary, employer field only"), ref("navy-bases", context=True)],
        org_key="pnab", original="Contractors P.N.A.B.", start="1942-06-30", end="1942-06-30", precision="Dated registration observation only",
        city="Barbers Point", region="Hawaii", country="United States")
    aff(15, "hamada-army-occupation", HAMADA_MATCH, "chauffeur or driver", "unknown",
        "Hamada’s Army record gives a driver-category civilian occupation at entry.",
        "The March 1943 Army record contains code 5–36; the contemporary crosswalk covers chauffeurs and drivers. The 442nd biography gives the same broad description.",
        "This later observation does not contradict earlier construction work or prove the final employer. No vehicle or company is inferred.",
        [ref("army", "24 March 1943 Army entry, no protected information shown"), ref("code"), ref("tech", context=True), ref("hamada-442", context=True)],
        start="1943-03-24", end="1943-03-24", precision="Army-entry observation only", basis="temporal_relation_uncertain",
        quality=A, conf="medium", pub="publish_qualified")
    aff(15, "hamada-442", HAMADA_MATCH, "Army enlisted member", "military_assignment",
        "OSS selected Hamada from the 442nd Regimental Combat Team while he was at Camp Shelby.",
        "The Army biography records Army training with the 442nd and subsequent OSS selection; the 442nd historical account confirms the unit and selection sequence.",
        "The Army-to-OSS sequence is explicit. The dates of volunteering, transfer, training and duty were not the same; no exact transfer day is asserted.",
        [ref("army-hof"), ref("hamada-442")], org_key="442", original="442nd Regimental Combat Team",
        precision="1943 Camp Shelby recruitment, day of transfer not known", basis="explicit_immediate", immediate=True,
        city="Camp Shelby", region="Mississippi", country="United States", quality=A)
    record(15, "Dick S. Hamada", HAMADA_MATCH,
           "Dick and Dick Shigemi Hamada, Army history and entry, 442nd descriptive biography, prewar barracks construction and Navy contract history", 7,
           "Separates the named 1942 civil project employer, earlier carpentry, subsequent Army civilian code, and 442nd-to-OSS assignment. No address or protected identifier is retained.",
           "Check Box 308 for corroborating personnel paperwork and the dates/organization behind his earlier construction work.",
           ["Dick Shigemi Hamada"])

    aff(21, "hambro-boe", HAMBRO_MATCH, "executive director", "employment",
        "Sir Charles Jocelyn Hambro served as an executive director of the Bank of England in 1932–33.",
        "The Bank of England authority record specifies the executive service in 1932–33. The bank’s director lists separately record earlier board election.",
        "The executive role predates documented OSS liaison. Continued non-executive board service is distinct and does not make the bank his last employer.",
        [ref("boe"), ref("boe-annual", context=True), ref("soe-liaison", context=True)], org_key="boe", original="Bank of England",
        start="1932", end="1933", precision="Calendar years of executive appointment; exact days not established", city="London", country="United Kingdom")
    aff(21, "hambro-soe", HAMBRO_MATCH, "executive head", "government_assignment",
        "Hambro dealt with OSS as head of Britain’s Special Operations Executive, an Allied counterpart.",
        "The official history names him as the head in 1942–43, after service as deputy. NARA’s summary records OSS–SOE liaison with Donovan in 1942–43.",
        "These reports place him in a separate British institution during wartime contact. They do not prove U.S. recruitment or an immediate transfer into OSS.",
        [ref("soe-history"), ref("soe-liaison")], org_key="soe", original="Special Operations Executive", start="1942", end="1943",
        precision="Years as executive head; contemporaneous with OSS liaison", basis="temporal_relation_uncertain",
        country="United Kingdom", conf="medium", pub="publish_qualified")
    record(21, "Sir Charles Hambro", HAMBRO_MATCH,
           "Sir Charles and Sir Charles Jocelyn Hambro; Bank of England Archive, SOE official history, NARA liaison inventory and wartime chronology", 5,
           "Bank of England executive service and British SOE appointment are separately supported. Neither names an OSS hiring date, precise family bank appointment or final civilian employer.",
           "Consult Box 308 and Entry 210 WN#15309 for the item-level liaison document and any employment record. Verify family-bank title and dates independently.",
           ["Sir Charles Jocelyn Hambro", "Charles Jocelyn Hambro"])

    return dict(bundle_version=VERSION, reviewer=REVIEWER, sources=parts, organizations=organizations, claims=claims,
                person_updates=people, affiliations=affiliations, research_attempts=attempts), [(HAMADA_ARMY, "accepted", HAMADA_MATCH)]


if __name__ == "__main__":
    payload, reviews = build()
    EvidenceBundle.model_validate(payload)
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, status, note, REVIEWER, 1) for cid, status, note in reviews)
