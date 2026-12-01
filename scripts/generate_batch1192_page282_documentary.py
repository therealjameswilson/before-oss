"""Save documentary and related-file reviews without assigning unverified employers."""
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

P = "b1192-p282-doc-"
OUT = ROOT / "research/evidence-page282-documentary_batch-1192_2026-12-01.json"
I, O = "needs_identity_review", "occupation_only_found"


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pair = db.execute("""
       SELECT s.source_row_number, p.person_id, p.possible_duplicate_group, s.serial_number_normalized
       FROM source_records s JOIN person_source_links l USING(source_record_id)
       JOIN person_entities p USING(person_id)
       WHERE s.source_page=282 AND s.source_row_number IN (20,24) ORDER BY 1
    """).fetchall()
    if ([(a, c) for a, _, c, _ in pair] != [
        (20, "p282-david-r-longenecker-longnecker-b621"),
        (24, "p282-david-r-longenecker-longnecker-b621"),
    ] or pair[0][1] == pair[1][1] or not pair[0][3] or pair[0][3] != pair[1][3]):
        raise ValueError("Recheck the separate originals and their shared protected field.")
    idx, army, *_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=282",
             archival_identifier="RG 226, Entry A1-224, Boxes 460–462",locator="Printed p. 282; protected fields withheld"),
        dict(army,key=P+"army",locator="Literal-name census and exact or padded nonmatches; retired Army enlistment data do not cover every officer or civilian"),
        source(P+"bush","https://www.cia.gov/static/Fighting-Doctors-of-OSS.pdf#page=10",
               "The Fighting Doctors of the Office of Strategic Services","Lester E. Bush; edited by Randy P. Burkett",
               "Studies in Intelligence, CIA Center for the Study of Intelligence","2018-09",
               "Vol. 62 no. 3, printed p. 42, ‘Dr. William Loomis and Others in China’: 1936 undergraduate activity, Camp Hale assignment and May 1944 recruitment",
               C),
        source(P+"crimson","https://www.thecrimson.com/article/1937/4/26/william-f-loomis-is-no-1/",
               "William F. Loomis Is No. 1 Crimson '37 Medical Entry",None,"The Harvard Crimson","1937-04-26",
               "Opening paragraph names William Farnsworth Loomis, Harvard class of 1937; a prospective medical-school placement is not a degree",
               C),
        source(P+"alpine","https://publications.americanalpineclub.org/articles/12197426000/William-Farnsworth-Loomis-1914-1973",
               "William Farnsworth Loomis, 1914–1973",None,"American Alpine Journal","1974",
               "Memorial: Harvard College, Cornell medical degree as reported, and subsequent wartime OSS service",B),
        source(P+"thelmab","https://txjhs.org/wp-content/uploads/2025/10/2025-09-September-TJHS-Magazine.pdf#page=14",
               "Brenner family history",None,"Texas Jewish Historical Society Magazine","2025-09",
               "Printed p. 14, notes 11–13; Thelma Long Brenner’s wartime OSS work, typist/researcher duty, and undated education",C),
        source(P+"isabel","https://www.legacy.com/us/obituaries/inquirer/name/isabel-loofbourow-obituary?id=10925801",
               "Isabel Loofbourow obituary",None,"The Philadelphia Inquirer","2006",
               "Opening career paragraph: wartime Department of State vice-consulate office in Bern; no appointment or transfer date",C),
        source(P+"marshall","https://www.marshallfoundation.org/wp-content/uploads/2014/06/Organizer-of-Victory-Notes.pdf#page=13",
               "Organizer of Victory: notes",None,"George C. Marshall Foundation",None,
               "PDF image 13, note 27: Lieutenant Colonel Reginald E. Looker headed the Press Analysis Section; cited memorandum is undated",B),
        dict(source(P+"yale","https://ead-pdfs.library.yale.edu/4556.pdf#page=419",
                    "Guide to the Edward Mandell House Papers",None,"Yale University Library",None,
                    "PDF image 419, box 232, folder 3/111: Earle Looker byline in Liberty, 25 July 1931; no staff relationship established",B),
             archival_identifier="MS 466, Box 232, Folder 3/111"),
        source(P+"bulopez","https://www.bu.edu/sph/conversations/uncategorized/lopez-lectureship/",
               "Joe G. Lopez Lectureship on Racial Disparities in Health",None,"Boston University School of Public Health",None,
               "Joe Galindo Lopez biography: World War II Army service, no named prior workplace or OSS transfer",B),
        source(P+"county","https://www.clinton-county.org/ArchiveCenter/ViewFile/Item/3205",
               "Clinton County Republican-News: September 1945",None,"Clinton County archive","1945-09",
               "Local news paragraph: Rosalyn Long returned to teach in Grosse Isle; whether this was the indexed employee is unverified",C),
        source(P+"msa","https://msa.maryland.gov/megafile/msa/stagserm/sm200/sm224/000000/000019/pdf/msa_sm224_000019.pdf#page=92",
               "Maryland marriage index",None,"Maryland State Archives","1964",
               "PDF image 92: same literal initialized name, postwar; no pre-OSS occupational or identity corroboration",A),
        source(P+"ttu","https://newspapers.swco.ttu.edu/server/api/core/bitstreams/8be7d544-04bd-473f-bcc8-ba07735ae43c/content#page=1",
               "Wartime Associated Press report by James M. Long","James M. Long","Southwest Collection / Texas Tech University Libraries","1944",
               "Printed front page, AP dateline and byline; identifies a journalist but does not link him to the Box 460 filing",C),
    ]
    orgs = [
        dict(supplied_organization(db,"harvard","45ddf347-21c6-59f5-a8ae-517418adf941","Harvard University"),key=P+"harvard"),
        dict(key=P+"camp-hale",canonical_name="Camp Hale Mountain Group",historical_name="Camp Hale Mountain Group",
             organization_type="Army mountain training group",sector="military",
             state_or_region="Colorado",country="United States",
             normalization_notes="Name as reported in the CIA history. Not silently equated with a numbered formation or later unit."),
    ]
    match = ("The CIA history explicitly identifies the fully named OSS physician William Farnsworth Loomis and describes his previous Army assignment. "
             "The Harvard Crimson names the identical person in college, and the American Alpine Journal memorial independently links the full name to Harvard and OSS. "
             "The printed F. and Army commission are consistent. The padded enlistment comparison was negative; no match is inferred from it.")
    cases = {
        7: ("James M Long",460,"not_started",0,"ambiguous",I,None,
            "A contemporary report identifies an Associated Press byline James M. Long, but does not connect the reporter to the printed 2 CND L entry. The Army name census has 27 matching initials among 484 literal names.",
            "Box 460: obtain complete M., first duty or location, and earlier occupation. Do not assume the byline is this filing.",
            ("army","ttu"),[]),
        12: ("Rosalyn Long",461,"not_started",0,"ambiguous",I,None,
             "A September 1945 local newspaper names a Rosalyn Long resuming teaching in Grosse Isle. The location, teaching job and chronology have not been linked to the CAF-3 filing. This is a lead, not a documented last or earlier employer.",
             "Box 461: read signed locality and civilian application before pursuing local district employment records.",
             ("army","county"),[]),
        16: ("Thelma Long",461,"not_started",0,"probable",I,None,
             "The Texas Jewish Historical Society identifies Thelma Long Brenner as a wartime OSS worker and describes her last wartime assignment as typist/researcher. The unsigned CAF-4 index row does not independently connect her to it. Her education in the account is not dated or attributed to a school.",
             "Box 461: obtain a signed appointment, earlier name and Boston school or employer. Do not move the late wartime assignment to the pre-OSS period.",
             ("army","thelmab"),[]),
        20: ("David R Longenecker",461,"not_started",0,"ambiguous",I,None,
             "The commissioned filing prints Longenecker and shares a protected field with the distinct Longnecker row. Neither literal Army name agrees on the middle initial and neither shared-field comparison locates an exact card. The spelling difference is preserved; the field alone does not prove a merge.",
             "Box 461, row 20: reconcile signed surname, commissioning date and service field with the separately filed row 24 before looking up an earlier job or merging.",
             ("army",),[]),
        21: ("Lenora L Longest",461,"not_started",0,"ambiguous",I,None,
             "The Maryland State Archives records the same initialized name in 1964. The postwar name index does not establish the CAF-4 employee’s identity, hiring date or prior occupation. No literal Army entry was located.",
             "Box 461: verify full L., the first civilian appointment and period work independently of a postwar name match.",
             ("army","msa"),[]),
        24: ("David R Longnecker",461,"not_started",0,"ambiguous",I,None,
             "The ungraded filing omits an e in the surname as compared with Longenecker in row 20. The shared protected field and box are leads only. The different initial in the literal Army result and the negative protected-field comparison cannot identify an earlier role.",
             "Box 461, row 24: inspect signed original and check for an explicit alias or cross-reference to row 20; keep both until adjudicated.",
             ("army",),[]),
        31: ("Isabell W Loofbourrow",461,"not_started",0,"probable",I,None,
             "The Philadelphia Inquirer obituary for Isabel Loofbourow describes her own wartime State Department work at the vice-consulate office in Bern. It does not supply start dates, an OSS assignment or a signed connection to Isabell W. in the index. Neither Frederick filing supplies her identity or chronology.",
             "Box 461: verify signed spellings, complete W., and opening duty. Seek her own consular personnel roster and appointment dates before assigning the prior affiliation.",
             ("army","isabel"),[]),
        34: ("Reginald E Looker",461,"not_started",0,"probable",I,None,
             "The Marshall notes identify a commissioned Reginald E. Looker in wartime press analysis. Yale preserves a 1931 Liberty byline under Earle Looker, but a byline is not an employer. None of these sources ties the candidate’s initial commission or OSS dates to this original; the padded Army comparison was negative.",
             "Box 461: verify full E., press-section duty, and date of any OSS attachment. Seek an original Liberty staff record or dated editorial contract before naming an employer.",
             ("army","marshall","yale"),[]),
        38: ("William F Loomis",461,"not_started",0,"high_confidence",O,["William Farnsworth Loomis","Farnie Loomis"],
             match,
             "Box 461: confirm the precise effective date and the prior civilian employer. Check the named hospital and wartime civilian-research leads against an original appointment or personnel register. Do not count university study as employment.",
             ("army",),[
                 result("camp-hale","Camp Hale Mountain Group","Army posting at Camp Hale","military_assignment","high",C,
                        "Ended for OSS recruitment in May 1944; starting date not established","explicit_immediate",
                        "Lester E. Bush identifies Loomis’s Army posting in Colorado and explicitly dates his recruitment into OSS from Camp Hale to May 1944.",
                        "This is an immediate military affiliation, not a civilian employer. The history gives month and year, not the effective date of the transfer order.",
                        ("bush",),("alpine","index"),end="1944-05",immediate=True,location=(None,"Colorado","United States")),
                 result("harvard","Harvard College","Undergraduate, class of 1937","student","high",C,
                        "Undergraduate activity documented in 1936; named in the class of 1937","documented_prewar",
                        "The Harvard Crimson names William Farnsworth Loomis in Harvard’s class of 1937. Bush identifies him as a Harvard undergraduate in 1936.",
                        "The newspaper’s prospective medical-school admission is neither employment nor proof of where he eventually completed that degree.",
                        ("crimson","bush"),("alpine",),end="1937",location=("Cambridge","Massachusetts","United States")),
             ]),
        44: ("Joe G Lopez",462,"not_started",0,"ambiguous",I,None,
             "Boston University documents the military service of Joe Galindo Lopez. It gives no WWII grade, service identifier or OSS attachment. Five of 84 literal Joe Lopez Army results agree on G. and the protected-field check is negative. No candidate occupation transfers.",
             "Box 462: verify full G., first locality and unit, and compare signed service field and dated civilian job evidence. Institute biography alone is not a match.",
             ("army","bulopez"),[]),
    }
    bundle = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=282,
                      reviewer="Before OSS: independently reviewed contemporary sources, institutional biographies and the CIA wartime chronology")
    for d in bundle["sources"]:
        d["access_date"] = "2026-12-01"
    for a in bundle["research_attempts"]:
        a["rejection_reasons"] = a["research_notes"]
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b = build(db,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
