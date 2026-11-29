"""Page 194 opening: a generations check and an item-level archival lead."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE
from scripts.generate_batch1097_page187_opening import C

P = "b1104-opening-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page194-opening_batch-1104_2026-11-29.json"
HERMAN = "5948b5ee-32fe-5343-94d2-2c86c0488279"
HARI = "fd490239-08f8-5018-8325-2473d9875759"
HERMAN_PUBLIC = (
    "The index separately lists Herman H. Harjes, marked Civilian, and Henry Herman Harjes in the same box. "
    "An older exact-name candidate died before OSS existed. The younger candidate is not yet linked to both filings."
)
HERMAN_NOTE = (
    "A wartime memoir and the Federal Reserve Bank's Strong Papers finding aid use Herman H. Harjes for the "
    "older international banker, whose death in 1926 is independently documented. The later auction account of "
    "Henry Herman Harjes Jr. reports an OSS connection and Paris banking but does not distinguish the two OSS filings. "
    "Reject the older biography as the service of this civilian; keep both personnel rows and possible duplicate group."
)
HARI_PUBLIC = (
    "The exact distinctive full name in the personnel index agrees with Rust's account of wartime OSS work in "
    "Southeast Asia. The author cites a July 1944 field-station record, but this review has not examined the original."
)
HARI_TIME = (
    "The cited record is dated July 26, 1944. The book does not give a first-duty date, civilian employer, or prior "
    "military posting for Harjono. A neighboring historical subject's recruitment history cannot be applied to him."
)


def build():
    index = dict(official()[0], key=P + "index", access_date=DATE, locator="PDF p. 193 row 46 and p. 194 rows 1–2",
                 archival_identifier="RG 226, Entry A1-224, Box 313")

    def src(key, url, title, creator, repo, date, locator, quality, **extra):
        return dict(source(P + key, url, title, creator, repo, date, locator, quality), access_date=DATE, **extra)

    sources = [index,
        src("strong", "https://fraser.stlouisfed.org/archival-collection/papers-benjamin-strong-jr-1160/a-guide-strong-papers-1911-1929-531189/fulltext",
            "A Guide to the Strong Papers, 1911–1929", "Federal Reserve Bank of New York", "FRASER, Federal Reserve Bank of St. Louis",
            None, "Group 1122.1; Herman H. Harjes correspondence and account of firm renaming after his death", A),
        src("dawes", "https://upload.wikimedia.org/wikipedia/commons/6/60/A_journal_of_the_great_war_%28IA_journalofgreatwa01daweiala%29.pdf",
            "A Journal of the Great War, volume I", "Charles G. Dawes", "Contemporary memoir, Internet Archive scan", "1921",
            "Tribute to Lt. Col. Herman H. Harjes in the American Expeditionary Forces; First World War only", C),
        src("trade", "https://fraser.stlouisfed.org/title/commercial-financial-chronicle-1339/january-1-1927-516950/fulltext",
            "Commercial and Financial Chronicle, January 1, 1927", "Commercial and Financial Chronicle", "FRASER, Federal Reserve Bank of St. Louis",
            "1927-01-01", "Paris banking house renamed effective January 1, 1927 following death of elder partner", C),
        src("bonhams", "https://electronicsandbooks.com/edt/manual/Art/Magazine/Bonhams%20Magazine%20UK/2016%2046%20B-21305-0-2%20201603.pdf",
            "Bonhams Magazine, issue 46", "Bonhams Magazine", "Bonhams, digitized magazine copy", "2016",
            "Printed p. 20; retrospective account of younger namesake; distinct from the elder banker's contemporary records",
            "D_correlative_or_secondary"),
        src("rust", "https://beforethequagmire.com/Before_the_Quagmire_by_William_J._Rust/About_the_Author_files/Rust_Indonesia.042322.pdf",
            "The Mask of Neutrality: The United States and Decolonization in Indonesia, 1942–1950",
            "William J. Rust", "Author's 2022 edition", "2022",
            "Printed p. 51 and note 30, Nyland to Ripley, July 26, 1944, RG 226, Entry A1-154, Box 156; predecessor not documented", C),
        src("nara", "https://www.archives.gov/research/military/ww2/oss/series.html",
            "OSS record series list", "National Archives", "National Archives", None,
            "Field Station Files, 1943–45; series-level link only (not a review of the letter)", A,
            archival_identifier="NAID 595084, RG 226, Entry A1-154"),
        src("dutch", "https://nationaalarchief.nl/onderzoeken/archief/2.10.62/beschrijving/access_and_use",
            "Inventaris van het archief van de Marine en Leger Inlichtingendienst, NEFIS, en CMI", "Nationaal Archief",
            "Nationaal Archief, Netherlands", None, "Inventory 2.10.62; collection comparator, no individual confirmation", A),
    ]

    def ref(key, relation="context_only", locus=None):
        return dict(source_key=P + key, support_type=relation, locator_override=locus)

    def claim(pid, key, title, proof, identity, time, quality, confidence, visibility, refs):
        return dict(person_id=pid, key=P + key, claim_type="identity", claim_text=title, evidence_paraphrase=proof,
                    identity_match_assessment=identity, match_notes=identity, temporal_assessment=time,
                    source_quality=quality, claim_confidence=confidence, publication_status=visibility, sources=refs)

    claims = [
        claim(HERMAN, "harjes-identity", "The older banker does not explain the indexed civilian's wartime service.",
              HERMAN_NOTE, HERMAN_PUBLIC, "The exact-name elder died in 1926. No date ties the younger candidate to this particular row.",
              A, "low", "withheld_low_confidence",
              [ref("index"), ref("strong", "contradicts"), ref("dawes"), ref("trade", "contradicts"), ref("bonhams")]),
        claim(HARI, "harjono-identity", "An archival history reports Hari Harjono in the wartime OSS Southeast Asia records; no preceding role has been verified.",
              "Rust gives Harjono's exact name in the wartime OSS context and cites a July 1944 field-station letter under an identified archival entry and box.",
              HARI_PUBLIC, HARI_TIME, C, "medium", "publish_qualified",
              [ref("index", locus="PDF p. 194 row 2, Box 313"), ref("rust", "supports"), ref("nara")]),
    ]
    records = [
        (HERMAN, 1, "Herman H. Harjes", "ambiguous", "needs_identity_review", HERMAN_PUBLIC, HERMAN_NOTE,
         "Read both Box 313 folders separately for dates, identifiers and relationship; do not transfer the older namesake's bank.", 5, 1,
         "Herman H. and Henry Herman Harjes, Junior, WWI/WWII, Federal Reserve archive, period trade press, bank and OSS discovery"),
        (HARI, 2, "Hari Harjono", "probable", "requires_archival_review", HARI_PUBLIC,
         HARI_TIME + " An authenticated item-level public scan was not located; relevant NEFIS collection locating aid retained only as a lead.",
         "Read Entry A1-224, Box 313, and Entry A1-154, Box 156 (Nyland to Ripley, July 26, 1944) for entry and prior-role evidence. Compare Dutch wartime records only after identifying his unit.", 4, 0,
         "Harjono/Hardjono, wartime OSS, Ceylon, Dutch military recruitment, NARA series plus Nationaal Archief records; compare original item leads in Rust"),
    ]
    people, attempts = [], []
    for person, row, name, identity, status, match, finding, next_action, reviewed, rejected, inquiry in records:
        people.append(dict(person_id=person, identity_status=identity, identity_evidence=match, research_status=status,
                           manual_review_required=True, archival_review_priority="high", next_action=next_action))
        attempts.append(dict(person_id=person, key=P + f"attempt-{row}", source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 194/{row}, Box 313: "{name}". {inquiry}.',
                             query_variant_type="page194_exact_name_and_archival_item_comparison", attempt_number=1,
                             started_at=DATE + "T14:21:00-05:00", completed_at=DATE + "T14:25:00-05:00",
                             outcome="source_reviewed", sources_reviewed=reviewed, candidate_sources_rejected=rejected,
                             rejection_reasons=finding if rejected else None,
                             research_notes=finding, next_action=next_action, research_agent_version=VERSION))
    return dict(bundle_version=VERSION, reviewer="Before OSS page 194 archival reviewer", sources=sources,
                claims=claims, person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
