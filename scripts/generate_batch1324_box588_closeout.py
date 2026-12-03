"""Review Box 588, separating Paterni's civilian service and the two index filings."""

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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, LOC = "2026-12-03", 588, "230/86/38/02"
OUT = ROOT / f"research/evidence-box588-closeout_batch-1324_{DATE}.json"
PRIOR = ROOT / "research/evidence-page359-pascuzzi-paterson-review_batch-737_2026-10-04.json"
EARLIER = ROOT / "research/evidence-page359-paterson-patterson-review_batch-738_2026-10-04.json"
U,H,PROB,CONF,CF,CS = "unresolved","high_confidence","probable","confirmed","conflicting","conflicting_sources"
PASQUALINO,PASSANESI,PATCH,OFFICER,CORPORAL,PISES=35908,35911,35919,35921,35922,35935
POSTAL1934="https://www.govinfo.gov/content/pkg/GPO-CRECB-1934-pt3-v78/pdf/GPO-CRECB-1934-pt3-v78-1-1.pdf#page=59"
POSTAL1938="https://www.govinfo.gov/content/pkg/GPO-CRECB-1938-pt5-v83/pdf/GPO-CRECB-1938-pt5-v83-15.pdf#page=45"
CORNELL="https://ecommons.cornell.edu/bitstream/handle/1813/27246/040_34.pdf#page=15"
OHIO=("https://fromthepage.com/ohiouniversitylibraries/d-day-accounts/"
      "cornelius-ryan-wwii-papers-box-009-folder-39-lloyd-edwin-patch")
MATCH_OFFICER=("The wartime board report names Second Lieutenant Paul Paterni, agrees with the protected "
               "commission reference in the first-lieutenant filing, and dates his enlisted Army entry and OSS transfer. "
               "It does not identify the reference in the separate corporal filing.")
CASES={
    35846:("John Pascone","Sgt",H,"The exact Army name and field match dates September 1942 and a sales-clerks category. The printed Refer to note has no target.",
           "Recover the missing reference and identify the store or institution and first OSS orders.",()),
    35901:("Angeline Pascuzzi",None,U,"The print gives Angeline; Angela and Angelina results are leads only. No signed appointment or employer is linked.",
           "Obtain the signed name and earlier office or civilian work.",()),
    35903:("Kalman Pasichnyek","Pfc",H,"The exact nonshared Army card dates July 1942 and a meatcutters group outside slaughtering and packing houses. No shop or firm is named.",
           "Find the actual workplace and first military and OSS orders.",()),
    35904:("Louise A Pasnick","Caf-6",U,"The CAF-6 grade gives no appointing agency; namesakes lack both period and service corroboration.",
           "Find the signed civilian appointment and dated civilian employer.",()),
    35905:("Augustine P Pasquale","1st Lt",U,"The padded Army comparison is empty. Familiar spelling variants and other Pasquale officers do not identify this filing.",
           "Obtain the signed commission and earliest branch or civilian role.",()),
    35906:("Frank A Pasquale","S/Sgt",H,"The exact nonshared Army card supports the name and Jr. variant and dates December 1942 entry. The electrical-manufacturing category does not name a firm or product.",
           "Check prior employment, work dates, and first military and OSS postings.",()),
    35907:("Francesco Pasqualigo",None,U,"The Italian name is preserved. Related names and the adjacent Pasqualino filing do not establish a common identity or workplace.",
           "Seek signed full name, nationality or branch, and predecessor dates.",()),
    PASQUALINO:("Felix Pasqualino","Maj",H,"NARA names the same major in Rome in 1945. Senate and library records identify a same-name Wakefield postmaster, but none of the reviewed records directly connects that civilian to the OSS officer.",
                "Compare officer appointment, postal leave or service records for a wartime bridge before attributing Wakefield employment.",("felix-oss","postal-1934","postal-1938","wakefield")),
    35909:("Ruth Pass","Caf-4",U,"The name and CAF-4 grade do not distinguish earlier agencies or justify an association with the employer of another Pass.",
           "Obtain signed full name, civil-service appointment and named employer.",()),
    35910:("Cosmo Passalacqua","Capt",U,"The padded Army comparison is empty. Other Passalacqua military records are not linked to the indexed captain.",
           "Obtain corroborating wartime records and first commission and service assignment.",()),
    PASSANESI:("Sebastian J Passanesi","Capt",H,"Connecticut's preservation report and the Marine biography-file index corroborate architecture studies and service. Works attributed to his later architectural firm do not establish employment before OSS.",
                "Find contemporary architecture appointments between the 1935 degree and wartime service; preserve the student affiliation.",("state-passanesi","marines-passanesi")),
    35912:("Michael H Passarella","T-5",H,"The exact Army card records June 1943 and the welders/flame-cutters group. The source note Extracte is visibly incomplete.",
           "Request the complete notation, employer and earliest duty or OSS transfer record.",()),
    35913:("David A Passet","T-4",H,"The nonshared exact Army card records December 1942 reserve entry and general-office clerks. It does not name an employer or date activation.",
           "Determine reserve activation, civilian employer and first assignment.",()),
    35914:("Andre Passy",None,U,"The index gives Andre Passy without grade or protected Army field. Accented and variant names do not bridge to an earlier employer.",
           "Establish signed spelling, national service or civilian organization and dates.",()),
    35915:("John Pastilock","S/Sgt",CF,"The exact field reaches a conflicting Army spelling; no independent name bridge resolves it. No Army date or occupation was transferred.",
           "Check the signed names and original card image; preserve both spellings in review.",()),
    35916:("Morris A Pastor","Capt",U,"The captain has no eligible Army comparison and no verified earlier institutional or military match.",
           "Find the first signed commission and prior affiliation.",()),
    35917:("Connie Patane","Pvt",H,"The exact nonshared Army card records August 1942 and the shipping and receiving clerks category, not a particular shipper or company.",
           "Find the workplace and first military and OSS orders.",()),
    35918:("Frances F Patch","P-2",U,"The P-2 grade does not name an office. Sharing a surname with Lloyd E does not bridge identity or employment.",
           "Find the signed civilian appointment and dated previous work.",()),
    PATCH:("Lloyd E Patch","Cpt",H,"The cited Army award order and university-held participant papers support Lloyd Edwin Patch and 506th service in June 1944. The date of entry into OSS is still unverified.",
           "Locate the first OSS appointment to determine how the documented 506th posting relates to it.",("valor","ohio")),
    35920:("John J Pater","T-5",H,"The exact nonshared Army card records October 1942 and a warehousing/materials-handling group. It supplies no employer or prior unit.",
           "Find civilian payroll records and first Army and OSS orders.",()),
    OFFICER:("Paul J Paterni","1st Lt",CONF,MATCH_OFFICER,
             "Seek original OSS transfer and payroll/leave files for civilian dates. Retain the two printed filings until the enlisted-to-officer link is independently documented.",("hoover","trieste","wapo")),
    CORPORAL:("Paul J Paterni","Cpl",PROB,"The wartime report confirms that the same-name officer was enlisted before being commissioned overseas. It gives an officer reference, not this corporal's; the exact Army comparison for the corporal is empty.",
              "Find signed enlistment and overseas commission orders naming both references. Do not copy the officer employment findings or merge the filings.",("hoover","trieste")),
    35923:("Jane Paterson",None,U,"Jane Paterson is printed without grade or protected Army field. The Patterson variants and same-surname personnel do not establish an appointment.",
           "Find a signed name and dated prior civilian work.",()),
    35924:("Lewis C Paterson","2nd Lt",PROB,"The padded comparison is empty. The same-name ungraded record has a distinct reference and matching Army reserve card, but no document connects it to this officer.",
           "Compare signed reserve activation and commission orders; keep the two profiles and do not transfer the occupation.",("paterson-peer",)),
    35925:("Lewis C Paterson",None,H,"The exact nonshared Army card records December 1942 reserve entry and a residual semiprofessional occupation. It does not verify the separate officer reference or identify a specific job.",
           "Find reserve activation and exact civilian work and check a possible commission separately.",("paterson-officer",)),
    35926:("Alexander F Pathy",None,U,"Earlier and later Pathy commercial leads do not establish a dated chain to the ungraded OSS filing.",
           "Find signed identity and organizational affiliation; do not attribute an unlinked business career.",()),
    35927:("Henry A Patin","2nd Lt",U,"The padded comparison is empty. Other officer records under Patin and Patton do not establish the printed identity or earlier duty.",
           "Find signed commission and prior assignment from the original file.",()),
    35928:("Erwin M Patlak","Pfc",U,"The exact Army comparison is empty. A spelling variant without a compatible field and period does not establish a prior branch or employer.",
           "Find the signed enlistment, earliest duty and work history.",()),
    35929:("John F Patoch Jr.","T-3",H,"The exact nonshared Army card records September 1942 reserve entry and an inspectors category. The inspected product, company and active-duty start are unknown.",
           "Find company records and dates of reserve activation and OSS entry.",()),
    35930:("Gustav G Paton","Caf-11",U,"The name and CAF-11 grade carry no identified earlier department; Patten and Patterson variants lack an independent bridge.",
           "Find signed civilian work history and first appointment.",()),
    35931:("Larissa Patrekeyeva","Pvt",PROB,"The distinctive name is compatible with a later Library of Congress research analyst. The later record does not identify this private with certainty or document her earlier work.",
           "Check original name spellings, military appointment, and independently dated civilian role.",("larissa",)),
    35932:("Flay R Patrick","2nd Lt",U,"The padded Army comparison is empty. A rare forename alone does not resolve the wartime officer or transfer.",
           "Find the signed officer appointment and dated earlier work or unit.",()),
    35933:("Fred F Patrone",None,H,"The exact nonshared Army record dates March 1942 entry and a secondary-school teachers/principals category. It does not establish a named school, nor when the person joined COI or OSS.",
           "Find an exact school appointment and predecessor service record.",()),
    35934:("Paul Patsoros","Pfc",H,"The exact nonshared Army card dates February 1943 and cooks outside private households. It does not identify a restaurant, commercial kitchen or institutional employer.",
           "Identify the workplace and first Army and OSS orders.",()),
    PISES:("Pises Pattaborgse","2nd Lt",H,"Cornell sources identify its engineering graduate and the Free Thai officer Pises Pattabongse; the 1938 alumni report adds a named association role. Neither the association nor Cornell is identified as a paid employer.",
          "Find any dated civilian role after graduation and the exact Free Thai/OSS appointment sequence; preserve the printed spelling.",("cornell-1938","cornell-1945","cornell-index")),
    35936:("Paul B Pattee","Cpl",H,"The exact nonshared Army record dates May 1942 and the photographers category. No studio or employer is named; timing relative to COI or OSS is unverified.",
           "Find contemporary photo credits and first personnel orders before assigning a studio or wartime specialty.",()),
    35937:("Carl E Patten","Sgt",U,"The exact Army comparison is empty. Similar names and grades do not identify earlier military or civilian work.",
           "Obtain signed enlistment, full name and predecessor assignment.",()),
}
M="name_agrees"
MATCHES={
    35846:(M,"040942","170","enlistment"),35903:(M,"300742","558","enlistment"),
    35906:(M,"111242","699","enlistment"),35912:(M,"250643","485","enlistment"),
    35913:(M,"091242","105","enlisted_reserve_corps"),35915:("name_conflict","011241","530","enlistment"),
    35917:(M,"220842","134","enlistment"),35920:(M,"221042","788","enlistment"),
    35925:(M,"121242","069","enlisted_reserve_corps"),35929:(M,"180942","776","enlisted_reserve_corps"),
    35933:(M,"160342","031","enlistment"),35934:(M,"230243","226","enlistment"),
    35936:(M,"190542","056","enlistment"),
}
PADDED={35905,35910,OFFICER,35924,35927,35932}
EMPTY=PADDED|{CORPORAL,35928,35937}
NOTES={35846:"Refer to",35912:"Extracte"}
OCCUPATIONS={
    35846:("Sales clerks",171),35903:("Meatcutters outside slaughtering and packing houses",174),
    35906:("Electrical machinery and accessories manufacturing",174),35912:("Welders and flame cutters",174),
    35913:("General-office clerks",171),35917:("Shipping and receiving clerks",171),
    35920:("Warehousing, storekeeping and materials handling",175),
    35925:("Semiprofessional occupations not elsewhere classified",171),
    35929:("Inspectors not elsewhere classified",175),35933:("Secondary-school teachers and principals",171),
    35934:("Cooks outside private households",172),35936:("Photographers",171),
}
STATUS={PASSANESI:"completed",PISES:"completed",OFFICER:"verified_employer_found",35915:CS}


def validate(db,archive):
    rows=list(db.execute("""SELECT source_page*100+source_row_number,rank_raw,archive_location,notes_raw
                            FROM source_records WHERE box_number=?""",(BOX,)))
    if len(rows)!=37 or {r[0] for r in rows}!=CASES.keys() or any(
        r[1:]!=(CASES[r[0]][1],LOC,NOTES.get(r[0])) for r in rows
    ):
        raise ValueError("Recheck Box 588 coverage, printed grade, notes or routing.")
    for r1,r2 in ((21,22),(24,25)):
        counts=db.execute("""SELECT count(DISTINCT l.person_id),count(DISTINCT r.serial_number_normalized)
                             FROM source_records r JOIN person_source_links l USING(source_record_id)
                             WHERE r.source_page=359 AND r.source_row_number IN (?,?)""",(r1,r2)).fetchone()
        if counts!=(2,2):
            raise ValueError("Recheck possible duplicate routing and distinct protected fields.")
    items={r["page"]*100+r["row"]:r for r in compare(db,archive,358,359,True,True)["rows"]
           if r["page"]*100+r["row"] in CASES}
    if items.keys()!=MATCHES.keys()|EMPTY:
        raise ValueError("Recheck Box 588 comparison eligibility.")
    for k,r in items.items():
        cards=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
               for m in r["matches"]]
        if cards!=([MATCHES[k]] if k in MATCHES else []) or r["shared_identifier"] or (
            r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
        ):
            raise ValueError(f"Recheck Army comparison at {k}.")


def findings(k):
    if k==PISES:
        return [result("alliance","Siamese Students’ Alliance of America","Financial adviser and assistant secretary",
                       "professional_affiliation","high",B,"Named in the July 1938 issue for the next year; no precise term dates",
                       "documented_prewar","Cornell Alumni News named Pises Pattabongse as financial adviser and assistant secretary of the Siamese Students’ Alliance of America in 1938.",
                       "A contemporaneous student association office, not a payroll or military appointment. Cornell itself remains a separate student affiliation.",
                       ("cornell-1938",),("cornell-index","cornell-1945"))]
    if k==PATCH:
        return [result("506","506th Parachute Infantry Regiment","Headquarters Company commander, 1st Battalion",
                       "military_assignment","medium",A,"Documented on June 6, 1944; earlier and later posting dates not established",
                       "temporal_relation_uncertain","First U.S. Army General Orders No. 31 identify Captain Lloyd Edwin Patch as Headquarters Company commander of the 1st Battalion, 506th Parachute Infantry Regiment, in June 1944.",
                       "The order and participant papers support the dated Army assignment. No source here establishes the date of his initial OSS service or that this was immediately before it.",
                       ("valor",),("ohio",))]
    if k not in OCCUPATIONS:
        return []
    _,raw,code,layout=MATCHES[k]
    day=historical_entry_date(raw)
    title="Army Enlisted Reserve Corps entry" if layout=="enlisted_reserve_corps" else "U.S. Army enlistment"
    label,im=OCCUPATIONS[k]
    basis="temporal_relation_uncertain"
    return [
        result("army","U.S. Army",title,"military_assignment","medium",A,
               f"Recorded {day}; initial active duty, unit and OSS transition not established",basis,
               f"The matching Army card records {title.lower()} on {day}.",
               "The date alone does not identify the first unit, active-duty start, or date and direction of an OSS transfer.",
               ("army-data","tech"),("timeline",),start=day),
        result(None,None,label+" (Army civilian category)","unknown","medium",A,
               f"Recorded {day}; dates of actual civilian work unknown",basis,
               f"The Army record gives civilian category {code}: {label.lower()}.",
               "The group does not establish an employer, job duties, work dates, or a last civilian workplace.",
               ("army-data",f"code-{im}"),("tech",)),
    ]


def revise_paterni(bundle,prior,document_keys,p):
    affiliations=[a for a in prior["affiliations"] if a["key"].startswith("paterni-")]
    pid=affiliations[0]["person_id"]
    claims=[c for c in prior["claims"] if c["person_id"]==pid and c["key"] in {
        "identity-paul-paterni-b737","immediate-paul-paterni-army-b737",
        "last-civilian-paul-paterni-secret-service-b737","earlier-paul-paterni-veterans-administration-b737",
    }]
    for aff in affiliations:
        bundle["organizations"].append(next(o for o in prior["organizations"] if o["key"]==aff["organization_key"]))
        updated=dict(aff,identity_confidence=CONF)
        if aff["key"]=="paterni-army-b737":
            updated.update(role_title="Enlisted U.S. Army soldier",
                           date_precision="Army entry in February 1943; OSS assignment in September 1943",
                           research_notes="The wartime board report places his direct commission overseas, after the interval shown here. No earlier Army unit is named.")
        else:
            updated.update(relationship_type="employment",employer_name_status="named")
        if aff["key"]=="paterni-secret-service-b737":
            updated.update(end_date=None,pre_oss_temporal_basis="probable_immediate",
                           date_precision="Before Army entry in February 1943; exact employment end or leave date unknown",
                           research_notes="The catalogue reports 1942 permission to enlist, not that federal employment ended in 1942. The Secret Service is the last documented civilian employer before Army service.")
        bundle["affiliations"].append(updated)
    prior_sources={d["key"]:d for d in prior["sources"]}
    keys={s["source_key"] for c in claims for s in c["sources"]}
    bundle["sources"].extend(prior_sources[k] for k in sorted(keys) if k not in document_keys)
    for claim in claims:
        out=dict(claim,identity_match_assessment=MATCH_OFFICER,match_notes=MATCH_OFFICER)
        if claim["claim_type"]=="identity":
            out.update(claim_confidence="confirmed",
                       claim_text="The wartime report's officer reference identifies the first-lieutenant Paul J. Paterni filing; it does not resolve the separate corporal filing.",
                       evidence_paraphrase="The named officer account confirms his earlier enlisted status and the later direct commission overseas.")
        if claim["claim_type"]=="immediate_pre_oss_affiliation":
            out["temporal_assessment"]="The dated sequence explicitly links enlisted Army entry to OSS assignment. He was commissioned later overseas."
        if claim["claim_type"]=="last_civilian_pre_service":
            out["temporal_assessment"]="The Secret Service is the last civilian employer documented so far. Permission to enlist in 1942 is not a recorded date of leaving the Service."
        out["sources"]=claim["sources"]+[dict(source_key=p+"hoover",support_type="context_only" if
                             claim["claim_type"] in {"last_civilian_pre_service","other_pre_oss_affiliation"} else "supports")]
        bundle["claims"].append(out)


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    prior=json.loads(PRIOR.read_text(encoding="utf-8"))
    earlier=json.loads(EARLIER.read_text(encoding="utf-8"))
    carried={s["key"]:s for pack in (prior,earlier) for s in pack["sources"]}
    idx,army,tech,codes=official()
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    bundle=dict(bundle_version="b1324-box588-closeout-v1",reviewer="Before OSS: Box 588 documentary closeout",
                **{k:[] for k in fields})
    for page in (358,359):
        p=f"b1324-p{page}-"
        docs=[
            dict(index_doc(idx,p,page,46 if page==358 else 1,BOX),
                 locator=f"Printed p. {page}; Box 588; protected fields withheld"),
            dict(army,key=p+"army-data",locator="Pinned Army file; exact and comparison-only padded fields"),
            dict(tech,key=p+"tech",locator="Army card layout, dates and occupation categories"),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,"Formal OSS dates",A),
            *[dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                   locator=f"Army occupation classification, PDF image {im}") for im in ((171,) if page==358 else (171,172,174,175))],
        ]
        orgs=[existing_org(db,p+"army",ARMY_ID)]
        if page==359:
            docs += [
                dict(carried["hoover-paterni-b737"],key=p+"hoover",publication_record_date="1944-05-05",
                     locator="San Leucio session, section XI; Paul Paterni commission reference, Army entry and OSS assignment; protected field withheld"),
                source(p+"postal-1934",POSTAL1934,"Congressional Record: Senate executive confirmations", "United States Senate",
                       "U.S. Government Publishing Office","1934-02","Printed p. 2353; Felix Pasqualino, Wakefield; separate civilian candidate",A),
                source(p+"postal-1938",POSTAL1938,"Congressional Record: Senate executive nominations", "United States Senate",
                       "U.S. Government Publishing Office","1938-04-25","Printed p. 5726; Wakefield postmaster nomination; candidate only",A),
                source(p+"wakefield","https://omeka-s.noblenet.org/s/wakefield/item/18108",
                       "Testimonial dinner for Felix Pasqualino, February 21, 1934",None,"Lucius Beebe Memorial Library","1934-02-21",
                       "Photo item 18108 and catalog description naming postmaster; candidate only",B),
                source(p+"ohio",OHIO,"Cornelius Ryan WWII papers: Lloyd Edwin Patch","Lloyd Edwin Patch",
                       "Ohio University Libraries","1958","Box 009, Folder 39; participant correspondence and questionnaire; no OSS transfer date asserted",A),
                source(p+"cornell-1938",CORNELL,"Cornell Alumni News: Siamese Students’ Alliance of America",None,"Cornell University Library",
                       "1938-07","Vol. 40, no. 34, PDF image 15; named association officers",B),
                dict(index_doc(idx,p,page,25,BOX),key=p+"paterson-peer"),dict(index_doc(idx,p,page,24,BOX),key=p+"paterson-officer"),
                *[dict(carried[old],key=p+key) for old,key in (
                    ("nara-felix-pasqualino-b737","felix-oss"),("ct-passanesi-b737","state-passanesi"),
                    ("usmc-passanesi-b737","marines-passanesi"),("valor-lloyd-patch-b737","valor"),
                    ("trieste-paterni-b737","trieste"),("wapo-paterni-b737","wapo"),
                    ("cornell-alumni-news-pises-b738","cornell-1945"),("cornell-alumni-index-pises-b738","cornell-index"),
                    ("pivovarov-larissa-b738","larissa"),
                )],
            ]
            for key,name,kind,sector in (
                ("506","506th Parachute Infantry Regiment","military regiment","military"),
                ("alliance","Siamese Students’ Alliance of America","student association","academia_and_research"),
            ):
                oid=db.execute("SELECT organization_id FROM organizations WHERE canonical_name=?",(name,)).fetchone()
                orgs.append(existing_org(db,p+key,oid[0]) if oid else dict(
                    key=p+key,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,country="United States"))
        packed={}
        for k,(name,_,identity,match,follow,context) in CASES.items():
            if k//100!=page:
                continue
            old=STATUS.get(k,ARCHIVE)
            status=TEMPORAL if k in OCCUPATIONS or k==PATCH else old
            packed[k%100]=(name,BOX,old,2,identity,status,None,match,f"Box {BOX}, {LOC}: {follow}",
                           ("army-data",*context) if k in MATCHES or k in EMPTY else context,findings(k))
        part=assemble(db,started,completed,docs,orgs,packed,page=page,prefix=p,reviewer=bundle["reviewer"])
        for s in part["sources"]:
            old=next((d for d in carried.values() if d["stable_url"]==s["stable_url"]),None)
            s["access_date"]=old["access_date"] if old else DATE
        if page==359:
            revise_paterni(part,prior,{d["key"] for d in part["sources"]},p)
        for attempt in part["research_attempts"]:
            k=page*100+int(attempt["key"].rsplit("-",1)[-1])
            name,_,_,match,_,_=CASES[k]
            attempt.update(query_variant_type="box588_closeout",research_notes=match,rejection_reasons=match,
                           query_text=f"{name}: original grade and routing; eligible Army field comparison; cited archival and institutional chronology as applicable.")
        for update in part["person_updates"]:
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(update["person_id"],)).fetchone()
            update["archival_review_priority"]=priority
        for k in fields:
            bundle[k].extend(part[k])
    return bundle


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
