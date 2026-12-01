"""Close page 266 with the Lanterman interview and documented archival referrals."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1176-p266-close-"
OUT = ROOT / "research/evidence-page266-closeout_batch-1176_2026-11-30.json"
I, R, X = "needs_identity_review", "requires_archival_review", "conflicting_sources"
INTERVIEW = "https://collections.digitalmaryland.org/digital/api/collection/saac/id/45724/download"

# Literal first/last-name census: all hits, then hits agreeing with the printed middle.
# For uninitialized names the second count is zero, not a negative middle comparison.
HELD = {
    7: ("Vincent J Laperuto",432,(1,1),X,"Vincent J. and Vincenzo Laperuto, OSS, Army, shoemaking, civilian trade",
        "A May 1944 OSS board interview matches the name and sergeant grade. The visible text of the two archival publications disagrees on one position of the protected field, and the exact Army probe returned no card. The report describes a shoemaker, Army entry in October 1942, Medical Corps basic training and subsequent OSS recruitment. Do not establish those facts for the index entity before resolving the field. The scan download returned HTTP 403, so it could not independently settle whether the report text was transcribed correctly.",
        "Compare the original personnel folder against the May 1944 signed hearing record. Confirm the complete service field and dated prior work; the report names no shoemaking employer.",("laperuto",)),
    8: ("Jerry Lapid",432,(0,0),R,"Jerry Lapid, Jerry Lyapid, OSS and Camp Ritchie, immigration and earlier occupation",
        "The NPS history identifies Jerry Lapid in a July 1942 photo with OSS personnel at Chopawamsic; an official NSA annotation independently identifies Jerry Lapid at Camp Ritchie in context of a May 1943 intercept. Neither proves the Army enrolment date or an assignment preceding OSS. The exact Army comparison and literal census returned no cards. The intercept's transliterated name is an archival cross-reference only.",
        "Verify the first posting, the dates of Army and OSS service, and any signed civilian occupation. Do not place the 1943 Ritchie reference before July 1942.",("lapid-nps","lapid-nsa")),
    12: ("Gerald G Laplante",432,(0,0),X,"Gerald G. Laplante and Gerald G. La Plante, technician fifth grade, Canadian and U.S. service lists",
         "The one padded comparison is comparison-only and carries a substantively different name; it is not used for this row's enlistment or work history. The literal census has no return. Regional veteran lists returned other LaPlante names, not corroboration for this printed row.",
         "Read the original protected field and full middle name, confirm jurisdiction and verify any Army work statement before choosing a namesake.",()),
    15: ("Gabriel Lapromboise",427,(0,0),I,"Gabriel Lapromboise, La Promboise, Lafromboise and La Framboise; wartime service and work",
         "The exact field had no pinned Army comparison and there is no literal Army name. A Canadian veterans roll's Gabriel David Laplante is a different printed surname without evidence of a variant link. It supplies neither nationality nor occupation for this person.",
         "Use the printed Box 427 (not the neighboring 432) to verify the original surname, full given name, field type and prior work.",("lapromboise-roll",)),
    17: ("Beulah Larikin",433,(0,0),R,"Beulah Larikin, Beulah Larkin and Larrikin; civil-service and occupation searches",
         "The PDF prints Larikin. The literal census has no result and period searches on Larkin and other variants do not independently tie another spelling to the CAF-11 personnel record. A similar spelling is not an identity correction.",
         "Check the signed civilian appointment for spelling, original professional grade and previous work, including any documented former name.",()),
    19: ("George E Larison",433,(3,2),I,"George E. Larison, Larison/Larrison, lieutenant and local government appointment",
         "Two of three literal Army candidates agree on E.; the short protected field cannot be compared in the ordinary corpus. A Teaneck municipal report names an exact-initial candidate in 1956, but neither wartime identity nor pre-OSS employment follows from it. Newspaper columns with tokens from different names were not used.",
         "Obtain the original commission and middle name, verify the Army field type, and ask for the first military assignment and dated civilian job.",("larison-town",)),
    25: ("James R Larosee Jr.",433,(0,0),I,"James R. LaRosee Jr., La Rosee, Larose and La Rosée; Navy radio and city directory",
         "The shortened Army comparison and literal census are negative; these do not test naval records. The Waltham annual listing names an unqualified James R., and another Massachusetts military index has a different given name. Neither proves the Junior filing. Preserve RMIC as printed pending the original record.",
         "Check the original naval-grade notation, radio assignment and first OSS duty, then look up civilian employment for the corroborated Junior.",("larosee-directory",)),
    27: ("Evelyn Larsen",433,(2,0),I,"Evelyn Larsen, Evelyn Larson, wartime civilian files; compare but do not merge Evelyn H. Larsen",
         "There are two literal Army names, with no middle required for this row. The adjacent Evelyn H. filing shares a box and bare name, but supplies neither a merge decision nor an independent employer. Variant and directory hits lack a signed wartime bridge.",
         "Compare the two complete Box 433 dockets, original middle names, signatures and appointments. Preserve the uninitialized profile.",()),
    28: ("Evelyn H Larsen",433,(2,0),I,"Evelyn H. Larsen, Evelyn H. Larson, federal civilian work, period directories",
         "Both literal Army candidates disagree on H. The contiguous uninitialized Evelyn Larsen listing does not confirm this filing. Wider directory hits leave the actual civilian appointment and earlier employer unresolved.",
         "Compare the complete CAF-6 application with the separate Evelyn Larsen filing and verify the full H. and prior employment.",()),
    30: ("Gerald E Larsen",433,(6,1),I,"Gerald E. Larsen, Gerald E. Larson, major; military rosters and prior work",
         "The seven-digit comparison is negative. One of six exact first/last Army names carries E. Search returns also include Larsen/Larson variants and adjacent names on military rosters, without corroboration for the indexed major.",
         "Confirm commission and branch, full middle name and earliest wartime duty in the original appointment series.",()),
    34: ("Leif A Larsen",433,(3,1),I,"Leif A. Larsen, Leif Andreas Larsen, Leif A. Larson, Norwegian naval and merchant archives",
         "One of three literal Army names agrees on A. An institutional Norwegian account documents Leif Andreas Larsen's Norwegian naval service. The unnumbered OSS row provides no independent link to him; names from the Norwegian archive and the Army corpus are alternatives, not alternatives adjudicated by fame.",
         "Recover full name, nationality or branch if recorded, and the nature of the OSS association before attaching a Norwegian career or maritime job.",("leif-norway",)),
    35: ("Menning Larsen",433,(0,0),I,"Menning Larsen, Henning Larsen as a search-only variant; P-6 appointments and civilian work",
         "The PDF reads Menning, and the literal Army census is empty. Searches on Henning retrieve people with a different given name but no original evidence for changing the printed name or attaching an employer.",
         "Check the written signature, original grade and prior occupation or dated employer. Record a variant only once documented.",()),
    36: ("Ole S Larsen",433,(2,0),I,"Ole S. Larsen, Ole S. Larson, U.S. enlistment and Norwegian occupational searches",
         "Exact Army field comparison found no match and both literal Army names disagree on S. Later genealogical results and similar names in Norwegian trade publications do not corroborate the indexed private.",
         "Identify full S. and the service branch and field first; then search the documented place for dated civilian employment.",()),
    38: ("Vernon E Larsen",433,(7,0),I,"Vernon E. Larsen, Vernon E. Larson and civilian wartime appointments",
         "All seven literal Army names disagree on the middle portion. Bare-name and S. or L. family-history leads lack the exact middle and civilian OSS bridge. Source hits are not evidence of a prior military role.",
         "Read the original civilian recruiting papers for full E., locality and signed employment history before evaluating the alternatives.",()),
    39: ("William F Larsen",433,(41,1),I,"William F. Larsen, William F. Larson; separate near-name officer rows and wartime assignments",
         "The shortened field has no hit and only one of 41 literal Army names agrees on F. The possible-duplicate William F. Larson entry is not identifying evidence for the captain or evidence of an earlier assignment. Surname and officer grade alone are insufficient.",
         "Compare the Larsen and Larson folders and original commission documentation, verify spelling and field type, and verify any prior employer separately.",()),
    40: ("Adelia A Larson",434,(0,0),R,"Adelia A. Larson, Adelia A. Larsen, period directories and civilian government work",
         "No literal Army card. Directory and newspaper searches do not give two independent markers tying an exact initialized identity to this unnumbered CAF-4 appointment. No trade or employer is assigned.",
         "Inspect the signed civilian application for full A., first workplace and dates of previous work.",()),
    41: ("Charles E Larson",434,(52,7),I,"Charles E. Larson, Charles E. Larsen, Army PFC rosters and earlier civilian occupation",
         "There is no exact Army field match, while seven of 52 literal names agree on E. An Oregon same-name obituary does not have an independent tie to the indexed private first class; the field-artillery roster surfaced a different given name. Neither supplies a pre-OSS job.",
         "Match the protected field, full middle name and unit on the original record before using a civilian directory.",("charles-oregon",)),
    43: ("Florence C Larson",434,(0,0),R,"Florence C. Larson, Florence C. Larsen, wartime clerical and personnel records",
         "There is no literal Army name. Directory and wartime newspaper searches did not corroborate a full initialized name with the CAF-5 filing. No employer can be assigned from a repeated given name.",
         "Find the original CAF-5 appointment, full C., first work locality and independent previous-work documentation.",()),
    44: ("Harold P Larson",434,(70,1),R,"Harold P. Larson, Army Infantry major, OSS Special Orders No. 9, earlier military appointment",
         "OSS Special Orders No. 9 agree on full initialized name, major grade and the entire numeric part of the protected field, with a separately printed officer prefix. This identifies the Army Infantry major in May 1945, not the date he entered that branch or a pre-OSS appointment. A same-name 1960 Army news item describes a man entering the Army in 1958; it is not used for this wartime identity.",
         "Request the earlier commission, branch assignment and OSS transfer order, then verify any civilian job before military service.",("harold-oss","harold-late")),
    45: ("Helen H Larson",434,(3,0),I,"Helen H. Larson, Helen H. Larsen; civilian wartime jobs and local directories",
         "All three literal Army names differ on the middle portion. Other Helen Larson appearances and newspaper lines for different families are not linked to the unnumbered administrative-grade record.",
         "Inspect the original application for full H., any documented previous surname and earliest dated employment.",()),
    46: ("James C Larson",434,(56,1),I,"James C. Larson, James C. Larsen, first lieutenant, Army and Air Forces service and earlier work",
         "One of 56 literal Army names agrees on C. The six-digit field is outside the ordinary comparison and incomplete lieutenant records with no matching field are not sufficient. A James or John initial match by itself cannot select a service history.",
         "Verify the full C., original field label and branch, and check the dated transfer and signed prior-employment record.",()),
}


def build(db,comparison,census,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pin,266):
        raise ValueError("Use the pinned page 266 comparison and literal census.")
    rows={e["row"]:e for e in comparison["rows"] if e["page"]==266}
    for r in (7,8,12,15,25,30,36,39,41):
        item=rows[r]
        basis="seven_digit_zero_padded_lead" if r in (12,25,30,39) else "exact_eight_digit"
        hit=item["matches"]
        if (item["comparison_basis"],item["shared_identifier"],len(hit))!=(basis,False,int(r==12)):
            raise ValueError(f"Recheck bounded comparison at 266/{r}.")
        if hit and (hit[0]["name_alignment"],hit[0]["name_conflict_class"])!=("name_conflict","substantive_name_difference"):
            raise ValueError("Recheck the distinct names on the shortened 266/12 comparison.")
    remaining=db.execute("""
        SELECT s.source_row_number FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=266 AND p.research_status='not_started'
    """).fetchall()
    if {r for (r,) in remaining}!={2,*HELD}:
        raise ValueError("Recheck full unreviewed cohort.")
    for group in ("p266-evelyn-larsen-b619","p266-p267-william-f-larsen-larson-b619"):
        if db.execute("SELECT count(DISTINCT person_id) FROM person_entities WHERE possible_duplicate_group=?",
                      (group,)).fetchone()[0]!=2:
            raise ValueError(f"Recheck separate possible duplicates: {group}.")
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=266",
             archival_identifier="RG 226, Entry A1-224, Boxes 427 and 432–434",
             locator="Printed p. 266; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned bounded number and literal name checks; exclusions are not no-result searches"),
        dict(source(P+"lanter-meade",INTERVIEW+"#page=20","Jack Lanterman interview: Office of Strategic Services",
                    "Jack Lanterman; interviewed by Ian Decker","St. Andrew’s Episcopal School / Digital Maryland","2013-12-21",
                    "Interview transcript, PDF images 19–20, assignment at Fort Meade and notice to report to Washington",B),
             archival_identifier="Digital Maryland saac/45724, American Century Oral History Project"),
        dict(source(P+"lanter-early",INTERVIEW+"#page=18","Jack Lanterman interview: Office of Strategic Services",
                    "Jack Lanterman; interviewed by Ian Decker","St. Andrew’s Episcopal School / Digital Maryland","2013-12-21",
                    "Interview transcript, PDF images 18–19; Citizens’ Military Training Camps, Fort Monroe and reserve commission",B),
             archival_identifier="Digital Maryland saac/45724, American Century Oral History Project"),
        source(P+"lanter-congress","https://www.govinfo.gov/content/pkg/GPO-CRECB-1946-pt6/pdf/GPO-CRECB-1946-pt6-12-1.pdf#page=101",
               "Congressional Record: Senate executive nominations","United States Senate","U.S. Government Publishing Office","1946",
               "Printed p. 7701, Jack V. Lanterman, Coast Artillery Corps; number not resolved",A),
        dict(source(P+"laperuto","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=32",
                    "OSS board proceedings, Pozzuoli session","Office of Strategic Services","Hoover Institution Library & Archives","1944-05-09",
                    "PDF image 32, item XIII; indexed identity unresolved because the printed number comparison disagrees",A),
             archival_identifier="HIA-GOODFELLOW-4-A-9-9-9"),
        source(P+"lapid-nps","https://www.ossreborn.com/files/OSS%20Training%20Areas%20in%20the%20National%20Parks%20Chambers.pdf#page=160",
               "OSS Training in the National Parks and Service Abroad in World War II","John Whiteclay Chambers II",
               "U.S. National Park Service; digital reading copy","2008",
               "Chapter 5, printed p. 149, note 37; identifies Jerry Lapid in a July 1942 photograph",C),
        source(P+"lapid-nsa","https://www.nsa.gov/portals/75/documents/news-features/declassified-documents/venona/dated/1943/26may_military_intel_tng.pdf#page=4",
               "VENONA: Military Intelligence Training, 26 May 1943","National Security Agency","National Security Agency","1943-05-26",
               "PDF image 4, note xv provides name and Camp Ritchie context; source does not resolve first duty or civilian occupation",A),
        source(P+"lapromboise-roll","https://vcn.bc.ca/~avt/LtoZ.htm","Aboriginal Veterans Tribute: L to Z",None,
               "Vancouver Community Network / Aboriginal Veterans Tribute",None,
               "Gabriel David Laplante entry: different printed surname; context only",C),
        source(P+"larison-town","https://archive.teanecklibrary.org/managersreports/1956.pdf#page=2",
               "Township of Teaneck manager’s report, 1956",None,"Township of Teaneck / Teaneck Public Library","1956",
               "PDF image 2 names George E. Larison; late same-name mention without a wartime connection",A),
        source(P+"larosee-directory","https://ldsgenealogy.com/books3/walthamannuallis1930walt.pdf#page=22",
               "Waltham annual listing, 1930",None,"Waltham directory, digital reading copy","1930",
               "Printed p. 18, James R. LaRosee, no corroborated suffix or Navy appointment",C),
        source(P+"leif-norway","https://snl.no/Leif_Andreas_Larsen","Leif Andreas Larsen",None,
               "Store norske leksikon",None,"Early military service and Shetland account; unverified as the OSS filer",B),
        source(P+"charles-oregon","https://oregonnews.uoregon.edu/lccn/2024240281/1963-02-07/ed-1/seq-2.pdf#page=1",
               "Charles E. Larson obituary",None,"Historic Oregon Newspapers","1963-02-07",
               "Same-name Bull Run obituary, without verified link to the indexed PFC",C),
        dict(source(P+"harold-oss","https://www.archives.gov/files/research/jfk/releases/2018/104-10165-10121.pdf#page=7",
                    "Office of Strategic Services Special Orders No. 9","Office of Strategic Services",
                    "National Archives, JFK Assassination Records Collection","1945-05-09",
                    "PDF image 7, name, grade, Infantry branch and matching protected field; contemporaneous OSS service only",A),
             archival_identifier="104-10165-10121"),
        source(P+"harold-late","https://manchesterhistory.org/News/Manchester%20Evening%20Hearld_1960-03-08.pdf#page=8",
               "Manchester Evening Herald military news briefs",None,"Manchester Evening Herald / Manchester Historical Society",
               "1960-03-08","PDF image 8, later namesake reported entering the Army in 1958; not evidence for the wartime major",C),
    ]
    orgs=[
        dict(supplied_organization(db,"coast","991cf5cd-e4da-5c68-8028-f4f57adb2086","United States Army Coast Artillery Corps"),key=P+"coast"),
        dict(key=P+"fort-meade",canonical_name="Fort George G. Meade (U.S. Army)",historical_name="Fort Meade",
             aliases=["Fort Meade"],organization_type="U.S. Army installation",sector="military",state_or_region="Maryland",
             country="United States",normalization_notes="The Army post where Lanterman received instructions; the source does not identify a battalion number."),
    ]
    cases={}
    for r,(name,box,expect,status,_,reason,action,refs) in HELD.items():
        count=census["counts_by_printed_row"][str(r)]
        if (sum(count.values()),count.get("middle_agrees",0))!=expect:
            raise ValueError(f"Recheck literal census at 266/{r}.")
        identity={7:"conflicting",8:"high_confidence",12:"conflicting",44:"confirmed"}.get(r,"ambiguous" if status==I else "unresolved")
        cases[r]=(name,box,"not_started",0,identity,status,None,reason,f"Box {box}: {action}",("army",*refs),[])
    cases[2]=("Jack V Lanterman",432,"not_started",0,"high_confidence","completed",None,
        "Lanterman’s interview explicitly recounts joining OSS as a major, matching the unusual name and indexed grade. The 1946 Senate nomination independently lists Jack V. Lanterman in the Coast Artillery Corps, consistent with the interview’s earlier coastal-artillery training. The Senate entry's number was not used as a match.",
        "Box 432: confirm the Fort Meade posting, precise transfer date and battalion from original orders, and investigate any previously held civilian job.",
        ("lanter-congress",),[
            result("fort-meade","Fort Meade","U.S. Army officer","military_assignment","high",B,
                   "Immediately before reporting to OSS in Washington; order date not established","explicit_immediate",
                   "In his oral history, Jack Lanterman recalls receiving notice of his new assignment while serving at Fort Meade, then reporting to OSS in Washington.",
                   "The immediate sequence comes from the participant’s own testimony; no dated transfer order or battalion designation was located.",
                   ("lanter-meade",),("lanter-congress",),immediate=True,location=(None,"Maryland","United States")),
            result("coast","sea coast artillery","Coast artillery trainee and later Army Reserve second lieutenant","military_assignment","high",B,
                   "Three summers at Fort Monroe before the reserve commission; dates uncertain","documented_prewar",
                   "Lanterman recalls three summers of coast-artillery training at Fort Monroe and a subsequent commission in the Army Reserve.",
                   "The interview attests to the training and reserve commission. The later Senate nomination corroborates the branch, not the original commission date. No civilian employer is implied.",
                   ("lanter-early",),("lanter-congress",),location=(None,"Virginia","United States")),
        ])
    bundle=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=266,
                    reviewer="Before OSS: firsthand recruitment account, official service context and individual archival referrals")
    urls={d["key"][len(P):]:d["stable_url"] for d in docs}
    for attempt in bundle["research_attempts"]:
        r=int(attempt["key"].rsplit("-",1)[1])
        if r in HELD:
            query,reason=HELD[r][4:6]
            attempt.update(query_text=f"Printed p. 266/{r}: {query}; index, bounded Army context and archival or occupational discovery.",
                           query_variant_type="archival_research_and_disambiguation",rejection_reasons=reason)
        context=[urls[k] for k in cases[r][9] if k!="army"]
        if context:
            attempt["research_notes"]+=" Reviewed context: "+"; ".join(context)+"."
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
