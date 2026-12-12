"""Review Box 839, separating overlapping work and successive Army/COI appointments."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1166_page256_documentary import assemble, result
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, PAGE, LOC, DATE, P = 839, 505, "230/86/43/03", "2026-12-12", "b1577-box839-"
OUT = ROOT / f"research/evidence-box839-closeout_batch-1577_{DATE}.json"
OLD = "evidence-page505-asa-e-williams-to-june-williams-review_batch-1015_2026-11-04.json"
PREWAR, FOUND, BOUNDED = "documented_prewar_employer_found", "verified_employer_found", "strongly_date_bounded"
ERIC = ("The UWI memorial collection documents the full-name historian's OSS research work. The independent "
        "chronology puts entry in 1942, after the documented 1939 Howard appointment. Howard teaching continued "
        "after OSS recruitment; the 1940 fellowship was research funding and the 1943 Caribbean Commission "
        "consultancy is later. No earlier role is assigned to the separately indexed Eric J. Williams.")
GARLAND = ("The initialized name agrees with the July 1942 Goodfellow correspondence and NPS's cited "
           "Army and COI records. The official War Report names the same wartime personnel officer and "
           "former New York narcotics director, independently confirmed in the 1940 federal register. "
           "The unnumbered filing is high confidence, not a signed personnel-file identification.")
COI_DATE = ("The OSS War Report dates the War Department-to-COI transfer to late fall 1941. The National "
            "Park Service dates joining Donovan's organization to early January 1942. These may describe "
            "different administrative events; the signed effective date is not established. Both place "
            "Williams with COI before it became OSS.")
ROWS = {
    7:coded("Clarence D Williams","The concordant March 1944 Army category is student. Twenty literal cards do not identify his school or a civilian employer.",
            "Find a dated enrollment record and signed wartime identifiers independent of the name.",prior=F),
    8:coded("Clyde L Williams","The concordant August 1944 card records welder or flame cutter. The geographic and unlinked name-only leads do not identify a factory.",
            "Find a contemporaneous named workplace; do not combine this filing with Clyde O.",prior=F),
    9:coded("Clyde O Williams","The concordant December 1942 card records carpenter, not a named building firm or documented independent practice.",
            "Seek a dated employer or proof of independent practice; keep the Clyde L. filing separate.",prior=F),
    10:row("Corinne T Williams","Exact and initialized searches did not tie a dated workplace to the unnumbered filing; similar wartime names are not independently corroborated.",
           "Find the signed middle name and a second wartime marker before assigning work."),
    11:row("Dudley W Williams","Two unlinked Army literal names and period records supply no independent connection to the unnumbered filing and earlier work.",
           "Recover a signed name and at least two independent corroborators linking military and civilian sources."),
    12:row("Dwight C Williams","Similar wartime names differ in initials or lack an independent appointment or workplace match.",
           "Recover signed middle name and the dated personnel and work chronology."),
    13:row("E. Fay Williams","The printed initial and given name are retained. Reversed initials and congressional results mentioning separate people are insufficient.",
           "Verify the signed expansion and corroborate earlier employment without treating variants as corrections."),
    14:coded("Earl L Williams","The concordant October 1941 Army intake gives architect. Later and same-name architectural or directory leads do not establish a dated practice, a firm or a second link.",
             "Use signed identity and dated professional records; do not infer an employer or self-employment from the category.",prior=F),
    15:row("Edith B Williams","Two unlinked Army literals and similar directory names do not identify the unnumbered filing or a dated earlier workplace.",
           "Seek the signed name and independent wartime and civilian records."),
    16:row("Edward J Williams","The exact protected field did not match; the common-name search was saturated. No rank, occupation or employer was assigned from the ambiguous candidates.",
           "Verify the original field and signed middle name before narrowing the surviving candidates."),
    17:row("Edwin A Williams","The padded field did not match. Five unlinked Army literals and differently initialized military leads do not identify this case.",
           "Confirm the exact field form, signature and independently dated previous job."),
    18:row("Eric J Williams","One literal Army card is unlinked. The separate Eric Williams filing and historian's institutional records do not substantiate the printed J.",
           "Confirm the signed middle name and wartime role before attaching a civilian career."),
    19:row("Eric Williams",ERIC,"Verify the dated entry or first payroll record and any leave from Howard; no resignation or immediate handoff is inferred.",
           prior=H,old=PREWAR),
    20:row("Ernestine O Williams","The initialized name and plausible variants did not yield an independent wartime-to-civilian match. No later namesake is assigned.",
           "Recover the signed expansion of O and a contemporaneous prior-work statement."),
    21:row("Evelyn M Williams","Two literal Army cards are unlinked. Similar initialized employment and wartime records do not select the correct person.",
           "Use two independent identifiers and a dated employer record."),
    22:row("Franklin R Williams","Three unlinked Army literals and common-name records do not document a pre-OSS job.",
           "Establish the full signed name and a distinct wartime and earlier occupational record."),
    23:row("Fred R Williams","The padded field did not match. Nine Army literals and similarly named captains are not independent links, and the neighboring Frederick filing is different.",
           "Find the signed commission, exact field and dated earlier work."),
    24:row("Frederick Williams","The printed note is retained without expanding it into an occupation. Fourteen unlinked Army literal names do not identify this filing or a prior role.",
           "Compare the original note and signed name; require corroboration independent of Fred R."),
    25:row("Garland H Williams",GARLAND,"Compare the signed War Department and COI orders, effective date of OSS service, and the exact civilian separation or leave date.",
           prior="probable",identity=H,status=FOUND),
    26:coded("George C Williams","The concordant November 1943 card records clerk in trade, not a particular shop or occupation beyond the code. The literal search saturated.",
             "Find a contemporaneous signed workplace statement and corroborate the full name.",prior=F),
    27:coded("George W Williams","The exact October 1942 Army card records pressman or plate printer. The saturated literal search and the indexed master sergeant grade do not name a printing employer.",
             "Locate dated printing trade records and distinguish the similar initialized namesakes.",prior=F),
    28:coded("Guy R Williams","The concordant June 1943 Army category is hotel or restaurant manager. It does not distinguish the trade, employer or self-employment.",
             "Check for a named workplace and its dates before assessing whether the management was independent.",prior=F),
}
CARDS = {
    7:("1944-03-20","992","clarence-d-williams","student"),
    8:("1944-08-16","485","clyde-l-williams","welder or flame cutter"),
    9:("1942-12-11","525","clyde-o-williams","carpenter"),
    14:("1941-10-07","003","earl-l-williams","architect"),
    26:("1943-11-01","112","george-c-williams","clerk in trade, not elsewhere classified"),
    27:("1942-10-17","448","george-w-williams","pressman or plate printer in printing"),
    28:("1943-06-08","071","guy-r-williams","hotel or restaurant manager"),
}
PINS = {(PAGE,n):("name_agrees",v[0],v[1],ENTRY) for n,v in CARDS.items()}
LITERALS = {(PAGE,n):c for n,c in {7:20,8:13,9:3,11:2,14:23,15:2,17:5,18:1,
                                    19:1,21:2,22:3,23:9,24:14,25:1,28:1}.items()}
PADDED, EXACT = frozenset({(PAGE,17),(PAGE,23)}), frozenset({(PAGE,16)})
SAT = frozenset((PAGE,n) for n in (16,26,27))
NPS = "https://www.nps.gov/articles/a-wartime-organization-for-unconventional-warfare.htm"


def verify_box(db,archive):
    verify_cohort(db,archive,box=BOX,location=LOC,
        printed={(PAGE,n):PrintedRow(v[0],v[1],{14:"M/Sgt.",23:"Capt.",27:"M/Sgt."}.get(n,""),
                                    "docume" if n==24 else "") for n,v in ROWS.items()},
        pinned=PINS,literal=LITERALS,padded_misses=PADDED,exact_misses=EXACT,saturated=SAT)


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes its start.")
    verify_box(db,archive)
    old = [load_old(OLD)]
    idx,army,tech,codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=505",archival_identifier="RG 226, Entry A1-224, Box 839",
             locator="Printed p. 505, rows 7–28."),
        dict(army,key=P+"army",locator="Scoped Box 839 comparisons; protected fields withheld."),
        dict(tech,key=P+"tech",locator="Historical Army record layout; the entry field is recorded separately from civilian status."),
        dict(codes,key=P+"codes",locator="Historical Army civilian occupation and status categories."),
        source(P+"register","https://upload.wikimedia.org/wikipedia/commons/0/05/Official_register_of_the_United_States_..._%281940%29_%28IA_officialregiste1940unit_0%29.pdf#page=43",
               "Official Register of the United States, 1940","United States Civil Service Commission",
               "Government Printing Office","1940","Printed p. 27, Treasury, Bureau of Narcotics, District Supervisors; Garland Williams at New York.",A),
        source(P+"war","https://theresistancehub.com/wp-content/uploads/2025/11/War-Report-of-the-OSS-Vol-1.pdf#page=101",
               "War Report of the OSS, Volume I","United States War Department","Declassified report, Resistance Hub copy","1947",
               "PDF image 101, Training; former Narcotics Bureau position, War Department-to-COI transfer and April 1942 Service Command.",A),
        source(P+"nps",NPS,"A Wartime Organization for Unconventional Warfare","John Whiteclay Chambers II","National Park Service",None,
               "Sections on Garland H. Williams's law enforcement, Army and COI chronology; nn. 70–74, 99 and 128.",B),
        source(P+"oss-time","https://www.archives.gov/research/military/ww2/oss/timeline","OSS Timeline",None,
               "National Archives and Records Administration",None,"July 1941 creation of COI and June 13, 1942 establishment of OSS.",A),
        source(P+"utexas","https://collections.lib.utexas.edu/exhibits/celebrating-eric-williams/becoming-eric-williams?exhibitLocale=en",
               "Becoming Eric Williams",None,"University of Texas Libraries",None,
               "Oxford degrees, Howard's 1939 appointment, 1943 conference and consultancy, 1948 departure.",B),
        source(P+"africana","https://www.encyclopedia.com/history/encyclopedias-almanacs-transcripts-and-maps/williams-eric",
               "Williams, Eric",None,"Encyclopedia of African-American Culture and History",None,
               "Early Howard appointment and fellowships; 1942 OSS research and subsequent Commission consultancy.",C),
        source(P+"preface","https://glc.yale.edu/sites/default/files/pdf/capatlism_and_slavery.pdf#page=5",
               "Capitalism and Slavery: preface","Eric Williams","University of North Carolina Press / Yale digital copy","1944",
               "Preface, PDF image 5; describes the 1940 and 1942 Rosenwald fellowship awards and identifies his Howard University affiliation.",C),
        source(P+"fisk","https://rosenwald.fisk.edu/s/rosenwald-fund-collection/item/81363","List of Julius Rosenwald Fund Fellowship Awards, 1940",
               "Julius Rosenwald Fund","Fisk University, John Hope and Aurelia Elizabeth Franklin Library","1940",
               "Fellowship award list, Eric Williams entry.",A),
    ]
    carried = {"uwi":"uwi-eric-williams-press-b1015","uwi-time":"uwi-eric-williams-timeline-b1015",
               "memo":"hoover-garland-williams-memo-b1015"}
    docs.extend(dict(prior_item(old,"sources",key),key=P+k) for k,key in carried.items())
    orgs = [existing_org(db,P+k,oid) for k,oid in (
        ("howard","58c9dd45-df41-5582-95ad-93d33663b259"),("rosenwald","05ce5dac-9c44-535b-a66d-7c0b8a2d2223"),
        ("oxford","2541747c-7e73-57f7-9369-83da5b0abfac"),("coi","7717ee63-f94b-59b6-a06e-5b0f44350338"),
        ("war-dept","68b6bdd1-e6c1-5a60-8752-8c7c6ef8f961"),("fbn","d84eaf5d-9387-50dc-9f2b-29506097711d"),
        ("infantry","df28e5e1-940d-56d1-81db-3ce596e545a7"),("guard","416d494c-5fbb-5835-9d89-ca8fca3c9409"),
        ("reserve","22e40bd6-d828-55e5-a17b-ea489758709a"),
    )]
    orgs.append(organization(P+"chemical","U.S. Army Chemical Warfare School","military school","military",
                             state_or_region="Maryland",
                             normalization_notes="Period school at Aberdeen, Maryland; not a modern successor campus."))
    records = {
        19: [
            result("oxford","Oxford University","History student","student","high",B,
                   "Modern History degree in 1935 and doctorate in 1938; original registration days not established.",EARLY,
                   "Eric Williams completed history degrees at Oxford in 1935 and 1938.",
                   "Separate education record; grants and studentships do not establish Oxford employment.",
                   ("utexas","uwi-time"),end="1938",location=("Oxford",None,"United Kingdom")),
            result("rosenwald","Julius Rosenwald Foundation","Research fellow and grantee","professional_affiliation","high",A,
                   "Fellowship award documented in 1940; a second award is reported in 1942 without a month.",EARLY,
                   "The Fund's 1940 fellows list and Williams's preface identify his 1940 research fellowship.",
                   "The scholarship supported research, not a separate employer. The 1942 renewal cannot be placed before his OSS start within the year.",
                   ("fisk","preface"),("africana",),start="1940"),
        ],
        25: [
            result("coi","Coordinator of Information","Service Command training-unit chief","government_assignment","high",A,
                   "COI position documented by April 1942; personal effective transfer dates unverified.",BOUNDED,
                   "Garland Williams headed a COI Service Command unit in spring 1942 and subsequently served in OSS.",
                   "The April COI appointment and wartime records support the predecessor sequence. The June establishment of OSS is not a personal transfer order.",
                   ("war","nps"),("memo","oss-time"),immediate=True),
            result("fbn","Bureau of Narcotics","New York district supervisor","employment","high",A,
                   "Named in the 1940 federal register; exact start and end of the New York post not established.",BOUNDED,
                   "The 1940 register lists Williams as the New York narcotics district supervisor; the War Report identifies him as the former director there before War Department and COI duty.",
                   "This is documented civilian bureau employment. No date of separation, leave, or release from civilian payroll is inferred from the active-duty date.",
                   ("register","war","nps"),last=True,field="named",location=("New York","New York","United States")),
            result("war-dept","War Department","Army officer on active duty","military_assignment","high",A,
                   "Active duty from January 1941 in NPS account; COI handoff date disputed.",EARLY,
                   "Williams entered active Army duty in 1941 and transferred from the War Department to COI before OSS.",
                   COI_DATE,("war","nps"),start="1941-01"),
            result("infantry","Infantry School at Fort Benning","Army instructor","military_assignment","high",B,
                   "1941 Army service, before the COI appointment; exact tour dates unknown.",EARLY,
                   "The NPS history records an Infantry School instructor appointment during Williams's active Army service.",
                   "The historical account's chronology and cited military record place the school assignment before COI, not immediately before OSS.",
                   ("nps",),location=(None,"Georgia","United States")),
            result("chemical","Chemical Warfare School at Aberdeen","Army instructor","military_assignment","high",B,
                   "After the Infantry School role and before COI; no exact tour dates.",EARLY,
                   "The NPS history places Williams at the Army school at Aberdeen after his Fort Benning role.",
                   "This is a documented military teaching affiliation, not civilian employment or a separate recruitment date.",
                   ("nps",),location=("Aberdeen","Maryland","United States")),
            result("guard","National Guard of Louisiana","Second lieutenant","military_assignment","high",B,
                   "Joined in 1928; subsequent transfer date not stated.",EARLY,
                   "The NPS archival history places Williams in the Louisiana National Guard as a second lieutenant from 1928.",
                   "Earlier military service does not identify a civilian job or establish active duty throughout the period.",
                   ("nps",),start="1928"),
            result("reserve","Army Reserves","Reserve officer","military_assignment","high",B,
                   "Major by 1936; original Reserve appointment date not established.",EARLY,
                   "Williams transferred from the Louisiana guard to the Army Reserves and was a major by 1936.",
                   "Reserve service and civilian employment could overlap. The active duty event is separate.",
                   ("nps",)),
        ],
    }
    extra = {19:("uwi","uwi-time","utexas","africana"),25:("memo","register","war","nps","oss-time")}
    cases = {n:(v[0],BOX,v[2],1,v[3],v[4],["Eric Eustace Williams"] if n==19 else None,v[5],v[6],
                (("army","tech","codes") if (PAGE,n) in {*PINS,*LITERALS,*PADDED,*EXACT} else ())
                +extra.get(n,()),records.get(n,[])) for n,v in ROWS.items()}
    b = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=PAGE,access_date=DATE,
                 reviewer="Before OSS: Box 839 commissioned pathway, Howard and Rosenwald chronology, Army intake")
    carried_dates = {d["key"]:d["access_date"] for d in docs if d["key"] in {P+k for k in carried}}
    for doc in b["sources"]:
        if doc["key"] in carried_dates:
            doc["access_date"] = carried_dates[doc["key"]]
    people = {}
    for n,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
        people[n]=u["person_id"]
        if n in (11,13,15,16,17,18,21,22,23,24,25):
            u["archival_review_priority"]="high"
        if n==25:
            u.update(personnel_category="commissioned_army_officer",commissioned_officer=True)
        a.update(query_variant_type="box839_documentary_review",
                 query_text=f'"{cases[n][0]}": printed p. 505 row {n}; exact and variant names, OSS and Army, period employment and archival sources.',
                 rejection_reasons=ROWS[n][5],
                 candidate_sources_rejected=LITERALS.get((PAGE,n),0) if cases[n][5]==ARCHIVE else int(n in (19,25)))

    def amend(table,key,**fields):
        b[table].append(dict(prior_item(old,table,key),**fields))

    S, CTX = "supports","context_only"

    def revise(key,statement,note,timing,links,**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              match_notes=note,identity_match_assessment=note,temporal_assessment=timing,
              sources=[dict(source_key=P+k,support_type=t) for k,t in links],**fields)

    for n,(date,_,slug,category) in CARDS.items():
        timing=f"The {date} Army intake dates the observation, not a civilian employment or school interval."
        amend("affiliations",f"{slug}-army-occupation-row{n}-b1015",end_date=None,date_precision=timing,
              pre_oss_temporal_basis=OPEN,research_notes=ROWS[n][5])
        revise(f"occupation-{slug}-row{n}-b1015",
               f"The {date} Army card records the category {category} without identifying an employer or institution.",
               ROWS[n][5],timing,(("army",S),("codes",S),("tech",CTX)))
    revise("identity-eric-williams-b1015",
           "The indexed Eric Williams is a high-confidence match to Eric Eustace Williams, historian and OSS researcher.",
           ERIC,"The institutional account establishes OSS research; the encyclopedia dates joining to 1942.",
           (("index",S),("uwi",S),("utexas",S),("africana",S)))
    howard_timing = "Howard employment began in 1939, was concurrent with his wartime work, and continued to 1948. No immediate civilian-to-OSS departure or individual effective date is established."
    amend("affiliations","eric-williams-howard-university-b1015",organization_key=P+"howard",employer_name_status="named",
          date_precision=howard_timing,research_notes=howard_timing)
    revise("eric-williams-howard-claim-b1015",
           "Howard University appointed Eric Williams an assistant professor in 1939; he remained on its faculty into 1948.",
           ERIC,howard_timing,(("utexas",S),("uwi-time",S),("uwi",CTX),("preface",CTX),("africana",CTX)))
    revise("identity-garland-h-williams-b1015",
           "The indexed Garland H. Williams is a high-confidence match to the officer documented in the Goodfellow correspondence and the Park Service's archival history.",
           GARLAND,"The register documents the civilian role in 1940; contemporary wartime records distinguish COI and OSS.",
           (("index",S),("memo",S),("nps",S),("war",S),("register",CTX)),
           claim_confidence="high",publication_status="published")
    b["claims"].append(dict(key=P+"garland-coi-transfer-dates",person_id=people[25],
        claim_type="other_pre_oss_affiliation",claim_text=COI_DATE,evidence_paraphrase=COI_DATE,
        match_notes=GARLAND,identity_match_assessment=GARLAND,temporal_assessment=COI_DATE,
        source_quality=A,claim_confidence="conflicting",publication_status="conflicting",
        sources=[dict(source_key=P+"war"),dict(source_key=P+"nps")]))
    return b


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    args.output.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
