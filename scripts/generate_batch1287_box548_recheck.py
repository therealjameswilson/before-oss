"""Reproduce the Box 548 documentary follow-up from the pinned prior checkpoint."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_RECORD_LENGTH, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, historical_entry_date,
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
BOX = 548
OUT = ROOT / f"research/evidence-box548-recheck_batch-1287_{DATE}.json"
LOCATION = "230/86/37/04"
YEARBOOK = "https://vufind.saintpeters.edu/pdfjs-flipbook/web/pavonian_1940.pdf#page=33"
SCHOOL_HISTORY = "https://www.saintpeters.edu/news/2012/08/13/saint-peters-college-is-now-saint-peters-university/"
AIA = "https://aiahistoricaldirectory.atlassian.net/wiki/spaces/AHDAA/pages/35774533/ahd1031977"
NAVY_RATINGS = "https://www.history.navy.mil/research/library/online-reading-room/title-list-alphabetically/u/us-navy-abbreviations-of-ww2/c.html"

CASES = {
    (335,42): Case("Lirving D Musgrove",(0,0,0),"unresolved",ARCHIVE,
        "The render gives Lirving D and Caf-2. Irving D. Musgrove is a search alias only. The same-name enlisted lead with that spelling does not identify this civilian filing.",
        "Request the signed spelling, appointing office and dated prior work; do not substitute Irving in the printed row."),
    (335,46): Case("William T Mussaeus",(0,0,0),"unresolved",ARCHIVE,
        "The distinctive spelling is clear, but the index supplies no grade or protected reference. Mussäus and other search spellings yielded no independently bridged prior work.",
        "Obtain signed name and language variants, branch or appointing office and pre-OSS work chronology."),
    (336,1): Case("Mario Mussi",(1,0,0),"ambiguous",IDENTITY,
        "The eligible exact reference yields no hit; the sole literal Army name-band record does not carry that reference. Cpl and surname are not enough to join the records.",
        "Get the full signed reference and nationality or branch if recorded, then identify the earlier unit or work.",("hq",)),
    (336,2): Case("Victor E Musso",(1,1,1),"ambiguous",IDENTITY,
        "The original gives Capt and E. The padded comparison-only reference had no hit. Neither a same-initial Army candidate nor an attorney namesake establishes the officer's identity.",
        "Obtain dated commission or earlier service orders and full signed name before attaching civilian employment.",("hq",)),
    (336,6): Case("Robert H Mutrux",(0,0,1),"ambiguous",IDENTITY,
        "The American Institute of Architects documents a distinctive exact-name architect, but its membership information is postwar. It does not connect that person to the captain's commissioned record or establish an earlier employer.",
        "Compare the original commission and wartime dates with the AIA membership application before assigning any architecture firm.",("aia","hq")),
    (336,9): Case("Alex Muzard",(0,0,0),"unresolved",ARCHIVE,
        "The filing gives Alex without a grade or reference. Alex, Alexandre and Alexander variants produced no primary source tying a named predecessor to this entry.",
        "Ask for signed full name, any original-language variant and wartime affiliation before selecting a namesake."),
    (336,10): Case("Anthony J Muzukauskas",(1,0,0),"ambiguous",IDENTITY,
        "The rare literal name agrees with one Army name-band record. The seven-digit exploratory comparison did not match; no dated bridge joins the enlisted candidate to the captain.",
        "Obtain the commission, signed name and any prior enlisted reference, then identify civilian work.",("hq",)),
    (336,13): Case("Ernestine J Myerchin",(0,0,0),"unresolved",ARCHIVE,
        "The index prints Sgt and an eligible numeric field. Neither the exact field nor the literal Army band matched. That absence does not rule out documented wartime service.",
        "Check the signature, original reference and service component, including applicable women's Army records, then find the predecessor employer.",("hq",)),
    (336,14): Case("Chester L Myers",(6,2,21),"ambiguous",IDENTITY,
        "Six Army entries agree on L. The comparison-only padded field has no hit and a separately surfaced lieutenant has no filing bridge. Myers and Meyers are not interchangeable identities.",
        "Obtain signed middle name, branch, original reference and dated commission or prior posting.",("hq",)),
    (336,15): Case("Earl A Myers",(2,9,72),"ambiguous",IDENTITY,
        "The Navy abbreviation reference defines CSk as Chief Storekeeper, but identifies no individual. The Army literal-name and university employee leads do not bridge this naval rating or its shorter reference.",
        "Use a Navy muster roll or signed naval file to verify full name and rating, then date the posting before OSS.",("navy","hq")),
    (336,17): Case("Emily G Myers",(0,0,1),"unresolved",ARCHIVE,
        "Caf-2 is a civilian grade. The only Army literal-name entry differs on the initial. A period employment namesake or adjacent Emily L. row is not a match.",
        "Request the signed middle name, civilian appointment, earlier agency or employer. Keep Emily L. separate."),
    (336,18): Case("Emily L Myers",(1,0,0),"ambiguous",IDENTITY,
        "The single same-initial Army entry does not identify the unranked filing, which lacks a protected reference. There is no link to the adjacent Emily G. row.",
        "Find signed name and service or civilian appointment evidence before using the Army lead or attaching a workplace."),
}

# Indexed name, agrees/absent/differs, DDMMYY, civilian field, page, paraphrased category.
CARDS = {
    (335,39): ("Walter W Muselin",(1,0,0),"230242","175",171,"Salesperson"),
    (335,41): ("Lawrence A Musella",(1,1,0),"121042","163",171,"Real estate salesperson"),
    (336,8): ("Nicholas J Muza",(1,0,0),"040243","691",174,"Furnace worker, smelter, or pourer"),
    (336,12): ("John C Myer",(1,1,6),"030942","103",171,"Checker"),
    (336,16): ("Edwin G Myers",(2,2,25),"110343","992",304,"Student"),
    (336,20): ("Gerry R Myers",(1,0,0),"200542","105",171,"General office clerk"),
}
EARLIER_ARMY = {(335,39),(336,20)}
STUDENT = (335,41)
REPEATED_ROW = (335,40)
UNMATCHED = {(336,1),(336,13)}
PADDED = {(336,2),(336,10),(336,14)}


def validate_baseline(db,archive):
    selected={(r["source_page"],r["source_row_number"]) for r in
              audit_dispositions(db,limit=500,single_attempt=True)["people"] if r["box_number"]==BOX}
    if selected!=CASES.keys()|CARDS.keys():
        raise ValueError("Recheck the original 18 one-log Box 548 dispositions.")
    exact=set(CARDS)|{REPEATED_ROW}
    fields={(r["page"],r["row"]):r for r in compare(db,archive,335,336,True,True)["rows"]
            if (r["page"],r["row"]) in selected|{REPEATED_ROW}}
    if fields.keys()!=exact|UNMATCHED|PADDED:
        raise ValueError("Recheck the eligible Box 548 numeric fields.")
    if fields[335,39]["person_id"]!=fields[REPEATED_ROW]["person_id"]:
        raise ValueError("Printed Muselin rows no longer share a reviewed entity.")
    for k,f in fields.items():
        basis="seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit"
        hits=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
              for m in f["matches"]]
        expected=[("name_agrees",*CARDS[(335,39) if k==REPEATED_ROW else k][2:4],"enlistment")] if k in exact else []
        if f["shared_identifier"] or f["comparison_basis"]!=basis or hits!=expected:
            raise ValueError(f"Recheck protected comparison at {k}.")
    if fields[335,39]["matches"]!=fields[REPEATED_ROW]["matches"]:
        raise ValueError("Recheck the exact duplicate linkage.")
    names=[]
    for p,r,l,f,m,loc,note in db.execute("""SELECT source_page,source_row_number,last_name,first_name,
        middle_name_or_initial,archive_location,notes_raw FROM source_records WHERE box_number=?""",(BOX,)):
        k=p,r
        if k not in selected:
            continue
        if loc!=LOCATION or (k==(336,20) and note!="folder for"):
            raise ValueError(f"Recheck printed locator or truncated note at {k}.")
        names.append((k,l,f,m))
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as stream:
        bands,n,sha=count_candidate_prefixes(names,stream)
        if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=selected:
            raise ValueError("Recheck pinned Army input or name bands.")
        o=fields[STUDENT]["matches"][0]["record_ordinal"]
        stream.seek((o-1)*ARMY_RECORD_LENGTH)
        raw=stream.read(ARMY_RECORD_LENGTH)
        if (raw[32:37],raw[63:67],raw[68:69])!=(b"22017",b"2219",b"7"):
            raise ValueError("Recheck Musella's private education and broad regional corroboration.")
    for k,c in bands.items():
        expected=CARDS[k][1] if k in CARDS else CASES[k].counts
        if (c["middle_agrees"]+c["middle_not_required"],c["middle_absent"],c["middle_differs"])!=expected:
            raise ValueError(f"Recheck literal name band at {k}.")


def page_bundle(db,page,started,completed):
    p=f"b1287-p{page}-"
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,p,page,39 if page==335 else 1,BOX),locator=f"Printed p. {page}, Box 548 selections"),
        dict(army,key=p+"army",locator="Pinned 9,200,232-record extract; exact and literal-name checks"),
        dict(tech,key=p+"tech",locator="PDF images 44–46; entry date, residence, education and civilian fields"),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",
               None,"Institutional benchmarks: COI July 1941; OSS June 13, 1942",A),
        source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives and Records Administration",None,"Box 100; branch and surname ranges, not individual file inspection",A),
    ]
    images={card[4] for k,card in CARDS.items() if k[0]==page}
    if page==335:
        images.update({40,305})
        docs.extend([
            source(p+"yearbook",YEARBOOK,"The Pavonian of 1940","Student staff","Saint Peter's College", "1940",
                   "PDF image 33, Lawrence A. Musella among the yearbook's staff; image 41 supports the local identity match",B),
            source(p+"school",SCHOOL_HISTORY,"Saint Peter's College is Now Saint Peter's University!",None,
                   "Saint Peter's University","2012-08-13","Institutional announcement of 2012 name change",B),
        ])
    else:
        docs.extend([
            source(p+"aia",AIA,"Robert H. Mutrux (1909–1993)",None,"American Institute of Architects Archives",None,
                   "AIA affiliation from 1949; membership file finding aid, not an accepted OSS identity match",B),
            source(p+"navy",NAVY_RATINGS,"U.S. Navy Abbreviations of World War II: C",None,"Naval History and Heritage Command",
                   None,"CSk: Chief Storekeeper; rating definition, not an identification",A),
        ])
    for img in sorted(images):
        docs.append(dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator={40:"PDF image 40, New Jersey and Hudson County codes",
                                  305:"PDF image 305, college study code"}.get(img,f"PDF image {img}, checked historical civilian label")))
    orgs=[existing_org(db,p+"army-org",ARMY_ID)]
    if page==335:
        orgs.append(dict(key=p+"college",canonical_name="Saint Peter's College",historical_name="Saint Peter's College",
                         aliases=["Saint Peter's University"],organization_type="college",sector="academia_and_research",
                         city="Jersey City",state_or_region="New Jersey",country="United States",
                         normalization_notes="Historical name retained for 1940. The institution announced its university name in 2012."))
    cases={r:(c.name,BOX,OLD,1,c.identity,c.status,None,c.assessment,f"Box {BOX}: {c.follow}",("army",*c.refs),[])
           for (pg,r),c in CASES.items() if pg==page}
    for k,(name,_,entry,code,img,label) in CARDS.items():
        pg,r=k
        if pg!=page:
            continue
        day=historical_entry_date(entry)
        note=f"The original name and nonshared Army reference match the {day} enlistment card."
        follow="Get the named earlier employer or school and the person's first documented OSS assignment."
        ctx=["army","tech","timeline",f"code-{img}"]
        roles=[]
        if k in EARLIER_ARMY:
            roles.append(result("army-org","United States Army","Army enlistment","military_assignment","high",A,
                f"Enlistment recorded {day}","documented_prewar",f"The matching Army entry records {name}'s enlistment on {day}.",
                "Entry predates formal OSS creation but not COI. The card does not name an immediate predecessor unit or establish the actual OSS transfer.",
                ("army",),("tech","timeline"),start=day))
            if k==(335,39):
                note+=" Both printed rows 39 and 40 link to this one Army record and the same existing entity."
            else:
                note+=" The truncated printed note 'folder for' does not establish another name or posting."
        if k==STUDENT:
            note+=(" The rare initialized name, college study and Hudson County location align with the 1940 Saint Peter's College yearbook. "
                   "The college study field does not certify graduation or identify a paid campus position.")
            roles.append(result("college","Saint Peter's College","Student; yearbook comptroller","student","high",B,
                "Documented in the 1940 yearbook","documented_prewar",
                "The 1940 Pavonian lists Lawrence A. Musella as comptroller on the Saint Peter's College yearbook staff.",
                "The dated student activity precedes COI and OSS. It does not establish enrollment dates, graduation, paid work, or an immediate transition.",
                ("yearbook",),("army","tech","code-40","code-305","school","timeline"),
                location=("Jersey City","New Jersey","United States")))
            ctx.extend(("yearbook","school","code-40","code-305"))
            follow="Find the named real estate employer or self-employment evidence and the enlisted-to-officer and OSS orders."
        timing=("The civilian category was recorded before formal OSS creation; no work tenure or last civil employer is recorded."
                if k in EARLIER_ARMY else
                "The recording postdates OSS creation and names no work or study dates. Its relation to this individual's first OSS assignment is uncertain.")
        kind="student" if code=="992" else "unknown"
        roles.append(result(None,None,label if kind=="student" else f"{label} (Army civilian category)",kind,"medium",A,
            f"Recorded {day}","documented_prewar" if k in EARLIER_ARMY else "temporal_relation_uncertain",
            f"The matched Army card for {name} records category {code}: {label.lower()}. No named workplace or school is recorded in this field.",
            timing,("army",f"code-{img}"),("tech","timeline")))
        status=TEMPORAL if k in EARLIER_ARMY or k==STUDENT else OCCUPATION
        cases[r]=(name,BOX,OLD,1,"high_confidence",status,None,note,f"Box {BOX}: {follow}",tuple(ctx),roles)
    out=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer="Before OSS: Box 548 documentary recheck")
    for doc in out["sources"]:
        doc["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        k=page,r
        band=CARDS[k][1] if k in CARDS else CASES[k].counts
        a.update(query_text=f"{cases[r][0]}: printed filing, Army eligible reference and literal names, exact/variant occupational and wartime source checks.",
                 query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Army literal name band: {band[0]} compatible or initial not required, {band[1]} missing initial, {band[2]} differing initial; records, not people.",
                 rejection_reasons=cases[r][7])
    for update in out["person_updates"]:
        old,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(update["person_id"],)).fetchone()
        if old in {"high","critical"}:
            update["archival_review_priority"]=old
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    validate_baseline(db,archive)
    left,right=(page_bundle(db,n,started,completed) for n in (335,336))
    left["bundle_version"]="b1287-box548-v1"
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
