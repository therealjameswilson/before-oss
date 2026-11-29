"""Close the first-pass queue for p. 200 without conflating it with full research."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1108_page198_opening import DATE
from scripts.generate_batch1110_page200_army import build as army

P = "b1110-p200-close-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page200-closing_batch-1110_2026-11-29.json"
HEARN = "05ce7ee7-25de-593c-8b3c-d8ba4fd4715f"
B = "B_authoritative_institutional"
C = "C_reputable_contemporary_or_scholarly"
D = "D_correlative_or_secondary"

# Distinct notes give the actual name form and reason the checked source stopped
# short of a finding. A full Army name sweep is a search, not an identity match.
HELD = """2|f178ce17-3d13-5111-88a1-a6390ef062ae|Barbara E. Hays|Barbara E. and Barbara Hays; war office, Army and exact-name OSS discovery|No Army name hit or attributable period job emerged. The filing lacks a grade, branch, or locality for separating similarly named wartime workers.||
5|48adeba5-61a0-532c-b291-8241cba1eab6|Jayne Hays|Jayne/Jane and Hays/Hayes; period office work and OSS discovery|The Jayne and Jane discovery yielded no exact Army name candidate or corroborating dated job. Do not substitute Jane or assume clerical work.||
6|914a184b-8eb3-52fe-b234-e85d31bdaa05|John T. Hays|John T., J. T., Hays/Hayes; wartime rosters and exact-name OSS discovery|Twenty Army file records match a searched Hays or Hayes name string. Neither the index nor the other leads identifies a unit, grade, or locale to choose among them.|ambiguous|army
7|d337fab8-cde2-56c6-88f1-aeda52c49132|Milton S. Hays|Milton S., Hays/Hayes, California period work and exact-name CIA discovery|One December 1942 Army record matches the printed name. The filing has no branch, identifier, or place to connect it, and no independent job or employer tied the two together.|probable|army
8|000199b0-e854-54d5-b039-a2af60e02881|Robert E. Hays|Robert E., Major, versus Robert E. Hayes; contemporary military and archive discovery|Eleven Army file records share the Hays name string. Neither the name-only entries nor contemporary records establish which one, if any, became the indexed Major; branch and job are unverified.|ambiguous|army
10|6eef2f6e-4bd9-58f9-b6ef-531bdb44cbf5|William F. Hazalwood|Hazalwood, Hazelwood and Hazlewood; wartime Army and New York roster|A March 1941 Army candidate is spelled Hazlewood, a third form that lacks a bridge to the Hazalwood filing. The adjacent Hazelwood file remains separate.|ambiguous|army nyroster
11|ec05ad25-2502-585e-9ac5-bb9f82261187|Marjorie Hazard|Hazard/Hazzard; period directories and wartime office discovery|The adjacent Hazzard spelling may be a variant, but the boxes and names alone are inadequate to merge. A later Hazzard namesake was born in 1941 and is not the wartime filer.|ambiguous|marjorie
12|ff6296cf-1101-514e-b84d-f7401a4729b0|William F. Hazel|William F., W. F., and William Hazel; prewar Army lists and work|There is no corroborating exact Army result or prior named job. The surname Hazel is not treated as an abbreviation for Hazelwood or Hazalwood.||
13|91576a57-8342-55be-a2ec-40e3345548ba|William F. Hazelwood|Hazelwood/Hazlewood/Hazalwood; Army name sweep, 1940 New York National Guard roster and CIA discovery|The March 1941 Hazlewood lead has no agreement with the shorter indexed protected field. A commission might have a different field, but neither branch nor identity is established.|ambiguous|army nyroster
14|ae644f40-f4ea-5413-9d24-13f2888b200a|John R. Hazen|John R., J. R., and period unit and occupation searches|No matching Army name string or corroborating period unit or employer was established. Do not attach a nearest-surname military name.||
15|35f4ca26-1247-525c-aa59-0182b79ed6a4|Herman H. Hazlett|Herman H., Herman Hazlett, Hazlet; period regional press and Army discovery|Texas regional press discovery did not supply an inspectable matching 1939–42 role, and the checked Army name had no qualifying hit. No employer or branch is assigned.||
16|361b9434-e4e0-571f-aa92-bf87f3e58b2c|William A. Hazlett|William A., W. A., Army register comparison and exact-name CIA discovery|Three Army entries match the name, one from 1942 and two from 1943. None has the same short-form identifier, so the differing civilian groups are not attributable to this filing.|ambiguous|army
17|b7944eab-503c-5a80-b354-d7d28e8c8bf0|Marjorie Hazzard|Hazzard/Hazard, obituary and wartime directory discovery|The identically named obituary subject was born during the war and does not fit the index. The separately filed Hazard spelling is an unproved variant, not grounds for merger.|ambiguous|marjorie
19|1384f41d-37be-5527-96f2-dd941c28e42e|Gearl D. Head|Gearl D., Gearl Head, Sgt.; Army, Fort Sam Houston burial transcription and Texas newspapers|The distinctive full name and grade agree with an Army World War II cemetery entry. The index has no protected identifier and the cemetery entry does not give entry, transfer, or civilian work dates.|probable|head
24|80bd2fa2-12e7-5332-ab55-97f2f2ad09f9|Ann Marguerit Healy|Ann Marguerit, Ann Marguerite and Ann Margaret; Healy/Healey; wartime occupation discovery|The printed given name ends at Marguerit. The expanded forms are search aids, but no dated linked job or documented expansion emerged. Keep the printed spelling.||
25|d7aac383-48d5-5dca-b8b1-ba6cdf7763ae|Charles P. Healy|Charles P. Healy/Healey; wartime Army, 27th Infantry roster, and exact-name CIA discovery|Two Army records match the Healey variant, with different dated entries and civilian fields. The unranked index supplies no corroborator for either, and later same-name references do not resolve them.|ambiguous|army
28|eb65f9a3-950c-528d-b8ee-778ab690a615|Theodore M. Healy|Theodore M. Healy/Healey, T. M., period military lists and wartime occupation|Name results without the printed middle initial are not matches. The checked Army names and period job search did not establish a link.||
29|5ed02465-4bf1-5689-8c04-9fdb226569a4|Joe P. Heard|Joe/Joseph P.; Army records, period roster and 1940–43 work|One Army candidate uses Joseph, not Joe, and is dated April 1946. Neither identity nor a role before OSS is established by that entry.|ambiguous|army
31|6fd2f961-7a28-50a6-ad7f-00864842f98c|Hollis C. Hearne|Hollis C. Hearne/Hearn, official Army comparison and CIA discovery|The November 1942 Army record gives the exact name but a different identifier format and value. The shorter index field does not identify it; leave the candidate unlinked rather than assuming a later commission.|probable|army
32|4d15378d-e88a-5625-834c-3f4ccd5ff9b3|Laura Hearne|Laura Hearne/Hearn; wartime civilian work, local archival and CIA discovery|Search results include a modern professional and names without a wartime bridge. No name-supported Army row or attributable earlier employment surfaced. Do not use a relative's post or a modern affiliation.||
34|97600d85-4921-5c47-8709-64a4372e47e0|Bernice T. Heath|Bernice T., B. T., and Bernice Heath; wartime school, press, and office records|An institutional collection names Bernice Isabel Heath, not Bernice T. Neither that name nor isolated newspaper lines establish this filing or the earlier job.||
36|a8b764e5-5144-5d5d-a1d4-27db8b98a909|Mary E. Heather|Mary E., M. E., and Mary Heather; military nursing and administrative discovery|The checked nursing class list does not attest this full name; the similarly named postwar Maryland file supplies no pre-OSS career. Neither military affiliation nor civilian work is established.||
39|8128c35e-bab2-57c8-a9b3-cac64ef2c5de|Jeanette E. Heberly|Jeanette/Jeannette and Heberly/Heberley; dated directory, state archives, and CIA discovery|The institutional finding aids and surname variants did not locate an attributable personal entry. No individual appointment or employer is inferred from an archival collection description.||
43|d4a4a7fc-980d-5f83-8c60-3b8d2b636b73|Marian J. Heck|Marian/Marion, Marian J. and M. J., period local work and archival discovery|The search did not establish the middle initial and a useful job date together. No qualifying Army name row was found for the checked variants. Keep Marian as indexed.||
44|67a6e670-cca2-599a-bfb5-5d66dc61492e|Frederic W. Heckel III|Frederic/Frederick, W., third suffix; Harvard period press, athletics register, exact and variant Army discovery|Harvard records Frederick W. Heckel III as a student in 1938. A 1943 Army name lead also includes the third suffix, but does not match the protected field in this filing. The contemporary Harvard role warrants a specific archival check, not a published identity or employer.|probable|army crimson harvard"""

HEARN_ID = ("NARA lists George M. Hearn as a lieutenant with the Marine Corps Reserve note. Mattingly's "
            "Marine Corps history explicitly matches the full name, grade, reserve branch and OSS service; "
            "the National Park Service agrees on the full name and dates the transition to December 1943.")
MARINE_TIME = ("The official Marine history places his entry in 1943, commission on December 1, and OSS "
               "detail after basic Marine training. The exact assignment order and training unit are not established.")
STUDY_TIME = ("The Marine history places graduation from San Jose State College before entering the "
              "Marines in 1943. The Park Service identifies him as a former player there, not an employee.")


def build():
    base, _ = army()
    sources = [dict(base["sources"][i], key=P + k) for i, k in enumerate(("index", "army"))]
    sources[1]["locator"] = "Pinned unrestricted merged file; p. 200 exact and variant names used as discovery only"
    extra = (
        ("marinehistory", "https://www.usmcu.edu/Portals/218/Herringbone%20Cloak%20-%20GI%20Dagger%20Marines%20Of%20The%20OSS.pdf",
         "Herringbone Cloak—GI Dagger: Marines of the OSS", "Robert E. Mattingly",
         "History and Museums Division, Headquarters, U.S. Marine Corps", "1989",
         "Printed p. 162, chapter XII opening; Marine training, college and OSS sequence", B),
        ("nps", "https://home.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm",
         "OSS in Action: The Mediterranean and European Theaters", "John Whiteclay Chambers II",
         "National Park Service", None, "Effectiveness of the Resistance in Italy, name and December 1943 entry, note 104", B),
        ("nyroster", "https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-h",
         "27th Infantry Division World War Two Men Who Were Federalized in 1940: H",
         None, "New York State Military Museum and Veterans Research Center", "1940", "H roster, surname cross-check", A),
        ("marjorie", "https://applegateandday.com/tribute/details/4261/Marjorie-Hazzard/obituary.html",
         "Obituary of Marjorie Hazzard", None, "Enea Family Funeral Home", "2009-12",
         "Birth year distinguishes a later namesake; no sensitive details used", D),
        ("head", "https://www.interment.net/united-states/texas/bexar-county/san-antonio/fort-sam-houston-national-cemetery/transcription/837.php?page=682",
         "Fort Sam Houston National Cemetery, Veterans Affairs Database Transcription", None, "Interment.net",
         None, "Head, Gearl D. line, Army grade and war era", D),
        ("crimson", "https://www.thecrimson.com/article/1938/5/13/sixty-three-juniors-will-serve-as-ushers/",
         "Sixty-Three Juniors Will Serve as Ushers for Commencement", None, "The Harvard Crimson",
         "1938-05-13", "Class of 1939 listing, name and suffix of Frederick W. Heckel III", C),
        ("harvard", "https://gocrimson.com/sports/mens-basketball/roster/frederick-heckel-iii/18322",
         "Frederick Heckel III, 1938–39 Men's Basketball", None, "Harvard University Athletics",
         None, "Historical senior roster, name and suffix", B),
    )
    sources.extend(dict(source(P+k, url, title, creator, repo, date, loc, q), access_date=DATE)
                   for k, url, title, creator, repo, date, loc, q in extra)
    people, attempts, claims, affiliations = [], [], [], []

    def ref(key, loc=None, support="context_only"):
        return dict(source_key=P+key, locator_override=loc, support_type=support)

    def index(row):
        return ref("index", f"Printed p. 200/{row}, Box {322 if row <= 17 else 323}")

    def attempt(row, pid, name, topic, note, action, n, rejected):
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 200/{row}: "{name}"; {topic}.',
                             query_variant_type="page200_targeted_period_and_archive_discovery", attempt_number=1,
                             started_at=DATE+"T17:52:00-05:00", completed_at=DATE+"T17:57:00-05:00",
                             outcome="source_reviewed", sources_reviewed=n, candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None, research_notes=note, next_action=action,
                             research_agent_version=VERSION))

    for line in HELD.splitlines():
        row, pid, name, topic, note, identity, keys = line.split("|")
        row = int(row)
        keys = keys.split()
        retrieval = f"Request Box {322 if row <= 17 else 323}, printed p. 200/{row}."
        if row in (10, 11, 13, 17):
            retrieval += " Compare the two separately indexed folders for a corroborating full name or identifier."
        elif row == 44:
            retrieval += " Compare the appointment and education fields with the Harvard class of 1939 lead."
        else:
            retrieval += " Match a dated service or job entry to the original filing before assigning an affiliation."
        people.append(dict(person_id=pid, identity_status=identity or "unresolved",
                           identity_evidence=("A specific candidate or spelling variant is retained without attributing a career."
                                              if identity else "Earlier work and independent identity have not yet been verified."),
                           research_status="needs_identity_review" if identity else "requires_archival_review",
                           manual_review_required=True, archival_review_priority="high" if identity else "medium",
                           next_action=retrieval))
        refs = [index(row), ref("army", "Bounded p. 200 name and initial comparison")] + [ref(k) for k in keys if k != "army"]
        attempt(row, pid, name, topic, note, retrieval, len(refs), int(row in (8, 11, 16, 17, 25, 29, 31)))
        if identity:
            claims.append(dict(key=P+f"hold-{row}", person_id=pid, claim_type="identity",
                               claim_text="Unverified identity candidate for the indexed filing", evidence_paraphrase=note,
                               identity_match_assessment=note, temporal_assessment="No attributable pre-OSS role established.",
                               source_quality=A if "army" in keys else D, claim_confidence="low",
                               publication_status="withheld_low_confidence", match_notes=note, sources=refs))

    next_action = "Review Box 323 for the individual detail order and evidence of any earlier civilian employment."
    people.append(dict(person_id=HEARN, identity_status="high_confidence", identity_evidence=HEARN_ID,
                       personnel_category="commissioned_marine_corps_officer", commissioned_officer=True,
                       research_status="needs_temporal_review", manual_review_required=True, archival_review_priority="medium",
                       next_action=next_action))
    attempt(30, HEARN, "George M. Hearn", "exact lieutenant and USMCR designation and official cross-check of Marine Corps and Park Service histories",
            MARINE_TIME+" "+STUDY_TIME, next_action, 4, 1)
    for code, org, role, relation, timing, temporal, as_found, precision, city, region in (
        ("marine", "marinereserve", "Commissioned Marine Reserve officer; initial Marine training",
         "military_assignment", MARINE_TIME, "explicit_immediate", "Marine Corps; USMCR",
         "Commissioned December 1, 1943; OSS detail in December according to the Park Service", None, None),
        ("school", "sanjose", "Student; later identified as a graduate", "student", STUDY_TIME, "documented_prewar",
         "San Jose State College", "Attendance before Marine entry in 1943; exact enrollment and graduation dates unstated",
         "San Jose", "California"),
    ):
        key = P+code
        immediate = code == "marine"
        affiliations.append(dict(key=key, person_id=HEARN, organization_key=P+org, organization_name_as_found=as_found,
                                 role_title=role, relationship_type=relation, start_date="1943-12-01" if immediate else None,
                                 date_precision=precision, city=city, state_or_region=region, country="United States",
                                 immediate_pre_oss=immediate, pre_oss_temporal_basis=temporal, identity_confidence="high_confidence",
                                 source_quality=B, claim_confidence="high", publication_status="published", research_notes=timing))
        claims.append(dict(key=key+"-claim", person_id=HEARN, affiliation_key=key,
                           claim_type="immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
                           claim_text=("George M. Hearn completed Marine training before his OSS detail in 1943."
                                       if immediate else "George M. Hearn graduated from San Jose State College before his Marine entry."),
                           evidence_paraphrase=timing, identity_match_assessment=HEARN_ID, temporal_assessment=timing,
                           source_quality=B, claim_confidence="high", publication_status="published",
                           match_notes=HEARN_ID,
                           sources=[index(30), ref("marinehistory", support="supports"), ref("nps", support="supports")]))

    return dict(bundle_version=VERSION, reviewer="Before OSS page 200 closing reviewer", sources=sources,
                organizations=[
                    dict(key=P+"marinereserve", organization_id="75b808e7-13cc-58f6-9671-0c937f729519",
                         canonical_name="United States Marine Corps Reserve", historical_name="United States Marine Corps Reserve",
                         aliases=["USMCR", "Marine Corps Reserve"], organization_type="military reserve component",
                         sector="military", country="United States",
                         normalization_notes="Retained separately from civilian employment and from the regular Marine Corps."),
                    dict(key=P+"sanjose", canonical_name="San Jose State College", historical_name="San Jose State College",
                         organization_type="College", sector="academia_and_research", city="San Jose",
                         state_or_region="California", country="United States",
                         normalization_notes="Uses the period college name. This affiliation records education, not employment."),
                ], affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
