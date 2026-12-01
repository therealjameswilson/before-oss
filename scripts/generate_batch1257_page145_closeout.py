"""Finish p. 145's first inspections; preserve Filley's earlier wartime employer."""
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
from scripts.list_source_inspection_gaps import select_gaps


PAGE, DATE, P = 145, "2026-12-01", "b1257-p145-close-"
REVIEWER = "Before OSS: page 145 closeout, Filley and wartime crosswalks"
OUT = ROOT / "research/evidence-page145-closeout_batch-1257_2026-12-01.json"
I, R, W, F = "needs_identity_review", "requires_archival_review", "in_progress", "candidate_found"
PRESS = {2:1,11:1,12:5,17:1,21:5,42:1,46:3}
JOAN = "https://www.dignitymemorial.com/obituaries/greenwich-ct/joan-cox-6595317"
WALKER = "https://www.ethelwalker.org/wp-content/uploads/2020/06/SundialSpring16.pdf#page=67"
SIKORSKY = "https://sikorskyarchives.com/wp-content/uploads/archives-newsletters/NEWS-2013-01.pdf#page=3"
FINALE = "https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=2"
AJA = "https://collections.americanjewisharchives.org/ms/ms4787/ms4787.195.074.0113.pdf#page=66"
PAPA = "https://www.consiglio.regione.toscana.it/upload/eda/pubblicazioni/pub4094.pdf#page=125"
PAPA_AID = "https://www.istitutostoricoresistenza.it/wp-content/uploads/2024/06/Inventario-Fondo-ISRPT.pdf#page=42"
COLUMBIA = "https://library.columbia.edu/libraries/rbml/uarchives/resources/alumni.html"
BARNARD = "https://collections.barnard.edu/public/repositories/2/resources/426"

# Printed name, box, status, literal Army counts (total and same initial),
# reviewed disposition, next step and cited external context.
HOLDS = {
    2:("John A Fey",233,F,14,1,
       "Only one of fourteen literal Army cards gives A. and that entry is dated May 1946, after OSS. It does not establish his earlier role or corroborate the saved 1939 newspaper pointer.",
       "Compare signed A., earliest wartime assignment and earlier locality before using the newspaper or an Army candidate.",()),
    3:("Albertine V Feyerabend",233,R,0,0,
       "No literal Army card. Historical Feyerabend listings do not corroborate her middle name or identify a wartime office and earlier workplace.",
       "Check signed spelling, full V. and earliest duty; use the established locality to search period sources.",()),
    9:("Hildegarde H Fiddner",233,R,0,0,
       "No literal Army card or independently inspected, dated record identifying her earlier work. Hildegard and other surname spellings are queries, not aliases.",
       "Seek signed full H., branch or civilian office and dated locality before attributing any namesake’s work.",()),
    10:("Alice Ruth Field",233,R,None,None,
        "No literal Army card for both given names. This original is not linked to the nearby Henry Field profile or to another uncorroborated Alice Field.",
        "Confirm the two signed given names and earliest office, then look for an independently dated workplace.",()),
    11:("Fay R Field",230,F,0,0,
        "No literal Army result and no dated commission reviewed. The 1948 newspaper pointer does not establish the identity of the indexed Second Lieutenant or an earlier job.",
        "Obtain the signed commission, complete R., date and branch; inspect the newspaper only with separate identifiers.",()),
    12:("George A Field",233,F,27,2,
        "Two of twenty-seven literal names give A. The exploratory padded lookup did not match; neither candidate is tied to an earlier dated workplace.",
        "Verify the protected field type, full name and dated location before selecting an Army card or a saved newspaper lead.",()),
    14:("Grant A Fieldem",233,I,0,0,
        "No literal Army result. The short indexed field does not support a direct Army comparison or a correction of the printed surname.",
        "Check signed spelling and the kind of identifier, then confirm earlier duty and place independently.",()),
    17:("Eleanor M Fields",234,F,1,1,
        "The one literal Army card matches M. and records a 1945 private entry with no comparable eight-digit field. Neither a first posting nor an earlier job is separately corroborated.",
        "Compare the signed names, date, unit and locality with the Army card and context of the 1943 news lead.",()),
    20:("Nancy O Fields",234,R,0,0,
        "No literal Army result or date-bounded earlier role for the indexed O. Adjacent Fields filings do not identify this person.",
        "Verify the signed name, earliest assignment and a corresponding independently documented workplace.",()),
    21:("Walter B Fields",234,F,47,1,
        "The exact field returned no match. One of forty-seven literal Army names gives B.; that fact alone does not tie it or the newspaper pointers to the indexed person.",
        "Find the original field, signed B., earliest posting or locality; use a second independent identifier for this common name.",()),
    22:("Ira C Fieldsteel",234,I,0,0,
        "No literal or exact-field Army match. A secondary directory reports a 1937 law degree and Army–OSS service for Ira Fieldsteel, but its source is not established, C. is not supplied, and later legal records do not date an earlier employer.",
        "Confirm the signed full name and wartime unit in Box 234; compare the 1937 Columbia law graduation and New York admission records before assigning education or an early practice.",("columbia-guide",)),
    24:("Nancy S Fife",234,R,0,0,
        "No literal Army card or independently documented workplace for the indexed S. Other first-name or middle-initial candidates do not provide an identity crosswalk.",
        "Find signed S., dated locality and first appointment before comparing civilian directories.",()),
    27:("Samuel J Figuli",234,I,1,1,
        "One literal Army name agrees on J., with a July 1943 private entry. A much later Cleveland archival roster also has that name, but provides no independent bridge to the unnumbered OSS original or to the Army card’s civilian category.",
        "Match signed J., earliest assignment and independent wartime locality before attributing the Army category or any employer.",("figuli-aja",)),
    29:("Grace Figved",234,R,0,0,
        "No literal Army card. The name alone in a genealogical index is not a signature, first appointment or dated workplace.",
        "Use the signed original to establish name, duty and relevant country or locality before comparing institutional material.",()),
    30:("Libby Fikejs",234,R,0,0,
        "No literal Army name. Similar given-name forms and modern namesakes do not identify a wartime affiliation; the printed Libby is not expanded.",
        "Compare the signed surname and given name, earliest workplace and locality in dated sources only.",()),
    31:("Robert Filbin",234,I,1,0,
        "The only literal Army candidate records additional given-name information not present in the filing; the exploratory padded value returned no match. No work is transferred.",
        "Establish signed name, type of field and dated location independently before considering the matching-family-name card.",()),
    33:("Savina J Filippini",234,I,0,0,
        "No literal Army name. The long printed protected field is not repaired by deleting a digit or by borrowing the nearby naval filing’s value.",
        "Compare signed J., field type and earliest duty with the original folder and independently dated workplace evidence.",()),
    34:("Valastro A Filippo",234,I,0,0,
        "No literal Army card for the indexed order. A search using Filippo and Valastro in the opposite order is exploratory, not evidence of an alias or of paid work.",
        "Verify signed name order, full A., language, branch and first assignment before checking Italian records.",()),
    37:("Papa Fillipo",234,I,0,0,
        "Italian archival material repeatedly identifies a wartime commander named Filippo Papa. The printed surname and given-name order differ and the index spelling Fillipo is not the same; the Italian P notation alone supplies neither a unit nor an identity crosswalk. No earlier affiliation is assigned.",
        "Compare Box 234’s signed name and unit with the Costrignano brigade records; preserve the exact printed order and spelling.",("papa-tuscany","papa-aid")),
    38:("Stephen F Filmore",234,R,0,0,
        "No literal Army result. Fillmore and similar surnames are search alternatives only, with no dated corroborating role.",
        "Verify the signed surname, F., posting and earlier place before considering any variant’s employer.",()),
    39:("Gene Fimiani",234,R,0,0,
        "Neither the exact field nor the literal name returned a wartime Army card. No signed document expands Gene or anchors earlier work.",
        "Obtain the complete signature, earliest dated duty and earlier locality; do not substitute Eugene without a source.",()),
    40:("Stephen D Finale",234,I,0,0,
        "The May 1945 OSS roster names a Stephen D. Finale at Technician Fifth Grade; the index gives Technician Fourth Grade. In the scan the protected field could not be reproduced as an exact match, and the official roster describes wartime OSS involvement, not an earlier job. Postwar legal authorship does not fill the gap.",
        "Compare the legible original of the May 2 roster and the signed Box 234 forms for field and grade history; then check prewar bar and workplace records.",("finale-awards",)),
    42:("Joseph S Finch",234,F,14,0,
        "None of fourteen literal Army names agrees on S. A newspaper pointer from 1948 does not by itself identify the indexed person or earlier role.",
        "Find signed full S., earliest wartime appointment and locality before checking the saved paper and separate employer records.",()),
    43:("Lucien T Finch",234,R,0,0,
        "Neither the exact field nor the literal name yielded a match. No dated independent record demonstrates a spelling variant or earlier work.",
        "Verify the original signed full T., field type, and earliest duty, then compare employer records from the resulting locality.",()),
    44:("William D Findley",234,I,24,1,
        "One of twenty-four Army candidates gives D. and a 1940 private entry; the exploratory padded field does not match and no dated officer commission connects it to the indexed Second Lieutenant.",
        "Verify the original commission, prior military records and dated locality. Distinguish Findley from Findlay until independently supported.",()),
    45:("Charlotte M Fine",234,R,0,0,
        "No literal Army card or dated earlier affiliation for the indexed M. Uncorroborated Charlotte Fine names do not establish an actual job.",
        "Confirm signed full M. and first office, and compare an independently dated prior school or workplace record.",()),
    46:("James P Fine",234,F,None,None,
        "James P occurs together in the printed given-name column. A separate complete-token Army comparison retrieved one James P. private card dated 1941, but the exploratory padded field did not match and no other date or locality ties it to the printed First Lieutenant. Saved press leads remain uninspected.",
        "Find a signed full P. and dated commission; check earlier Army records and local work only after establishing the identity.",()),
}


def documents():
    idx,army,tech,_=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=145",
               archival_identifier="RG 226, Entry A1-224, Boxes 230, 233–234",locator="Printed p. 145, protected fields omitted"),
          dict(army,key=P+"army",locator="Pinned Army literal, exact-field and exploratory seven-digit comparisons"),
          dict(tech,key=P+"tech",locator="Indexed officer ranks and enlisted-entry grades are independent; unmatched fields are not normalized")]
    for key,url,title,author,publisher,date,locator,quality,identifier in (
        ("filley-obituary",JOAN,"Joan D. Cox obituary",None,"Leo P. Gallagher & Son Funeral Home / Dignity Memorial",
         "2015-09","Biographical paragraphs: Filley name, education, Sikorsky employment and drafting training before later OSS service in India",C,None),
        ("filley-walker",WALKER,"Sundial, Spring 2016: In Memoriam","The Ethel Walker School","The Ethel Walker School",
         "2016","Image 67, Joan Filley Cox, class of 1936",B,None),
        ("filley-sikorsky",SIKORSKY,"Chronology of the Sikorsky Aircraft Company Name in America",
         None,"Igor I. Sikorsky Historical Archives","2013-01",
         "P. 3, Vought-Sikorsky from 1939 and reconstituted Sikorsky Aircraft Division in 1943; company context only",B,None),
        ("filley-barnard",BARNARD,"Mortarboard, 1894–2018: finding aid",
         "Barnard College Archives","Barnard College Archives",None,
         "Collection scope for student yearbooks; original entry for Filley not located",B,"BC12-01"),
        ("finale-awards",FINALE,"Battle participation awards: Headquarters and Headquarters Detachment, OSS, European Theater of Operations",
         "Office of Strategic Services","National Archives and Records Administration","1945-05-02",
         "Image 2, 11th Special Force Detachment; roster row for Stephen D. Finale at Technician Fifth Grade",A,"JFK release item 104-10165-10120"),
        ("figuli-aja",AJA,"Cleveland, Ohio, 1954–1955: American Jewish Committee records",
         None,"American Jewish Archives",None,
         "Image 66, alphabetic roster includes Samuel J. Figuli; postwar and no secure wartime crosswalk",B,"MS-4787, Reel 195, Box 74, Folder 113"),
        ("papa-tuscany",PAPA,"La Resistenza sulla Linea Gotica",
         None,"Consiglio Regionale della Toscana",None,
         "Image 125, Filippo Papa and Brigata Costrignano; possible variant, no corroborated OSS filing match",B,None),
        ("papa-aid",PAPA_AID,"Inventario, Fondo ISRPT",
         "Istituto storico della Resistenza di Pistoia","Istituto storico della Resistenza di Pistoia",None,
         "Image 42, inventory of a Costrignano brigade account associated with Filippo Papa; archive lead only",B,None),
        ("columbia-guide",COLUMBIA,"Alumni Registers & Directories",
         "Columbia University Libraries","Columbia University Archives",None,
         "Alumni research route; no original Fieldsteel school record inspected",B,None),
    ):
        docs.append(dict(source(P+key,url,title,author,publisher,date,locator,quality),archival_identifier=identifier))
    return docs


def build(db,compare,census,context,started,completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started) or (
        compare["payload_sha256"],compare["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pin,PAGE) or (
        context["payload_sha256"],context["army_records_audited"])!=pin:
        raise ValueError("Recheck timestamps and pinned Army sources.")
    chosen=HOLDS.keys()|{36}
    pending=select_gaps(db,page=PAGE,limit=46)
    if pending["people_matching"]!=28 or chosen!={p["row_in_page"] for p in pending["people"]}:
        raise ValueError("Recheck all 28 awaiting first inspection.")
    counts=census["counts_by_printed_row"]
    for r,(_,_,_,n,m,*_) in HOLDS.items():
        if n is None:
            if str(r) in counts:
                raise ValueError("Recheck the compound given column excluded from the single-token census.")
            continue
        obs=counts[str(r)]
        if (sum(obs.values()),obs.get("middle_agrees",0))!=(n,m):
            raise ValueError(f"Recheck Army name counts at {PAGE}/{r}.")
    groups=context["matches_by_printed_row"]
    if counts["36"] or set(groups)!={str(r) for r in (2,10,12,17,21,22,27,31,34,37,40,42,44,46)} or any(
        len(v)!=sum(counts[k].values()) for k,v in groups.items() if k not in {"10","46"}) or (
        len(groups["10"]),len(groups["46"]))!=(0,1):
        raise ValueError("Recheck inspected record groups.")
    for r,name,day in ((2,"FEY JOHN A","310546"),(17,"FIELDS ELEANOR M","090145"),(27,"FIGULI SAMUEL J","060743"),
                       (44,"FINDLEY WILLIAM D","100940"),(46,"FINE JAMES P","170241")):
        hits=[v for v in groups[str(r)] if v["name"]==name]
        if len(hits)!=1 or hits[0]["entry_date_code"]!=day:
            raise ValueError(f"Recheck Army card at {PAGE}/{r}.")
    checked={x["row"]:(x["comparison_basis"],len(x["matches"])) for x in compare["rows"] if x["row"] in chosen}
    if checked!=({r:("exact_eight_digit",0) for r in (21,22,39,40,43)} |
                 {r:("seven_digit_zero_padded_lead",0) for r in (12,31,44,46)}):
        raise ValueError("Recheck inconclusive exact and exploratory lookups.")
    press=dict(db.execute("""SELECT s.source_row_number,COUNT(*) FROM candidate_matches c
        JOIN person_source_links USING(person_id) JOIN source_records s USING(source_record_id)
        WHERE source_page=145 AND source_row_number IN (2,11,12,17,21,42,46)
        AND candidate_type='source' AND match_assessment='unreviewed' GROUP BY 1"""))
    if press!=PRESS:
        raise ValueError("Recheck uninspected press leads.")
    cases={r:(name,box,F if r in PRESS else W,1,"ambiguous" if s in (I,F) else "unresolved",s,None,
              note,f"Box {box}: {follow}",("army","tech",*ctx),[])
           for r,(name,box,s,_,_,note,follow,ctx) in HOLDS.items()}
    cases[36]=("Joan D Filley",234,W,1,"high_confidence","documented_prewar_employer_found",["Joan Filley Cox","Joan D. Cox"],
        "The obituary gives the indexed D. in her married name, the distinctive Filley maiden name and explicit wartime OSS service in India. The Ethel Walker School independently lists the same Filley Cox name, agreeing with the educational chronology. No Army literal-name card was found or used.",
        "Box 234: verify the first OSS appointment and exact dates, payroll division, work site and role at Sikorsky; use Barnard’s yearbook collection to corroborate the degree.",
        ("army","filley-obituary","filley-walker","filley-sikorsky","filley-barnard"),[
            result("walker","Ethel Walker School","Secondary-school student","student","high",B,
                   "Class of 1936 in the school’s alumni magazine","documented_prewar",
                   "The Ethel Walker School records Joan Filley Cox in its class of 1936.",
                   "The obituary also names the school; this is education, not a paid position.",
                   ("filley-walker","filley-obituary"),location=("Simsbury","Connecticut","United States")),
            result("smith","Smith College","College student","student","medium",C,
                   "Reported between secondary school and the Barnard degree; exact dates unknown","documented_prewar",
                   "The obituary reports that Joan Filley attended Smith College.",
                   "It does not supply attendance dates, a Smith degree or any employment there.",
                   ("filley-obituary",),location=("Northampton","Massachusetts","United States")),
            result("barnard","Barnard College","College student","student","medium",C,
                   "Graduation described before wartime employment; exact year not verified","documented_prewar",
                   "The obituary reports that Joan Filley graduated from Barnard College.",
                   "Barnard’s available finding aid identifies a yearbook series but does not corroborate the individual degree. Not employment.",
                   ("filley-obituary",),("filley-barnard",),location=("New York","New York","United States")),
            result("sikorsky","Sikorsky Aircraft","Aircraft-company employee; trained in drafting","employment","high",C,
                   "Wartime, before the reported India OSS assignment; exact dates unknown","documented_prewar",
                   "Joan Filley worked at Sikorsky Aircraft and trained in drafting during the war, before her reported OSS service in India.",
                   "Her unusually specific biography states this sequence but does not identify her formal job title, exact division, plant, date of departure or immediate transfer. Sikorsky’s archival chronology distinguishes the different corporate titles used during the war.",
                   ("filley-obituary",),("filley-sikorsky","filley-walker"),field="named"),
        ])
    orgs=[dict(supplied_organization(db,key,oid,name),key=P+key) for key,oid,name in (
        ("smith","8c458c45-c94a-5e4a-b1a9-693a91d9cb0c","Smith College"),
        ("barnard","2fccdad1-6dea-523a-9ba5-4a9c954dda43","Barnard College"),
        ("sikorsky","d94423ad-76bd-5906-bb31-efdf9ee8d1b1","Sikorsky Aircraft"),
    )]
    orgs.append(dict(key=P+"walker",canonical_name="The Ethel Walker School",historical_name="Ethel Walker School",
        organization_type="secondary school",sector="academia_and_research",city="Simsbury",state_or_region="Connecticut",
        country="United States",normalization_notes="Historical school, not an employer in the Filley record."))
    b=assemble(db,started,completed,documents(),orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for entry in b["sources"]:
        entry["access_date"]=DATE
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        a["query_text"]=cases[r][0]+": printed OSS index, pinned Army comparisons, and documentary follow-up where cited."
        if r in HOLDS:
            a["rejection_reasons"]=HOLDS[r][5]
        if r in PRESS:
            a["research_notes"]+=" Saved newspaper pointers were not counted as inspected."
    if (len(b["research_attempts"]),len(b["claims"]))!=(28,4):
        raise ValueError("Recheck first inspections and findings.")
    return b


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census","context"):
        cli.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        cli.add_argument("--"+flag,required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                json.loads(args.context.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
