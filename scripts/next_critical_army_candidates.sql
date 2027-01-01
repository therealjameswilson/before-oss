-- Private, read-only research queue. The candidate evidence itself is omitted.
-- Use with sqlite3 -csv -header and an immutable, checkpointed SQLite file.
SELECT s.source_page, s.source_row_number, s.display_name AS indexed_name,
       s.box_number AS box, s.archive_location, p.person_id, s.source_record_id,
       CASE WHEN CAST(r.naid AS TEXT) = p.nara_catalog_id THEN r.naid END AS verified_file_naid,
       json_extract(c.evidence_json, '$.name_alignment') AS candidate_alignment
FROM candidate_matches c
JOIN person_entities p USING (person_id)
JOIN person_source_links l ON l.person_id = p.person_id
    AND l.source_record_id = json_extract(c.evidence_json, '$.source_record_id')
JOIN source_records s ON s.source_record_id = l.source_record_id
LEFT JOIN archival_catalog_file_locator_reviews r ON r.person_id = p.person_id
    AND r.source_record_id = s.source_record_id AND r.series_naid = 1593270
WHERE c.candidate_url = 'https://catalog.archives.gov/id/1263923'
  AND c.match_assessment = 'unreviewed'
  AND p.research_status = 'requires_archival_review'
  AND p.archival_review_priority = 'critical'
  AND NOT EXISTS (
    SELECT 1 FROM entity_supersessions e WHERE e.superseded_person_id = p.person_id
  )
ORDER BY verified_file_naid IS NULL, s.archive_location, s.box_number, s.source_page, s.source_row_number;
