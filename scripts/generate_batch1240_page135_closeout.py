"""Close page 135's first inspections and document Elviken's earlier affiliations."""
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
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1240-p135-close-"
PAGE = 135
DATE = "2026-12-01"
OUT = ROOT / "research/evidence-page135-closeout_batch-1240_2026-12-01.json"
REVIEWER = "Before OSS: Elviken's earlier career and page 135 source inspection closeout"
I,R,W,F = "needs_identity_review","requires_archival_review","in_progress","candidate_found"
CENSUS = {
 1:(181,24,19),2:(0,0,0),5:(0,0,0),6:(11,3,1),7:(1,0,0),10:(336,14,31),11:(336,13,31),
 12:(0,0,0),13:(4,0,0),14:(9,0,0),15:(339,11,27),17:(8,2,0),19:(1,0,0),24:(0,0,0),
 27:(0,0,0),28:(0,0,0),30:(0,0,0),31:(0,0,0),32:(2,0,0),35:(12,0,1),36:(0,0,0),
 38:(10,1,0),41:(0,0,0),43:(0,0,0),44:(0,0,0),46:(0,0,0),
}
PRESS = {
 10:"sn78002169/1941-05-19/ed-1/?sp=5 sn83030313/1874-04-08/ed-1/?sp=10 sn83045462/1940-05-18/ed-1/?sp=10 sn83045462/1940-08-18/ed-1/?sp=5 sn83045462/1948-08-21/ed-1/?sp=13 sn83045499/1940-04-30/ed-1/?sp=6 sn84020323/1940-04-18/ed-1/?sp=5 sn94050542/1943-08-13/ed-1/?sp=1 sn96077289/1944-07-11/ed-1/?sp=12",
 11:"sn78002169/1941-05-19/ed-1/?sp=5 sn83030313/1874-04-08/ed-1/?sp=10 sn83045462/1940-05-18/ed-1/?sp=10 sn83045462/1948-08-21/ed-1/?sp=13 sn83045499/1940-04-30/ed-1/?sp=6 sn84020323/1940-04-18/ed-1/?sp=5 sn94050542/1943-08-13/ed-1/?sp=1 sn96077289/1944-07-11/ed-1/?sp=12",
 12:"sn83045462/1946-02-21/ed-1/?sp=6",
 13:"sn88063294/1940-12-31/ed-1/?sp=14",
 14:"sn83020847/1941-06-19/ed-1/?sp=14",
 15:"sn78002169/1945-10-08/ed-1/?sp=4 sn78002169/1946-05-30/ed-1/?sp=4 sn78002169/1946-08-03/ed-1/?sp=4 sn78002169/1946-10-31/ed-1/?sp=4 sn92070146/1940-02-02/ed-1/?sp=3",
 35:"sn85025570/1934-06-14/ed-1/?sp=1",
 38:"sn78002169/1947-06-02/ed-1/?sp=2",
}
DOUBLE_DISCOVERY = {
 10:("candidate_found","candidate_found"),11:("candidate_found","candidate_found"),
 12:("candidate_found","planned"),13:("candidate_found","planned"),15:("candidate_found","planned"),
 17:("no_result","planned"),19:("no_result","no_result"),24:("no_result","planned"),
 27:("no_result","planned"),32:("no_result","planned"),36:("no_result","planned"),
 41:("no_result","planned"),43:("no_result","no_result"),
}
# A source/error disposition is individualized; a lookup hit is never counted as a reviewed document.
HOLDS = {
 1:("George E Ellis III",217,W,I,"George E. Ellis III, suffix variants, Army and earlier work search.",
    "Twenty-four of 181 literal Army names give E. and nineteen omit the middle. The printed suffix and no protected field are insufficient to attach a dated unit, workplace or namesake biography.",
    "Find signed complete E. and III with dated locality, first branch and an independently matching workplace.",()),
 2:("Helene Ellis",217,W,R,"Helene/Hélène Ellis and wartime civilian appointment or employer.",
    "No literal Army hit or credible period employer tied to this unnumbered filing. An accented spelling is only a query variant.",
    "Recover signed full name and first appointment, then compare dated civil payroll or local records.",()),
 5:("June Eileen Ellis",217,W,R,"June Eileen, June E. and June Ellis, wartime civilian and military records.",
    "No exact literal full given-name Army count. Initial-only and uninitialized names do not identify this original or an earlier workplace.",
    "Verify original name, dated place and first duty; search civilian records using the resolved locality.",()),
 6:("Leo R Ellis",217,W,I,"Leo R./Leo Ellis, earlier occupation and wartime personnel records.",
    "Three of eleven literal Army names give R. and one omits the middle. No rank, field or provenance crosswalk links the work of any candidate to this original.",
    "Request full R., signed dates, first posting and a second independent dated identifier before attaching a workplace.",()),
 7:("Marguerite R Ellis",217,W,R,"Marguerite R./Marguerite Ellis and wartime employment; careful Margaret spelling check.",
    "The one literal Army name has a different middle marker. No signed evidence shows a spelling variant, earliest posting or related occupation.",
    "Resolve full R. and first duty; do not infer a match through the alternate given name or a namesake employer.",()),
 10:("Robert C Ellis",217,F,I,"Robert C./Robert Ellis, suffix and period press, short comparison, wartime work.",
     "Fourteen of 336 literal Army names give C. and thirty-one omit the middle. The padded field comparison had no hit. The same-name reference in a retrospective OSS article concerns a source for another officer, not this filing. Nine press requests were inaccessible.",
     "Compare signed C., field type, first assignment and dated locality, then seek an independently linked work record.",("ellis-article",)),
 11:("Robert D Ellis",217,F,I,"Robert D./Robert Ellis, first assignment and eight dated press pointers.",
     "Thirteen of 336 literal Army names give D. and thirty-one omit the middle. The short field is outside these comparisons. The eight press pointers overlap Robert C.'s candidates and none opened.",
     "Read signed full D. and establish field type, first posting and locality separately from the C. and other Robert Ellis originals.",()),
 12:("Sarah A Ellis",217,F,R,"Sarah A./Sarah Ellis, indexed second lieutenant, earlier civil or service records.",
     "No literal Army name matched and the short field is outside this comparison. A rank alone does not establish a nurse, WAC, or other branch assignment. The 1946 newspaper pointer was inaccessible.",
     "Request full signed A., service branch and earliest appointment; look for an independently dated employer rather than assuming a profession from grade.",()),
 13:("Ted Ellis",217,F,I,"Ted Ellis and separate Theodore spelling, earlier military and civilian work.",
     "Four literal Army names but no exact field hit. The Theodore filing has no compatible protected field and is separately listed. The newspaper image could not be opened.",
     "Compare both signatures, dates, service field and prior work; do not adopt Theodore as a verified expansion.",()),
 14:("Theodore Ellis",217,F,I,"Theodore Ellis, printed sergeant, separately from Ted; period press and military checks.",
     "Nine literal Army names and no field crosswalk. Rank alone does not prove that Ted is Theodore, and the saved newspaper page was inaccessible.",
     "Obtain full signed name and dated sergeant's assignment; compare the Ted file separately before a merge or employment claim.",()),
 15:("William W Ellis",218,F,I,"William W./William Ellis, wartime and earlier work; field comparison and five press pointers.",
     "Eleven of 339 literal Army names give W. and twenty-seven omit the middle. No padded field hit. None of five saved newspaper pages opened.",
     "Require independent corroboration beyond the name: verified full W., dated unit or locality and evidence of earlier work.",()),
 17:("Earl J Ellison",218,W,I,"Earl J./Earl Ellison, service and civilian occupation evidence.",
     "Two of eight literal Army candidates give J. and the unnumbered filing does not select either. No independently matched workplace was found.",
     "Verify signed full J., first posting and dated locality, then establish the employer separately.",()),
 19:("Orval M Ellison",218,W,I,"Orval M./Orval Ellison and variant name search; exact private field.",
     "One literal Army name has a different middle marker and there is no exact-field result. Period namesakes or later local records do not identify M. or the indexed role.",
     "Verify signed full M., service field and first appointment; recover documented earlier work from the matched locality only.",()),
 24:("Frances A Ellsworth",218,W,R,"Frances A./Frances Ellsworth, period directory and wartime agency evidence.",
     "No literal Army name or secure 1940s work or service crosswalk. Coded or namesake work from Elvre F. Ellsworth was not attributed here.",
     "Request signed A., earliest duty and dated locality; compare institutions using the corroborated facts.",()),
 27:("Alicia M Elmore",218,W,R,"Alicia M./Alicia Elmore and dated government, military and occupation sources.",
     "No literal Army entry and no period appointment or prior employer conclusively linked to the printed name. A similar name is not an approved variant.",
     "Obtain signed M., wartime location and first appointment, then consult period personnel or local employer records.",()),
 28:("Richard C Elmswiller",218,W,R,"Richard C./Richard Elmswiller; spelling clues, wartime unit and earlier work.",
     "No literal Army entry or independently linked early work. An unverified spelling variation does not establish branch, employer or a different surname.",
     "Verify signature and C., documented place and first duty before trying an alternate spelling or institution.",()),
 30:("Odd K Elnan",218,W,R,"Odd K./Odd Elnan, original Norwegian spellings, seafarer and early employer checks.",
     "No literal Army name. Searches of public wartime and Norwegian maritime context do not securely link an employer or vessel to the exact K. filing. Other Elnan forenames or initials are not corrections.",
     "Recover signed given names and period locality, then verify dates and capacity in the appropriate Norwegian or U.S. personnel or labour records.",()),
 31:("Thelma Elphand",218,W,R,"Thelma Elphand, alternate spacing and wartime government or civilian role.",
     "No literal Army name or reliable prior employment. Variant spelling and records of other Thelmas do not identify this unnumbered filing.",
     "Compare signed family name and dated place, earliest appointment and any employer on the original file.",()),
 32:("Weldon Elrod",218,W,I,"Weldon Elrod, full-name variants, Texas and other wartime leads; padded protected field.",
     "Two literal Army names, no padded-field hit, and no signed initial, first posting or period location independently select a candidate or earlier job.",
     "Identify the field type and full signed names, locality and dated duty; do not combine distinct Weldon names and civilian roles.",()),
 35:("Robert H Elston",218,F,I,"Robert H./Robert Elston, Army and early press plus civilian evidence.",
     "None of twelve literal Army names gives H., and one omits the middle. The 1934 page did not open and the available same-name material does not corroborate first duty or a pre-OSS employer.",
     "Obtain the signed full H., a dated Army or civilian appointment and place before adopting any occupational history.",()),
 38:("Robert L Elwell",218,F,I,"Robert L./Robert Elwell, indexed lieutenant and separate newspaper and service leads.",
     "One of ten literal Army names gives L., but no protected field or independently dated grade connects it to this original. The 1947 newspaper page could not be inspected.",
     "Find the signed full L., date of commission, branch and first posting. Do not borrow a claim from Robert N. Elwell.",()),
 41:("Robert G Emberg",219,W,I,"Robert G./Robert Emberg, exact protected Army field and period employer searches.",
     "No literal or exact field Army hit. Postwar and cemetery namesakes do not verify G., a first duty or chronological employment.",
     "Verify signed full G., field and earliest posting before seeking corroborated employment in the appropriate locality.",()),
 43:("Gilbert W Embury",219,W,I,"Gilbert W./Gilbert Embury, lieutenant colonel, possible roster and dated earlier job.",
     "The 1939 Guard roster identifies a Captain Gilbert W. Embury. The 1944 OSS award text gives E., and its officer field does not agree literally with the notably short index field. The postwar Senate identifies a Gilbert William Embury in Army Reserve Artillery but does not supply a direct crosswalk to the indexed field. The Guard assignment remains a candidate, not a verified posting on this profile.",
     "Compare the signed box 219 dossier, original award image and officer files, including field type, first active-duty posting and name. Ask also for the date and employer of any civilian work alongside Guard service.",("embury-guard","embury-award","embury-senate")),
 44:("Josephine Embury",219,W,R,"Josephine Embury, exact and variant spelling and period occupational records.",
     "No literal Army name or securely attributable wartime affiliation or employer. Shared surname does not establish a relation or work history with Gilbert.",
     "Confirm signed full name, first assignment and dated place before researching period work.",()),
 46:("Jennie Mayree Emerine",219,W,R,"Jennie Mayree/Jennie M. Emerine, variant first name and historical employer sources.",
     "No match in the literal full given-name Army census and no dated period work or attachment identified by independently corroborated name variants.",
     "Request signed name, date, place and first unit or civilian appointment; use those details before attaching earlier schooling or employment.",()),
}


def build(db,comparison,census,started,completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,PAGE) or datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Use the pinned inputs and ordered review interval.")
    pending=select_gaps(db,page=PAGE,limit=46)
    if (pending["people_matching"]!=26 or {p["row_in_page"] for p in pending["people"]}!=CENSUS.keys()
        or HOLDS.keys()|{36}!=CENSUS.keys()):
        raise ValueError("Recheck the remaining 26 profiles.")
    history=db.execute("""SELECT s.source_row_number,a.attempt_number,a.source_adapter,a.outcome,a.sources_reviewed
        FROM source_records s JOIN person_source_links USING(source_record_id) JOIN research_attempts a USING(person_id)
        WHERE s.source_page=? ORDER BY s.source_row_number,a.attempt_number""",(PAGE,)).fetchall()
    for r,want in CENSUS.items():
        c=census["counts_by_printed_row"][str(r)]
        outcome=DOUBLE_DISCOVERY.get(r,("candidate_found" if r in PRESS else "no_result",))
        if (sum(c.values()),c.get("middle_agrees",0),c.get("middle_absent",0))!=want or [
            (n,a,o,v) for row,n,a,o,v in history if row==r
        ]!=[(n,"loc",o,0) for n,o in enumerate(outcome,1)]:
            raise ValueError(f"Recheck the literal census and discovery history at {PAGE}/{r}.")
    compared={r["row"]:(r["comparison_basis"],r["shared_identifier"],len(r["matches"]))
              for r in comparison["rows"] if r["page"]==PAGE and r["row"] in CENSUS}
    if compared!=({r:("exact_eight_digit",False,0) for r in (13,19,41)} |
                  {r:("seven_digit_zero_padded_lead",False,0) for r in (10,15,32)}):
        raise ValueError("Recheck all exact and comparison-only Army nonmatches.")
    pair=db.execute("""SELECT s.source_row_number,p.person_id,length(s.serial_number_normalized),p.possible_duplicate_group
        FROM source_records s JOIN person_source_links USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE s.source_page=? AND s.source_row_number IN(13,14) ORDER BY 1""",(PAGE,)).fetchall()
    if ([(r,size) for r,_,size,_ in pair]!=[(13,8),(14,None)] or pair[0][1]==pair[1][1]
        or not pair[0][3] or pair[0][3]!=pair[1][3]):
        raise ValueError("Keep Ted and Theodore as independent original filings.")
    for r,ps in PRESS.items():
        found=db.execute("""SELECT c.candidate_url,c.match_assessment FROM source_records s
            JOIN person_source_links USING(source_record_id) JOIN candidate_matches c USING(person_id)
            WHERE s.source_page=? AND s.source_row_number=? AND c.candidate_type='source'""",(PAGE,r)).fetchall()
        if sorted(found)!=sorted(("http://www.loc.gov/resource/"+p,"unreviewed") for p in ps.split()):
            raise ValueError(f"Recheck saved press pointers at {PAGE}/{r}.")
    return document(db,started,completed)


def document(db,started,completed):
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=135",
             archival_identifier="RG 226, Entry A1-224, Boxes 217–219",
             locator="PDF page 135, original entries compared separately",
             rights_notes="The index is a finding aid. Protected identifiers remain private."),
        dict(army,key=P+"army",locator="Literal name counts and applicable private field comparisons; neither proves employment"),
    ]
    for k,url,title,creator,repo,date,locator,grade,archive in (
        ("ellis-article","https://sfreporter.com/archives/eyes/","For Your Eyes Only",None,
         "Santa Fe Reporter","2007-11-14","Same-name reference in the wartime officer section is not the subject of the reported service",
         C,None),
        ("stolaf-faculty","https://wp.stolaf.edu/norwegian/faculty-1888-today/","Faculty 1888–Today",
         "Department of Norwegian","St. Olaf College",None,"Norwegian Faculty roster: Andreas Elviken, 1922–1924",B,None),
        ("stolaf-history","https://wp.stolaf.edu/norwegian/history-of-norwegian-department/","History of Norwegian Department",
         "Department of Norwegian","St. Olaf College",None,"Staff narrative and academic-year lists for 1922–23 and 1923–24",B,None),
        ("temple-senate","https://www.govinfo.gov/content/pkg/GPO-CRECB-1930-pt5-v72/pdf/GPO-CRECB-1930-pt5-v72-5.pdf#page=6",
         "Congressional Record, Senate, March 7, 1930","United States Senate","Government Publishing Office",
         "1930-03-07","Printed p. 4898, list of Temple University faculty; names the history instructor in Philadelphia",A,None),
        ("temple-aha","https://www.historians.org/wp-content/uploads/2024/08/1940-Annual-Report.pdf#page=50",
         "Annual Report of the American Historical Association for the Year 1940","American Historical Association",
         "American Historical Association","1940","Printed p. 26, Scandinavia and the Problem of Neutrality; lists the paper on Sweden and Finland with Temple affiliation",B,None),
        ("temple-ahr","https://academic.oup.com/ahr/article-abstract/46/2/364/62793","Review of J. Hampden Jackson’s Finland",
         "Andreas Elviken","The American Historical Review","1941-01",
         "Vol. 46, no. 2, pp. 364–365; public author affiliation metadata names Temple University",C,"DOI 10.1086/ahr/46.2.364"),
        ("elviken-order","https://documents2.theblackvault.com/documents-5/OSS/Hayden_Sterling_Hamilton_John_Capt.pdf#page=67",
         "Personnel Assignment Order No. 23","Office of Strategic Services, European Theater of Operations",
         "Declassified OSS records, digital facsimile hosted by The Black Vault","1945-06-07",
         "PDF image 67, printed p. 2, paragraph 12; names the Research and Analysis civilian in an internal OSS transfer",A,None),
        ("embury-guard","https://worldwartwoveterans.org/wp-content/uploads/2020/10/National-Guard-of-the-State-of-%E2%80%93-Wisconsin-1939.pdf#page=41",
         "National Guard of the State of Wisconsin, 1939","Wisconsin National Guard",
         "World War Two Veterans, digitized contemporary roster","1939",
         "PDF image 41, printed p. 24; Troop A, First Squadron, 105th Cavalry, commissioned officers",A,None),
        ("embury-award","https://documents3.theblackvault.com/documents/jfkfiles/NARA-Oct2017/NARA-Nov-2017/104-10165-10120.pdf#page=71",
         "Office of Strategic Services: Battle Participation Awards","Office of Strategic Services",
         "National Archives JFK release, digital facsimile hosted by The Black Vault",None,
         "PDF image 71, Bronze Star award text; wartime name and protected officer field used only for identity comparison",A,"104-10165-10120"),
        ("embury-senate","https://www.govinfo.gov/content/pkg/GPO-CRECB-1956-pt6/pdf/GPO-CRECB-1956-pt6-6-1.pdf#page=97",
         "Congressional Record, Senate, 1956","United States Senate","Government Publishing Office","1956",
         "Printed p. 7581, Regular Army officer nominations; expanded name and Army Reserve Artillery",A,None),
    ):
        item=source(P+k,url,title,creator,repo,date,locator,grade)
        if archive:
            item["archival_identifier"]=archive
        docs.append(item)
    orgs=[dict(key=P+"temple",canonical_name="Temple University",historical_name="Temple University",
             organization_type="university",sector="academia_and_research",city="Philadelphia",
             state_or_region="Pennsylvania",country="United States",
             normalization_notes="The university is named directly; it is distinct from the separately indexed School of Chiropody."),
        dict(key=P+"stolaf",canonical_name="St. Olaf College",historical_name="St. Olaf College",
             organization_type="liberal arts college",sector="academia_and_research",city="Northfield",
             state_or_region="Minnesota",country="United States",
             normalization_notes="Use the institution's name; its Norwegian department is the subunit, not a separate employer.")]
    cases={}
    for r,(name,box,old,status,query,match,follow,context) in HOLDS.items():
        n=len(DOUBLE_DISCOVERY.get(r,(None,)))
        cases[r]=(name,box,old,n,"ambiguous" if status==I else "unresolved",status,None,
                  match,f"Box {box}: {follow}",("army",*context),[])
    cases[36]=(
        "Andreas Elviken",218,W,2,"high_confidence","documented_prewar_employer_found",None,
        "The official June 1945 order names Andreas Elviken as a civilian in OSS Research and Analysis assigned to the Norway mission. The uncommon exact name, independently documented academic work on Scandinavia and the Norwegian-language faculty record connect the scholar to the wartime identity. The order is an internal transfer, not an intake record.",
        "Box 218: request the initial hire or transfer, start date, and the signed employment history. Resolve the end of Temple employment and any intervening assignment; the 1945 order cannot answer either question.",
        ("army","elviken-order"),[
            result("stolaf","St. Olaf College","Member of the Norwegian department faculty","employment","high",B,
                   "1922–1924, academic-year precision","documented_prewar",
                   "St. Olaf College records Andreas Elviken on the faculty of its Norwegian department in 1922–24.",
                   "The faculty roster and department history agree on the appointment period; neither gives exact months or dates.",
                   ("stolaf-faculty","stolaf-history"),("elviken-order",),start="1922",end="1924",field="named",
                   location=("Northfield","Minnesota","United States")),
            result("temple","Temple University","Instructor in history (1930 listing)","employment","high",A,
                   "Teaching listed in March 1930; Temple affiliation separately attested in 1940 and January 1941",
                   "documented_prewar",
                   "The March 1930 Congressional Record lists Andreas Elviken as a Temple University history instructor. A 1940 program and a January 1941 review still identify him with Temple.",
                   "The 1930 record names the job. The later academic credits corroborate the institutional affiliation, not an unchanged rank, uninterrupted employment or an end date. No evidence places Temple immediately before his original OSS appointment.",
                   ("temple-senate",),("temple-aha","temple-ahr","elviken-order"),field="named",
                   location=("Philadelphia","Pennsylvania","United States")),
        ])
    bundle=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for a in bundle["research_attempts"]:
        row=int(a["key"].rsplit("-",1)[-1])
        query=HOLDS[row][4] if row in HOLDS else "Andreas Elviken, university teaching, Scandinavian scholarship, and OSS Research and Analysis order."
        a.update(query_text=f"p. {PAGE}/{row}: {query}",query_variant_type="archival_and_identity_followup",
                 rejection_reasons=cases[row][7])
        if row in PRESS:
            a["last_error_redacted"]=f"{len(PRESS[row].split())} saved newspaper page request(s) inaccessible; not counted as inspected."
    if (len(bundle["research_attempts"]),len(bundle["claims"]))!=(26,2):
        raise ValueError("Recheck first inspections and supported claims.")
    for d in bundle["sources"]:
        d["access_date"]=DATE
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
