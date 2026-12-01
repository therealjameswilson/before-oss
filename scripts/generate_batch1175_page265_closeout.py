"""Close page 265 with documented maritime service and row-specific referrals."""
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

P = "b1175-p265-close-"
OUT = ROOT / "research/evidence-page265-closeout_batch-1175_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"

# Literal Army census (total, agreeing middle), or None if out of its scope.
HELD = {
    2: ("Madeline M Landwirth",430,(0,0),R,"Madeline M. Landwirth, Madeline Landwirth, period directories and civil service",
        "No literal Army hit or contemporaneous work record with the exact initialized name. The adjacent Herman record and surname collisions do not establish a relationship or workplace.",
        "Inspect the CAF-4 personnel record for full names, any proven variant, locale and signed work history.",()),
    3: ("Clarence Lane",431,(28,0),I,"Clarence Lane, civilian, conservation employment, local newspapers and federal records",
        "Twenty-eight bare-name Army entries offer no bridge to this unnumbered civilian. Oregon's newspaper documents a same-name community role; the Oklahoma conservation history has another bare-name lead, not corroboration for the OSS employee.",
        "Recover full name and locality in Box 431 before considering community or occupational records.",("clarence-oregon","clarence-ok")),
    5: ("Gladys J Lane",430,(1,0),I,"Gladys J. Lane, Gladys Lane, clerical and period directory searches",
        "The single literal Army result omits the middle portion. Uninitialized and substantially later exact-name references do not verify the wartime CAF-5 worker or an earlier employer.",
        "Obtain the original civilian appointment and full J., and compare its dated previous-work statement.",()),
    6: ("James W Lane",430,(238,22),I,"James W. Lane, James Lane and Layne; earlier civilian work and war records",
        "Twenty-two of 238 literal Army names agree on W. A 1966 travel article identifies a same-name film associate producer decades later, without a wartime link. Do not move the producer's employer backward or choose a same-name war record.",
        "Verify full W., birth cohort, first civilian appointment and another corroborating marker before choosing a career.",("james-nevada",)),
    7: ("John C. E. Lane",430,(234,15),I,"John C. E. Lane, John C E Lane, expanded middle names and period personnel records",
        "Fifteen of 234 literal Army results agree on the first printed middle initial, not necessarily both. No protected field or separate record verifies C. E. Another indexed John Lane does not supply his earlier occupation.",
        "Compare the full double initials, original signature and initial work location; keep the two John filings distinct.",()),
    9: ("Louise E Lane",430,(1,0),I,"Louise E. Lane, Louise Lane, period office and work-directory searches",
        "The single literal Army candidate disagrees on the middle portion. Other Louise Lane records lack the complete name or a wartime bridge for this CAF-4 entry.",
        "Recover full E. and signed former employer; check former names only if documented.",()),
    10: ("Olga Lane",430,(0,0),I,"Olga Lane, earlier agriculture, historical identity and occupational sources",
         "A Lancaster municipal history reports prewar farming for a woman named Olga Lane, but it provides no independent connection to this unnumbered OSS filing. No literal Army comparison corroborates her identity.",
         "Verify full name and first placement; compare the Lancaster records only after a separate identity match.",("olga-ranch",)),
    11: ("Robert A Lane",430,(223,11),I,"Robert A. Lane without suffix; civilian and war records, separate numbered Junior filing",
         "Eleven of 223 literal Army names carry A. The unnumbered spelling has no suffix and is preserved separately. Neither the other index row nor a same-name ranch biography identifies this person.",
         "Compare both Box 430 dockets, age and prior work declarations. Do not create one shared career.",()),
    12: ("Robert A. Lane Jr.",430,(223,11),I,"Robert A. Lane Jr., Master Sergeant; officer/noncommissioned rosters and early work",
         "The printed nine-digit field is outside the pinned ordinary Army comparison. Eleven literal candidates agree on A., not necessarily Junior. The unnumbered Robert A. Lane filing is not enough to resolve the pair.",
         "Verify original field type and suffix against enlistment and the first OSS assignment; keep the pair unmerged.",()),
    14: ("Virginia Lane",430,(2,0),I,"Virginia Lane, WAC and civilian appointment; named wartime history and earlier work",
         "The Minnesota Historical Society documents Virginia Lane Frazier and her WAC service, but no independent record ties that identity to this unnumbered CAF-3 civilian filing. The two Army bare-name entries cannot establish a pre-OSS employer.",
         "Compare the original hiring name, prior work and any documented change of name before using the WAC history.",("virginia-mnhs",)),
    15: ("Geraldine J Laneau",432,(0,0),R,"Geraldine J. Laneau, Laneau/Lanneau/La Neau and civil work",
         "No literal Army result. Variant names in later sources do not independently identify this civilian CPC-3 filing or date an earlier role.",
         "Verify the signed surname spelling and full J.; use the prior-employment portion of the application.",()),
    16: ("Harry E Lang",431,(25,1),I,"Harry E. Lang, Harry Lang, dated screen/radio credits and civilian OSS sources",
         "Only one of 25 literal Army names agrees on E. Film databases identify a same-initial actor, and a local museum has a 1994 volunteer identification item under the same name. Neither independently links the CAF-9 filing to a prewar occupation.",
         "Check the civilian file's location, full E. and prior profession before accepting either namesake.",("harry-late",)),
    17: ("John W Lang",431,(116,6),I,"John W. Lang, John Lang and Lang/Lange; Army/OSS and earlier occupations",
         "Six of 116 literal Army names carry W. No independent bridge establishes an identity for the unnumbered listing. A bare-name war or occupation result is not sufficient.",
         "Obtain full W., locale and dated prior work or first military appointment.",()),
    18: ("Milan Lang",431,(1,0),I,"Milan Lang, Milan Láng and Lang/Lange variants; Central European records",
         "One literal Army bare-name result lacks a bridge to the unnumbered row. Croatian museum material identifies a same-name ethnographer, but does not substantiate OSS association or this filing's earlier work. No nationality is inferred.",
         "Check original full identity, birthplace or wartime branch before researching employment in a particular country.",("milan-museum",)),
    20: ("Robert E Lang",431,(112,9),I,"Robert E. Lang, 1st Lt; distinguish Robert P. Lang, officer registers and earlier duty",
         "No shortened comparison hit. Nine of 112 literal Army names agree on E. Other branches' same-name officers lack a matching field and the earlier Robert P. Lang occupation cannot be transferred.",
         "Match full E. and original commission, then obtain dated first duties and civilian record.",()),
    22: ("John F Langan",431,(25,4),I,"John F. Langan, John Langan, wartime records and prewar employers",
         "Four of 25 literal Army candidates agree on F. The unnumbered index does not distinguish them. Other period mentions and directory surnames do not give two independent matches.",
         "Verify the full F., original appointment and first workplace; compare independent period records after resolving identity.",()),
    23: ("Teresa C Langan",431,(0,0),R,"Teresa C. Langan, Theresa Langan, exact and variant civilian work searches",
         "Literal Army search returned no candidate. Older or later Teresa Langan namesakes and search results sharing only parts of the name do not identify a prewar employer.",
         "Request the CAF-5 filing, full C. and independently dated employment; preserve both given-name spellings as search alternatives only.",()),
    33: ("Edward J Langford",431,(6,1),I,"Edward J. Langford, John Edward variants; Army, cemetery and earlier occupation",
         "The exact WWII Army field had no hit; one of six literal names agrees on J. A cemetery transcription for Edward J. Langford records World War I horseshoer service, not a matching WWII field or proof of this filing's identity.",
         "Get the signed full J., birth cohort and both military histories before attaching World War I service or civilian work.",("edward-va",)),
    35: ("William C Langley",431,(57,2),I,"William C. Langley, second lieutenant, Army officer lists and earlier work",
         "The shortened Army probe was negative and two of 57 literal Army names agree on C. A British 1939 register transcription lists a namesake in general labor but supplies no bridge to this OSS lieutenant.",
         "Match the original shortened field and commission to full name and locale before assigning work or nationality.",("langley-uk",)),
    39: ("Thomas E Langton",431,(3,1),I,"Thomas E. Langton, Thomas Langton and Elliot spelling candidates; earlier work and civil-service",
         "One of three literal Army names carries E. The unnumbered CAF-4 record does not link to it. Other Langton records and undated biographical leads do not establish pre-OSS work.",
         "Inspect the original CAF-4 appointment, full middle name and geographically corroborated employment statement.",()),
    40: ("Albert G Lanier",432,(4,1),I,"Albert G. Lanier, Albert Lanier, military captain and earlier occupation",
         "No seven-digit comparison match; one of four literal Army results carries G. Bare-name military and university mentions do not distinguish the indexed captain.",
         "Get the commission, full G., branch and earlier appointment or employer in the signed record.",()),
    41: ("Elmer E Lanier",432,(2,2),I,"Elmer E. Lanier, Elmer Lanier, wartime service and dated civilian work",
         "There are two literal initialized Army candidates and no shortened-field hit. A Kinston cemetery transcription gives an exact-name lead but no independent link to the technical sergeant or prior occupation.",
         "Verify the original number type, service branch and place before adopting either Army or cemetery record.",("elmer-kinston",)),
    42: ("Rayford R Lanier",432,(0,0),I,"Rayford R. Lanier, Rayford Lanier and Rayford/Raiford variations; wartime press and yearbooks",
         "The university yearbook entry explicitly uses Junior. The bare and initialized names in regional sources do not independently connect to the CAF-2 paperwork. No data from a junior or family member is transferred.",
         "Check the full middle name, suffix if any and recorded civilian work on the original appointment.",("rayford-jr",)),
    44: ("Jettie Mae B Lankford",432,None,I,"Jettie Mae B. Lankford, Jettie Banks, Lankford/Langford and period employment",
         "The multiword given name is outside the bounded literal Army census; it was not counted as a negative result. A published anniversary index gives Jettie Banks and Bailey Lankford in 1944. That contextual naming lead alone does not establish the OSS identity or earlier work.",
         "Request the CAF-3 application, verify any former surname from the original records and identify a dated job independently.",("jettie-index",)),
    46: ("Robert L Lanning",432,(12,0),I,"Robert L. Lanning, Lanning/Laning, lieutenant and commission records",
         "All twelve literal Army names differ in middle information. The six-digit field falls outside the ordinary comparison and naval casualties include a Robert F. Lanning, not independent support for L. A state birth index establishes a same-name lead but not a job or military identity.",
         "Confirm original branch, full L., protected-field label and earlier assignment or employment.",("lanning-pa",)),
}


def build(db,comparison,census,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pin,265):
        raise ValueError("Use the pinned page 265 comparison and literal census.")
    rows={e["row"]:e for e in comparison["rows"] if e["page"]==265}
    for r in (20,27,33,35,40,41):
        item=rows[r]
        basis="exact_eight_digit" if r==33 else "seven_digit_zero_padded_lead"
        if (item["comparison_basis"],item["shared_identifier"],item["matches"])!=(basis,False,[]):
            raise ValueError(f"Recheck the negative bounded comparison at 265/{r}.")
    remaining=db.execute("""
        SELECT s.source_row_number FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=265 AND p.research_status='not_started'
    """).fetchall()
    if {r for (r,) in remaining}!={27,*HELD}:
        raise ValueError("Recheck the full unreviewed cohort.")
    for first,second,group in ((7,8,"p265-john-lane-b619"),(11,12,"p265-robert-a-lane-b619"),(19,20,"p265-robert-lang-b619")):
        pair=db.execute("""
            SELECT p.person_id,p.possible_duplicate_group FROM source_records s JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE s.source_page=265 AND s.source_row_number IN (?,?) ORDER BY s.source_row_number
        """,(first,second)).fetchall()
        if len(pair)!=2 or pair[0][0]==pair[1][0] or any(g!=group for _,g in pair):
            raise ValueError(f"Recheck separate possible duplicates at 265/{first} and /{second}.")
    idx,army,*_=official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=265",
             archival_identifier="RG 226, Entry A1-224, Boxes 430–432",locator="Printed p. 265; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned bounded field and literal Army entry checks; exclusions are not no-result searches"),
        source(P+"clarence-oregon","https://oregonnews.uoregon.edu/lccn/sn97071090/1943-10-08/ed-1/seq-3.pdf#page=1",
               "Pioneers Name Clarence Lane New President",None,"Medford Mail Tribune / Historic Oregon Newspapers","1943-10-08",
               "Image 3, Ashland same-name community role; no independently linked OSS identity",C),
        source(P+"clarence-ok","https://conservation.ok.gov/wp-content/uploads/2023/08/HistoryOfConservationInOklahoma_BookScan_Reduced.pdf#page=101",
               "History of Conservation in Oklahoma",None,"Oklahoma Conservation Commission",None,
               "PDF image 101, Latimer County entry; different bare-name lead",B),
        source(P+"james-nevada","https://travelnevada.com/wp-content/uploads/2025/04/1966-Summer.pdf#page=8",
               "Nevada Magazine, summer 1966",None,"Nevada Magazine / Travel Nevada","1966",
               "PDF image 8, James W. Lane credited as associate producer decades after OSS",C),
        source(P+"olga-ranch","https://www.cityoflancasterca.org/home/showpublisheddocument/7434/635775792210230000#page=11",
               "Lane Ranch historic report",None,"City of Lancaster, California","2007",
               "PDF image 11, farming account and dated property record; no OSS connection",B),
        source(P+"virginia-mnhs","https://www.mnhs.org/mnopedia/search/index/person/frazier-virginia-lane-1921-2012",
               "Frazier, Virginia Lane (1921–2012)","Jokeda Bell","Minnesota Historical Society",None,
               "Career account and archival references for Virginia Lane Frazier; not linked to this CAF-3 filing",B),
        source(P+"harry-late","https://hub.catalogit.app/lakewood-historical-society/folder/entry/badge-identification-2",
               "Badge, Identification",None,"Lakewood Historical Society","1994",
               "Identification artifact, same-name volunteer; too late and not independently linked",B),
        source(P+"milan-museum","https://mdc.s20.novena.hr/UserFiles/Image/Interliber/Katalog_Interliber2014.pdf#page=55",
               "Catalog of museum publications: Milan Lang 1863–1953",None,"Muzejski dokumentacijski centar, Zagreb","2014",
               "PDF image 55, exhibit publication documenting a Croatian namesake",B),
        source(P+"edward-va","https://www.interment.net/united-states/california/san-mateo-county/san-bruno/golden-gate-national-cemetery/transcription/75.php?page=740",
               "Golden Gate National Cemetery burial transcription",None,"Interment.net / Department of Veterans Affairs data",None,
               "Edward J. Langford entry gives a World War I role; no independently matched WWII number",C),
        source(P+"langley-uk","https://www.twhc.org.uk/census/1939HealthR.pdf#page=167",
               "1939 Register transcription",None,"Trowbridge and Westbury Historic Centre","1939",
               "PDF image 167, same-name general labourer; no link to the OSS lieutenant",C),
        source(P+"elmer-kinston","https://www.interment.net/data/us/nc/lenoir/westview/surnames-l-q.htm",
               "Westview Cemetery burial transcription: surnames L–Q",None,"Interment.net",None,
               "Kinston cemetery name lead; no wartime linkage or earlier occupation",C),
        source(P+"rayford-jr","https://digital.lib.ecu.edu/encore/ncgre000/00000016/00015324/00015324.pdf#page=348",
               "The Buccaneer",None,"East Carolina University Digital Collections",None,
               "PDF image 348, student entry explicitly gives Rayford R. Lanier Jr.",B),
        source(P+"jettie-index","https://www.obcgs.com/wp-content/uploads/2015/08/AnnvData.pdf#page=12",
               "Index of Anniversaries 1890–2014",None,"Old Buncombe County Genealogical Society",None,
               "PDF image 12, Banks/Lankford index entry; points to a 1994 anniversary notice, not an employment record",C),
        source(P+"lanning-pa","https://www.pa.gov/content/dam/copapwp-pagov/en/phmc/documents/archives/research-online/documents/1920-L.pdf#page=168",
               "Pennsylvania Division of Vital Statistics: Births, 1920, L",None,"Pennsylvania Historical and Museum Commission","1920",
               "PDF image 168, same initialized name; no wartime or employment link",A),
        dict(source(P+"maritime","https://krigsseilerregisteret.no/en/forlis/220967",
                    "M/S Grenanger: maritime inquiry and master's report","Norwegian maritime inquiry records","Krigsseilerregisteret / ARKIVET Peace and Human Rights Center",
                    "1942-05-11","See Sjøforklaring: fifth witness, Borge Langeland; April 11 loss and master's report dated April 20",A),
             archival_identifier="Krigsseilerregisteret, maritime loss 220967, M/S Grenanger"),
        source(P+"farsund","https://www.farsund.kommune.no/tjenester/kultur-idrett-og-fritid/make-waves/plakett-1-krigsseilere/krigsseilere-fra-lister/#page=17",
               "War sailors from Lister",None,"Farsund kommune","2024-06",
               "PDF image 17, name columns corroborate Borge Langeland Olsen and Flekkefjord",A),
        dict(source(P+"usafa","https://usafa.insigniails.com/Library/DigitalMedia/Finding%20Aid_MS%2053-Carpetbaggers%20492nd%20Bombardment%20Group343bb57db13f4bea8268ac9efbcc77a8.pdf#page=57",
                    "MS 53: Carpetbaggers, 492nd Bombardment Group finding aid",None,"U.S. Air Force Academy McDermott Library",
                    None,"Finding aid p. 36, report and personal papers of wartime OSS participant Borge Langeland",A),
             archival_identifier="MS 53 Addendum 2, Series Three, Box 20, folders 9–10"),
        source(P+"colby","https://www.cia.gov/resources/csi/static/Skis-and-Daggers.pdf",
               "OSS Operations in Norway: Skis and Daggers","William E. Colby","CIA Center for the Study of Intelligence",None,
               "Participant recollection identifies Langeland and notes his promotion to lieutenant",A),
        source(P+"borge-obit","https://www.legacy.com/us/obituaries/nola/name/captain-langeland-obituary?id=14175454",
               "Captain Borge Langeland obituary",None,"The Times-Picayune via Legacy","2010-03",
               "Career paragraphs give Norwegian merchant service, the Grenanger role, joining the 99th Infantry Battalion, then OSS; sinking year conflicts with 1942 inquiry",C),
        source(P+"borge-history","https://gjefsjo.no/2015/03/artikkel-om-operasjon-rype-i-tidsskriftet-militaerhistorie/",
               "Article on Operation Rype in Militærhistorie, no. 3","Frode Lindgjerdet","Militærhistorie / Gjefsjøen","2015",
               "Career context identifies lieutenant Langeland as a former ship radio operator and describes earlier unit recruitment",C),
    ]
    orgs=[
        dict(key=P+"merchant",canonical_name="Norwegian Merchant Marine",historical_name="Norwegian Merchant Marine",
             aliases=["Norsk handelsflåte"],organization_type="national merchant shipping service",
             sector="business_and_industry",country="Norway",
             normalization_notes="National civilian shipping sector as cited; not a single paymaster or the Norwegian Navy."),
        dict(key=P+"99th",canonical_name="99th Infantry Battalion (Separate), U.S. Army",
             historical_name="99th Infantry Battalion",organization_type="U.S. Army infantry battalion",
             sector="military",country="United States",
             normalization_notes="The unit as named in Langeland's career notice; distinguish from infantry divisions and Norwegian forces."),
    ]
    cases={}
    for r,(name,box,expected,status,_,reason,action,refs) in HELD.items():
        count=census["counts_by_printed_row"].get(str(r))
        if (None if count is None else (sum(count.values()),count.get("middle_agrees",0)))!=expected:
            raise ValueError(f"Recheck literal census eligibility and results for 265/{r}.")
        cases[r]=(name,box,"not_started",0,"ambiguous" if status==I else "unresolved",status,None,
                  reason,f"Box {box}: {action}",("army",*refs),[])
    cases[27]=("Borge O Langeland",431,"not_started",0,"high_confidence","completed",["Borge Langeland Olsen"],
        "The unusual given and family names match the direct 1942 maritime witness and the Air Force Academy's personal-paper finding aid for the OSS participant. The maritime roster and Farsund list preserve Olsen, consistent with O.; Colby independently identifies his later lieutenant grade. The shortened printed Army field did not produce a comparison hit.",
        "Box 431: verify protected field, appointment and whether the documented infantry unit was the immediate predecessor. Check the crew agreement for a legal merchant employer and employment dates.",
        ("usafa","farsund","army"),[
            result("merchant","Norwegian Merchant Marine","Second mate and ship radio operator, M/S Grenanger","professional_affiliation","high",A,
                   "A May 1942 inquiry records the role at the April 1942 loss; overall tenure unknown","documented_prewar",
                   "The May 1942 maritime inquiry identifies Borge Langeland as the Grenanger’s second mate and radio operator at the April 1942 loss.",
                   "The vessel role is directly documented. The obituary gives 1943 for the sinking, but the contemporary inquiry and signed master's report agree on April 1942. Neither names a payroll employer or proves this was his last civilian berth.",
                   ("maritime",),("borge-obit","borge-history","usafa")),
            result("99th","99th Infantry Battalion","Army serviceman (rank at transfer unverified)","military_assignment","high",C,
                   "After Norwegian merchant service, before later OSS selection; effective dates not established","documented_prewar",
                   "The career obituary reports that Langeland joined the U.S. Army’s 99th Infantry Battalion after merchant service and was later selected for OSS.",
                   "The historical article corroborates recruitment from the Army and his OSS role, but no assignment order or exact departure date establishes immediate transfer.",
                   ("borge-obit",),("borge-history","colby","usafa"),location=(None,None,"United States")),
        ])
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=265,
               reviewer="Before OSS: contemporary merchant role and reviewed career and identity referrals")
    urls={d["key"][len(P):]:d["stable_url"] for d in docs}
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        if r in HELD:
            _,_,_,_,query,reason,*_=HELD[r]
            a.update(query_text=f"Printed p. 265/{r}: {query}; OSS index, bounded Army context, and targeted occupational or archival discovery.",
                     query_variant_type="archival_research_and_disambiguation",rejection_reasons=reason)
        refs=[urls[k] for k in cases[r][9] if k!="army"]
        if refs:
            a["research_notes"]+=" Reviewed context: "+"; ".join(refs)+"."
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
