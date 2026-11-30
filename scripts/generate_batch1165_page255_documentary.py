"""Record documentary evidence and signed-file follow-ups for page 255."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result

P = "b1165-p255-doc-"
OUT = ROOT / "research/evidence-page255-documentary_batch-1165_2026-11-30.json"
REVIEWER = "Before OSS evidence review: City of Pittsburgh, OWI, NLRB, Korea, and Japanese American documentary records"
KOERNER = ("https://www.pittsburghpa.gov/files/assets/city/v/1/dcp/documents/historic-nominations/"
           "18951_pa_allegheny_henrykoernerhouse_board_review_draft.pdf#page=32")
VICTORY = "https://fraser.stlouisfed.org/files/docs/publications/oem/victory/victory_19430303.pdf#page=24"
KOREA = "https://db.history.go.kr/modern/level.do?levelId=ij_013_0010_00420"
OCS = ("https://artilleryocshistory.org/uploads/1/4/5/9/145902858/"
       "ocs_class_rosters_1940s__updated_8-6-2025_a.pdf#page=113")
PC1966 = "https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.063_%2324_Dec_09_1966.pdf#page=5"


def build(db, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx,army,*_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=255",
             archival_identifier="RG 226, Entry A1-224, Boxes 414–416",locator="Printed p. 255"),
        dict(army,key=P+"army-record",locator="Separate dated August 1943 Army entry for Henry Koerner; protected field withheld"),
        dict(army,key=P+"army-cross",locator="Exact-field comparison for John G. Kofler; different literal name; protected field withheld"),
        source(P+"city",KOERNER,"Henry Koerner House: National Register of Historic Places Registration Form",
               None,"City of Pittsburgh / Pennsylvania State Historic Preservation Office",None,
               "PDF image 32, Biographical information, and notes 21–24; studios, federal appointment, Army and OSS timeline",B),
        source(P+"bard","https://tools.bard.edu/wwwmedia/files/8606824/7/Booklet_opening_HKH.pdf#page=7",
               "Henry Koerner: biographical essay in exhibition booklet","Joseph Koerner","Bard College",None,
               "PDF image 7; Vienna studio, commercial art, OWI and subsequent U.S. Army Corps of Engineers/OSS assignment",B),
        source(P+"delaware","https://emuseum.delart.org/people/10240/henry-koerner","Henry Koerner",None,
               "Delaware Art Museum",None,"Artist biography: commercial art and period poster work for OWI",B),
        source(P+"victory",VICTORY,"Victory: Official Weekly Bulletin of the Office of War Information",
               "United States Office of War Information","Office of War Information / FRASER, Federal Reserve Bank of St. Louis",
               "1943-03-03","Issue of March 3, 1943, p. 24; appointments notice expressly says Kollender transferred to OSS",A),
        source(P+"nlrb","https://www.nlrb.gov/sites/default/files/attachments/pages/node-131/nlrb1942.pdf#page=3",
               "Seventh Annual Report of the National Labor Relations Board","National Labor Relations Board",
               "National Labor Relations Board","1942","PDF image 3, front matter; assistant general counsel",A),
        dict(source(P+"nara-215","https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-215.html",
                    "Records of the Office of Strategic Services: Entry 215","National Archives and Records Administration",
                    "National Archives",None,"Letters from the Middle East Labor Desk to Arthur Goldberg, Feb. 14–Mar. 15, 1944",A),
             archival_identifier="RG 226, Entry 215, WN 25956–25959"),
        source(P+"koershuis","https://www.englandspiel.eu/verslagen/KluitersDAGversie2.pdf#page=26",
               "Dutch Agents 1940–1945","Frans Kluiters","Stichting Vriendenkring Nationaal Monument Englandspiel",None,
               "Printed p. 26, J. Koershuis; name variants and wartime affiliation; no prior civilian job",C),
        dict(source(P+"korea",KOREA,"Materials on the Korean Provisional Government: OSS personnel roster",
                    None,"National Institute of Korean History",None,
                    "Source item 00420; full name and Army field artillery assignment, protected field withheld",A),
             archival_identifier="ij_013_0010_00420"),
        source(P+"ocs",OCS,"Field Artillery Officer Candidate School: 1940s Class Rosters",
               None,"Artillery Officer Candidate School History",None,"PDF images 112–113; class of June 1943 for the same-name officer",B),
        source(P+"nomoto","https://discovernikkei.org/en/journal/2022/9/9/ippei-nomoto/",
               "Interview with Ippei Nomoto","Ippei Nomoto (interviewee)","Discover Nikkei / Japanese American National Museum",
               "2022-09-09","Discussion of Nobumichi Ukai, Joe Koide and the use of another person's name",B),
        source(P+"konomy","https://www.pacificcitizen.org/1980/06/charles-kamayatsu-remembered-plus-the-jacl-convention-ahead/",
               "Remembrances of Joe Koide","Jin Konomi","Pacific Citizen","1980-06-27",
               "Period issue, pp. 1 and 8; former coworker’s account of the 1944 OSS affiliation",C),
        source(P+"kondo-obit",PC1966,"Choyei Kondo, 88",None,"Pacific Citizen","1966-12-09",
               "PDF image 5; college in 1905, Los Angeles association after his 1919 move, later insurance representation",C),
        source(P+"kondo-1959","https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.049_%2325_Dec_18_1959.pdf#page=8",
               "DAR to Honor Issei Citizenship Teacher",None,"Pacific Citizen","1959-12-18",
               "Page 8; independent contemporary reporting on Albion attendance and later community work",C),
        source(P+"kogon","https://www.washingtonpost.com/archive/local/2006/06/16/obituaries/ff56a3f3-c725-4ecf-bb5a-6fe32b910824/",
               "Obituaries: David Kogon",None,"The Washington Post","2006-06-16",
               "David Kogon entry, opening career paragraphs: successive government employment, Navy enlistment and OSS assignment",C),
        source(P+"coal","https://www.archives.gov/research/guide-fed-records/groups/223.html",
               "Records of the Office of the Bituminous Coal Consumers’ Counsel",None,"National Archives and Records Administration",None,
               "RG 223, agency history; confirms formal organizational name, not Kogon’s personal post",A),
        source(P+"kohr-obit","https://www.independent.co.uk/news/people/obituary-professor-leopold-kohr-1426254.html",
               "Obituary: Professor Leopold Kohr",None,"The Independent","1994",
               "Chronology of Spanish reporting, Canadian work and 1943–45 Carnegie Endowment research",C),
        source(P+"kohr-study","https://jscholarship.library.jhu.edu/server/api/core/bitstreams/e32b7df6-adda-42f6-8d2c-bb78386ec6c4/content#page=36",
               "Developing to Scale","Heidi Morefield","Johns Hopkins University institutional repository",None,
               "Chapter 1, PDF image 36, discussion of Kohr’s 1937 work as a war correspondent",C),
        source(P+"jane","https://lcnme.com/obituaries/jane-p-kofler/",
               "Jane P. Kofler",None,"The Lincoln County News","2006-11-30",
               "Opening biographical paragraphs; Milwaukee-Downer teaching and dated 1943 OSS appointment",C),
        source(P+"jane-smithsonian","https://sirismm.si.edu/EADpdfs/AAA.philalle.pdf#page=3",
               "Allen Philbrick Papers",None,"Archives of American Art, Smithsonian Institution",None,
               "PDF image 3; provenance of papers lent by Jane Kofler",B),
    ]
    existing = {
        "owi":("b685a211-98e3-5936-bd79-4f9b9438bff0","Office of War Information"),
        "nlrb":("ff44a1b8-3794-5839-bf93-0471ce4d5578","National Labor Relations Board"),
        "navy":("3960fa8e-a551-56cf-8305-b2b9e4961b9d","United States Navy"),
        "interior":("96349132-e4d5-5d1a-a5af-d31945ad6bc6","United States Department of the Interior"),
        "va":("7c0f14fd-7d0e-59f0-899b-f955e5b27ebc","Veterans Administration"),
    }
    orgs = [dict(supplied_organization(db,k,*v),key=P+k) for k,v in existing.items()]
    for k,n,kind,sector,city,area,country,note in (
        ("corps","United States Army Corps of Engineers","Army corps","military",None,None,"United States",
         "Historical sending military organization; separate from the worker’s civilian OWI appointment."),
        ("maxwell","Maxwell Bauer Studios","commercial art studio","arts_and_culture","New York","New York","United States",
         "Historical studio name as given in the registration form; do not merge with book publishers that commissioned artwork."),
        ("slama","Studio of Victor Theodor Slama","commercial art studio","arts_and_culture","Vienna",None,"Austria",
         "Historical working studio named for the artist; sources also give the spelling Viktor."),
        ("albion","Albion College","college","academia_and_research","Albion","Michigan","United States",
         "College named by Pacific Citizen; student status is not employment."),
        ("assoc","Japanese Association in Los Angeles","community association","labor_nonprofit_and_religion","Los Angeles","California","United States",
         "The newspaper calls this the Japanese Association; the legal corporate name and payroll status remain unconfirmed."),
        ("sun","Sun Life Assurance Company of Canada","insurer","finance_and_banking",None,None,"Canada",
         "Only a reported representation relationship and no exact dates are evidenced here."),
        ("coal-office","Office of the Bituminous Coal Consumers’ Counsel","New Deal agency","federal_government",
         "Washington","District of Columbia","United States","Keep the agency distinct from the National Bituminous Coal Commission and the Department of the Interior."),
        ("milwaukee-downer","Milwaukee-Downer College","college","academia_and_research",
         "Milwaukee","Wisconsin","United States","Historical Milwaukee college named by the obituary; do not relabel it Lawrence University."),
    ):
        orgs.append(dict(key=P+k,canonical_name=n,historical_name=n,organization_type=kind,sector=sector,city=city,
                         state_or_region=area,country=country,normalization_notes=note))
    cases = {
        16: ("Henry Koerner","occupation_only_found",1,"high_confidence","verified_employer_found",["Heinrich Sieghart Körner"],
             "The same protected field and literal name identify the Army commercial artist. The city’s historical application, Bard exhibition essay and Delaware museum independently document the Vienna-trained designer’s OWI and OSS trajectory.",
             "Box 415: request dated induction and transfer orders. Use the 1943 Army entry for initial Army evidence; do not equate it with the timing of the Corps of Engineers posting or treat the 1944 dating as an exact induction day.",
             ("delaware","army-record"),[
            result("corps","U.S. Army Corps of Engineers","Army assignment before detail to OSS","military_assignment","high",B,
                "1943 Army entry; later OSS detail, exact effective day unresolved","strongly_date_bounded",
                "The city nomination and the Bard essay place Koerner’s Army Corps of Engineers assignment before his work in the OSS graphics office.",
                "The matched Army entry is August 1943. The Bard essay dates enlistment to 1944; do not adopt it as the initial Army date or infer the date of the Corps assignment.",
                ("city","bard"),("army-record",),immediate=True),
            result("owi","U.S. Office of War Information","Poster designer","employment","high",B,
                "After the 1942 poster competition and before wartime Army assignment","documented_prewar",
                "The Office of War Information brought Koerner into its Manhattan office to design posters before his Army service.",
                "The registration form puts the federal job after the 1942 poster competition and before his Army entry. The Army role was the immediate military predecessor, not OWI.",
                ("city","bard"),("delaware",),field="named",last=True,location=("New York","New York","United States")),
            result("maxwell","Maxwell Bauer Studios","Book-jacket designer","employment","high",B,
                "After arriving in New York in 1939, before OWI","documented_prewar",
                "The city’s registration form identifies Maxwell Bauer Studios as the Manhattan workplace where Koerner designed book jackets.",
                "The application explicitly names the studio; other institutional biographies corroborate commercial artwork but do not identify the employer or give a final date.",
                ("city",),("bard","delaware"),field="named",location=("New York","New York","United States")),
            result("slama","Viktor Theodor Slama","Commercial artist in a poster-design studio","employment","high",B,
                "Following design school, before his departure from Austria in 1938","documented_prewar",
                "After design school, Koerner worked in the Vienna studio of poster artist Viktor Theodor Slama.",
                "The city report and Bard booklet agree on the historical employer and place this work before his 1938 departure.",
                ("city","bard"),field="named",location=("Vienna",None,"Austria")),
        ]),
        17: ("Johan Koershuis","not_started",0,"probable","requires_archival_review",None,
             "Kluiters names J. Koershuis and variants in a wartime OSS context. No earlier work is given, and the unnumbered index entry does not itself confirm all of the variants.",
             "Box 415: check signed aliases and trace earlier civilian or resistance work separately from his OSS dates.",
             ("koershuis",),[]),
        20: ("Jane P Kofler","not_started",0,"high_confidence","needs_temporal_review",["Jane Philbrick"],
             "The obituary gives the same full name and middle initial and specifically identifies her 1943 drafting job at OSS. The Smithsonian finding aid independently connects the name Jane Kofler to the Philbrick family’s archival material.",
             "Box 415: obtain the signed work history and compare dated Milwaukee-Downer faculty records. Do not assume this was her immediate prior job without chronology.",
             ("jane-smithsonian",),[
            result("milwaukee-downer","Milwaukee Downer College","Fine arts and art history teacher","employment","medium",C,
                "Reported after 1932 graduation and before the 1943 OSS appointment; exact employment dates unknown","documented_prewar",
                "The obituary reports that Jane P. Kofler taught fine arts and art history at Milwaukee-Downer College before her wartime drafting appointment.",
                "One source establishes the earlier teaching but does not show that it was the final pre-OSS employment or give a year of appointment.",
                ("jane",),("jane-smithsonian",),field="named",location=("Milwaukee","Wisconsin","United States")),
        ]),
        21: ("John G Kofler","conflicting_sources",1,"conflicting","conflicting_sources",None,
             "A retrospective account names John G. Kofler in the OSS, but the Army exact-field comparison returns another name. The report does not describe his prior work or clear the original field discrepancy.",
             "Box 415: verify his own signed history and wartime field before associating military or artist records with this profile.",
             ("jane","army-cross"),[]),
        22: ("Evan E Koger","not_started",0,"conflicting","conflicting_sources",None,
             "The Korean archival list names Evan E. Koger as a field artillery lieutenant, and a roster names an officer candidate of the same name in 1943. The protected field in the Korean list does not agree with the index. Neither name alone nor rank progression resolves the discrepancy.",
             "Box 415: compare the original officer’s orders and protected field type, signed name and accession timeline. Do not give the unverified school or Army career to the index row.",
             ("korea","ocs"),[]),
        23: ("David Kogon","not_started",0,"high_confidence","needs_temporal_review",None,
             "The obituary names the same uncommon full name and independently places him in the wartime OSS. The exact Navy accession and OSS dates are not in the index or obituary.",
             "Box 415: verify the enlistment, assignment and civilian government separation dates before upgrading the documented sequence. Request the exact job at Interior.",
             ("coal",),[
            result("navy","Navy","Enlisted Navy personnel","military_assignment","medium",C,
                "Wartime enlistment before OSS assignment, dates and prior unit unknown","explicit_immediate",
                "The obituary says Kogon enlisted in the Navy during the war and was assigned to OSS.",
                "The source gives the transition but does not identify the first enlistment or a specific intervening unit; no rank is inferred from the enlistment reference.",
                ("kogon",),immediate=True),
            result("interior","U.S. Department of the Interior","Civilian staff, exact title unknown","employment","medium",C,
                "Brief service before Navy enlistment, dates unknown","documented_prewar",
                "The obituary places his short stint at the Department of the Interior immediately before Navy enlistment.",
                "The employer is named but the source does not establish a job title or separation date.",
                ("kogon",),last=True,field="named"),
            result("coal-office","Office of the Bituminous Coal Consumers’ Counsel","Mineral economist","employment","medium",C,
                "Transferred in 1937; end date unverified","documented_prewar",
                "The obituary identifies Kogon as a mineral economist at the Office of the Bituminous Coal Consumers’ Counsel after a 1937 transfer.",
                "The National Archives corroborates the institutional name and period only, not Kogon’s individual appointment.",
                ("kogon",),("coal",),start="1937",field="named"),
            result("va","Veterans Administration","Clerk","employment","medium",C,
                "From 1936, before transfer in 1937","documented_prewar",
                "The obituary reports that Kogon became a Veterans Administration clerk in Washington in 1936.",
                "This earlier civilian agency appointment is separate from the later coal office and Interior employment.",
                ("kogon",),start="1936",end="1937",field="named",location=("Washington","District of Columbia","United States")),
        ]),
        31: ("Leopold Kohr","not_started",0,"probable","needs_identity_review",None,
             "The historian of development and the obituary document the economist’s freelance reporting in 1937 and later wartime Carnegie work; neither independently ties his chronology to this OSS index filing.",
             "Box 415: check the signed name and dates against Carnegie personnel records. The 1943–45 office appointment may overlap wartime service and is not marked immediate.",
             ("kohr-obit","kohr-study"),[
            result(None,None,"Freelance war correspondent","self_employment","medium",C,
                "Reported in 1937 during the Spanish Civil War","documented_prewar",
                "The obituary and Morefield’s study describe Leopold Kohr as a correspondent during the Spanish Civil War.",
                "The 1937 work is clearly early for the biographical candidate, but neither source identifies a confirmed link to the OSS filing or establishes one employing newspaper.",
                ("kohr-obit","kohr-study"),start="1937",location=(None,None,"Spain")),
        ]),
        32: ("Teiji Koide","not_started",0,"high_confidence","requires_archival_review",["Joe Koide","Nobumichi Ukai"],
             "Nomoto reports that the wartime Joe Koide was Nobumichi Ukai and used the name of another person, Teiji Koide. Konomi independently ties Joe Koide to wartime OSS work. A nominal search under the borrowed name cannot establish earlier employment.",
             "Box 415: look for the signed application and employment history under both names; do not copy records that apply to the other person. Check the full memoir or dated private-employment records for the pre-OSS period.",
             ("nomoto","konomy"),[]),
        43: ("Mortimer Kollender","not_started",0,"confirmed","verified_employer_found",None,
             "The NLRB annual report identifies the uncommon full name and official job. The government’s March 1943 appointments notice explicitly links the outgoing assistant general counsel to OSS. NARA Entry 215 independently records later OSS correspondence.",
             "Box 415: find the effective day of the transfer and any earlier NLRB location or position. Do not substitute the publication date for the transfer date.",
             ("nara-215",),[
            result("nlrb","National Labor Relations Board","Assistant general counsel","employment","confirmed",A,
                "Documented in 1942; transfer announced March 3, 1943","explicit_immediate",
                "Kollender was the National Labor Relations Board’s assistant general counsel and transferred directly to the OSS by March 3, 1943.",
                "The annual report names the employer and title. The contemporary transfer notice gives a latest possible date, not an exact effective day.",
                ("victory","nlrb"),("nara-215",),end="1943-03",immediate=True,last=True,field="named"),
        ]),
        46: ("Choyei Kondo","not_started",0,"probable","needs_identity_review",None,
             "Two issues of Pacific Citizen tie the uncommon name in the index to a Los Angeles community leader and identify his older career. Neither provides a signed OSS link or dates the insurance relationship.",
             "Box 416: verify full identity and first OSS role, and compare association minutes and a dated Sun Life record before claiming employment or immediacy.",
             (),[
            result("albion","Albion College","Student","student","medium",C,"Reported graduation in 1905","documented_prewar",
                "The newspaper names Albion College and dates the probable match’s graduation to 1905.",
                "A separate 1959 issue names the same college but does not independently tie the graduate to OSS. No paid college job is asserted.",
                ("kondo-obit","kondo-1959"),end="1905"),
            result("assoc","Japanese Association","Secretary","professional_affiliation","medium",C,
                "After moving to Los Angeles in 1919; exact dates unknown","documented_prewar",
                "The obituary describes Kondo becoming secretary of the Japanese Association after moving to Los Angeles in 1919.",
                "Earlier organizational affiliation is reported; the job's duration, payroll status and specific corporate body are not established.",
                ("kondo-obit",),location=("Los Angeles","California","United States")),
            result("sun","Sun Life Assurance Co. of Canada","Insurance company representative","professional_affiliation","medium",C,
                "Reported after the Japanese Association role, but without absolute dates","temporal_relation_uncertain",
                "The obituary reports that Kondo later represented Sun Life Assurance Company of Canada.",
                "No payroll, agency contract or specific dates establish this as paid or before OSS. The probable identity requires comparison with the signed filing.",
                ("kondo-obit",)),
        ]),
    }
    affiliations,claims,updates,attempts = [],[],[],[]
    for r,(name,old,n,identity,status,variants,match,follow,context,records) in cases.items():
        pid,actual,box,prior,attempts_before = db.execute("""
            SELECT p.person_id,p.display_name,s.box_number,p.research_status,p.research_attempt_number
            FROM source_records s JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE s.source_page=255 AND s.source_row_number=?
        """,(r,)).fetchone()
        if (actual,box,prior,attempts_before)!=(name,416 if r==46 else 415,old,n):
            raise ValueError(f"Recheck baseline at page 255/{r}.")
        keys = set(context)|{"index"}
        for j,d in enumerate(records,1):
            key = P+f"{r}-{j}"
            keys.update((*d["support"],*d["context"]))
            city,region,country = d["location"]
            pub = "published" if d["grade"] in ("confirmed","high") else "publish_qualified"
            affiliations.append(dict(key=key,person_id=pid,organization_key=P+d["org"] if d["org"] else None,organization_name_as_found=d["as_found"],
                employer_name_status=d["field"],role_title=d["role"],relationship_type=d["kind"],start_date=d["start"],
                end_date=d["end"],date_precision=d["precision"],city=city,state_or_region=region,country=country,
                immediate_pre_oss=d["immediate"],last_civilian_pre_service=d["last"],pre_oss_temporal_basis=d["basis"],
                identity_confidence=identity,claim_confidence=d["grade"],source_quality=d["quality"],publication_status=pub,
                research_notes=d["timing"]))
            kind = "immediate_pre_oss_affiliation" if d["immediate"] else "last_civilian_pre_service" if d["last"] else "other_pre_oss_affiliation"
            claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_type=kind,claim_text=d["statement"],
                evidence_paraphrase=d["statement"],identity_match_assessment=match,match_notes=match,temporal_assessment=d["timing"],
                source_quality=d["quality"],claim_confidence=d["grade"],publication_status=pub,
                sources=[dict(source_key=P+k) for k in d["support"]]+[dict(source_key=P+k,support_type="context_only") for k in d["context"]]))
        updates.append(dict(person_id=pid,identity_status=identity,identity_evidence=match,name_variants=variants,research_status=status,
            manual_review_required=True,archival_review_priority="high" if r in (22,32,46) else "medium",next_action=follow))
        links = "; ".join(d["stable_url"] for d in docs if d["key"] in {P+k for k in keys})
        attempts.append(dict(key=P+f"attempt-{r}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=n+1,
            started_at=started,completed_at=completed,query_text=f"{name}: official, institutional and primary-source review using exact and documented variant names.",
            query_variant_type="institutional_and_temporal_review",outcome="source_reviewed",sources_reviewed=len(keys),
            research_notes=match+" Reviewed: "+links,rejection_reasons="Do not assert a specific date, employer or match beyond the cited evidence.",
            next_action=follow,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(d,access_date=DATE) for d in docs],
                organizations=orgs,affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
