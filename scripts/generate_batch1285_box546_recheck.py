"""Record evidence and exact archival follow-up for the 24 Box 546 rechecks."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import re
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, historical_entry_date
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, HQ, IDENTITY, OCCUPATION, Case
from scripts.generate_batch1281_box542_recheck import OLD

DATE = "2026-12-02"
BOX = 546
OUT = ROOT / f"research/evidence-box546-recheck_batch-1285_{DATE}.json"
NAVY = "https://www.history.navy.mil/research/library/bibliographies-and-research-guides/research-guides/navy-personnel-a-research-guide.html"
DARTMOUTH = "https://archive.dartmouthalumnimagazine.com/article/1942/8/1/dartmouth-war-directory"
HARVARD = "https://s3.us-east-2.amazonaws.com/sidearm.nextgen.sites/gocrimson.com/documents/2021/12/10/Men_s_Outdoor_track_2021.pdf#page=22"
TRAIN = "https://digicoll.lib.berkeley.edu/record/172514/files/cubanc6714_b255r08_0030.pdf#page=8"

CASES = {
    (334,20): Case("Jack E Mundell",(1,0,3),"ambiguous",IDENTITY,
        "One Army name-band record agrees on E. The original has neither a grade nor a protected reference, and no independent wartime filing or earlier employer selects that person.",
        "Request the signed forename and middle name, branch or appointing office and prior work."),
    (334,23): Case("Roy L Mundy",(1,0,3),"ambiguous",IDENTITY,
        "One Army entry agrees on the name and initial and is dated July 1942. The shortened officer-field comparison yields no hit. Name agreement alone does not identify the indexed lieutenant.",
        "Request a dated commission and signed reference or earliest unit before attaching the candidate's occupation.",("hq",)),
    (334,24): Case("Corlyn F Munger",(0,0,0),"unresolved",ARCHIVE,
        "The render confirms Corlyn F and Caf-5. The grade is not an earlier job, and exact and variant searches did not link a wartime workplace to this filing.",
        "Request signed full name, civilian appointment and prior employment forms."),
    (334,25): Case("Catherine M Munley",(0,0,0),"unresolved",ARCHIVE,
        "No printed grade or suitable reference distinguishes the exact initialized name from period and later namesakes. No earlier employer has a wartime identity bridge.",
        "Find signed name, alternate surname if recorded and the earliest appointment; then check the documented predecessor."),
    (334,26): Case("Audice O Munn",(0,0,0),"unresolved",ARCHIVE,
        "The original shows Audice O and Pfc. Neither the exact eligible reference nor the literal Army band gave a hit. Army and Navy search results with other given names are not this record.",
        "Check the signature and original full service reference, spelling and earlier work or branch.",("hq",)),
    (334,27): Case("Frances R Munn",(0,0,0),"unresolved",ARCHIVE,
        "The index gives Frances and R. Earlier occupational searches and Francis or shortened variants did not supply an independent OSS or predecessor link.",
        "Request signed full name and earliest federal or military appointment, and the predecessor employer or status."),
    (334,29): Case("John Munroe",(9,0,0),"ambiguous",IDENTITY,
        "The index prints Lt COM and no middle initial. The 1942 Dartmouth directory documents an Army second lieutenant John T. Munroe, not a corroborated naval lieutenant commander. Nine Army name-band returns cannot identify the indexed officer.",
        "Compare the signed reference against the confirmed naval officer register or HQ cards, then inspect pre-service work. Do not attach the Dartmouth candidate.",("navy","dartmouth","hq")),
    (334,30): Case("Vernon Munroe",(0,0,0),"ambiguous",IDENTITY,
        "Harvard's official athletics history lists two Vernon Munroes in different graduating classes; the 1931 entry also appears with Jr. The index lacks a suffix and no contemporary bridge identifies either as the lieutenant.",
        "Confirm full name and suffix and commission or filing before attaching schooling or any civilian position.",("harvard","hq")),
    (334,31): Case("Lyle H Munson",(0,0,1),"unresolved",ARCHIVE,
        "The exact eight-digit check did not match. The sole literal Army candidate gives a different middle initial; the same-surname unit leads do not establish earlier work.",
        "Get the signed middle name, service reference, unit and predecessor chronology.",("hq",)),
    (334,32): Case("Paul Munster",(0,0,0),"unresolved",ARCHIVE,
        "The index has no grade or middle initial. Munster, Münster and Minister search spellings did not establish a dated wartime identity or early employer.",
        "Obtain the signed spelling, country or branch if recorded, and original appointment before linking a namesake."),
    (334,33): Case("Lucille I Munyan",(0,0,0),"unresolved",ARCHIVE,
        "The printed initial is I and grade blank. Exact and alternate-name searches produced no independently bridged wartime employer.",
        "Check signed name or alternate surname and civilian personnel forms for earlier work and first appointment."),
    (334,34): Case("Winthrop R Munyan",(0,0,0),"ambiguous",IDENTITY,
        "The indexed Pfc has no exact Army hit and the literal name band is empty. The later legal and institutional namesake is not linked by a wartime reference; a postwar partnership is not earlier employment.",
        "Confirm signed expanded name, earliest unit and dated education or civilian work before using the legal chronology.",("hq",)),
    (334,35): Case("Kanryo Murakami",(0,0,0),"ambiguous",IDENTITY,
        "A contemporaneous train list has the rare exact romanized name, but no second identifier joins it to this unranked index filing. A movement record is neither employment nor evidence of OSS service.",
        "Compare signed name in original characters if recorded, relevant filing date or identifier and prior work. Do not infer a job from the train list.",("train",)),
    (334,37): Case("Benk Murayame",(0,0,0),"ambiguous",IDENTITY,
        "The render reads Benk Murayame. Ben K. Murayama and similar romanizations are plausible search leads, but the translator namesake has no independent bridge to this filing.",
        "Verify exact signed name, original romanization and dated assignment before attaching any translation work."),
    (334,39): Case("James O Murdock",(0,2,40),"unresolved",ARCHIVE,
        "The printed middle initial is O. No literal Army candidate agrees on O and two omit the middle initial. An index note does not identify a particular person or earlier job.",
        "Locate the original name and full filing note, then match a dated appointment or signed work history."),
    (334,41): Case("Charles H Murphey",(1,0,3),"ambiguous",IDENTITY,
        "A February 1943 Army entry agrees on the name and middle initial but no service or commission bridge identifies it as the indexed lieutenant. Murphy and Murphey are separate spellings.",
        "Pull at 230/86/37/02. Verify signed name, officer reference or commission and earlier unit before using any same-name Army entry.",("hq",)),
    (334,42): Case("Adrian M Murphy",(0,0,2),"unresolved",ARCHIVE,
        "The two Army literal-name returns have other initials. The original has no grade and no dated civilian work record supplied an independent identity bridge.",
        "Find full middle name, branch or appointing office and preceding work in the signed file."),
    (334,43): Case("Ann K Murphy",(0,1,3),"unresolved",ARCHIVE,
        "The Caf-2 row gives K. One Army candidate omits the middle initial and three differ; Ann and Anne variants do not establish that any candidate belongs to this civilian filing.",
        "Request the signed middle name, personnel appointment, and previous employer or status."),
    (334,44): Case("Annel Murphy",(0,0,0),"unresolved",ARCHIVE,
        "The original prints Annel, not Anne or Ann E. Those are only discovery variants; the zero Army band and public namesakes do not identify a wartime predecessor.",
        "Use signature and alternate-name paperwork and earliest appointment; leave the printed spelling unchanged."),
    (334,46): Case("Catherine H Murphy",(0,0,3),"unresolved",ARCHIVE,
        "The printed Caf-2 row gives H. All three literal Army candidates have different initials; civilian namesakes have no corroborated wartime office or earlier job.",
        "Compare signed full name and wartime civil-service forms before attempting any employer attribution."),
    (335,1): Case("Daniel E Murphy",(6,6,123),"ambiguous",IDENTITY,
        "Six literal Army records agree on E and six omit the middle initial. There is no match on the comparison-only shortened field. The indexed sergeant cannot be selected on name or rank alone.",
        "Verify the service reference, middle name and original unit; find two independent identifiers before matching a civilian history.",("hq",)),
    (335,6): Case("James H Murphy",(57,35,796),"ambiguous",IDENTITY,
        "Fifty-seven literal Army names agree on H and 35 omit an initial. The original has no grade or reference to select one. Do not borrow the career of an adjacent James Murphy filing.",
        "Obtain the signed full name and two independent identifiers, and order the earliest appointment or prior occupation."),
}

# Name, literal Army band counts, date code, civilian code, date, manual image, category.
EXACT = {
    (334,36): ("Tadao Murata",(1,0,0),"170844","101","1944-08-17",171,"Bookkeeper or cashier, except bank cashier"),
    (334,45): ("Augustine J Murphy",(2,0,2),"181142","226","1942-11-18",172,"Cook, except private households"),
}
SHORT = {(334,23),(335,1)}
NUMERIC_NO_HIT = {(334,26),(334,31),(334,34)}


def validate_baseline(db,archive):
    flagged={(r["source_page"],r["source_row_number"]) for r in
             audit_dispositions(db,limit=500,single_attempt=True)["people"] if r["box_number"]==BOX}
    if flagged!=CASES.keys()|EXACT.keys():
        raise ValueError("Recheck the 24 original Box 546 dispositions.")
    fields={(r["page"],r["row"]):r for r in compare(db,archive,334,335,True,True)["rows"]
            if (r["page"],r["row"]) in flagged}
    if fields.keys()!=EXACT.keys()|SHORT|NUMERIC_NO_HIT:
        raise ValueError("Recheck the eligible numerical fields.")
    for k,f in fields.items():
        basis="seven_digit_zero_padded_lead" if k in SHORT else "exact_eight_digit"
        hits=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
              for m in f["matches"]]
        expected=[("name_agrees",*EXACT[k][2:4],"enlistment")] if k in EXACT else []
        if f["shared_identifier"] or f["comparison_basis"]!=basis or hits!=expected:
            raise ValueError(f"Recheck protected match at {k}.")
    names=[]
    for p,r,l,f,m,loc,serial in db.execute("""SELECT source_page,source_row_number,last_name,first_name,
        middle_name_or_initial,archive_location,serial_number_normalized FROM source_records WHERE box_number=?""",(BOX,)):
        k=p,r
        if k not in flagged:
            continue
        if re.fullmatch(r"A-?[0-9]{6}",serial or "") or loc!=("230/86/37/02" if k==(334,41) else "230/86/37/03"):
            raise ValueError(f"Recheck prefix or original archive locator at {k}.")
        names.append((k,l,f,m))
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as f:
        counts,n,sha=count_candidate_prefixes(names,f)
    if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256):
        raise ValueError("Unverified Army name-band payload.")
    for k,c in counts.items():
        expected=CASES[k].counts if k in CASES else EXACT[k][1]
        if (c["middle_agrees"]+c["middle_not_required"],c["middle_absent"],c["middle_differs"])!=expected:
            raise ValueError(f"Recheck literal band at {k}.")


def page_bundle(db,page,started,completed):
    p=f"b1285-p{page}-"
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,p,page,20 if page==334 else 1,BOX),locator=f"Printed p. {page}, selected Box 546 name and rank cells"),
        dict(army,key=p+"army",locator="Pinned 9,200,232-record extract; two exact numeric comparisons and literal name bands"),
        dict(tech,key=p+"tech",locator="Reference copy, images 44–46; civilian groups and entry-date fields"),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",
               None,"Institutional benchmark: OSS June 13, 1942, not an individual accession date",A),
        source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives and Records Administration",None,"Box 100; service and surname ranges only, no individual original consulted",A),
    ]
    if page==334:
        docs.extend([
            source(p+"navy",NAVY,"Navy Personnel: A Research Guide",None,"Naval History and Heritage Command",
                   None,"Officer service records and Navy Registers; research route, not a person-level match",B),
            source(p+"dartmouth",DARTMOUTH,"Dartmouth War Directory",None,"Dartmouth Alumni Magazine","1942-08-01",
                   "Munroe, John T.; U.S. Army second lieutenant",B),
            source(p+"harvard",HARVARD,"Harvard Men's Outdoor Track and Field Record Book",None,"Harvard Athletics",None,
                   "PDF image 22; 1896 and 1931 Vernon Munroe listings",B),
            source(p+"train",TRAIN,"Final Train List","War Relocation Authority","The Bancroft Library, UC Berkeley",None,
                   "Digital item cubanc6714_b255r08_0030, PDF image 8; same-name lead only",A),
        ])
    for img in sorted({a[5] for k,a in EXACT.items() if k[0]==page}):
        docs.append(dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"Physical PDF image {img}; civilian occupational group checked visually"))
    cases={r:(c.name,BOX,OLD,1,c.identity,c.status,None,c.assessment,f"Box {BOX}: {c.follow}",("army",*c.refs),[])
           for (pg,r),c in CASES.items() if pg==page}
    for (pg,r),(name,_,entry,code,day,img,label) in EXACT.items():
        if pg!=page:
            continue
        if historical_entry_date(entry)!=day:
            raise ValueError(f"Recheck Army entry date at {pg}/{r}.")
        note=(f"The indexed name and nonshared eight-digit reference both agree with the Army enlistment card dated {day}. "
              f"Code {code} is a grouped civilian occupation, not a named employer or a date span.")
        follow="Find the workplace and date range of civilian employment and the first documented OSS assignment."
        if r==36:
            note+=" An alternate Ted/Tadao Murata wartime biography lacks an independent filing bridge and is not attached."
            follow="Find the named employer and duties within the grouped category and the first documented OSS assignment."
        role=result(None,None,f"{label} (Army civilian category)","unknown","medium",A,
                    f"Recorded {day}","temporal_relation_uncertain",
                    f"The matched Army enlistment card for {name} records civilian category {code}, decoded as {label.lower()}.",
                    "The entry postdates OSS creation and records no work dates; its relationship to the first individual OSS assignment is not established.",
                    ("army",f"code-{img}"),("tech","timeline"))
        context=("army","tech","timeline",f"code-{img}")
        cases[r]=(name,BOX,OLD,1,"high_confidence",OCCUPATION,None,note,f"Box {BOX}: {follow}",context,[role])
    out=assemble(db,started,completed,docs,[],cases,page=page,prefix=p,reviewer="Before OSS: Box 546 documentary recheck")
    for doc in out["sources"]:
        doc["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        k=page,r
        counts=CASES[k].counts if k in CASES else EXACT[k][1]
        a.update(query_text=f"{cases[r][0]}: OSS index and Army name band; exact and variant wartime, occupational or institutional checks.",
                 query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Army name band: {counts[0]} compatible (or no indexed initial), {counts[1]} missing initial, {counts[2]} different initial. These are records, not identified people.",
                 rejection_reasons=cases[r][7])
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    validate_baseline(db,archive)
    left,right=(page_bundle(db,n,started,completed) for n in (334,335))
    left["bundle_version"]="b1285-box546-v1"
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
