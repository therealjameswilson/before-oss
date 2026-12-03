"""Finish Box 581 and document selected Box 582 service and civilian context."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import historical_entry_date
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, HQ, IDENTITY, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1316_box580_closeout import CASES as PREVIOUS

DATE = "2026-12-03"
OUT = ROOT / f"research/evidence-box581-closeout_batch-1317_{DATE}.json"
U, H, AMB, PROB, CF, CS = "unresolved", "high_confidence", "ambiguous", "probable", "conflicting", "conflicting_sources"
PAGET, PAJAK, PALANS, PALLES, PALLESCKI, CARTER, HIRAM, JACK = 35502, 35513, 35515, 35525, 35526, 35532, 35610, 35611
BOOK = "https://dokumen.pub/project-eagle-john-s-micgiel-ksika.html"
NPS = "https://www.nps.gov/parkhistory/online_books/oss/chap9.pdf#page=11"
WAR_DIARY = "https://digitalcollections.hoover.org/internal/media/dispatcher/334454/full#page=28"


def box_of(locator):
    return 581 if 35501 <= locator <= 35525 else 582


def location_of(locator):
    return f"230/86/38/0{box_of(locator)-580}"


# Printed filing, before/after status, and the specific finding or reason to defer.
CASES = {
    35501:("William R Page","Pfc",ARCHIVE,2,AMB,IDENTITY,
           "No exact protected-field Army match. Nine literal Army name matches retain the R initial; the grade alone does not distinguish them.",
           "Find a signed middle name, branch, and earlier assignment or employer.",()),
    PAGET:("Francis K Paget",None,IDENTITY,2,AMB,IDENTITY,
           "Francis King Paget's memoir documents Socony-Vacuum in Hong Kong and a 1943 transfer to General Petroleum Corporation. The memoir and the postwar university catalog do not link the writer to the clipped 'aka Larr' index entry. Neither company is assigned to this OSS filing.",
           "Obtain the full cross-reference and signed OSS appointment; compare identity and dates with the two separate oil-company posts.",("paget","paget-catalog")),
    35503:("Roy G Pagnello","2nd Lt",ARCHIVE,2,AMB,IDENTITY,
           "The padded Army comparison is empty. One name-compatible Army record lacks a link from the printed officer field; a possible commission does not establish that link.",
           "Find the signed commission, earlier military records and first OSS order.",()),
    35504:("Louis E Pahigeanis","T-4",ARCHIVE,2,U,ARCHIVE,
           "The PDF prints Pahigeanis. Neither the exact protected comparison nor the literal Army band supplies corroboration.",
           "Request the signed spelling, any documented variants, and prior service or civilian work.",()),
    35509:("Jason Paige Jr.",None,ARCHIVE,2,U,ARCHIVE,
           "The forename cell includes Jr. The literal Army name band is empty. A namesake without the suffix does not identify the filing.",
           "Find the signed name with suffix and dated work or service record.",()),
    35510:("Mary S Painter","P-2",ARCHIVE,2,U,ARCHIVE,
           "The printed S and P-2 distinguish this filing from Mary J. Painter's T-5 entry. The auxiliary card and Albright evidence for Mary J. are not transferred.",
           "Find the full signed middle name and dated civilian appointment.",("mary-j-index",)),
    35512:("Robert L Painter",None,ARCHIVE,2,AMB,IDENTITY,
           "The protected-field comparison is empty and seven literal Army records fit the L initial. None is attributed without another identifier.",
           "Obtain the signed full name and second corroborating identifier before looking for pre-service work.",()),
    PAJAK:("Jozef Pajak","Sgt",ARCHIVE,2,AMB,IDENTITY,
           "Micgiel's archival account identifies an Alexander radio operator, Józef Pająk, under another name and reports compelled German military service ending in 1944. It gives senior private, whereas the index prints Sgt; the derivative roster gives a different grade and is not independent. No prior assignment is published for the indexed person until the original alias and dates reconcile the filings.",
           "Request RG 226 Entry 210, Box 5, Folder 29, and compare the Alexander report (Box 38, WN 00663–00665) and the Box 581 jacket. Verify the alias, rank chronology and first Polish or OSS appointment separately.",
           ("micgiel","universitas","alexander","derivative")),
    35514:("Thomas P Palades",None,ARCHIVE,2,U,ARCHIVE,
           "The PDF prints Palades, distinct from Paledes. No literal name match or signed variant associates this filing with the nearby Nicholas or Stephen records.",
           "Check the original signature before normalizing the surname or attributing any work.",()),
    PALANS:("Gus Palans",None,ARCHIVE,2,H,ARCHIVE,
           "The uncommon indexed name is bridged to wartime T/5 Gus L. Palans by the Greek Group II roster and the earlier NPS history. The single compatible Army name-band candidate lacks a protected field on the index line; its entry date and civilian category are not attributed.",
           "Compare the original personnel jacket and a wartime muster or Army identifier before publishing earlier service or work.",("groups","greek-nps")),
    35517:("Stephen P Paledes","T/Sgt",ARCHIVE,2,AMB,IDENTITY,
           "The later Stephen Paledes papers do not supply the indexed middle initial or a wartime identity bridge. The protected-field comparison and literal Army band are empty. No later teaching role or Nicholas's grocery work is transferred.",
           "Compare dated service, full name and early work evidence to the original signed jacket.",("paledes-papers",)),
    35518:("Henry Palenik Jr.",None,ARCHIVE,2,U,ARCHIVE,
           "The literal Army band is empty, and the printed Jr. remains. A record for Henry Palenik without proof of the suffix is not enough.",
           "Find the signed name and early civilian or wartime appointments.",()),
    35519:("Daisy H Paletti","Caf-7",ARCHIVE,2,U,ARCHIVE,
           "The index prints Caf-7; this supplies no employer. The nearby Paletti/Plaetti military conflict is not evidence for Daisy's identity or work.",
           "Read the original civilian appointment papers and previous-work statement.",()),
    35522:("Ann M Palko","Caf-5",ARCHIVE,2,U,ARCHIVE,
           "No literal Army candidate or corroborating signed civilian appointment identifies an earlier organization. Caf-5 is a grade, not an employer.",
           "Obtain the full signed name and earliest appointment and employment dates.",()),
    35524:("Leonard M Pallen",None,ARCHIVE,2,U,ARCHIVE,
           "The only literal first/last Army pairing has a different middle initial. Pallen remains distinct from the nearby similarly spelled index entries.",
           "Find the signed middle name and prior employer or military assignment.",()),
    PALLES:("Mitchell D Palles","2nd Lt",IDENTITY,2,PROB,IDENTITY,
           "The 1940 student evidence remains qualified and the 1951 court opinion names exact-initial counsel, not wartime service or pre-OSS legal work. The padded Army comparison does not resolve the officer filing.",
           "Compare the signed commission with the university record and obtain earlier service or work evidence.",("palles-court",)),
    PALLESCKI:("Peter D Pallescki","T-5",ARCHIVE,2,H,TEMPORAL,
           "An exact nonshared Army match and the Choctaw roster agree on identity. October 1942 enlistment is documented; the machinery-lubrication category identifies neither a petroleum employer nor an industrial sector.",
           "Find first OSS orders, any intervening posting and the employer behind the category.",("groups",)),
    35529:("Augustine N Palluccio","Pfc",ARCHIVE,2,H,TEMPORAL,
           "The exact nonshared Army match documents June 1943 entry and a broad construction/hand-trade apprentice category. 'folder se' is clipped, not an identified cross-reference.",
           "Check the complete folder reference, named employer or trade, and first OSS order.",()),
    35531:("Arthur E Palmer","T-5",ARCHIVE,4,H,TEMPORAL,
           "The exact nonshared Army match dates entry to March 1942 and records a stationary engineer category. Six name-compatible Army records alone would not be sufficient; the matching card names no employer.",
           "Locate the signed employer and earlier duties; date any COI or OSS service independently.",()),
    CARTER:("Carter Palmer","Cpl",CS,2,CF,CS,
           "Two Army records with the protected field still disagree on name, date and work category. No candidate record is selected solely because its name agrees.",
           "Resolve the conflicting signed records and original OSS identifier before using either date or category.",()),
    35536:("Glenn E Palmer",None,ARCHIVE,2,H,TEMPORAL,
           "The exact nonshared card records September 1940 enlistment and the miner/mining-machine operator group. It names neither mine nor mineral nor employer.",
           "Identify the named workplace and intervening Army assignments or earliest COI/OSS date.",()),
    35538:("Henry J Palmer","Pfc",ARCHIVE,2,H,TEMPORAL,
           "The exact nonshared match gives February 1943 Army entry and the student category. It does not identify a school or establish employment.",
           "Find school, enrollment dates and initial OSS assignment.",()),
    35539:("Howard V Palmer","M/Sgt",ARCHIVE,2,H,TEMPORAL,
           "The exact nonshared match and V initial agree, unlike the nearby Howard M. Palmer entry. The October 1942 entry records a broad weaver group; no particular mill or material is established.",
           "Find the named workplace and first orders. Do not transfer evidence to Howard M.",()),
    35541:("James W Palmer","Pvt",ARCHIVE,2,H,TEMPORAL,
           "Name alone leaves 28 W-compatible Army records. The exact nonshared card documents March 1945 entry and a general farming category, without a farm name or ownership information.",
           "Date the first OSS appointment before describing sequence; find named farm or terms of work.",()),
    35546:("Quentin S Palmer","Cpl",ARCHIVE,2,H,TEMPORAL,
           "The distinct reserve-card layout and exact nonshared field agree on October 1942 entry. The card does not date active duty, establish an OSS transfer or name a workplace.",
           "Check activation and transfer orders and the signed civilian-work statement.",()),
    35608:("Leo J Pampalone",None,ARCHIVE,2,H,TEMPORAL,
           "The exact nonshared reserve card records September 1942 entry. Reserve entry is not a date of active duty or transfer; the card does not identify a workplace.",
           "Check activated unit, earliest OSS order and named earlier employer.",()),
    HIRAM:("Hiram C Pamplin","Capt",IDENTITY,2,U,IDENTITY,
           "The separately indexed Captain Hiram C. Pamplin is not Jack C. Pamplin. The same-name 1932 Reidsville directory entry lacks a bridge to this captain; Jack's legal and Army evidence is not transferred.",
           "Find the captain's signed commission, corroborating identity and service chronology.",()),
    JACK:("Jack C Pamplin","1st Lt",IDENTITY,2,H,"occupation_only_found",
           "The NPS history names John C. (Jack) Pamplin and describes earlier civilian law, then Army sergeant service and detached duty. The 1944 Detachment 101 chronology connects the same initialized name and enlisted grade to commissioning, bridging the lieutenant filing without using Hiram's record.",
           "Locate signed legal employment or practice and his earliest Army orders; confirm whether any civilian source names a firm.",("nps","diary","nps-web")),
}

MATCHES = {
    35526:("211042","771","enlistment"), 35529:("240643","797","enlistment"),
    35531:("130342","772","enlistment"), 35536:("160940","721","enlistment"),
    35538:("180243","992","enlistment"), 35539:("231042","415","enlistment"),
    35541:("130345","306","enlistment"), 35546:("011042","517","enlisted_reserve_corps"),
    35608:("030942","824","enlisted_reserve_corps"),
}
PADDED, EMPTY = {35503, 35525, HIRAM}, {35501, 35504, 35512, 35517}
NOTES = {PAGET:"aka Larr",35529:"folder se"}
LABELS = {
    35526:("Oilers of machinery",175,"unknown"),
    35529:("Apprentices to other construction and hand trades",175,"unknown"),
    35531:("Stationary engineers",175,"unknown"),
    35536:("Miners and mining-machine operators",174,"unknown"),
    35538:("Student; school not named",304,"student"),
    35539:("Weavers of textiles or glass products",173,"unknown"),
    35541:("General farming",172,"unknown"),
}


def validate(db, archive):
    rows=list(db.execute("""SELECT source_page*100+source_row_number,rank_raw,archive_location,notes_raw,box_number
                            FROM source_records WHERE box_number IN (581,582)"""))
    box581={r[0] for r in rows if r[4]==581}
    if box581!=set(range(35501,35526)) or box581-PREVIOUS.keys()!={k for k in CASES if box_of(k)==581}:
        raise ValueError("Recheck the remainder of Box 581.")
    if {r[0] for r in rows if r[4]==582}!=set(range(35526,35547))|set(range(35601,35612)):
        raise ValueError("Recheck Box 582 boundaries.")
    selected=[r for r in rows if r[0] in CASES]
    if len(selected)!=len(CASES) or any((r[1],r[2],r[3] or "",r[4])!=(CASES[r[0]][1],location_of(r[0]),NOTES.get(r[0],""),box_of(r[0])) for r in selected):
        raise ValueError("Recheck printed grades, notes and routing.")
    for pair in ((35510,35511),(35514,35516),(HIRAM,JACK)):
        total,=db.execute("""SELECT count(DISTINCT l.person_id) FROM source_records r
                            JOIN person_source_links l USING(source_record_id)
                            WHERE r.source_page*100+r.source_row_number IN (?,?)""",pair).fetchone()
        if total!=2:
            raise ValueError("Keep the separate filings separately attributed.")
    rows=compare(db,archive,355,356,True,True)["rows"]
    checked={r["page"]*100+r["row"]:r for r in rows if r["page"]*100+r["row"] in CASES}
    if checked.keys()!=MATCHES.keys()|PADDED|EMPTY|{CARTER}:
        raise ValueError("Recheck eligible protected comparisons.")
    for k,r in checked.items():
        actual={(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
                for m in r["matches"]}
        expect=({("name_agrees",*MATCHES[k])} if k in MATCHES else
                {("name_conflict","260942","480","enlistment"),("name_agrees","170942","678","enlistment")} if k==CARTER else set())
        if (r["shared_identifier"] or
                r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit") or actual!=expect):
            raise ValueError(f"Recheck protected Army evidence at {k}.")


def findings(k):
    if k==JACK:
        return [
            result("army-org","U.S. Army","Army sergeant before detached duty with Detachment 101",
                   "military_assignment","high",B,"Sequence explicit; exact entry, unit and transfer date unknown","explicit_immediate",
                   "The NPS history places Pamplin in the U.S. Army as a sergeant immediately before detached duty with Detachment 101.",
                   "The wartime chronology corroborates the identity and later commission, not the specific preceding unit.",
                   ("nps",),("diary","nps-web"),immediate=True),
            result(None,None,"Attorney; civilian employer not named","unknown","high",B,
                   "Before volunteering for Army service; practice and work dates unknown","documented_prewar",
                   "The NPS history identifies Pamplin as a civilian attorney before he volunteered for the Army.",
                   "The account names no employer and does not distinguish private practice from salaried legal work.",
                   ("nps",),("diary","nps-web")),
        ]
    if k not in MATCHES:
        return []
    raw,code,layout=MATCHES[k]
    day=historical_entry_date(raw)
    early=k in {35531,35536}
    basis="documented_prewar" if early else "temporal_relation_uncertain"
    reserve=layout=="enlisted_reserve_corps"
    subject="Army Enlisted Reserve Corps entry" if reserve else "U.S. Army enlistment"
    timing=("The card predates formal creation of the OSS. It does not date earliest COI duty or establish a direct transfer." if early else
            "This date is enlistment or reserve entry, not proof of active-duty unit or the sequence of initial OSS assignment.")
    records=[result("army-org","U.S. Army",subject,"military_assignment","high" if early else "medium",A,
                    f"Recorded {day}; earlier unit and first OSS assignment unknown",basis,
                    f"The matching Army record dates {subject.lower()} to {day}.",timing,
                    ("army","tech"),("timeline",)+( ("groups",) if k==PALLESCKI else ()),start=day)]
    if k in LABELS:
        label,im,role=LABELS[k]
        records.append(result(None,None,label+" (Army civilian category)",role,"medium",A,
                              f"Reported at Army entry {day}; dates of earlier activity unknown",basis,
                              f"The Army record gives civilian category {code}, {label.lower()}.",
                              "This is a category at Army entry. It establishes no named employer, school, ownership, or exact dates.",
                              ("army",f"code-{im}"),("tech",)))
    return records


def docs_for(page,p,idx,army,tech,codes):
    docs=[
        dict(index_doc(idx,p,page,1,581 if page==355 else 582),locator=f"Printed p. {page}, reviewed rows; protected fields withheld",
             archival_identifier="RG 226, Entry A1-224, Boxes 581–582" if page==355 else "RG 226, Entry A1-224, Box 582"),
        dict(army,key=p+"army",locator="Pinned Army bulk file; eligible protected comparisons and separate earlier literal name-band leads"),
        dict(tech,key=p+"tech",locator="Army card layout; original and reserve entry dates and civilian categories"),
        source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives",None,"Finding aid; not a personnel jacket",A),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
               "Formal establishment and dissolution; not individual appointment dates",A),
    ]
    if page==356:
        return docs+[
            source(p+"nps",NPS,"OSS in Action: The Pacific and the Far East","John Whiteclay Chambers II","National Park Service","2008",
                   "Printed p. 389, PDF image 11; civilian attorney, Army sergeant, detached duty",B),
            dict(source(p+"diary",WAR_DIARY,"Detachment 101: wartime chronology","Office of Strategic Services",
                        "Hoover Institution Library & Archives",None,"PDF image 28, February 1944 entries; T/Sgt. Jack C. Pamplin accepted a commission",A),
                 archival_identifier="Hoover digital media item 334454"),
            source(p+"nps-web","https://www.nps.gov/articles/oss-in-action-the-pacific-and-the-far-east.htm",
                   "OSS in Action: The Pacific and the Far East","John Whiteclay Chambers II","National Park Service","2008",
                   "Detachment 101 formation; fuller name John C. (Jack) Pamplin",B),
        ]
    return docs+[
        dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
             locator=f"Army civilian occupation groups, PDF image {im}") for im in sorted({v[1] for v in LABELS.values()})
    ]+[
        source(p+"paget","https://gwulo.com/node/45852","Francis King Paget's wartime memoir","Francis King Paget","Gwulo",None,
               "First-person sections on Hong Kong and the 1943 transfer; employer evidence for the candidate only",C),
        source(p+"paget-catalog","https://www.washington.edu/students/gencat/archive/GenCat1947-48v1.pdf#page=36",
               "University of Washington general catalog, 1947–1948","University of Washington","University of Washington","1947",
               "PDF image 36, faculty entry; namesake context after the war",B),
        dict(index_doc(idx,p,355,11,581),key=p+"mary-j-index"),
        dict(source(p+"micgiel",BOOK,"Project Eagle: Polscy wywiadowcy w raportach i dokumentach wojennych amerykańskiego Biura Służb Strategicznych",
                    "John S. Micgiel","Universitas","2019","Printed pp. 127–128, Alexander personnel note; identity candidate and rank discrepancy",C),
             archival_identifier="ISBN 978-83-242-3549-0; author cites RG 226, Entry 210, Box 5, Folder 29"),
        source(p+"universitas","https://www.universitas.com.pl/pl/ksiazki/1167-2123-project-eagle-polscy-wywiadowcy-w-raportach-i-dokumentach-wojennych-amerykanskiego-biura-sluzb-strategicznych.html",
               "Project Eagle: publisher's bibliographic record","Universitas","Universitas","2019",
               "Printed and electronic ISBNs; bibliographic corroboration only",B),
        dict(source(p+"alexander","https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/entry-210.pdf#page=10",
                    "RG 226 Entry 210: OSS records finding aid","National Archives","National Archives",None,
                    "PDF image 10, Box 38, Alexander mission records; not the individual personnel note",A),
             archival_identifier="Entry 210, Box 38, WN 00663–00665"),
        source(p+"derivative","https://polandinexile.com/en/article/continental-action/",
               "Continental Action: Project Eagle personnel table",None,"Poland in Exile",None,
               "Alexander team entry; gives a different grade and cites Micgiel",C),
        source(p+"groups","https://ossog.info/personnel.html","OSS Operational Groups personnel",None,
               "OSS Operational Groups historical roster",None,"Greek Group II and Choctaw rosters; service identity, not dates of recruitment",C),
        source(p+"greek-nps","https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm",
               "OSS in Action: The Mediterranean and European Theaters","John Whiteclay Chambers II","National Park Service","2008",
               "Greek Operational Groups and Palans wartime context",B),
        source(p+"paledes-papers","https://scrcguides.libraries.wm.edu/repositories/2/resources/4807",
               "Stephen Paledes Papers","Special Collections Research Center","William & Mary Libraries",None,
               "Biographical and scope notes; unlinked postwar namesake",B),
        source(p+"palles-court","https://www.casemine.com/judgement/us/5914a08aadd7b0493467b139",
               "South Carolina Supreme Court opinion listing Mitchell D. Palles","Supreme Court of South Carolina","CaseMine","1951",
               "Counsel line; later name and occupation only",A),
    ]


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    idx,army,tech,codes=official()
    keys=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    whole=dict(bundle_version="b1317-box581-closeout-v1",reviewer="Before OSS: Box 581 closeout and selected Box 582 recheck",
               **{k:[] for k in keys})
    variants={JACK:["John C. Pamplin"]}
    for page in (355,356):
        p=f"b1317-p{page}-"
        local={k:v for k,v in CASES.items() if k//100==page}
        docs=docs_for(page,p,idx,army,tech,codes)
        cases={}
        for k,v in local.items():
            evidence=("army","hq",*v[8])
            cases[k%100]=(v[0],box_of(k),v[2],v[3],v[4],v[5],variants.get(k),v[6],
                          f"Box {box_of(k)}, {location_of(k)}: {v[7]}",evidence,findings(k))
        part=assemble(db,started,completed,docs,[existing_org(db,p+"army-org",ARMY_ID)],cases,page=page,prefix=p,reviewer=whole["reviewer"])
        for doc in part["sources"]:
            doc["access_date"]=DATE
        for attempt in part["research_attempts"]:
            k=page*100+int(attempt["key"].rsplit("-",1)[-1])
            v=CASES[k]
            attempt.update(query_text=f"{v[0]}: printed routing and grade; eligible protected comparison, earlier literal Army name-band result, and cited document review as applicable.",
                           query_variant_type="box581_closeout",research_notes=v[6],rejection_reasons=v[6])
            if k==PAJAK:
                attempt["research_notes"]+=" The monograph's alternate-name candidate is Jan Masłowski; not added to the public name variants pending a signed bridge."
        for u in part["person_updates"]:
            prior,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if prior in {"high","critical"}:
                u["archival_review_priority"]=prior
        for key in keys:
            whole[key].extend(part[key])
    return whole


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database",type=Path,required=True)
    p.add_argument("--army-zip",type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    args=p.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
