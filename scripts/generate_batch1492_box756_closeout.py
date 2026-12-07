"""Review the 31 filings in Box 756 without conflating schooling and employment."""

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
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 756, "2026-12-07", "b1492-box756-"
OUT = ROOT / f"research/evidence-box756-closeout_batch-1492_{DATE}.json"
OLD = (
    "evidence-page453-harry-strozer-to-jack-r-stubbs-review_batch-926_2026-10-27.json",
    "evidence-page454-donald-b-sturtevant-to-pearl-e-sugerman-review_batch-928_2026-10-27.json",
    "evidence-page455-mitsue-m-sugimachi-to-john-l-sullivan-review_batch-929_2026-10-27.json",
)
DOCUMENTED, VERIFIED = "documented_prewar_employer_found", "verified_employer_found"
PROB, CONFLICT = "probable", "conflicting"
PISCOT = ("The UNIDO report prints the unusual spelling Piscot Sudasna in the context of the Thai industry ministry. "
          "The Colorado School of Mines memorial identifies Pisoot ‘Pete’ Sudasna’s career in the same ministry and "
          "his wartime Free Thai service under OSS guidance. The Cambridge photograph caption connects Pisoot Sudasna "
          "to Phisut Suthat and the December 1942 Free Thai commissions. His original OSS accession document is not available.")
KAY = ("UCLA and Arlington identify Kay Keiichi Sugahara with OSS service and customs brokerage. The National "
       "Register nomination independently identifies him as owner of Universal Foreign Service and co-chair of the first "
       "Nisei Week in 1934. The following Kelichi K filing is treated separately pending the original folders.")
SUHLING = ("The unusual full name and junior suffix agree in the VMI register, Virginia historical nomination, "
           "and University of Virginia archive. The nomination places him in the Army hospital before OSS; "
           "the hospital history independently records his transfer, and the University archive dates an OSS assignment.")
STR = ("The exact protected field selects a July 1943 Army card, but the name does not agree. The literal "
       "name probe does not independently establish that the card belongs to Struz. The printed incomplete move "
       "note does not identify a destination. The prior student attribution is withheld pending the original personnel papers.")
YA = ("The unusual exact name and consistent Los Angeles Japanese-language press context support the candidate, "
      "but no independent appointment or rank links him securely to this unnumbered indexed OSS filing. "
      "The roster and postwar school evidence do not name his 1942 employer.")

# Printed display name; previous identity and status; reviewed identity and status; finding; specific archival action.
ROWS = {
    453: {33:("Melvin Struz",H,OCC,CONFLICT,"conflicting_sources",STR,
              "Inspect the complete move annotation and compare the signature and protected field before identifying the Army card.")},
    454: {
        26:("Warren Stutler",U,ARCHIVE,U,ARCHIVE,"No literal Army result independently connects the printed name to a workplace.",
            "Verify full signed name and wartime locality; do not identify the adjacent Warren Sturtevant as this person."),
        27:("Carl A Stutz",H,ARCHIVE,H,ARCHIVE,"The protected Army card agrees on Carl A Stutz at accession, but its civilian code 047 has no verified meaning here.",
            "Seek the civilian work statement and dated Army unit assignment; do not assign an occupation from the unverified code."),
        28:("Sherwood S Stutz",U,ARCHIVE,U,ID,"Two literal Army candidates do not supply a unique archival identity.",
            "Compare original signatures, independent locality and service dates before accepting either candidate."),
        29:("Duane H Stutzman",U,ARCHIVE,U,ARCHIVE,"The protected and literal Army comparisons did not give an accepted identity.",
            "Check the original protected field, branch and signed work history."),
        30:("Alan R Stuyvesant",U,ARCHIVE,U,ARCHIVE,"The unusual surname alone does not connect a namesake to this unnumbered filing.",
            "Verify a complete name and dated employment in the original folder."),
        31:("John H Styer",U,ARCHIVE,U,ID,"One literal Army lead lacks corroboration from the unnumbered index line.",
            "Compare original branch, age cohort and service dates; a name and initial are not sufficient."),
        32:("Mitchell Styma","confirmed",OCC,"confirmed",OCC,
            "The exact January 1942 U.S. Army card and independent wartime citation identify Styma. His machine-shop category names no employer.",
            "Request the signed work history and compare it with his independently described earlier European experience."),
        33:("Peter A Stymfal",H,OCC,H,OCC,"The exact May 1943 Army intake records a student category, not a school or enrollment end date.",
            "Seek an identified school and original wartime transfer order."),
        34:("Lauritz E Styve",U,ARCHIVE,U,ID,"The literal Army lead does not identify this unnumbered filing by a second marker.",
            "Compare full signed name, wartime locality and military branch."),
        35:("Ju Sung Su",U,ARCHIVE,U,ARCHIVE,"Neither the literal Army probe nor the indexed spelling establishes a prior employer or corroborated identity.",
            "Obtain the original-language signature or transliteration, then review dated work and education."),
        36:("Alfred M Suarez",U,ARCHIVE,U,ARCHIVE,"No accepted literal Army linkage; the accent and common surname alone cannot identify a namesake.",
            "Compare signed full name, branch and locality; obtain a contemporaneous work source."),
        37:("Robert Suarez",U,ARCHIVE,U,ARCHIVE,"Neither the exact protected-field check nor the literal name probe supplied a usable Army linkage.",
            "Verify complete signed name, branch and wartime location before matching any civilian record."),
        38:("Nicholas M Suban",U,ARCHIVE,U,ID,"One literal Army name is not independently corroborated by the unnumbered row.",
            "Compare full name, original protected field and a dated unit or location."),
        39:("Sukontha B Subhats",U,ARCHIVE,U,ARCHIVE,"The printed spelling does not identify a specific same-person alternate spelling or workplace.",
            "Seek original spelling and a Thai or U.S. appointment reference; do not attach other Free Thai biographies."),
        40:("Vivian B. Suchards",U,ARCHIVE,U,ARCHIVE,"The literal comparison did not identify a candidate. The printed punctuation does not justify a surname correction.",
            "Verify the signature and signed prior-employment form."),
        41:("Carlos V Sucre",H,OCC,H,OCC,"The unique protected card pairs this entry with a May 1943 wholesale-manager category; the middle initials disagree.",
            "Check the signed middle name, the actual wholesale firm, and any intervening posting."),
        42:("Piscot Sudasna",U,ARCHIVE,H,"completed",PISCOT,
            "Obtain the first OSS order and the signed dates of university attendance. Do not treat postwar ministry contacts with oil companies as jobs there."),
        43:("Kay K Sugahara",H,VERIFIED,H,VERIFIED,KAY,
            "Verify the end of his customs brokerage work, the wartime sequence, and any intervening role in his original folder."),
        44:("Kelichi K Sugahara","ambiguous",ARCHIVE,"ambiguous",ID,
            "Kay’s expanded Keiichi spelling is a plausible lead, but this separate unnumbered filing does not share a corroborating identifier.",
            "Compare both signatures and personnel actions; do not copy the brokerage or postwar employment into this filing."),
        45:("Tomio Sugano",U,ARCHIVE,U,ARCHIVE,"No accepted Army or independent institutional record connects a namesake to this filing.",
            "Obtain a full signature and a second wartime identity marker."),
        46:("Pearl E Sugerman",U,ARCHIVE,U,ARCHIVE,"No Army linkage establishes an employer or supports changing the printed Sugerman spelling.",
            "Check the full signed name and a pre-appointment employer or status on the original form."),
    },
    455: {
        1:("Mitsue M Sugimachi",PROB,ARCHIVE,PROB,ID,
           "The federal-file index identifies a Mitsue Marie candidate in a different archival record from Yaemitsu. It does not connect her to an OSS job or date.",
           "Compare the signed personnel form and the candidate's original federal dossier; do not infer kinship, payroll or wartime duties."),
        2:("Yaemitsu Sugimachi",PROB,DOCUMENTED,PROB,DOCUMENTED,YA,
           "Find signed employment and appointment records. A 1954 school notice does not identify his 1942 school, and the radio station is not a documented employer."),
        3:("David M Sugimoto",U,ARCHIVE,U,ARCHIVE,"No accepted literal Army candidate corroborates the unnumbered index entry.",
           "Verify signature, full name, branch and dated prior work before matching a namesake."),
        4:("Sang P Suh",U,ARCHIVE,U,ARCHIVE,"The exact spelling and spaced-name search do not alone bridge to a dated employment record.",
           "Seek original-language signature and an independent appointment date before unifying romanizations."),
        5:("Young Wan Suh",U,ARCHIVE,U,ARCHIVE,"No accepted Army result or independent identity link separates similar romanized names.",
           "Check the name order and original spelling in personnel papers before linking a candidate."),
        6:("William G Suhling",H,DOCUMENTED,H,DOCUMENTED,SUHLING,
           "Find his 1942 work and mobilization records and the actual OSS transfer order; the 1939 register alone cannot prove his last civilian employer."),
        7:("Joseph Suhovich",H,OCC,H,OCC,"The May 1942 exact Army card lists drivers and chauffeurs; it does not name a carrier or vehicle assignment.",
           "Seek a named employer in an original work statement rather than inferring a company or precise driving job."),
        8:("Jacques Suissa",H,ARCHIVE,H,ARCHIVE,"The previous French wartime certificate supports his identity and wartime participation, not an earlier employer.",
           "Seek the signed civilian work history and original OSS entry date before assigning an institution or a final prior role."),
        9:("Albert F Suitor",H,OCC,H,OCC,"The February 1941 exact Army card lists dairy farmers, not a named farm or whether he owned it.",
           "Find original agricultural employment or farm records distinguishing wage work from ownership."),
    },
}

EXACT = {
    (453,33):("name_conflict","1943-07-19","992"),
    (454,27):("name_agrees","1943-06-12","047"), (454,32):("name_agrees","1942-01-06","678"),
    (454,33):("name_agrees","1943-05-24","992"), (454,41):("middle_disagreement","1943-05-17","073"),
    (455,7):("name_agrees","1942-05-28","736"), (455,9):("name_agrees","1941-02-18","304"),
}
MISSES = {(454,29),(454,37)}
LITERAL = {**{(454,r):1 for r in (27,31,32,33,34,38)},(454,28):2,(455,7):1,(455,9):1}
OCCUPATIONS = {
    (454,32):("mitchell-styma",928),(454,33):("peter-a-stymfal",928),(454,41):("carlos-v-sucre",928),
    (455,7):("joseph-suhovich",929),(455,9):("albert-f-suitor",929),
}


def verify(db, archive):
    rows = db.execute("""
        SELECT s.source_page,s.source_row_number,s.display_name,coalesce(s.rank_raw,''),
               coalesce(s.notes_raw,''),s.archive_location,s.source_record_id,p.person_id,p.identity_status,
               s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.box_number=? ORDER BY 1,2
    """, (BOX,)).fetchall()
    expected = [(pg,r,v[0],"","?move t" if pg==453 else "","230/86/41/05")
                for pg,band in ROWS.items() for r,v in band.items()]
    if (len({x[7] for x in rows})!=31 or [x[:6] for x in rows]!=expected
            or any(x[8]!=ROWS[x[0]][x[1]][1] for x in rows)):
        raise ValueError("The Box 756 index map or prior identities changed.")
    pos = {x[6:8]: x[:2] for x in rows}
    plans, info = plan(db, 453, 455, True)
    scoped = {pos[k]: v for k,v in info.items() if k in pos}
    if set(scoped)!=set(EXACT)|MISSES or any(v["shared_identifier"] or
            v["comparison_basis"]!="exact_eight_digit" for v in scoped.values()):
        raise ValueError("Box 756 protected comparisons changed.")
    selected = {k:[v for v in vals if (v.source_record_id,v.person_id) in pos] for k,vals in plans.items()}
    cards = _verified_scan(archive,{k:v for k,v in selected.items() if v},ARMY_BULK_SHA256)[0]
    exact = {pos[c.source_record_id,c.person_id]:(c.alignment,historical_entry_date(c.entry_date_code),c.occupation_code)
             for c in cards}
    if len(cards)!=len(EXACT) or exact!=EXACT or any(c.card_layout!="enlistment" for c in cards):
        raise ValueError("Box 756 pinned Army comparison changed.")
    literal = {}
    for offset in range(0,len(rows),24):
        literal.update(scan_name_leads_bounded(archive,{
            x[:2]:NameProbe(tuple(_tokens(" ".join(filter(None,x[9:13])))),x[13],True)
            for x in rows[offset:offset+24]}))
    if any(v.saturated for v in literal.values()) or {k:len(v.leads) for k,v in literal.items() if v.leads}!=LITERAL:
        raise ValueError("Box 756 literal comparison changed.")


def documents(old, pg, p):
    idx, army, tech, codes = official()
    docs = [dict(idx,key=p+"index",stable_url=idx["stable_url"]+f"#page={pg}",
                 archival_identifier="RG 226, Entry A1-224, Box 756",
                 locator=f"Printed p. {pg}, Box 756; original name, rank, notes and location checked."),
            dict(army,key=p+"army",locator="Box 756; protected Army-field and literal-name comparisons."),
            dict(tech,key=p+"tech",locator="PDF images 44–46; original Army card date and civilian-occupation fields."),
            dict(codes,key=p+"codes",locator="Army civilian occupation list and amendments; codes are not employer records.")]

    def add(key,url,title,author,publisher,date,locator,grade):
        docs.append(source(p+key,url,title,author,publisher,date,locator,grade))

    def prior(key, alias):
        docs.append(dict(prior_item(old,"sources",key),key=p+alias))

    if pg==454:
        add("mines","https://spl.cde.state.co.us/artemis/ucsmserials/ucsm9110internet/ucsm9110v96n3internet.pdf#page=20",
            "Mines Magazine: In memoriam, Pisoot Pete Sudasna",None,"Colorado School of Mines; Colorado State Publications Library",
            "2006","PDF image 20; earlier engineering study and Free Thai service. Oil-company contacts are postwar.",B)
        add("cambridge","https://assets.cambridge.org/97805218/36012/frontmatter/9780521836012_frontmatter.pdf#page=7",
            "Thailand’s Secret War: OSS, SOE and the Free Thai Underground During World War II","E. Bruce Reynolds",
            "Cambridge University Press","2005","PDF image 7, illustration 2 caption: dual spellings and December 1942 Free Thai officer group.",C)
        add("unido","https://downloads.unido.org/ot/48/06/4806479/00001-10000_09578F.pdf#page=25",
            "Consultation régionale sur l'industrie des machines agricoles: rapport","UNIDO",
            "United Nations Industrial Development Organization","1980",
            "PDF image 25, paragraph 25, and participant list: indexed Piscot spelling and Thai industry context.",A)
        add("yearbook","https://digital.lib.miamioh.edu/digital/collection/p17240coll2/id/14221/",
            "Recensio, 1941","Miami University","Miami University Libraries","1941",
            "Printed p. 137; student organization caption identifying Pete Pisoot Sudasna.",B)
        add("nisei","https://npgallery.nps.gov/NRHP/GetAsset/NRHP/100003290_text#page=77",
            "Japanese Americans in Los Angeles, 1869–1970: National Register multiple property documentation",None,
            "National Park Service","2018","PDF image 77, printed p. 75; 1934 Nisei Week co-chair and Universal Foreign Service ownership.",B)
        prior("ucla-kay-sugahara-b928","ucla")
        prior("arlington-kay-sugahara-b928","arlington")
    if pg==455:
        add("hanshill","https://www.dhr.virginia.gov/VLR_to_transfer/PDFNoms/005-5329_Hanshill_2011_FINAL_NR_nomination.pdf#page=21",
            "Hanshill National Register nomination",None,"Virginia Department of Historic Resources","2011",
            "PDF images 20–21; family firm and earlier Army hospital executive-officer appointment, followed by OSS.",B)
        add("uva","https://explore.lib.virginia.edu/exhibits/show/hoos/we-will-remember-them/william-gerhard-suhnling--jr--",
            "William Gerhard Suhling, Jr.: We Will Remember Them",None,"University of Virginia Library, Special Collections",None,
            "Exhibit entry and displayed record; Army hospital and documented July 1944 OSS assignment.",B)
        add("hospital","https://www.med-dept.com/unit-histories/8th-evacuation-hospital/",
            "8th Evacuation Hospital Unit History",None,"WW2 US Medical Research Centre",None,
            "William Gerhard Suhling Jr. passage; reports a transfer from the Army hospital to OSS.",C)
        prior("vmi-register-transcription-b929","vmi")
        prior("vmi-register-catalog-b929","vmi-catalog")
        prior("abq-sugimachi-roster-b929","roster")
        add("nichibei","https://www.nichibei.org/2022/06/the-great-unknown-and-the-unknown-great-prewar-attitudes-toward-queer-sexuality-in-japanese-language-press/",
            "The Great Unknown and the Unknown Great: Prewar Japanese-language press", "Greg Robinson",
            "Nichi Bei","2022","Paragraph locating Sugimachi’s 1929 Rafu Shimpo byline. Used for reporting chronology only.",C)
        add("pacific","https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.039_%2314_Oct_01_1954.pdf#page=1",
            "Pacific Citizen, October 1, 1954",None,"Pacific Citizen","1954-10-01",
            "Printed p. 1; postwar education appointment. Not evidence of the 1942 school or employer.",C)
        add("federal","https://gaic.info/wp-content/uploads/2016/02/1949-1947-TunaCanyon-intern-listrevised.pdf#page=41",
            "Index to wartime federal case files, Sugimachi entries",None,
            "German American Internee Coalition; entries based on National Archives records",None,
            "PDF image 41; separate case-file references for Mitsue Marie and Yaemitsu. Original dossiers not reviewed.",C)
        add("radio","https://discovernikkei.org/en/journal/2023/1/9/nihon-jikan-la-3/",
            "Nihon Jikan (Japanese Time) in Los Angeles, Part 3",None,
            "Discover Nikkei; Japanese American National Museum","2023-01-09",
            "1932 Japanese-language broadcasts: host, independent association, and airing on KRKD.",B)
    return docs


def affiliations(pg, r):
    out = []
    if (pg,r) in EXACT and (pg,r)!=(453,33):
        _,day,_=EXACT[pg,r]
        early=day<"1942-06-13"
        out.append(result("army-org","U.S. Army","Army intake; first posting unknown","military_assignment",
                          "high" if early else "medium",A,"Dated accession; no transfer or posting date",EARLY if early else OPEN,
                          f"The reviewed Army card dates accession to {day}.",
                          "This dates Army entry, not the date of OSS service or the end of a civilian position.",
                          ("army","tech"),start=day))
    if (pg,r)==(454,42):
        out.extend([
            result("miami","Miami University","Engineering student","student","high",B,
                   "Listed in the 1941 yearbook; enrollment and departure dates unknown",EARLY,
                   "The Mines memorial places him at Miami University and the contemporary 1941 Recensio lists Pete Pisoot Sudasna.",
                   "The records identify an earlier student, not an employee, graduate or exact enrollment date.",
                   ("mines","yearbook"),("unido","cambridge"),location=("Oxford","Ohio","United States")),
            result("wisconsin","University of Wisconsin in Madison","Engineering student","student","medium",B,
                   "After Miami and before wartime service; precise dates unknown",EARLY,
                   "The Mines memorial describes subsequent engineering studies in Madison on a Thai government scholarship.",
                   "No enrollment dates, degree, or salary are established; a scholarship is not government employment.",
                   ("mines",),("yearbook","cambridge"),location=("Madison","Wisconsin","United States")),
            result("free-thai","Free Thai","Free Thai officer","military_assignment","high",C,
                   "Photograph caption dates commissions to December 1942; OSS assignment date unknown",OPEN,
                   "The Cambridge caption identifies Phisut Suthat (Pisoot Sudasna) in the group commissioned in December 1942.",
                   "The military affiliation is documented, but it may overlap his first OSS affiliation; no immediacy claim is made.",
                   ("cambridge","mines"),("unido",),start="1942-12"),
        ])
    if (pg,r)==(455,2):
        out.append(result("radio-org","Japanese Radio Broadcasting Association","Japanese-language radio co-host",
                          "professional_affiliation","medium",B,"Program launched September 1932; final date unknown",EARLY,
                          "The Discover Nikkei history identifies Sugimachi as a co-host at the start of the 1932 broadcast.",
                          "KRKD aired the program; neither the station’s payroll nor an association employment contract is documented.",
                          ("radio",),("nichibei","federal"),start="1932-09",location=("Los Angeles","California","United States")))
    if (pg,r)==(455,6):
        out.append(result("hospital-org","University of Virginia Evacuation Hospital No. 8","Executive officer",
                          "military_assignment","high",B,"Hospital assignment preceded OSS; exact transfer date unverified",
                          "explicit_immediate","Suhling served as executive officer of the U.S. Army’s 8th Evacuation Hospital before transferring to OSS.",
                          "The hospital history identifies a transfer and the university archive documents an OSS assignment in July 1944, not necessarily his first day.",
                          ("hanshill","hospital"),("uva",),immediate=True))
    return out


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old=[load_old(f) for f in OLD]
    combined={}
    for pg, rows in ROWS.items():
        p=f"{P}p{pg}-"
        orgs=[existing_org(db,p+"army-org",ARMY_ID)] if pg!=453 else []
        if pg==454:
            for key,oid in (
                ("miami","12732bd1-3c3d-5557-91a2-116741345e66"),
                ("wisconsin","887835f0-4cc0-571a-80db-c01301e96130"),
                ("free-thai","d6608e13-a6d3-51a6-bb10-9e41eef6df7c"),
            ):
                orgs.append(existing_org(db,p+key,oid))
        if pg==455:
            orgs.extend([existing_org(db,p+"hospital-org","6fe520b4-3172-58a6-9e1b-a97b46d486bc"),
                         dict(key=p+"radio-org",canonical_name="Japanese Radio Broadcasting Association",
                              historical_name="Japanese Radio Broadcasting Association",organization_type="broadcasting association",
                              sector="journalism_and_media",city="Los Angeles",state_or_region="California",country="United States",
                              normalization_notes="Period English translation for the 1932 producers. Not KRKD or Rafu Shimpo; no employment inferred.")])
        refs={453:{33:("tech",)},454:{32:("codes",),42:("unido","cambridge","mines","yearbook"),
                                      43:("nisei","ucla","arlington"),44:("ucla",)},
              455:{1:("federal",),2:("roster","nichibei","pacific","radio","federal"),6:("hanshill","hospital","uva","vmi","vmi-catalog")}}[pg]
        variants={(454,42):["Pisoot Sudasna","Pete Sudasna","Phisut Suthat"],(455,6):["William Gerhard Suhling Jr."]}
        cases={r:(name,BOX,prior,1,identity,new,variants.get((pg,r)),match,f"Box 756: {follow}",
                  ("army",*refs.get(r,())),affiliations(pg,r))
               for r,(name,_,prior,identity,new,match,follow) in rows.items()}
        b=assemble(db,started,completed,documents(old,pg,p),orgs,cases,prefix=p,page=pg,access_date=DATE,
                   reviewer="Before OSS: Box 756 evidence and chronology review")

        def amend(table,key,**changes):
            b[table].append(dict(prior_item(old,table,key),**changes))

        def cite(*support,context=()):
            return [dict(source_key=p+k) for k in support]+[
                dict(source_key=p+k,support_type="context_only") for k in context]

        def add_prior_org(key):
            # Existing organization key must be present to amend an earlier affiliation.
            b["organizations"].append(prior_item(old,"organizations",key))

        if pg==453:
            amend("affiliations","melvin-struz-occupation-b926",end_date=None,identity_confidence=CONFLICT,
                  claim_confidence="conflicting",publication_status="needs_review",pre_oss_temporal_basis=OPEN,
                  date_precision="The card cannot identify a date for this person.",research_notes=STR)
            amend("claims","occupation-melvin-struz-b926",claim_text="The previously cited student category cannot be attributed to this filing.",
                  evidence_excerpt=None,evidence_paraphrase=STR,claim_confidence="conflicting",publication_status="needs_review",
                  identity_match_assessment=STR,match_notes=STR,temporal_assessment="A card for a disputed identity cannot date this person’s schooling.",
                  sources=cite("index","army",context=("tech",)))
        for (page,r),(stem,batch) in OCCUPATIONS.items():
            if page!=pg:
                continue
            name,_,_,identity,_,note,_=rows[r]
            day=EXACT[pg,r][1]
            timing=f"{day} is the Army accession date, not a civilian job or enrollment end date."
            amend("affiliations",f"{stem}-occupation-b{batch}",end_date=None,pre_oss_temporal_basis=OPEN,
                  relationship_type="student" if r==33 else "unknown",employer_name_status=None,date_precision=timing,research_notes=timing)
            amend("claims",f"occupation-{stem}-b{batch}",evidence_excerpt=None,temporal_assessment=timing,
                  identity_match_assessment=note,match_notes=note,sources=cite("army","codes",context=("tech",)))
        if pg==454:
            add_prior_org("universal-foreign-service-company-b928")
            timing=("He founded the firm after graduating in 1932 and was identified as its owner by 1934. "
                    "Wartime forced removal preceded OSS, but the exact end of his involvement with the firm is not documented.")
            amend("affiliations","kay-sugahara-universal-foreign-service-b928",start_date=None,end_date=None,
                  date_precision=timing,research_notes=timing)
            amend("claims","last-civilian-kay-sugahara-universal-b928",evidence_excerpt=None,evidence_paraphrase=timing,
                  temporal_assessment=timing,identity_match_assessment=KAY,match_notes=KAY,
                  sources=cite("ucla","nisei",context=("arlington","index")))
        if pg==455:
            add_prior_org("suhling-company-b929")
            amend("affiliations","william-suhling-company-b929",start_date=None,end_date=None,claim_confidence="high",
                  publication_status="published",date_precision="Presidency documented in 1939; exact tenure and final civilian job unknown.",
                  research_notes="The Virginia nomination corroborates earlier association with the same firm; the 1939 register gives the presidency.")
            amend("claims","william-suhling-company-b929",evidence_excerpt=None,claim_confidence="high",publication_status="published",
                  identity_match_assessment=SUHLING,match_notes=SUHLING,
                  temporal_assessment="Documented presidency in 1939; no first or last day, or final civilian role, established.",
                  sources=cite("vmi","hanshill",context=("vmi-catalog","uva")))
            add_prior_org("rafu-shimpo-b929")
            timing="A 1929 byline and a 1932 reporter identification bracket documented activity; continuous tenure and a last civilian employer are not established."
            amend("affiliations","yaemitsu-sugimachi-rafu-shimpo-b929",start_date=None,end_date=None,
                  date_precision=timing,research_notes=timing)
            amend("claims","yaemitsu-rafu-shimpo-b929",evidence_excerpt=None,evidence_paraphrase=timing,
                  temporal_assessment=timing,sources=cite("radio","nichibei",context=("federal",)))
            timing="The 1942 roster states an occupation, not a school name, employment end date, or OSS entry date."
            amend("affiliations","yaemitsu-sugimachi-teacher-b929",end_date=None,pre_oss_temporal_basis=OPEN,
                  relationship_type="unknown",employer_name_status=None,date_precision=timing,research_notes=timing)
            amend("claims","yaemitsu-teacher-b929",evidence_excerpt=None,temporal_assessment=timing,
                  sources=cite("roster",context=("pacific","federal")))
        for r,u,a in zip(rows,b["person_updates"],b["research_attempts"],strict=True):
            name,_,_,_,new,note,_=rows[r]
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            u["archival_review_priority"]="high" if new in {ID,"conflicting_sources"} else priority
            a.update(query_text=f'"{name}": checked printed row {pg}/{r}, prior sources, and Army comparisons; see linked evidence.',
                     query_variant_type="box756_documentary_review",rejection_reasons=note,
                     candidate_sources_rejected=int(new in {ID,"conflicting_sources"} or (pg,r) in MISSES))
        for k,v in b.items():
            if isinstance(v,list):
                combined.setdefault(k,[]).extend(v)
            else:
                combined[k]=v
    combined["bundle_version"]=P+"v1"
    EvidenceBundle.model_validate(combined)
    return combined


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ("database","army-archive"):
        parser.add_argument("--"+field,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
