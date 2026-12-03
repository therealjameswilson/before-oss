"""Produce the reviewed Box 547 evidence bundle without storing protected fields."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import re
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, historical_entry_date,
)
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, HQ, IDENTITY, OCCUPATION, TEMPORAL, Case, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1281_box542_recheck import OLD

DATE = "2026-12-02"
BOX = 547
OUT = ROOT / f"research/evidence-box547-recheck_batch-1286_{DATE}.json"
REGISTER = "https://archive.org/details/officialarmyregi1945unit"
DIRECTORY = "https://dlg.usg.edu/record/zgw_americus-cd_zgw-acd-1916-17"
LOCATION = "230/86/37/04"

CASES = {
    (335,24): Case("Helen J Murray",(0,0,5),"unresolved",ARCHIVE,
        "The render shows J and Caf-5. All five Army name-band records give a different middle initial. Clerk or stenographer namesakes do not independently identify this filing.",
        "Request signed full name, alternate surname if recorded, appointment and earlier work."),
    (335,28): Case("John W Murray",(45,30,503),"ambiguous",IDENTITY,
        "Forty-five literal Army entries agree on W and thirty omit an initial. The seven-digit comparison-only search returned no hit. The adjacent T/Sgt John M. Murray is a different filing.",
        "Use the signed full middle name, full reference and appointment or military orders; do not substitute the adjacent John M.",("hq",)),
    (335,29): Case("Joseph L Murray",(10,13,191),"ambiguous",IDENTITY,
        "Ten Army records agree on L, thirteen omit a middle initial and 191 differ. The original has no rank or protected reference. No independently matched work record selects one of them.",
        "Find the signed middle name, earliest dated appointment or unit and prior work before checking any of the candidates.",("hq",)),
    (335,31): Case("Olga Murray",(0,0,0),"unresolved",ARCHIVE,
        "Caf-7 is a civilian grade, not a job. The Army literal band is empty. Work by a later lawyer of the same name does not establish the identity or an earlier job for this filing.",
        "Request the signed prewar name and federal appointment or predecessor work; keep the later biography separate."),
    (335,32): Case("Robert M Murray",(14,17,317),"ambiguous",IDENTITY,
        "The printed Maj grade is clear. The six-digit field is outside the eligible enlistment comparison. No verified name-and-reference bridge was found in the searchable 1945 register. Fourteen same-initial Army records do not establish the major's earlier service.",
        "Get the signed commission, branch and first unit. If Army, check the OSS HQ Army officer card range before attaching earlier work.",("register","hq")),
    (335,35): Case("Sherwood C Murray",(2,0,1),"ambiguous",IDENTITY,
        "The rendered initial is C and the grade is Sgt. The exact eligible field has no hit. Two Army records agree on the name and initial, but cannot be assigned to the filing by that alone.",
        "Compare signed reference and middle name with the HQ enlisted card, then identify an earlier unit or civilian employer.",("hq",)),
    (335,36): Case("William S Murray",(13,18,458),"ambiguous",IDENTITY,
        "The original gives Lt and the incomplete note 'possibly'. The six-digit field is outside the enlistment comparison, and no commission bridge was verified in the searchable 1945 register.",
        "Read the rest of the index note on the original filing, obtain signed branch and commission or duty orders, and then check the predecessor.",("register","hq")),
    (335,37): Case("Rubye Murrell",(0,0,0),"unresolved",ARCHIVE,
        "The index gives Rubye, not Ruby, and Caf-2. The literal Army band is empty. Exact-name and variant civil-service and period leads did not identify the index filing or its preceding employer.",
        "Use the civilian appointment to establish signed name and prior employer. Do not add Ruby as a documented name variant."),
    (336,7): Case("Lawrence Muurphy",(0,0,0),"unresolved",ARCHIVE,
        "The render reads Muurphy, and the protected field has printed letters. Neither the literal Army band nor Lawrence Murphy wartime variants provided a filing bridge. An unprefixed numeric comparison is not appropriate.",
        "Read the signed spelling, reference and its date, appointment or service branch and prior work. Do not drop the printed prefix.",("hq",)),
}

# Indexed name, name band, entry date code, civilian code, manual image/label, card layout.
CARDS = {
    12: ("Joseph Murphy",(485,0,0),"161243","992",304,"Student","enlistment"),
    13: ("Rex R Murphy",(1,0,2),"111242","783",175,"Mechanic or repair worker, not elsewhere classified","enlisted_reserve_corps"),
    14: ("Thomas R Murphy",(23,25,436),"170643","137",171,"Stenographer or typist","enlistment"),
    16: ("Warren G Murphy",(4,0,17),"180842","497",174,"Electrician","enlisted_reserve_corps"),
    21: ("Emmett L Murray",(1,0,3),"140743","118",171,"General industry clerk","enlistment"),
    23: ("Harry A Murray",(3,7,47),"090643","992",304,"Student","enlistment"),
    26: ("James W Murray",(42,27,491),"110343","630",173,"Lumber worker, raftsman, or woodcutter","enlistment"),
    27: ("John M Murray",(24,30,524),"160542","134",171,"Shipping or receiving clerk","enlistment"),
    33: ("Robert A Murray",(18,17,313),"201042","993",None,None,"enlistment"),
    34: ("Shady Murray",(1,0,0),"240740","999",None,None,"enlistment"),
}
EARLIER_ARMY = {27,34}


def validate_baseline(db,archive):
    selected={(r["source_page"],r["source_row_number"]) for r in
              audit_dispositions(db,limit=500,single_attempt=True)["people"] if r["box_number"]==BOX}
    exact={(335,r) for r in CARDS}
    if selected!=CASES.keys()|exact:
        raise ValueError("The original one-log Box 547 selection changed.")
    fields={(r["page"],r["row"]):r for r in compare(db,archive,335,336,True,True)["rows"]
            if (r["page"],r["row"]) in selected}
    if fields.keys()!=exact|{(335,28),(335,35)}:
        raise ValueError("Recheck the eligible Army fields.")
    for k,f in fields.items():
        basis="seven_digit_zero_padded_lead" if k==(335,28) else "exact_eight_digit"
        hits=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
              for m in f["matches"]]
        expected=[("name_agrees",*CARDS[k[1]][2:4],CARDS[k[1]][-1])] if k in exact else []
        if f["shared_identifier"] or f["comparison_basis"]!=basis or hits!=expected:
            raise ValueError(f"Recheck the protected Army comparison at {k}.")
    names=[]
    for p,r,l,f,m,loc,serial,note in db.execute("""SELECT source_page,source_row_number,last_name,first_name,
        middle_name_or_initial,archive_location,serial_number_raw,notes_raw FROM source_records WHERE box_number=?""",(BOX,)):
        k=p,r
        if k not in selected:
            continue
        if loc!=LOCATION or (k==(335,36) and note!="possibly"):
            raise ValueError(f"Recheck the printed location or note at {k}.")
        if k==(336,7) and (l!="Muurphy" or not re.fullmatch(r"RA [0-9]{7}",serial or "")):
            raise ValueError("Recheck Muurphy's literal spelling and printed field format.")
        names.append((k,l,f,m))
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as f:
        bands,n,sha=count_candidate_prefixes(names,f)
    if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=selected:
        raise ValueError("Recheck the pinned Army payload or selected name bands.")
    for k,c in bands.items():
        expected=CARDS[k[1]][1] if k in exact else CASES[k].counts
        if (c["middle_agrees"]+c["middle_not_required"],c["middle_absent"],c["middle_differs"])!=expected:
            raise ValueError(f"Recheck the literal Army name band at {k}.")


def page_bundle(db,page,started,completed):
    p=f"b1286-p{page}-"
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,p,page,12 if page==335 else 7,BOX),locator=f"Printed p. {page}, selected Box 547 fields"),
        dict(army,key=p+"army",locator="Pinned 9,200,232-record extract; Box 547 protected and literal-name comparisons"),
        source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives and Records Administration",None,"Box 100; service and surname card ranges, not individual inspection",A),
    ]
    cases={r:(c.name,BOX,OLD,1,c.identity,c.status,None,c.assessment,f"Box {BOX}: {c.follow}",("army",*c.refs),[])
           for (pg,r),c in CASES.items() if pg==page}
    orgs=[]
    if page==335:
        docs.extend([
            dict(tech,key=p+"tech",locator="Reference copy, PDF images 44–46; enlistment and Enlisted Reserve Corps layouts"),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",
                   None,"Institutional benchmarks: COI July 1941 and OSS June 13, 1942",A),
            source(p+"register",REGISTER,"Official Army Register for 1945","Adjutant General, U.S. War Department",
                   "Government Printing Office (Internet Archive scan)","1945","Searchable text; no confirmed name-and-reference bridge for the two officers",A),
            source(p+"directory",DIRECTORY,"Americus City Directory, 1916–17","R. L. Polk & Co.",
                   "Digital Library of Georgia","1916","Printed p. 154, different-generation Emmett L. Murray namesake",B),
        ])
        for img in sorted({card[4] for card in CARDS.values() if card[4]}):
            docs.append(dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                             locator=f"PDF physical image {img}, visually checked historic category"))
        orgs=[existing_org(db,p+"army-org",ARMY_ID)]
        for r,(name,_,entry,code,img,label,layout) in CARDS.items():
            day=historical_entry_date(entry)
            reserve=layout=="enlisted_reserve_corps"
            card="Enlisted Reserve Corps card" if reserve else "Army enlistment card"
            note=f"The indexed name and nonshared eight-digit reference agree with the {day} {card}."
            context=["army","tech","timeline"]
            roles=[]
            variants=None
            if r in (12,26):
                variants=["Joseph E Murphy"] if r==12 else ["James W Murray Jr"]
                note+=f" The matched card supplies the documented variant {variants[0]}."
            if r==21:
                note+=" The 1916–17 Americus directory lists an established same-name adult, not a credible match for this Army entry's generation."
                context.append("directory")
            if r in EARLIER_ARMY:
                roles.append(result("army-org","United States Army","Army enlistment","military_assignment","high",A,
                    f"Enlistment recorded {day}","documented_prewar",
                    f"The U.S. Army enlistment extract records {name}'s enlistment on {day}; the name and protected reference match the index.",
                    ("The entry predates both COI and OSS." if r==34 else
                     "The entry predates the formal establishment of OSS, but not the creation of COI.")+
                    " This records Army enlistment, not a predecessor unit, a continuous posting, or a direct transfer into OSS.",
                    ("army",),("tech","timeline"),start=day))
            if label:
                kind="student" if code=="992" else "unknown"
                timing=("The civilian category was recorded before formal OSS creation; no date span or personal transition is documented."
                        if r==27 else
                        "The recording date is later than OSS creation. The category has no date span and cannot be placed relative to the individual's first OSS assignment.")
                if reserve:
                    timing+=" This is a reserve record, not proof of entry onto active duty that day."
                roles.append(result(None,None,label if kind=="student" else f"{label} (Army civilian category)",kind,"medium",A,
                    f"Recorded {day}","documented_prewar" if r==27 else "temporal_relation_uncertain",
                    f"The matched {card} records civilian category {code} for {name}: {label.lower()}. No workplace or school is named.",
                    timing,("army",f"code-{img}"),("tech","timeline")))
                context.append(f"code-{img}")
            else:
                note+=f" Civilian code {code} is retained uninterpreted; it identifies neither employment nor unemployment."
            if reserve:
                note+=" The documented layout does not establish that this was the date of active-duty entry."
            status=TEMPORAL if r in EARLIER_ARMY else OCCUPATION if label else ARCHIVE
            follow=("Locate the school only if documented and obtain the actual first OSS assignment." if code=="992" else
                    "Find a signed civilian employment history and the first OSS orders; confirm the earlier military unit if documented.")
            if reserve:
                follow+=" Check induction or active-duty orders separately from Reserve Corps entry."
            cases[r]=(name,BOX,OLD,1,"high_confidence",status,variants,note,f"Box {BOX}: {follow}",tuple(context),roles)
    out=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer="Before OSS: Box 547 documentary recheck")
    for doc in out["sources"]:
        doc["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        k=page,r
        band=CASES[k].counts if k in CASES else CARDS[r][1]
        a.update(query_text=f"{cases[r][0]}: printed source, literal and eligible protected Army comparisons, exact or variant wartime work and institutional checks.",
                 query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Literal Army name band: {band[0]} compatible or initial not required, {band[1]} missing initial, {band[2]} different initial. Entries, not unique people.",
                 rejection_reasons=cases[r][7])
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    validate_baseline(db,archive)
    left,right=(page_bundle(db,n,started,completed) for n in (335,336))
    left["bundle_version"]="b1286-box547-v1"
    for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        left[key].extend(right[key])
    return left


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
