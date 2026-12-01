"""Close page 140 first inspections with dated French and Army records."""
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


PAGE, DATE, P = 140, "2026-12-01", "b1250-p140-close-"
REVIEWER = "Before OSS: final p. 140 first inspections and French and Army transfers"
OUT = ROOT / "research/evidence-page140-closeout_batch-1250_2026-12-01.json"
I, R, W, F = "needs_identity_review", "requires_archival_review", "in_progress", "candidate_found"
SHD = "https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf#page=235"
FRENCH = "https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_F.pdf#page=28"
CONDORCET = ("https://archives.humatheque-condorcet.fr/archive/fonds/FRCC_119266/inventaire"
            "?RECH_eadid=FRCC_119266&pagination=100&type=basic")
CAHIERS = "https://www.bibert.fr/JAB3_fichiers/1943_08_01%20Les_Cahiers%20Fran%C3%A7ais%2003.pdf#page=64"
BOARD = "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=21"
IIT = "https://repository.iit.edu/islandora/object/islandora%3A16482/datastream/OBJ/view#page=55"

# (Name, box, status, name count, agreeing middle count, scope, evidence disposition,
#  next archival action, supplementary sources actually examined.)
HOLDS = {
    7:("George Fako",227,I,4,0,"George Fako, initial and Jr. variants; exact identifier and earlier employment.",
       "The exact Army lookup did not match. Four literal Army cards have differing names, entry dates and occupational categories. Their fields do not identify the printed George Fako.",
       "Compare full signed name and number type, then corroborate locality and earliest posting.",()),
    10:("Josephine Falci",227,I,1,0,"Josephine Falci, WAC/WAAC and first women's corps appointment.",
        "The index explicitly says WAC. The exact prefix-restored comparison found no agreement; one literal Army card gives Josephine D. and a November 1942 auxiliary-corps entry. Neither the initial, corps designation nor short number authorizes applying that card's civilian category.",
        "Compare the original WAC record, dated appointment and any separate WAAC enrollment; obtain a signed prior-employment entry.",("tech",)),
    12:("Ralph Falconer",227,I,3,0,"Ralph Falconer, initial variants, federal service and prior work.",
        "The exact Army field produced no hit. Three literal records give different middle initials, dates and civilian groups. None identifies the unexpanded indexed Ralph.",
        "Obtain full signed name and type of service field, then compare the initial posting and workplace.",()),
    14:("Leo J Falek",227,R,0,0,"Leo J. Falek and Leo Falek, military or civilian earlier work.",
        "The exact field and literal name both returned no Army card. The other Falek names surfaced in discovery are not evidence of the indexed Leo J.'s work.",
        "Verify signed surname and J., identifier type, dated locality and first appointment.",()),
    15:("Frederick Faxo Fales",227,R,0,0,"Frederick Faxo Fales, Frederick F. Fales and earlier work.",
        "No complete literal name match in the Army census. The older directory and name-only education leads do not link this complete three-part name to an employer or wartime office.",
        "Check the signed middle name, first wartime appointment and locality before assigning any initial-only match.",()),
    16:("Karl L Falk",227,I,1,1,"Karl L. Falk, teacher category, Fresno State faculty and wartime appointment.",
        "One literal Army card with L. dates from July 1943 and records a broad school-teaching category. The 1968 trade article names a same-name Fresno State economist, but neither source links that man to the unnumbered OSS filing. Its later banking job is not pre-OSS evidence.",
        "Verify complete L. and dated wartime location, then compare the Army original and dated Fresno State faculty records.",("falk-trade","codes")),
    21:("Frederick Fall",227,F,0,0,"Frederick Fall, Friedrich or Fritz as candidate search names; composer and press leads.",
        "No literal Army-name hit. The two saved newspaper leads are postwar, and no inspected source independently places the Austrian-born conductor in this OSS filing. His performing career has not been transferred.",
        "Request signed complete name and issue-date evidence of first OSS assignment; compare the two saved newspaper pages and immigration-era records before considering the conductor.",()),
    23:("Robert G Fallis",227,I,5,1,"Robert G. Fallis, October 1940 Army entry versus neighboring filing.",
        "Five literal first-and-family-name records include one G. entered in October 1940. The unnumbered original has no corroborating posting or locality, so the Army card's code is not attributed.",
        "Compare signed G., unit, place and date; keep the Robert and William originals separate.",()),
    24:("William F Fallis",227,I,3,0,"William F. Fallis, middle marker and independent early appointment.",
        "Three literal Army names give different middle information. The adjacent Robert G. filing does not resolve the name or work of William F.",
        "Verify full F., wartime office and dated locality before checking employers.",()),
    26:("Margaret R Falon",227,R,0,0,"Margaret R. Falon, Falon/Fallon search spellings and civilian work.",
        "No literal Army name. Similar names or the more common Fallon spelling do not establish an alternate name or a pre-OSS employer.",
        "Check the signed spelling and R., then locate dated civil appointment and earlier work record.",()),
    27:("Vincent F Falsaperla",227,R,0,0,"Vincent F. Falsaperla, spelling and protected-field comparison.",
        "No exact or literal Army match. A first name or surname in a differently dated context does not independently identify the indexed man.",
        "Verify complete F., field type, branch and earliest role; find a civilian record tied to the same locality.",()),
    30:("Fortunato Fanale",228,I,1,0,"Fortunato Fanale, draftsman candidate and Scribner art file.",
        "No exact Army field hit. One literal Army record supplies A. and a draftsman category; the separate art department card index includes the distinct name but not duties or dates. Neither shows that Scribner employed him or that the two records belong to the printed technician.",
        "Compare the original protected field, A., and wartime place. Request the actual art card and dated commission or payroll evidence before classifying work.",("fanale-art","codes")),
    31:("Noris Fanara",228,R,0,0,"Noris Fanara and literal surname variants; earlier office or association.",
        "The printed given name reads Noris. No literal Army hit or inspectable dated employer for the full name was identified. Surname-only sources do not corroborate it.",
        "Confirm signed spelling, affiliation and dated locality; consider other national archives only once an origin is documented.",()),
    32:("Raymond F Fandl",228,I,1,1,"Raymond F. Fandl, earlier civilian work and postwar Army entry.",
        "One literal Army record gives F. and a corporal-grade entry in December 1945, after OSS ceased. It cannot show the exact indexed man's pre-OSS job or starting assignment without an independent earlier record.",
        "Verify full F., first duty and earlier posting before using a postwar Army card.",()),
    33:("Joseph M Fane",228,I,1,1,"Joseph M. Fane, May 1940 entry and signed occupational history.",
        "One literal Army card gives M. and a May 1940 date but no entry grade. A matching initial alone does not identify the unnumbered filing.",
        "Find full M., wartime assignment and a separate date or place to confirm or reject the Army candidate.",()),
    34:("Angelo F Fanelli",228,I,1,0,"Angelo F. Fanelli, Army personnel records and family-name collisions.",
        "No exact field hit. The only literal first-and-family-name Army card gives Jr. and omits F. The unnumbered Maurice filing and military sources for other Fanelli names do not supply a crosswalk.",
        "Verify signed F., suffix if any, protected field and unit before an occupational assignment.",()),
    36:("Jane M Faner",228,R,0,0,"Jane M. Faner, Faner/Fanner as search spellings and first civilian post.",
        "No literal Army candidate and no inspected school or workplace document identifies the signed M. and first duty. The spelling alternatives remain search leads only.",
        "Confirm signed spelling, first administrative or military assignment and separate earlier personnel record.",()),
    39:("George Josep Fannon",228,I,0,0,"George Josep Fannon as printed; George Joseph and earlier work.",
        "No complete literal Army-name result, and the exploratory seven-digit padded comparison did not match. Joseph is a plausible expansion, not a verified correction.",
        "Examine signed full given names and field type, then use dated locality or commission to check earlier work.",()),
    40:("Ruby Dorothe D Fansler",228,R,0,0,"Ruby Dorothe D. Fansler, Dorothe/Dorothy variants and prewar work.",
        "No literal complete-name Army record and no dated institutional source independently confirms an alternate spelling or prior employer. Nothing establishes a given-name expansion.",
        "Preserve both printed middle components; request signature, first duty and dated civilian locality.",()),
    41:("Anthony Fantauzzo",228,I,2,0,"Anthony Fantauzzo, exact Army field, Anthony J. and locality.",
        "The exact field has no Army hit. Two literal Army records differ in middle information and entry date. A separate local military card index is a discovery route, not a corroborated employer.",
        "Compare full name, military field and dated locality before attributing either the Army entries or local card.",()),
    42:("Thea E Fantin",228,R,0,0,"Thea E. Fantin, Thea Fantin and earlier office, occupation or service.",
        "No literal Army name and no inspected dated source tying E. to a named employer. A similar surname is not evidence of the identity.",
        "Seek signed full name, first duty and locality, then prior work in the corresponding local or institutional records.",()),
}


def source_register():
    idx,army,tech,codes=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=140",
               archival_identifier="RG 226, Entry A1-224, Boxes 227–228",locator="Printed p. 140; protected fields withheld"),
          dict(army,key=P+"army",locator="Pinned Army literal-name, exact, padded and WAAC field checks; no protected fields reproduced"),
          dict(tech,key=P+"tech",locator="Army enlistment and reserve layouts and auxiliary service fields"),
          dict(codes,key=P+"codes",locator="Historical civilian categories; images 171 and 174")]
    refs=(
        ("faivre-gr28",SHD,"Dossiers individuels des agents des réseaux et mouvements",None,"Service historique de la Défense",None,
         "Image 235; Marcel Faivre personnel dossier cross-referenced to GR 16 P 214987",A,"GR 28 P 4 171/79"),
        ("faivre-gr16",FRENCH,"État signalétique des dossiers individuels de Résistants — F",None,
         "Service historique de la Défense; digital copy, Musée de la Résistance en ligne",None,
         "Image 28; identifies Marcel Henri Julio Faivre at the cross-referenced dossier",A,"GR 16 P 214987"),
        ("faivre-cahiers",CAHIERS,"Rapport sur l’action du groupe du capitaine Pilafort les 7 et 8 novembre 1942","Mario Faivre",
         "Les Cahiers français, no. 3; digitized copy hosted by Jean-André Bibert","1943-08-01",
         "Image 64; contemporaneous signed account identifies Mario Faivre as Pilafort’s deputy",C,None),
        ("faivre-condorcet",CONDORCET,"Notes à propos de 1944: collection inventory entry","Mario Faivre",
         "Humathèque Condorcet / Institut d’histoire du temps présent",None,
         "CNRS IHTP ARC 009; finding aid for memoir, founder of Corps francs, Free French service, January and March assignments",B,"CNRS IHTP ARC 009"),
        ("faivre-proust","https://www.plan-sussex-1944.net/fr/plan-proust.html","Le Plan Proust",None,"Plan Sussex 1943–1944 historical association",None,
         "Paragraph on personnel transferred to Sussex; distinguishes Mario Faivre from Michel Faivre",C,None),
        ("faivre-cross","https://polejeanmoulin.com/resources/HISTORIQUE-2ieme-GM-INFILTRATIONS-EN-FRANCE-rev105-31072022.pdf#page=196",
         "Historique 2e GM: infiltrations en France, revision 105","Marcel Treville","Pôle Jean Moulin","2022-07-31",
         "Image 196; Marcel Mario Faivre in joint Sussex records, cites French dossier GR 28 P 4 171/79",C,None),
        ("fanelli-board",BOARD,"OSS Board of Officers report on OSS, Allied Armies in Italy","Office of Strategic Services Board of Officers",
         "Hoover Institution Library & Archives","1944-05-05",
         "Report p. 21, item XXXIII, Sgt. Maurice Fanelli; 1939 Army entry and March 1944 OSS transfer",A,"Hoover digital object 331573, report p. 21, item XXXIII"),
        ("faltin-iit",IIT,"Illinois Institute of Technology news releases: title inventory",None,"Illinois Institute of Technology Archives",None,
         "Image 55, June 1943 release listing: Pfc. Elmer G. Faltin completed advanced Signal Corps training",B,None),
        ("fanale-art","https://www.brandywine.org/sites/default/files/2025-08/Charles%20Scribner%27s%20Sons%20Art%20Department%20Card%20File%20Collection%20-%20Artist%20Index.pdf#page=5",
         "Charles Scribner’s Sons Art Department Card File Collection: Artist Index",None,"Brandywine Museum of Art",None,
         "Image 5; index entry for Fortunato Fanale does not date his work or identify an employment relationship",B,None),
        ("falk-trade","https://www.usmodernist.org/HH/HH-1968-07.pdf#page=28","House & Home: Lenders",None,"House & Home; USModernist digital archive","1968-07",
         "Image 28; Karl L. Falk and Fresno State faculty; no OSS identification",C,None),
    )
    for key,url,title,creator,publisher,date,locator,quality,archive in refs:
        item=source(P+key,url,title,creator,publisher,date,locator,quality)
        if archive:
            item["archival_identifier"]=archive
        docs.append(item)
    return docs


def document(db,started,completed):
    docs=source_register()
    orgs=[dict(supplied_organization(db,k,oid,n),key=P+k) for k,oid,n in (
        ("free-french","e69cd54a-0807-54a9-b819-01cae8268999","Free French Forces"),
        ("bcra","a8883dd0-b5be-5f75-850b-2ba59e5b57a0","Bureau central de renseignements et d'action"),
        ("army-us","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
        ("signal","37fe0e48-9745-5a0a-8e04-6be9bc7c5c91","United States Army Signal Corps"),
    )]
    for k,n,name,kind,sector,country,city,note in (
        ("pilafort","Captain Pilafort’s Resistance group (Algiers)","Groupe du capitaine Pilafort","Resistance group","unknown","Algeria","Algiers",
         "Descriptive historical formation. Do not equate this group with a prewar employer or all Algerian Resistance organizations."),
        ("francs","Corps francs d’Afrique","Corps francs d’Afrique","wartime military formation","military","Algeria",None,
         "Retains the archive’s historical name; no larger command or precise founding date inferred."),
        ("cabinet","Cabinet of General de Gaulle (Algiers)","Cabinet du général de Gaulle","wartime government office","federal_government","Algeria","Algiers",
         "Descriptive name for the January 1944 cabinet attachment at Villa des Glycines, not an employer name or formal title."),
        ("replacement","United States Army Replacement Center in North Africa","Replacement Center in North Africa","military replacement center","military",None,None,
         "The 1944 board does not specify a city or formal unit number; distinct from the separate Cairo and Italy replacement center records."),
    ):
        orgs.append(dict(key=P+k,canonical_name=n,historical_name=name,organization_type=kind,sector=sector,
                         country=country,city=city,normalization_notes=note))
    cases={r:(n,box,F if r==21 else W,1,"ambiguous" if s==I else "unresolved",
              s,None,evidence,f"Box {box}: {action}",("army",*extra),[])
           for r,(n,box,s,_,_,_,evidence,action,extra) in HOLDS.items()}
    cases[5]=("Marcel Henri Faivre",227,W,1,"high_confidence","occupation_only_found",
        ["Marcel Henri Julio Faivre","Mario Faivre"],
        "The indexed French sous-lieutenant agrees in full given names and surname with the French Resistance dossiers. GR 28 P 4 171/79 cross-references the full-name GR 16 P 214987 entry. The Sussex history uses Marcel Mario, cites the same dossier and identifies the recorded Allied assignment. The signed report and Humathèque finding aid supply the earlier chronology.",
        "Box 227: compare the original Allied appointment date with the French dossiers and ARC 009. No separate OSS accession date, salary or civilian employer is established.",
        ("army","faivre-gr28","faivre-gr16","faivre-cross","faivre-proust"),[
            result("pilafort","groupe du capitaine Pilafort","Deputy to Captain Alfred Pilafort","volunteer","high",C,
                   "Documented 7–8 November 1942","documented_prewar",
                   "In his signed account, Mario Faivre identifies himself as a deputy to Captain Alfred Pilafort in the Algiers Resistance in November 1942.",
                   "The dated role precedes the documented Sussex assignment in 1944. It is not a civilian job or an immediate OSS predecessor.",
                   ("faivre-cahiers",),("faivre-gr16","faivre-cross"),location=("Algiers",None,"Algeria")),
            result("francs","Corps francs d’Afrique","Founding participant","military_assignment","high",B,
                   "During the North African wartime period; individual appointment dates unknown","documented_prewar",
                   "The Humathèque’s finding aid identifies Mario Faivre as one of the founders of the Corps francs d’Afrique.",
                   "This is separate from the earlier Pilafort resistance activity. Duration, exact unit title and rank are not given.",
                   ("faivre-condorcet",),("faivre-gr28",),location=(None,None,"Algeria")),
            result("free-french","Forces françaises libres","Service with the Free French Forces in the Middle East","military_assignment","high",B,
                   "Before his January 1944 return to Algiers","documented_prewar",
                   "The archival inventory reports that Faivre joined the Free French Forces in the Middle East before his return to Algiers.",
                   "The source names the force and describes the sequence but does not date his joining or specify a unit or country.",
                   ("faivre-condorcet",),("faivre-gr28",)),
            result("cabinet","cabinet du général de Gaulle","Detailed to General de Gaulle’s cabinet","government_assignment","high",B,
                   "Attachment in January 1944, before the March assignment in London","documented_prewar",
                   "The Humathèque inventory describes a January 1944 attachment to General de Gaulle’s cabinet in Algiers.",
                   "A dated government detail, distinct from BCRA service and documented Allied assignment; no payroll employment inferred.",
                   ("faivre-condorcet",),location=("Algiers",None,"Algeria")),
            result("bcra","BCRA","Assigned to the BCRA in London","military_assignment","high",B,
                   "Assigned in March 1944 before documented Sussex field service","documented_prewar",
                   "Faivre was assigned to the BCRA in London in March 1944 and prepared for the Allied Sussex project.",
                   "The project was multinational; the sources do not establish a separate legal transfer to OSS or his first day on OSS duty. This is not asserted as the immediate OSS predecessor.",
                   ("faivre-condorcet","faivre-proust"),("faivre-cross","faivre-gr28"),location=("London","England","United Kingdom")),
        ])
    cases[28]=("Elmer G Faltin",228,W,1,"probable",I,None,
        "The Illinois Tech release index gives the distinctive name and middle initial and reports a Pfc. in Signal Corps training. The OSS filing has no matching Army field and does not independently give that grade or unit; exact linkage and temporal precedence remain qualified.",
        "Box 228: find the original June 1943 release and signed posting and OSS entry dates; the finding aid does not establish civilian employment.",
        ("army","faltin-iit"),[
            result("signal","advanced Signal Corps training course","Reported Army Signal Corps trainee","military_assignment","medium",B,
                   "Completion reported June 1943; sequence relative to OSS uncertain","temporal_relation_uncertain",
                   "The Illinois Tech press release inventory records that Pfc. Elmer G. Faltin completed an advanced Signal Corps course.",
                   "The title inventory is not the original release or a personnel file. It documents training rather than college employment, does not securely place him at a particular school, and the identification with the indexed person remains probable.",
                   ("faltin-iit",)),
        ])
    cases[35]=("Maurice Fanelli",228,W,1,"high_confidence","occupation_only_found",None,
        "The May 1944 wartime OSS Board identifies the distinctive full name in direct OSS service and gives earlier Army entry in 1939. The only literal Army record has an April 1939 event but imperfect copied fields; no Army-card number or civilian occupation is attributed from it. The neighboring Angelo filing is separate.",
        "Box 228: compare the signed assignment order, full service field, replacement-center designation and any civilian occupation statement. The Board does not name a civilian employer.",
        ("army","fanelli-board"),[
            result("army-us","regular Army","Regular Army service","military_assignment","confirmed",A,
                   "Entered in 1939 according to the May 1944 Board; first unit and precise start date not established","documented_prewar",
                   "A wartime OSS board records that Maurice Fanelli entered the Regular Army in 1939.",
                   "Earlier military service, not a civilian employer. The separate literal Army card is context and does not supply a published exact entry date.",
                   ("fanelli-board",),("army",)),
            result("replacement","Replacement Center in North Africa","Sergeant assigned through a U.S. Army replacement center","military_assignment","confirmed",A,
                   "Reassigned to OSS in March 1944; exact date and center location not stated","explicit_immediate",
                   "The wartime OSS board records that Fanelli came to OSS in March 1944 from an Army replacement center in North Africa.",
                   "The stated transfer supports immediate military affiliation. The center designation and location are unspecified. His subsequent OSS mess duties are not a previous civilian occupation.",
                   ("fanelli-board",),immediate=True),
        ])
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for entry in b["sources"]:
        entry["access_date"]=DATE
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        if r in HOLDS:
            a["query_text"]=f"p. {PAGE}/{r}: "+HOLDS[r][5]
            a["rejection_reasons"]=HOLDS[r][6]
    if (len(b["research_attempts"]),len(b["claims"]))!=(24,8):
        raise ValueError("Recheck closeout counts.")
    return b


def build(db,comparison,census,context,waac,started,completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started) or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pin,PAGE) or (
        context["payload_sha256"],context["army_records_audited"])!=pin or (
        comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        waac["sha256"],waac["records"],waac["eligible"],waac["matches"])!=(*pin,1,[]):
        raise ValueError("Recheck pinned sources, dates and WAAC comparison.")
    cases=HOLDS.keys()|{5,28,35}
    pending=select_gaps(db,page=PAGE,limit=46)
    if len(census["counts_by_printed_row"])!=46 or pending["people_matching"]!=24 or (
        cases!={x["row_in_page"] for x in pending["people"]}):
        raise ValueError("Recheck exact closeout population.")
    for r,(_,_,_,n,m,*_) in HOLDS.items():
        counts=census["counts_by_printed_row"][str(r)]
        if (sum(counts.values()),counts.get("middle_agrees",0))!=(n,m):
            raise ValueError(f"Recheck Army name counts at {PAGE}/{r}.")
    expected={7,10,12,16,23,24,30,32,33,34,35,41}
    groups=context["matches_by_printed_row"]
    if {int(k) for k in groups}!=expected or any(
        len(v)!=sum(census["counts_by_printed_row"][k].values()) for k,v in groups.items()):
        raise ValueError("Recheck the twelve literal-card groups.")
    for r,name,entry in (
        (10,"FALCI JOSEPHINE D","301142"),(16,"FALK KARL L","050743"),
        (23,"FALLIS ROBERT G","151040"),(30,"FANALE FORTUNATO A","051142"),
        (32,"FANDL RAYMOND F","111245"),(33,"FANE JOSEPH M","150540"),(35,"FANELLI MAURICE","240439"),
    ):
        if (name,entry) not in [(x["name"],x["entry_date_code"]) for x in groups[str(r)]]:
            raise ValueError(f"Recheck candidate identity and date at {PAGE}/{r}.")
    checked={x["row"]:(x["comparison_basis"],len(x["matches"])) for x in comparison["rows"] if x["row"] in cases}
    if checked!=({r:("exact_eight_digit",0) for r in (7,12,14,27,28,30,34,41)}
                  |{39:("seven_digit_zero_padded_lead",0)}):
        raise ValueError("Recheck field comparison coverage.")
    urls={u for u, in db.execute("""SELECT c.candidate_url
       FROM candidate_matches c JOIN person_source_links USING(person_id)
       JOIN source_records s USING(source_record_id) WHERE source_page=140 AND source_row_number=21
       AND candidate_type='source' AND match_assessment='unreviewed'""")}
    if not all(any(u.endswith(t) for u in urls) for t in (
        "sn83045462/1950-02-14/ed-1/?sp=2","sn83045462/1953-08-02/ed-1/?sp=22")):
        raise ValueError("Recheck saved Frederick Fall leads.")
    return document(db,started,completed)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census","context","waac"):
        cli.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        cli.add_argument("--"+flag,required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                json.loads(args.context.read_text()),json.loads(args.waac.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
