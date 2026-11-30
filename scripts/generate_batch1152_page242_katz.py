"""Page 242 archival bridge for Katz and Katzki, and a withheld Katcher lead."""
import argparse
import csv
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1152-p242-katz-"
OUT = ROOT / "research/evidence-page242-katz-katzki-katcher_batch-1152_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1152_katzki.csv"
REVIEWER = "Before OSS archival reviewer"
KATZ = "4a9422e1-b804-5a1f-a2d9-fe0528262925"
KATZKI = "69fd289d-fb61-56ac-8f39-9aca421d69e5"
KATCHER = "15219e20-6625-5397-a2a3-e69ac7c5e839"
ARMY_CANDIDATE = "230c7ad8-31a0-504f-9ddf-4d0f13e8422a"
H, Q = "high_confidence", "probable"
ROWS = {KATZ: (30,393,"Milton","Katz"), KATZKI: (32,394,"Herbert","Katzki"), KATCHER: (8,393,"David","Katcher")}
MATCH = {
    KATZ: ("The index prints Lt Cmdr Milton Katz. The Truman Library interview explicitly places this Milton Katz in the Navy on OSS duty, "
           "and Harvard's named interview-based account gives the WPB and combined-board-to-Navy sequence. The March 1943 federal handbook "
           "confirms the two civilian roles together. Other same-name Army entries do not match this naval career."),
    KATZKI: ("The Box 394 index agrees with the sole compatible Herbert Katzki Army entry on exact distinctive name and nonshared protected field. "
             "The Army date of December 31, 1943 agrees with the JDC archive's late-1943 draft account. A December 2 letter signed by the JDC "
             "employee and government records independently establish his name and relief chronology."),
    KATCHER: ("A civilian editor with the uncommon name was at the Naval Ordnance Laboratory before Army service according to two obituaries. "
              "The index lacks a rank or protected field, "
              "and the compatible name-only Army lead and later editing history do not link the editor to this particular OSS file."),
}
ACTION = {
    KATZ: "Check naval appointment and first OSS orders in Box 393 and Board payroll dates to date the transition and distinguish the two civilian posts.",
    KATZKI: "Check Box 394 against the JDC leave and Army detailing orders and the War Refugee Board papers. Resolve the first OSS date and whether federal assignments overlapped.",
    KATCHER: "Compare the signed name and chronology in Box 393 against Army Signal Corps service and naval laboratory personnel records before assigning an employer.",
}


def validate_scope(db, comparison, census):
    targets = db.execute("""
        SELECT p.person_id,r.source_row_number,r.box_number,r.first_name_raw,r.last_name_raw,p.research_status
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE r.source_page=242 AND r.source_row_number IN (8,30,32)
    """).fetchall()
    if set(targets) != {(pid,*row,"not_started") for pid,row in ROWS.items()}:
        raise ValueError("The three Box 393–394 first-review targets have changed")
    if (comparison["payload_sha256"],comparison["source_records_scanned"],census["payload_sha256"],
        census["army_records_audited"],census["source_page"]) != (ARMY_BULK_SHA256,ARMY_BULK_RECORDS,ARMY_BULK_SHA256,ARMY_BULK_RECORDS,242):
        raise ValueError("Use the pinned Army data and the page 242 name check")
    row, = [r for r in comparison["rows"] if r["page"]==242 and r["row"]==32]
    match, = row["matches"]
    candidate, = db.execute("SELECT person_id,evidence_json FROM candidate_matches WHERE candidate_match_id=?",(ARMY_CANDIDATE,)).fetchall()
    private=json.loads(candidate[1])
    if (row["person_id"]!=KATZKI or candidate[0]!=KATZKI or row["shared_identifier"]
        or row["comparison_basis"]!="exact_eight_digit" or match["name_alignment"]!="name_agrees"
        or match["army_entry_date_code"]!="311243" or private["source_record_id"]!=row["source_record_id"]
        or private["bulk_record_ordinal"]!=match["record_ordinal"]
        or census["counts_by_printed_row"]["32"]!={"middle_not_required":1}
        or census["counts_by_printed_row"]["8"]!={"middle_agrees":1}):
        raise ValueError("The reviewed Katzki Army bridge or the Katcher name-only lead has changed")


def build():
    def src(tag,*args,**kw):
        return dict(source(P+tag,*args),**kw)

    idx,army,tech,_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=242",locator="Printed p. 242, rows 8, 30 and 32",
             archival_identifier="RG 226, Entry A1-224, Boxes 393–394",rights_notes="Index fields preserved; full protected numbers not quoted."),
        dict(army,key=P+"army",locator="Pinned ASNEF.FIN.DAT; Katzki December 31, 1943 exact field; Katcher name-only discovery, identifiers omitted"),
        dict(tech,key=P+"tech",locator="PDF images 44–46, enlistment date and civilian occupation fields"),
        src("wpb","https://www.govinfo.gov/content/pkg/GOVPUB-PR32_5000-47d7523761143ec5bc07fd1f5918ae2e/html/GOVPUB-PR32_5000-47d7523761143ec5bc07fd1f5918ae2e.htm",
            "Handbook of Emergency War Agencies","United States Office of War Information","U.S. Government Printing Office","1943-03",
            "War Production Board, General Counsel's Office; and Combined Production and Resources Board member and staff list",A),
        src("crimson","https://www.thecrimson.com/article/1959/4/16/world-war-ii-faculty-plays-key/",
            "World War II: Faculty Plays Key Role",None,"The Harvard Crimson","1959-04-16",
            "Harvard Men Vital; Katz's appointments and the sequence to the Navy and OSS",C),
        src("katz-oh","https://www.trumanlibrary.gov/library/oral-histories/katzm","Milton Katz Oral History Interview",
            "Milton Katz; interviewer Richard D. McKinzie","Harry S. Truman Presidential Library and Museum","1975-07-25",
            "Discussion of V-E Day and of prior work at the War Production Board",A),
        src("katz-hls","https://hls.harvard.edu/historical-faculty/milton-katz-1907-1995/","Milton Katz (1907–1995)",
            "Harvard Law School","Harvard Law School Faculty Bibliography",None,"Faculty notes and education; early teaching and government work",B),
        src("katz-papers","https://www.trumanlibrary.gov/library/personal-papers/milton-katz-papers","Katz, Milton: Papers",
            "Harry S. Truman Presidential Library and Museum","National Archives",None,"Biographical introduction and wartime legal papers",B),
        src("jdc","https://archives.jdc.org/our-collections/finding-aids/oral-history-collection/subcollections-1-3/",
            "Oral History Collection: Herbert Katzki papers","JDC Archives","American Jewish Joint Distribution Committee Archives",None,
            "Record groups Katzki, Herbert, 1976 and 1968–1983; archival career chronology and wartime move to Army",B),
        src("lisbon","https://magrab.co.il/wp-content/uploads/2020/09/%D7%93%D7%95%D7%97-%D7%A2%D7%9C-%D7%A6%D7%90-1942.pdf",
            "Herbert Katzki to the American Joint Distribution Committee in New York","Herbert Katzki",
            "American Joint Distribution Committee, Lisbon; digitized correspondence", "1943-12-02",
            "Letter dated December 2, 1943 on Lisbon AJDC letterhead; signed Herbert Katzki",A),
        src("wrb","https://www.fdrlibrary.org/documents/356632/390886/findingaid_warrefugeeboard.pdf/1262ee25-a36c-4bd9-a6ed-093b2dc82157",
            "Records of the War Refugee Board","Franklin D. Roosevelt Presidential Library","National Archives",None,
            "Herbert Katzki files and named staff correspondence; does not date OSS entry",A),
        src("diary","https://fraser.stlouisfed.org/archival-collection/diaries-henry-morgenthau-jr-6880/volume-811-635395/content/fulltext/morgenthau-diaries-1107",
            "Diaries of Henry Morgenthau, Jr., vol. 811 part 1","U.S. Treasury Department; War Refugee Board",
            "Franklin D. Roosevelt Presidential Library; FRASER","1945-01",
            "January 19 cable to the embassy at Ankara for Katzki, from the War Refugee Board",A),
        src("berger","https://www.raoulwallenberg.net/wp-content/files_mf/3107.pdf","Stuck in Neutral: The Reasons Behind Sweden's Passivity in the Raoul Wallenberg Case",
            "Susanne Berger","International Raoul Wallenberg Foundation copy",None,
            "Note 83, discusses Katzki and cites a March 7, 1944 War Refugee Board conference record; not an appointment order",C),
        src("katcher-post","https://www.washingtonpost.com/archive/local/2002/06/04/obituaries/6bf684fd-9bf2-49de-9301-1f422a63bff8/",
            "Obituaries: David Katcher",None,"The Washington Post","2002-06-04",
            "Named entry, early naval laboratory editing and later work; candidate only",C),
        src("katcher-town","https://cms2.revize.com/revize/somerset/Documents/Communications/Town%20Journal/2002/June%202002%20Journal.pdf",
            "Town Journal, June 2002: David Katcher",None,"Town of Somerset","2002-06",
            "Obituary, pre-Army editor at the Naval Ordnance Laboratory; candidate only",C),
        src("katcher-aip","https://physicstoday.aip.org/news/editorial-1760372287613",
            "Editorial, Physics Today inaugural issue","David A. Katcher","American Institute of Physics","1948-05",
            "Printed page 3; initialized author, postwar editorial work not attributed as a pre-OSS employer",A),
    ]
    orgs=[]

    def org(tag,name,historical,kind,sector,id=None,aliases=(),city=None,state=None,dates=None,notes=None):
        orgs.append(dict(key=P+tag,organization_id=id,canonical_name=name,historical_name=historical,
                         aliases=list(aliases),organization_type=kind,sector=sector,city=city,state_or_region=state,country="United States",
                         active_dates=dates,normalization_notes=notes))

    org("wpb","War Production Board","War Production Board","federal wartime production agency","federal_government",
        "92be7d87-ebc8-5b56-b469-380867bdafe1",("WPB",),dates="1942-1945",notes="Government assignment remains separate from private employment.")
    org("combined","Combined Production and Resources Board","Combined Production and Resources Board","wartime intergovernmental board",
        "federal_government",notes="The handbook identifies Katz as executive officer and simultaneously as WPB solicitor. It does not establish a separate payroll.")
    org("navy","United States Navy","United States Navy","military service","military","3960fa8e-a551-56cf-8305-b2b9e4961b9d")
    org("hls","Harvard Law School","Harvard Law School","law school","academia_and_research","3d1888ab-d78e-5a6c-a6f9-b517448ae986",
        ("Harvard Law",),"Cambridge","Massachusetts",notes="Existing canonical organization reused. Christ J. Petrow's relationship is student status, not employment.")
    org("jdc","American Jewish Joint Distribution Committee","American Jewish Joint Distribution Committee","humanitarian relief organization",
        "labor_nonprofit_and_religion","327d018c-0bde-5d37-928a-fc4b23a81846",("Joint Distribution Committee","JDC","the Joint"),
        "New York","New York","Active by 1914",
        "The historical name used by the institutional sources is preserved. The organization is modeled as a civilian nonprofit employer, not as a government or military assignment.")
    org("army","United States Army","U.S. Army","military service","military","d302194c-74c0-5a52-9835-94c9b414540c",
        notes="Existing service branch. No more specific unit is inferred.")

    aff, claims=[],[]
    S, CT="supports","context_only"

    def add(pid,tag,org_tag,wording,relation,title,precision,statement,timing,refs,quality=A,conf="high",
            basis="documented_prewar",kind="other_pre_oss_affiliation",immediate=False,last=False,start=None):
        row,box,_,_=ROWS[pid]
        key=P+tag
        vis={"high":"published","medium":"publish_qualified","low":"withheld_low_confidence"}[conf]
        if relation:
            aff.append(dict(key=key,person_id=pid,organization_key=P+org_tag,organization_name_as_found=wording,
                            role_title=title,relationship_type=relation,employer_name_status="named" if relation=="employment" else None,
                            start_date=start,date_precision=precision,immediate_pre_oss=immediate,last_civilian_pre_service=last,
                            pre_oss_temporal_basis=basis,identity_confidence=H,claim_confidence=conf,source_quality=quality,
                            publication_status=vis,research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key if relation else None,
                           claim_type=kind,claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=MATCH[pid],
                           match_notes=MATCH[pid],temporal_assessment=timing,source_quality=quality,claim_confidence=conf,publication_status=vis,
                           sources=[dict(source_key=P+"index",support_type=CT,locator_override=f"Printed p. 242, row {row}, Box {box}"),
                                    *[dict(source_key=P+t,support_type=s) for t,s in refs]]))

    add(KATZ,"wpb-solicitor","wpb","War Production Board","employment","Solicitor",
        "Listed in March 1943; dates of appointment and departure unresolved",
        "The last identified civilian employer before Katz's wartime Navy service was the War Production Board, where he was solicitor.",
        "The March 1943 federal handbook gives his title and records the concurrent combined-board office. "
        "The interview-based Harvard account places the two roles before joining the Navy. Neither an exact departure date nor a second employer is inferred.",
        (("wpb",S),("crimson",S),("katz-oh",CT),("katz-papers",CT)),kind="last_civilian_pre_service",last=True)
    add(KATZ,"cprb","combined","Combined Production and Resources Board","government_assignment","U.S. executive officer",
        "Listed in March 1943, concurrently with WPB office",
        "Katz also held the U.S. executive-officer post on the Combined Production and Resources Board before Navy service.",
        "The federal handbook gives the concurrent WPB title. The evidence does not establish a second paycheck or a separate final employer.",
        (("wpb",S),("crimson",S)))
    add(KATZ,"navy-path","navy","Navy","military_assignment","Naval officer assigned to OSS",
        "Navy entry reported in 1943; first OSS duty date and predecessor unit unverified",
        "Katz entered the OSS through wartime Navy service.",
        "The 1959 Harvard article puts Navy entry after his civilian board responsibilities and links it to his OSS assignment. "
        "His later testimony confirms Navy and OSS service together, not a separate intervening Navy post.",
        (("crimson",S),("katz-oh",S)),basis="probable_immediate",kind="immediate_pre_oss_affiliation",immediate=True)
    add(KATZ,"hls-faculty","hls","Harvard Law School","employment","Lecturer on law, then professor of law",
        "Lecturer 1939–40 and professor from 1940 as listed; wartime leave not dated",
        "Katz's earlier academic employment was teaching law at Harvard Law School.",
        "Harvard distinguishes his teaching appointments from his earlier degrees. No continuous teaching is inferred during military duty.",
        (("katz-hls",S),("katz-papers",S)),quality=B,start="1939")
    add(KATZKI,"jdc-before-army","jdc","American Joint Distribution Committee","employment","Assistant to executive director; later European relief staff",
        "Joined in 1936; documented in Lisbon December 2, 1943; exact leave date unknown",
        "Katzki worked for the American Jewish Joint Distribution Committee before he entered the Army in December 1943.",
        "JDC's finding aid dates the 1936 appointment and later European work. The December 2, 1943 letter confirms work in Lisbon before "
        "the dated December 31 Army entry. No resignation or direct move from JDC into OSS is assumed.",
        (("jdc",S),("lisbon",S),("army",CT),("tech",CT)),kind="last_civilian_pre_service",last=True,start="1936")
    add(KATZKI,"jdc-eurexco","jdc","JDC, European Executive Council (EUREXCO)","employment","Secretary, European Executive Council",
        "Early war Paris assignment; exact start and end unknown",
        "Katzki served as secretary of the Joint Distribution Committee's European Executive Council in Paris.",
        "The archival chronology places him in Paris after earlier work in Amsterdam and Brussels and before Lisbon. This is a role within JDC, not a distinct employer.",
        (("jdc",S),("lisbon",CT)),quality=B,conf="medium")
    add(KATZKI,"army-entry","army","U.S. Army","military_assignment","Army entrant, recorded grade Private",
        "Army entry dated December 31, 1943; subsequent orders unreviewed",
        "Katzki entered the Army on December 31, 1943.",
        "The Army entry is corroborated by the JDC account. The index lists no grade, and the entry grade is not converted to an OSS rank. The first date of OSS work is unknown.",
        (("army",S),("jdc",S),("tech",CT)),basis="temporal_relation_uncertain",conf="medium",start="1943-12-31")
    add(KATZKI,"wrb-context",None,None,None,None,None,
        "Katzki is documented on detached service to the War Refugee Board. The order of that posting and his first OSS assignment has not been established.",
        "JDC records and contemporaneous Treasury correspondence identify the refugee-board work. The separately cited discussion of overlapping "
        "responsibilities does not supply a dated OSS appointment. Do not treat the board as the last civilian employer or immediate predecessor.",
        (("jdc",S),("diary",S),("wrb",CT),("berger",CT)),kind="identity",basis="temporal_relation_uncertain",conf="medium")
    add(KATCHER,"editor-candidate",None,None,None,None,None,
        "A same-name editor worked at the Naval Ordnance Laboratory before Army duty; his connection to the indexed OSS record is unverified.",
        "The laboratory job is explicitly earlier in the editor's own biography. The later publication and the name-only Army result do not tie that career to the OSS filing.",
        (("katcher-post",S),("katcher-town",S),("katcher-aip",CT),("army",CT)),quality=C,conf="low",kind="occupation")

    updates=[
        dict(person_id=KATZ,identity_status=H,identity_evidence=MATCH[KATZ],research_status="verified_employer_found",
             archival_review_priority="medium",manual_review_required=True,next_action=ACTION[KATZ]),
        dict(person_id=KATZKI,identity_status=H,identity_evidence=MATCH[KATZKI],research_status="verified_employer_found",
             archival_review_priority="medium",manual_review_required=True,next_action=ACTION[KATZKI]),
        dict(person_id=KATCHER,identity_status=Q,identity_evidence="The index provides an initialized name but no rank or independent matching field. A civilian career has not been securely linked.",
             research_status="needs_identity_review",archival_review_priority="high",manual_review_required=True,
             next_action="Check the original personnel file for a signed name, earlier work, and independent identifiers."),
    ]
    cases=(
        (KATZ,6,"1943 official handbook, War Production Board and Combined Production and Resources Board; Truman interview, Harvard law and wartime Navy/OSS chronology",
         "No independent civilian contract or exact date for the concurrent board role; no unverified Navy unit or later Marshall Plan work is assigned."),
        (KATZKI,8,"Exact Army comparison; 1936 JDC appointment and December 1943 Lisbon letter; War Refugee Board correspondence and possible OSS overlap",
         "A wartime government role does not by itself supply an OSS transition or overthrow the earlier JDC evidence."),
        (KATCHER,5,"Initialized name and exact search variants; scientific journal, Navy laboratory and Army discovery; two obituaries",
         "No direct link from the attractive prewar laboratory lead to the Box 393 file. Physics Today is postwar."),
    )
    attempts=[
        dict(key=P+f"review-{ROWS[pid][0]}",person_id=pid,source_adapter="manual_primary_source_review",
             attempt_number=1,started_at=DATE+"T11:42:00-05:00",completed_at=DATE+"T11:49:00-05:00",
             query_text=f"Printed p. 242/{ROWS[pid][0]}, Box {ROWS[pid][1]}; {ROWS[pid][2]} {ROWS[pid][3]}; {query}.",
             query_variant_type="archival_career_and_exact_or_denied_bridge",outcome="source_reviewed",
             sources_reviewed=read,research_notes=MATCH[pid],rejection_reasons=rejected,next_action=ACTION[pid],research_agent_version=P+"v1")
        for pid,read,query,rejected in cases
    ]
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(s,access_date=DATE) for s in docs],
                organizations=orgs,affiliations=aff,claims=claims,person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--comparison",type=Path,required=True)
    parser.add_argument("--census",type=Path,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        validate_scope(db,json.loads(args.comparison.read_text()),json.loads(args.census.read_text()))
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerow(("candidate_match",ARMY_CANDIDATE,"accepted",MATCH[KATZKI],REVIEWER,bundle["bundle_version"]))
