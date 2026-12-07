"""Review Box 778's 30 printed rows and 29 already-linked people."""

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

BOX, LOCATION, DATE, P = 778, "230/86/42/02", "2026-12-07", "b1514-box778-"
OUT = ROOT / f"research/evidence-box778-closeout_batch-1514_{DATE}.json"
OLD = (
    "evidence-page468-arthur-m-thurston-to-aaron-l-tietelbaum-review_batch-955_2026-10-29.json",
    "evidence-page468-francis-e-tifft-to-paul-tinken-review_batch-956_2026-10-29.json",
    "evidence-page469-george-s-tinlakos-to-bentley-tobin-review_batch-957_2026-10-29.json",
)
CON, CF, TEMP, VERIFIED = "conflicting", "conflicting_sources", "needs_temporal_review", "verified_employer_found"
PIN = {
    (468,12):("name_agrees","1943-05-29","097",ENTRY),
    (468,17):("name_conflict","1944-07-31","513",ENTRY),
    (468,18):("name_agrees","1942-10-16","295",ENTRY),
    (468,19):("name_agrees","1942-09-08","157",RES),
    (468,20):("name_agrees","1942-09-08","157",RES),
    (468,21):("name_agrees","1940-09-16","104",ENTRY),
    (468,22):("name_conflict","1942-04-13","041",ENTRY),
    (468,23):("name_agrees","1942-08-10","022",ENTRY),
    (468,24):("name_agrees","1944-11-10","736",ENTRY),
    (468,36):("name_agrees","1945-12-07","499",ENTRY),
    (468,37):("middle_disagreement","1942-01-13","072",ENTRY),
    (468,39):("name_agrees","1943-03-08","716",ENTRY),
}
HITS = {(468,r):n for r,n in {
    12:3,17:1,18:3,19:1,20:1,21:1,23:1,24:1,29:1,33:1,36:1,37:2,38:1,
}.items()}
OCCS = {
    12:"Managers and officials, not elsewhere classified",
    18:"Elevator operators",
    19:"Insurance salesmen",
    21:"General clerks",
    23:"Lawyers and judges",
    24:"Chauffeurs and drivers, bus, taxi, truck, and tractor",
}
HERMAN = ("The exact protected-field comparison selects an Army card for Daniel W Summers, not Herman F Tierney. "
          "Neither the accession nor the civilian occupation transfers to this filing; the literal Tierney lead "
          "still lacks independent corroboration.")
CORNELIUS = ("The protected field and surname agree, but the Army card reads TIERS CORNELI S. A dropped letter "
             "or the different given name Cornelis remains possible. The earlier aviator attribution is withheld "
             "until a signed wartime source resolves this exact-name disagreement.")
ROBERT = ("The protected field on Robert H Timmons's index row selects an Army card for Robert N Timmons. "
          "The same middle initial appears on a separate OSS filing without an independent identifier. "
          "Neither filing inherits the Army card facts based on the disagreement alone.")
OTWELL = ("The county wartime biographical collection documents Army service beginning in 1936 and identifies "
          "Otwell D Timmons in the wartime theater. The padded Army lead dates December 7, 1945, after OSS "
          "dissolution, and cannot date his first enlistment, predecessor or OSS transfer.")
LOUIS = ("The dated OSS personnel record names Artex Spraying Company immediately before Louis Timpanaro entered "
         "OSS on November 19, 1942. The matched Army card dates March 8, 1943, after this documented OSS entry; "
         "it does not supersede the employer or establish an intervening first Army posting before OSS.")
TIMO = ("Stanford's memorial dates Vladimir P Timoshenko's permanent Food Research Institute staff appointment "
        "from 1936 and documents his wartime OSS consultancy. The 1945 Institute staff list still identifies him "
        "as its economist. The documented employment predates OSS, but no transfer, resignation, or individual "
        "consultancy start date is supplied. Preserve Tinmoshenko as printed and treat the Stanford appointment "
        "as documented earlier and overlapping employment, not as a verified handoff into OSS.")
TIHANY = ("A dissertation bibliography identifies Leslie C Tihany at Northwestern in 1936. The 1942 ACLS report "
          "identifies him with Harvard and credits him for a Hungarian grammar. Neither source names a paid "
          "academic appointment; the obituary records Army service but not a dated transition into OSS.")
TIKANDER = ("The July 1940 federal pleading identifies Wilho Tikander as a Justice Department Special Attorney. "
            "A 1933–34 fraternity periodical lists him at DePaul without a role or degree. The 1943 Stockholm record "
            "and later wartime OSS memos do not date when he left Justice or rule out an intervening assignment.")

# Display name, prior identity/status, new identity/status, finding and next action.
ROWS = {
    (468,9):("Edward T Tiche",U,ARCHIVE,U,ARCHIVE,"No independently linked dated posting or civilian role under the printed spelling.","Find a signed name and earliest appointment before considering variants."),
    (468,12):("James M Tidwell",H,OCC,H,OCC,None,"Identify the employing business or appointment; this category does not name a firm."),
    (468,13):("Jane V Tidwell",U,ARCHIVE,U,ARCHIVE,"No early work tied to the initialized filing; Jane W is separate.","Verify the full middle name, employment forms and first appointment."),
    (468,14):("Jane W Tidwell",U,ARCHIVE,U,ARCHIVE,"No corroborated prior role. The preceding Jane V record does not identify this person.","Compare signed name before assigning a source about either Jane Tidwell."),
    (468,15):("William A Tidwell",U,ARCHIVE,U,ARCHIVE,"No independently verified pre-OSS assignment or employer for this filing.","Seek the full signed name and two identifying details."),
    (468,16):("Loren A Tiegland",U,ARCHIVE,U,ARCHIVE,"Exact and variant-name checks did not establish a wartime bridge.","Verify original spelling and the earliest signed posting."),
    (468,17):("Herman F Tierney",U,ARCHIVE,CON,CF,HERMAN,"Compare the protected field and full signature in the indexed folder."),
    (468,18):("Joseph E Tierney",H,OCC,H,OCC,None,"Seek employment or union records naming the workplace."),
    (468,19):("Philip D Tierney",H,OCC,H,OCC,None,"Keep both printed rows linked. Find the named insurer or agency and any dated activation order."),
    (468,20):("Philip D Tierney",H,OCC,H,OCC,None,"Repeat printed filing, not a second person or research attempt."),
    (468,21):("Francis R Tierno",H,OCC,H,OCC,None,"Identify the office or employer and end of civilian work."),
    (468,22):("Cornelius Tiers",H,OCC,CON,CF,CORNELIUS,"Verify the complete given name and first posting against a signed document."),
    (468,23):("Aaron L Tietelbaum",H,OCC,H,OCC,None,"Find a contemporary bar or legal directory. The better-known Teitelbaum namesake is not an established match."),
    (468,24):("Francis E Tifft",H,OCC,H,OCC,None,"Find the transport employer and relation between November 1944 accession and OSS."),
    (468,26):("Leslie C Tihany",H,OCC,H,TEMP,TIHANY,"Check dated Harvard appointment and Army accession documentation before assigning a final employer or posting."),
    (468,27):("Wilho Tikander","confirmed","completed","confirmed",TEMP,TIKANDER,"Find the DePaul role and a dated Justice separation or firsthand initial OSS appointment."),
    (468,28):("Ellen Tilden",U,ARCHIVE,U,ARCHIVE,"No contemporaneous employer or appointment independently linked to this name.","Get original signature and dated work record."),
    (468,29):("Fred F Tilden",U,ARCHIVE,U,ID,"One literal candidate did not meet the threshold for this filing.","Verify full middle name and a second distinct identifier."),
    (468,30):("Maurice Tillier",U,ARCHIVE,U,ID,"A French press history names a 1943 hire with this name but does not link it to the indexed OSS filing.","Check the signed personnel file before attributing the press job or any French posting."),
    (468,31):("Fritz G Tillisch",H,"completed",H,"completed","The Danish scholarly chronology documents regular Army service and a later wartime Danish assignment, but no dated OSS transfer.","Keep the indexed Fritz spelling and search the Allied assignment or liaison paper before claiming an immediate handoff."),
    (468,32):("David E Tillquist",U,ARCHIVE,U,ARCHIVE,"No exact initialized person or dated employer linked to the wartime filing.","Verify original signature and first assignment; check Tillquist variants without rewriting the source."),
    (468,33):("James L Tilly",H,ARCHIVE,H,ARCHIVE,"The padded comparison missed and the literal Army lead is unaccepted. Existing wartime reports corroborate the officer, not his prior position.","Seek original commissioning and first assignment orders."),
    (468,34):("John T Timlin",U,ARCHIVE,U,ID,"The exact protected-field comparison missed; a namesake is not a substitute.","Verify the original field type, signed name and earlier appointment."),
    (468,35):("Eric W Timm",U,ARCHIVE,U,ARCHIVE,"No independently linked prior role; Eric, Erik and Erich need source corroboration.","Check signed spelling, service and chronology."),
    (468,36):("Otwell D Timmons",H,"completed",H,TEMP,OTWELL,"Find the 1936 enlistment, any intermediate postings and the first OSS attachment order."),
    (468,37):("Robert H Timmons",U,ARCHIVE,CON,CF,ROBERT,"Compare original signed initials and service fields in both folders."),
    (468,38):("Robert N Timmons",U,ARCHIVE,U,ID,ROBERT,"Seek corroboration from his own filing; do not import Robert H's Army candidate."),
    (468,39):("Louis Timpanaro","confirmed",VERIFIED,"confirmed",VERIFIED,LOUIS,"Retain the employer and precedence; separate the later Army accession from earlier work."),
    (469,2):("Vladimir Tinmoshenko",H,VERIFIED,H,VERIFIED,TIMO,"Seek Stanford leave or OSS appointment records for individual dates; preserve the documented overlap."),
    (469,4):("Amedee Tinners",U,ARCHIVE,U,ARCHIVE,"No earlier work tied to the uninitialized filing, including searches under accented variants.","Check the signed first name, place of service and earliest appointment."),
}


def army_note(pos):
    _,date,_,layout=PIN[pos]
    point="reserve accession, not activation" if layout==RES else "Army accession"
    tail=" The two printed rows share the same protected field and documented person link." if pos==(468,19) else ""
    return (f"The concordant Army card dates {point} to {date} and lists the civilian category {OCCS[pos[1]]}. "
            f"It does not name an employer, date civilian work or establish an OSS transfer.{tail}")


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old=[load_old(f) for f in OLD]
    idx,army,tech,codes=official()
    prior_sources={
        "afsa":"afsa-tihany-b956","language":"cambridge-tihany-b956","doj-letter":"doj-tobacco-tikander-b956",
        "entry210":"nara-entry210-tikander-b956","tillisch":"lex-tillisch-b956","county":"young-county-timmons-b956",
        "board":"goodfellow-board-b956","stanford-memorial":"stanford-timoshenko-b957",
    }
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=468",
             archival_identifier="RG 226, Entry A1-224, Box 778",
             locator="Printed p. 468 rows 9, 12–24, 26–39; includes both Tierney filings."),
        dict(idx,key=P+"index469",stable_url=idx["stable_url"]+"#page=469",
             archival_identifier="RG 226, Entry A1-224, Box 778",locator="Printed p. 469 rows 2 and 4, visually checked."),
        dict(army,key=P+"army",locator="Box 778 exact, padded and bounded literal comparisons; protected fields withheld."),
        dict(tech,key=P+"tech",locator="Physical pp. 44–46; accession, civilian categories and reserve layout."),
        dict(codes,key=P+"codes",locator="Historical civilian categories, not named employment."),
        *(dict(prior_item(old,"sources",k),key=P+n) for n,k in prior_sources.items()),
        source(P+"stanford-staff","https://ageconsearch.umn.edu/record/143568/files/wheat-1945-001.pdf#page=3",
               "Wheat in the World Economy: A Guide to Wheat Studies","Food Research Institute",
               "Stanford University","1945","PDF image 3, Food Research Institute staff list; Vladimir P. Timoshenko, Economist.",A),
        source(P+"dissertation","https://files.eric.ed.gov/fulltext/ED016966.pdf#page=116",
               "A Bibliography of American Doctoral Dissertations in Linguistics, 1900–1964","Phillip R. Rutherford",
               "Center for Applied Linguistics / ERIC","1968","Entry 1519, dissertation by Leslie C. Tihany; Northwestern University, 1936.",B),
        source(P+"acls","https://languagelog.ldc.upenn.edu/myl/JoosImprovisingReconverting.pdf#page=6",
               "Report of the First Year's Operation of the Intensive Language Program","American Council of Learned Societies",
               "American Council of Learned Societies","1942-11-30","PDF image 6; Hungarian grammar contribution and Harvard attribution.",A),
        source(P+"tomahawk","https://www.alphasigmaphiarchives.org/wp-content/uploads/2017/09/1933-34_Winter.pdf#page=18",
               "The Tomahawk, winter 1933–34",None,"Alpha Sigma Phi","1934","PDF image 18; alumni news lists Tikander at DePaul.",C),
        source(P+"virta","https://otava.kauppakv.fi/onix/media/6039053#page=20",
               "Operaatio Kekkonen: Lännen agentit Tamminiemen sisäpiirissä","Mikko Virta","Otava","2022",
               "PDF image 20; August 1943 Stockholm encounter and description of the named OSS official.",C),
        source(P+"dissolution","https://history.state.gov/historicaldocuments/frus1945-50Intel/d14",
               "Executive Order 9621","Harry S. Truman","Office of the Historian, U.S. Department of State",
               "1945-09-20","Section 3; October 1 effective date of OSS dissolution.",A),
        source(P+"press","https://excerpts.numilog.com/books/9782221058831.pdf#page=58",
               "AFP : une histoire de l'Agence France-Presse, 1944–1990","Jean Huteau and Bernard Ullmann",
               "Robert Laffont","1992","PDF image 58; a press namesake's 1943 hire, not a verified link to the index filing.",C),
    ]
    ids={
        "army":"0c4e35ec-7297-5e38-a871-3742b6eac546","doj":"9e3f0482-04d1-5745-ac04-4ed0d5132090",
        "stanford":"63b7b9f4-ee2a-51b3-b83a-d483901bdc38","usda":"309ca729-5942-5834-b601-7d25f4000e84",
        "michigan":"4ee8a858-3cd1-5a2d-94a7-0d3c7a3fdb3a","cornell":"071b0578-b337-5624-99a1-aab6608eb2f5",
        "northwestern":"010d3e98-f501-58c2-a2ad-ba0dc45aaf81","harvard":"2566673f-b5f3-5264-bbcf-482524c1e77e",
        "otwell-army":"28a26f92-78af-5a1a-9c09-a843eb5975b4","artex":"65427e19-eac5-57a9-91fd-97c647e59502",
    }
    orgs=[existing_org(db,P+k,id_) for k,id_ in ids.items()]
    orgs += [
        dict(key=P+"bae",canonical_name="Bureau of Agricultural Economics",historical_name="Bureau of Agricultural Economics",
             organization_type="federal bureau",sector="federal_government",country="United States",
             parent_organization_id=ids["usda"],normalization_notes="U.S. Department of Agriculture bureau; separate from the parent department."),
        dict(key=P+"depaul",canonical_name="DePaul University",historical_name="DePaul University",
             organization_type="university",sector="academia_and_research",country="United States",city="Chicago",state_or_region="Illinois",
             normalization_notes="DePaul attribution in 1933–34 alumni news is not proof of a degree or employment."),
    ]
    context={
        (468,26):("afsa","language","dissertation","acls"), (468,27):("doj-letter","entry210","tomahawk","virta"),
        (468,30):("press",), (468,31):("tillisch",), (468,36):("county","dissolution"), (468,39):("board",),
        (469,2):("stanford-memorial","stanford-staff"),
    }
    b=None
    for page in (468,469):
        cases={}
        for pos,(name,_,before,identity,status,match,follow) in ROWS.items():
            if pos[0]!=page or pos==(468,20):
                continue
            _,row=pos
            refs=("army",)+context.get(pos,())
            roles=[]
            if page==468 and row in OCCS:
                match=army_note(pos)
                refs+=("tech","codes")
                _,date,_,layout=PIN[pos]
                title="Army reserve accession; activation unknown" if layout==RES else "Army accession; first posting unknown"
                roles.append(result("army","U.S. Army",title,"military_assignment","medium",A,
                    "Date of accession only; first posting, civilian dates and OSS transfer not established",OPEN,
                    f"The concordant Army card records accession on {date}.",match,("army","tech"),start=date))
            if pos==(468,26):
                roles.extend([
                    result("northwestern","Northwestern University","Doctoral student in linguistics","student","high",B,
                        "Dissertation listed for 1936; first enrollment date not supplied",EARLY,
                        "The doctoral bibliography lists Leslie C Tihany's 1936 linguistics dissertation at Northwestern.",
                        "A dissertation documents study, not an employer.",("dissertation",),("afsa",),
                        end="1936",location=("Evanston","Illinois","United States")),
                    result("harvard","Harvard University","Language scholar; role at Harvard not specified",
                        "professional_affiliation","medium",A,"Affiliation reported in November 1942; term and employment unknown",OPEN,
                        "The November 1942 ACLS report identifies Tihany with Harvard and credits his preparation of a Hungarian grammar.",
                        "The report does not name a paid role or establish whether this affiliation preceded his OSS appointment.",
                        ("acls",),("afsa","dissertation"),location=("Cambridge","Massachusetts","United States")),
                ])
            if pos==(468,27):
                roles.append(result("depaul","DePaul University","Institutional affiliation; role not specified","professional_affiliation","medium",C,
                    "Mentioned in winter 1933–34; exact dates and relationship unspecified",EARLY,
                    "Alpha Sigma Phi's winter 1933–34 alumni news lists Wilho Tikander at DePaul University.",
                    "The brief notice alone does not establish law enrollment, graduation or employment.",
                    ("tomahawk",),("doj-letter",),location=("Chicago","Illinois","United States")))
            if pos==(469,2):
                roles.extend([
                    result("bae","Bureau of Agricultural Economics, U.S. Department of Agriculture","Senior agricultural economist",
                        "employment","high",B,"1934–36; exact appointment and separation dates not supplied",EARLY,
                        "Stanford's memorial records Timoshenko as a senior agricultural economist in the USDA's Bureau of Agricultural Economics in 1934–36.",
                        "This government employment preceded the 1936 permanent Stanford appointment.",("stanford-memorial",),
                        start="1934",end="1936",field="named"),
                    result("michigan","University of Michigan, Bureau of Business Research","Research affiliation; terms not specified",
                        "professional_affiliation","medium",B,"1928–34; exact appointment and terms are not supplied",EARLY,
                        "The memorial describes Timoshenko's University of Michigan work from 1928 to 1934, particularly with the Bureau of Business Research.",
                        "The account names research products but does not give an appointment contract or paid rank.",
                        ("stanford-memorial",),start="1928",end="1934",location=("Ann Arbor","Michigan","United States")),
                    result("cornell","Cornell University","Doctoral study on an International Education Board fellowship","student","high",B,
                        "1926–27 academic year; exact admission and graduation days not supplied",EARLY,
                        "The memorial records doctoral study at Cornell in 1926–27 on an International Education Board fellowship.",
                        "The fellowship supports student status and does not establish employment.",("stanford-memorial",),
                        start="1926",end="1927",location=("Ithaca","New York","United States")),
                ])
            variants=["Vladimir P. Timoshenko"] if pos==(469,2) else None
            cases[row]=(name,BOX,before,1,identity,status,variants,match,f"Box 778: {follow}",refs,roles)
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                      reviewer="Before OSS: Box 778 documented employment, training, and repeat-filing audit")
        if b is None:
            b=part
        else:
            for table in ("affiliations","claims","person_updates","research_attempts"):
                b[table].extend(part[table])

    def amend(table,key,**values):
        b[table].append(dict(prior_item(old,table,key),**values))

    def recite(key,match,sequence,support,context=(),**values):
        amend("claims",key,evidence_excerpt=None,evidence_paraphrase=match,match_notes=match,
              identity_match_assessment=match,temporal_assessment=sequence,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context],**values)

    for row,label in OCCS.items():
        batch=956 if row==24 else 955
        note=army_note((468,row))
        amend("affiliations",f"army-category-row{row}-b{batch}",role_title=label,relationship_type="unknown",
              start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
              date_precision="Civilian category on accession; actual work dates unknown.",research_notes=note)
        recite(f"category-row{row}-army-b{batch}",note,"The Army date does not establish an end to civilian work.",
              ("army","codes"),("tech",),claim_text=note)
        recite(f"identity-row{row}-army-b{batch}",note,"The documented accession is not the OSS transfer.",
              ("index","army"),("tech",))
    # Preserve the disputed evidence as claims, not as an attributed occupation in the public timeline.
    amend("affiliations","army-category-row22-b955",relationship_type="unknown",start_date=None,end_date=None,
          identity_confidence=CON,claim_confidence=CON,publication_status="rejected",
          pre_oss_temporal_basis=OPEN,date_precision="Candidate card name differs; no work or accession dated.",research_notes=CORNELIUS)
    for key in ("identity-row22-army-b955","category-row22-army-b955"):
        recite(key,CORNELIUS,"The card does not establish civilian work or an accession for the indexed name.",
              ("index","army"),("tech",),claim_text=CORNELIUS,claim_confidence=CON,publication_status=CON)
    amend("affiliations","doj-special-attorney-wilho-tikander-b956",organization_key=P+"doj",end_date=None,
          date_precision="Contemporary observation July 24, 1940; actual term boundaries unknown.",research_notes=TIKANDER)
    recite("doj-special-attorney-wilho-tikander-claim-b956",TIKANDER,
          "The 1940 pleading dates a role observation, not Justice separation or an OSS transfer.",("doj-letter",),("entry210","virta"))
    recite("identity-wilho-tikander-b956",TIKANDER,
          "Stockholm evidence concerns his wartime role, not the start of Justice employment or first day in OSS.",
          ("index","doj-letter","entry210"),("virta","tomahawk"))
    recite("identity-leslie-tihany-b956",TIHANY,"The timing of Army entry or OSS assignment is not established.",
          ("index","afsa","dissertation","acls"),("language",))
    amend("affiliations","us-army-otwell-timmons-b956",organization_key=P+"otwell-army",
          date_precision="County biographical chronology reports entry in 1936; December 1945 card is not first entry.",
          research_notes=OTWELL)
    recite("us-army-otwell-timmons-claim-b956",OTWELL,
          "December 7, 1945, postdates formal OSS dissolution; the preceding unit is not established.",
          ("county",),("army","dissolution"),
          claim_text="Army service began by 1936. The Army is the probable branch-level predecessor, not a verified immediate unit or dated transfer.")
    for key in ("immediate-artex-louis-timpanaro-b956","last-civilian-artex-louis-timpanaro-b956"):
        recite(key,LOUIS,"November 19, 1942, dates OSS entry; March 8, 1943, is the later Army record.",
               ("board",),("army","tech"))
    amend("affiliations","artex-spraying-louis-timpanaro-b956",organization_key=P+"artex",research_notes=LOUIS)
    amend("affiliations","stanford-timoshenko-b957",organization_key=P+"stanford",
          immediate_pre_oss=False,last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,
          date_precision="Permanent staff from 1936; joined emeritus ranks in 1950; individual OSS consultancy dates unknown.",
          research_notes=TIMO)
    recite("identity-vladimir-timoshenko-b957",TIMO,"The evidence supports the named economist, not an exact OSS start date.",
           ("index469","stanford-memorial","stanford-staff"))
    recite("stanford-immediate-vladimir-timoshenko-b957",TIMO,
           "Stanford employment predated and overlapped the wartime period; no specific handoff or resignation is documented.",
           ("stanford-memorial","stanford-staff"),claim_type="other_pre_oss_affiliation",
           claim_text="Timoshenko was a permanent Stanford Food Research Institute staff member from 1936; the 1945 list still names him as its economist.")
    recite("stanford-last-civilian-vladimir-timoshenko-b957",TIMO,
           "The sources document a continuing Stanford appointment, not an exit from civilian employment.",
           ("stanford-memorial","stanford-staff"),claim_confidence="low",publication_status="rejected",
           claim_text="Withdrawn: no source establishes Stanford as a last civilian employer before a transfer out of civilian employment.")

    for pos,u,a in zip((pos for pos in ROWS if pos!=(468,20)),b["person_updates"],b["research_attempts"],strict=True):
        pg,row=pos
        name,_,_,_,_,match,_=ROWS[pos]
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if pos in {(468,17),(468,22),(468,27),(468,37),(469,2)} else priority
        a.update(query_text=f'"{name}": Box 778 p. {pg}/{row}; index, protected-field comparisons and cited historical sources.',
                 query_variant_type="box778_documentary_review",rejection_reasons=match or army_note(pos),
                 candidate_sources_rejected=int(pos in {(468,17),(468,22),(468,30),(468,37),(468,38)}))
        if pos in {(468,17),(468,37)}:
            b["claims"].append(dict(key=P+f"conflict-{row}",person_id=u["person_id"],claim_type="identity",
                claim_text=match,evidence_paraphrase=match,identity_match_assessment=match,temporal_assessment=
                "The discordant card cannot date an accession, assignment or occupation for the index filing.",
                source_quality=A,claim_confidence=CON,publication_status=CON,match_notes=match,
                sources=[dict(source_key=P+k) for k in ("index","army","tech")]))

    verify_cohort(db,archive,box=BOX,location=LOCATION,
        printed={pos:PrintedRow(v[0],v[1]) for pos,v in ROWS.items()},pinned=PIN,literal=HITS,
        padded_misses=frozenset({(468,33)}),padded_matches=frozenset({(468,36)}),exact_misses=frozenset({(468,34)}),
        spelling_checks={(468,17):("SUMMERS","DANIEL","W"),(468,22):("TIERS","CORNELI","S"),
                         (468,37):("TIMMONS","ROBERT","N")},
        linked_row_groups=frozenset({frozenset({(468,19),(468,20)})}))
    EvidenceBundle.model_validate(b)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
