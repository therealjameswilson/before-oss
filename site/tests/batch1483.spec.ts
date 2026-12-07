import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const profiles = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("the 1943 dispatch supports Oswald Stewart's military record without naming a civilian employer", async ({ page }) => {
  const p = profiles().find(p => p.display_name === "Oswald Stewart")!;
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "military_assignment", role_title: "Army antiaircraft officer; captain by May 1943",
    start_date: null, end_date: null,
  })]);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Massachusetts Institute of Technology", relationship_type: "student",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("A May 1943 dispatch places Captain Oswald Stewart in India");
  await expect(page.getByRole("link", { name: "Nisei Sergeant in India Wants First Crack at Japanese" })).toBeVisible();
});

test("Stiansen's likely battalion is qualified, and the Stiefel candidate stays withheld", () => {
  const people = profiles();
  const p = people.find(p => p.display_name === "Oddberg P Stiansen")!;
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    role_title: "Possible preceding Army battalion", temporal_basis: "probable_immediate",
    relationship_type: "military_assignment", claim_confidence: "medium",
  })]);
  const stiefel = people.filter(p => p.display_name === "Ernest C Stiefel");
  expect(stiefel).toHaveLength(2);
  for (const e of stiefel) {
    expect(e.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(e.claims.some(c => /economic warfare/i.test(c.claim_text))).toBe(false);
  }
});
