"""Record the remaining source reviews of page 123, including wartime-era authorship and education."""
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

P = "b1214-p123-closeout-"
OUT = ROOT / "research/evidence-page123-closeout_batch-1214_2026-12-01.json"
I,R = "needs_identity_review","requires_archival_review"
OLD_CANDIDATE = {3,14,17,18,22,30,42}

# Literal comparisons were checked in the pinned Army population, not a roster of every service branch.
# The third numeric value counts records missing a printed middle marker.
CENSUS = {
    1:(1,1,0),2:(9,1,0),3:(3,0,0),4:(0,0,0),5:(0,0,0),6:(0,0,0),7:(0,0,0),8:(14,4,0),
    10:(0,0,0),12:(15,1,2),14:(33,6,2),15:(1,0,1),16:(1,0,1),17:(143,16,9),18:(3,0,0),
    19:(4,0,0),20:(0,0,0),22:(11,0,0),29:(0,0,0),30:(6,3,1),31:(1,0,1),33:(0,0,0),34:(7,0,0),
    37:(0,0,0),38:(0,0,0),41:(0,0,0),42:(10,0,0),43:(32,0,0),46:(0,0,0),
}

# Printed name, disposition, individually reviewed evidence, and follow-up.
HOLDS = {
    1:("Gaston F Doucette",I,"Initialized Army comparison and Maine and French-language surname discovery",
       "One literal Army entry agrees on F. The exact fields are not independently linked through a separate locality or posting; a postwar Maine name lead without the middle marker is not an earlier employer.",
       "Find signed full F., first dated unit, and a separately corroborated location or occupation."),
    2:("William H Doucette",I,"Army names and wartime service and employment discovery",
       "One of nine literal Army names gives H. The eight other initialed entries are not matches, and the remaining candidate lacks a separately documented locality or duty identifying this filing.",
       "Verify the signed H., unit or civilian appointment, and a separately dated locality or workplace."),
    3:("James L Dougall",I,"Initialized Army names and saved Jan. 1937 newspaper lead",
       "None of three literal Army names gives L. The January 1937 LoC lead does not yet supply an independently matched locality and earlier role; an initial-less military result also does not distinguish the filing.",
       "Verify full L. and first assignment, and inspect the underlying 1937 press page when available."),
    4:("Homer D Dougan",R,"Literal Army and nonshared exact-field comparison; wartime name discovery",
       "No literal Army name and no exact-field match in the pinned comparison. Initial-less surname results do not establish the printed name, prior work, or a different service branch.",
       "Check the signed name and field type, then look for an independently dated civilian or military appointment."),
    5:("Emerson Dougherty",R,"Literal Army and initialized-name expansion and wartime employment discovery",
       "No literal Army name. Other records use Emerson in different positions in a longer name and cannot be treated as confirmed variants. No dated earlier role is attributed.",
       "Verify signed full name and which name was used in earlier work; match an independently dated locality and appointment."),
    7:("Josephine Doughton",R,"Literal Army and wartime civilian discovery with separate surname spellings",
       "No literal Army name. Doughton is the printed spelling; similarly spelled Dougherty and local records for differently named Doughtons do not establish identity or work.",
       "Check the signed spelling, first dated wartime work, and a separately supported earlier employer."),
    8:("Charles J Doughty",I,"Army name census, padded lead and grade-specific service discovery",
       "Four of 14 literal Army names give J.; the printed field produces no padded hit. The first-lieutenant grade does not tell which candidate is correct or establish an earlier commission.",
       "Check signed full J., branch and first commission date with a separate dated unit or workplace."),
    10:("Esther N Douglas",R,"Literal Army names and wartime work and directory discovery",
        "No literal Army name; differently initialized Esther Douglas results lack the printed N. and an independent match to this filing.",
        "Confirm the signed full N. and examine a dated appointment or earlier record in a separately corroborated locality."),
    12:("Frederick T Douglas",I,"Army census and earlier work and institution discovery",
        "One of 15 literal Army names gives T.; two omit a middle marker. The exact name in later specialized records does not independently link a pre-OSS locality, wartime unit or workplace.",
        "Find full T. and a separately corroborated dated unit, place or earlier workplace."),
    14:("Harold J Douglas",I,"Army names, 1940 and 1944 press leads, and wartime workplace discovery",
        "Six of 33 literal Army names give J.; two omit the middle information. The saved July 1940 and October 1944 newspaper leads are not independently verified against this original.",
        "Verify full J. and a prior locality and unit independently before assigning a press entry or employer."),
    15:("Jean B Douglas",I,"Army census and separate Jean Douglas work and service leads",
        "The one literal Army name omits the middle marker. This same initial-less name cannot establish whether the lead relates to B., L., or neither.",
        "Find signed full B. and compare an independently recorded first assignment and locality; retain both original Jean Douglas rows."),
    16:("Jean L Douglas",I,"Army census and initialized work and service discovery",
        "The one literal Army name omits the middle marker. It cannot verify L. or connect a prior role to this row rather than Jean B. Douglas or another person.",
        "Find signed full L. and independently dated locality or appointment; keep the Jean B. file separate."),
    17:("John H Douglas",I,"Army census and saved 1939–1962 press leads",
        "Sixteen of 143 literal Army names give H.; nine omit it. Earlier press leads lack two identifying details independent of name, and later press alone cannot establish pre-OSS employment.",
        "Find signed full H. and two independent dated distinctions, such as a locality plus a branch posting or workplace, before accepting any press attribution."),
    18:("Margaret V Douglas",I,"Initialized Army names and saved December 1938 Washington press lead",
        "None of three literal Army names gives V. The 1938 press lead is not substantiated by a separately matched location, appointment or full middle name.",
        "Verify signed full V. and an independently corroborated early locality and work or school record."),
    19:("Peter Douglas",I,"Army census and major-grade and wartime official discovery",
        "Four literal Army records give Peter Douglas; no middle or branch is printed in the OSS index. Grade alone does not identify a British or American namesake or earlier military employment.",
        "Obtain signed full name, country and branch before checking first commission, unit and civilian chronology."),
    20:("Betty S Douglass",R,"Literal Army and initialized civilian employment discovery",
        "No literal Army match. Shorter spellings and later same-surname hits do not independently corroborate the double-s name, S., or an earlier role.",
        "Confirm signed full S. and original spelling and match a separately dated appointment or earlier work source."),
    22:("Paul Douglass",I,"Army census, American University presidential papers, and Washington newspaper leads",
        "Eleven literal Army names give Paul Douglass. American University's finding aid identifies its president as Paul F. Douglass and records his wartime tenure, but it does not independently identify him as this indexed Paul Douglass.",
        "Confirm signed middle name and wartime duty and link the index to the correct employer; the university president's earlier work is not assigned to this file."),
    29:("Glenn R Doust",R,"Literal Army, nonshared exact-field comparison, and service discovery",
        "No literal Army name and no exact-field hit. Other Glenn and Doust records are not demonstrably the indexed R.; no service branch or prior employer is inferred.",
        "Verify signed full R., field type and first dated assignment and check an earlier source in a corroborated location."),
    30:("Jack E Dove",I,"Initialized Army, December 1952 press lead, and earlier employment discovery",
        "Three of six literal Army names give E.; one omits it. The saved 1952 press lead cannot establish this filing's prior employment or independently disambiguate the earlier candidates.",
        "Find signed full E. and corroborate first unit and locality; trace any later lead back through dated records before attributing pre-OSS work."),
    31:("Ruth P Dove",I,"Literal Army and wartime work and institutional discovery",
        "The one literal Army name omits the middle marker. No independent match identifies P. or distinguishes the prior role from someone with the same first and family names.",
        "Check signed full P., first duty and a separately documented earlier employer or school."),
    33:("Charlotte B Dow",I,"Initialized Army and State Department periodical obituary",
        "No literal Army name. The State Department periodical's account of Charlotte Bassett Dow names Smith College but gives no class year or OSS role. Her documented connection to Roger Dow and the adjacent position on the index are insufficient on their own.",
        "Verify independently signed identity, the dated Smith register, and the first OSS appointment; do not transfer anyone else's work history."),
    37:("Shirley C Dowd",R,"Literal Army and initialized-name civilian and wartime discovery",
        "No literal Army name. Similar Shirley names in civilian discovery lack independently corroborated C. and wartime or earlier status. Dave C. Dowd remains a distinct file.",
        "Find signed full C., first dated assignment and a distinct earlier employer or enrollment source."),
    38:("John Dowditch III",I,"Rendered original, literal Army, and surname variants as search leads",
        "The original clearly prints Dowditch and III. No literal Army result. Bowditch is only a search hypothesis; no signed spelling connects it to the indexed John Dowditch III.",
        "Compare the original signed surname, suffix and first assignment to a separately dated locality or workplace; preserve the printed spelling."),
    41:("Reginald J Dowling",R,"Literal Army and initialized service and earlier-work discovery",
        "No literal Army match. Similarly named Dowling entries in service discovery do not corroborate J., a separate locality, or an earlier occupation.",
        "Confirm the signed full J. and first dated work or military assignment; seek an independent locality record."),
    42:("Richard Dowling",I,"Army census, private-first-class grade and saved 1940 and 1944 press leads",
        "Ten literal Army records give Richard Dowling. The index grade and the saved Connecticut press leads do not independently establish which person or any earlier role.",
        "Find full signed name, first military grade and unit, and independently corroborated earlier locality or work before adopting a press lead."),
    43:("Thomas Dowling III",I,"Army census, suffix and captain-grade wartime discovery",
        "Thirty-two literal Army names give Thomas Dowling. A wartime Captain Dowling reference lacks the verified given name and III and cannot be assigned to this file.",
        "Verify signed complete name and III, branch and separately dated first posting and compare an independent earlier career record."),
    46:("Doyle V Downey",R,"Literal Army and initialized WWII and civilian occupation discovery",
        "No literal Army name. Results combining Doyle as a surname with other Downey entries are not matches and do not document an earlier role.",
        "Verify signed full V. and surname, first wartime appointment, and a separately corroborated earlier occupation or locality."),
}


def build(db, comparison, census, started, completed):
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    ) != (*pin,123) or datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Use the pinned page 123 inputs and ordered timestamps.")
    pending = select_gaps(db,page=123,limit=50)
    if pending["people_matching"] != len(CENSUS) or {p["row_in_page"] for p in pending["people"]} != CENSUS.keys():
        raise ValueError("Recheck the remaining page 123 cohort.")
    if HOLDS.keys() | {6,34} != CENSUS.keys():
        raise ValueError("Each remaining row must have its own documented review.")
    by_row = {r["row"]:(r["comparison_basis"],len(r["matches"])) for r in comparison["rows"]
              if r["page"]==123 and r["row"] in CENSUS}
    if by_row != {4:("exact_eight_digit",0),8:("seven_digit_zero_padded_lead",0),29:("exact_eight_digit",0)}:
        raise ValueError("Recheck all applicable exact-field comparisons; do not return a padded lead as a verified identity.")
    for row,count in CENSUS.items():
        d = census["counts_by_printed_row"][str(row)]
        if (sum(d.values()),d.get("middle_agrees",0),d.get("middle_absent",0)) != count:
            raise ValueError(f"Recheck literal count at 123/{row}.")
        prior = db.execute("""SELECT a.source_adapter,a.outcome,a.sources_reviewed FROM source_records s
            JOIN person_source_links USING(source_record_id) JOIN research_attempts a USING(person_id)
            WHERE s.source_page=123 AND s.source_row_number=?""",(row,)).fetchall()
        if prior != [("loc","candidate_found" if row in OLD_CANDIDATE else "no_result",0)]:
            raise ValueError(f"Recheck the discovery record at 123/{row}.")

    idx,army,*_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=123",archival_identifier="RG 226, Entry A1-224, Boxes 196–197",
             locator="Printed p. 123, compared to original names and middle fields; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned literal Army name population and three separately evaluated field comparisons"),
        source(P+"douglass","https://www.american.edu/library/archives/finding_aids/douglass_fa.cfm",
               "President Paul F. Douglass Papers",None,"American University Archives",None,
               "Biographical note and collection coverage; Paul F. Douglass, president during the war, is only an unmatched candidate",B),
        source(P+"charlotte","https://upload.wikimedia.org/wikipedia/commons/9/96/State_August-September_1981-_Iss_281_%28IA_sim_state-magazine_august-september-1981_281%29.pdf#page=85",
               "State: Charlotte Bassett Dow obituary in scanned compilation",None,"U.S. Department of State; Internet Archive scan mirrored by Wikimedia Commons",None,
               "Charlotte Bassett Dow entry; names Smith College but no study dates or OSS appointment. The compilation includes multiple issues; contextual only",B),
        source(P+"journal","https://www.jstor.org/stable/125427","Prostor: A Geopolitical Study of Russia and the United States",
               "Roger Dow","The Russian Review, volume 1, number 1","1941-11",
               "Printed pp. 6–19; first issue's dated contents credit the article to Roger Dow",C),
        dict(source(P+"harvard","https://hollisarchives.lib.harvard.edu/download_collection_pdf/hua12007.pdf#page=81",
               "Records of American Defense, Harvard Group: an inventory","Harvard University Archives","Harvard Library",None,
               "PDF image 81, Box 70, General Publications: The Nazis Sell the Balkan Campaign, dated 1941 and attributed to Roger Dow",B),
             archival_identifier="HUD 3139, Box 70"),
        dict(source(P+"cia","https://www.cia.gov/readingroom/docs/CIA-RDP13X00001R000100470001-2.pdf#page=80",
               "OSS wartime correspondence and reports, including Report No. 3","Office of Strategic Services","CIA FOIA Reading Room",None,
               "PDF image 80, Report No. 3, personnel paragraph lists Roger Dow under Map; no earlier job asserted",A),
             archival_identifier="CIA-RDP13X00001R000100470001-2"),
        source(P+"cornell","https://s3.amazonaws.com/cul-hydra/nur/nur00880/pdfs/nur00880.pdf#page=77",
               "Office of U.S. Chief of Counsel records: October 1945 request to Roger Dow","Office of U.S. Chief of Counsel",
               "Cornell University Library, Nuremberg Trials Collection","1945-10",
               "PDF image 77; October 8 correspondence addresses Roger Dow in the OSS Mission to Germany; identity context",A),
        source(P+"afsa","https://afsa.org/sites/default/files/fsj-1967-09-september_0.pdf#page=4",
               "Foreign Service Journal: in memoriam, Roger Dow",None,"American Foreign Service Association","1967-09",
               "PDF image 4; AFSA account places start of federal service in 1942 and State Department work in 1945",B),
        source(P+"gwu","https://archive.org/details/gwu_cherry_tree_1941/page/n74/mode/1up",
               "The Cherry Tree: George Washington University Yearbook","George Washington University student yearbook staff",
               "George Washington University Libraries, digitized by Internet Archive","1941",
               "Printed pp. 70–71, scan leaves n73–n74; Epsilon Chapter heading and Verda Dougherty under Alumnae",B),
        source(P+"usgs","https://pubs.usgs.gov/msb/7000084/report.pdf#page=87",
               "A History of the Water Resources Division, U.S. Geological Survey, Volume VI",None,"U.S. Geological Survey",None,
               "Personnel and publications sections name Verda M. Dougherty decades later; no evidence of a pre-OSS job",A),
    ]
    orgs = [
        dict(key=P+"chi",canonical_name="Chi Upsilon, Epsilon Chapter",historical_name="Chi Upsilon",
             organization_type="geology student society",sector="academia_and_research",city="Washington",state_or_region="District of Columbia",
             country="United States",normalization_notes="George Washington University's chapter of the geology society; its alumnae roll is not proof of a degree or a university job."),
        dict(key=P+"review",canonical_name="The Russian Review",historical_name="The Russian Review",organization_type="scholarly journal",
             sector="academia_and_research",country="United States",normalization_notes="Venue of the 1941 publication. A byline does not establish employment or an editorial appointment."),
        dict(key=P+"defense",canonical_name="American Defense, Harvard Group",historical_name="American Defense, Harvard Group",
             organization_type="civic education group",sector="labor_nonprofit_and_religion",city="Cambridge",state_or_region="Massachusetts",
             country="United States",normalization_notes="Independent group identified in Harvard University Archives. Do not equate the surviving publication with paid work or formal university employment."),
    ]
    cases = {}
    for row,(name,status,queries,reason,follow) in HOLDS.items():
        box = 196 if row<30 else 197
        refs = ("army",) + ({22:("douglass",),33:("charlotte",)}).get(row,())
        cases[row]=(name,box,"candidate_found" if row in OLD_CANDIDATE else "in_progress",1,
                    "ambiguous" if status==I else "unresolved",status,None,reason,f"Box {box}: {follow}",refs,[])

    cases[6]=("Verda M Dougherty",196,"in_progress",1,"probable",I,None,
        "The 1941 George Washington University yearbook names Verda Dougherty among the geology society's alumnae. The distinctive given and family names agree with the OSS index, and later USGS records associate the exact initialized name with geology. The yearbook does not give M. or independently identify a first OSS appointment, so the match remains probable.",
        "Box 196: verify the full signed name, dates of attendance and first wartime appointment; seek a dated university register and a separate first appointment document.",
        ("army","usgs"),[
            result("chi","Chi Upsilon","Listed among the society's alumnae (probable identity match)","professional_affiliation","medium",B,
                   "Attested in the 1941 yearbook; exact period of affiliation not known","documented_prewar",
                   "The 1941 George Washington University yearbook lists Verda Dougherty among Chi Upsilon's alumnae.",
                   "The yearbook precedes OSS. The heading is the geology society's, not a university graduation roll. It does not establish employment, graduation, or the last status before OSS.",
                   ("gwu",),("index","usgs"),location=("Washington","District of Columbia","United States")),
        ])
    cases[34]=("Roger Dow",197,"in_progress",1,"high_confidence","occupation_only_found",None,
        "The index and two independent wartime documents give the same literal name. One OSS personnel paragraph lists Roger Dow in map work and the October 1945 correspondence addresses him at the OSS Mission to Germany. AFSA's account independently places the Germany-area career and 1942 federal entry in the same sequence. Contemporary records credit the earlier publications; the later travel-industry namesake is not used.",
        "Box 197: verify the first federal department and posting in 1942, the first OSS assignment, and any earlier paid academic appointment. Neither a byline nor a later diplomatic post establishes a civilian employer before OSS.",
        ("army","cia","cornell","afsa"),[
            result("review","The Russian Review","Author on geopolitics","professional_affiliation","high",C,
                   "November 1941 issue; no duration implied","documented_prewar",
                   "The first issue of The Russian Review lists Roger Dow as author of an article comparing Russian and American geopolitics.",
                   "The November 1941 issue precedes the 1942 entry into government reported by AFSA. Authorship shows professional activity, not paid employment by the journal.",
                   ("journal",),("index","cia","cornell","afsa"),start="1941-11"),
            result("defense","American Defense, Harvard Group","Author of a wartime public-information paper","professional_affiliation","high",B,
                   "Finding aid supplies 1941 only; no duration implied","documented_prewar",
                   "The Harvard University Archives inventory credits Roger Dow with The Nazis Sell the Balkan Campaign, dated 1941, among the group's records.",
                   "The 1941 date precedes documented government entry in 1942. The archived item establishes authorship context, not membership, compensation, or employment by Harvard.",
                   ("harvard",),("index","cia","cornell","afsa"),start="1941"),
        ])
    reviewer="Before OSS: printed page 123, pinned Army comparison and dated institutional review"
    bundle = assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=reviewer,page=123)
    for doc in bundle["sources"]:
        doc["access_date"]="2026-12-01"
    for update,attempt in zip(bundle["person_updates"],bundle["research_attempts"],strict=True):
        row=int(attempt["key"].rsplit("-",1)[1])
        if row in HOLDS:
            name,status,queries,reason,_=HOLDS[row]
            attempt.update(query_text=f"p. 123/{row}, {name}: {queries}",query_variant_type="archival_and_identity_followup",
                           rejection_reasons=reason)
            update["archival_review_priority"]="high" if status==I else "medium"
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
