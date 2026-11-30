"""Two page 240 profiles, with the directory date disagreement represented explicitly."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1150-opening-"
OUT = ROOT / "research/evidence-page240-opening_batch-1150_2026-11-30.json"
KANT = "643826ac-4331-5a15-90c3-cc2953396d9c"
KAPP = "f4a70f4c-aa51-5da8-8794-274a312329b2"
MATCH = {
    KANT: ("Box 390 gives Christopher P. Kantianis, Lt.; the January 1945 OSS Athens roster gives the same full indexed name and the more specific naval grade Lt. (jg). "
           "The contemporary AHEPA notice gives the same initials, naval grade, Greece service and Springfield architectural practice. Both AIA entries identify the Springfield architect and Navy veteran."),
    KAPP: ("The index gives the distinctive full name Josef Kappius. The Friedrich-Ebert-Stiftung collection explicitly connects Josef and Jupp and describes the same September 1944 activity "
           "that the National Park Service and Jan Foitzik attribute to Kappius with OSS. The Landtag confirms the civilian biography and the Bochum connection."),
}
NEXT = {
    KANT: ("Pull Box 390 for the date of OSS assignment and pre-service employer declaration. Compare the Springfield Armory payroll or project records, Springfield city directories "
           "and the Florida architects' files to identify the last pre-Navy employer and resolve the 1940 versus 1946 disagreement."),
    KAPP: ("Pull Box 390 and consult collection 1/JKAC and the British or Australian internment records. Identify the pre-exile steel or bridge firm, clarify the dates of internment "
           "and establish the original date and status of his OSS recruitment."),
}


def build():
    def src(tag, *args, **extras):
        return dict(source(P + tag, *args), **extras)

    sources = [
        dict(official()[0], key=P + "index", archival_identifier="RG 226, Entry A1-224, Box 390",
             locator="Printed p. 240, rows 25 and 43: Christopher P. Kantianis and Josef Kappius"),
        src("athens", "https://www.elia.org.gr/userfiles/pdf_archieve/1945%201-1845%20OSS%20Base%2C%20OSS%20Agents%2C%20%5B7%20pgs%5D%20226-211%20WN22856%20%28Admin%29.pdf#page=3",
            "SI personnel in Greece as of 1 January 1945", "Office of Strategic Services",
            "National Archives RG 226, scan hosted by the Hellenic Literary and Historical Archive", "1945-01-01",
            "Personnel table, Christopher P. Kantianis, Lt. (jg)", A, archival_identifier="RG 226, Entry 211, WN 22856"),
        src("ahepa", "https://ahepahistory.org/AHEPA-Magazines/1945-Ahepa-Magazines-Opt.pdf",
            "A Charming Couple", None, "AHEPA Magazine; AHEPA History digital archive", "1945",
            "Springfield, Mass., notice identifying Lt. (jg) C. P. Kantianis; civilian practice and Navy entry", C),
        src("aia56", "https://content.aia.org/sites/default/files/2018-09/Bowker_1956_K.pdf",
            "American Architects Directory, 1956: Christopher P(eter) Kantianis", "George S. Koyl, editor",
            "R. R. Bowker and American Institute of Architects; AIA digital archive", "1956",
            "K section, Kantianis entry: career history, Education and Government Service", B),
        src("aia62", "https://content.aia.org/sites/default/files/2018-09/Bowker_1962_K.pdf",
            "American Architects Directory, 1962: Christopher P. Kantianis", "George S. Koyl, editor",
            "R. R. Bowker and American Institute of Architects; AIA digital archive", "1962",
            "K section, Kantianis entry: previous architectural positions and Government Service", B),
        src("aia-authority", "https://aiahistoricaldirectory.atlassian.net/wiki/spaces/AHDAA/pages/35779524/ahd1023035",
            "Christopher Peter Kantianis", "American Institute of Architects", "AIA Historical Directory of American Architects",
            None, "Authority entry ahd1023035 and links to the three directory editions", B),
        src("coral-gables", "https://coralgables.legistar.com/View.ashx?GUID=75266204-DFAC-4035-ABAA-E35E72E4D28C&ID=13559653&M=F",
            "Local historic designation staff report: 739 Aledo Avenue", "Historic Preservation Division",
            "City of Coral Gables", "2024-11-20", "LHD 2023-12, p. 18; partnership chronology", A),
        src("fes", "https://collections.fes.de/archivgut/content/titleinfo/2192233",
            "Kappius, Josef (Jupp)", "Archiv der sozialen Demokratie", "Friedrich-Ebert-Stiftung",
            None, "Finding-aid scope note (Enthält), early work and exile", B, archival_identifier="AdsD, 1/JKAC"),
        src("landtag", "https://www.landtag.nrw.de/home/der-landtag/abgeordnete-und--fraktionen/die-abgeordneten/ehemalige-abgeordnete/abgeordnetendetail.html?k=00525",
            "Abgeordnetenprofil Josef Kappius", "Landtag Nordrhein-Westfalen", "Landtag Nordrhein-Westfalen",
            None, "Member 00525, Biografie; occupations, union membership and emigration", A),
        src("nps", "https://home.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm",
            "OSS in Action: The Mediterranean and European Theaters", "John Whiteclay Chambers II",
            "National Park Service", None, "September 1944 reference to Jupp Kappius; OSS identity only", B),
        src("foitzik", "https://www.gdw-berlin.de/IWK/1980er/1988_03.pdf",
            "Jan Foitzik, article on the German resistance in IWK 3/1988", "Jan Foitzik",
            "Internationale wissenschaftliche Korrespondenz; German Resistance Memorial Center digital archive",
            "1988", "Printed p. 332, Kappius and the 1944 group of ISK members", C),
    ]
    orgs = []
    def org(tag, name, kind, sector, **extras):
        orgs.append(dict(key=P + tag, canonical_name=name, historical_name=name, organization_type=kind, sector=sector, **extras))

    for tag, name, city, state in (
        ("thompson", "Stewart W. Thompson", "New York City", "New York"),
        ("gitberg", "Max Gitberg", "Springfield", "Massachusetts"),
        ("carlson", "E. F. Carlson", "Springfield", "Massachusetts"),
    ):
        org(tag, name, "architectural practice", "engineering_science_and_technology", city=city,
            state_or_region=state, country="United States",
            normalization_notes="Contemporary practice name preserved as reported in the directory, not a later successor.")
    org("armory", "Springfield Armory", "federal armory", "federal_government", city="Springfield",
        state_or_region="Massachusetts", country="United States",
        normalization_notes="The directory does not distinguish armory employment from project work at the armory. Not equated with a modern company.")
    org("steward", "Steward & Skinner", "architectural practice", "engineering_science_and_technology",
        city="Miami", state_or_region="Florida", country="United States",
        normalization_notes="The preservation report dates the formal partnership to 1944; the 1956 directory's earlier description may use the name retrospectively.")
    org("navy", "United States Navy", "military service", "military", country="United States",
        organization_id="3960fa8e-a551-56cf-8305-b2b9e4961b9d", aliases=["U.S. Navy", "Navy"],
        normalization_notes="Existing canonical organization reused; the source wording Navy is preserved on the affiliation.")
    org("syracuse", "Syracuse University", "university", "academia_and_research", country="United States",
        organization_id="44ad1d60-f018-55b6-ab2f-82c092e1013b", city="Syracuse", state_or_region="New York",
        normalization_notes="Historical institution name preserved; the relationship is student, not employment.")
    orgs.append(dict(key=P + "isk", canonical_name="Internationaler Sozialistischer Kampfbund",
                     historical_name="Internationaler Sozialistischer Kampfbund (ISK)", organization_type="anti-Nazi socialist organization",
                     sector="labor_nonprofit_and_religion", aliases=["International Socialist Combat League", "ISK"],
                     country="Germany and France", organization_id="db5f3f5a-433e-521d-8a79-0d9191b425a7",
                     normalization_notes="The German historical name is canonical. Pfister's active support is modeled as volunteer affiliation because compensation is not documented."))
    org("dmv", "Deutscher Metallarbeiter-Verband", "trade union", "labor_nonprofit_and_religion",
        aliases=["Deutscher Metallarbeiterverband", "DMV"], country="Germany")

    affiliations, claims = [], []
    def record(person, tag, org_tag, wording, kind, role, start, end, precision, statement, basis,
               support, context=(), contradict=(), confidence="high", quality=B, claim_type="other_pre_oss_affiliation"):
        status = {"high": "published", "medium": "publish_qualified", "conflicting": "conflicting"}[confidence]
        key = P + tag
        affiliations.append(dict(key=key, person_id=person, organization_key=P + org_tag if org_tag else None,
                                 organization_name_as_found=wording, role_title=role, relationship_type=kind,
                                 employer_name_status="named" if kind == "employment" else None,
                                 occupation=role if kind in {"employment", "unknown"} else None,
                                 start_date=start, end_date=end, date_precision=precision,
                                 pre_oss_temporal_basis="temporal_relation_uncertain" if confidence == "conflicting" else "documented_prewar",
                                 identity_confidence="high_confidence", claim_confidence=confidence, source_quality=quality,
                                 publication_status=status, research_notes=basis))
        citations = [
            dict(source_key=P + item, support_type=relation)
            for relation, items in (("supports", support), ("context_only", context), ("contradicts", contradict))
            for item in items
        ]
        claims.append(dict(key=key + "-claim", person_id=person, affiliation_key=key, claim_type=claim_type,
                           claim_text=statement, evidence_paraphrase=statement, identity_match_assessment=MATCH[person],
                           temporal_assessment=basis, match_notes=MATCH[person], claim_confidence=confidence,
                           source_quality=quality, publication_status=status, sources=citations))

    for tag, wording, role, start, end, city, supports in (
        ("thompson", "Stewart W. Thompson", "Architectural draftsman", "1937", None, "New York",
         ("aia56", "aia62")),
        ("gitberg", "Max Gitberg, architect", "Architectural draftsman", "1938", None, "Springfield, Massachusetts",
         ("aia62",)),
        ("carlson", "E. F. Carlson, architects", "Architectural draftsman and designer", "1939", "1940",
         "Springfield, Massachusetts", ("aia62",)),
    ):
        record(KANT, tag, tag, wording, "employment", role, start, end,
               "Directory years only; full employment dates unknown",
               f"The architectural directory records Christopher P. Kantianis as {role.lower()} with {wording} in {city}, {start + ('–' + end if end else '')}.",
               "The directory's individual entry identifies the employer and work prior to documented Navy entry in 1942. Neither the last civilian employer nor the OSS transfer date is established.",
               supports, ("ahepa", "athens"))
    record(KANT, "armory", "armory", "Springfield Armory", "professional_affiliation", "Architectural work (relationship not specified)",
           "1938", "1942", "Directory's grouped year range; project dates and paymaster unverified",
           "The 1956 directory lists Springfield Armory beside several earlier architectural engagements.",
           "The compressed entry does not specify whether the armory was a direct employer, a client or a work site. The 1962 edition does not repeat the armory reference.",
           ("aia56",), ("aia62", "ahepa"), confidence="medium")
    record(KANT, "steward", "steward", "Steward & Skinner, Miami", "employment", "Architectural designer (date disputed)",
           None, None, "1956 directory: 1940; 1962 directory: 1946; municipal account dates formal partnership to 1944",
           "The 1956 and 1962 editions disagree on whether Kantianis's Miami work with Steward and Skinner occurred before or after OSS.",
           "The city documents joint work before the 1944 formal partnership, but does not date Kantianis's own role. Neither date is preferred, and the disputed firm does not count as a verified pre-OSS employer.",
           ("aia56",), ("coral-gables",), ("aia62",), confidence="conflicting")
    record(KANT, "navy", "navy", "U.S. Naval Reserve", "military_assignment", "Naval officer (later documented as lieutenant junior grade)",
           "1942", None, "Navy entry year only; 1945 roster records grade; OSS assignment date unknown",
           "Kantianis entered the Navy in 1942; by January 1, 1945 the OSS Athens roster listed him as a naval lieutenant junior grade.",
           "The AHEPA notice and both directories date his Navy entry to 1942. The contemporary roster shows his grade while in OSS, not his entry rank or the date or terms of the assignment.",
           ("ahepa", "aia56", "aia62", "athens"), quality=A)
    record(KANT, "syracuse", "syracuse", "Syracuse University", "student", "Architecture student",
           None, "1937", "Undergraduate degree year only; graduate dates differ across the directory editions",
           "Kantianis studied architecture at Syracuse University and received his undergraduate architecture degree in 1937.",
           "The contemporary magazine and both directory editions agree on the 1937 undergraduate degree. The fellowship and conflicting graduate degree dates do not establish employment or an additional dated claim.",
           ("ahepa", "aia56", "aia62"))
    record(KAPP, "trade", None, None, "unknown", "Draftsman and structural designer in steel construction and bridge-building",
           None, None, "Early career before emigration in 1937; exact dates unknown",
           "Kappius worked as a draftsman and designer in steel building and bridge construction before exile.",
           "His Landtag biography and the archival finding aid describe this trade after training in Bochum and before emigration. Neither names a firm, specifies job dates or establishes his last paid work.",
           ("landtag", "fes"), ("nps",), quality=A, claim_type="occupation")
    record(KAPP, "isk", "isk", "Internationaler Sozialistischer Kampfbund", "professional_affiliation", "Youth education and trade-union organizer",
           None, None, "Work connected to ISK from 1933 in finding aid; Landtag lists ISK in 1936",
           "Before OSS, Kappius took part in youth education and labor organizing connected to the Internationaler Sozialistischer Kampfbund.",
           "The FES finding aid dates ISK-led work from 1933; the Landtag lists the ISK in 1936. The records do not establish a precise membership date or wages.",
           ("fes", "landtag", "foitzik"), ("nps",))
    record(KAPP, "dmv", "dmv", "Deutscher Metallarbeiter-Verband", "professional_affiliation", "Trade union member",
           "1925", None, "Membership recorded from 1925; end date unknown",
           "Kappius belonged to the German Metalworkers' Union from 1925.",
           "The Landtag and FES sources both give the membership year. This is union membership, not a job with the union.",
           ("landtag", "fes"), quality=A)

    meta = {
        KANT: (["Christopher P. Kantianis", "Christopher Peter Kantianis"], "documented_prewar_employer_found",
               "Christopher P. Kantianis; Box 390; RG 226 Athens roster; AHEPA 1945; AIA editions 1956 and 1962; Florida partnership chronology.",
               "The Miami directory dates conflict. Springfield Armory payroll is unproven, and the postwar practice and a recent namesake's obituary are not attributed as prewar employment.",
               8),
        KAPP: (["Josef Kappius", "Jupp Kappius"], "occupation_only_found",
               "Josef Kappius, Jupp Kappius; Box 390, Landtag, Friedrich-Ebert-Stiftung, NPS and German Resistance Memorial Center; prewar trade and employer.",
               "Political and union affiliations do not prove wages. The postwar SPD position is out of scope; the exact pre-recruitment internment chronology is not established and an occupational lead without an employer is not a named job.",
               5),
    }
    updates, attempts = [], []
    for person, (aliases, status, query, rejection, count) in meta.items():
        tag = "kantianis" if person == KANT else "kappius"
        updates.append(dict(person_id=person, identity_status="high_confidence", identity_evidence=MATCH[person],
                            name_variants=aliases, research_status=status, manual_review_required=True,
                            archival_review_priority="high", next_action=NEXT[person]))
        attempts.append(dict(key=P + tag + "-first-review", person_id=person, source_adapter="manual_primary_source_review",
                             attempt_number=1, started_at=DATE + "T10:20:00-05:00", completed_at=DATE + "T10:34:00-05:00",
                             query_text=query, query_variant_type="exact_name_cross_repository_early_career",
                             outcome="source_reviewed", sources_reviewed=count, rejection_reasons=rejection,
                             research_notes=MATCH[person] + " " + rejection, next_action=NEXT[person],
                             research_agent_version=P + "v1"))
    return dict(bundle_version=P + "v1", reviewer="Before OSS archival reviewer",
                sources=[dict(s, access_date=DATE) for s in sources], organizations=orgs, affiliations=affiliations,
                claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
