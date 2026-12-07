"""Review all 30 Box 764 filings against institutional and Army evidence."""

import argparse
from collections import Counter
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
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 764, "2026-12-07", "b1500-box764-"
OUT = ROOT / f"research/evidence-box764-closeout_batch-1500_{DATE}.json"
OLD = (
    "evidence-page459-john-t-takach-to-max-v-talbot-review_batch-938_2026-10-28.json",
    "evidence-page460-will-s-talbot-to-yasuo-tanaka-review_batch-939_2026-10-28.json",
)
AMB, CON, CF, PROB, DOC, DONE, TEMP = ("ambiguous","conflicting","conflicting_sources",
    "probable","documented_prewar_employer_found","completed","needs_temporal_review")
TAKEN = ("The WRA account documents earlier newspaper work. The contemporary Ansel Adams book independently "
         "reports journalism study at USC, direction of Manzanar's Office of Reports, and employment as editor "
         "of The Rocky Shimpo by publication in 1944. The unusual exact name supports a candidate, but these "
         "sources do not identify a first OSS appointment or establish the final employer.")
TALC = ("The American School's 1939–40 annual report identifies Lucy Talcott as Agora staff; its institutional "
        "biography identifies her as secretary of the Agora Excavations. The school history separately documents "
        "association representation and a relief publication. Neither a continuous employment interval through "
        "the war nor a last civilian work date follows from the reported long tenure.")
TALL = ("Denver Public Library's unit roster supplies the exact initialized name in Headquarters, 99th Infantry. "
        "The Army card selected by the protected index field disagrees on name. Neither that card nor the "
        "unit-level recruitment history establishes the individual's entry, occupation or transfer date.")
TANA = ("The printed technical grade T/4 is preserved. The Army card matched by the protected field disagrees "
        "on name, so no accession date, Army occupation or namesake's assignment is transferred to this filing.")
CHUZO = ("The 1945 order names a civilian OSS employee; Bowdoin independently links the artist Tamotzu to OSS and "
         "reports Federal Art Project work in 1935–37. MoMA identifies the Federal Art Project as publisher and printer "
         "of one work. The later dates on a Smithsonian photographic folder do not extend employment or date the final job.")
TAMARGO = ("The exact Army record dates accession December 20, 1942 and records general office clerks. "
           "The scholarly account dates an Army posting in Algeria before OSS work; enlistment date is not arrival "
           "in Algeria and the occupation code is not an employer.")
TAKEI = ("The family account dates Army enlistment and a separate 1942 Fort Leonard Wood posting. "
         "The later date span is not a continuous posting or dated OSS transfer. The postwar Macalester record "
         "is an identity bridge only, not a previous employer.")
JER = ("The contemporary Foreign Service Journal reports Jerree Lee Talbot Smith at the Office of Censorship. "
       "The variant is a candidate for the indexed Jerree Lee S Talbot; no direct identity bridge, exact work interval, "
       "or sequence relative to OSS was independently established.")
BRUNO = ("The obituary links the named Benjamin Franklin High School student to later civilian OSS service and "
         "subsequent Navy service. Attendance is not employment; there is no independently dated immediate transition.")
TAMTHAI = ("The Pridi Institute account documents U.S. scholarship study before Free Thai volunteer work. "
           "No school, exact end date, degree or employer is stated.")
COAST = ("The specialist roster supports Coast Guard Reserve status and distinguishes the two indexed Talmadges. "
         "The later OSS group roster is not a Coast Guard accession or transfer order; neither brother's earlier "
         "civilian career is inferred from the other's.")
NOBORU = ("The indexed Noboru Tamimoto and the nearby Noboru M Tanimoto remain separate. Similar spellings "
          "without an independent dated identifier do not prove duplicate identity or validate an earlier affiliation.")

# Distinct source row numbers across the two pages in this box.
# Page, name, prior identity/status, new identity/status, finding, next action.
ROWS = {
35:(459,"Seiichi Takeda",H,ARCHIVE,H,ARCHIVE,"The 1945 order identifies a civilian OSS employee. It does not name an earlier employer or faculty role.","Seek dated prior work and first OSS appointment; do not transfer Shiro Takeda's career."),
36:(459,"Shiro Takeda",PROB,TEMP,PROB,TEMP,"The military language school registry lists same-name civilian faculty. The filing is not independently linked to the faculty dates or to the separate Seiichi filing.","Use signed appointment and payroll or roster dates to verify the earlier role."),
37:(459,"Gene M Takei",H,DONE,H,DONE,TAKEI,"Check original Army posting and separately dated OSS transfer."),
38:(459,"Roy M Takeno",PROB,DOC,PROB,DOC,TAKEN,"Find personnel-file linkage, newspaper transition date, and any intervening employer."),
39:(459,"Haga Takeshi",AMB,ARCHIVE,AMB,ID,"The printed order is preserved. Comparable Japanese name orders cannot independently resolve the filing.","Verify signed original characters, order and dates before assigning a workplace."),
40:(459,"John Tako",U,ARCHIVE,U,ID,"The exact Army comparison misses; no independent prior work or occupation is established.","Check original protected field type and full name."),
41:(459,"Josef Talarek",H,DONE,H,DONE,"The Polish account identifies the Talarek variant and a later Polish military affiliation. The wartime assignment is not civilian work, and source date bounds are limited.","Find individually dated Polish service and earlier civilian work records."),
42:(459,"Hampton Talbot",U,ARCHIVE,U,ARCHIVE,"No corroborated prior employer or identity beyond the indexed filing.","Obtain a signed work statement and date."),
43:(459,"James F Talbot",U,ARCHIVE,U,ID,"Two literal Army leads, neither independently tied to the unnumbered filing.","Verify middle name and two independent markers before attributing a career."),
44:(459,"Janice Talbot",U,ARCHIVE,U,ARCHIVE,"No corroborated prior work for this unnumbered filing.","Inspect original employment and appointment records."),
45:(459,"Jerree Lee S Talbot",PROB,TEMP,PROB,TEMP,JER,"Find the signed variant, Censorship dates and first OSS appointment."),
46:(459,"Max V Talbot",U,ARCHIVE,U,ARCHIVE,"No independently linked former role or employer; the adjacent Talbot biographies are not evidence.","Check full name and signed prior-work history."),
1:(460,"Will S Talbot",U,ARCHIVE,H,OCC,"The exact nonshared Army field and name agree. August 18, 1942 dates entry; radio operator is a category without an establishment.","Find the prior employer or work context and individually dated posting."),
2:(460,"William F Talbot",U,ARCHIVE,U,ID,"Three literal Army leads do not link to this filing. William F is not an established version of nearby Will S.","Obtain corroborating identity and signed work evidence."),
3:(460,"Lucy Talcott",H,DOC,H,DOC,TALC,"Find original first OSS action and any wartime break in the Agora appointment."),
4:(460,"Bruno A Talevi",H,DONE,H,DONE,BRUNO,"Check school records and the dated civilian OSS appointment; do not treat the later Navy assignment as earlier."),
5:(460,"Edward H Taliaferro",U,ARCHIVE,U,ARCHIVE,"No corroborated employer matching this initialized filing.","Verify full signed name, branch and earlier employer."),
6:(460,"Jaunita L Talkington",U,ARCHIVE,U,ARCHIVE,"Preserve the printed Jaunita; an orthographic variant alone is not an identity match.","Locate the signed name and dated civilian work."),
7:(460,"Bernard W Tallaksen",H,DONE,PROB,CF,TALL,"Check both protected-field provenance and signed 99th Infantry and OSS orders independently."),
8:(460,"Vangie Tallent",U,ARCHIVE,U,ARCHIVE,"No accepted identity or former workplace in reviewed sources.","Check complete given name and work statement."),
9:(460,"David Talley",U,ARCHIVE,U,ARCHIVE,"The uninitialized common name does not identify a career or military branch.","Require corroborating full name and two dated identifying details."),
10:(460,"Bob Talmadge",H,DONE,H,DONE,COAST,"Seek Robert's original Coast Guard accession and individually dated transfer, independently of James."),
11:(460,"James Talmadge",H,DONE,H,DONE,COAST,"Seek James's original Coast Guard accession and individually dated transfer, independently of Bob."),
12:(460,"Jack Tamargo",H,DONE,H,DONE,TAMARGO,"Check signed office employment and distinguish accession, Algeria posting and first OSS assignment."),
13:(460,"George L Tambakos",U,ARCHIVE,H,OCC,"The exact nonshared Army card dates May 11, 1943 and records waiters outside private households, with no named employer.","Find the restaurant, hotel or other actual workplace and its dates."),
14:(460,"Noboru Tamimoto",AMB,CF,AMB,CF,NOBORU,"Compare both signed files, names in Japanese, and their dates; no silent merger."),
15:(460,"Ernest D Tamminga",U,ARCHIVE,H,OCC,"The exact September 8, 1942 reserve card gives technicians except laboratory. No named employer, specialized role or activation date.","Find original employer and separate reserve from active-duty dates."),
16:(460,"Chuzo Tamotsu",H,DOC,H,DOC,CHUZO,"Find any work after 1937 and before the first OSS appointment; do not infer employer from a later print or folder date."),
17:(460,"Bunliang Tamthai",H,DONE,H,DONE,TAMTHAI,"Seek scholarship enrollment and a dated volunteer appointment before resolving the immediate sequence."),
18:(460,"Takeo Tanabe",U,ARCHIVE,CON,CF,TANA,"Compare original signs and protected field; do not ascribe the discrepant card's career."),
}
PIN = {
1:("name_agrees","1942-08-18","061",ENTRY),7:("name_conflict","1942-03-11","157",ENTRY),
12:("name_agrees","1942-12-20","105",ENTRY),13:("name_agrees","1943-05-11","227",ENTRY),
15:("name_agrees","1942-09-08","066",RES),18:("name_conflict","1941-08-18","170",ENTRY),
}
HITS = {37:1,43:2,1:1,2:3,12:1,13:1,15:1}
OCCS = {1:"Radio operators",12:"General office clerks",13:"Waiters and waitresses, except private family",
        15:"Technicians, except laboratory"}
OSSDOC="https://www.historyofjapaneseinny.org/wp-content/uploads/2024/05/OFFICE-OF-STRATEGIC-SERVICES-1.pdf#page=11"


def verify(db,archive):
    rows = db.execute("""
        SELECT s.source_page,s.source_row_number,s.display_name,coalesce(s.rank_raw,''),coalesce(s.notes_raw,''),
               s.archive_location,p.identity_status,s.source_record_id,p.person_id,s.last_name,s.first_name,
               s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.box_number=? ORDER BY 1,2
    """,(BOX,)).fetchall()
    if len({x[8] for x in rows})!=30 or [x[:7] for x in rows]!=[
        (v[0],r,v[1],"T/4" if r==18 else "","Polish Ar" if r==41 else "","230/86/41/07",v[2])
        for r,v in ROWS.items()
    ]:
        raise ValueError("Box 764 printed rows or prior entity linkage changed.")
    pos={x[7:9]:x[1] for x in rows}
    plans,scoped={},{}
    for pg in (459,460):
        prepared,info=plan(db,pg,pg,True)
        scoped.update({pos[k]:v for k,v in info.items() if k in pos})
        for k,vals in prepared.items():
            for v in vals:
                if (v.source_record_id,v.person_id) in pos:
                    plans.setdefault(k,[]).append(v)
    if set(scoped)!=set(PIN)|{40} or any(
        v["shared_identifier"] or v["comparison_basis"]!="exact_eight_digit" for v in scoped.values()
    ):
        raise ValueError("Box 764 protected comparison plan changed.")
    cards=_verified_scan(archive,plans,ARMY_BULK_SHA256)[0]
    if Counter((pos[c.source_record_id,c.person_id],c.alignment,historical_entry_date(c.entry_date_code),
                c.occupation_code,c.card_layout) for c in cards)!=Counter((r,*v) for r,v in PIN.items()):
        raise ValueError("Box 764 pinned Army comparisons changed.")
    literal={}
    for off in range(0,len(rows),24):
        literal.update(scan_name_leads_bounded(archive,{
            x[1]:NameProbe(tuple(_tokens(" ".join(filter(None,x[9:13])))),x[13],True) for x in rows[off:off+24]
        }))
    if any(v.saturated for v in literal.values()) or {r:len(v.leads) for r,v in literal.items() if v.leads}!=HITS:
        raise ValueError("Box 764 literal comparison counts changed.")


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old=[load_old(f) for f in OLD]
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=459",
             archival_identifier="RG 226, Entry A1-224, Box 764",locator="Printed p. 459 rows 35–46 and p. 460 rows 1–18; checked visually."),
        dict(idx,key=P+"index-460",stable_url=idx["stable_url"]+"#page=460",
             archival_identifier="RG 226, Entry A1-224, Box 764",locator="Printed p. 460 rows 1–18; checked visually."),
        dict(army,key=P+"army",locator="Box 764 exact protected-field comparisons and literal checks."),
        dict(tech,key=P+"tech",locator="PDF images 44–46; accession, reserve and occupation fields."),
        dict(codes,key=P+"codes",locator="PDF images 171–172; codes 0-61, 0-66, 1-05 and 2-27, civilian categories not employers."),
    ]
    prior={
        "shiro":"misls-shiro-takeda-b938","takei":"topaz-gene-takei-b938","takei-college":"macalester-gene-takei-b938",
        "takeno-wra":"wra-roy-takeno-b938","takeno-loc":"loc-born-free-equal-b938","talarek":"project-eagle-talarek-b938",
        "talarek-table":"poland-exile-talarek-b938","talbot":"afsa-jerree-talbot-smith-b938",
        "ascsa-bio":"ascsa-lucy-talcott-b939","ascsa-history":"ascsa-history-b939","penn":"penn-gazette-lucy-talcott-b939",
        "talevi":"all-otsego-bruno-talevi-b939","denver":"denver-10th-mountain-b939","camp":"cia-camp-hale-b939",
        "coast":"guardian-spies-talmadge-b939","iowa":"iowa-talmadge-brothers-b939","tamargo":"eldiario-jack-tamargo-b939",
        "artist-oral":"smithsonian-chuzo-tamotzu-b939","pridi":"pridi-bunliang-tamthai-b939",
    }
    for k,original in prior.items():
        docs.append(dict(prior_item(old,"sources",original),key=P+k))
    docs.extend([
        source(P+"order",OSSDOC,"Office of Strategic Services civilian travel order of April 30, 1945",
               "Office of Strategic Services","Japanese American History in New York (digitized archival copy)","1945-04-30",
               "PDF image 11; named civilian employees include Seiichi Takeda and Chuzo Tamotzu.",A),
        source(P+"annual","https://www.ascsa.edu.gr/archives/uploads/ASCSA_AR_59_1939-40.pdf#page=13",
               "American School of Classical Studies at Athens annual report, 1939–40",
               "American School of Classical Studies at Athens","American School of Classical Studies at Athens","1939–1940",
               "PDF images 9 and 13; roster and reference to Lucy Talcott of the Agora staff.",A),
        source(P+"school-history","https://www.ascsa.edu.gr/index.php/archives/history-of-the-american-school-1939-1980-chapter-i",
               "History of the American School, 1939–1980, chapter I",None,"American School of Classical Studies at Athens",
               None,"1940–41 U.S.A. and Greek relief sections; association representatives and authorship.",B),
        source(P+"bowdoin","https://www.bowdoin.edu/art-museum/news/2021/chuzo-tamotzu-gift.html",
               "Recent Acquisitions: The Art of Chuzo Tamotzu",None,"Bowdoin College Museum of Art","2021",
               "Biographical paragraphs; 1931 artist group, 1935–37 Federal Art Project, December 1941 committee, and OSS service.",B),
        source(P+"moma","https://www.moma.org/collection/works/181540","Chuzo Tamotzu. Road. c. 1935–43",None,
               "Museum of Modern Art",None,"Publisher and printer fields; the artwork date range is not a job span.",B),
        source(P+"photos","https://sirismm.si.edu/EADpdfs/AAA.fedeartp14.pdf#page=53",
               "Federal Art Project, Photographic Division collection",None,"Archives of American Art, Smithsonian Institution",
               None,"PDF image 53, box 22 folder 35; circa 1940–41 folder date, not an employment date.",B),
    ])
    orgs=[prior_item(old,"organizations",k) for k in (
        "misls-existing-b938","army-existing-b938","japan-california-daily-b938","wra-existing-b938",
        "rocky-shimpo-b938","polish-forces-existing-b938","office-censorship-b938","ascsa-existing-b939",
        "benjamin-franklin-high-b939","army-99th-existing-b939","coast-guard-existing-b939","army-existing-b939",
        "federal-art-project-b939")]
    orgs.append(dict(orgs[1],key=P+"army-org"))
    from scripts.generate_batch1276_box527_recheck import existing_org
    usc=db.execute("SELECT organization_id FROM organizations WHERE canonical_name='University of Southern California' ORDER BY organization_id LIMIT 1").fetchone()
    if usc:
        orgs.append(existing_org(db,P+"usc",usc[0]))
    else:
        orgs.append(dict(key=P+"usc",canonical_name="University of Southern California",
                         organization_type="university",sector="academia_and_research",city="Los Angeles",
                         state_or_region="California",country="United States"))
    orgs.extend([
        dict(key=P+"art-group",canonical_name="An American Group",historical_name="An American Group",
             organization_type="artists' association",sector="arts_and_culture",city="New York",
             state_or_region="New York",country="United States",normalization_notes="Bowdoin reports co-founding in 1931; no employment inferred."),
        dict(key=P+"artists-committee",canonical_name="Committee of Japanese Artists Resident in New York City",
             historical_name="Committee of Japanese Artists Resident in New York City",organization_type="artists' committee",
             sector="arts_and_culture",city="New York",state_or_region="New York",country="United States",
             normalization_notes="Historical name used by Bowdoin; documented public affiliation, not a workplace."),
    ])
    refs={
        35:("order",),36:("shiro",),37:("takei","takei-college"),38:("takeno-wra","takeno-loc"),
        41:("talarek","talarek-table"),45:("talbot",),3:("annual","ascsa-bio","ascsa-history","school-history","penn"),
        4:("talevi",),7:("denver","camp","tech"),10:("coast","iowa"),11:("coast","iowa"),12:("tamargo",),
        16:("order","artist-oral","bowdoin","moma","photos"),17:("pridi",),18:("index-460","tech"),
    }
    by_page={459:{},460:{}}
    for r,(pg,name,_,before,identity,status,note,follow) in ROWS.items():
        roles=[]
        if r in OCCS:
            _,day,_,layout=PIN[r]
            reserve=layout==RES
            roles.extend([
                result("army-org","U.S. Army","Army reserve accession; activation unknown" if reserve
                       else "Army accession; first posting unknown","military_assignment","medium",A,
                       "Reserve accession only; active-duty date not stated" if reserve else "Accession only; posting and transfer dates unknown",
                       OPEN,f"The exact Army record dates {'reserve accession' if reserve else 'accession'} to {day}.",
                       note,("army","tech"),start=day),
                result(None,None,OCCS[r],"unknown","medium",A,
                       "Civilian category recorded on the Army card; dates of work unknown",OPEN,
                       f"The Army card records the historical civilian category {OCCS[r]}.",
                       "The category does not identify a named employer, work dates, or OSS duties.",("army","codes"),("tech",)),
            ])
        if r==38:
            roles.append(result("usc","University of Southern California","Journalism student (candidate)","student",
                                "medium",C,"Before wartime Office of Reports work; dates not stated",EARLY,
                                "Ansel Adams's contemporary account reports four years of journalism study at USC.",
                                TAKEN,("takeno-loc",),("takeno-wra",),location=("Los Angeles","California","United States")))
        if r==3:
            roles.append(result(None,None,"Association representative to the American School Managing Committee",
                                "professional_affiliation","high",B,"School history reports the role in its 1940–41 U.S. section",EARLY,
                                "The school history names Talcott as one of the first association representatives on the Managing Committee.",
                                "This is a representative role, not a separate employer or proof of compensation.",
                                ("school-history",),("annual","ascsa-bio")))
        if r==16:
            roles.extend([
                result("art-group","An American Group","Co-founder","professional_affiliation","high",B,
                       "Co-founded in 1931; membership end unknown",EARLY,
                       "Bowdoin records Tamotzu's co-founding of An American Group in 1931.",
                       "Artists' association; no salary or employment inferred.",("bowdoin",),("artist-oral",),start="1931"),
                result("artists-committee","Committee of Japanese Artists Resident in New York City","Member named in dated public statement",
                       "professional_affiliation","high",B,"Documented on December 12, 1941; tenure unstated",EARLY,
                       "Bowdoin identifies Tamotzu with the committee on December 12, 1941.",
                       "This documents an affiliation at that date, not its start, end, or a paid role.",("bowdoin",),start=None),
            ])
        by_page[pg][r]=(name,BOX,before,1,identity,status,None,note,"Box 764: "+follow,
                        ("army",*refs.get(r,()),*(("tech","codes") if r in OCCS else ())),roles)
    b=assemble(db,started,completed,docs,orgs,by_page[459],prefix=P,page=459,access_date=DATE,
               reviewer="Before OSS: Box 764 source dates, Army disagreements and prior institutions")
    second=assemble(db,started,completed,docs,orgs,by_page[460],prefix=P,page=460,access_date=DATE,reviewer=b["reviewer"])
    for field in ("affiliations","claims","person_updates","research_attempts"):
        b[field].extend(second[field])
    for r,occupation in OCCS.items():
        key=P+f"{r}-2"
        next(a for a in b["affiliations"] if a["key"]==key)["occupation"]=occupation
        next(c for c in b["claims"] if c["key"]==key+"-claim")["claim_type"]="occupation"

    def amend(table,key,**values):
        b[table].append(dict(prior_item(old,table,key),**values))

    def cite(*support,context=()):
        return [dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context]

    def recite(key,note,timing,*supports,context=(),**overrides):
        amend("claims",key,evidence_excerpt=None,evidence_paraphrase=note,match_notes=note,
              identity_match_assessment=note,temporal_assessment=timing,sources=cite(*supports,context=context),**overrides)

    amend("affiliations","shiro-takeda-misls-b938")
    amend("affiliations","gene-takei-army-b938",end_date=None,pre_oss_temporal_basis="probable_immediate",
          date_precision="Reported accession in 1941 and Fort Leonard Wood in 1942; no dated transfer.",research_notes=TAKEI)
    recite("immediate-gene-takei-army-b938",TAKEI,"Two military dates; not a continuous tour or known OSS transfer.",
           "takei",context=("takei-college",))
    for key in ("japan-california","manzanar","rocky-shimpo"):
        timing={
            "japan-california":"Earlier newspaper affiliation reported before forced removal; exact employment dates unknown.",
            "manzanar":"Manzanar role before the newspaper move; exact dates and OSS relation not established.",
            "rocky-shimpo":"Documented by publication in 1944; date of transfer and later departure unknown.",
        }[key]
        amend("affiliations",f"roy-takeno-{key}-b938",start_date=None,end_date=None,last_civilian_pre_service=False,
              pre_oss_temporal_basis=EARLY if key=="japan-california" else OPEN,date_precision=timing,research_notes=timing)
        recite(f"prewar-roy-takeno-{key}-b938",TAKEN,timing,
               *(("takeno-wra","takeno-loc") if key!="japan-california" else ("takeno-wra",)),
               claim_type="other_pre_oss_affiliation")
    amend("affiliations","josef-talarek-polish-forces-b938",end_date=None,pre_oss_temporal_basis="probable_immediate",
          role_title="Polish Armed Forces serviceman",date_precision="Later project references do not date end of Polish service.")
    amend("affiliations","jerree-talbot-office-censorship-b938",start_date=None,end_date=None,
          date_precision="Listed in September 1943 source; precise dates and OSS sequence unknown.",research_notes=JER)
    recite("prewar-jerree-talbot-censorship-b938",JER,"Date of observation, not hiring or termination.","talbot")
    amend("affiliations","lucy-talcott-ascsa-b939",end_date=None,last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,
          claim_confidence="high",source_quality=A,publication_status="published",
          date_precision="Institutional start reported as 1931; documented as Agora staff in 1939–40; wartime interruption not bounded.",
          research_notes=TALC)
    recite("last-civilian-lucy-talcott-ascsa-b939",TALC,"Pre-OSS staff work documented; last civilian employment and transfer date not known.",
           "annual","ascsa-bio",context=("ascsa-history","school-history","penn"),claim_type="other_pre_oss_affiliation",
           claim_text="Lucy Talcott served as Secretary of the Athenian Agora Excavations; the American School's 1939–40 report names her as Agora staff.",
           claim_confidence="high",source_quality=A,publication_status="published")
    amend("affiliations","bruno-talevi-benjamin-franklin-b939",end_date=None,immediate_pre_oss=False,
          pre_oss_temporal_basis=EARLY,date_precision="Earlier schooling before civilian OSS employment; graduation date unknown.",research_notes=BRUNO)
    recite("immediate-bruno-talevi-student-b939",BRUNO,"School reported before OSS; no exact departure or immediate transition date.",
           "talevi",claim_type="other_pre_oss_affiliation",
           claim_text="Bruno A. Talevi is reported to have attended Benjamin Franklin High School before civilian OSS employment.")
    amend("affiliations","bernard-tallaksen-99th-b939",end_date=None,immediate_pre_oss=False,
          identity_confidence=PROB,claim_confidence="medium",publication_status="publish_qualified",
          pre_oss_temporal_basis=OPEN,date_precision="Unit roster lists posting; accession and OSS transfer unverified.",research_notes=TALL)
    recite("immediate-bernard-tallaksen-99th-b939",TALL,"Unit listing is not individual Army accession or OSS transfer.",
           "denver",context=("camp","army"),claim_type="other_pre_oss_affiliation",claim_confidence="medium",
           publication_status="publish_qualified",
           claim_text="Denver Public Library's roster names Bernard W Tallaksen in Headquarters, 99th Infantry; the protected-field Army card is disputed.")
    recite("identity-bernard-tallaksen-b939",TALL,"The named unit roster does not resolve the discrepant accession card.",
           "index-460","denver","army",context=("tech",),claim_confidence=CON,publication_status=CON,
           claim_text="The unit roster names Bernard W Tallaksen, but the Army card selected by the protected index field disagrees on name.")
    for who in ("bob","james"):
        amend("affiliations",f"{who}-talmadge-coast-guard-b939",end_date=None,pre_oss_temporal_basis="probable_immediate",
              date_precision="Coast Guard status documented; exact individual transfer date not established.",research_notes=COAST)
        recite(f"immediate-{who}-talmadge-coast-guard-b939",COAST,"A probable service pathway, not a dated Coast Guard transfer.",
               "coast",context=("iowa",))
    amend("affiliations","jack-tamargo-army-b939",start_date=None,end_date=None,pre_oss_temporal_basis="probable_immediate",
          date_precision="Army posting reported before OSS; 1942 Army accession is a separate observation.",research_notes=TAMARGO)
    recite("immediate-jack-tamargo-army-b939",TAMARGO,"Army accession does not date arrival in Algeria or the transfer to OSS.",
           "tamargo",context=("army","tech"))
    amend("affiliations","chuzo-tamotsu-federal-art-b939",last_civilian_pre_service=False,
          claim_confidence="high",source_quality=B,publication_status="published",
          date_precision="Bowdoin dates Federal Art Project work to 1935–37; photographic folder dates are separate.",research_notes=CHUZO)
    recite("last-civilian-chuzo-tamotsu-federal-art-b939",CHUZO,"Federal Art Project affiliation in 1935–37; final civilian work unestablished.",
           "bowdoin","artist-oral","moma",context=("order","photos"),claim_type="other_pre_oss_affiliation",
           claim_text="Chuzo Tamotzu worked on the Federal Art Project from 1935 to 1937; later photo dates do not establish continued employment.",
           claim_confidence="high",source_quality=B,publication_status="published")
    amend("affiliations","bunliang-tamthai-student-b939",end_date=None,pre_oss_temporal_basis="probable_immediate",
          date_precision="Study reported before volunteer service; institution and dates not stated.",research_notes=TAMTHAI)
    recite("immediate-bunliang-tamthai-student-b939",TAMTHAI,"The sequence is reported, but not dated to a specific enrollment or transfer.",
           "pridi")

    people={r:u["person_id"] for r,u in zip(ROWS,b["person_updates"],strict=True)}
    b["claims"].append(dict(key=P+"tanabe-identity-conflict",person_id=people[18],claim_type="identity",
        claim_text="The exact protected-field Army card disagrees with the printed name Takeo Tanabe.",
        evidence_paraphrase=TANA,identity_match_assessment=TANA,match_notes=TANA,
        temporal_assessment="No Army entry or civilian work date can be assigned from this card.",
        source_quality=A,claim_confidence=CON,publication_status=CON,sources=cite("index-460","army",context=("tech",))))
    for r,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        pg,name,_,_,_,status,note,_=ROWS[r]
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if r in {3,7,14,16,18,38,45} else priority
        a.update(query_text=f'"{name}": Box 764 p. {pg}/{r}; original index, bounded Army comparisons and cited historical records.',
                 query_variant_type="box764_documentary_review",rejection_reasons=note,
                 candidate_sources_rejected=int(status in {ID,CF}))
    EvidenceBundle.model_validate(b)
    verify(db,archive)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    a=parser.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,a.army_archive,a.started,a.completed)
    a.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
