"""Complete the Box 582 second pass and extend documentary evidence into Box 583."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_MEMBER, ARMY_RECORD_LENGTH, _card_context, historical_entry_date
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, HQ, IDENTITY, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1317_box581_closeout import CASES as PREVIOUS, OUT as PREVIOUS_BUNDLE

DATE, LOC = "2026-12-03", "230/86/38/02"
OUT = ROOT / f"research/evidence-box582-closeout_batch-1318_{DATE}.json"
U, H, AMB, PROB = "unresolved", "high_confidence", "ambiguous", "probable"
HAZEL, THEO_D, PALOSKY, SOTO, KUSA = 35537, 35603, 35606, 35613, 35622
HAZEL_MEMOIR = "https://www.cwvillage.org/wp-content/uploads/CWV-Villager-Mar2012-web.pdf#page=7"
JHU = "https://jscholarship.library.jhu.edu/bitstreams/0712edab-6825-4ece-b69e-e5620b3b533b/download"
BOARD = "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=16"
BOARD_INDEX = "https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=15"
SOTO_HISTORY = "https://annapolis-greek-heritage.org/alvanos-panagiotareas-family-heritage/"


def box_of(k):
    return 582 if k<35612 else 583


CASES = {
    35527:("George Palley",None,ARCHIVE,2,AMB,IDENTITY,
           "This ungraded Palley filing is separate from George Pallay, whose note is only 'possibly'. A George T. Palley in a 1930 Rutgers yearbook lacks an independent wartime bridge.",
           "Read both original folder covers for a cross-reference and compare any dated earlier affiliation.",("rutgers","pallay")),
    35528:("James L Pallord",None,ARCHIVE,2,U,ARCHIVE,
           "The printed surname is Pallord. Neither the exact literal Army band nor the reviewed same-surname/variant leads establish a signed spelling or earlier job.",
           "Recover the full signed surname, service or employment and any alternate filing.",()),
    35530:("* Palmbaum",None,IDENTITY,2,U,IDENTITY,
           "The given-name field is an asterisk and the note is 'no first n'. Surname-only search results do not establish which Palmbaum the row represents.",
           "Request the original initial or first name, full folder label and any signed appointment.",()),
    35533:("Constance B Palmer",None,ARCHIVE,2,U,ARCHIVE,
           "The original supplies B but no grade or protected field. Unbridged Palmer names and the empty literal Army band cannot establish a prior job.",
           "Obtain the signed name, OSS organizational unit and dated civilian work.",()),
    35534:("Dixie S Palmer","Caf-5",ARCHIVE,2,U,ARCHIVE,
           "The CAF-5 filing does not match the name form Eddie Dixie Palmer on the later Illinois degree list. Elsewhere a Dixie S. Palmer namesake is not linked to wartime federal work.",
           "Compare the civilian appointment form, name variants and earlier employer.",("illinois",)),
    35535:("Donald D Palmer",None,ARCHIVE,2,AMB,IDENTITY,
           "Four literal D-compatible Army records report different entry dates and civilian categories, including one postwar entry. No printed identifier or branch selects any of them.",
           "Compare signed full name, service reference and dates before attributing prior work.",()),
    HAZEL:("Hazel Palmer","Caf-5",IDENTITY,2,PROB,IDENTITY,
           "The archaeologist's own account places her overseas with OSS as a civilian in October 1944. The commencement program gives the July 1944 doctoral date; the 1952–1953 placement report documents her Museum of Fine Arts position after the war. The unsigned CAF-5 index line still needs an appointment-level bridge.",
           "Find the signed first appointment date, check the indexed grade and date any work or enrollment between her degrees and entry into OSS.",
           ("hazel-memoir","jhu","ascsa","hazel-obit")),
    35540:("Howard M Palmer","Capt",ARCHIVE,2,AMB,IDENTITY,
           "The padded comparison is empty. Nearby Howard V. Palmer has a different initial, grade and a separate protected match; his earlier textile category is not transferred.",
           "Verify the original officer reference, branch and dated prior orders.",("howard-v",)),
    35542:("Jenny Palmer",None,ARCHIVE,2,U,ARCHIVE,
           "The original gives Jenny, not Jennifer or Jennie. No independent ID ties the common-name leads or the empty literal Army band to a wartime affiliation.",
           "Check the original signed name, grade and previous employment.",()),
    35543:("Luther R Palmer Jr.","EM 1/c",ARCHIVE,2,AMB,IDENTITY,
           "The printed Jr. and EM 1/c distinguish this filing from unbridged Luther Palmer namesakes. A later institutional profile with the same suffix gives no matching Navy service.",
           "Check the original naval muster, exact rating and signed prior-job information.",("luther-postwar",)),
    35544:("Norman R Palmer","SP 1/c",ARCHIVE,2,U,ARCHIVE,
           "The padded Army comparison is empty; an Army file is not the expected naval source. Same-surname naval casualty records do not identify the indexed Norman R.",
           "Request the original Navy reference and muster or assignment chronology.",()),
    35545:("Pauline Palmer","Caf-4",ARCHIVE,2,U,ARCHIVE,
           "Caf-4 is the only printed work clue. Name-only candidates provide no dated OSS or named earlier employer bridge.",
           "Obtain signed civilian duties, posting dates and original previous-work statement.",()),
    35601:("Raye Palmer",None,ARCHIVE,2,U,ARCHIVE,
           "No literal Army candidate. The PDF prints Raye; Ray and Rae are unconfirmed search variants.",
           "Read the signed name and earliest date in the original jacket.",()),
    35602:("Theodore P Palmer","Capt",ARCHIVE,2,AMB,IDENTITY,
           "The captain has a different initial and no suffix; neither the War Department memorandum signed by Theodore D. Palmer Jr. nor a same-first-name Army candidate links to this filing.",
           "Check the commission reference and original orders before attributing any Army training assignment.",("theodore",)),
    THEO_D:("Theodore D Palmer Jr.","Col",IDENTITY,2,PROB,IDENTITY,
           "The signature block in the September 13, 1943 memorandum gives the same initialized name and suffix, as an Infantry lieutenant colonel and acting training director. Neither the identifier nor the first OSS date is established by the memorandum, so the role remains a candidate rather than a pre-OSS posting.",
           "Find the signed commissioning record and OSS effective date. Compare with the 1943 Army Specialized Training Division appointment.",("theodore",)),
    35604:("William H Palmer","Cpl",ARCHIVE,2,AMB,IDENTITY,
           "No padded agreement, and 31 literal Army records fit H. The adjacent civilian William A. Palmer is a separate filing.",
           "Require the signed full name plus at least one other independent identifier before assigning earlier work.",()),
    35605:("William A Palmer","P-2",ARCHIVE,2,AMB,IDENTITY,
           "There are 18 compatible Army name-band candidates, none corroborating the P-2 civilian row. No William H. service evidence is transferred.",
           "Find first signed civilian appointment and a second independent identifier.",()),
    PALOSKY:("Joseph L Palosky","1st Lt",ARCHIVE,2,PROB,IDENTITY,
           "A dated OSS board interview and its register name Master Sergeant Joseph L. Palosky. The official enlisted Army card agrees on the rare full initialized name, October 1940 entry and broad mining field. The index instead lists a lieutenant; the commission and identifier transition are not yet documented.",
           "Obtain orders for the commission and compare both references. Check the exact transfer from 12th Infantry and a named civilian mine or employer.",
           ("palosky-board","palosky-index")),
    35607:("Phyllis M Palson",None,ARCHIVE,2,U,ARCHIVE,
           "The original reads Palson with M; no contemporary namesake or confirmed spelling variant establishes the indexed person.",
           "Recover the signed spelling, work history and service or civilian grade.",()),
    35609:("Francis Pamplin","Caf-9",ARCHIVE,2,U,ARCHIVE,
           "The index gives Francis without initial and CAF-9. The available WWII Gazette Pamplin entry does not establish this civilian filing; neither nearby commissioned Pamplin is assigned to it.",
           "Request the signed civilian appointment, actual work and earlier dates.",()),
    35612:("Peter M Panagakos","T/Sgt",ARCHIVE,2,H,TEMPORAL,
           "The exact, nonshared Army card dates enlistment to March 1941 and records a weaver group. The Greek Group VII roster has the compatible name and grade; it does not identify a mill. A later differently initialed Panagakos is not adopted.",
           "Find the named workplace, initial Army unit and first OSS posting.",("groups",)),
    SOTO:("Sotirios Panagiotareas","Pvt",ARCHIVE,2,H,TEMPORAL,
          "The exact protected Army match records October 1941 U.S. enlistment and a civilian waiting-tables group. A family history with the rare full name and matching wartime American Army context places his earlier Greek Army service in 1935–1937. Its restaurant ventures are postwar; the alternate later surname is not the nearby Peter N. Panos.",
          "Verify Greek muster and any original middle name or surname change. Find the pre-service workplace and earliest OSS assignment.",
          ("soto",)),
    35614:("Arthur J Panagiotopoul","Capt",IDENTITY,2,U,IDENTITY,
           "The original stops at Panagiotopoul. The padded comparison is empty. Other expanded-surname records, including a differently named USAAF flier, are not an identity bridge.",
           "Obtain the complete signed surname, branch and officer appointment before assigning any variant.",()),
    35615:("Anthony Panaro","Cpl",ARCHIVE,4,H,TEMPORAL,
           "The exact nonshared Army card gives March 1943 and the broad machine-shop/related category. The Peedee roster agrees on wartime name and grade, but not the earlier employer or exact trade.",
           "Find the named workplace and dates; check initial orders and any intervening unit.",("groups",)),
    35617:("Joseph P Pando","S/Sgt",ARCHIVE,2,H,TEMPORAL,
           "The exact nonshared card records July 1941 Army entry and a baker category. It does not name a bakery, and the printed 'Parorbe' is not decoded as an alias.",
           "Verify the full cross-reference, bakery or employer and initial COI/OSS appointment.",()),
    35618:("John C Pangborn Jr.","2nd Lt",ARCHIVE,2,AMB,IDENTITY,
           "The padded comparison is empty. A postwar newspaper names industrialist John C. Pangborn, without the suffix or any wartime identity corroboration. Neither industrial office nor employment is assigned.",
           "Find the signed commission with suffix, independent identity markers and first assignment.",("pangborn",)),
    35619:("Peter N Panos","Pvt",ARCHIVE,2,H,TEMPORAL,
           "An exact, nonshared Army record dates February 1943 enlistment and lists the shipping/receiving group. This is distinct from Sotirios Panagiotareas and no shipping company is named.",
           "Verify the employer and first assignment; do not equate the two printed surnames.",()),
    KUSA:("Kusa Panyarjun","Pfc",ARCHIVE,2,H,TEMPORAL,
          "The nonshared matched Army card records February 1943 entry and student status. The already documented Penn affiliation in 1941 and later Panyarachun alumni spelling do not prove uninterrupted enrollment, a prior employer or a direct transfer.",
          "Find dated leave or enlistment and earliest OSS assignment orders; keep his later travel business out of pre-OSS coverage.",
          ("kusa-alumni",)),
}

MATCHES = {
    35612:("120341","415"), SOTO:("091041","227"), 35615:("090343","678"),
    35617:("140741","401"), 35619:("120243","134"), KUSA:("110243","992"),
}
PADDED = {35540,35544,35604,PALOSKY,35614,35618}
NOTES = {35530:"no first n",35617:"Parorbe"}
LABELS = {
    35612:("Textile weavers",173),
    SOTO:("Waiting tables outside private households",172),
    35615:("Machine-shop or related work, not elsewhere classified",174),
    35617:("Baker",173),
    35619:("Shipping and receiving clerks",171),
}


def validate(db,archive):
    rows=list(db.execute("""SELECT source_page*100+source_row_number,rank_raw,archive_location,notes_raw,box_number
                            FROM source_records WHERE box_number IN (582,583)"""))
    last_box={r[0] for r in rows if r[4]==582}
    if last_box!=set(range(35526,35547))|set(range(35601,35612)) or last_box-PREVIOUS.keys()!={k for k in CASES if box_of(k)==582}:
        raise ValueError("Recheck Box 582 coverage.")
    chosen=[r for r in rows if r[0] in CASES]
    if len(chosen)!=len(CASES) or any((r[1],r[2],r[3] or "",r[4])!=(CASES[r[0]][1],LOC,NOTES.get(r[0],""),box_of(r[0])) for r in chosen):
        raise ValueError("Recheck printed grades and routing.")
    for pair in ((35523,35527),(35539,35540),(35602,THEO_D),(SOTO,35619)):
        n,=db.execute("""SELECT count(DISTINCT person_id) FROM person_source_links
                          JOIN source_records USING(source_record_id)
                          WHERE source_page*100+source_row_number IN (?,?)""",pair).fetchone()
        if n!=2:
            raise ValueError("Keep separate filings separately attributed.")
    comps={r["page"]*100+r["row"]:r for r in compare(db,archive,355,356,True,True)["rows"] if r["page"]*100+r["row"] in CASES}
    if comps.keys()!=MATCHES.keys()|PADDED:
        raise ValueError("Recheck eligibility of protected comparisons.")
    for k,row in comps.items():
        actual=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
                for m in row["matches"]]
        expected=[("name_agrees",*MATCHES[k],"enlistment")] if k in MATCHES else []
        if row["shared_identifier"] or actual!=expected or row["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit"):
            raise ValueError(f"Recheck Army comparison at {k}.")
    # compare has already checked the uncompressed payload digest. The row is
    # independently name/date-compatible with the board, not an officer-ID match.
    with ZipFile(archive) as z, z.open(ARMY_BULK_MEMBER) as f:
        f.seek((746738-1)*ARMY_RECORD_LENGTH)
        row=f.read(ARMY_RECORD_LENGTH)
    if (row[8:32].strip(),row[41:47],_card_context(row)[-1])!=(b"PALOSKY JOSEPH L",b"101040","721"):
        raise ValueError("Recheck the independent Palosky enlisted-name lead.")


def findings(k):
    if k==HAZEL:
        return [result("jhu-org","The Johns Hopkins University","Graduate student in archaeology and art",
                       "student","medium",B,"Master’s in 1943 and doctorate conferred July 3, 1944; exact enrollment span unknown",
                       "temporal_relation_uncertain",
                       "The Johns Hopkins program records a master’s in 1943 and a doctorate in archaeology and art at the July 1944 commencement.",
                       "The degrees precede her documented October 1944 overseas movement, not necessarily the first OSS appointment. This is education, not an employing institution.",
                       ("jhu",),("hazel-memoir","ascsa","hazel-obit"),end="1944-07-03",
                       location=("Baltimore","Maryland","United States"))]
    if k==PALOSKY:
        return [
            result("12th-infantry","12th Infantry","12th Infantry soldier",
                   "military_assignment","medium",A,"Army entry 10 October 1940; exact regiment assignment dates unknown",
                   "documented_prewar",
                   "Palosky’s May 1944 OSS board interview records Army entry on 10 October 1940 and service with the 12th Infantry before his early wartime intelligence assignment.",
                   "The board retrospectively calls the April 1942 appointment OSS, which predates formal establishment. It names the earlier regiment, but does not prove an uninterrupted transfer or the later commission.",
                   ("palosky-board",),("army","palosky-index","timeline")),
            result(None,None,"Coal miner; employer not named",
                   "unknown","medium",A,"Civilian work before Army service; exact dates unknown","documented_prewar",
                   "The wartime board described the interviewed Palosky’s civilian occupation as coal mining.",
                   "The Army card records a broad mining category. Neither source identifies a particular mine, company, or self-employment; the lieutenant filing link remains qualified.",
                   ("palosky-board",),("army","palosky-index")),
        ]
    if k not in MATCHES:
        return []
    raw,code=MATCHES[k]
    day=historical_entry_date(raw)
    earlier=k in {35612,SOTO,35617}
    phase="documented_prewar" if earlier else "temporal_relation_uncertain"
    timing=("The entry predates formal OSS establishment. The subsequent appointment and any COI service remain to be dated." if earlier else
            "This entry does not establish the first OSS assignment or a direct transfer.")
    supporting=("groups",) if k in {35612,35615} else ("soto",) if k==SOTO else ("kusa-alumni",) if k==KUSA else ()
    roles=[result("army-org","U.S. Army","U.S. Army enlistment","military_assignment","high" if earlier else "medium",A,
                  f"Army entry recorded {day}; unit and OSS appointment not established",phase,
                  f"The exact Army card dates his enlistment to {day}.",timing,
                  ("army","tech"),("timeline",*supporting),start=day)]
    if k in LABELS:
        label,im=LABELS[k]
        roles.append(result(None,None,label+" (Army civilian category)","unknown","medium",A,
                            f"Recorded at Army entry {day}; job dates unknown",phase,
                            f"The matched card records category {code}: {label.lower()}.",
                            "A grouped occupation does not specify an employer or exact individual duties.",("army",f"code-{im}"),("tech",)))
    if k==SOTO:
        roles.append(result("greek-org","Greek Army","Greek Army service","military_assignment","medium",C,
                            "1935–1937 according to the family history; no original muster checked","documented_prewar",
                            "A family history and its labeled period photograph place Sotirios Panagiotareas in the Greek Army from 1935 to 1937.",
                            "The rare matching name and independently documented subsequent U.S. enlistment support the qualified link. The precise Greek unit is not stated.",
                            ("soto",),("army",),start="1935",end="1937",location=(None,None,"Greece")))
    return roles


def docs_for(page,p,idx,army,tech,codes):
    docs=[
        dict(index_doc(idx,p,page,1,582),locator=f"Printed p. {page}, reviewed lines; protected fields withheld",
             archival_identifier="RG 226, Entry A1-224, Box 582" if page==355 else "RG 226, Entry A1-224, Boxes 582–583"),
        dict(army,key=p+"army",locator="Pinned Army bulk file; exact and padded-field comparison, separate literal Army name-band leads"),
        dict(tech,key=p+"tech",locator="Army card layouts and date and civilian-category fields"),
        source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives",None,"Finding aid; no individual personnel jacket reviewed",A),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
               "Establishment of COI and formal establishment of OSS",A),
    ]
    if page==355:
        return docs+[
            source(p+"rutgers","https://kenlew.com/collections/Rutgers/scarletletter/1930.pdf#page=185",
                   "The 1930 Scarlet Letter","Rutgers University students","Rutgers University", "1930",
                   "PDF image 185; George T. Palley student namesake, not attributed",C),
            dict(index_doc(idx,p,355,23,581),key=p+"pallay"),
            source(p+"illinois","https://www.trustees.uillinois.edu/trustees/minutes/1952/1952-09-24-uibot.pdf#page=50",
                   "Board of Trustees minutes","University of Illinois","University of Illinois","1952-09-24",
                   "PDF image 50; Eddie Dixie Palmer, a name variant lead not linked to CAF-5",A),
            dict(index_doc(idx,p,355,39,582),key=p+"howard-v"),
            source(p+"hazel-memoir",HAZEL_MEMOIR,"The Carleton-Willard Villager: Hazel Palmer’s wartime recollection",
                   "Hazel Palmer","Carleton-Willard Village","2012-03","Vol. 30, no. 1, p. 5; October 1944 civilian overseas movement",C),
            source(p+"jhu",JHU+"#page=7","The Johns Hopkins University: Conferring of Degrees",
                   "The Johns Hopkins University","Johns Hopkins University Sheridan Libraries","1944-07-03",
                   "Printed p. 12, PDF image 7; Archaeology and Art doctoral candidate and prior degrees",B),
            source(p+"ascsa","https://www.ascsa.edu.gr/archives/uploads/ASCSA_AR_72_1952-53.pdf#page=36",
                   "American School of Classical Studies at Athens: 72nd Annual Report","Committee on Placements",
                   "American School of Classical Studies at Athens","1953","PDF image 36; records postwar assistant curatorship",B),
            source(p+"hazel-obit","https://www.deefuneralhome.com/obituaries/dr-hazel-palmer","Dr. Hazel Palmer obituary",
                   None,"Dee Funeral Home","2014-07","Biography only; degrees and wartime OSS service","D_correlative_or_secondary"),
            source(p+"luther-postwar","https://www.andrews.edu/library/car/cardigital/Periodicals/Focus_AU/1980/1980-03.pdf#page=38",
                   "Focus: alumni profile","Andrews University","Andrews University","1980",
                   "PDF image 38; postwar Luther R. Palmer context, not Navy evidence",B),
        ]
    return docs+[
        dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
             locator=f"Army occupational groups, PDF image {im}") for im in sorted({v[1] for v in LABELS.values()})
    ]+[
        dict(source(p+"theodore","https://fedora.dlib.indiana.edu/fedora/get/iudl%3A2286833/OVERVIEW#page=4",
                    "Army Specialized Training Division memorandum to participating institutions","Theodore D. Palmer Jr.",
                    "Indiana University Libraries","1943-09-13","Date on p. 1; p. 4 signature block and duty title",A),
             archival_identifier="Indiana University digital object iudl:2286833"),
        dict(source(p+"palosky-board",BOARD,"May 1944 OSS Board proceedings: Joseph L. Palosky",
                    "Office of Strategic Services","Hoover Institution Library & Archives","1944-05-05",
                    "Printed p. 16, item VIII; prior regiment and civilian occupation, protected identifiers withheld",A),
             archival_identifier="HIA-GOODFELLOW-4-A-9-9-9; Hoover digital media 331573"),
        dict(source(p+"palosky-index",BOARD_INDEX,"OSS Board interview index","Office of Strategic Services",
                    "Hoover Institution Library & Archives",None,"PDF image 15, entry 407, master sergeant and Caserta",A),
             archival_identifier="Hoover digital media 331574"),
        source(p+"groups","https://ossog.info/personnel.html","OSS Operational Groups personnel",
               None,"OSS Operational Groups historical roster",None,"Peedee and Greek Group VII entries, not antecedent assignments",C),
        source(p+"soto",SOTO_HISTORY,"Alvanos and Panagiotareas Heritage",
               None,"Annapolis Greek Heritage",None,"Narrative and caption for 1935–1937 Greek service; postwar employment excluded",C),
        source(p+"pangborn","https://www.emmitsburgchronicles.com/wp-content/uploads/2018/10/EC_19550909.pdf#page=1",
               "Emmitsburg Chronicle: record enrollment at Mount St. Mary’s",
               None,"Emmitsburg Chronicle","1955-09-09","Front page; two Hagerstown industrialists, unbridged namesake",C),
        source(p+"kusa-alumni","https://thepenngazette.com/obituaries-161/","Pennsylvania Gazette obituaries",
               None,"University of Pennsylvania","2023-05","1947 class; Panyarachun variant, degree and later travel work",B),
    ]


def correct_howard_palmer_weaver_label(data):
    """Narrow the earlier Box 582 claim against the actual page of the codebook."""
    prior=json.loads(PREVIOUS_BUNDLE.read_text(encoding="utf-8"))
    key="b1317-p355-39-2"
    affiliation=next(a for a in prior["affiliations"] if a["key"]==key)
    claim=next(c for c in prior["claims"] if c["affiliation_key"]==key)
    if affiliation["role_title"]!="Weavers of textiles or glass products (Army civilian category)":
        raise ValueError("Recheck the exact prior label and claim ID.")
    wording="The matched Army record gives civilian category 415: textile weavers."
    data["affiliations"].append(dict(affiliation,role_title="Textile weavers (Army civilian category)"))
    data["claims"].append(dict(claim,claim_text=wording,evidence_paraphrase=wording))
    keys={s["source_key"] for s in claim["sources"]}
    data["sources"].extend(s for s in prior["sources"] if s["key"] in keys)


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    idx,army,tech,codes=official()
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    data=dict(bundle_version="b1318-box582-closeout-v1",reviewer="Before OSS: Box 582 closeout and selected Box 583 recheck",
              **{k:[] for k in fields})
    for page in (355,356):
        p=f"b1318-p{page}-"
        local={k:v for k,v in CASES.items() if k//100==page}
        orgs=[existing_org(db,p+"jhu-org","eaf88b32-6153-57ab-8918-940e56a54628")] if page==355 else [
            existing_org(db,p+"army-org",ARMY_ID),
            dict(key=p+"12th-infantry",canonical_name="12th Infantry Regiment, U.S. Army",historical_name="12th Infantry",
                 organization_type="infantry regiment",sector="military",country="United States",parent_organization_id=ARMY_ID,
                 normalization_notes="Distinct Army unit. The board calls it 12th Infantry and gives no battalion or company."),
            dict(key=p+"greek-org",canonical_name="Greek Army",historical_name="Greek Army",organization_type="military service branch",
                 sector="military",country="Greece",normalization_notes="Broad branch as reported. No unit or successive state identity is inferred."),
        ]
        # Keep the earlier Radcliffe and Penn affiliations; avoid duplicate student cards.
        packed={k%100:(v[0],box_of(k),v[2],v[3],v[4],v[5],None,v[6],
                        f"Box {box_of(k)}, {LOC}: {v[7]}",("army","hq",*v[8]),findings(k)) for k,v in local.items()}
        part=assemble(db,started,completed,docs_for(page,p,idx,army,tech,codes),orgs,packed,page=page,prefix=p,reviewer=data["reviewer"])
        for d in part["sources"]:
            d["access_date"]=DATE
        for a in part["research_attempts"]:
            v=CASES[page*100+int(a["key"].rsplit("-",1)[-1])]
            a.update(query_variant_type="box582_closeout",research_notes=v[6],rejection_reasons=v[6],
                     query_text=f"{v[0]}: printed grade and routing, eligible protected comparison, literal name-band evidence and source-specific documentary checks.")
        for u in part["person_updates"]:
            prior,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if prior in {"high","critical"}:
                u["archival_review_priority"]=prior
        for k in fields:
            data[k].extend(part[k])
    correct_howard_palmer_weaver_label(data)
    return data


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
