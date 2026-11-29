BEGIN IMMEDIATE;

-- Preserve the source wording even when it does not identify the employer.
ALTER TABLE affiliations ADD COLUMN employer_name_status TEXT
    CHECK (employer_name_status IN ('named', 'unnamed'));

-- Recorded decisions refer to stable affiliation IDs, not spelling rules.
-- Keep them available before an older evidence bundle is replayed into a
-- clean database. There is intentionally no FK on this migration ledger:
-- reviewed affiliations might not yet be present during a fresh restore.
CREATE TABLE employer_name_legacy_reviews (
    affiliation_id TEXT PRIMARY KEY,
    status TEXT NOT NULL CHECK (status IN ('named', 'unnamed'))
);

INSERT INTO employer_name_legacy_reviews (affiliation_id, status) VALUES
    ('c3ec6e85-981e-5b5c-8005-f6b4bc9f7cb4', 'named'),
    ('d23397c4-a983-58ad-b5b8-a503830f9522', 'unnamed'),
    ('dcaa3865-a1a5-5078-82e5-80ba348f9012', 'named'),
    ('913b0362-1707-5921-8f78-04f550b189e1', 'unnamed'),
    ('e706808a-22a1-5e1e-aa4d-a9bd70e4532a', 'unnamed'),
    ('4e9562e9-792e-5e47-bc2a-d0ea8b45d11a', 'unnamed'),
    ('2f9c24aa-35b4-57af-b479-e1ea2e99ad11', 'unnamed'),
    ('b0da6b1b-3c1b-550c-b9c5-72a897dff35e', 'unnamed'),
    ('d69b6285-1c19-5ff0-a3e9-20346b6d2175', 'unnamed'),
    ('a94d8dd0-5474-59ee-aa46-e5825529fd78', 'unnamed'),
    ('780da8de-a863-500d-958e-29a2b7d464b3', 'unnamed'),
    ('c46f9001-769a-56ec-acb9-4d93341c4df5', 'unnamed'),
    ('03d30257-ca90-506a-9ce5-cde42368d03e', 'unnamed'),
    ('5d569bf5-6b54-5975-a4a4-0080d8090465', 'unnamed'),
    ('88b683a7-cc3b-5c98-a8af-67687f86792a', 'unnamed'),
    ('0528e3fa-2eaa-56e0-b4b2-befe4b32467e', 'unnamed'),
    ('b1041fab-8c47-5cf4-8ce9-71de25bcf79f', 'unnamed'),
    ('4fe1a1aa-c532-5c1c-9c24-437a4a31c7d6', 'unnamed'),
    ('82f13f96-5d7f-5a00-8b44-ec8f61dc5529', 'unnamed'),
    ('1a9795d0-612e-587a-9105-77068d78fe73', 'unnamed'),
    ('057eca7c-6649-5caa-92b5-f313f9f9176c', 'unnamed'),
    ('3c3303e7-d29f-553c-8a39-8dafa700e449', 'unnamed'),
    ('20d99073-5813-5c2a-9a6d-e1b4e5de30bf', 'unnamed'),
    ('c6cf0a8a-91b2-5f3f-9eae-ed82030c630c', 'unnamed'),
    ('827ffd76-3731-5b03-966d-f439db8037f0', 'unnamed'),
    ('987f872e-cad9-5387-a0be-935b9bee406b', 'unnamed'),
    ('da0df763-86ad-527a-b171-feb76a3c4343', 'unnamed'),
    ('827fe531-a4a4-5406-b65e-5a684dcfba51', 'unnamed'),
    ('f0e0ee71-b969-5e12-8466-078cf4eb631f', 'unnamed'),
    ('607488d4-97b8-5c49-8026-1a5282c89bed', 'unnamed'),
    ('e7ddecae-4b26-55b3-a717-dc874f6eb39f', 'unnamed'),
    ('974e5433-a4f8-52b1-8198-3b1bcc798226', 'unnamed'),
    ('f6559ead-5eaa-5976-b709-800b7225edcf', 'unnamed'),
    ('d43d2ae5-662e-5abe-bf81-5a2694b2bc7f', 'unnamed'),
    ('e367c99b-f047-5ca1-8626-28991312b304', 'unnamed'),
    ('10b6dd11-7b0b-5d7b-b3dd-348a69c03b76', 'unnamed'),
    ('e630284b-07e5-588f-a396-311367189bc0', 'unnamed'),
    ('bf1462d9-af88-5c2b-a088-61bb7f271b2a', 'unnamed'),
    ('f5165865-97ce-50db-ace4-7f69ac8704fd', 'unnamed'),
    ('3c92813d-27eb-58ef-8a3e-781cb3b740a3', 'unnamed');

UPDATE affiliations
SET employer_name_status = (
    SELECT status FROM employer_name_legacy_reviews r
    WHERE r.affiliation_id = affiliations.affiliation_id
)
WHERE relationship_type = 'employment'
  AND affiliation_id IN (SELECT affiliation_id FROM employer_name_legacy_reviews);

CREATE TRIGGER apply_legacy_employer_name_review
AFTER INSERT ON affiliations
WHEN NEW.relationship_type = 'employment' AND NEW.employer_name_status IS NULL
    AND EXISTS (SELECT 1 FROM employer_name_legacy_reviews r WHERE r.affiliation_id = NEW.affiliation_id)
BEGIN
    UPDATE affiliations
    SET employer_name_status = (
        SELECT status FROM employer_name_legacy_reviews r WHERE r.affiliation_id = NEW.affiliation_id
    )
    WHERE affiliation_id = NEW.affiliation_id;
END;

COMMIT;
