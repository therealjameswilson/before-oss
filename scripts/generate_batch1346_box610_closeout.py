"""Audit Box 610: early jobs, corroborated Army fields, and one codebook correction."""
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

DATE, PAGE, BOX, LOC = "2026-12-05", 372, 610, "230/86/38/06"
P = "b1346-box610-"
OUT = ROOT / f"research/evidence-box610-closeout_batch-1346_{DATE}.json"
U, PR, H = "unresolved","probable","high_confidence"
ID, EMP, PRIOR = "needs_identity_review","verified_employer_found","documented_prewar_employer_found"
ENTRY, RES = "enlistment","enlisted_reserve_corps"
EARLY, UNCERTAIN = "documented_prewar","temporal_relation_uncertain"
POLGAR, MAGDA, POLONSKY, POMERANZ = 21,30,36,43
ARMY = {
    17: ("140543","1943-05-14","105","General office clerks",171,ENTRY,"name_agrees"),
    18: ("150243","1943-02-15","678","Machine-shop and related occupations, not elsewhere classified",174,ENTRY,"name_agrees"),
    19: ("231042","1942-10-23","948","Sailors and deckhands, except U.S. Navy",174,ENTRY,"surname_given_only"),
    20: ("250542","1942-05-25","902","Automobile manufacturing, not elsewhere classified",174,ENTRY,"name_agrees"),
    25: ("151042","1942-10-15","688","Mechanical treatment of metals, not elsewhere classified",174,RES,"name_agrees"),
    26: ("250543","1943-05-25","678","Machine-shop and related occupations, not elsewhere classified",174,ENTRY,"name_agrees"),
    28: ("260542","1942-05-26","133","Secretaries",171,ENTRY,"name_agrees"),
    38: ("161142","1942-11-16","636","Furniture manufacturing, not elsewhere classified",173,ENTRY,"name_agrees"),
    41: ("110543","1943-05-11","227","Waiters and waitresses, except private family",172,ENTRY,"name_conflict"),
    42: ("180842","1942-08-18","175","Salespersons",171,ENTRY,"name_conflict"),
    45: ("050743","1943-07-05","006","Authors, editors, and reporters",170,ENTRY,"name_agrees"),
}
BEFORE_AGENCY={20,28}
NO_HIT={14,21,23,37,39,44}
PADDED={37,44}
PROBES={
    "14": "\"Stanley E Pokora\" WWII \"Office of Strategic Services\" occupation",
    "16": "\"Edward B Polak\" OSS military 1940 employment",
    "17": "\"Andrew B Polansky\" OSS WWII prewar work",
    "18": "\"Raymond F Polczak\" OSS WWII civilian employer",
    "19": "\"Demetrios J Polemis\" \"OSS\" WWII prewar shipping",
    "20": "\"Leonid Polevoy\" OSS before Army journalist wartime",
    "21": "\"Thomas Polgar\" OSS \"1943\" before Army 1942 school work",
    "22": "\"Rose M Polito\" OSS federal \"Rose Polito\" 1940",
    "23": "\"Joseph O Politte\" OSS World War II army occupation 1940",
    "24": "\"James P Polk\" OSS wartime before federal appointment 1942",
    "25": "\"Mitchell A Polkowski\" OSS World War II prewar employment",
    "26": "\"David Pollack\" OSS WWII assignment before military \"David Pollack\"",
    "27": "\"Nat Pollack\" \"Office of Strategic Services\" OSS 1942 occupation",
    "28": "\"Robert E Pollack\" OSS World War II prewar occupation",
    "29": "\"Rose S Pollack\" OSS CAF-3 wartime government",
    "30": "\"Magda Pollaczek\" \"library\" Bryn Mawr College 1943 Dana Hall OSS",
    "31": "\"George Pollard\" \"Office of Strategic Services\" WWII 1943 employer",
    "32": "\"Edna L Pollock\" \"OSS\" CAF 1940 office",
    "33": "\"Frederick Pollock\" OSS wartime \"Office of Strategic Services\" 1943",
    "34": "\"George S Pollock\" OSS \"Lt. Cmdr\" 1940 Naval prewar",
    "35": "\"Stephen L Pollock\" OSS CAF-3 WWII occupation",
    "36": "\"Abraham Polonsky\" OSS before Paramount prewar radio law interview",
    "37": "\"Stanford I Polonsky\" OSS military WWII civilian occupation",
    "38": "\"Joseph F Polony\" OSS wartime 1940 occupation",
    "39": "\"Allen E Polson\" OSS army corporal wartime prewar 1941",
    "40": "\"Konstanty Poluszejko\" OSS WWII military 1944 Poluszeiko",
    "41": "\"Peter Polychronopo\" OSS Greek military prewar employer",
    "42": "\"Demetrios N Polyzos\" OSS World War II occupation earlier assignment",
    "43": "\"Daniel Pomeranz\" OSS Résistance sous lieutenant employment 1940",
    "44": "\"Chester M Pomeroy\" \"OSS\" WWII Army major before service",
    "45": "\"Robert L Pomeroy\" OSS WWII prewar \"Robert Pomeroy\""
}
FOLLOW={
    MAGDA:'"Magda Pollaczek" "library" site:brynmawr.edu OR site:digitalcollections.tricolib.brynmawr.edu OR site:archive.org',
    POLONSKY:'"Abraham Polonsky" "law" "1943" "OSS" CBS radio own words transcript',
    33:'"Friedrich Pollock" "OSS" "Frederick Pollock" Board of Economic Warfare Institute for Social Research labour',
    41:'"Peter Polychronopoules" OR "Peter Polychronopoulos" OSS wartime army prewar civil employer',
    POMERANZ:'"Daniel Pomeranz" OR "Daniel Piron" "Pomeranz" guerre résistant métier 1942',
}
# Indexed name, new identity, disposition, review note, archival next action, context.
CASES={
    14: ("Stanley E Pokora",U,ARCHIVE,"The full field does not match an Army merged-file card; same-surname hits lack the indexed initial and corroboration.",
         "Find the original appointment and a distinct Army or civilian bridge.",()),
    16: ("Edward B Polak",U,ARCHIVE,"Polish and U.S. name results do not connect an exact wartime identity to the six-character index field.",
         "Verify the protected field and fuller name before attributing service or work.",()),
    17: ("Andrew B Polansky",H,TEMPORAL,"Exact name and protected field agree with the Army card. Its office-clerk category does not identify a particular office.",
         "Find the civilian employer, first Army unit and individual OSS date.",()),
    18: ("Raymond F Polczak",H,TEMPORAL,"The exact card dates Army entry and records a machine-shop category. Later same-name records are not evidence of his earlier employer.",
         "Find the machine shop or employer, and date first assignment and OSS transfer.",()),
    19: ("Demetrios J Polemis",H,TEMPORAL,"Exact protected field and distinctive first and last names agree with an Army card that omits the middle initial. The maritime category does not name a ship, payroll or company.",
         "Verify the initial and civilian maritime role in a signed file; do not infer a family business or Navy service.",()),
    20: ("Leonid Polevoy",H,TEMPORAL,"The Army card's exact name and protected field yield a May 1942 entry and automobile-manufacture category. Later biographical namesakes do not identify the plant.",
         "Find a dated employer and first Army posting before asserting an immediate OSS predecessor.",()),
    POLGAR: ("Thomas Polgar",H,TEMPORAL,"The institutional wartime identification and biographical chronology support earlier Army service and accounting study in New York. No direct bulk match establishes an Army date.",
         "Find the business school, original Army papers and dated appointment; do not label study a civilian job.",("polgar-post","polgar-cia","army-data")),
    22: ("Rose M Polito",U,ARCHIVE,"Also Nor is a truncated literal note. Exact-name and federal appointment searches yielded no identity bridge.",
         "Resolve the cross-reference in the physical file before attributing an agency.",()),
    23: ("Joseph O Politte",U,ARCHIVE,"The bulk comparison returns no exact match. Other Joseph Polittes do not verify the indexed initial and grade.",
         "Use the indexed grade and full signed file to verify the earlier unit and civilian history.",()),
    24: ("James P Polk",U,ARCHIVE,"Docume is an incomplete note. Same-name results do not identify an appointment or confirm the full name.",
         "Find the parent document and independently corroborate the earlier work chronology.",()),
    25: ("Mitchell A Polkowski",H,TEMPORAL,"The matched reserve layout and exact name support a reserve entry and metalworking category, not activation, a mill or a company.",
         "Locate the parent document, civilian employer, activation and OSS assignment.",()),
    26: ("David Pollack",H,TEMPORAL,"The full field and name confirm this Army card; public name results cover multiple unrelated people. The machine-shop code is not a named employer.",
         "Use the original jacket, exact military context and an independent period employer record.",()),
    27: ("Nat Pollack",U,ARCHIVE,"Searches for Nat and Nathan do not tie the unnumbered OSS filing to a period document or previous employer.",
         "Confirm the full given name from the original appointment or signed file.",()),
    28: ("Robert E Pollack",H,TEMPORAL,"The full field and exact name identify the May 1942 Army card. The secretary code tells neither an employer nor a particular individual's hiring date.",
         "Find a period workplace and intervening unit before the dated OSS transfer.",()),
    29: ("Rose S Pollack",U,ARCHIVE,"The indexed CAF-3 grade and exact-name searches do not identify an earlier agency or workplace.",
         "Read the original civilian personnel record and verify the initial and role.",()),
    MAGDA: ("Magda Pollaczek",H,EMP,"Bryn Mawr's interview with Magda Tisza, née Pollaczek, establishes library work during her studies, separately from the following Dana Hall appointment and subsequent OSS service.",
         "Seek library payroll or student-work ledgers for specific dates and title; retain Dana Hall as the later employer.",("bryn-mawr",)),
    31: ("George Pollard",U,ARCHIVE,"Multiple indistinguishable namesakes appear. The unnumbered filing and open searches do not secure an earlier job.",
         "Find a full name, dated appointment and at least two independent identifiers before selecting a candidate.",()),
    32: ("Edna L Pollock",U,ARCHIVE,"CAF-3 is documented, without an agency or an exact-name corroborator tying a civilian employment record to the index.",
         "Find the pre-OSS employment history in the original civilian jacket.",()),
    33: ("Frederick Pollock",PR,ID,"Frankfurt School sources raise Friedrich Pollock as a namesake candidate, but OSS references about his colleagues do not identify the unnumbered Extract fr entry as his.",
         "Find the parent extract and direct identity bridge before assigning his institutional affiliations.",("pollock-neumann",)),
    34: ("George S Pollock",U,ARCHIVE,"Naval and exact-name leads do not connect a lieutenant commander of the same initial to this filing.",
         "Find the original officer appointment or Navy register identifying the same branch, rank and dates.",()),
    35: ("Stephen L Pollock",U,ARCHIVE,"No independent appointment or employer connects the unnumbered CAF-3 entry to a named earlier institution.",
         "Check the signed personnel form and surname variants before choosing a candidate.",()),
    POLONSKY: ("Abraham Polonsky",H,PRIOR,"Independent career accounts document English teaching, law practice and earlier radio work. A Paramount contract is reported before overseas OSS work; this does not establish the last civilian job before entering OSS.",
         "Find the law firm's name, radio payroll, actual Paramount start, and separate OSS appointment and overseas dates.",("polonsky-senses","polonsky-latimes","polonsky-tv","polonsky-tcm")),
    37: ("Stanford I Polonsky",U,ARCHIVE,"A later military namesake and the seven-digit comparison do not match the filing. Abraham Polonsky's biography is not corroboration.",
         "Compare the original protected reference and commission before linking a wartime biography.",()),
    38: ("Joseph F Polony",H,TEMPORAL,"Exact record fields support Army entry and a broad furniture-manufacturing code, not a company.",
         "Find the furniture employer and the sequence of military and OSS assignments.",()),
    39: ("Allen E Polson",U,ARCHIVE,"The full field does not return an Army merged-file hit, and later memorial namesakes do not supply independent identity evidence.",
         "Inspect the printed corporal's original jacket and signed service history.",()),
    40: ("Konstanty Poluszejko",U,ARCHIVE,"Variant-name and military searches do not establish a documented bridge to the six-character protected field.",
         "Compare the original file before extending the name variant or assigning prior activity.",()),
    41: ("Peter Polychronopo",H,TEMPORAL,"The nonshared field and Peter agree; the Army transcription extends the printed surname to Polychronopoules. This explains the automated difference, not a second identity. The waiter group does not name a restaurant.",
         "Compare the full surname and earlier workplace in the original paperwork; preserve the indexed spelling.",()),
    42: ("Demetrios N Polyzos",H,TEMPORAL,"The Army name has a missing internal letter and omits the initial, but the protected field and surname agree. The OSS roster independently confirms the full indexed name and staff-sergeant grade.",
         "Find the first unit and earlier sales employer; the parent extract and assignment date are unverified.",("polyzos-roster",)),
    POMERANZ: ("Daniel Pomeranz",H,TEMPORAL,"Two French archival inventories cross-reference the exact-name individual. The wartime historical roster links this dossier to OSS. Inventory ranges describe the papers rather than a start or end date.",
         "Compare the two French jackets and the OSS file for earlier activity, parent assignment and civilian occupation.",("pomeranz-gr28","pomeranz-gr16","pomeranz-roster")),
    44: ("Chester M Pomeroy",U,ARCHIVE,"A seven-digit auxiliary comparison returned no result; regional namesakes did not match the indexed major's records.",
         "Find the signed commission and original person file before using a period employer candidate.",()),
    45: ("Robert L Pomeroy",H,TEMPORAL,"Full protected field, name and initial match the Army card. The combined writer, editor and reporter code identifies neither the role nor a publication.",
         "Retrieve the parent extract, particular editorial employer and dated OSS assignment.",()),
}


def docs_and_orgs(db):
    idx,army,tech,codes=official()
    docs=[dict(index_doc(idx,P,PAGE,14,BOX),locator="Printed p. 372 row 14 and rows 16–45; protected fields withheld"),
          dict(army,key=P+"army-data",locator="Box 610 private Army field comparison"),
          dict(tech,key=P+"tech",locator="Code and Army layout limits, including reserve entry"),
          *[dict(codes,key=P+f"code-{page}",stable_url=codes["stable_url"]+f"#page={page}",
                 locator=f"Physical codebook image {page}") for page in (170,171,172,173,174)]]
    def doc(key,url,title,author,pub,date,loc,grade,archive=None):
        docs.append(dict(source(P+key,url,title,author,pub,date,loc,grade),archival_identifier=archive))
    doc("bryn-mawr","https://www.brynmawr.edu/bulletin/magda-tisza-43","Magda Tisza '43","Qinna Shen","Bryn Mawr College",None,
        "Magda at Bryn Mawr; oral interview 20 September 2020; library work before Dana Hall",B)
    doc("polonsky-senses","https://www.sensesofcinema.com/2005/great-directors/polonsky/","Abraham Polonsky",None,"Senses of Cinema","2005",
        "Early career: appointment at City College, corporate law, Gertrude Berg and wartime chronology",C)
    doc("polonsky-tcm","https://www.tcm.com/articles/208820/abraham-polonsky-profile","Abraham Polonsky Profile","Frank Miller","Turner Classic Movies","2008-08-12",
        "Early career paragraphs: English teaching, The Goldbergs, Mercury Theatre and labor organizing",C)
    doc("polgar-post","https://www.washingtonpost.com/national/thomas-polgar-cia-official-during-the-fall-of-saigon-dies/2014/03/31/f11d6f36-b6a5-11e3-a7c6-70cf2db17781_story.html",
        "Thomas Polgar, CIA official during the fall of Saigon, dies",None,"The Washington Post","2014-03-31",
        "Early chronology: study of accounting in New York, then Army and OSS",C)
    doc("polgar-cia","https://www.cia.gov/stories/story/the-last-days-in-saigon/","Conrad LaGueux: The Last Days in Saigon",
        "Central Intelligence Agency","Central Intelligence Agency",None,"OSS identity context only",A)
    doc("pollock-neumann","https://www.cambridge.org/core/books/abs/learning-from-franz-l-neumann/franz-neumann-in-washington-the-political-intellectual-at-war/F81FBF34340806CE6F007ACB4E6CF08D",
        "Franz Neumann in Washington: The Political Intellectual at War",None,"Cambridge University Press",None,
        "Research context for the Institute for Social Research and OSS; not a match to this filing",C)
    doc("polyzos-roster","https://ossog.info/balkans/greek_08.html","Office of Strategic Services Operational Groups: Greek Group VIII",None,
        "OSS Operational Groups history archive",None,"Roster entry: staff sergeant, full indexed name",C)
    doc("pomeranz-gr28","https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/137b.pdf#page=170",
        "Archives de la France combattante: Dossiers individuels des agents des réseaux","Jérôme Blondet et al.",
        "Service historique de la Défense / Musée de la Résistance en ligne","2015","PDF image 170; individual dossier and cross-reference",A,"GR 28 P 4 170 - 59")
    doc("pomeranz-gr16","https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_P.pdf#page=554",
        "Dossiers administratifs de résistantes et résistants: P","Service historique de la Défense","Service historique de la Défense / Musée de la Résistance en ligne",
        None,"PDF image 554; exact name and individual dossier",A,"GR 16 P 484678")
    doc("pomeranz-roster","https://polejeanmoulin.com/resources/infiltrations_en_france.pdf#page=107","Historique 2ieme GM – Infiltrations en France",
        None,"Pôle Jean Moulin","2017","PDF image 107; exact name, related French dossier and OSS historical context",C)
    orgs=[existing_org(db,P+"army",ARMY_ID),
          existing_org(db,P+"college","712fb18c-4920-5bec-ba7f-c4736c829bb7"),
          existing_org(db,P+"resistance","bfd3056a-78bb-5827-a68a-c0fd2144b1db"),
          dict(key=P+"mercury",canonical_name="Mercury Theatre on the Air",historical_name="Mercury Theatre on the Air",
               organization_type="radio program",sector="arts_and_culture",country="United States",
               normalization_notes="Named program, not the broadcaster or employer of record."),
          dict(key=P+"berg",canonical_name="Gertrude Berg",historical_name="Gertrude Berg",
               organization_type="individual radio producer",sector="arts_and_culture",country="United States",
               normalization_notes="The source describes Berg as doing the hiring for The Goldbergs; the network or sponsor is not substituted.")]
    return docs,orgs


def roles(r):
    if r in ARMY:
        _,day,code,label,page,layout,_=ARMY[r]
        reserve=layout==RES
        title="Enlisted Reserve Corps entry" if reserve else "U.S. Army enlistment"
        timing=("Reserve entry does not establish activation." if reserve
                else "The first unit and assignment into OSS are unverified.")
        basis=EARLY if r in BEFORE_AGENCY else UNCERTAIN
        return [
            result("army","U.S. Army",title,"military_assignment","high" if r in BEFORE_AGENCY else "medium",
                   A,"day",basis,f"The linked Army card records {title} on {day}.",timing,("army-data","tech"),start=day),
            result(None,None,label+" (Army civilian category)","unknown","medium",A,"unknown",basis,
                   f"The Army record at entry gives civilian category {code}: {label}.",
                   "The category does not identify a named employer, place, or civilian work interval.",("army-data",f"code-{page}"),("tech",)),
        ]
    if r==MAGDA:
        return [result("bryn","Bryn Mawr College library","Student library work; title unknown","employment","high",B,
                       "Within her 1940–43 studies; precise job dates unverified",EARLY,
                       "The college's interview with Magda documents library jobs while studying at Bryn Mawr.",
                       "Earlier work distinct from scholarship and student status. The library role preceded Dana Hall; the exact job title and term are not known.",
                       ("bryn-mawr",),field="named",location=("Bryn Mawr","Pennsylvania","United States"))]
    if r==POLGAR:
        return [result(None,None,"Student of accounting at an unnamed business school","student","medium",C,
                       "Before Army service; dates not given",EARLY,
                       "Polgar's biographical chronology places business-school accounting study in New York before entry into the U.S. Army.",
                       "No named school, degree, job, or date of withdrawal has been verified.",("polgar-post",),
                       location=("New York","New York","United States"))]
    if r==POLONSKY:
        return [
            result("college","City College of New York","English instructor","employment","high",C,
                   "During Columbia law study; exact dates not established",EARLY,
                   "Career accounts document Polonsky teaching English at City College while studying law.",
                   "Earlier teaching, not his immediate role before OSS and not later work at USC.",("polonsky-senses","polonsky-tcm","polonsky-latimes"),
                   field="named",location=("New York","New York","United States")),
            result(None,None,"Lawyer at an unnamed firm","employment","high",C,
                   "Between law study and radio work",EARLY,
                   "Polonsky worked for a firm primarily in corporate law before his radio-writing work.",
                   "No law firm name or exact legal-employment interval is documented; private practice is not inferred.",
                   ("polonsky-senses","polonsky-tcm"),("polonsky-latimes",),field="unnamed"),
            result("berg","Gertrude Berg","Radio scriptwriter for The Goldbergs","employment","high",C,
                   "Before his novel and studio/OSS period; exact dates unknown",EARLY,
                   "The career study describes Berg hiring Polonsky to write for The Goldbergs; his oral-history catalog corroborates the show.",
                   "Berg is identified as the hirer; the network, studio and contract date are not assumed.",
                   ("polonsky-senses","polonsky-tv"),("polonsky-tcm",),field="named"),
            result("mercury","Mercury Theatre on the Air","Contributing radio scriptwriter","professional_affiliation","medium",C,
                   "Early radio period; exact dates not established",EARLY,
                   "Two career accounts report that Polonsky also wrote scripts for Orson Welles's Mercury Theatre radio program.",
                   "The program affiliation is documented; neither broadcaster employment nor a contractual relationship is asserted.",
                   ("polonsky-senses","polonsky-tcm"),("polonsky-latimes",)),
            result(None,None,"Labor organizer","unknown","medium",C,
                   "Reported by 1939; exact dates unknown",EARLY,
                   "The TCM profile reports that Polonsky turned from radio work to labor organizing by 1939.",
                   "No union, employing organization, pay arrangement, or final pre-OSS role has been established.",
                   ("polonsky-tcm",)),
        ]
    if r==POMERANZ:
        return [result("resistance","French Resistance","Resistance affiliation","professional_affiliation","medium",A,
                       "Individual service dates not established",UNCERTAIN,
                       "The French defense archives cross-link an individual Resistance dossier and administrative file for Daniel Pomeranz.",
                       "Descriptions establish affiliation, but the inventory dates are not a service interval or evidence of an immediate employer.",
                       ("pomeranz-gr28","pomeranz-gr16"),("pomeranz-roster",))]
    return []


def load_batch(number, date):
    [path]=(ROOT/"research").glob(f"*batch-{number}_{date}.json")
    return json.loads(path.read_text(encoding="utf-8"))


def revisions(bundle,old,mac):
    """Keep original stable keys, add source-level rationale for corrections."""
    for key in ("latimes-polonsky-b765","television-academy-polonsky-b765"):
        bundle["sources"].append(dict(next(d for d in old["sources"] if d["key"]==key),access_date=DATE))
    for key in ("polonsky-latimes","polonsky-tv","bryn-mawr"):
        # Reuse the historical source metadata with the role's local evidence key.
        prior_key={"polonsky-latimes":"latimes-polonsky-b765","polonsky-tv":"television-academy-polonsky-b765",
                   "bryn-mawr":"bryn-mawr-pollaczek-b765"}[key]
        d=next(d for d in old["sources"] if d["key"]==prior_key)
        for local in bundle["sources"]:
            if local["key"]==P+key:
                local.update({k:v for k,v in d.items() if k!="key"},key=P+key,access_date=DATE)
                break
        else:
            bundle["sources"].append(dict(d,key=P+key,access_date=DATE))
    key="abraham-polonsky-paramount-b765"
    note=("A writing contract is reported before Polonsky's OSS overseas posting. The evidence does not show "
          "that he began studio work before entering OSS or that Paramount was his last civilian employer.")
    a=dict(next(a for a in old["affiliations"] if a["key"]==key),role_title="Screenwriting contract reported",
           relationship_type="professional_affiliation",last_civilian_pre_service=False,pre_oss_temporal_basis=UNCERTAIN,
           date_precision="Before overseas posting; studio start and personal OSS entry dates unknown",research_notes=note)
    c=dict(next(c for c in old["claims"] if c.get("affiliation_key")==key),
           claim_type="other_pre_oss_affiliation",claim_text=note,evidence_paraphrase=note,temporal_assessment=note,
           evidence_excerpt=None,match_notes="Distinctive name and documented film career; chronology is qualified.")
    c["sources"]=[*c["sources"],dict(source_key=P+"polonsky-senses")]
    bundle["affiliations"].append(a)
    bundle["claims"].append(c)
    bundle["organizations"].append(next(o for o in old["organizations"] if o["key"]=="paramount-b765"))
    key="army-andrew-s-macdowell-b1033"
    claim=next(c for c in mac["claims"] if c["key"]==key)
    aff=next(a for a in mac["affiliations"] if a["key"]==claim["affiliation_key"])
    bundle["affiliations"].append(dict(aff,occupation="Automobile manufacturing, not elsewhere classified",
        research_notes="Corrected 9-02 to automobile manufacture after checking the original table. No employer is identified."))
    bundle["claims"].append(dict(claim,
        claim_text="Andrew S. MacDowell's linked July 30, 1942 Army entry records automobile manufacturing, not elsewhere classified. It does not name an employer.",
        evidence_paraphrase="The Army card gives 902. Physical codebook image 174 assigns 9-02 to automobile manufacturing; aircraft construction is 9-03.",
        match_notes="Occupational label corrected from the initial Batch 1033 reading; the card and identity decision are unchanged."))
    # Preserve existing source IDs, access dates, and authoritative citation keys.
    keys={s["source_key"] for s in claim["sources"]}
    bundle["sources"].extend(d for d in mac["sources"] if d["key"] in keys)


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes research.")
    db.execute("PRAGMA temp_store=MEMORY")
    rows=db.execute("SELECT source_row_number FROM source_records WHERE source_page=? AND box_number=? ORDER BY 1",(PAGE,BOX)).fetchall()
    if [r for r, in rows]!=list(CASES) or set(PROBES)!={str(r) for r in CASES}:
        raise ValueError("Box 610 scope or probes changed.")
    hits={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in CASES}
    if set(hits)!=set(ARMY)|NO_HIT:
        raise ValueError("Army record comparison roster changed.")
    for r,item in hits.items():
        basis="seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit"
        if (item["comparison_basis"],item["shared_identifier"])!=(basis,False):
            raise ValueError(f"Unexpected private match basis at row {r}.")
        actual=[(h["name_alignment"],h["army_entry_date_code"],h["civilian_occupation_code"],h["private_card_context"]["layout"])
                for h in item["matches"]]
        if r in ARMY:
            code,_,occ,_,_,layout,match=ARMY[r]
            if actual!=[(match,code,occ,layout)]:
                raise ValueError(f"Recheck Army match at {r}.")
        elif actual:
            raise ValueError(f"Recheck no-hit row {r}.")
    old=load_batch(765,"2026-10-13")
    mac=load_batch(1033,"2026-11-04")
    docs,orgs=docs_and_orgs(db)
    bryn=next(o for o in old["organizations"] if o["key"]=="bryn-mawr-b765")
    orgs.append(dict(bryn,key=P+"bryn",organization_id=db.execute(
        "select organization_id from affiliations where person_id=? and relationship_type=?",
        ("af602ed1-b04e-5994-99b0-8a0ca4c8235c","student")).fetchone()[0]))
    docs.extend(dict(d,key=P+local) for local,ref in (("polonsky-latimes","latimes-polonsky-b765"),("polonsky-tv","television-academy-polonsky-b765"))
                for d in old["sources"] if d["key"]==ref)
    cases={}
    for r,(name,identity,disposition,assessment,action,context) in CASES.items():
        old_status=EMP if r==MAGDA else PRIOR if r==POLONSKY else ARCHIVE
        context=context+(("army-data",) if r in NO_HIT and r!=POLGAR else ())
        cases[r]=(name,BOX,old_status,3 if r in (17,39) else 1,identity,disposition,None,assessment,
                  f"Box {BOX}, {LOC}: {action}",context,roles(r))
    b=assemble(db,started,completed,docs,orgs,cases,page=PAGE,prefix=P,reviewer="Before OSS: Box 610 documentary review")
    for d in b["sources"]:
        d["access_date"]=DATE
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        a.update(query_variant_type="box610_documentary_review",research_notes=CASES[r][3],rejection_reasons=CASES[r][3],
                 query_text="; ".join([PROBES[str(r)],*([FOLLOW[r]] if r in FOLLOW else [])]))
    for u in b["person_updates"]:
        u["archival_review_priority"],u["manual_review_required"]=db.execute(
            "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
    revisions(b,old,mac)
    return b


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        data=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(data)
    OUT.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
