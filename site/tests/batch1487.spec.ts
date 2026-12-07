import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("the oil roster includes Storrs's dated presidency, without assigning his last civilian employer", async ({ page }) => {
  const p = people().find(p => p.person_id === "255b1730-c44c-5917-99b4-a2e0040dcc88")!;
  const company = "Oil Reclamation Company of Oklahoma";
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: company, relationship_type: "employment", claim_confidence: "high",
    start_date: "1923", end_date: "1927",
  }));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  await page.goto("./oil-companies/");
  await page.getByRole("link", { name: "Cleveland H Storrs", exact: true }).click();
  await expect(page).toHaveURL(new RegExp(`/people/${p.person_id}/$`));
  await expect(page.locator("main")).toContainText(company);
  await expect(page.locator("main")).toContainText("Shearson, Hammill & Company");
  await expect(page.locator('a[href$="1949-50.pdf#page=113"]').first()).toBeVisible();
});

test("Storhaug's supported military affiliation survives the disputed accession date", async ({ page }) => {
  await page.goto("./people/9d98cb3f-f72f-58d9-b62e-7e2668e868d3/");
  await expect(page.getByRole("heading", { name: "Evidence conflicts" })).toBeVisible();
  await expect(page.locator("main")).toContainText("Norwegian Independent Company 1");
  await expect(page.locator("main")).toContainText("the exact accession date is disputed");
});

test("Strahle's original wartime record does not identify his printing employer", async ({ page }) => {
  const p = people().find(p => p.person_id === "8cbb3774-7e59-5d55-bffb-53acecd22cd2")!;
  expect(p.identity_status).toBe("confirmed");
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "employment", canonical_organization: null, claim_confidence: "medium",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Reported early printing work in New York");
});
