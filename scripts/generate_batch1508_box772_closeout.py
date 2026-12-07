"""Audit Box 772's separate personnel filings, civilian work and wartime affiliations."""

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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOCATION, DATE, P = 772, "230/86/42/01", "2026-12-07", "b1508-box772-"
OUT = ROOT / f"research/evidence-box772-closeout_batch-1508_{DATE}.json"
OLD = (
    "evidence-page464-costas-a-theodorou-to-corcoran-thom-review_batch-948_2026-10-28.json",
    "evidence-page465-robert-thomale-to-josephine-thomas-review_batch-949_2026-10-28.json",
)
CONF, PROB, VER = "confirmed", "probable", "verified_employer_found"
PIN = {
    (464,33):("name_agrees","1943-02-26","993",ENTRY),
    (464,35):("name_agrees","1942-10-24","048",RES),
    (464,44):("name_agrees","1943-02-13","137",ENTRY),
    (464,45):("name_agrees","1943-07-15","316",ENTRY),
    (465,2):("name_agrees","1942-07-17","101",ENTRY),
    (465,3):("name_agrees","1941-12-19","781",ENTRY),
}
HITS = {(464,33):1,(464,34):1,(464,35):2,(464,36):1,(464,38):1,
        (464,42):1,(464,43):1,(464,44):1,(464,45):1,(465,3):1}
OCCS = {
    (464,35):("robert-j-thiele",948,"Draftsmen"),
    (464,44):("lawrence-c-tholey",948,"Stenographers and typists"),
    (464,45):("calvin-e-tholson",948,"Farm hands, general farms"),
    (465,2):("anthony-thomann",949,"Bookkeepers and cashiers, except bank cashiers"),
    (465,3):("anton-c-thomann",949,"Motor-vehicle mechanics and repairmen"),
}
THIELE = ("The original OSS board links A. P. Thiele to the indexed filing and records October 1940 "
          "Army accession and subsequent recruitment from Camp Mackall. It describes earlier machinist work "
          "without naming an employer. Neither Camp Mackall assignment dates nor the recruitment day are printed.")
THINESSE = ("Amidon uses the exact indexed form Annie Thinesse in an OSS context, citing Rossiter's study. "
            "The French military inventory lists Anne Marie Thinesse of Épinal, and city histories describe "
            "Anne Thinesse's Resistance liaison with the U.S. Army. This is a probable match, not a signed "
            "identity bridge; the sources do not date the transition to work with OSS. Le Figaro is later work.")
THOM = ("The April 1944 American Bankers Association journal independently identifies Corcoran Thom Jr. "
        "as a wartime Army captain. The obituary dates his start at Riggs to 1928. The six-digit index field "
        "has not been matched to an officer record; the neighboring generation's bank presidency was at a "
        "different bank. The candidate is probable, and continued Riggs tenure through mobilization is not established.")


def army_note(pos):
    _,date,_,layout = PIN[pos]
    basis = "reserve accession (not activation)" if layout==RES else "Army accession"
    if pos not in OCCS:
        return (f"The concordant exact card dates {basis} to {date}. The civilian field is not a reliably "
                "mapped occupation and supplies no named employer or OSS transfer.")
    return (f"The concordant exact card dates {basis} to {date} and gives the civilian category "
            f"{OCCS[pos][2]}. It supplies no employer, work dates, or OSS transfer.")


ROWS = {
    (464,33):("Edison P Thibodeaux",H,ARCHIVE,H,ARCHIVE,None,"Find a signed prior work statement and first posting; do not assign an occupation from the unmapped code."),
    (464,34):("Alphonse P Thiele",CONF,VER,CONF,OCC,THIELE,"Locate the machinist employer and appointment orders; do not treat a reserve/literal lead as better than the direct OSS board."),
    (464,35):("Robert J Thiele",H,OCC,H,OCC,None,"Identify the drafting workplace and any activation without borrowing Alphonse's chronology."),
    (464,36):("Charles G Thielicke",U,ARCHIVE,U,ID,"One literal Army lead does not bridge the short protected field and the initialized name.","Seek the two corroborating details and a signed work statement."),
    (464,37):("Frank W Thielker",U,ARCHIVE,U,ARCHIVE,"No corroborated pre-OSS work from the printed name.","Find a complete signed name, first assignment and dated former work."),
    (464,38):("Robert J Thill",U,ARCHIVE,U,ID,"The padded field comparison missed; one literal Army card does not identify this filing.","Verify the source field and signature; keep it distinct from Robert J Thiele."),
    (464,39):("Annie Thinesse",U,ARCHIVE,PROB,ID,THINESSE,"Request French Service historique de la Défense GR 16 P 568735 and the U.S. folder; compare signatures and first dated affiliations."),
    (464,40):("Bernice J Thiry",U,ARCHIVE,U,ARCHIVE,"No corroborated work chronology or wartime identity. A surname shared with the next filing is not a link.","Find the full name and pre-OSS appointment or work in the original file."),
    (464,41):("Elinor H Thiry",U,ARCHIVE,U,ARCHIVE,"No dated employer has been linked to this separately indexed person.","Seek a signed work statement and full name; do not normalize Elinor to Eleanor without evidence."),
    (464,42):("Richard E Thistle",U,ARCHIVE,U,ID,"A literal Army hit alone does not bridge the index identifier or establish employment.","Check the original service branch, signature and dated work."),
    (464,43):("Paul Thole",U,ARCHIVE,U,ID,"One literal Army card without an independent bridge cannot identify the unnumbered filing.","Seek signed dates and prior work; keep Thole distinct from Tholey."),
    (464,44):("Lawrence C Tholey",H,OCC,H,OCC,None,"Identify the actual stenography or typing employer."),
    (464,45):("Calvin E Tholson",H,OCC,H,OCC,None,"Identify the farm and whether the work was employed or self-directed."),
    (464,46):("Corcoran Thom",H,VER,PROB,ID,THOM,"Compare a signed OSS or Army appointment with the protected field; seek a dated Riggs staff record before mobilization."),
    (465,1):("Robert Thomale",U,ARCHIVE,U,ID,"The exact protected-field comparison missed. No accepted prior employer or identity variant.","Resolve the original field type, signature and earlier work."),
    (465,2):("Anthony Thomann",H,OCC,H,OCC,None,"Identify the business and duties; do not combine this filing with Anton C Thomann."),
    (465,3):("Anton C Thomann",H,OCC,H,OCC,None,"Identify the garage or manufacturer; keep Anthony Thomann's card and occupation separate."),
}


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old = [load_old(f) for f in OLD]
    idx, army, tech, codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=464",archival_identifier="RG 226, Entry A1-224, Box 772",
             locator="Printed p. 464 rows 33–46 and p. 465 rows 1–3; visually checked."),
        dict(idx,key=P+"index465",stable_url=idx["stable_url"]+"#page=465",archival_identifier="RG 226, Entry A1-224, Box 772",
             locator="Printed p. 465 rows 1–3; visually checked."),
        dict(army,key=P+"army",locator="Box 772 exact and padded comparisons and bounded literal leads."),
        dict(tech,key=P+"tech",locator="PDF images 44–46; Army accession and civilian-category fields."),
        dict(codes,key=P+"codes",locator="Historical occupational categories; no specific employing establishments."),
        dict(prior_item(old,"sources","hoover-oss-board-mediterranean-b948"),key=P+"board",
             stable_url="https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=40",
             locator="PDF image 40, entry for A. P. Thiele; Army entry, Camp Mackall recruitment and civilian machinist work."),
        dict(prior_item(old,"sources","washington-post-corcoran-thom-b948"),key=P+"obituary"),
        source(P+"banking","https://upload.wikimedia.org/wikipedia/commons/6/67/Banking_1944-04-_Vol_36_Iss_10_%28IA_sim_american-bankers-association-aba-banking-journal_1944-04_36_10%29.pdf#page=87",
               "Banking, vol. 36 no. 10","American Bankers Association","American Bankers Association","1944-04",
               "PDF image 87; item naming Captain Corcoran Thom Jr. and documenting his wartime Army service.",C),
        source(P+"congress","https://www.govinfo.gov/content/pkg/GPO-CRECB-1939-pt4-v84/pdf/GPO-CRECB-1939-pt4-v84-8.pdf#page=36",
               "Congressional Record, Senate, April 8, 1939","United States Senate","GovInfo","1939-04-08",
               "Printed p. 4005, names the American Security & Trust president; separate from the Riggs candidate.",A),
        dict(source(P+"shd","https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_T.pdf#page=176",
                    "Sous-série GR 16 P : Dossiers administratifs de résistantes et résistants",
                    "Service historique de la Défense","Service historique de la Défense, Vincennes",None,
                    "PDF image 176, inventory entry for Anne Marie Thinesse of Épinal; file not examined.",A),
             archival_identifier="SHD GR 16 P 568735"),
        source(P+"epinal","https://www.epinal.fr/wp-content/uploads/2020/10/livret-explicatif.pdf#page=20",
               "La résistante, la citoyenne et l’élue","Ville d’Épinal","Ville d’Épinal",None,
               "PDF image 20; names Anne Thinesse in Resistance liaison and describes later newspaper work.",B),
        source(P+"city","https://www.epinal.fr/wp-content/uploads/2020/11/vae-393-septembre-2020-bd.pdf#page=24",
               "Vivre à Épinal, no. 393","Ville d’Épinal","Ville d’Épinal","2020-09",
               "PDF image 24, Rétroviseur; Anne Thinesse's wartime liaison with the U.S. Army.",B),
        source(P+"amidon","https://escholarship.org/content/qt2gs4d8kp/qt2gs4d8kp.pdf#page=36",
               "Une Résistance Égale: The Gendering of Resistance in World War II France","Lily Amidon",
               "UC Irvine, Humanities Honors Theses / eScholarship","2024-06-14",
               "PDF image 36, printed p. 35 and note 103; indexed Annie spelling and Rossiter, p. 118, cited in OSS context.",C),
    ]
    orgs = [prior_item(old,"organizations",k) for k in ("riggs-national-bank-b948","us-army-existing-b948")]
    for key,name in (("army-org","United States Army"),("resistance","French Resistance")):
        oid, = db.execute("SELECT organization_id FROM organizations WHERE canonical_name=? ORDER BY organization_id LIMIT 1",(name,)).fetchone()
        orgs.append(existing_org(db,P+key,oid))
    refs = {(464,34):("board",),(464,39):("shd","epinal","city","amidon"),
            (464,46):("obituary","banking","congress")}
    b = None
    for page in (464,465):
        cases = {}
        for pos,(name,_,before,identity,status,note,follow) in ROWS.items():
            pg,row=pos
            if pg!=page:
                continue
            roles = []
            if pos in PIN:
                date,layout = PIN[pos][1],PIN[pos][3]
                role = "Army reserve accession; activation unknown" if layout==RES else "Army accession; first posting unknown"
                roles.append(result("army-org","U.S. Army",role,"military_assignment","medium",A,
                    "Military accession only; no date of prior employment or OSS transfer",OPEN,
                    f"The concordant Army card dates accession to {date}.",army_note(pos),("army","tech"),start=date))
            if pos==(464,34):
                roles.append(result("army-org","Army","Army accession; first posting not established",
                    "military_assignment","confirmed",A,
                    "October 1940 Army accession is not the start date of duty at Camp Mackall",EARLY,
                    "The OSS board records Army entry in October 1940 as an enlisted man.",THIELE,("board",),start="1940-10"))
            if pos==(464,39):
                roles.append(result("resistance","Résistance","Wartime liaison; specific Resistance organization unverified",
                    "professional_affiliation","medium",B,
                    "Wartime role documented for the probable candidate; start and relation to the first OSS assignment unknown",OPEN,
                    "Épinal's municipal accounts describe Anne Thinesse as a French Resistance liaison with the U.S. Army.",
                    THINESSE,("epinal","city"),("shd","amidon"),location=(None,None,"France")))
            cases[row] = (name,BOX,before,1,identity,status,None,note or army_note(pos),"Box 772: "+follow,
                          ("army",)+refs.get(pos,())+(("tech","codes") if pos in PIN else ()),roles)
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=page,access_date=DATE,
                      reviewer="Before OSS: Box 772 French archives, banking journal, OSS board and Army comparison")
        if b is None:
            b=part
        else:
            for table in ("affiliations","claims","person_updates","research_attempts"):
                b[table].extend(part[table])

    def amend(table,key,**values):
        b[table].append(dict(prior_item(old,table,key),**values))

    def recite(key,note,timing,*support,context=(),**values):
        amend("claims",key,evidence_excerpt=None,evidence_paraphrase=note,match_notes=note,
              identity_match_assessment=note,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context],**values)

    for pos,(slug,batch,label) in OCCS.items():
        note=army_note(pos)
        index="index" if pos[0]==464 else "index465"
        amend("affiliations",f"{slug}-occupation-b{batch}",relationship_type="unknown",role_title=label,
              start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
              date_precision="Civilian category reported at military accession; tenure and employer unknown.",research_notes=note)
        recite(f"identity-{slug}-b{batch}",note,"The card records military accession, not first OSS duty.",
               index,"army",context=("tech",))
        recite(f"occupation-{slug}-b{batch}",note,"No start or end date of civilian work is established.",
               "army","codes",context=("tech",),claim_text=note)
    recite("identity-edison-p-thibodeaux-b948",army_note((464,33)),"Exact Army accession only.","index","army",context=("tech",))
    amend("affiliations","alphonse-thiele-army-b948",role_title="Army duty at Camp Mackall before OSS recruitment",start_date=None,
          date_precision="Direct Camp Mackall recruitment evidence; assignment and recruitment dates not printed.",research_notes=THIELE)
    amend("affiliations","alphonse-thiele-machinist-b948",relationship_type="unknown",end_date=None,last_civilian_pre_service=False,
          role_title="Machinist",pre_oss_temporal_basis=EARLY,
          date_precision="Civilian occupation described before Army entry; no workplace or end date.",research_notes=THIELE)
    recite("identity-alphonse-thiele-b948",THIELE,"The original board supplies the chronology despite the padded enlistment miss.",
           "index","board")
    recite("immediate-alphonse-thiele-army-b948",THIELE,"The board expressly identifies the Army posting from which he was recruited.",
           "board",claim_text="The OSS board reports that Alphonse P Thiele was recruited from Army duty at Camp Mackall.")
    recite("civilian-alphonse-thiele-machinist-b948",THIELE,"Earlier civilian work, no employment interval or named employer.",
           "board",claim_type="occupation",claim_text="Alphonse P Thiele was a civilian machinist before joining the Army; the board names no employer.")
    amend("affiliations","corcoran-thom-riggs-b948",role_title="Bank employee; exact prewar title not established",
          last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,identity_confidence=PROB,claim_confidence="medium",
          publication_status="publish_qualified",date_precision="Bank career reportedly began in 1928; unknown departure or leave date.",
          research_notes=THOM)
    recite("identity-corcoran-thom-b948",THOM,"The contemporary Army notice corroborates the biography but not the OSS link.",
           "index","banking","obituary",context=("congress",),claim_text="Corcoran Thom Jr. is a probable match to the OSS filing.",
           claim_confidence="medium",publication_status="publish_qualified")
    recite("employer-corcoran-thom-riggs-b948",THOM,"Earlier work is reported; the precise pre-service employer and tenure are unproved.",
           "obituary",context=("banking","congress"),claim_type="other_pre_oss_affiliation",
           claim_text="The probable Corcoran Thom Jr. candidate began work for Riggs National Bank in 1928.",
           claim_confidence="medium",publication_status="publish_qualified")
    for pos,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        pg,row = pos
        name,_,_,_,status,note,_ = ROWS[pos]
        priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"] = "high" if pos in {(464,34),(464,39),(464,46),(465,1)} else priority
        a.update(query_text=f'"{name}": Box 772 p. {pg}/{row}; index, bounded Army comparison and cited sources.',
                 query_variant_type="box772_documentary_review",rejection_reasons=note or army_note(pos),
                 candidate_sources_rejected=int(status==ID and pos in HITS | {(464,46):0}))
    verify_cohort(db,archive,box=BOX,location=LOCATION,
        printed={pos:PrintedRow(row[0],row[1]) for pos,row in ROWS.items()},pinned=PIN,literal=HITS,
        padded_misses=frozenset({(464,34),(464,38)}),exact_misses=frozenset({(465,1)}))
    EvidenceBundle.model_validate(b)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
