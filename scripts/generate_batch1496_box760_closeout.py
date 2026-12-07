"""Recheck 35 Box 760 filings without treating Army card dates as work end dates."""

import argparse
from collections import Counter
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, PAGE, DATE, P = 760, 457, "2026-12-07", "b1496-box760-p457-"
OUT = ROOT / f"research/evidence-box760-closeout_batch-1496_{DATE}.json"
OLD = (
    "evidence-page457-fred-g-swafford-to-victor-h-swearingen-review_batch-933_2026-10-27.json",
    "evidence-page457-james-a-sweatte-to-frank-l-sweetser-review_batch-934_2026-10-27.json",
)
CF, CON, PROB = "conflicting_sources", "conflicting", "probable"
LAW = ("The Army West Point letterwinner register identifies Lawrence E. Swank in the June 1943 class. "
       "The NPS history and Singlaub interview link that graduate to Army engineers and later OSS recruitment. "
       "The academy was not his employer. The exact appointment and any earlier civilian workplace remain unknown.")
PAUL = ("The official NPS history distinguishes Paul A. Swank of Houston from Lawrence E. Swank. "
        "The memorial account corroborates his identity and Camp Claiborne training before OSS volunteering. "
        "The memorial's Army entry date does not establish the day he arrived at the camp; no civilian employer is named.")
SWED = ("The uncommon exact name appears in two prewar Pennsylvania amateur-radio callbooks and a "
        "Signal Corps officer-candidate graduation roster for December 19, 1942. A literal Army lead is not "
        "an independent official link to the unnumbered OSS filing. Radio licensing is not employment, "
        "and the roster does not establish the date or sequence of any later OSS appointment.")
HARVEY = ("The protected index field is also printed for Fred S Watson Jr. in Box 819; "
          "the number comparison does not identify the person with either filing. Do not merge or transfer a biography.")
JOSEPH = ("An exact, nonshared Army field supports the first printed Joseph M Sweeney on November 7, 1942 "
          "and records the historical Secretaries category. The second filing's comparison-only padded field misses. "
          "Do not transfer the first filing's civilian category or enlistment date to the second.")

# Indexed name, previous identity and status, new identity and status, finding, next action.
ROWS = {
    1: ("Fred G Swafford", U, ARCHIVE, U, ARCHIVE, "No corroborated earlier-work or military-role record for this unnumbered filing.", "Check original signature and prior-work statement."),
    2: ("John E Swain", U, ARCHIVE, U, ID, "Four literal Army leads; none can be tied to this filing by a second marker.", "Trace exact middle name, branch, and a dated workplace in original records."),
    3: ("Robert A Swain", U, ARCHIVE, U, ID, "The original short field is not equivalent to a verified merged-file identifier; three literal leads do not resolve identity.", "Verify the field type and independently identify the person before assigning a workplace."),
    4: ("George L Swan", U, ARCHIVE, U, ARCHIVE, "The printed L is distinct from the adjacent E filing. No independent ID or work history.", "Read the signed prior-work and appointment forms."),
    5: ("George E Swan", U, ARCHIVE, U, ID, "Three literal leads are insufficient for this unnumbered filing; the L filing is distinct.", "Find a full middle name, prior organization, and wartime date."),
    6: ("Fletcher B Swank", U, ARCHIVE, U, ARCHIVE, "No corroborated military or civilian work record; no connection inferred to neighboring Swank filings.", "Check prior-work declaration and exact signed name."),
    7: ("Lawrence E Swank", H, ARCHIVE, H, ARCHIVE, LAW, "Check the original engineer assignment, first OSS appointment and any earlier civilian work."),
    8: ("Paul A Swank", H, ARCHIVE, H, ARCHIVE, PAUL, "Check the signed camp arrival and transfer orders and any pre-Army work declaration."),
    9: ("William A Swank", H, OCC, H, OCC, "The exact August 1944 card records students, but neither the institution nor the end of study.", "Locate the named school and enrollment period; do not count as employment."),
    10: ("David E Swanson", U, ARCHIVE, U, ID, "Three literal Army leads do not establish this unnumbered identity.", "Compare full middle name, branch and another archival identity marker."),
    11: ("Helen C Swanson", U, ARCHIVE, U, ARCHIVE, "No corroborated pre-OSS institution or work history in the reviewed sources.", "Read dated work and appointment forms; do not infer rank."),
    12: ("John C Swanson", U, ARCHIVE, U, ID, "Four literal Army leads; the short printed field does not establish which is relevant.", "Verify the original protected field type and an independent identifier."),
    13: ("Joseph E Swanson", U, ARCHIVE, U, ID, "One literal Army hit is not independently linked to the filing.", "Check full name and directly documented employment or branch."),
    14: ("Raymond W Swanson", U, ARCHIVE, U, ID, "Five literal Army leads without a second link; no accepted employer.", "Match original signature and dated work or assignment."),
    15: ("Anthony I Swarowsky", CON, CF, CON, CF, "The exact protected-field card disagrees on name. A separate literal match is not enough to link the filing or its career.", "Compare the signed name, field type and branch; do not assign a conflicting occupation."),
    16: ("Harvey R Swarts", CON, CF, CON, CF, HARVEY, "Read both folders independently and compare signed identities and any corrected field."),
    17: ("Anthony P Swartz", U, ARCHIVE, U, ARCHIVE, "The lettered short field is not an accepted Army match; no linked early employer was found.", "Confirm branch and nature of the original field."),
    18: ("Jacobs R Swartz", U, ARCHIVE, U, ARCHIVE, "Preserve the printed Jacobs rather than normalizing it to Jacob without a signed source.", "Obtain the signed given name and work statement."),
    19: ("Robert C Swartz", U, ARCHIVE, U, ID, "Four literal Army leads do not resolve the older index's short field or name.", "Compare independent full names, dated assignments and original field type."),
    20: ("Thomas J Swartz", H, OCC, H, OCC, "Exact November 1942 card records a broad warehousing, handling and related category, not an establishment.", "Seek the named establishment and last civilian work date."),
    21: ("William E Swartzenburg", H, OCC, H, OCC, "Exact November 1942 reserve card records students; it dates reserve accession, not activation or school departure.", "Find the school, period of study and active-duty start."),
    22: ("John A Swayze", U, ARCHIVE, U, ID, "A literal Army lead is not equivalent to a match against the original short field.", "Check original field type, name and service documentation."),
    23: ("Victor H Swearingen", H, OCC, H, OCC, "Exact December 1942 card gives a broad driver category; vehicle, industry, and employer are unknown.", "Seek the named transport employer or independent work statement."),
    24: ("James A Sweatte", U, ARCHIVE, U, ARCHIVE, "No corroborated exact initialized identity or workplace.", "Confirm signed spelling and prior employer; do not silently substitute Sweat."),
    25: ("Bernard Swedloff", U, ARCHIVE, PROB, ID, SWED, "Compare Signal Corps graduation and the original OSS personnel file; obtain a dated work history."),
    26: ("Elizabeth Sweeka", U, ARCHIVE, U, ARCHIVE, "A later notice with the same surname does not establish the prewar occupation or the OSS identity.", "Use the original signed name, date and work history before linking variants."),
    27: ("Lois E Sweeley", U, ARCHIVE, U, ARCHIVE, "No corroborated exact-name workplace or earlier affiliation.", "Verify original surname, middle name, and appointment documents."),
    28: ("Barbara P Sweeney", U, ARCHIVE, U, ARCHIVE, "No independent identifiers supporting any named employer for this unnumbered filing.", "Obtain a dated signed employment declaration."),
    29: ("James S Sweeney", U, ARCHIVE, U, ID, "Six literal Army leads do not resolve identity.", "Find two independent corroborating markers before assigning a career."),
    30: ("Joseph M Sweeney", H, OCC, H, OCC, JOSEPH, "Check the original military posting and named civilian employer for this filing only."),
    31: ("Joseph M Sweeney", U, ARCHIVE, U, ID, JOSEPH, "Check the original field type and independent identity; keep the two filings separate."),
    32: ("Patrick J Sweeney", U, ARCHIVE, U, ID, "Fifteen literal Army candidates with no accepted independent match.", "Use signed name and two corroborating identity markers from the folder."),
    33: ("Rae Sweeney", U, ARCHIVE, U, ARCHIVE, "No established alternative spelling, relationship, or employer for this unnumbered filing.", "Verify exact given name and dated prior work."),
    34: ("Robert G Sweeney", U, ARCHIVE, U, ID, "Two literal leads; neither is independently tied to this filing.", "Compare complete name, military or civilian status, and a dated affiliation."),
    35: ("Ruth E Sweeney", U, ARCHIVE, U, ARCHIVE, "No corroborated employer or prior organization in the checked records.", "Request signed appointment and pre-OSS work statements."),
}
PIN = {
    9: ("name_agrees", "1944-08-16", "992", ENTRY),
    15: ("name_conflict", "1943-03-11", "118", ENTRY),
    20: ("name_agrees", "1942-11-02", "788", ENTRY),
    21: ("name_agrees", "1942-11-18", "992", RES),
    23: ("name_agrees", "1942-12-28", "736", ENTRY),
    30: ("name_agrees", "1942-11-07", "133", ENTRY),
}
PAD, SHARED = {8, 31}, {16}
HITS = {2:4, 3:3, 5:3, 8:1, 9:3, 10:3, 12:4, 13:1, 14:5, 15:1, 19:4, 20:1,
        21:1, 22:1, 23:1, 25:1, 29:6, 30:9, 31:9, 32:15, 34:2}
OCCS = {9:("william-a-swank",933),20:("thomas-j-swartz",933),21:("william-e-swartzenburg",933),
        23:("victor-h-swearingen",933),30:("joseph-m-sweeney-row30",934)}


def verify(db, archive):
    rows = db.execute("""
        SELECT s.source_row_number,s.display_name,coalesce(s.rank_raw,''),coalesce(s.notes_raw,''),
               s.archive_location,p.identity_status,s.source_record_id,p.person_id,
               s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.box_number=? AND s.source_page=? ORDER BY 1
    """, (BOX,PAGE)).fetchall()
    if len({x[7] for x in rows}) != 35 or [x[:6] for x in rows] != [
        (r,v[0],"","","230/86/41/06",v[1]) for r,v in ROWS.items()
    ]:
        raise ValueError("Box 760 index, distinct filing scope or prior identity changed.")
    pos = {x[6:8]:x[0] for x in rows}
    plans, info = plan(db,PAGE,PAGE,True)
    scoped = {pos[k]:v for k,v in info.items() if k in pos}
    if set(scoped) != set(PIN)|PAD|SHARED or any(
        v["shared_identifier"] != (r in SHARED) or
        (v["comparison_basis"] == "seven_digit_zero_padded_lead") != (r in PAD)
        for r,v in scoped.items()
    ):
        raise ValueError("Box 760 protected comparison plan changed.")
    selected = {k:[v for v in vals if (v.source_record_id,v.person_id) in pos] for k,vals in plans.items()}
    cards = _verified_scan(archive,{k:v for k,v in selected.items() if v},ARMY_BULK_SHA256)[0]
    actual = Counter((pos[c.source_record_id,c.person_id],c.alignment,historical_entry_date(c.entry_date_code),
                      c.occupation_code,c.card_layout) for c in cards)
    if actual != Counter((r,*v) for r,v in PIN.items()):
        raise ValueError("Box 760 pinned Army comparisons changed.")
    literal = {}
    for off in range(0,len(rows),24):
        literal.update(scan_name_leads_bounded(archive,{
            x[0]:NameProbe(tuple(_tokens(" ".join(filter(None,x[8:12])))),x[12],True) for x in rows[off:off+24]
        }))
    if any(v.saturated for v in literal.values()) or {r:len(v.leads) for r,v in literal.items() if v.leads} != HITS:
        raise ValueError("Box 760 literal lead counts changed.")
    other = db.execute("""
        SELECT s.display_name FROM source_records s WHERE source_page=492 AND source_row_number=26
        AND box_number=819 AND serial_number_normalized=(SELECT serial_number_normalized
        FROM source_records WHERE box_number=760 AND source_page=457 AND source_row_number=16)
    """).fetchall()
    if other != [("Fred S Watson Jr.",)]:
        raise ValueError("Recheck the conflicting shared field in Box 819.")


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old = [load_old(f) for f in OLD]
    idx,army,tech,codes = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=457",
             archival_identifier="RG 226, Entry A1-224, Box 760", locator="Printed p. 457, rows 1–35; checked visually."),
        dict(idx,key=P+"watson-index",stable_url=idx["stable_url"]+"#page=492",
             archival_identifier="RG 226, Entry A1-224, Box 819",locator="Printed p. 492, row 26; distinct Fred S Watson Jr. filing."),
        dict(army,key=P+"army",locator="Box 760 exact protected-field, padded comparison-only, and literal comparisons."),
        dict(tech,key=P+"tech",locator="PDF images 44–46; date format, civilian occupation and reserve-card layout."),
        dict(codes,key=P+"codes",locator="Civilian occupation codes 133, 736, 788 and 992; none is an employer field."),
    ]
    for k,oldkey in (("nps","nps-oss-europe-b933"),("singlaub","singlaub-interview-b933"),("memorial","awmo-paul-swank-b933")):
        docs.append(dict(prior_item(old,"sources",oldkey),key=P+k))
    docs += [
        source(P+"west-point","https://goarmywestpoint.com/documents/download/2015/7/22/2014_15_Men_s_Tennis_Guide.pdf#page=81",
               "Army West Point men's tennis media guide, 2014–15","Army West Point Athletics","Army West Point Athletics",
               "2015","PDF image 81, list of letterwinners; Swank, Lawrence E., June 1943.",B),
        source(P+"signal","https://www.armysignalocs.com/archived/ww2/42_12.html","World War II Signal OCS, class 12-1942",
               None,"Army Signal Corps OCS Association archive",None,
               "Heading gives December 19, 1942 graduation; list includes Bernard Swedloff under Pennsylvania.",B),
    ]
    for year,pg,printed in ((1936,53,29),(1940,58,56)):
        docs.append(source(P+f"radio-{year}",f"https://leehite.org/callbooks/Spring_{year}_Radio_Amateur_Callbook.pdf#page={pg}",
                           f"U.S. Amateur Call Book Magazine, spring {year}",None,"Radio Amateur Call Book Magazine; digital copy, Lee Hite",
                           str(year),f"Printed p. {printed}, PDF image {pg}; name in Pennsylvania listing; no home address reproduced.",C))
    orgs = [prior_item(old,"organizations",key) for key in ("us-army-existing-b933","usma-existing-b933","usace-existing-b933")]
    army_org = dict(orgs[0],key=P+"army-org")
    orgs.append(army_org)
    orgs.append(dict(key=P+"signal-school",canonical_name="U.S. Army Signal Corps Officer Candidate School",
                     historical_name="Army Signal Corps Officer Candidate School",organization_type="military training school",
                     sector="military",city="Fort Monmouth",state_or_region="New Jersey",country="United States",
                     normalization_notes="Fort Monmouth's wartime Signal Corps officer training; not a civilian workplace."))
    refs = {7:("nps","singlaub","west-point"),8:("nps","memorial"),16:("watson-index",),
            25:("signal","radio-1936","radio-1940"),30:("tech","codes"),31:("tech",)}
    cases = {}
    for r,(name,_,before,identity,status,note,follow) in ROWS.items():
        roles = []
        if r in OCCS:
            _,day,_,layout = PIN[r]
            reserve = layout == RES
            wording = "Army reserve accession; activation unknown" if reserve else "Army accession; first posting unknown"
            detail = ("The reserve card does not date activation." if reserve else
                      "The card does not date first posting or the end of civilian work.")
            roles.append(result("army-org","U.S. Army",wording,"military_assignment","medium",A,
                                "Army accession date recorded; precise relation to OSS not established",OPEN,
                                f"The Army {'reserve card' if reserve else 'accession card'} is dated {day}.",detail,
                                ("army","tech"),start=day))
        if r == 25:
            roles = [
                result("signal-school","Army Signal Corps OCS","Graduation roster entry (candidate)","military_assignment",
                       "medium",B,"Graduation roster dated December 19, 1942; no enrollment or OSS appointment date",OPEN,
                       "The December 19, 1942 roster lists Bernard Swedloff among Signal Corps Officer Candidate School graduates.",
                       SWED,("signal",),("radio-1936","radio-1940","army")),
                result(None,None,"Listed amateur radio licensee (candidate)","unknown","medium",C,
                       "Listed in spring 1936 and spring 1940; no continuous term established",EARLY,
                       "The two dated callbooks list Bernard Swedloff as an amateur radio licensee in Pennsylvania.",
                       SWED,("radio-1936","radio-1940"),("signal",)),
            ]
        cases[r] = (name,BOX,before,1,identity,status,None,note,"Box 760: "+follow,
                    ("army",*refs.get(r,()),*(("tech","codes") if r in OCCS else ())),roles)
    b = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=PAGE,access_date=DATE,
                 reviewer="Before OSS: Box 760 dated Army, military education and identity review")

    def amend(table,key,**values):
        b[table].append(dict(prior_item(old,table,key),**values))

    def cite(*support,context=()):
        return [dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context]

    for row in [*b["affiliations"],*b["claims"]]:
        if row["key"].startswith(P+"25-"):
            row.update(claim_confidence="low",publication_status="withheld_low_confidence")

    for r,(stem,batch) in OCCS.items():
        name,note = ROWS[r][0],ROWS[r][5]
        date = PIN[r][1]
        timing = f"{date} dates {'Army reserve accession' if r==21 else 'Army intake'}, not the end of civilian work or study."
        aff = prior_item(old,"affiliations",f"{stem}-occupation-b{batch}")
        amend("affiliations",aff["key"],end_date=None,pre_oss_temporal_basis=OPEN,
              relationship_type="student" if r in {9,21} else "unknown",employer_name_status=None,
              date_precision=timing,research_notes=timing)
        claim_key = f"occupation-{stem}{'' if r==30 else '-row'+str(r)}-b{batch}"
        amend("claims",claim_key,
              claim_text=f"The Army record for {name} records {aff['occupation']} as the civilian category; no institution or employer is named.",
              evidence_excerpt=None,evidence_paraphrase=note,temporal_assessment=timing,
              identity_match_assessment=note,match_notes=note,sources=cite("army","codes",context=("tech",)))
    amend("claims","identity-joseph-m-sweeney-row30-b934",
          claim_text="The first printed Joseph M Sweeney matches a nonshared Army accession card dated November 7, 1942.",
          evidence_excerpt=None,evidence_paraphrase=JOSEPH,identity_match_assessment=JOSEPH,
          match_notes=JOSEPH,temporal_assessment="Month-day-year field order; second printed filing not matched.",
          sources=cite("index","army","tech"))
    amend("claims","conflict-harvey-r-swarts-b933",evidence_excerpt=None,evidence_paraphrase=HARVEY,
          identity_match_assessment=HARVEY,match_notes=HARVEY,sources=cite("index","watson-index",context=("army",)))
    amend("affiliations","lawrence-e-swank-usma-b933",role_title="Cadet; June 1943 graduate",end_date="1943-06",
          date_precision="The institutional letterwinner register gives June 1943; enrollment date not established.",research_notes=LAW)
    amend("claims","other-lawrence-e-swank-usma-b933",
          claim_text="Lawrence E. Swank graduated from the United States Military Academy at West Point in June 1943.",
          evidence_excerpt=None,evidence_paraphrase=LAW,match_notes=LAW,identity_match_assessment=LAW,
          temporal_assessment="June 1943 West Point graduation; not employment or the exact OSS transfer date.",
          sources=cite("west-point","nps",context=("singlaub",)))
    amend("affiliations","paul-a-swank-us-army-b933",start_date=None,
          date_precision="End of training reported in August 1943; Army entry date does not date camp arrival.",research_notes=PAUL)
    amend("claims","immediate-paul-a-swank-us-army-b933",evidence_excerpt=None,evidence_paraphrase=PAUL,
          match_notes=PAUL,identity_match_assessment=PAUL,temporal_assessment="Camp training before volunteering for OSS; arrival at Camp Claiborne not dated.",
          sources=cite("memorial",context=("nps",)))
    for r,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,_,status,note,_ = ROWS[r]
        priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"] = "high" if r in {7,8,15,16,25,30,31} else priority
        a.update(query_text=f'"{name}": Box 760 p. 457/{r}; printed index, Army comparison, and cited case sources.',
                 query_variant_type="box760_documentary_review",rejection_reasons=note,
                 candidate_sources_rejected=int(status in {ID,CF} or r in PAD))
    EvidenceBundle.model_validate(b)
    return b


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("database","army-archive"):
        parser.add_argument("--"+field,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
