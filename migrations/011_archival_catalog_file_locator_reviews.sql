-- Official Catalog descriptions point to jackets; they are not personnel-file
-- examinations, identity resolution decisions, or employment claims.
CREATE TABLE archival_catalog_file_locator_reviews (
    source_record_id TEXT PRIMARY KEY REFERENCES source_records(source_record_id),
    person_id TEXT NOT NULL UNIQUE REFERENCES person_entities(person_id),
    naid INTEGER NOT NULL UNIQUE CHECK (naid > 0),
    series_naid INTEGER NOT NULL CHECK (series_naid = 1593270),
    previous_locator TEXT,
    object_key TEXT NOT NULL,
    object_sha256 TEXT NOT NULL CHECK (length(object_sha256) = 64),
    inventory_sha256 TEXT NOT NULL CHECK (length(inventory_sha256) = 64),
    index_snapshot_sha256 TEXT NOT NULL CHECK (length(index_snapshot_sha256) = 64),
    adapter_version TEXT NOT NULL,
    reviewed_at TEXT NOT NULL
);
