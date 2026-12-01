"""Save four documentary first reviews without assuming namesake careers."""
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

P = "b1176-p266-doc-"
OUT = ROOT / "research/evidence-page266-documentary_batch-1176_2026-11-30.json"


def build(db,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx,*_=official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=266",
             archival_identifier="RG 226, Entry A1-224, Boxes 432–434",
             locator="Printed p. 266, rows 4, 5, 29 and 42"),
        source(P+"dorigatti","https://tile.loc.gov/storage-services/master/gdc/gdcebookspublic/20/20/71/94/77/2020719477/2020719477.pdf#page=90",
               "La figura e l’opera di Dessí nell’orizzonte culturale inglese","Marco Dorigatti",
               "Giuseppe Dessí tra traduzioni e edizioni / Library of Congress digitization","2013",
               "Printed p. 90 gives Frances Frenaye's 1930 Bryn Mawr degree, later Lanza name and wartime Department of Justice work",C),
        source(P+"eup","https://edinburghuniversitypress.com/media/resources/9781399500340_Chapter_20.pdf#page=7",
               "Like Needle and Thread: How Women Connected Italy to America at the House of Farrar, Straus",None,
               "Edinburgh University Press",None,
               "Notes (including 32) and conclusion link Frances Frenaye to the Lanza surname; the postwar roles are identity context only",C),
        dict(source(P+"brennan","https://www.docdroid.net/file/download/JaJJR6e/storia-segreta-della-sicilia-dallo-sbarco-alleato-a-portella-della-ginestra-giuseppe-casarrubea-pdf.pdf#page=160",
                    "Storia segreta della Sicilia","Giuseppe Casarrubea","Historical monograph, digital reading copy",None,
                    "Footnote transcribes portions of Earl Brennan's September 19, 1942 memorandum naming Angelo Lanza di Trabia; authority is the cited contemporary document",C),
             archival_identifier="NARA RG 226, series 92A, box 12, folder 179, Earl Brennan memorandum, September 19, 1942 (quoted in Casarrubea)"),
        source(P+"flem","https://www.rosekamp.dk/Kraks_BB_1957/L.htm",
               "Kraks Blå Bog, 1957: Larsen, Flemming B.",None,"Kraks Forlag, digital transcription","1957",
               "Career entry dates administrative appointment at Krigsministeriet to 1940; no independent OSS linkage",B),
        source(P+"minden","https://govdocs.nebraska.gov/epubs/E2200/D001-193435.pdf#page=38",
               "Nebraska Educational Directory, 1934–1935",None,"Nebraska Department of Public Instruction / Nebraska state documents",
               "1934","PDF image 38, Minden High School; principal column defined on the preceding image",A),
        source(P+"kearney","https://library.unk.edu/archives/blue-gold/1941.pdf#page=78",
               "Blue and Gold yearbook, 1941",None,"University of Nebraska at Kearney Archives","1941",
               "PDF image 78, Mathematics Club account names Durfee Larson; no Army identity or appointment in this item",B),
    ]
    existing={
        "bryn":("10b52f93-0a51-5b19-ae11-fe45a4ba891d","Bryn Mawr College"),
        "doj":("0b6711e3-c9a0-5c0c-9ac6-0b32f9e18286","United States Department of Justice"),
    }
    orgs=[dict(supplied_organization(db,k,*v),key=P+k) for k,v in existing.items()]
    orgs.extend((
        dict(key=P+"minden-hs",canonical_name="Minden High School (Nebraska)",historical_name="Minden High School",
             organization_type="public high school",sector="academia_and_research",city="Minden",state_or_region="Nebraska",country="United States",
             normalization_notes="School listed in Minden, Kearney County; distinct from schools with the same name elsewhere."),
        dict(key=P+"krig",canonical_name="Danish War Ministry",historical_name="Krigsministeriet",aliases=["Krigsministeriet"],
             organization_type="government ministry",sector="federal_government",country="Denmark",
             normalization_notes="Historical Danish War Ministry. Do not substitute the later unified Ministry of Defence."),
    ))
    cases={
        4: ("Frances F Lanza",432,"not_started",0,"probable","needs_identity_review",None,
            "The scholarly chapter and correspondence identified in a separate publisher history both connect Frances Frenaye to the name Lanza, consistent with the printed F. The nearby Angelo filing is not independent proof, and no inspected signed OSS record establishes the translator's identity or sequence of wartime employment.",
            "Box 432: compare the original civilian application with the documented expanded name, graduation and separate wartime Department of Justice appointment; verify dates before treating the Department as a predecessor.",
            ("eup",),[
                result("bryn","Bryn Mawr College","Undergraduate student (candidate)","student","medium",C,
                       "Degree dated 1930 in scholarly biographical account","documented_prewar",
                       "Dorigatti reports that Frances Frenaye graduated from Bryn Mawr College in 1930.",
                       "Education is documented for the candidate, not independently for the OSS filing. No college employment is inferred.",
                       ("dorigatti",),("eup",),end="1930",location=("Bryn Mawr","Pennsylvania","United States")),
                result("doj","Department of Justice","Department official (candidate; exact title unknown)","employment","medium",C,
                       "Reported during World War II; effective dates and order relative to OSS unknown","temporal_relation_uncertain",
                       "Dorigatti places Frances Frenaye in a wartime Department of Justice role in Washington.",
                       "No federal appointment document or date confirms whether the job preceded OSS. This is a qualified candidate observation, not an established last civilian employer.",
                       ("dorigatti",),("eup",),field="named",location=("Washington","District of Columbia","United States")),
            ]),
        5: ("Angelo Lanza di Trabi",432,"not_started",0,"high_confidence","requires_archival_review",["Angelo Lanza di Trabia"],
            "The distinctive full name appears in Casarrubea's transcription of a contemporary memorandum from OSS officer Earl Brennan; the missing final a is preserved in the printed index. The memo dates an OSS training plan and mentions contacts with the Mazzini Society without proving a paid or formal role there. The other Lanza career is not transferred.",
            "Box 432 and RG 226 series 92A, Box 12, Folder 179: inspect the original memo, signed application and earlier occupations; check Mazzini Society membership separately, not as an assumed employer.",
            ("brennan","dorigatti"),[]),
        29: ("Flemming B Larsen",433,"not_started",0,"probable","needs_identity_review",None,
             "The biographical directory records a Danish officer with the uncommon given name and printed B. It independently documents a 1940 ministry appointment for that candidate. The unnumbered OSS filing gives no birth, rank or signed field linking it to the colonel's biography.",
             "Box 433: confirm full identity, wartime service and chronology in the original filing before assigning the earlier War Ministry appointment to the OSS person.",
             (),[
                result("krig","Krigsministeriet","Ministry official (fuldmægtig; candidate)","government_assignment","medium",B,
                       "Administrative appointment dated 1940","documented_prewar",
                       "The career directory dates Flemming B. Larsen’s appointment as a fuldmægtig in the Danish War Ministry to 1940.",
                       "This is documented earlier work for the candidate. It does not establish the unnumbered OSS identity or an immediate wartime transfer.",
                       ("flem",),start="1940",location=(None,None,"Denmark")),
             ]),
        42: ("Durfee Larson",434,"not_started",0,"probable","needs_identity_review",None,
             "The Nebraska directory uniquely names Durfee Larson as the Minden high school principal; an independent Kearney yearbook places the same uncommon name in regional education. Neither identifies the officer's protected field or a link to his index filing.",
             "Box 434: compare full identity, the original commission and signed civilian history; do not treat the Kearney yearbook mention as a second appointment without a faculty record.",
             ("kearney",),[
                result("minden-hs","Minden High School","High school principal (candidate)","employment","medium",A,
                       "Listed in Nebraska's 1934–1935 official education directory","documented_prewar",
                       "The state education directory records Durfee Larson in the high school principal column for Minden.",
                       "The printed position supports the candidate's job, not an independently confirmed match to the indexed lieutenant or the duration of his employment.",
                       ("minden",),("kearney",),field="named",location=("Minden","Nebraska","United States")),
             ]),
    }
    bundle=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=266,
                    reviewer="Before OSS: state school directory, wartime federal records and distinct namesake careers")
    urls={d["key"][len(P):]:d["stable_url"] for d in docs}
    for a in bundle["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        a["rejection_reasons"]=cases[r][7]
        if cases[r][9]:
            a["research_notes"]+=" Reviewed context: "+"; ".join(urls[k] for k in cases[r][9])+"."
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
