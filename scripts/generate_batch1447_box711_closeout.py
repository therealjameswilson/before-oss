"""Reconcile Box 711 across three index pages without promoting occupation codes to employers."""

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
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1298_box562_recheck import RESERVE_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, POSS, U, load_old

BOX, DATE, PREFIX = 711, "2026-12-06", "b1447-box711-"
OUT = ROOT / f"research/evidence-box711-closeout_batch-1447_{DATE}.json"
STEVE = (427,41)
CHOON = (427,37)
SILSBY = (428,1)
STELVIO = (428,3)
SILIANOFF = ("The Box 711 name and nonshared protected Army field agree. Two independent sports accounts corroborate "
             "Richmond and Army service for a distinctively named candidate; the Minnesota interview identifies 1943 Army "
             "training. The Army card supplies no usable birth year, so the sports biography is qualified and does not identify "
             "the separate, unnumbered Steve Sidianoff filing in Box 709.")
SILASUVAN = ("A federal handbook attributes a 1939 University of Michigan manuscript to a candidate with the distinctive "
             "indexed name in reversed order. The bibliography alone establishes neither an OSS link, enrollment, a degree, "
             "nor paid work. The manuscript and personnel jacket have not been inspected.")
OLIVER = ("The wartime board report and the index agree on the initialized name and protected service field, though "
          "the report and index show different grades. NPS and the obituary corroborate the wartime radio role. "
          "The board identifies the Enlisted Reserve Corps as the predecessor and dates the OSS assignment to June 1943.")

ROWS = {
    (426,34):("Leona L Siberman",4,U,ARCHIVE,"The printed spelling is Siberman. The movement note '?move t' does not identify a destination, employer, or other personnel filing.","Ask the archive to trace the movement annotation and retrieve the signed work statement.",()),
    CHOON:("Choon Silasuvan",2,POSS,ID,SILASUVAN,"Locate the cited 1939 manuscript, compare its author with the signed Box 711 appointment and look for a dated employment record.",("handbook",)),
    (427,38):("Raymond H Silbaugh",2,H,TEMPORAL,"The exact Army intake records a student grouping. It names no school or employer; this is not evidence of a transfer.","Retrieve the enrollment or signed work statement and first posting.",()),
    (427,39):("Jack M Silberman",2,H,TEMPORAL,"The exact Army card carries the pharmacist grouping, not a specific pharmacy, license or employer. Do not combine it with the separate Jack M Silver filing.","Find the dispensing employer and original service orders; corroborate the spelling.",()),
    (427,40):("Anne Silbert",2,U,ARCHIVE,"No independent dated work record was linked to the printed name. Similar spellings and later same-name records are inadequate.","Check the complete signed name and dated work or appointment statement.",()),
    STEVE:("Steve Silianoff",2,H,TEMPORAL,SILIANOFF,"Request the first OSS appointment and any active-duty or school orders; compare both jackets before considering an index linkage.",("peterson","hall","other-steve")),
    (427,42):("Sarah J Sillcocks",2,"confirmed",ARCHIVE,"Vassar's class record documents schooling, and institutional histories connect her to wartime government work. Neither supplies a named employer before her first wartime appointment.","Locate the signed employment statement and appointment date; do not move later Princeton work before OSS.",("sarah-vassar","sarah-nara","sarah-princeton")),
    (427,43):("Earl J Silliman",2,U,ARCHIVE,"No authoritative work record was independently tied to the initialized filing.","Verify the signed name, location, and dates before rechecking occupational records.",()),
    (427,44):("Chetman W Sillivent",3,U,ID,"The protected comparison missed. The extended-name and military-grade lead does not independently link a dated earlier job or Army posting to this row.","Compare the full signed name, original service evidence and work statement.",()),
    (427,45):("Carl Sillman",2,U,ID,"One literal-name Army card lacks a protected or independent documentary connection to this filing. Gerard I Sillman's record is separate.","Corroborate branch, full name and a second biographical identifier before using the card.",()),
    (427,46):("Gerard I Sillman",2,H,TEMPORAL,"The exact Enlisted Reserve Corps card carries the student grouping. The affiliation is a reserve event, not a named school, employer or active-duty report date.","Check first active-duty orders and the underlying enrollment or work record.",()),
    SILSBY:("Oliver M Silsby",4,"confirmed",TEMPORAL,OLIVER,"Find the Reserve Corps entry date, original duty orders and a signed pre-Army work statement. Treat the Area C course as OSS training.",("silsby-nps","silsby-post","silsby-board")),
    (428,2):("Louis J Silva",4,H,TEMPORAL,"The exact August 1941 Army comparison supplies the compositors and typesetters category. COI already existed, and no printing firm or individual OSS sequence is documented.","Check the printing employer, first military orders and any actual COI link.",("chronology",)),
    STELVIO:("Stelvio Silvani",4,H,OCC,"The exact June 1941 intake predates both COI and OSS; the Army grouping records general farm labor without naming a farm or owner.","Check the named farm and first posting. Preserve M/SGT as a printed index grade, not the rank at intake.",("chronology",)),
    (428,4):("Fernando A Silveire",4,U,ARCHIVE,"The indexed spelling is Silveire. Similar surname variants and foreign service leads did not establish the same person or a named earlier affiliate.","Use the signed surname and original appointment to verify any language variant or service.",()),
    (428,5):("Irwin S Silver",4,H,TEMPORAL,"The exact Enlisted Reserve Corps card gives a salespersons grouping, not a shop, company or active-duty date.","Locate the earlier employer and first duty orders; do not infer a particular product or firm.",()),
    (428,6):("Jack M Silver",4,H,TEMPORAL,"The exact Enlisted Reserve Corps card carries the student grouping; no school or employer is identified. It does not identify Jack M Silberman.","Locate the actual school or earlier employer and compare the first appointment orders.",()),
    (428,7):("Augusta Silverman",4,U,ARCHIVE,"Same-name references did not supply independent OSS linkage and dated previous work.","Obtain the full signed name and work history before matching a directory entry.",()),
    (428,8):("Gerald S Silverman",4,U,ID,"The eligible protected comparison missed; later and similar-name career records do not establish an earlier workplace for this filing.","Verify the original field and signed name, then check dated work before the first appointment.",()),
    (428,9):("Milton Silverman",4,H,TEMPORAL,"The matching protected card, not the literal-name set, supplies the lithographers classification. No firm is named; the later wine researcher is not securely linked.","Identify the contemporaneous printing employer and first orders before connecting published careers.",()),
}

# Record dates and occupation codes only. No protected identifiers here.
CARDS = {
    (427,38):("030144","992",ENTRY,304,"Student category; school not identified","student"),
    (427,39):("090442","025",ENTRY,171,"Pharmacists","unknown"),
    STEVE:("150243","000",ENTRY,None,None,None),
    (427,46):("041242","992",RES,304,"Student category; school not identified","student"),
    (428,2):("190841","444",ENTRY,173,"Compositors and typesetters","unknown"),
    STELVIO:("170641","316",ENTRY,172,"Farm hands, general farms","unknown"),
    (428,5):("141242","175",RES,171,"Salespersons","unknown"),
    (428,6):("030942","992",RES,304,"Student category; school not identified","student"),
    (428,9):("181143","446",ENTRY,173,"Lithographers","unknown"),
}
MISSES = {(427,44),SILSBY,(428,8)}
RANKS = {STEVE:"SGT",SILSBY:"CPL",(428,2):"SGT",STELVIO:"M/SGT",(428,6):"PFC",(428,9):"PFC"}
LITERALS = {(427,38):1,(427,39):1,STEVE:1,(427,45):1,(427,46):1,
            (428,2):4,STELVIO:1,(428,5):1,(428,6):1,(428,9):13}


def verify(db, archive):
    rows = db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(row)[:6] for row in rows] == [
        (pg,r,d[0],RANKS.get((pg,r),""),"?move t" if (pg,r)==(426,34) else "","230/86/40/06")
        for (pg,r),d in ROWS.items()]
    ids, diag = plan(db,426,428,True)
    selected = {k:(v["page"],v["row"]) for k,v in diag.items() if (v["page"],v["row"]) in ROWS}
    assert len(selected)==12 and set(selected.values())==CARDS.keys() | MISSES
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]=="exact_eight_digit" for k in selected)
    observed = {}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        pos = selected.get((card.source_record_id,card.person_id))
        if pos:
            assert pos not in observed
            observed[pos] = (card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
            if pos==STEVE:
                assert card.birth_year_code=="00"  # No usable year, not agreement with the biography.
    assert observed=={pos:("name_agrees",dt,code,layout) for pos,(dt,code,layout,*_) in CARDS.items()}
    counts = {}
    for i in range(0,len(rows),12):
        probes = {f"{pg}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                  for pg,r,_,_,_,_,s,f,m,x,v in rows[i:i+12]}
        for k,hits in scan_name_leads_bounded(archive,probes).items():
            assert not hits.saturated
            if hits.leads:
                counts[tuple(map(int,k.split(":")))] = len(hits.leads)
    assert counts==LITERALS


def roles(pos):
    out = []
    if pos in CARDS:
        dt,_,layout,page,label,kind = CARDS[pos]
        date = historical_entry_date(dt)
        reserve = layout==RES
        basis = EARLY if pos==STELVIO else OPEN
        timing = ("The June 1941 intake precedes both COI and formal OSS; the first posting and individual transfer remain undocumented."
                  if pos==STELVIO else
                  "The August 1941 intake predates formal OSS but not COI. The card does not establish any COI connection or his last assignment."
                  if pos==(428,2) else
                  "A dated reserve event is not evidence of reporting to active duty, a first unit, or transfer to OSS."
                  if reserve else "The card dates intake, not the first permanent posting or the individual OSS appointment.")
        out.append(result("erc" if reserve else "army","Enlisted Reserve Corps" if reserve else "U.S. Army",
            "Enlisted Reserve Corps entry" if reserve else "Army intake; initial posting not established",
            "military_assignment","high",A,"Dated reserve card event only" if reserve else "Dated Army card event only",basis,
            f"The matching {'reserve' if reserve else 'Army'} card dates the recorded event to {date}.",timing,("army","tech"),
            ("chronology",) if pos in {STELVIO,(428,2)} else (),start=date))
        if label:
            out.append(result(None,None,label,kind,"medium",A,"Civilian classification on the dated card",basis,
                f"The Army technical manual gives the civilian grouping: {label}.",
                "Student classification only; no institution, degree or workplace is recorded." if kind=="student" else
                "The code does not name a workplace, license, exact duties or a military specialty.",
                ("army",f"code{page}")))
    if pos==STEVE:
        out.extend([
            result("richmond","University of Richmond","Student and collegiate football player","student","medium",C,
                "1941 and 1942 seasons; exact attendance dates are not established",EARLY,
                "Peterson and the Pennsylvania Sports Hall of Fame place Silianoff at the University of Richmond in 1941 and 1942.",
                "The sources document college athletics before the matched February 1943 Army record. They do not establish paid campus work.",
                ("peterson","hall"),("army",),start="1941",end="1942",location=("Richmond","Virginia","United States")),
            result("minnesota","University of Minnesota","U.S. Army specialized training at the University of Minnesota",
                "military_assignment","medium",C,"Reported in 1943, before the later overseas assignment",OPEN,
                "Peterson places Silianoff at the University of Minnesota in 1943 in a U.S. Army specialized training program.",
                "This is military training at a university, not civilian employment or the postwar degree program. No order fixes its relation to entry into OSS.",
                ("peterson",),("army","hall","dakota"),start="1943",location=("Minneapolis","Minnesota","United States")),
        ])
    return out


def docs(pg,p,old):
    idx,army,tech,code = official()
    first,last = {426:(34,34),427:(37,46),428:(1,9)}[pg]
    out = [dict(index_doc(idx,p,pg,first,BOX),locator=f"Printed p. {pg}, rows {first}–{last}; location 230/86/40/06")]
    if pg==426:
        return out
    out.extend([dict(army,key=p+"army",locator="Box 711 comparison with official Army bulk series; protected fields withheld"),
                dict(tech,key=p+"tech",locator="PDF images 44–46; verified dated intake and reserve layouts")])
    for page in ((171,304) if pg==427 else (171,172,173,304)):
        out.append(dict(code,key=p+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",
                        locator=f"PDF image {page}; wartime civilian occupation code table"))
    prior = {s["key"]:s for b in old for s in b["sources"]}
    if pg==427:
        out.append(dict(index_doc(idx,p,427,7,709),key=p+"other-steve",
                        locator="Printed p. 427, row 7; Steve Sidianoff, Box 709. Not independently linked to Box 711."))
        records = [
            ("handbook","https://files.eric.ed.gov/fulltext/ED059143.pdf#page=339","Area Handbook for Thailand",
             "John W. Henderson and others, Foreign Area Studies, American University",
             "U.S. Government Printing Office / ERIC","1971",
             "PDF image 339, bibliography; 1939 University of Michigan manuscript under the reversed candidate name",B),
            ("peterson","https://cdn2.sportngin.com/attachments/document/0088/7752/1966_Book_Complete.pdf#page=27",
             "Silianoff’s ‘Tough Policy’ Brings Respect","Ted Peterson","Minnesota Football Journal","1966",
             "Printed p. 26; interview and account of Richmond athletics, 1943 Army-sponsored Minnesota training and later overseas work",C),
            ("hall","https://paeastborosshof.com/inductees-1993/","Inductees 1993: Steve Silianoff",
             "Pennsylvania Sports Hall of Fame, East Boros Chapter","Pennsylvania Sports Hall of Fame, East Boros Chapter",None,
             "Silianoff entry; Richmond 1941–42, wartime service and a separate postwar Minnesota athletic record",B),
            ("dakota","https://www.dakotahistory.org/images/PDF/South_St_Paul_Voice_History_Archive_by_Lois_Glewwe.pdf#page=96",
             "South St. Paul Voice History Archive","Lois Glewwe","Dakota County Historical Society",None,
             "PDF image 96; background on the candidate's college athletics and Army service. Its coarse starting year is not used as an intake date.",C),
        ]
        aliases = (("sarah-vassar","sillcocks-vassar-b875"),("sarah-nara","sillcocks-nara-blog-b875"),
                   ("sarah-princeton","sillcocks-princeton-b875"))
    else:
        records = [
            ("chronology","https://www.archives.gov/research/military/ww2/oss","OSS Records","National Archives",
             "National Archives",None,"History section; agency formation dates for COI and formal OSS",A),
            ("silsby-board","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=61",
             "War Department Personnel Board: minutes of examination of OSS personnel at Bari",
             "Secretary of War's Personnel Board","Hoover Institution Library & Archives, M. Preston Goodfellow papers","1944-05-17",
             "HIA-GOODFELLOW-4-A-9-9-9, PDF image 61, printed p. 62, entry LXXXVIII. Protected field withheld.",A)]
        aliases = (("silsby-nps","silsby-nps-b876"),("silsby-post","silsby-wpost-b876"))
    out.extend(dict(prior[key],key=p+alias) for alias,key in aliases)
    out.extend(source(p+k,url,title,creator,pub,dt,loc,q) for k,url,title,creator,pub,dt,loc,q in records)
    return out


def revise(b,pg,p,old):
    def add(kind,key,**edits):
        item, = (x for bundle in old for x in bundle[kind] if x["key"]==key)
        b[kind].append(dict(item,**edits))

    def links(*keys,context=()):
        return [dict(source_key=p+k) for k in keys]+[dict(source_key=p+k,support_type="context_only") for k in context]

    if pg==427:
        add("claims","identity-steve-silianoff-b875",identity_match_assessment=SILIANOFF,match_notes=SILIANOFF,
            evidence_paraphrase="The protected Army match agrees on the distinctive name but carries no usable birth year. "
                               "Both football accounts place their candidate at Richmond and describe wartime Army service.",
            temporal_assessment="The football sources are retrospective. The dated intake does not establish his eventual OSS appointment.",
            sources=links("index","army",context=("peterson","hall","dakota","other-steve")))
    if pg==428:
        add("affiliations","silsby-us-army-immediate-b876",organization_key=p+"erc",
            organization_name_as_found="Enlisted Reserve Corps",role_title="Enlisted Reserve Corps service",
            occupation=None,end_date="1943-06",date_precision="Month of the OSS assignment; Reserve Corps entry date not specified",
            claim_confidence="confirmed",source_quality=A,
            research_notes="The 1944 board report records Army entry on February 3, 1943 and an OSS assignment in June 1943. "
                           "It names the Enlisted Reserve Corps as predecessor but does not date joining the reserve. "
                           "The Area C school was within OSS; it is not the immediate predecessor.")
        add("claims","identity-oliver-silsby-b876",identity_match_assessment=OLIVER,match_notes=OLIVER,
            evidence_paraphrase="The wartime board record matches the indexed initialized name and protected field. "
                               "NPS and the obituary identify the same wartime radio operator.",
            temporal_assessment="The board's private first class and the index's corporal are grades in different records, not proof of rank at induction.",
            source_quality=A,sources=links("index","silsby-board",context=("silsby-nps","silsby-post")))
        add("claims","immediate-army-oliver-silsby-b876",identity_match_assessment=OLIVER,match_notes=OLIVER,
            claim_text="Oliver M. Silsby transferred from the Enlisted Reserve Corps to OSS in June 1943.",
            evidence_paraphrase="The board report distinguishes Army entry in February 1943 from the June OSS assignment and names the Enlisted Reserve Corps as the predecessor.",
            temporal_assessment="Explicit predecessor and month of OSS assignment. The earlier reserve entry date and last civilian employer remain undocumented.",
            claim_confidence="confirmed",source_quality=A,
            sources=links("silsby-board",context=("index","silsby-nps","silsby-post")))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory = sqlite3.Row
    verify(db,archive)
    old = [load_old(name) for name in (
        "evidence-page427-sienkiewicz-sillman-review_batch-875_2026-10-17.json",
        "evidence-page428-silsby-simila-review_batch-876_2026-10-17.json")]
    fields = ("sources","organizations","affiliations","claims","person_updates","research_attempts")
    reviewer = "Before OSS: Box 711 documentary review"
    out = dict(bundle_version=PREFIX+"v1",reviewer=reviewer,**{k:[] for k in fields})
    for pg in (426,427,428):
        p = PREFIX+f"p{pg}-"
        orgs = [] if pg==426 else [existing_org(db,p+key,oid) for key,oid in (("army",ARMY_ID),("erc",RESERVE_ID))]
        if pg==427:
            orgs.extend([
                organization(p+"richmond","University of Richmond","university",city="Richmond",state_or_region="Virginia",
                             normalization_notes="Period institutional name in both biographical sources; not a documented employer for this person."),
                existing_org(db,p+"minnesota","ff7cb25b-8c28-5acc-89a6-1615f44864fc"),
            ])
        cases = {r:(name,BOX,ARCHIVE,n,identity,status,None,why,f"Box {BOX}: {follow}",
                    (*refs,*(("army",) if pg!=426 else ())),roles((pg,r)))
                 for (g,r),(name,n,identity,status,why,follow,refs) in ROWS.items() if g==pg}
        bundle = assemble(db,started,completed,docs(pg,p,old),orgs,cases,prefix=p,reviewer=reviewer,page=pg,access_date=DATE)
        for r,u,a in zip(cases,bundle["person_updates"],bundle["research_attempts"],strict=True):
            pos = (pg,r)
            name,_,_,_,why,_,refs = ROWS[pos]
            a.update(query_variant_type="box711_documentary_review",
                     query_text=f"{name}: printed filing, eligible protected comparison, bounded literal-name review and targeted career sources."
                     +(" Documentary references: "+", ".join(refs)+"." if refs else ""),
                     rejection_reasons=why,candidate_sources_rejected=(
                         LITERALS[pos]-1 if pos in {(428,2),(428,9)} else int(pos in {CHOON,(427,45)})))
            priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"] = priority
        revise(bundle,pg,p,old)
        for k in fields:
            out[k].extend(bundle[k])
    return out


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+name,type=kind,required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
