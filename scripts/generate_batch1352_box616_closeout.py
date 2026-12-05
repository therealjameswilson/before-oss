"""Box 616: document civilian and federal sequences without inferring a personal OSS transfer."""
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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, LOCATION = "2026-12-05", 616, "230/86/38/06"
PREFIX = "b1352-box616-"
OUT = ROOT / f"research/evidence-box616-closeout_batch-1352_{DATE}.json"
U, H, X = "unresolved", "high_confidence", "conflicting"
EARLY, UNCERTAIN = "documented_prewar", "temporal_relation_uncertain"
POWER, JOHN, STUART, JUSTIN, LOUIS, RICHARD = 37538, 37539, 37540, 37543, 37544, 37546
WALTER_E, WALTER_LT, POYANT, POYNTER = 37603, 37604, 37607, 37608
ARMY = {
    JUSTIN: ("240642", "1942-06-24", "480", "Tinsmiths, coppersmiths and sheet metal workers", 174),
    RICHARD: ("150942", "1942-09-15", "056", "Photographers", 171),
    POYANT: ("130443", "1943-04-13", "137", "Stenographers and typists", 171),
}
PADDED = {JOHN, STUART, WALTER_LT}
NO_HIT = {STUART, LOUIS, WALTER_LT}
OBSERVED = set(ARMY) | NO_HIT | {JOHN, WALTER_E}
OLD_375 = "evidence-page375-powell-powers-review_batch-771_2026-10-13.json"
OLD_376 = "evidence-page376-powers-pratt-review_batch-772_2026-10-13.json"
POWER_COMPANY = "eugene-power-umi-b771"
PRESS = "poynter-occrbar-b772"
TIMES = "poynter-times-b772"
JOBS = (
    ("kokomo", "Kokomo (Ind.) Dispatch", "Kokomo Dispatch", "Kokomo", "Indiana"),
    ("columbus", "Columbus (Ohio) Citizens", "The Columbus Citizen", "Columbus", "Ohio"),
    ("minneapolis", "Minneapolis (Minn.) Star", "Minneapolis Star", "Minneapolis", "Minnesota"),
    ("washington", "Washington (D.C.) Daily News", "Washington Daily News", "Washington", "District of Columbia"),
    ("clearwater", "Clearwater (Fla.) Sun", "Clearwater Sun", "Clearwater", "Florida"),
)

# Each review retains the prior filing identity; no same-name merge is permitted here.
CASES = {
    POWER: ("Eugene B Power", H, "documented_prewar_employer_found", "documented_prewar_employer_found", 4,
            ["Eugene Barnum Power"],
            "The University of Michigan connects Eugene Barnum Power, its 1927 and 1930 graduate, the microfilm firm he founded, and wartime OSS. The Clements Library uses the period name University Microfilms, Inc.",
            "Find the personal OSS appointment and the end date of civilian work; do not treat the confirmed 1938 founding as a verified immediate transition.",
            ("ross", "clements"), '"Eugene Barnum Power" OSS; "Eugene B Power" University Microfilms incorporation 1938; Eugene Power Michigan 1927 1930'),
    JOHN: ("John L Power", U, ARCHIVE, ARCHIVE, 4, [],
           "The seven-digit comparison-only candidate agrees on name but its October 1945 date is after OSS dissolution. It is not assigned to the indexed filing or used as pre-OSS evidence.",
           "Find the original grade and entry or transfer record; do not extend the protected number on the printed line.",
           ("army-data",), '"John L Power" "Office of Strategic Services"; "John L. Power" OSS Army T/5 WWII'),
    STUART: ("Stuart E Power", U, ARCHIVE, ARCHIVE, 4, [],
             "The padded comparison yielded no match. The note reads Extract fr and does not identify the parent record in full.",
             "Locate the original extract and its parent file; recover full name and appointment before attributing any employer.",
             ("army-data",), '"Stuart E Power" OSS; "Stuart E. Power" WWII Army; "Stuart E. Powers" OSS'),
    37541: ("George H Powers", U, ARCHIVE, ARCHIVE, 4, [],
            "Wartime exact-name leads do not establish a direct link to this filing; a shared name does not identify an employer.",
            "Find a dated appointment and full name before following civilian job leads.", (), '"George H Powers" "Office of Strategic Services"; "George H. Powers" OSS Army WWII'),
    37542: ("John B Powers", U, ARCHIVE, ARCHIVE, 4, [],
            "The unnumbered filing cannot be attributed to a wartime same-name candidate without a branch, appointment, or another corroborating identifier.",
            "Read the original name and entry paperwork; do not conflate with John L. Power.", (), '"John B Powers" "Office of Strategic Services"; "John B. Powers" OSS WWII employer'),
    JUSTIN: ("Justin J Powers", H, ARCHIVE, TEMPORAL, 4, [],
             "Exact protected field and name support the June 1942 Army card. Its civilian group covers several metalworking trades, and the card does not name his workplace or first OSS assignment.",
             "Compare Army-to-OSS orders and look for an application naming the employer.", (), '"Justin J Powers" OSS metal work; "Justin J. Powers" 1942 Army tinsmith'),
    LOUIS: ("Louis W Powers", U, ARCHIVE, ARCHIVE, 4, [],
            "The exact protected field yielded no hit in the pinned Army file; similar names did not resolve the indexed filing.",
            "Check the signed spelling, commissioning papers and original identifier.", ("army-data",), '"Louis W Powers" OSS; "Louis W. Powers" Army WWII'),
    37545: ("Margaret Powers", U, ARCHIVE, ARCHIVE, 4, [],
            "The printed Also Van note is truncated. Search candidates do not establish a full alternate surname or a named earlier employer.",
            "Read the full filing cross-reference before asserting a variant or matching a civilian history.", (), '"Margaret Powers" "Office of Strategic Services"; "Margaret Powers" OSS WWII Van'),
    RICHARD: ("Richard W Powers", H, ARCHIVE, TEMPORAL, 4, [],
              "Full name and protected-field agreement identify the September 1942 Army card. Its photographers classification supplies no studio, newspaper, or service assignment. The index reads One fold.",
              "Find the named civilian employer and first OSS assignment; do not expand the filing note into a career fact.", (), '"Richard W Powers" OSS photographer; "Richard W. Powers" 1942 photographer Army'),
    37601: ("Steele Powers", U, ARCHIVE, ARCHIVE, 3, [],
            "The wartime namesake and prisoner-of-war leads are insufficient to link a person to the unnumbered filing.",
            "Obtain branch or appointment evidence before adopting any same-name biography.", (), '"Steele Powers" OSS; "Steele Powers" Army prisoner WWII occupation'),
    37602: ("Thomas E Powers", U, ARCHIVE, ARCHIVE, 3, [],
            "The indexed name and initial do not distinguish the wartime namesakes or establish any earlier employment.",
            "Recover full middle name and wartime assignment from the original file.", (), '"Thomas E Powers" "Office of Strategic Services"; "Thomas E. Powers" OSS WWII'),
    WALTER_E: ("Walter E Powers", X, "conflicting_sources", "conflicting_sources", 3, [],
               "The exact protected field points to an Army card for Walter Powers Jr. rather than Walter E. Powers. The initial and suffix discrepancy stays unresolved, and no chronology or occupation is adopted. There is no linkage to the other Walter filing.",
               "Compare both originals and a signed full name before resolving the discrepancy or transferring any claims.",
               ("army-data",), '"Walter E Powers" OSS; "Walter Powers Jr" OSS Army WWII'),
    WALTER_LT: ("Walter Powers", U, ARCHIVE, ARCHIVE, 3, [],
                "The indexed first lieutenant has no comparison hit in the padded search. Neither the neighboring name nor the other Army candidate proves shared identity.",
                "Find first lieutenant commission and full name; keep the two filings separate.", ("army-data",), '"Walter Powers" "Office of Strategic Services" first lieutenant; "Walter Powers" OSS 1st Lt WWII'),
    37605: ("William F Powers", U, ARCHIVE, ARCHIVE, 3, [],
            "No inspected evidence tied an exact initial and wartime employment to this unnumbered filing.",
            "Find the signed appointment or assignment before attributing a namesake’s career.", (), '"William F Powers" "Office of Strategic Services"; "William F. Powers" OSS prior occupation WWII'),
    37606: ("Tekla Powlack", U, ARCHIVE, ARCHIVE, 3, [],
            "The index has Also 347. That cross-reference is not a biography, and variant-spelling leads do not establish an earlier affiliation.",
            "Compare the cross-referenced Box 347 jacket and confirm the signed spelling before combining files.", (), '"Tekla Powlack" OSS; "Tekla Powlack" OR "Tekla Powlak" wartime employment'),
    POYANT: ("Armand R Poyant", H, ARCHIVE, TEMPORAL, 5, [],
             "Fairhaven’s alumni list and WWII honor roll give the full indexed name. His obituary independently links Fairhaven, the Army and OSS; the exact Army card dates enlistment to April 1943. The school list dates his class, not a job.",
             "Find a named civilian employer and dated first OSS orders. Do not backdate the later work named by the alumni publication.",
             ("fairhaven-roll", "poyant-obit"), '"Armand R Poyant" OSS stenographer; "Armand R. Poyant" Fairhaven 1942 high school'),
    POYNTER: ("Nelson P Poynter", H, "verified_employer_found", "verified_employer_found", 3, [],
              "Institutional career histories and official records connect the distinctive name to the St. Petersburg Times, the inter-American Press Section and Donovan’s Foreign Information Service. The latter is not itself a personal OSS transfer.",
              "Find a dated personal OSS appointment or transfer; do not use the FIS agency reorganization as evidence of a personal move.",
              ("gazetteer", "rg208"), '"Nelson Poynter" OSS FIS 1941 Donovan; "Nelson Poynter" before St Petersburg Times Kokomo Yale Indiana 1924'),
}


def check_scope(db, archive):
    rows = db.execute("""SELECT source_page*100+source_row_number,archive_location
        FROM source_records WHERE box_number=? ORDER BY 1""", (BOX,)).fetchall()
    if rows != [(r, LOCATION) for r in CASES]:
        raise ValueError("Box 616 printed coordinates or location changed.")
    hits = {r["page"]*100+r["row"]: r for r in compare(db, archive, 375, 376, True, True)["rows"]
            if r["page"]*100+r["row"] in CASES}
    if set(hits) != OBSERVED:
        raise ValueError("Box 616 protected-field coverage changed.")
    for r, item in hits.items():
        basis = "seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit"
        if (item["comparison_basis"], item["shared_identifier"]) != (basis, False):
            raise ValueError(f"Changed comparison basis at {r}.")
        matches = [(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],
                    m["private_card_context"]["layout"]) for m in item["matches"]]
        if r in ARMY:
            raw, _, code, _, _ = ARMY[r]
            expected = [("name_agrees", raw, code, "enlistment")]
        elif r == JOHN:
            expected = [("name_agrees", "131045", "022", "enlistment")]
        elif r == WALTER_E:
            if [m[0] for m in matches] != ["middle_disagreement"]:
                raise ValueError("Recheck the Walter E. Powers conflict.")
            continue
        else:
            expected = []
        if matches != expected:
            raise ValueError(f"Recheck Army card at {r}.")
    pair, = db.execute("""SELECT count(DISTINCT person_id) FROM source_records
        JOIN person_source_links USING(source_record_id)
        WHERE source_page=376 AND source_row_number IN (3,4)""").fetchone()
    if pair != 2:
        raise ValueError("Walter Powers filings must remain separate.")


def roles(r):
    records = []
    if r in ARMY:
        _, day, code, label, image = ARMY[r]
        records.extend([
            result("army", "U.S. Army", "U.S. Army enlistment", "military_assignment", "medium", A, "day", UNCERTAIN,
                   f"The linked Army card records U.S. Army enlistment on {day}.",
                   "After OSS was established; no first assignment, transfer, or individual reporting date is evidenced.",
                   ("army-data", "tech"), start=day),
            result(None, None, label+" (Army civilian category)", "unknown", "medium", A, "unknown", UNCERTAIN,
                   f"The matched Army card records civilian category {code}: {label}.",
                   "A broad civilian classification is not proof of a particular workplace, job dates, or exact duties.",
                   ("army-data", f"code-{image}"), ("tech",)),
        ])
    if r == POYANT:
        records.append(result("fairhaven", "Fairhaven High School", "Student, class of 1942", "student", "high", B,
            "Class year; enrollment dates not stated", EARLY, "Fairhaven High School’s alumni list places Armand R. Poyant in the class of 1942.",
            "This is school attendance before his documented 1943 Army entry, not a paid job. His obituary describes Army service followed by OSS; the first OSS date is unknown.",
            ("fairhaven-alumni",), ("fairhaven-roll", "poyant-obit"), end="1942", location=("Fairhaven","Massachusetts","United States")))
    if r == POWER:
        records.append(result("um", "University of Michigan", "Undergraduate and business graduate student", "student", "high", B,
            "B.A. 1927; M.B.A. 1930; enrollment start dates not stated", EARLY,
            "The university identifies Power as its 1927 B.A. and 1930 M.B.A. graduate.",
            "Degree years do not establish continuous enrollment or university employment.", ("ross",), end="1930",
            location=("Ann Arbor","Michigan","United States")))
    if r == POYNTER:
        records.extend([
            result("fis", "Foreign Information Service", "Foreign Information Service official", "government_assignment", "high", A,
                "Attested in December 1941 and January 1942; appointment and departure dates unstated", EARLY,
                "Official Foreign Information Service memoranda address Poynter in December 1941 and January 1942; institutional sources place him in the Donovan organization.",
                "Both records precede OSS’s creation. FIS functions later went to the Office of War Information; neither that agency history nor these memoranda prove Poynter’s personal transfer.",
                ("fis-dec", "fis-jan", "hall"), ("rg208",), location=("Washington","District of Columbia","United States")),
            result("times", "St. Petersburg Times", "General manager", "employment", "medium", B,
                "Appointed in 1938; became editor in 1939", EARLY,
                "The Indiana Journalism Hall of Fame identifies general manager as Poynter’s 1938 job at the St. Petersburg Times, before his editorship.",
                "Keep the earlier management role separate from the subsequent editorship. This does not date the final government transition.",
                ("hall",), start="1938", end="1939", location=("St. Petersburg","Florida","United States")),
            result("indiana", "Indiana University", "Undergraduate student", "student", "high", B,
                "B.A. 1924 according to the university; Hall of Fame gives 1925", EARLY,
                "Two Indiana University records identify Poynter as a 1924 graduate.",
                "The degree-granting university is preferred for the degree date. The Indiana Journalism Hall of Fame gives 1925. No paid university position is inferred.",
                ("iu-honors","iu-media"), ("hall",), end="1924", location=("Bloomington","Indiana","United States")),
            result("yale", "Yale University", "Graduate student in economics", "student", "high", B,
                "Master’s degree in 1927; entry date unknown", EARLY,
                "Indiana University’s honors record and the Indiana Journalism Hall of Fame document Poynter’s 1927 master’s degree at Yale.",
                "A degree is not evidence of employment at Yale.", ("iu-honors", "hall"), end="1927",
                location=("New Haven","Connecticut","United States")),
        ])
        for key, found, _, city, region in JOBS:
            records.append(result(key, found, None, "employment", "medium", B,
                "Earlier newspaper career before 1938; individual dates not stated", EARLY,
                f"The Indiana Journalism Hall of Fame lists {found} among Poynter’s earlier newspaper employers.",
                "The career history does not assign a specific job title or date to this newspaper. The institutional spelling is preserved.",
                ("hall",), {"minneapolis":("iu-honors",),"washington":("iu-honors",),
                            "columbus":("columbus-title",)}.get(key,()),
                location=(city,region,"United States")))
    return records


def make_org(key, name, typ, sector, city, region, notes):
    return dict(key=key, canonical_name=name, historical_name=name, organization_type=typ, sector=sector,
                city=city, state_or_region=region, country="United States", normalization_notes=notes)


def documents(db, page, old):
    p = f"{PREFIX}{page}-"
    idx, army, tech, codes = official()
    start,end = (38,46) if page == 375 else (1,8)
    docs = [
        dict(index_doc(idx,p,page,start,BOX),locator=f"Printed p. {page}, rows {start}–{end}; protected fields withheld"),
        dict(army,key=p+"army-data",locator="Box 616 protected-field comparisons; numbers withheld"),
        dict(tech,key=p+"tech",locator="Army entry and civilian-classification fields"),
    ]
    docs.extend(dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                     locator=f"Physical codebook image {img}") for img in ((171,174) if page == 375 else (171,)))
    orgs = [existing_org(db,p+"army",ARMY_ID)]
    def doc(key, url, title, author, publisher, date, locator, grade, identifier=None):
        d = source(p+key,url,title,author,publisher,date,locator,grade)
        if identifier:
            d["archival_identifier"] = identifier
        docs.append(d)
    if page == 375:
        orgs.append(existing_org(db,p+"um","4ee8a858-3cd1-5a2d-94a7-0d3c7a3fdb3a"))
        doc("ross","https://michiganross.umich.edu/news/celebrating-century-exceptional-michigan-ross-graduates",
            "Celebrating a Century of Exceptional Michigan Ross Graduates","Chelsea Liddy Pivtorak","University of Michigan Ross School of Business",
            "2024-03-15","1930s section, Eugene Barnum Power; degrees and wartime service",B)
        doc("clements","https://clements.umich.edu/timeline/march-1940-clements-acquires-microfilms-of-18th-century-magazines/",
            "March 1940: Clements Acquires Microfilms of 18th-Century Magazines",None,"William L. Clements Library, University of Michigan",
            None,"1938 founding and period company name in 1940 collecting chronology",B)
    else:
        old_docs = {d["key"]:d for d in old["sources"]}
        docs.append(dict(old_docs["ijhf-poynter-b772"],key=p+"hall",author_creator="W. Stephen Hart"))
        doc("columbus-title","https://www.loc.gov/item/sn85042556/","Columbus Citizen-Journal (Columbus, Ohio) 1959–1985",
            "Library of Congress","Library of Congress",None,
            "Preceding titles: The Columbus Citizen (1899–1959); title context only, not evidence of the employment",A,"LCCN sn85042556")
        doc("fairhaven-alumni","https://millicentlibrary.org/sites/millicentlibrary.org/files/attachments/AboutOurHighSchool-1954.pdf#page=30",
            "About Our High School",None,"Fairhaven High School / Millicent Library","1954",
            "PDF image 30, Alumni by school class: Armand R. Poyant, 1942",B)
        doc("fairhaven-roll","https://millicentlibrary.org/fairhaven-honor-roll-world-war-ii",
            "Fairhaven Honor Roll, World War II",None,"Millicent Library",None,"Armand R. Poyant entry",B)
        doc("poyant-obit","https://www.legacy.com/us/obituaries/washingtonpost/name/armand-poyant-obituary?id=6063435",
            "Armand R. Poyant obituary",None,"The Washington Post","2016","Opening biography: Fairhaven and wartime Army and OSS",B)
        doc("iu-honors","https://honorsandawards.iu.edu/awards/honoree/714.html","Nelson Poynter",
            None,"Indiana University, University Honors and Awards",None,"Undergraduate degree, Yale graduate degree and newspaper career",B)
        doc("iu-media","https://mediaschool.indiana.edu/alumni/awards/recipients/nelson-poynter.html","Nelson Poynter",
            None,"Indiana University Media School",None,"Distinguished alumni biography: graduation year",B)
        doc("gazetteer","https://www.archives.gov/research/guide-fed-records/groups/229.html",
            "Records of the Office of Inter-American Affairs",None,"National Archives and Records Administration",None,
            "RG 229.1 administrative history; official agency names",A)
        doc("rg208","https://www.archives.gov/research/guide-fed-records/groups/208.html",
            "Records of the Office of War Information",None,"National Archives and Records Administration",None,
            "RG 208 administrative history and Foreign Information Service records; institutional transfer only",A)
        doc("fis-dec","https://text-message.blogs.archives.gov/2018/08/07/the-importance-of-australia-1941/",
            "The Importance of Australia, 1941","David Langbart; memorandum by Estelle Frankfurter","National Archives and Records Administration","2018-08-07",
            "Reproduced FIS memorandum to Poynter dated December 1, 1941",A,"RG 208, NC-148-353A; NAID 1013120")
        doc("fis-jan","https://text-message.blogs.archives.gov/2018/07/12/british-opinion-about-the-united-states-after-pearl-harbor/",
            "British Opinion about the United States after Pearl Harbor","David Langbart; covering memorandum by Estelle Frankfurter","National Archives and Records Administration","2018-07-12",
            "Reproduced FIS memorandum to Poynter dated January 28, 1942",A,"RG 208, NC-148-353A; NAID 1013120")
        orgs.extend(existing_org(db,p+k,oid) for k,oid in (
            ("fis","80673d7f-1048-5e23-b526-3377e0cb13f2"),
            ("indiana","ecd82ddd-7273-5a66-bce2-f0adbc172dd5"),
            ("yale","918dedde-f9d1-5db1-8304-5c218a06b9b5"),
            ("washington","511e2f83-a972-5b59-a21c-75bbdad83e65"),
        ))
        orgs.append(make_org(p+"fairhaven","Fairhaven High School","secondary school","academia_and_research",
                             "Fairhaven","Massachusetts","Cited for student attendance, not school employment."))
        for k, found, name, city, region in JOBS:
            if k != "washington":
                org = make_org(p+k,name,"newspaper","journalism_and_media",city,region,
                    "Earlier newspaper as named by the Indiana Journalism Hall of Fame; no successor relationship assumed.")
                if k == "columbus":
                    org.update(aliases=[found],active_dates="1899–1959",
                        normalization_notes="The Library of Congress establishes the singular historical title. The Hall of Fame’s plural is retained as found in the employment source.")
                orgs.append(org)
    return docs, orgs


def revise_prior(out, older, updates):
    """Add evidence to the existing stable records rather than publishing duplicate roles."""
    for old in older:
        revised = [a for a in old["affiliations"] if a["key"] in updates]
        orgkeys = {a["organization_key"] for a in revised}
        out["organizations"].extend(o if o["key"] != "university-microfilms-b771" else dict(
            o,historical_name="University Microfilms, Inc.",
            normalization_notes="Period name attested by the Clements Library. Later University Microfilms International is retained as a search alias, not substituted for the 1938 name.")
            for o in old["organizations"] if o["key"] in orgkeys)
        needed = set()
        for a in revised:
            aff, text, assessment, new_sources = updates[a["key"]]
            out["affiliations"].append(dict(a,**aff) | {"research_notes":assessment})
            c = next(v for v in old["claims"] if v.get("affiliation_key") == a["key"])
            needed.update(s["source_key"] for s in c["sources"])
            out["claims"].append(dict(c,claim_type="last_civilian_pre_service" if a["key"] != PRESS else "other_pre_oss_affiliation",
                claim_text=text,evidence_paraphrase=text,temporal_assessment=assessment,match_notes=assessment,
                sources=c["sources"]+[dict(source_key=k) for k in new_sources]))
        out["sources"].extend(d for d in old["sources"] if d["key"] in needed)


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Completion precedes research.")
    db.execute("PRAGMA temp_store=MEMORY")
    check_scope(db,archive)
    old375,old376 = [json.loads((ROOT/"research"/path).read_text(encoding="utf-8")) for path in (OLD_375,OLD_376)]
    out = {k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    reviewer = "Before OSS: Box 616 documentary review"
    for page,older in ((375,old375),(376,old376)):
        p = f"{PREFIX}{page}-"
        docs,orgs = documents(db,page,older)
        cases = {r%100:(name,BOX,prior,attempt,identity,new,variants,match,f"Box 616: {next_step}",context,roles(r))
                 for r,(name,identity,prior,new,attempt,variants,match,next_step,context,_) in CASES.items() if r//100 == page}
        b = assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer=reviewer)
        if page == 376:
            # Do not create a second organization for the paper where he later became editor.
            for a in b["affiliations"]:
                if a["organization_key"] == p+"times":
                    a["organization_key"] = "times-publishing-b772"
        for d in b["sources"]:
            d["access_date"] = DATE
        for a in b["research_attempts"]:
            r = page*100+int(a["key"].rsplit("-",1)[-1])
            a.update(query_text=CASES[r][-1],query_variant_type="box616_documentary_review",
                     research_notes=CASES[r][6],rejection_reasons=CASES[r][6])
        for u in b["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"] = db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
                (u["person_id"],)).fetchone()
        for k in out:
            out[k].extend(b[k])
    revise_prior(out,(old375,old376),{
        POWER_COMPANY: ({"organization_name_as_found":"University Microfilms, Inc."},
            "Eugene B. Power founded University Microfilms, Inc. in 1938. It is his best-supported last civilian business affiliation before OSS service.",
            "The Clements Library gives the period name; the evidence does not give his final civilian work date or rule out an intervening role.",
            (PREFIX+"375-clements",PREFIX+"375-ross")),
        PRESS: ({"organization_name_as_found":"Press Section, Communications Division","immediate_pre_oss":False,
                 "start_date":None,"pre_oss_temporal_basis":EARLY,
                 "date_precision":"Official correspondence confirms the role by March 1941; the December 1940 call to Washington is not a dated appointment."},
            "Nelson P. Poynter served in the inter-American Press Section before joining Donovan’s wartime organization.",
            "The official 1941 history establishes the Press Section’s place in the sequence. Selection for COI in 1941 was not a personal transfer to OSS, which did not yet exist.",
            (PREFIX+"376-gazetteer",PREFIX+"376-fis-dec")),
        TIMES: ({"pre_oss_temporal_basis":EARLY},
            "The St. Petersburg Times, where Nelson P. Poynter was editor, is his best-supported last civilian employer before wartime government work.",
            "The paper preceded the first wartime government assignment, not OSS directly; the newspaper role and the federal posts stay separate.",
            (PREFIX+"376-hall",)),
    })
    return dict(bundle_version=PREFIX+"v1",reviewer=reviewer,**out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
