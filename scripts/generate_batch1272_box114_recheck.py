"""Review all 13 single-log negative dispositions in Box 114 on page 74."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc

DATE = "2026-12-01"
P = "b1272-box114-"
OUT = ROOT / f"research/evidence-box114-recheck_batch-1272_{DATE}.json"
OLD = "no_reliable_result_after_protocol"
BOX = 114
HQ = "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-folder-list.pdf"
CT = "https://libguides.ctstatelibrary.org/hg/militaryrecords/wwii"
LC = "https://tile.loc.gov/storage-services/service/ll/llglrdppub/2019668534/2019668534.pdf#page=81"
OIAA = "https://www.archives.gov/research/guide-fed-records/groups/229.html"
SMITH = "https://libraries.smith.edu/research-tools/smith-digital-collections/college-publications"
REGISTER = "https://archive.org/details/officialarmyregi1947unit"

# Counts are literal surname and given name followed by agreeing,
# absent and different middle initial; no claim is generated from a count.
CASES = {
    30: ("Alfred F Cavallo",(1,0,1),"confirmed","requires_archival_review",
         "The exact nonshared Army record is dated January 16, 1946. Its residence fields decode to Hartford County, Connecticut, as of that record only. Neither its civilian category nor the postwar residence proves a pre-OSS role or place.",
         "Seek a dated pre-OSS application or posting and signed prior employment. Compare Connecticut State Library service records and Hartford County directories using the 1946 county as a search lead only.",
         ("codes","timeline","ct")),
    31: ("James D Cavanagh",(1,0,16),"unresolved","needs_identity_review",
         "The one agreeing exact-name Army lead is a November 1942 enlisted-reserve record, not an exact protected-field match. The indexed field did not return in the pinned file. Its civilian category and posting are not attributed to the OSS record.",
         "Verify the signed reference, branch and service chronology before using the Army namesake. If the file confirms enlisted Army service, check HQ roll 3 as a finding-aid lead only.",
         ()),
    32: ("John E Cavanagh Jr.",(1,1,20),"unresolved","requires_archival_review",
         "The printed Jr., middle initial E and Capt. were visually confirmed. The enlistment file is not the commissioned Army register. The 1947 register's searchable text has other Cavanagh entries including John T., not an accepted match to John E. Jr.",
         "Compare the signed commission and first posting with the Army officer-card range on HQ roll 16. Preserve Jr. when checking names and do not derive an earlier job from another captain.",
         ("register",)),
    33: ("Denbnis V Cavanaugh",(0,0,0),"unresolved","requires_archival_review",
         "The rendered index prints Denbnis. The literal Army name band is empty; searching the Dennis variant separately found one record with a different or absent middle initial. Neither a padded-field lookup nor the variant documents this identity.",
         "Verify signed given name, middle initial, branch and earlier work. Treat Dennis as a search variant only, not a correction.",
         ()),
    34: ("Florence L Cavanaugh",(0,0,0),"unresolved","requires_archival_review",
         "The visually checked Florence L. form lacks a printed identifying service field. The reviewed exact and variant searches did not connect a named civilian, military member or relative's career to the indexed person.",
         "Use a signed application or appointment to establish full name, role, service status, employment history and start date. Rank and branch are not inferred.",
         ()),
    35: ("Bennett M Cave",(0,0,0),"unresolved","requires_archival_review",
         "The printed Bennett is the given name, with M. as the initial. Literal Army name comparison is empty. Surname-first results and short given-name variants lacked a signed or wartime link.",
         "Check the original given name, middle name, occupation and first assignment before considering shorter or transposed search names.",
         ()),
    36: ("Marion S Cave",(0,0,1),"ambiguous","needs_identity_review",
         "A 1947 Library of Congress legal guide credits Marion Cave of the Office of Inter-American Affairs with translation and editing, and cites a 1945 work by Marion S. Cave from the Research Division's Social and Geographic Section. That documents the candidate's work, not an identity bridge to the OSS filing or the timing of an OSS transfer.",
         "Seek dates and matching details in the signed OSS file. Ask for the 1945 Forest legislation in Ecuador mimeograph and check RG 229 Research Division holdings, central files and project authorizations. Keep the translator and Berkeley botanist evidence out of the public profile pending a link.",
         ("loc","oiaa")),
    37: ("Margaret M Caven",(0,0,0),"unresolved","requires_archival_review",
         "The printed surname and M. initial were verified. The Army name band is empty and the additional civilian and military discovery checks did not distinguish an index match from spelling variants.",
         "Find signed maiden or other documented names, branch or civilian grade, and the prewar work history. Do not choose a differently spelled surname without evidence.",
         ()),
    38: ("Richard C Cavendish",(0,0,1),"unresolved","requires_archival_review",
         "The one literal Army name-prefix hit has a different middle initial. The six-character printed field was not arbitrarily extended. The available directory and British military discovery did not resolve service or nationality.",
         "Verify the original reference form, nationality, branch and first assignment; check the appropriate service register only after identifying the service.",
         ()),
    39: ("Doris Caverly",(0,0,0),"unresolved","requires_archival_review",
         "The index has a full given name and no middle initial or protected field. The empty Army literal band is not evidence against possible civilian or military service. The obituary and directory leads lack an archival or wartime link.",
         "Check the signed name, middle name if any, residence and first work assignment in the original application or personnel correspondence.",
         ()),
    41: ("Katehrine N Cawthon",(0,0,0),"unresolved","requires_archival_review",
         "The rendered given name is Katehrine. The Katherine and Catherine Army name-band checks returned no records. Neither search spelling nor another Cawthon row supplies identity or employment.",
         "Check the signed application or appointment for the exact given name and middle initial, and document work and appointment dates. Preserve the original spelling.",
         ()),
    42: ("Norman N Cawthon",(0,0,0),"unresolved","requires_archival_review",
         "The Army name band is empty. The Field Artillery officer-candidate list gives Stanmore and Woodson A. Cawthon, not Norman N.; Stanmore has a separate row on the same printed page.",
         "Verify Norman's full name, branch, first posting and work history. Do not transfer a neighboring Cawthon entry or use an unrelated officer's record.",
         ("ocs",)),
    46: ("Irene E Cebula",(0,0,0),"ambiguous","needs_identity_review",
         "The printed middle initial is E. Smith class-year material gives a promising later Irene Cebula name, but the public Class Books page covers 1894–1933 only and supplies no evidence of the 1945 student's middle initial or wartime assignment.",
         "Compare the signed OSS application with Smith's 1945 class records, full enrollment name and dates. An alumna class year alone is not a wartime assignment or an employer.",
         ("smith",)),
}


def validate_baseline(db,archive):
    reviewed={r["source_row_number"] for r in audit_dispositions(db,limit=500,single_attempt=True)["people"]
              if (r["source_page"],r["box_number"]) == (74,BOX)}
    if reviewed!=CASES.keys():
        raise ValueError("Recheck the page-74 Box 114 selection.")
    inputs=[r for r in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial
                                    FROM source_records WHERE source_page=74""") if r[0] in CASES]
    checks=compare(db,archive,74,74,True,True)
    fields={r["row"]:r for r in checks["rows"] if r["row"] in CASES}
    if fields.keys()!={30,31,32,33}:
        raise ValueError("The eligible fields changed.")
    for r,i in fields.items():
        if i["comparison_basis"]!=("exact_eight_digit" if r<=31 else "seven_digit_zero_padded_lead") or (
            i["shared_identifier"] or len(i["matches"])!=int(r==30)
        ):
            raise ValueError(f"Recheck the protected field comparison for {r}.")
    hit,=fields[30]["matches"]
    if (hit["name_alignment"],hit["army_entry_date_code"],hit["private_card_context"]["layout"])!=(
        "name_agrees","160146","enlistment"
    ):
        raise ValueError("Recheck Cavallo's post-OSS Army entry.")
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as payload:
        counts,total,digest=count_candidate_prefixes(
            inputs+[("dennis","Cavanaugh","Dennis","V"),("katherine","Cawthon","Katherine","N"),
                    ("catherine","Cawthon","Catherine","N")],payload)
    if (total,digest)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256):
        raise ValueError("Army name comparison could not be verified.")
    for r in CASES:
        if tuple(counts[r][f"middle_{t}"] for t in ("agrees","absent","differs"))!=CASES[r][1]:
            raise ValueError(f"Recheck the literal name band for row {r}.")
    if (sum(counts["dennis"].values()),counts["dennis"]["middle_agrees"],
        sum(counts["katherine"].values()),sum(counts["catherine"].values()))!=(1,0,0,0):
        raise ValueError("A variant-name candidate set changed.")


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End time precedes review start.")
    validate_baseline(db,archive)
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,74,30,BOX),locator="Printed p. 74, rows 30–39, 41–42 and 46; names visually checked, protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned name bands and protected fields; sole accepted return is dated 1946"),
        dict(tech,key=P+"tech",locator="Images 44–46; dated entry and separate reserve layout"),
        dict(codes,key=P+"codes",locator="PDF image 8, Code 72, state/county table for Connecticut; Hartford County is only a 1946 search lead"),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",None,
               "Fall 1945 dissolution of OSS; not a first posting for Cavallo",A),
        source(P+"ct",CT,"Military Records: World War II","Connecticut State Library","Connecticut State Library",None,
               "State military service indexes and collections; routing only, no individual file inspected",B),
        source(P+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services","National Archives and Records Administration",None,
               "UD-WX1567, Box 100; PDF images 2–3; roll 3 enlisted range and roll 16 beginning officer range",A),
        source(P+"register",REGISTER,"Official Army Register, 1947","Adjutant General's Department",
               "Internet Archive (digitized U.S. Army register)","1947","Searchable text for Cavanagh; different initial, no accepted match",A),
        source(P+"loc",LC,"A Guide to the Law and Legal Literature of Ecuador","Helen L. Clagett","Library of Congress","1947",
               "Printed p. 67, land legislation and note 70 (visually checked); 1945 translation, Research Division, Social and Geographic Section",A),
        source(P+"oiaa",OIAA,"Records of the Office of Inter-American Affairs",None,"National Archives and Records Administration",None,
               "Record Group 229, sections 229.2 and 229.4.3, central files, projects, and Research Division publications; finding aid only",A),
        source(P+"smith",SMITH,"College Publications","Smith College Libraries","Smith College Libraries",None,
               "Digitized Class Books cover 1894–1933; 1945 class and wartime identity require separate records",B),
        source(P+"ocs","https://artilleryocshistory.org/uploads/1/4/5/9/145902858/ocs_master_alpha_list__1941-73__updated_8-5-2025a.pdf#page=148",
               "Field Artillery OCS Alphabetical Graduate List 1941–1973","Field Artillery OCS Alumni Chapter",
               "Field Artillery OCS Alumni Chapter","2025","PDF image 148, Stanmore and Woodson A. Cawthon; not Norman N.",C),
    ]
    cases={r:(name,BOX,OLD,1,identity,status,None,review,f"Box {BOX}: {follow}",("army","tech","hq",*context),[])
           for r,(name,_,identity,status,review,follow,context) in CASES.items()}
    out=assemble(db,started,completed,docs,[],cases,page=74,prefix=P,
                 reviewer="Before OSS: Box 114 source and earlier-career review")
    for d in out["sources"]:
        d["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        name,counts,_,_,review,_,context=CASES[r]
        scope="rendered index, pinned Army name band and eligible references, and case-specific exact and variant searches"
        if context:
            scope+="; inspected the cited alternate sources or finding aids"
        a.update(query_text=f"{name}: {scope}.",query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Reviewed {scope}. Literal Army surname/given-name band: {sum(counts)} records, not identified people.",
                 rejection_reasons=review)
    return out


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
