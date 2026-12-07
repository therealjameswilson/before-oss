import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("only the matched Frank D Stone filing carries the qualified Army intake", async ({ page }) => {
  const snapshot = people();
  const first = snapshot.find(p => p.person_id === "ae7a9be2-be83-544b-853c-7e8b43b6272e")!;
  const second = snapshot.find(p => p.person_id === "368971b6-e196-56dc-be2d-d22ae72978a6")!;
  expect(first.display_name).toBe("Frank D Stone");
  expect(second.display_name).toBe(first.display_name);
  expect(first.other_pre_oss_affiliations).toHaveLength(0);
  expect(second.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "military_assignment", start_date: "1943-01-06",
    temporal_basis: "temporal_relation_uncertain", claim_confidence: "medium",
  }));
  expect(second.immediate_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${second.person_id}/`);
  await expect(page.locator("main")).toContainText("Army intake; posting and OSS sequence not established");
});

test("duplicate Franz dossiers and the architect's candidate employers are not published as affiliations", () => {
  const snapshot=people();
  const duplicates=snapshot.filter(p => ["2ae9e581-728c-5e63-b11c-055e82208b3e", "7c9621d7-a086-501f-83e4-ec804eee8eed"].includes(p.person_id));
  expect(duplicates).toHaveLength(2);
  for (const p of [...duplicates, snapshot.find(x => x.display_name === "Oscar Stonorov")!]) {
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  }
});
