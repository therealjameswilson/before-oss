"""Box 628: distinguish reserve entry, civilian work, and same-name careers."""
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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, IDENTITY, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1363_box627_closeout import SHD, SHD_16

DATE, BOX, LOC = "2026-12-05", 628, "230/86/39/01"
PREFIX = "b1364-box628-"
OUT = ROOT / f"research/evidence-box628-closeout_batch-1364_{DATE}.json"
OLD = ROOT / "research/evidence-page381-quertermous-quinney-review_batch-783_2026-10-13.json"
REVIEWER = "Before OSS: Box 628 documentary review"
QUENTEL, QUIDLEY, HAROLD, MARTIN, QUILL, ROBERT, WALDO = 38119,38130,38131,38133,38134,38144,38146
QUINTRELL, QUIRINO, AKELEY, MAURICE, FRANK = 38201,38202,38203,38204,38205
PREWAR, OPEN = "documented_prewar","temporal_relation_uncertain"
U, H, AM, PROB = "unresolved","high_confidence","ambiguous","probable"
EMP, OCC = "documented_prewar_employer_found","occupation_only_found"
NYU = "https://findingaids.library.nyu.edu/tamwag/aia_030/all/"
ALMANAC = "https://www.worldradiohistory.com/Archive-International-Television-Almanac/2005/International-Television-Almanac-2005.pdf#page=43"
QUIGLEY_PAPERS = "https://findingaids.library.georgetown.edu/repositories/15/archival_objects/1165750"
MISSOURI = "https://files.shsmo.org/manuscripts/saint-louis/S0589.pdf#page=1"
HANDBOOK = "https://www.govinfo.gov/content/pkg/GOVPUB-PR32_5000-47d7523761143ec5bc07fd1f5918ae2e/pdf/GOVPUB-PR32_5000-47d7523761143ec5bc07fd1f5918ae2e.pdf#page=45"
QUIRK_CIA = "https://www.cia.gov/readingroom/docs/CIA%20AND%20NAZI%20WARCRIM.%20AND%20COL.%20CHAP.%201-10%2C%20DRAFT%20WORKING%20PAPER_0003.pdf#page=6"
AIR_FORCE = "https://media.defense.gov/2010/Sep/21/2001330256/-1/-1/0/AFD-100921-044.pdf#page=125"


CASES = {
    QUENTEL: ("Jean Y Quentel","S/Lt",1,AM,IDENTITY,("quentel-28","quentel-16"),
        "French military archives cross-reference a likely Jean Yves Jacques Marie Quentel lead. Neither inventory identifies this Box 628 filing rather than its identical Box 627 neighbor.",
        "Compare both OSS originals with the French dossiers GR 28 P 4 168 / 10 and GR 16 P 494919 before assigning a career."),
    QUIDLEY: ("LaVonne S Quidley","",2,PROB,ARCHIVE,("quidley",),
        "The earlier Washington Post obituary review is a plausible match and reports federal secretarial work after schooling. Neither the obituary nor independent name checks establish the agency or an OSS start.",
        "Read the original hiring chronology, verify the middle name, and identify the agency from an appointment or payroll record."),
    HAROLD: ("Harold S Quigley","",2,U,ARCHIVE,("harold",),
        "An exact-name Far Eastern Quarterly editorial listing associates a professor candidate with Minnesota in November 1945, but neither it nor the bibliographic and wartime-name searches bridge the unnumbered filing to him.",
        "Find signed wartime appointment papers. Establish the applicant's full name and locality before attaching the professor's earlier work."),
    38132: ("Lucille A Quigley","",2,U,ARCHIVE,(),
        "The accessible exact-name OSS and employment leads did not independently identify the unranked filing or date an earlier job.",
        "Find the signed name and locality in the personnel file; do not infer a link to another Quigley."),
    MARTIN: ("Martin S Quigley","",2,H,EMP,("nyu","publisher","quigley-correspondence","handbook","wpb-namesake"),
        "The NYU oral history and Georgetown papers distinguish Martin S. Quigley Jr. from Martin J. Quigley. The publisher's own history supports Martin Jr.'s 1939 start. The War Production Board handbook omits a middle initial, and Martin P. Quigley's separate Missouri papers document another man employed by that board.",
        "Request the signed COI appointment, dated OSS orders and wartime publisher records. Do not assign a bare-name War Production Board post or infer an exact transfer day."),
    QUILL: ("Timothy B Quill","",2,H,TEMPORAL,("army-data","tech","code-171"),
        "The exact, nonshared Army match records July 1942 enlistment and the correspondence-clerks civilian category. The index note reads Extract fr, without enough text to identify its parent record.",
        "Locate the parent extract, named civilian workplace and first OSS appointment."),
    38135: ("Kenneth H Quin","",2,U,ARCHIVE,(),
        "No independently linked earlier job was found. Quin is the printed surname; Quinn candidates are not treated as equivalent.",
        "Use the signed full name, locality and appointment date to disambiguate the original filing."),
    38136: ("Mary J Quinlan","",2,U,ARCHIVE,(),
        "Exact-name and archival checks give no independently identifiable link to this unranked filing.",
        "Read the original application and look for a dated previous workplace."),
    38137: ("Agnes P Quinn","",2,U,ARCHIVE,(),
        "Neither the unranked index entry nor the checked name leads supplies the corroborating identifiers needed to attach an employer.",
        "Find the full middle name, wartime locality and earlier employment in the signed papers."),
    38138: ("Jean B Quinn","CAF-5",2,U,ARCHIVE,(),
        "The grade does not name duties or prior work. The adjacent Jean Q Quinn is a separate filing with a different middle initial and archival note.",
        "Compare the two signed applications only if an original cross-reference supports it."),
    38139: ("Jean Q Quinn","",2,U,ARCHIVE,(),
        "The note reads One of t. The rest is not visible, and the note and common name do not link Jean Q Quinn to the separate CAF-5 filer.",
        "Find the complete note and signed prior-work statement in the original file."),
    38140: ("John F Quinn","1st Lt",2,U,ARCHIVE,(),
        "Same-name officer and other wartime results do not independently establish branch, appointment or an earlier role for the indexed first lieutenant.",
        "Find dated commissioning and original OSS orders and use multiple identifiers before comparing same-name officers."),
    38141: ("Mary I Quinn","CAF-4",2,U,ARCHIVE,(),
        "The CAF-4 entry does not identify an employer, and the unlinked name leads do not support assigning earlier work.",
        "Find a signed locality, appointment date and previous employer."),
    38142: ("Myrtle V Quinn","T/4",2,U,ARCHIVE,(),
        "The technician grade alone does not select a branch, Army unit or named civilian employer. Same-name evidence has no independent bridge to the filing.",
        "Check the original enlistment or appointment and prior-work statement."),
    38143: ("Patrick E Quinn","Capt",2,U,ARCHIVE,(),
        "Name-only American and overseas military leads do not substantiate this captain's branch, identity or pre-OSS career.",
        "Use a signed commission and initial OSS orders to identify the right service chronology."),
    ROBERT: ("Robert S Quinn","Lt. Col",2,PROB,TEMPORAL,("af-official",),
        "The official Air Force history starts Robert S. Quinn's 50th Fighter Group command on 9 November 1943 and lists the next commander on 1 December. Rank agrees, but no OSS linkage, precise departure day or relation to OSS is established.",
        "Find the full original officer name, unit transfer and first OSS order before deciding which assignment came first."),
    38145: ("William Quinn","",2,U,ARCHIVE,(),
        "William W. Quinn's military biography is a name-only candidate, not a linkage to this unranked, initial-free filing.",
        "Find the middle name, locality, commission if any, and signed service chronology before attributing any candidate's work."),
    WALDO: ("Waldo S Quinney","CAF-7",2,U,ARCHIVE,("lowell",),
        "A Lowell directory lists two Waldo S. Quinney entries with different descriptions. Nothing on this CAF-7 filing selects either, and the directory dates to 1946.",
        "Find the full signed name, age or locality and pre-OSS hiring and employment papers; do not assign the namesake's occupation."),
    QUINTRELL: ("John E Quintrell","2nd Lt",10,U,ARCHIVE,(),
        "A bounded comparison of the shortened protected field returned no hit. Exact and near-spelling searches do not supply the dated commission or identify the context of Extract fr.",
        "Find the original extract and roster at the appropriate grade. Do not expand the clipped note or restore a leading zero as fact."),
    QUIRINO: ("Leanio M Quirino","",8,U,ARCHIVE,(),
        "A reverse-order Quirino Leanio candidate in a Wisconsin burial-list search has no agreeing middle initial or wartime bridge. No correction, nationality or career is inferred from the name order.",
        "Start with the original signed full name and source language, then compare dated records."),
    AKELEY: ("Akeley P Quirk","Lt. Cmdr",9,H,OCC,("quirk-cia","quirk-city","calbar"),
        "The declassified CIA historical draft identifies the naval lieutenant commander under the same name and cites a wartime OSS file. The State Bar independently gives Akeley Park Quirk's 1935 admission. A July 1945 Los Angeles docket names him as an attorney but supplies neither a pre-OSS law firm nor earlier practice dates.",
        "Inspect the 1940 census occupation, contemporary legal directory and first Navy appointment; request the cited wartime file for linkage, not as proof of an employer."),
    MAURICE: ("Maurice A Quirk","Pvt",10,H,TEMPORAL,("army-data","tech","code-304"),
        "The exact name and private field match the October 1942 Enlisted Reserve Corps card. Its student category names no school. Reserve entry is not a dated activation, posting or first OSS assignment.",
        "Find the name and period of school attendance, orders to active duty and first OSS assignment."),
    FRANK: ("Frank D Quisenberry","T/3",10,H,TEMPORAL,("army-data","tech","code-173"),
        "The exact Army match records October 1942 entry and the photoengravers category. Neither the first OSS date nor a named photoengraving employer is supplied.",
        "Find the named workplace in a dated trade directory or signed application and check the first OSS order."),
}
NOTES = {QUENTEL:"French",QUILL:"Extract fr",38139:"One of t",QUINTRELL:"Extract fr"}
OLD_STATUS = {MARTIN:EMP,AKELEY:OCC}
MATCHES = {QUILL:("name_agrees","020742","116","enlistment"),
           MAURICE:("name_agrees","211042","992","enlisted_reserve_corps"),
           FRANK:("name_agrees","061042","447","enlistment")}
ARMY = {QUILL:("1942-07-02","Correspondence clerks",171),
        MAURICE:("1942-10-21","Students",304),
        FRANK:("1942-10-06","Photoengravers",173)}


def verify_inputs(db,archive):
    rows=db.execute("""SELECT source_page,source_row_number,display_name,COALESCE(rank_raw,''),
                        COALESCE(notes_raw,'') FROM source_records WHERE box_number=? AND archive_location=?
                        ORDER BY source_page,source_row_number""",(BOX,LOC)).fetchall()
    if rows!=[(k//100,k%100,v[0],v[1],NOTES.get(k,"")) for k,v in CASES.items()]:
        raise ValueError("Recheck Box 628 boundaries, grades and printed notes.")
    if db.execute("""SELECT box_number,display_name,notes_raw FROM source_records WHERE
                     source_page=381 AND source_row_number=20""").fetchone()!=(627,"Jean Y Quentel","French"):
        raise ValueError("Recheck the neighboring Box 627 filing.")
    if db.execute("""SELECT count(DISTINCT person_id) FROM source_records JOIN person_source_links USING(source_record_id)
                     WHERE source_page=381 AND source_row_number IN (19,20)""").fetchone()[0]!=2:
        raise ValueError("Recheck the unmerged Quentel profiles.")
    compared={v["page"]*100+v["row"]:v for v in compare(db,archive,381,382,True,True)["rows"]
              if v["page"]*100+v["row"] in CASES}
    if set(compared)!=set(MATCHES)|{QUINTRELL}:
        raise ValueError("Recheck which Box 628 rows have comparable Army fields.")
    for k,v in compared.items():
        matches=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],
                  m["private_card_context"]["layout"]) for m in v["matches"]]
        basis="seven_digit_zero_padded_lead" if k==QUINTRELL else "exact_eight_digit"
        if (v["comparison_basis"],v["shared_identifier"],matches)!=(basis,False,[MATCHES[k]] if k in MATCHES else []):
            raise ValueError(f"Recheck the pinned Army comparison at {k}.")


def roles(k):
    if k==MARTIN:
        return [result("georgetown","Georgetown University","Student","student","high",B,
                       "Class of 1939; beginning of enrollment unknown",PREWAR,
                       "The NYU oral history finding aid dates Quigley's Georgetown graduation to 1939.",
                       "This is education, not employment. The institution does not establish an individual start date.",
                       ("nyu",),("publisher",),end="1939",location=("Washington","District of Columbia","United States"))]
    if k not in ARMY:
        return []
    day,label,image=ARMY[k]
    code=MATCHES[k][2]
    reserve=k==MAURICE
    org="Enlisted Reserve Corps" if reserve else "U.S. Army"
    return [
        result("reserve" if reserve else "army",org,"Army reserve entry (activation unknown)" if reserve else "U.S. Army enlistment",
               "military_assignment","medium",A,"Date recorded on the Army card",OPEN,
               f"The exact Army match records {org} entry on {day}.",
               "This does not establish a first active-duty date, unit, immediate transfer or first OSS assignment.",
               ("army-data","tech"),start=day),
        result(None,None,label+" (Army civilian category)","student" if reserve else "unknown","medium",A,
               "Civilian category recorded at Army intake",OPEN,
               f"Civilian code {code} on the matched card denotes {label.lower()}.",
               "The category does not establish a named school or employer, an exact position, or dates of attendance or work.",
               ("army-data",f"code-{image}")),
    ]


def sources(page, prior):
    p=f"{PREFIX}{page}-"
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,p,page,19 if page==381 else 1,BOX),
             locator="Printed p. 381, row 19 and rows 30–46" if page==381 else "Printed p. 382, rows 1–5"),
        dict(army,key=p+"army-data",locator=f"Box 628 matches on printed p. {page}; protected fields withheld"),
        dict(tech,key=p+"tech",locator="Physical images 44–46, enlistment and reserve card layouts"),
    ]
    for image in (171,) if page==381 else (173,304):
        docs.append(dict(codes,key=p+f"code-{image}",stable_url=codes["stable_url"]+f"#page={image}",
                         locator=f"Physical codebook image {image}"))
    if page==381:
        specs=[
            ("quentel-28",SHD,"Dossiers des agents des réseaux","Service historique de la Défense","Service historique de la Défense",None,"GR 28 P 4 168 / 10, file dated 1943–1959",A),
            ("quentel-16",SHD_16,"Personnel de la Résistance intérieure, dossiers Q","Service historique de la Défense","Service historique de la Défense (Musée de la Résistance en ligne mirror)",None,"Image 14, GR 16 P 494919",A),
            ("nyu",NYU,"Ireland House Oral History Collection: Martin Quigley","Myriam Nyhan","New York University Special Collections","2009-05-21","Collection AIA.030, Box 3, Folder 43, biographical note",B),
            ("publisher",ALMANAC,"Quigley Publishing Company, 90 Years, 1915–2005","Quigley Publishing Company","International Television & Video Almanac","2005","Image 43, history distinguishing the father and son and dating the junior Quigley's start",B),
            ("quigley-correspondence",QUIGLEY_PAPERS,"Miscellaneous Correspondence – Film & Government Related",None,"Georgetown University Booth Family Center for Special Collections",None,"GTM-GAMMS104, Box 1, Folder 31, May 1942–September 1943; container summary, not the original letters",B),
            ("handbook",HANDBOOK,"Handbook of Emergency War Agencies",None,"United States Government Printing Office",None,"Printed p. 43, War Production Board, Division of Information; single bare-name listing",A),
            ("wpb-namesake",MISSOURI,"Quigley, Martin P. (1913–2000), Papers, 1930–1996",None,"State Historical Society of Missouri",None,"S0589, biographical note naming War Production Board; a separate writer",B),
            ("harold","https://www.cambridge.org/core/services/aop-cambridge-core/content/view/S002191180009817X#page=4","The Far Eastern Quarterly, masthead for volume 5, number 1",None,"Columbia University Press for the Far Eastern Association","1945-11","Image 4, advisory editorial board, namesake lead only",C),
            ("lowell","https://ldsgenealogy.com/MA/books/Lowell-MA-City-Directory-1946-part-87.htm","Lowell City Directory, 1946",None,"Digitized contemporary city directory","1946","Printed p. 505; Quinney entries; not linked to the pre-OSS filing",C),
            ("af-official",AIR_FORCE,"Air Force Combat Units of World War II","Maurer Maurer, editor","Office of Air Force History","1983","Printed p. 112, 50th Fighter Group, Commanders",A),
        ]
        m=next(d for d in prior["sources"] if d["key"]=="washpost-quidley-b783")
        docs.append(dict(m,key=p+"quidley"))
    else:
        specs=[
            ("quirk-cia",QUIRK_CIA,"CIA historical working paper: Sixth Army Group, Chapter Three",None,"CIA Reading Room",None,
             "PDF image 6, identifies Lt. Cdr. Akeley P. Quirk; cites NARA RG 226, Entry 190B, Box 22, Folder 183, 19 February 1945",B),
            ("quirk-city","https://ens.lacity.org/clk/rmdroot/clkrmdroot326080310_12102012.pdf#page=22","Los Angeles City Council file index: W entries",None,"Los Angeles City Clerk","1945-07-12","Image 22, Westwood Hills entry; attorney name, not employment dates",A),
            ("calbar","https://apps.calbar.ca.gov/attorney/Licensee/Detail/14768","Attorney licensee record: Akeley Park Quirk",
             "State Bar of California","State Bar of California",None,"License entry gives May 1935 admission",A),
        ]
    docs.extend(source(p+k,*args) for k,*args in specs)
    return docs


def revise_prior(bundle,prior):
    p=f"{PREFIX}381-"
    fields={
        "martin-quigley-publishing-b783":dict(
            research_notes="The publisher's history confirms the company's name and the junior Quigley's 1939 entry. The career directory supplies the narrower dates; 1941 is the last civilian period documented there, not proof of resignation."),
        "martin-quigley-coi-b783":dict(
            pre_oss_temporal_basis="probable_immediate",end_date=None,date_precision="1942 COI year in trade directory; transfer date unknown",
            research_notes="COI is the best-supported predecessor in the directory's sequence, not a proven direct transfer. The bare-name War Production Board entry cannot be attributed to this person."),
        "robert-s-quinn-50fg-b783":dict(
            end_date=None,date_precision="Exact recorded command start; successor listed 1 December 1943",
            research_notes="The dated succession does not directly state a personal departure day. The candidate's sequence relative to OSS remains unknown."),
    }
    previous=[a for a in prior["affiliations"] if a["key"] in fields]
    if len(previous)!=3:
        raise ValueError("Recheck the stable affiliation keys.")
    bundle["affiliations"].extend(dict(a,**fields[a["key"]]) for a in previous)
    orgkeys={a["organization_key"] for a in previous}
    bundle["organizations"].extend(o for o in prior["organizations"] if o["key"] in orgkeys)
    claims=[c for c in prior["claims"] if c.get("affiliation_key") in fields]
    if len(claims)!=3:
        raise ValueError("Recheck the stable claim keys.")
    refs={s["source_key"] for c in claims for s in c["sources"]}
    bundle["sources"].extend(d for d in prior["sources"] if d["key"] in refs)
    replacements={
        "martin-quigley-publishing-b783":(
            "Quigley Publishing Company was Martin S. Quigley Jr.'s last documented civilian employer before his wartime government service.",
            "The company's history reports his 1939 start, and the career directory details the editorial work at its two film-industry publications.",
            ("publisher","nyu")),
        "martin-quigley-coi-b783":(
            "The career directory places Martin S. Quigley in the Office of the Coordinator of Information in 1942, his probable predecessor to OSS.",
            "The directory lists COI before OSS. Wartime correspondence supplies context but does not establish the exact transfer. The War Production Board directory listing is ambiguous.",
            ("quigley-correspondence","handbook","wpb-namesake")),
        "robert-s-quinn-50fg-b783":(
            "A likely Robert S. Quinn identity began commanding the 50th Fighter Group on 9 November 1943; the relation to OSS is not established.",
            "The official Air Force listing gives Quinn's start and lists a successor starting 1 December 1943, not an independently documented ending date.",
            ("af-official",)),
    }
    for c in claims:
        key=c["affiliation_key"]
        statement,paraphrase,extra=replacements[key]
        citations=[*c["sources"],*(dict(source_key=p+k,support_type="supports" if k in {"publisher","af-official"}
                                       else "context_only") for k in extra)]
        bundle["claims"].append(dict(c,claim_text=statement,evidence_excerpt=None,evidence_paraphrase=paraphrase,
            temporal_assessment=fields[key]["research_notes"],sources=citations))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes review.")
    db.execute("PRAGMA temp_store=MEMORY")
    verify_inputs(db,archive)
    prior=json.loads(OLD.read_text(encoding="utf-8"))
    bundle={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    for page in (381,382):
        p=f"{PREFIX}{page}-"
        cases={k%100:(name,BOX,OLD_STATUS.get(k,ARCHIVE),n,identity,status,None,note,"Box 628: "+follow,refs,roles(k))
               for k,(name,_,n,identity,status,refs,note,follow) in CASES.items() if k//100==page}
        orgs=[existing_org(db,p+"army",ARMY_ID)]
        orgs.append(existing_org(db,p+("georgetown" if page==381 else "reserve"),
            "b9d4129e-c34a-5bf9-b43c-2452b39b0d53" if page==381 else "22e40bd6-d828-55e5-a17b-ea489758709a"))
        b=assemble(db,started,completed,sources(page,prior),orgs,cases,prefix=p,reviewer=REVIEWER,page=page)
        for item in b["research_attempts"]:
            row=int(item["key"].rsplit("-",1)[1])
            k=page*100+row
            name,_,_,_,_,refs,note,_=CASES[k]
            focus="; ".join(refs) if refs else "exact and variant names; archival index, OSS and earlier employment"
            if k==QUINTRELL:
                focus="bounded Army field comparison; exact and variant names; original extract"
                item["sources_reviewed"]+=1
            if k==QUIRINO:
                focus="printed name order and reverse-order Wisconsin burial-list lead"
            item.update(query_text=f'Box 628 documentary review: "{name}"; {focus}',
                        query_variant_type="box628_documentary_review",research_notes=note,rejection_reasons=note,
                        candidate_sources_rejected=1 if k in {HAROLD,MARTIN,38138,38139,38140,38143,38145,WALDO,QUIRINO,AKELEY} else 0)
            if k in {QUENTEL,AKELEY,HAROLD,WALDO}:
                grade,visibility,statement={
                    QUENTEL:("medium","publish_qualified","The French finding aids support a shared Quentel candidate, not a linkage to this individual filing."),
                    AKELEY:("high","published","The distinctive name and rank match a naval officer in a CIA historical draft that cites wartime OSS records."),
                    HAROLD:("low","withheld_low_confidence","A same-name academic is an identity lead only."),
                    WALDO:("low","withheld_low_confidence","Same-name directory results do not select this filing."),
                }[k]
                b["claims"].append(dict(key=p+f"identity-{row}",person_id=item["person_id"],claim_type="identity",
                    claim_text=statement,evidence_paraphrase=note,identity_match_assessment=note,match_notes=note,
                    temporal_assessment="The evidence does not establish an earlier employer or an OSS-entry date.",
                    source_quality=A if k==QUENTEL else B if k==AKELEY else C,claim_confidence=grade,
                    publication_status=visibility,sources=[dict(source_key=p+s) for s in ("index",*refs)]))
        for u in b["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)
            ).fetchone()
        for k in bundle:
            bundle[k].extend(b[k])
    revise_prior(bundle,prior)
    for doc in bundle["sources"]:
        if doc["key"].startswith(PREFIX):
            doc["access_date"]=DATE
    return dict(bundle_version=PREFIX+"v1",reviewer=REVIEWER,**bundle)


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
