"""Record the last 26 first inspections on page 128 without closing the open dossiers."""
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

P = "b1226-p128-close-"
DATE = "2026-12-01"
OUT = ROOT / "research/evidence-page128-closeout_batch-1226_2026-12-01.json"
REVIEWER = "Before OSS: page 128 Army cross-checks, period university records and French service inventories"
I, R = "needs_identity_review", "requires_archival_review"
F, W = "candidate_found", "in_progress"
CENSUS = {4:(19,0,0),6:(330,4,11),7:(1,0,0),9:(3,0,0),10:(18,2,2),11:(284,30,10),12:(8,0,3),
          13:(119,3,8),15:(331,0,0),16:(0,0,0),17:(0,0,0),19:(1,1,0),20:(22,2,2),22:(0,0,0),25:(2,0,0),
          26:(0,0,0),28:(4,1,0),30:(20,2,3),34:(0,0,0),38:(0,0,0),39:(0,0,0),40:(0,0,0),42:(4,0,1),
          43:(0,0,0),45:(0,0,0),46:(1,1,0)}
PRESS_COUNTS = {4:1,6:5,9:2,11:5,13:5,15:5,20:2,26:4,45:1,46:1}
PRESS_CHECKED = {4:1,6:1,9:1,11:1,13:3,15:1,20:1,26:2,45:1,46:1}

# Source-specific observations, not a completed negative-research protocol.
# Columns: indexed name, box, prior status, new status, query, reason, next action, reviewed source keys.
HOLDS = {
 4: ("Frederick S Dunn",205,F,I,"Frederick S./Frederick Dunn, 1943 Hartford item, military and occupation searches.",
     "None of 19 literal Army names gives S. The 1943 Hartford newspaper pointer did not open; it does not corroborate this filing or establish a place of work.",
     "Request the signed full S. and an independent dated locality, then revisit the 1943 Hartford page.",()),
 6: ("John K Dunn",205,F,I,"John K./John Dunn, protected-field check, 1941 Maryland item, and World War II military and legal-directory searches.",
     "The exact field has no Army hit. Four of 330 literal Army names give K.; the independently readable John Karl Dunn obituary dates that man's birth after OSS. The 1941 Maryland item did not open.",
     "Compare signed name and protected field and confirm wartime locality; review the saved period newspaper pages without importing the postwar namesake's career.",("john-k",)),
 7: ("Kathryn L Dunn",205,W,R,"Kathryn L./Kathryn Dunn; Catherine spelling search, period occupation, Army name and OSS context.",
     "The sole literal Army name has a different middle marker. The spelling variants did not identify a source with a signed OSS linkage or a dated workplace.",
     "Request signed given and middle names, employment statement and first posting. Confirm spelling before searching a city directory.",()),
 9: ("Mary Dunn",205,F,I,"Mary Dunn, Army names and 1939 saved newspaper lead; search for wartime occupation or appointment.",
     "Three literal Army names give no way to select a person from the uninitialized filing. The 1939 newspaper page did not open; no earlier affiliation can be assigned from that pointer.",
     "Obtain the signed full name and type of protected field; corroborate the locality before evaluating the two newspaper pointers.",()),
 10: ("Norman W Dunn",205,W,I,"Norman W./Norman Dunn, Army candidate name count and 1940–45 military and employment variants.",
      "Two of 18 literal Army names give W. and two have none. No independent record identifies a local employer or connects either candidate to the OSS folder.",
      "Check the printed field against a signed first order and corroborate the full W. and exact locality before selecting an Army card.",()),
 11: ("Robert J Dunn",205,F,I,"Robert J./Robert Dunn, 1944 Montana newspaper pointer, Army names and contemporary university wartime roster.",
      "Thirty of 284 literal Army names give J. The checked 1944 newspaper pointer and the Detroit roster did not open. No checked source supplies a signed match to the unnumbered filing.",
      "Obtain more than the initial: require independently verified full name, locality and wartime role before assigning any of the saved articles.",()),
 12: ("Stanley M Dunn",205,W,I,"Stanley M./Stanley Dunn; wartime university, Army and employment variants.",
      "None of eight literal Army names gives M.; three omit middle information. No accessible work or service record supplies a second identifying marker.",
      "Seek the signed middle name and first OSS posting; check the actual university or civil directory only after corroborating locality.",()),
 13: ("Thomas W Dunn",205,F,I,"Thomas W./Thomas Dunn, lieutenant, Army name comparison, 1943–44 items and wartime Army press.",
      "Three of 119 Army names give W. Three targeted newspaper pages did not open. A separate Texas item names a same-initial lieutenant general, but no second non-name identifier connects him to the OSS lieutenant filing.",
      "Get branch, full W., and dated commission or transfer; compare against the Texas officer and Washington candidates before accepting any career.",("texas-dunn",)),
 15: ("William Dunn",205,F,I,"William Dunn, Will/Wm variants, OSS context, Army census and 1944 Hartford candidate.",
      "The literal Army census returns 331 entries. This filing has no printed first-name expansion, rank, or protected field to distinguish them. The Hartford image did not open.",
      "Use the signed file to establish at least two identifiers beyond the name, then revisit the individual period newspaper leads.",()),
 16: ("Alice P Dunne",206,W,R,"Alice P./Alice Dunne and Dunn spelling discovery; Army names and civilian wartime directory searches.",
      "No literal Army name match and no dated affiliation tied to this filing. Similar spelling alone does not establish an alias or merge with Dunn.",
      "Request signed name, appointment and locality, then check the corresponding wartime city or agency directory.",()),
 17: ("Julia A Dunne",206,W,R,"Julia A./Julia Dunne and Dunn spelling; Army names, period directory and wartime searches.",
      "No literal Army name match; similar directory and military names lack both corroborated locality and a dated OSS connection.",
      "Request the signed full A., locality and dated first appointment before checking workplace records.",()),
 19: ("Victor R Dunning",206,W,I,"Victor R./Victor Dunning, second lieutenant, comparison-only Army field and WWII veteran entry.",
      "The padded field comparison returns no hit; one literal Army name gives R. The Baltimore National Cemetery transcription independently records a Victor R. Dunning as a WWII Army first lieutenant, plausible but not an exact rank or dossier match.",
      "Check signed commission, field type and first unit against the VA veteran evidence. Find a period work source independent of the Army name.",
      ("baltimore",)),
 20: ("James R Dunphy",206,F,I,"James R./James Dunphy; two century-old candidate dates, literal Army names and veteran records.",
      "Two of 22 Army names give R. The saved pointers are dated 1866 and 1905; the latter item did not open. A publication date alone does not prove a namesake or identify the filing.",
      "Establish the signed age, full R. and military branch. Read the actual newspaper text before assigning or rejecting either individual item.",()),
 25: ("Jean Dupont",206,W,I,"Jean Dupont, French-language wartime variants and Allied liaison search.",
      "Two literal Army names give no link to this unnumbered filing; neither the printed row nor the wartime search establishes a separate nationality or field name. Do not transfer evidence from the adjacent Pierre or Alfred filings.",
      "Obtain signed given names, nationality and first branch; use the corresponding French or other Allied index only when an identifier agrees.",()),
 26: ("Pierre Dupont",206,F,I,"Pierre Dupont, French-language wartime and OSS context, Army comparator, two September 1944 saved pages.",
      "No literal Army match. Neither checked September 1944 newspaper page opened; the precise namesakes and whether the items report the same story remain open.",
      "Identify nationality, signed name and duty from Box 206, and review both newspaper images for independent markers before treating them as separate evidence.",()),
 28: ("Donald V Dupree",206,W,I,"Donald V./Donald Dupree, du Pree/Deupree discovery; Army and wartime duty.",
      "One of four literal Army names gives V., but the unnumbered OSS row and available exact-name results do not independently corroborate locality, branch or transfer.",
      "Compare a signed full V. and first duty with a contemporary service record before reading any earlier trade category from the card.",()),
 30: ("John L Dupree Jr.",206,W,I,"John L. Dupree Jr. with suffix and du Pree spelling; wartime unit and occupation searches.",
      "Two of 20 literal Army names give L. and three omit a middle token; none can be selected from name and suffix alone in the unnumbered OSS filing.",
      "Verify the signed Jr. and full L., then verify an independent wartime locality or commission and any civilian workplace.",()),
 34: ("Andre Durand",206,W,I,"Andre/André Durand, lieutenant, Résistance files and French officer names.",
      "The French service inventory has at least two separately numbered André Durand entries. The Resistance museum's Paris André Durand is identified as an FTPF adjutant, not independently as this Lieutenant. No job or transfer is assigned.",
      "Check the signed lieutenant's full name and nationality, then compare separate French dossiers GR 28 P 4 101/15 and 438/41 without adopting the Paris man's employer.",
      ("resistance-andre","andre-one","andre-two")),
 38: ("Virginia R Durand",207,W,R,"Virginia R./Virginia Durand, period directories, wartime occupation and exact OSS context.",
      "No literal Army match and no dated World War II work or service source independently bridges the indexed name to a locality.",
      "Request signed full R., name variants and first appointment. Check a dated civilian or institutional directory only after corroborating place.",()),
 40: ("Madeline L Duranleau",207,W,I,"Madeline/Madeleine L. Duranleau; French spellings, Army and Quebec work records.",
      "No literal Army match. A historical-society family register names a differently documented Madeleine without the L. or an OSS reference. It cannot establish affiliation, nationality, or a documented variant.",
      "Confirm signed spelling, any alternate surname and wartime locality, then locate a dated employment or school record.",("quebec-register",)),
 42: ("Peter F Durante",207,W,I,"Peter F./Peter Durante, sergeant, exact Army field check and veteran transcription.",
      "No exact Army hit; none of four literal Army entries gives F., with one missing middle information. The Long Island transcription identifies a Peter F. Durante as a World War I private, not independently the WWII OSS sergeant.",
      "Compare the signed protected field, full F. and first service orders. Do not assume the older veteran returned to service.",("durante",)),
 43: ("Madeline M D'Urbal",207,W,R,"Madeline/Madeleine M. D'Urbal, D’Urbal and d Urbal; Allied and wartime career search.",
      "No literal Army match; the protected field is not in either pinned Army comparison format. Other d’Urbal notices cannot establish this person's nationality, home institution, or employment.",
      "Identify the field type and first dated work or appointment from the signed file; only then check French or Allied collections by corroborated name.",()),
 45: ("Alice J Durham",207,F,I,"Alice J./Alice Durham, 1940 saved item and wartime employer search.",
      "No literal Army name hit and no independently linked work or posting. The one 1940 newspaper page did not open; the lead remains an item to inspect, not evidence.",
      "Obtain the signed full J., locality and first assignment; read the specific 1940 newspaper image with that context.",()),
 46: ("Mary E Durham",207,F,I,"Mary E./Mary Durham, 1918 newspaper pointer, literal Army census and published historic records.",
      "One literal Army entry gives E. but is not independently connected to the OSS filing. The 1918 newspaper page did not open. A separate nineteenth-century Maryland register lists the same name but no WWII linkage.",
      "Obtain signed full E., locality and first appointment, then compare the Army lead and separate historical namesakes; do not transfer a later namesake's career.",("mary-md",)),
}


def build(db, comparison, census, started, completed):
    pin = (ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    ) != (*pin,128) or datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Use pinned page 128 inputs and ordered timestamps.")
    pending = select_gaps(db,page=128,limit=46)
    if pending["people_matching"] != 26 or {p["row_in_page"] for p in pending["people"]} != CENSUS.keys() or (
        HOLDS.keys() | {22,39}
    ) != CENSUS.keys():
        raise ValueError("Recheck the exact page 128 closeout population.")
    before = db.execute("""SELECT s.source_row_number,a.source_adapter,a.outcome,a.sources_reviewed
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN research_attempts a USING(person_id) WHERE s.source_page=128""").fetchall()
    for row,count in CENSUS.items():
        d = census["counts_by_printed_row"][str(row)]
        prior = [(engine,outcome,n) for r,engine,outcome,n in before if r==row]
        if (sum(d.values()),d.get("middle_agrees",0),d.get("middle_absent",0)) != count or prior != [
            ("loc","candidate_found" if row in PRESS_COUNTS else "no_result",0)
        ]:
            raise ValueError(f"Recheck Army census and prior discovery at 128/{row}.")
    compared = {r["row"]:(r["comparison_basis"],len(r["matches"]))
                for r in comparison["rows"] if r["page"]==128 and r["row"] in CENSUS}
    if compared != {6:("exact_eight_digit",0),19:("seven_digit_zero_padded_lead",0),42:("exact_eight_digit",0)}:
        raise ValueError("Recheck applicable protected-field checks.")
    found = dict(db.execute("""SELECT s.source_row_number,COUNT(*) FROM source_records s
        JOIN person_source_links USING(source_record_id) JOIN candidate_matches c USING(person_id)
        WHERE s.source_page=128 AND c.candidate_type='source' AND c.match_assessment='unreviewed'
        GROUP BY s.source_row_number"""))
    if any(found.get(row,0)!=PRESS_COUNTS.get(row,0) for row in CENSUS):
        raise ValueError("Recheck the saved newspaper pointers.")
    idx,army,*_ = official()
    docs = [dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=128",
                 archival_identifier="RG 226, Entry A1-224, boxes 205–207",
                 locator="Printed p. 128, named rows, ranks and documented foreign note; protected fields withheld"),
            dict(army,key=P+"army",locator="Pinned Army literal-name census and eligible protected-field checks")]
    for k,url,title,creator,publisher,year,locator,quality in (
      ("john-k","https://www.myborderland.com/obituaries/john-k-dunn","John K. Dunn obituary",None,"MyBorderland","2023",
       "Biographical paragraph; identifies a man born after World War II, not the indexed person",C),
      ("texas-dunn","https://newspapers.swco.ttu.edu/server/api/core/bitstreams/68e786fa-80d4-4c02-b41b-64615ad2d783/content#page=1",
       "Texas newspaper item: Lt. Gen. Thomas W. Dunn",None,"Southwest Collection / Texas Tech University Libraries",None,
       "PDF image 1, a lieutenant general with the same initialized name; no independent link to this OSS filing",C),
      ("baltimore","https://www.interment.net/united-states/maryland/baltimore/baltimore-national-cemetery/transcription/229.php?page=273&sort=za",
       "Baltimore National Cemetery transcription",None,"Interment.net",None,
       "Dunning, Victor R. entry; WWII Army first lieutenant. OSS connection not stated",C),
      ("resistance-andre","https://www.museedelaresistanceenligne.org/media.php?expo=&media=5122",
       "Plaque en hommage à l’adjudant FTPF André Durand",None,"Musée de la Résistance en ligne",None,
       "Biographical analysis, FTPF grade and earlier work of a potential namesake",B),
      ("andre-one","https://museedelaresistanceenligne.org/doc/pdf/ressource_source/243.pdf#page=166",
       "Dossiers individuels des agents des réseaux","Service historique de la Défense","Musée de la Résistance en ligne",None,
       "PDF image 166; GR 28 P 4 101/15 / GR 16 P 203487, distinct case",A),
      ("andre-two","https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf#page=381",
       "Dossiers individuels des agents des réseaux","Service historique de la Défense","Service historique de la Défense",None,
       "PDF image 381; GR 28 P 4 438/41 / GR 16 P 203499, distinct case",A),
      ("quebec-register","https://www.lowellhistoricalsociety.org/wp-content/uploads/2024/11/Repertoire-2e-edit.-des-Chalifour-Chalifoux-du-Quebec.pdf#page=186",
       "Répertoire des Chalifour Chalifoux du Québec",None,"Lowell Historical Society",None,
       "PDF image 186, Madeleine Duranleau without middle marker or independent OSS link",C),
      ("durante","https://www.interment.net/data/us/ny/suffolk/national/records-dup-dzu.htm",
       "Long Island National Cemetery transcription",None,"Interment.net",None,
       "Durante, Peter F. entry, World War I Army private; no corroborating WWII sergeant record",C),
      ("mary-md","https://msa.maryland.gov/megafile/msa/coagserm/cm1200/cm1296/000000/000002/pdf/msa_cm1296_000002.pdf#page=135",
       "Maryland court index",None,"Maryland State Archives",None,
       "PDF image 135, printed pp. 242–243; nineteenth-century same-name entry only",A),
      ("proust","https://www.plan-sussex-1944.net/en/plan-proust.html","The Proust Plan","Serge Desbois",
       "Plan Sussex 1943–1944",None,"Image team: Robert Dupaix, alias Robert Dugay; calls him observer",C),
      ("infiltrations","https://polejeanmoulin.com/resources/HISTORIQUE-2ieme-GM-INFILTRATIONS-EN-FRANCE-rev105-31072022.pdf#page=196",
       "Historique des infiltrations en France, revision 105",None,"Pôle Jean Moulin","2022-07-31",
       "Entry dated September 1, 1944, Image team; calls Dupaix the radio operator; cites NARA M1623 roll 4 and French files",C),
      ("bcra","https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/229.pdf#page=66",
       "Dossiers des agents du Bureau central de renseignement et d’action","Service historique de la Défense",
       "Musée de la Résistance en ligne",None,"PDF image 66, GR 28 P 11/32, dossier 6012; full name and Dugay alias",A),
      ("dup-gr","https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/196.pdf#page=234",
       "Dossiers individuels des agents des réseaux","Service historique de la Défense","Musée de la Résistance en ligne",None,
       "PDF image 234, GR 28 P 4 171/77, GR 16 P 200858; index entry only",A),
      ("uw-appointments","https://asset.library.wisc.edu/1711.dl/JVIDJAKT5PDR68X/E/file-64542.pdf?dl=#page=18",
       "University of Wisconsin Board of Regents minutes","University of Wisconsin Board of Regents","UW–Madison Libraries","1943",
       "PDF image 18, printed p. 3, appointments item 25; image confirms the title and July–September dates",A),
      ("friis","https://www.archives.gov/files/about/history/friis-herman.pdf#page=6",
       "Herman Friis oral history transcript","Herman R. Friis","National Archives and Records Administration",None,
       "Printed p. 6, oral history of Friis’s Depression-era Wisconsin geography work; names Durand among his colleagues",A),
      ("wis-history","https://wisconsingeography.wordpress.com/wp-content/uploads/2013/05/1978-cover-pg.pdf#page=11",
       "University of Wisconsin geography department history",None,"University of Wisconsin geography department archival copy","1978",
       "PDF image 11, geography faculty timeline; exact suffixed name",B),
      ("planning","https://www.chequamegonbay-history.com/files/EnduringCutover_LELarson.pdf#page=418",
       "Enduring Cutover",None,"Chequamegon Bay History",None,
       "Map reproduced from period planning record: Tentative Land-Use Problem Regions (1934), Durand named land planning consultant",C),
      ("durand-senior","https://asset.library.wisc.edu/1711.dl/P76TJKXGGURAO9B/E/file-50d4d.pdf?dl=#page=30",
       "University of Wisconsin regents minutes, memorial for Loyal Durand","University of Wisconsin Board of Regents",
       "UW–Madison Libraries",None,"PDF image 30, memorial for the generation that died before OSS",A),
      ("durand-physicist","https://pages.hep.wisc.edu/~ldurand/Vitae/vitae.html",
       "Vitae, Professor Loyal Durand","Loyal Durand","University of Wisconsin–Madison",None,
       "Education and biographical chronology for the much younger physicist, not the geographer",B),
    ):
        docs.append(source(P+k,url,title,creator,publisher,year,locator,quality))
    orgs = [dict(supplied_organization(db,"uw","4a1a13c4-1aee-5ab1-ac44-16b7a037b7d4","University of Wisconsin-Madison"),
                 key=P+"uw")]
    cases = {r:(name,box,old,1,"ambiguous" if state==I else "unresolved",state,None,reason,
                f"Box {box}: {follow}",("army",)+context,[])
             for r,(name,box,old,state,query,reason,follow,context) in HOLDS.items()}
    cases[22] = ("Robert Dupaix",206,W,1,"high_confidence",R,["Robert Louis Maurice Dupaix","Robert Dugay"],
                 "The uncommon name and S/Lt French filing accord with the French BCRA inventory and the Proust/OSS Image team accounts, which share the Dugay alias. The two accounts disagree on whether he was observer or radio operator. Neither establishes dated work before the OSS-associated activity.",
                 "Box 206: compare the signed dossier with SHD GR 28 P 11/32 dossier 6012, GR 28 P 4 171/77, GR 16 P 200858, and the Image report (NARA M1623 roll 4). Seek his original enlistment, dates, and civilian work; no earlier BCRA transfer is assumed.",
                 ("army","proust","infiltrations","bcra","dup-gr"),[])
    cases[39] = ("Loyal Durand Jr.",206,W,1,"probable",I,None,
                 "University and period planning sources identify the distinctively named Jr. geographer. Separately known family namesakes include an older man who died before OSS and a later physicist. The unnumbered filing provides no independent service, locality or occupation marker identifying this Jr. as the geographer; keep his employment as a review lead.",
                 "Box 206: establish the signed identity, Wisconsin tie, and first OSS date. Establish whether the 1943 university appointment preceded, overlapped, or followed OSS; locate the planning appointment before naming its employer.",
                 ("army","planning","durand-senior","durand-physicist"),[
          result("uw","University of Wisconsin","Assistant professor of geography","employment","medium",A,
                 "Appointment July 29–September 18, 1943; first OSS date not established",
                 "temporal_relation_uncertain",
                 "A University of Wisconsin regents appointment names Loyal Durand Jr. as assistant professor of geography from July 29 to September 18, 1943.",
                 "The appointment is documented for the candidate. Neither the OSS identity nor the relation of this appointment to first OSS service has an independent bridge.",
                 ("uw-appointments",),("friis","wis-history"),
                 start="1943-07-29",end="1943-09-18",location=("Madison","Wisconsin","United States")),
          result(None,None,"Wisconsin land planning consultant","professional_affiliation","medium",C,
                 "Credited on the 1934 planning map; employer and duration not established","documented_prewar",
                 "The 1934 Wisconsin regional land-use map credits Loyal Durand Jr. as a land planning consultant.",
                 "The contemporary credit does not establish a specific employing body or a match to the OSS folder.",
                 ("planning",),("friis",),location=(None,"Wisconsin","United States")),
    ])
    bundle = assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=128)
    for d in bundle["sources"]:
        d["access_date"] = DATE
    for item in (*bundle["claims"],*bundle["affiliations"]):
        item["publication_status"] = "needs_review"
    custom = {
        22: "Robert Dupaix / Robert Dugay; inspect French service inventories and compare two OSS/Proust accounts.",
        39: "Loyal Durand Jr.; distinguish Wisconsin geographer from namesakes; compare 1943 regents appointment image, 1934 planning attribution and earlier colleagues.",
    }
    for a in bundle["research_attempts"]:
        row = int(a["key"].rsplit("-",1)[1])
        name = cases[row][0]
        a.update(query_text=f"p. 128/{row}, {name}: "+(HOLDS[row][4] if row in HOLDS else custom[row]),
                 query_variant_type="archival_and_identity_followup",
                 rejection_reasons=cases[row][7])
        if row in PRESS_CHECKED:
            a["last_error_redacted"] = (f"{PRESS_CHECKED[row]} public newspaper page request(s) denied or inaccessible. "
                                       "Do not count as reviewed or reject the saved pointer.")
    if len(bundle["research_attempts"]) != 26 or len(bundle["claims"]) != 2 or sum(PRESS_CHECKED.values()) != 13:
        raise ValueError("Recheck inspection, held claim and attempted item counts.")
    return bundle


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                       args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
