-- No historical government assignments are promoted by this migration.
CREATE TABLE civilian_employment_reviews (
    affiliation_id TEXT PRIMARY KEY REFERENCES affiliations(affiliation_id) ON DELETE RESTRICT,
    claim_id TEXT NOT NULL,
    source_id TEXT NOT NULL,
    basis TEXT NOT NULL CHECK (basis IN (
        'explicit_civilian_employment', 'salary_or_civil_service_grade', 'documented_staff_appointment'
    )),
    evidence_paraphrase TEXT NOT NULL CHECK (length(trim(evidence_paraphrase)) BETWEEN 1 AND 420),
    review_version TEXT NOT NULL CHECK (length(trim(review_version)) > 0),
    reviewed_at TEXT NOT NULL,
    FOREIGN KEY (claim_id, source_id)
        REFERENCES claim_sources(claim_id, source_id) ON DELETE RESTRICT
);

-- The employment review fails closed if its underlying evidence changes.
CREATE VIEW documented_civilian_government_employments AS
SELECT r.affiliation_id,r.claim_id,r.source_id,r.basis,r.evidence_paraphrase
FROM civilian_employment_reviews r
JOIN affiliations a ON a.affiliation_id = r.affiliation_id
JOIN claims c ON c.claim_id = r.claim_id AND c.affiliation_id = a.affiliation_id AND c.person_id = a.person_id
JOIN claim_sources cs ON cs.claim_id = c.claim_id AND cs.source_id = r.source_id
JOIN sources s ON s.source_id = r.source_id
WHERE a.relationship_type = 'government_assignment'
    AND a.organization_id IS NOT NULL
    AND a.publication_status IN ('published','publish_qualified')
    AND a.claim_confidence IN ('confirmed','high')
    AND a.identity_confidence IN ('confirmed','high_confidence')
    AND a.pre_oss_temporal_basis IN ('explicit_immediate','strongly_date_bounded','probable_immediate','documented_prewar')
    AND c.claim_type IN ('immediate_pre_oss_affiliation','last_civilian_pre_service','other_pre_oss_affiliation')
    AND c.publication_status IN ('published','publish_qualified')
    AND c.claim_confidence IN ('confirmed','high')
    AND cs.support_type = 'supports'
    AND s.source_quality IN ('A_direct_official','B_authoritative_institutional','C_reputable_contemporary_or_scholarly');

CREATE TRIGGER validate_civilian_employment_review_insert
AFTER INSERT ON civilian_employment_reviews
WHEN NOT EXISTS (
    SELECT 1 FROM documented_civilian_government_employments d WHERE d.affiliation_id=NEW.affiliation_id
)
BEGIN
    SELECT RAISE(ABORT, 'Civilian government employment requires a supported, dated government affiliation and published claim');
END;

CREATE TRIGGER validate_civilian_employment_review_update
AFTER UPDATE ON civilian_employment_reviews
WHEN NOT EXISTS (
    SELECT 1 FROM documented_civilian_government_employments d WHERE d.affiliation_id=NEW.affiliation_id
)
BEGIN
    SELECT RAISE(ABORT, 'Civilian government employment requires a supported, dated government affiliation and published claim');
END;
