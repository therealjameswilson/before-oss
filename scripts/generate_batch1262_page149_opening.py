"""Document Flues and Fodor, qualify Floege, and review page 149 Army cards."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.army_page_review import RESERVE, Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

PAGE, DATE, P = 149, "2026-12-01", "b1262-p149-open-"
REVIEWER = "Before OSS: page 149 Army comparisons and Flues, Fodor, and Floege documentary evidence"
OUT = ROOT / "research/evidence-page149-opening_batch-1262_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1262_page149_opening.csv"
R, I, W = "requires_archival_review", "needs_identity_review", "in_progress"
FLUES = "https://digitalcollections.hoover.org/internal/media/dispatcher/331585/full#page=102"
FLUES_POST = "https://www.washingtonpost.com/archive/local/2003/03/15/abram-g-flues-dies-at-99/c6783506-fc23-4620-8438-c4907c739944/"
FODOR_BOOK = "https://www.finna.fi/Record/fikka.3973455"
FODOR_ARTICLE = "https://www.thedailybeast.com/the-cia-spy-who-reinvented-the-travel-guide/"
FODOR_OBIT = "https://www.latimes.com/archives/la-xpm-1991-02-20-mn-1746-story.html"
EXACT = {
    1:Case("John C Fletcher",240,"070645","992"),
    3:Case("Raymond W Fletcher",240,"020143","649",alignment="name_conflict",shared_field=True,
           extra="The field is shared elsewhere in the index and the returned card's name differs substantively. No date or occupation transfers."),
    7:Case("Andre Fleuridas",240,"151043","097",occupation="Managers and officials, not elsewhere classified",image=171,
           extra="The lone literal Army name and the exact field agree with the numbered Box 240 original. Neither the code nor this match is automatically attributed to the separate unnumbered Box 241 filing."),
    8:Case("Robert A Flick",240,"030641","732",alignment="name_conflict"),
    11:Case("Marvin S Flisser",240,"161142","031",preserve_status=R,prior_attempts=2,
            extra="This comparison rechecks an already inspected filing and leaves its existing assessments and prior findings intact."),
    25:Case("Richard C Floyd",241,"140443","992"),
    26:Case("Willard R Floyd",241,"310743","760"),
    30:Case("Edward J Flynn",241,"220542","475"),
    40:Case("James A Fogarty",241,"051242","031",layout=RESERVE),
    41:Case("James A Fogarty",241,"160141","999",alignment="name_conflict",
            extra="The other James A. Fogarty has a separately numbered original. Do not attribute the Reserve card to this filing."),
    42:Case("James Patrick Fogarty",241,"230944","017",alignment="name_conflict",
            extra="The compound given names appear together in the printed index; do not replace them with the conflicting exact-field name."),
    44:Case("Arnold H Fogel",242,"270542","401",occupation="Baker",image=173,
            extra="The only H. among three Army name hits agrees on the exact private field. The pre-OSS dated industry code does not name a bakery or establish ownership."),
}
COMMON = {1:(140,8),25:(22,2),26:(6,2),30:(100,33),40:(27,1)}
PRESS = {1:5,8:1,25:1,30:5,40:1}
DOC_ROWS = {6,10,13,27,37}


def documents(base):
    records = list(base)
    for key,url,title,creator,pub,date,loc,grade in (
        ("flues-oss",FLUES,"OSS board of officers survey interviews: Abram Gilmore Flues",
         "Office of Strategic Services","Hoover Institution Library & Archives","1944",
         "PDF image 102, interview XCV, printed p. 100: civilian attorney in Toledo; Army entry, transfers, and OSS entry",A),
        ("flues-post",FLUES_POST,"Abram G. Flues Dies at 99",None,"The Washington Post","2003-03-15",
         "Career paragraphs: law studies, Army Air Forces, British liaison and later OSS service",C),
        ("fodor-finna",FODOR_BOOK,"1936 … on the continent: the entertaining travel annual","Eugene Fodor (editor)",
         "National Library of Finland, Finna","1936","Publication and statement of responsibility: Aldor, London; edited by Eugene Fodor",B),
        ("fodor-farley",FODOR_ARTICLE,"The CIA Spy Who Reinvented the Travel Guide","David Farley",
         "The Daily Beast","2021-09-02","Early book chronology and subsequent wartime service; no early publishing employment contract",C),
        ("fodor-obit",FODOR_OBIT,"Eugene Fodor; Author of Tourist Guidebooks",None,"Los Angeles Times","1991-02-20",
         "Biographical paragraphs: first guide published in 1936; not evidence of an Aldor job",C),
        ("flo-museum","https://www.museedelaresistanceenligne.org/personnedetail.php?id=45174",
         "Ernest-Frédéric Floege",None,"Musée de la Résistance en ligne",None,
         "État civil: 1940 profession transporteur, Angers; wartime identity context with different initial",B),
        ("flo-mvr","https://mvr.asso.fr/floege/","Floege, Ernest Friedrich alias Paul",None,
         "Mémoire Vive de la Résistance",None,"Early biography: ran a transport firm in the Angers area before recruitment; institutional summary reports Army and OSS",C),
        ("flo-cars","https://www.memoresist.org/resistant/andre-rochard-jansen/","André Rochard Jansen",None,
         "Mémoire et Espoirs de la Résistance",None,"Wartime narrative names Ernest-Fred Floege as founder of the Angers road transport company Les Cars Siroux in the 1930s",C),
        ("flo-award","https://valor.defense.gov/Portals/24/Army%20DSC-%20WWII%20-%202020%2007%2002.pdf#page=50",
         "Distinguished Service Cross Recipients, World War II","U.S. Department of Defense","Military Awards for Valor",None,
         "PDF image 50: Ernst F. Floege, second lieutenant. Supports the candidate's wartime identity, not the printed middle initial",A),
        ("flint-orders","https://www.pbyrescue.org/Orders/reproductions/SO37.pdf#page=1",
         "Special Orders No. 37, Hamilton Field","U.S. Army Air Forces","Air-Sea Rescue historical archive","1944-02-06",
         "Image 1: Knute W. Flint as first lieutenant, Air Corps; not a verified crosswalk to Box 240",A),
        ("flint-forest","https://www.fs.usda.gov/sites/default/files/legacy_files/fire-management-today/058-2.pdf#page=18",
         "Fire Management Today, Volume 58 No. 2","U.S. Forest Service","U.S. Department of Agriculture","1998",
         "PDF image 18: retrospectively identifies Knute Flint in 1947 aviation work, not an earlier civilian employer",A),
    ):
        records.append(source(P+key,url,title,creator,pub,date,loc,grade))
    return records


def documentary(db,bundle,started,completed):
    final_docs=documents(bundle["sources"])
    orgs=[dict(supplied_organization(db,key,oid,name),key=P+key) for key,oid,name in (
        ("aaf","75a3a185-5c26-548b-8be6-9bcdf51bc4eb","United States Army Air Forces"),
        ("princeton","ad6bb38c-850a-50e4-b092-d33163c93875","Princeton University"),
        ("harvard-law","3d1888ab-d78e-5a6c-a6f9-b517448ae986","Harvard Law School"),
    )]
    orgs.append(dict(key=P+"cars-siroux",canonical_name="Les Cars Siroux",historical_name="les Cars Siroux",
        organization_type="road passenger transport company",sector="business_and_industry",city="Angers",country="France",
        normalization_notes="Historical company name reported by Mémoire et Espoirs de la Résistance. Legal registration and any successor have not been verified."))
    cases={
        6:("Andre Fleuridas",241,W,1,"ambiguous",I,None,
           "The Army card agrees with the separately numbered Box 240 original. The unnumbered Box 241 filing shares the distinctive printed name but no corroborating field, posting or locality establishes a link.",
           "Box 241: compare signed full names and assignments with Box 240. No merger or copying of the Army category without a second identifier.",
           ("army",),[]),
        10:("Knute Flint",240,W,1,"probable",I,None,
            "A 1941 Knute W. Army form and 1944 Air Corps orders are compatible with an earlier wartime officer candidate. The OSS original gives Captain and omits W., branch and a protected identifier. Later firefighting aviation does not name his earlier employer.",
            "Box 240: match signed full name, first appointment and unit with the original Air Corps orders. Find pre-service work only after that crosswalk.",
            ("army","flint-orders","flint-forest"),[]),
        13:("Ernest P Floege",240,W,1,"probable",I,None,
            "The rare name and Army officer/OSS record make the French transport operator Ernst or Ernest Friedrich Floege a plausible match. U.S. award records use F. and the French biography documents the alias Paul; that does not in itself explain the printed P. The December 1942 private-entry card and exploratory padded result do not supply an exact crosswalk.",
            "Box 240: compare signed full name, service identifiers and commission with the French defense file GR 16 P 226192. Verify registration and dates at Les Cars Siroux before strengthening the attribution.",
            ("army","flo-award","flo-mvr"),[
                result("cars-siroux","les Cars Siroux","Road transport company founder and operator","professional_affiliation","medium",C,
                       "Reported founded in the 1930s; transport work documented in 1940","documented_prewar",
                       "French historical sources identify the candidate Ernst or Ernest Friedrich Floege as a transport operator in Angers and associate him with the founding of Les Cars Siroux.",
                       "The 1940 profession and earlier company name come from separate French sources. Box 240 gives a different middle initial, and the company is not asserted as an immediate predecessor, salaried post or definitely assigned identity.",
                       ("flo-museum","flo-cars"),("flo-mvr","flo-award"),location=("Angers",None,"France")),
        ]),
        27:("Abram G Flues",241,W,1,"high_confidence","occupation_only_found",["Abram Gilmore Flues"],
            "The 1944 OSS interview expands the distinctive indexed name to Abram Gilmore Flues and identifies him as an Army air officer. An independent obituary describes the same transition and later advancement. The interview gives his own Army and OSS entry dates; the index rank may reflect a different date.",
            "Box 241: identify the actual Toledo law employer or practice and the parent unit from which he transferred on March 13, 1944. Check the original signed appointment and commission.",
            ("flues-oss","flues-post"),[
                result(None,None,"Attorney","employment","high",A,
                       "Before April 13, 1942 Army entry; start unknown","explicit_immediate",
                       "In his OSS interview, Abram Gilmore Flues described his earlier civilian work as an attorney in Toledo, Ohio.",
                       "The interview explicitly places his legal work in civilian life before Army entry. It gives neither employer nor evidence that he was self-employed.",
                       ("flues-oss",),field="unnamed",last=True,location=("Toledo","Ohio","United States")),
                result("aaf","Army Air Forces","Army Air Forces officer; previous North Africa and Italy assignment","military_assignment","high",A,
                       "Army entry April 13, 1942; OSS entry March 13, 1944","explicit_immediate",
                       "Flues reported Army entry in April 1942 and transfer from his earlier overseas Army outfit into OSS on March 13, 1944.",
                       "His OSS interview distinguishes the previous outfit from his new post but does not name its unit. The obituary identifies the Army Air Forces. His rank is described as captain at that stage, not necessarily the later rank indexed.",
                       ("flues-oss","flues-post"),start=None,end="1944-03-13",immediate=True),
                result("princeton","Princeton University","University student","student","medium",C,
                       "Degree before his prewar legal career; year not verified","documented_prewar",
                       "The obituary records a Princeton University degree before Flues's wartime service.",
                       "This is education, not documented employment; an original graduation record was not inspected.",
                       ("flues-post",),location=("Princeton","New Jersey","United States")),
                result("harvard-law","Harvard University’s law school","Law student","student","medium",C,
                       "Degree before his prewar legal career; year not verified","documented_prewar",
                       "The obituary records that Flues graduated from Harvard Law School.",
                       "The dated OSS interview identifies his prior law practice but not the graduation year. Student status is not paid work.",
                       ("flues-post",),("flues-oss",),location=("Cambridge","Massachusetts","United States")),
            ]),
        37:("Eugene Fodor",241,W,1,"high_confidence","occupation_only_found",None,
            "The historical account explicitly connects the distinctive indexed name, 1936 editor and wartime OSS work. Two literal Army cards use the name and vary in occupational code and birth year; the 1905-coded August 1942 writer entry is consistent with the published biography but the padded index field did not match, so no card date or immediate predecessor is assigned from it.",
            "Box 241: verify signed Army posting, OSS start and the actual contractual employer, if any, behind the prewar guide and correspondent work.",
            ("army","fodor-finna","fodor-farley","fodor-obit"),[
                result(None,None,"Travel guide editor","professional_affiliation","high",B,
                       "Credited on the 1936 edition","documented_prewar",
                       "Eugene Fodor edited the 1936 travel annual On the Continent, published in London by Aldor.",
                       "The National Library catalogue records Aldor as publisher and Fodor as editor. Those credits do not establish that Aldor was his employer or that he ran the later Fodor company before OSS.",
                       ("fodor-finna","fodor-farley","fodor-obit"),start="1936",location=("London",None,"United Kingdom")),
            ]),
    }
    extra=assemble(db,started,completed,final_docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    bundle["sources"]=extra.pop("sources")
    for key,items in extra.items():
        if isinstance(items,list):
            bundle.setdefault(key,[]).extend(items)


def build(db,comparison,census,context,started,completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (context["payload_sha256"],context["army_records_audited"])!=pin:
        raise ValueError("Recheck pinned Army context.")
    counts,groups=census["counts_by_printed_row"],context["matches_by_printed_row"]
    expected=EXACT.keys()|DOC_ROWS|{18,20,29,34}
    if set(groups)!={str(r) for r in expected} or any(len(v)!=sum(counts[k].values()) for k,v in groups.items()):
        raise ValueError("Recheck grouped card and census populations.")
    pending=select_gaps(db,page=PAGE,limit=46)
    targets=(EXACT.keys()-{11})|DOC_ROWS
    if pending["people_matching"]!=45 or not targets<={g["row_in_page"] for g in pending["people"]}:
        raise ValueError("Recheck page 149 first-inspection population.")
    variants={e["row"]:(e["comparison_basis"],len(e["matches"])) for e in comparison["rows"] if e["page"]==PAGE and e["row"] in {13,37}}
    if variants!={r:("seven_digit_zero_padded_lead",0) for r in (13,37)}:
        raise ValueError("Recheck the protected short-field hold.")
    if (groups["6"]!=groups["7"] or
        [(v["name"],v["entry_date_code"]) for v in groups["13"]]!=[("FLOEGE ERNEST F","281242")] or
        {v["entry_date_code"]:v["occupation_code"] for v in groups["37"]}!={"250842":"006","230942":"631"}):
        raise ValueError("Recheck Fleuridas, Floege and Fodor name and chronology holds.")
    links=db.execute("""SELECT COUNT(DISTINCT person_id) FROM person_source_links JOIN source_records USING(source_record_id)
           WHERE source_page=? AND source_row_number IN(6,7,40,41,42)""",(PAGE,)).fetchone()[0]
    if links!=5:
        raise ValueError("Keep originals with unproven links distinct.")
    # The case helper uses the single-token census; retain compound-name
    # comparison separately in the original context and pinned input.
    from scripts.count_army_name_candidates import literal_name_prefix
    eligible={str(r) for r,s,g in db.execute("SELECT source_row_number,last_name,first_name FROM source_records WHERE source_page=?",(PAGE,))
              if literal_name_prefix(s,g) is not None}
    single=dict(census,counts_by_printed_row={k:v for k,v in counts.items() if k in eligible})
    bundle,decisions=build_exact_page(db,comparison=comparison,census=single,page=PAGE,prefix=P,cases=EXACT,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True)
    for r,(n,m) in COMMON.items():
        info=counts[str(r)]
        if (sum(info.values()),info.get("middle_agrees",0))!=(n,m):
            raise ValueError(f"Recheck Army-name counts at {PAGE}/{r}.")
        a=next(a for a in bundle["research_attempts"] if a["key"]==P+f"attempt-{r}")
        u=next(u for u in bundle["person_updates"] if u["person_id"]==a["person_id"])
        note=f"The exact field and printed initial agree, but {m} of {n} Army names give that initial. No independent dated locality, unit or work record is tied to this particular filing."
        if r==40:
            note+=" Do not unite it with the other separately numbered James A. Fogarty filing or with James Patrick Fogarty."
        action=f"Box {EXACT[r].box}: verify the signed full name, first posting and an independent period identifier before assigning earlier work."
        i=sorted(EXACT).index(r)
        decisions[i]=(decisions[i][0],"plausible",note)
        a.update(research_notes=note,rejection_reasons="No second independent identity corroboration.",next_action=action)
        u.update(identity_status="ambiguous",identity_evidence=note,research_status=I,
                 archival_review_priority="high",next_action=action)
    press=dict(db.execute("""SELECT s.source_row_number,COUNT(*) FROM candidate_matches c JOIN person_source_links USING(person_id)
        JOIN source_records s USING(source_record_id) WHERE source_page=? AND candidate_type='source'
        AND match_assessment='unreviewed' GROUP BY 1""",(PAGE,)))
    if {r:n for r,n in press.items() if r in EXACT}!=PRESS:
        raise ValueError("Recheck saved press pointers.")
    documentary(db,bundle,started,completed)
    for s in bundle["sources"]:
        s["access_date"]=DATE
    for a in bundle["research_attempts"]:
        if int(a["key"].rsplit("-",1)[1]) in PRESS:
            a["research_notes"]+=" Saved newspaper pointers were not counted as inspected."
    if (len(bundle["research_attempts"]),len(bundle["claims"]),len(decisions))!=(17,8,12):
        raise ValueError("Recheck review and finding totals.")
    return bundle,decisions


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census","context"):
        cli.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        cli.add_argument("--"+flag,required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                               json.loads(args.context.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,status,note,REVIEWER,bundle["bundle_version"]) for cid,status,note in decisions)
