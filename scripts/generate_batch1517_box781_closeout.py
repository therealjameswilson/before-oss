"""Close the 35 printed Box 781 filings without promoting uncertain matches."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, PAGE, LOCATION, DATE, P = 781, 470, "230/86/42/02", "2026-12-07", "b1517-box781-"
OUT = ROOT / f"research/evidence-box781-closeout_batch-1517_{DATE}.json"
OLD = (
    "evidence-page470-w-c-toland-to-peter-tomkins-review_batch-959_2026-10-29.json",
    "evidence-page470-471-william-tommaselli-to-andrew-torrielli-review_batch-960_2026-10-29.json",
)
F, Q, FULL, V, D, TEMP = "confirmed", "probable", "completed", "verified_employer_found", "documented_prewar_employer_found", "needs_temporal_review"
CONFLICT = "conflicting_sources"
PIN = {
    16: ("name_conflict","1942-11-10","636",ENTRY), 17: ("name_conflict","1942-02-03","781",ENTRY),
    18: ("name_agrees","1942-10-19","138",ENTRY), 20: ("name_agrees","1941-05-10","137",ENTRY),
    26: ("name_agrees","1943-03-25","736",ENTRY), 27: ("name_conflict","1941-08-12","072",ENTRY),
    30: ("name_agrees","1942-04-25","721",ENTRY), 31: ("name_agrees","1945-02-27","072",ENTRY),
    41: ("name_agrees","1943-05-04","992",RES), 43: ("name_agrees","1942-06-22","716",ENTRY),
}
HITS = {r: 1 for r in (18,19,20,23,24,28,30,31,32,33,35,41,43)}
EDWARD = ("The university service record names Edward C. Tolman and dates his OSS assignment July 1944–February 1945. "
          "It separately credits 32 years of University of California service. The Berkeley professorship predates OSS, "
          "but the record does not establish resignation in July 1944 or rule out overlapping affiliation.")
RUTH = ("Berkeley identifies the 1937 doctorate and OSS service. The University of Michigan survey-center history "
        "independently places Ruth Tolman in the wartime USDA Division of Program Surveys. A secondary chronology "
        "reports an intervening Office of War Information appointment; exact service dates and handoff need records.")
ILIA = ("The January 1938 Winter Park newspaper names Tolstoy as a Marine Studios executive; the University of "
        "Florida identifies him as a founder. The state museum places his departure during the war, while Donovan's "
        "July 1942 letter documents an OSS captain by that date. These sources do not date employer separation or Army accession.")
EDWIN = ("The wartime Cadillac honor roll places Edwin Tominack among the division's employees who entered the armed "
         "forces. The OSS roster independently names Edwin Tominack. The compared Army field returned no exact concordance; "
         "there is no basis to attach another Army card or assume his later military duties were his Cadillac job.")
PAUL = ("The Courier advertisement names Paul Y. Tomita at West Coast Printing and the Seattle landmark nomination "
        "documents co-founding and closure during forced removal. The exhibit reproduces his OSS employee credential "
        "and describes recruitment from Minidoka. Incarceration was neither employment nor unpaid service; the release "
        "paperwork alone does not give a precise hiring date.")
THEODORE = ("The Courier advertisement and Seattle landmark account establish a prewar printer named Teddy I. or "
            "Theodore Tomita. A Nisei Veterans Committee remembrance places the printer in wartime government printing, "
            "but does not name his employing agency. The literal Army card is dated December 1945, after OSS dissolution, "
            "and is not independently linked to the printer or the filing. Paul's credential is not evidence for Theodore.")
PETER = ("Box 781 prints Peter Tomkins and the clipped note ‘docume’. Independent accounts document OSS service for "
         "Peter Tompkins, but no signed link resolves the spelling. Sources place the candidate in reporting and an "
         "Allied headquarters role, but describe different duties and chronologies. No outlet is established as his final employer.")
TONER = ("Toner's oral history records Public Buildings Administration clerical work followed by Coordinator of "
         "Information work in November 1941. The national archival agency history dates COI's transition to OSS in June "
         "1942. The first agency preceded COI, not OSS directly. Locate the individual effective date and employment terms.")
TONESK = ("Mazurkiewicz's archival study cites William J. Tonesk's own OSS personnel file in Box 781, independently "
          "corroborating the distinctive index surname despite the printed Williams. Her employment study documents "
          "Pan American Airways in 1940–43 followed by naval intelligence. Neither citation dates an individual OSS transfer.")
SINGKATA = ("Michigan State's June 1942 program lists Singkata Tongyai as a candidate and the 1943 program records "
            "his degree in the summer 1942 cohort. The wartime alumni roster supplies private grade. The Army literal "
            "lead is consistent but has no independent protected-field linkage; student status is not an employer.")
KAM = ("The American Film Institute records Kam Tong's screen credit. A 1949 Pacific Citizen account reports that "
       "the actor entered the Army and studied in Utah, then at the military language school in Minnesota. This "
       "corroborates wartime military service, but not the exact link to initialized Box 781 or the timing of OSS duty.")

ROWS = {
    8: ("Dorothy I Tolley",U,ARCHIVE,U,ARCHIVE,"The existing candidates and current comparison provide no independent wartime workplace or identity link.", "Request the signed full name and work history; do not reuse a same-name directory entry."),
    9: ("Edward C Tolman",F,V,F,V,EDWARD,"Check the faculty leave record and exact OSS appointment before marking a direct handoff."),
    10: ("Lee P Tolman",U,ARCHIVE,U,ARCHIVE,"No Army literal candidate or corroborated workplace; do not borrow the careers of adjacent Tolman filings.","Seek signed given names, duty and employment chronology."),
    11: ("Ruth Tolman",H,FULL,H,V,RUTH,"Locate dated USDA and OWI signed personnel actions and the OSS appointment."),
    12: ("Georgia F Tolson",U,ARCHIVE,U,ARCHIVE,"A similar initialized name without corroborating wartime identifiers does not establish a workplace.","Check the signed name, contemporary location and work history."),
    13: ("Ilia A Tolstoy",F,V,F,V,ILIA,"Find the initial Army and OSS assignment dates and last documented Marine Studios work."),
    14: ("L L Toman",U,ARCHIVE,U,ARCHIVE,"Two initials and surname do not distinguish candidates; no Army literal entry was supported.","Find the signed full name and first duty or recruiting record."),
    15: ("Magdeleno G Tomaneng",U,ARCHIVE,U,ID,"No card returned on the seven-digit padded lead. An alternative spelling cannot replace the printed value.","Check original spelling and field type; consult Philippine or Allied service records if indicated."),
    16: ("Nicholas J Tomasello",H,OCC,Q,ID,"The exact field selects an Army card spelling the surname Tomassello. Given name and middle initial agree; the candidate is not independently identified.","Compare signatures and original file name; request any earlier factory name."),
    17: ("Adolph L Tomaseski",H,OCC,Q,ID,"The protected field selects Adolph Tomasieski with no middle initial, and the literal index spelling returned no Army card. A changed spelling alone is not corroboration.","Compare signed names and the reported motor vehicle work."),
    18: ("James Tomasi",H,OCC,H,OCC,None,"Find the stock-clerk employer and first military posting."),
    19: ("Helen K Tomb",U,ARCHIVE,U,ID,"The February 1943 literal Army card has no affirmative link to the OSS filing and cannot supply an employer.","Compare signed middle name, first duty and civilian work."),
    20: ("Frank F Tomei",H,OCC,H,OCC,None,"Find the employer and check personnel orders for a direct transfer."),
    21: ("Edwin Tominack",H,V,H,V,EDWIN,"Compare division personnel records and the signed first military and OSS appointments."),
    22: ("Paul Y Tomita",F,V,F,V,PAUL,"Locate the adult release paperwork and dated OSS appointment, without reproducing private details."),
    23: ("Theodore Tomita","ambiguous",CONFLICT,"ambiguous",ID,THEODORE,"Seek a signed OSS personnel form or government printing roster distinguishing the printer from other same-name records."),
    24: ("Harold A Tomkins",U,ARCHIVE,U,ID,"A December 1942 literal reserve card is not independently linked; reserve accession is not active service.","Find original signed papers and effective duty orders."),
    25: ("Peter Tomkins",Q,D,Q,ID,PETER,"Inspect original Box 781 signature, press credentials and first OSS personnel order; retain conflicting chronology."),
    26: ("William Tommaselli",H,OCC,H,OCC,None,"Identify the hospital, carrier or other employer only if the original work history supplies one."),
    27: ("James Tonas","conflicting",CONFLICT,"conflicting",CONFLICT,"The shared protected field selects James Zonas; the index separately lists Zonas. No source establishes a duplicate or makes either record a verified alias.","Inspect both independently indexed files and signed names; do not merge."),
    28: ("Albert P Toner",F,FULL,F,FULL,TONER,"Compare dated COI personnel orders and the transition to OSS for this position."),
    29: ("Williams Tonesk",Q,D,H,V,TONESK,"Request the signed Box 781 appointment, confirm the record group on the original, and do not infer an ONI-to-OSS transfer date."),
    30: ("Cleo Toney",H,OCC,H,OCC,None,"Identify any named mine or operator in the original work history."),
    31: ("Henry K Tong",H,OCC,H,OCC,None,"Find the named retail employer and effective military posting; do not conflate other Tong filings."),
    32: ("Kam D Tong",Q,OCC,Q,OCC,KAM,"Compare the service school roster, Box 781 signature and acting contracts."),
    33: ("Singkata Tongyai",H,FULL,H,FULL,SINGKATA,"Locate signed military and OSS appointment, and employment records if any."),
    34: ("Heldur Tonisson",Q,FULL,Q,FULL,"The 1938 Tartu diploma work identifies Heldur Tõnisson, but there is no direct link to the OSS filing. A much later Postimees ownership is not evidence of pre-OSS employment.","Seek independent wartime evidence and a signed match before attributing later or earlier employment."),
    35: ("Bruce L Tonks",U,ARCHIVE,U,ID,"The April 1944 literal card has no direct link to the filing and supplies no reliable employer.","Find corroborating signature, first assignment and work history."),
    36: ("Carlo D Tonno",U,ARCHIVE,U,ARCHIVE,"No independent workplace or military link beyond the index; phonetic candidates are not established aliases.","Check the signed spelling and corroborated wartime workplace."),
    37: ("Signa E Toole",U,ARCHIVE,U,ARCHIVE,"No linked prior role; the absence of an Army candidate does not establish civilian status.","Find signed full name and recruiting or employment papers."),
    38: ("Alfred G Toombs",U,ARCHIVE,U,ARCHIVE,"No independently linked workplace or dated posting found in the materials reviewed.","Check two identifiers beyond the name and request the work history."),
    39: ("Clarence S Topp",U,ARCHIVE,U,ARCHIVE,"No corroborated earlier employer or service; similar surnames do not establish variants.","Seek the signed filing and earlier work papers."),
    41: ("Milton F Torem",H,FULL,H,FULL,None,"Find the school or job and effective active-duty date; reserve entry is not activation."),
    42: ("Jean T Torgerson",U,ARCHIVE,U,ARCHIVE,"The printed middle initial does not corroborate a workplace or distinguish same-name records.","Check the signed former and current names if documented and request employment history."),
    43: ("Alex J Torma",H,OCC,H,OCC,None,"Identify any named shop or contract and ascertain first military posting."),
}

CATEGORIES = {
    16: ("nicholas-j-tomasello-b959", "Furniture manufacturing occupations, not elsewhere classified"),
    17: ("adolph-l-tomaseski-b959", "Motor vehicle mechanics and repairmen"),
    18: ("james-tomasi-b959", "Stock clerks"),
    20: ("frank-f-tomei-b959", "Stenographers and typists"),
    26: ("william-tommaselli-b960", "Chauffeurs and drivers"),
    30: ("cleo-toney-b960", "Miners and mining-machine operators"),
    31: ("henry-k-tong-b960", "Retail managers"),
    41: ("milton-f-torem-b960", "Students; school unnamed"),
    43: ("alex-j-torma-b960", "Painters, except construction and maintenance"),
}


def occupation_note(row):
    _, date, _, layout = PIN[row]
    event = "reserve accession (not activation)" if layout == RES else "Army accession"
    prefix = "The candidate Army card" if row in (16, 17) else "The concordant Army card"
    return (f"{prefix} records {event} on {date} and the civilian category {CATEGORIES[row][1]}. "
            "It does not name an employer, date civilian work or establish OSS entry.")


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    old = [load_old(name) for name in OLD]
    idx, army, tech, codes = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=470",
             archival_identifier="RG 226, Entry A1-224, Box 781", locator="Printed p. 470 rows 8–39 and 41–43, with docume on row 25."),
        dict(army, key=P+"army", locator="Bounded literal and protected-field comparisons; protected values withheld."),
        dict(tech, key=P+"tech", locator="Physical pp. 44–46; name fields, accession dates and reserve layout."),
        dict(codes, key=P+"codes", locator="Historical civilian occupation categories, not employers or dates of civilian work."),
    ]
    original = {
        "edward":"berkeley-edward-tolman-b959", "ruth":"berkeley-ruth-tolman-b959",
        "career":"whos-who-ruth-tolman-b959", "frus":"frus-ilia-tolstoy-b959",
        "florida":"florida-museum-ilia-tolstoy-b959", "courier":"densho-paul-y-tomita-b959",
        "seattle":"seattle-west-coast-printing-b959", "pass":"fifty-objects-paul-tomita-b959",
        "cadillac":"cadillac-honor-roll-tominack-b959", "oss-roster":"cia-si-training-tominack-b959",
        "italy":"italian-security-tompkins-b959", "nps":"nps-peter-tompkins-b959",
        "toner":"eisenhower-albert-toner-b960", "hoover":"hoover-tonesk-finding-aid-b960",
        "stanford":"stanford-tonesk-oss-b960", "afi":"afi-kam-tong-b960",
        "msu-candidate":"msu-singkata-tongyai-b960", "tartu":"tartu-heldur-tonisson-b960",
    }
    for key, old_key in original.items():
        d = dict(prior_item(old, "sources", old_key), key=P+key)
        if key == "courier":
            d["locator"] = "New Year advertisement for West Coast Printing Co.; names Paul Y. Tomita and Teddy I. Tomita."
        if key == "oss-roster":
            d["locator"] = "SI Training roster; entry for Pvt. Edwin (NMI) Tominack, cited only to corroborate identity."
        if key == "frus":
            d["locator"] = "July 2, 1942 letter identifies Capt. Ilia Tolstoy in OSS service by that date."
        docs.append(d)
    for v in (
        ("isr","https://cdn.isr.umich.edu/pubFiles/historicPublications/Somefactors_8034_.PDF#page=5",
         "Some Factors in the Origins and Development of the Institute for Social Research, the University of Michigan",
         "Charles F. Cannell and Robert L. Kahn","University of Michigan Institute for Social Research","1984-01",
         "Printed p. 2 and note 1; wartime USDA Division of Program Surveys list names Ruth Tolman.",B),
        ("winter-park","https://s3.amazonaws.com/omeka-wplarchives/original/1df408931945d32b4b37567f052e9490.pdf#page=5",
         "Winter Park Topics, January 1938",None,"Winter Park Public Library","1938-01",
         "PDF p. 5; names Ilia Tolstoy in the Marine Studios executive group.",C),
        ("whitney","https://www.whitney.ufl.edu/news--events/news/whitney-articles/2024/whitney-laboratory-turns-50.html",
         "The Whitney Laboratory Turns 50",None,"University of Florida","2024",
         "Historical introduction identifies Tolstoy as a Marine Studios co-founder.",B),
        ("nvc","https://nvcfoundation.org/wp-content/uploads/2023/09/NVC-newsletter_aug_2023final.pdf#page=11",
         "Nisei Veterans Committee Newsletter, August 2023",None,"Nisei Veterans Committee","2023-08",
         "Taps memorial, printed p. 11; gives Theodore Isamu Tomita's full name and wartime government printing work, not his agency.",C),
        ("osprey","https://www.ospreypublishing.com/us/osprey-blog/2020/an-oss-agent-in-nazi-occupied-rome/",
         "An OSS Agent in Nazi-Occupied Rome","Victor Failmezger","Osprey Publishing","2020-12-07",
         "Early career paragraphs; Herald Tribune, Mutual broadcasting, Allied headquarters news editing and subsequent OSS work.",C),
        ("coi","https://www.archives.gov/research/guide-fed-records/groups/226.html",
         "Records of the Office of Strategic Services [OSS]",None,"National Archives",None,
         "Sections 226.1–226.2; COI predecessor dating and June 1942 establishment of OSS.",A),
        ("studia","https://doi.org/10.4467/23916001HG.25.042.21476",
         "Polonijne szanse i wyzwania kariery w amerykańskim wywiadzie – przypadek Williama J. Toneska (1906–1992)",
         "Anna Mazurkiewicz","Studia Historica Gedanensia","2025",
         "Printed pp. 378–379; cruise lectures, Pan American Airways position and subsequent naval accession.",C),
        ("jcws","https://doi.org/10.1162/jcws.a.1327",
         "Émigrés, “Cowboys,” and “Librarians”: The CIA’s Covert Operations in Poland, 1948–1952",
         "Anna Mazurkiewicz","Journal of Cold War Studies","2026",
         "Printed p. 115 note 91; cites Tonesk William J., Box 0781. The article's record-group number differs from the NARA index's RG 226.",C),
        ("pacific","https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.028_%2308_Feb_26_1949.pdf#page=4",
         "Pacific Citizen, February 26, 1949",None,"Pacific Citizen","1949-02-26",
         "Printed p. 4; Kam Tong's screen work, Army enlistment and military language training in Utah and Minnesota.",C),
        ("msu-degree","https://onthebanks.msu.edu/recordFiles/162-565-351/S201_1943.pdf#page=19",
         "Michigan State College commencement program, 1943",None,"Michigan State University Archives and Historical Collections","1943",
         "PDF p. 19; Police Administration B.S. listed under the summer 1942 graduates.",A),
        ("msu-service","https://onthebanks.msu.edu/recordFiles/162-565-773/19450101sm.pdf#page=19",
         "Michigan State College wartime alumni roster",None,"Michigan State University Archives and Historical Collections","1945-01",
         "PDF p. 19; lists Singkata Tongyai among wartime personnel.",B),
    ):
        docs.append(source(P+v[0], *v[1:]))

    org_ids = {
        "ucb":"dd5d0a44-0368-5e91-a5d3-074de36840ed", "owi":"c48b74b9-1a67-5480-bb47-8dd73d10abf4",
        "marine":"c6a21d31-3246-5dab-a35c-17b30a6cadb4", "cadillac":"aa8975cf-1b7a-55a6-b96b-bb62c72a112b",
        "printing":"0bec9d87-c191-5cd5-9ecd-ea5c1240c08a", "minidoka":"d22adaac-5611-56c3-8147-cbc5fb926b4a",
        "nyht":"1b5694e8-821f-51b0-9aa8-18fe66fa4411", "mutual":"9dce34b6-35f0-5686-b3e8-847601bf60fd",
        "nbc":"f8b54577-fc09-5c6a-9b36-d68aee691c07", "afhq":"581b2980-5e84-5e29-91fb-e8004e0b74b1",
        "pba":"0392cba6-3dbe-5875-8fd4-58a07d5f7a0b", "coi":"7717ee63-f94b-59b6-a06e-5b0f44350338",
        "itt":"fc364c41-7a48-52b3-8ca2-0fdf96da5fb9", "whitcomb":"eb20f53b-f9e2-5284-80df-0eaaa46caa2a",
        "panam":"763d34d1-e8fa-5d36-a33f-c0fb06843073", "oni":"f45dd890-7883-5272-9f32-4eb34218760f",
        "msu":"24ac156d-62e6-5107-a412-646391d990a2", "tartu":"d5acf038-0f01-51f9-bd88-0152e718ae74",
        "army":"28a26f92-78af-5a1a-9c09-a843eb5975b4", "usda":"fe92f024-a09d-5899-b6ad-5f3edc910924",
    }
    orgs = [existing_org(db, P+k, oid) for k, oid in org_ids.items()]
    extra = {
        11: [
            result("ucb","University of California, Berkeley","Doctoral student in psychology","student","high",B,
                   "Doctorate in 1937; enrollment start unknown",EARLY,"Berkeley records Ruth Tolman's psychology doctorate in 1937.",
                   "This degree does not establish university employment.",("ruth",),end="1937"),
            result("usda","Department of Agriculture, Division of Program Surveys","Survey-division staff member",
                   "employment","high",B,"Wartime period; secondary chronology reports 1941–42",EARLY,
                   "The University of Michigan institute history lists Ruth Tolman among the USDA survey division staff.",
                   "The institutional record gives a cohort rather than her exact dates or title. The secondary career entry reports an analyst title before OWI.",
                   ("isr",),("career","ruth"),field="named"),
        ],
        28: [
            result("coi","Coordinator of Information","Civilian COI staff member","government_assignment","medium",A,
                   "COI entry November 1941; agency transition June 1942, individual date unknown","probable_immediate",
                   "Toner recalled moving from Public Buildings Administration to Coordinator of Information in November 1941.",
                   "NARA establishes the COI agency succession. An exact individual transfer date or uninterrupted appointment is not independently documented.",
                   ("toner","coi"),start="1941-11",immediate=True),
        ],
        32: [
            result("army","U.S. Army","Army service and military language training","military_assignment","medium",C,
                   "After the 1942 film Across the Pacific per the retrospective report; exact dates not known",OPEN,
                   "Pacific Citizen records wartime Army service and language-school attendance for actor Kam Tong.",
                   "The account does not date OSS duty or conclusively connect the initialized person. The school was not a civilian employer.",
                   ("pacific",),("afi","army")),
        ],
    }
    refs = {
        9:("edward",),11:("ruth","career","isr"),13:("frus","florida","winter-park","whitney"),
        21:("cadillac","oss-roster"),22:("courier","seattle","pass"),23:("courier","seattle","nvc"),
        25:("italy","nps","osprey"),28:("toner","coi"),29:("hoover","stanford","studia","jcws"),
        32:("afi","pacific"),33:("msu-candidate","msu-degree","msu-service"),34:("tartu",),
    }
    variants = {16:[],17:[],23:[],25:[],27:[],29:["William J. Tonesk","William John Tonesk","Władysław Jan Toniecki"]}
    cases = {
        row:(name,BOX,prior,14 if row==8 else 1,identity,status,variants.get(row),
             note or occupation_note(row),"Box 781: "+follow,("army","tech")+refs.get(row,()),
             extra.get(row,[]))
        for row,(name,_,prior,identity,status,note,follow) in ROWS.items()
    }
    batch = assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=PAGE,
                     reviewer="Before OSS: Box 781 affiliation, education, accession and identity review")

    def amend(table,key,**kw):
        batch[table].append(dict(prior_item(old,table,key),**kw))

    def cite(key,statement,timing,support,context=(),**kw):
        amend("claims",key,claim_text=statement,evidence_excerpt=None,evidence_paraphrase=statement,
              identity_match_assessment=statement,match_notes=statement,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context],**kw)

    def adjust(aff, claim, org, statement, timing, support, context=(), claim_kw=None, **kw):
        amend("affiliations",aff,organization_key=P+org,research_notes=timing,**kw)
        cite(claim,statement,timing,support,context,**(claim_kw or {}))

    for row,(key,label) in CATEGORIES.items():
        suffix = "b959" if row<=20 else "b960"
        key = key.removesuffix("-"+suffix)
        kind = "student" if row==41 else "unknown"
        note = occupation_note(row)
        if row in (16,17):
            note = ROWS[row][5]+" "+note
        amend("affiliations",f"army-occupation-{key}-{suffix}",role_title=label,relationship_type=kind,
              start_date=None,end_date=None,employer_name_status=None,pre_oss_temporal_basis=OPEN,
              date_precision="Category reported at accession; activity dates unknown.",research_notes=note,
              **({"identity_confidence":Q} if row in (16,17) else {}))
        cite(f"occupation-{key}-army-{suffix}",note,"The category does not establish a work period or employer.",
             ("army","codes"),("tech",))
        if row in (16,17):
            cite(f"identity-{key}-army-{suffix}",ROWS[row][5],"The difference is unresolved without a signed match.",
                 ("index","army"),("tech",),claim_confidence="medium",publication_status="publish_qualified")

    adj_other = {"claim_type":"other_pre_oss_affiliation"}
    adjust("edward-tolman-ucb-b959","last-civilian-edward-tolman-ucb-b959","ucb",
           "The university service record documents Edward C. Tolman's Berkeley professorship and separately dates his OSS work.",
           EDWARD,("edward",),end_date=None,immediate_pre_oss=False,last_civilian_pre_service=False,
           pre_oss_temporal_basis=EARLY,date_precision="Berkeley from 1918; faculty termination not established here.",claim_kw=adj_other)
    adjust("ruth-tolman-owi-b959","immediate-ruth-tolman-owi-b959","owi",
           "A secondary career entry places Ruth Tolman in public opinion analysis for the Office of War Information before OSS.",
           RUTH,("career",),("isr","ruth"),pre_oss_temporal_basis="probable_immediate",
           date_precision="Reported 1942–44; no individual effective date verified.")
    adjust("ilia-tolstoy-marine-studios-b959","immediate-ilia-tolstoy-marineland-b959","marine",
           "A 1938 newspaper identifies Ilia Tolstoy as a Marine Studios executive, and the University of Florida identifies him as co-founder.",
           ILIA,("winter-park","whitney"),("florida","frus"),start_date=None,end_date=None,
           date_precision="Documented in January 1938; precise start and separation dates unknown.",
           immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,claim_kw=adj_other)
    adjust("edwin-tominack-cadillac-b959","last-civilian-edwin-tominack-cadillac-b959","cadillac",
           "Cadillac's wartime honor roll names Edwin Tominack as a division employee who entered the armed forces.",
           EDWIN,("cadillac",),("oss-roster",),end_date=None,
           date_precision="On the wartime honor roll by 1943; individual hire and separation dates unknown.")
    adjust("paul-tomita-west-coast-printing-b959","last-civilian-paul-tomita-printing-b959","printing",
           "A Seattle landmark history and a contemporary advertisement document Paul Y. Tomita's West Coast Printing business.",
           PAUL,("courier","seattle"),("pass",),date_precision="Seattle business founded in 1930; closed during 1942 forced removal.")
    adjust("paul-tomita-minidoka-b959","immediate-paul-tomita-minidoka-b959","minidoka",
           "The exhibit documents Paul Y. Tomita's incarceration at Minidoka before recruitment for OSS printing work.",
           PAUL,("pass",),("seattle",),end_date=None,date_precision="Incarceration began in 1942; a 1943 release context is documented.")
    for key,org in (("nyht","nyht"),("mutual","mutual")):
        outlet = "the New York Herald Tribune" if key=="nyht" else "the Mutual radio network"
        adjust(f"peter-tompkins-{key}-b959",f"prewar-peter-tompkins-{key}-b959",org,
               f"Two accounts name reporting for {outlet} by the candidate Peter Tompkins.",
               PETER,("italy","osprey"),("nps","index"),end_date=None,
               date_precision="Reported from about 1939; dates and contractual status unverified.")
    adjust("peter-tompkins-nbc-b959","last-civilian-peter-tompkins-nbc-b959","nbc",
           "An Italian government biography reports NBC correspondence for the candidate Peter Tompkins by 1941.",
           PETER,("italy",),("osprey","nps"),end_date=None,last_civilian_pre_service=False,
           pre_oss_temporal_basis=EARLY,date_precision="Reported in 1941; contract and separation date unverified.",claim_kw=adj_other)
    adjust("peter-tompkins-afhq-b959","immediate-peter-tompkins-afhq-b959","afhq",
           "The Italian biography describes a psychological warfare post; Failmezger describes news editing at Allied headquarters. Their accounts do not securely establish one effective transfer date.",
           PETER,("italy","osprey"),("nps",),start_date=None,end_date=None,immediate_pre_oss=False,
           role_title="Allied headquarters work; exact title and timing disputed",
           pre_oss_temporal_basis=OPEN,date_precision="Accounts differ on role and chronology.",
           claim_confidence="conflicting",publication_status="conflicting",
           claim_kw=dict(adj_other,claim_confidence="conflicting",publication_status="conflicting"))
    adjust("albert-toner-pba-b960","immediate-albert-toner-pba-b960","pba",
           "Toner recalled working for the Public Buildings Administration before moving to COI in November 1941.",
           TONER,("toner",),("coi",),immediate_pre_oss=False,last_civilian_pre_service=True,
           pre_oss_temporal_basis=EARLY,claim_kw={"claim_type":"last_civilian_pre_service"})
    cite("identity-william-tonesk-b960",TONESK,"The scholarly citation substantiates the filing, not the date or kind of OSS appointment.",
         ("index","jcws"),("studia","hoover","stanford"),claim_confidence="high",publication_status="published")
    for key, aff_org, statement, timing, kw in (
        ("itt","itt","The archival finding aid lists an early International Telephone and Telegraph role.",
         "The finding aid describes an earlier role, not his final civilian employer.",{}),
        ("raymond-whitcomb","whitcomb","Mazurkiewicz documents Tonesk's work as a cruise lecturer for Raymond Whitcomb in 1937–39.",
         "Earlier employment before Pan American Airways; dates reported to the year.",
         dict(start_date="1937",end_date="1939",role_title="Cruise lecturer",date_precision="1937–39 per the archival study.")),
        ("pan-am","panam","William J. Tonesk worked for Pan American Airways as assistant district traffic manager before entering naval intelligence.",
         "Pan American Airways is the last documented civilian employer before the 1943 naval assignment. An exact separation date is not given.",
         dict(start_date="1940",end_date="1943",role_title="Assistant District Traffic Manager",date_precision="1940–43 per the archival study.",
              claim_confidence="high",publication_status="published",source_quality=C)),
        ("oni","oni","Mazurkiewicz documents naval intelligence training and orders by 1943, before later wartime duties.",
         "The known dates do not establish an immediate OSS transfer or the relationship of concurrent wartime duties.",
         dict(start_date="1943",immediate_pre_oss=False,pre_oss_temporal_basis=OPEN,
              role_title="Naval intelligence officer",date_precision="Naval training or assignment by September 1943.",source_quality=C)),
    ):
        stem = {"itt":"prewar-tonesk-itt","raymond-whitcomb":"prewar-tonesk-raymond-whitcomb",
                "pan-am":"last-civilian-tonesk-pan-am","oni":"immediate-tonesk-oni"}[key]
        claim_kw = dict(adj_other) if key=="oni" else {}
        claim_kw.update({k:v for k,v in kw.items() if k in ("claim_confidence","publication_status","source_quality")})
        adjust(f"tonesk-{key}-b960",stem+"-b960",aff_org,statement,timing,
               ("hoover",) if key=="itt" else ("studia","hoover"),("jcws","stanford"),
               identity_confidence=H,claim_kw=claim_kw,**kw)
    adjust("singkata-tongyai-msu-b960","prewar-singkata-tongyai-msu-b960","msu",
           "Michigan State College listed Singkata Tongyai as a candidate in June 1942 and a Police Administration B.S. graduate in the summer 1942 cohort.",
           SINGKATA,("msu-degree","msu-candidate"),("msu-service","army"),end_date="1942",
           role_title="B.S. graduate in Police Administration",date_precision="Summer 1942 graduate; exact award date unknown.")
    cite("identity-james-tonas-conflict-b960",ROWS[27][5],"The 1941 Army accession does not identify a posting or connect both filings.",
         ("index","army"),("tech",),claim_confidence="conflicting",publication_status="conflicting")
    cite("identity-peter-tomkins-tompkins-b959",PETER,"The published chronology does not establish a signed index match.",
         ("index","nps","italy","osprey"),claim_confidence="medium",publication_status="publish_qualified")

    for row,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if row in {15,16,17,23,25,27,32} else priority
        if row in variants:
            u["replace_name_variants"]=True
        a.update(key=P+f"attempt-{PAGE}-{row}",query_variant_type="box781_documentary_review",
                 query_text=f'"{ROWS[row][0]}": Box 781 p. 470/{row}; prior citations, number-free Army comparison and applicable institutional evidence.',
                 rejection_reasons=ROWS[row][5] or occupation_note(row),
                 candidate_sources_rejected=int(row in (12,15,16,17,19,23,24,25,27,32,34,35)))

    EvidenceBundle.model_validate(batch)
    verify_cohort(db,archive,box=BOX,location=LOCATION,
        printed={(PAGE,r):PrintedRow(v[0],v[1],notes="docume" if r==25 else "") for r,v in ROWS.items()},
        pinned={(PAGE,r):v for r,v in PIN.items()},literal={(PAGE,r):v for r,v in HITS.items()},
        padded_misses=frozenset({(PAGE,15)}),exact_misses=frozenset({(PAGE,21)}),
        shared_matches=frozenset({(PAGE,27)}),
        spelling_checks={(PAGE,16):("TOMASSELLO","NICHOLAS","J"),
                         (PAGE,17):("TOMASIESKI","ADOLPH"),(PAGE,27):("ZONAS","JAMES")})
    return batch


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    a=parser.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,a.army_archive,a.started,a.completed)
    a.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
