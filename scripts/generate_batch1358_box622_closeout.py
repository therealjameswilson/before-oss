"""Review the 23 Box 622 filings, keeping reserve records and disputed identities distinct."""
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

DATE, BOX, LOC = "2026-12-05", 622, "230/86/38/07"
PREFIX = "b1358-box622-"
OUT = ROOT / f"research/evidence-box622-closeout_batch-1358_{DATE}.json"
OLD = ROOT / "research/evidence-page378-prochnow-prosnak-review_batch-777_2026-10-13.json"
REVIEWER = "Before OSS: Box 622 documentary review"
U, H, P = "unresolved", "high_confidence", "probable"
EARLY, UNCERTAIN = "documented_prewar", "temporal_relation_uncertain"
OCC, EMP = "occupation_only_found", "documented_prewar_employer_found"
PROCTOR, PROFANT, PROHL, PROPES, PROROK, FRENCH, PROSER, PROSNIK = 37825,37833,37835,37841,37843,37844,37845,37901
NOTES = {PROHL:"Also 327",FRENCH:"French"}
STANDARD, ERC = "enlistment","enlisted_reserve_corps"
# Comparison-only controls include the one post-dissolution card. It generates no affiliation.
ARMY = {
    PROCTOR:("070844","1944-08-07","513","Skilled occupations in manufacture of miscellaneous products",174,STANDARD),
    37831:("240243","1943-02-24","992","Students",304,STANDARD),
    37834:("170443","1943-04-17","170","Sales clerks",171,STANDARD),
    PROHL:("311042","1942-10-31","776","Semiskilled inspectors, not elsewhere classified",175,ERC),
    37836:("281142","1942-11-28","678","Semiskilled machine-shop and related occupations, not elsewhere classified",174,STANDARD),
    PROPES:("071145",None,"499",None,None,STANDARD),
    37842:("290444","1944-04-29","736","Semiskilled chauffeurs and bus, taxi, truck and tractor drivers",174,STANDARD),
    PROROK:("071242","1942-12-07","126","Paymasters, payroll clerks and timekeepers",171,ERC),
    PROSNIK:("100643","1943-06-10","097","Managers and officials, not elsewhere classified",171,STANDARD),
}
STATUS = {r:TEMPORAL for r in ARMY if r!=PROPES} | {PROFANT:EMP,PROSER:EMP}
ID = dict.fromkeys((*ARMY,PROFANT),H) | {PROSER:P}
CONTEXT = {PROFANT:("eischen","esch","schifflange","belgian-roster","oss-labor","oss-march"),PROPES:("army-data","dissolution"),FRENCH:("shd",),
           PROSER:("heinl","radio-guide","paley")}

CASES = {
    PROCTOR:("Albert M Proctor","August 1944 Army manufacturing",
        "The unique exact Army match records August 1944 entry and a miscellaneous-manufacturing category. There is no named factory or dated transfer in the card.",
        "Find the signed civilian employment history and first individual OSS order."),
    37826:("Gifford M Proctor","CAF-9 war 1940 civilian occupation",
        "No reviewed source tied a named prior employer or dated civilian appointment to this CAF-9 filing.",
        "Find the signed name, employing office and effective appointment before accepting a directory match."),
    37827:("Harrison H Proctor","wartime civilian occupation 1940",
        "The unnumbered index row and namesake search leads do not establish a match to an independently dated prewar career.",
        "Check the signed middle name and original wartime record; distinguish earlier and later generations."),
    37828:("Henry H Proctor","lieutenant junior grade Navy WW2 occupation",
        "The printed Navy-style grade is not enough to connect a general naval namesake or a prior civilian employer to the OSS filing.",
        "Request the first dated commission and transfer, then compare branch rosters with the signed identity."),
    37829:("Julia M Proctor","CAF-3 1940 civilian Washington occupation",
        "No corroborating appointment, locality or prior employer was found. Adjacent Proctor filings do not establish a family or occupational link.",
        "Find the signed identity and pre-appointment history independently of the adjacent rows."),
    37830:("Kathryn R Proctor","CAF-7 Katherine 1940 occupation",
        "Matching names and a grade alone do not connect a prior job to this filing; spelling alternates remain search leads.",
        "Find the full name, prior work statement and wartime appointment before choosing between namesakes."),
    37831:("Lewis J Proctor","Lewis J Proctor Jr 1943 student Army",
        "The matched Army card agrees on the core name and adds Jr. It records students as the civilian category; school, degree and individual OSS date are unstated.",
        "Identify any school, dates of study and first OSS order. Do not assign an unnamed employer from student status."),
    37832:("Diana R Proddow","wartime civil service CAF-4",
        "Exact and core-name searches did not yield an independently corroborated earlier workplace or linked wartime appointment.",
        "Consult the original for the complete signed name, location and dates of prior work."),
    PROFANT:("Wenzel Profant","Esch Florence sculpture ALWERAJE wartime",
        "Linda Eischen describes independent private commissions from age seventeen, study in Esch and Florence, and further manual trades. The municipal accounts match the artist and resistance worker; the Belgian brigade roster names Wenzel Profant and the declassified OSS Labor Division history identifies him as a Belgian Army second lieutenant. Eischen separately reports British Army training. Neither gives the dates or formal relationships needed to reconcile those descriptions before OSS.",
        "Compare original orders and wartime service files to distinguish British training, Belgian service and the first OSS posting."),
    37834:("Charles E Proffitt","Army April 1943 sales clerk earlier work",
        "The matched Army record supplies an April 1943 entry and the sales clerks category. No shop or sales employer is named.",
        "Find the pre-Army shop or employer and a dated OSS transfer."),
    PROHL:("Arthur J Prohl","Arthur J Prohl Jr Army Reserve 1942 inspector",
        "The exact Army comparison agrees on the core name, with Jr. in the bulk record. The date is from an Enlisted Reserve Corps card, not verified active duty. The 39 printed Box 327 rows contain no Prohl match; this does not show the referenced archival jacket is absent.",
        "Request the referenced Box 327 file and active-duty orders; identify the workplace and kind of inspection."),
    37836:("Robert F Prokop","Army November 1942 machine shop prior employer",
        "The exact Army match records November 1942 entry and a broad machine-shop category rather than a named plant or specific duties.",
        "Check the signed employment history and any intervening duty before the first OSS posting."),
    37837:("Marie L Proksch","civil service CAF-2 wartime 1940",
        "Neither the printed grade nor similarly named people link an earlier job to this filing.",
        "Source the full signed name and civilian appointment. Do not infer a relationship with the adjacent Proksch filing."),
    37838:("William E Proksch","civil service CAF-2 wartime 1940",
        "No distinct employment or dated service bridge beyond the indexed name and grade was located.",
        "Identify the signed name and prior employment independently of Marie Proksch."),
    37839:("Louis Prom","wartime French alternate Prom occupation",
        "The short given and family names did not provide a supported employment or wartime identity from reviewed results. An assumed Francophone nationality is not an identifier.",
        "Obtain the signed form of the name and dates and locations from the original file."),
    37840:("Dales S Proper","first lieutenant wartime 1940",
        "The commissioned grade does not make a same-surname source a match; no accepted dated earlier occupation or military appointment was located.",
        "Locate the original officer orders, exact signed name, and any documented pre-service career."),
    PROPES:("Buster R Propes","November 1945 Army earlier OSS",
        "The unique exact match is an Army card of November 1945, after OSS dissolution. It does not establish an earlier Army assignment or pre-OSS civilian occupation.",
        "Read the original wartime jacket and earlier dated documents; do not carry the late Army category backward."),
    37842:("Sherman C Propes","April 1944 Army driver civilian employer",
        "The exact card records an April 1944 Army entry and a driving category covering several vehicle types. Neither an employer nor relation to nearby Propes is established.",
        "Identify the prior civilian employer and first transfer using original documents."),
    PROROK:("Edward S Prorok","staff sergeant reserve payroll 1942",
        "The nonshared exact Army match is for the staff-sergeant filing only. The December 1942 date is on an Enlisted Reserve Corps card; the civilian payroll group does not supply a workplace.",
        "Find dated active service and OSS transfer orders and compare original papers without merging the first-lieutenant filing."),
    FRENCH:("Edward S Prorok","French first lieutenant Edouard Prorok resistance",
        "The printed French note and a different protected field distinguish this filing from the adjacent staff-sergeant row. A French network inventory discovery did not supply a verified person-level identification. No Army findings are transferred between the rows.",
        "Compare signed officer orders and original jackets. Verify what French denotes without inferring nationality or a named unit."),
    PROSER:("Leopold Proser","BBC WBAL 1932 1933 Columbia Workshop 1936",
        "Contemporary coverage puts the same broadcaster in WBAL productions in 1932 and 1933. The 1932 item names three station staff members and does not include Proser among them. Neither the broadcasting evidence nor the CBS writing credit independently bridges the radio career to OSS.",
        "Find original OSS file evidence before upgrading the probable match; look for an actual contract rather than equating cast credits with station employment."),
    37846:("Catherine L Prosnak","CAF-2 WWII Catherine Prosnik alternate",
        "No checked variant supplies a corroborated civilian appointment or named earlier employer. The nearby Prosnik spelling does not identify a connection.",
        "Check full signed name and personnel chronology rather than borrowing details from a similarly spelled filing."),
    PROSNIK:("George P Prosnik","June 1943 Army management occupation",
        "The exact Army match dates the intake to June 1943 and gives a broadly coded managerial category. No industry, employer or dated OSS transition is given.",
        "Find the prior employer and actual role and posting in the original service and civilian records."),
}


def check_scope(db, archive):
    rows=db.execute("""SELECT source_page*100+source_row_number,display_name,archive_location,notes_raw
                        FROM source_records WHERE box_number=? ORDER BY 1""",(BOX,)).fetchall()
    if rows!=[(r,x[0],LOC,NOTES.get(r)) for r,x in CASES.items()] or len(rows)!=23:
        raise ValueError("Box 622 printed scope or notes changed.")
    matches={m["page"]*100+m["row"]:m for m in compare(db,archive,378,379,True,True)["rows"]
             if m["page"]*100+m["row"] in CASES}
    if set(matches)!=set(ARMY):
        raise ValueError("Box 622 protected Army comparison coverage changed.")
    for r,m in matches.items():
        if (m["comparison_basis"],m["shared_identifier"])!=("exact_eight_digit",False):
            raise ValueError(f"Review match basis at {r}.")
        _,_,code,_,_,layout=ARMY[r]
        if [(v["name_alignment"],v["army_entry_date_code"],v["civilian_occupation_code"],
             v["private_card_context"]["layout"]) for v in m["matches"]]!=[
                 ("name_agrees",ARMY[r][0],code,layout)]:
            raise ValueError(f"Review Army fields at {r}.")
    reference=db.execute("SELECT count(*),sum(lower(last_name)='prohl') FROM source_records WHERE box_number=327").fetchone()
    if reference!=(39,0):
        raise ValueError("Recheck the Box 327 cross-reference.")
    check=db.execute("""SELECT count(DISTINCT p.person_id), count(DISTINCT s.serial_number_normalized),
                        count(DISTINCT p.possible_duplicate_group) FROM source_records s
                        JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
                        WHERE s.source_page=378 AND s.source_row_number IN (43,44)""").fetchone()
    if check!=(2,2,1):
        raise ValueError("Recheck the distinct Prorok filings.")


def roles(r):
    if r in ARMY and r!=PROPES:
        _,day,code,label,img,layout=ARMY[r]
        reserve=layout==ERC
        title="Enlisted Reserve Corps record" if reserve else "U.S. Army enlistment"
        timing=("A reserve-card date does not establish active-duty activation or an OSS transfer."
                 if reserve else "No individual first OSS orders or intervening posting are established.")
        return [
            result("army","Enlisted Reserve Corps, U.S. Army" if reserve else "U.S. Army",title,
                   "military_assignment","medium",A,"Day on Army card",UNCERTAIN,
                   f"The matched {'Enlisted Reserve Corps' if reserve else 'Army enlistment'} card is dated {day}.",
                   timing,("army-data","tech"),start=day),
            result(None,None,label+" (Army civilian category)","student" if code=="992" else "unknown","medium",A,
                   "Recorded at Army intake; dates of civilian activity unknown",UNCERTAIN,
                   f"The matched Army card records civilian occupation category {code}: {label}.",
                   "No school, employer, specific duties or sequence to OSS can be inferred from the code.",
                   ("army-data",f"code-{img}"),("tech",)),
        ]
    if r==PROFANT:
        return [
            result(None,None,"Independent commissioned sculptor","self_employment","high",B,
                   "Reported to have begun at age seventeen; precise dates and duration unknown",EARLY,
                   "Eischen reports that Profant began working independently as a sculptor at seventeen and made commissioned reliefs and sculptures for private clients.",
                   "The Esch city hall work independently confirms his prewar artistic practice, not a municipal employment contract or that every commission was self-employment.",
                   ("eischen",),("esch",),location=(None,None,"Luxembourg")),
            result("esch-school","École des Arts et Métiers à Esch-sur-Alzette","Art student","student","medium",B,
                   "Earlier studies before Florence; no exact dates stated",EARLY,
                   "Eischen describes Profant's studies at the arts and trades school in Esch-sur-Alzette.",
                   "This is education. No degree or employment by the school is asserted.",("eischen",),("esch",),
                   location=("Esch-sur-Alzette",None,"Luxembourg")),
            result("florence","Reggio Istituto d’Arte","Scholarship student in Bruno Innocenti’s workshop","student","medium",B,
                   "Before his return to Esch in the prewar period; dates unstated",EARLY,
                   "Eischen reports that Profant received a Luxembourg state scholarship and took classes in Bruno Innocenti's Florence workshop.",
                   "The institution's spelling follows the source; the award does not imply government or school employment.",
                   ("eischen",),location=("Florence",None,"Italy")),
            result(None,None,"House painting, cabinetmaking and plastering","unknown","medium",B,
                   "After return from Florence; before the wartime interruption, exact dates unknown",EARLY,
                   "Eischen names house painting, cabinetmaking and plastering as additional early trades he undertook after returning to Esch.",
                   "No firms or contract status are given. These trades do not establish his final civilian job.",("eischen",),
                   location=("Esch-sur-Alzette",None,"Luxembourg")),
            result("british","armée britannique","Reported British Army service and radio training","military_assignment","medium",B,
                   "Wartime; described before joining American forces, individual date of OSS affiliation unknown",UNCERTAIN,
                   "Eischen quotes an earlier account placing Profant with British Army parachutists and in radiotelegraphy training before he joined American troops in Normandy.",
                   "No specific British unit or direct handoff to OSS is established. The OSS history describes him as Belgian Army in a later wartime staff roster.",
                   ("eischen",),("schifflange","oss-labor"),
                   location=(None,None,"United Kingdom")),
            result("belgian","Belgian Army","Belgian Army second lieutenant listed with OSS","military_assignment","medium",A,
                   "Documented in the OSS wartime roster; start and relation to first OSS date unknown",UNCERTAIN,
                   "The declassified Labor Division history lists Second Lieutenant Wenzel Profant as Belgian Army on the Field Base C intelligence staff.",
                   "This is wartime identity and affiliation evidence, not proof of when he entered the Belgian Army or whether it preceded the British training described by Eischen.",
                   ("oss-labor",),("belgian-roster","eischen","oss-march")),
        ]
    if r==PROSER:
        return [result("wbal","WBAL","Radio performer in station productions","professional_affiliation","medium",C,
                       "Credited in January 1932 and July 1933 articles; no continuous dates stated",EARLY,
                       "Radio Guide and Heinl identify Leopold Proser as an actor in two WBAL drama productions.",
                       "The cast credits do not establish payroll employment. The identity link to the OSS index is still probable.",
                       ("radio-guide","heinl"),("paley",),location=("Baltimore","Maryland","United States"))]
    return []


def documents(db,page,prior):
    p=f"{PREFIX}{page}-"
    idx,army,tech,codes=official()
    docs=[dict(index_doc(idx,p,page,25 if page==378 else 1,BOX),
               locator="Printed p. 378, rows 25–46; protected fields withheld" if page==378 else "Printed p. 379, row 1")]
    docs.extend([dict(army,key=p+"army-data",locator=f"Box 622, printed index p. {page}; exact-field comparison, identifiers withheld"),
                 dict(tech,key=p+"tech",locator="Physical images 44–47; enlistment and E.R.C. card descriptions")])
    imgs={v[4] for r,v in ARMY.items() if r//100==page and v[4]}
    docs.extend(dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                     locator=f"Physical codebook image {img}") for img in sorted(imgs))
    orgs=[existing_org(db,p+"army",ARMY_ID)]
    if page==378:
        def doc(key,url,title,author,repo,date,locator,quality):
            docs.append(source(p+key,url,title,author,repo,date,locator,quality))
        doc("eischen","https://www.vdl.lu/sites/default/files/ons-stad/088_2008/_ausgabe_ons_stad_88-2008_1-72.pdf#page=69",
            "Wenzel Profant", "Linda Eischen","Ons Stad, Ville de Luxembourg / Musée National d’Histoire et d’Art",
            "2008-07","No. 88, printed p. 69; early studies, commercial commissions, trades and reported wartime service",B)
        doc("oss-labor","https://web.archive.org/web/20250220064148id_/https://www.cia.gov/readingroom/docs/OSS%20SECRET%20INTELLIGENCE%20W%5B16153971%5D.pdf#page=39",
            "OSS Secret Intelligence war history, vol. 6: Labor Division","Office of Strategic Services",
            "CIA historical records release",None,
            "C00026664, PDF image 39, printed p. 316 (Field Base C personnel); see also printed p. 297. Archived copy of the declassified CIA PDF.",A)
        docs[-1]["archival_identifier"]="C00026664; CIA release 2022-11-14; PDF image 39, printed p. 316"
        doc("oss-march","https://web.archive.org/web/20250220064148id_/https://www.cia.gov/readingroom/docs/OSS%20SECRET%20INTELLIGENCE%20W%5B16153971%5D.pdf#page=20",
            "OSS Secret Intelligence war history, vol. 6: Labor Division","Office of Strategic Services",
            "CIA historical records release",None,
            "C00026664, PDF image 20, printed p. 297; Luxembourg radio operator Profant with OSS in March 1945",A)
        docs[-1]["archival_identifier"]="C00026664; CIA release 2022-11-14; PDF image 20, printed p. 297"
        doc("belgian-roster","https://www.brigade-piron.be/noms_p_fr.html",
            "La Brigade Piron: Les Noms (P)",None,"Brigade Piron historical roster",None,
            "Profant, Wenzel entry; unit, dates and rank unstated; protected reference not reproduced",C)
        doc("radio-guide","https://www.otrr.org/FILES/Magz_pdf/Radio%20Guide/RG%20320130%20-%20Baltimore.pdf#page=5",
            "WBAL Begins First Drama Serial",None,"Radio Guide, Baltimore edition","1932-01-30",
            "Image 5, Sinister House cast and separate station staff list",C)
        doc("shd","https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf",
            "Dossiers des agents des réseaux des Forces françaises combattantes",None,"Service historique de la Défense",None,
            "GR 28 P 4 inventory discovery; not an accepted Edward S. Prorok link",A)
        doc("dissolution","https://www.archives.gov/research/guide-fed-records/groups/226.html",
            "Records of the Office of Strategic Services (OSS)",None,"National Archives and Records Administration",None,
            "Administrative history, effective dissolution 1 October 1945",A)
        aliases={"esch-profant-b777":"esch","schifflange-profant-b777":"schifflange",
                 "heinl-proser-b777":"heinl","paley-proser-b777":"paley"}
        docs.extend(dict(s,key=p+aliases[s["key"]]) for s in prior["sources"] if s["key"] in aliases)
        orgs.extend([
            existing_org(db,p+"british","004a75b5-41e2-5cdd-b1c8-2f1b65856680"),
            existing_org(db,p+"belgian","bc782921-6786-53ad-ac6d-c57f2b662af6"),
            dict(key=p+"esch-school",canonical_name="École des Arts et Métiers (Esch-sur-Alzette)",
                 historical_name="École des Arts et Métiers",organization_type="arts and trades school",
                 sector="academia_and_research",city="Esch-sur-Alzette",country="Luxembourg"),
            dict(key=p+"florence",canonical_name="Istituto d’Arte (Florence)",historical_name="Reggio Istituto d’Arte",
                 organization_type="art school",sector="academia_and_research",city="Florence",country="Italy",
                 normalization_notes="Historical phrasing follows Eischen's article. No present-day institutional identity or employer link is asserted."),
            dict(key=p+"wbal",canonical_name="WBAL (Baltimore radio station)",historical_name="WBAL",
                 organization_type="radio station",sector="journalism_and_media",city="Baltimore",
                 state_or_region="Maryland",country="United States",
                 normalization_notes="The 1930s broadcasting station, not an asserted link to a separately operated television employer."),
        ])
    return docs,orgs


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes research.")
    db.execute("PRAGMA temp_store=MEMORY")
    check_scope(db,archive)
    prior=json.loads(OLD.read_text(encoding="utf-8"))
    out={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    for page in (378,379):
        p=f"{PREFIX}{page}-"
        docs,orgs=documents(db,page,prior)
        rows={r%100:(name,BOX,OCC if r==PROFANT else EMP if r==PROSER else ARCHIVE,
                     5 if r==PROCTOR else 2 if r==PROSNIK else 3,ID.get(r,U),STATUS.get(r,ARCHIVE),None,note,
                     f"Box 622: {follow}",CONTEXT.get(r,()),roles(r))
              for r,(name,_,note,follow) in CASES.items() if r//100==page}
        b=assemble(db,started,completed,docs,orgs,rows,prefix=p,reviewer=REVIEWER,page=page)
        for d in b["sources"]:
            d["access_date"]=DATE
        for a in b["research_attempts"]:
            r=page*100+int(a["key"].rsplit("-",1)[-1])
            name,query,note,_=CASES[r]
            a.update(query_text=f'Research focus: "{name}"; OSS, {query}',
                     query_variant_type="box622_documentary_review",research_notes=note,rejection_reasons=note)
        for u in b["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
                (u["person_id"],)).fetchone()
        for k in out:
            out[k].extend(b[k])
    identity=next(c for c in prior["claims"] if c["key"]=="identity-wenzel-profant-b777")
    old_source_keys={s["source_key"] for s in identity["sources"]}
    out["sources"].extend(dict(s,access_date=DATE) for s in prior["sources"] if s["key"] in old_source_keys)
    out["claims"].append(dict(identity,source_quality=A,
        claim_text="The OSS Labor Division history and Luxembourg municipal accounts support a high-confidence identity match for indexed Wenzel Profant.",
        evidence_paraphrase="The roster names Wenzel Profant and his Belgian Army affiliation. An adjacent section identifies a Luxembourg radio operator surnamed Profant with OSS by March 1945, converging with the artist biography's wartime account.",
        identity_match_assessment="Distinctive exact name, Luxembourg origin and the convergent wartime radio service evidence support the identity.",
        temporal_assessment="OSS service is documented by March 1945. The history is not a first assignment order and does not establish how training in Britain related to later Belgian and American service.",
        match_notes="Compare enlistment, training and transfer documents for dates and administrative status.",
        sources=[*identity["sources"],dict(source_key=PREFIX+"378-oss-labor"),
                 dict(source_key=PREFIX+"378-oss-march",support_type="context_only")]))
    return dict(bundle_version=PREFIX+"v1",reviewer=REVIEWER,**out)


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
