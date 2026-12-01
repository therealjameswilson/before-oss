"""Review exact Army results and document Manly Fleischmann's route to OSS."""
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

PAGE, DATE, P = 148, "2026-12-01", "b1260-p148-open-"
REVIEWER = "Before OSS: page 148 exact Army fields and Fleischmann's civilian and Navy chronology"
OUT = ROOT / "research/evidence-page148-opening_batch-1260_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1260_page148_opening.csv"
I, R, W, F = "needs_identity_review", "requires_archival_review", "in_progress", "candidate_found"
WPB = "https://www.govinfo.gov/content/pkg/GOVPUB-PR32_5000-47d7523761143ec5bc07fd1f5918ae2e/html/GOVPUB-PR32_5000-47d7523761143ec5bc07fd1f5918ae2e.htm"
CONGRESS = "https://www.govinfo.gov/content/pkg/GPO-CRECB-1969-pt25/pdf/GPO-CRECB-1969-pt25-1-3.pdf#page=42"
UB = "https://digital.lib.buffalo.edu/index.php/items/show/4329"
GAMECOCK = "https://historicnewspapers.sc.edu/lccn/2012218660/1952-03-07/ed-1/seq-1/"
EXACT = {
    1:Case("Robert H Flaherty",238,"040746","301",
           extra="The July 1946 card postdates OSS; no earlier date, disposition or civilian work is adopted from it."),
    5:Case("Bernard J Flanagan",238,"170144","475",alignment="surname_given_only",
           extra="Four of eleven literal names agree on J., but the exact-field card lacks J."),
    9:Case("Michael Edgar Flanagan",239,"160243","992",occupation="Student (Army civilian category)",image=304,
           extra="The compound given name agrees on the exact card; no school, degree or actual enrollment dates are shown."),
    10:Case("William C Flanagan",239,"290742","175",layout=RESERVE),
    11:Case("Forrest W Flanikan",239,"260244","590",alignment="name_conflict",
            extra="The surname difference is not reduced to a verified spelling variant."),
    14:Case("Harry Flater",239,"150842","650",occupation="Occupations in production of paint and varnish",image=173,
            extra="Both originals have the same protected field and link to the same active profile. The broad paint and varnish category does not name a company or imply an oil-company job."),
    15:Case("Harry Flater",239,"150842","650",
            extra="The two matched originals are already linked to the same profile; neither original is discarded and this is not a second career."),
    19:Case("John A Flecchia",239,"100942","677",occupation="Metal filer, grinder, buffer or polisher",image=174,
            extra="The dated category does not name an employer. A postwar directory cannot establish earlier employment."),
    21:Case("James F Fleck",239,"010944","229",occupation="Kitchen work outside a private household, not elsewhere classified",image=172,
            extra="The exact field and the only literal F. agree. The category does not establish whether the setting was a hotel, railroad, restaurant or ship."),
    26:Case("Henry C Fleisher",239,"180243","006"),
    27:Case("Paul Fleisher",239,"270443","426",occupation="Tailor",image=173,
            extra="The same-field card is the uninitialled Paul; two other literal candidates carry different additional initials. The category does not establish a shop or self-employment."),
    29:Case("Jack Fleishman",239,"270542","071",alignment="name_conflict",
            extra="No candidate exact-name comparison authorizes changing either original."),
    34:Case("Henry H Fleming Jr.",240,"250942","316"),
    37:Case("John T Fleming",240,"060841","097"),
    39:Case("Oma G Fleming",240,"281145","992",
            extra="The Army card expands G. to Gene, but the November 1945 date falls after OSS and cannot establish an earlier school."),
    44:Case("Blaine F Fletcher",240,"010942","841",occupation="Paper and pulp manufacturing occupations",image=173,
            extra="The only literal F. and the exact field agree. The historical paper and pulp category names no manufacturer or mill."),
    46:Case("Edward G Fletcher Jr.",240,"120343","402"),
}
COMMON = {10:(87,5),26:(2,2),34:(32,5),37:(239,15),46:(43,4)}
PRESS = {25:1,26:2,37:5}


def supplements(db,bundle,started,completed):
    docs = list(bundle["sources"])
    for key,url,title,creator,pub,date,locator,q in (
        ("wpb",WPB,"Handbook of Emergency War Agencies","Office of War Information",
         "U.S. Government Publishing Office","1943-03","Printed p. 39, War Production Board Office of the General Counsel: assistant general counsel",A),
        ("dulski",CONGRESS,"Manly Fleischmann Is Named to Head New York State Study of Grade, High School Roles",
         "Thaddeus J. Dulski","Congressional Record, U.S. Government Publishing Office","1969",
         "PDF image 42, printed p. 33458: wartime WPB role, followed by Navy commission and assignment to OSS in 1943",A),
        ("buffalo",UB,"Manly Fleischmann","Brenda K. Shelton","University at Buffalo Libraries",
         "1978-12-04","Oral history OH-8, item description identifies Fleischmann as an alumnus of University of Buffalo Law School; audio not transcribed here",B),
        ("gamecock",GAMECOCK,"Manly Fleischmann to Address Law Federation Monday",None,
         "The Gamecock; University of South Carolina Libraries","1952-03-07",
         "Image 1, says Harvard class of 1929 and law graduate of University of Buffalo",C),
        ("kahn","https://dokumen.pub/experiment-in-occupation-witness-to-the-turnabout-anti-nazi-war-to-cold-war-19441946-9780271022758.html",
         "Experiment in Occupation: Witness to the Turnabout","Arthur D. Kahn",
         "Pennsylvania State University Press","2004","Part II, Munich episode: the author knew former Austrian émigré Egon Fleck as an OSS civilian; no earlier employer identified",C),
        ("fleck-museum","https://www.nationalww2museum.org/war/articles/american-liberators-buchenwald",
         "American Liberators: Buchenwald",None,"The National WWII Museum",None,
         "Note 9, catalog location and full names on Egon W. Fleck and Edward A. Tenenbaum’s preliminary report dated April 24, 1945; wartime identity context",B),
    ):
        docs.append(source(P+key,url,title,creator,pub,date,locator,q))
    orgs = [dict(supplied_organization(db,key,oid,name),key=P+key) for key,oid,name in (
        ("wpb-org","92be7d87-ebc8-5b56-b469-380867bdafe1","War Production Board"),
        ("naval-reserve","1b90fcf6-604d-588b-8a30-7bb08c930c6f","United States Naval Reserve"),
        ("harvard","45ddf347-21c6-59f5-a8ae-517418adf941","Harvard University"),
        ("buffalo-org","aad9fad6-1e64-5b0a-8340-412e515d3a03","University of Buffalo"),
    )]
    cases = {
        16:("Asbjorn Ingem Flatoe",239,W,1,"unresolved",R,None,
            "The compound given names are printed together. No literal Army card and no corroborated earlier role under the original or exploratory accent variants; the original does not establish a nationality or a branch.",
            "Box 239: verify the signature and national-service record, then investigate maritime, local or institutional sources only as the file warrants.",
            ("army",),[]),
        20:("Egon W Fleck",239,W,1,"high_confidence",R,None,
            "A wartime colleague’s memoir identifies Egon Fleck as an Austrian émigré and OSS civilian. A museum citation gives the matching initial and the April 1945 report he co-authored. This independently agrees with both the distinctive printed name and civilian grade; no past job is named by either source.",
            "Box 239: request the dated application and occupational history; pursue the Warwick report as wartime identity context, not as preceding employment.",
            ("kahn","fleck-museum"),[]),
        25:("Manly Fleischmann",239,F,1,"high_confidence","verified_employer_found",None,
            "The distinctive name and printed lieutenant and U.S. Naval Reserve note agree with the congressional account naming Manly Fleischmann’s 1943 Navy commission and immediate OSS assignment. The contemporaneous federal handbook names the same person and his civilian government post.",
            "Box 239: verify the effective Navy commission and OSS orders and the date the War Production Board post ended. Obtain contemporary Buffalo bar and directory records before naming any earlier law firm.",
            ("wpb","dulski","buffalo","gamecock"),[
                result("wpb-org","War Production Board","Assistant general counsel","employment","high",A,
                       "Listed in March 1943; exact start and departure dates unknown","strongly_date_bounded",
                       "Manly Fleischmann was an assistant general counsel of the War Production Board before his 1943 Navy commission and OSS assignment.",
                       "March 1943 handbook and later congressional account support the sequence. This is his last documented civilian employer before Navy service; the job is not marked as an immediate civilian-to-OSS transfer.",
                       ("wpb","dulski"),field="named",last=True,location=("Washington","District of Columbia","United States")),
                result("naval-reserve","United States Navy","Commissioned naval officer","military_assignment","high",A,
                       "Commission and OSS assignment reported in 1943; effective day unknown","explicit_immediate",
                       "Fleischmann was assigned to OSS upon his Navy commission in 1943; the personnel index identifies his service as U.S. Naval Reserve.",
                       "The congressional account directly connects commissioning and assignment. It does not document a prior ship or duty station. The lieutenant grade is indexed, not necessarily the grade at commissioning.",
                       ("dulski",),("index",),start="1943",immediate=True),
                result("harvard","Harvard","Undergraduate student","student","medium",C,
                       "Graduated in 1929, according to the 1952 profile","documented_prewar",
                       "The University of South Carolina student newspaper reports that Manly Fleischmann graduated from Harvard in 1929.",
                       "One published biographical notice; contemporary Harvard degree records not examined. No Harvard employment is asserted.",
                       ("gamecock",),end="1929",location=("Cambridge","Massachusetts","United States")),
                result("buffalo-org","University of Buffalo Law School","Law student","student","high",B,
                       "Law training before wartime federal work; degree year not verified","documented_prewar",
                       "Fleischmann graduated from the University of Buffalo Law School.",
                       "The university archives identify him as an alumnus; the 1952 biographical notice records his graduation after Harvard. Student affiliation is not employment.",
                       ("buffalo","gamecock"),location=("Buffalo","New York","United States")),
            ]),
    }
    extra = assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    bundle["sources"] = extra.pop("sources")
    for key,items in extra.items():
        if isinstance(items,list):
            bundle.setdefault(key,[]).extend(items)


def build(db,comparison,census,context,started,completed):
    pin = (ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (context["payload_sha256"],context["army_records_audited"]) != pin:
        raise ValueError("Recheck pinned Army context.")
    counts,groups = census["counts_by_printed_row"],context["matches_by_printed_row"]
    if set(groups)!={str(r) for r in EXACT.keys()|{2,16,20,25}} or (
        any(len(v)!=sum(counts.get(k,{}).values()) for k,v in groups.items()) or
        any(groups[str(r)] for r in (9,16,20,25)) or groups["14"]!=groups["15"] or len(groups["14"])!=1
    ):
        raise ValueError("Recheck grouped card, compound given names and duplicated originals.")
    pending=select_gaps(db,page=PAGE,limit=46)
    expected = (EXACT.keys()-{15})|{16,20,25}
    if pending["people_matching"]!=45 or not expected <= {g["row_in_page"] for g in pending["people"]}:
        raise ValueError("Recheck page 148 research population.")
    twins=db.execute("""SELECT person_id,serial_number_normalized FROM source_records
        JOIN person_source_links USING(source_record_id)
        WHERE source_page=? AND source_row_number IN (14,15) ORDER BY source_row_number""",(PAGE,)).fetchall()
    if len(twins)!=2 or twins[0]!=twins[1] or not twins[0][1]:
        raise ValueError("Leave duplicate originals intact and verify pre-existing link.")
    # The exact-page helper expects its older single-given-token census;
    # the separate compound-name checks above preserve both no-hit results.
    if any(counts.get(str(r)) != {} for r in (9,16)):
        raise ValueError("Recheck compound names in the unfiltered census.")
    single_census=dict(census,counts_by_printed_row={k:v for k,v in counts.items() if k not in {"9","16"}})
    bundle,decisions=build_exact_page(db,comparison=comparison,census=single_census,page=PAGE,prefix=P,cases=EXACT,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True)
    duplicate=next(a for a in bundle["research_attempts"] if a["key"]==P+"attempt-15")
    bundle["research_attempts"].remove(duplicate)
    duplicate_updates=[u for u in bundle["person_updates"] if u["person_id"]==twins[0][0]]
    if len(duplicate_updates)!=2:
        raise ValueError("Recheck the two original links and one reviewed person.")
    bundle["person_updates"].remove(duplicate_updates[1])
    for r,(n,m) in COMMON.items():
        obs=counts[str(r)]
        if (sum(obs.values()),obs.get("middle_agrees",0))!=(n,m):
            raise ValueError(f"Recheck first and middle name counts at {PAGE}/{r}.")
        a=next(a for a in bundle["research_attempts"] if a["key"]==P+f"attempt-{r}")
        u=next(u for u in bundle["person_updates"] if u["person_id"]==a["person_id"])
        match=f"The exact field agrees, but {m} of {n} literal Army name results agree on the initial. No independently dated locality or unit connects that record to the indexed person. No occupation is assigned."
        action=f"Box {EXACT[r].box}: compare signed name and field, first posting and another independent period identifier before assigning earlier work."
        i=sorted(EXACT).index(r)
        decisions[i]=(decisions[i][0],"plausible",match)
        a.update(research_notes=match,rejection_reasons="Identity not independently corroborated.",next_action=action)
        u.update(identity_status="ambiguous",identity_evidence=match,research_status=I,
                 archival_review_priority="high",next_action=action)
    supplements(db,bundle,started,completed)
    for d in bundle["sources"]:
        d["access_date"]=DATE
    for a in bundle["research_attempts"]:
        if int(a["key"].rsplit("-",1)[1]) in PRESS:
            a["research_notes"] += " Saved press pointers were not treated as inspected."
    if (len(bundle["research_attempts"]),len(bundle["claims"]),len(decisions))!=(19,10,17):
        raise ValueError("Recheck exact research, claim and decision counts.")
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
