"""Close page 138's first inspections and preserve separate pre-OSS pathways."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, organization, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps


PAGE, DATE, P = 138, "2026-12-01", "b1246-p138-close-"
OUT = ROOT / "research/evidence-page138-closeout_batch-1246_2026-12-01.json"
REVIEWER = "Before OSS: page 138 closeout, archival candidates and the Etheridge chronology"
W, F, I, R = "in_progress", "candidate_found", "needs_identity_review", "requires_archival_review"
COUNTS = {
    1:(0,0),13:(0,0),21:(10,0),22:(84,10),24:(0,0),25:(3,2),28:(0,0),29:(1,1),
    30:(0,0),31:(0,0),33:(4,0),34:(0,0),35:(6,0),36:(6,1),39:(5,0),40:(17,3),
    41:(0,0),44:(0,0),45:(117,13),
}
PRESS = {
    39:"sn84020323/1943-02-04/ed-1/?sp=1",
    40:"sn83045462/1938-09-17/ed-1/?sp=6",
    45:"sn92070146/1943-12-17/ed-1/?sp=6",
}
CARDS = {
    22:("ESTES JAMES H JR","270144","PVT","enlistment","415"),
    25:("ESTILL WILLIAM C","150842","TEC3","enlisted_reserve_corps","175"),
    29:("ETHERIDGE TILLMAN W","020443","PVT","enlistment","999"),
    36:("ETTINGER ROBERT N","250343","PVT","enlistment","992"),
}
LITERAL_CONTEXT_ROWS = {21,22,25,29,33,35,36,39,40,45}
HOLDS = {
    1:("Pierre Escot",223,I,"Pierre Escot; French captain, French resistance finding aids, alternative names, and dated prior occupation.",
       "A 1944 French intelligence-network dossier for Pierre Escot cross-references the Resistance registration of a man born in 1894 at Saint-Étienne. The notices do not give a rank or a direct link to the OSS captain. Pierre André Escot died in 1916 and is excluded; the resistance alias Escot in the Malraux study refers to Bernard Belledin, not independent evidence of this Pierre’s identity.",
       "Compare the signed dates and bearing of the rank in GR 28 P 4 56/108, GR 16 P 210934 and the American personnel file before searching earlier employment in the established locality.",
       ("escot-network","escot-registration","escot-1916","escot-alias")),
    13:("Maria R Espinosa",223,R,"Maria R./María R. Espinosa; wartime civil or Allied posting, original surname order, and prewar employer.",
       "No literal Army name result or period posting with both the middle marker and an independent dated career link. Broad Spanish-language namesake results are not employment evidence.",
       "Obtain the signed full name, appointment authority and dated first duty; then search the matching locality's civil and institutional records.",()),
    21:("David Estes",223,I,"David Estes, Second Lieutenant; officer appointment, earlier enlisted-name candidates, and workplace.",
       "The short-field compatibility search gave no result. Ten Army entries use the first and family names; two omit a middle. None independently links its earlier job or date to the indexed commissioned grade.",
       "Request the officer appointment order, signed full name and type of protected field, then cross-check the matching Army entry and civilian work.",()),
    22:("James H Estes Jr.",223,I,"James H. Estes Jr., James H. Estes and James Henry Estes; 1944 card and prior work.",
       "There are 84 literal Army names, 10 matching H. and only one matching both H. and Jr. The January 1944 enlisted card is a lead, not a match to the shorter OSS field. A common full name plus suffix does not establish service or a prior job.",
       "Verify the signed H., suffix, field type and dated first unit before assigning the Army candidate's career.",()),
    24:("Roland W Estey",223,I,"Roland W. Estey, Roland Estey, and separate wartime lieutenant-colonel records.",
       "The 1917 Quincy school publication names a Roland Estey, and a 1918 official bulletin has a similar name with W. in its casualty list. Neither ties the school or the World War I military entry to the later OSS lieutenant colonel. No literal Army name hit on this page.",
       "Identify the full W., both wars' service dates and first WWII appointment. Compare signed original records before connecting either early source.",
       ("estey-school","estey-bulletin")),
    25:("William C Estill",223,I,"William C. Estill; two Army candidates, possible shorter officer field and dated civilian work.",
       "Two of three literal Army names give C., but the dated cards differ in grade and birth-year code. A cemetery register and a 1906 pension case of the same name do not establish a WWII identity. No occupation from either card is attributed.",
       "Check the signed C., occupation, age and field type; use a contemporaneous commission or independent posting to distinguish the candidates.",
       ("estill-graves","estill-pension")),
    29:("Tillman W Etheridge",223,I,"Tillman W./Tillman Etheridge and cautious Etheredge variant; dated unit, employer and 1943 Army card.",
       "The distinctive literal name and middle initial give one April 1943 Army candidate, but there is no independent field or dated unit crosswalk. Its civilian code is nonspecific even if the candidate is eventually matched.",
       "Find the signed first duty, full W. and the locality of pre-service work; do not reinterpret the code as unemployment.",()),
    30:("William J Etherson",223,R,"William J. Etherson, William Etherson and cautious Etherton spelling search; earlier work.",
       "No literal Army hit or period institutional record independently ties this J. to the index. A similar spelling alone is not a correction or job match.",
       "Obtain the signed surname, full J., location and first dated assignment before adopting a spelling variant or employer.",()),
    31:("Emily J Ethier",224,R,"Emily J. Ethier, Emily Ethier; separately dated Army women's or civilian appointment and earlier employment.",
       "The exact field and literal Army-name search returned no card; these results do not exclude service or civilian employment. No original wartime document reviewed established an earlier employer.",
       "Verify signed full J., field type and date of assignment, then check the appropriate women's service roll or civilian appointment file.",()),
    33:("Charles Ethridge",223,I,"Charles Ethridge and qualified Etheridge spelling; rank and actual first posting.",
       "Four Army entries have the same first and family names, all with additional name information. Two duplicate-looking cards have H.; the other names differ. The uninitialed OSS row does not let either be selected.",
       "Recover the signed middle name or suffix and two dated identifying facts before accepting an Army or earlier employment record.",()),
    34:("Floyd L.R. Ethridge",223,I,"Floyd L.R., Floyd L. R. and Floyd Ethridge; both initials, period rank and earlier job.",
       "No literal Army candidate. A same-name municipal cemetery index omits both middle initials and provides no wartime or occupational linkage. A plain Floyd entry does not establish a match.",
       "Obtain both middle names and signed date of duty, and compare any local namesake against those identifiers.",("ethridge-cemetery",)),
    35:("Robert V Ettinger",224,I,"Robert V. Ettinger and Lieutenant Robert Ettinger; exact commissioned branch and earlier work.",
       "None of six literal Army cards gives V. Other biographies or military records for a Robert Ettinger do not match the printed V. plus lieutenant grade. Keep the N. file separate.",
       "Verify the signed V., commission and dated location; compare the adjacent N. filing only to exclude conflation.",()),
    36:("Robert N Ettinger",224,I,"Robert N. Ettinger; March 1943 Army candidate, student category, and documented independent posting.",
       "One of six Army cards gives N. Its 1943 civilian student category names no school. The shorter indexed field cannot be treated as an exact enlisted-card match; the V. file supplies no corroboration.",
       "Get signed full N., dates and military field type before using the student category; seek a dated school register if identity is confirmed.",()),
    39:("Charles J Eubank",224,I,"Charles J. Eubank, Charles Eubank and saved Savannah Tribune page; early Army or civilian appointment.",
       "None of five Army names gives J. The saved newspaper candidate could not be opened; no article, occupation or date was taken from its search result.",
       "Read the original signed J. and posting; pull the identified Savannah issue through an archive and verify the article rather than attributing a namesake’s job.",()),
    40:("James R Eubank",224,I,"James R. Eubank, Eubank/Eubanks variants, indexed Coast Guard Reserve rating and saved Washington newspaper page.",
       "Three of 17 literal Army names give R., but they return enlisted Army rather than the documented Coast Guard Reserve context, and none independently supplies a branch crosswalk. The 1938 saved newspaper candidate remained inaccessible.",
       "Find a signed Coast Guard Reserve muster entry and first posting, then obtain the 1938 newspaper page and dates of civilian employment.",()),
    41:("Dorothea Euell",224,R,"Dorothea Euell, Dorothea Ewell; Washington Tribune and wartime civilian appointment.",
       "No literal Army card. The checked 1934–35 Washington Tribune pages put Euell next to records of other people, not an exact-name workplace for Dorothea. Phonetic variants remain discovery terms.",
       "Check signed first name, original surname, appointment office and locality, then look for a dated civil-service or employer record.",("euell-1934","euell-1935")),
    44:("Sarah H Eustis",224,R,"Sarah H. Eustis; early institutional directory, dated appointment and exact period name.",
       "No literal Army card or period civil appointment independently confirming H. A published Sarah Eustis cemetery entry from a much earlier generation is not an employment lead for this filing.",
       "Find signed full H., residence at time of appointment and first office; then review the appropriate historic directory or institution.",("eustis-cemetery",)),
    45:("Albert C Evans",224,I,"Albert C. Evans, Captain; field compatibility, wartime commission, and saved Imperial Valley Press lead.",
       "Thirteen of 117 literal Army names give C. The exploratory padded field produced no hit and the saved 1943 newspaper page remained inaccessible. No code, work or rank transfer is supported from the common name.",
       "Obtain the signed C., service-branch and commission dates. Verify the saved California newspaper item in context before attaching any civilian work.",()),
}


def build(db, comparison, census, cards, started, completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed) or (
        comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pin,PAGE) or (
        cards["payload_sha256"],cards["army_records_audited"])!=pin:
        raise ValueError("Use the pinned review inputs and chronological timestamps.")
    pending=select_gaps(db,page=PAGE,limit=46)
    if pending["people_matching"]!=19 or {x["row_in_page"] for x in pending["people"]}!=COUNTS.keys() or (
        HOLDS.keys()|{28}!=COUNTS.keys()):
        raise ValueError("Recheck all 19 remaining source inspection gaps.")
    for r, count in COUNTS.items():
        row=census["counts_by_printed_row"][str(r)]
        if (sum(row.values()),row.get("middle_agrees",0))!=count:
            raise ValueError(f"Changed literal-name population at {PAGE}/{r}.")
    if census["suffix_counts_by_printed_row"]["22"].get("both_agree")!=1:
        raise ValueError("Check James Estes separately by middle and suffix.")
    contexts=cards["matches_by_printed_row"]
    if set(map(int,contexts))!=LITERAL_CONTEXT_ROWS or contexts["35"]!=contexts["36"]:
        raise ValueError("Check both printed Ettinger rows against the same literal-name population.")
    for r, rows in contexts.items():
        if len(rows)!=COUNTS[int(r)][0]:
            raise ValueError(f"Changed card population at {PAGE}/{r}.")
    for r,t in CARDS.items():
        if t not in [tuple(x[k] for k in ("name","entry_date_code","grade","layout","occupation_code"))
                     for x in contexts[str(r)]]:
            raise ValueError(f"Check the held literal Army card at {PAGE}/{r}.")
    exact={x["row"]:(x["comparison_basis"],len(x["matches"])) for x in comparison["rows"] if x["row"] in COUNTS}
    if exact!={21:("seven_digit_zero_padded_lead",0),28:("exact_eight_digit",0),
               31:("exact_eight_digit",0),45:("seven_digit_zero_padded_lead",0)}:
        raise ValueError("Recheck the scope of exact and exploratory padded comparisons.")
    for r, pointer in PRESS.items():
        url,=db.execute("""SELECT c.candidate_url FROM candidate_matches c JOIN person_source_links USING(person_id)
            JOIN source_records s USING(source_record_id) WHERE s.source_page=? AND s.source_row_number=?
            AND c.candidate_type='source' AND c.match_assessment='unreviewed'""",(PAGE,r)).fetchone()
        if not url.endswith(pointer):
            raise ValueError(f"Recheck inaccessible candidate at {PAGE}/{r}.")
    return document(db,started,completed)


def document(db, started, completed):
    idx,army,tech,_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=138",
             archival_identifier="RG 226, Entry A1-224, Boxes 223–224",locator="Printed page 138; protected fields withheld"),
        dict(army,key=P+"army",locator="Literal-name and applicable protected-field comparisons; no inferred employer"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; Army entry and reserve field definitions"),
    ]
    for k,url,title,creator,publisher,date,locator,quality,aid in (
        ("escot-network","https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/196.pdf#page=123",
         "Sous-série GR 28 P 4: Dossiers des agents des réseaux","Service historique de la Défense",
         "Musée de la Résistance en ligne",None,"Image 123; Pierre Escot 1944 dossier and GR 16 P cross-reference",A,"GR 28 P 4 56/108"),
        ("escot-registration","https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_E.pdf#page=73",
         "Sous-série GR 16 P, letter E","Service historique de la Défense","Musée de la Résistance en ligne",None,
         "Image 73; Pierre Escot, Saint-Étienne; registration",A,"GR 16 P 210934"),
        ("escot-1916","https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_REP_4YE_0.pdf#page=37",
         "Sous-série GR 4 YE: Troupes coloniales, dossiers individuels d’officiers","Service historique de la Défense",
         "Service historique de la Défense",None,"Image 37; Pierre André Escot, colonial artillery, died 1916",A,"GR 4 YE 1568"),
        ("escot-alias","https://www.interforum.fr/images/VOA/art/doc/1/147c1d04e3313437383139373738363538313133NONPUBLIE.pdf#page=32",
         "Résistance du roman: Genèse de « Non » d’André Malraux",None,"Gallimard, excerpt distributed by Interforum",None,
         "Image 32; identifies the separate Bernard Belledin alias Escot",C,None),
        ("estey-school","https://upload.wikimedia.org/wikipedia/commons/b/b1/Goldenrod_%28IA_goldenroddec1917quin%29.pdf#page=4",
         "Goldenrod, December 1917",None,"Quincy High School pupils; Internet Archive scan", "1917-12",
         "Image 4; Roland Estey entry without middle or WWII linkage",C,None),
        ("estey-bulletin","https://www.worldwar1centennial.org/images/official-bulletin/pdf/18-11/2-452-november-01-1918-ww1-official-bulletin.pdf#page=15",
         "Official U.S. Bulletin, 1 November 1918","Committee on Public Information","U.S. Government; WWI Centennial Commission scan","1918-11-01",
         "Image 15; possible Roland W. Estey in wartime casualty reporting; no WWII crosswalk",A,None),
        ("estill-graves","https://cms5.revize.com/revize/Recorder/graves/ROSE%20HILL/E.pdf#page=43",
         "Rose Hill Cemetery graves registration cards, letter E",None,"Butler County Recorder",None,
         "Image 43; same-name William C. Estill entry lacks a usable wartime posting",A,None),
        ("estill-pension","https://www.govinfo.gov/app/details/SERIALSET-04905_0d_00-396-2399-0000",
         "Senate Report 59-2399: William C. Estill","U.S. Senate","GovInfo","1906-04-09",
         "Earlier namesake pension file; does not identify the OSS person",A,None),
        ("ethridge-cemetery","https://www.chanute.org/DocumentCenter/View/8685/Cemetery-Files-Owner-Name-E#page=7",
         "Cemetery files, owner names E",None,"City of Chanute, Kansas",None,
         "Image 7; Floyd Ethridge recorded without the printed middle initials or military context",A,None),
        ("euell-1934","https://dangerouspress.org/papers/washington-tribune/1934-11-24","Washington Tribune, November 24, 1934",None,
         "Washington Tribune; Dangerous Press digitization","1934-11-24","School column identifies a different Euell",C,None),
        ("euell-1935","https://dangerouspress.org/papers/washington-tribune/1935-03-23","Washington Tribune, March 23, 1935",None,
         "Washington Tribune; Dangerous Press digitization","1935-03-23","School column; no workplace for Dorothea Euell",C,None),
        ("eustis-cemetery","https://www.usgenwebsites.org/MEFranklin/records/cemeteries10.html","Cemetery transcriptions: NewMan and North Jay, Maine",None,
         "Franklin County MEGenWeb",None,"Sarah Eustis from an earlier generation; not an indexed identity",
         "D_correlative_or_secondary",None),
        ("obie-obit","https://www.legacy.com/us/obituaries/caller/name/obie-etheridge-obituary?id=10602627",
         "Obie L. Etheridge",None,"Corpus Christi Caller-Times","2017",
         "Career chronology paragraphs; education, Legislature at draft and later Army and OSS training",C,None),
        ("obie-house","https://www.lrl.texas.gov/scanned/HouseJournals/48/01121943_1_1.pdf#page=12",
         "House Journal, Forty-eighth Legislature, Regular Session, First Day","Texas House of Representatives",
         "Legislative Reference Library of Texas","1943-01-12",
         "Printed pp. 12–13, H.S.R. No. 8; authorizes the Speaker to appoint paid clerks, does not name Etheridge",A,"H.S.R. No. 8 (48th R.S.)"),
        ("obie-nps","https://www.nps.gov/articles/daily-life-in-camp-park-and-town.htm",
         "Daily Life in Camp, Park and Town","John Whiteclay Chambers II","National Park Service",None,
         "OSS study, notes 47 and 93; author's January 2008 interview with Obie L. Etheridge",A,None),
    ):
        d=source(P+k,url,title,creator,publisher,date,locator,quality)
        if aid:
            d["archival_identifier"]=aid
        docs.append(d)
    orgs=[dict(supplied_organization(db,k,oid,name),key=P+k) for k,oid,name in (
        ("ut","b32bddda-c39e-5948-a605-0a2b0a1d3a97","University of Texas at Austin"),
        ("chicago","f2c878b0-ee44-573d-ab30-7e4282bc85e5","University of Chicago"),
        ("army-us","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
    )]
    orgs.append(organization(P+"tx-leg","Texas Legislature","state legislature","state_or_local_government",
                 city="Austin",state_or_region="Texas",normalization_notes="The obituary identifies the Legislature under the Speaker. The contemporaneous House Journal explains the general staffing authority; the individual unit or payroll appointment is not recorded in the pages reviewed."))
    cases={r:(name,box,F if r in PRESS else W,15 if r==1 else 1,
              "ambiguous" if state==I else "unresolved",state,None,match,f"Box {box}: {action}",("army",*refs),[])
           for r,(name,box,state,query,match,action,refs) in HOLDS.items()}
    cases[28]=("Obie L Etheridge",223,W,1,"high_confidence","verified_employer_found",["Obie Leonard Etheridge"],
        "The published biography gives the uncommon full name, middle expansion and direct wartime Army and OSS service. The National Park Service study independently connects the exact name to OSS through its author's interview. The protected field returned no Army bulk match; these documentary links do not assert one.",
        "Box 223: confirm date of induction and first OSS duty; compare dated Army orders for Medical Administrative Corps and Chicago training. Seek the name-bearing 1943 legislative clerk appointment or payroll record.",
        ("army","obie-obit","obie-house","obie-nps"),[
            result("tx-leg","Legislature","Legislative clerk","employment","high",C,
                   "Reported in post at the 1943 draft; appointment and separation dates unknown","documented_prewar",
                   "Obie L. Etheridge was working as a clerk in the Texas Legislature when he was drafted in 1943.",
                   "The obituary explicitly places this civilian work at the military transition. The January House Journal corroborates the Speaker's authority to hire clerks, not the specific appointment. His OSS start followed Army service; this is not the immediate OSS predecessor.",
                   ("obie-obit",),("obie-house","obie-nps"),last=True,field="named",location=("Austin","Texas","United States")),
            result("ut","University of Texas","University student; in law school at the 1943 draft","student","high",C,
                   "Entered in 1940; reported in law school at induction in 1943","documented_prewar",
                   "Etheridge entered the University of Texas in 1940 and was in law school when drafted in 1943.",
                   "This was concurrent education, not university employment or a completed law degree.",
                   ("obie-obit",),("obie-nps",),start="1940",location=("Austin","Texas","United States")),
            result("army-us","Army","Army service and Medical Administrative Corps training","military_assignment","high",C,
                   "Drafted in 1943; individual assignment dates unknown","documented_prewar",
                   "Etheridge was drafted into the Army in 1943 and his wartime career included Medical Administrative Corps training.",
                   "The Army pathway is distinct from the civilian clerkship. The exact transfer date and posting directly before OSS are not established.",
                   ("obie-obit",),("obie-nps",),start="1943",location=(None,None,"United States")),
            result("chicago","University of Chicago","Chinese-language study during Army service","student","medium",C,
                   "Reported year of study during wartime, with no dated enrollment or transfer order","temporal_relation_uncertain",
                   "The obituary reports a year of Chinese-language study at the University of Chicago as part of Etheridge’s Army career.",
                   "The obituary's order suggests study before Washington OSS training, but does not date the transition or exclude an intervening posting. This was education, not employment or a documented immediate predecessor.",
                   ("obie-obit",),("obie-nps",),location=("Chicago","Illinois","United States")),
        ])
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for x in b["sources"]:
        x["access_date"]=DATE
    for x in b["research_attempts"]:
        row=int(x["key"].rsplit("-",1)[1])
        x["query_text"]=f"p. 138/{row}: "+(HOLDS[row][3] if row in HOLDS else
            "Obie Leonard Etheridge; 1943 Texas House staffing record, pre-draft law school and clerkship, Army and later OSS.")
        if row in HOLDS:
            x["rejection_reasons"]=HOLDS[row][4]
        if row in PRESS:
            x["last_error_redacted"]="The saved Library of Congress page returned HTTP 403; not counted as inspected."
    if (len(b["research_attempts"]),len(b["claims"]))!=(19,4):
        raise ValueError("Check the number of first inspections and new findings.")
    return b


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census","literal-cards"):
        cli.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        cli.add_argument("--"+flag,required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                json.loads(args.literal_cards.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
