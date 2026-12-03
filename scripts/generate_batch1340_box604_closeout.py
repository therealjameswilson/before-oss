"""Review the 25 Box 604 filings, retaining both printed Pickus rows."""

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

DATE, BOX, LOC = "2026-12-03", 604, "230/86/38/05"
OUT = ROOT / f"research/evidence-box604-closeout_batch-1340_{DATE}.json"
PRIOR = ROOT / "research/evidence-page368-piazza-pickus-review_batch-756_2026-10-12.json"
ID, U, H, AM, PR = "needs_identity_review", "unresolved", "high_confidence", "ambiguous", "probable"
EMP, CONFLICT = "verified_employer_found", "conflicting_sources"
PIBERES, JOEL, PICCO, PICHON, PICINICH, PICKARD, PICKUP, PICKUS, PON, PIEK = (
    36827, 36829, 36833, 36835, 36836, 36839, 36845, 36846, 36901, 36903
)
M, X, E, R = "name_agrees", "name_conflict", "enlistment", "enlisted_reserve_corps"
MATCHES = {
    # Only ISO dates, match dispositions and Army form types. Protected
    # references and raw/unverified civilian codes are never retained here.
    JOEL: [(M,"1946-06-28",E)], 36832: [(M,"1943-05-14",E)],
    36834: [(M,"1943-04-26",E)], PICHON: [(M,"1942-03-07",E),(X,None,E)],
    PICINICH: [(M,"1942-08-05",E)], 36837: [], 36838: [], PICKARD: [],
    36842: [(M,"1942-12-31",E)], PICKUS: [(M,"1942-11-17",R)],
    PON: [(M,"1942-11-17",R)], PIEK: [(M,None,E)], 36904: [],
}
OCC = {
    36832: ("073","Wholesale managers",171),
    PICINICH: ("893","Occupations in fabrication of metal products, not elsewhere classified",174),
    36842: ("736","Chauffeurs and bus, taxi, truck or tractor drivers",174),
}
CASES = {
    PIBERES: ("Marius J. R. Piberes",None,ARCHIVE,2,PR,ARCHIVE,
        "A contemporary local newspaper names Marius Piberes in a veterans' post; a Library of Congress finding aid indexes a corresponding press file. Neither supplies the index initials or a wartime work history.",
        "Compare the signed enlistment and civilian appointment with the press collection; postwar veterans' work is not pre-OSS employment.",
        ("piberes-news","piberes-loc")),
    36828: ("Eugene O Picard","Pvt",ID,2,AM,ID,
        "The printed private's reference is not an eligible exact Army-card field and is not reconstructed from its notation. Namesake results do not supply the indexed middle initial together with service evidence.",
        "Recover the original identifier and signed civilian work history.",()),
    JOEL: ("Joel J Picard","T/5",ARCHIVE,2,H,ARCHIVE,
        "The exact Army record is dated June 1946, after OSS had been abolished. It does not establish his earlier entry, active service, or a pre-OSS occupation.",
        "Locate wartime appointment and prewar professional records before using any 1946 civilian field.",("timeline",)),
    36830: ("Lucian L Picard","Maj",ID,2,AM,ID,
        "Lucian and Lucien variants and the major grade do not supply a credible wartime identity match. Similar commercial names do not identify the officer.",
        "Recover branch, signed full name, prior assignment and civilian employment.",()),
    36831: ("Raymond N Picard","T/5",ID,2,AM,ID,
        "The technician grade and a spreadsheet-like protected field are not enough to select one Raymond Picard or restore the full reference.",
        "Obtain the original paperwork and compare against a signed record of prior service.",()),
    36832: ("George Piccardi",None,ARCHIVE,2,H,TEMPORAL,
        "The exact Army record supports May 1943 entry and a wholesale-management category. The Italian chemist Giorgio Piccardi is not independently linked to this American Army record or the OSS filing.",
        "Identify the wholesale firm and confirm the first posting and first OSS assignment.",("piccardi-other",)),
    PICCO: ("Constanzo Picco","Capt",ARCHIVE,2,AM,ID,
        "Italian accounts discuss an officer named Costanzo Picco in the Fourth Army and Resistance. The wartime account calls him a junior lieutenant, and a captain citation dates to 1952. Neither identifies him with the OSS captain filing.",
        "Recover the signed name and an Allied liaison or personnel record with independent identifiers before attaching the Italian career.",
        ("picco-history","picco-postwar")),
    36834: ("Edward Pichette","T/5",ARCHIVE,2,H,TEMPORAL,
        "The exact nonshared Army card dates April 1943 entry. A different Edward Pichette's service record does not match. Neither the code comparison nor the literal Also Fra note identifies an employer.",
        "Resolve the original note and the civilian occupation code before naming an employer or posting.",()),
    PICHON: ("Germain V Pichon",None,ARCHIVE,2,H,TEMPORAL,
        "The same-name Army record and matching protected reference support March 1942 entry. A second row on the same reference carries a different name and remains a rejected candidate. No civilian code is independently translated.",
        "Use the personnel jacket to check the raw collision and establish the specific civilian history and individual transfer.",()),
    PICINICH: ("Steve Picinich","Pvt",ARCHIVE,2,H,TEMPORAL,
        "The Army record agrees on exact name and protected reference. The Camp Hood newspaper names Steve Picinich in a September 1943 unit report; a separate OSS roster lists S. Picinich. The date of first OSS attachment is not documented.",
        "Obtain first duty and OSS transfer orders and the name of the metal-products workplace.",
        ("picinich-hood","picinich-roster")),
    36837: ("George Pick","Pvt",ID,2,AM,ID,
        "The exact eligible Army comparison is empty. Neither the given name nor the private's grade independently identifies one of the namesakes.",
        "Find a signed full name, first posting and civilian employer.",()),
    36838: ("Robert G Pick","1st Lt",ID,2,AM,ID,
        "A padded comparison lead is empty, and the middle initial plus lieutenant grade do not select one wartime namesake.",
        "Find commissioning and assignment orders and the employment history.",()),
    PICKARD: ("Lawrence Pickard","2d Lt",EMP,2,H,EMP,
        "The 1946 trade press explicitly names the Yonkers Herald-Statesman before Army entry. The obituary independently agrees on Yonkers, journalism and the 82nd Airborne. The 1946 item places WOR after release; neither source puts the 82nd immediately before OSS.",
        "Retain the earlier newspaper employer without an inferred title; obtain entry and transfer orders for the 82nd and OSS.",
        ("pickard-press","pickard-obit")),
    36840: ("Naomi Pickerel",None,ARCHIVE,2,U,ARCHIVE,
        "Searches of the distinct Pickerel, Pickerell and Pickeral spellings produce uncorroborated candidates, including later records, without a signed wartime or employing-office link.",
        "Find a full identity and signed pre-appointment employment statement.",()),
    36841: ("Adrian Pickering",None,ID,2,AM,ID,
        "No same-name row is independently indexed in Box 313; the cross-reference is not an identity confirmation. Later military and professional namesakes do not establish a WWII career.",
        "Check the original cross-reference in Boxes 604 and 313 and obtain a signed service record.",()),
    36842: ("Arthur A Pickett","Cpl",ARCHIVE,4,H,TEMPORAL,
        "The exact nonshared Army record dates December 1942 entry and a civilian driving category. The card does not name the employing company; a similar burial name does not supply a new work history.",
        "Check employer and first military posting in the personnel file.",()),
    36843: ("India Pickett","CAF-7",ID,2,AM,ID,
        "A family biography supplies a namesake but no signed CAF-7 appointment. The Box 601 reference is printed without an independently identifiable same-name row there.",
        "Trace the original cross-reference, signed full name and pre-OSS employer in Boxes 604 and 601.",
        ()),
    36844: ("William F Pickles","Capt",ID,2,AM,ID,
        "Potential Army namesakes have different initials or no confirmed grade and wartime identifier. The printed officer reference is not a confirmed crosswalk.",
        "Check the signed name, commissioning branch and earlier posting and workplace.",()),
    PICKUP: ("Lydia I Pickup","CAF-5",ID,2,PR,ID,
        "The Louisiana Engineer's interview and Society of Women Engineers history agree on early secretarial work and wartime WAVES service. The scholarship and veterans memorial carry the exact initial. No dated appointment ties the military biography directly to the OSS civilian-grade filing.",
        "Locate the OSS civilian appointment and compare it with the Navy muster. Do not place postwar Boeing or university education before OSS.",
        ("pickup-insurance","pickup-waves","pickup-swe","pickup-memorial")),
    PICKUS: ("Sidney R Pickus","Pfc",ARCHIVE,2,H,TEMPORAL,
        "Both printed filings share name, grade, location and protected field and link to one existing entity. The exact Army record dates November 1942 reserve entry, not activation or an employer. Later same-name records do not establish early work.",
        "Review both Box 604 index references and find the civilian work statement, activation record and first OSS orders.",
        ("pickus-continuation",)),
    36902: ("George L Piday",None,ARCHIVE,1,U,ARCHIVE,
        "The uncommon spelling and middle initial do not resolve OCR hits or similar names in the newspaper indexes. No signed historical appointment was identified.",
        "Retrieve original name spelling and a signed employment or service history.",()),
    PIEK: ("Edward J Piekanski","M/Sgt",CONFLICT,1,PR,CONFLICT,
        "The Army card agrees with Piekanski, but Box 605 also prints Edward J Pikanski on the same protected field. The spelling and file differences are unresolved; neither is silently merged and no work history is attributed on this evidence.",
        "Compare signed documents in Boxes 604 and 605 before any employment or early duty is attributed.",("pikanski-other",)),
    36904: ("Frank W Piekarczyk","Pfc",ID,1,AM,ID,
        "The exact Army comparison is empty. Same-name or similar-name burial material does not supply the corroborating Army or OSS identifiers needed for an employer.",
        "Check the underlying military identity and prior employer.",()),
    36905: ("Rosemond M Pielke","CAF-4",ARCHIVE,1,U,ARCHIVE,
        "A later record suggests a possible alternate surname, not a signed wartime appointment or documented employer. The CAF-4 grade does not establish a specific occupation.",
        "Verify full name and record of employment immediately before federal appointment.",()),
}


def validate(db, archive):
    rows = {100*r[0]+r[1]:tuple(r[2:]) for r in db.execute(
        "SELECT source_page,source_row_number,rank_raw,notes_raw,archive_location FROM source_records WHERE box_number=?",(BOX,))}
    notes = {36834:"Also Fra",36841:"Also 313",36843:"Also 601"}
    expected = {k:(d[1],notes.get(k),LOC) for k,d in CASES.items()}
    expected[PON] = expected[PICKUS]
    if rows != expected:
        raise ValueError("Recheck the printed Box 604 boundary, notes and rank.")
    hits = {100*r["page"]+r["row"]:r for r in compare(db,archive,368,369,True,True)["rows"]
            if 100*r["page"]+r["row"] in rows}
    if hits.keys() != MATCHES.keys():
        raise ValueError("Recheck the Army comparison scope.")
    for k,row in hits.items():
        cards = [(m["name_alignment"],
                  historical_entry_date(m["army_entry_date_code"]) if k!=PIEK and m["name_alignment"]==M else None,
                  m["private_card_context"]["layout"]) for m in row["matches"]]
        basis = "seven_digit_zero_padded_lead" if k in {36838,PICKARD} else "exact_eight_digit"
        if cards != MATCHES[k] or row["shared_identifier"] != (k==PIEK) or row["comparison_basis"] != basis:
            raise ValueError(f"Recheck the Army comparison at {k}.")
        if k in OCC and row["matches"][0]["civilian_occupation_code"] != OCC[k][0]:
            raise ValueError(f"Recheck the verified occupation classification at {k}.")
    ids = db.execute("""SELECT s.display_name, l.person_id, s.source_page, s.source_row_number
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        WHERE (s.box_number=604 AND s.last_name_raw='Pickus') OR
              (s.source_page=369 AND s.last_name_raw IN ('Piekanski','Pikanski'))
        ORDER BY s.source_page,s.source_row_number""").fetchall()
    if len(ids)!=4 or ids[0][1]!=ids[1][1] or ids[2][1]==ids[3][1] or ids[3][0]!="Edward J Pikanski":
        raise ValueError("Recheck the accepted Pickus link and unresolved Piekanski/Pikanski split.")
    return (ids[3][2],ids[3][3])


def roles(k):
    if k == PICKUP:
        return [
            result(None,None,"Insurance firm secretary (identity candidate)","employment","medium",C,
                "Reported after high school in 1939 and before December 1942 Navy entry; exact dates unknown","documented_prewar",
                "The Louisiana Engineer describes early secretarial work at an insurance firm; SWE places her work as a secretary before wartime Navy entry.",
                "Neither source names the firm or documents the exact start or end. The link to the OSS filing is probable, not established.",
                ("pickup-insurance","pickup-waves"),("pickup-swe",),field="unnamed"),
            result("navy","U.S. Navy Women Accepted for Volunteer Emergency Service","WAVES enlistment (identity candidate)",
                "military_assignment","medium",B,
                "Reported December 1942 entry; relationship to first OSS appointment unknown","temporal_relation_uncertain",
                "The Society of Women Engineers reports her December 1942 WAVES enlistment; the trade interview corroborates wartime WAVES service.",
                "A dated service entry does not show when or whether the later biographical subject held the specific OSS civilian appointment.",
                ("pickup-waves",),("pickup-insurance","pickup-memorial"),start="1942-12"),
        ]
    if k not in MATCHES or not MATCHES[k] or k in {JOEL,PIEK,PON}:
        return []
    _,day,layout = MATCHES[k][0]
    title = "Enlisted Reserve Corps entry" if layout == R else "U.S. Army enlistment"
    out = [result("army","U.S. Army",title,"military_assignment","medium",A,
            f"Entry recorded {day}; first OSS appointment unknown","temporal_relation_uncertain",
            f"The matched Army record dates {title} to {day}.",
            "Reserve enrolment does not establish active duty or the order of assignments." if layout == R else
            "The dated Army card does not establish the first unit or Army-to-OSS sequence.",
            ("army-data","tech"),("timeline",),start=day)]
    if k in OCC:
        code,label,img = OCC[k]
        out.append(result(None,None,label+" (Army civilian category)","unknown","medium",A,
            f"Recorded {day}; civilian job dates unknown","temporal_relation_uncertain",
            f"The Army card uses civilian category {code}: {label.lower()}.",
            "The code names an occupation group, not the employer or exact workplace.",
            ("army-data",f"code-{img}"),("tech",)))
    if k == PICINICH:
        out.append(result("camp","662nd Battalion, Camp Hood","Army battalion member",
            "military_assignment","medium",C,"Reported September 30, 1943; assignment dates unknown",
            "temporal_relation_uncertain",
            "The September 1943 Camp Hood newspaper names Steve Picinich in its 662nd Battalion coverage.",
            "The report notes his selection for Army Intelligence School, not attendance. The OSS roster does not give his initial transfer date.",
            ("picinich-hood",),("army-data","picinich-roster"),location=(None,"Texas","United States")))
    return out


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Completion must follow review start.")
    db.execute("PRAGMA temp_store=MEMORY")
    cross_page,cross_row = validate(db,archive)
    idx,army,tech,codes = official()
    prior = {s["key"]:s for s in json.loads(PRIOR.read_text(encoding="utf-8"))["sources"]}
    bundle = {k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    reviewer = "Before OSS: Box 604 documentary review"
    for page,first,last in ((368,27,46),(369,1,5)):
        p = f"b1340-p{page}-"
        docs = [
            dict(index_doc(idx,p,page,first,BOX),
                 locator=f"Printed p. {page}, rows {first}–{last}; location {LOC}; protected fields withheld"),
            dict(army,key=p+"army-data",locator="Exact and comparison-only padded protected-field review; protected values withheld"),
            dict(tech,key=p+"tech",locator="Wartime Army enrolment and reserve field layouts"),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,
                   "Establishment and abolition of OSS",A),
            *[dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                   locator=f"Army civilian occupation classification, PDF image {im}")
              for im in sorted({v[2] for k,v in OCC.items() if k//100==page})],
        ]
        orgs = [existing_org(db,p+"army",ARMY_ID)] if page==368 else []
        if page==368:
            docs.extend([
                dict(index_doc(idx,p,369,1,BOX),key=p+"pickus-continuation"),
                source(p+"piberes-loc","https://tile.loc.gov/storage-services/service/gdc/gdcfindingaidpdfs/pp021034/pp021034.pdf#page=1355",
                       "New York World-Telegram and the Sun Newspaper Photograph Collection: Biographical File, M to Z",
                       "Library of Congress, Prints and Photographs Division","Library of Congress",None,
                       "PDF image 1355; Piberes, Marius—V.F.W., finding-aid entry only",B),
                source(p+"piberes-news","https://www.digifind-it.com/Redbank/data/newspapers/register/reg-1878-1969/1966/1966-11-09.pdf#page=12",
                       "Red Bank Register: local veterans’ post officers",None,"Red Bank Register / local newspaper archive","1966-11-09",
                       "PDF image 12; names Piberes in the local veterans' post, long after OSS",C),
                source(p+"piccardi-other","https://www.treccani.it/enciclopedia/giorgio-piccardi_(Dizionario-Biografico)/",
                       "Piccardi, Giorgio",None,"Dizionario Biografico degli Italiani / Treccani",None,
                       "Context of an Italian chemist's career; not linked to the Army card for George Piccardi",C),
                source(p+"picco-history","https://mvr.asso.fr/formations-giustizia-e-liberta-du-cuneese/",
                       "Formations Giustizia e Libertà du Cuneese",None,"Mémoire Vive de la Résistance",None,
                       "May 1944 encounter section, Italian liaison context; does not link OSS file",C),
                source(p+"picco-postwar","https://www.alpinivenezia.it/sezione/Pubblicazioni/Il%20Mulo%2039.pdf#page=11",
                       "Il Mulo, no. 39: 60° di costituzione della Brigata Alpina Taurinense",
                       "Associazione Nazionale Alpini, Sezione di Venezia","Il Mulo","2012",
                       "PDF image 11; captain grade belongs to the July 1952 account",C),
                source(p+"picinich-hood","https://tankdestroyer.net/images/stories/ArticlePDFs2/CHP_Issue_28_Vol._1_9-30-43.pdf#page=1",
                       "Camp Hood Panther, vol. 1, no. 28",None,"Camp Hood Panther / digitized at TankDestroyer.net","1943-09-30",
                       "PDF image 1, unit news: 662nd Battalion and intelligence-school selection",C),
                source(p+"picinich-roster","https://ossog.info/personnel.html","Office of Strategic Services Operational Groups roster",
                       None,"Office of Strategic Services Operational Groups historical project",None,
                       "French Operational Group section; S. Picinich roster entry, identity context only",C),
                dict(prior["broadcasting-pickard-b756"],key=p+"pickard-press",
                     stable_url="https://www.worldradiohistory.com/Archive-BC/BC-1946/1946-02-25-BC.pdf#page=68"),
                dict(prior["pickard-obituary-b756"],key=p+"pickard-obit"),
                source(p+"pickup-insurance","https://lef.les-state.org/wp-content/uploads/2026/08/1965.pdf#page=26",
                       "From Secretary To Engineer",None,"The Louisiana Engineer / Louisiana Engineering Foundation","1965",
                       "PDF image 26; interview and career profile, early insurance work and wartime Navy service",C),
                source(p+"pickup-waves","https://alltogether.swe.org/2025/07/sisters-in-service-swe-presidents-in-the-military/",
                       "Sisters in Service: SWE Presidents in the Military",None,"Society of Women Engineers","2025-07",
                       "Lydia Pickup section; secretarial occupation after high school and dates of WWII Navy service",B),
                source(p+"pickup-swe","https://swe.org/scholarships/lydia-i-pickup-memorial-scholarship-est-2000/",
                       "Lydia I. Pickup Memorial Scholarship",None,"Society of Women Engineers",None,
                       "Full initial of the late SWE president; identity context only",B),
                source(p+"pickup-memorial",
                       "https://cdnsm5-hosted.civiclive.com/UserFiles/Servers/Server_7922657/File/City%20Hall/Community%20Services/Parks/Veterans%20Memorial%20Park/Veterans%20Park%20Tile%20List%20Brochure%2023.pdf#page=24",
                       "Veterans Memorial Park: Engraved Tiles List",None,"City of Auburn, Washington",None,
                       "PDF image 24; entry for Lydia I. Pickup; later commemoration only",B),
            ])
            orgs.extend([
                dict(key=p+"navy",canonical_name="WAVES (United States Naval Reserve)",
                     historical_name="Women Accepted for Volunteer Emergency Service",organization_type="Naval Reserve program",
                     sector="military",country="United States",normalization_notes="Historical wartime Navy program, not a civilian employer."),
                dict(key=p+"camp",canonical_name="662nd Tank Destroyer Battalion",
                     historical_name="662nd Bn.",organization_type="Army battalion",sector="military",country="United States",
                     normalization_notes="Camp Hood wartime reporting; camp is the geographic posting, not an employing company."),
            ])
        else:
            docs.append(dict(index_doc(idx,p,cross_page,cross_row,605),key=p+"pikanski-other"))
        cases = {}
        for k,(name,_,old,n,identity,status,match,follow,context) in CASES.items():
            if k//100!=page:
                continue
            cases[k%100] = (name,BOX,old,n,identity,status,None,match,f"Box {BOX}, {LOC}: {follow}",
                            context+(("army-data",) if k in MATCHES else ()),roles(k))
        part = assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer=reviewer)
        for d in part["sources"]:
            d["access_date"] = DATE
        for att in part["research_attempts"]:
            k = 100*page+int(att["key"].rsplit("-",1)[-1])
            name,_,_,_,_,_,match,_,_ = CASES[k]
            att.update(query_variant_type="box604_documentary_review",research_notes=match,rejection_reasons=match,
                       query_text=f"{name}: review printed index, applicable Army fields, name variants and dated earlier work or service.")
        for row in part["person_updates"]:
            row["archival_review_priority"] = db.execute(
                "SELECT archival_review_priority FROM person_entities WHERE person_id=?",(row["person_id"],)).fetchone()[0]
        for key in bundle:
            bundle[key].extend(part[key])
    return dict(bundle_version="b1340-box604-closeout-v1",reviewer=reviewer,**bundle)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args = cli.parse_args()
    # The previous checkpoint may still have committed changes in the WAL.
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        payload = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(payload)
    OUT.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
