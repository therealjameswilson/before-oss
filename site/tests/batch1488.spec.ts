import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("Strawbridge has a verified last civilian employer, not an exact date or OSS predecessor", async ({ page }) => {
  const p = people().find(p => p.person_id === "e00eb3c2-d676-526a-89c2-e6829a91046a")!;
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "Campbell Soup Company", claim_confidence: "high",
    start_date: "1940", end_date: null, role_title: null,
  })]);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "Securities sales representative; firm unnamed", canonical_organization: null,
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Campbell Soup Company");
  await expect(page.getByRole("link", { name: /George Strawbridge Joins Aero as Majority Stockholder/ }).first()).toBeVisible();
});

test("Stratton's teaching precedes OSS in the finding aid; ambulance work remains volunteering", () => {
  const p = people().find(p => p.person_id === "17cdb2c1-6f4e-5de8-843c-b623c8b630e3")!;
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Robert College", relationship_type: "employment",
  }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "Volunteer ambulance driver", relationship_type: "volunteer",
  }));
});

test("Strasmich's two documented roles do not imply a last civilian employer", () => {
  const p = people().find(p => p.display_name === "Irving H Strasmich")!;
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "tax research director", relationship_type: "government_assignment", end_date: null,
  }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "lawyer", relationship_type: "unknown", canonical_organization: null,
  }));
});
