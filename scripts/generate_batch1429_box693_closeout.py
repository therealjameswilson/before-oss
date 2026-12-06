"""Verify Box 693 and replace inferred chronology with primary academic evidence."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import _tokens
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY

DATE, BOX, P = "2026-12-06", 693, "b1429-box693-"
OUT = ROOT / f"research/evidence-box693-closeout_batch-1429_{DATE}.json"
SCOTT = ("The printed middle initial and naval grade agree with the existing wartime identity. The two primary Alabama "
         "faculty listings and Briscoe Center papers corroborate the mathematician and academic title. The archival guide "
         "and Peake's account identify the same FBI and later OSS chronology.")
SCOTTO = ("Jean Baptiste Joseph Scotto is a plausible candidate: the rare surname, full given names and a published "
          "account of wartime American military service fit. Neither it nor the diocesan authority identifies a signed "
          "OSS posting or ties him to the unranked Box 693 filing. Do not expand the indexed B. as a confirmed identity.")
FACULTY = ("The university bulletins for 1932–33 and 1933–34 both list Assistant in Commercial Mathematics. "
           "They attest the title in two catalog issues, not to an exact start or departure. Later study and an "
           "FBI appointment in 1941 leave an employment gap; the teaching role is earlier civilian employment, "
           "but not established as the final civilian job.")
FBI = ("The Briscoe Center dates entry to March 17, 1941. Peake explicitly places recruitment to OSS after "
       "FBI assignments and dates arrival in London to June 1944. Arrival is not the effective FBI release or "
       "OSS appointment date; no exact end date is assigned.")
ROWS = {
    (417,46):("Robert F Scott","","","unresolved",ARCHIVE,ARCHIVE,("army",),
       "Thirty initialized literal Army leads include multiple namesakes but no eligible exact field. The previously reviewed oral history and university military profile describe separate people, neither bridged here.",
       "Find the signed full middle name, branch or jurisdiction, and two additional corroborating facts.",None),
    (418,1):("Robert Scott","","empty","unresolved",ARCHIVE,ARCHIVE,("army",),
       "The index literally notes empty on this row alone. The literal Army comparison saturated; the uninitialized name cannot identify a career or link it to the adjacent Robert F. filing.",
       "Check the original folder, index card and interfiled correspondence for the name and date; a note is not proof of no surviving record.",None),
    (418,2):("Winston M Scott","LT CMD","","high_confidence","verified_employer_found","verified_employer_found",
       ("alabama-1933","alabama-1934","briscoe","peake"),SCOTT,
       "Seek the original payroll and FBI-to-OSS personnel actions. Verify dates of study and grant of Michigan degree before giving a precise year.",
       ["Winston Mackinley Scott"]),
    (418,3):("Jean B Scotto","","","probable",ARCHIVE,"needs_identity_review",
       ("scotto-letters","scotto-authority","scotto-obit","scotto-full"),SCOTTO,
       "Compare the original OSS application with the diocesan personnel record and a signed wartime attachment. Do not infer nationality or branch for the index filing.",None),
    (418,4):("Charles B Scovil","","","ambiguous",ARCHIVE,"needs_identity_review",
       ("scovil-witness25","scovil-witness30","scovil-1916"),
       "Contemporary newspapers document an exact-initial Episcopal cleric in New York and Minnesota; they do not tie the unranked OSS filing to that person or to the Guard lead.",
       "Find signed full name, jurisdiction or wartime assignment before assigning the proposed earlier rectorate or chaplaincy.",None),
}


def verify(db,archive):
    rows=db.execute("""SELECT r.source_page,r.source_row_number,r.display_name,coalesce(r.rank_raw,''),
        coalesce(r.notes_raw,''),r.archive_location,l.person_id FROM source_records r
        JOIN person_source_links l USING(source_record_id) WHERE r.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [r[:6] for r in rows]==[(*pos,*case[:3],"230/86/40/03") for pos,case in ROWS.items()]
    assert len({r[6] for r in rows})==5
    _,eligible=plan(db,417,418,True)
    assert not any((v["page"],v["row"]) in ROWS for v in eligible.values())
    raw=db.execute("""SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial,suffix,
        coalesce(serial_number_normalized,'') FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    probes=scan_name_leads_bounded(archive,{f"{pg}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
        for pg,r,s,f,m,x,v in raw})
    assert {key for key,x in probes.items() if x.saturated}=={"418:1"}
    assert {key:len(x.leads) for key,x in probes.items() if x.leads and not x.saturated}=={"417:46":30}
    old=db.execute("""SELECT o.canonical_name,a.role_title,a.immediate_pre_oss,a.last_civilian_pre_service
      FROM affiliations a JOIN organizations o USING(organization_id) WHERE a.person_id=? ORDER BY 1""",(rows[2][6],)).fetchall()
    assert old==[("Federal Bureau of Investigation","Special agent",1,0),("University of Alabama","Teacher of mathematics",0,1)]


def bibliography(page,p,old):
    idx,army,*_=official()
    out=[dict(index_doc(idx,p,page,46 if page==417 else 1,BOX),
         locator=f"Printed p. {page}, {'row 46' if page==417 else 'rows 1–4'}; 230/86/40/03"),
         dict(army,key=p+"army",locator="Box 693 bounded literal comparison; no eligible exact Army field")]
    if page==417:
        return out
    for start,end,year,item,leaf in ((1932,1933,1933,8623,18),(1933,1934,1934,10188,17)):
        out.append(dict(source(p+f"alabama-{year}",f"https://digitalcollections.libraries.ua.edu/digital/collection/u0002_0000024/id/{item}",
            f"Catalogue issue of the University of Alabama bulletin for the college year {start}–{end}",
            "University of Alabama","University of Alabama Libraries Special Collections",str(year),
            f"Printed p. {leaf}, faculty roster; digital page {item}, original page image inspected",B),
            archival_identifier=f"CONTENTdm u0002_0000024:{item}"))
    out.extend([
        dict(source(p+"briscoe","https://txarchives.org/utcah/finding_aids/03249.xml",
            "Winston M. Scott papers, 1941–1971, 2008",None,"Dolph Briscoe Center for American History, University of Texas at Austin",
            None,"Biographical note (FBI appointment, academic record) and Scope and Contents (Alabama class notebooks)",B),
            archival_identifier="urn:taro:utexas.cah.03249"),
        dict(next(s for s in old["sources"] if s["key"]=="cia-winston-scott-b856"),key=p+"peake"),
        source(p+"scotto-letters","https://tpsalomonreinach.mom.fr/files/original/8e5743cb4f0e96391936c9f534fa3029ffdbbee4.pdf#page=11",
            "Germaine Tillion et Louis Massignon",None,"Association des Amis de Louis Massignon; digitized by Bibliothèque Salomon Reinach","2008-12",
            "No. 21, PDF image 11, editorial note 9 to Letter 5; ordination, central Algiers parish, and wartime service",C),
        source(p+"scotto-authority","https://femenrev.persee.fr/authority/845164","Scotto, Jean",None,
            "Persée, Perséide FemEnRev",None,"Authority record; priest in the Diocese of Algiers and ordination in 1936",B),
        source(p+"scotto-obit","https://www.lemonde.fr/archives/article/1993/09/11/ancien-eveque-de-constantine-mgr-jean-scotto-est-mort_3943331_1819218.html",
            "Ancien évêque de Constantine Mgr Jean Scotto est mort",None,"Le Monde","1993-09-11",
            "Biographical paragraphs on seminary, parishes of Algiers and wartime military service; no direct OSS linkage",C),
        source(p+"scotto-full","https://www.catholic-hierarchy.org/bishop/bscotto.html",
            "Bishop Jean Baptiste Joseph Scotto",None,"Catholic-Hierarchy",None,
            "Full recorded ecclesiastical name and 1936 ordination; not an OSS appointment","D_correlative_or_secondary"),
        source(p+"scovil-witness25","https://digitalarchives.episcopalarchives.org/the_witness/pdf/1925_Watermarked/Witness_19251015.pdf#page=11",
            "The Witness",None,"Archives of the Episcopal Church","1925-10-15",
            "Printed p. 11, left column: Rev. Charles B. Scovil, student chaplain in residence",C),
        source(p+"scovil-witness30","https://digitalarchives.episcopalarchives.org/the_witness/pdf/1930_Watermarked/Witness_19300710.pdf#page=14",
            "The Witness",None,"Archives of the Episcopal Church","1930-07-10",
            "PDF image 14: diocesan conference notice identifies Charles B. Scovil as student pastor",C),
        source(p+"scovil-1916","https://www.njhistorical.org/uploads/Bernardsville/Newspapers/Bernardsville-news/1910s/1916/1916-06-08.pdf#page=5",
            "The Bernardsville News",None,"The Bernardsville News; New Jersey Hills Media historical collection","1916-06-08",
            "PDF image 5: Charles B. Scovil, former vicar at St. Bernard's, assumes Yonkers rectorate",C),
    ])
    return out


def roles(pos):
    if pos==(418,2):
        return [
            result("alabama","University of Alabama","Education student; B.S. in Education and later M.A.","student","high",B,
                "B.S. listed in the 1933 issue; M.A. listed in the 1934 issue; exact conferral and enrollment dates not stated",EARLY,
                "Scott's Alabama faculty entries credit him with an Alabama B.S. in Education in one issue and an Alabama M.A. in the following issue.",
                "The credential listings document study and degrees by those issues, not exact award dates or a second university job.",
                ("alabama-1933","alabama-1934"),("briscoe",),location=("Tuscaloosa","Alabama","United States")),
            result("michigan","University of Michigan","Graduate study in algebra","student","medium",B,
                "Reported after Alabama attendance; exact term and degree-conferral date not independently verified",EARLY,
                "The Briscoe Center's finding aid describes Scott's algebra studies at Michigan and notes thesis-related material in his papers.",
                "The guide reports a doctorate, but the original degree register was not inspected. No Michigan teaching job or precise conferral date is inferred.",
                ("briscoe",),location=("Ann Arbor","Michigan","United States")),
        ]
    if pos==(418,3):
        return [result(None,"An unnamed parish in central Algiers","Parish vicar (candidate identity)",
            "professional_affiliation","medium",C,"Ordained in 1936; appointed to a central Algiers parish before the war; end date unknown",EARLY,
            "The biographical note to the Tillion–Massignon correspondence places the candidate in a parish in central Algiers after his ordination in 1936. Persée corroborates the diocese and ordination year.",
            "The notice does not identify the parish by name or a payroll arrangement. Allied service is a lead, not confirmation of the indexed OSS identity.",
            ("scotto-letters","scotto-authority"),("scotto-obit","scotto-full"),location=("Algiers",None,"Algeria (then under French rule)"))]
    return []


def refine_scott(bundle,old,p):
    for key,changes in (
        ("winston-scott-fbi-b856",dict(start_date="1941-03-17",end_date=None,date_precision="FBI entry on March 17, 1941; exact release and first OSS order dates unknown",
          research_notes=FBI,source_quality=B)),
        ("winston-scott-alabama-b856",dict(role_title="Assistant in Commercial Mathematics",date_precision="Listed in the 1932–33 and 1933–34 university bulletins; hire and departure dates unknown",
          last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,source_quality=B,research_notes=FACULTY,employer_name_status="named")),
    ):
        item,=(a for a in old["affiliations"] if a["key"]==key)
        bundle["affiliations"].append(dict(item,**changes))
    for key,changes in (
        ("winston-scott-fbi-immediate-b856",dict(claim_text="Winston M. Scott entered the FBI on March 17, 1941, before recruitment into OSS.",
          evidence_paraphrase="The Briscoe Center dates the FBI appointment. Peake identifies FBI work preceding OSS recruitment.",
          temporal_assessment=FBI,sources=[dict(source_key=p+"briscoe"),dict(source_key=p+"peake")])),
        ("winston-scott-alabama-last-civilian-b856",dict(claim_type="other_pre_oss_affiliation",
          claim_text="Winston M. Scott is listed as Assistant in Commercial Mathematics at the University of Alabama in the 1932–33 and 1933–34 bulletins.",
          evidence_paraphrase="Both original faculty rosters give the same title; the Briscoe Center describes notebooks for courses he taught at Alabama.",
          temporal_assessment=FACULTY,
          sources=[dict(source_key=p+k) for k in ("alabama-1933","alabama-1934","briscoe")]
                  +[dict(source_key=p+"peake",support_type="context_only")])),
    ):
        item,=(c for c in old["claims"] if c["key"]==key)
        bundle["claims"].append(dict(item,source_quality=B,identity_match_assessment=SCOTT,match_notes=SCOTT,**changes))


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    old=json.loads((ROOT/"research/evidence-page418-scott-seeman-review_batch-856_2026-10-16.json").read_text(encoding="utf-8"))
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    out=dict(bundle_version=P+"v1",reviewer="Before OSS: Box 693 documentary review",**{key:[] for key in fields})
    for page in (417,418):
        p=P+f"p{page}-"
        cases={r:(n,BOX,prior,1,i,status,alias,assessment,f"Box {BOX}: {follow}",refs,roles((pg,r)))
               for (pg,r),(n,_,_,i,prior,status,refs,assessment,follow,alias) in ROWS.items() if pg==page}
        orgs=[] if page==417 else [
            existing_org(db,"university-alabama-b856","d8e21cee-ba58-5918-aef8-408fe2ff1ef9"),
            existing_org(db,"fbi-b856","e88a4c18-5e0d-58aa-9ed4-787529fac74f"),
            existing_org(db,p+"alabama","d8e21cee-ba58-5918-aef8-408fe2ff1ef9"),
            existing_org(db,p+"michigan","4ee8a858-3cd1-5a2d-94a7-0d3c7a3fdb3a"),
        ]
        part=assemble(db,started,completed,bibliography(page,p,old),orgs,cases,
                      prefix=p,reviewer=out["reviewer"],page=page,access_date=DATE)
        if page==418:
            refine_scott(part,old,p)
        for row,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            name,_,_,identity,_,_,_,assessment,*_=ROWS[(page,row)]
            a.update(query_variant_type="box693_documentary_review",
                query_text=f"{name}: printed filing, bounded literal comparison, named institutional records and wartime chronology.",
                rejection_reasons=assessment,candidate_sources_rejected=int(identity!="high_confidence"))
            prior,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if prior:
                u["archival_review_priority"]=prior
        for key in fields:
            out[key].extend(part[key])
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+key,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
