"""Audit Box 805 and distinguish a reported job from an established pre-OSS chronology."""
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
from scripts.generate_batch1524_box788_closeout import CON, CON_STATUS, F, Q, coded, row
from scripts.generate_batch1536_box800_closeout import existing_from
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOCATION, DATE, P = 805, "230/86/42/05", "2026-12-07", "b1541-box805-"
OUT = ROOT / f"research/evidence-box805-closeout_batch-1541_{DATE}.json"
OLD = ("evidence-page483-george-vetlesen-to-peter-viezbicke-jr-review_batch-985_2026-10-30.json",
       "evidence-page483-joseph-viggiani-to-edward-virant-review_batch-986_2026-10-30.json",
       "evidence-page484-domonic-virdo-to-floyd-tomas-vlasic-review_batch-987_2026-10-30.json")
EMP, EARLIER = "verified_employer_found", "documented_prewar_employer_found"
YALE = ("The uncommon name and middle initial support the Alexander Orr Vietor candidate. Yale's finding aid names "
        "Cox & Stevens for 1937–40 and dates the Yale gallery appointment to 1941 and curatorship to 1943. The "
        "American Antiquarian Society gives 1940 and 1944, respectively. Neither links the map curator to OSS. "
        "The Yale work remains qualified, with the timing relative to OSS unestablished.")
THOMAS = ("Princeton explicitly links Thomas Frederick Vietor Jr. to OSS and reports joining Ruthrauff & Ryan after "
          "the war. Two period trade reports name Tom Vietor with the agency in 1944 and as having been replaced "
          "by spring 1945. The wartime trade name does not give a full identity or an OSS accession. The "
          "February 1945 Army name observation is not a protected match. The start date and pre-OSS relation "
          "remain disputed; a program credit does not establish employment by a network.")
PETER = ("The protected Army entry records sales clerks in December 1942. The spring 1940 amateur radio directory "
         "names Peter P. Viezbicke without the suffix. Keep the radio entry a qualified activity, not a payroll record. "
         "The dated start at the National Bureau of Standards in June 1946 is post-OSS.")
VIGNERAS = ("Hugh M. Cole's official Army introduction names Marcel Vigneras as Smith College faculty before "
            "World War II and identifies French Army service followed by a 1943 secondment to OSS. It reports a "
            "doctoral degree at Western Reserve University. Neither the Smith appointment dates nor the exact "
            "last civilian job before active service is stated.")
VILM = ("A July 1944 newspaper names Elizabeth E. Vilm as a WAC second lieutenant and gives her former Crater "
        "Lake clerk appointment. The National Park Service dates her clerk-typist work from June 1941 to WAC "
        "entry in February 1943. An earlier Forest Service roster independently lists an exact-name clerk "
        "in the same region. It does not establish uninterrupted employment or any date of transfer to OSS.")
VINGERS = ("The protected Army card agrees with Harold O. Vingers, recording a sales category in April 1941. "
           "The La Crosse Public Library biographical file identifies earlier Stukins driving and subsequent Kraft "
           "Cheese sales before Army service. These employers are supported by the library account, not by the "
           "Army occupation code; the precise job and transfer dates remain unstated.")
VINIK = ("The protected June 1941 Army entry records general office clerks. A postwar trade notice lists a "
         "same-name former soldier with stage and promotion experience, not the radio announcer whose separate "
         "listing names KVEC and KRIC. No wartime bridge or unambiguous named pre-Army employer was found.")
VIRDO = ("The immutable index uses Domonic Virdo. A nonshared Army field matches, but the Army card names "
         "Dominic G. Virdo, with no literal name hit under Domonic. Treat the machine-shop category as a "
         "qualified possibility, not a verified match or an employer; no merge or index change.")
VISINI = ("The 1944 OSS survey names Cpl. Anthony Visini. An Army card agrees with the separate Antonio "
          "Visini filing and records electricians. Neither source supplies a signed cross-reference; preserve both "
          "profiles and keep the possible duplicate visible.")

ROWS = {
    (483,20):row("Alexander O Vietor",YALE,"Find signed OSS and Yale appointment records; retain conflicting year accounts.",prior=Q,old=EARLIER),
    (483,21):row("Thomas F Vietor Jr.",THOMAS,"Find signed OSS and Army start dates and the Ruthrauff & Ryan personnel record.",prior=H,status=CON_STATUS),
    (483,22):row("Erik E Vieux","Initialized, expanded and French surname searches did not independently link this filing to dated earlier work.","Look for the signed full name and an independently dated prewar appointment."),
    (483,23):coded("Peter P Viezbicke Jr.",PETER,"Find a dated civilian employer statement and distinguish amateur radio from paid work."),
    (483,24):coded("Joseph P Viggiani","The August 1941 protected card reports unskilled textile manufacture. Similar Viggiani and Viggiano service results do not name his mill.","Find the signed work history and first assignment."),
    (483,25):row("Joseph L Vigilante","The protected field missed. The similar indexed Joseph L Vicilante entry and other Vigilante results do not independently identify this person.","Compare signed forms, spelling and earlier employer in the separate files.",status=ID),
    (483,26):row("Marcel Vigneras",VIGNERAS,"Seek Smith appointment catalogs and original French Army and OSS dates.",prior=H,old=EMP),
    (483,27):row("Edward Vignone","Similar Vignone newspaper entries lack corroborating wartime identifiers and a dated earlier job.","Confirm the signed middle name and dated work."),
    (483,28):coded("Nick F Vigorito","The October 1942 protected card records semiskilled work manufacturing paper goods; it does not name a plant or employer.","Use a signed job statement or contemporary plant directory to identify the employer."),
    (483,29):coded("Joseph L Vigue","The October 1942 protected card records hotel and restaurant managers, without naming an establishment.","Find the actual establishment and active-duty dates."),
    (483,30):row("Gilberto M Vilante","Expanded Vilante and Villante searches do not connect this name to a signed wartime file or dated job.","Obtain a corroborating identity and any translated prewar employment document."),
    (483,31):row("William H Vilas","The initialized name also appears in political and family histories; no wartime bridge permits using another generation's career.","Confirm birth cohort and signed military or civilian role."),
    (483,32):row("Joe S Villareal","The October 1940 protected card agrees in name, but its civilian code is unspecified. Villarreal and other same-name leads are not sufficient.","Find the signed civilian work history and verify the spelling variants.",prior=H),
    (483,33):row("Andre L Villere","The official OSS awards record confirms the name and Pfc grade. A later directory lists an Andre L. Villere Jr.; it does not establish the indexed man's prewar job.","Look for a signed service history and contemporary employment before using any architecture lead.",prior=F),
    (483,34):row("Elizabeth E Vilm",VILM,"Obtain earlier Forest Service appointment orders and record the exact wartime transfer, if any.",prior=H,old=EMP),
    (483,35):row("Irving Vincent","A July 1942 reserve name observation is not independently tied to the unnumbered OSS filing. An actor namesake and other initialized names are not adequate.","Require further identifiers before assigning Reserve service or a job.",status=ID),
    (483,36):row("Stephen P Vinciguerra","Cornell records a 1940 degree, 1942 law degree and a lieutenant with the exact name in London in 1944. The later graduate-student directory and court record do not identify a prewar law employer or the indexed captain directly.","Find a wartime order with full name and accession sequence.",prior=Q),
    (483,37):row("Sterling N Vines","Exact and initial-variant searches did not establish a link to a dated role; Stanley Vines is a different given name.","Find original signature and prewar records before using variants."),
    (483,38):row("Noel E Vinette","A January 1944 protected entry agrees in name, but civilian status is unspecified. An exact-name later biographical lead does not establish a prewar employer.","Seek original education, employment and pre-OSS duty details.",prior=H),
    (483,39):row("Harold O Vingers",VINGERS,"Verify the 1940 employer and transition with original interviews or shop records and obtain service orders.",prior=H,old=EMP),
    (483,40):coded("Jack Vinik",VINIK,"Link the exact trade-list figure to service before assigning earlier performing or promotion work."),
    (483,41):row("Igor Vinner","The padded comparison missed. Viner and Wiener variants and modern surnames in translation do not identify a usable wartime match.","Inspect original for spelling, service context and country before assigning a work history.",status=ID),
    (483,42):coded("Paul Vinski","The protected February 1942 card reports machinists; it does not name a machine shop or establish Vinsky and Winski as this man's aliases.","Verify the signed identity and civilian workshop."),
    (483,43):row("Hal D Vinson","The protected field missed. One unlinked December 1942 Reserve name observation does not prove active-duty service, an affiliation, or employment.","Verify original record and require an independent name bridge.",status=ID),
    (483,44):row("John H Vinson","The padded field missed, and there are three dated literal Army observations. They do not establish any one named employer or earlier duty for this filing.","Require signed original identifiers and dated work evidence.",status=ID),
    (483,45):row("Joseph E Viola","The protected June 1946 card does not establish a pre-OSS role. The separate 1942 name observation does not match the printed protected field; no earlier card is adopted.","Seek signed wartime and earlier employment records.",prior=H,status=ID),
    (483,46):coded("Edward J Virant","The April 1943 protected record gives an unskilled metals production category. Edward C. and other initialized Virants are not joined to it.","Find the actual worksite and pre-OSS assignment."),
    (484,1):row("Domonic Virdo",VIRDO,"Compare the original OSS jacket to the Army form and find a signed pre-service job statement.",prior=H,old=OCC,identity=Q,status=ID),
    (484,2):row("Robert Viret","The index notes French. Exact-name and French archive searches did not yield a signed bridge to a dated earlier role.","Match the signed name and French wartime assignment before publishing a work history."),
    (484,3):row("Russell E Virgils","A September 1942 Reserve name observation and a later Army burial listing do not connect the indexed file to a pre-OSS employer or date the move to active duty.","Check the original signed record and contemporaneous employer.",status=ID),
    (484,4):row("Anthony Visini",VISINI,"Check both jackets for a signed cross-reference and release or accession papers.",prior=Q,status=ID),
    (484,5):coded("Antonio Visini",VISINI,"Find a named electrical employer and keep the Anthony filing separate."),
    (484,6):row("C R Vislocky","Initials and spelling alone could not identify a dated job. Later newspaper namesakes do not establish a match.","Recover full given names and two independent identity clues."),
    (484,7):row("Theodore Visser","The protected field missed and a same-name April 1943 intake observation lacks a signed bridge.","Inspect the original record and independent identifiers before using a civilian occupation.",status=ID),
    (484,8):row("William G Visser","The printed rank is Sgt and the clipped note is Netherla. Neither gives a branch or identity bridge to the several Visser wartime candidates.","Seek signed service in Dutch and U.S. files, retaining the clipped printed notation."),
}
PINS = {(p,r):(match,date,code,ENTRY) for p,r,match,date,code in (
    (483,23,"name_agrees","1942-12-23","170"),(483,24,"name_agrees","1941-08-23","819"),
    (483,28,"name_agrees","1942-10-21","642"),(483,29,"name_agrees","1942-10-13","071"),
    (483,32,"name_agrees","1940-10-30","999"),(483,38,"name_agrees","1944-01-18","992"),
    (483,39,"name_agrees","1941-04-14","175"),(483,40,"name_agrees","1941-06-26","105"),
    (483,42,"name_agrees","1942-02-22","475"),(483,45,"name_agrees","1946-06-14","345"),
    (483,46,"name_agrees","1943-04-03","892"),(484,1,"name_conflict","1942-08-20","678"),
    (484,5,"name_agrees","1943-08-06","497"),
)}
LITERALS = {**{(483,r):1 for r in (21,23,24,28,29,32,34,35,38,39,40,42,43,46)},
            (483,44):3,(483,45):2, (484,3):1,(484,5):1,(484,7):1}
PADDED = frozenset({(483,41),(483,44)})
MISSES = frozenset({(483,25),(483,33),(483,43),(484,7)})
FIELDS = {(483,26):("","French"),(483,33):("Pfc",""),(483,36):("Capt",""),
          (484,2):("","French"),(484,8):("Sgt","Netherla")}


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    old = [load_old(f) for f in OLD]
    idx, army, tech, codes = official()
    docs = [dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=483",
                 archival_identifier="RG 226, Entry A1-224, Box 805",
                 locator="Printed p. 483 rows 20–46 and p. 484 rows 1–8; protected fields withheld."),
            dict(army,key=P+"army",locator="Box 805 private field comparison and bounded exact-name observations."),
            dict(tech,key=P+"tech",locator="Army record dates describe Army events, not civilian job dates."),
            dict(codes,key=P+"codes",locator="Civilian occupation categories from Army entries, not named employers.")]
    for k,key in {
        "yale":"yale-alexander-vietor-b985","princeton":"princeton-thomas-vietor-b985",
        "oregon":"medford-mail-tribune-vilm-b986","cornell44":"cornell-alumni-news-1944-vinciguerra-b986",
        "cornell93":"cornell-alumni-news-1993-vinciguerra-b986","vingers":"lacrosse-library-vingers-b986",
        "villere":"nara-x2-villere-b986","anthony":"hoover-visini-b987",
    }.items():
        docs.append(dict(prior_item(old,"sources",key),key=P+k))
    for k,url,title,creator,repo,date,locator,quality in (
        ("aas","https://www.americanantiquarian.org/proceedings/44517661.pdf#page=1","Alexander Orr Vietor",
         "John B. Hench","American Antiquarian Society","1981","Proceedings vol. 91 part 1 pp. 24–25; independent Yale chronology.",B),
        ("broadcast44","https://device.report/m/393dca7ec6d13821a237f067f73d550a30fc6e56399c6325564e5878fca53747.pdf#page=116",
         "Ruthrauff & Ryan Opens Video Talent Auditions",None,"Broadcasting","1944-08-28",
         "Print p. 112: names Tom Vietor as a program director assisting the agency auditions.",C),
        ("televiser45","https://www.worldradiohistory.com/Archive-Televiser/Televiser-1945-Spring.pdf#page=46",
         "Television Newsreel",None,"Televiser","1945","Spring issue, printed p. 44: reports that Tom Vietor was replaced at Ruthrauff and Ryan.",C),
        ("radiocredits","https://www.worldradiohistory.com/BOOKSHELF-ARH/History/The-Big-Broadcast-1920-1950-Buxton-%26-Owen-1972-.pdf#page=37",
         "The Big Broadcast: 1920–1950","Frank Buxton and Bill Owen","Viking Press","1972",
         "Aunt Jenny listing: credits Thomas F. Vietor, Jr. but gives no individual dates or employer contract.",C),
        ("radio40","https://leehite.org/callbooks/Spring_1940_Radio_Amateur_Callbook.pdf#page=190",
         "Radio Amateur Call Book Magazine",None,"Radio Amateur Call Book Magazine","1940",
         "Spring issue, printed p. 182: initialized amateur radio listing; no suffix or employment data needed.",C),
        ("standards","https://www.worldradiohistory.com/Archive-All-BC-Engineering/BE/60s/BE-1968-04.pdf#page=70",
         "Government: Peter P. Viezbicke, Jr.",None,"Broadcast Engineering","1968-04",
         "Printed p. 68: dates entry into the National Bureau of Standards to June 1946.",C),
        ("official-vigneras","https://ibiblio.net/hyperwar/USA/USA-SS-French/index.html","Rearming the French: Introductory Note",
         "Hugh M. Cole","U.S. Army historical series, HyperWar transcription","1957",
         "Introductory Note: prewar Smith College faculty, Western Reserve degree and 1943 French Army secondment to OSS.",A),
        ("shd","https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2020-01/SHDGR_REP_8YE_O-Z.pdf#page=423",
         "Sous-série GR 8 YE: dossiers individuels d’officiers",None,"Service historique de la Défense",None,
         "GR 8YE 59304: Marcel Jean Vigneras, lieutenant d’infanterie. Catalog lead only; underlying file not reviewed.",A),
        ("nps-women","https://www.nps.gov/articles/000/substitute-rangers.htm","Substitute Rangers",None,
         "National Park Service",None,"Betty E. Vilm paragraph: clerk-typist from June 1941, WAC entry in February 1943.",B),
        ("forest","https://foresthistory.org/wp-content/uploads/2017/01/HISTORY-OF-THE-ROGUE-RIVER-NATIONAL-FORESTvol2.pdf",
         "History of the Rogue River National Forest, volume II",None,"Forest History Society",None,
         "1939 and 1941 Personnel sections: lists Elizabeth E. Vilm among clerks; 1941 listing says until June 14.",B),
        ("vinik","https://www.worldradiohistory.com/Archive-All-Music/Billboard/40s/1946/BB-1946-04-13.pdf#page=84",
         "The Billboard: veterans’ employment listings",None,"The Billboard","1946-04-13",
         "PDF image 84, Jack Vinik listing, separate from the neighboring radio announcer; contact details not retained.",C),
    ):
        docs.append(source(P+k,url,title,creator,repo,date,locator,quality))
    old_orgs=("cox-stevens-b985","yale-university-b985","princeton-university-b985","smith-college-b986","french-army-b986",
              "national-park-service-b986","womens-army-corps-b986","cornell-university-b986","stukins-distributing-b986","kraft-cheese-b986")
    orgs=[existing_from(db,old,k) for k in old_orgs]
    orgs += [existing_org(db,P+k,oid) for k,oid in (
        ("western-reserve","f15da6d6-8f21-5bb7-a6be-bbb70d1ec712"),("forest-service","de8e210c-cf35-5bfa-84eb-f99f40ba0aeb"))]
    refs={(483,20):("yale","aas"),(483,21):("princeton","broadcast44","televiser45","radiocredits"),(483,23):("radio40","standards"),
          (483,26):("official-vigneras","shd"),(483,33):("villere",),(483,34):("oregon","nps-women","forest"),
          (483,36):("cornell44","cornell93"),(483,39):("vingers",),(483,40):("vinik",),(484,4):("anthony",),(484,5):("anthony",)}
    additions={
        (483,23):[result(None,None,"Amateur radio licensee (qualified match)","professional_affiliation","medium",C,
                         "Spring 1940 directory; no employment stated.",EARLY,
                         "The spring 1940 call book lists Peter P. Viezbicke as an amateur radio licensee.",
                         "The listing omits the suffix. This is a technical activity, not an employer or a dated job.",("radio40",),("standards",))],
        (483,26):[result("western-reserve","Western Reserve University","Doctoral student","student","high",A,
                         "Degree reported in the official Army account; year unstated.",OPEN,
                         "Hugh M. Cole records Vigneras’s Ph.D. from Western Reserve University.",
                         "The source establishes education, not employment; verify degree year separately.",("official-vigneras",))],
        (483,34):[result("forest-service","Rogue River National Forest","Clerk","employment","high",B,
                         "Listed in 1939 and in 1941 until June 14; precise start and any intervening gap unknown.",EARLY,
                         "The Rogue River National Forest history lists Elizabeth E. Vilm as a clerk and records the end of that listing in June 1941.",
                         "The distinctive name, regional setting and same-month Crater Lake appointment support the earlier role, not uninterrupted employment.",
                         ("forest","nps-women"),("oregon",),end="1941-06-14",location=(None,"Oregon","United States"),field="named")],
    }
    scope=set(PINS)|set(LITERALS)|PADDED|MISSES
    batch=None
    for page in (483,484):
        cases={r:(v[0],BOX,v[2],1,v[3],v[4],["Betty E. Vilm"] if (pg,r)==(483,34) else None,v[5],v[6],
                  (("army","tech","codes") if (pg,r) in scope else ())+refs.get((pg,r),()),additions.get((pg,r),[]))
               for (pg,r),v in ROWS.items() if pg==page}
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                      reviewer="Before OSS: Box 805 employment, wartime bridge and source conflict review")
        if batch is None:
            batch=part
        else:
            for k in ("affiliations","claims","person_updates","research_attempts"):
                batch[k].extend(part[k])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def sources(*support,context=()):
        return [dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context]

    def revise(key,statement,match,timing,support,context=(),**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=match,match_notes=match,temporal_assessment=timing,
              sources=sources(*support,context=context),**fields)

    for page,r,stem,bnum,old_row,date,cat in (
        (483,23,"peter-p-viezbicke-jr",985,23,"1942-12-23","sales clerks"),
        (483,24,"joseph-p-viggiani",986,1,"1941-08-23","unskilled textile manufacturing"),
        (483,28,"nick-f-vigorito",986,5,"1942-10-21","semiskilled paper-goods manufacturing"),
        (483,29,"joseph-l-vigue",986,6,"1942-10-13","hotel and restaurant managers"),
        (483,39,"harold-o-vingers",986,16,"1941-04-14","salespersons"),
        (483,40,"jack-vinik",986,17,"1941-06-26","general office clerks"),
        (483,42,"paul-vinski",986,19,"1942-02-22","machinists"),
        (483,46,"edward-j-virant",986,23,"1943-04-03","unskilled production of ferrous and nonferrous metals"),
        (484,1,"domonic-virdo",987,1,"1942-08-20","machine-shop and related occupations"),
        (484,5,"antonio-visini",987,5,"1943-08-06","electricians"),
    ):
        note=ROWS[(page,r)][5]
        tip="The date refers to an Army card, not a confirmed workplace, work interval or OSS transfer."
        is_virdo=(page,r)==(484,1)
        key=f"{stem}-{'occupation' if bnum==985 else 'army-category'}-b{bnum}-row{old_row}"
        amend("affiliations",key,start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,relationship_type="unknown",
              employer_name_status=None,date_precision=tip,research_notes=note,identity_confidence=Q if is_virdo else H)
        revise(f"occupation-{stem}-b{bnum}-row{old_row}",
               (f"The differently spelled Army candidate dated {date} records {cat}." if is_virdo else
                f"The Army observation dated {date} records the civilian category: {cat}."),
               note,tip,("army","codes"),("tech",))
        revise(f"identity-{stem}-army-b{bnum}-row{old_row}",note,note,tip,("index","army"),("tech",),
               **(dict(claim_confidence="medium",publication_status="publish_qualified") if is_virdo else {}))

    amend("affiliations","alexander-vietor-yale-b985",start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
          date_precision="Gallery appointment reported as 1940 or 1941, and later curatorship as 1943 or 1944.",research_notes=YALE)
    revise("other-pre-oss-alexander-vietor-yale-b985",
           "Yale and the American Antiquarian Society both document work at Yale, but give different appointment years.",
           YALE,"The timeline relative to OSS service has not been established.",("yale","aas"))
    revise("identity-alexander-orr-vietor-b985",YALE,YALE,"Neither institutional source reports OSS service.",("index","yale","aas"))
    revise("identity-thomas-f-vietor-jr-b985","Princeton identifies the exact full name, Class of 1938, and wartime OSS service.",
           THOMAS,"The memorial documents identity and career but its advertising start conflicts with short-name contemporary notices.",
           ("index","princeton"),("broadcast44","televiser45","radiocredits"))
    amend("affiliations","marcel-vigneras-smith-b986",last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,research_notes=VIGNERAS)
    revise("last-civilian-marcel-vigneras-smith-b986","The Army's introduction records Vigneras as a Smith College faculty member before World War II.",
           VIGNERAS,"The exact appointment dates and whether Smith was his final civilian employer are unstated.",
           ("official-vigneras",),claim_type="other_pre_oss_affiliation")
    amend("affiliations","marcel-vigneras-french-army-b986",
          date_precision="French Army service in World War II; seconded to OSS in 1943; exact dates unstated.",research_notes=VIGNERAS)
    revise("immediate-marcel-vigneras-french-army-b986","The Army history reports French Army service and a 1943 secondment to OSS.",
           VIGNERAS,"Directly reported military sequence, not a civilian job or an exact transfer day.",("official-vigneras",),("shd",))
    amend("affiliations","elizabeth-vilm-nps-b986",start_date="1941-06",end_date="1943-02",
          date_precision="Month precision from the National Park Service history; not OSS accession dates.",research_notes=VILM)
    revise("last-civilian-elizabeth-vilm-nps-b986",
           "NPS records that Vilm worked at Crater Lake as a clerk-typist from June 1941 until leaving for WAC service in February 1943.",
           VILM,"Explicitly before WAC; not necessarily immediately before OSS.",("oregon","nps-women"),("forest",))
    amend("affiliations","elizabeth-vilm-wac-b986",start_date=None,end_date=None,
          date_precision="WAC entry reported February 1943; documented as a second lieutenant by July 1944.",research_notes=VILM)
    revise("identity-elizabeth-vilm-b986",VILM,VILM,"Sources identify her during and before WAC service; the OSS effective date is unstated.",
           ("index","oregon","nps-women"),("forest",))
    revise("identity-anthony-visini-hoover-b987",VISINI,VISINI,
           "The survey establishes an OSS-period reference, not a documented prior employer.",("index","anthony"),("army",))
    for pos,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[pos]
        if status in {ARCHIVE,ID,CON_STATUS}:
            u["archival_review_priority"]="high"
        a.update(key=f"{P}attempt-{pos[0]}-{pos[1]}",query_variant_type="box805_documentary_review",
                 query_text=f'"{name}": Box 805 p. {pos[0]}/{pos[1]}; exact-name OSS, variant, dated job and pre-service checks.',
                 rejection_reasons=note,candidate_sources_rejected=int(status in {ID,CON_STATUS} or pos in {(483,27),(483,31),(483,40)}))
        if pos==(483,21):
            for suffix,statement,support,context in (
                ("wartime","Contemporary trade papers name Tom Vietor with Ruthrauff & Ryan in 1944 and report his replacement in spring 1945.",
                 ("broadcast44","televiser45"),("princeton","radiocredits")),
                ("postwar","Princeton’s memorial dates Thomas Frederick Vietor Jr.’s start at Ruthrauff & Ryan to after the war.",
                 ("princeton",),("broadcast44","televiser45")),
            ):
                batch["claims"].append(dict(key=P+"ruthrauff-"+suffix,person_id=u["person_id"],claim_type="other_pre_oss_affiliation",
                    claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=THOMAS,match_notes=THOMAS,
                    temporal_assessment="The contradictory reports do not establish a verified pre-OSS employment sequence.",
                    source_quality=C if suffix=="wartime" else B,claim_confidence="conflicting",publication_status="conflicting",
                    sources=sources(*support,context=context)))
    verify_cohort(db,archive,box=BOX,location=LOCATION,
                  printed={pos:PrintedRow(v[0],v[1],*FIELDS.get(pos,("",""))) for pos,v in ROWS.items()},
                  pinned=PINS,literal=LITERALS,exact_misses=MISSES,padded_misses=PADDED,
                  spelling_checks={(484,1):("VIRDO","DOMINIC","G")})
    EvidenceBundle.model_validate(batch)
    return batch


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-archive",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    cli.add_argument("--output",type=Path,default=OUT)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
