"""Review Box 676 and reconcile Santina's three printed initials."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, EARLY, ENTRY, OPEN, RES

DATE,BOX,PAGE,P="2026-12-05",676,408,"b1412-box676-"
OUT=ROOT/f"research/evidence-box676-closeout_batch-1412_{DATE}.json"
REVIEWER="Before OSS: exact Army fields, civilian code limits and wartime interview"
F,H,U,X,PR="confirmed","high_confidence","unresolved","conflicting","probable"
ID,CONFLICT,OCC="needs_identity_review","conflicting_sources","occupation_only_found"
SANTINA=("The complete protected field and the May 18, 1942 Army entry date agree across the Army card and the OSS board interview. "
         "The uncommon given name and surname also agree. The index prints F, the Army card prints E and the interview prints B.")
SANNIT=("The uncommon name and exact nonshared field favor the Army match, but the card prints N and the index prints M. "
        "A later university publication credits a Daniel M. Sannit without connecting him to this wartime sequence.")
PAIR="b1412-sangari-sanzari-possible-variant"
PAIR_BASIS=("The nearby Alfred N. Sangari and Alfred N. Sanzari entries share an uncommon initialized name "
            "with one surname letter different and the same printed grade. No signed record or shared protected field connects them. "
            "The two filings are possible variants and remain separate.")
ROWS={
 25:("Henry C Sanford","CPL",ARCHIVE,H,TEMPORAL,("code171",),
     "The complete nonshared field and one literal name agree on October 1944 Army intake. The commercial-art category does not name an employer or show when OSS service began.",
     "Find a dated studio, employer or freelance record and the first OSS appointment; do not assume this late intake preceded it."),
 26:("Jay R Sanford","CPL",ARCHIVE,U,ARCHIVE,(),
     "The complete field and bounded literal search both miss. There is no corroborated warrant to select one of the nearby Sanford biographies.",
     "Request the signed name, service field and earlier work entries in the jacket."),
 27:("Lyle Sanford","S SGT",ARCHIVE,H,ARCHIVE,("code174",),
     "The full nonshared field and single literal name agree on January 1942 Army entry. The card groups several metalworking trades.",
     "Find the specific trade, shop, employer and original dated Army-to-OSS orders."),
 28:("Robert N Sanford","",ARCHIVE,U,ARCHIVE,(),
     "The index has no grade or comparable Army field. No earlier employer in the reviewed material is independently tied to this profile.",
     "Identify the person from the signed appointment and a second date or institution."),
 29:("Thomas J Sanford","PFC",ARCHIVE,H,TEMPORAL,("code171",),
     "The exact field selects one of four initialized Army candidates. The February 1943 category is file clerk, not a named employer.",
     "Find the filing office or business and the original posting and OSS dates."),
 30:("Alfred N Sangari","SGT",ARCHIVE,U,ARCHIVE,(),
     PAIR_BASIS,
     "Compare the original signed Box 676 and Box 677 jackets. Do not assign Sanzari's occupation to Sangari."),
 31:("Eugene Sanguinetti","1ST LT",ARCHIVE,U,ARCHIVE,(),
     "Several similarly named men appear in later or unrelated records. No two independent clues establish this officer's commission or pre-OSS employment.",
     "Find the original commission, then compare a dated civilian or unit source with matching identifiers."),
 32:("Melvin E Sangwin","T-4",ARCHIVE,H,ARCHIVE,(),
     "The full unshared field dates Army entry to May 1942. The card's residual civilian code is not a named profession or proof of unemployment.",
     "Find the original earlier work statement and earliest Army posting. The adjacent Sangwin filing remains separate."),
 33:("Virginia B Sangwin","CAF-5",ARCHIVE,U,ARCHIVE,(),
     "The exact initialized civilian filing does not establish a relationship to the adjacent military filing, and no independent workplace was found.",
     "Obtain the signed CAF-5 appointment; verify earlier employment without using family or surname inference."),
 34:("William C Sankey","CAPT",ARCHIVE,U,ID,(),
     "One literal initialized Army lead lacks a corresponding full field or a dated commission for this filing.",
     "Find the signed appointment and an independent date, branch or unit before assigning earlier work."),
 35:("Victor L Sanko","T-4",ARCHIVE,H,TEMPORAL,("code174",),
     "The exact field and literal name agree on October 1942 reserve entry. The machine-shop category does not name a shop, and reserve entry does not date activation.",
     "Find the activation and transfer orders and a source naming the earlier shop or employer."),
 36:("Charles R Sanneman","PFC",ARCHIVE,U,ARCHIVE,(),
     "No bounded literal match or independently tied posting attributes a dated pre-OSS role to this indexed name.",
     "Find a signed name and comparable original field, then a dated earlier appointment."),
 37:("Daniel M Sannit","PFC",ARCHIVE,PR,ID,("code304","isr"),
     SANNIT,"Confirm the signed initial and Army chronology before naming a school or accepting a specific pre-OSS employer."),
 38:("Thomas R Sansone","PFC",ARCHIVE,H,TEMPORAL,("code175",),
     "The exact field and one initialized name agree on October 1942 Army intake. A residual mechanic or repair-worker category does not identify a shop.",
     "Find the named employer and the dated Army detail to OSS."),
 39:("Edward G Santangelo","CPL",ID,X,CONFLICT,(),
     "The full Army field belongs to a substantively different name. Neither of two initialized literal leads agrees on the field or an independent posting.",
     "Reconcile the signed name and field; withhold both the different card's driver category and the uncorroborated literal records."),
 40:("Marcello L Santarelli","PVT",ARCHIVE,U,ID,(),
     "A single initialized literal Army lead has no comparable full field or an independent dated posting to match this index entry.",
     "Find a signed personnel record and verify the original field before attributing the literal candidate's occupation."),
 41:("Jordan F Santina","CPL",ARCHIVE,F,OCC,("board","code172"),
     SANTINA,"Locate a pre-May 1942 employer record and dated orders for any unit between basic training and the August 1943 OSS assignment."),
}
CARDS={
 25:("name_agrees","311044","044",ENTRY),27:("name_agrees","060142","486",ENTRY),
 29:("name_agrees","220243","117",ENTRY),32:("name_agrees","010542","999",ENTRY),
 35:("name_agrees","311042","678",RES),37:("middle_disagreement","290443","992",ENTRY),
 38:("name_agrees","141042","583",ENTRY),39:("name_conflict","230143","736",ENTRY),
 41:("middle_disagreement","180542","227",ENTRY),
}
LITERALS={25:1,27:1,29:4,32:1,34:1,35:1,38:1,39:2,40:1}
OCCUPATIONS={
 25:("code171","Commercial artists category"),
 27:("code174","Blacksmiths, forgemen and hammermen category"),
 29:("code171","File clerks category"),
 35:("code174","Machine-shop and related work, not elsewhere classified"),
 37:("code304","Student category on the Army card"),
 38:("code175","Mechanics and repair workers, not elsewhere classified"),
}
SANTINA_ROLES=(
 ("army","U.S. Army","Army entry","military_assignment","Date of Army entry, not that of a particular posting",
  "The contemporary OSS interview and the Army card both place Army entry on May 18, 1942.",
  "The interview dates OSS assignment to August 1943, not to the Army intake date.",("army","board"),"1942-05-18"),
 ("army","U.S. Army","Infantry basic training","military_assignment","After Army entry in May 1942; training dates not recorded",
  "The wartime interview records infantry basic training after Army entry.",
  "It does not name a training post, date a particular assignment, or establish that training directly preceded OSS.",("board",),None),
 (None,None,"Waiter","unknown","Civilian work before May 1942 Army entry",
  "The wartime interview identifies Santina's civilian work as waiting tables; his Army card independently has the waiting-tables code.",
  "Neither source names a restaurant, the employer, or the precise dates of civilian work.",("board","army","code172"),None),
)


def verify(db,archive):
    printed=db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),
        coalesce(notes_raw,''),archive_location FROM source_records
        WHERE source_page=? AND box_number=? ORDER BY 1""",(PAGE,BOX)).fetchall()
    assert printed==[(r,*v[:2],"","230/86/40/01") for r,v in ROWS.items()]
    indexed,review=plan(db,PAGE,PAGE,True)
    selected={k:v["row"] for k,v in review.items() if v["row"] in ROWS}
    assert set(selected.values())==set(CARDS)|{26}
    assert all(review[k]["comparison_basis"]=="exact_eight_digit" and not review[k]["shared_identifier"] for k in selected)
    seen={}
    for card in _verified_scan(archive,indexed,ARMY_BULK_SHA256)[0]:
        if r:=selected.get((card.source_record_id,card.person_id)):
            assert r not in seen
            seen[r]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
            if r in {37,41}:
                assert tuple(_tokens(card.army_name))=={37:("SANNIT","DANIEL","N"),41:("SANTINA","JORDAN","E")}[r]
    assert seen==CARDS
    probes={str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(last,first,mi,suffix))))),field or "",True)
         for r,last,first,mi,suffix,field in db.execute("""SELECT source_row_number,last_name,first_name,
         middle_name_or_initial,suffix,serial_number_normalized FROM source_records WHERE box_number=?""",(BOX,))}
    names=scan_name_leads_bounded(archive,probes)
    assert {int(r):len(v.leads) for r,v in names.items() if v.leads}==LITERALS
    assert not any(v.saturated for v in names.values())
    assert sorted(v.digit_differences for v in names["39"].leads)==[7,8]


def documents():
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,PAGE,25,BOX),locator="Printed p. 408, rows 25–41; Box 676"),
          dict(index_doc(idx,P,409,2,677),key=P+"peer-index",locator="Printed p. 409, row 2; Box 677, Alfred N. Sanzari"),
          dict(army,key=P+"army",locator="Exact, comparison and literal-name review; protected fields withheld"),
          dict(tech,key=P+"tech",locator="PDF images 45–46 and 48; entry, civilian category and reserve card layout")]
    for pg,label in ((171,"commercial artists and file clerks"),(172,"waiters and waitresses outside private families"),
                     (174,"blacksmiths and machine-shop workers"),(175,"mechanics and repair workers"),(304,"students, code 9-92")):
        docs.append(dict(code,key=P+f"code{pg}",stable_url=code["stable_url"]+f"#page={pg}",locator=f"PDF image {pg}: {label}"))
    docs.append(dict(source(P+"board","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=35",
         "OSS board of officers personnel interview report","Office of Strategic Services",
         "Hoover Institution Library & Archives","1944",
         "PDF image 35, interview XXVI, Jordan B. Santina; Army entry, training, civilian work, and assignment month",A),
         archival_identifier="HIA-GOODFELLOW-4-A-9-9-9"))
    docs.append(source(P+"isr","https://cdn.isr.umich.edu/pubFiles/historicPublications/Thechosenfewastudyofdiscrimination_2711_.PDF#page=5",
         "The Chosen Few: A Study of Discrimination in Executive Selection","Robert P. Quinn, R. K. Kalin, J. M. Tabor and L. K. Gordon",
         "Institute for Social Research, University of Michigan","1968",
         "PDF image 5, foreword credits Daniel M. Sannit; postwar context only",C))
    old=json.loads((ROOT/"research/evidence-page409-santulli-sarris-review_batch-838_2026-10-16.json").read_text())
    for ref,key in (("sanzari-tribute","sanzari-congressional-record-b838"),("sanzari-oral-history","sanzari-family-history-b838")):
        prior,=(item for item in old["sources"] if item["key"]==key)
        docs.append(dict(prior,key=P+ref))
    return docs


def roles(r):
    if r==41:
        return [result(org,name,title,kind,"high",A,precision,EARLY,statement,timing,support,start=start)
                for org,name,title,kind,precision,statement,timing,support,start in SANTINA_ROLES]
    if r not in OCCUPATIONS and r!=32:
        return []
    date=historical_entry_date(CARDS[r][1])
    reserve=r==35
    earlier=r in {27,32}
    grade="medium" if r==37 else "high"
    basis=EARLY if earlier else OPEN
    timing=("Reserve entry is documented; activation and an OSS transfer are not."
            if reserve else "This Army card does not establish a unit or an OSS accession date.")
    if r==37:
        timing+=" Identity remains qualified because the middle initial differs."
    records=[result("army","Enlisted Reserve Corps" if reserve else "U.S. Army",
              "Enlisted Reserve Corps entry" if reserve else "Army intake; first posting not dated",
              "military_assignment",grade,A,"Army entry field, not OSS accession",basis,
              f"The attributable card {'records reserve entry' if reserve else 'records Army intake'} on {date}.",
              timing,("army","tech"), start=date)]
    if r in OCCUPATIONS:
        ref,title=OCCUPATIONS[r]
        records.append(result(None,None,title,"student" if r==37 else "unknown","medium",A,
            "Civilian category reported at Army intake",basis,
            f"The matching card records the civilian category: {title}.",
            "The code does not identify an employer or school, exact duties, or when civilian work stopped.",
            ("army",ref)))
    return records


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    orgs=[existing_org(db,P+"army",ARMY_ID)]
    cases={r:(name,BOX,old,6 if r==26 else 5,who,status,["Jordan B Santina","Jordan E Santina"] if r==41 else None,
              match,f"Box 676: {follow}",("army",*refs,*(("peer-index","sanzari-tribute") if r==30 else ())),roles(r))
          for r,(name,_,old,who,status,refs,match,follow) in ROWS.items()}
    docs=documents()
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE,access_date=DATE)
    ids={}
    for a,(r,row) in zip(b["research_attempts"],ROWS.items(),strict=True):
        ids[r]=a["person_id"]
        a.update(query_variant_type="box676_documentary_review",
                 query_text=f"{row[0]}: printed row, exact and bounded name probes where applicable; "+", ".join(row[5]),
                 candidate_sources_rejected=int(r in {26,31,34,37,39,40}),rejection_reasons=row[6])
    for r,key,refs,grade,visibility in (
        (37,"identity-daniel-m-sannit-b837",("army","isr"),"medium","publish_qualified"),
        (39,P+"conflict-santangelo",("army",),"conflicting","conflicting"),
        (41,"identity-jordan-f-santina-b837",("army","board"),"confirmed","published"),
    ):
        match=ROWS[r][6]
        b["claims"].append(dict(key=key,person_id=ids[r],claim_type="identity",
            claim_text=match,evidence_paraphrase=match,identity_match_assessment=match,match_notes=match,
            temporal_assessment="The wartime interview places the OSS assignment in August 1943; it does not specify an exact day."
                if r==41 else "These comparisons do not establish the time of OSS entry or civilian employment.",
            source_quality=A,claim_confidence=grade,publication_status=visibility,
            sources=[dict(source_key=P+ref) for ref in ("index",*refs)]))
    for u in b["person_updates"]:
        if u["person_id"]==ids[39]:
            u["archival_review_priority"]="critical"
        if u["person_id"] in {ids[37],ids[41]}:
            u["archival_review_priority"]="high"
    prior,=db.execute("SELECT identity_evidence FROM person_entities WHERE person_id=? AND possible_duplicate_group IS NULL",
                     ("caff86ae-4b70-5344-9b3d-8e2f71c81243",)).fetchone()
    pair_rows=db.execute("""SELECT source_page,source_row_number,display_name,rank_raw,
                    coalesce(serial_number_normalized,'')!='' FROM source_records
                    WHERE (source_page,source_row_number) IN ((408,30),(409,2)) ORDER BY 1,2""").fetchall()
    assert pair_rows==[(408,30,"Alfred N Sangari","SGT",0),(409,2,"Alfred N Sanzari","SGT",1)]
    peer=assemble(db,started,completed,docs,orgs,{2:("Alfred N Sanzari",677,OCC,5,H,OCC,None,
          prior+" "+PAIR_BASIS,
          "Compare the Box 676 and Box 677 signed jackets. Keep the exact-name Sanzari occupation separate; find the named sheet-metal employer.",
          ("peer-index","sanzari-tribute","sanzari-oral-history"),[])},prefix=P,reviewer=REVIEWER,page=409,access_date=DATE)
    a,=peer["research_attempts"]
    a.update(query_variant_type="cross_box_possible_variant",
             query_text="Compare the two near-identical Sergeant filings, 1973 congressional tribute and recorded company history.",
             rejection_reasons=PAIR_BASIS)
    b["research_attempts"].append(a)
    b["person_updates"].extend(peer["person_updates"])
    for u in b["person_updates"]:
        if u["person_id"] in {ids[30],a["person_id"]}:
            u.update(possible_duplicate_group=PAIR,archival_review_priority="critical")
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
