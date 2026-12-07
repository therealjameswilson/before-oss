"""Review Box 786 and connect the indexed Trondstad to the wartime Tronstad record."""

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

BOX, LOCATION, DATE, P = 786, "230/86/42/03", "2026-12-07", "b1522-box786-"
OUT = ROOT / f"research/evidence-box786-closeout_batch-1522_{DATE}.json"
OLD = ("evidence-page473-edward-trevaskis-to-barry-trivers-review_batch-965_2026-10-29.json",
       "evidence-page473-michael-troisi-to-john-truden-review_batch-966_2026-10-30.json")
Q, F, V, PRE, FULL = "probable","confirmed","verified_employer_found","documented_prewar_employer_found","completed"
TRONSTAD = ("The official wartime award review identifies Major Leif Tronstad of the Norwegian Army. "
            "That corroborates the distinctive near-match to the indexed Lief Trondstad independently of the "
            "Norwegian university and defence biographies. Those sources place his NTH faculty role before "
            "wartime mobilization. Preserve both printed spelling differences; the recommendation does not prove an OSS transfer.")
TRONDSEN = ("The wartime recommendation and seafarer register identify the same Norwegian naval officer. "
            "The register dates the start of Navy training in 1940 and documents earlier fourth-mate service aboard M/S Thalatta. "
            "Continuing Norwegian service during OSS cooperation does not establish a transition into OSS employment.")
TROMBETTI = ("The Minerbio municipal history and the resistance testimony use the exact name and date earlier "
             "Italian Army and Lazio Resistance service. They and the historical account place his Resistance work immediately "
             "before OSS selection in 1944. The account records earlier hemp work but does not name a mill or exact work dates.")
VASO = ("The 1933 and 1936 publication records identify Vaso Trivanovitch's work for the National Industrial Conference Board. "
        "The Smithsonian transcript does not name the agency where he was met, and an editorial credit during the war does not "
        "establish his immediate OSS predecessor. Identity to the index remains probable without a separate OSS bridge.")
TRIVERS = ("The AFI catalog and archival finding aids independently document earlier screen and radio writing by Barry Trivers. "
           "They do not document studio, network or sponsor payroll, or independently date an OSS appointment. A later film "
           "about OSS is not service evidence.")
TROJOHAK = ("The protected field selects a card with a different surname spelling, Trojchak, dated November 1945, "
            "after OSS dissolution. Neither the exact field nor plausible variant establishes an earlier Army role or confirms the alternate spelling.")

def row(name,note,follow,*,prior=U,old=ARCHIVE,identity=None,status=None):
    return name,prior,old,identity or prior,status or old,note,follow

def code(name,note,follow):
    return row(name,note,follow,prior=H,old=OCC)

ROWS = {
    (473,14):row("Harold R Trimble","No independent bridge identifies an earlier role for the initialized name.","Check signed name, branch and dated work history."),
    (473,15):row("Bonnell L Tripcony","The 1938 Indiana National Guard roster names Bonnell L. Tripcony. No independent transfer or civilian employment record attaches that service conclusively to the OSS filing.",
                 "Check signed wartime orders and employment statement before assigning an immediate predecessor.",prior=Q,old=OCC),
    (473,16):row("Cecil L Triplett","One November 1942 literal card lacks an independent link. Raymond's nearby filing is separate.","Compare signed full name and a second identifier.",status=ID),
    (473,17):code("Raymond E Triplett","The matching October 1943 Army card records photographers, but does not name a studio or work dates.","Find earlier civilian work or self-employment in signed records."),
    (473,18):row("Louis C Trippel","One April 1943 literal card cannot identify this person's employer or first assignment.","Check signed name and corroborated posting.",status=ID),
    (473,19):row("George R Triska","The exact Army comparison missed; no employment or first posting follows.","Verify original reference field and first posting.",status=ID),
    (473,20):row("Arthur A Tritsch","His obituary documents 1941 Army enlistment and later OSS service, not an earlier studio or exact transfer. The padded check missed. A 1920 Canadian corporate entry of the same expanded name is not this person's employment.",
                 "Seek signed Army and OSS orders and civilian work; don't transfer the corporate record.",prior=H,status=FULL),
    (473,21):row("Madeline E Tritsch","No independent source links an earlier employer. Arthur's separate filing does not establish her work.","Find signed individual appointment and work papers."),
    (473,22):row("Vaso Trivanovitch",VASO,"Find signed OSS or wartime agency papers and compare the final ordinary civilian appointment.",prior=Q,old=PRE),
    (473,23):row("Barry Trivers",TRIVERS,"Seek an archival contract and an independent link to the OSS filing before assigning a firm.",prior=Q,old=OCC),
    (473,24):code("Michael J Troisi","The concordant March 1943 card records a welding or flame-cutting category, not a named shop or work term.","Find his signed shop or employer, and verify the military handoff."),
    (473,25):row("Frank Trojohak",TROJOHAK,"Compare the original signature and field provenance; seek independently dated wartime service.",prior=H,identity=Q,status=ID),
    (473,26):row("Adams L Trollinger","The printed given name is Adams; an Adam or surname-first variant requires corroboration. No earlier role was verified.","Check the signature, branch and work history."),
    (473,27):row("Benny Trombatore","The exact Army field missed. No prior industry or branch follows from similarly named records.","Check the signed field, spellings and earlier job.",status=ID),
    (473,28):row("Ferruccio Trombetti",TROMBETTI,"Check trades or workshop records for a named hemp employer and signed OSS appointment chronology.",prior=H,status=FULL),
    (473,29):row("Inge Trondsen",TRONDSEN,"Find the shipping articles or payroll and a dated first OSS liaison record.",prior=F,status=FULL),
    (473,30):row("Lief Trondstad",TRONSTAD,"Seek the actual OSS file, wartime liaison date, and signed NTH leave record.",prior=Q,old=PRE,identity=H,status=V),
    (473,31):row("Marion L Tronoski","A plausible spelling variant does not independently identify the unnumbered filing or earlier work.","Recover full signature, branch or original work statement."),
    (473,32):code("Louis J Trotta","The protected field selects a February 1943 machine-shop category. Three other literal cards do not identify his employer.","Find the named shop and role from a dated record."),
    (473,33):code("Robert E Trotter","The protected April 1943 Army card records general farm hands. Three other literal records do not identify his employer or expand the middle initial.","Request a named farm or proprietor and first posting."),
    (473,34):row("Albert L Troughton","One May 1942 literal card is not independently tied to the unnumbered filing.","Check signed middle name and a second independent identifier.",status=ID),
    (473,35):row("Peter D Troupos","The exact comparison missed; no earlier role safely follows from spelling or nationality guesses.","Check the signature, field type and first assignment.",status=ID),
    (473,36):row("Howell B Trousdale","The exact comparison missed. Later initialized-name leads are not proof of an earlier workplace.","Check the complete signed name, branch and work history.",status=ID),
    (473,37):row("Albert K Trout","The unnumbered Albert filing is separate from Harold's exact comparison. No named earlier job was tied to Albert.","Recover signed occupation and branch."),
    (473,38):code("Harold A Trout","The concordant April 1942 intake records general farmers. It does not establish land ownership, self-employment or a named farm.","Check the work statement and actual work arrangement."),
    (473,39):row("Neva F Troutman","No independently identified earlier affiliation for the printed name.","Seek signed full name and a wartime recruiting or work record."),
    (473,40):row("John E Trowbridge","The padded comparison missed. A September 1942 literal card is unlinked; the initialized name requires enhanced corroboration.","Compare two independent identifiers beyond the name.",status=ID),
    (473,41):code("Thomas J Troxell","The matching August 1942 Reserve card records waiters, not activation or a named dining establishment. The 1941 literal is not linked.","Check the actual employer and activation date."),
    (473,42):row("Herbert Troyke","The exact protected-field comparison missed. No branch or earlier employer is established.","Verify the signed reference and dated occupation.",status=ID),
    (473,43):code("Ernest A Trudeau","The January 1941 matching Army card records stock clerks, not a named employer. Francis's separate filing is not a variant.","Find the named business and dated work statement."),
    (473,44):row("Francis H Trudeau","The padded comparison missed. Ernest's exact comparison cannot be borrowed for Francis.","Verify the original field, full signature and first assignment.",status=ID),
    (473,45):row("Dorothy J Trudel","The separate unnumbered filing does not establish prior work or a link to similarly spelled Trudeau.","Find a wartime appointment and corroborated employer."),
    (473,46):code("John V Truden","The concordant March 1943 card records student status, not a school or employment. Later directory and newspaper references do not identify a wartime school.","Check actual enrollment or graduation and first posting."),
    (474,1):row("Robert E True","Three Army literals lack an independent link to the unnumbered filing. A later same-name banking listing cannot establish an earlier employer.",
                "Check two corroborating identifiers and earlier work before selecting any candidate.",prior="ambiguous",status=ID),
}

PIN = {(473,r):(a,d,c,k) for r,a,d,c,k in (
    (17,"name_agrees","1943-10-25","056",ENTRY),(24,"name_agrees","1943-03-09","685",ENTRY),
    (25,"name_conflict","1945-11-21","000",ENTRY),(32,"name_agrees","1943-02-12","678",ENTRY),
    (33,"name_agrees","1943-04-21","316",ENTRY),(38,"name_agrees","1942-04-28","306",ENTRY),
    (41,"name_agrees","1942-08-28","227",RES),(43,"name_agrees","1941-01-16","138",ENTRY),
    (46,"name_agrees","1943-03-18","992",ENTRY),
)}
PAD={(473,r) for r in (20,40,44)}
EXACT_MISS={(473,r) for r in (19,27,35,36,42)}
HITS={(473,r):1 for r in (16,17,18,24,34,38,40,43,46)}|{(473,32):4,(473,33):4,(473,41):2,(474,1):3}


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    old=[load_old(n) for n in OLD]
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=473",archival_identifier="RG 226, Entry A1-224, Box 786",
             locator="Printed p. 473, rows 14–46. Lief Trondstad and Inge Trondsen are separate entries."),
        dict(idx,key=P+"index474",stable_url=idx["stable_url"]+"#page=474",archival_identifier="RG 226, Entry A1-224, Box 786",
             locator="Printed p. 474, row 1 only."),
        dict(army,key=P+"army",locator="Scoped exact, padded and bounded literal comparisons; protected fields withheld."),
        dict(tech,key=P+"tech",locator="Physical pp. 44–46; intake and Reserve layouts."),
        dict(codes,key=P+"codes",locator="Historical civilian classifications, not employers or work dates."),
    ]
    for key,original,fragment in (
        ("guard","indiana-guard-tripcony-b965","#page=159"),("tritsch","washington-post-tritsch-b965",""),
        ("vaso36","free-library-trivanovitch-b965",""),("vaso-oral","smithsonian-trivanovitch-b965",""),
        ("afi","afi-trivers-b965",""),("anpi","anpi-trombetti-b966","#page=14"),
        ("trondsen-board","nara-trondsen-award-b966","#page=114"),("register","krigsseiler-trondsen-b966",""),
        ("nbl","nbl-tronstad-b966",""),("ffi","ffi-tronstad-b966",""),
    ):
        d=prior_item(old,"sources",original)
        docs.append(dict(d,key=P+key,stable_url=d["stable_url"]+fragment))
    for fields in (
        ("tronstad-board","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=128",
         "Survey of Board Recommendations: Norwegian Army","Office of Strategic Services","National Archives and Records Administration",
         "1945","PDF image 128; wartime recommendation identifies Major Leif Tronstad, Norwegian Army.",A),
        ("ntnu","https://www.ntnu.no/nv/nettutstilling/tronstad","Tronstad og tungtvannet",None,
         "Norwegian University of Science and Technology","2017","Archival exhibition, NTH career chronology; university archive Tek.60.",B),
        ("minerbio","https://www.comune.minerbio.bo.it/it-it/vivere-il-comune/rubriche/partigiani-del-territorio-di-minerbio-2225-1-7f4a7383d21a6600817810f5ff4322e1",
         "Partigiani del territorio di Minerbio",None,"Comune di Minerbio",None,
         "Trombetti Ferruccio section: Italian Army, Lazio Resistance and subsequent OSS assignment.",B),
        ("memoir","https://parridigit.istitutoparri.eu/public/multimediale/1/Monografie/multimedia_source/Vol/um/Volume_V.pdf#page=533",
         "La Resistenza a Bologna: testimonianze e documenti, volume V","Ferruccio Trombetti (testimony)",
         "Istituto storico Parri",None,"Trombetti testimony, PDF image 533 onward; corroborates earlier Army and Resistance service.",B),
        ("siusa","https://siusa-archivi.cultura.gov.it/cgi-bin/siusa/pagina.pl?Chiave=595333&TipoPag=comparc",
         "Trombetti Ferruccio fonds",None,"SIUSA, Italian Ministry of Culture",None,
         "Fonds description and correspondence series, historical archive reference only.",A),
        ("vessel","https://www.krigsseilerregisteret.no/en/skip/29358","M/S Thalatta",None,"Norwegian Centre for the History of Seafarers at War",
         None,"Vessel particulars and fleet affiliation; shipping company does not identify individual payroll.",B),
        ("vaso33","https://catalog.freelibrary.org/Record/772808","The situation in Germany at the beginning of 1933",
         "National Industrial Conference Board","Free Library of Philadelphia","1933",
         "Catalog note from foreword: Trivanovitch prepared the text under the staff economic council.",B),
        ("v-edit","https://www.arhivyu.rs/public/source/aj_9_mizl9_kat.pdf#page=49",
         "Jugoslovenska iseljenička periodika","Archives of Yugoslavia","Archives of Yugoslavia",None,
         "PDF image 49, catalogue entry for Yugoslavia identifying Vaso Trivanovitch; not an OSS or payroll record.",B),
        ("radio","https://nyplorg-data-archives.s3.amazonaws.com/uploads/collection/generated_finding_aids/the21651.pdf#page=15",
         "Edith Meiser papers","New York Public Library","New York Public Library, Billy Rose Theatre Division",None,
         "Box 9 folder 17, radio script credited to Trivers, May 31, 1940; no contract.",B),
        ("warner","https://assets.cengage.com/gale/psm/2056000R.pdf#page=22","Warner Brothers Screenplays, 1930–1950",
         None,"Gale primary-source microfilm inventory",None,"PDF image 22, Warner script credit inventory; no payroll assertion.",B),
    ):
        docs.append(source(P+fields[0],*fields[1:]))

    ids={"nd":"f500e532-8599-537c-8c0b-cf11a8c1ee6b","us-army":"28a26f92-78af-5a1a-9c09-a843eb5975b4",
         "nicb":"7967869c-1f74-5ddd-9f38-95bb495a5579","lazio":"2fc9d9a9-f9db-5ca3-9ba2-4cea0c9149ba",
         "italy":"27e445de-7eff-5a6e-982c-1c1a631eb5b4","navy":"10e18fbd-09f9-5e3f-936b-423ea593c6e3",
         "nth":"0b66eb53-c92e-56f4-9e9a-dd956617532f","hydro":"1886540e-4f2d-59c9-8db2-2b8bad962861",
         "alu":"c1cc8de3-11a2-5f6f-a980-e80870cde8d3","nor-army":"7fe1f71a-6ae9-5437-812e-946a18e377a4"}
    orgs=[existing_org(db,P+k,oid) for k,oid in ids.items()]
    orgs.extend([
        dict(key=P+"cambridge",canonical_name="University of Cambridge",historical_name="University of Cambridge",
             organization_type="university",sector="academia_and_research",city="Cambridge",country="United Kingdom",
             normalization_notes="Research stay is distinct from college affiliation or payroll employment."),
        dict(key=P+"ship",canonical_name="M/S Thalatta (1922)",historical_name="M/S Thalatta",
             organization_type="merchant vessel",sector="business_and_industry",country="Norway",
             normalization_notes="Historical vessel. Owner, fleet, manager and employing entity are distinct."),
    ])
    extra={(473,30):[
        result("cambridge","University of Cambridge","Chemistry research","professional_affiliation","high",B,
               "Research activity reported in 1931–32.",EARLY,
               "Norsk biografisk leksikon dates Tronstad's research stay at the University of Cambridge to 1931–32.",
               "The study identifies the institution and dates, not a Cambridge employment contract.",("nbl",),("tronstad-board",),
               start="1931",end="1932",location=("Cambridge",None,"United Kingdom")),
        result("nor-army","Norwegian Army","Officer; wartime mobilization","military_assignment","high",A,
               "Mobilization context documented in April 1940; later wartime rank independently corroborated.",EARLY,
               "Norwegian biographical sources record Tronstad's Army mobilization in 1940. The wartime Board later lists him as a major.",
               "Earlier military activity is documented; a formal transfer into OSS or an exact individual liaison date is not established.",
               ("nbl","tronstad-board"),("ffi",),start="1940-04"),
    ]}
    refs={(473,15):("guard",),(473,20):("tritsch",),(473,22):("vaso33","vaso36","vaso-oral","v-edit"),
          (473,23):("afi","warner","radio"),(473,28):("anpi","minerbio","memoir","siusa"),
          (473,29):("trondsen-board","register","vessel"),(473,30):("tronstad-board","nbl","ffi","ntnu")}
    variants={(473,25):[],(473,30):["Leif Tronstad","Leif Hans Larsen Tronstad"]}
    batch=None
    for page in (473,474):
        cases={r:(v[0],BOX,v[2],1,v[3],v[4],variants.get((pg,r)),v[5],f"Box 786: {v[6]}",
                  ("army","tech","codes")+refs.get((pg,r),())+(("index474",) if pg==474 else ()),extra.get((pg,r),[]))
               for (pg,r),v in ROWS.items() if pg==page}
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                      reviewer="Before OSS: Box 786 Allied and civilian chronology")
        if batch is None:
            batch=part
        else:
            for k in ("affiliations","claims","person_updates","research_attempts"):
                batch[k].extend(part[k])

    def amend(table,key,**kw):
        batch[table].append(dict(prior_item(old,table,key),**kw))

    def cite(key,statement,timing,support,context=(),**kw):
        amend("claims",key,claim_text=statement,evidence_excerpt=None,evidence_paraphrase=statement,
              identity_match_assessment=statement,match_notes=statement,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context],**kw)

    for pos,(_,_,_,kind) in PIN.items():
        name,_,_,_,_,note,_=ROWS[pos]
        slug=name.casefold().replace(" ","-")
        if pos==(473,25):
            cite("identity-frank-trojohak-army-b966",TROJOHAK,"November 1945 is outside OSS's wartime existence.",
                 ("index","army"),("tech",),claim_confidence="medium",publication_status="publish_qualified")
            continue
        b=965 if pos==(473,17) else 966
        precision=("Civilian category recorded at Reserve accession; work and activation dates unknown."
                   if kind==RES else "Civilian category recorded at Army intake; work or enrollment dates unknown.")
        amend("affiliations",f"{slug}-occupation-b{b}",start_date=None,end_date=None,
              relationship_type="student" if pos==(473,46) else "unknown",employer_name_status=None,
              pre_oss_temporal_basis=OPEN,date_precision=precision,research_notes=note)
        cite(f"identity-{slug}-army-b{b}",note,precision,("index","army"),("tech",))
        cite(f"occupation-{slug}-army-b{b}",note,precision,("army","codes"),("tech",))

    amend("affiliations","bonnell-tripcony-indiana-guard-b965",organization_key=P+"nd",start_date=None,end_date=None,
          date_precision="Listed in the 1938 annual roster; enlistment and separation dates unknown.")
    cite("prewar-bonnell-tripcony-guard-b965",ROWS[(473,15)][5],"The roster establishes a point in time, not an immediate handoff.",("guard",),("index",))
    amend("affiliations","arthur-tritsch-army-b965",organization_key=P+"us-army",end_date=None,
          date_precision="Enlisted in 1941; precise preceding assignment or transfer date not documented.")
    cite("immediate-arthur-tritsch-army-b965",ROWS[(473,20)][5],"An Army-to-OSS pathway is plausible, not an explicit transfer date.",("tritsch",),("index","army"))
    amend("affiliations","vaso-trivanovitch-nicb-b965",organization_key=P+"nicb",end_date=None,
          date_precision="Work documented in 1933 and 1936; exact staff dates and final civilian employer not proved.",research_notes=VASO)
    cite("prewar-vaso-trivanovitch-nicb-b965",VASO,"The publication record is earlier; the wartime agency and sequence are still unclear.",
         ("vaso33","vaso36"),("vaso-oral","v-edit"))
    cite("prewar-barry-trivers-screenwriter-b965",TRIVERS,"Earlier dated credits; no individual employment contract or end date.",
         ("afi","radio","warner"))
    amend("affiliations","barry-trivers-screenwriter-b965",start_date=None,end_date=None,
          date_precision="Dated screen and radio writing credits by 1940–41; full term and employer not established.",research_notes=TRIVERS)
    cite("identity-ferruccio-trombetti-b966",TROMBETTI,"The earlier Resistance role is distinct from subsequent OSS service.",
         ("index","minerbio","memoir"),("siusa","anpi"))
    amend("affiliations","ferruccio-trombetti-resistance-b966",organization_key=P+"lazio",end_date=None,
          date_precision="Lazio Resistance documented from 1943 to the 1944 OSS selection; no dated resignation.",research_notes=TROMBETTI)
    cite("immediate-ferruccio-trombetti-resistance-b966",
         "The municipal and historical accounts place Trombetti's Lazio Resistance work immediately before his OSS selection.",
         "The sequence is explicit; the precise date his previous affiliation ended is not.",("minerbio","anpi"),("memoir",))
    amend("affiliations","ferruccio-trombetti-hemp-worker-b966",relationship_type="unknown",end_date=None,
          employer_name_status=None,date_precision="Earlier civilian trade; exact work term or employer not named.",research_notes=TROMBETTI)
    cite("prewar-ferruccio-trombetti-hemp-worker-b966","The historical account identifies earlier civilian hemp work without naming an employer.",
         "Earlier occupation; no precise start or termination date.",("anpi",),("minerbio",))
    amend("affiliations","ferruccio-trombetti-italian-army-b966",organization_key=P+"italy",
          role_title="Italian Army conscript; later 2nd Grenadier Regiment",research_notes=TROMBETTI)
    cite("prewar-ferruccio-trombetti-italian-army-b966","Trombetti described his prior Italian Army service in the 2nd Grenadier Regiment.",
         "Earlier military service before the Resistance; not his immediate OSS predecessor.",("memoir","minerbio"),("anpi",))
    amend("affiliations","inge-trondsen-navy-b966",organization_key=P+"navy",end_date=None,
          immediate_pre_oss=False,role_title="Norwegian Navy officer",pre_oss_temporal_basis=EARLY,
          date_precision="Navy training accepted in September 1940; wartime rank corroborated, actual separation unknown.",research_notes=TRONDSEN)
    cite("immediate-inge-trondsen-navy-b966",TRONDSEN,"The documented Norwegian naval affiliation began before OSS and continued during cooperation.",
         ("register","trondsen-board"),("index",),claim_type="other_pre_oss_affiliation")
    amend("affiliations","inge-trondsen-thalatta-b966",organization_key=P+"ship",
          organization_name_as_found="M/S Thalatta",pre_oss_temporal_basis=EARLY,
          research_notes="The vessel's shipping company and wartime fleet are separately recorded; neither establishes Trondsen's payroll employer.")
    cite("occupation-inge-trondsen-thalatta-b966","The seafarer register lists Trondsen as fourth mate aboard M/S Thalatta from January to August 1940.",
         "The muster precedes Navy training; the ship's manager or owner is not automatically his employer.",("register",),("vessel",))
    cite("identity-inge-trondsen-b966",TRONDSEN,"Allied naval identity, not a formal transfer.",("index","trondsen-board","register"))
    cite("identity-leif-tronstad-b966",TRONSTAD,"The wartime award provides an independent identity bridge, not a date of employment transfer.",
         ("index","tronstad-board","ntnu","nbl"),("ffi",),claim_confidence="high",publication_status="published")
    amend("affiliations","leif-tronstad-nth-b966",organization_key=P+"nth",identity_confidence=H,claim_confidence="high",
          publication_status="published",end_date=None,date_precision="NTH docent from 1931, institute head from 1934, professor from 1936; held the role at mobilization in April 1940.",
          research_notes=TRONSTAD)
    cite("last-civilian-leif-tronstad-nth-b966","Norges tekniske høgskole was Tronstad's documented civilian faculty employer at the time of mobilization.",
         "The appointments and April 1940 mobilization are documented. April is not an established final employment date.",
         ("ntnu","nbl","ffi"),("tronstad-board",),claim_confidence="high",publication_status="published")
    for oldname,org,company in (("hydro","hydro","Norsk Hydro"),("norsk-aluminium","alu","Norsk Aluminium Co.")):
        amend("affiliations",f"leif-tronstad-{oldname}-b966",organization_key=P+org,identity_confidence=H,
              claim_confidence="high",publication_status="published",end_date=None,
              date_precision="Consulting reported from 1934; contract terms and end date not established.",
              research_notes="Documented professional affiliation; not necessarily a separate payroll relationship.")
        cite(f"prewar-leif-tronstad-{oldname}-b966",f"Norsk biografisk leksikon names {company} as a consulting affiliation from 1934.",
             "The start year is reported; the compensation terms and employment relationship are not established.",
             ("nbl",),("ntnu","tronstad-board"),claim_confidence="high",publication_status="published")
    for pos,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[pos]
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if status==ID or pos in {(473,22),(473,23),(473,28),(473,29),(473,30)} else priority
        if pos in variants:
            u["replace_name_variants"]=True
        a.update(key=f"{P}attempt-{pos[0]}-{pos[1]}",query_variant_type="box786_documentary_review",
                 query_text=f'"{name}": Box 786 p. {pos[0]}/{pos[1]}; earlier work, previous evidence and applicable archival or Army comparisons.',
                 rejection_reasons=note,candidate_sources_rejected=int(status==ID or pos in {(473,20),(473,21),(473,22),(473,23),(473,29)}))
    EvidenceBundle.model_validate(batch)
    verify_cohort(db,archive,box=BOX,location=LOCATION,printed={pos:PrintedRow(v[0],v[1]) for pos,v in ROWS.items()},
                  pinned=PIN,literal=HITS,padded_misses=frozenset(PAD),exact_misses=frozenset(EXACT_MISS))
    return batch


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
