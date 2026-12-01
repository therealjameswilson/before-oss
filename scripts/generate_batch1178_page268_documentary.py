"""Checkpoint Laughlin, Laundergan and Laverge before the full page 268 review."""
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
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1178-p268-doc-"
OUT = ROOT / "research/evidence-page268-documentary_batch-1178_2026-11-30.json"
GUGGENHEIM = "https://s3.amazonaws.com/archives.phillipscollection.org/pdf/IRD_1382_a.pdf"
TOBACCO = "https://files.core.ac.uk/download/pdf/232566012.pdf"


def build(db,comparison,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS):
        raise ValueError("Use the pinned Army comparison.")
    rows={r["row"]:r for r in comparison["rows"] if r["page"]==268}
    for r,date,code,layout in ((1,"231142","056","enlistment"),(5,"110942","105","enlisted_reserve_corps")):
        item=rows[r]
        hit,=item["matches"]
        if (item["comparison_basis"],item["shared_identifier"],hit["name_alignment"],hit["army_entry_date_code"],
            hit["civilian_occupation_code"],hit["private_card_context"]["layout"])!=(
            "exact_eight_digit",False,"name_agrees",date,code,layout):
            raise ValueError(f"Recheck exact person and date of 268/{r}.")
    idx,army,tech,codes=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=268",
             archival_identifier="RG 226, Entry A1-224, Boxes 435, 436 and 438",locator="Printed p. 268, rows 1, 5 and 17"),
        dict(army,key=P+"army",locator="Exact-field Army comparison in November 1942 and September Reserve record; protected fields withheld"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; separate enlistment and Army Reserve layouts"),
        dict(codes,key=P+"codes",stable_url=codes["stable_url"].split("#",1)[0]+"#page=171",
             locator="PDF image 171, historical office-clerk category 1-05"),
        dict(source(P+"laughlin-guggenheim",GUGGENHEIM+"#page=47","Clarence John Laughlin: Guggenheim fellowship application",
                    "Clarence John Laughlin","The Phillips Collection Archives","1942-09-23",
                    "PDF images 47–49; self-reported current employer and position, signed and dated September 23, 1942",A),
             archival_identifier="The Phillips Collection Archives, IRD 1382, images 47–49"),
        source(P+"laughlin-lsu","https://guides.lib.lsu.edu/c.php?g=1287357&p=9453215",
               "Clarence John Laughlin Collections: Biography",None,"Louisiana State University Libraries",None,
               "Early career section identifies U.S. Engineer Corps, Vogue Studios, National Archives and Signal Corps in sequence",B),
        source(P+"laughlin-mmfa","https://collection.mmfa.org/artist-maker/info?query=Artist_Maker%3D%22200%22&records=60",
               "Clarence John Laughlin: artist biography",None,"Montgomery Museum of Fine Arts",None,
               "Career paragraph, Engineer Corps 1936–40, Vogue work in 1940, National Archives from 1941, Signal Corps Photographic Center and OSS",B),
        source(P+"laughlin-high","https://high.org/exhibition/strange-light-the-photography-of-clarence-john-laughlin/",
               "Strange Light: The Photography of Clarence John Laughlin",None,"High Museum of Art",None,
               "Exhibition account dates Army entry to 1942 and OSS posting to 1943",B),
        dict(source(P+"laundergan-cia","https://www.cia.gov/readingroom/docs/CIA-RDP89G00643R001000100012-2.pdf#page=2",
                    "Veterans of OSS correspondence: Leonard P. Laundergan",None,"CIA Reading Room (released copy)",None,
                    "PDF image 2, OSS veterans correspondence corroborates unusual exact initialized name; no earlier employer",A),
             archival_identifier="CIA-RDP89G00643R001000100012-2"),
        source(P+"laverge-cia","https://www.cia.gov/resources/csi/static/dutch-resistance-and-oss.pdf#page=6",
               "The Dutch Resistance and the OSS","Stewart Bentley","CIA Center for the Study of Intelligence",None,
               "PDF image 6, Jan Laverge headed the OSS Netherlands section; no precise first service date",C),
        source(P+"laverge-spoelhof","https://www.loc.gov/item/afc2001001.08130/?clipid=d9394e417&start=269",
               "William Spoelhof Collection: oral history","William Spoelhof","Veterans History Project, Library of Congress",None,
               "Recollection around clip start 04:29 names his OSS colleague Jan LaVerge; not a documentary employer source",B),
        source(P+"laverge-tobacco","https://uknowledge.uky.edu/upk_history_in_general/1/",
               "Tobacco Merchant: The Story of Universal Leaf Tobacco Company","Maurice Duke and Daniel P. Jordan","University Press of Kentucky","1995",
               f"Printed pp. 91–92 and 107; PDF images 113–114 and 129 ({TOBACCO}#page=129); 1934 transition and intervening sales work",C),
        source(P+"laverge-tobacco-pages",TOBACCO+"#page=129",
               "Tobacco Merchant: The Story of Universal Leaf Tobacco Company","Maurice Duke and Daniel P. Jordan","University Press of Kentucky / CORE reading copy","1995",
               "Printed p. 107, previous American Tobacco employment and the 1934 Universal offer",C),
        source(P+"laverge-tobacco-sales",TOBACCO+"#page=113",
               "Tobacco Merchant: The Story of Universal Leaf Tobacco Company","Maurice Duke and Daniel P. Jordan","University Press of Kentucky / CORE reading copy","1995",
               "Printed pp. 91–92, Universal sales department and travel before the war",C),
    ]
    existing={
        "corps":("576d1c28-6b9f-5196-8599-b2d39f380994","United States Army Corps of Engineers"),
        "archives":("95c3b124-6cf1-5c62-b2ef-c003ed060d67","National Archives of the United States"),
        "vogue":("6f1e87f8-5018-579f-9fd2-69cf9921d735","Vogue"),
    }
    orgs=[dict(supplied_organization(db,k,*v),key=P+k) for k,v in existing.items()]
    orgs.extend((
        dict(key=P+"signal-phot",canonical_name="Signal Corps Photographic Center (U.S. Army)",
             historical_name="Signal Corps Photographic Center",organization_type="Army photographic center",sector="military",
             state_or_region="New York",country="United States",
             normalization_notes="Long Island Army posting, not the National Archives photographic department or an employer."),
        dict(key=P+"american-tobacco",canonical_name="American Tobacco Company",historical_name="American Tobacco Company",
             organization_type="tobacco manufacturer",sector="business_and_industry",country="United States",
             normalization_notes="Historical company from the 1934 account, not Universal Leaf or a modern successor."),
        dict(key=P+"universal-leaf",canonical_name="Universal Leaf Tobacco Company",historical_name="Universal Leaf Tobacco Company",
             aliases=["Universal"],organization_type="tobacco leaf merchant",sector="business_and_industry",country="United States",
             normalization_notes="Company named in the original business history; not American Tobacco or Koch & Company."),
    ))
    cases={
        1: ("Clarence J Laughlin",435,"not_started",0,"confirmed","verified_employer_found",["Clarence John Laughlin"],
            "The exact nonshared field and initialized name match an Army photographic category on November 23, 1942. The signed art application provides the expanded name and describes contemporary employment. Independent LSU and museum biographies tie this same photographer, military chronology and occupational specialty to OSS.",
            "Box 435 and the Historic New Orleans Collection: look for the transfer order, the Archives separation date and the nature of the Vogue engagement. The surviving accounts establish sequence, not exact transfer or separation dates.",
            ("army","tech"),[
                result("archives","The National Archives","Assistant photographer","employment","confirmed",A,
                       "Started in 1941 according to museum biography; signed as current on September 23, 1942",
                       "strongly_date_bounded",
                       "Laughlin’s signed September 1942 fellowship application identifies him as assistant photographer at the National Archives.",
                       "Last documented civilian employer before the November 23, 1942 Army entry. Exact separation date and any short intervening job are not established.",
                       ("laughlin-guggenheim",),("army","laughlin-mmfa","laughlin-lsu"),start="1941",last=True,field="named",
                       location=("Washington","District of Columbia","United States")),
                result("signal-phot","Signal Corps Photographic Center","Army photographer","military_assignment","high",B,
                       "Between November 1942 Army entry and 1943 OSS posting","strongly_date_bounded",
                       "Institutional accounts place Laughlin in the Army’s Signal Corps Photographic Center on Long Island before his 1943 OSS posting.",
                       "The two assignments are documented in sequence. No transfer order or intervening assignment was located; this is the best-supported immediate military predecessor, not a civilian employer.",
                       ("laughlin-mmfa","laughlin-lsu","laughlin-high"),("army",),immediate=True,location=(None,"New York","United States")),
                result("corps","U.S. Engineer Corps","Civil Service photographer","employment","high",B,
                       "1936 through 1940 in the institutional accounts","documented_prewar",
                       "LSU and the Montgomery Museum describe Laughlin’s civilian photography for the Army Corps of Engineers before 1941.",
                       "This was civilian Civil Service work, not Laughlin’s later uniformed Signal Corps assignment or his last civilian employer.",
                       ("laughlin-lsu","laughlin-mmfa"),start="1936",end="1940",field="named",location=(None,"Louisiana","United States")),
                result("vogue","Vogue Studios","Fashion photographer","professional_affiliation","high",B,
                       "Fashion work from 1940; duration and contract type unverified","documented_prewar",
                       "LSU and the Montgomery Museum report early fashion photography for Vogue in New York.",
                       "The assignment is documented. Do not infer staff employment, a paymaster, or duration from bylines and credited work.",
                       ("laughlin-lsu","laughlin-mmfa"),start="1940",location=("New York","New York","United States")),
            ]),
        5: ("Leonard P Laundergan",438,"not_started",0,"high_confidence","occupation_only_found",None,
            "The exact nonshared number and complete initialized name agree with the September 1942 Army Reserve record. The unusually named man independently appears in OSS veterans’ correspondence. A later newspaper career does not identify an earlier employer.",
            "Use the printed Box 438, not the neighboring 435. Seek the signed earlier work declaration and effective military and OSS dates; the Reserve category names no office.",
            ("laundergan-cia","tech"),[
                result(None,None,"General office clerk","unknown","medium",A,
                       "Army Reserve entry records the category on September 11, 1942","temporal_relation_uncertain",
                       "The September 1942 Army Reserve entry classifies the civilian occupation as general office clerk.",
                       "No named office, employment duration, or date of first OSS duty can be inferred from the entry category.",
                       ("army","codes"),("laundergan-cia","tech")),
            ]),
        17: ("Jan Laverge",436,"not_started",0,"high_confidence","documented_prewar_employer_found",None,
             "The CIA historian and an independently archived Library of Congress interview both link the distinctive name Jan Laverge to OSS in the Netherlands context. Duke and Jordan’s company history separately documents Jan Laverge’s Dutch background, departure from American Tobacco and joining Universal. The original officer-length field was not probed in the enlisted Army comparison.",
             "Box 436: confirm the officer field and prior wartime posting, and use the Universal personnel or business records to date the end of his early civilian tenure. No proof that Universal was his last civilian job or direct OSS predecessor.",
             ("laverge-cia","laverge-spoelhof"),[
                result("american-tobacco","American Tobacco Company","Employee (position not specified)","employment","high",C,
                       "Employment ended by the move to Universal in 1934","documented_prewar",
                       "Duke and Jordan report that Jan Laverge worked for American Tobacco Company before taking the Universal offer in 1934.",
                       "The company history names the former employer and sequence, not the start date, job title or location.",
                       ("laverge-tobacco-pages",),("laverge-tobacco","laverge-spoelhof"),field="named"),
                result("universal-leaf","Universal","Sales department employee","employment","high",C,
                       "Joined in 1934; sales work documented in the 1930s; end before wartime service not established","documented_prewar",
                       "The business history dates Laverge’s move to Universal to 1934 and describes his sales work there in the 1930s.",
                       "This is earlier named civilian work. Do not treat his later senior role as a prewar title or assume a direct transfer to OSS.",
                       ("laverge-tobacco-pages","laverge-tobacco-sales"),("laverge-cia",),start="1934",field="named"),
             ]),
    }
    bundle=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=268,
                    reviewer="Before OSS: signed employment application, Army Reserve occupational category and tobacco-company history")
    urls={d["key"][len(P):]:d["stable_url"] for d in docs}
    for attempt in bundle["research_attempts"]:
        r=int(attempt["key"].rsplit("-",1)[1])
        attempt["rejection_reasons"]=cases[r][7]
        attempt["research_notes"]+=" Reviewed context: "+"; ".join(urls[k] for k in cases[r][9])+"."
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(args.comparison.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
