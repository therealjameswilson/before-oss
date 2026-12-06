"""Box 694: named earlier careers, attendance correction, and exact-field checks."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES

BOX,PAGE,DATE,P=694,418,"2026-12-06","b1430-box694-"
OUT=ROOT/f"research/evidence-box694-closeout_batch-1430_{DATE}.json"
U,H,F,X,AMB="unresolved","high_confidence","confirmed","conflicting","ambiguous"
ID,CON,VER,PRE,DONE,OCC="needs_identity_review","conflicting_sources","verified_employer_found","documented_prewar_employer_found","completed","occupation_only_found"
DOROTHEA=("The OSS Cairo record and archival identity bridge distinguish Dorothea Chambers Seelye Franck from the older "
          "Dorothea Chambers Blaisdell. Contemporary St. Lawrence chapter records and the 1940 Dartmouth notice document "
          "both institutions; the precise degree and conferral dates still need original college registers.")
MANUEL=("The exact August 1943 Army record, 1943 trade-magazine coverage and later OSS history link the same sound-effects worker. "
        "The original May 1943 page identifies him as already working for National Broadcasting; it does not date his hire or departure.")
FUMIKO=("Hayashi's wartime recruitment account is the evidence for Segawa's assignment at Fort Oglethorpe before OSS. "
        "A Fort Snelling roster and a January 1946 newspaper identify her later Army language-school connection. Neither is an earlier civilian job.")
SEGER=("The prewar American press reference and German institutional accounts agree on the distinctive editor and former "
       "German legislator. The earlier Berlin, Plauen and Dessau newspapers and the peace association were separate affiliations. "
       "Do not attribute Friedrich Seger's employment to Gerhart.")
SEIDLER=("The exact protected Army record and the OSS-file-based scholarly biography identify Francis Seidler, also documented "
         "as Franz von Seidler. The Army date, civilian occupational code, 1942 newspaper work and prior Austrian government career "
         "describe distinct aspects of his trajectory. The code does not name an employer.")

# Indexed name, prior status and attempt count, reviewed identity/status, source context, assessment and follow-up.
ROWS={
    5:("Antonio Sechi",ARCHIVE,1,H,TEMPORAL,(),
       "The exact nonshared field supports July 1943 intake and a nonconstruction-painters category, not a painting contractor.",
       "Find a signed named workplace and first duty order; do not infer building painting from the category."),
    6:("Fred R Sechler",ARCHIVE,1,H,TEMPORAL,(),
       "The exact initialized record dates February 1943 intake and groups warehousing and materials-handling work without an employer.",
       "Find a dated employer and exact job before choosing one of the trades in the group."),
    7:("Henry Sechter",ARCHIVE,1,U,ARCHIVE,(),
       "The protected-field comparison misses; the bare name provides no accepted Army literal comparison or dated earlier role.",
       "Check the source spelling, signed number and agency before assigning a workplace."),
    8:("Peter A Seckan",ARCHIVE,1,H,OCC,(),
       "A nonshared matching initialized card dates March 1941 Army intake. The cooking category excludes private family cooks but names no establishment.",
       "Find the institutional kitchen, restaurant or other actual workplace and initial posting independently."),
    9:("Elizabeth D Secrest",ARCHIVE,1,U,ARCHIVE,(),
       "The initialized name did not yield a supported appointment or wartime workplace. Other Secrest entries do not supply her employer.",
       "Find the signed full name, earlier locality and civil appointment before testing a city directory match."),
    10:("James Securanza",CON,1,X,CON,(),
        "The shared protected field points to the distinctly named James P. Sicuranza record. The printed surname and separate filing remain unresolved; the returned Army date and code do not transfer.",
        "Compare both signed jackets and the original field. Do not merge on a shared number or adapt the other person's chronology."),
    11:("Walter A Seder",ARCHIVE,1,H,OCC,(),
        "Nonshared exact agreement dates February 1941 Army intake. The residual managers and officials category does not select a job title or business.",
        "Find original duty and a dated civilian employer, rather than treating managerial classification as a firm name."),
    12:("Wilfred E Sederholm",ARCHIVE,1,H,TEMPORAL,(),
        "The field and unique initialized literal lead agree on May 1943 intake. A combined bookkeeping/cashier classification names no workplace.",
        "Obtain appointment dates and dated accounting or cash-handling employer independently."),
    13:("Theodora Sedgwick",ARCHIVE,1,H,ARCHIVE,("washpost",),
        "The obituary separately documents Radcliffe attendance, a move to Washington and wartime OSS service. It gives no reliable pre-OSS employer; later volunteer work is not backdated.",
        "Find a dated Washington appointment or named private workplace between Radcliffe and first OSS service."),
    14:("Thomas I Sedgwick",ARCHIVE,1,H,TEMPORAL,(),
        "The exact initialized record dates November 1942 reserve entry and a bookkeeping/cashier group, not a named employer or active-duty date.",
        "Find the named office and active reporting order; do not borrow Theodora's education or civilian history."),
    15:("William C Seeger",ARCHIVE,1,U,ID,(),
        "One literal Army lead lacks an independent bridge to this unranked C. filing; it does not identify the J. filing.",
        "Find signed middle name, full field and a separate identifying fact before choosing a job or posting."),
    16:("William J Seeger",ARCHIVE,1,U,ID,(),
        "One literal Army lead is not crosswalked to this unranked J. filing. Its name cannot be combined with the C. record.",
        "Seek a signed full name and independent dated institution or unit."),
    17:("Caroline H Seeley",ARCHIVE,1,U,ARCHIVE,(),
        "The exact initialized name and adjacent similar names do not identify a dated employer or civilian appointment.",
        "Recover an original application and earlier work without assuming a family connection."),
    18:("Jay Seeley",VER,1,F,VER,("clogg","cairo"),
        "The official Cairo report identifies Jay Seeley in OSS; Clogg documents earlier teaching at Anatolia College. No appointment dates or signed connection to Jay S. Seely were found.",
        "Consult original faculty registers and dated transfer orders rather than classifying the teaching as immediate or final."),
    19:("Robert G Seeley",ARCHIVE,15,H,TEMPORAL,(),
        "The exact field dates July 1943 Army intake and a general-farm-hands category. No particular farm, owner or first posting is named.",
        "Find a signed employment statement or dated farm record; distinguish farm labor from ownership."),
    20:("Albert L Seely",ARCHIVE,1,U,ID,(),
        "One bounded Army literal lead does not supply a nonshared field or second identifier for this filing.",
        "Find the signed full name, initial appointment and dated private work."),
    21:("Jay S Seely",ARCHIVE,1,AMB,ID,("cairo",),
        "No signed or full-field bridge transfers the Cairo and Anatolia College history from Jay Seeley to Jay S. Seely.",
        "Compare the two personnel jackets, identify the middle name and leave the separate entity in place."),
    22:("Dorothea C Seelye",ARCHIVE,1,F,ARCHIVE,("amherst","cairo","key36","key38","dartmouth"),
        DOROTHEA,"Locate the original college transcripts or commencement lists and a dated civilian job. Keep the older namesake's education separate."),
    23:("Helen Seeman",ARCHIVE,1,U,ARCHIVE,(),
        "No independent identifier selects a civilian or military career from the same-name candidates.",
        "Check signed full name, locality and pre-appointment workplace without assuming a name variant."),
    24:("Catherine C Seerley",ARCHIVE,5,U,ID,("seerley-postwar",),
        "A later same-name author appears in education publications. That does not date a pre-OSS employer or independently authenticate the indexed identity.",
        "Find a signed wartime appointment and dated earlier role before using the postwar author."),
    25:("Manuel Segal",VER,5,H,VER,("tunein","soley","nbc47"),MANUEL,
        "Find the start of NBC employment, the August reporting orders and the first OSS appointment; no exact civilian departure date is shown."),
    26:("Maurice J Segal",ARCHIVE,5,H,TEMPORAL,(),
        "The exact initialized reserve card dates December 1942 entry and records draftsmen. It does not name a drafting office or attach Manuel's broadcast career.",
        "Find the design employer and first active assignment; preserve separate Segal histories."),
    27:("Philip Segal",ARCHIVE,5,U,ID,(),
        "Four literal leads lack a protected crosswalk. Same surname is not a link to the broadcaster or the draftsman.",
        "Find an independent full name or employment identity before selecting a lead."),
    28:("Herman Segall",ARCHIVE,5,U,ID,(),
        "One literal card is unbridged and the exact field misses. Preserve Segall without merging with a one-l Segal.",
        "Verify the original spelling, field and earlier workplace."),
    29:("Fumiko Segawa",DONE,5,H,DONE,("hayashi","snelling","pacific"),FUMIKO,
        "Find the dated Fort Oglethorpe report and an independently identified civilian work statement before WAAC."),
    30:("Harry Segen",ARCHIVE,5,H,TEMPORAL,(),
        "The exact September 1942 reserve entry records accountants or auditors, not a practice or employer. A later licensing namesake does not date earlier work.",
        "Find a contemporary accounting directory with an independent match and a signed active duty order."),
    31:("Gerhart Seger",PRE,5,H,PRE,("landtag","dessau","fes-history","fes-1941","dessau-gazette"),SEGER,
        "Compare the period mastheads and signed OSS accession. Keep the distinct newspapers, the peace association and parliamentary office separate."),
    32:("Steven F Segeti",ARCHIVE,5,H,TEMPORAL,("segeti-roster",),
        "The exact card preserves the Jr. variant and dates February 1943 intake. Its combined welding category does not name a business. The roster supplies later identity context.",
        "Locate the original work statement and dated transfer; do not infer the specific trade or project."),
    33:("Guy E Seiber",ARCHIVE,5,H,TEMPORAL,(),
        "The exact initialized match dates June 1942 intake and a residual transportation occupational category, not a particular railroad or trucking firm.",
        "Find a signed named employer and initial posting before assigning a mode of transport."),
    34:("Karl G Seibold",ARCHIVE,5,U,ID,(),
        "One literal candidate lacks a signed identifier linking the unranked field to a workplace or assignment.",
        "Inspect the signed middle name, wartime role and employment dates; use variants only as discovery leads."),
    35:("Kuragi Seida",ARCHIVE,5,U,ARCHIVE,(),
        "The rare literal printed name is not independently tied to an appointment or earlier job. No reliable expansion or romanization was established.",
        "Find a signed form, service context and documented Japanese spelling if present; do not infer nationality or occupation."),
    36:("Herbert H Seidell",ARCHIVE,5,H,OCC,(),
        "The exact April 1942 record predates formal establishment of OSS and groups several driver occupations. It names no employer or vehicle type.",
        "Find the named carrier or employer, exact driving role and first assignment."),
    37:("Joseph H Seidl",ARCHIVE,5,U,ID,(),
        "The padded short comparison misses and the two literal alternatives lack a field bridge. Do not transfer a Seidell or Seidler record.",
        "Read the signed number, spelling and dated earliest job or duty."),
    38:("Francis Seidler",DONE,5,F,DONE,("traussnig","times-herald-loc"),SEIDLER,
        "Consult original bylines, contract or payroll for the 1942 newspaper work and a signed final civilian statement before regular Army reporting."),
}
CARDS={
    5:("070743","716",ENTRY),6:("170243","788",ENTRY),8:("150341","226",ENTRY),
    10:("301042","295",ENTRY),11:("100241","097",ENTRY),12:("040543","101",ENTRY),
    14:("161142","101",RES),19:("100743","316",ENTRY),25:("130843","066",ENTRY),
    26:("101242","048",RES),30:("090942","001",RES),32:("050243","685",ENTRY),
    33:("220642","949",ENTRY),36:("140442","736",ENTRY),38:("130343","006",ENTRY),
}
LITERAL={5:1,6:1,8:1,11:1,12:1,14:1,15:1,16:1,19:1,20:1,25:2,26:1,27:4,28:1,
         30:1,33:1,34:1,36:1,37:2,38:1}
CODES={
    5:(174,"Painters, except construction and maintenance"),
    6:(175,"Warehousing, storekeeping, handling, loading, unloading, and related occupations, not elsewhere classified"),
    8:(172,"Cooks, except private family"),
    11:(171,"Managers and officials, not elsewhere classified"),
    12:(171,"Bookkeepers and cashiers, except bank cashiers"),
    14:(171,"Bookkeepers and cashiers, except bank cashiers"),
    19:(172,"Farm hands, general farms"),
    25:(171,"Technicians, except laboratory"),
    26:(171,"Draftsmen"),
    30:(170,"Accountants and auditors"),
    32:(174,"Welders and flame cutters"),
    33:(174,"Transportation occupations, not elsewhere classified"),
    36:(174,"Chauffeurs and drivers: bus, taxi, truck, and tractor"),
    38:(170,"Authors, editors, and reporters"),
}


def verify(db,archive):
    printed=db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),archive_location
        FROM source_records WHERE source_page=? AND box_number=? ORDER BY 1""",(PAGE,BOX)).fetchall()
    assert printed==[(r,v[0],"","","230/86/40/04") for r,v in ROWS.items()]
    assert db.execute("SELECT COUNT(*) FROM source_records WHERE box_number=?",(BOX,)).fetchone()==(len(ROWS),)
    linked=db.execute("""SELECT r.source_row_number,l.person_id FROM source_records r JOIN person_source_links l USING(source_record_id)
        WHERE r.source_page=? AND r.source_row_number IN (13,14,15,16,18,19,21,22)""",(PAGE,)).fetchall()
    assert len({x[1] for x in linked})==8
    ids,indexed=plan(db,PAGE,PAGE,True)
    selected={k:v["row"] for k,v in indexed.items() if v["row"] in ROWS}
    assert set(selected.values())==set(CARDS)|{7,28,37}
    assert all(indexed[k]["shared_identifier"]==(r==10) and indexed[k]["comparison_basis"]==
        ("seven_digit_zero_padded_lead" if r==37 else "exact_eight_digit") for k,r in selected.items())
    seen={}
    for x in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        r=selected.get((x.source_record_id,x.person_id))
        if r:
            assert r not in seen and x.alignment==("name_conflict" if r==10 else "name_agrees")
            if r==32:
                assert tuple(_tokens(x.army_name))==("SEGETI","STEVEN","F","JR")
            seen[r]=(x.entry_date_code,x.occupation_code,x.card_layout)
    assert seen==CARDS
    raw=db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,suffix,
        coalesce(serial_number_normalized,'') FROM source_records WHERE source_page=? AND box_number=? ORDER BY 1""",(PAGE,BOX)).fetchall()
    probes={}
    for off in (0,12,24):
        probes.update(scan_name_leads_bounded(archive,{str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
            for r,s,f,m,x,v in raw[off:off+12]}))
    assert not any(x.saturated for x in probes.values())
    assert {int(r):len(x.leads) for r,x in probes.items() if x.leads}==LITERAL


def old_bundles():
    return tuple(json.loads((ROOT/"research"/name).read_text(encoding="utf-8")) for name in (
        "evidence-page418-scott-seeman-review_batch-856_2026-10-16.json",
        "evidence-page418-seerley-seitelman-review_batch-857_2026-10-16.json"))


def bibliography(old):
    idx,army,tech,code=official()
    out=[dict(index_doc(idx,P,PAGE,5,BOX),locator="Printed p. 418, rows 5–38; Box 694 at 230/86/40/04"),
         dict(army,key=P+"army",locator="Box 694 protected-field and bounded literal comparisons; full identifiers withheld"),
         dict(tech,key=P+"tech",locator="PDF images 44–46; regular and reserve layouts and civilian occupation field")]
    for page in sorted({i for i,_ in CODES.values()}):
        labels=", ".join(dict.fromkeys(label for i,label in CODES.values() if i==page))
        out.append(dict(code,key=P+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",locator=f"PDF image {page}: {labels}"))
    previous={x["key"]:x for bundle in old for x in bundle["sources"]}
    paired={
        "washpost":"washpost-theodora-sedgwick-b856","clogg":"clogg-jay-seeley-b856","cairo":"elia-cairo-base-b856",
        "amherst":"amherst-dorothea-seelye-b856","tunein":"tune-in-segal-b857","soley":"soley-segal-b857",
        "hayashi":"hayashi-segawa-b857","fes-1941":"fes-seger-b857","segeti-roster":"ossog-segeti-b857",
    }
    for alias,key in paired.items():
        item=dict(previous[key],key=P+alias)
        if alias=="tunein":
            item.update(stable_url=item["stable_url"]+"#page=48",locator="Printed p. 41, PDF image 48; National Broadcasting sound engineers")
        if alias=="amherst":
            item.update(title="The Williams-Chambers-Seelye-Franck Papers (The Franck Papers)",
                        collection_name="The Williams-Chambers-Seelye-Franck Papers, MA.00313")
        out.append(item)
    out.extend([
        source(P+"key36","https://wiki.kkg.org/images/5/5e/THE_KEY_VOL_53_NO_4_DEC_1936.pdf#page=41",
            "The Key of Kappa Kappa Gamma",None,"Kappa Kappa Gamma","1936-12",
            "Vol. 53, no. 4, PDF image 41; Beta Beta, St. Lawrence University chapter roster",C),
        source(P+"key38","https://wiki.kkg.org/images/d/dd/THE_KEY_VOL_55_NO_2_APR_1938.pdf#page=109",
            "The Key of Kappa Kappa Gamma",None,"Kappa Kappa Gamma","1938-04",
            "Vol. 55, no. 2, PDF image 109; Beta Beta chapter report on student plays",C),
        source(P+"dartmouth","https://archive.dartmouthalumnimagazine.com/article/1940/2/1/1937",
            "1937 Class Notes",None,"Dartmouth Alumni Magazine","1940-02",
            "Correspondent’s report identifying Dorothea Seelye and both colleges; no dates or degrees given",C),
        source(P+"seerley-postwar","https://files.eric.ed.gov/fulltext/ED016411.pdf#page=104",
            "A Selected Bibliography",None,"ERIC digital copy",None,
            "PDF image 104, entry for work credited to Catherine C. Seerley; postwar namesake context only",C),
        source(P+"nbc47","https://www.worldradiohistory.com/Archive-Station-Albums/Networks/NBC-Chime-1947-1948.pdf#page=49",
            "NBC Chimes",None,"National Broadcasting Company; World Radio History digital archive","1947-08",
            "PDF image 49, staff suggestion-award note identifying Manuel Segal as a sound-effects technician; postwar context",C),
        source(P+"snelling","https://storage.googleapis.com/mnhs-finding-aids-public/library/findaids/01314/pdfa/01314-00024.pdf#page=22",
            "Military Intelligence Service Language School: Fort Snelling roster",None,"Minnesota Historical Society","1944–1945",
            "PDF image 22, staff roster; exact name used for later identity context; protected field not reproduced",A),
        source(P+"pacific","https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.022_%2302_Jan_12_1946.pdf#page=1",
            "Three WACs Teach GI Scholars at Fort Snelling",None,"Pacific Citizen","1946-01-12",
            "Printed p. 1, independent contemporary reference to Segawa's later Japanese-language teaching, not a prewar employment record",C),
        source(P+"landtag","https://www.landtag.sachsen-anhalt.de/fileadmin/Downloads/Broschueren/Broschuere_VERFOLGT.pdf#page=43",
            "Abgeordnete aus der Region des heutigen Sachsen-Anhalt, die Opfer der nationalsozialistischen Diktatur von 1933 bis 1945 in Deutschland wurden",None,"Landtag von Sachsen-Anhalt",None,
            "PDF image 43, Gerhart Seger: teaching at Kiel and the Berlin, Plauen and Dessau editorships; Reichstag dates",B),
        source(P+"dessau","https://gedenkkultur-dessau-rosslau.de/assets/files/biografie-seger-gerhart.pdf#page=1",
            "Gerhart Heinrich Seger","Helmut Hartmann","Gedenkkultur Dessau-Roßlau",None,
            "PDF image 1; transition from Plauen editorship to full-time peace association post, Dessau editorship and contemporary March 1933 title",B),
        source(P+"dessau-gazette","https://verwaltung.dessau-rosslau.de/fileadmin/Verwaltungsportal_Dessau-Rosslau/Stadt_Buerger/Amtsblatt_und_Bekanntmachungen/Amtsblaetter_PDF/Amtsblatt_2013/03-13.pdf#page=26",
            "Amtsblatt Dessau-Roßlau, March 2013",None,"City of Dessau-Roßlau","2013-03",
            "PDF image 26, notice on Gerhart Seger: 1923–28 German Peace Society and 1928–33 Dessau newspaper work",B),
        source(P+"fes-history","https://library.fes.de/fulltext/sozmit/einl-03.htm",
            "Sozialistische Mitteilungen – Einleitung, Kapitel 3",None,"Friedrich Ebert Foundation Library",None,
            "Biographical footnote 139: first documented editorial work in 1935/36 and editor-in-chief from 1936",B),
        source(P+"traussnig","https://dokumen.pub/die-psychokrieger-aus-camp-sharpe-sterreicher-als-kampfpropagandisten-der-us-armee-im-zweiten-weltkrieg-1nbsped-9783205210214-9783205210191.html",
            "Die Psychokrieger aus Camp Sharpe","Florian Traussnig","Böhlau, digitized book text","2020",
            "Printed pp. 308–309, §3.1.2 and notes 35–40: archival-based Austrian posts, wartime employment and 1942 newspaper writing",C),
        dict(source(P+"times-herald-loc","https://www.loc.gov/item/sn85040694/",
            "Times Herald (Washington D.C.) 1939–1954",None,"Library of Congress",None,
            "Newspaper title authority and dates; does not identify Seidler",A),archival_identifier="LCCN sn85040694"),
    ])
    return out


def organizations(db,old):
    out=[existing_org(db,P+"army",ARMY_ID)]
    for bundle,names in zip(old,({"bryn-mawr-b856"},{"nbc-b857","waac-third-center-b857","neue-volkszeitung-b857"}),strict=True):
        out.extend(x for x in bundle["organizations"] if x["key"] in names)
    for k,n,t,sector,city,region,country,note in (
        ("lawrence","St. Lawrence University","university","academia_and_research","Canton","New York","United States","Contemporary St. Lawrence chapter reports identify student activities; no payroll relationship is asserted."),
        ("kiel","Volkshochschule Kiel","adult education institution","academia_and_research","Kiel",None,"Germany","The Landtag biography names his adult-education lectures; no contractual terms inferred."),
        ("freiheit","Die Freiheit (Berlin)","historical newspaper","journalism_and_media","Berlin",None,"Germany","Berlin newspaper of the USPD named in the Landtag biography; not merged with other titles using Freiheit."),
        ("suedwest","Volkszeitung für Südwestsachsen","historical newspaper","journalism_and_media","Plauen",None,"Germany","The Plauen newspaper is distinct from the later Dessau and New York titles."),
        ("peace","Deutsche Friedensgesellschaft","peace organization","labor_nonprofit_and_religion",None,None,"Germany","Former full-time post in the historical association; no modern successor substitution."),
        ("anhalt","Volksblatt für Anhalt","historical newspaper","journalism_and_media","Dessau",None,"Germany","The official parliamentary history also calls it Anhaltisches Volksblatt; distinct from the New York title."),
        ("reichstag","German Reichstag (Weimar Republic)","historical federal legislature","federal_government","Berlin",None,"Germany","Historical elected body, not modern Bundestag or salaried private work."),
        ("times-herald","Washington Times-Herald (1939–1954)","historical newspaper","journalism_and_media","Washington","District of Columbia","United States","LCCN sn85040694; distinguish from the predecessor papers and the later combined Washington Post title."),
    ):
        org=dict(key=P+k,canonical_name=n,historical_name=n,organization_type=t,sector=sector,city=city,state_or_region=region,country=country,
                 normalization_notes=note)
        if k=="anhalt":
            org["aliases"]=["Anhaltisches Volksblatt"]
        if k=="times-herald":
            org["historical_name"]="Times Herald"
            org["aliases"]=["Washington Times Herald"]
        out.append(org)
    return out


def roles(row):
    if row==22:
        return [result("lawrence","St. Lawrence University","Student; directed a campus play","student","high",C,
            "Documented as a chapter member in December 1936 and in campus theatre in January 1938",EARLY,
            "The contemporary St. Lawrence chapter roster names Dorothea Seelye. A later chapter report identifies her as a director of a student play.",
            "Dartmouth class notes report education at both institutions but are not a transcript; a conferral year and exact degree sequence are withheld.",
            ("key36","key38"),("dartmouth","amherst"),location=("Canton","New York","United States"))]
    if row==31:
        return [
            result("kiel","Volkshochschule in Kiel","Lecturer","professional_affiliation","high",B,
                "Listed in 1920–1921; precise teaching dates and payment status not established",EARLY,
                "The Landtag biography puts Seger in a teaching role at the adult education school.", "An institutional affiliation, not a dated payroll appointment.",
                ("landtag","dessau"),start="1920",end="1921",location=("Kiel",None,"Germany")),
            result("freiheit","Die Freiheit","Editor","employment","high",B,
                "Documented in 1921, before the 1922 change of newspaper",EARLY,
                "The Landtag and Dessau histories identify Seger as editor of the Berlin paper in 1921.",
                "A named early newspaper, not the similarly titled later papers.",("landtag","dessau"),start="1921",field="named",location=("Berlin",None,"Germany")),
            result("suedwest","Volkszeitung für Südwestsachsen","Editor","employment","high",B,
                "Entered the Plauen editorial post in 1922; the Dessau history places his departure the following year",EARLY,
                "The two institutional histories identify the named Plauen editorship.",
                "No exact hire or departure date is stated. This is distinct from Dessau.",("landtag","dessau"),start="1922",end="1923",field="named",location=("Plauen",None,"Germany")),
            result("peace","Deutsche Friedensgesellschaft","General secretary","employment","high",B,
                "Full-time role dated 1923–1928 in the municipal account",EARLY,
                "The Dessau biography describes a full-time office; the city's gazette dates it 1923 to 1928.",
                "The peace society role preceded the distinct Dessau editorship.",("dessau","dessau-gazette"),
                start="1923",end="1928",field="named",location=(None,None,"Germany")),
            result("anhalt","Volksblatt für Anhalt","Editor, later identified as editor-in-chief","employment","high",B,
                "Editor from 1928; still identified as editor-in-chief in March 1933",EARLY,
                "The Landtag dates entry to 1928; Dessau records identify the chief editorship by March 1933.",
                "The sources use two variants of the title. The March 1933 identification does not establish an exact departure or promotion date.",("landtag","dessau","dessau-gazette"),
                start="1928",field="named",location=("Dessau",None,"Germany")),
            result("reichstag","Reichstag","Elected representative","government_assignment","high",B,
                "Parliamentary term documented 1930–1933",EARLY,
                "The official Landtag biography identifies Seger as a Reichstag deputy from 1930 to 1933.",
                "An elected office distinct from newspaper employment; the overlaps do not prove employment dates.",("landtag",),("dessau",),
                start="1930",end="1933",location=("Berlin",None,"Germany")),
        ]
    if row not in CODES:
        return []
    raw,_,layout=CARDS[row]
    day=historical_entry_date(raw)
    basis=EARLY if day<"1942-06-13" else OPEN
    context={25:("tunein",),32:("segeti-roster",),38:("traussnig",)}.get(row,())
    sequence={
        25:"Regular Army intake followed the May 1943 NBC evidence; neither dates his departure or first OSS posting.",
        38:"The biography separately dates later OSS assignment in November 1943. The Army record is an intake date, not a first unit transfer.",
    }.get(row,"Reserve entry is not an active-duty date or posting." if layout==RES else "Intake does not establish the first posting or OSS reporting date.")
    if row==38:
        basis=EARLY
    event="Enlisted Reserve Corps entry" if layout==RES else "Army intake"
    page,label=CODES[row]
    out=[result("army","U.S. Army",event+"; first posting not established","military_assignment","high",A,
        "Army record gives the date of this entry only",basis,f"The matching protected Army card dates {event} to {day}.",
        sequence,("army","tech"),context,start=day),
        result(None,None,label,"unknown","medium",A,"Civilian category recorded at Army intake",basis,
        f"The exact-field card records this civilian group: {label}.",
        "The broad group does not identify an exact job title, employer, or last civilian job.",("army",f"code{page}"))]
    if row==38:
        out.extend([
            result("times-herald","Washington Times Herald","Newspaper writer","professional_affiliation","high",C,
                "Reported writing during 1942; exact appointment, payment and departure not established",EARLY,
                "The archive-based biography places Seidler writing for the Washington Times Herald during part of 1942.",
                "This is a dated writing affiliation. The source does not distinguish a staff appointment from contributions, or prove the final civilian job.",
                ("traussnig",),("times-herald-loc",),location=("Washington","District of Columbia","United States")),
            result(None,"University in Vienna; institutional name not given","Law student and doctoral graduate","student","medium",C,
                "Completed law studies in Vienna before departure from Austria; degree date not stated",EARLY,
                "The biography describes Seidler's law studies in Vienna and completion of a doctorate.",
                "No named faculty or signed matriculation is supplied; this is education, not employment.",("traussnig",),location=("Vienna",None,"Austria")),
        ])
    return out


def refine(out,old):
    revisions={
        "dorothea-seelye-bryn-mawr-b856":(0,dict(role_title="Student; precise degree history under review",
            date_precision="Bryn Mawr affiliation attested; degree sequence and conferral date not established",
            research_notes=DOROTHEA)),
        "manuel-segal-nbc-b857":(1,dict(end_date=None,date_precision="Documented in May 1943; date of hire and departure not established",
            research_notes=MANUEL,employer_name_status="named")),
        "fumiko-segawa-waac-b857":(1,dict(research_notes=FUMIKO)),
        "gerhart-seger-neue-volkszeitung-b857":(1,dict(role_title="Editor, subsequently editor-in-chief",
            date_precision="Editorial work from 1935/36; editor-in-chief from 1936 in the scholarly notes; confirmed in a February 1941 source",
            research_notes="The date of first appointment or departure is not confirmed by a payroll record. The 1941 source confirms the New York work but does not date the first OSS appointment.",
            employer_name_status="named")),
    }
    for key,(i,changes) in revisions.items():
        row,=(x for x in old[i]["affiliations"] if x["key"]==key)
        out["affiliations"].append(dict(row,**changes))
    claims={
        "dorothea-seelye-bryn-mawr-other-b856":(0,dict(claim_text="Dorothea C. Seelye attended Bryn Mawr College.",
            evidence_paraphrase="The institutional biography and 1940 alumni note associate her with Bryn Mawr. Contemporary student records separately place her at St. Lawrence.",
            temporal_assessment=DOROTHEA,sources=[dict(source_key=P+k) for k in ("amherst","dartmouth")]+[dict(source_key=P+"key38",support_type="context_only")])),
        "manuel-segal-nbc-last-civilian-b857":(1,dict(temporal_assessment=MANUEL+" May to August 1943 bounds the documented civilian-to-Army sequence, not an exact employment end date.",
            sources=[dict(source_key=P+k) for k in ("tunein","soley")]+[dict(source_key=P+k,support_type="context_only") for k in ("army","nbc47")])),
        "fumiko-segawa-waac-immediate-b857":(1,dict(match_notes=FUMIKO,sources=[dict(source_key=P+"hayashi")]+[
            dict(source_key=P+k,support_type="context_only") for k in ("snelling","pacific")])),
        "gerhart-seger-neue-volkszeitung-other-b857":(1,dict(claim_text="Gerhart Seger worked as editor and then editor-in-chief of the Neue Volkszeitung in New York.",
            evidence_paraphrase="The foundation history dates editorial work to 1935/36 and chief editorship from 1936; the contemporary February 1941 source independently names him as editor.",
            temporal_assessment="Documented prewar work; the 1941 mention does not date his last employer or first OSS appointment.",
            sources=[dict(source_key=P+k) for k in ("fes-1941","fes-history")])),
    }
    for key,(i,changes) in claims.items():
        row,=(x for x in old[i]["claims"] if x["key"]==key)
        out["claims"].append(dict(row,**changes))


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    old=old_bundles()
    cases={r:(n,BOX,prior,count,i,status,["Gerhart Heinrich Seger"] if r==31 else None,assessment,
        f"Box {BOX}: {follow}",("army",*refs),roles(r))
        for r,(n,prior,count,i,status,refs,assessment,follow) in ROWS.items()}
    b=assemble(db,started,completed,bibliography(old),organizations(db,old),cases,
        prefix=P,reviewer="Before OSS: Box 694 documentary review",page=PAGE,access_date=DATE)
    for s in b["sources"]:
        if s["key"].removeprefix(P) in {"clogg","cairo","soley","hayashi","segeti-roster"}:
            s["access_date"]="2026-10-16"
    for row,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,identity,_,_,assessment,_=ROWS[row]
        a.update(query_variant_type="box694_documentary_review",
            query_text=f"{name}: printed filing, relevant full or padded Army fields, bounded literal names and named institutional records.",
            rejection_reasons=assessment,
            candidate_sources_rejected=int(identity in {U,AMB,X} or LITERAL.get(row,0)>1))
        prior,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if prior:
            u["archival_review_priority"]=prior
    refine(b,old)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+key,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
