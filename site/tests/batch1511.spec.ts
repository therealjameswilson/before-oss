import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
function person(name: string) {
  const matches = people.filter(p => p.display_name === name && p.source_records.some(s => s.box === "775"));
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Paul Thompson's corrected March accession is not an end date for machinist work", async ({ page }) => {
  const p = person("Paul A Thompson");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({
      relationship_type: "military_assignment", start_date: "1941-03-04",
      temporal_basis: "temporal_relation_uncertain", claim_confidence: "medium",
    }),
    expect.objectContaining({
      role_title: "Machinists", relationship_type: "unknown", canonical_organization: null, end_date: null,
    }),
  ]));
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("1941-03-04");
  await expect(page.locator("main")).not.toContainText("1941-04-03");
});

test("William T Thompson's actor category is not a dated job or an Army activation", async ({ page }) => {
  const p = person("William T Thompson");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({
      relationship_type: "military_assignment", start_date: "1942-07-20",
      role_title: "Army reserve accession; activation unknown",
    }),
    expect.objectContaining({
      role_title: "Actors and actresses", relationship_type: "unknown", canonical_organization: null, end_date: null,
    }),
  ]));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("activation unknown");
});

test("Nancy Thompson's unresolved identity is not displayed as a match to the folklorist", async ({ page }) => {
  const p = person("Nancy Thompson");
  expect(p.identity_status).toBe("ambiguous");
  expect(p.research_status).toBe("needs_identity_review");
  expect(p.name_variants).not.toContain("Nancy Sweezy");
  expect(p.other_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.claims).not.toContainEqual(expect.objectContaining({ publication_status: "withheld_low_confidence" }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("heading", { name: "Nancy Thompson", exact: true })).toBeVisible();
  await expect(page.locator("main")).not.toContainText("Nancy Sweezy");
});

test("William J Thompson's unknown occupation code is not an employer or an OSS transfer", () => {
  const p = person("William J Thompson");
  expect(p.research_status).toBe("needs_temporal_review");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "military_assignment", start_date: "1942-09-30",
  })]);
});
