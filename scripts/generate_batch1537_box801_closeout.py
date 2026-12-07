"""Reconcile Box 801 against the index, protected Army comparisons and dated primary documents."""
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
from scripts.generate_batch1276_box527_recheck import ARCHIVE
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, Q, coded, row
from scripts.generate_batch1536_box800_closeout import existing_from
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, DATE, PAGE, LOCATION, P = 801, "2026-12-07", 481, "230/86/42/05", "b1537-box801-"
OUT = ROOT / f"research/evidence-box801-closeout_batch-1537_{DATE}.json"
EMPLOYER, PREWAR = "verified_employer_found", "documented_prewar_employer_found"
EXPLICIT = "explicit_immediate"
OLD = ["evidence-page481-spyridon-s-varthis-to-lena-b-veazey-review_batch-982_2026-10-30.json"]

HELEN = ("The Box 801 index and the July 1944 OSS board report agree on the uncommon name Helen Vasiliou. "
         "The report adds her middle initial A and identifies her as an OSS civilian who entered in October 1943. "
         "It records her own statement that she worked in research and meteorology for the Weather Bureau before "
         "joining OSS. No office, formal grade, or exact employment dates are stated.")
VASSOS = ("Smithsonian and Syracuse records identify John Vassos, born John Vassacopoulos, as the RCA designer; "
          "Syracuse confirms wartime OSS work. The 1945 trade notice identifies the RCA Victor consulting interval "
          "as 1934 to 1942 before entering the armed forces; Smithsonian's 1933 account dates organization of "
          "a design department, not necessarily the start of that specific contract.")
VASSIL = ("The exact rare initialized name appears in an OSS field report list and as a Signal Corps captain in "
          "the Evening Star on August 5, 1942. An earlier civic-list mention names no employer. "
          "The evidence dates the Army association but not the first OSS posting or the sequence of assignments.")
JOAN = ("A publisher's bibliography independently records the Joan Vatsek pen name, Joan Vaczek and the 1941 "
        "Story credit. A family-authored biography places the writer in OSS and describes earlier library work and "
        "teaching; the dates, signed personnel linkage including the middle initial, and employers lack independent "
        "confirmation. The published byline is not proof of employment or compensation.")
VAUDRIN = ("Vaudrin's sworn testimony describes Oxford University Press editorial work in 1937–38. A history "
           "citing original WPA correspondence identifies him as an Oxford editor on June 5, 1940. A possible "
           "November 1942 Army literal records an advertising category but lacks a protected or signed link. "
           "The role is well documented for the editor, not yet an independently verified identity for this filing.")

ROWS = {
    22: row("Herbert W Varner","The padded comparison missed; the February 1944 Army literal and an initialized Illinois birth-index lead do not independently identify the OSS filing.","Check the signed name, protected field type and earlier job before attaching the Army category.",status=ID),
    23: row("Thomas A Varnson","The 1st Lt rank is printed. An April 1941 Army literal and a substantially later same-surname legal reference do not establish the indexed lieutenant's identity or work.","Compare original commission and signed earlier employment history.",status=ID),
    24: coded("Spyridon S Varthis","The protected Army match records the broad ship captains, mates, pilots and engineers category. It proves no particular occupation, vessel, owner or work dates.","Look for signed merchant-mariner, employer or military assignment records."),
    25: row("John A Vasdekis","No wartime institutional item links the exact name or Greek spelling variants to dated work.","Find signed spelling, prior-work statement and independent wartime identifier."),
    26: row("John M Vasicak","The amateur-radio lead is not a verified wartime identity and does not establish paid radio work. The Vasiack variant supplies no second identifier.","Compare the original signed name and earlier employer with a dated call-book or license only as corroboration.",status=ID),
    27: row("Helen Vasiliou",HELEN,"Seek Weather Bureau appointment and separation records and the first OSS civilian appointment for exact dates.",identity=F,status=EMPLOYER),
    28: coded("Joseph F Vasko","The protected February 1942 Army match records a semiskilled automotive manufacturing category, not a named plant or work period.","Ask for a signed employer statement and the first military assignment."),
    29: row("Philip N Vassil",VASSIL,"Locate first OSS orders and an earlier civilian work history before naming the immediate predecessor.",prior=H),
    30: row("Steve Vassiliades","Steve and Stephen queries with Greek surname variants return no independently identified wartime or employment document.","Recover signed name, birth context and dated appointments from the jacket."),
    31: row("John Vassos",VASSOS,"Review the signed RCA contracts and first orders to establish the exact Army branch and OSS transition.",prior=H,old=EMPLOYER),
    32: coded("James H Vater","The April 1943 protected card records stenographers and typists, not an agency, employer or exact prior job title.","Find original employment and assignment forms."),
    33: coded("Anastassios T Vatis","The July 1943 protected card records a residual semiprofessional category. An indexed draft-card preview supplies no inspectable employer statement.","Compare the original draft image and signed work history without inferring a profession from the residual code."),
    34: row("Joan M Vatsek",JOAN,"Compare the original OSS jacket and Princeton Story records with any contemporaneous NYPL appointment; keep reported teaching and library work out of public employer claims.",identity=Q,status=ID),
    35: row("Philip Vaudrin",VAUDRIN,"Obtain the original Box 801 jacket, WPA letter and Oxford personnel material to test the 1942 candidate and determine the last assignment.",prior=Q,old=PREWAR),
    36: row("James Vaughan Jr.","No literal Army hit. The suffix and Vaughan spelling do not select among civil or military namesakes, and give no basis to adopt a nearby Vaughn's record.","Retrieve the signed middle name and two independent identifiers.",status=ID),
    37: row("Grady W Vaughn","The July 1941 Army literal's actor code does not identify the indexed person or any prior theater employer.","Check protected service and pre-service work records before accepting the namesake code.",status=ID),
    39: row("James B Vaughn","Six exact initialized Army literals have different personal and intake contexts, including a postwar record. None independently selects this filing.","Compare signed identifiers and dated work records; keep separate from the James K filing in Box 800.",status=ID),
    40: row("John J Vaughn","Five exact initialized Army literals do not select this filing; no work category is assigned from any of them.","Retrieve the middle name, service details and dated work statement.",status=ID),
    41: row("Richard B Vaughn","Three exact initialized Army literals, including a Reserve observation, have no signed link to the index. Reserve enrollment is not proof of an active posting.","Seek original service papers and two corroborating identifiers.",status=ID),
    42: row("William L Vaughn","The comparison-only padded Army card agrees in name, but ten exact literals and the unverified field type require original corroboration. No person's job is inferred.","Compare original protected field, commission or branch and prior work, without relying on the padded hit alone.",status=ID),
    43: row("Jean Vauzelle","The French airman Jean-Eloi Vauzelle was killed in 1940; that biography does not explain the indexed filing. Later civil namesakes lack a wartime bridge.","Recover signed name and French or Allied appointment references without assigning the airman's record."),
    44: coded("Salvatore Vavala","The protected match adds middle initial A and records a residual unskilled machine-shop category. An initialized memorial corroborates WWII OSS service. A Providence barber and a later rail employee are not identified as this person.","Obtain the original signed prior-work statement and transfer orders."),
    45: row("Alberto Vazquez","Accented and compound surname queries did not connect the filing to a dated earlier affiliation. Other similarly named individuals do not supply an identity bridge.","Recover signed Spanish-language name, first OSS assignment and earlier work records."),
}
PINS = {r:("name_agrees",date,code,ENTRY) for r,date,code in (
    (24,"1943-05-24","088"),(28,"1942-02-13","702"),(32,"1943-04-14","137"),
    (33,"1943-07-13","069"),(42,"1942-08-13","242"),(44,"1942-12-10","878"),
)}
LITERALS = dict.fromkeys((22,23,24,28,32,33,35,37),1) | {39:6,40:5,41:3,42:10}
MISSES = {22,23,35}
HOOVER = "https://hvr-tms2em.stanford.edu/internal/media/dispatcher/331588/full"


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    old = [load_old(f) for f in OLD]
    idx, army, tech, codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=481",archival_identifier="RG 226, Entry A1-224, Box 801",
             locator="Printed p. 481, rows 22–37 and 39–45; Box 800 row 38 excluded; protected fields withheld."),
        dict(army,key=P+"army",locator="Box 801 protected field comparison and bounded initialized-name probes."),
        dict(tech,key=P+"tech",locator="Army entry dates are intake observations, not civilian work dates."),
        dict(codes,key=P+"codes",locator="Historical civilian occupation categories, not employer names."),
    ]
    for k,key in {
        "trade":"broadcasting-john-vassos-b982","vassil-oss":"cia-philip-vassil-b982",
        "vassil-loc":"loc-philip-vassil-b982","vaudrin-msa":"msa-philip-vaudrin-b982",
    }.items():
        d = dict(prior_item(old,"sources",key),key=P+k)
        if k == "trade":
            d.update(stable_url=d["stable_url"].split("#",1)[0]+"#page=52",locator="PDF image 52: RCA Victor consulting appointment and military interruption.")
        docs.append(d)

    for k,url,title,creator,repo,dated,locator,quality in (
        ("board",HOOVER+"#page=4","Report of Board of Officers Appointed by Director, Strategic Services",
         "Office of Strategic Services","Hoover Institution Library & Archives, Millard Preston Goodfellow papers","1944-07-05",
         "PDF image 4, entry for Helen A. Vasiliou; report header dated July 5, 1944 on image 1.",A),
        ("weather-history","https://www.weather.gov/gid/ouroffice","Weather Bureau office history",None,"National Weather Service",None,
         "Office History: 1940 departmental transfer; organization provenance only.",B),
        ("smithsonian","https://sova.si.edu/record/aaa.vassjohn","John Vassos Papers",None,"Smithsonian Archives of American Art",None,
         "Biographical note and Series 5: RCA contracts and consulting career; states formation of design department in 1933.",B),
        ("syracuse","https://library.syracuse.edu/extsites/dawnnewage/vassos.php","Dawn of a New Age: John Vassos",None,
         "Syracuse University Libraries, Special Collections Research Center",None,"Biographical paragraphs on earlier design, RCA, and wartime OSS.",B),
        ("armand","https://npgallery.nps.gov/GetAsset/072d155c-b8ec-41aa-9184-d55656136b39#page=46","Salisbury House National Register nomination",
         None,"National Park Service",None,"Section 8, p. 40 (PDF image 46): 1930 Armand packaging commission.",B),
        ("vassil-civic","https://ahepahistory.org/AHEPA-Magazines/1940-Ahepa-Magazines-Opt.pdf#page=186",
         "The Ahepan, September 1940",None,"Order of AHEPA","1940-09","Printed p. 38, PDF image 186: civic listing only.",C),
        ("vatsek","https://www.fandsf.com/bibliography/fsfstorieswhov02.htm","Fantasy & Science Fiction: Stories by author",
         None,"The Magazine of Fantasy & Science Fiction",None,"Vatsek, Joan entry: pen-name identification and March–April 1941 Story credit.",C),
        ("vatsek-archive","https://findingaids.princeton.edu/catalog/C0104","Story Magazine and Story Press Records",
         None,"Princeton University Library, Special Collections",None,"C0104; publisher records and likely source for author correspondence, not an employment citation.",B),
        ("vatsek-context","https://www.elizabetharthur.org/bio/jvarthur.html","Joan Vaczek Kouwenhoven biography",
         "Elizabeth Arthur","Author's website",None,"Early writing and OSS paragraphs; corroborative lead only; employment and dates require independent verification.",
         "D_correlative_or_secondary"),
        ("vaudrin-wpa","https://archive.wvculture.org/history/journal_wvh/wvh52-7.html",
         "The Nearly Perfect State: Governor Homer Adams Holt, the WPA Writers’ Project and the Making of West Virginia: A Guide to the Mountain State",
         "Jerry B. Thomas","West Virginia Archives and History","1993","Note 52: locates original June 5, 1940 letter, RG 69, WPA, Box 2778; source not presented as inspected original.",C),
        ("vavala","https://www.pa-roots.com/elk/townships/ridgway/holyrosarycemetery.html","Holy Rosary Cemetery, Ridgway Township",
         None,"PA-Roots, Elk County historical transcriptions",None,"Salvatore A. Vavala entry: only the WWII OSS service label used.",
         "D_correlative_or_secondary"),
    ):
        d = source(P+k,url,title,creator,repo,dated,locator,quality)
        if k == "board":
            d["archival_identifier"] = "HIA-GOODFELLOW-4-A-10-4-2"
        docs.append(d)
    orgs = [
        dict(key=P+k,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
             country="United States",normalization_notes=note)
        for k,name,kind,sector,note in (
            ("weather","United States Weather Bureau","federal bureau","federal_government",
             "Wartime name; transferred from Agriculture to Commerce in 1940. Later National Weather Service not substituted."),
            ("armand-org","Armand","cosmetics business","business_and_industry",
             "Period brand name used in the nomination. Do not collapse the client into the later owner or the property named in the nomination."),
            ("story","Story magazine","literary periodical","journalism_and_media",
             "Historical publication; a byline is not proof of a payroll job at the magazine or Story Press."),
        )
    ]
    orgs.extend(existing_from(db,old,k) for k in ("rca-b982","army-engineers-b982","army-signal-corps-b982","oxford-university-press-b982"))
    affiliations = {
        27: [result("weather","Weather Bureau","Research and meteorology","employment","confirmed",A,
                    "Before joining OSS in October 1943, according to her 1944 interview; start and last work day unknown.",EXPLICIT,
                    "Helen A. Vasiliou told the OSS board that she was employed in research and meteorology by the Weather Bureau before entering OSS.",
                    "The report expressly identifies the job preceding OSS; it does not name her office or formal position title. No other prior civilian post or military assignment is asserted.",
                    ("board",),("weather-history",),location=(None,None,"United States"),immediate=True,last=True,field="named")],
        31: [result("armand-org","Armand","Packaging designer (commission)","professional_affiliation","high",B,
                    "Named design commission in 1930; contract and employment terms not stated.",EARLY,
                    "The National Register nomination reports that Vassos was hired in 1930 to design new packaging for Armand.",
                    "This is a named design commission, not evidence of salaried employment or an immediately preceding workplace.",
                    ("armand",),("smithsonian",),start="1930")],
        34: [result("story","Story Magazine","Short-story contributor (qualified match)","professional_affiliation","medium",C,
                    "A publication credit in the March–April 1941 issue, not a contract period.",EARLY,
                    "The publisher’s bibliography credits Joan Vatsek with a short story in the March–April 1941 issue of Story and identifies the pen name as Joan Vaczek.",
                    "Publication in 1941 predates OSS. The link to the initialized OSS filing remains probable; no payment, employment or appointment is asserted.",
                    ("vatsek",),("vatsek-archive","vatsek-context"))],
    }
    refs = {27:("board","weather-history"),29:("vassil-oss","vassil-loc","vassil-civic"),
            31:("trade","smithsonian","syracuse","armand"),34:("vatsek","vatsek-archive","vatsek-context"),
            35:("vaudrin-msa","vaudrin-wpa"),44:("vavala",)}
    aliases = {27:["Helen A. Vasiliou"],31:["John Vassacopoulos"],44:["Salvatore A. Vavala"]}
    scope = set(PINS)|set(LITERALS)|MISSES
    cases = {r:(name,BOX,old_status,1,identity,status,aliases.get(r),note,follow,
                (("army","tech","codes") if r in scope else ())+refs.get(r,()),affiliations.get(r,[]))
             for r,(name,prior,old_status,identity,status,note,follow) in ROWS.items()}
    batch = assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=PAGE,
                     reviewer="Before OSS: Box 801 documentary review, prior employment and archival identity")

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def cite(key,statement,match,timing,support,context=(),**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=match,match_notes=match,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context],**fields)

    amendments = {
        24:("spyridon-s-varthis",1,"ship captains, mates, pilots and engineers"),
        28:("joseph-f-vasko",5,"semiskilled automotive manufacturing occupations not elsewhere classified"),
        32:("james-h-vater",9,"stenographers and typists"),
        33:("anastassios-t-vatis",10,"semiprofessional occupations not elsewhere classified"),
        44:("salvatore-vavala",21,"unskilled machine shop and related occupations not elsewhere classified"),
    }
    for r,(stem,suffix,category) in amendments.items():
        note = ROWS[r][5]
        timing = "The Army intake date records an occupation category, not the dates of a named civilian job."
        amend("affiliations",f"{stem}-occupation-b982",start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
              date_precision=timing,research_notes=note)
        cite(f"occupation-{stem}-b982-row{suffix}",f"The Army card dated {PINS[r][1]} records the civilian category {category}.",
             note,timing,("army","codes"),("tech",))
        cite(f"identity-{stem}-army-b982-row{suffix}",note,note,timing,("index","army"),
             ("tech","vavala") if r==44 else ("tech",))

    amend("affiliations","john-vassos-rca-b982",date_precision="Consultant-designer post 1934–1942 according to the March 1945 trade notice; exact dates unstated.",
          pre_oss_temporal_basis=EARLY,research_notes=VASSOS)
    cite("last-civilian-john-vassos-rca-b982","Vassos was consultant designer to RCA Victor from 1934 until joining the armed forces in 1942, according to the 1945 trade notice.",
         VASSOS,"Dates his named civilian consulting position before military service, not an immediate OSS predecessor.",("trade","smithsonian"),("syracuse",))
    amend("affiliations","john-vassos-army-engineers-b982",start_date=None,end_date=None,
          date_precision="Military entry in 1942; trade notice reports his discharge by March 1945. Dates of this particular corps assignment are not established.",
          research_notes="Trade press names the Army Engineering Corps at discharge; the Smithsonian says Army Air Corps. The evidence does not settle the order of corps assignments.")
    cite("military-john-vassos-army-engineers-b982","The March 1945 trade press reported Vassos’s discharge from the Army Engineering Corps; Smithsonian's account identifies Army Air Corps service.",
         VASSOS,"The corps at discharge is not evidence of his first appointment or his last assignment before OSS.",("trade","smithsonian"),("syracuse",))
    cite("identity-john-vassos-oss-b982",VASSOS,VASSOS,"Military entry follows civilian consulting; the exact OSS accession date is not documented here.",
         ("index","syracuse","smithsonian","trade"))
    amend("affiliations","philip-vassil-signal-corps-b982",start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
          date_precision="Documented on August 5, 1942; appointment and transfer dates unknown.",
          research_notes=VASSIL)
    cite("military-philip-vassil-signal-corps-b982","The August 5, 1942 Evening Star identifies Captain Philip N. Vassil in the Signal Corps.",
         VASSIL,"The paper dates the association, not the start or end of the assignment.",("vassil-loc",),("vassil-oss",))
    cite("identity-philip-vassil-oss-b982",VASSIL,VASSIL,"The name match does not establish sequence or a civilian employer.",("index","vassil-oss","vassil-loc"))
    amend("affiliations","philip-vaudrin-oup-b982",start_date=None,end_date=None,
          date_precision="Reported editorial work in 1937–38; independently described as Oxford editor on June 5, 1940. Exact tenure dates unknown.",
          research_notes=VAUDRIN)
    cite("prewar-philip-vaudrin-oup-b982","Vaudrin described earlier work at Oxford University Press, and a history cites a June 1940 letter addressed to him there as editor.",
         VAUDRIN,"Separate dated observations, not a definite interval, immediate predecessor or verified wartime identity.",("vaudrin-msa","vaudrin-wpa"))
    cite("identity-philip-vaudrin-editor-b982",VAUDRIN,VAUDRIN,"No protected relationship to a dated OSS appointment.",("index","vaudrin-msa","vaudrin-wpa"),("army",))

    for r,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_ = ROWS[r]
        if status in {ID,ARCHIVE}:
            u["archival_review_priority"] = "high"
        a.update(key=f"{P}attempt-{PAGE}-{r}",query_variant_type="box801_documentary_review",
                 query_text=f'"{name}": Box 801 p. {PAGE}/{r}; wartime identity and earlier dated work.',
                 rejection_reasons=note,candidate_sources_rejected=int(status==ID or r in MISSES or r in {27,44}))
        if r == 27:
            batch["claims"].append(dict(key=P+"vasiliou-identity",person_id=u["person_id"],claim_type="identity",
                claim_text=HELEN,evidence_paraphrase=HELEN,identity_match_assessment=HELEN,match_notes=HELEN,
                temporal_assessment="An officer board interviewed her in 1944 and records her October 1943 OSS start.",
                source_quality=A,claim_confidence="confirmed",publication_status="published",
                sources=[dict(source_key=P+k) for k in ("index","board")]))
    pairs = db.execute("""SELECT s.source_row_number,p.person_id FROM source_records s
                         JOIN person_source_links p USING(source_record_id)
                         WHERE s.source_page=? AND s.source_row_number BETWEEN 36 AND 42""",(PAGE,)).fetchall()
    if {r for r,_ in pairs} != set(range(36,43)) or len({p for _,p in pairs}) != 7:
        raise ValueError("A previously distinct Vaughan/Vaughn filing was merged.")
    verify_cohort(db,archive,box=BOX,location=LOCATION,
                  printed={(PAGE,r):PrintedRow(v[0],v[1],"1st Lt" if r==23 else "","") for r,v in ROWS.items()},
                  pinned={(PAGE,r):v for r,v in PINS.items()},literal={(PAGE,r):v for r,v in LITERALS.items()},
                  padded_misses=frozenset((PAGE,r) for r in MISSES),padded_matches=frozenset({(PAGE,42)}))
    EvidenceBundle.model_validate(batch)
    return batch


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-archive",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    cli.add_argument("--output",type=Path,default=OUT)
    args = cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
