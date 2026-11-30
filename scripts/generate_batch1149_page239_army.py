"""Dated Army observations and explicit identity holds for printed page 239."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1149-p239-army-"
REV = "Before OSS page 239 Army and index reviewer"
OUT = ROOT / "research/evidence-page239-army_batch-1149_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1149_page239.csv"
H, I, T, X = "high_confidence", "needs_identity_review", "needs_temporal_review", "conflicting_sources"

# Fixed source rows, not spell-corrected or inferred from normalized names.
# Full private fields are not stored in either the evidence or decisions.
ROWS = (
    (2,387,"33a8a728-a6b7-5bc0-ac5f-43afe93681df","52ba8733-cf23-5eef-9056-df5bf53a2a5e",H,T,"James Y. Kai; James Kai; Army, Hawaii press and wartime MIS discovery",
     "The exact nonshared field and James Y. Kai agree with a single Army record from March 15, 1945. The index prints Pfc and the Army entry records Private; the grades are not treated as concurrent. The motor-vehicle category does not name a repair shop or establish membership in the Military Intelligence Service.",
     "Find the actual employer and first duty order; do not assume a regional unit or use other Kai namesakes.",()),
    (4,387,"f6e430d2-6597-502d-b353-b9e6c2236cc9","f38ebe07-9b71-53e4-957c-40434ad8f98a","probable",I,"Kenneth A. Kaiser; Kenneth Kaiser; Army and period business directories",
     "One Army row agrees on the exact field and initial, but two additional Kenneth Kaiser entries lack an initial and have different fields. The initial expansion, workplace and a further link to this OSS filing remain unknown. The sales category on the matching candidate is not assigned.",
     "Read the A. expansion and verify a dated appointment or workplace from the original intake before selecting the candidate.",()),
    (7,387,"ce44f4a5-14be-56f5-a41d-b60744a4255e","9cc0213a-a466-5bb7-a20c-d98def1b0966",H,T,"Sidney S. Kaizen; Sidney Kaizen; Army, machinist and period employment discovery",
     "The uncommon initialized name and the exact nonshared field agree with one November 5, 1942 Army record. The civilian entry says machinist. The raw grade PV3 is not normalized here and neither the plant nor exact trade specialty is stated.",
     "Use the original work statement to identify the plant, then verify the date of OSS intake.",()),
    (11,388,"9b066692-f544-588a-8466-8e02861a7ec6","495ff9aa-faa3-58ec-863b-fb30dd75b313",H,T,"Anthony Kalantzis; Anthony S. Kalantzis as Army wording; military and early engineering employment",
     "The exact nonshared field and uncommon first and surname match the sole compatible Army record, dated October 28, 1942. Its S. is absent rather than contradicted in the OSS index. The Army code is for mechanical engineers, not a particular employer, license or military engineering duty.",
     "Verify the signed middle name, named work institution and dated OSS appointment.",()),
    (13,388,"58058e27-7af9-5038-a325-872495700db8","771e06cf-902a-5cbe-841f-b660babb274f",H,T,"Donald R. Kaldor; Donald Kaldor; Army and prewar occupation discovery",
     "The exact nonshared field and uncommon initialed name agree with one Army record dated March 17, 1943. The residual professional category does not identify the profession. Other Kaldor careers are excluded.",
     "Inspect the duty and employment declarations to establish the precise occupation, named employer and order of appointments.",()),
    (14,388,"29a7e6f2-2c21-5431-8519-73d9da87d267","fc05f11a-cf62-5274-bfa1-439e45a6f579",H,T,"Julian W. Kales; Julian Kales; Army, driver and wartime workplace",
     "The exact nonshared field and Julian W. Kales agree with one Army entry dated June 11, 1943. Its civilian category covers chauffeurs and several driving jobs, with no basis for choosing a vehicle, cargo or employer.",
     "Read the signed work and first duty declarations for the employer, type of work and sequence.",()),
    (16,388,"8ddf460e-cf1b-530f-8677-aed4572eeb20","8cbf1ddd-5130-5f15-b0b0-cc0980a93385",H,"occupation_only_found","Angelo H. Kaleyias; Angelo Kaleyias; Army and Greek service rosters",
     "The exact nonshared field and distinctive name agree with the sole compatible Army record (March 3, 1942). The compiled Greek Group II roster separately agrees with the exact OSS spelling and Technician Fifth Grade. The early Army record's waiter category excludes work in private households; no restaurant or employer is named.",
     "Confirm the establishment and any intervening posting from a dated intake form; preserve separate Angelo, Mary and Spiros filings.",("og",)),
    (18,388,"a6999724-0998-531b-bec0-7cbd3014d330","d56162a6-9e2c-5e13-8bc7-e8566b5c20db",H,T,"Spiros H. Kaleyias; Spiros Kaleyias; Army and dated use of OSS museum artifact",
     "The exact nonshared field and distinctive name match an October 26, 1940 Army entry as Private. The CIA Museum identifies a wartime OSS badge for Technical Sergeant Spiros H. Kaleyias, consistent with the index grade. The Army record's civilian value 999 is not interpreted as unemployment.",
     "Seek the 1940 civilian work declaration and assignments after Army entry, then date the OSS transition.",("spiros",)),
    (23,388,"f3980c1b-012c-5c0b-9053-6b6f7d801af0","a1d4b609-b032-57e3-86ee-847a3e8c5ccf",H,"occupation_only_found","Theofil Kalinowski Jr.; Theofil Kalinowski; Theophil as search variant; Army and civilian transportation",
     "The exact nonshared field, distinctive given name and Junior suffix agree with the sole compatible Army row dated February 17, 1942. The residual transportation category doesn't name a transport mode or company. A different Tony in a compiled roster is not assigned to this person.",
     "Seek the signed job description and employer, not a reconstructed road or rail assignment.",("parachute",)),
    (24,388,"72871e16-b6f5-571d-850e-9736f696a65c","06c71bcb-0b16-50c0-9034-14f2cb9ac748","probable",I,"Edward Kalish; Kalish, Edward; Army and wartime civilian service",
     "One protected field matches an Edward Kalish Army record dated May 1, 1943. Eight compatible first-and-surname Army results include several distinct initials or fields; the OSS row has no initial. No independent evidence links the candidate's public-service category to this filer.",
     "Compare the signed middle name and a dated service or civil appointment before assigning the category or an employer.",()),
    (25,388,"9e0f6b13-2401-50a6-b402-91575232db95","6a94d59d-1545-51f6-9f62-f569ebecf3c0","probable",I,"Mitchell Kalisz; Mitchell M. Kalisz separately; Army, Greek operational roster and wartime textile employers",
     "The nonshared field matches one Mitchell Kalisz entry. A Mitchell M. Kalisz Army record has a different field and different civilian category. The compiled roster abbreviates the name and does not decide the issue. No textile occupation is assigned to this profile yet.",
     "Read the signed middle name, unit and appointment; compare each candidate without importing either occupation by initials.",("og",)),
    (26,388,"296028e1-80d9-5315-8446-4b082d3f120b","ecccb0c7-51a8-55b9-9022-9212f6d4847f",H,T,"Elias Kalivas; Kalivas, Elias; Army and wartime footwear trades",
     "The uncommon exact name and nonshared field agree with a July 7, 1942 Army entry. The classified civilian category is shoemaking or shoe repair outside factory work. It does not establish a particular business, ownership or a chain of employment.",
     "Read the original employer declaration and occupation wording before assuming self-employment.",()),
    (28,388,"43040442-96f5-56a9-993a-644328235547","02729668-5ca6-5c18-ab0f-4bef338bb6fd",H,"occupation_only_found","George S. Kalliavas; George Kalliavas; Army, civilian bartending and wartime Greek OSS roster",
     "The exact nonshared field and initialized name agree with an Army record from May 27, 1942. A separate memorial entry gives the same initialized name and field and identifies wartime OSS service. The record describes bartending as a civilian category, not a particular establishment.",
     "Find his signed civilian employer and recruiting dates in Box 388, and distinguish these from the later OSS roster.",("kalliavas",)),
    (30,388,"ddae59bb-5e9a-5ff8-b548-a329fdbe48ff","15d53474-ac31-546f-b0b4-20dc90c3e039",H,T,"George J. Kallitsis; George Kallitsis; Army and wartime employment",
     "The initialized name and nonshared field agree with the sole compatible Army row, dated September 10, 1942. The civilian waitstaff code excludes private households. This does not name an establishment or associate him with George S. Kalliavas.",
     "Check the signed job statement and date of OSS entry; preserve distinct historical surname spellings.",()),
    (32,388,"7f2effa8-54e9-531f-bc5e-6390d08a63eb","1c40753a-abf2-5335-86d7-ea3686c21a42",H,T,"Louis H. Kalloneck; Louis Kalloneck; Army, New York press and earlier managerial work",
     "The distinctive name and exact nonshared field match one Army entry dated April 6, 1943. Its residual managerial category names neither an industry nor an employer. Private on Army entry and T/Sgt in the index are separate observations; no promotion date is supplied.",
     "Seek the date and employer on the original work declaration and a separate promotion or OSS appointment record.",()),
    (35,388,"06848fad-f85d-52a3-b692-def16ac14003","3e5d2a54-fa6f-5793-a314-8af198bf2dc1","probable",I,"Theodore G. Kalogeropoulo; Theodore G. Kalogeropoulos as search variant; Army and Greek official rosters",
     "The exact field hits an Army record under T. G. Kalogeropoulos. The added final S and reduced first name are plausible but not proven spelling or recording variants. The field and first initial are not enough to publish the candidate occupation here.",
     "Verify the signed first name, both surname forms and original record label before transferring any job evidence.",()),
    (39,389,"23b34944-d820-5802-b1ba-af80a907601d","a4cd0a4b-9b18-5856-b8e8-ce5be51bc78f",H,T,"Christos Kamakas; Kamakas, Christos; Army and civilian maritime records",
     "The exact nonshared field and distinctive name agree with one March 5, 1943 Army entry. Its civilian category covers sailors and deckhands outside the U.S. Navy, not either a Navy assignment or a named merchant operator.",
     "Check for a named vessel operator and dated work record; do not identify a branch from the civilian code.",()),
    (40,389,"53dfb842-04e0-5679-8ff7-80dc1dece9a4","c808bed1-91d8-5a60-89b8-b3c33bd5130e",H,T,"Jacob Kamenitzer; Jacob Kamenitser as search variant; Army dossier, 551st roster and period printing",
     "The uncommon name and exact nonshared field agree with one December 7, 1942 Army record. The civilian code is the miscellaneous printing and publishing category, not an editorial occupation. The compiled 551st list names Jacob but gives no identifier for his entry; it does not date an earlier posting.",
     "Find a named printer or publisher and dated duty history; verify the narrower civilian trade before describing it.",("parachute",)),
    (44,389,"ebb051ef-8fc5-5387-a7c5-5fe724c709e5","bffd6bb3-7a0e-5872-8951-c893ae020fde","probable",I,"William A. Kaminski; William Kaminski; Army and wartime workshop search",
     "One field matches a November 1942 Army entry. Five compatible name results include other William A. Kaminskis with different fields, one with the same broad civilian code. The namesake jobs and later Navy leads remain unassigned.",
     "Obtain the signed middle name, locality and a dated work or enlistment record before interpreting this candidate.",()),
    (45,389,"2860e0d5-2d6d-548a-89b4-d1c9032be991","ccac5fdf-3cf8-5a64-a321-94ead087854a",H,T,"Aaron D. Kaminstein; Aaron Kaminstein; Army, retail management and the distinct Abraham L. Kaminstein",
     "The exact nonshared field and distinctive name match one August 17, 1942 Army entry. The civilian category is retail management; no store or commodity is stated. The Copyright Office biography names Abraham Lewis Kaminstein, not Aaron D., so its legal and government roles are not transferred.",
     "Verify the D. expansion and the named retailer against a dated employment statement.",("copyright",)),
    (46,389,"9f50141c-317d-5735-b189-8a2bebedb523","db9464c2-a00b-587f-8818-17c7768e08a2","probable",I,"Matthew F. Kammenzind; Mathew F. Kammenzind; exact field and independent regional or educational archive",
     "The single exact field Army entry uses Mathew with one t. Later notices and the fraternity record print Matthew F. but do not link the Army and OSS spellings or establish early employment. The protected field is not a spelling correction or permission to assume the 1941 sales category.",
     "Confirm the signed forename and both dated files and check the candidate against an independently linked work record.",("fraternity",)),
)

OBSERVATIONS = {
    2: ("1945-03-15","7-81",175,"Motor-vehicle mechanic or repairer"),
    7: ("1942-11-05","4-75",173,"Machinist"),
    11: ("1942-10-28","0-19",170,"Mechanical engineer"),
    13: ("1943-03-17","0-39",171,"Professional occupation, not elsewhere classified"),
    14: ("1943-06-11","7-36",174,"Chauffeur or driver"),
    16: ("1942-03-03","2-27",172,"Waiter, except in a private household"),
    18: ("1940-10-26",None,None,"Army entry as Private"),
    23: ("1942-02-17","9-49",174,"Transportation work, not elsewhere classified"),
    26: ("1942-07-07","4-60",173,"Shoemaker or shoe repairer, outside factory work"),
    28: ("1942-05-27","2-21",172,"Bartender"),
    30: ("1942-09-10","2-27",172,"Waiter, except in a private household"),
    32: ("1943-04-06","0-97",171,"Manager or official, not elsewhere classified"),
    39: ("1943-03-05","7-48",174,"Sailor or deckhand, except U.S. Navy"),
    40: ("1942-12-07","6-49",173,"Printing or publishing work, not elsewhere classified"),
    45: ("1942-08-17","0-72",171,"Retail manager"),
}


def ref(key, **options):
    return dict(source_key=P+key, **options)


def build():
    idx, army, tech, codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"].split("#")[0]+"#page=239",
             locator="Printed p. 239, individual rows indicated in each attempt",
             archival_identifier="RG 226, Entry A1-224, Boxes 387–389"),
        dict(army,key=P+"army",locator="Official pinned Army file, nonshared exact field and name checks; fields withheld"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; Army fixed-width entry date, grade and civilian category fields"),
        dict(codes,key=P+"codes",locator="PDF images 170–175; wartime three-digit civilian occupation groups"),
        source(P+"og","https://ossog.info/personnel.html","Office of Strategic Services Operational Groups personnel roster",
               None,"OSS Operational Groups roster project",None,"Greek operational roster; separate later evidence for Angelo H. Kaleyias and abbreviated Kalisz","D_correlative_or_secondary"),
        source(P+"spiros","https://www.cia.gov/legacy/museum/artifact/oss-identification-badge-2923/",
               "OSS Identification Badge for Spiros H. Kaleyias","CIA Museum","Central Intelligence Agency",None,
               "Museum catalog and original badge identify Technical Sergeant Spiros H. Kaleyias with OSS, not his earlier civilian work",A),
        source(P+"parachute","https://www.usairborne.be/Roster/ROSTER-551PIB.pdf","551st Parachute Infantry Battalion roster","Patrick Brion",
               "US Airborne WWII",None,"Surname section K; contextual names do not supply an independently matched identifier or prior work","D_correlative_or_secondary"),
        source(P+"kalliavas","https://www.uswarmemorials.org/html/people_details.php?PeopleID=24705","George S. Kalliavas",
               "American War Memorials Overseas","American War Memorials Overseas",None,"Greek Operational Group soldier memorial; name, matching field withheld, military context only","D_correlative_or_secondary"),
        source(P+"copyright","https://www.copyright.gov/about/registers/kaminstein/kaminstein.html","Abraham L. Kaminstein, 1960–1971",
               "United States Copyright Office","Library of Congress",None,"The biography expands a different given and middle name; rejection, not an employment source",A),
        source(P+"fraternity","https://psiu.org/wp-content/uploads/2023/08/Diamond-of-Psi-Upsilon-2004-1.-Vol089-Num1-Sum.pdf",
               "The Diamond of Psi Upsilon, Summer 2004","Psi Upsilon","Psi Upsilon", "2004",
               "Annual fund list has the double-t Matthew F. Kammenzind, class of 1950; no wartime linkage",C),
    ]
    org = dict(key=P+"us-army",organization_id="d302194c-74c0-5a52-9835-94c9b414540c",
               canonical_name="United States Army",historical_name="U.S. Army",organization_type="military service",
               sector="military",country="United States",normalization_notes="Existing service branch. No more specific unit is inferred.")
    people,attempts,decisions,aff,claims = [],[],[],[],[]
    for row,box,pid,cid,identity,status,query,note,next_step,extra in ROWS:
        action = f"Review Box {box}. {next_step}"
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,research_status=status,
                           next_action=action,manual_review_required=True,archival_review_priority="medium" if identity==H else "high"))
        links = ("index","army","tech","codes",*extra)
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T10:02:00-05:00",completed_at=DATE+"T10:08:00-05:00",
                             query_text=f"p. 239/{row}, Box {box}: {query}; exact/compatible Army comparison.",
                             query_variant_type="date_and_exact_identity_field",outcome="source_reviewed",sources_reviewed=len(links),
                             research_notes=note+" Consulted: "+", ".join(P+k for k in links)+".",
                             rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
        decisions.append((cid,"accepted" if identity==H else "probable",note))
        if row not in OBSERVATIONS:
            continue
        date,code,pageno,role = OBSERVATIONS[row]
        military = code is None
        early = date < "1942-06-13"
        basis = "documented_prewar" if early else "temporal_relation_uncertain"
        conf = "high" if early else "medium"
        visibility = "published" if early else "publish_qualified"
        key = P+f"observation-{row}"
        if military:
            msg = f"The Army records entry as a Private on {date}, before the formation of OSS."
            timing = "The dated Army entry is not the date of an OSS transfer. The museum badge identifies a later grade, not a predecessor post or civilian employer."
        else:
            msg = f"The Army entry dated {date} records the civilian category: {role}."
            timing = ("The observation predates the formal creation of OSS and is not an employment start date, a named employer or proof this was the final civilian role."
                      if early else "OSS already existed on this observation date. The entry records a civilian category, not a workplace or the date of this person's recruitment.")
        aff.append(dict(key=key,person_id=pid,organization_key=org["key"] if military else None,
                        organization_name_as_found="Army" if military else None,
                        role_title=role,occupation=None if military else role,relationship_type="military_assignment" if military else "unknown",
                        start_date=date if military else None,end_date=None if military else date,
                        date_precision="Dated Army-entry observation, not an employment span",
                        pre_oss_temporal_basis=basis,identity_confidence=H,claim_confidence=conf,
                        source_quality=A,publication_status=visibility,research_notes=timing))
        evidence = [ref("index",support_type="context_only",locator_override=f"Printed p. 239/{row}, Box {box}"),
                    ref("army",locator_override=f"Exact record dated {date}; protected field withheld"),
                    ref("tech",support_type="context_only")]
        if code:
            evidence.append(ref("codes",locator_override=f"PDF image {pageno}: occupation class {code}"))
        evidence.extend(ref(x,support_type="context_only") for x in extra)
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,
                           claim_type="other_pre_oss_affiliation" if military else "occupation",claim_text=msg,evidence_paraphrase=msg,
                           identity_match_assessment=note,match_notes=note,temporal_assessment=timing,claim_confidence=conf,
                           source_quality=A,publication_status=visibility,sources=evidence))
    return dict(bundle_version=P+"v1",reviewer=REV,sources=[dict(s,access_date=DATE) for s in docs],
                organizations=[org],affiliations=aff,claims=claims,person_updates=people,research_attempts=attempts),decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as handle:
        writer = csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        for cid,decision,note in decisions:
            writer.writerow(("candidate_match",cid,decision,note,REV,P+"v1"))
