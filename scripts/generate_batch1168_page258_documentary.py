"""Review page 258 witnesses to military service and schooling without converting study to employment."""

from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1168-p258-close-"


def documentary(db, started, completed):
    idx, army, *_ = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=258",
             archival_identifier="RG 226, Entry A1-224, Boxes 418–420", locator="Printed index p. 258; protected fields withheld"),
        dict(army, key=P+"army", locator="Pinned literal-name and bounded field comparisons; all identifiers withheld"),
        source(P+"kranstover", "https://www.legacy.com/funeral-homes/obituaries/name/name-name-obituary?pid=180220524&v=batesville&view=guestbook",
               "Richard Frederick Kranstover obituary", None, "Feerick Funeral Home via Legacy.com", "2016",
               "First biography paragraph: school, Army entry, selection for OSS, and duty in Burma", C),
        dict(source(P+"adst", "https://adst.org/OH%20TOCs/Kranstover.Peter.pdf#page=8",
                    "Oral history interview with Peter Kranstover", "Peter Kranstover", "Association for Diplomatic Studies and Training", None,
                    "Image 8, printed p. 8; family recollection of college, Army entry, and Burma posting", B),
             archival_identifier="ADST Foreign Affairs Oral History Project, Kranstover interview"),
        dict(source(P+"sentinel", "https://www.idaillinois.org/digital/api/collection/p16614coll14/id/50315/download",
                    "The Sentinel, volume 136, number 5", None, "The Sentinel via Illinois Digital Archives", "1944-11-02",
                    "Printed p. 16; notice naming Benjamin A. Krasniansky, two prior schools and wartime station", C),
             archival_identifier="Illinois Digital Archives, p16614coll14, item 50315"),
    ]
    orgs = [dict(supplied_organization(db, key, org_id, name), key=P+key) for key,org_id,name in (
        ("army", "28a26f92-78af-5a1a-9c09-a843eb5975b4", "United States Army"),
        ("illinois", "43e2ed32-130f-5604-9973-b99d09d4c8be", "University of Illinois"),
        ("princeton", "ad6bb38c-850a-50e4-b092-d33163c93875", "Princeton University"),
    )]
    orgs.append(dict(key=P+"whitefish", canonical_name="Whitefish Bay High School", historical_name="Whitefish Bay High School",
                     organization_type="secondary school", sector="academia_and_research", city="Whitefish Bay",
                     state_or_region="Wisconsin", country="United States", normalization_notes="Named in Kranstover's obituary; relation is student, not employment."))
    cases = {
        23: ("Richard F Kranstover",419,"not_started",0,"high_confidence","completed",["Richard Frederick Kranstover"],
             "The obituary gives the complete uncommon name and explicitly confirms Army entry and OSS service in Burma. The ADST interview gives the same person and wartime pathway independently of the name in the index. The bounded Army field comparison returned no hit and is not used as a corroborating match.",
             "Box 419: recover orders for initial Army posting and OSS transfer, confirm dates and any paid civilian work. Do not project a postwar employer or degree backward.",
             ("army",), [
            result("army","Army","Soldier; initial unit not verified","military_assignment","high",C,
                   "Wartime after secondary school and before OSS selection; no exact date", "strongly_date_bounded",
                   "Kranstover entered the U.S. Army and was selected for OSS during the war.",
                   "The obituary places selection after Army entry. The oral history corroborates sequence but qualifies its remembered year. Neither source names the preceding unit or effective transfer date.",
                   ("kranstover",),("adst",),immediate=True),
            result("whitefish","Whitefish Bay High School","Secondary school student","student","high",C,
                   "Graduated before Army entry, exact year not stated", "documented_prewar",
                   "Kranstover graduated from Whitefish Bay High School before his wartime Army service.",
                   "The obituary establishes school attendance and graduation in the earlier biography, not an employment relationship.",
                   ("kranstover",),location=("Whitefish Bay","Wisconsin","United States")),
        ]),
        28: ("Benjamin A Krasniansky",419,"not_started",0,"probable","needs_identity_review",[],
             "The contemporary notice agrees on the distinctive exact name and describes an Army private stationed in Washington. The index does not give a grade, and the official pinned field and literal-name searches yielded no Army hit. A dated OSS appointment or separate service document has not bridged the records.",
             "Box 419: compare the signed application with school records; identify the University of Illinois campus, attendance dates, Army unit and initial OSS date.",
             ("army",), [
            result("illinois","University of Illinois","University student","student","medium",C,
                   "Attended by November 1944; campus and term dates not given", "temporal_relation_uncertain",
                   "A 1944 notice reports that a Benjamin A. Krasniansky attended the University of Illinois.",
                   "Earlier attendance is described, but first OSS service, campus and degree are not established. This is a tentative school match, not an employer.",
                   ("sentinel",)),
            result("princeton","Princeton University","University student","student","medium",C,
                   "Attended by November 1944; term dates not given", "temporal_relation_uncertain",
                   "A 1944 notice reports that a Benjamin A. Krasniansky attended Princeton University.",
                   "The notice names prior attendance, not an exact term, degree or sequence before an OSS appointment. This is not employment.",
                   ("sentinel",),location=("Princeton","New Jersey","United States")),
        ]),
    }
    return assemble(db, started, completed, docs, orgs, cases, prefix=P, page=258,
                    reviewer="Before OSS: Army transition, wartime press and archival referrals")
