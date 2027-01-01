-- Private discovery filter. Codes are leads about recorded work, not employers.
-- Usage: sqlite3 -csv -header 'file:/path/to/checkpoint.sqlite?mode=ro&immutable=1' < this_file.sql
SELECT s.source_page, s.source_row_number, s.display_name AS indexed_name,
       s.box_number AS box, s.archive_location, p.person_id, s.source_record_id,
       p.identity_status, p.research_status, c.match_assessment,
       json_extract(c.evidence_json,'$.civilian_occupation_code') AS discovery_code
FROM candidate_matches c
JOIN person_entities p USING (person_id)
JOIN person_source_links l ON l.person_id = p.person_id
    AND l.source_record_id = json_extract(c.evidence_json,'$.source_record_id')
JOIN source_records s ON s.source_record_id = l.source_record_id
WHERE c.candidate_url = 'https://catalog.archives.gov/id/1263923'
  AND json_extract(c.evidence_json,'$.civilian_occupation_code') IN ('455','456','655','656','720','920')
  AND json_extract(c.evidence_json,'$.name_alignment') = 'name_agrees'
  AND c.match_assessment IN ('accepted','plausible','unreviewed','probable')
  AND NOT EXISTS (SELECT 1 FROM entity_supersessions e WHERE e.superseded_person_id=p.person_id)
ORDER BY c.match_assessment != 'accepted', p.identity_status NOT IN ('confirmed','high_confidence'),
         s.source_page,s.source_row_number;
