"""Save a first verified academic career and two qualified page 258 reviews."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1168-p258-open-"
OUT = ROOT / "research/evidence-page258-opening_batch-1168_2026-11-30.json"


def build(db,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=258",
             archival_identifier="RG 226, Entry A1-224, Box 419",locator="Printed p. 258, rows 13, 32 and 36"),
        source(P+"thai-thesis","https://archive.lib.cmu.ac.th/full/T/2562/hist90920askmpa_ch4.pdf#page=3",
               "Chiang Mai University history thesis, chapter 4",None,"Chiang Mai University Library","2019",
               "PDF image 3; undergraduate economics education in the United States; no institution or graduation date",C),
        source(P+"thai-article","https://dept.npru.ac.th/hm1/data/files/%E0%B8%A7%E0%B8%B2%E0%B8%A3%E0%B8%AA%E0%B8%B2%E0%B8%A3%E0%B8%AA%E0%B8%B2%E0%B8%A3%2Bicon/Y13/%E0%B8%A7%E0%B8%B2%E0%B8%A3%E0%B8%AA%E0%B8%B2%E0%B8%A3%E0%B8%9B%E0%B8%B5%E0%B8%97%E0%B8%B5%E0%B9%88%2013%20%E0%B8%89.1%20%28Finish%29%20%E0%B8%A1%E0%B8%B5%E0%B8%9B%E0%B8%81.pdf#page=19",
               "Nakhon Pathom Rajabhat University journal, volume 13, issue 1",None,
               "Nakhon Pathom Rajabhat University",None,"PDF image 19, Free Thai historical discussion; the named person is not given a prewar school",C),
        source(P+"lux","https://sip.gouvernement.lu/dam-assets/publications/bulletin/1960/BID_1960_13/BID_1960_13.pdf#page=2",
               "Bulletin de documentation, no. 13",None,"Luxembourg government Information and Press Service","1960",
               "Printed p. 2; confirms romanized name in a later official role only",B),
        source(P+"illinois","https://libsysdigi.library.uiuc.edu/OCA/Books2010-02/annualregister/annualregister192829univ/annualregister192829univ.pdf#page=43",
               "University of Illinois Annual Register, 1928–1929","University of Illinois","University of Illinois Library","1928",
               "Printed p. 33 (image 43), Assistants list; Annemarie E. Krause, geology",B),
        source(P+"andrews","https://www.andrews.edu/library/car/cardigital/Periodicals/Focus_AU/1979/1979-03.pdf#page=18",
               "Focus: Andrews University geography profile",None,"Andrews University","1979",
               "PDF image 18; graduate study in Illinois and wartime federal geography work, agency unspecified",B),
        source(P+"vassar","https://vcencyclopedia.vassar.edu/faculty/prominent-faculty/richard-krautheimer/",
               "Richard Krautheimer",None,"Vassar Encyclopedia, Vassar College",None,
               "Sections on Louisville, Vassar hire and wartime special assignment in 1943",B),
        source(P+"db","https://www.deutsche-biographie.de/gnd120309521.html?language=de",
               "Krautheimer, Richard",None,"Deutsche Biographie",None,
               "Chronology and narrative, teaching at Marburg, Louisville and Vassar, OSS listed from 1942",B),
        source(P+"nyu","https://www.ifa.nyu.edu/assets/pdfs/alumni_newsletter1996.pdf#page=5",
               "Institute of Fine Arts Alumni Newsletter: Richard Krautheimer memorial",None,
               "New York University, Institute of Fine Arts","1996",
               "PDF image 5, earlier appointments at Marburg, Louisville and Vassar; years not uniformly reported across sources",B),
    ]
    orgs=[dict(supplied_organization(db,k,oid,n),key=P+k) for k,oid,n in (
        ("vassar","7e20f55b-66aa-5e95-968d-39c338c86193","Vassar College"),
        ("illinois","b20ebbe3-a1c5-5bd9-a12f-098ff1f5a3d5","University of Illinois"),
    )]
    orgs.extend([
        dict(key=P+"louisville",canonical_name="University of Louisville",historical_name="University of Louisville",
             organization_type="university",sector="academia_and_research",city="Louisville",state_or_region="Kentucky",
             country="United States",normalization_notes="Retain the historical institution; exact start of classroom duties not settled."),
        dict(key=P+"marburg",canonical_name="University of Marburg",historical_name="Universität Marburg",
             organization_type="university",sector="academia_and_research",city="Marburg",country="Germany",
             normalization_notes="Privatdozent teaching title does not by itself establish a salaried faculty appointment."),
    ])
    cases={
        13: ("Poonperm Krairiksh",419,"not_started",0,"high_confidence","needs_temporal_review",["พูนเพิ่ม ไกรฤกษ์"],
             "The distinctive exact Romanized name and the index's Free Thai annotation agree with the Thai-language historical account and the official transliteration in a later diplomatic roster. The thesis describes U.S. economics studies but does not date them before the first wartime appointment.",
             "Check the signed Free Thai personnel history and contemporary U.S. student records; find the institution and actual enrollment dates before assigning a pre-OSS affiliation. Do not backdate postwar banking or royal appointments.",
             ("thai-thesis","thai-article","lux"),[]),
        32: ("Annemarie E Krause",419,"not_started",0,"probable","needs_identity_review",[],
             "The dated Illinois staff register gives the exact initialized name. The Andrews faculty profile describes graduate study in Illinois and wartime federal geographical research but does not independently name OSS or its start date.",
             "Verify the signed application or wartime duty roster before attaching the candidate’s prewar teaching to this OSS employee as a verified fact.",
             (),[
            result("illinois","University of Illinois","Assistant in Geology","employment","medium",B,
                "Listed for the 1928–1929 academic year","documented_prewar",
                "The 1928–1929 University of Illinois register lists Annemarie E. Krause as an assistant in geology.",
                "The register supports a staff role, not simply student status. The exact index match remains qualified pending a direct link to OSS.",
                ("illinois",),("andrews",),location=("Urbana", "Illinois","United States")),
        ]),
        36: ("Richard Krautheimer",419,"not_started",0,"high_confidence","documented_prewar_employer_found",[],
             "Vassar’s institutional history and Deutsche Biographie identify the same distinctive art historian and explicitly name his wartime OSS work. The sources agree on the preceding Vassar post but give distinct dates for initial OSS employment or the particular documented assignment.",
             "Check original OSS orders in Box 419 to separate the first appointment from the 1943 special assignment. Record exact Louisville start and Marburg teaching appointment separately if original documents are accessible.",
             (),[
            result("vassar","Vassar College","Professor of art history","employment","high",B,
                "Joined the faculty in 1937; was teaching before the OSS period reported as beginning in 1942 or with a 1943 assignment","strongly_date_bounded",
                "Krautheimer was on the Vassar art history faculty before his wartime OSS appointment.",
                "Both plausible OSS start dates follow the 1937 appointment. This does not assert that Vassar employment ended upon entering OSS or that the 1943 assignment marked his first day.",
                ("vassar","db","nyu"),start="1937",immediate=True,location=("Poughkeepsie","New York","United States")),
            result("louisville","University of Louisville","Art history teacher","employment","high",B,
                "Preceded the 1937 move to Vassar; appointment or arrival dates published as 1935 or early 1936","documented_prewar",
                "Krautheimer taught art history at the University of Louisville before moving to Vassar in 1937.",
                "The sources differ on 1935 versus 1936 beginnings. The claim does not pick a precise start.",
                ("vassar","db","nyu"),end="1937",location=("Louisville","Kentucky","United States")),
            result("marburg","Universität Marburg an der Lahn","Privatdozent in art history","professional_affiliation","high",B,
                "Late 1920s to summer 1933; sources differ by one year on the start","documented_prewar",
                "Krautheimer taught art history at the University of Marburg as a Privatdozent before his departure in 1933.",
                "The historical teaching title is documented. It does not prove a salaried position; exact start year is disputed.",
                ("db","nyu"),end="1933",location=("Marburg",None,"Germany")),
        ]),
    }
    return assemble(db,started,completed,docs,orgs,cases,prefix=P,page=258,
                    reviewer="Before OSS: Vassar and earlier academic work; qualified Illinois and Free Thai leads")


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
