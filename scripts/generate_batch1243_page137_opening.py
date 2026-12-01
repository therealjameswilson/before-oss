"""Record exact Army matches and earlier roles for Erkko, Ragueneau and Erdwurm."""
import argparse
from contextlib import closing
import csv
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.army_page_review import Case, RESERVE, build_exact_page
from scripts.count_army_name_candidates import literal_name_prefix
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps


PAGE = 137
P = "b1243-p137-open-"
DATE = "2026-12-01"
OUT = ROOT / "research/evidence-page137-opening_batch-1243_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1243_page137_opening.csv"
REVIEWER = "Before OSS: page 137 primary records and independently documented careers"
I, R, W, F = "needs_identity_review", "requires_archival_review", "in_progress", "candidate_found"
CASES = {
    1:Case("Quentin M Enos",221,"110742","830",occupation="Lumbermen, raftsmen or woodchoppers (historical unskilled category)",image=173,
           extra="The code gives a group, not a particular activity, logging firm or employer."),
    3:Case("Jerry E Ensign Jr.",221,"280842","993",layout=RESERVE,
           extra="The suffix and middle marker agree. The administrative code is not assigned a civilian status or an occupation."),
    4:Case("Jack M Entes",221,"021142","101",shared_field=True,
           extra="Preserve both independent index filings where the field is shared; inspect both signed forms."),
    5:Case("William F Entrekin Jr.",221,"140842","602",layout=RESERVE,
           occupation="Semiskilled bakery production, not elsewhere classified",image=173,
           extra="Only one literal card matches both middle and suffix. No bakery is named, and a directory entry without the suffix is not attributed."),
    8:Case("Alexander H Epperson",221,"101142","992",layout=RESERVE,occupation="Student",image=304,
           extra="The category does not name a school or date the earlier attendance."),
    10:Case("Clifford L Erb",221,"300142","245",occupation="Doormen",image=172,
            extra="The employer and precise civilian duties are unknown."),
    11:Case("Joseph A Ercole",221,"051142","497",occupation="Electrician",image=174,
            extra="No employing firm or date of work is given."),
    15:Case("Arthur H Erickson",221,"111143","101"),
    21:Case("Robert F Erickson",222,"020343","702"),
    32:Case("Louis G Ernisse",222,"020542","284",occupation="Janitors and sextons",image=172,
            extra="The card does not indicate which of the grouped roles or name an institution."),
}
CENSUS = {1:(1,1,0),3:(1,1,0),4:(1,1,0),5:(8,1,0),8:(2,1,0),9:(0,0,0),10:(1,1,0),11:(2,1,0),
          12:(1,0,0),15:(68,6,2),17:(68,1,2),21:(119,4,5),28:(0,0,0),32:(1,1,0)}
PRESS = {
    15:"sn82016181/1937-04-07/ed-1/?sp=2 sn97063183/1942-10-29/ed-1/?sp=8",
    17:"sn82016181/1937-04-07/ed-1/?sp=2 sn97063183/1942-10-29/ed-1/?sp=8",
    21:"sn89064914/1943-12-02/ed-1/?sp=4",
}
HOLDS = {
    15:("Six of 68 literal Army names give H. and two omit the middle. The exact field alone does not show the first posting or employer. The two saved newspaper pages were inaccessible.",
        "Verify signed H., dated first unit and an independent locality or work record before adopting the occupation."),
    21:("Four of 119 literal Army names give F. and five omit the middle. The exact field alone does not corroborate civilian work or the first posting. The saved newspaper page was inaccessible.",
        "Verify signed F., wartime locality and first appointment against an additional dated record."),
}


def build(db,comparison,census,card,started,completed):
    gaps=select_gaps(db,page=PAGE,limit=46)
    if gaps["people_matching"]!=45 or not CENSUS.keys() <= {p["row_in_page"] for p in gaps["people"]}:
        raise ValueError("Recheck the page 137 first-inspection selection.")
    if (card["payload_sha256"],card["army_records_audited"])!=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS) or card["matches"]!=[
        dict(name="ERDWURM GRAHAM",entry_date_code="260641",grade="PVT",occupation_code="068",
             layout="enlistment",birth="17",has_eight_digit_field=True)
    ]:
        raise ValueError("Recheck the single literal Erdwurm card against the pinned archive.")
    names=db.execute("SELECT source_row_number,last_name,first_name FROM source_records WHERE source_page=?",(PAGE,)).fetchall()
    eligible={str(r) for r,s,g in names if literal_name_prefix(s,g) is not None}
    counts=census["counts_by_printed_row"]
    if set(counts)!={str(r) for r,_,_ in names}:
        raise ValueError("Recheck all printed names before projecting names that fit the helper.")
    for r,want in CENSUS.items():
        x=counts[str(r)]
        if (sum(x.values()),x.get("middle_agrees",0),x.get("middle_absent",0))!=want:
            raise ValueError(f"Recheck the literal name results at {PAGE}/{r}.")
    if census["suffix_counts_by_printed_row"]!={"3":{"suffix_agrees":1,"both_agree":1},"5":{"suffix_agrees":1,"both_agree":1,"suffix_absent":7}}:
        raise ValueError("Recheck Ensign and Entrekin suffixes.")
    rows={v["row"]:v for v in comparison["rows"] if v["page"]==PAGE}
    if rows[17]["shared_identifier"] or rows[17]["matches"] or rows[17]["comparison_basis"]!="exact_eight_digit":
        raise ValueError("Recheck the Arthur C. exact-field nonmatch.")
    original=db.execute("""SELECT length(serial_number_normalized),notes_raw,rank_raw FROM source_records
                           WHERE source_page=? AND source_row_number IN (9,12) ORDER BY source_row_number""",(PAGE,)).fetchall()
    if [r[0] for r in original]!=[None,6] or original[0][1:]!=("French","Capt."):
        raise ValueError("Recheck the French captain and short officer field.")
    for r,ps in PRESS.items():
        found=db.execute("""SELECT c.candidate_url,c.match_assessment FROM source_records s
            JOIN person_source_links USING(source_record_id) JOIN candidate_matches c USING(person_id)
            WHERE s.source_page=? AND s.source_row_number=? AND c.candidate_type='source'""",(PAGE,r)).fetchall()
        if sorted(found)!=sorted(("http://www.loc.gov/resource/"+p,"unreviewed") for p in ps.split()):
            raise ValueError(f"Recheck saved press pointers at {PAGE}/{r}.")
    projected=dict(census,counts_by_printed_row={r:counts[r] for r in sorted(eligible)})
    b,decisions=build_exact_page(db,comparison=comparison,census=projected,page=PAGE,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date=DATE,started=started,completed=completed,review_after_loc_discovery=True)
    for r,(reason,action) in HOLDS.items():
        hit=rows[r]["matches"][0]
        pid=rows[r]["person_id"]
        cid,=db.execute("""SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
            AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND match_assessment='unreviewed'""",
            (pid,hit["record_ordinal"])).fetchone()
        u,= [v for v in b["person_updates"] if v["person_id"]==pid]
        a,= [v for v in b["research_attempts"] if v["person_id"]==pid]
        follow=f"Box {CASES[r].box}: {action}"
        u.update(identity_status="ambiguous",identity_evidence=reason,research_status=I,archival_review_priority="high",next_action=follow)
        a.update(research_notes=reason,rejection_reasons="Do not attribute the occupation or entry chronology from the held match.",next_action=follow)
        decisions=[(k,"plausible",reason) if k==cid else (k,s,m) for k,s,m in decisions]
    return documentary(db,b,decisions,started,completed)


def documentary(db,b,decisions,started,completed):
    docs=[]
    for k,url,title,creator,repo,date,loc,quality,archive in (
        ("erard-order","https://www.ordredelaliberation.fr/fr/compagnons/philippe-ragueneau",
         "Philippe Ragueneau",None,"Musée de l’Ordre de la Libération",None,
         "Aliases and dated biography: commercial work in Algeria, Special Detachment, BCRAA and later Jedburgh team",B,None),
        ("erard-an","https://rdf.archives-nationales.culture.gouv.fr/garance/entities/agent/050221/",
         "Philippe Ragueneau: archival authority record",None,"Archives nationales (France), Garance",None,
         "Biographical note links the French captain to a joint liaison team with Paul Cyr of OSS",
         A,"Archives nationales authority entry 050221"),
        ("erdwurm-oss","https://www.cia.gov/readingroom/docs/BISHOP%2C%20ROBERT%20%20%20VOL.%202_0008.pdf#page=57",
         "OSS headquarters record concerning Robert Bishop, volume 2",None,"CIA FOIA Electronic Reading Room",None,
         "PDF image 57; rank, wartime OSS attachment and matching numeric part of protected officer field; full field withheld",
         A,None),
        ("erdwurm-elia","https://www.elia.org.gr/userfiles/pdf_archieve/1945%203-1545%20Athens%2C%20Thessaloniki%2C%20OSS%20Base%2C%20ISLD%2C%20German%20Secret%20Police%2C%20%5B15%20pgs%5D%20226-210-WN13370%20%28Admin%29.pdf#page=12",
         "OSS Base, Athens and Thessaloniki: administrative records","Office of Strategic Services",
         "Hellenic Literary and Historical Archive",None,
         "PDF image 12, September 1944 chronology names Captain Graham Erdwurm, independently corroborating the OSS identity",
         A,"RG 226, Entry 210, WN 13370"),
        ("erkko-career","https://helda.helsinki.fi/server/api/core/bitstreams/0643d7b4-db36-4025-a708-a637b35ca499/content",
         "Eero O. Erkko – nationalisti-insinööri nuoressa tasavallassa","Niklas Jensen-Eriksen",
         "Tekniikan Waiheita; University of Helsinki repository copy","2022",
         "Vol. 40, no. 1, pp. 6–27; PDF images 6–7 (early chemistry work and Atlantic), 11 and 17 (state factories), 18–20 (Alko, Typpitoimisto, departure in 1941)",
         C,"DOI 10.33355/tw.119779"),
        ("erkko-oss","https://helda.helsinki.fi/server/api/core/bitstreams/10908bd5-a098-49b2-a490-78b1d420b5c7/content#page=7",
         "Cold War Finnish News Journalism: From Americanisation to Finlandisation","Jukka Kortti",
         "Mediehistorisk Tidsskrift; University of Helsinki repository copy","2022",
         "Printed p. 210, PDF image 7; names Eero O. Erkko in the United States as the OSS contact intermediary",
         C,None),
        ("erkko-portugal","https://www.arquivo.presidencia.pt/details?detailsType=Description&ht=carmona&id=195495",
         "Eero O. Erkko: industrial merit award file",None,"Arquivo Histórico da Presidência da República (Portugal)",
         "1939–1940","Catalogue identifies chemical engineer, secretary general and director of the Finnish nitrogen office; proposal and award dates",
         A,None),
    ):
        item=source(P+k,url,title,creator,repo,date,loc,quality)
        if archive:
            item["archival_identifier"]=archive
        docs.append(item)
    orgs=[dict(supplied_organization(db,k,i,n),key=P+k) for k,i,n in (
        ("army-us","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
    )]
    for k,name,hist,kind,sector,city,st,country,notes in (
        ("atlantic","Atlantic Refining Company","Atlantic Refining Company","oil and refining company","business_and_industry",
         "Philadelphia","Pennsylvania","United States","The historical company and refinery are named in the correspondence-based study; do not substitute later successors."),
        ("tkk","Teknillinen korkeakoulu (Helsinki)","Teknillinen korkeakoulu","technical university","academia_and_research",
         "Helsinki",None,"Finland","Historical Finnish name preserved; the assistant appointment is distinct from university attendance."),
        ("factory","Valtion Rikkihappo- ja Superfosfaattitehtaat","Valtion Rikkihappo- ja Superfosfaattitehtaat","state chemical manufacturer",
         "business_and_industry","Lappeenranta",None,"Finland","Use the state enterprise’s historical name; do not substitute later Kemira."),
        ("alko","Oy Alkoholiliike Ab","Oy Alkoholiliike Ab","state alcohol company","business_and_industry",
         None,None,"Finland","Use the historical 1932 name, not a retrospective employer substitution."),
        ("typpi","Typpitoimisto (Finnish Nitrogen Office)","Typpitoimisto","government planning office","federal_government",
         None,None,"Finland","The 1939 government office is not Typpi Oy, the company established in 1944."),
        ("special","Special Detachment (First British Army)","Special Detachment","Allied military detachment","military",
         None,None,None,"French detachment attached to the British First Army; affiliation is not British civilian employment."),
        ("bcraa","Bureau central de renseignements et d’action (Algiers)","Bureau Central de Renseignements et d'Action (BCRAA)",
         "wartime government intelligence bureau","federal_government","Algiers",None,"Algeria",
         "The Order’s biography names the Algiers assignment as BCRAA; the Archives nationales uses BCRA. Preserve the specific Algiers posting."),
        ("hec","École des hautes études commerciales","École des Hautes études commerciales (HEC)",
         "business school","academia_and_research",None,None,"France",
         "Student affiliation in the September 1939 mobilization chronology, not a position on the payroll."),
    ):
        orgs.append(dict(key=P+k,canonical_name=name,historical_name=hist,organization_type=kind,sector=sector,
                         city=city,state_or_region=st,country=country,normalization_notes=notes))
    cases={
        9:("Philippe Erard",221,W,1,"high_confidence","occupation_only_found",["Philippe Ragueneau","Erard"],
           "The Musée de l’Ordre de la Libération explicitly records Erard as Philippe Ragueneau’s alias and dates his captaincy in the joint team. The Archives nationales independently connects that French captain with U.S. OSS officer Paul Cyr. This establishes Allied collaboration, not U.S. OSS payroll status.",
           "Box 221: check when his first Allied attachment began and find an appointment or payroll record identifying the commercial employer in Algeria.",
           ("erard-an",),[
               result("bcraa","Bureau Central de Renseignements et d'Action (BCRAA)","French intelligence assignment","government_assignment","high",B,
                      "Assigned at Algiers in November 1943; London training from December","documented_prewar",
                      "The French official biography records Ragueneau’s BCRAA assignment at Algiers in November 1943 before he left for further training in London.",
                      "This assignment precedes the independently documented 1944 joint Allied team. The available records do not date his first individual OSS attachment.",
                      ("erard-order","erard-an"),start="1943-11",location=("Algiers",None,"Algeria")),
               result("special","Special Detachment","French junior officer in a detachment attached to the British First Army","military_assignment","high",B,
                      "Documented in 1942–43, before later Free French assignment and London training","documented_prewar",
                      "The French official biography places Ragueneau with the Special Detachment attached to the British First Army in 1942–43.",
                      "A military posting. It was followed by further French military duties, so it was not the immediate predecessor to the joint 1944 service.",
                      ("erard-order","erard-an")),
               result(None,None,"Commercial attaché (employer not identified)","employment","high",B,
                      "In Algeria after his release in late 1941 and before his Special Detachment service in 1942","documented_prewar",
                      "The French official biography records that he worked as a commercial attaché in Algeria.",
                      "The record does not identify an employer, a diplomatic ministry, or a precise last civilian date. The job is distinct from his earlier military mobilization and later assignments.",
                      ("erard-order",),("erard-an",),field="unnamed",location=(None,None,"Algeria")),
               result("hec","École des Hautes études commerciales (HEC)","Business student","student","high",A,
                      "Attendance documented at the time of September 1939 mobilization","documented_prewar",
                      "The Archives nationales and the Ordre de la Libération describe Ragueneau as an HEC student when he was mobilized in September 1939.",
                      "This was education, not employment. Neither source gives exact attendance dates or the date of his diploma.",
                      ("erard-an","erard-order"),location=(None,None,"France")),
        ]),
        12:("Graham Erdwurm",221,W,1,"high_confidence","occupation_only_found",None,
            "The OSS document released in the Bishop files agrees with the numeric part of the shorter officer field. The Greek archive records the same unusual name as an OSS captain. The pinned Army file has a single matching full-name card dated June 1941 with an enlisted field distinct from the later officer field.",
            "Box 221: request the service crosswalk, commissioning date, first OSS order, and a civilian statement naming the specific work and its employer.",
            ("erdwurm-oss","erdwurm-elia","tech"),[
                result("army-us","Army","Enlisted private","military_assignment","high",A,
                       "Army entry dated June 26, 1941; exact commission and transfer dates unknown","documented_prewar",
                       "The Army’s bulk record places Graham Erdwurm in the Army as a private in June 1941, before OSS was created.",
                       "The exact officer-field agreement is in the later OSS document, not in the early enlisted card. No intervening unit or direct transfer is inferred.",
                       ("army",),("erdwurm-oss","erdwurm-elia"),start="1941-06-26"),
                result(None,None,"Semiprofessional civilian occupation, not elsewhere classified","unknown","high",A,
                       "Category recorded at the June 1941 Army entry; actual dates of civilian work unknown","documented_prewar",
                       "The June 1941 Army entry records a broad semiprofessional civilian category.",
                       "The Code No. 30 category does not identify the actual profession, hiring organization or last employment date.",
                       ("army","codes"),("erdwurm-oss",)),
        ]),
        17:("Arthur C Erickson",221,F,1,"ambiguous",I,None,
            "One of 68 literal Army names gives C., and two omit the middle. The exact index field gives no hit. Both saved newspaper candidates were inaccessible and overlap a distinct Arthur H. filing.",
           "Box 221: verify signed full C., first post and independent wartime location; compare the Army file without borrowing another Arthur’s occupation.",
            ("army","tech"),[]),
        28:("Eero O Erkko",222,W,1,"high_confidence","documented_prewar_employer_found",["Eero Olavi Erkko"],
            "Kortti identifies the exact, distinctive Eero O. Erkko in the United States as the intermediary for an OSS contact. Jensen-Eriksen gives his full name, engineering work and 1941 U.S. move. The Portuguese archival entry independently identifies the same initials, technical profession and Finnish appointment. Do not transfer the roles of the earlier newspaper editor Eero Erkko or Eljas Erkko.",
            "Box 222: obtain the first OSS association date, capacity and signed U.S. occupation after moving in 1941. The European positions and the earlier Philadelphia job do not establish that later role.",
            ("army","erkko-oss"),[
                result("atlantic","Atlantic Refining Company","Refinery testing engineer","employment","high",C,
                       "Reported from early 1924 in Philadelphia; precise start and end dates not established","documented_prewar",
                       "Jensen-Eriksen uses Erkko’s letters to document his employment as a testing engineer at Atlantic Refining Company’s Philadelphia refinery.",
                       "This is the specifically named oil company and a paid technical job. His later appointments in Finland intervened before his 1941 return to the United States.",
                       ("erkko-career",),("erkko-oss",),start="1924",field="named",location=("Philadelphia","Pennsylvania","United States")),
                result("tkk","Teknillinen korkeakoulu","Chemistry assistant","employment","high",C,
                       "In the early 1920s, before his first Philadelphia job in 1924","documented_prewar",
                       "The career study records actual chemistry-assistant work at Teknillinen korkeakoulu before Erkko moved to Philadelphia.",
                       "The assistant appointment, not his technical degree, supports the employment relationship. No start date or later academic appointment is inferred here.",
                       ("erkko-career",),("erkko-oss",),field="named",location=("Helsinki",None,"Finland")),
                result("factory","Valtion Rikkihappo- ja Superfosfaattitehtaat","Research laboratory head","employment","high",C,
                       "Appointed in 1927; dismissal effective from April 1931","documented_prewar",
                       "The career study documents appointment to run the state sulphuric-acid factory’s research laboratory in 1927 and his dismissal when the central laboratory was closed.",
                       "Use the historical state enterprise. The later Alko and government positions prevent treating the factory as his immediate pre-OSS employer.",
                       ("erkko-career",),("erkko-oss",),start="1927",end="1931-04",field="named",
                       location=("Lappeenranta",None,"Finland")),
                result("alko","Oy Alkoholiliike Ab","Head of the purchasing department","employment","high",C,
                       "Appointed March 1932; end date not established here","documented_prewar",
                       "Jensen-Eriksen cites the contemporary appointment of Erkko as the purchasing department head at Oy Alkoholiliike Ab.",
                       "The 1932 newspaper notice supports the start and role; later affiliation elsewhere is not proof of the exact end of this job.",
                       ("erkko-career",),("erkko-oss",),start="1932-03",field="named",location=(None,None,"Finland")),
                result("typpi","Typpitoimisto","Director of the Finnish Nitrogen Office","government_assignment","high",A,
                       "Appointed in spring 1939; official corroboration in 1939–40","documented_prewar",
                       "Jensen-Eriksen dates Erkko’s appointment to direct the Nitrogen Office to 1939. Portugal’s 1939–40 award records corroborate his directorship.",
                       "This was a Finnish government planning office, not the company Typpi Oy, which was founded later. The sources do not establish an immediate transfer to OSS.",
                       ("erkko-portugal","erkko-career"),("erkko-oss",),start="1939",location=(None,None,"Finland")),
        ]),
    }
    partial=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for k,items in partial.items():
        if isinstance(items,list):
            b.setdefault(k,[]).extend(items)
    for d in b["sources"]:
        d["access_date"]=DATE
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        if r in PRESS:
            a["last_error_redacted"]=f"{len(PRESS[r].split())} saved newspaper page request(s) inaccessible; not counted as inspected."
    cl=next(c for c in b["claims"] if c["key"]==P+"12-2-claim")
    next(x for x in cl["sources"] if x["source_key"]==P+"codes")["locator_override"]="PDF image 304; category 0-68"
    if (len(b["research_attempts"]),len(b["claims"]),len(decisions))!=(14,17,10):
        raise ValueError("Recheck first inspections, claims and Army decisions.")
    return b,decisions


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census","erdwurm-card"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b,d=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                  json.loads(args.erdwurm_card.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",k,s,m,REVIEWER,b["bundle_version"]) for k,s,m in d)
