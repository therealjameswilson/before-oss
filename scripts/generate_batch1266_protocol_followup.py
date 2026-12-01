"""Review specific identity and chronology failures surfaced by the negative-disposition audit."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import re
import sqlite3
import subprocess

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1166_page256_documentary import assemble

DATE = "2026-12-01"
OLD = "no_reliable_result_after_protocol"
ARCHIVAL = "requires_archival_review"
CONFLICT = "conflicting_sources"
OUT = ROOT / f"research/evidence-protocol-followup_batch-1266_{DATE}.json"
GPO = "https://www.govinfo.gov/content/pkg/GPO-CRECB-1949-pt1/pdf/GPO-CRECB-1949-pt1-7-1.pdf#page=67"
NPS = "https://www.nps.gov/articles/oss-in-action-the-pacific-and-the-far-east.htm"
POST = "https://www.washingtonpost.com/archive/local/2005/10/01/francis-byron-mills-army-colo/dcfc95fa-c7be-40e1-ac27-0db0fe87f0c5/"
BORCHERT = "https://ruebelfuneralhome.com/obits/preview.php?id=238&p=497&search="
MORRISEY = "https://ballstonspacemetery.org/glossary/m/"


def officer_reference_mismatch(body, indexed):
    pattern = r"Lt\. Col\. Francis Byron Mills,\s*([O0]-?\d{4,7})"
    matches = re.findall(pattern, body)
    digits = lambda value: re.sub(r"\D", "", value or "").lstrip("0")
    return "CONGRESSIONAL RECORD-SENATE" in body and len(matches) == 1 and bool(
        digits(indexed) and digits(indexed) != digits(matches[0])
    )


def congress_disagrees(db, official_pdf):
    """Compare identifiers only in memory; the mismatch itself is the public fact."""
    body = subprocess.run(
        ["pdftotext", "-f", "67", "-l", "67", "-layout", str(official_pdf), "-"],
        check=True, capture_output=True, text=True,
    ).stdout
    indexed, = db.execute("""
        SELECT serial_number_raw FROM source_records
        WHERE source_page=322 AND source_row_number=45
    """).fetchone()
    return officer_reference_mismatch(body, indexed)


def build(db, congress_pdf, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Follow-up completion cannot precede the start.")
    if not congress_disagrees(db, congress_pdf):
        raise ValueError("Reinspect the Congressional and index fields before recording a conflict.")
    # Reuse the previously accepted exact-field match, not a same-name search return.
    result, = db.execute("""
        SELECT json_extract(m.evidence_json, '$.army_entry_date_code'),
               json_extract(m.evidence_json, '$.private_identifier_agreement'),
               json_extract(m.evidence_json, '$.identifier_shared_by_multiple_index_people'),
               json_extract(m.evidence_json, '$.name_alignment')
        FROM candidate_matches m JOIN person_entities p USING(person_id)
        JOIN person_source_links l USING(person_id)
        JOIN source_records s USING(source_record_id)
        WHERE s.source_page=330 AND s.source_row_number=37
          AND m.candidate_type='identity' AND m.match_assessment='accepted'
          AND json_extract(m.evidence_json, '$.source_record_id')=s.source_record_id
    """).fetchall()
    if tuple(result) != ("280146", 1, 0, "name_agrees"):
        raise ValueError("Reinspect the accepted Army identity and January 1946 entry.")

    idx, army, tech, _ = official()
    parts = []

    def add(page, row, box, case, docs, query, rejection, checked, rejected_count):
        prefix = f"b1266-p{page}-review-"
        docs = [dict(idx, key=prefix+"index", stable_url=idx["stable_url"]+f"#page={page}",
                     archival_identifier=f"RG 226, Entry A1-224, Box {box}",
                     locator=f"Printed page {page}, body row {row}; protected fields withheld"),
                *[dict(d, key=prefix+d["key"]) for d in docs]]
        b = assemble(db, started, completed, docs, [], {row: case},
                     prefix=prefix, page=page, reviewer="Before OSS: negative-disposition follow-up")
        attempt, = b["research_attempts"]
        update, = b["person_updates"]
        attempt.update(query_text=query, rejection_reasons=rejection, research_notes=checked,
                       candidate_sources_rejected=rejected_count, query_variant_type="protocol_identity_temporal_followup")
        update["archival_review_priority"] = "critical" if update["research_status"] == CONFLICT else "high"
        for d in b["sources"]:
            d["access_date"] = DATE
        parts.append(b)
        return b, prefix

    borchert_match = (
        "Box 69 indexes Captain Martin P. Borchert. The obituary of an Arkansas wartime pilot spells the full name Martin John Borchert "
        "and describes a distinct aviation career without an OSS bridge. The different middle name is not corrected from a similar name."
    )
    add(44, 34, 69, (
        "Martin P Borchert", 69, OLD, 1, "unresolved", ARCHIVAL, None, borchert_match,
        "Box 69: use the signed middle name, branch and assignment orders to obtain independent pre-service evidence. Do not apply the Arkansas pilot's employment history.",
        ("funeral",), []), [
        source("funeral", BORCHERT, "Martin John Borchert", None, "Ruebel Funeral Home", "2007",
               "Opening biography and work chronology; different middle name and Army Air Forces career", C),
    ], "Martin P. Borchert / Borchert, Martin P. / Martin Borchert: OSS, wartime captain, earlier occupation, and exact namesake biography.",
       "Reject Martin John Borchert's Acme Brick employment for the indexed Martin P.; different middle name and no assignment or unique-field bridge.",
       f"Compared the original index context and opened the full obituary ({BORCHERT}); its Acme chronology concerns Martin John only. This case now needs the original Box 69 dossier.", 1)

    mills_match = (
        "The National Park Service names Major Francis Byron Mills as an OSS field artillery officer. A later official Senate entry "
        "for Francis Byron Mills prints a different service reference from the indexed row; the values were compared without publishing them. "
        "Different records, a recording error, or a changed reference cannot be distinguished without the original dossier."
    )
    mills, prefix = add(322, 45, 527, (
        "Francis B Mills", 527, OLD, 3, "conflicting", CONFLICT, None, mills_match,
        "Box 527: compare the original signed jacket with the Army appointment or transfer orders. Establish whether both official references were used for the same person before assigning the candidate's Reserve, Army or education history.",
        ("nps", "gpo", "post"), []), [
        source("nps", NPS, "OSS in Action: The Pacific and the Far East", "John Whiteclay Chambers II",
               "National Park Service", None, "Major Francis Byron Mills paragraph and note 227: full name, field artillery role and wartime OSS service", A),
        source("gpo", GPO, "Congressional Record, Senate, volume 95 part 1", "United States Senate",
               "Government Publishing Office", "1949", "Printed p. 363, Lt. Col. Francis Byron Mills appointment entry; protected field withheld", A),
        source("post", POST, "Francis Byron Mills: Army Colonel, Training Director", None,
               "The Washington Post", "2005-10-01", "Opening career paragraphs mention University of Oklahoma, Army Reserve, regular Army in 1941, and OSS in 1943", C),
    ], "Francis B. Mills / Francis Byron Mills / Frank Mills: officer nomination, Oklahoma education, Army Reserve, first regular Army posting, and dated OSS service.",
       "Do not merge a mismatching reference by name and rank alone. The candidate's Army and University of Oklahoma chronology is not assigned to the indexed filer.",
       "Inspected the cited NPS biography, the 2005 obituary and the 1949 Senate entry. The index name, rank and box crop agrees with transcription; the separate protected-field comparison disagrees. No original jacket was examined.", 0)
    mills["claims"].append(dict(
        key=prefix+"identity-conflict", person_id=mills["person_updates"][0]["person_id"],
        claim_type="identity", claim_text="The candidate career is plausible, but the official service references do not agree.",
        evidence_paraphrase=mills_match, identity_match_assessment=mills_match,
        match_notes="The National Park Service account remains a lead; the Army appointment entry supplies a different protected field than the NARA index. Both are retained, without attaching the candidate's career.",
        temporal_assessment="The 1949 Senate record is relevant to identity only, not the role held just before OSS.",
        source_quality=A, claim_confidence="conflicting", publication_status="conflicting",
        sources=[dict(source_key=prefix+key,support_type=kind) for key,kind in (
            ("index","supports"),("gpo","contradicts"),("nps","context_only"),("post","context_only")
        )],
    ))

    add(330, 37, 539, (
        "Donald J Morrisey", 539, OLD, 4, "high_confidence", ARCHIVAL, None,
        "The accepted Army bulk candidate agrees on name and a nonshared protected field, but the recorded Army entry is January 1946. "
        "That entry does not order its civilian occupation code before OSS. A matching cemetery name does not independently link the locality or a workplace to the OSS filer.",
        "Box 539: inspect dated OSS appointment and original work or school history. Use any independently confirmed prewar locality to research an employer; do not backdate the January 1946 Army card.",
        ("army", "tech", "cemetery"), []), [
        dict(army,key="army",locator="Previously accepted exact-field comparison; January 1946 entry, no earlier OSS employment inferred"),
        dict(tech,key="tech",locator="Technical specification, Army entry date and separate civilian occupation field"),
        source("cemetery", MORRISEY, "Ballston Spa Cemetery Association surname register",
               "Ballston Spa Cemetery Association", "Ballston Spa Cemetery Association", None,
               "Letter M, Morrisey Donald J. entry; possible namesake location, no military or employer bridge", C),
    ], "Donald J. Morrisey / Donald Morrisey / Donald Morrissey: exact Army record chronology, OSS, and dated Ballston Spa employment or newspaper evidence.",
       "The cemetery pointer gives no link to the indexed service field. Exclude the 1946 occupational code as evidence for an earlier job; do not attribute nearby news or namesake employment.",
       "Rechecked the prior accepted Army identity evidence and its January 1946 date against the technical field definition; cemetery association register reviewed. Prior blocked CIA requests remain access failures, not negative evidence.", 1)

    b = dict(bundle_version="b1266-protocol-followup-v1", reviewer="Before OSS: negative-disposition follow-up")
    for field in ("sources", "organizations", "affiliations", "claims", "person_updates", "research_attempts"):
        b[field] = [record for part in parts for record in part[field]]
    return b


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database", type=Path, required=True)
    cli.add_argument("--congress-pdf", type=Path, required=True)
    cli.add_argument("--started", required=True)
    cli.add_argument("--completed", required=True)
    args = cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        b = build(db,args.congress_pdf,args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n", encoding="utf-8")
