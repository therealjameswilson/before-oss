"""Replace the remaining page 281 discovery-only traces with reviewed outcomes."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1191-p281-close-"
OUT = ROOT / "research/evidence-page281-closeout_batch-1191_2026-12-01.json"
I, R, O = "needs_identity_review", "requires_archival_review", "occupation_only_found"
CASES = {
    1: ("Lot D Lockwood",(0,0),R,"Lot D. Lockwood / Lot Dimon Lockwood; civilian P-6 and legal records",
        "No literal Army name. Later litigation and personnel references do not establish a work history before OSS. Older real-estate listings referring to a lot or another Lockwood do not identify this person.",
        "Find complete D., date and office of the first civilian appointment, and a dated earlier employer."),
    4: ("Carl G Lodolce",(0,0),I,"Carl G. Lodolce / Carl G. Lo Dolce; Army technician and earlier work",
        "No literal Army name or exact field hit. A spacing variant and contemporaneous similarly spelled people do not establish the indexed technician's identity or a dated job.",
        "Read signed G., variant spacing and first wartime unit; match a dated independent workplace."),
    6: ("R. Barbara Lodzieski",None,R,"R. Barbara Lodzieski / Barbara Lodzieski; P-2 and compound given name",
        "No literal result in the compound name scan. The given string is outside the single-given census. Neither the same surname in the preceding filing nor civilian discovery establishes the complete R. or earlier work.",
        "Read the signed complete name and appointment independent of Edward Lodzieski, then locate prior work."),
    7: ("Edwin N Loeb",(2,0),I,"Edwin N. Loeb / Edwin Loeb; P-4, legal namesakes and prior work",
        "Both literal Army names have different middle initials. Entertainment-law material for an Edwin with a different initial cannot substantiate this indexed N., civilian appointment or earlier job.",
        "Check signed N., first locality and earlier employment without importing a Hollywood namesake's role."),
    9: ("Max Loeb",(1,0),I,"Max Loeb; first-lieutenant original versus the private original",
        "One literal Army name occurs, but the lieutenant's exact protected field returns no card. The matching card for the same-name private shares a different field with other originals. No civilian history transfers.",
        "Compare signed appointment and grade sequence across both Max Loeb originals and the other shared-field filings."),
    12: ("Milton G Loeffler",(0,0),I,"Milton G. Loeffler / Milton G. Löffler; commissioned filing and earlier work",
         "No literal Army or exact field result. Same-family-name entries and changed orthography do not confirm complete G. and the earlier appointment or employment.",
         "Verify signed surname, complete G., initial locality and independent earlier work."),
    13: ("ndrew L Loehr",(0,0),I,"ndrew L. Loehr / Andrew L. Loehr; aviation mechanic and wartime commission",
         "The visual original prints ndrew; no literal name or padded hit. A published Andrew L. Loehr career account dates early mechanical work and Army aviation work and independently matches the 1942 second-lieutenant grade. The missing first letter remains an unverified reading and no signed OSS link was found.",
         "Check the complete signed name and signed OSS attachment. Verify the date, civilian or military basis and employer of each mechanical position."),
    14: ("Fritz Loenholdt",(0,0),I,"Fritz Loenholdt / Fritz Lønholdt; publications and organization chronology",
         "No literal Army name. Cornell credits the author of an El Salvador report within a grouped folder range, but a bibliographic reference independently dates the report to 1953. Period society leads do not establish an employing institution or a signed OSS match.",
         "Find a dated original society appointment, signed OSS identity and prewar occupation. Do not date the El Salvador report backward."),
    16: ("Charles Loescher",(0,0),I,"Charles Loescher / Charles Lœscher; printed Comman and wartime assignments",
         "No literal Army name. The printed grade and language variants do not independently identify the person's full name, service, or earlier work. The other Loescher filing remains distinct.",
         "Verify nationality or branch from a signed appointment and obtain a dated work record."),
    17: ("Rudolphe C Loescher",(0,0),I,"Rudolphe C. Loescher / Rudolph C. Loescher; wartime and prewar records",
         "No literal Army name. Variant and surname searches do not establish complete C. or an independently dated pre-OSS employer. No role is borrowed from Charles Loescher.",
         "Confirm written first name, complete C., work dates and the initial assignment from the signed file."),
    19: ("Francis R Loetterle",(0,0),O,"Francis R. Loetterle; Nebraska class record and OSS participant interview",
         "The Nebraska alumni record supplies the same distinctive initialized name and class of 1940; a first-person interview independently places Francis Loetterle in the OSS. The short protected field returned no padded match. The 1941 congressional search result lists Marvin F. Loetterle, not Francis R.",
         "Obtain the dated graduation record, earliest Army or OSS appointment and named civilian employer. The later executive or patent record does not establish an earlier job."),
    20: ("Eva M Loewenfield",(0,0),I,"Eva M. Loewenfield / Eva Loewenfeld; civilian P-2 and earlier employer",
         "No literal Army name. Differently initialized or differently named Loewenfeld biographies do not identify this original's M., P-2 appointment, or earlier work. The institutional exhibit on Irene Loewenfeld is a different given name.",
         "Verify complete M., signed surname and first locality, and match employment from separate period evidence."),
    22: ("Marion Loftis",(1,0),I,"Marion Loftis; displaced numeric rank field and prior occupation",
         "One literal Army name exists but the padded test returned no candidate. The original's numeric rank-column content is not an interpretable grade. Neither similarly named war records nor local entries independently establish identity or work.",
         "Read the signed grade and correct full protected field plus first duty or civilian location. Keep the raw source row preserved."),
    23: ("Don R Logan",(2,0),R,"Don R. Logan / Donald R. Logan; CAF-7 and earlier civic work",
         "Neither of two literal Army names agrees on R. Expanded Don and Donald results do not tie an employer or first CAF-7 appointment to this filing.",
         "Verify complete R. and civil hiring office, and corroborate employment dates independently."),
    26: ("Raymond L Logsdon",(4,2),I,"Raymond L. Logsdon; naval records and earlier civilian occupation",
         "Two of four literal Army names agree on L. and the padded field comparison is negative. Navy namesake and rating results do not establish a prior civilian pharmacy or named employer.",
         "Find signed naval unit, complete L. and a separate dated civilian work record."),
    27: ("Arthur H Logue Jr.",(2,1),I,"Arthur H. Logue Jr.; lieutenant, suffix and separate Arthur A. Logne lead",
         "One of two literal Army names corroborates H. but the exact field comparison returned no match. The Reserve card for Arthur A. Logue from another filing has a different initial; no date, employer or identity transfers.",
         "Verify full H., signed suffix, commission and prior work independently of the Logne file."),
    28: ("Juliet M Lohr",(0,0),R,"Juliet M. Lohr / Juliet Lohr; CAF-5 and dated work",
         "No literal Army name. Period Lohr records do not match the full M. and first civilian appointment to a dated earlier employer.",
         "Request the signed name, original hiring office and a previous work declaration."),
    29: ("Arline C Lohrke",(0,0),R,"Arline C. Lohrke / Arlene C. Lohrke; civilian CAF-4 and publishing leads",
         "No literal Army name. The prewar publishing records surfaced under Lohrke are differently given names; neither a publication nor a namesake's work proves employment by this C.",
         "Verify signed given and middle names, hiring office and a separate earlier work record."),
    30: ("Karl J Lohrmann",(0,0),I,"Karl J. Lohrmann / Carl J. Lohrmann; Army technician and period work",
         "No literal Army name or exact card. Germanic spelling variants and wartime candidates do not independently corroborate complete J., first unit or previous employment.",
         "Check signed given name, protection field and wartime unit before adopting a workplace."),
    32: ("Anthony M Loincono",(0,0),I,"Anthony M. Loincono / Loiacono / Lo Iacono; literal name and civilian work",
         "The original prints Loincono, and there is no literal Army name. Any simpler alternate surname is a search hypothesis, not evidence of a signed name, first unit, or employer.",
         "Verify signed letters and full M.; independently confirm first duty and earlier employment."),
    33: ("Guido Loix",(0,0),I,"Guido Loix; civilian filing and French/Dutch period records",
         "No literal Army name. Contemporary and institutional leads with the surname do not identify the original's signed first appointment or date a civilian workplace. Later namesakes are not matched.",
         "Verify the written name, first locality and work statement before seeking a related national or business archive."),
    34: ("Lois Lombard",(0,0),I,"Lois Lombard; NARA Director’s Office named cross-reference and earlier job",
         "No literal Army name. The director's roll list names Lois Lombard and supplies a file pointer but no job, date of entry, or documentary career details.",
         "Request the Roll 9 item and Box 460 dossier together. Locate the dated earlier work declaration without guessing the listed person's function."),
    36: ("Frank P Lombardi",(28,4),I,"Frank P. Lombardi; printed 2 CND L, common name and dated occupation",
         "Four of 28 literal Army names agree on P. and the exact comparison is negative. The notation and common name do not establish any particular first assignment or employer.",
         "Corroborate signed full P., original grade, unit and a separate dated employer."),
    39: ("Cesare Lombrosso",(0,0),I,"Cesare Lombrosso / Cesare Lombroso; preserve printed double-s and disambiguate",
         "No literal Army name. The Italian resistance biography and American neurology memorial describe different people with the single-s surname. Neither links the signed name, opening OSS appointment and earlier work to this original.",
         "Check written surname and wartime identity, birthplace or branch where relevant, and exact prior employer. Do not select a famous namesake."),
    42: ("Frederick W London",(1,1),I,"Frederick W. London / Fred W. London; period employment and candidate trace",
         "One literal Army name agrees on W. but no comparable protected field or separate dated assignment verifies a connection to the ungraded original. Later legal or namesake records do not establish earlier employment.",
         "Check full W., first assignment and an independently dated work source."),
    44: ("Sigurd K Lonegren",(0,0),I,"Sigurd K. Lonegren / Löngren; lieutenant and Scandinavian variants",
         "No literal Army name. Surname variants do not independently resolve full K., nationality or branch, original commission, or earlier work.",
         "Verify exact signed spelling, full K. and first assignment, then use dated national sources."),
    45: ("Ruth Lonergan",(1,0),I,"Ruth Lonergan; T-3, protected-field formatting and earlier work",
         "One literal Army name is not independently linked to the indexed technician. The formatted protected value is outside the simple exact comparison. No verified unit or dated workplace justifies adopting a namesake's occupation.",
         "Read signed service field, first unit and prior work statement; do not infer a particular women's branch from rank or name."),
}


def validate(db, comparison, census, compound):
    pin=ARMY_BULK_SHA256,ARMY_BULK_RECORDS
    for c in (census,compound):
        if (c["payload_sha256"],c["army_records_audited"],c["source_page"]) != (*pin,281):
            raise ValueError("Use the pinned page 281 name censuses.")
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != pin:
        raise ValueError("Recheck the protected comparisons.")
    prior=db.execute("""
        SELECT s.source_row_number,p.research_attempt_number,a.source_adapter,a.outcome,a.sources_reviewed
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) JOIN research_attempts a USING(person_id)
        WHERE s.source_page=281 AND p.research_status='in_progress'
    """).fetchall()
    if {r[0] for r in prior}!=CASES.keys() or len(prior)!=len(CASES) or any(
        n!=1 or ad!="loc" or outcome not in {"candidate_found","no_result"} or n_sources
        for _,n,ad,outcome,n_sources in prior
    ):
        raise ValueError("Review the exact discovery-only cohort before closing.")
    for row,(_, counts,*_) in CASES.items():
        if counts is None:
            if str(row) in census["counts_by_printed_row"] or compound["counts_by_printed_row"][str(row)]:
                raise ValueError(f"Recheck multi-token name 281/{row}.")
            continue
        c=census["counts_by_printed_row"][str(row)]
        if (sum(c.values()),c.get("middle_agrees",0)) != counts:
            raise ValueError(f"Recheck same-name counts for 281/{row}.")
    exact,short="exact_eight_digit","seven_digit_zero_padded_lead"
    if {(r["row"],r["comparison_basis"],r["shared_identifier"],len(r["matches"]))
          for r in comparison["rows"] if r["page"]==281 and r["row"] in CASES} != {
        (4,exact,False,0),(9,exact,False,0),(12,exact,False,0),(13,short,False,0),(19,short,False,0),
        (22,short,False,0),(26,short,False,0),(27,exact,False,0),(30,exact,False,0),(36,exact,False,0)
    }:
        raise ValueError("Recheck the exact and padded nonhits at 281.")


def build(db,comparison,census,compound,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    validate(db,comparison,census,compound)
    idx,army,*_ = official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=281",
             archival_identifier="RG 226, Entry A1-224, Boxes 459–460",locator="Printed p. 281; protected fields withheld"),
        dict(army,key=P+"army",locator="Literal-name census and audited exact and padded nonhits; discovery only without corroboration"),
        source(P+"loehr","https://clubrunner.blob.core.windows.net/00000000727/en-ca/files/homepage/andy-loher-s-life/Andyobit8-30-2010v2.pdf#page=1",
               "Andrew L. (Andy) Loehr memorial",None,"Rotary club archive","2010",
               "Page 1, early mechanical work, 1939 Signal Corps recruitment and 1942 lieutenant; no explicit OSS link",C),
        dict(source(P+"cornell","https://rmc.library.cornell.edu/EAD/htmldocs/KCL05169.html",
                    "Guide to the Simon, Fanny Records","Cornell University Library","Cornell University Library",None,
                    "Box 4, folder 3, item 1: author, grouped folder date range not item date",B),
             archival_identifier="Collection 5169"),
        source(P+"mapref","https://biblioteca.inciva.gov.co/storage/Clientes/INCIVA/biblioteca/imagenes/contenidos/103280-0150%20-%20holdridge%60s%20world%20classification%20of%20life%20zones%20a%20reappraisal.pdf#page=6",
               "Holdridge’s world classification of life zones: a reappraisal",None,"INCIVA digital library",None,
               "PDF image 6 bibliography, no. 14, specifies 1953 edition of Loenholdt’s report",C),
        source(P+"nebraska","https://www.huskeralum.org/s/1620/bp23/interior.aspx?gid=1&no_cookie=1&pgid=493&sid=1620",
               "Nebraska Alumni Association: Previous Winners",None,"Nebraska Alumni Association",None,
               "Awards list, Francis R. Loetterle identified as class of 1940",B),
        source(P+"latimes","https://www.latimes.com/archives/la-xpm-1987-11-29-mn-25253-story.html",
               "America’s OSS Agents, Thai ‘Students’ Remember Daring World War II Exploits",None,"Los Angeles Times","1987-11-29",
               "Participant interview identifies Francis Loetterle's OSS service only; retirement career not dated backward",C),
        dict(source(P+"roll9","https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/directors-microfilm-roll-list.pdf#page=13",
                    "Director’s Office microfilm roll list","National Archives and Records Administration","National Archives and Records Administration",None,
                    "PDF image 13, roll 9, entry 61, Lois Lombard; name-only chronological lead",A),
             archival_identifier="RG 226, Director’s Office, Roll 9, File 16652"),
        source(P+"anpi","https://www.anpi.it/biografia/cesare-lombroso","Cesare Lombroso",None,
               "Associazione Nazionale Partigiani d’Italia",None,"Biography of the Italian resistance participant; no link to the double-s filing",B),
        source(P+"neuro","https://www.childneurologysociety.org/memoriam/cesare-lombroso-md-phd/",
               "Cesare Lombroso, MD, PhD",None,"Child Neurology Society",None,
               "Professional memorial, distinct candidate profile; no signed index relationship",B),
    ]
    known={"army-signal":("37fe0e48-9745-5a0a-8e04-6be9bc7c5c91","United States Army Signal Corps"),
           "unl":("c8b79b65-dedb-5c7a-9579-a339891546d0","University of Nebraska")}
    orgs=[dict(supplied_organization(db,k,*v),key=P+k) for k,v in known.items()]
    claims={
        13:[
            result(None,None,"Junior aircraft mechanic (qualified identity)","employment","medium",C,
                   "Reported before 1939; exact dates not established","documented_prewar",
                   "The memorial reports that Andrew L. Loehr became a junior mechanic at an unnamed local airport before his Signal Corps recruitment.",
                   "The first-name restoration is not yet proved and the source names no airport or employing business.",
                   ("loehr",),("index",),field="unnamed",end="1939"),
            result("army-signal","Army Signal Corps","Aircraft work and instruction (qualified identity)","government_assignment","medium",C,
                   "Recruited in 1939; later instructor at Chanute Field, without dated orders","documented_prewar",
                   "The memorial places the candidate in Army Signal Corps aircraft work in 1939 and later in aviation instruction at Chanute Field.",
                   "The account does not establish whether the 1939 position was initially civilian or military. The 1942 commission and exact first OSS date need original orders.",
                   ("loehr",),("index",),start="1939"),
        ],
        19:[
            result("unl","University of Nebraska","Student, class of 1940","student","high",B,
                   "Identified as class of 1940; program dates not independently established","documented_prewar",
                   "The Nebraska Alumni Association records Francis R. Loetterle as class of 1940.",
                   "His wartime OSS account independently supports identity. The class year is educational evidence, not university employment, a confirmed degree discipline or the immediate prior affiliation.",
                   ("nebraska",),("latimes","index"),end="1940"),
        ],
    }
    refs={13:("loehr",),14:("cornell","mapref"),19:("nebraska","latimes"),34:("roll9",),39:("anpi","neuro")}
    people={}
    for row,(name,_,status,_,notes,next_action) in CASES.items():
        box=459 if row<=22 else 460
        confidence="high_confidence" if row==19 else ("probable" if row in {13,34} else (
            "unresolved" if status==R else "ambiguous"))
        people[row]=(name,box,"in_progress",1,confidence,status,None,notes,
                     f"Box {box}: {next_action}",("army",)+refs.get(row,()),claims.get(row,[]))
    b=assemble(db,started,completed,docs,orgs,people,prefix=P,page=281,
               reviewer="Before OSS: individually adjudicated documentary reviews, not library discovery")
    for doc in b["sources"]:
        doc["access_date"]="2026-12-01"
    for a in b["research_attempts"]:
        row=int(a["key"].rsplit("-",1)[1])
        _,_,_,query,notes,_=CASES[row]
        a.update(query_text=f"Printed p. 281/{row}: {query}; exact-name OSS/NARA, available CIA and period sources; Army census where applicable.",
                 query_variant_type="archival_research_and_disambiguation",rejection_reasons=notes)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for label in ("database","comparison","name-census","compound-census"):
        parser.add_argument("--"+label,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    a=parser.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(a.comparison.read_text()),json.loads(a.name_census.read_text()),
                json.loads(a.compound_census.read_text()),a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
