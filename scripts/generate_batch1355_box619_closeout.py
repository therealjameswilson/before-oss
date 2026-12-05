"""Box 619: extend backed earlier careers, distinguish reserve entry and keep conflicts."""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, PAGE, BOX, LOCATION = "2026-12-05", 377, 619, "230/86/38/07"
P = "b1355-box619-377-"
OUT = ROOT / f"research/evidence-box619-closeout_batch-1355_{DATE}.json"
OLD = ROOT / "research/evidence-page377-presutti-price-review_batch-774_2026-10-13.json"
ERNEST_ROLE = "ernest-price-uchicago-b774"
U,H,X = "unresolved","high_confidence","conflicting"
EARLY,UNCERTAIN = "documented_prewar","temporal_relation_uncertain"
CON,EMP = "conflicting_sources","documented_prewar_employer_found"
ENTRY,RESERVE = "enlistment","enlisted_reserve_corps"
JOHN, ROGER, ANAL, ERNEST, FRANCIS = 6,7,14,20,21
ARMY = {
    4:("061142","1942-11-06","992","Students",304,RESERVE),
    5:("281142","1942-11-28","340","Gardeners and grounds keepers, parks, cemeteries, etc.",172,ENTRY),
    JOHN:("160941","1941-09-16","023","Librarians",171,ENTRY),
    8:("281043","1943-10-28","992","Students",304,ENTRY),
    10:("160345","1945-03-16","989","Miscellaneous occupations, not elsewhere classified",175,ENTRY),
    11:("051242","1942-12-05","736","Chauffeurs and drivers, bus, taxi, truck, and tractor",174,ENTRY),
    15:("221143","1943-11-22","006","Authors, editors, and reporters",170,ENTRY),
    25:("310842","1942-08-31","002","Actors and actresses",170,ENTRY),
    27:("200442","1942-04-20","781","Mechanics and repairmen, motor vehicle",175,ENTRY),
    28:("091142","1942-11-09","105","General office clerks",171,RESERVE),
}
EARLY_ARMY = {JOHN,27}
MISSES = {9,23}
NOTES = {FRANCIS:"Extract fr",26:"Also Puc"}
LIBRARY_LEAD = (
    "A later documentary account cites a draft registration for a John C. Prevost employed by the University "
    "of Chicago Library in October 1940. The cited item was inaccessible (HTTP 403). The exact Army card's "
    "librarian category is consistent with the lead but does not establish the library. Seek the original "
    "draft card or an independent contemporary staff record before publishing this employer."
)

# Prior and next statuses are explicit; gaps 29–32 belong to Box 620.
CASES = {
    4:("Joseph J Previte",H,ARCHIVE,TEMPORAL,3,[],
       "The exact Army card is a November 1942 reserve entry with the student category. The namesake in a trade directory is not proven to be the reservist; no particular school is established.",
       "Find reserve activation, dated schooling and first individual OSS orders.",(),'"Joseph J Previte" WWII OSS Army student 1942; "Joseph J. Previte" reserve college 1942'),
    5:("Francis H Prevost",H,ARCHIVE,TEMPORAL,3,[],
       "The exact November 1942 card records a combined gardeners and grounds keepers field. The data do not identify a private or public workplace.",
       "Find the named employer and the first OSS assignment; do not infer a park or cemetery.",(),'"Francis H Prevost" "Office of Strategic Services" WWII occupation; "Francis H. Prevost" 1940 gardener'),
    JOHN:("John C Prevost",H,ARCHIVE,TEMPORAL,3,[],
       "The matching protected Army field dates his September 1941 enlistment and records the librarian category. Neither the Army record nor the index names a library.",
       "Review the original draft registration, a period library staff record and dated transfer papers before identifying the employer.",("prevost-draft",),
       '"John C Prevost" OSS librarian 1941; "John C. Prevost" "University of Chicago Library" 1940 draft; "John Centi Prevost" university'),
    ROGER:("Roger Prevost",H,CON,CON,3,[],
       "The exact Army name and number support the U.S. entry record, but the NPS account describes a Free French lieutenant in June 1942. There is no independent link or dated commission proving the two roles belong to the same person in sequence.",
       "Inspect the original U.S. and Free French files before attributing either branch as the immediate predecessor.",("nps", "army-data"),
       '"Roger Prevost" OSS "Free French" 1942; "Roger Prévost" "forces françaises libres" lieutenant'),
    8:("George D Prewitt",H,ARCHIVE,TEMPORAL,3,[],
       "The exact October 1943 Army record gives a student category but no school. Later records of the same name do not establish a wartime workplace.",
       "Confirm enrollment and personal OSS assignment with dated records.",(),'"George D Prewitt" OSS WWII 1943 school student; "George D. Prewitt" wartime Army'),
    9:("Michele P Priano",U,ARCHIVE,ARCHIVE,3,[],
       "The padded Army comparison has no hit. The printed SP(X)3/c is a naval-rate clue; no specific prior posting or paid employment was corroborated.",
       "Check the original naval assignment and signed name; do not substitute an Army career.",("army-data",),'"Michele P Priano" OSS wartime Navy; "Michele Priano" SP(X) WWII'),
    10:("Barney L Priar",H,ARCHIVE,TEMPORAL,3,[],
        "The exact card dates March 1945 Army entry. Its miscellaneous occupation category is not evidence of a specific trade, and no earlier employer was found.",
        "Find dated first OSS orders and a civilian document naming actual duties or a workplace.",(),'"Barney L Priar" WWII OSS 1945 Army; "Barney L. Priar" occupation 1940'),
    11:("Venda A Pribramsky",H,ARCHIVE,TEMPORAL,3,[],
        "The exact December 1942 Army card covers several driving occupations. Similar accented Czech spellings do not establish an earlier employer or independent spelling variant for this filing.",
        "Find signed civilian history, named employer and the dated personal transfer.",(),'"Venda A Pribramsky" OR "Venda Příbramský" OSS 1942 Army driver'),
    12:("Allan B Price",U,ARCHIVE,ARCHIVE,5,[],
        "The unnumbered captain cannot be distinguished from same-name and similar-initial military leads by rank alone.",
        "Verify a named branch, protected identifier or dated commission before attaching an earlier career.",(),'"Allan B Price" "Office of Strategic Services" captain WWII; "Allan B Price" WWII Captain 1942 1943'),
    13:("Alvina M Price",U,ARCHIVE,ARCHIVE,3,[],
        "The unnumbered entry has no corroborated earlier job or dated wartime hiring source.",
        "Read the signed name and work history before matching a candidate.",(),'"Alvina M Price" "Office of Strategic Services" WWII; "Alvina M. Price" wartime employment'),
    ANAL:("Analouise C Price",H,ARCHIVE,"occupation_only_found",3,["Analouise Clissold","Analouise Clissold Bolten","Stacy"],
          "A published obituary independently places the distinctive forename Analouise with maiden name Clissold, the wartime surname Price and OSS service in the Washington area. That combination supports the CAF-4 filing; the source describes first-year Barnard attendance but names no pre-OSS employer.",
          "Request the signed appointment or Barnard enrollment dates. Do not attribute any relative's employer or earlier duties to her.",
          (),'"Analouise C Price" OR "Analouise Price" OSS WWII; "Analouise Clissold" Barnard College "OSS"'),
    15:("Arnold H Price",H,ARCHIVE,TEMPORAL,3,[],
        "The exact November 1943 Army card gives the authors, editors and reporters category. A postwar historian's name on publications does not establish an earlier employer or prove the same identity.",
        "Find a dated employer publication or byline with independent identifiers, and the first OSS assignment.",(),
        '"Arnold H Price" historian "Office of Strategic Services" 1943; "Arnold H. Price" author editor prewar 1940'),
    16:("Blanche E Price",U,ARCHIVE,ARCHIVE,3,[],
        "Same-name occurrences provide no independently dated wartime appointment or pre-OSS work history for this filing.",
        "Find expanded name, first service date and prior employer in the original file.",(),'"Blanche E Price" "Office of Strategic Services" WWII; "Blanche E. Price" 1940 occupation'),
    17:("Brenizer L Price",U,ARCHIVE,ARCHIVE,3,[],
        "The exact-name school principal listing is postwar and does not link to this filing. It is not evidence of earlier school employment.",
        "Find a dated service identifier and reconstruct only the earlier education or work it corroborates.",("brenizer-directory",),
        '"Brenizer L Price" OSS WWII; "Brenizer L. Price" 1940 1941 1942 teacher; "Brenizer Price" wartime'),
    18:("Elizabeth M Price",U,ARCHIVE,ARCHIVE,3,[],
        "The common name lacks a second wartime identifier. No relation to the adjacent W-initial filing or earlier employer is substantiated.",
        "Recover the full given names and first appointment from this filing independently.",(),'"Elizabeth M Price" "Office of Strategic Services" WWII; "Elizabeth M. Price" OSS 1940 occupation'),
    19:("Elizabeth W Price",U,ARCHIVE,ARCHIVE,3,[],
        "The adjacent M-initial filing and exact-surname results do not establish a shared identity or an employer.",
        "Verify the expanded middle name and dated role before matching a civilian occupation.",(),'"Elizabeth W Price" "Office of Strategic Services" WWII; "Elizabeth W. Price" OSS 1940 occupation'),
    ERNEST:("Ernest B Price",H,EMP,EMP,3,["Ernest Batson Price"],
        "The existing OSS guide and the university photo archive identify Ernest Batson Price. Contemporary reporting places him at International House in 1937 and 1940. The archival description supplies earlier diplomatic and airline work; the exact final pre-OSS civilian role remains unproven.",
        "Find the first dated wartime appointment and clarify whether any later academic or government work intervened.",("university-photo",),
        '"Ernest Batson Price" OSS 1943 International House Brookings; "Ernest B. Price" China Airways 1929 1930; "Consul at Tsinan" Price 1928'),
    FRANCIS:("Francis B Price",X,CON,CON,3,[],
        "The protected field has both an agreeing Army name and a conflicting name record. The literal Extract fr note does not choose between records or prove assignment sequence.",
        "Review the parent extract and original service papers; do not attribute either occupation until the conflict is resolved.",("army-data",),
        '"Francis B Price" "Office of Strategic Services" 1945 wartime; "Francis B. Price" WWII Army occupation'),
    22:("Frederick E Price",U,ARCHIVE,ARCHIVE,3,[],
        "Wartime same-name hits do not supply two corroborating identifiers or an earlier named employer for this filing.",
        "Verify full middle name, service branch and appointment in Box 619.",(),'"Frederick E Price" "Office of Strategic Services" WWII; "Frederick E. Price" OSS Army'),
    23:("Harvey O Price",U,ARCHIVE,ARCHIVE,3,[],
        "The padded Army comparison produced no match. A later exact-name reference establishes neither the filed person nor an earlier job.",
        "Verify original protected field and service branch before assigning a same-name account.",("army-data",),'"Harvey O Price" OSS wartime; "Harvey O. Price" WWII employment'),
    24:("Isma L Price",U,ARCHIVE,ARCHIVE,3,[],
        "The printed lieutenant grade is not a dated branch or commission. No documentary source corroborates a wartime appointment and earlier affiliation together.",
        "Find signed first name, branch and original lieutenant assignment.",(),'"Isma L Price" OSS lieutenant WWII; "Isma L. Price" Army Navy 1942'),
    25:("John S Price",H,ARCHIVE,TEMPORAL,3,[],
        "The exact August 1942 Army card gives the actors and actresses group, not a performing company, stage name or specific job. No separate wartime performance source was tied to the filing.",
        "Find a named theatrical employer and dated personal transfer; do not assign a namesake's program credit.",(),'"John S Price" "Office of Strategic Services" corporal; "John S. Price" WWII actor 1942'),
    26:("Mercer L Price",U,ARCHIVE,ARCHIVE,3,[],
        "The literal Also Puc notation is truncated. No expanded spelling or earlier employer was linked to this source row.",
        "Locate the cross-referenced folder and signed name before adopting any surname expansion.",(),'"Mercer L Price" OR "Mercer Price" OSS WWII Puc occupation'),
    27:("Norman B Price",H,ARCHIVE,TEMPORAL,3,[],
        "The exact Army card dates April 1942 entry and motor vehicle mechanics/repair work as a broad civilian classification. Later same-name service references do not establish a civilian employer or OSS transfer.",
        "Find a named shop or employer and dated assignment. Do not combine the neighboring Norman S. filing.",(),'"Norman B Price" Army OSS WWII mechanic 1942; "Norman B. Price" 1942 motor vehicle before war'),
    28:("Norman S Price",H,ARCHIVE,TEMPORAL,3,[],
        "The exact November 1942 reserve card gives general office clerks. Reserve entry is not activation; the adjacent Norman B. filing has a different name and record.",
        "Find a civilian office employer, reserve activation, and individual transfer date.",(),'"Norman S Price" "Office of Strategic Services" 1942 WWII clerk Army'),
    33:("Ursula E Price",U,ARCHIVE,ARCHIVE,14,[],
        "The out-of-sequence Box 619 filing remains separate. Previous and current name searches do not distinguish an exact wartime identity; later namesakes do not establish a prior employer.",
        "Prioritize original filed appointment and signed name; skip repeated generic searches until a discriminator is found.",(),
        '"Ursula E Price" "Office of Strategic Services" Washington WWII 1942 1943; "Ursula E. Price" wartime occupation'),
}


def check_scope(db,archive):
    rows=db.execute("""select source_row_number,archive_location,notes_raw from source_records
        where source_page=? and box_number=? order by 1""",(PAGE,BOX)).fetchall()
    if rows!=[(r,LOCATION,NOTES.get(r)) for r in CASES] or len(rows)!=26:
        raise ValueError("Box 619 scope or printed notes changed.")
    hits={v["row"]:v for v in compare(db,archive,PAGE,PAGE,True,True)["rows"] if v["row"] in CASES}
    if set(hits)!=set(ARMY)|MISSES|{ROGER,FRANCIS}:
        raise ValueError("Box 619 Army comparison coverage changed.")
    for r,m in hits.items():
        basis="seven_digit_zero_padded_lead" if r in MISSES else "exact_eight_digit"
        if (m["comparison_basis"],m["shared_identifier"])!=(basis,False):
            raise ValueError(f"Changed comparison basis at {r}.")
        values=[(v["name_alignment"],v["army_entry_date_code"],v["civilian_occupation_code"],
                 v["private_card_context"]["layout"]) for v in m["matches"]]
        if r in ARMY:
            raw,_,code,_,_,layout=ARMY[r]
            expect=[("name_agrees",raw,code,layout)]
        elif r==ROGER:
            expect=[("name_agrees","090242","006",ENTRY)]
        elif r==FRANCIS:
            expect=[("name_conflict","191145","345",ENTRY),("name_agrees","160145","137",ENTRY)]
        else:
            expect=[]
        if values!=expect:
            raise ValueError(f"Recheck Army record at row {r}.")
    for pair in ((18,19),(27,28)):
        n,=db.execute("""select count(distinct person_id) from source_records join person_source_links using(source_record_id)
            where source_page=? and source_row_number in (?,?)""",(PAGE,*pair)).fetchone()
        if n!=2:
            raise ValueError(f"Unexpected Price filing merge at {pair}.")


def roles(r):
    if r==ANAL:
        return [result("barnard","Barnard College","First-year college student","student","medium",C,
            "Before wartime service; academic year not established",EARLY,
            "A published obituary records that Analouise Clissold Price attended Barnard College for her first year before wartime OSS service.",
            "Attendance is documented, but neither a degree, early employer, nor immediate transition to OSS is established.",
            ("anal-obit",),location=("New York","New York","United States"))]
    if r==ERNEST:
        return [
            result("state","United States consular service","Consular official in China","government_assignment","high",A,
                "1914–1929 in archival career summary; at Tsinan in April 1928",EARLY,
                "Price's archival description dates consular service in China to 1914–1929. His April 1928 dispatch records him as consul at Tsinan.",
                "The long span describes the overall consular career, not continuous posting in one city.",
                ("price-career","tsinan"),("university-photo",),start="1914",end="1929",location=(None,None,"China")),
            result("airways","China Airways","President","employment","high",B,
                "President attested in 1929; archival summary lists 1929–1930",EARLY,
                "Price's archival career summary and the airline personnel history identify him as president of China Airways in 1929.",
                "The predecessor airline, not the present-day commercial carrier. The precise end of his presidency is not established.",
                ("price-career","airways-list"),start="1929",location=(None,None,None),field="named"),
            result("jhu","Johns Hopkins University","Doctoral student","student","high",B,
                "Dissertation date 1933; enrollment start not stated",EARLY,
                "The research-library catalog identifies Ernest Batson Price's 1933 work on Russo-Japanese treaties as a Johns Hopkins Ph.D. thesis.",
                "A dated dissertation is evidence of doctoral study, not university employment.",
                ("jhu-thesis",),end="1933",location=("Baltimore","Maryland","United States")),
        ]
    if r not in ARMY:
        return []
    _,day,code,label,image,layout=ARMY[r]
    basis=EARLY if r in EARLY_ARMY else UNCERTAIN
    title="Enlisted Reserve Corps entry" if layout==RESERVE else "U.S. Army enlistment"
    note="Reserve entry does not date activation or transfer." if layout==RESERVE else "The service-entry card does not name a first OSS unit or individual transfer."
    return [
        result("army","U.S. Army",title,"military_assignment","high" if r in EARLY_ARMY else "medium",A,
               "day",basis,f"The linked Army card records {title} on {day}.",note,("army-data","tech"),start=day),
        result(None,None,label+" (Army civilian category)","student" if code=="992" else "unknown","medium",A,
               "Recorded at entry; actual civilian dates unstated",basis,
               f"The matching Army entry card gives civilian category {code}: {label}.",
               "This broad classification does not identify a specific employer or school.",
               ("army-data",f"code-{image}"),("tech",)),
    ]


def sources_and_organizations(db,old):
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,PAGE,4,BOX),locator="Printed p. 377, Box 619 rows 4–28 and 33; protected fields withheld"),
        dict(army,key=P+"army-data",locator="Box 619 protected-field comparisons; no protected identifiers reproduced"),
        dict(tech,key=P+"tech",locator="Army-entry and civilian occupation field descriptions"),
        *[dict(codes,key=P+f"code-{i}",stable_url=codes["stable_url"]+f"#page={i}",locator=f"Physical codebook image {i}")
          for i in sorted({v[4] for v in ARMY.values()})],
    ]
    old_docs={d["key"]:d for d in old["sources"]}
    docs.extend(dict(old_docs[k],key=P+alias) for k,alias in [
        ("nps-prevost-b774","nps"),("uchicago-photo-price-b774","university-photo"),
    ])
    def doc(k,url,title,author,repo,date,loc,quality,identifier=None):
        d=source(P+k,url,title,author,repo,date,loc,quality)
        if identifier:
            d["archival_identifier"]=identifier
        docs.append(d)
    doc("prevost-draft","https://www.familysearch.org/ark:/61903/1:1:QPJP-T489",
        "Illinois, World War II Draft Registration Cards, 1940–1945", "Selective Service System", "National Archives / FamilySearch",
        "1940-10","Uninspected item pointer for a possible earlier employer; not used for public facts",A)
    doc("anal-obit","https://www.legacy.com/us/obituaries/washingtonpost/name/analouise-bolten-obituary?id=37954383",
        "Analouise Clissold Bolten memoriam",None,"The Washington Post","2010-09-02",
        "Opening chronology: maiden name, Barnard attendance, wartime Price surname and OSS service",C)
    doc("brenizer-directory","https://lib.digitalnc.org/record/25170/files/diredge_000681_000001.pdf#page=227",
        "Hill's Tarboro City Directory",None,"Hill Directory Company / DigitalNC","1958",
        "Physical image 227, Tarboro High School; postwar lead not assigned",C)
    doc("price-career","https://snaccooperative.org/vocab_administrator/resources/6356912",
        "Ernest Batson Price: archival biographical description",None,"Social Networks and Archival Context",None,
        "Ernest Batson Price entry, excerpts from archival description of his papers",B,"OCLC 754870060; SNAC ark:/99166/w6g526qj")
    doc("tsinan","https://history.state.gov/historicaldocuments/frus1928v02/d209",
        "The Consul at Tsinan (Price) to the Minister in China (MacMurray)","Ernest B. Price",
        "U.S. Department of State, Office of the Historian","1928-04-26","FRUS, 1928, vol. II, document 209; official consular dispatch",A)
    doc("airways-list","https://www.cnac.org/operationspersonnel01.htm",
        "CNAC Operations Personnel",None,"China National Aviation Corporation historical roster",None,
        "Ernest Batson Price entry, gives original airline title and 1929 presidency",C)
    doc("jhu-thesis","https://ci.nii.ac.jp/ncid/BB02783089",
        "The Russo-Japanese Treaties of 1907–1916 Concerning Manchuria and Mongolia","Ernest Batson Price",
        "CiNii Books, National Institute of Informatics","1933","Catalog note: Ph.D. thesis, Johns Hopkins University, 1933",B,"NCID BB02783089")
    doc("maroon","https://campub.lib.uchicago.edu/text/?docId=mvol-0004-1937-0514",
        "International House candle ceremony notice",None,"The Daily Maroon / University of Chicago Library","1937-05-14",
        "May 14 issue; 'Director Opens Ceremony' names Dr. Ernest Price",C)
    doc("argus","https://library.usi.edu/record/1538822/files/4436.pdf%3B#page=4",
        "International House event notice",None,"The Evansville Argus / University of Southern Indiana","1940-01-05",
        "p. 4; International House story names Ernest Price as director",C)
    orgs=[existing_org(db,P+k,oid) for k,oid in [
        ("army",ARMY_ID),("barnard","2fccdad1-6dea-523a-9ba5-4a9c954dda43"),
        ("state","4d2fbb5f-218d-5445-b7b3-4c2fd22f0286"),("jhu","eaf88b32-6153-57ab-8918-940e56a54628")]]
    orgs.append(dict(key=P+"airways",canonical_name="China Airways",historical_name="China Airways Federal, Inc.",
        aliases=["China Airways Federal, Inc."],organization_type="airline",sector="business_and_industry",
        normalization_notes="The archival description abbreviates the period airline name; the roster identifies this as a precursor of CNAC. Do not substitute a later operator."))
    return docs,orgs


def revise_ernest(out,old):
    role=next(a for a in old["affiliations"] if a["key"]==ERNEST_ROLE)
    claim=next(c for c in old["claims"] if c.get("affiliation_key")==ERNEST_ROLE)
    notes="Attested in 1937, 1938 and January 1940; the appointment and departure dates remain unknown. No immediate pre-OSS or last-civilian status established."
    out["affiliations"].append(dict(role,start_date=None,end_date=None,date_precision=notes,research_notes=notes))
    out["claims"].append(dict(claim,
        claim_text="Ernest Batson Price was director of International House at the University of Chicago, attested in 1937, 1938 and 1940, and was a professor.",
        evidence_paraphrase="The campus paper and a contemporary newspaper document the directorship in 1937 and 1940; the existing university records identify the fuller role.",
        temporal_assessment=notes,sources=[*claim["sources"],dict(source_key=P+"maroon"),dict(source_key=P+"argus")]))
    out["organizations"].extend(o for o in old["organizations"] if o["key"]==role["organization_key"])
    source_keys={s["source_key"] for s in claim["sources"]}
    out["sources"].extend(d for d in old["sources"] if d["key"] in source_keys)


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes research.")
    db.execute("PRAGMA temp_store=MEMORY")
    check_scope(db,archive)
    old=json.loads(OLD.read_text(encoding="utf-8"))
    docs,orgs=sources_and_organizations(db,old)
    rows={r:(name,BOX,prior,attempt,identity,new,variants,assessment,f"Box 619: {follow}",context,roles(r))
          for r,(name,identity,prior,new,attempt,variants,assessment,follow,context,_) in CASES.items()}
    out=assemble(db,started,completed,docs,orgs,rows,page=PAGE,prefix=P,reviewer="Before OSS: Box 619 documentary review")
    for d in out["sources"]:
        d["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        a.update(query_text=CASES[r][-1],query_variant_type="box619_documentary_review",
                 research_notes=CASES[r][7],rejection_reasons=CASES[r][7])
        if r==JOHN:
            a.update(outcome="candidate_found",research_notes=LIBRARY_LEAD,rejection_reasons=LIBRARY_LEAD,
                     last_error_redacted="Draft record source access denied (403); no attempt to bypass.")
    for u in out["person_updates"]:
        u["archival_review_priority"],u["manual_review_required"]=db.execute(
            "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
    revise_ernest(out,old)
    return out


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
