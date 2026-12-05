"""Box 626: review Army cards, two Putzell filings, and the pre-OSS COI role."""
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

DATE, BOX, LOC = "2026-12-05", 626, "230/86/39/01"
PREFIX = "b1362-box626-"
OUT = ROOT / f"research/evidence-box626-closeout_batch-1362_{DATE}.json"
OLD = ROOT / "research/evidence-page380-purdy-pyatte-review_batch-781_2026-10-13.json"
REVIEWER = "Before OSS: Box 626 documentary review"
COI_ID = "7717ee63-f94b-59b6-a06e-5b0f44350338"
HARVARD_ID = "3d1888ab-d78e-5a6c-a6f9-b517448ae986"
EARLY, UNCERTAIN = "documented_prewar", "temporal_relation_uncertain"
EMP = "verified_employer_found"
H, U, AM, CONF = "high_confidence", "unresolved", "ambiguous", "confirmed"
PUSEY, PUSKAS, EDWARD, EDWIN, PUY, PYLE, PYTLINSKI = 38032, 38034, 38043, 38044, 38045, 38104, 38107
LAW = "edwin-putzell-donovan-law-firm-b781"
NOTES = {PUSKAS: "Also Ra", 38038: "Also 335"}
ARMY = {
    PUSKAS: ("030344","1944-03-03","068","Semiprofessional occupations, not elsewhere classified",171),
    PYTLINSKI: ("200641","1941-06-20","677","Filers, grinders, buffers and polishers (metal)",174),
}
SHORT = {38101,38103,PYLE}
NO_HIT = {38031,38035,38036,38040,38101,38103}
PUSEY_YALE = "https://upload.wikimedia.org/wikipedia/commons/a/a5/Alumni_directory_of_Yale_University_graduates_and_non-graduates_1920_%28IA_alumnidirectoryo00yalerich%29.pdf#page=198"
PUSEY_LOCAL = "https://upload.wikimedia.org/wikipedia/commons/b/b2/Lansdowne_school_and_the_world_war_%28IA_lansdowneschoolw00groc%29.pdf#page=48"
NPS_COI = "https://www.nps.gov/articles/wild-bill-donovan-and-the-origins-of-the-oss.htm"
LAW_REJECTION = ("The legal clerkship remains documented earlier employment. It was not shown to be immediately "
                 "before OSS: the National Park Service account identifies an intervening COI secretariat role. "
                 "The personal date of departure from the firm is not stated.")

CASES = {
    38031: ("John Pusateri", "Army field and nearby names",
        "The exact Army comparison returned no hit. The name-only Army records have additional or different initials and do not agree with the indexed field.",
        "Find the signed full name, prior work and first assignment."),
    PUSEY: ("Stuart O Pusey", "Airedale, Yale directory, World War I school history and British namesake",
        "The Airedale study identifies the indexed Stuart O. Pusey in OSS in 1945. The Yale directory and a Lansdowne school history support a plausible earlier American military and education lead, but do not link that student or WWI officer to the OSS personnel file. A British officer with a similar name is a separate lead.",
        "Compare the signed full name, date of birth and first assignment. Start with RG 226 Entry 210, Box 12, document WN 00401, and the filed OSS dossier."),
    38033: ("Andrew V Puskas", "unlinked Puskas records and printed middle initial",
        "This unnumbered corporal filing is not Andrew B. Puskas's numbered private first class filing. The Army name search yielded multiple records but no agreeing middle initial or independent bridge.",
        "Find original papers naming his middle name, unit and employer."),
    PUSKAS: ("Andrew B Puskas", "matched March 1944 Army card and same-name alternative",
        "The protected field and complete indexed name agree with the March 1944 Army card. A distinct same-name card gives a different protected field and date, so no earlier entry is attributed. The code is a broad semiprofessional category; the clipped note is left literal.",
        "Locate the signed prior-employment statement and transfer date; consult the complete cross-reference."),
    38035: ("August J Pusnik", "Army field and Pennsylvania archival index",
        "The Army field did not match in the scoped file. A Pennsylvania death index gives an exact name but no military or occupational bridge to this filing.",
        "Compare the original identity and employment papers with dated Pennsylvania records."),
    38036: ("Dante I Putignano", "Army field and Italian spelling search",
        "The exact Army field returned no hit. A surname that is also a place name does not identify a person or imply Italian military service.",
        "Find a signed name and branch, and check for an earlier posting or employer."),
    38037: ("Cecil R Putnam", "projectionist namesake and wartime role",
        "The projectionist lead does not connect its name or work to the indexed OSS filing. The record has no public grade or additional field that would bridge this result.",
        "Find the original signed work chronology and dated role."),
    38038: ("Eva B Putnam", "literal Also 335 note and cross-box name check",
        "The visible note reads Also 335. No Putnam with an agreeing name was found in the indexed Box 335 fields; neither the note nor the surname establishes a second identity or career.",
        "Check what the cross-reference denotes in the original file and read the application."),
    38039: ("Jane S Putnam", "SP-5 grade and unlinked same-surname entries",
        "The grade does not reveal the employer, duty or date. The other Putnam filings do not establish a relation or previous affiliation.",
        "Read the original appointment and employment statement."),
    38040: ("Leonard R Putnam", "Army field and Leonard Putnam name variants",
        "No matching protected field was found. Name-only Army cards have different middle initials, and the first-sergeant grade does not choose among them.",
        "Check his signed enlistment, military postings and former workplace."),
    38041: ("Thomas N Putnam", "civilian grade and wartime namesakes",
        "The P-3 grade is retained. Neither the indexed name nor prior namesake leads support an independently linked earlier employer or occupational date.",
        "Check the appointment papers and dated work history."),
    38042: ("Theodore J Putney", "full-name and military/occupation leads",
        "The unnumbered and unranked filing does not bridge the accessible namesake material to a specific earlier role.",
        "Read the original identity papers to establish locality or branch, then pursue a dated employer."),
    EDWARD: ("Edward J Putzell", "separate unnumbered Edward filing and Edwin's signed name",
        "The Putzell institutional evidence identifies Edwin J. Putzell Jr., not the separate Edward filing. The near-name in the same box does not justify moving the law-firm or COI history to Edward.",
        "Find the original files and a direct cross-reference before considering a link."),
    EDWIN: ("Edwin J Putzell", "Harvard Law, Donovan clerkship, COI and Navy/OSS sequence",
        "The Library of Congress and Harvard Law School independently support the earlier clerkship. The National Park Service identifies Edwin in the COI/OSS headquarters secretariat, and archival scholarship also names him in COI. The law firm remains the last documented private employer before that government assignment, not the immediate OSS predecessor.",
        "Find the dated COI appointment, Navy commissioning and individual OSS orders to settle their exact sequence."),
    PUY: ("Louis Puy", "French Assemblée nationale biography and indexed lieutenant",
        "The official French biography includes an exact-name wartime physician with earlier practice in Toulon, but no independently matched service identifier or OSS reference. This is not an established prehistory for the indexed lieutenant.",
        "Check the signed file against French wartime personnel records without assigning the physician's career."),
    38046: ("Florence E Pyatte", "CAF-3 and Pyatte/Pyatt variants",
        "The grade and near-name census leads do not connect a person or employer to the OSS filing. The printed surname is not corrected.",
        "Find a signed locality and dated prior employer in the original file."),
    38101: ("William A Pye", "short field and exact-name Army alternatives",
        "The shortened-field comparison returned no hit. Unrelated Army cards with the same full printed name do not align with the protected field and rank alone does not resolve which, if any, belongs to him.",
        "Find the officer appointment and original personnel file; do not borrow the admiral's biography."),
    38102: ("Choon H Pyen", "Korean romanization variants and official independence index",
        "Romanization variants are discovery leads, not equivalent identities. No signed native-script name or wartime work item was linked to the unnumbered filing.",
        "Seek the original Korean-script name, provenance and first assignment."),
    38103: ("Edwin L Pyle", "short-field comparison and ambiguous CSPP grade",
        "The bounded Army comparison returned no hit. CSPP stays exactly as printed; its expansion, service branch and earlier affiliation are not established.",
        "Check the appointment classification and signed prior-work statement."),
    PYLE: ("Harold P Pyle", "short-field Army candidate with different middle initial",
        "The zero-padded field led to an Army record with a different middle initial. That tentative transformation and the shared first and last names are insufficient for an identity match.",
        "Compare the original index and Army card images; do not transfer the date or coded occupation."),
    38105: ("Elizabeth Pyle-Jones", "indexed hyphenated surname and SP-6 grade",
        "Hyphenated and spaced surname searches do not independently link a same-name result to the filed person. The grade does not establish an employer.",
        "Find a signed surname, locality, appointment date and prior work record."),
    38106: ("Michelle Pynchon", "Bryn Mawr namesake and CAF-2",
        "The college material identifies a postwar namesake under a longer name, without an OSS bridge or established pre-OSS chronology. Neither education nor her later writing is attributed.",
        "Check the signed hiring file and its dates and name variants."),
    PYTLINSKI: ("Ted S Pytlinski", "June 1941 Army entry and metalworking category",
        "The Army card agrees on exact name and nonshared protected field. June 1941 entry precedes formation of COI and OSS. The recorded metalworking category does not select a specific task or an employer.",
        "Find the named metalworking employer and dated wartime posting and OSS transfer."),
}


def verify_inputs(db,archive):
    got=db.execute(
        """SELECT source_page,source_row_number,display_name,COALESCE(notes_raw,'')
           FROM source_records WHERE box_number=? AND archive_location=? ORDER BY source_page,source_row_number""",
        (BOX,LOC)
    ).fetchall()
    want=[(r//100,r%100,CASES[r][0],NOTES.get(r,"")) for r in CASES]
    if got != want:
        raise ValueError("Recheck visually verified Box 626 boundaries and notes.")
    comparisons={
        v["page"]*100+v["row"]:v for v in compare(db,archive,380,381,True,True)["rows"]
        if v["page"]*100+v["row"] in CASES
    }
    if set(comparisons)!=set(ARMY)|NO_HIT|{PYLE}:
        raise ValueError("Recheck which rows support bounded comparisons.")
    for r,data in comparisons.items():
        basis="seven_digit_zero_padded_lead" if r in SHORT else "exact_eight_digit"
        got=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
             for m in data["matches"]]
        want=[("name_agrees",ARMY[r][0],ARMY[r][2],"enlistment")] if r in ARMY else []
        if r==PYLE:
            want=[("middle_disagreement","200240","655","enlistment")]
        if (data["comparison_basis"],data["shared_identifier"],got)!=(basis,False,want):
            raise ValueError(f"Recheck Army comparison at {r}.")


def roles(r):
    if r in ARMY:
        _,day,code,label,page=ARMY[r]
        temporal=EARLY if r==PYTLINSKI else UNCERTAIN
        return [
            result("army","U.S. Army","U.S. Army enlistment","military_assignment",
                "high" if r==PYTLINSKI else "medium",A,"Day recorded on Army card",temporal,
                f"The exact Army card records entry on {day}.",
                "The Army card does not establish the first OSS order, an intervening posting or an immediate transfer.",("army-data","tech"),start=day),
            result(None,None,label+" (Army civilian category)","unknown","medium",A,"Occupation category at Army intake",temporal,
                f"The record gives civilian category {code}, {label.lower()}.",
                "A coded occupational group is not a named workplace, employer or precise task.",("army-data",f"code-{page}")),
        ]
    if r==EDWIN:
        return [
            result("coi","Office of the Coordinator of Information","Headquarters secretariat member",
                "government_assignment","medium",B,"Personal dates unknown; COI preceded OSS in 1941–42","probable_immediate",
                "The National Park Service identifies Putzell as a member of the COI/OSS headquarters secretariat, and an archival study independently includes him in the COI staff.",
                "COI is the likely immediate organizational affiliation. The Navy entry and OSS posting are dated only to 1942 in the Library of Congress summary; the precise order and possible overlap are not established.",
                ("putzell-coi","putzell-soley"),("putzell-loc","putzell-nara"),immediate=True),
            result("harvard","Harvard Law School","Law student","student","high",B,
                "Class year 1938; dates of individual enrollment not recorded",EARLY,
                "Harvard Law School identifies Putzell with the class of 1938. The Library of Congress records that he secured the clerkship before graduating.",
                "This is earlier education, not employment. The class year is not used as an exact enrollment or departure date.",
                ("putzell-hls","putzell-loc"),location=("Cambridge","Massachusetts","United States")),
        ]
    return []


CONTEXT = {
    38031:("army-data",), PUSEY:("pusey-airedale","pusey-yale","pusey-school","pusey-gazette"),
    38033:("army-data",), 38035:("army-data","pusnik-pa"),38036:("army-data",),38040:("army-data",),
    EDWARD:("putzell-loc","putzell-nara"), EDWIN:("donovan-1937",),
    PUY:("puy-assemblee",),38101:("army-data",),38103:("army-data",),PYLE:("army-data",),
    38106:("pynchon-brynmawr",),
}


def documents(db,page,old):
    idx,army,tech,codes=official()
    p=f"{PREFIX}{page}-"
    docs=[
        dict(index_doc(idx,p,page,31 if page==380 else 1,BOX),
             locator="Printed p. 380, rows 31–46" if page==380 else "Printed p. 381, rows 1–7"),
        dict(army,key=p+"army-data",locator=f"Box 626 evidence at printed p. {page}; protected fields withheld"),
        dict(tech,key=p+"tech",locator="Physical images 44–46, Army entry date and civilian occupation fields"),
    ]
    codepage=171 if page==380 else 174
    docs.append(dict(codes,key=p+f"code-{codepage}",stable_url=codes["stable_url"]+f"#page={codepage}",
                     locator=f"Physical codebook image {codepage}"))
    orgs=[existing_org(db,p+"army",ARMY_ID)]

    def add(key,url,title,creator,repo,date,locator,quality,identifier=None):
        doc=source(p+key,url,title,creator,repo,date,locator,quality)
        if identifier:
            doc["archival_identifier"]=identifier
        docs.append(doc)

    if page==381:
        add("pynchon-brynmawr","https://files.core.ac.uk/download/pdf/303060537.pdf#page=29",
            "Bryn Mawr College bulletin",None,"Bryn Mawr College (CORE mirror)",None,
            "Image 29; retrospective institutional namesake only",B)
        return docs,orgs

    renamed={"loc-putzell-b781":"putzell-loc","harvard-putzell-b781":"putzell-hls",
             "nara-record-putzell-b781":"putzell-nara","uam-pusey-b781":"pusey-airedale"}
    docs.extend(dict(d,key=p+renamed[d["key"]]) for d in old["sources"] if d["key"] in renamed)
    orgs.extend((existing_org(db,p+"coi",COI_ID),existing_org(db,p+"harvard",HARVARD_ID)))
    add("putzell-coi",NPS_COI,"Wild Bill Donovan and the Origins of the OSS",
        "John Whiteclay Chambers II","National Park Service",None,
        "Note 55 identifies Putzell in the COI/OSS secretariat and cites his 11 April 1997 oral history.",B,
        "Cited interview: RG 263, OSS Oral History Transcripts, Box 3, pp. 39–40")
    add("putzell-soley","https://www.worldradiohistory.com/BOOKSHELF-ARH/History/Radio-Warfare-L-Soley-1989.pdf#page=77",
        "Radio Warfare: OSS and CIA Subversive Propaganda","Lawrence C. Soley","Praeger (World Radio History mirror)","1989",
        "PDF image 77, printed p. 59, COI recruitment paragraph",C)
    add("donovan-1937","https://archive.dartmouthalumnimagazine.com/article/1937/2/1/class-of-1925",
        "Class of 1925, February 1937","Kenneth B. Hill","Dartmouth Alumni Magazine","1937-02",
        "Frank Brick paragraph; corroborates the contemporary firm name only",C)
    add("pusey-yale",PUSEY_YALE,"Alumni Directory of Yale University Graduates and Non-Graduates",
        "Yale University","Yale University (digitized scan)","1920",
        "Image 198, Yale College list for Stuart O. Pusey; identity lead only",B)
    add("pusey-school",PUSEY_LOCAL,"Lansdowne School and the World War","H. Emilie Groce",
        "H. Emilie Groce (digitized Library of Congress copy)","1919","Printed p. 44; John Stuart Ogilvie Pusey; identity lead only",C)
    add("pusey-gazette","https://www.thegazette.co.uk/London/issue/35857/supplement/263",
        "Supplement to The London Gazette","War Office","The London Gazette","1943-01-12",
        "Printed p. 263, Stuart Pusey; British military namesake lead only",A)
    add("pusnik-pa","https://www.pa.gov/content/dam/copapwp-pagov/en/phmc/documents/archives/research-online/documents/D-74_P-Q-R.pdf#page=131",
        "Pennsylvania death index, 1974, P–R","Pennsylvania Vital Statistics","Pennsylvania State Archives","1974",
        "Image 131, August J Pusnik; identity lead only",A)
    add("puy-assemblee","https://www2.assemblee-nationale.fr/sycomore/fiche/6541",
        "Louis Puy, Biographie de la IVe République","Assemblée nationale","Assemblée nationale (France)",None,
        "Biographical entry 6541, civilian medical work and wartime mobilization of the possible namesake",B)
    return docs,orgs


def revise_putzell(db,bundle,old):
    """Amend existing stable claims; retain the earlier inference as rejected."""
    prior_aff=next(a for a in old["affiliations"] if a["key"]==LAW)
    old_claims=[c for c in old["claims"] if c.get("affiliation_key")==LAW]
    if len(old_claims)!=2:
        raise ValueError("Recheck the two original law-firm claims.")
    verified=db.execute(
        """SELECT a.immediate_pre_oss,a.last_civilian_pre_service,a.end_date
           FROM affiliations a JOIN organizations o USING(organization_id)
           WHERE a.person_id=? AND o.historical_name=? AND a.role_title='legal clerk'""",
        (prior_aff["person_id"],prior_aff["organization_name_as_found"]),
    ).fetchall()
    if verified != [(1,1,"1942")]:
        raise ValueError("Recheck the published law-firm chronology before revising.")
    bundle["organizations"].extend(o for o in old["organizations"] if o["key"]==prior_aff["organization_key"])
    used={s["source_key"] for c in old_claims for s in c["sources"]}
    bundle["sources"].extend(dict(s,access_date=DATE) for s in old["sources"] if s["key"] in used)
    bundle["affiliations"].append(dict(prior_aff,immediate_pre_oss=False,
        end_date=None,pre_oss_temporal_basis=EARLY,
        date_precision="Firm entry reported in 1937; no personal departure date established",
        research_notes=LAW_REJECTION))
    p=PREFIX+"380-"
    for c in old_claims:
        evidence=[*c["sources"],dict(source_key=p+"putzell-coi",support_type="context_only"),
                  dict(source_key=p+"donovan-1937",support_type="context_only")]
        if c["claim_type"]=="immediate_pre_oss_affiliation":
            bundle["claims"].append(dict(c,publication_status="rejected",
                claim_text="The earlier inference of a direct law-firm-to-OSS transition is superseded by documented COI service.",
                evidence_excerpt=None,evidence_paraphrase=LAW_REJECTION,temporal_assessment=LAW_REJECTION,
                match_notes=LAW_REJECTION,sources=evidence))
        else:
            bundle["claims"].append(dict(c,
                claim_text="Donovan, Leisure, Newton and Lumbard was Putzell’s last documented private employer before his wartime government assignment.",
                evidence_paraphrase="Harvard dates his entry to the firm to 1937; his Library of Congress interview collection documents the earlier clerkship.",
                temporal_assessment=LAW_REJECTION,match_notes=LAW_REJECTION,sources=evidence))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes review.")
    db.execute("PRAGMA temp_store=MEMORY")
    verify_inputs(db,archive)
    old=json.loads(OLD.read_text(encoding="utf-8"))
    bundle={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    statuses={PUSKAS:TEMPORAL,PYTLINSKI:TEMPORAL,PYLE:IDENTITY,EDWARD:IDENTITY,EDWIN:EMP}
    identities={PUSEY:H,PUSKAS:H,PYTLINSKI:H,PYLE:AM,EDWARD:AM,EDWIN:CONF}
    for page in (380,381):
        p=f"{PREFIX}{page}-"
        docs,orgs=documents(db,page,old)
        cases={
            r%100:(name,BOX,EMP if r==EDWIN else ARCHIVE,3 if r==PUSKAS else 2,
                 identities.get(r,U),statuses.get(r,ARCHIVE),None,note,"Box 626: "+follow,CONTEXT.get(r,()),roles(r))
            for r,(name,_,note,follow) in CASES.items() if r//100==page
        }
        b=assemble(db,started,completed,docs,orgs,cases,prefix=p,reviewer=REVIEWER,page=page)
        for d in b["sources"]:
            d["access_date"]=DATE
        for a in b["research_attempts"]:
            r=page*100+int(a["key"].rsplit("-",1)[1])
            name,query,note,_=CASES[r]
            a.update(query_text=f'Box 626 documentary review: "{name}"; {query}',
                     query_variant_type="box626_documentary_review",research_notes=note,rejection_reasons=note,
                     candidate_sources_rejected=1 if r in {PUSEY,PUSKAS,38035,EDWARD,PUY,38101,PYLE,38106} else 0)
            if r in {PUSEY,PYLE}:
                keys=("pusey-airedale","pusey-yale","pusey-school","pusey-gazette") if r==PUSEY else ("index","army-data")
                b["claims"].append(dict(key=p+f"identity-lead-{r%100}",person_id=a["person_id"],claim_type="identity",
                    claim_text="An earlier identity candidate remains unverified.",evidence_paraphrase=note,
                    identity_match_assessment=note,match_notes=note,
                    temporal_assessment="No dates or earlier roles from this candidate are attributed.",
                    source_quality=C if r==PUSEY else A,claim_confidence="low",publication_status="withheld_low_confidence",
                    sources=[dict(source_key=p+k) for k in keys]))
        for u in b["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
                (u["person_id"],)).fetchone()
        for k in bundle:
            bundle[k].extend(b[k])
    revise_putzell(db,bundle,old)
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
