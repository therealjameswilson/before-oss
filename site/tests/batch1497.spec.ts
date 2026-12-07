import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("Swensen's conflicting card does not appear as a civilian occupation", async ({ page }) => {
  const p = people().find(x => x.display_name === "John W Swensen")!;
  expect(p.identity_status).toBe("conflicting");
  expect(p.other_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("h1")).toContainText("John W Swensen");
  await expect(page.getByText("Routemen", { exact: true })).toHaveCount(0);
});

test("Sweetser's two federal affiliations do not imply an immediate OSS transfer", async ({ page }) => {
  const p = people().find(x => x.display_name === "Frank L Sweetser")!;
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Coordinator of Information",
    relationship_type: "government_assignment",
  }));
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "War Relocation Authority",
  }));
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="cubanc_35_2_01227765ta.pdf"]').first()).toBeVisible();
});

test("the first Paul M Sweezy keeps the Harvard affiliation but the second does not inherit it", async ({ page }) => {
  const profiles = people().filter(x => x.display_name === "Paul M Sweezy");
  expect(profiles).toHaveLength(2);
  const p = profiles.find(x => x.identity_status === "high_confidence")!;
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "Harvard University",
    role_title: "Economics instructor (documented in 1940)",
  }));
  expect(profiles.find(x => x.person_id !== p.person_id)!.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="harvard-renewal-of-faculty-instructorship"]').first()).toBeVisible();
});

test("Swetish's matched Army accession does not date a transfer", async ({ page }) => {
  const p = people().find(x => x.display_name === "John W Swetish")!;
  expect(p.identity_status).toBe("high_confidence");
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army", start_date: "1940-02-10",
  }));
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("February 10, 1940");
});
