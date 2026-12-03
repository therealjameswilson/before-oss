"""Box 563 review: preserve earlier-work evidence without adopting namesakes."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, HQ, IDENTITY, OCCUPATION, OLD, TEMPORAL, Case, existing_org
from scripts.generate_batch1286_box547_recheck import REGISTER

DATE = "2026-12-02"
OUT = ROOT / f"research/evidence-box563-recheck_batch-1299_{DATE}.json"
BOX, LOCATION = 563, "230/86/37/06"
ARMY_ID = "28a26f92-78af-5a1a-9c09-a843eb5975b4"
NORDBLOM, NORRELL = (344,28), (344,44)
CYPRUS = "https://www.elia.org.gr/userfiles/pdf_archieve/1944%2011-1744%20OSS%20Missions%2C%20SOE%2C%20Georgiades%2C%20Pericles%2C%20Helios%20%5B25%20pgs%5D%20226-210-WN15277%20%28Admin%29.pdf#page=20"
INDUCTION = "https://newspapers.swco.ttu.edu/server/api/core/bitstreams/cf3564b5-b730-4b42-8bc1-b3aa9393c6d3/content#page=9"
CARPENTER = "https://newspapers.swco.ttu.edu/server/api/core/bitstreams/222328f9-6318-4101-b73f-327fd59d7219/content#page=2"
BOXWOOD = "https://www.history.navy.mil/research/histories/ship-histories/danfs/b/boxwood-i.html"

CASES = {
    (344,21): Case("Theodore M Norbeck",(0,0,0),"unresolved",ARCHIVE,
        "The unranked filing includes an unexplained six-digit protected reference. Other Norbecks in official and wartime records are not securely linked; the field is not an ordinary Army enlisted identifier.",
        "Request the signed full name and what the printed reference identifies; obtain the first dated appointment and predecessor."),
    (344,26): Case("Phyllis Norbury",(0,0,0),"ambiguous",IDENTITY,
        "The printing gives Phyllis Norbury and Caf-6. A 1941 London Gazette notice for Violet Phyllis Norbury is a name lead, not proof that the indexed filing uses that name or that the person held a wartime job.",
        "Request the signed civilian appointment and prior names or workplace before matching the Gazette notice.",("gazette",)),
    (344,29): Case("Albert Norden",(0,0,0),"ambiguous",IDENTITY,
        "German institutional history identifies Albert Norden's wartime publishing work in U.S. exile; a federal archive also names the editor. Neither source establishes that the unranked, unnumbered OSS index entry is that person or establishes a first OSS appointment.",
        "Compare signed identity, language or geographic context, and earliest appointment with the documented editor; do not attribute his employment without a bridge.",("norden","fbi")),
    (344,30): Case("Vivian E Nordenstam",(0,0,0),"ambiguous",IDENTITY,
        "Caf-5 is the printed grade. A 1959 Maryland civil index provides a distinctive exact-name, later-name lead. It is not an OSS-era personnel record, a dated employer, or corroboration of the signed identity in Box 563.",
        "Find the signed civilian application and work history; use the later-name lead only if the appointment independently corroborates the person.",("maryland",)),
    (344,37): Case("Robert W Nordstrom",(0,0,8),"ambiguous",IDENTITY,
        "The Navy's ship history documents a same-initial USNR lieutenant in charge of Boxwood in July 1941. The OSS filing lacks rank and protected field, and all eight literal Army name-band entries disagree on the initial. Neither the Navy lead nor an Army candidate is assigned to this person.",
        "Compare the original signed name, branch, commission and ship or transfer orders; only then consider the Boxwood appointment.",("boxwood",)),
    (344,40): Case("John Norman",(88,0,0),"ambiguous",IDENTITY,
        "P-3 is the grade, not an employer or branch. Eighty-eight Army literal name records cannot choose a person, and the next filing for John F Norman is not merged into this one.",
        "Obtain the signed middle name, dated appointment and preceding institution. Seek two corroborators beyond the name."),
    (344,41): Case("John F Norman",(6,10,72),"ambiguous",IDENTITY,
        "The print gives 1st Lt. Padding the short reference produced no Army enlisted hit; the searchable 1945 Army Register did not confirm the name and field together. Six compatible literal Army candidates and ten missing initials do not identify the indexed officer.",
        "Request commission, branch and original field; verify dated postings before adopting a namesake's career.",("register","hq")),
    (344,45): Case("John Norris",(162,0,0),"ambiguous",IDENTITY,
        "The print gives 1st Lt and a six-digit reference, not an ordinary Army enlisted number. The searchable 1945 Army Register and several service branches yield namesakes without linkage; 162 literal Army entries cannot resolve identity.",
        "Verify the full signed name, branch and commission reference; require two independent corroborators beyond the name.",("register","hq")),
    (345,1): Case("Laura M Norris",(0,0,1),"unresolved",ARCHIVE,
        "The index gives Caf-3. A literal Army entry disagrees on the middle initial, and civilian directory leads do not match the dated appointment or named employer.",
        "Request the signed civilian application, middle name, first appointment and work history."),
    (345,3): Case("Marshall G Norris",(1,2,1),"ambiguous",IDENTITY,
        "The print gives 2nd Lt. The eight-digit field has no exact hit in the pinned Army extract, and the searchable 1945 Army Register did not corroborate it. One compatible name and two missing initials do not identify the officer.",
        "Request signed commission, original reference, branch and earliest military or civilian posting.",("register","hq")),
}
# Literal band, date, civilian category, manual image, gloss, card layout.
CARDS = {
    NORDBLOM: ("Harold E Nordblom",(1,0,1),"060143","337",172,"Farm manager or foreman","enlistment"),
    (344,34): ("John B Nordmann",(1,0,0),"011242","992",304,"Student","enlisted_reserve_corps"),
    (344,36): ("Frederick C Nordsiek",(1,0,0),"160545","992",304,"Student","enlistment"),
    (344,38): ("Kenneth R Nordwall",(1,0,0),"050443","983",175,"Mechanic or repairer, not elsewhere classified","enlistment"),
    (344,43): ("Maurice O Normandin",(1,0,0),"091143","050",171,"Laboratory technician or assistant","enlistment"),
    NORRELL: ("Ira E Norrell",(1,0,0),"140345","525",174,"Carpenter","enlistment"),
}
PADDED, NO_HIT = (344,41), (345,3)


def validate_baseline(db, archive):
    selected={(r["source_page"],r["source_row_number"]) for r in audit_dispositions(db,limit=500,single_attempt=True)["people"]
              if r["box_number"]==BOX}
    if selected!=CASES.keys()|CARDS.keys():
        raise ValueError("Recheck the 16 original Box 563 one-log negative dispositions.")
    rows={(r["page"],r["row"]):r for r in compare(db,archive,344,345,True,True)["rows"]
          if (r["page"],r["row"]) in selected}
    if rows.keys()!=CARDS.keys()|{PADDED,NO_HIT}:
        raise ValueError("Recheck protected-field eligibility.")
    for k,f in rows.items():
        basis="seven_digit_zero_padded_lead" if k==PADDED else "exact_eight_digit"
        hits=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
              for m in f["matches"]]
        expected=[("name_agrees",*CARDS[k][2:4],CARDS[k][6])] if k in CARDS else []
        if f["shared_identifier"] or f["comparison_basis"]!=basis or hits!=expected:
            raise ValueError(f"Recheck protected comparison at {k}.")
    names=[]
    ranks={(344,26):"Caf-6",(344,30):"Caf-5",(344,40):"P-3",(344,41):"1st Lt",(344,43):"Pvt",
           (344,45):"1st Lt",(345,1):"Caf-3",(345,3):"2nd Lt"}
    for pg,r,l,f,m,loc,rank in db.execute("""SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial,
        archive_location,rank_raw FROM source_records WHERE box_number=?""",(BOX,)):
        k=pg,r
        if k in selected:
            if loc!=LOCATION or (k in ranks and rank!=ranks[k]):
                raise ValueError(f"Recheck the printed fields at {k}.")
            names.append((k,l,f,m))
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as f:
        bands,n,sha=count_candidate_prefixes(names,f)
    if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=selected:
        raise ValueError("Recheck pinned corpus and literal match-band eligibility.")
    for k,q in bands.items():
        observed=q["middle_agrees"]+q["middle_not_required"],q["middle_absent"],q["middle_differs"]
        if observed!=(CARDS[k][1] if k in CARDS else CASES[k].counts):
            raise ValueError(f"Recheck literal match band at {k}.")


def page_bundle(db,page,started,completed):
    p=f"b1299-p{page}-"
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,p,page,21 if page==344 else 1,BOX),locator=f"Printed page {page}; Box {BOX}, {LOCATION}"),
        dict(army,key=p+"army",locator="Pinned 9,200,232 Army entries; protected references and literal name bands"),
        dict(tech,key=p+"tech",locator="PDF images 44–46; separate enlistment and reserve layouts"),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",
               None,"Formal establishment in June 1942; individual appointment dates separate",A),
        source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives and Records Administration",None,"Box 100; list locators, not individual jackets",A),
        source(p+"register",REGISTER,"Official Army Register for 1945","Adjutant General, U.S. War Department",
               "Government Printing Office (Internet Archive scan)","1945","Searchable OCR checked for concordant name and protected field; no proof of absence",A),
    ]
    if page==344:
        for k,url,title,author,repo,date,locator,quality in (
            ("cyprus",CYPRUS,"OSS Cairo report: Maritime Unit personnel in Cyprus","Office of Strategic Services",
             "Hellenic Literary and Historical Archive","1944","PDF images 19–20, personnel section: Pfc. as printed in the OSS report, duties inside OSS only",A),
            ("induction",INDUCTION,"Big Spring Daily Herald: March induction call",None,
             "Texas Tech University Libraries","1945-03-22","PDF image 9, Howard County Selective Service Board notice; Army induction and transfer of registration from Brownsville",C),
            ("carpenter",CARPENTER,"Big Spring Herald: Ira E. Norrell obituary",None,
             "Texas Tech University Libraries",None,"PDF image 2; postwar occupation corroboration only; no exact prior employer",C),
            ("boxwood",BOXWOOD,"Dictionary of American Naval Fighting Ships: Boxwood I","Naval History and Heritage Command",
             "U.S. Navy",None,"Opening service history; R. W. Nordstrom, USNR, in charge July 25, 1941; OSS match unverified",A),
            ("gazette","https://www.thegazette.co.uk/London/issue/35171/page/2990","The London Gazette: names notice",
             None,"The London Gazette","1941-05-23","Issue 35171, p. 2990; Violet Phyllis Norbury lead, no employment or OSS match",A),
            ("norden","https://www.bundesstiftung-aufarbeitung.de/de/recherche/kataloge-datenbanken/biographische-datenbanken/albert-norden",
             "Norden, Albert","Biographische Datenbanken","Bundesstiftung Aufarbeitung",None,
             "U.S. exile and wartime publishing biography; no OSS index linkage",B),
            ("fbi","https://vault.fbi.gov/Bertolt%20Brecht%20/Bertolt%20Brecht%20Part%2003#page=8",
             "Bertolt Brecht file, part 3","Federal Bureau of Investigation","FBI Vault",None,
             "PDF image 8; editor Albert Norden, no association with the specific OSS filing established",A),
            ("maryland","https://msa.maryland.gov/megafile/msa/stagserm/sm200/sm223/000000/000018/pdf/msa_sm223_000018.pdf#page=6",
             "Maryland civil marriage index","Maryland State Department of Health","Maryland State Archives","1959",
             "PDF image 6; postwar exact-name lead, not wartime work or OSS proof",A),
        ):
            docs.append(source(p+k,url,title,author,repo,date,locator,quality))
    for img in sorted({c[4] for k,c in CARDS.items() if k[0]==page}):
        docs.append(dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"PDF image {img}; civilian occupation category"))

    def prior(k):
        return 3 if k==(344,21) else 2

    cases={r:(c.name,BOX,OLD,prior((pg,r)),c.identity,c.status,None,c.assessment,f"Box {BOX}: {c.follow}",("army",*c.refs),[])
           for (pg,r),c in CASES.items() if pg==page}
    for k,(name,_,entry,code,img,label,layout) in CARDS.items():
        pg,r=k
        if pg!=page:
            continue
        day=historical_entry_date(entry)
        predecessor_open=k in {NORDBLOM,NORRELL}
        card="Army Enlisted Reserve Corps entry" if layout=="enlisted_reserve_corps" else "Army enlistment"
        match=f"The indexed name and exact nonshared protected field match the {day} {card} record."
        refs=["army","tech","timeline",f"code-{img}"]
        extra=[]
        if k==NORDBLOM:
            match+=" The Cairo report names Harold E. Nordblom in a later OSS Cyprus assignment, with duties inside OSS."
            extra.append("cyprus")
        if k==NORRELL:
            match+=" The March 1945 Selective Service news item corroborates the indexed name and month's Army induction. A much later obituary corroborates the trade without dating prior employment."
            extra.extend(["induction","carpenter"])
        timing=("The card records a civilian category but not a named workplace or school, exact employment dates, or the date of first OSS assignment.")
        if k==NORRELL:
            timing+=" The later obituary's occupation cannot date the first or last civilian job."
        if k==NORDBLOM:
            timing+=" Do not substitute the later OSS mess work for the card's civilian occupation."
        roles=[result(None,None,f"{label} (Army civilian category)","student" if code=="992" else "unknown",
                      "medium",A,f"Recorded {day}","temporal_relation_uncertain",
                      f"The matched Army card records civilian category {code}: {label.lower()}.",
                      timing,("army",f"code-{img}"),("tech","timeline",*extra))]
        if predecessor_open:
            documentation=("The 1944 report establishes a later OSS posting, not the date of his first OSS orders."
                           if k==NORDBLOM else "The newspaper corroborates the March induction. Its reference to a transfer concerns the draft-board registration, not a military or OSS transfer.")
            roles.insert(0,result("army-org","United States Army","Army enlistment","military_assignment","medium",A,
                       f"Enlistment on {day}; sequence into OSS not fixed","temporal_relation_uncertain",
                       f"The Army card dates enlistment to {day}.",documentation,
                       ("army",),("tech",extra[0]),start=day,location=(None,None,"United States")))
        follow=f"Box {BOX}: obtain the first OSS appointment or order, any intervening posting, and a signed record naming the earlier workplace or school."
        cases[r]=(name,BOX,OLD,prior(k),"high_confidence",TEMPORAL if predecessor_open else OCCUPATION,
                  None,match,follow,tuple(refs+extra),roles)
    orgs=[existing_org(db,p+"army-org",ARMY_ID)] if page==344 else []
    out=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer="Before OSS: Box 563 documentary review")
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        k=page,r
        n=CARDS[k][1] if k in CARDS else CASES[k].counts
        a.update(query_text=f"{cases[r][0]}: printed filing, protected and literal Army checks, official rosters and earlier-work sources.",
                 query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Literal Army name band: {n[0]} compatible or initial not required, {n[1]} missing initial, {n[2]} differing initial. Records, not people.",
                 rejection_reasons=cases[r][7] if k in CASES else "No named earlier employer or immediate predecessor established.")
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate_baseline(db,archive)
    out,right=(page_bundle(db,page,started,completed) for page in (344,345))
    out["bundle_version"]="b1299-box563-v1"
    for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        out[key].extend(right[key])
    for doc in out["sources"]:
        doc["access_date"]=DATE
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
