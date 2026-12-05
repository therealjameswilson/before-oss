"""Box 620: separate COI from OSS and document three earlier educational paths."""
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

DATE, BOX, LOC = "2026-12-05", 620, "230/86/38/07"
PREFIX = "b1356-box620-"
OUT = ROOT / f"research/evidence-box620-closeout_batch-1356_{DATE}.json"
ED_OLD = ROOT / "research/evidence-instructors-and-fieldcraft-pathways_batch-030_2026-07-29.json"
NANCY_OLD = ROOT / "research/evidence-page377-price-prieve-review_batch-775_2026-10-13.json"
ED_ARMY, NANCY_SAO = "edgar-prichard-united-states-army", "nancy-prichard-smithsonian-b775"
RAFORD, ROBERT, WAYNE, ED, NANCY, PRIDE, PRIEVE, PRIFTI = 37729,37730,37734,37735,37736,37739,37746,37801
U,H,X = "unresolved","high_confidence","conflicting"
EARLY,UNCERTAIN = "documented_prewar","temporal_relation_uncertain"
CON,OCC,EMP = "conflicting_sources","occupation_only_found","verified_employer_found"
ARMY = {
    ROBERT:("120641","1941-06-12","105","General office clerks",171),
    37732:("060443","1943-04-06","649","Semiskilled occupations in printing and publishing, not elsewhere classified",173),
    37743:("230243","1943-02-23","229","Kitchen workers in hotels, restaurants, railroads, steamships, etc., not elsewhere classified",172),
    37744:("051042","1942-10-05","170","Sales clerks",171),
    PRIEVE:("170345","1945-03-17","022","Lawyers and judges",171),
}
NO_HIT = {ED,37738,37742}
NOTES = {ROBERT:"One fold",PRIDE:"Also 335",37741:"Also in B",37742:"French",37745:"Also 016"}

CASES = {
    RAFORD:("Raford C Price",X,CON,CON,3,[],
        "The protected Army comparison gives a different name rather than an accepted match. No date, civilian category or earlier job is attributed.",
        "Request the signed name and original identifier; check the card against the jacket.",("army-data",),
        '"Raford C Price" "Office of Strategic Services" wartime; "Raford Price" World War II Army'),
    ROBERT:("Robert R Price",H,ARCHIVE,TEMPORAL,3,[],
        "The exact Army card dates his entry to June 1941 and records the general office clerk category. It does not name a firm, government office or a later individual OSS assignment.",
        "Find his original prior-employment history and dated transfer. Keep the One fold note literal.",(),
        '"Robert R Price" "Office of Strategic Services" Army 1941 clerk; "Robert R. Price" WWII earlier work'),
    37731:("Ronald S Price",U,ARCHIVE,ARCHIVE,3,[],
        "Generic name and postwar occurrences do not supply a corroborated wartime appointment or earlier employment for this unnumbered filing.",
        "Read the original appointment and identify full names before matching civilian records.",(),
        '"Ronald S Price" OSS WWII employment; "Ronald S. Price" Office of Strategic Services'),
    37732:("Roy T Price",H,ARCHIVE,TEMPORAL,3,[],
        "The exact April 1943 Army record supplies a broad semiskilled printing and publishing classification. No named publisher or print shop was established.",
        "Find an independent work history and dated first OSS assignment before attributing a named firm.",(),
        '"Roy T Price" "Office of Strategic Services" Army 1943 occupation; "Roy T. Price" printing publishing wartime'),
    WAYNE:("Wayne E Price",H,ARCHIVE,ARCHIVE,3,[],
        "The exact name and protected field agree on a November 1945 Army card, after OSS dissolution. Its date and category cannot substantiate an earlier OSS pathway.",
        "Request the original wartime record and find a dated pre-OSS affiliation without projecting the later card backwards.",("army-data",),
        '"Wayne E Price" OSS World War II November 1945; "Wayne E. Price" wartime pre-OSS'),
    ED:("Edgar A Prichard",H,OCC,OCC,3,["Edgar Allen Prichard"],
        "Chambers links the exact Box 620 file to the same Tulsa journalist, Army company clerk and COI recruit. The NPS account quotes his first-person recollection of reporting to the Coordinator of Information in spring 1942. Reports of subsequent private law practice or an OSS cover affiliation are not earlier employers.",
        "Inspect the original COI/OSS orders and period Tulsa papers to identify a first OSS date and the named journalism employer.",("ed-cia","ed-obit","ed-local"),
        '"Edgar A Prichard" Tulsa journalist 1938 1939 1940 1941 newspaper; "Edgar Prichard" "Coordinator of Information"; "Edgar Allen Prichard" prewar university'),
    NANCY:("Nancy M Prichard",H,EMP,EMP,3,["Nancy Montague McCandlish","Nancy Montague McCandlish Prichard"],
        "The Smithsonian identifies Nancy McCandlish in its 1941 Observatory staff photograph, and separately substantiates her wartime OSS transition. An obituary corroborates the civilian Smithsonian employment and names the earlier 1938 Sweet Briar graduation.",
        "Seek original Observatory appointment and departure dates and the dated OSS civilian appointment. Keep the alternative title words attributed.",("sao-photo","nancy-obit"),
        '"Nancy Montague McCandlish" "Smithsonian" 1941 photograph "94-4430"; "Nancy Prichard" Sweet Briar 1938 OSS'),
    37737:("Elise D Prickett",U,ARCHIVE,ARCHIVE,3,[],
        "No inspected source gives a corroborating wartime appointment or named prior employer for the exact indexed name.",
        "Check signed full name and dated wartime appointment; do not attribute same-surname biographies.",(),
        '"Elise D Prickett" "Office of Strategic Services" civilian 1940; "Elise D. Prickett" WWII occupation'),
    37738:("Adolph H Prickril",U,ARCHIVE,ARCHIVE,5,[],
        "The exact protected Army comparison yielded no result. Uncorroborated spelling variants do not support an employer or wartime posting.",
        "Read the signed surname spelling, protected identifier and personal history.",("army-data",),
        '"Adolph H Prickril" "Office of Strategic Services" WWII; "Adolph Prickril" OR "Adolf Prickril" wartime work'),
    PRIDE:("Ellwood Pride",H,ARCHIVE,ARCHIVE,3,[],
        "The exact protected field points to the previously reported one-letter given-name discrepancy. The corresponding Army card is from after OSS dissolution, and the index does not show a matching Pride or Pryde row in Box 335.",
        "Inspect the original file and Box 335 cross-reference for the signed spelling and pre-service history. Do not use the later card's occupation.",
        ("army-data",),'"Ellwood Pride" OR "Elwood Pride" "Office of Strategic Services" wartime Army'),
    37740:("Leo I Pride",U,ARCHIVE,ARCHIVE,3,[],
        "The adjacent Pride filing does not corroborate identity. No dated appointment or occupation supports attribution of a namesake.",
        "Find the original middle name and appointment, independently of Ellwood Pride.",(),
        '"Leo I Pride" "Office of Strategic Services" WWII; "Leo I. Pride" wartime'),
    37741:("Walter I Prideaux",U,ARCHIVE,ARCHIVE,3,[],
        "The CAF-4 filing has no match to the earlier Commonwealth military namesakes. The printed Also in B is incomplete and not expanded.",
        "Read the complete cross-reference and civilian appointment before assigning a prior job.",("prideaux-ww1",),
        '"Walter I Prideaux" OR "Walter Prideaux" OSS WWII employment; "Walter Prideaux" wartime service'),
    37742:("Raymond G Priebe",U,ARCHIVE,ARCHIVE,3,[],
        "The exact Army comparison had no hit. The printed French note does not by itself identify citizenship, an employing agency or an Allied unit.",
        "Consult the original report for the meaning of the note, signed name and a dated assignment.",("army-data",),
        '"Raymond G Priebe" OSS French WWII; "Raymond Priebe" guerre 1940 1942 OSS'),
    37743:("Sylvan A Priebe",H,ARCHIVE,TEMPORAL,3,[],
        "The exact February 1943 Army card supplies a broad kitchen workers category. A same-name census index points toward a local inquiry but does not give an employer or duties.",
        "Find the original census sheet, a named workplace and individual OSS orders; the Army code does not establish a restaurant job in particular.",(),
        '"Sylvan A Priebe" Army 1943 employer; "Sylvan Priebe" 1940 census Laytonsville kitchen'),
    37744:("Robert E Prieshoff",H,ARCHIVE,TEMPORAL,3,[],
        "The exact October 1942 Army intake card records sales clerks without identifying a store. Postwar same-name records cannot supply an earlier employer.",
        "Find a period directory and signed career history, and establish first individual OSS service.",(),
        '"Robert E Prieshoff" OR "Robert Prieshoff" OSS WWII 1942 sales; "Robert E. Prieshoff" Army WWII occupation'),
    37745:("Karl L Priester",U,ARCHIVE,ARCHIVE,3,[],
        "The Also 016 notation is preserved, but no confirmed full-name variant or dated appointment links an earlier career to this filing.",
        "Consult the related filing and the signed name before using Carl or surname variants.",(),
        '"Karl L Priester" OR "Carl L Priester" OSS World War II 1940 1942'),
    PRIEVE:("Charles E Prieve",H,ARCHIVE,TEMPORAL,3,["Charles Edward Prieve"],
        "The exact March 1945 Army card records the lawyers and judges category. Wisconsin Law's alumni lists place Charles Prieve in the class of 1941 and use the expanded Charles Edward form. Later court records corroborate the legal occupation, not its employer or precise earlier dates.",
        "Find a dated early bar or judicial employment record and first OSS appointment before assigning an employer.",("prieve-court",),
        '"Charles E. Prieve" Army WWII lawyer; "Charles Prieve" "1941" University of Wisconsin Law; "Charles Prieve" Board of Tax Appeals 1942 1944'),
    PRIFTI:("Vangjel Prifti",U,ARCHIVE,ARCHIVE,3,[],
        "An Albanian military memorial names a Vangjel Prifti in a 1949 episode. A separate claims decision names another plausible historical lead but neither document links a wartime appointment to the index.",
        "Read the original filing for nationality, full name, birth or other identifier and dated OSS connection. Do not assign either candidate by name.",
        ("albania-memorial","claims-decision"),'"Vangjel Prifti" OR "Vangel Prifti" wartime Albania OSS; "Vangjel Prifti" 1943 1944 1945'),
}


def check_scope(db,archive):
    rows=db.execute("""select source_page*100+source_row_number,archive_location,notes_raw from source_records
        where box_number=? order by 1""",(BOX,)).fetchall()
    if rows!=[(r,LOC,NOTES.get(r)) for r in CASES] or len(rows)!=18:
        raise ValueError("Box 620 filing span or printed notes changed.")
    hits={m["page"]*100+m["row"]:m for m in compare(db,archive,377,378,True,True)["rows"]
          if m["page"]*100+m["row"] in CASES}
    if set(hits)!=set(ARMY)|NO_HIT|{RAFORD,WAYNE,PRIDE}:
        raise ValueError("Box 620 Army comparison coverage changed.")
    for r,m in hits.items():
        basis="seven_digit_zero_padded_lead" if r==ED else "exact_eight_digit"
        if (m["comparison_basis"],m["shared_identifier"])!=(basis,r==ED):
            raise ValueError(f"Changed protected comparison basis at {r}.")
        matches=[(v["name_alignment"],v["army_entry_date_code"],v["civilian_occupation_code"],v["private_card_context"]["layout"])
                 for v in m["matches"]]
        if r in ARMY:
            expected=[("name_agrees",ARMY[r][0],ARMY[r][2],"enlistment")]
        elif r==WAYNE:
            expected=[("name_agrees","291145","345","enlistment")]
        elif r==PRIDE:
            expected=[("name_conflict","261145","480","enlistment")]
        elif r==RAFORD:
            if [v[0] for v in matches]!=["name_conflict"]:
                raise ValueError("Raford name conflict changed.")
            continue
        else:
            expected=[]
        if matches!=expected:
            raise ValueError(f"Recheck Army card at {r}.")
    n,=db.execute("select count(*) from source_records where box_number=335 and last_name in ('Pride','Pryde')").fetchone()
    if n:
        raise ValueError("Recheck a possible Box 335 cross-reference.")


def roles(r):
    out=[]
    if r in ARMY:
        _,day,code,label,img=ARMY[r]
        early=r==ROBERT
        basis=EARLY if early else UNCERTAIN
        out.extend([
            result("army","U.S. Army","U.S. Army enlistment","military_assignment","high" if early else "medium",A,
                "day",basis,f"The matched Army card dates enlistment to {day}.",
                "No individual first OSS order or earlier posting is established.",("army-data","tech"),start=day),
            result(None,None,label+" (Army civilian category)","unknown","medium",A,
                "Recorded at enlistment; civilian work dates unknown",basis,
                f"The matched Army card lists civilian occupation category {code}: {label}.",
                "The category does not identify a particular employer or exact duties.",("army-data",f"code-{img}"),("tech",)),
        ])
    if r==ED:
        out.append(result("coi","Office of the Coordinator of Information","Assigned to the Special Operations Branch",
            "government_assignment","high",A,"Reported in spring 1942; individual OSS transfer order not located",EARLY,
            "Prichard recalled reporting to Washington in spring 1942 and receiving a Special Operations assignment with the Coordinator of Information.",
            "This is the last documented pre-OSS office, but not an independently dated transfer to OSS. He was on detached Army service, not documented as a civilian employee.",
            ("ed-coi",),("ed-cia",),location=("Washington","District of Columbia","United States")))
        for k,name,city in [
            ("tulsa","University of Tulsa","Tulsa"),("oklahoma","University of Oklahoma","Norman"),
        ]:
            out.append(result(k,name,"University student","student","medium",C,
                "Earlier Oklahoma schooling before wartime Army service; specific years unknown",EARLY,
                f"Biographical accounts name {name} among Prichard's earlier Oklahoma schools.",
                "No graduation, degree, or work for the university is asserted. His Virginia law degree was postwar.",
                ("ed-local","ed-obit"),location=(city,"Oklahoma","United States")))
    elif r==NANCY:
        out.append(result("sweet-briar","Sweet Briar College","College student","student","medium",C,
            "Graduated in 1938, as reported by the obituary; enrollment start unstated",EARLY,
            "The obituary dates Nancy Montague McCandlish Prichard’s graduation from Sweet Briar College to 1938.",
            "This earlier student history is distinct from her documented Smithsonian employment.",("nancy-obit",),("sao-photo",),
            end="1938",location=("Sweet Briar","Virginia","United States")))
    elif r==PRIEVE:
        out.append(result("wisc-law","University of Wisconsin Law School","Law student, class of 1941","student","medium",B,
            "Class year per law school alumni roll; individual attendance dates and first legal employer unstated",EARLY,
            "The Wisconsin Law School alumni roll lists Charles Prieve in its class of 1941.",
            "The distinct name, exact Army match and the legal category fit the alumni and later court references. None identifies a named pre-OSS employer.",
            ("prieve-law",),("prieve-full","prieve-court","army-data"),end="1941",location=("Madison","Wisconsin","United States")))
    return out


def documents(db,page,nancy_old):
    p=f"{PREFIX}{page}-"
    idx,army,tech,codes=official()
    index_doc_record=dict(index_doc(idx,p,page,29 if page==377 else 1,BOX),
        locator="Printed p. 377, rows 29–32 and 34–46; protected fields withheld" if page==377 else "Printed p. 378, row 1")
    docs=[index_doc_record]
    orgs=[]
    def doc(k,url,title,author,repo,date,locator,quality,identifier=None):
        t=source(p+k,url,title,author,repo,date,locator,quality)
        if identifier:
            t["archival_identifier"]=identifier
        docs.append(t)
    if page==377:
        docs.extend([
            dict(army,key=p+"army-data",locator="Box 620 protected-field comparison; identifiers withheld"),
            dict(tech,key=p+"tech",locator="Enlistment-date and civilian-occupation field descriptions"),
            *[dict(codes,key=p+f"code-{i}",stable_url=codes["stable_url"]+f"#page={i}",locator=f"Physical codebook image {i}")
              for i in sorted({v[4] for v in ARMY.values()})],
        ])
        for k,oid in (
            ("army",ARMY_ID),("coi","7717ee63-f94b-59b6-a06e-5b0f44350338"),
            ("oklahoma","d53c51c0-c0e8-564c-92fe-fcfb64c6fe33"),
            ("sweet-briar","064d0897-37df-5ce7-b62d-bfbacd6c096f"),
        ):
            orgs.append(existing_org(db,p+k,oid))
        orgs.extend([
            dict(key=p+"tulsa",canonical_name="University of Tulsa",historical_name="University of Tulsa",
                 organization_type="university",sector="academia_and_research",city="Tulsa",state_or_region="Oklahoma",country="United States"),
            dict(key=p+"wisc-law",canonical_name="University of Wisconsin Law School",historical_name="University of Wisconsin Law School",
                 organization_type="law school",sector="academia_and_research",city="Madison",state_or_region="Wisconsin",country="United States",
                 parent_organization_id="887835f0-4cc0-571a-80db-c01301e96130"),
        ])
        wapo=next(s for s in nancy_old["sources"] if s["key"]=="washpost-prichard-b775")
        docs.append(dict(wapo,key=p+"nancy-obit",locator="Opening biography: full name, 1938 Sweet Briar graduation, Smithsonian and wartime service"))
        doc("ed-coi","https://www.nps.gov/articles/daily-life-in-camp-park-and-town.htm",
            "Daily Life in Camp Park and Town","John Whiteclay Chambers II","National Park Service",None,
            "Recruitment discussion; firsthand recollection of spring 1942 Army company-clerk service and COI reporting",A)
        doc("ed-cia","https://www.cia.gov/resources/csi/static/9fcce008aa5f6c6617523f9516c378e0/Studies54No2-Extracts.pdf#page=50",
            "Studies in Intelligence, vol. 54, no. 2","John Whiteclay Chambers II","CIA Center for the Study of Intelligence","2010-06",
            "PDF image 50, note citing the Prichard address and exact personnel filing",B,"NARA RG 226, Entry 224, Box 620")
        doc("ed-obit","https://www.washingtonpost.com/archive/local/2000/08/17/edgar-prichard-dies/665d25f9-3e06-4f2c-a13e-8c26b06b0ea9/",
            "Edgar Prichard Dies",None,"The Washington Post","2000-08-17","Career paragraphs, full name, universities and wartime service",C)
        doc("ed-local","https://www.historicfairfax.org/wp-content/uploads/2012/05/HFCI34-2005.pdf#page=5",
            "Edgar Allen Prichard: Lawyer and Mayor",None,"The Fair Facs Gazette / Historic Fairfax City, Inc.","2005",
            "Vol. 3, issue 4, p. 5; Tulsa and Oklahoma attendance before wartime service; law degree explicitly postwar",C)
        doc("sao-photo","https://siarchives.si.edu/collections/siris_sic_8308","SAO Staff, 1941","Earl S. Johnston",
            "Smithsonian Institution Archives","1941","Dated photograph and identification caption: N. M. McCandlish",A,
            "Record Unit 7005, Box 186, Folder 4, image 94-4430")
        doc("prieve-law","https://repository.law.wisc.edu/s/uwlaw/item/305267",
            "Fund Drive Report 1984",None,"University of Wisconsin Law School, The Gargoyle","1986",
            "Vol. 16, no. 4, printed p. 12 (image 2 of the item); Charles Prieve under the class of 1941",B)
        doc("prieve-full","https://repository.law.wisc.edu/s/uwlaw/item/306175",
            "Honor Roll",None,"University of Wisconsin Law School, The Gargoyle","1996",
            "Vol. 25, no. 2, pp. 5–10; Charles Edward Prieve entry",B)
        doc("prieve-court","https://openjurist.org/6/tcm/1049/farnham-v-commissioner",
            "Farnham v. Commissioner, 6 T.C.M. 1049","United States Tax Court","U.S. Tax Court / OpenJurist","1947-09-30",
            "Counsel header, Charles E. Prieve; postwar corroboration only",A)
        doc("prideaux-ww1","https://www.awm.gov.au/collection/P10255870","Private Walter Prideaux",None,
            "Australian War Memorial",None,"Personal record for earlier namesake, killed in 1915; not linked",A)
    else:
        doc("albania-memorial","https://www.mod.gov.al/images/gazetaushtria/2024/gusht/ushtria-090824.pdf#page=11",
            "Memo Bejko, Heroi që shkroi pavdekësinë",None,"Ushtria / Albanian Ministry of Defence","2024-08-09",
            "Printed p. 11; lists a same-name person in a 1949 memorial; no wartime index linkage",C)
        doc("claims-decision","https://www.justice.gov/sites/default/files/fcsc/docs/alb-006.pdf#page=3",
            "Claim of Vangjel Prifti",None,"Foreign Claims Settlement Commission",None,
            "Claim ALB-006, final decision; matching name without individual OSS identifiers, no employment attribution",A,"ALB-006")
    return docs,orgs


def revise_existing(out,ed_old,nancy_old):
    def original(b,key):
        role=next(r for r in b["affiliations"] if r["key"]==key)
        claim=next(c for c in b["claims"] if c.get("affiliation_key")==key)
        used={s["source_key"] for s in claim["sources"]}
        out["organizations"].extend(o for o in b["organizations"] if o["key"]==role["organization_key"])
        out["sources"].extend(s for s in b["sources"] if s["key"] in used)
        return role,claim
    role,claim=original(ed_old,ED_ARMY)
    ed_note="Army company-clerk duty is attested in spring 1942 before his assignment to COI; the later transfer to OSS is not dated."
    out["affiliations"].append(dict(role,immediate_pre_oss=False,pre_oss_temporal_basis=EARLY,
                                   date_precision=ed_note,research_notes=ed_note))
    out["claims"].append(dict(claim,claim_type="other_pre_oss_affiliation",
        claim_text="Edgar Prichard was an Army company clerk before selection for the Coordinator of Information in spring 1942.",
        evidence_paraphrase=ed_note,temporal_assessment=ed_note,match_notes=ed_note,
        sources=[*claim["sources"],dict(source_key=PREFIX+"377-ed-coi")]))
    role,claim=original(nancy_old,NANCY_SAO)
    photo_note="The Observatory staff photograph verifies her presence in 1941. The Archives documents a three-year role before OSS; actual hiring and departure dates are not established."
    out["affiliations"].append(dict(role,date_precision=photo_note,
        research_notes=role["research_notes"]+" "+photo_note))
    out["claims"].append(dict(claim,temporal_assessment=photo_note,
        sources=[*claim["sources"],dict(source_key=PREFIX+"377-sao-photo",support_type="context_only")]))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes research.")
    db.execute("PRAGMA temp_store=MEMORY")
    check_scope(db,archive)
    ed,nancy=[json.loads(p.read_text(encoding="utf-8")) for p in (ED_OLD,NANCY_OLD)]
    reviewer="Before OSS: Box 620 documentary review"
    out={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    for page in (377,378):
        p=f"{PREFIX}{page}-"
        docs,orgs=documents(db,page,nancy)
        rows={r%100:(name,BOX,prior,attempt,identity,new,variants,assessment,f"Box 620: {follow}",context,roles(r))
              for r,(name,identity,prior,new,attempt,variants,assessment,follow,context,_) in CASES.items() if r//100==page}
        b=assemble(db,started,completed,docs,orgs,rows,page=page,prefix=p,reviewer=reviewer)
        for d in b["sources"]:
            d["access_date"]=DATE
        for a in b["research_attempts"]:
            r=page*100+int(a["key"].rsplit("-",1)[-1])
            a.update(query_text=CASES[r][-1],query_variant_type="box620_documentary_review",
                     research_notes=CASES[r][6],rejection_reasons=CASES[r][6])
        for u in b["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
                (u["person_id"],)).fetchone()
        for k in out:
            out[k].extend(b[k])
    revise_existing(out,ed,nancy)
    return dict(bundle_version=PREFIX+"v1",reviewer=reviewer,**out)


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
