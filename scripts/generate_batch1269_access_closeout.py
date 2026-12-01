"""Audit the remaining failed-source cases in the negative-disposition cohort."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_ARCHIVE_SHA256, ARMY_BULK_MEMBER, ARMY_BULK_RECORDS,
    ARMY_BULK_SHA256, _file_sha256,
)
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

DATE = "2026-12-01"
OUT = ROOT / f"research/evidence-access-closeout_batch-1269_{DATE}.json"
OLD = "no_reliable_result_after_protocol"
REVIEW = "requires_archival_review"
HQ = "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-folder-list.pdf"
NEVADA, NOWAKOWSKI, NOEL = (340,46), (345,31), (343,46)
# Counts in order: agreeing middle initial, absent, different, or not required.
CASES = {
    (324,6): ("Carl W Mitchell",529,6,(5,9,47,0),10,
              "Five Army entries share the first and middle initial pattern; the exact eligible field did not match. None licenses a job assignment.",
              "Identify the first posting, residence at enlistment and signed pre-service work history."),
    (328,16): ("Alfred B Moran",536,3,(0,0,4,0),19,
              "All four literal Army candidates have a different middle initial. The November 1942 Detroit campus notice names John P. Moran Jr., not Alfred.",
              "Compare the appointment branch and signed full name with the Army officer card lead."),
    (331,7): ("Archie G Morrow",540,3,(0,1,0,0),10,
              "The exact eligible Army field did not match; the one name-only entry omits the middle initial. No independent link to the enlisted OSS row.",
              "Find the signed full name, branch, unit and first OSS orders."),
    (339,46): ("James A Nelson",555,3,(63,41,395,0),None,
               "The Army name band has 63 agreeing middle initials. Neither that nor CAF-3 identifies a military branch, namesake or civilian employer.",
               "Request the CAF-3 application and compare its signed name, locality and pre-OSS employer. Keep the two Nelson files in Box 555 separate."),
    (340,15): ("James M Nelson. III",555,3,(18,41,440,0),None,
               "The rendered row places Nelson. III in the surname field. The 18 Army middle-initial candidates were not checked for the suffix; none is linked to this civilian grade.",
               "Request the CAF-2 application; verify the printed III and independent locality and employment. Do not substitute the nearby CAF-3 Nelson."),
    NEVADA: ("Arpad J Nevada",557,3,(1,0,0,0),19,
             "Shattuck yearbooks resolve the garbled Faribault school name in the Marietta biography. The later Bridgeport wording does not identify a distinct employer securely or establish final employment.",
             "Verify the post-Shattuck school, last civilian employment, and date of first OSS appointment in the signed personnel file."),
    (342,23): ("Donald Nicholson",560,3,(0,0,0,29),19,
               "The row gives no middle initial to constrain 29 literal Army candidates. The shorter field was not extended to manufacture an Army match.",
               "Request full name, branch, commission and signed employment history."),
    (342,46): ("Arthur H Nielsen",560,4,(3,1,19,0),11,
               "The rendered index says Pvt, not Pfc. Three Army candidates share the middle-initial pattern; a single-zero comparison produced no hit and is not a proof of branch.",
               "Cross-check the signed name, grade and unit; identify employer on the pre-service questionnaire."),
    NOEL: ("Joseph L Noel",562,5,(4,1,17,0),11,
           "One Army name and machine-padded field agree. A zero was not printed in the OSS field; the two forms have not been independently linked, and there are four middle-initial candidates. No occupation, service chronology or identity merge is accepted.",
           "Compare both original reference fields and check the signed service history and OSS transfer."),
    NOWAKOWSKI: ("Adolph R Nowakowski",564,4,(0,0,2,0),None,
                 "The same BARDSEA group and colleague support identification despite the Army history's spelling Nowalowski. Neither account dates the initial OSS assignment or names a civilian employer.",
                 "Verify first Navy and OSS assignments in Box 564 and compare enlisted Navy records (RG 24) with the joint program war diary. An officer-only card roll is not a substitute for the enlisted file."),
    (347,25): ("Clifford K Odom",568,3,(1,0,3,0),19,
               "The literal Clifford K Army entry records an enlisted grade, without an officer-file bridge. The Senate item examined names Herbert Raymond Odom, not Clifford.",
               "Cross-check the officer appointment and signed service chronology before using the enlisted record."),
    (347,37): ("Cecil f Oelker",569,4,(0,0,1,0),19,
               "The printed lower-case f was visually confirmed. The available Army and 1950 journal leads use E, not F; no contemporaneous bridge justifies spelling correction, an identity merge or an occupation claim.",
               "Verify the literal initial, unit and earlier employer from the signed application and orders."),
    (348,40): ("Daniel G Okeeffe",570,4,(1,0,3,0),19,
               "One of four Army candidates shares the middle initial. His entry in an enlisted grade is not directly connected to the captain's filing; punctuation variants do not resolve rank or chronology.",
               "Compare the officer's signed name, commission and date of transfer before using the earlier Army entry."),
}


def verify_baseline(db, archive):
    audit = audit_dispositions(db,limit=500)
    active = {(r["source_page"],r["source_row_number"]) for r in audit["people"] if r["has_access_failure"]}
    if audit["log_indicators_not_completion"]["people_with_access_failure"] != len(CASES) or active != CASES.keys():
        raise ValueError("The remaining active failed-source cases no longer match the review selection.")
    matches = {(r["page"],r["row"]): r for r in compare(db,archive,324,348,True,True)["rows"]
               if (r["page"],r["row"]) in CASES}
    exact = {(324,6),(331,7)}
    padded = {(342,46), NOEL, NOWAKOWSKI,(347,25),(347,37),(348,40)}
    if matches.keys() != exact | padded:
        raise ValueError("The eligible printed fields changed.")
    for locator, r in matches.items():
        basis = "exact_eight_digit" if locator in exact else "seven_digit_zero_padded_lead"
        if r["shared_identifier"] or r["comparison_basis"] != basis or len(r["matches"]) != (locator == NOEL):
            raise ValueError(f"Recheck the field comparison for {locator}.")
    hit, = matches[NOEL]["matches"]
    if hit["name_alignment"] != "name_agrees" or hit["private_card_context"]["layout"] != "enlistment":
        raise ValueError("Recheck the unconfirmed Noel lead.")
    rows = [((p,r),surname,given,middle) for p,r,surname,given,middle in db.execute(
        """SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial
           FROM source_records WHERE source_page BETWEEN 324 AND 348""") if (p,r) in CASES]
    with archive.open("rb") as handle:
        if _file_sha256(handle) != ARMY_BULK_ARCHIVE_SHA256:
            raise ValueError("Unrecognized Army archive.")
        with ZipFile(handle) as z, z.open(ARMY_BULK_MEMBER) as records:
            counts, total, digest = count_candidate_prefixes(rows, records)
    if total != ARMY_BULK_RECORDS or digest != ARMY_BULK_SHA256 or counts.keys() != CASES.keys():
        raise ValueError("Army scan could not be verified.")
    labels = ("middle_agrees","middle_absent","middle_differs","middle_not_required")
    for locator, counts_seen in counts.items():
        if tuple(counts_seen[label] for label in labels) != CASES[locator][3]:
            raise ValueError(f"Name census changed at {locator}.")


def documented_case(db, prefix, locator):
    if locator == NEVADA:
        yr1931 = source(prefix+"shads31","https://online.fliphtml5.com/ogqeh/lkey/#p=20","The Shad, 1931","Shattuck School",
                        "Shattuck-St. Mary’s yearbook archive","1931","Printed p. 14, viewer image 20, Faculty 1930–31",B)
        yr1932 = source(prefix+"shads32","https://online.fliphtml5.com/ogqeh/wrrn/#p=22","The Shad, 1932","Shattuck School",
                        "Shattuck-St. Mary’s yearbook archive","1932","Printed p. 14, viewer image 22, Faculty 1931–32",B)
        marietta = source(prefix+"marietta","https://pioneers.marietta.edu/honors/hall-of-fame/arpad-jay-nevada/38/kiosk",
                          "Arpad Jay Nevada","Marietta College","Marietta College Athletics",None,
                          "Hall of Fame career note, graduation, Faribault teaching and 1942 military entry",B)
        schools = [
            dict(key=prefix+"shattuck",canonical_name="Shattuck School",historical_name="Shattuck School",
                 organization_type="secondary school",sector="academia_and_research",city="Faribault",
                 state_or_region="Minnesota",country="United States",
                 normalization_notes="Historical name used in the school annuals. The two faculty rosters verify the employer independently of the garbled school name in the retrospective account."),
            dict(key=prefix+"college",canonical_name="Marietta College",historical_name="Marietta College",
                 organization_type="college",sector="academia_and_research",city="Marietta",state_or_region="Ohio",
                 country="United States",normalization_notes="Degree institution; no employment at the college is established by these sources."),
        ]
        timing = ("Faculty years, not dates hired or separated. The later Marietta biography describes two years of teaching and coaching in Faribault after graduation; it does not securely identify the later school or final employer.")
        records = [
            result("shattuck","Shattuck School","Language teacher and athletics faculty","employment","high",B,
                   "Listed in faculty rosters for 1930–31 and 1931–32","documented_prewar",
                   "Shattuck School lists Arpad Jay Navada in Latin, French and athletics in 1930–31, and Arpad Jay Nevada in English and athletics in 1931–32.",
                   timing,("shads31","shads32"),("marietta",),start="1930",end="1932",
                   location=("Faribault","Minnesota","United States"),field="named"),
            result("college","Marietta College","Undergraduate student (A.B.)","student","high",B,
                   "Graduated in 1930; matriculation date not verified","documented_prewar",
                   "Marietta College records his 1930 graduation. Shattuck’s faculty rosters independently name the college with his A.B.",
                   "A degree is not employment. The source places college before the Shattuck appointment and does not establish a paid position at Marietta.",
                   ("marietta",),("shads31","shads32"),end="1930",location=("Marietta","Ohio","United States")),
        ]
        reason = ("The uncommon Arpad J Nevada in the officer index aligns with Arpad Jay Nevada in two independent institutional records. The yearbooks link him to the specific language and athletics role and Marietta A.B. A single literal Army name lead with 1942 entry and an athletics category adds context, but no signed officer linkage or separate Army assignment is accepted.")
        return [yr1931,yr1932,marietta], schools, "high_confidence","documented_prewar_employer_found", \
            ["Arpad Jay Nevada","Arpad Jay Navada"], reason,records
    if locator == NOWAKOWSKI:
        army = source(prefix+"veritas","https://arsof-history.org/articles/pdf/v11n1_skokoski.pdf#page=15",
                      "Skokoski’s Journey: Service in the U.S. Army in World War II","Troy J. Sacquety",
                      "U.S. Army Special Operations Command, Veritas","2015","Vol. 11, no. 1, PDF image 15, endnote 32",B)
        ipn = source(prefix+"ipn","https://przystanekhistoria.pl/download/166/75499/Biuletyn8-92011popr.pdf#page=105",
                     "„Agenci” SOE? Polscy spadochroniarze w okupowanej Europie","Waldemar Grabowski",
                     "Instytut Pamięci Narodowej","2011","Biuletyn IPN 8–9, PDF image 105; U.S. personnel in the BARDSEA context",C)
        navy = dict(supplied_organization(db,"navy","3960fa8e-a551-56cf-8305-b2b9e4961b9d","United States Navy"),
                    key=prefix+"navy")
        reason = ("The Army history spells the name Adolph R. Nowalowski. The Polish archival study spells it Adolph R. Nowakowski and names the same colleague and specific OSS group. The indexed enlisted naval grade provides a separate consistency check; no service file or earlier dates were verified.")
        role = result("navy","U.S. sailors","U.S. Navy enlisted service","military_assignment","medium",B,
                      "Recorded at recruitment into BARDSEA; relevant Navy dates unknown","temporal_relation_uncertain",
                      "A U.S. Army historical journal describes him as a sailor recruited into BARDSEA.",
                      "Recruitment into the joint program need not be his first OSS assignment. No start or end date for his Navy service, immediate pre-OSS affiliation, or civilian employer is established.",
                      ("veritas",),("ipn","index"))
        return [army,ipn],[navy],"high_confidence","needs_temporal_review",None,reason,[role]
    return [],[],"unresolved","needs_identity_review" if locator in {NOEL,(347,25),(347,37),(348,40)} else REVIEW,None,CASES[locator][5],[]


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Follow-up completion cannot precede the start.")
    verify_baseline(db,archive)
    idx,army,tech,_ = official()
    fields = ("sources","organizations","affiliations","claims","person_updates","research_attempts")
    output = dict(bundle_version="b1269-access-closeout-v1",reviewer="Before OSS: alternative-source case review",
                  **{field:[] for field in fields})
    for page in sorted({p for p,_ in CASES}):
        prefix = f"b1269-p{page}-access-"
        targets = {r: c for (p,r), c in CASES.items() if p == page}
        boxes = ", ".join(str(b) for b in sorted({c[1] for c in targets.values()}))
        docs = [
            dict(idx,key=prefix+"index",stable_url=idx["stable_url"]+f"#page={page}",
                 archival_identifier=f"RG 226, Entry A1-224, boxes {boxes}",locator=f"Printed p. {page}; protected fields withheld"),
            dict(army,key=prefix+"army",locator="Pinned name census and limited field comparisons; not a complete service roster"),
            dict(tech,key=prefix+"tech",locator="Images 44–46, enlistment and reserve card structures"),
            source(prefix+"hq",HQ,"OSS personnel folder list and roll notes","National Archives and Records Administration",
                   "National Archives and Records Administration",None,"RG 226, UD-WX1567; finding-aid name ranges only, no individual card inspected",A),
        ]
        optional = {
            (328,16): ("detroit","https://libraries.udmercy.edu/digital_collections/varsity_news_vn/1942-1943/vn_1942-11-18.pdf#page=2",
                       "Varsity News","University of Detroit Libraries","1942-11-18","Image 2, John P. Moran Jr.; rejected namesake"),
            (347,25): ("senate","https://www.govinfo.gov/content/pkg/GPO-CRECB-1942-pt4/pdf/GPO-CRECB-1942-pt4-8.pdf#page=49",
                       "Congressional Record","U.S. Government Publishing Office","1942","Printed p. 4899, Herbert Raymond Odom; rejected namesake"),
            (347,37): ("jci","https://www.jci.org/articles/view/102360","Journal of Clinical Investigation article 102360",
                       "Journal of Clinical Investigation","1950","PDF author byline, Cecil E. Oelker; postwar, different middle initial"),
        }
        cases, orgs = {}, []
        for r,(name,box,prior,count,roll,rejection,follow) in targets.items():
            locator = page,r
            extra_docs, extra_orgs, identity,status,variants,reason,records = documented_case(db,prefix,locator)
            docs.extend(extra_docs)
            orgs.extend(extra_orgs)
            context = ["army","tech","hq"]
            if locator in optional:
                key,url,title,publisher,date,loc = optional[locator]
                docs.append(source(prefix+key,url,title,None,publisher,date,loc,C))
                context.append(key)
            follow = f"Box {box}: {follow}"
            if roll:
                follow += f" Secondary lead only: OSS HQ card finding aid, UD-WX1567, roll {roll}; no individual card verified."
            cases[r] = (name,box,OLD,prior,identity,status,variants,reason,follow,context,records)
        part = assemble(db,started,completed,docs,orgs,cases,prefix=prefix,page=page,reviewer=output["reviewer"])
        for a in part["research_attempts"]:
            r = int(a["key"].rsplit("-",1)[1])
            name,_,_,cnt,_,rejection,_ = targets[r]
            scope = "original index, pinned Army name census and eligible field comparison where applicable, and archival finding aid"
            if (page,r) == NEVADA:
                scope += "; exact and variant full-name searches, Marietta biography and 1931 and 1932 Shattuck faculty rosters"
            elif (page,r) == NOWAKOWSKI:
                scope += "; exact and variant full-name searches and two independent institutional BARDSEA histories"
            if (page,r) in optional:
                scope += "; rejected alternate document"
            a.update(query_text=f"{name}: {scope}.",query_variant_type="source_access_alternative_document_review",
                     rejection_reasons=rejection,
                     research_notes=f"Reviewed {scope}. Name census returned {sum(cnt)} records, not {sum(cnt)} identified people. Past access failures stand; they are not negative evidence.")
        for d in part["sources"]:
            d["access_date"] = DATE
        for field in fields:
            output[field].extend(part[field])
    return output


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args = cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
