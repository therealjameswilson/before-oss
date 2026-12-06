"""Review Box 710 and separate published occupations from employers and OSS sequence."""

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
from scripts.generate_batch1433_box697_closeout import AMB, H, ID, OCC, POSS, U, load_old

BOX, PAGE, DATE, P = 710, 427, "2026-12-06", "b1446-box710-p427-"
OUT = ROOT / f"research/evidence-box710-closeout_batch-1446_{DATE}.json"
CONFLICT = "conflicting_sources"
ROBERT = ("The sole exact protected match agrees on surname and middle initial, but its given-name field is incomplete. "
          "The earlier review interprets this as source damage. The damaged field and nonshared match support an identity lead, "
          "not acceptance of the Army date or student category as an established part of the biography.")
MORRIS = ("Joffe's memorial explicitly connects the anthropologist Morris Siegel to OSS and to the Office of the Coordinator of "
          "Inter-American Affairs. Price independently discusses the same anthropologist's work in both agencies using records. "
          "The prewar publications and manuscript inventories corroborate his distinctive scholarly activity, but neither the "
          "common-name index row nor the new sources supplies a record-level link. The match remains probable.")
ROGER = ("Two French defence inventories name Roger Marc Siffredi and agree on birth information. The OSS row gives Roger Siffredi, "
         "LT and French but lacks sufficient identifiers to establish the match, original unit, or dates. French records are "
         "finding aids, not inspected personnel jackets or evidence of a transfer to OSS.")
SIGNAL = ("The index prints Signal as the surname and Section as the given name. This is an organizational-looking filing, "
          "not an identified person. Neither the nature of the folder nor its relationship to a particular signal unit has been established.")
SIKA = ("The nonshared protected field retrieves a damaged or different given-name field, not a full agreement with the index. "
        "Do not accept the date, occupation, or an expanded name from that card.")

ROWS = {
    9:("Robert K Sieben",2,H,ARCHIVE,ID,ROBERT,"Compare the original Army card and both Sieben jackets before assigning the dated event or a school.",()),
    10:("William J Sieben",2,U,ARCHIVE,ID,"The exact protected check missed. Neither the adjacent Robert K Sieben filing nor a much later same-name officer roster identifies this civilian history.","Check the original field, signed name and earlier employer.",()),
    11:("Elva L Sieber",2,U,ARCHIVE,ARCHIVE,"No reliable earlier role is tied to the indexed name. Similar Sieber and Siebert spellings are not an identity link.","Obtain the signed name and first appointment or employment statement.",()),
    12:("Jeanette I Siebert",2,U,ARCHIVE,ARCHIVE,"No independent dated record ties a workplace to the indexed initialized name, including under alternate punctuation.","Find signed name, previous employer and entry date.",()),
    13:("Joseph G Siebert",2,H,ARCHIVE,TEMPORAL,"The exact nonshared card dates Army intake and records a broad driver category. It names no vehicle, company or public employer.","Find the original workplace and personal first assignment dates.",()),
    14:("Frank I Siegel",2,H,ARCHIVE,TEMPORAL,"Exact Army evidence establishes an intake date and a student grouping; neither the school nor employer is documented there.","Locate the enrollment record and signed wartime appointment; do not infer a civilian job from schooling.",()),
    15:("Helen M Siegel",2,U,ARCHIVE,ARCHIVE,"The distinct initial M does not corroborate a common-name job lead or connect this filing to the adjacent Helen E Siegel.","Seek the full signed name and any pre-OSS employer.",()),
    16:("Helen E Siegel",2,U,ARCHIVE,ARCHIVE,"The distinct initial E must be preserved. No independently anchored earlier employment is assigned to this filing.","Seek the full signed name, office and pre-OSS workplace; do not match on Helen Siegel alone.",()),
    17:("Marguerite N Siegel",2,U,ARCHIVE,ARCHIVE,"No corroborated earlier employer or sufficient corroboration of a variant name was located.","Use a signed career statement to verify any alternate given name and workplace.",()),
    18:("Morris Siegel",2,POSS,OCC,TEMPORAL,MORRIS,"Check the Box 710 appointment papers and the two archival collections; resolve the order of agency work and look for the names of the businesses.",("joffe","price","r229","vassar","eggan","aa1941","kansas","jaf-index")),
    19:("Howard F Siegle",2,H,ARCHIVE,OCC,"The exact February 1941 Army intake predates COI and formal OSS. The civilian field records bakers as an occupational group, not the name of a bakery.","Locate the individual bakery or employer and first military and OSS assignments.",("oss-chronology",)),
    20:("Carol F Siekierski",2,H,ARCHIVE,TEMPORAL,"The exact record dates Army intake and carries a miscellaneous manufacturing classification. It names neither the plant nor a specific trade.","Look for the employer and documented initial appointment; reject modern directory namesakes.",()),
    21:("August K Siemen",4,H,ARCHIVE,TEMPORAL,"The nonshared exact Army comparison gives a motor-vehicle repair grouping, not a garage, credential or Army specialty.","Find the signed civilian workplace and first military posting. Do not import nearby alternate-surname careers.",()),
    22:("Walter Siemen",2,U,ARCHIVE,ARCHIVE,"The unnumbered name has no independent signed career match; same-surname businesses and nearby filings are not acceptable substitutes.","Obtain the full signed name and wartime personnel identifiers.",()),
    23:("Casimir A Sienkiewicz",2,U,ARCHIVE,ID,"Federal Reserve sources establish the namesake banker's career, but the unnumbered OSS filing supplies no independent link to it. His later bank presidency is not evidence of a pre-OSS employer.","Check the Box 710 jacket for a finance-related assignment, corroborating identifiers and original appointment chronology.",("fraser","fed1960")),
    24:("Stanley V Sienkiewicz",2,U,ARCHIVE,ID,"The single matching literal Army result lacks a protected index field and an independent OSS bridge.","Compare the complete signed name, service evidence and employment statement.",()),
    25:("Warren M Sieverin",2,U,ARCHIVE,ARCHIVE,"No authoritative occupational record has been tied to the indexed name. Unsourced surname directories are not employment sources.","Verify the initialized name against the signed jacket and an original work statement.",()),
    26:("Jeannette K Siewers",2,U,ARCHIVE,ARCHIVE,"Neither the exact nor alternate first-name spelling produced an independently linked pre-OSS position.","Find the signed name and earlier employer or agency assignment.",()),
    27:("Roger Siffredi",2,POSS,ARCHIVE,ID,ROGER,"Request the two SHD files and the Box 710 jacket to verify a joint name, rank or assignment; do not infer a prior unit from the classification alone.",("gr16","ac21","francearchives")),
    28:("Louis Sigalas",2,U,ARCHIVE,ID,"An eligible exact Army comparison did not return a candidate. That does not establish absence of military service or a civilian job.","Verify the original issuing service, complete name and earlier work.",()),
    29:("Morris A Sigh",2,U,ARCHIVE,ID,"The eligible Army comparison missed. No alternate surname or named employer is accepted.","Check the signed spelling, identifying field and work history.",()),
    30:("Section Signal",2,AMB,ARCHIVE,ARCHIVE,SIGNAL,"Request the exact folder or original register; preserve the row without assigning a person or a unit.",()),
    31:("Domenico G Signore",2,U,ARCHIVE,ID,"A literal Army lead is not corroborated by the shortened identifying field, even under comparison-only padding.","Obtain the signed spelling and unabridged original field before publishing any role.",()),
    32:("Joseph V Sika",2,"conflicting",CONFLICT,CONFLICT,SIKA,"Compare the jacket and original Army form to determine whether the record was damaged. Preserve T/SGT exactly as printed.",()),
    33:("Robert F Sikes",2,U,ARCHIVE,ID,"Two bounded candidates share the initialized name. Neither is independently tied to the unnumbered filing.","Check the complete name and at least two matching biographical or service identifiers.",()),
    34:("Mark A Sikora",2,U,ARCHIVE,ID,"The eligible exact comparison missed. The separate Mark E Sikora row does not supply an identity or a trade for Mark A Sikora.","Check the signed names and original identifiers of both jackets.",()),
    35:("Mark E Sikora",2,H,ARCHIVE,TEMPORAL,"The exact October 1942 Army entry carries a payroll and timekeeping group. It does not name the employer. Preserve the printed S/SGT, not an inferred 1942 rank.","Find the payroll employer and first assignment; keep Mark A Sikora separate.",()),
    36:("Mike Silaghi",2,H,ARCHIVE,TEMPORAL,"The exact February 1942 Army intake predates formal OSS but not COI. The civilian code refers to automobile manufacture, not aircraft construction or a named manufacturer.","Find the plant and personal service orders; check for an intervening COI assignment without assuming one.",("oss-chronology",)),
}

# The last value is a checked PDF image, not the printed page number.
CARDS = {
    13:("280944","736",174,"Chauffeurs and bus, taxi, truck or tractor drivers","unknown"),
    14:("220743","992",304,"Student category; school not identified","student"),
    19:("120241","401",173,"Bakers","unknown"),
    20:("221143","513",174,"Skilled occupations in manufacture of miscellaneous products","unknown"),
    21:("090643","581",175,"Skilled motor-vehicle mechanics and repairmen","unknown"),
    35:("201042","126",171,"Paymasters, payroll clerks and timekeepers","unknown"),
    36:("030242","702",174,"Semiskilled automobile manufacturing, not elsewhere classified","unknown"),
}
WITHHELD = {9:("name_conflict","241044","992",ENTRY),32:("name_conflict","060343","116",ENTRY)}
MISSES = {10,28,29,31,34}
LITERALS = {13:1,14:1,18:18,19:1,20:1,21:1,24:1,31:1,33:2,35:1,36:1}


def verify(db, archive):
    raw = db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(row)[:6] for row in raw] == [(PAGE,r,data[0],{27:"LT",32:"T/SGT",35:"S/SGT"}.get(r,""),
                                               "French" if r==27 else "","230/86/40/06") for r,data in ROWS.items()]
    signal, = (row for row in raw if row[1]==30)
    assert tuple(signal)[6:8]==("Signal","Section")
    ids,diag = plan(db,PAGE,PAGE,True)
    selected = {k:v["row"] for k,v in diag.items() if v["row"] in ROWS}
    assert len(selected)==len(set(selected.values()))
    assert set(selected.values())==CARDS.keys() | WITHHELD.keys() | MISSES
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if r==31 else "exact_eight_digit") for k,r in selected.items())
    seen = {}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        r = selected.get((card.source_record_id,card.person_id))
        if r:
            assert r not in seen
            seen[r] = (card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
    assert seen=={**{r:("name_agrees",date,code,ENTRY) for r,(date,code,*_) in CARDS.items()},**WITHHELD}
    counts = {}
    for i in range(0,len(raw),10):
        probes = {str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                  for _,r,_,_,_,_,s,f,m,x,v in raw[i:i+10]}
        for k,hits in scan_name_leads_bounded(archive,probes).items():
            assert not hits.saturated
            if hits.leads:
                counts[int(k)] = len(hits.leads)
    assert counts==LITERALS


def roles(r):
    if r in CARDS:
        date,_,page,label,kind = CARDS[r]
        date = historical_entry_date(date)
        basis = EARLY if r==19 else OPEN
        timing = ("The dated event precedes COI and formal OSS; it does not establish the individual's first permanent posting."
                  if r==19 else
                  "The event predates formal OSS, but COI already existed. Neither this card nor the printed index establishes his individual sequence."
                  if r==36 else "The individual first posting and OSS appointment date are not established by this card.")
        occ_timing = ("The manual gives a student category. The card does not establish the school, qualification, or any employer."
                      if kind=="student" else
                      "This is a broad civilian grouping, not a military specialty, named employer or exact duties.")
        return [
            result("army","U.S. Army","Army intake; initial posting not established","military_assignment","high",A,
                   "Dated Army card event only",basis,f"The matching Army card dates intake to {date}.",timing,("army","tech"),
                   ("oss-chronology",) if r in (19,36) else (),start=date),
            result(None,None,label,kind,"medium",A,"Civilian classification on the dated Army card",basis,
                   f"The Army manual gives the civilian classification: {label}.",occ_timing,("army",f"code{page}")),
        ]
    if r==18:
        return [
            result("ccny","City College, New York","Undergraduate student","student","medium",C,
                   "Before Columbia graduate study; attendance dates not established",EARLY,
                   "Joffe places undergraduate schooling at City College in New York before the Columbia graduate program.",
                   "The memorial does not give attendance dates or establish paid work at the college.",("joffe",),
                   location=("New York","New York","United States")),
            result(None,None,"Anthropology researcher and author","professional_affiliation","medium",C,
                   "Published work in 1940 and early 1941; term and sponsor unverified",EARLY,
                   "The Kansas Historical Society records Siegel's 1940 monograph, and the American Anthropologist credits his early 1941 Guatemala study.",
                   "These are dated scholarly activities. A publisher or an archival correspondent is not evidence of an employer.",
                   ("aa1941","kansas"),("joffe","vassar","eggan")),
            result(None,None,"Family restaurant manager","employment","medium",C,"Earlier work according to Joffe; dates unknown",EARLY,
                   "Joffe recalls that Siegel managed a family restaurant.",
                   "The source does not name the business or establish ownership, employment dates or his last civilian workplace.",
                   ("joffe",),field="unnamed"),
            result(None,None,"Taxicab driver","unknown","medium",C,"Earlier work according to Joffe; dates unknown",EARLY,
                   "Joffe recalls that Siegel drove a taxi.",
                   "The source does not distinguish an employee from an independent driver or name a company.",
                   ("joffe",)),
            result("ociaa","Office of the Coordinator of Inter-American Affairs","Political Analysis Division work","government_assignment","medium",C,
                   "Wartime work documented in sources; order relative to OSS unresolved",OPEN,
                   "Joffe identifies the coordinating office. Price documents Siegel's work in its Political Analysis Division analyzing Latin American news and reports.",
                   "The sources do not prove the office immediately preceded OSS. Do not infer appointment dates from dates of documents cited by Price.",
                   ("joffe","price"),("r229","jaf-index")),
        ]
    return []


def docs(old):
    idx,army,tech,code = official()
    out = [dict(index_doc(idx,P,PAGE,9,BOX),locator="Printed p. 427, rows 9–36; location 230/86/40/06"),
           dict(army,key=P+"army",locator="Box 710 protected comparison; seven exact nonshared agreements; protected fields withheld"),
           dict(tech,key=P+"tech",locator="PDF images 44–46; dates and civilian code field")]
    for page in (171,173,174,175,304):
        out.append(dict(code,key=P+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",locator=f"PDF image {page}; civilian occupation table"))
    prev = {s["key"]:s for b in old for s in b["sources"]}
    for alias,key in (("joffe","morris-siegel-obituary-b874"),("fraser","casimir-sienkiewicz-fraser-b874"),
                      ("gr16","siffredi-gr16p-b875"),("ac21","siffredi-ac21p-b875")):
        item = dict(prev[key],key=P+alias)
        number = {"joffe":1,"gr16":362,"ac21":1721}.get(alias)
        if number:
            item["stable_url"] += f"#page={number}"
        if alias in {"gr16","ac21"}:
            item["locator"] = f"PDF image {number}; candidate Roger Marc Siffredi; original file not inspected"
        out.append(item)
    for key,url,title,author,pub,date,loc,quality in (
        ("oss-chronology","https://www.archives.gov/research/military/ww2/oss","OSS Records","National Archives","National Archives",None,
         "History section; identifies COI and establishment of formal OSS",A),
        ("price","https://www.columbia.edu/cu/societyoffellows/price.pdf#page=13",
         "Connecting Wartime Anthropology’s Trajectories with the Birth of Area Studies","David H. Price","Columbia University, Society of Fellows",None,
         "Printed pp. 13–14; Political Analysis Division and separate OSS Research and Analysis context; does not establish transfer",C),
        ("r229","https://www.archives.gov/research/foreign-policy/related-records/rg-229.html","Records of the Office of Inter-American Affairs (RG 229)",
         "National Archives","National Archives",None,"Agency names and collection coverage; period title used for 1941–1945",A),
        ("vassar","https://digitallibrary.vassar.edu/sites/default/files/2024-08/Guide%20to%20the%20Ruth%20Fulton%20Benedict%20Papers%2C%201857-1958.pdf#page=15",
         "Guide to the Ruth Fulton Benedict Papers","Vassar College Archives and Special Collections Library","Vassar College",None,
         "PDF image 15, folder 33.9; correspondence with Morris Siegel, 1936–1948; contents not inspected",B),
        ("eggan","https://www.lib.uchicago.edu/ead/rlg/ICU.SPCL.FEGGAN.pdf#page=129",
         "Guide to the Fred Eggan Papers","University of Chicago Library","University of Chicago Library",None,
         "PDF image 129, box 82 folder 2; correspondence with Siegel, 1941–1942; finding aid, not proof of contract",B),
        ("aa1941","https://anthrosource.onlinelibrary.wiley.com/toc/15481433/43/1",
         "Religion in Western Guatemala: A Product of Acculturation","Morris Siegel","American Anthropologist","1941",
         "Volume 43 issue 1 listing, pp. 62–76; author and article date, not proof of a paid appointment",C),
        ("kansas","https://www.kansashistory.gov/p/recent-additions-august-1941/12911",
         "Recent Additions, August 1941","Kansas Historical Society","Kansas Historical Society","1941-08",
         "Recent additions list, Siegel’s 1940 Mackenzie Collection monograph; library acquisition is not employment",B),
        ("jaf-index","https://scholarworks.iu.edu/iuswrrest/api/core/bitstreams/b17bd298-0a4e-4afd-823f-dd3c3bd90ef2/content#page=144",
         "Journal of American Folklore: The Centennial Index","American Folklore Society","Indiana University ScholarWorks",None,
         "PDF image 144, entry 1943:53 indexes Siegel in Members in Government Service; the original notice was not inspected",B),
        ("fed1960","https://fraser.stlouisfed.org/title/annual-report-board-governors-federal-reserve-system-117/1960-2416/fulltext",
         "Annual Report of the Board of Governors of the Federal Reserve System, 1960",
         "Board of Governors of the Federal Reserve System","Federal Reserve Bank of St. Louis, FRASER","1960",
         "Federal Advisory Council, District 3; same full name and later bank role, not the OSS identity",A),
        ("francearchives","https://francearchives.gouv.fr/facomponent/7cb085d8414cfcd78c5337babd5fd4d6c55683ae",
         "Dossiers 25706 à 25820","FranceArchives","FranceArchives",None,
         "Index includes a longer candidate name, Roger Marc Pascal Siffredi; no direct link to the U.S. personnel filing",A),
    ):
        out.append(source(P+key,url,title,author,pub,date,loc,quality))
    return out


def revise(bundle,old):
    def add(kind,key,**edits):
        item, = (row for b in old for row in b[kind] if row["key"]==key)
        bundle[kind].append(dict(item,**edits))

    def links(*keys,context=(),contradicts=()):
        return ([dict(source_key=P+k) for k in keys]
                +[dict(source_key=P+k,support_type="context_only") for k in context]
                +[dict(source_key=P+k,support_type="contradicts") for k in contradicts])

    add("claims","identity-robert-sieben-b874",
        identity_match_assessment=ROBERT,match_notes=ROBERT,
        temporal_assessment="The comparison is an identity clue; no event or role is assigned from the damaged card.",
        sources=links("index",context=("army",)))
    add("claims","identity-conflict-joseph-sika-b875",identity_match_assessment=SIKA,match_notes=SIKA,
        evidence_paraphrase="An exact protected-field comparison returned a card whose given-name field does not agree.",
        sources=links("index",contradicts=("army",)))
    add("claims","identity-roger-siffredi-b875",identity_match_assessment=ROGER,match_notes=ROGER,
        evidence_paraphrase="The French military files corroborate a single candidate. A third finding aid provides a longer possible name, not an established alias.",
        sources=links("index","gr16","ac21",context=("francearchives",)))
    add("claims","index-entry-signal-section-b875",identity_match_assessment=SIGNAL,match_notes=SIGNAL,sources=links("index"))
    add("affiliations","morris-siegel-columbia-student-b874",
        date_precision="Graduate study before wartime service; term dates unknown",
        research_notes="Joffe documents graduate study. Correspondence and early publications provide context, not proof of employment or an exact degree date.")
    add("claims","identity-morris-siegel-b874",identity_match_assessment=MORRIS,match_notes=MORRIS,
        evidence_paraphrase="The memorial directly names both wartime agencies. Price independently discusses both agencies using documentary sources.",
        temporal_assessment="The government posts are documented, but their order or overlap is not established.",
        sources=links("index","joffe","price",context=("aa1941","vassar","eggan","jaf-index")))
    add("claims","prewar-student-morris-siegel-b874",identity_match_assessment=MORRIS,match_notes=MORRIS,
        sources=links("joffe",context=("vassar","aa1941")))
    # Retain the earlier citation and attach it to the more explicit occupational record instead of publishing the same evidence twice.
    bundle["claims"] = [c for c in bundle["claims"] if c["key"]!=P+"18-3-claim"]
    add("claims","prewar-occupations-morris-siegel-b874",affiliation_key=P+"18-3",
        claim_text="Joffe records earlier restaurant management and taxicab work without naming a company.",
        identity_match_assessment=MORRIS,match_notes=MORRIS, sources=links("joffe"))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory = sqlite3.Row
    verify(db,archive)
    old = [load_old(name) for name in (
        "evidence-page427-sidbury-sienkiewicz-review_batch-874_2026-10-17.json",
        "evidence-page427-sienkiewicz-sillman-review_batch-875_2026-10-17.json",
    )]
    orgs = [existing_org(db,key,oid) for key,oid in (
        (P+"army",ARMY_ID),(P+"ccny","712fb18c-4920-5bec-ba7f-c4736c829bb7"),
        (P+"ociaa","3bf9d6ab-3240-5baf-adeb-677f8009c57f"),
        ("columbia-university-existing-b874","87e3d52a-9ace-512a-9677-e966b7fbd5e5"),
    )]
    cases = {r:(name,BOX,prior,n,identity,status,None,why,f"Box {BOX}: {follow}",(*refs,"army"),roles(r))
             for r,(name,n,identity,prior,status,why,follow,refs) in ROWS.items()}
    bundle = assemble(db,started,completed,docs(old),orgs,cases,prefix=P,
                      reviewer="Before OSS: Box 710 documentary review",page=PAGE,access_date=DATE)
    for r,u,a in zip(cases,bundle["person_updates"],bundle["research_attempts"],strict=True):
        name,_,_,_,_,why,_,refs = ROWS[r]
        a.update(query_variant_type="box710_documentary_review",
                 query_text=f"{name}: printed filing, eligible protected comparison, bounded literal-name review and career or institutional sources."
                 +(" Documentary context: "+", ".join(refs)+"." if refs else ""),
                 rejection_reasons=why,candidate_sources_rejected=(
                     LITERALS[r] if r in {18,24,31,33} else int(r in {9,23,27,32})))
        priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if priority:
            u["archival_review_priority"] = priority
    revise(bundle,old)
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+name,type=kind,required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
