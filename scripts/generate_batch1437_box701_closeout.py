"""Document Box 701 intake dates, student roles, and unresolved identities."""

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
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import AMB, H, ID, OCC, U, load_old
from scripts.generate_batch1435_box699_closeout import DONE

BOX, DATE, P = 701, "2026-12-06", "b1437-box701-"
OUT = ROOT / f"research/evidence-box701-closeout_batch-1437_{DATE}.json"
LYMAN = ("The 1946 Infantry order confirms the indexed lieutenant colonel by exact protected identifier. "
         "A 1916 regimental newspaper names an Infantry officer Lyman A. Shaw, but it has no matching identifier "
         "or independently linked service history across the intervening decades.")
CHARLES = ("Rows 33 and 34 repeat the initialized name, protected identifier and box and remain two immutable "
           "source records linked to one reviewed person. Neither exact Army lookup returned a record; three literal "
           "Army leads do not establish a prior posting, employer or identity outside the two filings.")
DOUGLAS = ("A 1929 trade periodical identifies a Douglas Shearer as an MGM sound engineer. The candidate's working "
           "identity does not independently identify either initialized, unnumbered Box 701 filing.")
SHEEKS = ("Robert Bruce Sheeks's interview and Harvard account document a Marine and Navy language-training "
          "pathway. Yale's gallery-proof listing names Lt. Robert B. Sheeks in a separately described magazine item, "
          "not as an OSS officer. No examined source bridges him to the initials-only filing.")
SHEELER = ("The nonshared exact field and complete initialized name agree with the April 1942 Army intake card. "
           "Willard DeMont Sheeler's obituary explicitly places Harvard linguistic study before joining OSS. "
           "The card's transportation-occupation category names no employer, and neither the card nor the obituary "
           "dates the Harvard enrollment or Army posting. A 1951 directory cannot place Cornell study before OSS.")
SHEELINE = ("The distinctive initialized name and lieutenant rank agree with the February 1945 Air Corps record; "
            "the institutional memorial and firsthand profile connect this officer to Paul Cushing Sheeline. "
            "A 1941 student notice identifies the same name as a Crimson editor, and his later interview recalls "
            "serving as president. Neither source shows paid newspaper work or the exact presidential term.")

# Printed date/position independent of person IDs. The two Charles rows generate one review.
ROWS = {
    (422,20):("Lyman A Shaw",4,"confirmed",ARCHIVE,LYMAN,
        "Obtain the officer service register and commissioning papers, then check any connection to the earlier 74th Infantry officer.",("korea","rattler")),
    (422,21):("Phyllis Shaw",4,U,ARCHIVE,"The unnumbered, uninitialized filing does not independently identify a candidate with dated early work.",
        "Compare signed full name and earlier agency or work history.",()),
    (422,22):("Richard H Shaw",4,AMB,ID,"Five literal Army leads and no printed protected field cannot distinguish this initialized filing.",
        "Obtain the complete signed name, branch identifier and civilian work statement before selecting a candidate.",()),
    (422,23):("Robert J Shaw",4,H,TEMPORAL,"A nonshared exact field selects one of 21 literal Army leads. His November 1942 card documents intake and a civilian financial-clerical category, but no firm and no personal OSS reporting date.",
        "Locate the specific employer and the first Army and OSS orders; do not infer a bank or imply Army intake preceded this person's OSS relationship.",()),
    (422,24):("Jerome W Shay",1,AMB,ID,"The printed lieutenant rank is not an independent link to a specific civilian job or confirmed service card.",
        "Obtain officer register, branch and first assignment, then date the previous job.",()),
    (422,25):("Helen M Shea",1,AMB,ID,"The initialized name and an unnumbered filing supply no defensible match to an early workplace.",
        "Find signed full name, hiring paperwork and prior work statement.",()),
    (422,26):("James O Shea",1,AMB,ID,"Two literal Army leads are not an officer-number match, and the indexed CAPT does not resolve the branch or namesake.",
        "Use a commissioned-officer register and match the first duty and employer.",()),
    (422,27):("John J Shea",3,H,OCC,"The exact nonshared field selects a February 1942 card whose name field omits J. Surname and given name agree; the broad literal search saturated and is not independent support. The dated driver category does not identify a firm.",
        "Check the signed employment statement for a carrier or self-employment, and obtain the first transfer order.",()),
    (422,28):("Joseph C Shea",1,AMB,ID,"Three literal leads without a matching identifier fail to identify the correct Joseph C. Shea.",
        "Use the personnel jacket to establish signed names and dated earlier formation or workplace.",()),
    (422,29):("Michael J Shea",2,AMB,ID,"The exact printed field did not match the bulk Army file. Seven literal candidates cannot be selected by the T/3 grade alone.",
        "Verify the field and rank on the original intake and transfer papers; look for the employer separately.",()),
    (422,30):("Robert D Shea",1,AMB,ID,"Three literal Army leads do not connect the unnumbered filing to any candidate's prior work.",
        "Examine a signed application and original orders before selecting a candidate.",()),
    (422,31):("William L Shea",1,AMB,ID,"The index prints Ensign. Five Army literal leads are not a naval identity bridge.",
        "Locate the matching Navy register entry and reporting orders before assigning a candidate's work.",()),
    (422,32):("Germaine A Sheahan",1,U,ARCHIVE,"No independently dated early work was linked to this unnumbered initialized filing.",
        "Review the signed application, earlier names if documented, and prior employer statement.",()),
    (422,33):("Charles W Shearer",1,H,ARCHIVE,CHARLES,
        "Compare both filing references and recover direct work history or dated service assignment without duplicating the entity.",()),
    (422,34):("Charles W Shearer",1,H,ARCHIVE,CHARLES,
        "Compare both filing references and recover direct work history or dated service assignment without duplicating the entity.",()),
    (422,35):("Clyde Shearer",1,AMB,ID,"The first of two uninitialized filings does not contain an independent identifier tying it to the second or to dated work.",
        "Examine the first and second filing references separately for signed names and employment evidence.",()),
    (422,36):("Clyde Shearer",1,AMB,ID,"The second uninitialized filing has no independent bridge to the first filing or to an earlier employer.",
        "Obtain both physical filing references and compare rather than joining by name.",()),
    (422,37):("Douglas G Shearer",1,AMB,ID,DOUGLAS,
        "Identify the first jacket by signature, full name and wartime assignment before testing the MGM candidate.",("mgm",)),
    (422,38):("Douglas G Shearer",1,AMB,ID,DOUGLAS,
        "Identify the second jacket separately and use independent corroboration; do not duplicate MGM employment.",("mgm",)),
    (422,39):("Rudolph C Shearer",1,U,ARCHIVE,"No named earlier workplace or assignment can be tied to this filing from the tested comparisons.",
        "Read the signed index counterpart, earlier work declaration and any first assignment.",()),
    (422,40):("Roslyn T Shearin",1,U,ARCHIVE,"The uncommon initialized string still lacks a second identifier and dated documentation of work.",
        "Request signed name and dated position or school records from the original papers.",()),
    (422,41):("William H Shedden",1,U,ARCHIVE,"The padded field did not match. A separate literal match is only a namesake lead.",
        "Verify the printed field against the jacket and compare the first unit and earlier employment.",()),
    (422,42):("Francis C Sheehan",1,AMB,ID,"Two literal Army leads cannot identify the unnumbered filing or pick an earlier job.",
        "Establish full name, branch or civil agency, and dated work from source documents.",()),
    (422,43):("Morgan C Sheehan",2,U,ID,"Only a zero-padded seven-digit comparison returned the exact initialized name; the one literal result is the same lead, not a second identifier.",
        "Verify the field against signed papers before assigning the 1939 Army card, its occupation code, or any employer.",()),
    (422,44):("Stanley J Sheehan",1,AMB,ID,"The padded field did not match and two literal Army leads do not establish the same person.",
        "Verify the complete field and first assignment on the original papers.",()),
    (422,45):("Thomas C Sheehan",1,AMB,ID,"A single literal Army lead without a matching protected field or other corroboration does not establish identity.",
        "Compare signed complete name and dated initial work or branch documentation.",()),
    (422,46):("Nellie M Sheehy",1,U,ARCHIVE,"The unnumbered filing lacks a defensible identity-to-work or identity-to-affiliation link.",
        "Find the full signed name, hiring application and antecedent employment.",()),
    (423,1):("R B Sheeks",1,AMB,ID,SHEEKS,
        "Request the physical R B Sheeks filing, then look for a direct OSS order or a document linking the Marine candidate.",("sheeks-nps","sheeks-harvard","sheeks-yale")),
    (423,2):("Willard D Sheeler",1,H,DONE,SHEELER,
        "Obtain Army posting and Harvard enrollment orders, and Wisconsin and Cornell dated institutional records. Identify the actual earlier employer, if recorded.",("sheeler-post","ithaca")),
    (423,3):("Paul C Sheeline",1,H,DONE,SHEELINE,
        "Find the original liaison and OSS transfer orders and exact undergraduate editorial term; do not assume a student newspaper salary.",("sheeline-upi","sheeline-law","sheeline-1945","crimson-1941","crimson-1993")),
    (423,4):("Henry G Sheen",1,AMB,ID,"The CAPT rank and initialized name do not resolve the unnumbered filing to dated work.",
        "Find an official branch/commissioning record and confirm the civilian employer independently.",()),
    (423,5):("Herminia Sheeran",1,U,ARCHIVE,"The complete-looking but unnumbered name has no independently corroborated wartime link or dated earlier employment.",
        "Check alternate signed forms of the name and a contemporary work statement.",()),
    (423,6):("John H Sheerar",1,U,ARCHIVE,"The exact field and bounded literal spelling did not match; no evidence warrants silently correcting Sheerar to Shearer.",
        "Verify the spelling and field from the signed jacket before querying variants.",()),
    (423,7):("Stephen J Shefchuck",1,U,ARCHIVE,"Neither the exact field nor the bounded literal spelling matched. A transliteration is a search alias, not evidence of work.",
        "Find a signed full-name version, earlier identity document and dated employment or assignment.",()),
}

RANKS = {(422,20):"LT COL",(422,24):"LT",(422,26):"CAPT",(422,29):"T/3",
         (422,31):"Ensign",(423,3):"1ST LT",(423,4):"CAPT"}
# Card identity, ordinal and dates are verified from the source. Do not publish the padded lead.
CARDS = {
    (422,23):("name_agrees",("SHAW","ROBERT","J"),"031142","106",ENTRY),
    (422,27):("surname_given_only",("SHEA","JOHN"),"260242","736",ENTRY),
    (422,43):("name_agrees",("SHEEHAN","MORGAN","C"),"310839","800",ENTRY),
    (423,2):("name_agrees",("SHEELER","WILLARD","D"),"170442","144",ENTRY),
}
CODES = {(422,23):(171,"Financial institution clerks, not elsewhere classified"),
         (422,27):(174,"Chauffeurs and drivers, bus, taxi, truck, and tractor"),
         (423,2):(171,"Ticket, station, and express agents, transportation")}
PADDED = {(422,41),(422,43),(422,44)}
EXACT = {(422,23),(422,27),(422,29),(422,33),(422,34),(423,2),(423,6),(423,7)}
LITERALS = {(422,22):5,(422,23):21,(422,26):2,(422,28):3,(422,29):7,(422,30):3,
            (422,31):5,(422,33):3,(422,34):3,(422,41):1,(422,42):2,(422,43):1,
            (422,44):2,(422,45):1,(423,2):1,(423,3):1}
REPEATED = (422,34)
PUBLIC_ASSESSMENTS = {
    (422,37):"An earlier same-name career lacks an independent link to this filing. The two printed Douglas G Shearer filings remain separate.",
    (422,38):"An earlier same-name career lacks an independent link to this filing. The two printed Douglas G Shearer filings remain separate.",
    (423,1):"The initial-only filing cannot yet be matched to an independently documented wartime identity.",
}


def verify(db, archive):
    raw = db.execute("""SELECT source_page,source_row_number,s.display_name,coalesce(rank_raw,''),
       coalesce(notes_raw,''),archive_location,last_name,first_name,middle_name_or_initial,s.suffix,
       coalesce(serial_number_normalized,''),l.person_id
       FROM source_records s JOIN person_source_links l USING(source_record_id)
       WHERE box_number=? ORDER BY 1,2""", (BOX,)).fetchall()
    assert [tuple(x)[:6] for x in raw] == [
        (p,r,v[0],RANKS.get((p,r),""),"","230/86/40/05") for (p,r),v in ROWS.items()
    ]
    linked = {tuple(row)[:2]:tuple(row)[-2:] for row in raw}
    assert len({x[1] for x in linked.values()}) == 33
    assert linked[422,33] == linked[422,34] and linked[422,33][0]
    assert linked[422,35][1] != linked[422,36][1] and linked[422,37][1] != linked[422,38][1]
    ids, diag = plan(db, 422, 423, True)
    selected = {k:(v["page"],v["row"]) for k,v in diag.items() if (v["page"],v["row"]) in ROWS}
    assert set(selected.values()) == EXACT | PADDED
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"] ==
               ("seven_digit_zero_padded_lead" if pos in PADDED else "exact_eight_digit")
               for k,pos in selected.items())
    actual = {}
    for card in _verified_scan(archive, ids, ARMY_BULK_SHA256)[0]:
        pos = selected.get((card.source_record_id,card.person_id))
        if pos:
            assert pos not in actual
            actual[pos] = (card.alignment,tuple(_tokens(card.army_name)),card.entry_date_code,card.occupation_code,card.card_layout)
    assert actual == CARDS
    counts, saturated = {}, set()
    for i in range(0,len(raw),12):
        probes = {f"{p}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                  for p,r,_,_,_,_,s,f,m,x,v,_ in raw[i:i+12]}
        for key, group in scan_name_leads_bounded(archive, probes).items():
            pos = tuple(map(int,key.split(":")))
            if group.saturated:
                saturated.add(pos)
            elif group.leads:
                counts[pos] = len(group.leads)
    assert counts == LITERALS and saturated == {(422,27)}


def roles(pos):
    if pos in CODES:
        day = historical_entry_date(CARDS[pos][2])
        basis = EARLY if day < "1942-06-13" else OPEN
        page, label = CODES[pos]
        timing = ("The intake date predates formal OSS creation, but not necessarily prior COI contact."
                  if basis == EARLY else
                  "Intake occurred after OSS was established. The card does not date this individual's OSS entry.")
        return [
            result("army","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
                   "Dated intake event only",basis,f"The official card dates Army intake to {day}.",
                   timing+" It does not date a first active posting or transfer.",("army","tech"),start=day),
            result(None,None,label,"unknown","medium",A,"Civilian category recorded at Army intake",basis,
                   f"The official code list reads {label}.",
                   timing+" The broad category does not name an employer or establish last civilian employment.",
                   ("army",f"code{page}")),
        ]
    if pos == (423,3):
        return [
            result("harvard","Harvard College","Undergraduate student","student","high",B,
                   "Documented in May 1941; class of 1943",EARLY,
                   "A 1941 Harvard student notice names Paul C. Sheeline of Winthrop House; he was later interviewed among the class of 1943.",
                   "Education is not employment. The postwar law degree is separate.",
                   ("crimson-1941","crimson-1993"),("sheeline-law",),location=("Cambridge","Massachusetts","United States")),
            result("crimson","The Harvard Crimson","Student editor; later recalled as president","professional_affiliation","high",B,
                   "Editor by May 1941; exact dates of presidency not established",EARLY,
                   "The May 1941 notice calls Paul C. Sheeline an editor. In the class of 1943 retrospective, Paul Cushing Sheeline speaks as the newspaper's former president.",
                   "The sources attest to student editorial work; they do not establish paid employment or precise terms.",
                   ("crimson-1941","crimson-1993"),location=("Cambridge","Massachusetts","United States")),
        ]
    return []


def build(db, archive, started, completed):
    if datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory = sqlite3.Row
    verify(db, archive)
    old = {422:[load_old(f"evidence-page422-{n}_2026-10-17.json")
                 for n in ("shaskan-shaw-review_batch-864","shay-sheehy-review_batch-865")],
           423:[load_old("evidence-page423-sheeks-shepard-review_batch-866_2026-10-17.json")]}
    idx, army, tech, code = official()
    outlines = {
        422:(
            ("rattler","https://museum.dmna.ny.gov/application/files/4215/5579/4628/RGR_Issue10.pdf#page=6",
             "The Rio Grande Rattler, issue 10","New York National Guard","New York State Military Museum","1916",
             "PDF image 6, 74th Infantry company news; earlier same-name officer, identity bridge pending",C),
            ("mgm","https://digitalcollections.oscars.org/digital/api/collection/p15759coll11/id/2840/download#page=1",
             "Studio Sound Schedules","Sound Waves","Margaret Herrick Library, Academy of Motion Picture Arts and Sciences","1929-03-01",
             "Printed p. 15, Metro-Goldwyn-Mayer entry; no evidence tying the named engineer to either OSS filing",C),
        ),
        423:(
            ("sheeline-1945","https://www.archives.gov/files/research/jfk/releases/104-10165-10143.pdf#page=76",
             "February 1945 Army Air Corps record naming Paul C. Sheeline","U.S. Army","National Archives and Records Administration",
             "1945-02-28","JFK release 104-10165-10143, PDF image 76; name, lieutenant grade and Air Corps only",A),
            ("crimson-1941","https://www.thecrimson.com/article/1941/5/31/council-nominates-45-for-1941-1942-elections/",
             "Council Nominates 45 for 1941–1942 Elections",None,"The Harvard Crimson","1941-05-31",
             "Sophomore nominee list, Paul C. Sheeline of Winthrop House, editor; nomination is not appointment",C),
            ("crimson-1993","https://www.thecrimson.com/article/1993/6/8/heeding-the-call-of-reinhardt-pthe/",
             "Heeding the Call of Reinhardt","Virginia A. Triant","The Harvard Crimson","1993-06-08",
             "Harvard class of 1943 retrospective; interview with the newspaper's former president",B),
            ("ithaca","https://www.tcpl.org/sites/default/files/content/archive/ICD_1951I-Z.pdf#page=89",
             "Ithaca City Directory, I–Z",None,"Tompkins County Public Library","1951",
             "PDF image 89; Willard D. Sheeler student listing, not wartime. Private information not reproduced.",C),
            ("sheeks-nps","https://npgallery.nps.gov/WAPAAMME/AssetDetail/0142f346-9f9f-4ace-8188-c3d03826f748",
             "Robert Bruce Sheeks interview","National Park Service","War in the Pacific National Historical Park",None,
             "Oral-history description, college and wartime military service; candidate identification, not an OSS bridge",A),
            ("sheeks-harvard","https://rsea.fas.harvard.edu/maj-robert-b-sheeks",
             "Post World War II Biography in Brief","Robert Bruce Sheeks","Harvard University, Regional Studies East Asia","2022",
             "College and Navy language study chronology, followed by the 1946 Harvard degree",B),
            ("sheeks-yale","https://ead-pdfs.library.yale.edu/2768.pdf#page=28",
             "Guide to the Army Specialized Training Division, Yale University, Records","Yale University Library",
             "Yale University Library, Manuscripts and Archives",None,
             "RU 89, accession 19ND-A-172, box 4 folder 129: separate unidentified magazine proof, not OSS attribution",A),
        ),
    }
    inherited = {422:{"korea":"korean-appointment-lyman-b864"},
                 423:{"sheeler-post":"washington-post-willard-sheeler-1998",
                      "sheeline-law":"harvard-law-paul-sheeline-2004","sheeline-upi":"upi-paul-sheeline-1984"}}
    fields = ("sources","organizations","affiliations","claims","person_updates","research_attempts")
    out = dict(bundle_version=P+"v1",reviewer="Before OSS: Box 701 documentary review",**{f:[] for f in fields})
    for pg, first, last in ((422,20,46),(423,1,7)):
        p = P+f"p{pg}-"
        prior = {s["key"]:s for bundle in old[pg] for s in bundle["sources"]}
        docs = [dict(index_doc(idx,p,pg,first,BOX),locator=f"Printed p. {pg}, rows {first}–{last}; location 230/86/40/05"),
                dict(army,key=p+"army",locator=f"Box 701, p. {pg}; protected identity fields withheld"),
                dict(tech,key=p+"tech",locator="PDF images 44–46; Army intake date and civilian occupation fields")]
        for cp in sorted({c for (g,_),(c,_) in CODES.items() if g==pg}):
            docs.append(dict(code,key=p+f"code{cp}",stable_url=code["stable_url"]+f"#page={cp}",
                             locator=f"PDF image {cp}, printed occupation code table"))
        docs.extend(dict(prior[k],key=p+alias) for alias,k in inherited[pg].items())
        docs.extend(source(p+k,url,t,a,pub,date,loc,q) for k,url,t,a,pub,date,loc,q in outlines[pg])
        orgs = [existing_org(db,p+"army",ARMY_ID)]
        if pg == 423:
            harvard = "45ddf347-21c6-59f5-a8ae-517418adf941"
            orgs += [existing_org(db,p+"harvard",harvard),
                     existing_org(db,"harvard-university-b866",harvard),
                     existing_org(db,"usaaf-b866","75a3a185-5c26-548b-8be6-9bcdf51bc4eb")]
            crimson = db.execute("SELECT organization_id FROM organizations WHERE lower(canonical_name) IN ('the harvard crimson','harvard crimson')").fetchall()
            if not crimson:
                orgs.append(dict(key=p+"crimson",canonical_name="The Harvard Crimson",organization_type="student newspaper",
                    sector="journalism_and_media",city="Cambridge",state_or_region="Massachusetts",country="United States",
                    normalization_notes="The Harvard student newspaper; editorial work does not itself establish employment."))
            else:
                assert len(crimson) == 1
                orgs.append(existing_org(db,p+"crimson",crimson[0][0]))
        cases = {r:(n,BOX,DONE if (g,r) in {(423,2),(423,3)} else ARCHIVE,count,identity,status,
                    {(423,2):["Willard DeMont Sheeler"],(423,3):["Paul Cushing Sheeline"]}.get((g,r)),
                    why,f"Box {BOX}: {follow}",tuple(dict.fromkeys((*refs,"army"))),roles((g,r)))
                 for (g,r),(n,count,identity,status,why,follow,refs) in ROWS.items() if g==pg and (g,r)!=REPEATED}
        part = assemble(db,started,completed,docs,orgs,cases,prefix=p,reviewer=out["reviewer"],page=pg,access_date=DATE)
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            name,_,identity,_,why,_,_ = ROWS[pg,r]
            a.update(query_variant_type="box701_documentary_review",
                query_text=f"{name}: printed index; applicable exact Army field; bounded literal name scan; earlier evidence and its date bounds.",
                rejection_reasons=why,candidate_sources_rejected=int(identity in {U,AMB} or (pg,r) in {(422,20),(422,33),(423,2)}))
            if (pg,r) in PUBLIC_ASSESSMENTS:
                u["identity_evidence"] = PUBLIC_ASSESSMENTS[pg,r]
                u["next_action"] = "Box 701: Obtain the signed original and independent identity and earlier-affiliation records."
            priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"] = priority
        if pg == 423:
            revise(part,p,old[pg][0])
        for f in fields:
            out[f].extend(part[f])
    return out


def revise(part,p,old):
    def add(kind,key,**edits):
        item, = (x for x in old[kind] if x["key"]==key)
        part[kind].append(dict(item,**edits))

    def links(*keys, context=()):
        return [dict(source_key=p+k) for k in keys]+[
            dict(source_key=p+k,support_type="context_only") for k in context]

    add("affiliations","willard-sheeler-harvard-b866",date_precision="World War II; exact enrollment and departure dates unknown",
        research_notes="The obituary's explicit sequence supports student status before OSS. Harvard is not an employer. "
                       "The April 1942 Army card does not establish an Army unit or the interval to study.")
    add("claims","immediate-willard-d-sheeler-b866",identity_match_assessment=SHEELER,
        temporal_assessment="The obituary places Harvard study immediately before OSS. Neither the 1942 intake card nor the 1951 directory supplies the dates of Harvard study.",
        sources=links("sheeler-post",context=("army","ithaca")))
    add("affiliations","paul-sheeline-usaaf-b866",end_date=None,date_precision="Wartime sequence; no original transfer date",
        research_notes="The French Air Force was the liaison counterpart. The February 1945 record corroborates branch and rank, "
                       "but not the liaison dates or the date and terms of the OSS transfer.")
    add("claims","immediate-paul-c-sheeline-b866",identity_match_assessment=SHEELINE,
        temporal_assessment="The retrospective account gives the liaison-to-OSS sequence; the 1945 record confirms Air Corps affiliation, not a transfer date.",
        sources=links("sheeline-law","sheeline-upi",context=("sheeline-1945",)))
    add("claims","identity-paul-c-sheeline-b866",identity_match_assessment=SHEELINE,
        sources=links("index","sheeline-1945","sheeline-law","sheeline-upi",context=("crimson-1941","crimson-1993")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+name,type=kind,required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
