"""Record earlier Spanish naval assignments and five Allied identity reviews."""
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
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1204-p144-doc-"
OUT = ROOT / "research/evidence-page144-documentary_batch-1204_2026-12-01.json"
BOE = "https://www.boe.es/gazeta/dias/1937/02/22/pdfs/GRP-1937-53.pdf#page=6"
THESIS = "https://roderic.uv.es/rest/api/core/bitstreams/1b28e6f4-f78f-4c5f-8009-b4b00c457f2a/content#page=151"


def build(db,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review end must follow the beginning.")
    printed = db.execute("""
        SELECT s.source_row_number,s.rank_raw,s.notes_raw,a.source_adapter,a.outcome,a.sources_reviewed
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN person_entities p USING(person_id) JOIN research_attempts a USING(person_id)
        WHERE s.source_page=144 AND s.source_row_number IN (12,13,14,18,35)
        ORDER BY s.source_row_number
    """).fetchall()
    if printed != [(r,rank,note,"loc","no_result",0) for r,rank,note in (
        (12,"Sous-Lt.","French"), (13,"Sous-Lt.","French"), (14,"Sous-Lt.","French"),
        (18,"French",None), (35,"S/Lt.","French"),
    )]:
        raise ValueError("Recheck the five Allied originals and standing discovery outcomes.")
    idx, *_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=144",
             archival_identifier="RG 226, Entry A1-224, Boxes 232–233",
             locator="Printed p. 144; rows 12, 13, 14, 18 and 35"),
        dict(source(P+"gazette",BOE,"Gaceta de la República, núm. 53","Ministerio de Marina y Aire",
               "Gaceta de la República; Agencia Estatal Boletín Oficial del Estado digital facsimile","1937-02-22",
               "Printed p. 918, digital image 6: February 20, 1937 order reassigns naval radiotelegraph staff by name",A),
             archival_identifier="GRP-1937-53, p. 918"),
        source(P+"thesis",THESIS,"Aproximación al exilio republicano a través del exilio de los marinos de la Armada tras la guerra de España",
               "Victoria Fernández Díaz","Universitat de València, RODERIC","2021",
               "Printed pp. 144–145, note 524 names Dopico and Alcobilla Fernández in French recognition records; pp. 144–145 distinguish their separate Allied activity",C),
        source(P+"study","https://www.academia.edu/38612881/De_la_mar_al_desierto_el_exilio_de_los_marinos_de_la_Armada_de_Segunda_Rep%C3%BAblica_en_el_Norte_de_%C3%81frica_From_the_sea_to_the_desert_the_exile_of_sailors_from_the_Navy_of_the_Second_Republic_in_North_Africa_VICTORIA_FERN%C3%81NDEZ_D%C3%8DAZ",
               "De la mar al desierto: el exilio de los marinos de la Armada de Segunda República en el Norte de África",
               "Victoria Fernández Díaz","Laberintos, no. 20, pp. 209–224; author-posted copy","2018",
               "Note 54, separately names José Fernández Dopico and Eduardo Alcobilla Fernández among radio operators with American forces",C),
        source(P+"tunisian-list","https://archivodemocracia.ua.es/es/exilio-republicano-africa/documentos/marinos/listado-marinos-republicanos-en-tunez.pdf#page=2",
               "Listado de marinos republicanos en Túnez", "Bernabé López García",
               "Universitat d’Alacant, Archivo de la Democracia",None,
               "Digital image 2, entry 14; lists the Alcobilla Fernández candidate at Kasserine with a radio-electrician occupation",B),
        dict(source(P+"palmyre","https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/196.pdf#page=355",
               "Dossiers individuels des agents des réseaux","Service historique de la Défense",
               "Service historique de la Défense; Musée de la Résistance en ligne scan",None,
               "Digital image 355, Dossier individuel de Palmyre Fernandez, dated 1945",A),
             archival_identifier="GR 28 P 4 395 / 102"),
        source(P+"hermit","https://arsof-history.org/articles/v3n2_brucker_pt4_page_1.html",
               "Major Herbert R. Brucker, Special Forces Pioneer: Part IV, Special Operations Team HERMIT in France",
               "Charles H. Briscoe", "Veritas, U.S. Army Special Operations Command History Office","2007",
               "Chambon meeting and team photograph caption identifying Guy Ferrand; wartime identity context only",C),
        dict(source(P+"ferry","https://polejeanmoulin.com/resources/HISTORIQUE-2ieme-GM-INFILTRATIONS-EN-FRANCE-rev105-31072022.pdf#page=196",
               "Historique des infiltrations en France pendant la Seconde Guerre mondiale, rev. 105",None,
               "Pôle Jean Moulin, historical compilation","2022-07-31",
               "Digital image 196, Image entry names Pierre Ferry and gives French and American archival references; no earlier assignment demonstrated",C),
             archival_identifier="Cites SHD GR 16 P 222572; GR 28 P 4 174/165; GR 28 P 3/122"),
    ]
    orgs = [dict(key=P+k,canonical_name="Spanish Republican Navy — "+n,historical_name=n,
                 organization_type="naval vessel",sector="military",country="Spain",
                 normalization_notes="Spanish Republican Navy ship as printed or expanded from the 1937 Gazette; not a civilian employer.")
            for k,n in (("lepanto","Lepanto"),("alcaudon","Alcaudón"),("antequera","Almirante Antequera"),("pilar","Pilar"))]
    outcomes = {
        12: ("Dopico Jose Fernandez",232,"in_progress",1,"high_confidence","requires_archival_review",["José Fernández Dopico"],
             "The original rearranges the distinctive Spanish double surname and given name and identifies a French sous-lieutenant. The Spanish order gives the full name. Fernández Díaz independently connects the same full name and radio specialty to wartime American service and French recognition. No signed OSS entry order was inspected.",
             "Box 232: compare the signed name and first orders with the French defense dossier and Spanish naval records. Determine the formal Allied sequence and any evidence of intervening work.",
             (),[
                result("lepanto","Lepanto","Naval radiotelegraphist","military_assignment","high",A,
                       "Held before the transfer ordered 20 February 1937","documented_prewar",
                       "The Spanish naval order records José Fernández Dopico leaving the Lepanto, where he had a radiotelegraph assignment.",
                       "The order proves the preceding naval assignment, not its start date or his immediate route into OSS years later.",
                       ("gazette",),("index","thesis","study")),
                result("alcaudon","Alcaudón","Naval radiotelegraphist","military_assignment","high",A,
                       "Transfer ordered 20 February 1937; printed 22 February","documented_prewar",
                       "The Spanish naval order names Alcaudón as José Fernández Dopico’s new radiotelegraph assignment.",
                       "This dates the order, not the day he reported aboard, the duration or later first OSS duty.",
                       ("gazette",),("index","thesis","study")),
            ]),
        13: ("Eduardo A Fernandez",232,"in_progress",1,"probable","needs_identity_review",None,
             "Eduardo Alcobilla Fernández supplies a plausible reading of the index's A.; separate sources document his Spanish radio work and wartime service with Americans. The signed OSS name is missing, and another Eduardo Fernández (Fuenmayor) appears among French-recognized Spanish naval personnel. The candidate is not treated as confirmed.",
             "Box 232: verify that A. stands for Alcobilla and match a dated French commission or American order. Keep the distinct Dopico and Palmyre filings separate.",
             (),[
                 result("antequera","A. Antequera","Naval radiotelegraphist (probable identity match)","military_assignment","medium",A,
                        "Held before the February 1937 order","documented_prewar",
                        "The order places Eduardo Alcobilla Fernández with A. Antequera before reassignment.",
                        "The dated vessel belongs to the candidate. No signed record yet expands the indexed A. or establishes the first OSS posting.",
                        ("gazette",),("index","thesis","study")),
                 result("pilar","Pilar","Naval radiotelegraphist (probable identity match)","military_assignment","medium",A,
                        "Ordered February 1937","documented_prewar",
                        "The same order assigns candidate Eduardo Alcobilla Fernández to Pilar.",
                        "The order does not establish how long he served there or the start of an OSS role.",
                        ("gazette",),("index","thesis","study")),
                 result(None,None,"Radio-electrician category (probable identity match)","unknown","medium",B,
                        "Roster records November 1939 at Kasserine","documented_prewar",
                        "The compiled roster of Spanish naval refugees at Kasserine gives the candidate Eduardo Alcobilla Fernández a radio-electrician designation.",
                        "This is a dated occupational label, not evidence of employment by a camp, the French government or a named business.",
                        ("tunisian-list",),("index","thesis"),location=("Kasserine",None,"Tunisia")),
            ]),
        14: ("Palmyre Fernandez",232,"in_progress",1,"high_confidence","requires_archival_review",None,
             "The unusual printed name and French affiliation agree with the Service historique de la Défense inventory’s individual Palmyre Fernandez file. The inventory is dated 1945 and does not give an earlier role or the underlying commission.",
             "Box 232 and SHD GR 28 P 4 395 / 102: request the signed career chronology and first assignment before concluding earlier work.",
             ("palmyre",),[]),
        18: ("Guy Ferrand",232,"in_progress",1,"high_confidence","requires_archival_review",None,
             "The Army historical account and photograph identify the exact named French assistant radio operator alongside the OSS team. It describes radio skill at the wartime encounter, not his job, earlier employer or military appointment before contact.",
             "Box 232: compare French personnel records and the dated first agency relationship. Do not count assistance to HERMIT as an earlier civilian employer.",
             ("hermit",),[]),
        35: ("Pierre Ferry",233,"in_progress",1,"high_confidence","requires_archival_review",["Michel Ferry"],
             "The dossier-linked French mission compilation identifies Pierre Ferry on the named OSS Image assignment and cites individual French files. It gives no documented earlier job or assignment for this indexed French sous-lieutenant. An unrelated-or-unconfirmed Pierre Ferry testimony does not provide a safe identity link.",
             "Box 233; SHD GR 16 P 222572, GR 28 P 4 174/165 and GR 28 P 3/122: compare signed career notes and orders before attributing earlier military or civilian work.",
             ("ferry",),[]),
    }
    bundle = assemble(db,started,completed,docs,orgs,outcomes,prefix=P,page=144,
                      reviewer="Before OSS: Spanish gazette and French-American records")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    for update, attempt in zip(bundle["person_updates"],bundle["research_attempts"],strict=True):
        if int(attempt["key"].rsplit("-",1)[1]) in (12,13,14,35):
            update.update(personnel_category="foreign_or_allied_military_personnel",commissioned_officer=True,
                          allied_or_foreign_personnel=True)
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
