"""Save page 260 newspaper, Army, art school and university evidence."""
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

P = "b1170-p260-doc-"
OUT = ROOT / "research/evidence-page260-documentary_batch-1170_2026-11-30.json"
CRANFORD = "https://www.digifind-it.com/cranford/data/newspapers/citizen-and-chronicle/"


def build(db, comparison, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != (ARMY_BULK_SHA256,ARMY_BULK_RECORDS):
        raise ValueError("Use the pinned p. 260 comparison.")
    hits={x["row"]:x for x in comparison["rows"] if x["page"]==260}
    if (hits[7]["comparison_basis"],hits[7]["matches"]) != ("seven_digit_zero_padded_lead",[]):
        raise ValueError("Review the rejected short-field comparison for Krush.")
    h,=hits[12]["matches"]
    if (h["name_alignment"],h["army_entry_date_code"],h["private_card_context"]["birth_year_code"]) != ("name_agrees","290343","24"):
        raise ValueError("Recheck the original Kubachka match.")
    idx,army,*_ = official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=260",archival_identifier="RG 226, Entry A1-224, Boxes 422–423",locator="Printed p. 260; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned narrow comparisons; March 1943 entry for Kubachka; no exact numeric comparison for the shorter Krush field"),
        source(P+"krush-interview","https://www.inquirer.com/philly/columnists/stu_bykofsky/joe-krush-camden-wayne-illustrator-100-nazi-war-crimes-trials-nuremberg-un-united-nations-stu-bykofsky-20180517.html",
               "Camden-born illustrator, turning 100, left his mark on Nazi trials","Stu Bykofsky","The Philadelphia Inquirer","2018-05-17",
               "First-person interview; Army service, 603rd assignment and recruitment into OSS",C),
        source(P+"krush-roster","https://ghostarmy.org/roster/Joseph-P-J-Krush/","Joseph P. J. Krush: roster entry",None,"Ghost Army Legacy Project",None,
               "Company C roster attribution and enlistment category; no civilian employer",B),
        dict(source(P+"krush-papers","https://www.lib.usm.edu/legacy/degrum/public_html/html/research/findaids/DG1172.html",
                    "Joe and Beth Krush Papers: finding aid",None,"University of Southern Mississippi, de Grummond Collection",None,
                    "Biographical sketch identifies Joe’s art school and separately documents wartime OSS graphic design",B),archival_identifier="DG1172"),
        source(P+"kuch-1942",CRANFORD+"1942/1942-12-31.pdf#page=1","The Cranford Citizen and Chronicle, December 31, 1942",None,
               "The Cranford Citizen and Chronicle, digitized collection","1942-12-31",
               "Front page, narrow column on Virginia Kuch’s WAAC entry; visually checked Linde Air Products Company, Newark, school and October entry",C),
        source(P+"kuch-1943",CRANFORD+"1943/1943-04-29.pdf#page=1","The Cranford Citizen and Chronicle, April 29, 1943",None,
               "The Cranford Citizen and Chronicle, digitized collection","1943-04-29","Front page, company/branch news; administrative specialist in the WAAC",C),
        source(P+"kuch-1944",CRANFORD+"1944/1944-10-26.pdf#page=1","The Cranford Citizen and Chronicle, October 26, 1944",None,
               "The Cranford Citizen and Chronicle, digitized collection","1944-10-26","Front page, later wartime notice naming Tech. Sgt. Virginia Kuch",C),
        source(P+"kuch-obit","https://www.dignitymemorial.com/obituaries/toms-river-nj/virginia-kuch-5009245","Virginia J. Kuch obituary",None,
               "Anderson & Campbell Funeral Home","2012-02","Biography paragraph: exact initialized name and Army technical sergeant; Union Carbide start year unstated",C),
        source(P+"yearbook","https://www.digifind-it.com/Cranford/data/yearbooks/1936.pdf#page=26","Cranford High School yearbook, 1936",
               "Cranford High School","Cranford High School, digitized collection","1936","PDF image 26, senior entry fully spells out Virginia Josephine Kuch",A),
        source(P+"linde-company","https://www.linde.com/about-us","About Linde: company timeline",None,"Linde",None,
               "Historical corporate timeline distinguishes Linde Air Products from its parent and subsequent organizations; not an individual employment source",B),
        source(P+"waac","https://history.army.mil/Research/Women-in-Army-History/World-War-II-Women-in-the-Army/","World War II: Women in the Army",None,
               "U.S. Army Center of Military History",None,"Auxiliary status and later establishment of the Women’s Army Corps",B),
        source(P+"kubachka","https://fortvance.org/wp-content/uploads/2020/08/Sports_Basketball.pdf#page=75","Joe Kubachka Is Rated As Cage Star",None,
               "Fort Vance Historical Society, basketball scrapbook",None,"PDF image 75, retrospective news clipping documents prior Avella High schooling",C),
        source(P+"kubachka-vet","https://www.interment.net/united-states/connecticut/middlesex-county/middletown/connecticut-state-veterans-cemetery/transcription/92.php?page=48",
               "Connecticut State Veterans Cemetery, register transcription",None,"Interment.net, Veterans Affairs data transcription",None,
               "Exact name, birth year and World War II U.S. Army marker; no service number republished",C),
        source(P+"nd","https://archives.nd.edu/Alumnus/VOL_0027/VOL_0027_ISSUE_0005.pdf#page=22","The Notre Dame Alumnus, September–October 1949",
               None,"University of Notre Dame Archives","1949-09","Printed p. 22, Anthony S. Kuharich identified with the class of 1935",B),
        source(P+"kuharich-bio","https://www.croatia.org/crown/croatians/www.croatians.com/BIOGRAPHY-AMERICA-K-R.htm",
               "Croatians in America: Anthony S. Kuharich",None,"Croatian World Network",None,
               "Biographical entry, Notre Dame education and later corrections work; exact OSS date unreported",C),
    ]
    orgs=[dict(supplied_organization(db,"nd","146e7a57-c7ec-5bcf-8175-86ba48dc46f0","University of Notre Dame"),key=P+"nd")]
    for k,n,typ,sector,city,region,country,note in (
        ("krush-unit","603rd Engineer Camouflage Battalion, Company C","U.S. Army unit","military",None,None,"United States","Historical unit and company; this is a wartime military assignment, not an employer."),
        ("art-school","Philadelphia Museum School of Art","art school","arts_and_culture","Philadelphia","Pennsylvania","United States","Historical name used by the finding aid; no pay or simultaneous faculty role inferred."),
        ("linde","Linde Air Products Company","industrial gas manufacturer","business_and_industry","Newark","New Jersey","United States","Keep the named Newark employer separate from the Union Carbide parent and later corporate structures. Industrial gases are not evidence of oil-company employment."),
        ("cranford-high","Cranford High School","secondary school","academia_and_research","Cranford","New Jersey","United States","The contemporaneous yearbook and newspaper substantiate student status."),
        ("waac","Women’s Army Auxiliary Corps","U.S. Army auxiliary","military",None,None,"United States","Use the auxiliary organization’s 1942–43 name; do not substitute the later WAC for an October 1942 entry."),
        ("avella-high","Avella High School","secondary school","academia_and_research","Avella","Pennsylvania","United States","Named by a prior-schooling account; college affiliation not assumed."),
    ):
        orgs.append(dict(key=P+k,canonical_name=n,historical_name=n,organization_type=typ,sector=sector,
                         city=city,state_or_region=region,country=country,normalization_notes=note))
    cases={
        7:("Joseph P Krush",422,"not_started",0,"high_confidence","completed",["Joe Krush","Joseph P. J. Krush"],
           "Krush’s own interview gives the 603rd assignment and subsequent OSS entry; the company roster and linked archival finding aid independently agree on his unusual name, Army background or OSS design work. The short printed field did not furnish an exact comparison.",
           "Box 422: verify effective OSS transfer and whether he had salaried or freelance civilian work before enlistment. Do not assign his later publisher or a relative’s employer.",("army",),[
            result("krush-unit","603rd Camouflage Engineers","Army instructor","military_assignment","high",C,
                   "Army service before OSS recruitment; exact order date unavailable","explicit_immediate",
                   "Krush recalled serving with the 603rd before he was recruited into OSS, and the independent unit roster lists him in Company C.",
                   "His interview gives a transition from instruction to OSS; the roster establishes the earlier unit. No effective order, precise location, or payroll role is inferred.",
                   ("krush-interview","krush-roster"),immediate=True),
            result(None,None,"Commercial artist","unknown","high",B,
                   "Reported as the civilian occupation at Army entry; actual dates and business relationship unknown","documented_prewar",
                   "The unit profile’s enlistment summary identifies commercial art as Krush’s earlier civilian occupation.",
                   "The category does not distinguish employee, freelance illustrator or student work, and does not name a firm.",("krush-roster",)),
            result("art-school","Philadelphia Museum School of Art","Art student","student","high",B,
                   "Before the wartime career described by the finding aid; exact attendance dates not verified","documented_prewar",
                   "The archival biographical sketch places Joe Krush at the Philadelphia Museum School of Art as a student.",
                   "The finding aid identifies the institution, not a graduation date, employer or school job.",("krush-papers",),location=("Philadelphia","Pennsylvania","United States")),
        ]),
        12:("Joseph Kubachka",423,"occupation_only_found",1,"high_confidence","occupation_only_found",[],
            "The previously reviewed record agrees on the exact indexed protected field, name and Army entry; the veterans register independently matches the uncommon name, birth year and wartime Army service. The historical society clipping identifies that candidate’s earlier high school. The spelling Kubuchka remains a distinct original filing.",
            "Box 423: confirm student and initial Army chronology and a dated civilian job if applicable. Do not assign postwar coaching or assume a Waynesburg appointment without independent supporting records.",("army","kubachka-vet"),[
            result("avella-high","Avella High","Secondary school student","student","medium",C,
                   "Reported before later college athletics; exact school years unconfirmed","documented_prewar",
                   "A historical newspaper clipping records Joe Kubachka’s graduation from Avella High School.",
                   "Exact Army identity is supported, but the clipping is retrospective and its school dates are not specified. No college or employer is claimed.",
                   ("kubachka",),("kubachka-vet","army"),location=("Avella","Pennsylvania","United States")),
        ]),
        22:("Virginia J Kuch",423,"not_started",0,"high_confidence","documented_prewar_employer_found",["Virginia Josephine Kuch"],
            "The 1936 yearbook supplies Josephine, December 1942 and 1944 local reports connect the same woman to WAAC entry and then technical sergeant rank, and the obituary agrees on the initials and rank. This supports the graded index row. The separate filing with a protected field is not merged or assigned these claims.",
            "Box 423: compare both original folders and original enlistment/OSS duty orders; verify the work title or payroll and first OSS date. The later, undated Union Carbide career is not assigned as the earlier employer.",("kuch-1944","kuch-obit"),[
            result("linde","Linde Air Products Company, Newark","Civilian employee; role not stated","employment","high",C,
                   "Employment reported before October 1942 entry into the auxiliary; exact start and last payroll day not stated","documented_prewar",
                   "A December 1942 newspaper notice identifies Linde Air Products Company in Newark as Virginia Kuch’s employer before she entered the Women’s Army Auxiliary Corps.",
                   "The printed report directly connects the earlier company to the enlistment sequence. It does not state her job title or first OSS day. Preserve Linde rather than retroactively substituting Union Carbide.",
                   ("kuch-1942",),("linde-company","kuch-1944"),last=True,field="named",location=("Newark","New Jersey","United States")),
            result("cranford-high","Cranford High School","Secondary school student","student","high",A,
                   "Listed as a senior in the 1936 yearbook and identified as a graduate in 1942","documented_prewar",
                   "The 1936 yearbook lists Virginia Josephine Kuch, and the 1942 newspaper identifies her as a Cranford High School graduate.",
                   "This is school attendance, not a secretarial job at the school or proof of duties at Linde.",("yearbook","kuch-1942"),end="1936",location=("Cranford","New Jersey","United States")),
            result("waac","WAAC","Administrative specialist","military_assignment","medium",C,
                   "Auxiliary entry reported October 1942; administrative specialist by April 1943; relation to first OSS duty unverified","temporal_relation_uncertain",
                   "Local newspaper reports record Kuch’s October 1942 entry into the Women’s Army Auxiliary Corps and identify her as an administrative specialist in April 1943.",
                   "The early records give service within the auxiliary. They do not establish a precise transfer to or first reporting date for OSS.",
                   ("kuch-1942","kuch-1943"),("waac","kuch-1944"),start="1942-10"),
        ]),
        30:("Anthony S Kuharich",423,"not_started",0,"probable","needs_identity_review",[],
            "The archival alumni publication matches the uncommon initialized name with the class of 1935, and the later biographical account dates further study. One literal Army entrant agrees on S. but the unnumbered OSS filing lacks a second matching field. The sources do not establish a particular OSS appointment.",
            "Box 423: confirm the identity and earliest appointments. Obtain an original degree or thesis record and earlier federal or civilian work statement; later corrections work does not supply pre-OSS employment.",("army",),[
            result("nd","University of Notre Dame","University student","student","medium",B,
                   "Class of 1935 in university alumni records; further study reported in 1941","documented_prewar",
                   "Notre Dame’s alumni record identifies Anthony S. Kuharich with the class of 1935, and a later bio lists graduate study completed in 1941.",
                   "The 1935 attendance is well supported for the candidate. The OSS identity link remains qualified, and neither source indicates a university job.",
                   ("nd",),("kuharich-bio",),location=("Notre Dame","Indiana","United States")),
        ]),
    }
    return assemble(db,started,completed,docs,orgs,cases,prefix=P,page=260,
                    reviewer="Before OSS: reviewed 1942 employer clipping, earlier education, and Army transfer evidence")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("database","comparison"):
        p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(a.comparison.read_text()),a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
