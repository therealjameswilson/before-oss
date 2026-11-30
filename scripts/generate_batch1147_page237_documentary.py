"""Page 237 evidence decisions from completed, individual source checks."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1147-p237-doc-"
REV = "Before OSS page 237 documentary reviewer"
OUT = ROOT / "research/evidence-page237-documentary_batch-1147_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1147_page237_documentary.csv"
H = "high_confidence"
I = "needs_identity_review"
T = "needs_temporal_review"

# Exact field comparisons from the independently checked Army-match extract.
# No projected workplace, job dates or OSS entry dates are derived from codes.
ARMY = (
    (4,383,"dabf03de-88e1-554b-936c-8ebd226fb574","d37bb984-8036-5d08-9047-a3aa69323d91",
     "Clair N. Jordan","1943-05-26","9-92",304,"Student",
     "Distinctive first name Clair, surname and N. initial agree with an exact nonshared field. The amended wartime code 9-92 records student status, with no school or employment evidence.",
     "Find a dated OSS intake record and verify the school through enrollment records."),
    (15,383,"f73df4f3-61f0-5e30-8c1a-707043c45c01","5df8ec2b-50ef-5563-baf2-d11b6c76df2e",
     "Harold T. Jorgenson","1943-12-18","0-39",171,None,
     "The protected field agrees with the Army entry and name. Harold T. in the Jorgenson and Jorgensen searches does not by itself prove an identity bridge. The non-specific civilian professional category identifies neither a specialty nor a workplace. Do not import institutional leads without signed attribution and matching chronology.",
     "Verify the middle name, location and signature against a dated independent record before importing the occupational code."),
    (26,384,"d3910311-b6b1-5ef3-b7c4-ab2fd6539355","8a470670-e5a2-5d46-87d2-5dfde7548534",
     "Jackson R. Josling","1942-11-28","7-35",174,"Route worker",
     "Distinctive full initialed name and exact nonshared field agree. The Army entry says Private; the OSS index says Technical Sergeant. These can represent different dates, but there is no dated promotion record. Code 7-35 documents civilian route work, not a particular route, product or firm.",
     "Read the dated promotion or intake and a declaration naming the route, work dates or workplace."),
    (28,384,"5b8946fc-264a-5e5f-adfb-b70172f4d4fb","8f7b8bed-0af2-5c59-addb-d3e0881bff35",
     "Henry Jost","1942-03-25","7-72",175,None,
     "The protected field agrees but the filing provides no middle initial. Henry Jost has multiple plausible namesakes. A pre-OSS Army entry does not connect Henry Jost to a particular plant, city, or the OSS row independently. The stationary-engineering category is held.",
     "Compare the signed name and locality against a separately dated employer, city directory, or service record."),
    (30,384,"c299fdb2-8889-5530-bd30-4b497edb1a26","6d99fcfb-5ca8-52b0-bdaa-0596dabda503",
     "Almous G. Jourdan","1944-09-09","7-36",174,"Chauffeur or driver",
     "The distinctive Almous G. Jourdan and exact nonshared Army field agree. The wartime driver code includes multiple kinds of driving. No kind of vehicle, city or workplace can be selected. The similarly spelled adjacent French record is a different person.",
     "Find the signed employment declaration and date of OSS intake; verify the work and employer without borrowing from namesakes."),
    (32,384,"daca7367-c940-58d6-b401-e9603ad4c71d","1b037c42-8129-5174-b27b-9472fd459d52",
     "Manojlo K. Jovanovic","1943-03-18","0-97",171,"Manager or official, not elsewhere classified",
     "The distinctively spelled Manojlo K. Jovanovic and exact nonshared field agree. Jovanović, Jovanovich, and uninitialed mentions are search variants and are not adopted as identities. The Army category names neither industry nor employer and does not establish government office.",
     "Verify the historical spelling and dated employer or appointment in the original work declaration."),
    (34,384,"b9875af9-71eb-5ae8-8f16-12aaa08b4987","d673f058-7d16-5759-9648-7d0281300e7d",
     "Robert C. Joy","1942-10-01","9-92",304,None,
     "The Army protected field and initialed name agree, but common-name school, service and press leads lack another independently corroborated identifier. The code describes student status, not the name of a school. The adjacent Robert E. filing does not support the C. record.",
     "Verify the C. expansion and one more identifier against a dated intake or enrollment record."),
    (38,385,"b5e7117a-8044-5014-83bf-b738f8550158","6bb1851e-8641-58c0-bb65-cf733312da28",
     "Thomas F. Joyce","1942-09-11","1-38",171,None,
     "The Army protected field agrees. The first name, surname and F. initial have wartime namesake possibilities and no second identifier was established. The Army stock-clerk code is clerical, not the stockbroker or securities-sales code; no workplace or occupation is assigned to this profile.",
     "Verify the signed expansion, workplace locality and a dated independent corroborating record."),
    (46,385,"7d8c8c13-ef5d-5394-9715-def366b7a82c","ee9f4b39-bb37-542e-b673-4e0aaef55dd5",
     "Edward H. Judels","1943-05-24","0-01",170,"Accountant or auditor",
     "The distinctive initialed name and exact nonshared Army field agree. The civilian code is for accountants or auditors and does not identify a particular employer, qualification or public office.",
     "Seek the signed employment declaration and the first dated OSS appointment, then verify the firm if named."),
)

# These leads are authenticated or concretely rejected, not turned into public claims.
HOLDS = (
    (1,383,"7cfe375b-3631-56f9-993c-5c90d853a046","ambiguous",I,
     "Sherman B. Joost, Sherman Joost, Sherman Pete Joost, Peter S. Joost; NYSE records and the U.S. Army official history",
     "Prewar publications document a Sherman B. Joost in Taylor, Auchincloss & Joost and in NYSE committee records. They do not link that broker to the indexed Major. The official Army history uses Sherman and Peter variants, and an archival reference prints a different middle initial. The six-digit index field was not verified through the Army comparison. No firm, exchange, or parent/child relationship is assigned.",
     "Compare the signed full name, dated first appointment and a dated corroborating identifier. Only then decide whether the prewar broker is this person.",
     ("finance","senate","arsof")),
    (14,383,"e737c26b-704b-5ed2-9376-f9129529b9a2","unresolved","requires_archival_review",
     "Vardaman Jorgensen, Vardaman Jorgenson, V. Jorgensen; index-context and wartime roster or workplace discovery",
     "The unusual given name and Jorgensen are legible on the original page. Variant and abbreviated searches give later namesakes or unrelated wartime records, with no matching date or second identifier. There is no printed protected field for an Army comparison. No workplace is assigned.",
     "Request the original folder to verify the full signed spelling, intake date and employment declaration.",()),
    (17,383,"74d1a29a-e3cf-5d8d-bd9e-c8ad9fe464a5","unresolved","requires_archival_review",
     "James E. Josendalee, James Josendalee and Josendale; period service, roster and employment discovery",
     "The original page reads Josendalee. A later military-school reference indexed under Josendale has a different given name and does not corroborate the OSS filing. The short printed field was outside the seven/eight-digit comparison; no occupation or repaired spelling is adopted.",
     "Read the folder's signed name and the original short field label, and check for a dated employment or initial assignment record.",()),
    (18,383,"c7a00c31-54b5-56c6-8af3-012831a2d336","probable",I,
     "Bella M. Joseph and Bella Joseph; index, wartime concordance, and institutional, wartime workplace and namesake discovery",
     "A published archival concordance names Bella Joseph in OSS context without the M. initial; it does not document her earlier employer. Namesakes and family links do not establish the identity independently. No assertion from the underlying intelligence records is used as an earlier affiliation.",
     "Verify the M. expansion and inspect a dated personnel or employment document for the same person.",("concordance",)),
    (22,384,"51da91ac-f7c6-5767-b2a2-b4f4ef23d574","probable",I,
     "Julius J. Joseph, J. Julius Joseph and Lieutenant Julius Joseph; OSS index, FBI Vault and independent period workplace discovery",
     "An archival memorandum uses J. Julius Joseph in OSS context. It does not verify the printed First Lieutenant grade, the short protected field, the reversal of given name and initial, or a pre-OSS workplace. Unrelated allegations in the file are not evidence of earlier employment.",
     "Use the signed name, original field and dated service document to connect the name order and establish the last prior workplace.",("fbi",)),
    (29,384,"9852b33f-868a-5053-a1b5-09d86bd383f8","unresolved","requires_archival_review",
     "Claude J. Jounnais and Claude Jounnais; Jounais and Jouannais spelling variants in French and wartime searches",
     "Jounnais and Capt are legible on the original page. Searches on both plausible French variants led to names or works without a corroborating date, middle name or service assignment. The printed grade does not establish a national service or an earlier occupation.",
     "Verify the exact signed surname and identify the service or employer from a dated original appointment; do not assign a nationality from spelling.",()),
)


def ref(tag, **options):
    return dict(source_key=P+tag, **options)


def build():
    index, army, tech, codes = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 383–385",
             locator="Printed p. 237, rows and boxes specified in the individual review"),
        dict(army,key=P+"army",access_date=DATE,
             locator="Pinned ASNEF.FIN.DAT, exact nonshared field comparisons verified in the project extract"),
        dict(tech,key=P+"tech",access_date=DATE,locator="Physical pp. 44–46; Army entry and civilian occupation field definitions"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical pp. 170–175 and 304; original and amended occupation codes"),
        source(P+"finance","https://fraser.stlouisfed.org/files/docs/publications/cfc/cfc_19090501.pdf",
               "Commercial and Financial Chronicle, May 1, 1909","William B. Dana Company","Federal Reserve Bank of St. Louis, FRASER",
               "1909-05-01","Taylor, Auchincloss & Joost entry, held as an identity candidate only",C),
        source(P+"senate","https://fraser.stlouisfed.org/files/docs/publications/sensep/sensep_19340312.pdf#page=183",
               "Stock Exchange Practices, March 12, 1934","U.S. Senate Committee on Banking and Currency","Federal Reserve Bank of St. Louis, FRASER",
               "1934-03-12","PDF images 183–185, named NYSE committee exhibits; earlier identities not assigned",A),
        source(P+"arsof","https://arsof-history.org/articles/v4n1_myitkyina_part_1_page_1.html",
               "A Special Forces Model: Detachment 101 in the Myitkyina Campaign, Part I","Troy J. Sacquety",
               "U.S. Army Special Operations Command History Office",
               None,"Text and note 19; recorded name variants, not evidence of prewar brokerage identity",B),
        source(P+"concordance","https://afghanistan.wilsoncenter.org/sites/default/files/media/documents/article/Vassiliev-Notebooks-and-Venona-Index-Concordance_update-2014-11-01.pdf#page=84",
               "Vassiliev Notebooks and Venona Index-Concordance",None,"Wilson Center",
               "2014-11-01","PDF image 84; shorter Bella Joseph name in OSS context only",C),
        source(P+"fbi","https://vault.fbi.gov/William%20J%20Donovan%20/William%20J%20Donovan%20Part%2002/",
               "William J. Donovan, Part 2","Federal Bureau of Investigation","FBI Records: The Vault",
               None,"Physical images 60 and 71; J. Julius Joseph name order in OSS context only",A),
    ]
    people, attempts, decisions, affiliations, claims = [], [], [], [], []

    def close_case(row, box, pid, identity, status, query, note, step, refs):
        action = f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,research_status=status,
                           next_action=action,manual_review_required=True,archival_review_priority="medium" if identity==H else "high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T08:44:00-05:00",completed_at=DATE+"T08:55:00-05:00",
                             query_text=f"Printed p. 237/{row}, Box {box}: {query}.",query_variant_type="individual_documentary_and_identity_review",
                             outcome="source_reviewed",sources_reviewed=len(refs),
                             research_notes=note+" Consulted: "+", ".join(P+tag for tag in refs)+".",
                             rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))

    for row,box,pid,cid,name,date,code,page,role,note,step in ARMY:
        identity = H if role else "probable"
        close_case(row,box,pid,identity,T if role else I,
                   f"{name}; exact nonshared Army field, code {code}, distinct-name and wartime education or work discovery",
                   note,step,("index","army","tech","codes"))
        decisions.append((cid,"accepted" if role else "probable",note))
        if not role:
            continue
        key = P+f"occupation-{row}"
        timing = ("This is a civilian category recorded on a dated Army entry, not a start date or military duty. "
                  "OSS was already in existence. No evidence dates this person's OSS entry or establishes the civilian category "
                  "as their last civilian status or immediate affiliation before OSS.")
        sentence = f"The Army entry dated {date} records this civilian category: {role}."
        affiliations.append(dict(key=key,person_id=pid,occupation=None if role=="Student" else role,role_title=role,
                                 relationship_type="student" if role=="Student" else "unknown",start_date=date,
                                 date_precision="Single Army-entry observation; not a start date",
                                 pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence=H,
                                 claim_confidence="medium",publication_status="publish_qualified",source_quality=A,research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,
                           claim_type="other_pre_oss_affiliation" if role=="Student" else "occupation",
                           claim_text=sentence,evidence_paraphrase=sentence,identity_match_assessment=note,
                           temporal_assessment=timing,match_notes=note,claim_confidence="medium",source_quality=A,
                           publication_status="publish_qualified",
                           sources=[ref("index",support_type="context_only",locator_override=f"Printed p. 237/{row}, Box {box}"),
                                    ref("army",locator_override=f"Army entry dated {date}; protected field omitted"),
                                    ref("tech",support_type="context_only"),ref("codes",locator_override=f"Physical p. {page}; code {code}")]))

    for row,box,pid,identity,status,query,note,step,refs in HOLDS:
        close_case(row,box,pid,identity,status,query,note,step,("index",*refs))

    return dict(bundle_version=P+"v1",reviewer=REV,sources=[dict(item,access_date=DATE) for item in sources],
                person_updates=people,research_attempts=attempts,affiliations=affiliations,claims=claims),decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as handle:
        writer = csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        for cid, decision, note in decisions:
            writer.writerow(("candidate_match",cid,decision,note,REV,P+"v1"))
