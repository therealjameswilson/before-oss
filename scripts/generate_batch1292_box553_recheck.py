"""Recheck 17 Box 553 profiles and the out-of-sequence Box 565 filing."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, ARMY_RECORD_LENGTH, historical_entry_date,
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
from scripts.generate_batch1286_box547_recheck import REGISTER

DATE = "2026-12-02"
OUT = ROOT / f"research/evidence-box553-recheck_batch-1292_{DATE}.json"
C = "C_reputable_contemporary_or_scholarly"
ROSTER = "https://texasmilitaryforcesmuseum.org/wp-content/uploads/2016/09/36thID-roster-part-2.pdf#page=13"
NEEDHAM = "https://www.legacy.com/us/obituaries/fortwayne/name/dean-needham-obituary?id=26273466"
NEBENZAHL = "https://www.legacy.com/us/obituaries/nytimes/name/paul-nebenzahl-obituary?id=29243100"
OSS_ROSTER = "https://ossog.info/personnel.html"
NAURA, NECCI, J_NEFF, R_NEFF = (338,18), (338,37), (338,46), (339,2)

CASES = {
    (338,28): Case("John Neague",(0,0,0),"unresolved",ARCHIVE,
        "The print gives Neague and Sgt. Neither the literal name nor the exact protected comparison identifies an Army card or independently establishes earlier work.",
        "Verify the signed spelling and protected field, early unit and civilian history.",("hq",)),
    (338,29): Case("Frederick W Neal",(0,0,8),"unresolved",ARCHIVE,
        "All eight literal Frederick Neal Army records have differing initials. There is no corroborating grade or protected reference in this filing.",
        "Obtain exact signed name and appointment, then establish work or service history."),
    (338,30): Case("Gerald M Neal",(0,0,5),"unresolved",ARCHIVE,
        "Five literal Army names have different middle initials. The filing has no corroborating appointment or protected field and does not establish a namesake's job.",
        "Request signed full name and first appointment and preceding civilian work."),
    (338,31): Case("Robert L Neal",(25,12,89),"ambiguous",IDENTITY,
        "The exact protected index field has no hit. Twenty-five literal Army names agree on L and twelve omit the initial. Name resemblance does not select a person.",
        "Check signed commission or appointment, branch, protected field and dates.",("hq",)),
    (338,32): Case("Rosamond F Neale",(0,0,0),"unresolved",ARCHIVE,
        "Caf-5 is an indexed civilian grade, not a workplace. Exact and variant searches did not supply a dated employer or a reliable alternate surname.",
        "Request signed full name, prior names if recorded, original appointment and work history."),
    (338,36): Case("Paul Nebenzahl",(0,0,0),"high_confidence",ARCHIVE,
        "The rare surname, compatible initial and T/4 wartime roster entry support the index linkage; another roster entry has T/5. A death notice provides compatible wartime recognition. Neither an earlier employer nor continuity with the record for British Army Peter Nebenzahl was established.",
        "Request the first dated service and OSS orders and civilian work history; retain the two wartime grades separately.",("oss-roster","nebenzahl")),
    NECCI: Case("N L Necci",(0,0,0),"unresolved",ARCHIVE,
        "The print gives initials N L, Capt, and the note Part sent. The short protected field is outside the enlisted test. No checked register entry corroborates the filing. The destination or meaning of the note is not established.",
        "Request signed full name, commission and original routing annotation; do not infer a recipient or earlier work.",("register","hq")),
    (338,39): Case("William F Necker",(0,0,1),"unresolved",ARCHIVE,
        "The one literal Army name has a different initial. This unranked filing supplies no protected bridge to a namesake or earlier employer.",
        "Request signed middle name, original appointment and earlier work."),
    (338,40): Case("Martin E Nedell",(1,0,0),"probable",IDENTITY,
        "The padded comparison has no hit and one compatible literal Army record is not the captain's identity. The previously reviewed 1944 OSS report has inconsistent OCR spellings Nedell/Nodell; the item returned a maintenance page on this recheck.",
        "Reinspect the original OSS report image and obtain signed commission and preceding work. Do not assign the cartoonist's biography.",("register","hq")),
    (338,41): Case("William F Nee",(2,0,3),"ambiguous",IDENTITY,
        "Two literal Army candidates agree on F. The lieutenant colonel's short protected field is outside the enlisted test, and the checked register did not corroborate a surname-and-field match.",
        "Verify signed commission, original field and preceding posting.",("register","hq")),
    (338,44): Case("Anna R Neely",(0,0,0),"unresolved",ARCHIVE,
        "The index gives Caf-3 and no protected reference. Neither the grade nor a namesake identifies her original appointment or civilian employer.",
        "Request signed middle name, original civilian appointment and prior work."),
    (338,45): Case("Charles R Neff",(3,0,26),"ambiguous",IDENTITY,
        "The seven-digit padded comparison has no hit. Three literal Army records agree on R but lack a second bridge to the indexed Pfc.",
        "Verify signed name and protected field, initial unit and earlier work.",("hq",)),
    J_NEFF: Case("Jacqueline H Neff",(0,0,0),"unresolved",ARCHIVE,
        "The index has an A-prefixed reference with seven following digits. It is outside the six-digit WAAC adapter; the literal-width comparison had no hit. Do not truncate it or infer a branch, employer or absence of service.",
        "Reinspect the signed card and original protected field and confirm branch or civilian appointment and preceding work.",("hq",)),
}

# Printed name, literal band, date code, civilian code, manual image, category and layout.
CARDS = {
    NAURA: ("Charles J Naura",(0,0,0),"031242","295",172,"Elevator operator","enlistment"),
    (338,38): ("Joseph Nechunskas",(1,0,0),"051142","056",171,"Photographer","enlisted_reserve_corps"),
    (338,42): ("Dean B Needham",(1,0,0),"170942","057",171,"Athlete, sports instructor or sports official","enlisted_reserve_corps"),
    (339,1): ("Ralph R Neff",(1,0,11),"140743","043",171,"Decorator or window dresser","enlistment"),
    R_NEFF: ("Robert P/R Neff",(5,1,53),"170241","003",170,"Architect","enlistment"),
}
PADDED = {(338,40),(338,45)}
UNMATCHED = {(338,28),(338,31),(338,36)}


def validate_baseline(db,archive):
    selected={(r["source_page"],r["source_row_number"]) for r in
              audit_dispositions(db,limit=500,single_attempt=True)["people"]
              if r["box_number"]==553 or (r["source_page"],r["source_row_number"])==NAURA}
    if selected!=CASES.keys()|CARDS.keys():
        raise ValueError("Recheck the original 18 one-log dispositions.")
    fields={(r["page"],r["row"]):r for r in compare(db,archive,338,339,True,True)["rows"]
            if (r["page"],r["row"]) in selected}
    if fields.keys()!=CARDS.keys()|PADDED|UNMATCHED:
        raise ValueError("Recheck width and format eligibility.")
    for k,f in fields.items():
        basis="seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit"
        aligns="name_conflict" if k==NAURA else "name_agrees"
        hits=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
              for m in f["matches"]]
        expected=[(aligns,*CARDS[k][2:4],CARDS[k][-1])] if k in CARDS else []
        if f["shared_identifier"] or f["comparison_basis"]!=basis or hits!=expected:
            raise ValueError(f"Recheck protected comparison at {k}.")
    names=[]
    for p,r,l,f,m,loc,box,note,serial in db.execute("""SELECT source_page,source_row_number,last_name,first_name,
        middle_name_or_initial,archive_location,box_number,notes_raw,serial_number_normalized
        FROM source_records WHERE source_page IN (338,339)"""):
        k=p,r
        if k not in selected:
            continue
        expected=(565,"230/86/37/06") if k==NAURA else (553,"230/86/37/04")
        if (box,loc)!=expected or (k==NECCI and note!="Part sent"):
            raise ValueError(f"Recheck printed box, location or note at {k}.")
        if k==J_NEFF:
            if len(serial or "")!=8 or not serial.startswith("A") or not serial[1:].isdigit():
                raise ValueError("Recheck the seven-digit prefixed field.")
            prefixed=serial.encode("ascii")
        names.append((k,l,f,m))
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as stream:
        bands,n,sha=count_candidate_prefixes(names,stream)
        if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=selected-{NECCI}:
            raise ValueError("Recheck pinned record count or literal prefix eligibility.")
        o=fields[R_NEFF]["matches"][0]["record_ordinal"]
        stream.seek((o-1)*ARMY_RECORD_LENGTH)
        neff=stream.read(ARMY_RECORD_LENGTH)
        o=fields[NAURA]["matches"][0]["record_ordinal"]
        stream.seek((o-1)*ARMY_RECORD_LENGTH)
        nuara=stream.read(ARMY_RECORD_LENGTH)
        if [a[8:32].decode("ascii").strip() for a in (neff,nuara)]!=["NEFF ROBERT P","NUARA CHARLES J"]:
            raise ValueError("Recheck the two documentary names.")
        stream.seek(0)
        if any(card[:8]==prefixed for card in stream):
            raise ValueError("Recheck the literal-width prefixed field.")
    for k,c in bands.items():
        expected=CARDS[k][1] if k in CARDS else CASES[k].counts
        if (c["middle_agrees"]+c["middle_not_required"],c["middle_absent"],c["middle_differs"])!=expected:
            raise ValueError(f"Recheck literal Army-name band at {k}.")


def page_bundle(db,page,started,completed):
    p=f"b1292-p{page}-"
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,p,page,18 if page==338 else 1,553),
             archival_identifier="RG 226, Entry A1-224, Boxes 553 and 565" if page==338 else "RG 226, Entry A1-224, Box 553",
             locator=f"Printed p. {page}, selected Box 553 rows"+("; out-of-sequence Box 565 at row 18" if page==338 else "")),
        dict(army,key=p+"army",locator="Pinned 9,200,232-record extract; protected reference comparison, not individual OSS personnel jackets"),
        dict(tech,key=p+"tech",locator="PDF images 44–46; enlistment and Enlisted Reserve Corps layouts"),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",
               None,"COI July 1941 and formal OSS creation June 13, 1942; not individual arrival dates",A),
    ]
    if page==338:
        docs.extend([
            source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
                   "National Archives and Records Administration",None,"Box 100; rank and surname ranges, not individual file inspection",A),
            source(p+"register",REGISTER,"Official Army Register for 1945","Adjutant General, U.S. War Department",
                   "Government Printing Office (Internet Archive scan)","1945","Searchable text; no corroborating surname and protected reference for the three checked officers",A),
            source(p+"division",ROSTER,"36th Infantry Division Roster, Part 2",None,"Texas Military Forces Museum",
                   None,"PDF image 13; Nuara, Charles J., Pfc. The entry does not date his assignment.",B),
            source(p+"needham",NEEDHAM,"Dean Needham obituary",None,"Fort Wayne Newspapers (Legacy reproduction)",
                   None,"Reports OSS service and Indiana University Bloomington degrees, without education dates",C),
            source(p+"nebenzahl",NEBENZAHL,"Paul Nebenzahl death notice",None,"The New York Times (Legacy reproduction)",
                   None,"Wartime recognition only; no preceding employer or posting identified",C),
            source(p+"oss-roster",OSS_ROSTER,"OSS Operational Groups: Personnel",None,"OSS Operational Groups",
                   None,"Wartime roster: P. Nebenzahl is listed as T/5 and T/4; no individual accession date or earlier workplace","D_correlative_or_secondary"),
        ])
        orgs=[dict(key=p+"division-org",canonical_name="36th Infantry Division",historical_name="36th Infantry Division",
                   organization_type="military unit",sector="military",country="United States",
                   parent_organization_id=ARMY_ID,normalization_notes="Division only; no regiment, company or date inferred from the entry.")]
    else:
        orgs=[existing_org(db,p+"army-org",ARMY_ID)]
    for img in sorted({card[4] for k,card in CARDS.items() if k[0]==page}):
        docs.append(dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"PDF image {img}; checked historical occupation categories"))
    cases={}
    for (pg,r),c in CASES.items():
        if pg==page:
            cases[r]=(c.name,553,OLD,1,c.identity,c.status,None,c.assessment,f"Box 553: {c.follow}",("army",*c.refs),[])
    for k,(name,_,entry,code,img,label,layout) in CARDS.items():
        pg,r=k
        if pg!=page:
            continue
        day=historical_entry_date(entry)
        reserve=layout=="enlisted_reserve_corps"
        card="Enlisted Reserve Corps card" if reserve else "Army enlistment card"
        bridge=f"The nonshared protected reference and compatible name match the {day} {card}."
        follow="Request the named civilian workplace and first dated OSS orders."
        ctx=["army","tech","timeline",f"code-{img}"]
        roles=[]
        variant=None
        box=565 if k==NAURA else 553
        if k==NAURA:
            variant=["Charles J Nuara"]
            bridge=("The nonshared reference links the printed Charles J Naura to the Army card for Charles J Nuara. "
                    "The 36th Infantry Division roster independently prints Charles J. Nuara, Pfc., agreeing with the index's grade. Both surname spellings are preserved.")
            follow="Request signed surname, division/subunit dates, earliest OSS orders and named civilian workplace. File under location 230/86/37/06."
            ctx.append("division")
            roles.append(result("division-org","36th Infantry Division","Private first class","military_assignment","high",B,
                                "Undated roster entry","temporal_relation_uncertain",
                                "The 36th Infantry Division roster names Charles J. Nuara as a private first class.",
                                "The roster does not date his assignment. The December 1942 Army card does not prove that the division was his immediate or earlier pre-OSS posting.",
                                ("division",),("army",)))
        if k==R_NEFF:
            variant=["Robert P Neff"]
            bridge+=" The card reads Robert P.; the index's P/R reading remains unchanged."
            follow="Check the signed middle initial, earliest OSS orders, intervening Army unit and architect's practice or employer."
            roles.append(result("army-org","United States Army","Army enlistment","military_assignment","high",A,
                                "Recorded 1941-02-17","documented_prewar",
                                "The matched Army card records Robert P. Neff's enlistment on February 17, 1941.",
                                "This entry precedes COI and OSS, but establishes neither the proximate predecessor unit nor a direct transfer.",
                                ("army",),("tech","timeline"),start=day))
        if k==(338,42):
            ctx.append("needham")
            bridge+=" The obituary independently reports OSS service and undated Indiana University Bloomington degrees. The card does not name a school."
        if reserve:
            follow="Request reserve-to-active orders, first OSS assignment and a named workplace. Do not equate reserve entry with active-duty induction."
        timing=("The 1941 recorded category predates COI and OSS but does not name a practice or employer or give work dates."
                if k==R_NEFF else
                "The record postdates formal OSS creation and does not date the work relative to individual OSS entry or name an employer.")
        if reserve:
            timing+=" The card does not date active-duty induction."
        roles.append(result(None,None,f"{label} (Army civilian category)","unknown","medium",A,
                            f"Recorded {day}","documented_prewar" if k==R_NEFF else "temporal_relation_uncertain",
                            f"The matched {card} records civilian category {code}: {label.lower()}.",timing,
                            ("army",f"code-{img}"),("tech","timeline")))
        cases[r]=(name,box,OLD,1,"high_confidence",TEMPORAL if k in {NAURA,R_NEFF} else OCCUPATION,
                  variant,bridge,f"Box {box}: {follow}",tuple(ctx),roles)
    out=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer="Before OSS: Box 553 and out-of-sequence Box 565")
    for doc in out["sources"]:
        doc["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        k=page,r
        band=CARDS[k][1] if k in CARDS else CASES[k].counts
        note=("Initial-only forename: excluded from the literal name-band check." if k==NECCI else
              f"Literal Army name band: {band[0]} compatible or initial not required, {band[1]} missing initial, {band[2]} differing initial. Records, not people.")
        a.update(query_text=f"{cases[r][0]}: printed filing, eligible reference and literal name checks, exact and variant earlier work or military searches.",
                 query_variant_type="single_log_disposition_manual_revisit",research_notes=note,rejection_reasons=cases[r][7])
    for u in out["person_updates"]:
        old,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if old in {"high","critical"}:
            u["archival_review_priority"]=old
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    validate_baseline(db,archive)
    left,right=(page_bundle(db,n,started,completed) for n in (338,339))
    left["bundle_version"]="b1292-box553-box565-v1"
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
