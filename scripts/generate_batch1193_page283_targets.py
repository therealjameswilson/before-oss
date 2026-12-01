"""Review seven page 283 identities, including separate Lossowski originals."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1193-p283-target-"
OUT = ROOT / "research/evidence-page283-targets_batch-1193_2026-12-01.json"
I, T, R, E = "needs_identity_review","needs_temporal_review","requires_archival_review","documented_prewar_employer_found"
NYU = "https://findingaids.library.nyu.edu/tamwag/alba_071/"
STRIKE = "https://www.marxists.org/history/usa/pubs/dailyworker/1939/v16-n214-sep-07-1939-DW-Q.pdf#page=3"
DART = "https://archive.dartmouthalumnimagazine.com/article/1960/7/1/deaths"
TEARA = "https://teara.govt.nz/en/biographies/4l14/lovelock-john-edward"


def build(db, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pair=db.execute("""
        SELECT s.source_row_number,p.person_id,p.possible_duplicate_group,s.rank_normalized,length(s.serial_number_normalized)
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE s.source_page=283 AND s.source_row_number IN (25,26) ORDER BY 1
    """).fetchall()
    if len({r[1] for r in pair})!=2 or [(a,c,str(d or ""),e) for a,_,c,d,e in pair]!=[
        (25,"p283-vincent-lossowski-b621","",7), (26,"p283-vincent-lossowski-b621","CAPT",8)
    ]:
        raise ValueError("Recheck the two Lossowski originals independently.")
    idx,army,*_=official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=283",
             archival_identifier="RG 226, Entry A1-224, Boxes 463–464",locator="Printed p. 283; original spellings and ranks"),
        dict(army,key=P+"army",locator="Literal-name counts; exact and padded nonmatches under reviewed comparison"),
        dict(source(P+"nyu",NYU,"Guide to the Vincent Lossowski Papers","Tamiment Library and Robert F. Wagner Labor Archives",
                    "New York University Libraries",None,"ALBA.071, biographical note; 1939 plant, Coast Guard service, then OSS; Army captain",B),
             archival_identifier="ALBA.071"),
        source(P+"newspaper",STRIKE,"Daily Worker, September 7, 1939",None,"Daily Worker; Marxists Internet Archive facsimile",
               "1939-09-07","Printed p. 3, article on Burndy Engineering’s strike; names factory and unions, not individual Lossowski",C),
        dict(source(P+"roll18","https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/directors-microfilm-roll-list.pdf#page=25",
                    "Director’s Office microfilm roll list","National Archives and Records Administration",
                    "National Archives and Records Administration",None,
                    "PDF image 25, roll 18; April 24, 1945, Lossowski letter and listed reports, not the underlying documents",A),
             archival_identifier="RG 226, Director’s Office, Roll 18"),
        source(P+"oral","https://albavolunteer.org/2024/05/in-the-north-african-desert-thinking-of-stalingrad-vince-lossowski-remembers-the-war-years/",
               "In Africa, Thinking of Stalingrad: Lossowski Recalls the War Years","Vincent Lossowski",
               "The Volunteer / Abraham Lincoln Brigade Archives","2024-05",
               "Interview reprint and editorial introduction; identifies the same man, 1942 recruitment and Spanish service",C),
        source(P+"dart",DART,"Deaths: Richard Jewett Lougee ’27",None,"Dartmouth Alumni Magazine","1960-07",
               "Memorial, college class of 1927; Dartmouth teaching, American Geographical Society research and OSS work",B),
        source(P+"dartcolby","https://archive.dartmouthalumnimagazine.com/article/1939/10/1/1888",
               "Class notes: 1888",None,"Dartmouth Alumni Magazine","1939-10",
               "Contemporary class report names Richard J. as head of Colby’s Geology Department",C),
        source(P+"physgeo","https://www.erudit.org/en/journals/gpq/1999-v53-n1-gpq152/004879ar.pdf#page=12",
               "History of research on glaciation in the White Mountains, New Hampshire (U.S.A.)",
               None,"Géographie physique et Quaternaire / Érudit","1999",
               "PDF image 12, chronology of Richard J. Lougee’s teaching, including 1927–28 at Dartmouth",C),
        source(P+"iu","https://honorsandawards.iu.edu/awards/honoree/8820.html",
               "Chauncey Louttit","Indiana University","Indiana University Honors and Awards",None,
               "Biographical note on Indiana appointment and Navy service; does not establish a civilian OSS appointment",B),
        dict(source(P+"yale","https://ead-pdfs.library.yale.edu/2948.pdf#page=3",
                    "Guide to the Chauncey McKinley Louttit Papers","Yale University Library","Manuscripts and Archives, Yale University Library",None,
                    "Biographical and collection notes; no connection to the indexed P-6 appointment established",B),
             archival_identifier="MS 333"),
        source(P+"nz",TEARA,"Lovelock, John Edward",None,"Te Ara – Dictionary of New Zealand Biography",
               "1998","Wartime paragraph identifies Cynthia Wells James, her American Hospital secretary role and OSS; no start or end dates",B),
        source(P+"mocat","https://www.govinfo.gov/content/pkg/GOVPUB-GP3-65aecd90ec683b2709ef5ad25134c973/pdf/GOVPUB-GP3-65aecd90ec683b2709ef5ad25134c973.pdf#page=72",
               "Monthly Catalog of United States Public Documents, September 1937",None,"U.S. Government Printing Office","1937-09",
               "PDF image 72, Val Lorwin author credit for a cooperative-activities study; publication is not an appointment",A),
        source(P+"oregon","https://csws.uoregon.edu/sites/default/files/2023-02/CSWS_2010-Annual_Review.pdf#page=7",
               "Center for the Study of Women in Society: 2010 Annual Review",None,"University of Oregon","2010",
               "PDF image 7, Val Lorwin labor history and later State Department context; does not date a pre-OSS appointment",B),
        source(P+"cia-pointer","https://www.cia.gov/readingroom/docs/SPECIAL%20FUNDS%20BRANCH%20HIST%5B16106938%5D.pdf#page=33",
               "Special Funds Branch history (archival lead)","Office of Strategic Services","CIA Electronic Reading Room",None,
               "Indexed PDF image 33, possible mention of Ferne Losby; full document endpoint redirected to the Reading Room landing page",A),
    ]
    known = {
        "guard":("37a8f326-bc36-5bb7-9c9c-078500d96f92","United States Coast Guard"),
        "dartmouth":("876621b2-b018-55a7-800e-242fe98b2deb","Dartmouth College"),
        "colby":("e3f2ae84-3910-5194-a88c-4e4513aba883","Colby College"),
    }
    orgs = [dict(supplied_organization(db,k,*v),key=P+k) for k,v in known.items()]
    orgs += [
        dict(key=P+"burndy",canonical_name="Burndy Engineering Company",historical_name="Burndy Engineering Company",
             aliases=["Brundy Engineering (NYU finding-aid spelling)"],organization_type="electrical equipment manufacturer",
             sector="business_and_industry",city="Bronx",state_or_region="New York",country="United States",
             normalization_notes="NYU records Brundy; the September 1939 report of the same Bronx plant strike gives Burndy. Preserve the observed source spelling separately."),
        dict(key=P+"ags",canonical_name="American Geographical Society",historical_name="American Geographical Society",
             organization_type="learned society",sector="academia_and_research",country="United States",
             normalization_notes="Research affiliation; no salary or employment contract is inferred."),
    ]
    cases = {
        18: ("Val R Lorwin",463,"not_started",0,"probable",I,None,
             "The same rare name is credited in a 1937 federal publications catalog and discussed in a university biographical note. Neither source establishes the earliest wartime assignment or the exact relationship of publication to employment. The Army census name agrees on R., but the printed field retrieves no card.",
             "Box 463: verify signed full R., grade, recruiting office and previous employer. Seek a dated appointment rather than infer a federal job from the publication or use later State Department work.",
             ("army","mocat","oregon"),[]),
        21: ("Ferne F Losby",463,"not_started",0,"unresolved",R,None,
             "The printed CAF-7 row has no protected field and there is no literal Army name. Search discovery points to a Special Funds Branch history that may name Ferne Losby, but its original PDF link redirects in the accessible Reading Room. No role is accepted from discovery text, and an OSS role would not itself prove earlier work.",
             "Box 463: request first civilian appointment and prior employment; request the branch history under identifier 16106938, image 33, from a usable archival copy.",
             ("army","cia-pointer"),[]),
        25: ("Vincent Lossowski",463,"not_started",0,"ambiguous",I,None,
             "The two Box 463 originals remain separate. The named archive and oral history connect the historical Vincent Lossowski to OSS; the explicit Army captain evidence most securely matches the other original. This original lacks a usable grade and the padded candidate did not retrieve an Army card; no civilian or Coast Guard history is copied to it.",
             "Box 463, row 25: compare the signed file and protected field to the separately filed captain entry. Request the original director’s office material, not just the media list.",
             ("army","nyu","roll18","oral"),[]),
        26: ("Vincent Lossowski",463,"not_started",0,"high_confidence",E,None,
             "The named NYU papers identify Vincent Lossowski’s wartime OSS service and Army captain grade, aligning with this printed captain filing. An autobiographical interview and a separate OSS roll reference corroborate the wartime identity. The other ungraded filing has a different protected field format, and is not assigned this history.",
             "Box 463: verify the signed captain service field, Coast Guard posting and dates, and 1939 plant duties and departure. Leave the ungraded filing separate.",
             ("roll18","oral","army"),[
                 result("burndy","Brundy Engineering plant","Factory worker (specific duties not stated)","employment","high",B,
                        "Documented at the plant in September 1939; exact appointment dates not known","documented_prewar",
                        "NYU’s biography places Lossowski at the Bronx Brundy Engineering plant and in its September 1939 labor dispute; contemporary coverage of that strike spells the firm Burndy Engineering.",
                        "The newspaper verifies the factory name and strike, not his participation. The finding aid separately mentions earlier machinist work in Rochester, not a trade at the Bronx plant. The evidence does not establish that this was his final civilian job.",
                        ("nyu",),("newspaper","oral","index"),field="named",location=("Bronx","New York","United States")),
                 result("guard","Coast Guard","Coast Guard service (unit not identified)","military_assignment","high",B,
                        "Brief service before OSS recruitment in 1942; exact sequence within 1942 unknown","documented_prewar",
                        "The NYU biographical note places brief U.S. Coast Guard service before Lossowski’s 1942 OSS recruitment.",
                        "This is a documented military affiliation, not civilian employment or a confirmed direct transfer. No Coast Guard unit, grade, or exact end date is identified.",
                        ("nyu",),("oral","roll18"),end="1942"),
             ]),
        33: ("Richard J Lougee",463,"not_started",0,"high_confidence",E,["Richard Jewett Lougee"],
             "Dartmouth’s memorial explicitly identifies Richard Jewett Lougee as an OSS research analyst, agreeing on the distinctive indexed name and middle initial. Contemporary Dartmouth class notes corroborate the same graduate’s position at Colby; no Army card with the correct initial was found.",
             "Box 463: confirm P-4 appointment date and whether the Colby position was actually the last civilian employment. Verify dates for the separately mentioned Vermont position.",
             ("army",),[
                 result("colby","Colby College","Head of the Geology Department","employment","high",C,
                        "Contemporary report in October 1939; tenure and OSS transition not yet bounded","documented_prewar",
                        "A contemporary Dartmouth report identifies Richard J. Lougee as head of Colby College’s Geology Department in 1939.",
                        "The later memorial corroborates the chairmanship but does not establish his last civilian employer before the first OSS appointment.",
                        ("dartcolby","dart"),field="named",location=("Waterville","Maine","United States")),
                 result("dartmouth","Dartmouth College","Instructor in geology","employment","high",B,
                        "After graduation, 1927–1928","documented_prewar",
                        "Dartmouth’s memorial identifies geology instruction after his 1927 graduation; a scholarly history dates his Dartmouth teaching to 1927–1928.",
                        "This was employment after the undergraduate period, distinctly before his wartime service.",
                        ("dart","physgeo"),start="1927",end="1928",field="named",location=("Hanover","New Hampshire","United States")),
                 result("ags","American Geographical Society","Geological research","professional_affiliation","high",B,
                        "1929–1932 according to the Dartmouth memorial","documented_prewar",
                        "Dartmouth’s memorial records Lougee doing research for the American Geographical Society from 1929 to 1932.",
                        "The source states the affiliation, not employment terms or salary.",
                        ("dart",),start="1929",end="1932"),
             ]),
        38: ("Chauncey M Louttit",463,"not_started",0,"probable",I,None,
             "Indiana University’s personnel biography and the Yale papers support a specific academic career and Navy background for Chauncey McKinley Louttit. Neither ties the named Navy service to the printed civilian P-6 filing or its date. The unusually close name alone is not used to attach an earlier employer.",
             "Box 463: confirm the signed P-6 employment or attachment, and compare it with Navy assignment dates and the university’s appointment chronology.",
             ("army","iu","yale"),[]),
        46: ("Cynthia W Lovelock",464,"not_started",0,"high_confidence",T,["Cynthia Wells James"],
             "The New Zealand national biography explicitly identifies Cynthia Wells James’s own OSS service and her work as a secretary at the American Hospital. The distinctive full given and middle names and documented later surname fit the indexed name. The description introduces both roles in its 1945 narrative; it does not date or order them.",
             "Box 464: verify the signed appointment under the original or later surname and identify the American Hospital and appointment dates. Do not assign that work as pre-OSS without documentary chronology.",
             ("army","nz"),[]),
    }
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=283,
               reviewer="Before OSS: printed evidence, contemporary reporting and institutional biographies")
    for d in b["sources"]:
        d["access_date"]="2026-12-01"
    for a in b["research_attempts"]:
        row=int(a["key"].rsplit("-",1)[1])
        a["rejection_reasons"] = {
            18:"Publication byline, postwar history and Army name alone do not establish a pre-OSS employer.",
            21:"The item link redirects and the indexed wartime reference does not establish pre-OSS work.",
            25:"No signed link or grade ties this separate original to the captain’s career.",
            26:"No actual transfer order or specific job title at Burndy was inspected.",
            33:"Colby service is dated, but an exact first OSS date and intervening roles have not been found.",
            38:"The university sources do not independently establish the indexed wartime civilian appointment.",
            46:"The biography does not date or sequence hospital work and OSS service.",
        }[row]
    return b


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database",type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
