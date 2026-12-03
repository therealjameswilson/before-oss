"""Replay the individually reviewed Box 561 negative dispositions."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, PRINTED_BASIS,
    _eligible_rows, _verified_scan, historical_entry_date,
)
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import (
    ARCHIVE, C, HQ, IDENTITY, OCCUPATION, OLD, TEMPORAL, Case, existing_org,
)

DATE = "2026-12-02"
OUT = ROOT / f"research/evidence-box561-recheck_batch-1297_{DATE}.json"
PAGE, BOX, P = 343, 561, "b1297-p343-"
ARMY_ID = "28a26f92-78af-5a1a-9c09-a843eb5975b4"
LOCATION = "230/86/37/06"

CASES = {
    6: Case("Henry R Nieman",(1,0,2),"ambiguous",IDENTITY,
        "The print reads Pvt, not Pfc as in the earlier note. Padding the seven-digit field for comparison returned no hit. One Army name candidate agrees on R without a second identifier.",
        "Check signed middle name, protected field and first posting."),
    9: Case("Ole Niesen",(0,0,0),"unresolved",ARCHIVE,
        "The exact protected field had no Army hit. Neisen and Nilsen leads are not evidence of an alternate indexed name or earlier work.",
        "Check signed surname, protected field and military orders."),
    10: Case("Ennis W Nieswanger",(0,0,0),"ambiguous",IDENTITY,
        "The field matched only after zero-padding, to a different Army name in November 1945, after OSS dissolution. The card is rejected.",
        "Verify signed surname, original reference and first dated appointment."),
    11: Case("Dorothy Niewenhous",(0,0,0),"ambiguous",IDENTITY,
        "SP-6 is the printed grade. A later Texas newspaper use of Marsh does not link the Red Cross lead to the OSS filing or date the work relative to OSS.",
        "Check signed name, original civilian application and any dated Red Cross correspondence.",("newspaper",)),
    14: Case("Joseph Nigro",(21,0,0),"ambiguous",IDENTITY,
        "Printed Capt- and a seven-digit field with no padded hit. Twenty-one literal Army name records cannot establish identity. An enlisted corpus cannot confirm a commission or branch.",
        "Request signed commission, branch, reference and earliest orders.",("hq",)),
    16: Case("Jack T Nile",(0,0,1),"unresolved",ARCHIVE,
        "The only literal Army name-band record disagrees on the initial. No alternative lead linked this filing to dated work.",
        "Obtain signed middle name, earliest appointment and dated predecessor."),
    17: Case("Laila O Nilsen",(0,0,0),"unresolved",ARCHIVE,
        "P-2 is a grade, not a job or employer. Alternate spellings did not bridge the filing to a dated workplace.",
        "Check signed name and civilian application."),
    19: Case("Toshio Nimomiya",(0,0,0),"ambiguous",IDENTITY,
        "The print reads Nimomiya, and the exact field had no Army hit. The wartime Granada newspaper mentions Toshio Ninomiya in connection with dairy work, with no independent link to this filing.",
        "Verify the signed surname, full field and dated posting before attributing the earlier work.",("pioneer",)),
    20: Case("Arthur R Ninci",(0,0,0),"unresolved",ARCHIVE,
        "The uncommon Ninci spelling matches the print. Exact and variant leads do not connect dated earlier work to this appointment.",
        "Check signed full name, earliest posting and prior workplace."),
    22: Case("Verne F Nipper",(0,0,0),"ambiguous",IDENTITY,
        "The 1940 Omaha radio callbook and 1956 Nebraska engineering register contain the exact initialized name. A callbook is not employment, the register is postwar, and neither bridges independently to this filing.",
        "Compare the signed wartime application and locality before identifying a dated employer.",("radio","engineer")),
    23: Case("George H Nishi",(0,1,1),"ambiguous",IDENTITY,
        "This unranked filing has no protected field. One Army entry lacks a middle initial and another disagrees. There is no second identifying fact.",
        "Request signed middle name and first wartime posting."),
    24: Case("Hiroshi Nishi",(0,0,0),"ambiguous",IDENTITY,
        "The wartime Pacemaker and Outpost identify exact-name leads. Neither establishes a workplace or an independent link to this OSS filing.",
        "Compare signed chronology and posting before accepting either match.",("pacemaker","outpost")),
    26: Case("Behe N Nishimura",(0,0,0),"unresolved",ARCHIVE,
        "The recognized printed-prefix comparison returned no hit in the pinned Army extract. Prefix and blank grade do not establish branch, rank or occupation.",
        "Request signed full name, original reference and appointment or military orders."),
    28: Case("Frederick H Nitta",(0,0,0),"unresolved",ARCHIVE,
        "Exact and variant checks in wartime Japanese American archival collections did not identify earlier work for this filing.",
        "Verify signed name, wartime locality, first posting and prior workplace."),
    30: Case("Charles Niver",(0,0,0),"unresolved",ARCHIVE,
        "P-2 establishes neither duties nor an employer. Civilian namesakes are not securely linked.",
        "Request signed civilian application and prior employing organization."),
    31: Case("Blanche R Nixon",(0,0,0),"unresolved",ARCHIVE,
        "Caf-3 is a grade, not a named federal employer. Name-only returns did not corroborate a dated workplace.",
        "Check signed middle name, hiring papers and previous workplace."),
}
CARDS = {
    5: ("Robert B Nielsen",(1,5,47),"100443","992",304,"Student"),
    12: ("John E Nightingale",(1,0,6),"091043","105",171,"General office clerk"),
    18: ("Nils C Nilson",(1,0,4),"030643","105",171,"General office clerk"),
    29: ("Donald H Niven",(1,0,2),"020942","992",304,"Student"),
    32: ("Howard D Nixon",(1,1,10),"120543","180",171,"Salesperson to consumers"),
    33: ("William B Nixon",(5,3,62),"090442","579",175,"Mechanic or repairer, railroad and carshop"),
    34: ("George J Niznansky",(1,0,0),"230342","007",175,"Assayer, chemist, or metallurgist"),
}
EARLY, PADDED, UNMATCHED = {33,34}, {6,10,14}, {6,9,14,19}
LEADS = [
    ("newspaper","https://texashistory.unt.edu/ark:/67531/metapth566185/m1/11/",
     "Texas newspaper page: Dorothy Niewenhous Marsh","Portal to Texas History, University of North Texas Libraries","1950","Image 11; later name lead only",C),
    ("pioneer","https://downloads.densho.org/ddr-densho-147/ddr-densho-147-3-mezzanine-b3746ab05f.pdf#page=5",
     "Granada Pioneer: Toshio Ninomiya","Densho Digital Repository","1942-11","Image 5; different spelling, identity unverified",C),
    ("radio","https://leehite.org/callbooks/Spring_1940_Radio_Amateur_Callbook.pdf#page=195",
     "Radio Amateur Callbook, spring 1940","Radio Amateur Callbook (digitized by Lee Hite)","1940","Image 195, printed p. 187; not employment",C),
    ("engineer","https://govdocs.nebraska.gov/epubs/e6000/A001-1956.pdf#page=49",
     "Nebraska engineering and architecture registration directory","Nebraska public documents collection","1956","Image 49; postwar namesake lead",A),
    ("pacemaker","https://downloads.densho.org/ddr-densho-146/ddr-densho-146-14-mezzanine-9bbde62de1.pdf#page=3",
     "Pacemaker: wartime name mention","Densho Digital Repository","1942","Image 3; identity unverified",C),
    ("outpost","https://downloads.densho.org/ddr-densho-143/ddr-densho-143-55-mezzanine-a53d8d9480.pdf#page=2",
     "The Outpost: wartime name mention","Densho Digital Repository","1943-04-24","Image 2; identity unverified",C),
]


def validate_baseline(db, archive):
    selected={r["source_row_number"] for r in audit_dispositions(db,limit=500,single_attempt=True)["people"]
              if (r["source_page"],r["box_number"])==(PAGE,BOX)}
    if selected!=CASES.keys()|CARDS.keys():
        raise ValueError("Recheck the original Box 561 one-log dispositions.")
    fields={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in selected}
    if fields.keys()!=CARDS.keys()|UNMATCHED|{10}:
        raise ValueError("Recheck protected field eligibility.")
    for r,f in fields.items():
        basis="seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit"
        hits=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
              for m in f["matches"]]
        expected=[("name_agrees",*CARDS[r][2:4],"enlistment")] if r in CARDS else []
        ok=(len(hits)==1 and hits[0][0]!="name_agrees" and hits[0][1]=="201145") if r==10 else hits==expected
        if f["shared_identifier"] or f["comparison_basis"]!=basis or not ok:
            raise ValueError(f"Recheck protected comparison at row {r}.")
    names=[]
    ranks={6:"Pvt",10:"S/Sgt",11:"SP-6",14:"Capt-",17:"P-2",26:"",30:"P-2",31:"Caf-3"}
    for r,l,f,m,loc,rank in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,
        archive_location,rank_raw FROM source_records WHERE source_page=? AND box_number=?""",(PAGE,BOX)):
        if r in selected:
            if loc!=LOCATION or (r in ranks and (rank or "")!=ranks[r]):
                raise ValueError(f"Recheck printed location or grade at row {r}.")
            names.append(((PAGE,r),l,f,m))
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as f:
        bands,n,sha=count_candidate_prefixes(names,f)
    if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or {r for _,r in bands}!=selected:
        raise ValueError("Recheck pinned corpus and band eligibility.")
    for (_,r),c in bands.items():
        observed=(c["middle_agrees"]+c["middle_not_required"],c["middle_absent"],c["middle_differs"])
        if observed!=(CARDS[r][1] if r in CARDS else CASES[r].counts):
            raise ValueError(f"Recheck literal name band at row {r}.")
    old_factory=db.row_factory
    try:
        db.row_factory=sqlite3.Row
        prefixed,_=_eligible_rows(db,source_page=PAGE,row_start=26,row_end=26,include_waac_prefix=True)
    finally:
        db.row_factory=old_factory
    refs=[i for entries in prefixed.values() for i in entries]
    if len(refs)!=1 or refs[0].comparison_basis!=PRINTED_BASIS:
        raise ValueError("Recheck printed prefix eligibility.")
    hits,_,_,_=_verified_scan(archive,prefixed,ARMY_BULK_SHA256)
    if hits:
        raise ValueError("Recheck prefixed comparison.")


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate_baseline(db,archive)
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,PAGE,5,BOX),locator=f"Printed p. {PAGE}; Box {BOX}, {LOCATION}"),
        dict(army,key=P+"army",locator="Pinned Army extract; protected field and literal name band"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; date and civilian occupation field"),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",
               None,"June 13, 1942 establishment; individual appointment dates separate",A),
        source(P+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives and Records Administration",None,"Box 100; surname ranges only",A),
    ]
    for k,url,title,holder,date,locator,q in LEADS:
        docs.append(source(P+k,url,title,None,holder,date,locator,q))
    for img in sorted({card[4] for card in CARDS.values()}):
        docs.append(dict(codes,key=P+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"PDF image {img}; civilian occupation category"))
    cases={r:(c.name,BOX,OLD,2,c.identity,c.status,None,c.assessment,f"Box {BOX}: {c.follow}",("army",*c.refs),[])
           for r,c in CASES.items()}
    for r,(name,_,entry,code,img,label) in CARDS.items():
        day=historical_entry_date(entry)
        early=r in EARLY
        basis="documented_prewar" if early else "temporal_relation_uncertain"
        timing=("Recorded at Army entry before the formal establishment of OSS; no named employer or school, work dates or final civilian job."
                if early else "Recorded after OSS was established; no named employer or school or temporal link to the first OSS appointment.")
        match=f"The literal name and exact nonshared protected field match the {day} Army enlistment record."
        roles=[result(None,None,f"{label} (Army civilian category)","student" if code=="992" else "unknown",
                      "medium",A,f"Recorded {day}",basis,f"The matched Army card records civilian category {code}: {label.lower()}.",
                      timing,("army",f"code-{img}"),("tech","timeline"))]
        if early:
            roles.insert(0,result("army-org","United States Army","Army enlistment","military_assignment","high",A,
                       f"Enlistment on {day}; unit and end date unverified","documented_prewar",
                       f"The matched Army card records enlistment on {day}, before the formal establishment of OSS.",
                       "The card dates Army entry but not later postings, a transfer, or the immediate predecessor.",
                       ("army",),("tech","timeline"),start=day,location=(None,None,"United States")))
        follow=f"Box {BOX}: retrieve first OSS appointment, any intervening posting and named workplace or school."
        cases[r]=(name,BOX,OLD,2,"high_confidence",TEMPORAL if early else OCCUPATION,None,match,follow,
                  ("army","tech","timeline",f"code-{img}"),roles)
    out=assemble(db,started,completed,docs,[existing_org(db,P+"army-org",ARMY_ID)],cases,page=PAGE,prefix=P,
                 reviewer="Before OSS: Box 561 documentary review")
    out["bundle_version"]="b1297-box561-v1"
    for doc in out["sources"]:
        doc["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        band=CARDS[r][1] if r in CARDS else CASES[r].counts
        a.update(query_text=f"{cases[r][0]}: printed filing, protected and literal Army checks, exact and variant earlier work and archival research.",
                 query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Literal Army name band: {band[0]} compatible or initial not required, {band[1]} missing initial, {band[2]} differing initial. Records, not people.",
                 rejection_reasons=cases[r][7] if r in CASES else "No named civilian institution or immediate predecessor established by the card.")
    for u in out["person_updates"]:
        old,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if old in {"high","critical"}:
            u["archival_review_priority"]=old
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
