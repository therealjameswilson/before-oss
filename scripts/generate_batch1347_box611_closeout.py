"""Box 611: preserve printed notes and separate education, diplomacy and Army entry."""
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

DATE, BOX, LOC = "2026-12-05", 611, "230/86/38/06"
P = "b1347-box611-"
OUT = ROOT / f"research/evidence-box611-closeout_batch-1347_{DATE}.json"
U, PR, H, X, AM = "unresolved","probable","high_confidence","conflicting","ambiguous"
EMP, PRIOR, ID, CON = "verified_employer_found","documented_prewar_employer_found","needs_identity_review","conflicting_sources"
EARLY, UNCERTAIN = "documented_prewar","temporal_relation_uncertain"
ENTRY, RESERVE = "enlistment","enlisted_reserve_corps"
POMRENZE, POOLE, PONTON = 37301,37318,37312

ARMY={
    37302: ("220145","1945-01-22","306","General farmers",172,ENTRY),
    37308: ("110643","1943-06-11","471","Jewelers, watchmakers, goldsmiths, and silversmiths",173,ENTRY),
    PONTON: ("121141","1941-11-12","295","Elevator operators",172,ENTRY),
    37316: ("301042","1942-10-30","992","Students",304,RESERVE),
}
NO_HIT={37246,POMRENZE,37306,37309,37311}
PADDED={37246,POMRENZE,37311}
DISAGREES={37304,37313}
PROBES={
    "37246": "\"Edward C Pomme\" OSS prewar employment second lieutenant",
    "37301": "\"Seymour J Pomrenze\" before National Archives education work 1940 WWII",
    "37302": "\"Jick Pon\" OSS \"Jick\" prewar occupation WWII",
    "37303": "\"John M Pon\" OSS captain prewar 1940 employer",
    "37304": "\"Clayton C Pond\" \"Office of Strategic Services\" before employment",
    "37305": "\"Jeanette Pond\" OSS French \"Jeannette\" wartime employer 1943",
    "37306": "\"William J Pond\" OSS WWII prewar occupation",
    "37307": "\"Dirk Ponderoyen\" OSS wartime Netherlands before military",
    "37308": "\"Curt L Ponger\" OSS before Army 1938 1940 Austria writer journalist",
    "37309": "\"William J Pontarelli\" OSS earlier Army before war employer",
    "37310": "\"Inez M Pontier\" USS OSS wartime CAF-4 occupation",
    "37311": "\"Samuel F Pontier\" OSS WWII before 1941",
    "37312": "\"Ralph Ponton\" OSS Netherlands wartime before employment merchant marine",
    "37313": "\"Floyd S Pool\" OSS WWII early work 1940",
    "37314": "\"Albert B Poole\" OSS CAF-3 wartime occupation",
    "37315": "\"Barbara M Poole\" OSS WWII earlier employer",
    "37316": "\"Burnell Poole\" wartime OSS early Army employment",
    "37317": "\"Corinne M Poole\" OSS 1943 occupation civilian",
    "37318": "\"DeWitt C Poole\" OSS COI Princeton Department of State before 1942 biographical papers",
    "37319": "\"Edward D Poole\" OSS first lieutenant before wartime occupation",
    "37320": "\"Janet Poole\" \"Office of Strategic Services\" before employment wartime",
    "37321": "\"Kenyon Poole\" OSS lieutenant British WWII before employment",
    "37322": "\"Margeret C Poole\" or \"Margaret C Poole\" \"OSS\" CAF 1940 employment"
}
FOLLOW={
    POMRENZE:'"Seymour J. Pomrenze" "University of Chicago" "master" BA Roosevelt City College commencement archivist',
    37302:'"Jick Pon" military intelligence service Army "Pon" Fort Snelling work Army MISLS',
    37308:'"Curt L. Ponger" "jeweler" 1938 1940 1941 business',
    PONTON:'"Ralph Ponton" OR "Ralph F Ponton" OSS Army 1942 military 1940 civilian',
    POOLE:'site:history.state.gov/historicaldocuments "Poole" "Chief of the Division of Russian Affairs" Poole 1921',
    37321:'"Kenyon E Poole" "OSS" "strategic services" Naval lieutenant',
}
# Review outcomes are for the indexed filing, not for each name returned by discovery.
CASES={
    37246: ("Edward C Pomme",U,ARCHIVE,"The seven-character comparison has no hit. The indexed rank alone does not establish a branch or earlier employer.",
            "Compare the full first name and commission in the original file.",()),
    POMRENZE: ("Seymour J Pomrenze",H,EMP,"The NARA biography and collection records establish the archivist's full identity. The published account documents his Chicago master's studies separately from the paid historical-records survey, Archives job and Army entry.",
            "Keep each pathway separate. Establish graduate enrollment dates and the first military unit through primary records.",("pomrenze-nara","pomrenze-foundation","pomrenze-ajhs","army-data")),
    37302: ("Jick Pon",H,TEMPORAL,"The exact protected field and name agree with the January 1945 Army card's agriculture group. Language-school discovery does not establish a pre-service school, farm or unit.",
            "Find the personal OSS appointment, a farm/employer or other card context; do not infer ownership.",()),
    37303: ("John M Pon",U,ARCHIVE,"Same-name leads do not confirm the indexed captain's shortened officer reference. Nearby Jick Pon is a separate person.",
            "Locate the commission and signature before assigning branch or civilian work.",()),
    37304: ("Clayton C Pond",PR,ID,"The private field is shared with an Army result whose surname is transcribed PONF. The Army date is after OSS had ended, and an exact-name veteran memorial does not link his earlier employment or OSS assignment.",
            "Check the original Army image and personnel jacket before assigning any military or civilian activity.",("pond-vlm","army-data")),
    37305: ("Jeanette Pond",U,ARCHIVE,"The French annotation and name variants did not identify a corroborated individual; the note alone is not proof of nationality or of a particular agency.",
            "Read the full extract or appointment and confirm the historical spelling and location.",()),
    37306: ("William J Pond",U,ARCHIVE,"The protected comparison returns no match. Census and veteran namesakes alone cannot identify an early role behind Extract fr.",
            "Follow the parent extract and verify the field from the original jacket.",("army-data",)),
    37307: ("Dirk Ponderoyen",U,ARCHIVE,"Dutch spelling alternatives did not link a candidate to an OSS role or signed service record.",
            "Recover the full name from the original and compare civil or military records on more than name alone.",()),
    37308: ("Curt L Ponger",H,TEMPORAL,"The exact Army card and independent official OSS identification agree. The civilian code describes a multi-trade jewelry and watchmaking category, not one specific specialty or employer.",
            "Find the original work record, first Army assignment and dated OSS posting; exclude later positions from the pre-OSS timeline.",("ponger-nara",)),
    37309: ("William J Pontarelli",U,ARCHIVE,"The printed Army field does not match the merged file. Same-name directory results do not establish wartime identity.",
            "Verify the original field and appointment before linking a period work record.",("army-data",)),
    37310: ("Inez M Pontier",U,ARCHIVE,"CAF-4 and the printed initial are verified, but civilian-appointment and name searches do not name a corroborated earlier institution.",
            "Check the original hiring documents and a fuller name without borrowing namesakes' work histories.",()),
    37311: ("Samuel F Pontier",U,ARCHIVE,"The shortened numeric field yields no auxiliary match. The named alternatives do not corroborate a wartime appointment.",
            "Confirm the full officer or appointment reference, then trace prior work.",("army-data",)),
    PONTON: ("Ralph Ponton",H,TEMPORAL,"The exact protected field and name date Army entry before OSS was established. The elevator-operator category gives no workplace; Netherla remains an incomplete note.",
             "Find the named civilian employer and the first posting before interpreting the geographic annotation.",()),
    37313: ("Floyd S Pool",X,CON,"The protected field yields a substantially different Army name. The incomplete Note rea does not resolve the conflict.",
            "Check the original note and identifier against the Army image; do not attach that card's history.",("army-data",)),
    37314: ("Albert B Poole",U,ARCHIVE,"The printed civilian grade and Extract fr do not identify the parent paperwork. Same-name results lack a dated agency bridge.",
            "Find the parent extract and signed federal appointment before assigning an employer.",()),
    37315: ("Barbara M Poole",U,ARCHIVE,"Same-name directories do not corroborate the middle initial, wartime assignment and earlier work for this unnumbered row.",
            "Read the original appointment and find an independent pre-OSS employer record.",()),
    37316: ("Burnell Poole",H,TEMPORAL,"The matching reserve card gives the Jr. suffix and student classification. It specifies neither a school nor active-duty entry. Nearby surname or family biographies do not establish employment.",
            "Find the school, reserve activation, and what Also Pou refers to before assigning dates or alternate spelling.",()),
    37317: ("Corinne M Poole",U,ARCHIVE,"Period name hits lack a direct wartime identity bridge. Neighboring Poole filings are not corroborators.",
            "Check the original personnel form and signed civilian appointment.",()),
    POOLE: ("DeWitt C Poole",H,PRIOR,"Signed State Department records attest DeWitt C. Poole Jr.'s earlier Moscow consular work and leadership of Russian Affairs. These do not displace the separately documented Princeton and immediate predecessor roles.",
            "Find precise appointment and cessation dates in the Foreign Service records, then test the 1939–41 gap without inferring a new employer.",("poole-consul","poole-division","poole-recollections")),
    37319: ("Edward D Poole",U,ARCHIVE,"The first lieutenant grade and Also Pov remain printed clues. Available name candidates do not match the short protected field and individual OSS appointment.",
            "Find the original alternate-name note and commission before attributing a work history.",()),
    37320: ("Janet Poole",U,ARCHIVE,"The unnumbered name and available leads do not identify a particular OSS appointee or prior job.",
            "Locate the personnel appointment and fuller name, then corroborate with a relevant period source.",()),
    37321: ("Kenyon Poole",AM,ID,"Northwestern's Kenyon E. Poole papers are a promising distinct-name candidate, but the finding aid was inaccessible here. Available records do not match him to the indexed lieutenant.",
            "Find the actual Extract fr or signed officer record before giving this profile the economist's academic history.",("kenyon-aid",)),
    37322: ("Margeret C Poole",U,ARCHIVE,"The page spells Margeret and gives CAF-5. Searches for Margaret and Margeret do not connect a particular earlier employer or appointment.",
            "Read the signed civilian file before normalizing the given-name spelling or attaching a namesake.",()),
}


def check_scope(db,archive):
    rows=db.execute("SELECT source_page*100+source_row_number FROM source_records WHERE box_number=? ORDER BY 1",(BOX,)).fetchall()
    if [r for r, in rows]!=list(CASES) or set(PROBES)!={str(r) for r in CASES}:
        raise ValueError("Box 611 membership or query roster changed.")
    matches={r["page"]*100+r["row"]:r for r in compare(db,archive,372,373,True,True)["rows"]
             if r["page"]*100+r["row"] in CASES}
    if set(matches)!=set(ARMY)|NO_HIT|DISAGREES:
        raise ValueError("Army comparison set changed.")
    for r,item in matches.items():
        basis="seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit"
        if (item["comparison_basis"],item["shared_identifier"])!=(basis,False):
            raise ValueError(f"Unexpected Army comparison basis at {r}.")
        got=[(x["name_alignment"],x["army_entry_date_code"],x["civilian_occupation_code"],x["private_card_context"]["layout"])
             for x in item["matches"]]
        if r in ARMY:
            code,_,occ,_,_,layout=ARMY[r]
            if got!=[("name_agrees",code,occ,layout)]:
                raise ValueError(f"Army evidence changed for {r}.")
        elif r in DISAGREES:
            if [x[0] for x in got]!=["name_conflict"]:
                raise ValueError(f"Recheck Army name discrepancy at {r}.")
        elif got:
            raise ValueError(f"Recheck previously missing Army record at {r}.")


def roles(row):
    if row in ARMY:
        _,day,code,label,image,layout=ARMY[row]
        prior=row==PONTON
        basis=EARLY if prior else UNCERTAIN
        reserve=layout==RESERVE
        title="Enlisted Reserve Corps entry" if reserve else "U.S. Army enlistment"
        note=("Reserve entry does not establish activation." if reserve
              else "The first unit and individual transfer to OSS are not documented by this card.")
        return [
            result("army","U.S. Army",title,"military_assignment","high" if prior else "medium",A,"day",basis,
                   f"The linked Army card records {title} on {day}.",note,("army-data","tech"),start=day),
            result(None,None,label+" (Army civilian category)","student" if code=="992" else "unknown","medium",A,
                   "unknown",basis,f"The same Army entry records civilian category {code}: {label}.",
                   "The category does not identify an employer, school, specialist role, or period of activity.",
                   ("army-data",f"code-{image}"),("tech",)),
        ]
    if row==POMRENZE:
        return [result("chicago","University of Chicago","Graduate student in history","student","high",B,
                       "Before wartime assignment; precise years not established",EARLY,
                       "The National Archives biography documents Pomrenze’s history master's degree at the University of Chicago and further work toward a doctorate.",
                       "Study is not employment; doctoral completion and exact attendance dates are not asserted.",
                       ("pomrenze-nara",),("pomrenze-foundation",),location=("Chicago","Illinois","United States"))]
    if row==POOLE:
        return [
            result("state","United States consulate at Moscow","United States consul at Moscow","government_assignment","confirmed",A,
                   "Attested September 4, 1918; complete term not established",EARLY,
                   "Published State Department correspondence signed by DeWitt C. Poole Jr. documents him as the American consul at Moscow in September 1918.",
                   "The dated correspondence verifies the posting on that date, not its beginning or end.",
                   ("poole-consul",),("poole-recollections",),location=("Moscow",None,"Russia")),
            result("state","Department of State, Division of Russian Affairs","Chief of the Division of Russian Affairs","government_assignment","confirmed",A,
                   "Attested December 27, 1921; complete term not established",EARLY,
                   "The published December 1921 memorandum identifies D. C. Poole as chief of the State Department's Division of Russian Affairs.",
                   "This Washington posting is distinct from his earlier consular work; the posting dates do not establish an immediate role before OSS.",
                   ("poole-division",),location=("Washington","District of Columbia","United States")),
        ]
    return []


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes research.")
    db.execute("PRAGMA temp_store=MEMORY")
    check_scope(db,archive)
    idx,army,tech,codes=official()
    reviewer="Before OSS: Box 611 documentary review"
    out={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    for page,first,last in ((372,46,46),(373,1,22)):
        p=f"{P}{page}-"
        docs=[
            dict(index_doc(idx,p,page,first,BOX),locator=f"Printed p. {page}, rows {first}–{last}; protected fields withheld"),
            dict(army,key=p+"army-data",locator="Box 611 private protected-field comparison"),
        ]
        orgs=[]
        if page==373:
            docs.extend([dict(tech,key=p+"tech",locator="Army entry, reserve layout, and civilian-classification fields"),
                         *[dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                                locator=f"Physical codebook image {img}") for img in (172,173,304)]])
            def doc(key,url,title,author,pub,date,locator,quality,archive=None):
                docs.append(dict(source(p+key,url,title,author,pub,date,locator,quality),archival_identifier=archive))
            doc("pomrenze-nara","https://text-message.blogs.archives.gov/2013/12/19/seymour-j-pomrenze-a-national-archives-monuments-man/",
                "Seymour J. Pomrenze: A National Archives Monuments Man","Greg Bradsher","National Archives","2013-12-19",
                "Biographical paragraphs on University of Chicago, WPA, Archives and Army",A)
            doc("pomrenze-foundation","https://www.mmwf.org/monuments-men-and-women/sholom-seymour-pomrenze",
                "Colonel Sholom (Seymour) J. Pomrenze",None,"Monuments Men and Women Foundation",None,
                "Biography, education and civilian-to-Army chronology; corroborative summary rather than independent personnel dossier",B)
            doc("pomrenze-ajhs","https://ajhs.org/colonel-seymour-j-pomrenze-a-life-dedicated-to-saving-history/",
                "Colonel Seymour J. Pomrenze: A Life Dedicated to Saving History",None,"American Jewish Historical Society",None,
                "Collection context, Colonel Seymour J. Pomrenze Papers; not an attendance transcript",B,"P-933")
            doc("ponger-nara","https://www.archives.gov/iwg/declassified-records/rg-263-cia-records/rg-263-krichbaum.html",
                "RG 263 Detailed Report, Wilhelm Krichbaum",None,"National Archives",None,
                "Context identifying Curt Ponger as a former OSS officer; no earlier employer asserted",A)
            doc("pond-vlm","https://www.vlm.cem.va.gov/CLAYTONCPOND/3A44B",
                "Clayton C. Pond memorial page",None,"U.S. Department of Veterans Affairs",None,
                "Same-name veteran memorial; not an OSS or Army card identity bridge",A)
            doc("poole-consul","https://history.state.gov/historicaldocuments/frus1918Russiav01/d626",
                "The Consul at Moscow (Poole) to the Secretary of State","DeWitt C. Poole Jr.","U.S. Department of State, Office of the Historian",
                "1918-09-04","FRUS, 1918, Russia, vol. I, document 626 and enclosure",A,"FRUS 1918 Russia I, doc. 626")
            doc("poole-division","https://history.state.gov/historicaldocuments/frus1921v02/d793",
                "The Chief of the Division of Russian Affairs (Poole) to the Secretary of State","D. C. Poole","U.S. Department of State, Office of the Historian",
                "1921-12-27","FRUS, 1921, vol. II, document 793; heading names the function",A,"FRUS 1921 II, doc. 793")
            doc("poole-recollections","https://muse.jhu.edu/book/36958","An American Diplomat in Bolshevik Russia",
                "DeWitt Clinton Poole; edited by Lorraine M. Lees and William S. Rodner","University of Wisconsin Press / Project MUSE","2014",
                "Publisher's description of the oral history, including Moscow arrival; first-person chapter text not used",B)
            doc("kenyon-aid","https://findingaids.library.northwestern.edu/repositories/6/resources/288",
                "Kenyon E. Poole (1909–1988) Papers",None,"Northwestern University Libraries",None,
                "Public discovery title only; finding aid returned an access error, not an identity source",B)
            orgs.extend([existing_org(db,p+"army",ARMY_ID),
                         existing_org(db,p+"state","4d2fbb5f-218d-5445-b7b3-4c2fd22f0286"),
                         existing_org(db,p+"chicago","f2c878b0-ee44-573d-ab30-7e4282bc85e5")])
        rows={}
        for r,(name,identity,target,assessment,follow,context) in CASES.items():
            if r//100!=page:
                continue
            if r==37246:
                context+=("army-data",)
            old={POMRENZE:EMP,POOLE:PRIOR,37313:CON}.get(r,ARCHIVE)
            rows[r%100]=(name,BOX,old,3 if r==37316 else 1,identity,target,None,assessment,
                         f"Box {BOX}, {LOC}: {follow}",context,roles(r))
        b=assemble(db,started,completed,docs,orgs,rows,page=page,prefix=p,reviewer=reviewer)
        for d in b["sources"]:
            d["access_date"]=DATE
        for a in b["research_attempts"]:
            r=page*100+int(a["key"].rsplit("-",1)[-1])
            a.update(query_variant_type="box611_documentary_review",research_notes=CASES[r][3],rejection_reasons=CASES[r][3],
                     query_text="; ".join([PROBES[str(r)],*([FOLLOW[r]] if r in FOLLOW else [])]))
        for update in b["person_updates"]:
            update["archival_review_priority"],update["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
                (update["person_id"],)).fetchone()
        for key in out:
            out[key].extend(b[key])
    return dict(bundle_version=P+"v1",reviewer=reviewer,**out)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
