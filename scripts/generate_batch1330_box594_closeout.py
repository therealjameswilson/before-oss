"""Recheck Box 594 and document the reviewed Paledes/Peledes identity resolution."""

import argparse
from contextlib import closing
import csv
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import historical_entry_date
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, LOC = "2026-12-03", 594, "230/86/38/03"
OUT = ROOT / f"research/evidence-box594-closeout_batch-1330_{DATE}.json"
DECISIONS = ROOT / f"research/entity_review_decisions_batch-1330_{DATE}.csv"
P744 = ROOT / "research/evidence-page362-pelefsky-pendergast-review_batch-744_2026-10-04.json"
P745 = ROOT / "research/evidence-page363-pendleton-peratino-review_batch-745_2026-10-05.json"
U,H,PR,CONF = "unresolved","high_confidence","probable","confirmed"
ID,COMP,PREWAR = "needs_identity_review","completed","documented_prewar_employer_found"
PELEDES,PENDAR,PENETAR = (362,23),(362,44),(363,3)
CANON = "db249014-5fef-5cbf-a0a1-44aca33c0ce4"
ALIAS = "3cb126c4-4412-53cb-8394-aba5b867e5d9"
BOARD = "https://digitalcollections.hoover.org/internal/media/dispatcher/331532/full#page=13"
ROSTER = "https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=15"
FRUS = "https://history.state.gov/historicaldocuments/frus1941-43/d450"
DIARY = "https://history.state.gov/historicaldocuments/frus1941-43/d335"
EPHE = "https://www.persee.fr/doc/ephe_0000-0002_1938_num_52_48_17446"
AFSA = "https://afsa.org/sites/default/files/fsj-1979-06-june_0.pdf#page=25"
WALES = "https://era.ed.ac.uk/bitstream/handle/1842/34304/WalesTC_2005redux.pdf%3Fsequence%3D1%26isAllowed%3Dy#page=28"
MATCH_PALEDES = (
    "Boxes 581 and 594 print Nicholas P. with the same captain's grade and protected officer reference, "
    "under the one-vowel variants Paledes and Peledes. The Vis Board interview names Nicholas P. Paledes, "
    "uses the same protected reference and gives an earlier compatible lieutenant grade. The Board register "
    "independently identifies the interview. Both printed rows are retained and linked to one person."
)
MATCH_PENDAR = (
    "The exact distinctive name and civilian grade align with the wartime State Department records. "
    "A contemporary French academic report documents the same-named contributor to Byzantine-art study; "
    "the diplomatic recollection separately describes his art expertise and training in France."
)
TIMING_PENDAR = (
    "The editorial note establishes the Casablanca post before November 8, 1942, but does not date its end. "
    "The presidential itinerary calls Pendar Vice Consul at Marrakech in January 1943, while another editorial "
    "note gives Algiers. Neither fixes the terms of service or establishes the effective first OSS appointment."
)
CASES = {
    PELEDES:("Nicholas P Peledes","Capt",CONF,MATCH_PALEDES,
        "Retain both box references. Seek the store name and exact first military posting if further personnel records are opened.",
        ("paledes-index","board","board-roster")),
    (362,24):("Dorothy Pelefsky","CAF-2",U,
        "The exact printed name and CAF-2 do not establish a previous civilian office; no independently linked wartime appointment was found.",
        "Request signed appointment, full name and prior employer.",()),
    (362,25):("Reed Pelfray","1st Lt",U,
        "Pelfray is printed. The padded Army comparison is empty; Pelfrey records are search candidates only.",
        "Locate original commission, branch and signed spelling before applying a candidate chronology.",()),
    (362,26):("Frank J Pellacore","Cpl",U,
        "The exact Army comparison is empty. Related spellings and same-surname records provide no reliable earlier role.",
        "Obtain original enlistment and earlier work history.",()),
    (362,27):("Joseph J Pellecchia","Sgt",H,
        "Pellecchia and One fold are printed. The exact Army card dates October 1943 entry and a residual products-manufacturing group; it does not merge the nearby Joseph J Pelletier filing.",
        "Find the name of the actual manufacturer and check the signed folder routing.",("pellecchia","pelletier")),
    (362,28):("Joseph J Pelletier","Sgt",U,
        "Pelletier is a separate printed filing. The padded Army candidate differs in middle initial, and is not used to add an entry date or job.",
        "Obtain the signed name and branch and keep Pellecchia and Pelletier separate.",("pellecchia","pelletier")),
    (362,29):("Lucien P Pelletier","T/5",H,
        "The exact Army card dates April 1943 entry and boots-and-shoes production. The printed Also 088 note is preserved; no second Lucien Pelletier entry appears under that surname.",
        "Check what Also 088 refers to in the original file and find the actual shoemaking workplace and transfer orders.",()),
    (362,30):("Raoul Pelletier","S/Sgt",U,
        "Different first names and grades separate the three Pelletier filings. The French-language namesakes do not establish an earlier affiliation.",
        "Find signed service and initial assignment papers.",()),
    (362,31):("Mallby K Pelletreau","Pfc",PR,
        "Mallby is printed; the exact-field Army candidate reads Maltby. The signed original spelling and attribution remain unresolved.",
        "Compare the original enlistment and signed jacket before transferring the candidate date or occupation.",()),
    (362,32):("Anthony B Pelliccia","T/3",H,
        "The exact Army card dates April 1942 entry and a combined accountants and auditors group. The card gives no firm or accounting discipline.",
        "Find an original civilian employer record and dated OSS transfer.",()),
    (362,33):("Joseph M.C. Pellizary",None,U,
        "The index gives M.C. and a truncated Folder tr note. Candidate Italian spellings do not establish a wartime identity or workplace.",
        "Check the signed full name, routing note and pre-OSS work.",()),
    (362,34):("Francis W Peloquin",None,H,
        "The name and exact Army field agree, but the record dates December 1945, after formal OSS dissolution. Its civilian field cannot establish earlier employment or a career transition before OSS.",
        "Locate a genuine wartime appointment or earlier enlistment record; keep the late Army card out of the pre-OSS timeline.",("timeline",)),
    (362,35):("Cornelius H Pelton","Sgt",H,
        "The exact Army card dates June 1941 entry and a general farm-hands category. No farm or employing arrangement is identified.",
        "Find the original workplace and first unit before OSS.",()),
    (362,36):("Jane B Pelton","P-1",U,
        "The P-1 grade and B initial do not supply an earlier department or employer. The shared surname with the nearby filing is not an identity clue.",
        "Request signed civilian appointment and work history.",()),
    (362,37):("Anthony Peluso","T/4",U,
        "No confirming Army comparison or wartime bridge distinguishes the military namesakes.",
        "Find original enlistment and unit papers before assigning a previous employer.",()),
    (362,38):("John R Pemberton","Pfc",PR,
        "The exact-field Army candidate adds Jr., not printed in the index. There is no independent signed bridge to that filing or candidate date.",
        "Verify the suffix and signed service chronology before assigning earlier work.",()),
    (362,39):("Edward F Penak","T/Sgt",U,
        "The padded check reaches a name-agreeing record after formal OSS dissolution. It is not accepted as an identity or a pre-OSS work source.",
        "Find an earlier signed military record rather than applying the comparison-only late entry.",("timeline",)),
    (362,40):("William Pencak","1st Lt",U,
        "The padded Army comparison was empty; no earlier branch, employer or rank progression can be assigned.",
        "Locate the original officer papers and previous occupation or duty orders.",()),
    (362,41):("Robert J Pence","Pvt",H,
        "The exact Army card dates March 1943 entry and a residual chemical-products category, not a plant, trade title or chemical company.",
        "Find the actual employer and the earliest Army-to-OSS orders.",()),
    (362,42):("Clayton C Pend",None,U,
        "The index prints Pend and Folder e. The exact Army comparison is empty; no expanded surname or interpretation of the note is adopted.",
        "Check the signed name and original routing annotation before assigning a prior job.",()),
    (362,43):("Carolyn D Pendar","CAF-4",U,
        "Carolyn's separate CAF-4 entry provides no independent work-history bridge. Do not assign Kenneth Pendar's diplomatic work to this profile.",
        "Request original signed appointment and a dated prior workplace.",()),
    PENDAR:("Kenneth W Pendar","CAF-12",H,MATCH_PENDAR,
        "Find original appointment, consular transfers and the first OSS entry. Verify the later thesis's Harvard-librarian reference against personnel records before attributing that employer.",
        ("pendar-frus","pendar-diary","ephe","afsa","wales")),
    (362,45):("James R Pender",None,U,
        "The exact Army comparison is empty. A similar neighboring surname does not link this filing to Edward Pendergast.",
        "Find signed first appointment and earlier work history.",()),
    (362,46):("Edward S. H. Pendergast","T/Sgt",PR,
        "The exact-field candidate agrees on core name and initials but adds Jr. The index does not contain the suffix; no independent signed bridge was found.",
        "Verify original signature and suffix before adopting the candidate's entry date or job.",()),
    (363,1):("Kathryn M Pendleton","1st Lt",U,
        "The lieutenant's name and M initial do not establish branch, prior profession or which namesake is represented.",
        "Find the signed commission, branch and earlier service or civilian employment.",()),
    (363,2):("William H Pendleton","Lt",U,
        "French is a literal index note. Other William H. Pendleton records lack a corroborated link to the lieutenant or his earlier affiliation.",
        "Find a signed French or U.S. commission and its dates; do not infer nationality from the note alone.",()),
    PENETAR:("Michael P Penetar","T/5",H,
        "The exact Army card dates December 1942 entry and a general salespersons category. The university's wartime roster records the class of 1942, not whether student status directly preceded Army service.",
        "Check actual attendance dates, civilian sales workplace and first OSS orders.",("scranton",)),
    (363,4):("Helen L Penland",None,U,
        "The L is printed without grade or protected Army comparison; the civilian namesakes lack an independently linked wartime appointment.",
        "Seek signed full name and dated civilian work history.",()),
    (363,5):("Morris Penn","T/5",H,
        "Folder e is printed. The exact Army card dates February 1944 entry; the occupation field supplies no specific role or employer.",
        "Locate the routed jacket, civilian employment records and initial duty assignment.",()),
    (363,6):("Rylie L Penn","T/4",H,
        "Rylie is printed. The exact Army card dates February 1941 entry and records the retail managers group without naming a store or company.",
        "Find the historical retailer and first postings.",()),
    (363,7):("Anial E Pennell",None,H,
        "The exact name-matching Army card dates April 1942 entry and a railroad switchmen category. It gives no railroad company; the postwar Anial A. record has a different initial.",
        "Find a pre-service employer with the matching middle initial or signed service linkage.",()),
    (363,8):("Thomas F Penney",None,U,
        "Penney is printed with F. Penny or similar names are search leads only, with no earlier job adopted.",
        "Obtain the signed appointment, full name and preceding work chronology.",()),
}
NOTES={(362,27):"One fold",(362,29):"Also 088",(362,33):"Folder tr",(362,42):"Folder e",
       (363,2):"French",(363,5):"Folder e"}
M="name_agrees"
MATCHES={
    (362,27):(M,"141043","513","enlistment"),(362,28):("middle_disagreement","030140","223","enlistment"),
    (362,29):(M,"280443","661","enlistment"),(362,31):("name_conflict","060243","002","enlistment"),
    (362,32):(M,"130442","001","enlistment"),(362,34):(M,"011245","590","enlistment"),
    (362,35):(M,"100641","316","enlistment"),(362,38):(M,"100443","074","enlistment"),
    (362,39):(M,"241245","248","enlistment"),(362,41):(M,"130343","853","enlistment"),
    (362,46):(M,"270141","106","enlistment"),PENETAR:(M,"081242","175","enlistment"),
    (363,5):(M,"250244","992","enlistment"),(363,6):(M,"070241","072","enlistment"),
    (363,7):(M,"040442","744","enlistment"),
}
EMPTY={PELEDES,(362,25),(362,26),(362,40),(362,42),(362,45)}
PADDED={PELEDES,(362,25),(362,28),(362,39),(362,40)}
OCCUPATIONS={
    (362,27):("Occupations in manufacture of miscellaneous products",174),
    (362,29):("Occupations in manufacture of boots and shoes",173),
    (362,32):("Accountants and auditors",170),(362,35):("General farm hands",172),
    (362,41):("Occupations in production of chemical products not elsewhere classified",173),
    PENETAR:("Salespersons",171),(363,6):("Retail managers",171),(363,7):("Railroad switchmen",174),
}
ADOPTED=set(OCCUPATIONS)|{(363,5)}
OLD={PELEDES:PREWAR,PENDAR:COMP,**dict.fromkeys(((362,31),(362,38),(362,46)),ID)}
NEW={**OLD,**dict.fromkeys(ADOPTED,TEMPORAL),PENDAR:TEMPORAL}


def validate(db,archive):
    rows=list(db.execute("""SELECT source_page,source_row_number,rank_raw,archive_location,notes_raw
                            FROM source_records WHERE box_number=?""",(BOX,)))
    if len(rows)!=32 or {r[:2] for r in rows}!=CASES.keys() or any(
        r[2:]!=(CASES[r[:2]][1],LOC,NOTES.get(r[:2])) for r in rows
    ):
        raise ValueError("Recheck Box 594 coverage, grade, notes or routing.")
    twins=db.execute("""SELECT r.source_page,r.source_row_number,r.last_name_raw,r.first_name_raw,
                               r.middle_initial_raw,r.rank_raw,r.serial_number_normalized,l.person_id
                        FROM source_records r JOIN person_source_links l USING(source_record_id)
                        WHERE (r.source_page=355 AND r.source_row_number=16)
                           OR (r.source_page=362 AND r.source_row_number=23)
                        ORDER BY 1,2""").fetchall()
    if ([r[:6]+r[7:] for r in twins]!=[(355,16,"Paledes","Nicholas","P","Capt",CANON),
                                      (362,23,"Peledes","Nicholas","P","Capt",ALIAS)]
        or not twins[0][6] or twins[0][6]!=twins[1][6]
        or db.execute("SELECT COUNT(*) FROM source_records WHERE serial_number_normalized=?",(twins[0][6],)).fetchone()[0]!=2):
        raise ValueError("Recheck both Paledes index spellings and the unique two-row reference group.")
    items={(r["page"],r["row"]):r for r in compare(db,archive,362,363,True,True)["rows"]
           if (r["page"],r["row"]) in CASES}
    if items.keys()!=MATCHES.keys()|EMPTY:
        raise ValueError("Recheck Box 594 Army comparison eligibility.")
    for k,r in items.items():
        cards=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
               for m in r["matches"]]
        if cards!=([MATCHES[k]] if k in MATCHES else []) or r["shared_identifier"]!=(k==PELEDES) or (
            r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
        ):
            raise ValueError(f"Recheck Army comparison at row {k}.")


def findings(k):
    if k==PENDAR:
        return [result("ephe-school","École pratique des hautes études","Contributor to Byzantine art seminar",
            "professional_affiliation","high",A,"Reported in the 1939–40 annual volume; exact presentation date unknown",
            "documented_prewar",
            "André Grabar's annual report records Kenneth Pendar presenting research on Byzantine imperial iconography.",
            "The report establishes a research presentation, not employment, formal degree enrollment or a continuous appointment.",
            ("ephe",),("afsa","pendar-frus"),location=("Paris",None,"France"))]
    if k not in ADOPTED:
        return []
    _,raw,code,_=MATCHES[k]
    day=historical_entry_date(raw)
    prior=k in ((362,35),(363,6))
    basis="documented_prewar" if prior else "temporal_relation_uncertain"
    roles=[result("army","U.S. Army","U.S. Army enlistment","military_assignment","high" if prior else "medium",A,
        f"Recorded {day}; first unit and transfer date not established",basis,
        f"The exact name-matching Army card dates entry to {day}.",
        "The card does not name the previous unit or date the first OSS appointment.",
        ("army-data","tech"),("scranton",) if k==PENETAR else ("timeline",),start=day)]
    if k in OCCUPATIONS:
        label,img=OCCUPATIONS[k]
        roles.append(result(None,None,label+" (Army civilian category)","unknown","medium",A,
            f"Recorded {day}; dates of civilian work unknown",basis,
            f"The Army card records civilian category {code}: {label.lower()}.",
            "This code does not name an employer, job title or the last civilian workplace.",
            ("army-data",f"code-{img}"),("tech",)))
    return roles


def revise_pendar(part,prior,p):
    job=next(a for a in prior["affiliations"] if a["key"]=="kenneth-pendar-state-vice-consul-b744")
    claim=next(c for c in prior["claims"] if c.get("affiliation_key")==job["key"])
    stmt=("Kenneth Pendar was American Vice Consul in Casablanca before the November 1942 landings. "
          "The exact end of the Casablanca posting and its relationship to his first OSS appointment are not established.")
    part["affiliations"].append(dict(job,organization_key=p+"state",end_date=None,
        date_precision="Casablanca post documented before November 1942; precise start and end unverified",
        research_notes=TIMING_PENDAR))
    part["claims"].append(dict(claim,claim_text=stmt,evidence_excerpt=None,evidence_paraphrase=stmt,
        temporal_assessment=TIMING_PENDAR,identity_match_assessment=MATCH_PENDAR,match_notes=MATCH_PENDAR,
        sources=[dict(source_key=p+"pendar-frus"),dict(source_key=p+"pendar-diary",support_type="context_only")]))


def add_paledes_identity(part,p):
    statement="Paledes and Peledes are two printed spellings for the same Nicholas P., identified by the wartime Board interview."
    part["claims"].append(dict(key=p+"paledes-peledes-linked",person_id=CANON,claim_type="identity",
        claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=MATCH_PALEDES,
        match_notes=MATCH_PALEDES,temporal_assessment="The interview confirms the identity during OSS service, not an exact promotion date.",
        source_quality=A,claim_confidence="confirmed",publication_status="published",
        sources=[dict(source_key=p+k) for k in ("index","paledes-index","board","board-roster")]))


def review_rows():
    reviewer,version="Before OSS documentary review","batch-1330-v1"
    return [
        ("person_entity",ALIAS,"merge_into:"+CANON,MATCH_PALEDES,reviewer,version),
        ("claim",_stable_id("claim","duplicate-nicholas-paledes-b729"),"rejected",
         "Replaced by the documented two-row identity resolution; the prior disagreement remains in the review trail.",reviewer,version),
        ("affiliation",_stable_id("affiliation","nicholas-paledes-grocery-b743"),"rejected",
         "Suppress duplicate public grocery affiliation after identity resolution; the accepted canonical grocery finding is retained.",reviewer,version),
        ("claim",_stable_id("claim","nicholas-paledes-grocery-claim-b743"),"rejected",
         "Duplicates the canonical last civilian claim from the same primary interview; no evidence is discarded.",reviewer,version),
    ]


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    prior=json.loads(P744.read_text(encoding="utf-8"))
    scranton=next(d for d in json.loads(P745.read_text(encoding="utf-8"))["sources"] if d["key"]=="scranton-aquinas-b745")
    idx,army,tech,codes=official()
    out=dict(bundle_version="b1330-box594-closeout-v1",reviewer="Before OSS: Box 594 documentary review",
             sources=[],organizations=[],affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for page,start,end in ((362,23,46),(363,1,8)):
        p=f"b1330-p{page}-"
        docs=[
            dict(index_doc(idx,p,page,start,BOX),locator=f"Printed p. {page}, rows {start}–{end}; protected fields withheld"),
            dict(army,key=p+"army-data",locator="Pinned Army file; exact and comparison-only padded fields"),
            dict(tech,key=p+"tech",locator="Army card layout and civilian occupation field"),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
                   "COI establishment, OSS formal dates and 1945 dissolution",A),
            *[dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                   locator=f"Army occupation classification, PDF image {im}") for im in ((170,172,173,174) if page==362 else (171,174))],
        ]
        orgs=[existing_org(db,p+"army",ARMY_ID)]
        if page==362:
            docs.extend([
                dict(index_doc(idx,p,355,16,581),key=p+"paledes-index"),
                dict(index_doc(idx,p,362,27,BOX),key=p+"pellecchia"),
                dict(index_doc(idx,p,362,28,BOX),key=p+"pelletier"),
                source(p+"board",BOARD,"OSS Board interview at Vis: Nicholas P. Paledes","Office of Strategic Services",
                    "Hoover Institution Library & Archives","1944-05","PDF image 13, entry III; protected reference compared, not reproduced",A),
                source(p+"board-roster",ROSTER,"Index to OSS Board interviews","Office of Strategic Services",
                    "Hoover Institution Library & Archives","1944","PDF image 15, entry 406; name, grade and interview location",A),
                source(p+"pendar-frus",FRUS,"Notes by the President's Special Assistant (Hopkins)","Harry L. Hopkins",
                    "Office of the Historian, U.S. Department of State","1943-01-24","Paragraph on Pendar and editorial footnote 9",A),
                source(p+"pendar-diary",DIARY,"Log of the President's trip to Casablanca",None,
                    "Office of the Historian, U.S. Department of State","1943-01","Published document 335, printed p. 535, Marrakech vice-consul mention",A),
                source(p+"ephe",EPHE,"XII — Christianisme byzantin et archéologie chrétienne","André Grabar",
                    "École pratique des hautes études / Persée",None,"Annuaire 1939–1940, pp. 73–76; Kenneth Pendar presentation",A),
                source(p+"afsa",AFSA,"Foreign Service Journal, June 1979",None,"American Foreign Service Association",
                    "1979-06","PDF image 25, remarks about Pendar's art expertise and French studies",C),
                source(p+"wales",WALES,"The Secret War in the South: The Covert Center in Algiers","T. C. Wales",
                    "University of Edinburgh","2005-03-31",
                    "PDF image 28; Harvard librarian wording is an unverified employment lead only",C),
            ])
            state,=db.execute("""SELECT a.organization_id FROM affiliations a JOIN person_source_links l USING(person_id)
                                 JOIN source_records r USING(source_record_id) WHERE r.box_number=? AND r.source_page=362
                                 AND r.source_row_number=44 AND a.relationship_type='government_assignment'""",(BOX,)).fetchone()
            ephe=db.execute("SELECT organization_id FROM organizations WHERE canonical_name=?",
                            ("École pratique des hautes études",)).fetchall()
            if len(ephe)>1:
                raise ValueError("Resolve existing EPHE organization candidates.")
            orgs.extend((existing_org(db,p+"state",state),
                         existing_org(db,p+"ephe-school",ephe[0][0]) if ephe else
                         dict(organization(p+"ephe-school","École pratique des hautes études","higher education institution",
                            city="Paris",normalization_notes="Historical name is preserved; not merged with the University of Paris."),
                              country="France")))
        else:
            docs.append(dict(scranton,key=p+"scranton"))
        cases={}
        for k,(name,_,identity,match,follow,context) in CASES.items():
            if k[0]!=page:
                continue
            cases[k[1]]=(name,BOX,OLD.get(k,ARCHIVE),4 if k in ((362,32),(363,7)) else 2,
                         identity,NEW.get(k,ARCHIVE),None,match,f"Box {BOX}, {LOC}: {follow}",
                         ("army-data",*context) if k in MATCHES or k in EMPTY else context,findings(k))
        part=assemble(db,started,completed,docs,orgs,cases,prefix=p,page=page,reviewer=out["reviewer"])
        for s in part["sources"]:
            s["access_date"]=DATE
        if page==362:
            revise_pendar(part,prior,p)
            add_paledes_identity(part,p)
        for attempt in part["research_attempts"]:
            k=page,int(attempt["key"].rsplit("-",1)[-1])
            name,_,_,match,_,_=CASES[k]
            attempt.update(query_variant_type="box594_documentary_review",research_notes=match,rejection_reasons=match,
                query_text=f"{name}: verify the index, cross-references, eligible Army field and relevant institutional or wartime records.")
        for update in part["person_updates"]:
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",
                                 (update["person_id"],)).fetchone()
            update["archival_review_priority"]=priority
        for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
            out[key].extend(part[key])
    return out


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        payload=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(payload)
    OUT.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(review_rows())
