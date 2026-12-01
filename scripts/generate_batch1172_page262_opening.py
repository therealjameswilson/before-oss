"""Record the initial period and institutional documentation for page 262."""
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

P = "b1172-p262-opening-"
OUT = ROOT / "research/evidence-page262-opening_batch-1172_2026-11-30.json"


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx, *_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=262",
             archival_identifier="RG 226, Entry A1-224, Boxes 425–426",locator="Printed p. 262; protected fields withheld"),
        source(P+"storting","https://stortinget.no/no/Representanter-og-komiteer/Representantene/Representant/?perid=H_AKY",
               "Biografi: Kyllingmark, Håkon",None,"Stortinget",None,"Employment and military chronology; commercial agent 1937–42 and separate firm after the war",A),
        source(P+"storting-memorial","https://stortinget.no/globalassets/pdf/referater/stortinget/2003-2004/s031106.pdf#page=1",
               "Minnetaler over tidligere stortingsrepresentanter Håkon Kyllingmark og Petter Thomassen",None,
               "Stortinget","2003-11-06","Printed p. 317, memorial chronology for early commerce, Hålogaland Air Detachment and 1943 departure to Sweden",A),
        source(P+"defence","https://www.regjeringen.no/globalassets/departementene/fd/dokumenter/rapport-fra-historikerprosjektet-til-fd.pdf#page=85",
               "Norwegian Ministry of Defence historical project report",None,"Norwegian Ministry of Defence",None,
               "PDF image 85, ‘Sepals-basene’; rank and Norwegian command, with OSS financing and multinational cooperation",A),
        dict(source(P+"smithsonian","https://sirismm.si.edu/EADpdfs/NAA.1976-057.pdf#page=4","Guide to the Raoul Weston La Barre papers",
                    None,"Smithsonian National Anthropological Archives",None,"PDF images 4–5; Rutgers, Menninger, Princeton, Yale, WRA and military chronology",B),
             archival_identifier="NAA.1976-057"),
        dict(source(P+"topaz","https://digicoll.lib.berkeley.edu/nanna/record/176837/files/brk00003362_7a.pdf?registerDownload=1&version=1&withMetadata=0&withWatermark=0#page=1",
                    "Closing Report: Community Analysis Section, Topaz, Utah","Oscar F. Hoffman","War Relocation Authority / Bancroft Library",
                    "1945","PDF image 1, section I; earlier Rutgers teaching, May 12 appointment and June 26 departure on military furlough",A),
             archival_identifier="Bancroft Library digital item 176837"),
        source(P+"cmh","https://www.govinfo.gov/content/pkg/GOVPUB-D114-PURL-gpo79699/pdf/GOVPUB-D114-PURL-gpo79699.pdf#page=48",
               "Advice and Support: The Early Years, 1941–1960","Ronald H. Spector","U.S. Army Center of Military History",None,
               "PDF image 48, footnote 20; cites the historian’s interview with Weston La Barre on wartime duty",B),
        dict(source(P+"somary","https://archives.jean-monnet.ch/doc/inventaires/pdf/FelixSomary.pdf#page=51","Archives de Felix Somary: inventaire",
                    None,"Fondation Jean Monnet pour l’Europe","2024-07-17","PDF image 51; 27 December 1932 signed bank correspondence under V. Lada-Mocarski",B),
             archival_identifier="AFS 3/1/171"),
        source(P+"bank-directory","https://fraser.stlouisfed.org/title/rand-mcnally-bankers-directory-105/january-1927-598441/content/fulltext/rmbd_192701_06_newyork",
               "Rand McNally Bankers Directory, January 1927",None,"Rand McNally / FRASER, Federal Reserve Bank of St. Louis",
               "1927-01","New York section, J. Henry Schroder Banking Corporation entry, assistant treasurer listing",C),
        source(P+"lada-bank","https://ead-pdfs.library.yale.edu/786.pdf#page=4","Laura K. and Valerian Lada-Mocarski papers",
               None,"Beinecke Rare Book and Manuscript Library, Yale University",None,"PDF image 4, archive identifies Valerian as a commercial banker",B),
        dict(source(P+"lada-war","https://www.elia.org.gr/userfiles/pdf_archieve/1944%205-2744%20Peloponnesus%2C%20OSS%20Missions%2C%20OSS%20Agents%2C%20Helot%2C%20Voutsos%2C%20Lekkas%2C%20Fatseas%2C%20Language%20Greek%2C%20%5B9%20pgs%5D%20226-210-WN11309.pdf#page=1",
                    "27 May 1944 wartime letter addressed to Lt. Colonel Valerian Lada-Mocarski",
                    None,"Hellenic Literary and Historical Archive, digitized OSS records","1944-05-27",
                    "PDF image 1; full uncommon name and period field-grade rank, not a civilian employer source",A),
             archival_identifier="RG 226, 226-210-WN11309"),
    ]
    known = {
        "wra":("c967ec9a-5346-5137-bdbd-18695be3517c","War Relocation Authority"),
        "rutgers":("8bafe2ca-c6ed-5c2f-be6f-f3c88f92e7db","Rutgers University"),
        "princeton":("ad6bb38c-850a-50e4-b092-d33163c93875","Princeton University"),
        "yale":("918dedde-f9d1-5db1-8304-5c218a06b9b5","Yale University"),
    }
    orgs = [dict(supplied_organization(db,k,*v),key=P+k) for k,v in known.items()]
    for k,name,kind,sector,city,region,country,notes in (
        ("air","Hålogaland Air Detachment","Norwegian Army air unit","military",None,None,"Norway",
         "Hålogaland flyavdeling in the Norwegian parliamentary record. Do not substitute a later air force structure."),
        ("menninger","Menninger Clinic","research clinic","medicine_and_public_health","Topeka","Kansas","United States",
         "Host of an externally funded postdoctoral fellowship; do not classify the fellowship as clinic payroll."),
        ("schroder","J. Henry Schroder Banking Corporation","commercial bank","finance_and_banking","New York","New York","United States",
         "Preserve the New York corporation named by the period directory and archive; do not merge it with J. Henry Schroder & Co. in London, a trust entity, or a modern successor."),
    ):
        orgs.append(dict(key=P+k,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
                         city=city,state_or_region=region,country=country,normalization_notes=notes))
    cases = {
        3: ("Haakon Kyllingmark",425,"not_started",0,"high_confidence","occupation_only_found",
            ["Håkon Kyllingmark","Håkon Olai Kyllingmark"],
            "The Ministry report agrees with the printed Haakon Kyllingmark and captain rank for an OSS-financed Allied project; Parliament uses Håkon and provides the same rank and career. Financing and an index listing do not establish formal U.S. employment or transfer.",
            "Box 425: confirm the administrative link to OSS and identify the earlier commercial agency. Distinguish the Norwegian commission from the U.S. funding relationship.",
            ("defence",),[
                result("air","Hålogaland flyavdeling","Norwegian military officer","military_assignment","high",A,
                       "After the outbreak of war in 1939 through June 1940","documented_prewar",
                       "The Norwegian parliamentary memorial identifies Kyllingmark’s service with Hålogaland Air Detachment in 1939–40.",
                       "This was Norwegian military duty before the later OSS-financed Allied activity. It is not an immediate transfer to OSS.",
                       ("storting-memorial",),("defence",),start="1939",end="1940-06",location=(None,None,"Norway")),
                result(None,None,"Traveling salesman and commercial agent","unknown","high",A,
                       "1937–42 in the parliamentary chronology; military duties at times overlapped","documented_prewar",
                       "The parliamentary biography describes Kyllingmark as a traveling salesman and commercial agent between 1937 and 1942.",
                       "No prewar firm is named. The separately dated postwar wholesale company is not treated as his earlier employer.",
                       ("storting","storting-memorial"),start="1937",end="1942",location=(None,None,"Norway")),
            ]),
        12: ("Weston Labarre",426,"not_started",0,"high_confidence","documented_prewar_employer_found",
             ["Weston La Barre","Raoul Weston La Barre"],
             "The Smithsonian archive spells out the full name, links the anthropologist to Naval Reserve and wartime field work, and gives the civilian chronology. The Army official history corroborates his wartime attachment, and the 1945 WRA report identifies the same name, Rutgers teaching, education and departure on military furlough.",
             "Box 426: obtain the first OSS reporting date and Naval Reserve orders. Verify whether there was an interim duty between his WRA furlough and the first OSS assignment.",
             ("cmh",),[
                 result("wra","War Relocation Authority","Community analyst","employment","high",A,
                        "May 12–June 26, 1943; departed on military furlough","documented_prewar",
                        "The Topaz closing report dates Weston La Barre’s WRA appointment to May 12, 1943 and records his departure on military furlough June 26.",
                        "The report establishes the last documented civilian job before his military furlough. It does not say he moved directly from the WRA to OSS.",
                        ("topaz","smithsonian"),("cmh",),start="1943-05-12",end="1943-06-26",
                        last=True,field="named",location=("Topaz","Utah","United States")),
                 result("rutgers","Rutgers University","Anthropology teacher","employment","high",B,
                        "1939–43; exact Rutgers payroll dates not established","documented_prewar",
                        "The Smithsonian archive dates La Barre’s Rutgers teaching to 1939–43. The WRA report independently identifies Rutgers as an earlier teaching institution.",
                        "This is a teaching position, not study, and precedes the named WRA appointment.",
                        ("smithsonian","topaz"),start="1939",end="1943",field="named",location=(None,"New Jersey","United States")),
                 result("menninger","Menninger Clinic","Postdoctoral research fellow","professional_affiliation","high",B,
                        "1938–39, hosted by the clinic; Social Science Research Council fellowship","documented_prewar",
                        "The Smithsonian chronology places La Barre at the Menninger Clinic for postdoctoral research supported by a Social Science Research Council fellowship.",
                        "The archive distinguishes the research host from the fellowship sponsor. No salaried clinic appointment is asserted.",
                        ("smithsonian",),start="1938",end="1939",location=("Topeka","Kansas","United States")),
                 result("princeton","Princeton University","Undergraduate student","student","high",B,
                        "Bachelor’s degree in 1933","documented_prewar",
                        "The Smithsonian finding aid dates La Barre’s Princeton degree to 1933, and his WRA career summary corroborates the institution.",
                        "Degree year only; no start date or employment asserted.",("smithsonian","topaz"),end="1933",location=("Princeton","New Jersey","United States")),
                 result("yale","Yale University","Doctoral student in anthropology","student","high",B,
                        "Doctorate in 1937","documented_prewar",
                        "The Smithsonian finding aid reports a Yale doctorate in anthropology in 1937.",
                        "The doctorate and independent identification of Yale substantiate study, not university payroll.",
                        ("smithsonian","topaz"),end="1937",location=("New Haven","Connecticut","United States")),
             ]),
        35: ("Valerian Lada-Mocarski",426,"not_started",0,"high_confidence","documented_prewar_employer_found",["Valerian Lada Mocarski"],
             "Wartime OSS correspondence uses the full distinctive name and field grade. Yale identifies his banking occupation; a contemporary directory names V. Lada Mocarski at the corporation, and an archive separately identifies his signed 1932 correspondence with that same institution.",
             "Box 426: establish the bank departure and military accession dates. Do not extend the two dated observations into an uninterrupted tenure or assume banking was his final civilian work.",
             ("lada-war","lada-bank"),[
                 result("schroder","J. Henry Schroder Banking Corporation","Assistant treasurer (1927 directory)","employment","high",C,
                        "Named in January 1927; separate correspondence in December 1932 does not verify continued title","documented_prewar",
                        "The January 1927 Rand McNally directory lists V. Lada Mocarski among the bank’s assistant treasurers. The Somary archive identifies his signed correspondence with that same bank in December 1932.",
                        "Two separate observations support an early named employer. They do not establish continuous tenure through 1932, title in 1932, a later subsidiary, or the last role before OSS.",
                        ("bank-directory","somary"),("lada-bank","lada-war"),field="named",location=("New York","New York","United States")),
             ]),
    }
    return assemble(db,started,completed,docs,orgs,cases,prefix=P,page=262,
                    reviewer="Before OSS: military and civil chronology, Topaz appointment, and contemporary bank directory")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
