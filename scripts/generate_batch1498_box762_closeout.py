"""Reconcile 37 Box 762 filings against Army comparisons and dated institutional evidence."""

import argparse
from collections import Counter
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
from scripts.generate_batch1276_box527_recheck import ARCHIVE
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 762, "2026-12-07", "b1498-box762-"
OUT = ROOT / f"research/evidence-box762-closeout_batch-1498_{DATE}.json"
OLD = (
    "evidence-page458-edward-d-sybesma-to-stanley-f-szalamacha-review_batch-936_2026-10-27.json",
    "evidence-page459-dezso-szenes-to-kengo-tajima-review_batch-937_2026-10-28.json",
)
AMB, CON, CF, PROB, DOC, DONE = ("ambiguous","conflicting","conflicting_sources",
    "probable","documented_prewar_employer_found","completed")
SWIFT = ("The exact protected-field Army card records a different name from Robert S Swift. "
         "Four literal leads do not establish an independent link. Neither the card's civilian category nor "
         "the careers of adjacent Swift filings can be assigned to this person.")
SYPE = ("The nonshared exact protected field and given name agree for Willem K Sypesteyn; "
        "the merged Army name field omits a middle initial. The adjacent William K filing does not share "
        "that evidence. The broad civilian category is not an employer or a specific profession.")
SYPHAX = ("The published obituary dates Howard political science teaching to 1936–38 and later OSS work "
          "to 1943–45. The accessible catalog landing page did not yield an inspectable faculty page. "
          "The intervening five years are not accounted for; Cornell and Harvard study are not employment.")
GANNA = ("The Treasury memorandum identifies Ganna Mahrt Syro-Boiarsky as a secretary traveling with "
         "John F. O'Ryan in 1940. The unusual name supports a probable identity, not an independent appointment "
         "link. A trip role does not establish a salary, employment contract, or employing institution.")
SYRSTAD = ("The nonshared Army field, North Dakota veterans' register and Denver Public Library "
           "roster corroborate Syrstad's Army identity. The Army date is October 30, 1940; code 999 "
           "identifies no civilian work. The 99th Infantry posting and OSS connection are separately "
           "documented, but not an exact posting or transfer date.")
SYSKO = ("The Army name field at the exact protected value disagrees with indexed Stevan J Sysko. "
         "It cannot date his accession or support the paper-goods occupation previously attributed to "
         "him. It cannot be reassigned to Stephen J Sysko from a similar name alone.")
SZAL = ("An Army card agrees on name with Stanley F Szalamacha but its protected index field is also "
        "printed for Louis Salamacha in Box 672. The duplicate field is not proof of duplicate identity. "
        "No occupational attribution is made while the conflict remains open.")
POL = ("The Polish Institute roster, the cited history of Polish liaison with OSS, and the Polish State "
       "Archives' entry for the same Major Tadeusz Szumowski corroborate the military career. The latter "
       "names the Stockholm legation and Ministry of National Defence. The index's Tadeuss spelling "
       "and clipped note are unchanged. The separate Stefan filing is not identified by this evidence.")
ANNA = ("The signed obituary names Becker College attendance and describes wartime OSS service. "
        "It gives no enrollment, graduation or hiring date and does not identify the last role with independent evidence. "
        "The separately mentioned Anglo Fabrics job is postwar and not used.")

# Page, name, prior identity/status, new identity/status, finding, next document.
ROWS = {
15:(458,"Frank R Swift",U,ARCHIVE,U,ARCHIVE,"No independently linked work or branch evidence; adjacent Swift biographies are not used.","Verify signed name, workplace and first appointment."),
16:(458,"Helen G Swift",U,ARCHIVE,U,ARCHIVE,"No corroborated earlier affiliation for the unnumbered filing.","Find dated appointment and prior work in original file."),
17:(458,"John L Swift",U,ARCHIVE,U,ID,"A lone literal candidate does not establish the meaning of the short protected field or an identity.","Compare full middle name, branch and dated work statement."),
18:(458,"Robert S Swift",U,ARCHIVE,CON,CF,SWIFT,"Check original field type and signatures independently; do not assign the conflicting Army card."),
19:(458,"Walter S Swift",U,ARCHIVE,U,ID,"The comparison-only padded field misses. One literal lead lacks independent corroboration.","Check protected field type and a dated posting or employer."),
20:(458,"Richard M Swinhart",U,ARCHIVE,U,ARCHIVE,"No corroborated previous workplace under the printed spelling or exact initialized name.","Check signed name variant and work statement."),
21:(458,"Marion A Swiss",U,ARCHIVE,U,ARCHIVE,"No independently linked work, student, military or other earlier status.","Read original appointment and employment form."),
22:(458,"Alfred R Switgall",U,ARCHIVE,U,ID,"The exact Army comparison misses. Do not substitute similarly spelled surnames.","Verify the original protected field and signature."),
23:(458,"Ardeth G Swoyer",U,ARCHIVE,U,ARCHIVE,"No corroborated public chronology ties the indexed filing to a workplace.","Obtain original complete name and signed employment record."),
24:(458,"Edward D Sybesma",U,ARCHIVE,U,ID,"No exact Army card or independently linked earlier work record.","Compare original protected field, branch and personnel form."),
25:(458,"George M Sylvester",U,ARCHIVE,U,ID,"Three literal Army leads do not identify this unnumbered filing or its occupation.","Seek two independently corroborating identity markers before assigning a workplace."),
26:(458,"Loren H Sylvester",H,OCC,H,OCC,"Exact Army entry closes on March 27, 1941. Stock clerks is an occupational category, not an employer or date of leaving work.","Find named prior establishment and verified work dates."),
27:(458,"Richard C Sylvester",U,ARCHIVE,U,ID,"One literal comparison without a second marker does not identify the filing.","Check signed name, branch, and an independently dated affiliation."),
28:(458,"Stephen J Symanski",U,ARCHIVE,U,ID,"The exact Army field misses; one literal lead does not resolve the spelling or identity.","Verify original protected field and signed middle name."),
29:(458,"Louise Syminyon",U,ARCHIVE,U,ARCHIVE,"No independently corroborated person or employer under the indexed name.","Seek original signed name, variant spellings, and dated prior work."),
30:(458,"Percival M Symonds",U,ARCHIVE,U,ARCHIVE,"The similarly named academic is not assigned to the unnumbered filing without an independent wartime identity bridge.","Compare the signed full middle name and first OSS appointment."),
31:(458,"Sidney L Symons",U,ARCHIVE,U,ID,"One literal Army lead does not support a linked workplace or an expansion to Symonds.","Check original spelling and dated identity evidence."),
32:(458,"Fryderyk Synowiec",U,ARCHIVE,U,ARCHIVE,"No independently corroborated earlier role; accessible exact-name leads do not establish the printed filing.","Check Polish military, civilian or Allied status in signed appointment documents."),
33:(458,"Willem K Sypesteyn",H,OCC,H,OCC,SYPE,"Verify the exact signed name and any earlier professional institution or employer."),
34:(458,"William K Sypesteyn",AMB,ARCHIVE,AMB,ID,SYPE,"Keep separate. Compare original signature, full middle name and chronology."),
35:(458,"John W Syphax",H,DOC,H,DOC,SYPHAX,"Obtain a Howard faculty appointment or contemporary directory and trace 1938–43."),
36:(458,"Ganna M Syro-Boiarsky",PROB,DOC,PROB,ID,GANNA,"Verify the original OSS appointment and any trip payroll or contract; pursue employer separately."),
37:(458,"Morris A Syrstad","confirmed",DONE,"confirmed",DONE,SYRSTAD,"Find dated 99th Infantry orders, an OSS transfer and original civilian work statement."),
38:(458,"Stephen J Sysko",AMB,ARCHIVE,AMB,ID,SYSKO,"Keep the two filing identities separate until original actions corroborate any name variation."),
39:(458,"Stevan J Sysko",H,OCC,CON,CF,SYSKO,"Withdraw the occupation; compare signed names and original protected field."),
40:(458,"Bertha B Syverud",U,ARCHIVE,U,ARCHIVE,"No corroborated earlier workplace or student status in the checked evidence.","Read dated appointment and signed work record."),
41:(458,"Kie Syzdek",H,OCC,H,OCC,"Exact 1942 Army card dates accession and gives bakers, not a named bakery, factory or shop.","Find signed business or work record."),
42:(458,"George M Szabad",H,OCC,H,OCC,"The 1945 card gives lawyers and judges, not a firm or court. Later same-name career evidence cannot supply a pre-OSS job.","Seek a contemporaneous bar directory and original appointment."),
43:(458,"Kalman L Szabo",U,ARCHIVE,U,ID,"Exact protected-field comparison misses; do not attach Hungarian namesakes by transliteration.","Confirm signed spelling, original field type, and independently dated employer."),
44:(458,"Kazmer J Szabo",U,ARCHIVE,U,ID,"No exact Army card or independently linked workplace; the adjacent initialized filing differs.","Verify original full name and service or work record."),
45:(458,"Edward M Szachowicz",U,ARCHIVE,U,ID,"The lone literal comparison is not independently linked to the unnumbered filing.","Confirm full name and dated branch or employer."),
46:(458,"Stanley F Szalamacha",CON,CF,CON,CF,SZAL,"Check original files in Boxes 672 and 762 before attaching the candidate card."),
1:(459,"Dezso Szenes",U,ARCHIVE,U,ARCHIVE,"No independently linked employer or wartime assignment under the printed and accented name variants.","Verify signed spelling, dates, and any translated appointment."),
2:(459,"Stefan Szumowski",U,ARCHIVE,U,ARCHIVE,"The documentary career of Tadeusz does not link to the Stefan filing.","Read signed names and independent posting or employment records."),
3:(459,"Tadeuss Szumowski",H,DONE,H,DONE,POL,"Confirm his first direct OSS liaison date and any concurrent government appointments."),
4:(459,"Victor Szymaniak",U,ARCHIVE,U,ARCHIVE,"No independently matched employer or posting; similar Polish spelling alone does not establish a variant.","Check signed name and earlier affiliations."),
5:(459,"Anna G Szynal",H,DONE,H,DONE,ANNA,"Seek Becker's enrollment or commencement register and the first dated OSS employment decision."),
}
PIN = {
18:("name_conflict","1942-12-12","784",ENTRY),
26:("name_agrees","1941-03-27","138",ENTRY),
33:("surname_given_only","1942-04-08","068",ENTRY),
37:("name_agrees","1940-10-30","999",ENTRY),
39:("name_conflict","1943-04-20","642",ENTRY),
41:("name_agrees","1942-04-25","401",ENTRY),
42:("name_agrees","1945-04-24","022",ENTRY),
46:("name_agrees","1942-07-15","242",ENTRY),
}
MISS, PAD, SHARED = {19,22,24,28,43,44}, {19}, {46}
HITS = {17:1,18:4,19:1,25:3,26:1,27:1,28:1,31:1,37:1,42:1,45:1,46:1}
OCCS = {26:"loren-h-sylvester",33:"willem-k-sypesteyn",41:"kie-syzdek",42:"george-m-szabad"}
POL_URL = "https://www.archiwa.gov.pl/wp-content/themes/archiva/images/docs/Urzednicy_sluzby_zagranicznej_PDF_small.pdf"


def verify(db, archive):
    rows = db.execute("""
        SELECT s.source_page,s.source_row_number,s.display_name,coalesce(s.rank_raw,''),coalesce(s.notes_raw,''),
               s.archive_location,p.identity_status,s.source_record_id,p.person_id,s.last_name,s.first_name,
               s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.box_number=? ORDER BY 1,2
    """,(BOX,)).fetchall()
    if len({x[8] for x in rows}) != 37 or [x[:7] for x in rows] != [
        (v[0],r,v[1],"","docume" if r in {3,36} else "","230/86/41/06",v[2]) for r,v in ROWS.items()
    ]:
        raise ValueError("Box 762 original index or prior entity links changed.")
    pos = {x[7:9]:x[1] for x in rows}
    plans, scoped = {},{}
    for pg in (458,459):
        prepared, info = plan(db,pg,pg,True)
        scoped.update({pos[k]:v for k,v in info.items() if k in pos})
        for k,values in prepared.items():
            for v in values:
                if (v.source_record_id,v.person_id) in pos:
                    plans.setdefault(k,[]).append(v)
    if set(scoped) != set(PIN)|MISS or any(
        v["shared_identifier"] != (r in SHARED) or
        (v["comparison_basis"]=="seven_digit_zero_padded_lead") != (r in PAD)
        for r,v in scoped.items()
    ):
        raise ValueError("Box 762 protected comparison plan changed.")
    cards = _verified_scan(archive,plans,ARMY_BULK_SHA256)[0]
    actual = Counter((pos[c.source_record_id,c.person_id],c.alignment,historical_entry_date(c.entry_date_code),
                      c.occupation_code,c.card_layout) for c in cards)
    if actual != Counter((r,*v) for r,v in PIN.items()):
        raise ValueError("Box 762 pinned Army comparisons changed.")
    literal = {}
    for off in range(0,len(rows),24):
        literal.update(scan_name_leads_bounded(archive,{
            x[1]:NameProbe(tuple(_tokens(" ".join(filter(None,x[9:13])))),x[13],True) for x in rows[off:off+24]
        }))
    if any(v.saturated for v in literal.values()) or {r:len(v.leads) for r,v in literal.items() if v.leads} != HITS:
        raise ValueError("Box 762 literal lead counts changed.")
    peer = db.execute("""
        SELECT display_name FROM source_records WHERE source_page=406 AND source_row_number=35 AND box_number=672
        AND serial_number_normalized=(SELECT serial_number_normalized FROM source_records
           WHERE source_page=458 AND source_row_number=46)
    """).fetchall()
    if peer != [("Louis Salamacha",)]:
        raise ValueError("Recheck the conflicting shared field in Box 672.")


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old = [load_old(f) for f in OLD]
    idx,army,tech,codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=458",
             archival_identifier="RG 226, Entry A1-224, Box 762",
             locator="Printed pp. 458 rows 15–46 and 459 rows 1–5; visually checked."),
        dict(idx,key=P+"index-p459",stable_url=idx["stable_url"]+"#page=459",
             archival_identifier="RG 226, Entry A1-224, Box 762",
             locator="Printed p. 459 rows 1–5; visually checked."),
        dict(idx,key=P+"peer",stable_url=idx["stable_url"]+"#page=406",
             archival_identifier="RG 226, Entry A1-224, Box 672",
             locator="Printed p. 406 row 35, distinct Louis Salamacha filing."),
        dict(army,key=P+"army",locator="Box 762 pinned protected-field and bounded literal comparisons."),
        dict(tech,key=P+"tech",locator="PDF images 44–46; accession, name and occupation fields."),
        dict(codes,key=P+"codes",locator="Historical civilian-occupation categories; not employers or work dates."),
    ]
    pairs = {
        "post":"syphax-washington-post-b936","memo":"syro-boiarsky-treasury-memo-b936",
        "nd":"syrstad-north-dakota-register-b936","denver":"syrstad-denver-roster-b936","norway":"syrstad-norso-ii-b936",
        "pism":"pism-szumowski-b937","eagle":"project-eagle-szumowski-b937","obit":"szynal-obituary-b937",
    }
    for k,check in pairs.items():
        docs.append(dict(prior_item(old,"sources",check),key=P+k))
    next(doc for doc in docs if doc["key"] == P+"memo")["locator"] = (
        "Treasury memorandum, paragraph naming Ganna Mahrt Syro-Boiarsky as secretary on the 1940 trip; "
        "unrelated allegations excluded."
    )
    docs += [
        source(P+"howard-catalog","https://dh.howard.edu/hucatalogs/55/",
               "1938–39 Catalog of the Officers and Students of Howard University","Howard University",
               "Howard University Archives","1938","Item 55 landing page; full text not inspectable in this review, not proof of the appointment.",B),
        source(P+"pol-register",POL_URL+"#page=356","Urzędnicy służby zagranicznej Rzeczypospolitej Polskiej 1918–1945: przewodnik biograficzny",
               "Krzysztof Smolana","Naczelna Dyrekcja Archiwów Państwowych / Ministerstwo Spraw Zagranicznych","2020",
               "Entry Tadeusz Szumowski, printed pp. 355–356 (PDF images 356–357); earlier Polish Army, legation and ministry chronology.",B),
    ]
    orgs = [prior_item(old,"organizations",k) for k in (
        "army-existing-b936","howard-existing-b936","ninety-ninth-existing-b936",
        "polish-armed-forces-existing-b937","becker-college-b937")]
    orgs.append(dict(orgs[0],key=P+"army-org"))
    for key,name,historical,kind,sector,city,country,note in (
        ("legation","Legation of the Republic of Poland in Stockholm","Poselstwo RP w Sztokholmie",
         "diplomatic mission","federal_government","Stockholm","Sweden",
         "Prewar Polish legation; do not replace it with the modern embassy."),
        ("officer-school","Polish Army officers' school in Bydgoszcz","Oficerska Szkoła w Bydgoszczy",
         "military school","military","Bydgoszcz","Poland",
         "Descriptive translation of the archival register; distinct from Szumowski's earlier officer training."),
        ("defence","Polish government-in-exile Ministry of National Defence","Ministerstwo Obrony Narodowej",
         "wartime government ministry","federal_government",None,None,
         "Polish wartime government in exile; do not substitute a modern ministry."),
    ):
        orgs.append(dict(key=P+key,canonical_name=name,historical_name=historical,organization_type=kind,
                         sector=sector,city=city,country=country,normalization_notes=note))
    refs = {
        3:("index-p459","pism","pol-register","eagle"),5:("index-p459","obit"),
        18:("tech",),33:("tech","codes"),34:("tech",),35:("post","howard-catalog"),
        36:("memo",),37:("nd","denver","norway","tech","codes"),38:("tech",),
        39:("tech",),46:("peer","tech"),
    }
    by_page = {458:{},459:{}}
    for r,(pg,name,_,before,identity,status,note,follow) in ROWS.items():
        roles = []
        if r in {*OCCS,37}:
            day=PIN[r][1]
            early=day<"1942-06-13"
            roles.append(result("army-org","U.S. Army","Army accession; first posting unknown",
                                "military_assignment","high" if early else "medium",A,
                                "Date records Army accession, not initial posting or OSS appointment",EARLY if early else OPEN,
                                f"The Army accession card records {day}.",note,("army","tech"),
                                ("nd","denver") if r==37 else (),start=day))
        if r==3:
            roles.extend([
                result("legation","Poselstwo RP w Sztokholmie","Legation secretary (contract appointment)",
                       "government_assignment","high",B,
                       "Contract begins November 1, 1936; exact contract end not independently established",EARLY,
                       "The Polish State Archives register dates Szumowski's contract as legation secretary to November 1, 1936.",
                       "A diplomatic assignment before wartime liaison; not his final civilian employer.",
                       ("pol-register",),("pism","eagle"),start="1936-11-01",location=("Stockholm",None,"Sweden")),
                result("officer-school","Oficerska Szkoła w Bydgoszczy","Military instructor",
                       "military_assignment","high",B,"Archival register gives 1934–35",EARLY,
                       "The Polish State Archives register places Szumowski at the Bydgoszcz officers' school as an instructor in 1934–35.",
                       "This was an Army instructor assignment, not student status or civilian teaching.",
                       ("pol-register",),("pism",),start="1934",end="1935",location=("Bydgoszcz",None,"Poland")),
                result("defence","Ministerstwo Obrony Narodowej","Head of the Special Affairs Department",
                       "government_assignment","high",B,
                       "Archival register reports December 1942–September 1944; may overlap later liaison work",EARLY,
                       "The Polish State Archives register dates the start of his department leadership to December 1942.",
                       "Assignment began before the documented 1944 OSS liaison. End not used as a transfer date.",
                       ("pol-register",),("pism","eagle"),start="1942-12",end="1944-09"),
            ])
        by_page[pg][r]=(name,BOX,before,1,identity,status,None,note,"Box 762: "+follow,
                        ("army",*refs.get(r,()),*(("tech","codes") if r in OCCS else ())),roles)
    b = assemble(db,started,completed,docs,orgs,by_page[458],prefix=P,page=458,access_date=DATE,
                 reviewer="Before OSS: Box 762 Polish archives, Army and occupational evidence review")
    end = assemble(db,started,completed,docs,orgs,by_page[459],prefix=P,page=459,access_date=DATE,
                   reviewer=b["reviewer"])
    for field in ("affiliations","claims","person_updates","research_attempts"):
        b[field].extend(end[field])

    def amend(table,key,**values):
        b[table].append(dict(prior_item(old,table,key),**values))

    def cite(*support,context=()):
        return [dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context]

    for r,stem in OCCS.items():
        name,note=ROWS[r][1],ROWS[r][6]
        timing=f"{PIN[r][1]} dates Army accession, not the end of civilian work."
        aff=prior_item(old,"affiliations",f"{stem}-row{r}-occupation-b936")
        amend("affiliations",aff["key"],relationship_type="unknown",employer_name_status=None,
              end_date=None,date_precision=timing,pre_oss_temporal_basis=OPEN,research_notes=timing)
        amend("claims",f"occupation-{stem}-row{r}-b936",
              claim_text=f"The Army record for {name} reports the civilian category {aff['occupation']}; it names no employer.",
              evidence_excerpt=None,evidence_paraphrase=note,temporal_assessment=timing,match_notes=note,
              identity_match_assessment=note,sources=cite("army","codes",context=("tech",)))
    amend("claims","identity-willem-k-sypesteyn-row33-b936",
          claim_text="Willem K Sypesteyn's exact nonshared field and matching given name support the 1942 card; the card omits a middle initial.",
          evidence_excerpt=None,evidence_paraphrase=SYPE,identity_match_assessment=SYPE,match_notes=SYPE,
          sources=cite("index","army",context=("tech",)))
    amend("affiliations","stevan-j-sysko-row39-occupation-b936",end_date=None,relationship_type="unknown",
          employer_name_status=None,identity_confidence=CON,claim_confidence=CON,
          pre_oss_temporal_basis=OPEN,publication_status="rejected",research_notes=SYSKO)
    amend("claims","occupation-stevan-j-sysko-row39-b936",
          claim_text="The prior civilian occupation attribution to Stevan J Sysko is withdrawn because the Army name field disagrees.",
          evidence_excerpt=None,evidence_paraphrase=SYSKO,identity_match_assessment=SYSKO,match_notes=SYSKO,
          temporal_assessment="No Army date or occupational code can be assigned to this filing from the conflicting card.",
          claim_confidence=CON,publication_status="rejected",sources=cite("index","army",context=("tech",)))
    amend("claims","identity-stevan-j-sysko-row39-b936",
          claim_text="The Army card selected by Stevan J Sysko's protected field disagrees with his indexed name.",
          evidence_excerpt=None,evidence_paraphrase=SYSKO,identity_match_assessment=SYSKO,match_notes=SYSKO,
          temporal_assessment="No arrival, transfer or work date is established.",claim_confidence=CON,
          publication_status="conflicting",sources=cite("index","army",context=("tech",)))
    amend("affiliations","john-syphax-howard-b936")
    amend("claims","prewar-john-syphax-howard-b936",evidence_excerpt=None,evidence_paraphrase=SYPHAX,
          identity_match_assessment=SYPHAX,match_notes=SYPHAX,sources=cite("post",context=("howard-catalog",)))
    amend("affiliations","ganna-syro-boiarsky-secretary-b936",organization_name_as_found=None,
          relationship_type="unknown",employer_name_status=None,start_date=None,end_date=None,
          date_precision="Trip role in 1940; no employment dates or named employer",research_notes=GANNA)
    amend("claims","prewar-ganna-syro-boiarsky-secretary-b936",
          claim_text="A Treasury memorandum reports a probable same-name candidate as secretary to John F. O'Ryan on a 1940 trip.",
          evidence_excerpt=None,evidence_paraphrase=GANNA,match_notes=GANNA,identity_match_assessment=GANNA,
          temporal_assessment="Dated prewar trip role, not an appointment or employment contract.",
          sources=cite("memo",context=("index",)))
    amend("affiliations","morris-syrstad-99th-b936",research_notes=SYRSTAD,
          date_precision="Posting recorded by roster; neither first assignment nor OSS transfer dated.")
    amend("claims","immediate-morris-syrstad-99th-b936",evidence_excerpt=None,evidence_paraphrase=SYRSTAD,
          identity_match_assessment=SYRSTAD,match_notes=SYRSTAD,
          sources=cite("denver","norway",context=("nd","army")))
    amend("affiliations","tadeusz-szumowski-polish-forces-b937",
          role_title="Polish military liaison",pre_oss_temporal_basis="probable_immediate",
          date_precision="1944 cooperation; no dated individual transfer into OSS.",
          research_notes=POL)
    amend("claims","identity-tadeusz-szumowski-b937",evidence_excerpt=None,evidence_paraphrase=POL,
          identity_match_assessment=POL,match_notes=POL,sources=cite("index-p459","pism","eagle","pol-register"))
    amend("claims","immediate-tadeusz-szumowski-b937",
          claim_text="Szumowski served as a Polish military representative in cooperation with OSS in 1944.",
          evidence_excerpt=None,evidence_paraphrase=POL,identity_match_assessment=POL,match_notes=POL,
          temporal_assessment="Polish assignment and OSS liaison are documented; a separate transfer or last posting is not independently dated.",
          sources=cite("pism","eagle",context=("pol-register",)))
    amend("affiliations","anna-szynal-becker-b937",end_date=None,immediate_pre_oss=False,
          date_precision="Reported wartime sequence; no dated Becker enrollment or graduation",pre_oss_temporal_basis=OPEN,
          research_notes=ANNA)
    amend("claims","immediate-anna-szynal-becker-b937",claim_type="other_pre_oss_affiliation",
          claim_text="The obituary reports that Anna G Szynal attended Becker College; the exact dates and pre-OSS sequence are uncertain.",
          evidence_excerpt=None,evidence_paraphrase=ANNA,match_notes=ANNA,identity_match_assessment=ANNA,
          temporal_assessment="No independently dated enrollment, graduation or first OSS appointment.",sources=cite("obit"))

    people = {r:u["person_id"] for r,u in zip(ROWS,b["person_updates"],strict=True)}
    b["claims"].append(dict(key=P+"robert-swift-conflict",person_id=people[18],claim_type="identity",
        claim_text="The exact protected-field Army card disagrees with the printed name Robert S Swift.",
        evidence_paraphrase=SWIFT,identity_match_assessment=SWIFT,match_notes=SWIFT,
        temporal_assessment="The discrepant card does not date an affiliation for this filing.",
        claim_confidence=CON,source_quality=A,publication_status="conflicting",sources=cite("index","army",context=("tech",))))
    b["claims"].append(dict(key=P+"stanley-szalamacha-conflict",person_id=people[46],claim_type="identity",
        claim_text="The protected field on the Stanley F Szalamacha filing also appears on a distinct Louis Salamacha filing.",
        evidence_paraphrase=SZAL,identity_match_assessment=SZAL,match_notes=SZAL,
        temporal_assessment="Neither the shared field nor the concordant card establishes a transferable work history.",
        claim_confidence=CON,source_quality=A,publication_status="conflicting",
        sources=cite("index","peer","army",context=("tech",))))
    for r,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        pg,name,_,_,_,status,note,_ = ROWS[r]
        priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"] = "high" if r in {3,5,18,34,35,36,38,39,46} else priority
        a.update(query_text=f'"{name}": Box 762 p. {pg}/{r}; official index, Army comparisons and cited documentary checks.',
                 query_variant_type="box762_documentary_review",rejection_reasons=note,
                 candidate_sources_rejected=int(status in {ID,CF}))
    EvidenceBundle.model_validate(b)
    verify(db,archive)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    a=parser.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,a.army_archive,a.started,a.completed)
    a.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
